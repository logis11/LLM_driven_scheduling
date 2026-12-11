"""The third RQ0 gate spec's machinery (13.5 spec, decisions 1–6, 10 and 11): the criterion reading a compared
condition that runs once per file — the oracle with the attribute flipped — against the oracle, its two rows the
scored segment's and the same mode's with the attribute flipped; `random` kept as a reporting line read by the second
gate's criterion, on the judging files alone; the new lines. On the mock fixture: `oracle_attribute_flipped`'s runs
are `random` seed s1's rows copied under the new condition."""

import json

import pytest
import yaml

from conftest import FIXTURES, REPO
from harness import aggregates as agg_mod
from harness import evaluator, grader
from harness import guards as guards_mod
from harness import scorer
from harness.evaluator import (SPEC_SCHEMA, GateError, evaluate, flipped_row_pairs, line_first_segment_rows, lint_spec,
                               render, validate_report)
from harness.outputs import read_csv, write_csv
from harness.runner import expand
from test_runner import _machine
from test_second_gate import _row, _RS, _tree

FX = FIXTURES / "mock-experiment"
MS = FIXTURES / "mock-scores"
FLIPPED = "oracle_attribute_flipped"
S1_SCORE, REFERENCE = "1.639359", "2.500000"           # random s1's file score and the oracle's (test_evaluator)
PAIRS = [{"workload_id": "mock-score", "identical": False,
          "rows": [{"mode": "dev", "background_wanted": True}, {"mode": "dev", "background_wanted": False}]}]
LABEL_PAIRS = [{**PAIRS[0], "across": "mock-score-b"}]


def _flipped_rows(rows, seed="s1"):
    """`random` seed `seed`'s rows copied under the flipped condition, which carries no seed."""
    return rows + [{**r, "condition": FLIPPED, "seed": ""} for r in rows
                   if r["condition"] == "random" and r["seed"] == seed]


def _grades(cells):
    rows = read_csv(FX / "grades.csv", grader.COLUMNS)
    blank = {c: "" for c in grader.COLUMNS}
    for axis, truth, predicted, n in cells:
        rows.append({**blank, "condition": FLIPPED, "table": "prior", "telemetry": "names",
                     "pre_committed_miss_excluded": 0, "over_seeds": 0, "level": "confusion", "axis": axis,
                     "truth": truth, "predicted": predicted, "n": n, "n_files": 1, "n_seeds": 1})
    return rows


FLIP_CELLS = [("mode", "dev", "dev", 2), ("mode", "ml-train", "ml-train", 2),
              ("attribute", "true", "false", 2), ("attribute", "false", "true", 2), ("attribute", "true", "true", 0)]

LINES = [
    {"type": "random_reading", "compared": "random", "label_pairs": {"mock-score": "mock-score-b"},
     "reason": "the second gate's reading"},
    {"type": "seed_standard_error"},
    {"type": "random_beats_oracle"},
    {"type": "compared_beats_reference", "reason": "the flipped row beats oracle"},
    {"type": "compared_against_fixed"},
    {"type": "differing_rows_count"},
    {"type": "attribute_flip_check", "condition": FLIPPED},
    {"type": "input_wake_count", "conditions": ["fixed", "oracle", FLIPPED]},
    {"type": "g_band", "gaps": [0.25, 0.5]},
]


