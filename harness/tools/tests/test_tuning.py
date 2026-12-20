"""The tuning procedure (12.4 spec, decisions 5–25): the committed grid by decisions 8–10's rule, the scoring rule
for a tuning file, a point's quantity over a fixed value of 0, the pick's ties to the floor, the fewest values
moved, the schema default where nothing beats it, the points out of the pick, the boot default out, a program
defect, the identical pair's three cases, the table the daemon's lint accepts, and the tool end to end on the mocks
over the hand fixtures — re-read from its points file to the same bytes, its traces deleted."""

import copy
import json
import pathlib
import shutil
import sys
from fractions import Fraction

import pytest
import yaml

from conftest import REPO, at_tree, moved_pins
from harness import scoring, search, tuning
from harness.runner import Machine, load_machine

PROCEDURE = REPO / "harness" / "experiments" / "calibrated-table-tuning.yaml"
SECOND_GATE = REPO / "harness" / "experiments" / "rq0-second-gate.yaml"
MANIFEST = REPO / "dataset" / "build.tuning-set.manifest.json"
EXAMPLE = REPO / "harness" / "runner.example.yaml"
CORESET = REPO / "dataset" / "build" / "coreset-single"
sys.path.insert(0, str(REPO / "daemon" / "tools"))
pytest.importorskip("drivertable", reason="reads the driver table the merge of exp/cfs-weights removed (14.1); "
                                          "removed or rewritten in 14.11")
from drivertable import config_schema  # noqa: E402
from drivertable.lint import lint_table  # noqa: E402

TABLE_SCHEMA = REPO / "daemon" / "driver-table" / "schema" / "driver-table.schema.json"
FLOORS = tuning.scorer.floors_for()
P99 = {"entity": "editor", "metric": "input_latency", "aggregate": "p99", "direction": "lower", "weight": 1.0}
TURN = {"entity": "build", "metric": "turnaround", "aggregate": "turnaround", "direction": "lower", "weight": 0.5}
BOOT = json.loads((REPO / "harness" / "boot-defaults" / "ostep.json").read_text())

# A grid small enough to read by hand that still holds what the lint requires: every algorithm at both caps, its
# schema default there, and the boot default.
TOY_GRID = {"points": 14, "blocks": [
    {"algorithm": "MLFQ", "cross": {"batch_bandwidth_cap": [None, 0.5], "timeslice_us": [10000, 2000],
                                    "boost_interval_us": [100000], "num_queues": [3], "timeslice_growth": [2]}},
    {"algorithm": "EDF", "cross": {"batch_bandwidth_cap": [None, 0.5], "residual_timeslice_us": [10000, 2000]}},
    {"algorithm": "LOTTERY", "cross": {"timeslice_us": [10000]},
     "with": [{"batch_bandwidth_cap": None, "batch_share": 0.15}, {"batch_bandwidth_cap": None, "batch_share": 0.455},
              {"batch_bandwidth_cap": 0.5, "batch_share": 0.15}, {"batch_bandwidth_cap": 0.5, "batch_share": 0.5}]},
    {"algorithm": "FIFO", "cross": {"batch_bandwidth_cap": [None, 0.5]}}]}
BOOT_ID = "mlfq-s10000-b100000-q3-x2-cnone"


def _procedure():
    return tuning.load_procedure(PROCEDURE)


# ------------------------------------------------------------------ the grid

def _time_axis(field):
    values = {field.lo, field.hi, field.default}
    decade = 1
    while decade <= field.hi:
        values.update(m * decade for m in (1, 2, 5) if field.lo <= m * decade <= field.hi)
        decade *= 10
    return sorted(values)


def _fraction_axis(lo, hi, default=None):
    lo, hi = Fraction(str(lo)), Fraction(str(hi))
    values = {lo + k * (hi - lo) / 4 for k in range(5)}
    if default is not None:
        values.add(Fraction(str(default)))
    return sorted(values)


