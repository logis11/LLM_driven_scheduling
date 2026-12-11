"""The second RQ0 gate spec's machinery (12.3 spec, decisions 2–5, 11, 13, 17, 18): a spec at its first pin — the
driver table pinned by its path alone — accepted by the lint and refused by the runner and the evaluator; a
judging file whose two rows compose one configuration counting as not meeting g; the table_structure line; the
cost response's shed rules; the diff check against the first pin."""

import hashlib
import json
import pathlib
import subprocess
import sys

import pytest
import yaml

from conftest import FIXTURES, REPO, TOOLS, moved_pins
from harness import drivertable, evaluator, pindiff, runner
from harness.evaluator import (SPEC_SCHEMA, GateError, _shed_errors, at_first_pin, evaluate, label_pair_rows,
                               line_table_structure, lint_spec, load_spec, not_run_line, render, scored_segment,
                               validate_report)
from harness.grader import Segment

FX = FIXTURES / "mock-experiment"
MS = FIXTURES / "mock-scores"
BUILD = FX / "workloads"
SECOND = REPO / "harness" / "experiments" / "rq0-second-gate.yaml"
CORESET = REPO / "dataset" / "build" / "coreset-single"


def _first_pin(tmp_path, mutate=None):
    """The mock fixture's spec at a first pin: its driver table pinned by its path alone."""
    spec = load_spec(FX / "experiment.yaml")
    spec["pins"]["driver_table"] = {"path": "daemon/driver-table/calibrated.yaml"}
    if mutate:
        mutate(spec)
    p = tmp_path / "spec.yaml"
    p.write_text(yaml.safe_dump(spec, sort_keys=False))
    return p


# ------------------------------------------------------------ the first pin

def test_a_driver_table_pinned_by_its_path_alone_lints_clean_at_the_first_pin(tmp_path):
    p = _first_pin(tmp_path)
    assert at_first_pin(load_spec(p))
    assert lint_spec(p, SPEC_SCHEMA, BUILD, REPO) == []
    assert not at_first_pin(load_spec(FX / "experiment.yaml"))


def test_only_the_driver_table_may_be_pinned_by_its_path_alone(tmp_path):
    p = _first_pin(tmp_path, lambda s: s["pins"]["scoring_spec"].pop("sha256"))
    assert any("scoring_spec" in e for e in lint_spec(p, SPEC_SCHEMA, BUILD, REPO))
    q = tmp_path / "q.yaml"
    spec = load_spec(FX / "experiment.yaml")
    spec["pins"]["driver_table"] = {"path": "x.yaml", "version": "1"}
    q.write_text(yaml.safe_dump(spec, sort_keys=False))
    assert lint_spec(q, SPEC_SCHEMA, BUILD, REPO)


def test_the_lint_command_says_the_spec_is_at_its_first_pin(tmp_path):
    proc = subprocess.run([sys.executable, str(TOOLS / "experiment_lint.py"), "--spec", str(_first_pin(tmp_path)),
                           "--build", str(BUILD)], capture_output=True, text=True)
    assert proc.returncode == 0, proc.stdout + proc.stderr
    assert "at its first pin" in proc.stdout and "lint clean" in proc.stdout


def test_the_evaluator_refuses_a_spec_at_its_first_pin(tmp_path):
    with pytest.raises(GateError, match="first pin"):
        evaluate(_first_pin(tmp_path), MS / "expected-aggregates.csv", MS / "expected-scores.csv",
                 FX / "guards.csv", FX / "grades.csv", REPO)


def test_the_runner_refuses_a_spec_at_its_first_pin_before_reading_its_table(tmp_path):
    with pytest.raises(runner.RunError, match="first pin"):
        runner.expand(_first_pin(tmp_path), None, REPO)
    with pytest.raises(runner.RunError, match="first pin"):
        runner.run_experiment(_first_pin(tmp_path), None, REPO)