def _third(tmp_path, monkeypatch, lines=LINES, mutate=None, scores=None, guards=None, grades=None, pairs=PAIRS):
    """The mock spec as a third gate: the flipped oracle compared, `random` on a reporting line. The row pairs read
    off compiled files the mock lacks are patched in, as the second gate's tests do."""
    spec = yaml.safe_load((FX / "experiment.yaml").read_text())
    spec["conditions"] = ["fixed", "oracle", FLIPPED, "random"]
    spec["criterion"] = {"type": "k_of_n_gap", "k": 1, "g": 0.5, "reference": "oracle", "compared": FLIPPED,
                         "row_pair": "attribute_flipped"}
    spec["reporting_lines"] = list(lines)
    if mutate:
        mutate(spec)
    sp = tmp_path / "third.yaml"
    sp.write_text(yaml.safe_dump(spec, sort_keys=False))
    paths = {}
    for name, columns, rows in (("aggregates", agg_mod.COLUMNS, None), ("scores", scorer.COLUMNS, scores),
                                ("guards", guards_mod.COLUMNS, guards)):
        src = {"aggregates": MS / "expected-aggregates.csv", "scores": MS / "expected-scores.csv",
               "guards": FX / "guards.csv"}[name]
        out = tmp_path / f"{name}.csv"
        write_csv(rows if rows is not None else _flipped_rows(read_csv(src, columns)), columns, out)
        paths[name] = out
    paths["grades"] = tmp_path / "grades.csv"
    write_csv(grades if grades is not None else _grades(FLIP_CELLS), grader.COLUMNS, paths["grades"])
    monkeypatch.setattr(evaluator, "flipped_row_pairs", lambda spec, root: pairs if spec["criterion"].get("row_pair")
                        else [])
    monkeypatch.setattr(evaluator, "label_pair_rows", lambda spec, root, pairs=None: LABEL_PAIRS if pairs else [])
    return sp, paths


def _run(sp, paths):
    return evaluate(sp, paths["aggregates"], paths["scores"], paths["guards"], paths["grades"], REPO)


def _line(report, kind):
    return next(l for l in report["lines"] if l["type"] == kind)


def _primary(report):
    return next(r for r in report["gaps"] if r["workload_id"] == "mock-score" and r["boot_default"] == "")


# ------------------------------------------------------------- the criterion

def test_the_gap_reads_the_flipped_arms_one_run_and_its_rows_off_the_scored_segment(tmp_path, monkeypatch):
    report = _run(*_third(tmp_path, monkeypatch))
    validate_report(report)
    g = _primary(report)
    assert g["compared_scores"] == [{"seed": "", "score": S1_SCORE}] and g["compared_mean"] == S1_SCORE
    assert g["reference_score"] == REFERENCE and g["gap"] == "0.344256" and g["meets_g"] is False
    assert g["rows_identical"] is False
    assert report["criterion"] == {"type": "k_of_n_gap", "k": 1, "g": "0.500000", "reference": "oracle",
                                   "compared": FLIPPED, "row_pair": "attribute_flipped"}
    assert report["verdict"] == "fail" and report["verdict_detail"]["row_pairs"] == PAIRS
    assert "label_pairs" not in report["verdict_detail"]
    md = render(report)
    assert "the same mode's row with the attribute flipped" in md and "| mock-score | (dev, true) | (dev, false) |" in md


def test_a_judging_file_whose_two_rows_are_one_configuration_does_not_meet_g(tmp_path, monkeypatch):
    scores = _flipped_rows(read_csv(MS / "expected-scores.csv", scorer.COLUMNS), seed="s2")     # gap 0.83 ≥ g
    pairs = [{**PAIRS[0], "identical": True}]
    met = _run(*_third(tmp_path, monkeypatch, scores=scores))
    same = _run(*_third(tmp_path, monkeypatch, scores=scores, pairs=pairs))
    assert _primary(met)["meets_g"] is True and met["verdict"] == "pass"
    assert _primary(same)["meets_g"] is False and _primary(same)["rows_identical"] is True
    assert same["verdict"] == "fail"
    count = _line(same, "differing_rows_count")
    assert (count["differing"], count["met_among_differing"], count["k"], count["identical"]) == (0, 0, 1,
                                                                                                 ["mock-score"])
    count = _line(met, "differing_rows_count")
    assert (count["judging"], count["differing"], count["met_among_differing"]) == (1, 1, 1)


def test_the_flipped_arm_is_one_run_per_file_and_a_second_is_a_refusal(tmp_path, monkeypatch):
    rows = read_csv(MS / "expected-scores.csv", scorer.COLUMNS)
    twice = _flipped_rows(rows) + [{**r, "condition": FLIPPED, "seed": "x"} for r in rows
                                   if r["condition"] == "random" and r["seed"] == "s2"]
    with pytest.raises(GateError, match=f"2 {FLIPPED} run\\(s\\) scored"):
        _run(*_third(tmp_path, monkeypatch, scores=twice))


