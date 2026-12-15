"""The daemon of branch exp/cfs-weights — the contract invariants it keeps.

These pin the shape of what the daemon hands on, not the recognizer's judgement: the invocation
contract's refusals and determinism (`docs/data-contracts.md` §11), the telemetry rules that decide
where the query points are (§5), the two outputs' agreement with each other (§7, §8), and on this
branch the weights: every entry after the boot default is CFS with the boot's params and weights
keyed by running names, validated into [1, 10000]. The llm condition runs from a stub and from its
record/replay store — no test reaches the network.
"""

import json
import pathlib
import subprocess
import sys

import pytest

from conftest import REPO

sys.path.insert(0, str(REPO / "daemon"))

import daemon as dm  # noqa: E402
from daemon import DaemonError, projection, run, snapshots  # noqa: E402

DAEMON = REPO / "daemon" / "daemon.py"
BOOT = json.loads((REPO / "harness" / "boot-defaults" / "cfs.json").read_text())


def workload():
    """Two editors of one name, a hog and an idle indexer, with a focus track
    that moves between the two same-named editors and then to the hog, and a
    middle segment that is `ambiguous`."""
    return {
        "meta": {"id": "hand"},
        "ground_truth": [
            {"t_start": 0, "t_end": 60_000_000, "mode": "dev",
             "attributes": {"background_wanted": True}},
            {"t_start": 60_000_000, "t_end": 90_000_000, "mode": "ambiguous", "attributes": {}},
            {"t_start": 90_000_000, "t_end": 120_000_000, "mode": "ml-train",
             "attributes": {"background_wanted": False}},
        ],
        "focus": [{"t_start": 0, "t_end": 30_000_000, "task": "ed1"},
                  {"t_start": 30_000_000, "t_end": 60_000_000, "task": "ed2"},
                  {"t_start": 60_000_000, "t_end": 120_000_000, "task": "hog"}],
        "events": [
            {"op": "arrive", "t": 0, "id": "ed1", "name": "code",
             "declared_class": "normal", "depart": 120_000_000, "program": []},
            {"op": "arrive", "t": 0, "id": "ed2", "name": "code",
             "declared_class": "normal", "depart": 120_000_000, "program": []},
            {"op": "arrive", "t": 60_000_000, "id": "hog", "name": "python3",
             "declared_class": "normal", "depart": 120_000_000, "program": []},
            {"op": "arrive", "t": 70_000_000, "id": "idx", "name": "tracker-miner-f",
             "declared_class": "idle", "depart": 120_000_000, "program": []},
        ],
    }


# ------------------------------------------------------------- telemetry (§5)

def test_a_move_between_two_instances_of_one_name_is_not_a_set_change():
    """Rule 6: the recognizer learns that *a* process of that name holds the
    focus, not which, so the focus moving from ed1 to ed2 changes nothing."""
    snaps = snapshots(projection(workload()), "focus")
    assert 30_000_000 not in [s["t_us"] for s in snaps]


def test_the_shape_changes_the_snapshot_but_never_the_query_points():
    proj = projection(workload())
    assert ([s["t_us"] for s in snapshots(proj, "focus")]
            == [s["t_us"] for s in snapshots(proj, "names")])
    assert "focus" not in snapshots(proj, "names")[0]


def test_a_replayed_application_is_its_processes_and_not_its_threads():
    """13.3, changelog D9: the `processes` list gives one entry per process, a
    process whose threads never run among them, under its recorded name; the
    thread tasks give none; a focus interval names the process input reaches."""
    doc = {"meta": {"id": "replay"}, "ground_truth": [],
           "focus": [{"t_start": 0, "t_end": 10_000_000, "process": "ed:main#0"}],
           "processes": [{"id": "ed:main#0", "name": "code", "declared_class": "normal", "t_arrive": 0,
                          "t_depart": 10_000_000},
                         {"id": "ed:renderer#0", "name": "code", "declared_class": "normal", "t_arrive": 0,
                          "t_depart": 10_000_000},
                         {"id": "ed:zygote#0", "name": "code", "declared_class": "normal", "t_arrive": 0,
                          "t_depart": 10_000_000}],
           "events": [{"op": "arrive", "t": 0, "id": f"ed.t00{i}", "name": comm, "declared_class": "normal",
                       "depart": 10_000_000, "process": proc, "program": []}
                      for i, (comm, proc) in enumerate([("code", "ed:main#0"), ("Compositor", "ed:renderer#0"),
                                                         ("code", "ed:renderer#0")])]
                     + [{"op": "arrive", "t": 0, "id": "hog", "name": "python3", "declared_class": "normal",
                         "depart": 10_000_000, "program": []}]}
    proj = projection(doc)
    assert sorted(t["name"] for t in proj["tasks"]) == ["code", "code", "code", "python3"]
    assert [t.get("focus") for t in proj["tasks"]][0] == [{"t_start": 0, "t_end": 10_000_000}]
    first = snapshots(proj, "focus")[0]
    assert first["processes"] == [{"name": "code", "count": 3}, {"name": "python3", "count": 1}]
    assert first["focus"] == "code"


