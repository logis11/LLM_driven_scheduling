"""The RQ0 gate evaluator and the report (8.7 spec, decisions 5, 9–13): the
`mock-experiment` fixture's three variants against the expected reports, the
refusals, the reporting lines, and the command."""

import json
import subprocess
import sys

import pytest
import yaml

from conftest import FIXTURES, REPO, TOOLS
from harness import guards as guards_mod
from harness import scorer
from harness.evaluator import REPORT_SCHEMA, GateError, evaluate, render, write_report
from harness.outputs import read_csv, write_csv

FX = FIXTURES / "mock-experiment"
MS = FIXTURES / "mock-scores"
INPUTS = {"aggregates": MS / "expected-aggregates.csv", "scores": MS / "expected-scores.csv",
          "guards": FX / "guards.csv", "grades": FX / "grades.csv"}


def _evaluate(spec=FX / "experiment.yaml", **override):
    paths = dict(INPUTS); paths.update(override)
    return evaluate(spec, paths["aggregates"], paths["scores"], paths["guards"], paths["grades"], REPO)


def _gap(report, boot=""):
    return next(r for r in report["gaps"] if r["workload_id"] == "mock-score" and r["boot_default"] == boot)


def _line(report, kind):
    return next(l for l in report["lines"] if l["type"] == kind)


# ------------------------------------------------------------ the fixture

def test_pass_variant_reproduces_the_expected_report(tmp_path):
    report = _evaluate()
    assert report["verdict"] == "pass"
    out = tmp_path / "report.json"
    write_report(report, out)
    assert out.read_bytes() == (FX / "expected-report.json").read_bytes()
    assert render(report) == (FX / "expected-report.md").read_text()


def test_fail_and_invalid_variants_reproduce_their_expected_reports(tmp_path):
    for name in ("fail", "invalid"):
        report = _evaluate(FX / f"experiment-{name}.yaml")
        assert report["verdict"] == name
        out = tmp_path / f"{name}.json"
        write_report(report, out)
        assert out.read_bytes() == (FX / f"expected-report-{name}.json").read_bytes()


def test_reports_validate_against_the_report_schema():
    import jsonschema
    schema = json.loads(REPORT_SCHEMA.read_text())
    for name in ("", "-fail", "-invalid"):
        jsonschema.Draft202012Validator(schema).validate(
            json.loads((FX / f"expected-report{name}.json").read_text()))


# -------------------------------------------------------------- the numbers

def test_the_gap_is_one_minus_the_seed_mean_over_the_weight_sum():
    report = _evaluate()
    g = _gap(report)
    assert g["reference_score"] == "2.500000"
    assert sorted((s["seed"], s["score"]) for s in g["compared_scores"]) == \
        [("s1", "1.639359"), ("s2", "0.433333")]
    assert g["compared_mean"] == "1.036346"
    assert g["gap"] == "0.585462" and g["meets_g"] is True
    assert g["all_no_headroom"] is False and g["n_no_headroom"] == 1
    assert g["compared_beats_reference"] is False
    alt = _gap(report, "alt")
    assert alt["compared_mean"] == "0.872024" and alt["gap"] == "0.651190"
    assert report["criterion"] == {"type": "k_of_n_gap", "k": 1, "g": "0.500000", "reference": "oracle",
                                   "compared": "random", "seed_statistic": "mean"}
    assert report["verdict_detail"] == {"met": 1, "judging": 1, "k": 1, "invalid_runs": []}


def test_the_fail_variant_fails_on_the_primary_and_passes_under_alt():
    report = _evaluate(FX / "experiment-fail.yaml")
    assert report["verdict"] == "fail"
    assert _gap(report)["meets_g"] is False and _gap(report, "alt")["meets_g"] is True
    assert _line(report, "sensitivity")["rows"] == [
        {"boot_default": "", "met": 0, "judging": 1, "verdict": "fail", "available": True, "reason": ""},
        {"boot_default": "alt", "met": 1, "judging": 1, "verdict": "pass", "available": True, "reason": ""}]


def test_the_invalid_variant_names_the_guard_and_the_run():
    report = _evaluate(FX / "experiment-invalid.yaml")
    assert report["verdict"] == "invalid"
    assert report["verdict_detail"]["invalid_runs"] == [
        {"workload_id": "mock-score", "condition": "random", "table": "prior", "seed": "s2",
         "boot_default": "", "telemetry": "names", "guard": "starvation_floor"}]
    assert _gap(report)["gap"] == "0.585462"                       # still computed and reported
    fails = [r for r in report["guards"] if r["result"] == "fail"]
    assert len(fails) == 1 and fails[0]["exempt"] is False and fails[0]["invalidating"] is True


def test_an_exempt_failure_is_reported_and_does_not_invalidate():
    report = _evaluate()
    fails = [r for r in report["guards"] if r["result"] == "fail"]
    assert len(fails) == 1 and fails[0]["exempt"] is True and fails[0]["invalidating"] is False
    assert fails[0]["exemption_reason"].startswith("The fixture's random s2 run")