def test_a_failed_guard_on_a_random_run_leaves_the_verdict_and_marks_the_random_line(tmp_path, monkeypatch):
    """13.5 decision 6: the verdict never reads `random`; a failed guard on its run makes its line's gap unavailable."""
    def no_exemption(spec):
        spec["guard_exemptions"] = []
    report = _run(*_third(tmp_path, monkeypatch, mutate=no_exemption))
    assert report["verdict"] == "fail" and report["verdict_detail"]["invalid_runs"] == []
    reading = _line(report, "random_reading")
    assert reading["available"] is False and reading["rows"][0]["available"] is False
    assert [(f["condition"], f["seed"], f["guard"]) for f in reading["failed"]] == [("random", "s2",
                                                                                     "starvation_floor")]


def test_a_failed_guard_on_the_flipped_run_invalidates_the_verdict(tmp_path, monkeypatch):
    guards = _flipped_rows(read_csv(FX / "guards.csv", guards_mod.COLUMNS))
    for r in guards:
        if r["condition"] == FLIPPED and r["guard"] == "determinism":
            r["result"], r["reason"] = "fail", "rerun differs"
    report = _run(*_third(tmp_path, monkeypatch, guards=guards))
    assert report["verdict"] == "invalid"
    assert [(r["condition"], r["guard"]) for r in report["verdict_detail"]["invalid_runs"]] == [(FLIPPED,
                                                                                                "determinism")]


# ------------------------------------------------------------ the random line

def test_the_random_line_reads_the_second_gates_criterion_and_the_seed_lines_read_it(tmp_path, monkeypatch):
    report = _run(*_third(tmp_path, monkeypatch))
    reading = _line(report, "random_reading")
    assert (reading["compared"], reading["n_seeds"], reading["k"], reading["g"]) == ("random", 2, 1, "0.500000")
    assert (reading["met"], reading["judging"], reading["available"]) == (1, 1, True)   # the second gate's mock pass
    (row,) = reading["rows"]
    assert (row["compared_mean"], row["gap"], row["rows_identical"]) == ("1.036346", "0.585462", False)
    assert reading["label_pairs"] == LABEL_PAIRS
    (se,) = _line(report, "seed_standard_error")["rows"]
    assert se["n_seeds"] == 2 and se["compared_mean"] == "1.036346"
    assert _line(report, "random_beats_oracle")["rows"] == [{"workload_id": "mock-score", "flagged": False,
                                                            "gap": "0.585462"}]
    assert "The verdict never reads this line." in render(report)


def test_a_seed_line_without_a_drawing_condition_is_a_refusal(tmp_path, monkeypatch):
    with pytest.raises(GateError, match="neither the criterion's compared condition nor a random_reading line"):
        _run(*_third(tmp_path, monkeypatch, lines=[{"type": "seed_standard_error"}]))


# ------------------------------------------------------------ the new lines

def test_the_flipped_arm_against_fixed_and_against_the_oracle(tmp_path, monkeypatch):
    report = _run(*_third(tmp_path, monkeypatch))
    (row,) = _line(report, "compared_against_fixed")["rows"]
    fixed = next(r for r in read_csv(MS / "expected-scores.csv", scorer.COLUMNS)
                 if r["level"] == "file" and r["condition"] == "fixed" and r["boot_default"] == "")
    assert (row["compared_score"], row["fixed_score"], row["reference_score"]) == (S1_SCORE, fixed["score"],
                                                                                  REFERENCE)
    worse = sum(1 for r in read_csv(MS / "expected-scores.csv", scorer.COLUMNS)
                if r["level"] == "term" and r["condition"] == "random" and r["seed"] == "s1"
                and r["boot_default"] == "" and float(r["improvement_condition"]) < 0)
    assert row["terms_worse_than_fixed"] == worse and row["n_terms"] == 4 and row["reference_improves"] is True
    assert row["compared_below_fixed"] is (float(S1_SCORE) < float(fixed["score"]))
    beats = _line(report, "compared_beats_reference")
    assert beats["rows"] == [{"workload_id": "mock-score", "flagged": False, "gap": "0.344256", "available": True}]
    assert f"| mock-score | {FLIPPED} beats oracle |" not in render(report)        # the header names them
    assert f"{FLIPPED} beats oracle" in render(report)