def test_a_process_the_program_starts_is_a_child_and_one_an_operation_starts_arrives_with_it():
    """13.3 spec, decision 22 (changelog D41): a launch's processes that do not last are children, counted by name
    and class under the entry they name, and enter with it; an operation's process arrives at the operation's start
    and has no departure; the lasting processes keep the application's pinned times."""
    doc = {"meta": {"id": "launch"}, "ground_truth": [],
           "focus": [{"t_start": 5_000_000, "t_end": 20_000_000, "process": "w:soffice.bin#0"}],
           "processes": [{"id": "w:sh#0", "name": "sh", "declared_class": "normal", "parent": "w:soffice.bin#0"},
                         {"id": "w:sh#1", "name": "sh", "declared_class": "normal", "parent": "w:soffice.bin#0"},
                         {"id": "w:sed#0", "name": "sed", "declared_class": "normal", "parent": "w:soffice.bin#0"},
                         {"id": "w:soffice.bin#0", "name": "soffice.bin", "declared_class": "normal",
                          "t_arrive": 5_000_000, "t_depart": 20_000_000},
                         {"id": "w:render#0", "name": "render", "declared_class": "normal", "t_arrive": 12_000_000}],
           "events": []}
    proj = projection(doc)
    office = next(t for t in proj["tasks"] if t["name"] == "soffice.bin")
    assert office["children"] == [{"name": "sed", "declared_class": "normal", "count": 1},
                                  {"name": "sh", "declared_class": "normal", "count": 2}]
    assert [t["name"] for t in proj["tasks"]] == ["soffice.bin", "render"]
    snaps = snapshots(proj, "focus")
    assert [s["t_us"] for s in snaps] == [5_000_000, 12_000_000, 20_000_000]
    assert snaps[0]["processes"] == [{"name": "sed", "count": 1}, {"name": "sh", "count": 2},
                                     {"name": "soffice.bin", "count": 1}]
    assert snaps[1]["processes"] == [{"name": "render", "count": 1}, {"name": "sed", "count": 1},
                                     {"name": "sh", "count": 2}, {"name": "soffice.bin", "count": 1}]
    assert snaps[2]["processes"] == [{"name": "render", "count": 1}, {"name": "sed", "count": 1},
                                     {"name": "sh", "count": 2}] and snaps[2]["focus"] is None


def test_processes_are_sorted_and_counts_are_kept():
    """Rules 1 and 3: the multiset, by name, so two editors of one name are a
    count of two and reruns are byte-identical."""
    first = snapshots(projection(workload()), "focus")[0]
    assert first == {"t_us": 0, "processes": [{"name": "code", "count": 2}], "focus": "code"}


def test_the_final_instant_is_a_snapshot_like_any_other():
    """Rule 4: the daemon cannot know it is the end — the departs at 120 s emit."""
    assert snapshots(projection(workload()), "focus")[-1]["t_us"] == 120_000_000


# ----------------------------------------------------- the two output contracts

def entries(schedule):
    return schedule["schedule"][1:]


def test_fixed_is_one_entry_and_asks_nothing():
    schedule, log = run(workload(), "fixed", BOOT)
    assert schedule["schedule"] == [{"t_us": 0, "config": BOOT, "provenance": "fallback"}]
    assert log["queries"] == []