@pytest.mark.skipif(not CORESET.is_dir(), reason="the compiled core set is not built")
def test_the_committed_second_spec_lints_clean_at_its_final_pin_but_for_the_pins_the_third_bless_moved():
    """The second gate ran (its run record beside it): its scoring spec, dataset and variants pins name the tree
    its run read, which the third bless moved."""
    spec = load_spec(SECOND)
    assert not at_first_pin(spec)
    table = spec["pins"]["driver_table"]
    assert table["path"] == "daemon/driver-table/calibrated.yaml"
    assert table["sha256"] == hashlib.sha256((REPO / table["path"]).read_bytes()).hexdigest()
    assert moved_pins(lint_spec(SECOND, SPEC_SCHEMA, CORESET, REPO)) == {"pins/scoring_spec", "pins/dataset",
                                                                         "pins/variants/all",
                                                                         "pins/guard_spec"}   # guard spec 1.5 (13.5)


def test_the_second_spec_carries_the_first_gates_files_and_criterion():
    first, second = load_spec(REPO / "harness" / "experiments" / "rq0-gate.yaml"), load_spec(SECOND)
    for key in ("conditions", "telemetry", "seed_count", "boot_defaults", "files", "layer1_exclusions"):
        assert first[key] == second[key], key
    crit = dict(second["criterion"])
    assert sorted(crit.pop("label_pairs")) == sorted(first["files"]["judging"])
    assert crit == first["criterion"]
    assert not any(l["type"] == "cap_band" for l in second["reporting_lines"])
    assert "driver_table_alternatives" not in second["pins"]


# ------------------------------------------------------ the table's structure

def _row(mode, wanted, algorithm="MLFQ", cap=0.05, slice_us=10000):
    params = {"MLFQ": {"num_queues": 3, "timeslice_us": slice_us, "timeslice_growth": 2, "boost_interval_us": 100000},
              "EDF": {"residual_timeslice_us": slice_us}}[algorithm]
    return {"mode": mode, "background_wanted": wanted, "batch_bandwidth_cap": cap, "default": algorithm,
            "entries": {algorithm: {"params": params}}}


def _tree(tmp_path, rows, files):
    """A root with a driver table, a scoring spec, a dataset manifest and its compiled files under build/."""
    (tmp_path / "dataset" / "build" / "core").mkdir(parents=True)
    artifacts, terms = {}, {}
    for wid, (segments, file_terms) in files.items():
        body = json.dumps({"ground_truth": [{"t_start": a, "t_end": b, "mode": m,
                                             "attributes": {"background_wanted": w}} for a, b, m, w in segments]})
        (tmp_path / "dataset" / "build" / "core" / f"{wid}.workload.json").write_text(body)
        artifacts[f"core/{wid}.workload.json"] = hashlib.sha256(body.encode()).hexdigest()
        terms[wid] = {"terms": file_terms}
    (tmp_path / "dataset" / "build.manifest.json").write_text(json.dumps({"artifacts": artifacts}))
    (tmp_path / "table.yaml").write_text(yaml.safe_dump({"role": "calibrated", "rows": rows}))
    (tmp_path / "scoring.yaml").write_text(yaml.safe_dump({"files": terms}))
    spec = {"pins": {"driver_table": {"path": "table.yaml"}, "dataset": {"path": "dataset/build.manifest.json"}}}
    return spec, {"root": tmp_path, "scoring_spec_path": tmp_path / "scoring.yaml"}


class _RS:
    def __init__(self, spec, judging):
        self.spec, self.judging = spec, judging


def test_the_table_structure_line_counts_the_rows_composing_each_files_configuration(tmp_path):
    rows = [_row("dev", True, cap=0.5), _row("dev", False), _row("office", False), _row("office", True, cap=0.5),
            _row("gaming", True, "EDF"), _row("gaming", False, "EDF", cap=0.2)]
    whole = {"entity": "e", "metric": "input_latency"}
    late = {"entity": "e", "metric": "input_latency", "window": {"start_us": 60, "end_us": 100}}
    spec, ctx = _tree(tmp_path, rows, {
        "a": ([(0, 100, "dev", False)], [whole]),                              # one segment, no window
        "b": ([(0, 60, "dev", True), (60, 100, "gaming", False)], [late, whole]),  # the windowed term's segment
    })
    line = line_table_structure(_RS(spec, ["a", "b"]), {"reason": "r"}, ctx)
    assert line["distinct_configurations"] == 4 and line["rows_total"] == 6
    assert [(r["workload_id"], r["mode"], r["background_wanted"], r["same_configuration_rows"]) for r in line["rows"]] \
        == [("a", "dev", False, 2), ("b", "gaming", False, 1)]
    assert "4 distinct default configurations" in render(
        {"criterion": {}, "verdict_detail": {"met": 0, "judging": 0, "k": 1, "invalid_runs": []}, "experiment": "x",
         "spec_sha256": "0" * 64, "telemetry": ["focus"], "pins": {}, "statements": [], "gaps": [], "lines": [line],
         "guards": [], "provenance": [], "scores": [], "verdict": "fail"})