def test_the_committed_grid_is_decisions_8_to_10s():
    """Decision 9's rule over the config schema's ranges gives every axis; decision 10 the 29 (cap, share) pairs;
    the blocks the 820 points of decision 8's structure."""
    proc = _procedure()
    blocks = proc["grid"]["blocks"]
    mlfq, edf = config_schema.ALGORITHMS["MLFQ"], config_schema.ALGORITHMS["EDF"]
    lottery = config_schema.ALGORITHMS["LOTTERY"]
    slices = _time_axis(mlfq["timeslice_us"])
    assert slices == [500, 1000, 2000, 5000, 10000, 20000, 50000, 100000]
    assert _time_axis(edf["residual_timeslice_us"]) == slices == _time_axis(lottery["timeslice_us"])
    assert blocks[0]["cross"]["timeslice_us"] == slices == blocks[3]["cross"]["residual_timeslice_us"]
    assert blocks[4]["cross"]["timeslice_us"] == slices
    assert blocks[0]["cross"]["boost_interval_us"] == _time_axis(mlfq["boost_interval_us"])
    caps = [None] + [float(x) for x in _fraction_axis(*config_schema.CAP_RANGE)]
    assert caps == [None, 0.05, 0.275, 0.5, 0.725, 0.95]
    for b in (blocks[0], blocks[1], blocks[2], blocks[3], blocks[5]):
        assert b["cross"]["batch_bandwidth_cap"] == caps
    q = mlfq["num_queues"]
    assert sorted(blocks[1]["cross"]["num_queues"] + [q.default]) == list(range(int(q.lo), int(q.hi) + 1))
    g = mlfq["timeslice_growth"]
    powers = [2 ** k for k in range(4) if g.lo <= 2 ** k <= g.hi]
    assert sorted(blocks[2]["cross"]["timeslice_growth"] + [g.default]) == powers == [1, 2, 4, 8]
    share = lottery["batch_share"]
    shares = [float(x) for x in _fraction_axis(share.lo, share.hi, share.default)]
    assert shares == [0.01, 0.15, 0.2325, 0.455, 0.6775, 0.9]
    pairs = []
    for cap in caps:
        if cap is None or cap >= share.hi:
            pairs += [(cap, s) for s in shares]
        else:
            pairs += [(cap, s) for s in shares if s < cap] + [(cap, cap)]
    assert len(pairs) == 29
    assert [(w["batch_bandwidth_cap"], w["batch_share"]) for w in blocks[4]["with"]] == pairs
    points = search.expand_grid(proc["grid"])
    counts = {}
    for p in points:
        counts[p.config["algorithm"]] = counts.get(p.config["algorithm"], 0) + 1
    assert len(points) == 820 and counts == {"MLFQ": 534, "EDF": 48, "LOTTERY": 232, "FIFO": 6}
    assert len({p.key for p in points}) == 820
    assert tuning.grid_errors(proc, BOOT) == []


def test_the_grid_lint_refuses_a_missing_schema_default_or_boot_default():
    proc = copy.deepcopy(_procedure())
    proc["grid"]["blocks"][3]["cross"]["residual_timeslice_us"].remove(10000)
    proc["grid"]["points"] = 814
    assert any("EDF's schema default at cap None is not a point" in e for e in tuning.grid_errors(proc, BOOT))
    proc = copy.deepcopy(_procedure())
    proc["grid"]["blocks"][0]["cross"]["timeslice_us"].remove(10000)
    errors = tuning.grid_errors(proc, BOOT)
    assert any("the boot default is not a point" in e for e in errors)
    assert any("expand to 760 points" in e for e in errors)


def _committed_procedures():
    return sorted(p for p in (REPO / "harness" / "experiments").glob("*.yaml")
                  if tuning.is_tuning_procedure(yaml.safe_load(p.read_text())))


def test_the_committed_procedure_files_are_the_second_and_the_third_gates():
    names = [p.name for p in _committed_procedures()]
    assert "calibrated-table-tuning.yaml" in names
    assert set(names) <= {"calibrated-table-tuning.yaml", "calibrated-table-second-tuning.yaml"}


@pytest.mark.parametrize("path", _committed_procedures(), ids=lambda p: p.stem)
def test_each_committed_procedure_pins_its_own_gate_spec_at_its_first_pin_and_that_specs_files_and_programs(path):
    """Each procedure file is read against the RQ0 gate spec it is tuned for (sub-task 13.6, decision 14): the
    gate spec at the commit it names, holding the pinned bytes; the scoring spec, the guard spec and the two programs
    that spec pins; the reopen condition its longest-wait line names."""
    proc = tuning.load_procedure(path)
    name, pin = tuning.gate_pin(proc)
    assert name == {"calibrated-table-tuning": "second_gate_spec",
                    "calibrated-table-second-tuning": "third_gate_spec"}[proc["tuning"]]
    assert not [e for e in tuning.pin_errors(proc, REPO) if name in e]
    gate = yaml.safe_load(tuning._git_show(REPO, pin["commit"], pin["path"]))
    assert proc["pins"]["simulator"] == gate["pins"]["simulator"] and proc["pins"]["daemon"] == gate["pins"]["daemon"]
    assert proc["pins"]["scoring_spec"] == gate["pins"]["scoring_spec"]
    assert proc["pins"]["guard_spec"] == gate["pins"]["guard_spec"]
    assert proc["record"]["reopen_us"] == next(
        line["reopen_us"] for line in gate["reporting_lines"] if "reopen_us" in line)


def test_the_first_procedure_pins_the_second_gate_spec_at_99b4a259():
    assert tuning.gate_pin(_procedure()) == ("second_gate_spec", _procedure()["pins"]["second_gate_spec"])
    assert _procedure()["pins"]["second_gate_spec"]["commit"] == "99b4a259"


def test_a_procedure_pins_exactly_one_gate_spec():
    proc = copy.deepcopy(_procedure())
    third = dict(proc["pins"]["second_gate_spec"])
    proc["pins"]["third_gate_spec"] = third
    assert any("third_gate_spec" in e or "valid under each of" in e for e in tuning._schema_errors(
        proc, tuning.PROCEDURE_SCHEMA))
    del proc["pins"]["second_gate_spec"]
    assert tuning._schema_errors(proc, tuning.PROCEDURE_SCHEMA) == []
    assert tuning.gate_pin(proc)[0] == "third_gate_spec"
    del proc["pins"]["third_gate_spec"]
    assert tuning._schema_errors(proc, tuning.PROCEDURE_SCHEMA) != []