@pytest.mark.parametrize("condition,seed", [("random", 3), ("focus", None)])
def test_every_query_point_yields_exactly_one_entry_and_the_logs_agree(condition, seed):
    schedule, log = run(workload(), condition, BOOT, seed=seed)
    points = [s["t_us"] for s in snapshots(projection(workload()))]
    assert [e["t_us"] for e in entries(schedule)] == points
    assert [q["validation"] for q in log["queries"]] == [e["provenance"] for e in entries(schedule)]


def test_every_entry_is_the_boots_cfs_with_only_the_weights_changed():
    schedule, _ = run(workload(), "random", BOOT, seed=5)
    for e in entries(schedule):
        assert e["config"]["algorithm"] == "CFS" and e["config"]["params"] == BOOT["params"]
        assert set(e["config"]) == {"algorithm", "params", "weights"}
        assert all(1 <= w <= 10000 for w in e["config"]["weights"].values())


def test_weights_are_keyed_by_the_names_running_at_the_query_point():
    schedule, log = run(workload(), "random", BOOT, seed=1)
    for e, q in zip(entries(schedule), log["queries"]):
        assert set(e["config"]["weights"]) == {p["name"] for p in q["telemetry"]["processes"]}


def test_focus_boosts_the_holder_alone_and_falls_back_without_focus_telemetry():
    schedule, log = run(workload(), "focus", BOOT)
    for e, q in zip(entries(schedule), log["queries"]):
        holder = q["telemetry"]["focus"]
        if holder is None:
            assert e["provenance"] == "fallback"
            continue
        assert e["config"]["weights"][holder] == dm.FOCUS_WEIGHT
        assert all(w == 100 for n, w in e["config"]["weights"].items() if n != holder)
    names, _ = run(workload(), "focus", BOOT, telemetry="names")
    assert all(e["provenance"] == "fallback" and e["config"] == BOOT for e in entries(names))


def test_random_draws_from_the_seed_and_nothing_else():
    a, _ = run(workload(), "random", BOOT, seed=11)
    b, _ = run(workload(), "random", BOOT, seed=11)
    c, _ = run(workload(), "random", BOOT, seed=12)
    assert a == b and a != c


def test_nice_converts_as_cgroup_v2_does():
    from schedconfig.config_schema import nice_to_cpu_weight
    assert (nice_to_cpu_weight(0), nice_to_cpu_weight(-20), nice_to_cpu_weight(19)) == (100, 8668, 1)


def test_the_validator_drops_names_not_running_and_clamps_into_range():
    snap = {"t_us": 0, "processes": [{"name": "code", "count": 1}, {"name": "make", "count": 1}]}
    weights, prov = dm.validate({"weights": {"code": 20000, "make": 0.4, "ghost": 500}}, snap)
    assert (weights, prov) == ({"code": 10000, "make": 1}, "clamped")
    weights, prov = dm.validate({"weights": {"code": 800}}, snap)
    assert (weights, prov) == ({"code": 800}, "unmodified")


def stub(answers):
    """A stand-in for call_claude: the answer for each prompt from `answers(names)`, counting calls."""
    calls = []

    def call(model, effort, prompt):
        names = [l[2:].split(" (x")[0] for l in prompt.splitlines() if l.startswith("- ")]
        calls.append(prompt)
        return answers(names), "end_turn", {"input_tokens": 1, "output_tokens": 1}, 0
    return call, calls


def llm_ctx(tmp_path, call, offline=False):
    return {"store": dm.ResponseStore(str(tmp_path / "store.jsonl"), offline), "model": dm.DEFAULT_MODEL,
            "effort": "medium", "call": call}


def test_llm_weights_reach_the_schedule_and_its_store_replays_them_offline(tmp_path):
    call, calls = stub(lambda names: {"reading": "dev", "weights": [{"name": n, "weight": 300} for n in names]})
    schedule, log = run(workload(), "llm", BOOT, llm=llm_ctx(tmp_path, call))
    asked = [q for q in log["queries"] if q["telemetry"]["processes"]]
    assert len(calls) == len(asked) and asked                    # an empty machine is not asked about
    assert all(set(e["config"]["weights"].values()) <= {300} for e in entries(schedule))
    assert all(q["source"]["reading"] == "dev" for q in asked)
    never, _ = stub(lambda names: pytest.fail("the store missed"))
    again, log2 = run(workload(), "llm", BOOT, llm=llm_ctx(tmp_path, never, offline=True))
    assert again == schedule and all(q["source"]["cache_hit"] for q in log2["queries"] if q["telemetry"]["processes"])


