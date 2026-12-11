"""The mock daemon (8.5 spec, decisions 13–16, 19): the visible projection and
the telemetry rules of data-contracts §5, `fixed` / `oracle` /
`oracle_attribute_flipped` / `random`
through the prior table, contract-valid schedules and logs, and the counts
pinned to the 8.4 spec's measured facts."""

import copy
import json
import subprocess
import sys

import pytest

from conftest import REPO, TOOLS
from harness.grader import Run, covering, grade_log, read_driver_table, read_ground_truth
from harness.reader import read_config_schedule, read_recognition_log
from mocks import daemon
from mocks.daemon import MockDaemonError

BUILD = REPO / "dataset" / "build" / "coreset-single"
PRIOR = REPO / "daemon" / "driver-table" / "prior.yaml"
BOOT = REPO / "harness" / "boot-defaults" / "ostep.json"
SCRIPT = TOOLS / "tests" / "mocks" / "mock_daemon.py"

needs_build = pytest.mark.skipif(not BUILD.exists(), reason="compiled coreset absent")


def _arrive(tid, name, t, depart=None, spawn=None):
    ev = {"op": "arrive", "t": t, "id": tid, "name": name, "declared_class": "normal",
          "program": [{"op": "RUN", "us": 10}, {"op": "EXIT"}]}
    if depart is not None:
        ev["depart"] = depart
        ev["program"] = [{"op": "WAIT", "channel": f"input:{tid}"}, {"op": "RUN", "us": 10}]
    if spawn is not None:
        ev["spawn_table"] = spawn
        ev["fork_cap"] = 2
    return ev


HAND = {
    "meta": {"id": "hand"},
    "ground_truth": [
        {"t_start": 0, "t_end": 300, "mode": "dev", "attributes": {"background_wanted": True}},
        {"t_start": 300, "t_end": 600, "mode": "ml-train",
         "attributes": {"background_wanted": False, "pre_committed_miss": True}},
        {"t_start": 600, "t_end": 1000, "mode": "ambiguous", "attributes": {"dual_active": True}},
    ],
    "events": [
        _arrive("editor", "code", 0, depart=1000),
        _arrive("chrome1", "chrome", 0, depart=600),
        _arrive("chrome2", "chrome", 0, depart=1000),
        _arrive("train", "python3", 300),
        _arrive("chrome3", "chrome", 300, depart=1000),
        _arrive("chrome4", "chrome", 600, depart=1000),           # replaces chrome1: no set change
        _arrive("build", "make", 800, spawn=[
            {"id": f"build.c{i}", "name": "cc1", "declared_class": "normal",
             "program": [{"op": "RUN", "us": 3}, {"op": "EXIT"}]} for i in range(3)]),
        {"op": "wake", "t": 50, "channel": "input:editor", "target": "editor"},
    ],
}


@pytest.fixture(scope="module")
def table():
    return read_driver_table(PRIOR)


@pytest.fixture(scope="module")
def boot():
    return json.loads(BOOT.read_text())


# ------------------------------------------------------- projection (§4, 3b)

def test_projection_is_one_entry_per_task_with_children_folded_by_name():
    proj = daemon.projection(HAND)
    assert proj["workload_id"] == "hand"
    by_id = {(t["name"], t["t_arrive"], t.get("t_depart")) for t in proj["tasks"]}
    assert ("chrome", 0, 600) in by_id and ("chrome", 0, 1000) in by_id      # never folded
    make = next(t for t in proj["tasks"] if t["name"] == "make")
    assert make == {"name": "make", "declared_class": "normal", "t_arrive": 800,
                    "children": [{"name": "cc1", "declared_class": "normal", "count": 3}]}
    assert all(set(t) <= {"name", "declared_class", "t_arrive", "t_depart", "children", "focus"} for t in proj["tasks"])
    assert all(t["declared_class"] == "normal" for t in proj["tasks"])          # contract 3b: shown per task