def test_a_failure_on_an_alternative_default_run_marks_its_count_unavailable(tmp_path):
    rows = read_csv(FX / "guards.csv", guards_mod.COLUMNS)
    for r in rows:
        if r["boot_default"] == "alt" and r["guard"] == "utilisation_sanity":
            r.update(result="fail", value="1.200000000000", reason="busy above T_end")
    p = tmp_path / "guards.csv"
    write_csv(rows, guards_mod.COLUMNS, p)
    report = _evaluate(guards=p)
    assert report["verdict"] == "pass"                              # the verdict is untouched
    alt = next(r for r in _line(report, "sensitivity")["rows"] if r["boot_default"] == "alt")
    assert alt["available"] is False and alt["verdict"] is None
    assert any(r["result"] == "fail" and r["boot_default"] == "alt" and not r["invalidating"]
               for r in report["guards"])


def test_random_beats_oracle_is_flagged_when_the_mean_exceeds_the_reference(tmp_path):
    rows = read_csv(MS / "expected-scores.csv", scorer.COLUMNS)
    for r in rows:
        if r["level"] == "file" and r["condition"] == "random" and r["boot_default"] == "":
            r["score"] = "2.600000"
    p = tmp_path / "scores.csv"
    write_csv(rows, scorer.COLUMNS, p)
    report = _evaluate(scores=p)
    assert _gap(report)["compared_beats_reference"] is True and _gap(report)["gap"] == "-0.040000"
    assert _line(report, "random_beats_oracle")["rows"] == [{"workload_id": "mock-score", "flagged": True,
                                                            "gap": "-0.040000"}]


def test_a_judging_file_with_no_headroom_everywhere_is_marked_and_does_not_meet_g(tmp_path):
    rows = read_csv(MS / "expected-scores.csv", scorer.COLUMNS)
    for r in rows:
        if r["level"] == "file":
            r["n_no_headroom"] = r["n_terms"]
    p = tmp_path / "scores.csv"
    write_csv(rows, scorer.COLUMNS, p)
    report = _evaluate(scores=p)
    assert _gap(report)["all_no_headroom"] is True and _gap(report)["meets_g"] is False
    assert report["verdict"] == "fail"


def test_the_floor_band_recomputes_the_verdict_count_per_floor():
    line = _line(_evaluate(), "floor_band")
    assert line["rows"] == [
        {"latency_floor_us": 500, "met": 1, "judging": 1, "verdict": "pass"},
        {"latency_floor_us": 1000, "met": 1, "judging": 1, "verdict": "pass"},
        {"latency_floor_us": 40000, "met": 0, "judging": 1, "verdict": "fail"}]
    band = next(r for r in line["gaps"] if r["latency_floor_us"] == 40000)
    assert band["gap"] == "0.130000"


def test_exclusion_and_headline_lines_read_the_grades_file():
    report = _evaluate()
    ex = _line(report, "exclusion_accuracy")["rows"]
    assert {"condition": "random", "table": "prior", "axis": "attribute", "statistic": "balanced_accuracy",
            "excluded": "0.750000", "included": "0.625000", "n_excluded": 2, "n_included": 4} in ex
    head = _line(report, "layer1_headline")
    assert [r["condition"] for r in head["rows"]] == ["oracle", "random"]
    rnd = next(r for r in head["rows"] if r["condition"] == "random")
    assert rnd["balanced_accuracy"] == "0.750000" and rnd["n_seeds"] == 2
    assert {"seed": "s2", "truth": "true", "predicted": "true", "count": 2} in rnd["confusion"]


def test_the_note_line_is_bound_to_its_workload():
    note = _line(_evaluate(), "note")
    assert note["workload_id"] == "mock-score" and note["text"].startswith("A pre-registered note")


def test_provenance_breakdown_sits_beside_every_scored_run():
    report = _evaluate()
    keys = {(r["condition"], r["seed"], r["boot_default"]) for r in report["provenance"]}
    assert ("random", "s1", "") in keys and ("fixed", "", "alt") in keys
    row = next(r for r in report["provenance"] if r["condition"] == "fixed" and r["boot_default"] == "alt")
    assert row["time_share_fallback"] == "1.000000000000" and row["fallback_share"] == "1.000000000000"


# --------------------------------------------------------------- refusals

def test_a_pin_mismatch_is_a_refusal(tmp_path):
    spec = yaml.safe_load((FX / "experiment.yaml").read_text())
    spec["pins"]["driver_table"]["sha256"] = "f" * 64
    p = tmp_path / "spec.yaml"
    p.write_text(yaml.safe_dump(spec, sort_keys=False))
    with pytest.raises(GateError, match="driver_table"):
        _evaluate(p)