def test_llm_with_no_answer_falls_back_and_offline_refuses_a_miss(tmp_path):
    call, _ = stub(lambda names: None)
    schedule, log = run(workload(), "llm", BOOT, llm=llm_ctx(tmp_path, call))
    asked = [e for e, q in zip(entries(schedule), log["queries"]) if q["telemetry"]["processes"]]
    assert asked and all(e["provenance"] == "fallback" and e["config"] == BOOT for e in asked)
    with pytest.raises(DaemonError):
        run(workload(), "llm", BOOT, llm={**llm_ctx(tmp_path, call), "store": dm.ResponseStore(None, True)})


def test_the_oracle_emits_its_searched_weights_at_each_query_point_and_refuses_a_mismatch():
    points = [s["t_us"] for s in snapshots(projection(workload()))]
    searched = {t: {"code": 900} for t in points}
    schedule, _ = run(workload(), "oracle", BOOT, oracle=searched)
    for e, q in zip(entries(schedule), points):
        running = {p["name"] for p in snapshots(projection(workload()))[points.index(q)]["processes"]}
        assert e["config"]["weights"] == ({"code": 900} if "code" in running else {})
    with pytest.raises(DaemonError):                      # a query point the search never saw
        run(workload(), "oracle", BOOT, oracle={points[0]: {}})
    with pytest.raises(DaemonError):                      # the oracle condition needs its file
        run(workload(), "oracle", BOOT)


def test_a_weighing_condition_refuses_a_boot_default_that_is_not_cfs():
    mlfq = json.loads((REPO / "harness" / "boot-defaults" / "ostep.json").read_text())
    with pytest.raises(DaemonError):
        run(workload(), "focus", mlfq)
    run(workload(), "fixed", mlfq)          # the control may run any boot default


@pytest.mark.parametrize("condition,seed", [("fixed", 1), ("focus", 2), ("random", None)])
def test_the_seed_belongs_to_the_drawing_conditions_alone(condition, seed):
    with pytest.raises(DaemonError):
        run(workload(), condition, BOOT, seed=seed)


@pytest.mark.parametrize("condition", ["oracle_attribute_flipped", "llm_algo", "nonsense"])
def test_a_condition_this_daemon_does_not_serve_is_refused(condition):
    with pytest.raises(DaemonError):
        run(workload(), condition, BOOT)


def invoke(tmp_path, *extra):
    w = tmp_path / "w.json"
    w.write_text(json.dumps(workload()))
    s, l = tmp_path / "s.json", tmp_path / "l.json"
    args = [sys.executable, str(DAEMON), "--workload", str(w), "--telemetry", "focus",
            "--boot-default", str(REPO / "harness" / "boot-defaults" / "cfs.json"),
            "--out-schedule", str(s), "--out-log", str(l), *extra]
    return subprocess.run(args, capture_output=True, text=True), s, l


def test_exit_zero_writes_both_outputs_and_nothing_to_stdout(tmp_path):
    p, s, l = invoke(tmp_path, "--condition", "random", "--seed", "4", "--context-switch-us", "7")
    assert p.returncode == 0 and p.stdout == "" and s.exists() and l.exists()
    assert json.loads(s.read_text())["context_switch_us"] == 7


def test_a_refused_invocation_exits_non_zero_and_says_why_on_stderr(tmp_path):
    p, s, _ = invoke(tmp_path, "--condition", "llm")
    assert p.returncode != 0 and "responses" in p.stderr and not s.exists()


def test_the_same_argument_line_gives_byte_identical_outputs(tmp_path):
    p1, s, l = invoke(tmp_path, "--condition", "random", "--seed", "9")
    first = (s.read_bytes(), l.read_bytes())
    p2, s, l = invoke(tmp_path, "--condition", "random", "--seed", "9")
    assert p1.returncode == p2.returncode == 0 and (s.read_bytes(), l.read_bytes()) == first