def test_the_table_structure_line_refuses_a_file_whose_bytes_are_not_the_pinned_ones(tmp_path):
    spec, ctx = _tree(tmp_path, [_row("dev", False)], {"a": ([(0, 100, "dev", False)], [])})
    (tmp_path / "dataset" / "build" / "core" / "a.workload.json").write_text("{}")
    with pytest.raises(GateError, match="pinned dataset manifest"):
        line_table_structure(_RS(spec, ["a"]), {}, ctx)


def test_the_scored_segment_is_the_one_holding_every_window():
    s1, s2 = Segment(0, 60, "dev", True, None, False), Segment(60, 100, "ml-train", True, None, False)
    w = lambda a, b: {"window": {"start_us": a, "end_us": b}}
    assert scored_segment([s1, s2], [w(60, 100), {}]) is s2
    assert scored_segment([s1], [{}]) is s1
    assert scored_segment([s1, s2], [{}]) is None                     # two segments, no window
    assert scored_segment([s1, s2], [w(0, 100)]) is None               # a window across both


@pytest.mark.skipif(not CORESET.is_dir(), reason="the compiled core set is not built")
def test_on_the_prior_table_the_line_reads_the_first_gates_statement():
    """The first gate's statement `prior-table-structure`: 8 distinct configurations; thirteen rows share MLFQ with
    cap 0.05, the row the nine C7 counterparts' scored segments map to; the other ten files' rows shared by at most
    three."""
    first = load_spec(REPO / "harness" / "experiments" / "rq0-gate.yaml")
    spec = {**first, "pins": {**first["pins"], "dataset": {"path": "dataset/build.manifest.json"}}}
    line = line_table_structure(_RS(spec, first["files"]["judging"]), {},
                                {"root": REPO, "scoring_spec_path": REPO / first["pins"]["scoring_spec"]["path"]})
    assert line["distinct_configurations"] == 8
    nine = {"c7-browsing", "c7-office", "c7-dev", "c7-photo", "c7-video-edit", "c7-compile", "c7-ml-train",
            "c7-render", "c7-transcode"}
    assert {r["workload_id"] for r in line["rows"] if r["same_configuration_rows"] == 13} == nine
    assert max(r["same_configuration_rows"] for r in line["rows"] if r["workload_id"] not in nine) <= 3


def test_the_driver_table_helpers_count_distinct_and_same_configurations():
    table = drivertable.DriverTable(role="calibrated", rows={
        (r["mode"], r["background_wanted"]): r for r in [_row("dev", True), _row("dev", False), _row("x", True, cap=0.3)]})
    assert drivertable.distinct_configurations(table) == 2
    assert drivertable.same_configuration_rows(table, "dev", False) == 2
    assert drivertable.same_configuration_rows(table, "x", True) == 1


# ------------------------------------------- a judging file's two rows (decision 11)

def test_a_pair_whose_two_rows_compose_one_configuration_is_read_off_the_tables_bytes(tmp_path):
    rows = [_row("gaming", True, "EDF"), _row("gaming", False, "EDF"), _row("dev", True, cap=0.5), _row("dev", False)]
    spec, _ = _tree(tmp_path, rows, {"p2a": ([(0, 60, "gaming", True), (60, 100, "gaming", True)], []),
                                     "p2b": ([(0, 60, "gaming", True), (60, 100, "gaming", False)], []),
                                     "c7-dev": ([(0, 100, "dev", False)], []), "c1-dev": ([(0, 100, "dev", True)], [])})
    spec["criterion"] = {"label_pairs": {"p2a": "p2b", "c7-dev": "c1-dev"}}
    assert [(r["workload_id"], r["across"], [(x["mode"], x["background_wanted"]) for x in r["rows"]], r["identical"])
            for r in label_pair_rows(spec, tmp_path)] == [
        ("p2a", "p2b", [("gaming", True), ("gaming", False)], True),
        ("c7-dev", "c1-dev", [("dev", False), ("dev", True)], False)]
    assert label_pair_rows({**spec, "criterion": {}}, tmp_path) == []