def test_a_missing_criterion_run_is_a_refusal(tmp_path):
    rows = [r for r in read_csv(MS / "expected-scores.csv", scorer.COLUMNS)
            if not (r["condition"] == "random" and r["seed"] == "s2")]
    p = tmp_path / "scores.csv"
    write_csv(rows, scorer.COLUMNS, p)
    with pytest.raises(GateError, match="1 random seed"):
        _evaluate(scores=p)
    rows = [r for r in read_csv(FX / "guards.csv", guards_mod.COLUMNS) if r["condition"] != "oracle"]
    p = tmp_path / "guards.csv"
    write_csv(rows, guards_mod.COLUMNS, p)
    with pytest.raises(GateError, match="oracle"):
        _evaluate(guards=p)


# ------------------------------------------------------------- the command

def _cli(spec, tmp_path, **override):
    paths = dict(INPUTS); paths.update(override)
    return subprocess.run([sys.executable, str(TOOLS / "evaluate.py"), "--spec", str(spec),
                           "--aggregates", str(paths["aggregates"]), "--scores", str(paths["scores"]),
                           "--guards", str(paths["guards"]), "--grades", str(paths["grades"]),
                           "--out-report", str(tmp_path / "report.json"),
                           "--out-render", str(tmp_path / "report.md")],
                          capture_output=True, text=True)


def test_cli_writes_both_files_and_exits_by_verdict(tmp_path):
    proc = _cli(FX / "experiment.yaml", tmp_path)
    assert proc.returncode == 0, proc.stderr
    assert (tmp_path / "report.json").read_bytes() == (FX / "expected-report.json").read_bytes()
    assert (tmp_path / "report.md").read_text() == (FX / "expected-report.md").read_text()
    assert _cli(FX / "experiment-fail.yaml", tmp_path).returncode == 2
    assert _cli(FX / "experiment-invalid.yaml", tmp_path).returncode == 2


def test_cli_refuses_without_writing(tmp_path):
    spec = yaml.safe_load((FX / "experiment.yaml").read_text())
    spec["pins"]["dataset"]["sha256"] = "0" * 64
    p = tmp_path / "spec.yaml"
    p.write_text(yaml.safe_dump(spec, sort_keys=False))
    proc = _cli(p, tmp_path)
    assert proc.returncode == 1 and "dataset" in proc.stderr
    assert not (tmp_path / "report.json").exists() and not (tmp_path / "report.md").exists()


# ------------------------------------------------- 8.8's added lines

def test_the_g_band_recomputes_the_verdict_count_per_g():
    line = _line(_evaluate(), "g_band")
    assert line["gaps"] == ["0.25", "0.33", "0.5", "0.67"]
    assert line["rows"] == [
        {"g": "0.25", "met": 1, "judging": 1, "verdict": "pass"},
        {"g": "0.33", "met": 1, "judging": 1, "verdict": "pass"},
        {"g": "0.5", "met": 1, "judging": 1, "verdict": "pass"},
        {"g": "0.67", "met": 0, "judging": 1, "verdict": "fail"}]


def test_the_seed_standard_error_line_is_half_the_difference_over_two_seeds():
    from fractions import Fraction
    from harness.evaluator import fmt
    report = _evaluate()
    row = _line(report, "seed_standard_error")["rows"][0]
    scores = read_csv(INPUTS["scores"], scorer.COLUMNS)
    s = {r["seed"]: Fraction(r["score"]) for r in scores
         if r["level"] == "file" and r["workload_id"] == "mock-score" and r["condition"] == "random"
         and r["boot_default"] == ""}
    d = abs(s["s1"] - s["s2"])
    assert row["workload_id"] == "mock-score" and row["n_seeds"] == 2
    assert row["standard_error"] == fmt(d / 2)                  # sd = d/√2, se = sd/√2
    assert row["standard_error_share"] == fmt(d / 2 / Fraction("2.5"))
    assert row["compared_mean"] == _gap(report)["compared_mean"]


def test_the_sensitivity_line_carries_the_per_point_reasons():
    line = _line(_evaluate(), "sensitivity")
    assert line["reasons"] == {"ostep": "the primary", "alt": "the fixture's alternative"}
    assert [r["reason"] for r in line["rows"]] == ["the primary", "the fixture's alternative"]


def test_statements_are_echoed_into_the_report_in_order():
    report = _evaluate()
    assert report["statements"] == [{"id": "fixture", "text": "A pre-registered statement, echoed verbatim."}]
    assert "## Statements" in render(report) and "A pre-registered statement" in render(report)


# ---------------------------------------------- the 9.14 lines (decisions 10, 12)

VARIANT = "mock-score@v"