def test_carried_blocks_are_checked_against_the_earlier_file(tmp_path):
    """Sub-task 13.6, decision 2: a block `carried` names is the earlier file's, its parsed value byte for byte in
    canonical JSON; a block that moved by one value is named."""
    proc = copy.deepcopy(_procedure())
    blocks = ["grid", "reading", "pick", "identical_pair", "table"]
    proc["carried"] = {"path": "harness/experiments/calibrated-table-tuning.yaml", "blocks": blocks}
    assert tuning._schema_errors(proc, tuning.PROCEDURE_SCHEMA) == []
    assert tuning.carried_errors(proc, REPO) == []
    proc["pick"]["out_of_pick"]["longest_wait_us"] = 30000001
    proc["identical_pair"]["sentence"] += " "
    assert tuning.carried_errors(proc, REPO) == [
        "carried: the block 'pick' is not harness/experiments/calibrated-table-tuning.yaml's",
        "carried: the block 'identical_pair' is not harness/experiments/calibrated-table-tuning.yaml's"]
    proc["carried"]["path"] = "harness/experiments/nothing.yaml"
    assert "is not a file" in tuning.carried_errors(proc, REPO)[0]


def test_a_latency_terms_row_and_censored_counts_are_read_beside_its_value():
    """Sub-task 13.6, decision 4: the `count` and `censored_count` aggregates beside a latency term's own key —
    its window and channel included — and none for another term."""
    ident = {"workload_id": "w", "condition": "oracle", "table": "calibrated@x", "seed": "", "boot_default": "",
             "telemetry": "focus"}
    def row(entity, metric, aggregate, value, start="0", end="9"):
        return {**ident, "entity": entity, "metric": metric, "aggregate": aggregate, "cause": "", "channel": "",
                "window_start_us": start, "window_end_us": end, "value": f"{value}.000000000000"}
    rows = [row("editor", "input_latency", "p99", 5000), row("editor", "input_latency", "count", 40),
            row("editor", "input_latency", "censored_count", 3),
            row("editor", "input_latency", "count", 99, "10", "20"),           # another window: not this term's
            row("build", "turnaround", "turnaround", 70, "", "")]
    terms = [dict(P99, window={"start_us": 0, "end_us": 9}), TURN]
    values = search.term_values(rows, terms, "w")
    got = tuning.term_counts(rows, terms, values)
    assert [(g["rows"], g["censored_rows"]) for g in got] == [(40, 3), ("", "")]
    assert [g["value"] for g in got] == [v["value"] for v in values]


@pytest.mark.skipif(not MANIFEST.exists(), reason="the tuning set's manifest absent")
def test_the_committed_procedure_lints_clean_but_for_the_pins_the_third_bless_moved_and_expands_on_its_tuning_set():
    """The tuning run is recorded beside the procedure: its tuning set and scoring spec pins name the tree it read,
    which the third bless moved; at the tree as it stands it expands to the 160 files of its 32 cells."""
    assert moved_pins(tuning.lint_procedure(_procedure(), REPO)) == {"pins/tuning_set", "pins/scoring_spec",
                                                                    "pins/guard_spec"}       # guard spec 1.5 (13.5)
    p = tuning.plan(at_tree(_procedure()), REPO)
    assert len(p.workloads) == 160 and len(p.cells) == 32 and {len(v) for v in p.cells.values()} == {5}
    assert p.boot == BOOT_ID
    assert not p.scored(("idle", True)) and not p.scored(("idle", False))
    assert sum(1 for c in p.cells if p.scored(c)) == 30


def test_moves_count_the_algorithm_the_cap_and_each_parameter():
    c = lambda a, params, cap=None: search.canonical({"algorithm": a, "params": params, "batch_bandwidth_cap": cap})  # noqa: E731
    assert tuning.moves(c("MLFQ", BOOT["params"]), BOOT) == 0
    assert tuning.moves(c("MLFQ", dict(BOOT["params"], timeslice_us=2000), 0.5), BOOT) == 2
    assert tuning.moves(c("EDF", {"residual_timeslice_us": 10000}), BOOT) == 2
    assert tuning.moves(c("LOTTERY", {"timeslice_us": 10000, "batch_share": 0.15}, 0.5), BOOT) == 4
    assert tuning.moves(c("FIFO", {}), BOOT) == 1


def test_a_schema_default_at_a_cap_is_the_mappers_composition():
    assert tuning.schema_default_config("LOTTERY", 0.05)["params"] == {"batch_share": 0.05, "timeslice_us": 10000}
    assert tuning.schema_default_config("LOTTERY", None)["params"]["batch_share"] == 0.15
    assert tuning.schema_default_config("EDF", 0.5) == {"algorithm": "EDF", "batch_bandwidth_cap": 0.5,
                                                         "params": {"residual_timeslice_us": 10000}}


# ------------------------------------------------------------------ the scoring rule