def _labelled(tmp_path, identical):
    spec = load_spec(FX / "experiment.yaml")
    spec["criterion"]["label_pairs"] = {"mock-score": "mock-score-b"}
    p = tmp_path / "spec.yaml"
    p.write_text(yaml.safe_dump(spec, sort_keys=False))
    pair = {"workload_id": "mock-score", "across": "mock-score-b", "identical": identical,
            "rows": [{"mode": "dev", "background_wanted": True}, {"mode": "dev", "background_wanted": False}]}
    return p, [pair]


@pytest.mark.parametrize("identical", [True, False])
def test_a_judging_file_whose_two_rows_are_one_configuration_counts_as_not_meeting_g(tmp_path, monkeypatch,
                                                                                    identical):
    p, pairs = _labelled(tmp_path, identical)
    monkeypatch.setattr(evaluator, "label_pair_rows", lambda spec, root: pairs)
    report = evaluate(p, MS / "expected-aggregates.csv", MS / "expected-scores.csv", FX / "guards.csv",
                      FX / "grades.csv", REPO)
    validate_report(report)
    primary = [r for r in report["gaps"] if r["workload_id"] == "mock-score" and r["boot_default"] == ""]
    assert primary and all(r["rows_identical"] is identical for r in primary)
    assert report["verdict_detail"]["label_pairs"] == pairs
    if identical:                         # the mock's one judging file meets g on its gap; its rows override that
        assert report["verdict"] == "fail" and report["verdict_detail"]["met"] == 0
        assert not primary[0]["meets_g"] and "(rows identical)" in render(report)
    else:
        assert report["verdict"] == "pass" and report["verdict_detail"]["met"] == 1
    assert "Label-varying pairs on the pinned driver table" in render(report)


def test_a_criterion_without_label_pairs_writes_no_rows_identical(tmp_path):
    report = evaluate(FX / "experiment.yaml", MS / "expected-aggregates.csv", MS / "expected-scores.csv",
                      FX / "guards.csv", FX / "grades.csv", REPO)
    assert "label_pairs" not in report["verdict_detail"]
    assert not any("rows_identical" in r for r in report["gaps"])


@pytest.mark.skipif(not CORESET.is_dir(), reason="the compiled core set is not built")
def test_the_second_specs_label_pairs_on_the_prior_table_compose_no_one_configuration(tmp_path):
    spec, first = load_spec(SECOND), load_spec(REPO / "harness" / "experiments" / "rq0-gate.yaml")
    on_prior = {**spec, "pins": {**spec["pins"], "driver_table": first["pins"]["driver_table"]}}
    rows = label_pair_rows(on_prior, REPO)
    assert [r["workload_id"] for r in rows] == spec["files"]["judging"]
    assert not any(r["identical"] for r in rows)
    for mutation, words in (({"c7-dev": "c1-office"}, "neither a C2 pair"), ({"c7-dev": "c7-dev"}, "not another"),
                            ({"c2-p1a": "c1-ml-train"}, "not c2-p1a's scored segment")):
        bad = load_spec(SECOND)
        bad["criterion"]["label_pairs"].update(mutation)
        p = tmp_path / "bad.yaml"
        p.write_text(yaml.safe_dump(bad, sort_keys=False, allow_unicode=True))
        assert any(words in e for e in lint_spec(p, SPEC_SCHEMA, CORESET, REPO)), mutation


# ------------------------------------------------------- the cost response