def _with_variant(tmp_path, lines, variants=(VARIANT,), exempt_variant=True):
    """The mock inputs with every `mock-score` row under the primary boot default copied
    to a variant workload, and a spec listing it under `files.variants` with `lines`. The
    copied rows carry `mock-score`'s failed `starvation_floor` on random s2, exempt on the
    variant as on its base unless `exempt_variant` is false (10.3)."""
    from harness import aggregates as agg_mod
    columns = {"aggregates": agg_mod.COLUMNS, "scores": scorer.COLUMNS, "guards": guards_mod.COLUMNS}
    paths = {}
    for name in ("aggregates", "scores", "guards"):
        rows = read_csv(INPUTS[name], columns[name])
        extra = [{**r, "workload_id": VARIANT} for r in rows
                 if r["workload_id"] == "mock-score" and r["boot_default"] == ""]
        out = tmp_path / f"{name}.csv"
        write_csv(rows + extra, columns[name], out)
        paths[name] = out
    spec = yaml.safe_load((FX / "experiment.yaml").read_text())
    spec["files"]["variants"] = list(variants)
    spec["reporting_lines"] = lines
    if exempt_variant:
        spec["guard_exemptions"] += [{**ex, "workload": VARIANT} for ex in spec["guard_exemptions"]
                                     if ex["workload"] == "mock-score"]
    sp = tmp_path / "experiment.yaml"
    sp.write_text(yaml.safe_dump(spec, sort_keys=False))
    return sp, paths


VARIANT_FAILED = [{"workload_id": VARIANT, "condition": "random", "table": "prior", "seed": "s2",
                   "boot_default": "", "telemetry": "names", "guard": "starvation_floor"}]


def test_variant_set_line_substitutes_the_variants_gap(tmp_path):
    sp, paths = _with_variant(tmp_path, [
        {"type": "variant_set", "name": "venue-x1.25", "axis": "venue_factor", "value": 1.25,
         "files": {"mock-score": VARIANT}, "reason": "a stated reason"}])
    report = evaluate(sp, paths["aggregates"], paths["scores"], paths["guards"], INPUTS["grades"], REPO)
    line = _line(report, "variant_set")
    assert line["name"] == "venue-x1.25" and line["axis"] == "venue_factor" and line["value"] == "1.25"
    assert line["judging"] == 1 and line["met"] == line["primary_met"] and line["verdict"] == report["verdict"]
    (row,) = line["rows"]
    assert row["workload_id"] == "mock-score" and row["variant"] == VARIANT
    assert row["primary"]["gap"] == row["variant_result"]["gap"] == _gap(report)["gap"]
    assert any(r["workload_id"] == VARIANT and not r["judging"] for r in report["gaps"])   # reported, never judged


def test_trace_replay_line_agrees_on_identical_gaps(tmp_path):
    sp, paths = _with_variant(tmp_path, [
        {"type": "trace_replay", "files": {"mock-score": VARIANT}, "tolerance": 0.17}])
    report = evaluate(sp, paths["aggregates"], paths["scores"], paths["guards"], INPUTS["grades"], REPO)
    line = _line(report, "trace_replay")
    (row,) = line["rows"]
    assert row["difference"] == "0.000000" and row["same_side_of_g"] and row["within_tolerance"] and row["agrees"]
    assert row["available"] is True
    assert line["agreement"] is True and line["tolerance"] == "0.17" and line["available"] is True


def test_bounding_pair_line_reports_both_files_and_the_difference(tmp_path):
    sp, paths = _with_variant(tmp_path, [
        {"type": "bounding_pair", "a": "mock-score", "b": VARIANT, "reason": "the reach of a limitation"}])
    report = evaluate(sp, paths["aggregates"], paths["scores"], paths["guards"], INPUTS["grades"], REPO)
    line = _line(report, "bounding_pair")
    assert line["a"]["workload_id"] == "mock-score" and line["b"]["workload_id"] == VARIANT
    assert line["a"]["gap"] == line["b"]["gap"] and line["difference"] == "0.000000"
    assert line["available"] is True and line["failed"] == []


# 10.3: a failed non-exempt guard on a run a variant's gap reads

def test_a_failed_guard_on_a_variant_s_run_marks_its_gap_unavailable_and_leaves_the_verdict(tmp_path):
    sp, paths = _with_variant(tmp_path, [], exempt_variant=False)
    report = evaluate(sp, paths["aggregates"], paths["scores"], paths["guards"], INPUTS["grades"], REPO)
    assert report["verdict"] == "pass" and report["verdict_detail"]["invalid_runs"] == []
    variant = next(r for r in report["gaps"] if r["workload_id"] == VARIANT)
    assert variant["available"] is False and variant["gap"] == _gap(report)["gap"]   # still computed and reported
    assert _gap(report)["available"] is True
    fail = next(r for r in report["guards"] if r["workload_id"] == VARIANT and r["result"] == "fail")
    assert fail["exempt"] is False and fail["invalidating"] is False