def test_a_tuning_file_takes_its_core_files_terms_verbatim_and_the_idle_cells_none():
    spec = {"files": {"c1-compile": {"terms": [P99, TURN]}, "c7-compile": {"terms": [P99], "base": "c1-compile"}}}
    out = scoring.with_tuning(spec, {"tune-c1-compile-1": "c1-compile", "tune-c7-compile-1": "c7-compile",
                                     "tune-c1-idle-1": "c1-idle"})
    assert out["files"]["tune-c1-compile-1"] == {"terms": [P99, TURN]}
    assert out["files"]["tune-c7-compile-1"] == {"terms": [P99]}
    assert "tune-c1-idle-1" not in out["files"] and spec["files"].keys() == {"c1-compile", "c7-compile"}
    windowed = {"files": {"c1-x": {"terms": [dict(P99, window={"start_us": 0, "end_us": 1})]}}}
    with pytest.raises(ValueError, match="windowed term"):
        scoring.with_tuning(windowed, {"tune-c1-x-1": "c1-x"})


# ------------------------------------------------------------------ the quantity

def _terms(*ts):
    return [{**t, "weight": search.fmt(Fraction(str(t["weight"])))} for t in ts]


def test_a_files_quantity_is_the_searchs_and_a_fixed_zero_is_read_as_its_limit():
    terms = _terms(P99, TURN)
    fixed, values = [Fraction(10000), Fraction(100000)], [Fraction(9000), Fraction(110000)]
    q, out = tuning.file_quantity(terms, fixed, values, FLOORS)
    assert out == [] and q.value == search.quantity(terms, fixed, values, FLOORS)[0]
    miss = _terms({"entity": "game.chain.1", "metric": "job", "aggregate": "miss_rate", "direction": "lower",
                   "weight": 1.0})
    q, out = tuning.file_quantity(miss, [Fraction(0)], [Fraction("0.005")], FLOORS)       # under the floor
    assert out == [] and q.value == 0
    q, out = tuning.file_quantity(miss, [Fraction(0)], [Fraction("0.02")], FLOORS)        # worse by the floor
    assert q is None and out == ["game.chain.1 miss_rate worsened by 0.020000 over a fixed value of 0"]
    higher = _terms({"entity": "hog", "metric": "cpu_delivered", "aggregate": "progress", "direction": "higher",
                     "weight": 1.0})
    q, out = tuning.file_quantity(higher, [Fraction(0)], [Fraction("0.5")], FLOORS)       # better over 0
    assert q.inf is not None and q.rank() > tuning.Q(value=Fraction(10 ** 6)).rank()


# ------------------------------------------------------------------ the pick

def _toy_plan(scored=(("mail", True),), n=5, terms=(P99,)):
    proc = copy.deepcopy(_procedure())
    proc["grid"] = copy.deepcopy(TOY_GRID)
    proc["pick"]["out_of_pick"]["scope"] = "cell"     # the pick's rules over one cell; the widened scope below
    points = search.expand_grid(proc["grid"])
    by_key = {p.key: p for p in points}
    cells = {(m, w): [f"tune-{'c1' if w else 'c7'}-{m}-{i}" for i in range(1, n + 1)]
             for m in config_schema.MODES for w in (True, False)}
    spec = {"files": {wid: {"terms": [dict(t) for t in terms]} for c in scored for wid in cells[c]}}
    caps = tuning.caps_of(points)
    return tuning.Plan(proc=proc, points=points, by_id={p.id: p for p in points}, boot=BOOT_ID,
                       boot_config=search.canonical(BOOT),
                       schema_defaults={(a, c): by_key[search.config_key(tuning.schema_default_config(a, c))].id
                                        for a in config_schema.ALGORITHMS for c in caps},
                       manifest={}, workloads={}, cells=cells, core={}, scoring_spec=spec)


def _points(plan, cell, values, out=None):
    """{wid: {pid: {values, censored, out}}} for one cell: `values` maps a point to its one term's value on every
    file (a number) or per file (a list); the boot default 10,000 µs unless given; `out` maps a point to its failure
    on the first file."""
    files = plan.cells[cell]
    pts = {}
    for p in plan.points:
        v = values.get(p.id, 10000 if p.id == plan.boot else 10500)
        per = v if isinstance(v, list) else [v] * len(files)
        for k, w in enumerate(files):
            reasons = (out or {}).get(p.id, []) if k == 0 else []
            pts.setdefault(w, {})[p.id] = {"values": [Fraction(per[k])], "censored": [0], "out": list(reasons)}
    return pts


def test_a_row_no_point_beats_by_the_floor_is_the_boot_default_whole():
    plan = _toy_plan()
    cell = ("mail", True)
    r = tuning.read_row(plan, cell, _points(plan, cell, {"mlfq-s2000-b100000-q3-x2-cnone": 9200}))
    assert r["point"] == BOOT_ID and not r["moved"] and r["entries"]["MLFQ"]["basis"] == "schema-default"
    # 800 µs better reads 0 under the floor: every point at 0 or below, the boot default the first of the best
    assert r["pick"].best == BOOT_ID and "mlfq-s2000-b100000-q3-x2-cnone" in r["pick"].tied
    assert all(e["basis"] == "schema-default" for e in r["entries"].values())    # the other algorithms at no cap