def test_projection_folds_children_by_name_and_class():
    """data-contracts §4 (2026-10-09): the class rides on every task and on each folded child group."""
    doc = {"meta": {"id": "x"}, "ground_truth": [], "events": [
        {"op": "arrive", "t": 0, "id": "idx", "name": "tracker-miner-f", "declared_class": "idle",
         "program": [{"op": "RUN", "us": 1}, {"op": "EXIT"}]},
        {"op": "arrive", "t": 0, "id": "b", "name": "make", "declared_class": "normal", "fork_cap": 2,
         "program": [{"op": "RUN", "us": 1}, {"op": "FORK"}, {"op": "FORK"}, {"op": "EXIT"}],
         "spawn_table": [
             {"id": "b.1", "name": "cc1", "declared_class": "normal", "program": [{"op": "RUN", "us": 1}, {"op": "EXIT"}]},
             {"id": "b.2", "name": "cc1", "declared_class": "idle", "program": [{"op": "RUN", "us": 1}, {"op": "EXIT"}]}]}]}
    proj = daemon.projection(doc)
    assert proj["tasks"][0] == {"name": "tracker-miner-f", "declared_class": "idle", "t_arrive": 0}
    assert proj["tasks"][1]["children"] == [{"name": "cc1", "declared_class": "idle", "count": 1},
                                            {"name": "cc1", "declared_class": "normal", "count": 1}]


def test_projection_carries_each_tasks_focus_intervals():
    """data-contracts §4 (2026-10-11, 9.17): a task the focus track names shows its pinned intervals."""
    doc = copy.deepcopy(HAND)
    doc["focus"] = [{"t_start": 0, "t_end": 300, "task": "editor"}, {"t_start": 300, "t_end": 600, "task": "chrome1"},
                    {"t_start": 600, "t_end": 1000, "task": "editor"}]
    proj = daemon.projection(doc)
    editor = next(t for t in proj["tasks"] if t["name"] == "code")
    assert editor["focus"] == [{"t_start": 0, "t_end": 300}, {"t_start": 600, "t_end": 1000}]
    chrome1 = next(t for t in proj["tasks"] if t["name"] == "chrome" and t["t_depart"] == 600)
    assert chrome1["focus"] == [{"t_start": 300, "t_end": 600}]
    assert all("focus" not in t for t in proj["tasks"] if t["name"] not in ("code", "chrome"))


# ---------------------------------------------------------- snapshots (§5)

def test_snapshots_follow_the_five_telemetry_rules():
    snaps = daemon.snapshots(daemon.projection(HAND))
    assert all(s["focus"] is None for s in snaps)                 # rule 6: no window holds the focus
    assert [s["t_us"] for s in snaps] == [0, 300, 800, 1000]      # 600: unchanged multiset; 50: a wake
    assert snaps[0]["processes"] == [{"name": "chrome", "count": 2}, {"name": "code", "count": 1}]
    assert snaps[1]["processes"] == [{"name": "chrome", "count": 3}, {"name": "code", "count": 1},
                                     {"name": "python3", "count": 1}]        # one snapshot for two events
    assert snaps[2]["processes"] == [{"name": "cc1", "count": 3}, {"name": "chrome", "count": 3},
                                     {"name": "code", "count": 1}, {"name": "make", "count": 1},
                                     {"name": "python3", "count": 1}]        # children with their parent
    assert snaps[3]["processes"] == [{"name": "cc1", "count": 3}, {"name": "make", "count": 1},
                                     {"name": "python3", "count": 1}]        # terminal: finite tasks stay


FOCUSED = copy.deepcopy(HAND)
FOCUSED["focus"] = [{"t_start": 0, "t_end": 100, "task": "editor"},        # the editor, then
                    {"t_start": 100, "t_end": 300, "task": "chrome1"},     # a chrome window: a focus-only change
                    {"t_start": 300, "t_end": 600, "task": "chrome2"},     # another chrome: the same name
                    {"t_start": 600, "t_end": 1000, "task": "editor"}]     # back to the editor, with chrome1 gone