def test_a_variant_set_line_reading_an_unavailable_gap_has_no_count(tmp_path):
    sp, paths = _with_variant(tmp_path, [
        {"type": "variant_set", "name": "venue-x1.25", "axis": "venue_factor", "value": 1.25,
         "files": {"mock-score": VARIANT}}], exempt_variant=False)
    report = evaluate(sp, paths["aggregates"], paths["scores"], paths["guards"], INPUTS["grades"], REPO)
    line = _line(report, "variant_set")
    assert line["available"] is False and line["verdict"] is None
    assert line["met"] == 1 and line["judging"] == 1                      # the numbers stay in the report
    assert line["failed"] == VARIANT_FAILED
    (row,) = line["rows"]
    assert row["variant_result"]["available"] is False and row["variant_result"]["gap"] == _gap(report)["gap"]
    md = render(report)
    assert "unavailable — the verdict is not read over this axis" in md
    assert f"`starvation_floor` on {VARIANT}" in md


def test_a_variant_set_line_on_available_gaps_keeps_its_count(tmp_path):
    sp, paths = _with_variant(tmp_path, [
        {"type": "variant_set", "name": "venue-x1.25", "axis": "venue_factor", "value": 1.25,
         "files": {"mock-score": VARIANT}}])
    line = _line(evaluate(sp, paths["aggregates"], paths["scores"], paths["guards"], INPUTS["grades"], REPO),
                 "variant_set")
    assert line["available"] is True and line["verdict"] == "pass" and line["failed"] == []


def test_a_trace_replay_row_reading_an_unavailable_gap_has_no_agreement(tmp_path):
    sp, paths = _with_variant(tmp_path, [
        {"type": "trace_replay", "files": {"mock-score": VARIANT}, "tolerance": 0.17}], exempt_variant=False)
    report = evaluate(sp, paths["aggregates"], paths["scores"], paths["guards"], INPUTS["grades"], REPO)
    line = _line(report, "trace_replay")
    (row,) = line["rows"]
    assert row["available"] is False and row["gap"] == row["replayed_gap"] == _gap(report)["gap"]
    assert row["difference"] == "" and row["same_side_of_g"] is None and row["within_tolerance"] is None
    assert row["agrees"] is None
    assert line["available"] is False and line["agreement"] is None and line["failed"] == VARIANT_FAILED
    assert "Agreement: unavailable" in render(report)


def test_a_bounding_pair_reading_an_unavailable_gap_has_no_difference(tmp_path):
    sp, paths = _with_variant(tmp_path, [
        {"type": "bounding_pair", "a": "mock-score", "b": VARIANT}], exempt_variant=False)
    report = evaluate(sp, paths["aggregates"], paths["scores"], paths["guards"], INPUTS["grades"], REPO)
    line = _line(report, "bounding_pair")
    assert line["b"]["available"] is False and line["b"]["gap"] == line["a"]["gap"]
    assert line["difference"] == "" and line["available"] is False and line["failed"] == VARIANT_FAILED
    assert "Difference (b − a): unavailable." in render(report)


def test_input_wake_count_and_longest_wait_lines_read_the_aggregates(tmp_path):
    sp, paths = _with_variant(tmp_path, [
        {"type": "input_wake_count"},
        {"type": "longest_wait", "threshold_us": 30000000, "reopen_us": 15000000}])
    report = evaluate(sp, paths["aggregates"], paths["scores"], paths["guards"], INPUTS["grades"], REPO)
    counts = _line(report, "input_wake_count")
    assert counts["rows"] and all(r["workload_id"] == "mock-score" for r in counts["rows"])
    assert all(isinstance(r["count"], int) for r in counts["rows"])          # every term's wakes are counted
    waits = _line(report, "longest_wait")
    assert waits["threshold_us"] == 30000000 and waits["rows"]
    assert all(r["margin_us"] == 30000000 - r["longest_wait_us"] for r in waits["rows"])
    assert waits["any_past_reopen"] == any(r["past_reopen"] for r in waits["rows"])
    assert all(r["reopens"] == (r["past_reopen"] and r["judging"]) for r in waits["rows"])
    assert waits["reopens"] == any(r["reopens"] for r in waits["rows"])
    assert "## Line: longest_wait" in render(report) and "## Line: input_wake_count" in render(report)


def test_the_longest_wait_line_reopens_on_judging_files_outside_the_boot_defaults_left_out(tmp_path):
    def waits(**extra):
        sp, paths = _with_variant(tmp_path, [{"type": "longest_wait", "threshold_us": 30000000, "reopen_us": 1,
                                              **extra}])
        report = evaluate(sp, paths["aggregates"], paths["scores"], paths["guards"], INPUTS["grades"], REPO)
        return _line(report, "longest_wait"), render(report)

    line, _ = waits()
    past = [r for r in line["rows"] if r["past_reopen"]]
    assert {r["boot_default"] for r in past} >= {"", "alt"}          # past a 1 µs reopen point, under both
    assert [r for r in past if r["workload_id"] == VARIANT and r["reopens"]] == []      # a variant file never
    assert any(r["reopens"] and r["boot_default"] == "alt" for r in line["rows"]) and line["reopens"] is True

    line, md = waits(reopen_excluded_boot_defaults=["alt"])
    assert line["reopen_excluded_boot_defaults"] == ["alt"]
    assert not any(r["reopens"] for r in line["rows"] if r["boot_default"] == "alt")
    assert any(r["past_reopen"] for r in line["rows"] if r["boot_default"] == "alt")    # still printed past it
    assert line["reopens"] == any(r["reopens"] for r in line["rows"] if r["boot_default"] == "")
    assert "boot defaults left out: alt" in md