def test_a_point_better_by_the_floor_moves_the_row_and_the_other_entries_follow_its_cap():
    plan = _toy_plan()
    cell = ("mail", True)
    values = {"edf-s2000-c0.5": 8000, "edf-s10000-c0.5": 8900, "mlfq-s2000-b100000-q3-x2-c0.5": 9000,
              "lottery-s10000-w0.5-c0.5": 9000}   # a floor better than fixed, a floor worse than the best
    r = tuning.read_row(plan, cell, _points(plan, cell, values))
    assert r["moved"] and r["point"] == "edf-s2000-c0.5"
    assert r["pick"].tied == ["edf-s10000-c0.5", "edf-s2000-c0.5"]   # 900 µs apart: tied (grid order), moves equal
    e = r["entries"]
    assert e["EDF"]["default"] and e["EDF"]["basis"] == "tuned"
    assert e["MLFQ"]["point"] == "mlfq-s2000-b100000-q3-x2-c0.5" and e["MLFQ"]["basis"] == "tuned"
    assert e["LOTTERY"]["point"] == "lottery-s10000-w0.5-c0.5" and e["LOTTERY"]["basis"] == "tuned"
    assert e["FIFO"]["point"] == "fifo-c0.5" and e["FIFO"]["basis"] == "schema-default"


def test_among_tied_points_the_fewest_moved_is_picked():
    plan = _toy_plan()
    cell = ("mail", True)
    values = {"edf-s2000-cnone": 8000, "mlfq-s2000-b100000-q3-x2-cnone": 8600}     # 600 µs apart: tied
    r = tuning.read_row(plan, cell, _points(plan, cell, values))
    assert r["pick"].best == "edf-s2000-cnone" and r["point"] == "mlfq-s2000-b100000-q3-x2-cnone"


def test_an_entrys_schema_default_tied_with_its_best_is_the_entry():
    plan = _toy_plan()
    cell = ("mail", True)
    values = {"mlfq-s2000-b100000-q3-x2-cnone": 8000, "edf-s2000-cnone": 9500, "edf-s10000-cnone": 9900}
    r = tuning.read_row(plan, cell, _points(plan, cell, values))
    assert r["point"] == "mlfq-s2000-b100000-q3-x2-cnone"
    assert r["entries"]["EDF"]["point"] == "edf-s10000-cnone" and r["entries"]["EDF"]["basis"] == "schema-default"


def test_a_point_failing_on_one_file_is_out_and_an_algorithm_with_no_survivor_takes_its_schema_default():
    plan = _toy_plan()
    cell = ("mail", True)
    values = {"edf-s2000-cnone": 8000}
    out = {"edf-s2000-cnone": ["starvation_floor: x"], "edf-s10000-cnone": ["starvation_floor: y"]}
    r = tuning.read_row(plan, cell, _points(plan, cell, values, out))
    assert r["point"] == BOOT_ID
    assert [o["point"] for o in r["out"]] == ["edf-s10000-cnone", "edf-s2000-cnone"]
    assert r["out"][0]["failed"] == ["tune-c1-mail-1: starvation_floor: y"]
    assert r["entries"]["EDF"]["basis"] == "schema-default" and len(r["entries"]["EDF"]["failed"]) == 2


def test_the_boot_default_out_stays_the_reference_and_the_row_moves():
    plan = _toy_plan()
    cell = ("mail", True)
    r = tuning.read_row(plan, cell, _points(plan, cell, {"fifo-cnone": 8000},
                                            {BOOT_ID: ["tick_count: the stimulus check"]}))
    assert r["boot_out"] == {"tune-c1-mail-1": ["tick_count: the stimulus check"]}
    assert BOOT_ID not in r["pick"].quantity                  # out of the pick, its values still the reference
    assert r["moved"] and r["point"] == "fifo-cnone" and r["pick"].quantity["fifo-cnone"].value == Fraction(1, 5)


def test_a_failed_determinism_guard_stops_the_reading_as_a_program_defect():
    plan = _toy_plan()
    cell = ("mail", True)
    with pytest.raises(tuning.TuningError, match="program defect"):
        tuning.read_row(plan, cell, _points(plan, cell, {}, {"edf-s2000-cnone": ["determinism: two traces"]}))


def test_the_objective_is_the_mean_over_the_cells_files_and_the_tie_reads_every_file():
    plan = _toy_plan(n=2)
    cell = ("mail", True)
    a, b = "edf-s2000-cnone", "edf-s10000-cnone"
    r = tuning.read_row(plan, cell, _points(plan, cell, {a: [7000, 10000], b: [8000, 9500]}))
    assert r["pick"].quantity[a].value == Fraction(3, 20)      # (0.3 + 0) / 2
    assert r["pick"].quantity[b].value == Fraction(1, 10)      # (0.2 + 0, 500 µs under the floor) / 2
    assert r["pick"].best == a and b not in r["pick"].tied     # a beats b by 1,000 µs on the first file


def _scoped(plan, scope):
    plan.proc["pick"]["out_of_pick"]["scope"] = scope
    return plan


def _widened(plan):
    return _scoped(plan, "every-scored-file")