def test_rule_six_a_focus_change_is_a_set_change_and_the_holder_is_a_name():
    """9.17 spec, decisions 2 and 6: the set is the multiset with the holder's name. 100: a focus-only change
    emits; 300: a move between two chromes changes nothing beyond the arrivals at that instant; 600: chrome1
    departs and the editor takes the focus — one snapshot."""
    snaps = daemon.snapshots(daemon.projection(FOCUSED))
    assert [(s["t_us"], s["focus"]) for s in snaps] == [(0, "code"), (100, "chrome"), (300, "chrome"),
                                                        (600, "code"), (800, "code"), (1000, None)]
    assert snaps[1]["processes"] == snaps[0]["processes"]           # the multiset did not change at 100


def test_the_names_shape_keeps_the_query_points_and_hides_the_holder():
    """9.17 spec, decision 6: under `names` the same instants query, the snapshot without the field — at a
    focus-only change byte-identical to the one before it."""
    focus = daemon.snapshots(daemon.projection(FOCUSED), "focus")
    names = daemon.snapshots(daemon.projection(FOCUSED), "names")
    assert [s["t_us"] for s in names] == [s["t_us"] for s in focus]
    assert all("focus" not in s for s in names)
    assert names[1] == {**names[0], "t_us": 100}
    assert [{k: v for k, v in s.items() if k != "focus"} for s in focus] == names
    with pytest.raises(MockDaemonError):
        daemon.snapshots(daemon.projection(FOCUSED), "everything")


def test_the_log_names_the_shape_shown(table, boot):
    for shape in ("focus", "names"):
        _schedule, log = daemon.run(FOCUSED, "oracle", table, boot, telemetry=shape)
        assert log["telemetry"] == shape
        assert all(("focus" in q["telemetry"]) == (shape == "focus") for q in log["queries"])
    with pytest.raises(MockDaemonError):
        daemon.run(FOCUSED, "oracle", table, boot, telemetry="everything")


def test_a_child_process_is_counted_under_its_parent_and_an_operations_arrives_with_it():
    """13.3 D41, as the daemon reads it: a child process folded by name and class under the entry it names, entering
    with it; an operation's process from the operation's start, with no departure."""
    doc = {"meta": {"id": "launch"}, "ground_truth": [], "events": [],
           "focus": [{"t_start": 5_000_000, "t_end": 20_000_000, "process": "w:soffice.bin#0"}],
           "processes": [{"id": "w:sh#0", "name": "sh", "declared_class": "normal", "parent": "w:soffice.bin#0"},
                         {"id": "w:sh#1", "name": "sh", "declared_class": "normal", "parent": "w:soffice.bin#0"},
                         {"id": "w:soffice.bin#0", "name": "soffice.bin", "declared_class": "normal",
                          "t_arrive": 5_000_000, "t_depart": 20_000_000},
                         {"id": "w:render#0", "name": "render", "declared_class": "normal", "t_arrive": 12_000_000}]}
    proj = daemon.projection(doc)
    assert proj["tasks"][0]["children"] == [{"name": "sh", "declared_class": "normal", "count": 2}]
    snaps = daemon.snapshots(proj)
    assert [(s["t_us"], s["processes"]) for s in snaps] == [
        (5_000_000, [{"name": "sh", "count": 2}, {"name": "soffice.bin", "count": 1}]),
        (12_000_000, [{"name": "render", "count": 1}, {"name": "sh", "count": 2}, {"name": "soffice.bin", "count": 1}]),
        (20_000_000, [{"name": "render", "count": 1}, {"name": "sh", "count": 2}])]


@needs_build
def test_c1_compile_opens_with_the_editor_then_the_whole_build():
    """The rebuilt c1-compile (9.10 D141, 9.6 D19): the editor at 0, its 15 processes one entry each (13.3 D9), then at
    2 s `make` with its 2,908 object jobs, six members each, folded by name; the terminal snapshot at the file's end,
    1,717 s (13.3 D40; rule 4), with the editor gone and the finite build still present."""
    doc = json.loads((BUILD / "c1-compile.workload.json").read_text())
    snaps = daemon.snapshots(daemon.projection(doc))
    editor = sum(1 for p in doc["processes"] if p["name"] == "code")
    assert editor == 15
    assert snaps[0] == {"t_us": 0, "processes": [{"name": "code", "count": editor}], "focus": "code"}
    members = [{"name": n, "count": 2908} for n in ("as", "cc1")] + [{"name": "code", "count": editor}] + \
              [{"name": n, "count": 2908} for n in ("fixdep", "gcc")] + [{"name": "make", "count": 1}] + \
              [{"name": n, "count": 2908} for n in ("rm", "sh")]
    assert snaps[1] == {"t_us": 2000000, "processes": members, "focus": "code"}  # the editor keeps the focus (9.17)
    assert snaps[2]["t_us"] == 1717000000 and snaps[2]["focus"] is None and len(snaps) == 3   # rule 4