def test_lint_refuses_a_longest_wait_exclusion_naming_no_boot_default(tmp_path):
    from harness.evaluator import SPEC_SCHEMA, lint_spec
    sp = _spec_with_lines(tmp_path, [{"type": "longest_wait", "threshold_us": 30, "reopen_us": 15,
                                      "reopen_excluded_boot_defaults": ["nowhere"]}])
    build = tmp_path / "build"
    build.mkdir()
    (build / "mock-score.workload.json").write_bytes((FX / "workloads" / "mock-score.workload.json").read_bytes())
    errors = lint_spec(sp, SPEC_SCHEMA, build, REPO)
    assert any("reopen_excluded_boot_defaults: boot default 'nowhere' is not an alternative" in e for e in errors)


def test_variant_lines_are_linted_against_the_lists(tmp_path):
    from harness.evaluator import SPEC_SCHEMA, lint_spec
    build = tmp_path / "build"
    build.mkdir()
    src = (FX / "workloads" / "mock-score.workload.json").read_bytes()
    (build / "mock-score.workload.json").write_bytes(src)
    (build / f"{VARIANT}.workload.json").write_bytes(src)
    spec = yaml.safe_load((FX / "experiment.yaml").read_text())
    spec["files"]["variants"] = [VARIANT]
    spec["reporting_lines"] = [
        {"type": "variant_set", "name": "x", "axis": "venue_factor", "value": 1.25, "files": {"nobody": VARIANT}},
        {"type": "trace_replay", "files": {"mock-score": "unlisted"}, "tolerance": 0.17},
        {"type": "longest_wait", "threshold_us": 30, "reopen_us": 60}]
    sp = tmp_path / "experiment.yaml"
    sp.write_text(yaml.safe_dump(spec, sort_keys=False))
    errors = lint_spec(sp, SPEC_SCHEMA, build, REPO)
    assert any("'nobody' is not a judging file" in e for e in errors)
    assert any("'unlisted' is not a listed variant file" in e for e in errors)
    assert any("reopen_us lies past threshold_us" in e for e in errors)
    spec["files"]["variants"] = ["mock-score"]                                   # listed twice
    sp.write_text(yaml.safe_dump(spec, sort_keys=False))
    assert any("variants and as judging" in e for e in lint_spec(sp, SPEC_SCHEMA, build, REPO))


def test_the_flip_cost_line_reads_the_flip_aggregates_and_the_runs_score(tmp_path):
    """9.21 decision 7: the three flip aggregates of a recognizing run become one row with the run's file score
    beside them; a run without the three rows has no row; the totals sum the rows."""
    from harness import aggregates as agg
    rows = read_csv(INPUTS["aggregates"], agg.COLUMNS)
    seed_one = next(r for r in rows if r["condition"] == "random" and r["seed"] == "s1")
    for aggregate, value in (("change_count", "4.000000000000"), ("wrong_change_count", "1.000000000000"),
                             ("wrong_switch_excess_sum", "250.000000000000")):
        rows.append({**{k: seed_one[k] for k in agg.IDENTITY}, "entity": "schedule", "metric": "config_interval",
                     "aggregate": aggregate, "cause": "", "channel": "", "window_start_us": "", "window_end_us": "",
                     "index": "", "value": value})
    rows.sort(key=agg.sort_key)
    write_csv(rows, agg.COLUMNS, tmp_path / "aggregates.csv")
    spec = yaml.safe_load((FX / "experiment.yaml").read_text())
    spec["reporting_lines"].append({"type": "flip_cost"})
    (tmp_path / "spec.yaml").write_text(yaml.safe_dump(spec, sort_keys=False))
    report = _evaluate(tmp_path / "spec.yaml", aggregates=tmp_path / "aggregates.csv")
    line = _line(report, "flip_cost")
    assert line["rows"] == [{"workload_id": "mock-score", "condition": "random", "table": "prior", "seed": "s1",
                             "boot_default": "", "telemetry": "names", "changes": 4, "wrong_changes": 1,
                             "wrong_switch_excess_us": "250.000000000000", "score": "1.639359"}]
    assert line["changes_total"] == 4 and line["wrong_total"] == 1
    assert "wrong-switch excess into MLFQ" in render(report)
    import jsonschema
    jsonschema.Draft202012Validator(json.loads(REPORT_SCHEMA.read_text())).validate(report)


# ---- 10.1: the pre-run lines --------------------------------------------------------------------------------------