def test_the_widened_scope_takes_a_point_failing_on_another_scored_cells_file_out_of_every_rows_pick():
    """12.6 spec, decision 2: under `every-scored-file` a guard or wait failure on any scored tuning file takes the
    point out of the row's pick, listed with that file; an unscored cell's files carry no evidence."""
    mail, dev = ("mail", True), ("dev", True)
    best = "edf-s2000-cnone"
    pts = {**_points(_toy_plan(scored=(mail, dev)), mail, {best: 8000}),
           **_points(_toy_plan(scored=(mail, dev)), dev, {}, {best: ["wait_check: steam waited 31000000 µs (run)"]})}
    narrow = tuning.read_row(_scoped(_toy_plan(scored=(mail, dev)), "cell"), mail, pts)
    assert narrow["point"] == best                              # the cell's own files alone: the point is picked
    wide = tuning.read_row(_widened(_toy_plan(scored=(mail, dev))), mail, pts)
    assert wide["point"] == BOOT_ID and best not in wide["pick"].quantity
    assert {"point": best, "failed": ["tune-c1-dev-1: wait_check: steam waited 31000000 µs (run)"]} in wide["out"]
    # the same failure on a file of a cell without a scored term reads nothing
    idle = {**_points(_toy_plan(), mail, {best: 8000}),
            **_points(_toy_plan(scored=(dev,)), dev, {}, {best: ["wait_check: x"]})}
    assert tuning.read_row(_widened(_toy_plan()), mail, idle)["point"] == best


def test_the_widened_scope_refuses_a_points_file_missing_another_scored_cells_point():
    mail, dev = ("mail", True), ("dev", True)
    plan = _widened(_toy_plan(scored=(mail, dev)))
    with pytest.raises(tuning.TuningError, match="absent from the points file"):
        tuning.read_row(plan, mail, _points(plan, mail, {}))


def test_an_unknown_scope_is_refused():
    plan = _toy_plan()
    plan.proc["pick"]["out_of_pick"]["scope"] = "the-judging-files"
    with pytest.raises(tuning.TuningError, match="scope"):
        tuning.read_row(plan, ("mail", True), _points(plan, ("mail", True), {}))


# ------------------------------------------------------------------ the identical pair and the table

def _rows(plan, values=None):
    """Every row read: a scored cell on `values[cell]` (the boot default and the rest of `_points` elsewhere)."""
    return {cell: tuning.read_row(plan, cell, _points(plan, cell, (values or {}).get(cell, {})))
            if plan.scored(cell) else tuning.read_row(plan, cell, {}) for cell in plan.cells}


def test_the_identical_pairs_three_cases():
    plan = _toy_plan(scored=(("mail", True), ("mail", False)))
    t, f = ("mail", True), ("mail", False)
    rows = _rows(plan)
    assert tuning.identical_case(plan, rows[("idle", True)], rows[("idle", False)]) == "no-scored-term"
    assert tuning.identical_case(plan, rows[t], rows[f]) == "no-gain-past-the-floor"
    rows = _rows(plan, {t: {"edf-s2000-cnone": 8000}, f: {"edf-s2000-cnone": 8000}})
    assert tuning.identical_case(plan, rows[t], rows[f]) == "the-same-tuned-point"
    rows = _rows(plan, {t: {"edf-s2000-cnone": 8000}, f: {"fifo-cnone": 8000}})
    assert tuning.identical_case(plan, rows[t], rows[f]) is None
    # both rows at the boot default though another point beats it on a term: the best does not, so the case as
    # restated before the tuning run (12.5 spec, decision 4) — the stop it reached as first stated is gone
    two = _toy_plan(scored=(("mail", True), ("mail", False)), terms=(P99, dict(P99, entity="other")))
    pts = {cell: _points(two, cell, {}) for cell in (("mail", True), ("mail", False))}
    for cell in pts:
        for w in two.cells[cell]:
            for pid, o in pts[cell][w].items():
                o["values"] = o["values"] * 2
            pts[cell][w]["edf-s2000-cnone"]["values"] = [Fraction(8000), Fraction(14000)]
    a, b = (tuning.read_row(two, c, pts[c]) for c in (("mail", True), ("mail", False)))
    assert a["point"] == b["point"] == BOOT_ID and not a["best_beats_boot"] and not b["best_beats_boot"]
    assert any(tuning.beats(pts[("mail", True)][w]["edf-s2000-cnone"]["values"], pts[("mail", True)][w][BOOT_ID]
                            ["values"], two.terms(w), FLOORS) for w in two.cells[("mail", True)])
    assert tuning.identical_case(two, a, b) == "no-gain-past-the-floor"
    # a row whose best beats the boot default moves, so it never sits at the boot default with that flag
    moved = _rows(plan, {t: {"edf-s2000-cnone": 8000}})[t]
    assert moved["moved"] and moved["best_beats_boot"]


def test_a_pair_of_one_scored_row_and_one_without_a_term_is_refused():
    """The three cases cover a pair whose rows are both scored or both not; the tuning set's every mode is one or the
    other (`test_the_committed_procedure_lints_clean_on_its_tuning_set`), and a mixed pair stops the tool."""
    plan = _toy_plan(scored=(("mail", True),))
    rows = _rows(plan)
    assert rows[("mail", True)]["point"] == rows[("mail", False)]["point"] == BOOT_ID
    with pytest.raises(tuning.TuningError, match="none of decision 18's three cases"):
        tuning.identical_case(plan, rows[("mail", True)], rows[("mail", False)])