# -------------------------------------------------------------- conditions

def _valid(schedule, log, tmp_path):
    """Round-trip through the frozen readers."""
    sp, lp = tmp_path / "s.json", tmp_path / "l.json"
    sp.write_text(json.dumps(schedule))
    lp.write_text(json.dumps(log))
    return read_config_schedule(sp), read_recognition_log(lp)


def test_fixed_is_the_boot_entry_alone_and_an_empty_log(table, boot, tmp_path):
    schedule, log = daemon.run(HAND, "fixed", table, boot)
    assert schedule == {"workload_id": "hand", "condition": "fixed",
                        "schedule": [{"t_us": 0, "config": boot, "provenance": "fallback"}]}
    assert log == {"workload_id": "hand", "condition": "fixed", "seed": None, "telemetry": "focus", "queries": []}
    s, l = _valid(schedule, log, tmp_path)
    assert len(s.entries) == 1 and l.queries == []


def test_oracle_reads_the_segment_and_composes_the_rows_default(table, boot, tmp_path):
    schedule, log = daemon.run(HAND, "oracle", table, boot)
    s, l = _valid(schedule, log, tmp_path)
    assert [q.t_set_change for q in l.queries] == [0, 300, 800, 1000]
    assert [q.latency_us for q in l.queries] == [0, 0, 0, 0]
    assert log["seed"] is None
    q0, q1 = log["queries"][0], log["queries"][1]
    assert q0["proposal"] == {"system": {"mode": "dev", "background_wanted": True}}
    assert q0["validation"] == "unmodified"
    assert q0["telemetry"] == daemon.snapshots(daemon.projection(HAND))[0]
    assert q0["source"]["segment"] == HAND["ground_truth"][0]
    assert q1["proposal"] == {"system": {"mode": "ml-train", "background_wanted": False}}
    row = table.row("ml-train", False)
    e1 = schedule["schedule"][2]
    assert e1["t_us"] == 300 and e1["provenance"] == "unmodified"
    assert e1["config"] == {"algorithm": row["default"],
                            "params": row["entries"][row["default"]]["params"],
                            "batch_bandwidth_cap": row["batch_bandwidth_cap"]}
    assert schedule["schedule"][0] == {"t_us": 0, "config": boot, "provenance": "fallback"}
    assert schedule["schedule"][1]["t_us"] == 0                             # beside the boot entry


def test_oracle_falls_back_on_ambiguous_and_terminal_points(table, boot):
    schedule, log = daemon.run(HAND, "oracle", table, boot)
    for q, entry in zip(log["queries"][2:], schedule["schedule"][3:]):
        assert q["proposal"] is None and q["validation"] == "fallback"
        assert entry["provenance"] == "fallback" and entry["config"] == boot
    assert log["queries"][2]["source"]["segment"]["mode"] == "ambiguous"
    assert log["queries"][3]["source"]["segment"] is None