@pytest.mark.parametrize("cells,holds", [
    (FLIP_CELLS, True),
    (FLIP_CELLS + [("attribute", "false", "false", 1), ("mode", "dev", "dev", 1)], False),   # one attribute right
    (FLIP_CELLS + [("mode", "dev", "ml-train", 1), ("attribute", "true", "false", 1)], False),  # one mode wrong
    ([], False)])                                                                            # no graded query
def test_the_condition_check_reads_every_query_mode_correct_and_attribute_incorrect(tmp_path, monkeypatch, cells,
                                                                                     holds):
    report = _run(*_third(tmp_path, monkeypatch, grades=_grades(cells)))
    check = _line(report, "attribute_flip_check")
    assert check["holds"] is holds and check["condition"] == FLIPPED
    if holds:
        assert (check["queries"], check["mode_correct"], check["attribute_incorrect"]) == (4, 4, 4)


def test_the_input_wake_count_prints_rows_and_censored_counts_per_condition(tmp_path, monkeypatch):
    report = _run(*_third(tmp_path, monkeypatch))
    line = _line(report, "input_wake_count")
    assert line["conditions"] == ["fixed", "oracle", FLIPPED]
    (row,) = line["rows"]
    assert row["entity"] == "editor" and row["metric"] == "ready_wait"
    by = {x["condition"]: x for x in row["by_condition"]}
    assert by["fixed"]["count"] == row["count"]

    def count(condition, seed):
        value = next(x for x in read_csv(MS / "expected-aggregates.csv", agg_mod.COLUMNS)
                     if x["condition"] == condition and x["seed"] == seed and x["boot_default"] == ""
                     and x["entity"] == "editor" and x["metric"] == "ready_wait" and x["aggregate"] == "count"
                     and x["window_start_us"] == "10000" and x["cause"] == "wake" and not x["channel"])["value"]
        return int(float(value))
    assert (by["fixed"]["count"], by["oracle"]["count"], by[FLIPPED]["count"]) == (
        count("fixed", ""), count("oracle", ""), count("random", "s1"))
    assert by["fixed"]["censored"] is None                   # a ready_wait term carries no censored count
    assert "fixed: rows / censored" in render(report)


def test_the_first_segment_rows_line_reads_the_tables_bytes(tmp_path):
    rows = [_row("ml-train", True, cap=0.5), _row("ml-train", False), _row("gaming", True, "EDF"),
            _row("gaming", False, "EDF")]
    spec, ctx = _tree(tmp_path, rows, {
        "p1a": ([(0, 60, "ml-train", True), (60, 100, "ml-train", True)], []),
        "p2a": ([(0, 60, "gaming", True), (60, 100, "gaming", True)], [])})
    line = line_first_segment_rows(_RS(spec, ["p1a", "p2a"]), {"files": ["p1a", "p2a"], "reason": "r"}, ctx)
    assert [(r["workload_id"], r["mode"], r["background_wanted"], r["same_configuration"]) for r in line["rows"]] \
        == [("p1a", "ml-train", True, False), ("p2a", "gaming", True, True)]


def test_the_flipped_row_pairs_are_the_scored_segments_row_and_its_attribute_flipped(tmp_path):
    rows = [_row("dev", True, cap=0.5), _row("dev", False), _row("gaming", True, "EDF"), _row("gaming", False, "EDF")]
    late = {"entity": "e", "metric": "input_latency", "window": {"start_us": 60, "end_us": 100}}
    spec, _ = _tree(tmp_path, rows, {"a": ([(0, 100, "dev", False)], [{"entity": "e", "metric": "input_latency"}]),
                                     "b": ([(0, 60, "dev", True), (60, 100, "gaming", True)], [late])})
    spec["files"] = {"judging": ["a", "b"]}
    spec["pins"]["scoring_spec"] = {"path": "scoring.yaml"}
    spec["criterion"] = {"row_pair": "attribute_flipped"}
    assert [(r["workload_id"], [(x["mode"], x["background_wanted"]) for x in r["rows"]], r["identical"])
            for r in flipped_row_pairs(spec, tmp_path)] == [
        ("a", [("dev", False), ("dev", True)], False), ("b", [("gaming", True), ("gaming", False)], True)]
    assert flipped_row_pairs({**spec, "criterion": {}}, tmp_path) == []