def test_the_table_carries_the_statement_on_both_rows_and_the_daemons_lint_accepts_it(tmp_path):
    plan = _toy_plan(scored=(("mail", True), ("mail", False), ("dev", True), ("dev", False)))
    moved = {"edf-s2000-c0.5": 8000}
    rows = _rows(plan, {("mail", True): moved, ("dev", True): moved, ("dev", False): moved})
    data = tuning.table_bytes(plan, rows, "0" * 64, "1" * 64)
    doc = yaml.safe_load(data)
    by = {(r["mode"], r["background_wanted"]): r for r in doc["rows"]}
    assert len(doc["rows"]) == 32 and doc["role"] == "calibrated"
    assert by[("idle", True)]["identical_pair"] == by[("idle", False)]["identical_pair"] == "no-scored-term"
    assert "identical_pair" not in by[("mail", True)] and "identical_pair" not in by[("mail", False)]
    assert by[("dev", True)]["identical_pair"] == "the-same-tuned-point"
    assert by[("mail", True)]["default"] == "EDF" and by[("mail", True)]["batch_bandwidth_cap"] == 0.5
    assert by[("mail", True)]["entries"]["EDF"]["basis"] == "tuned"
    assert by[("mail", False)]["entries"]["MLFQ"] == {"params": BOOT["params"], "basis": "schema-default"}
    assert "The attribute showed no effect on this mode on the tuning set: no scored term" in \
        by[("idle", True)]["justification"]
    path = tmp_path / "calibrated.yaml"
    path.write_bytes(data)
    assert lint_table(path, TABLE_SCHEMA) == []
    assert tuning.table_bytes(plan, rows, "0" * 64, "1" * 64) == data


# ------------------------------------------------------------------ end to end on the mocks

def _toy_set(tmp_path):
    """A toy tuning set over the hand-checked mock pipeline: c7-mail's compiled file, renamed, in every one of the
    32 cells, one draw each; the mail cells scored on c7-mail's term, every other cell on c1-idle's (none)."""
    build = tmp_path / "build" / "tuning-set-single"
    build.mkdir(parents=True)
    src = json.loads((CORESET / "c7-mail.workload.json").read_text())
    manifest = {"artifacts": {}, "tuning": {}}
    for mode in config_schema.MODES:
        for wanted in (True, False):
            wid = f"tune-{'c1' if wanted else 'c7'}-{mode}-1"
            doc = dict(src, meta=dict(src["meta"], id=wid))
            data = json.dumps(doc, sort_keys=True, separators=(",", ":")).encode()
            rel = f"tuning-set-single/{wid}.workload.json"
            (tmp_path / "build" / rel).write_bytes(data)
            manifest["artifacts"][rel] = search._sha256(tmp_path / "build" / rel)
            manifest["tuning"][rel] = {"cell": {"mode": mode, "background_wanted": wanted},
                                       "core": "c7-mail" if mode == "mail" else "c1-idle", "draw": 1, "seed": 1}
    path = tmp_path / "build.tuning-set.manifest.json"
    path.write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n")
    proc = at_tree(_procedure())
    proc["grid"] = copy.deepcopy(TOY_GRID)
    proc["pins"]["tuning_set"] = {"path": str(path), "sha256": search._sha256(path)}
    m = load_machine(EXAMPLE, REPO)
    proc["pins"]["simulator"] = {"version": m.simulator.version}
    proc["pins"]["daemon"] = {"version": m.daemon.version}
    proc["record"]["censored_counts"] = True                              # sub-task 13.6, decision 4
    proc_path = tmp_path / "toy-tuning.yaml"
    proc_path.write_text(yaml.safe_dump(proc, sort_keys=False, allow_unicode=True))
    machine = Machine(daemon=m.daemon, simulator=m.simulator, build_dir=m.build_dir,
                      boot_defaults_dir=m.boot_defaults_dir, runs_dir=tmp_path / "runs",
                      cache_dir=tmp_path / "cache")
    return proc_path, machine