def _shed_spec(**marks):
    lines = [{"type": "sensitivity", "boot_defaults": ["b1", "b2"]},
             {"type": "variant_set", "name": "c1", "axis": "chain_scale", "value": "1.2", "files": {"j": "j@c1"}},
             {"type": "variant_set", "name": "c2", "axis": "chain_scale", "value": "1.4", "files": {"j": "j@c2"}},
             {"type": "variant_set", "name": "s1", "axis": "segment_length", "value": "30s", "files": {"j": "j@s1"}},
             {"type": "trace_replay", "tolerance": 0.1, "files": {"j": "j@r"}}]
    for i, ev in marks.items():
        lines[int(i[1:])]["not_run"] = {"cost_evidence": ev}
    return {"reporting_lines": lines, "boot_defaults": {"primary": "p", "alternatives": ["b1", "b2"]},
            "shed_order": ["chain_scale", "segment_length", "trace_replay", "boot_default"]}


def test_nothing_shed_is_clean_and_an_order_naming_no_line_is_not():
    spec = _shed_spec()
    assert _shed_errors(spec, ["j@c1", "j@c2", "j@s1", "j@r"]) == []
    spec["shed_order"].append("venue_factor")
    assert any("venue_factor" in e for e in _shed_errors(spec, ["j@c1", "j@c2", "j@s1", "j@r"]))


def test_an_axis_shed_whole_and_first_with_its_runs_removed_is_clean():
    assert _shed_errors(_shed_spec(l1="612 runs", l2="612 runs"), ["j@s1", "j@r"]) == []


def test_a_shed_line_whose_runs_are_still_listed_is_refused():
    errs = _shed_errors(_shed_spec(l1="e", l2="e"), ["j@c1", "j@s1", "j@r"])
    assert any("still listed" in e and "j@c1" in e for e in errs)


def test_an_axis_shed_in_part_or_out_of_order_is_refused():
    assert any("in part" in e for e in _shed_errors(_shed_spec(l1="e"), ["j@c2", "j@s1", "j@r"]))
    assert any("not the first" in e for e in _shed_errors(_shed_spec(l3="e"), ["j@c1", "j@c2", "j@r"]))


def test_the_sweep_shed_removes_its_points_from_the_alternatives():
    spec = _shed_spec(l0="e", l1="e", l2="e", l3="e", l4="e")
    assert any("still listed" in e for e in _shed_errors(spec, []))
    spec["boot_defaults"]["alternatives"] = []
    assert _shed_errors(spec, []) == []


def test_a_not_run_line_prints_its_cost_evidence():
    line = {"type": "variant_set", "name": "c1", "axis": "chain_scale", "value": "1.2", "files": {"j": "j@c1"},
            "not_run": {"cost_evidence": "the disk"}}
    out = not_run_line(line)
    assert out["not_run"] is True and out["cost_evidence"] == "the disk" and out["name"] == "c1"


# --------------------------------------------------------------- the diff check

FIRST_TEXT = """\
# header
experiment: x
pins:
  driver_table: {path: t.yaml}   # the table
  simulator: {version: simulator@000000000000}
guard_exemptions:
  - {guard: provenance_share, workload: a, reason: r}
statements:
  - id: s
    text: >
      # not a comment, a block scalar's text
      words
files: {judging: [a], reporting: [], variants: [a@c1, a@r]}
boot_defaults: {primary: p, alternatives: [b1]}
reporting_lines:
  - {type: variant_set, name: c1, axis: chain_scale, value: "1.2", files: {a: a@c1}}
  - {type: trace_replay, tolerance: 0.1, files: {a: a@r}}
"""


def _final(text, *edits):
    for old, new in edits:
        assert old in text
        text = text.replace(old, new)
    return text


def _compare(final_text):
    return pindiff.compare(yaml.safe_load(FIRST_TEXT), yaml.safe_load(final_text), FIRST_TEXT, final_text)


def test_the_final_pins_four_items_are_in_the_list():
    final = _final(FIRST_TEXT,
                   ("{path: t.yaml}", "{path: t.yaml, sha256: " + "a" * 64 + "}"),
                   ("simulator@000000000000", "simulator@111111111111"),
                   ("workload: a, reason: r}\n", "workload: a, reason: r}\n  - {guard: c2_pair, workload: a, "
                                                 "conditions: [oracle], reason: identical by tuning}\n"),
                   ("value: \"1.2\", files: {a: a@c1}}", "value: \"1.2\", files: {a: a@c1}, "
                                                          "not_run: {cost_evidence: the disk}}"),
                   ("variants: [a@c1, a@r]", "variants: [a@r]"))
    changes = _compare(final)
    assert sorted(item for _, item, _ in changes) == [1, 2, 3, 4, 4]
    assert all(item is not None for _, item, _ in changes)