def _spec_with_lines(tmp_path, lines, pins=None):
    spec = yaml.safe_load((FX / "experiment.yaml").read_text())
    spec["reporting_lines"] = lines
    spec["pins"].update(pins or {})
    sp = tmp_path / "experiment.yaml"
    sp.write_text(yaml.safe_dump(spec, sort_keys=False))
    return sp


def test_the_headroom_count_line_counts_judging_files_with_headroom(tmp_path):
    sp = _spec_with_lines(tmp_path, [{"type": "headroom_count", "reason": "link 2's reading"}])
    line = _line(_evaluate(spec=sp), "headroom_count")
    assert line["with_headroom"] == 1 and line["judging"] == 1 and line["none_has_headroom"] is False
    assert line["available"] is True and line["reason"] == "link 2's reading"
    (row,) = line["rows"]
    assert row["workload_id"] == "mock-score" and row["n_no_headroom"] == 1 and row["n_terms"] == 4
    assert row["has_headroom"] is True
    rows = read_csv(MS / "expected-scores.csv", scorer.COLUMNS)
    for r in rows:
        if r["level"] == "file":
            r["n_no_headroom"] = r["n_terms"]
    p = tmp_path / "scores.csv"
    write_csv(rows, scorer.COLUMNS, p)
    line = _line(_evaluate(spec=sp, scores=p), "headroom_count")
    assert line["with_headroom"] == 0 and line["none_has_headroom"] is True
    assert "none has headroom: True" in render(_evaluate(spec=sp, scores=p))



def test_the_oracle_worse_count_reaches_the_gap_rows_and_the_headroom_count(tmp_path):
    """11.1 decision 2: the reference's count of oracle-worse terms on each per-file gap row and each headroom-count
    row, printed in both tables; such a file with no other headroom has none."""
    sp = _spec_with_lines(tmp_path, [{"type": "headroom_count", "reason": "link 2's reading"}])
    rows = read_csv(MS / "expected-scores.csv", scorer.COLUMNS)
    for r in rows:
        if r["level"] == "file":
            r["n_no_headroom"] = r["n_terms"]
            r["n_oracle_worse"] = "2"
    p = tmp_path / "scores.csv"
    write_csv(rows, scorer.COLUMNS, p)
    report = _evaluate(spec=sp, scores=p)
    assert _gap(report)["n_oracle_worse"] == 2 and _gap(report)["all_no_headroom"] is True
    (row,) = _line(report, "headroom_count")["rows"]
    assert row["n_oracle_worse"] == 2 and row["has_headroom"] is False
    md = render(report)
    assert "| no headroom | oracle worse | compared beats reference |" in md
    assert "| terms | no headroom | oracle worse | has headroom |" in md


def test_a_post_hoc_reading_is_labelled_and_never_rendered_as_a_verdict():
    """11.1 decision 5: a post hoc reading carries its label in the report and heads the rendering with it; its
    count is never rendered as the verdict. A report without the label has no `post_hoc`."""
    import jsonschema
    paths = INPUTS
    note = "The fixture re-read under another rule (harness/CHANGELOG.md)."
    report = evaluate(FX / "experiment.yaml", paths["aggregates"], paths["scores"], paths["guards"], paths["grades"],
                      REPO, post_hoc=note)
    assert report["post_hoc"] == note
    jsonschema.Draft202012Validator(json.loads(REPORT_SCHEMA.read_text())).validate(report)
    md = render(report)
    assert md.startswith("# Post hoc reading — mock-experiment\n\n> " + note + "\n")
    assert "**Post hoc reading: pass**" in md and "Verdict" not in md
    assert "post_hoc" not in _evaluate()

ALT = "calibrated@x"      # the fixture's pinned table has role `calibrated`; `x` is the alternative's stem


def _with_alternative(tmp_path, guard_fail=False, drop_seed=None):
    """The mock inputs with every primary-boot `mock-score` score and guard row copied under the alternative
    table's label, a copy of the pinned table with its unwanted rows' cap at 0.2 pinned under `x`, and a cap band
    line; optionally one failing guard on the alternative's oracle run, or one random seed's rows left out."""
    paths = {}
    for name, columns in (("scores", scorer.COLUMNS), ("guards", guards_mod.COLUMNS)):
        rows = read_csv(INPUTS[name], columns)
        extra = [{**r, "table": ALT} for r in rows
                 if r["workload_id"] == "mock-score" and r["boot_default"] == "" and r["condition"] != "fixed"
                 and r["seed"] != drop_seed]
        if name == "scores":
            extra += [{**r, "table": ALT} for r in rows if r["condition"] == "fixed" and r["boot_default"] == ""]
        if guard_fail and name == "guards":
            for r in extra:
                if r["condition"] == "oracle" and r["guard"] == "utilisation_sanity":
                    r.update(result="fail", value="1.200000000000", reason="busy above T_end")
        out = tmp_path / f"{name}.csv"
        write_csv(rows + extra, columns, out)
        paths[name] = out
    table = yaml.safe_load((FIXTURES / "mock-grades" / "driver-table.yaml").read_text())
    for row in table["rows"]:
        if not row["background_wanted"]:
            row["batch_bandwidth_cap"] = 0.2
    alt = tmp_path / "table-x.yaml"
    alt.write_text(yaml.safe_dump(table, sort_keys=False))
    import hashlib
    pin = {"x": {"path": str(alt), "sha256": hashlib.sha256(alt.read_bytes()).hexdigest()}}
    sp = _spec_with_lines(tmp_path, [{"type": "cap_band", "tables": ["x"],
                                      "reasons": {"primary": "the primary", "x": "the floor at 0.2"}}],
                          pins={"driver_table_alternatives": pin})
    return sp, paths