@pytest.mark.slow
@pytest.mark.skipif(not (CORESET / "c7-mail.workload.json").exists(), reason="compiled coreset absent")
def test_the_tool_end_to_end_on_the_mocks(tmp_path):
    proc_path, machine = _toy_set(tmp_path)
    smoke = tuning.smoke(proc_path, machine, REPO)
    assert smoke.failed == [] and smoke.smoke["runs"] == 32
    assert smoke.smoke["projection"]["scored_files"] == 2 and smoke.smoke["projection"]["runs"] == 26
    assert all(f["trace_bytes"] > 0 for f in smoke.smoke["files"])
    assert tuning.smoke(proc_path, machine, REPO).reused == 32            # the smoke again: its outcomes read
    files_csv = (smoke.exp_dir / "smoke" / "files.csv").read_text()
    assert "value" not in files_csv.splitlines()[0]                      # no term opened
    result = tuning.tune(proc_path, machine, REPO)
    assert result.failed == [] and result.stopped is None
    exp = result.exp_dir
    assert not list(exp.glob("*/*/trace.jsonl.gz"))                      # decision 24: deleted as the run goes
    assert not list(machine.cache_dir.glob("*/first/trace.jsonl.gz"))
    assert not list(exp.glob("*/*/records.csv.gz"))                      # the records and aggregates with them
    assert not list((machine.cache_dir / "results").iterdir())
    assert len(list(exp.glob("tune-*/*/outcome.json"))) == 32 + 26        # the smoke's 32 rewritten with their terms
    # the 30 unscored files' boot-default outcomes are the smoke's, read under the same stamp (no term either way);
    # the two scored files' boot default runs again with its terms, and the 26 further points run
    assert result.ran == 2 + 26 and result.reused == 30
    record, data = result.record, result.table
    assert record["identical_pairs"]["mail"] == "no-gain-past-the-floor"      # the mocks model no scheduling
    assert record["identical_pairs"]["idle"] == "no-scored-term" and len(record["identical_pairs"]) == 16
    path = tmp_path / "calibrated.yaml"
    path.write_bytes(data)
    assert lint_table(path, TABLE_SCHEMA) == []
    rerun = tuning.tune(proc_path, machine, REPO)                       # a restart reads the kept outcomes
    assert rerun.ran == 0 and rerun.reused == 58 and rerun.table == data
    again, data2 = tuning.read(proc_path, exp, REPO)                    # decision 23: re-read to the same bytes
    assert data2 == data and again["table_sha256"] == record["table_sha256"]
    mail = next(r for r in record["rows"] if r["mode"] == "mail" and r["background_wanted"])
    assert mail["read"] == 14 and len(mail["longest_waits"]) == 1 and mail["spread"] == "0.000000"
    # sub-task 13.6, decision 4: the latency term's rows and censored rows under the boot default and the picked point
    (counts,) = mail["censored_counts"]
    assert counts["workload_id"] == "tune-c1-mail-1" and len(counts["terms"]) == 1
    term = counts["terms"][0]
    assert term["metric"] in ("input_latency", "app_latency") and term["boot"]["rows"] > 0
    assert term["boot"] == term["picked"]                               # the row at the boot default
    assert "censored (boot)" in tuning.render(record)
    assert "censored_counts" not in next(r for r in record["rows"] if r["mode"] == "idle")
    assert tuning.render(record).startswith("# calibrated-table-tuning — the tuning record")
    # 12.5 decision 5: the per-run trace hash list, one line per run, each the trace hash its outcome kept
    import csv
    import gzip
    with open(exp / "runs.sha256.csv", newline="") as f:
        hashes = list(csv.DictReader(f))
    assert len(hashes) == 32 + 26 and list(hashes[0]) == list(tuning.HASH_COLUMNS)
    kept = json.loads((exp / hashes[0]["workload_id"] / f"oracle@{hashes[0]['point']}~focus" / "outcome.json")
                      .read_text())
    assert hashes[0]["trace_sha256"] == kept["trace_sha256"] and hashes[0]["condition"] == "oracle"
    # the committed copies: gzipped, each hash over the uncompressed bytes, the same gzip bytes written twice, and the
    # table re-read from them to the same bytes
    out = tmp_path / "committed"
    shas = tuning.write_committed(record, exp, out)
    assert sorted(shas) == ["points.csv.gz", "record.json.gz", "record.md", "runs.sha256.csv", "waits.csv.gz"]
    assert shas["points.csv.gz"] == tuning._sha256(exp / "points.csv") == record["points_sha256"]
    assert shas["waits.csv.gz"] == tuning._sha256(exp / "waits.csv") == record["waits_sha256"]
    assert json.loads(gzip.decompress((out / "record.json.gz").read_bytes())) == json.loads(
        json.dumps(record, default=str))
    first = (out / "points.csv.gz").read_bytes()
    tuning.write_committed(record, exp, out)
    assert (out / "points.csv.gz").read_bytes() == first
    committed, data3 = tuning.read(proc_path, out, REPO)
    assert data3 == data and committed["points_sha256"] == record["points_sha256"]
    assert committed["waits_sha256"] == record["waits_sha256"]


def test_a_workload_outside_the_manifest_is_refused():
    plan = _toy_plan()
    with pytest.raises(tuning.TuningError, match="not a file of the tuning set's manifest"):
        tuning.refuse_outside(plan, CORESET / "c1-office.workload.json")


def test_a_procedure_whose_record_is_committed_gzipped_is_linted_as_executed(tmp_path):
    """13.3: the committed copy of the tuning record is `record.json.gz` (`tools/tune.py --out-dir`); the experiment
    lint reads a procedure with it beside it as executed, its moved pins notes."""
    sys.path.insert(0, str(REPO / "harness" / "tools"))
    import experiment_lint
    spec = tmp_path / "proc.yaml"
    proc = {"tuning": "proc"}
    assert experiment_lint.run_record(spec, proc) is None
    (tmp_path / "proc").mkdir()
    (tmp_path / "proc" / "record.json.gz").write_bytes(b"")
    assert experiment_lint.run_record(spec, proc) == tmp_path / "proc" / "record.json.gz"
    assert experiment_lint.run_record(REPO / "harness" / "experiments" / "calibrated-table-tuning.yaml",
                                      _procedure()) is not None