def test_a_change_outside_the_list_is_reported_as_such():
    cases = [("experiment: x", "experiment: y"),                                  # a top-level value
             ("      words", "      other words"),                                # a statement
             ("{path: t.yaml}", "{path: u.yaml, sha256: " + "a" * 64 + "}"),      # the table's path moved
             ("workload: a, reason: r}", "workload: b, reason: r}"),              # a first-pin exemption changed
             ("variants: [a@c1, a@r]", "variants: [a@r]"),                        # a variant removed, no line shed
             ("# the table", "# the calibrated table"),                           # a comment after a value
             ("# header", "# a header")]                                          # a full-line comment
    for old, new in cases:
        changes = _compare(_final(FIRST_TEXT, (old, new)))
        assert changes and any(item is None for _, item, _ in changes), (old, new, changes)


def test_the_comments_skip_a_block_scalars_text_and_read_a_trailing_comment():
    assert pindiff.comments(FIRST_TEXT) == ["# header", "# the table"]
    assert pindiff.comments('a: "x # y"  # z\n') == ["# z"]


def test_the_c2_pair_exemptions_follow_the_tables_bytes(tmp_path):
    rows = [_row("ml-train", True, cap=0.3), _row("indexing", False), _row("gaming", True, "EDF"),
            _row("gaming", False, "EDF")]
    spec, _ = _tree(tmp_path, rows, {"p1a": ([(0, 60, "dev", True), (60, 100, "ml-train", True)], []),
                                     "p1b": ([(0, 60, "dev", True), (60, 100, "indexing", False)], []),
                                     "p2a": ([(0, 60, "gaming", True), (60, 100, "gaming", True)], []),
                                     "p2b": ([(0, 60, "gaming", True), (60, 100, "gaming", False)], [])})
    (tmp_path / "guards.yaml").write_text(yaml.safe_dump({"pairs": [{"a": "p1a", "b": "p1b"}, {"a": "p2a", "b": "p2b"}]}))
    spec["pins"]["guard_spec"] = {"path": "guards.yaml"}
    assert pindiff.c2_pair_exemptions(spec, tmp_path) == {("p1a", "p1b"): False, ("p2a", "p2b"): True}
    first = {"guard_exemptions": []}
    ex = lambda w: {"guard": "c2_pair", "workload": w, "conditions": ["oracle"], "reason": "identical by tuning"}
    assert pindiff.c2_pair_findings(first, {**spec, "guard_exemptions": [ex("p2a"), ex("p2b")]}, tmp_path) == []
    missing = pindiff.c2_pair_findings(first, {**spec, "guard_exemptions": [ex("p2a")]}, tmp_path)
    assert missing and "p2b" in missing[0]
    extra = pindiff.c2_pair_findings(first, {**spec, "guard_exemptions": [ex("p2a"), ex("p2b"), ex("p1a")]}, tmp_path)
    assert extra and "p1a" in extra[0]


def test_the_command_reads_the_first_pin_off_the_commit_that_added_the_spec(tmp_path):
    git = lambda *a: subprocess.run(["git", "-C", str(tmp_path), *a], check=True, capture_output=True, text=True)
    git("init", "-q")
    git("config", "user.email", "t@example.invalid")
    git("config", "user.name", "t")
    spec = tmp_path / "spec.yaml"
    spec.write_text(FIRST_TEXT)
    git("add", "spec.yaml")
    git("commit", "-q", "-m", "first pin")
    cmd = [sys.executable, str(TOOLS / "pin_diff.py"), "--spec", str(spec), "--root", str(tmp_path)]
    proc = subprocess.run(cmd, capture_output=True, text=True)
    assert proc.returncode == 0 and "no difference" in proc.stdout and "still at its first pin" in proc.stdout, \
        proc.stdout + proc.stderr
    spec.write_text(_final(FIRST_TEXT, ("experiment: x", "experiment: y")))
    proc = subprocess.run(cmd, capture_output=True, text=True)
    assert proc.returncode == 1 and "OUTSIDE THE LIST" in proc.stdout