def test_the_cap_band_line_reads_each_table_s_gaps_from_its_own_runs(tmp_path):
    sp, paths = _with_alternative(tmp_path)
    report = evaluate(sp, INPUTS["aggregates"], paths["scores"], paths["guards"], INPUTS["grades"], REPO)
    line = _line(report, "cap_band")
    primary, alt = line["rows"]
    assert primary["table"] == "primary" and primary["met"] == 1 and primary["verdict"] == "pass"
    assert primary["reason"] == "the primary"
    assert alt["table"] == "x" and alt["label"] == ALT and alt["unwanted_cap"] == "0.2"
    assert alt["met"] == 1 and alt["judging"] == 1 and alt["verdict"] == "pass" and alt["reason"] == "the floor at 0.2"
    assert [(r["table"], r["workload_id"]) for r in line["gaps"]] == [("primary", "mock-score"), ("x", "mock-score")]
    assert line["gaps"][0]["gap"] == line["gaps"][1]["gap"] == _gap(report)["gap"]     # identical runs, one gap
    assert report["verdict"] == "pass"
    assert [r["boot_default"] for r in report["gaps"]] == ["", "alt"]                   # the primary's rows alone
    assert any(r["table"] == ALT for r in report["scores"])
    md = render(report)
    assert "## Line: cap_band" in md and "| x | calibrated@x | 0.2 |" in md and "driver_table_alternatives/x" in md


def test_a_failed_guard_on_an_alternative_table_s_run_marks_that_table_s_count_unavailable(tmp_path):
    sp, paths = _with_alternative(tmp_path, guard_fail=True)
    report = evaluate(sp, INPUTS["aggregates"], paths["scores"], paths["guards"], INPUTS["grades"], REPO)
    primary, alt = _line(report, "cap_band")["rows"]
    assert report["verdict"] == "pass" and primary["verdict"] == "pass"                 # the verdict is untouched
    assert alt["available"] is False and alt["verdict"] is None
    assert any(r["result"] == "fail" and r["table"] == ALT and not r["invalidating"] for r in report["guards"])


def test_an_exemption_naming_a_table_exempts_that_table_s_runs_alone(tmp_path):
    sp, paths = _with_alternative(tmp_path, guard_fail=True)
    spec = yaml.safe_load(sp.read_text())
    spec["guard_exemptions"].append({"guard": "utilisation_sanity", "workload": "mock-score", "conditions": ["oracle"],
                                     "tables": ["x"], "reason": "the alternative's oracle run, by construction"})
    sp.write_text(yaml.safe_dump(spec, sort_keys=False))
    report = evaluate(sp, INPUTS["aggregates"], paths["scores"], paths["guards"], INPUTS["grades"], REPO)
    primary, alt = _line(report, "cap_band")["rows"]
    assert alt["available"] is True and alt["verdict"] == "pass"
    (row,) = [r for r in report["guards"] if r["result"] == "fail" and r["table"] == ALT
              and r["guard"] == "utilisation_sanity"]
    assert row["exempt"] is True and row["exemption_reason"] == "the alternative's oracle run, by construction"

    rows = read_csv(paths["guards"], guards_mod.COLUMNS)          # the same failure on the primary's oracle run
    for r in rows:
        if (r["table"] != ALT and r["condition"] == "oracle" and r["boot_default"] == ""
                and r["guard"] == "utilisation_sanity"):
            r.update(result="fail", value="1.200000000000", reason="busy above T_end")
    write_csv(rows, guards_mod.COLUMNS, paths["guards"])
    report = evaluate(sp, INPUTS["aggregates"], paths["scores"], paths["guards"], INPUTS["grades"], REPO)
    assert report["verdict"] == "invalid"                           # the exemption does not reach it
    (row,) = [r for r in report["guards"] if r["result"] == "fail" and r["table"] != ALT
              and r["guard"] == "utilisation_sanity"]
    assert row["exempt"] is False and row["invalidating"] is True


def test_an_alternative_table_s_run_set_must_be_complete(tmp_path):
    sp, paths = _with_alternative(tmp_path, drop_seed="s2")
    with pytest.raises(GateError, match="1 random seed\\(s\\) scored under table 'x'"):
        evaluate(sp, INPUTS["aggregates"], paths["scores"], paths["guards"], INPUTS["grades"], REPO)