# ------------------------------------------------------------ lint and runner

def _lint(tmp_path, mutate):
    spec = yaml.safe_load((FX / "experiment.yaml").read_text())
    spec["conditions"] = ["fixed", "oracle", FLIPPED, "random"]
    spec["criterion"] = {"type": "k_of_n_gap", "k": 1, "g": 0.5, "reference": "oracle", "compared": FLIPPED}
    mutate(spec)
    p = tmp_path / "lint.yaml"
    p.write_text(yaml.safe_dump(spec, sort_keys=False))
    return lint_spec(p, SPEC_SCHEMA, FX / "workloads", REPO)


def test_the_lint_reads_the_seed_statistic_by_whether_the_compared_condition_draws(tmp_path):
    assert not any("seed_statistic" in e for e in _lint(tmp_path, lambda s: None))
    assert any("does not draw: no seed_statistic belongs" in e
               for e in _lint(tmp_path, lambda s: s["criterion"].update(seed_statistic="mean")))
    assert any("draws: the criterion names its seed_statistic" in e
               for e in _lint(tmp_path, lambda s: s["criterion"].update(compared="random")))


def test_the_lint_refuses_both_row_readings_and_a_random_line_on_the_criterions_condition(tmp_path):
    both = _lint(tmp_path, lambda s: s["criterion"].update(row_pair="attribute_flipped",
                                                           label_pairs={"mock-score": "mock-score"}))
    assert any("both label_pairs and row_pair" in e for e in both)

    def on_compared(spec):
        spec["criterion"].update(compared="random", seed_statistic="mean")
        spec["reporting_lines"] = [{"type": "random_reading", "compared": "random",
                                    "label_pairs": {"mock-score": "mock-score"}}]
    assert any("is read by the criterion" in e for e in _lint(tmp_path, on_compared))

    def bad_wake(spec):
        spec["reporting_lines"] = [{"type": "input_wake_count", "conditions": ["random"], "variants": ["x@y"]}]
    errors = _lint(tmp_path, bad_wake)
    assert any("'random' is not one of the experiment's conditions that run once per file" in e for e in errors)
    assert any("'x@y' is not a listed variant file" in e for e in errors)


def test_the_runner_runs_the_random_lines_condition_on_the_judging_files_alone(tmp_path):
    spec = yaml.safe_load((FX / "experiment.yaml").read_text())
    spec["conditions"] = ["fixed", "oracle", FLIPPED, "random"]
    spec["criterion"] = {"type": "k_of_n_gap", "k": 1, "g": 0.5, "reference": "oracle", "compared": FLIPPED}
    spec["files"]["reporting"] = ["mock-other"]
    spec["reporting_lines"] = [{"type": "random_reading", "compared": "random",
                                "label_pairs": {"mock-score": "mock-score"}}]
    p = tmp_path / "third.yaml"
    p.write_text(yaml.safe_dump(spec, sort_keys=False))
    runs = expand(p, _machine(tmp_path), REPO)
    assert sorted((r.workload_id, r.condition, r.seed, r.boot_default) for r in runs) == [
        ("mock-other", "fixed", "", ""), ("mock-other", "fixed", "", "alt"), ("mock-other", "oracle", "", ""),
        ("mock-other", FLIPPED, "", ""),
        ("mock-score", "fixed", "", ""), ("mock-score", "fixed", "", "alt"), ("mock-score", "oracle", "", ""),
        ("mock-score", FLIPPED, "", ""), ("mock-score", "random", "1", ""), ("mock-score", "random", "2", "")]