def test_the_flipped_oracle_holds_the_mode_and_negates_the_attribute(table, boot, tmp_path):
    """13.5 decisions 1, 2 and 7: the oracle's query points, sources and fallbacks, each answer the ground
    truth's mode with `background_wanted` negated, composed from that row."""
    oracle, olog = daemon.run(HAND, "oracle", table, boot)
    flipped, flog = daemon.run(HAND, "oracle_attribute_flipped", table, boot)
    _valid(flipped, flog, tmp_path)
    assert flog["seed"] is None and flog["condition"] == "oracle_attribute_flipped"
    assert [e["t_us"] for e in flipped["schedule"]] == [e["t_us"] for e in oracle["schedule"]]
    assert [q["source"] for q in flog["queries"]] == [q["source"] for q in olog["queries"]]
    assert flog["queries"][0]["proposal"] == {"system": {"mode": "dev", "background_wanted": False}}
    assert flog["queries"][1]["proposal"] == {"system": {"mode": "ml-train", "background_wanted": True}}
    row = table.row("ml-train", True)
    assert flipped["schedule"][2]["config"] == {"algorithm": row["default"],
                                                "params": row["entries"][row["default"]]["params"],
                                                "batch_bandwidth_cap": row["batch_bandwidth_cap"]}
    for q, entry in zip(flog["queries"][2:], flipped["schedule"][3:]):     # ambiguous, terminal
        assert q["proposal"] is None and q["validation"] == "fallback"
        assert entry["provenance"] == "fallback" and entry["config"] == boot


def test_validation_sequence_mirrors_provenance_minus_boot(table, boot):
    for condition, seed in (("oracle", None), ("oracle_attribute_flipped", None), ("random", 3)):
        schedule, log = daemon.run(HAND, condition, table, boot, seed=seed)
        assert ([q["validation"] for q in log["queries"]]
                == [e["provenance"] for e in schedule["schedule"][1:]])
        assert ([q["t_set_change"] for q in log["queries"]]
                == [e["t_us"] for e in schedule["schedule"][1:]])


def test_random_draws_uniformly_over_the_sorted_rows_from_the_seed(table, boot, tmp_path):
    a, log_a = daemon.run(HAND, "random", table, boot, seed=11)
    b, log_b = daemon.run(HAND, "random", table, boot, seed=11)
    c, log_c = daemon.run(HAND, "random", table, boot, seed=12)
    assert (a, log_a) == (b, log_b)
    assert log_a != log_c
    assert log_a["seed"] == 11
    _valid(a, log_a, tmp_path)
    ordered = sorted(table.rows)
    for q in log_a["queries"]:
        draw = q["source"]["draw"]
        assert 0 <= draw < 32
        mode, wanted = ordered[draw]
        assert q["proposal"] == {"system": {"mode": mode, "background_wanted": wanted}}
        assert q["validation"] == "unmodified" and q["latency_us"] == 0
    # every point draws, the terminal one included: the daemon cannot know it is the end
    assert len(log_a["queries"]) == 4 and len(a["schedule"]) == 5


def test_other_conditions_and_wrong_seed_pairings_are_refused(table, boot):
    with pytest.raises(MockDaemonError, match="shipped_catalogue"):
        daemon.run(HAND, "shipped_catalogue", table, boot)
    with pytest.raises(MockDaemonError, match="seed"):
        daemon.run(HAND, "random", table, boot)
    with pytest.raises(MockDaemonError, match="seed"):
        daemon.run(HAND, "oracle", table, boot, seed=1)
    with pytest.raises(MockDaemonError, match="seed"):
        daemon.run(HAND, "fixed", table, boot, seed=1)
    with pytest.raises(MockDaemonError, match="seed"):
        daemon.run(HAND, "oracle_attribute_flipped", table, boot, seed=1)


# --------------------------------------------- the 8.4 measured facts (dec. 19)

@needs_build
@pytest.mark.coreset_wide
def test_oracle_over_the_coreset_reproduces_the_measured_graded_set(table, boot, tmp_path):
    files = sorted(p for p in BUILD.glob("*.workload.json") if "@" not in p.name)   # the variants (9.14 D8) aside
    assert len(files) == 51                                     # the blessed set of 2026-10-09 (9.13 D7)
    points = terminal = ambiguous = 0
    graded, graded_files, miss, headline, headline_files = 0, set(), 0, 0, set()
    for path in files:
        doc = json.loads(path.read_text())
        schedule, log = daemon.run(doc, "oracle", table, boot)
        segments = read_ground_truth(path)
        for q in log["queries"]:
            points += 1
            seg = covering(segments, q["t_set_change"])
            if seg is None:
                terminal += 1
            elif seg.mode == "ambiguous":
                ambiguous += 1
        lp = tmp_path / f"{doc['meta']['id']}.json"
        lp.write_text(json.dumps(log))
        wid = doc["meta"]["id"]
        del doc, schedule                                         # 9.21 D12: one file's objects at a time
        rows, messages = grade_log(Run(wid, "oracle", "prior", "", "", lp, path, PRIOR))
        assert messages == [], messages                              # the oracle is perfect where graded
        for r in rows:
            if r["metric"] != "mode_correct":
                continue
            graded += 1
            graded_files.add(wid)
            if r["pre_committed_miss"]:
                miss += 1
            else:
                headline += 1
                headline_files.add(wid)
    # re-measured on the 2026-10-12 blessed set (9.20): 51 files, one terminal snapshot each; c6-dual's
    # nineteen ambiguous query points — its two set changes and the seventeen focus moves of its alternation
    # (rule 6), the only focus-only query points in the set, every other focus move coinciding with an arrival;
    # 77 graded points over 50 files, nine in pre-committed-miss segments — c6-alias's one point joined them
    # when c5-t3 became the name-collision alias (9.20 decision 8), c6-fold's 30 s point and c6-spoof's 20 s
    # point when their limit segments were marked (9.23 D1, D2); 68 headline points over 44 files, both files
    # keeping their 0 s point (the 2026-10-12 set: 77/50/7 and 70/44; the 2026-10-11 set: 77/50/6 and 71/45;
    # the 2026-10-09 set 130/51/2; the 8.4 facts on the Phase 7 set 134/50/2, 82/49/10 and 72/44)
    assert (points, terminal, ambiguous) == (147, 51, 19)
    assert (graded, len(graded_files), miss) == (77, 50, 9)
    assert (headline, len(headline_files)) == (68, 44)


# --------------------------------------------------------------- the command

@needs_build
def test_cli_writes_both_outputs_deterministically_and_stays_silent(tmp_path):
    wl = BUILD / "c2-p1a.workload.json"
    outs = []
    for i in range(2):
        d = tmp_path / str(i)
        d.mkdir()
        proc = subprocess.run([sys.executable, str(SCRIPT),
                               "--workload", str(wl), "--condition", "random", "--seed", "5", "--telemetry", "focus",
                               "--driver-table", str(PRIOR), "--boot-default", str(BOOT),
                               "--out-schedule", str(d / "schedule.json"),
                               "--out-log", str(d / "log.json")],
                              capture_output=True, text=True)
        assert proc.returncode == 0, proc.stderr
        assert proc.stdout == ""
        assert set(p.name for p in d.iterdir()) == {"schedule.json", "log.json"}
        outs.append(((d / "schedule.json").read_bytes(), (d / "log.json").read_bytes()))
        s = read_config_schedule(d / "schedule.json")
        l = read_recognition_log(d / "log.json")
        assert s.workload_id == l.workload_id == "c2-p1a" and l.seed == "5" and l.telemetry == "focus"
    assert outs[0] == outs[1]


@needs_build
def test_cli_refuses_a_missing_flag_a_bad_pairing_and_an_unknown_condition(tmp_path):
    wl = BUILD / "c2-p1a.workload.json"
    base = [sys.executable, str(SCRIPT), "--workload", str(wl),
            "--driver-table", str(PRIOR), "--boot-default", str(BOOT),
            "--out-schedule", str(tmp_path / "s.json"), "--out-log", str(tmp_path / "l.json")]
    for extra in (["--condition", "oracle", "--seed", "1", "--telemetry", "focus"],
                  ["--condition", "random", "--telemetry", "focus"],
                  ["--condition", "llm_vocab", "--telemetry", "focus"],
                  ["--condition", "oracle"],                                   # 9.17: the shape flag is required
                  ["--condition", "oracle", "--telemetry", "everything"],
                  []):
        proc = subprocess.run(base + extra, capture_output=True, text=True)
        assert proc.returncode != 0, extra
        assert proc.stdout == ""
        assert not (tmp_path / "s.json").exists() and not (tmp_path / "l.json").exists()
