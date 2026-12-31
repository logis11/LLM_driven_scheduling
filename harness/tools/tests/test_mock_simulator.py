"""The mock simulator: one behaviour per test on workload files written here,
and four files of the dataset, run to the end where they are built."""

import copy
import gzip
import json
import pathlib
import subprocess
import sys

import pytest

HERE = pathlib.Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

from mocks.simulator import NICE_WEIGHT, SIM, MockSimulatorError, generate  # noqa: E402

BUILD = HERE.parents[2] / "dataset" / "build" / "shapes-single"
SCRIPT = HERE / "mocks" / "mock_simulator.py"
END = 1_000_000

FORK, EXIT = {"op": "FORK"}, {"op": "EXIT"}


def RUN(us):
    return {"op": "RUN", "us": us}


def SLEEP(us):
    return {"op": "SLEEP", "us": us}


def WAIT(channel):
    return {"op": "WAIT", "channel": channel}


def UNTIL(t):
    return {"op": "WAIT_UNTIL", "t": t}


def WAKE(target, channel=None):
    return {"op": "WAKE", "target": target, **({"channel": channel} if channel else {})}


def LOOP(count, *body):
    return {"op": "LOOP", "count": count, "body": list(body)}


def proc(pid, ppid=1, t=0, **fields):
    return {"pid": pid, "ppid": ppid, "name": f"p{pid}", "cmdline": f"p{pid}", "t_arrive": t, **fields}


def thread(tid, pid, program, t=0, **fields):
    return {"op": "arrive", "t": t, "id": tid, "name": tid, "process": pid, "program": program, **fields}


def child(tid, program):
    return {"id": tid, "name": tid, "program": program}


def wake(t, target, channel):
    return {"op": "wake", "t": t, "target": target, "channel": channel}


def workload(processes, events, duration=END):
    """A canonical workload file under a root of pid 1."""
    root = {"pid": 1, "ppid": None, "name": "systemd", "cmdline": "/sbin/init", "t_arrive": 0}
    return {"meta": {"id": "w", "duration_us": duration}, "ground_truth": [], "focus": [],
            "processes": [root, *processes], "events": sorted(events, key=lambda e: e["t"])}


def schedule(*entries, base=700, switch=0, **fields):
    return {"workload_id": "w", "condition": "by_hand", "base_slice_us": base, "context_switch_us": switch,
            "schedule": [{"t_us": t, "set": elements} for t, elements in entries], **fields}


@pytest.fixture
def run(tmp_path):
    """The trace of a workload under a schedule, its header first."""
    def _run(doc, sched=None):
        w, s, out = tmp_path / "w.json", tmp_path / "s.json", tmp_path / "t.jsonl"
        w.write_text(json.dumps(doc))
        s.write_text(json.dumps(schedule() if sched is None else sched))
        generate(w, s, out)
        return [json.loads(line) for line in out.read_text().splitlines()]
    return _run


def of(lines, event, task=None):
    return [e for e in lines if e["event"] == event and (task is None or e["task"] == task)]


def times(lines, event, task=None):
    return [e["t"] for e in of(lines, event, task)]


def held(lines, task, since=0, until=END):
    """The lane time a task held within an interval."""
    total, start = 0, None
    for e in lines:
        if e.get("task") == task and e["event"] == "run_start":
            start = e["t"]
        elif e.get("task") == task and e["event"] == "run_end":
            total += max(0, min(e["t"], until) - max(start, since))
            start = None
    return total + (max(0, until - max(start, since)) if start is not None else 0)


def ends(lines):
    return [(e["t"], e["pid"]) for e in of(lines, "process_end")]


def hogs(*pids, us=END):
    """One thread that always wants the lane in each process, named h<pid>."""
    return [thread(f"h{pid}", pid, [RUN(us), EXIT]) for pid in pids]


# ------------------------------------------------------------ the trace's header and the file's end

def test_header(run):
    lines = run(workload([proc(10)], hogs(10, us=5)), schedule((3, [{"pid": 10, "nice": 1}]), switch=2))
    assert lines[0] == {"event": "meta", "workload_id": "w", "condition": "by_hand", "sim": SIM,
                        "schedule_entries": 1, "base_slice_us": 700, "context_switch_us": 2}
    assert SIM == "mock-simulator@5"


def test_nothing_is_written_after_the_end_and_a_late_entry_writes_no_line(run):
    doc = workload([proc(10)], hogs(10) + [thread("late", 10, [UNTIL(1500), RUN(1), EXIT])], duration=1000)
    lines = run(doc, schedule((999, [{"pid": 10, "nice": 1}]), (1000, [{"pid": 10, "nice": 2}]),
                              (5000, [{"pid": 10, "nice": 3}])))
    assert [e["index"] for e in of(lines, "config_applied")] == [0]
    assert max(e["t"] for e in lines[1:]) <= 1000
    assert ends(lines) == []


def test_the_run_goes_on_to_duration_us_past_the_last_pinned_time(run):
    assert ends(run(workload([proc(10)], hogs(10, us=900), duration=1000))) == [(900, 10)]


def test_a_segment_bound_task_departs_at_its_depart(run):
    lines = run(workload([proc(10, t_depart=500)],
                         [thread("runs", 10, [RUN(9000), WAIT("input:runs")], depart=500),
                          thread("waits", 10, [WAIT("input:waits")], depart=400),
                          wake(450, "waits", "input:waits")]))
    assert of(lines, "run_end", "runs") == [
        {"event": "run_end", "t": 500, "task": "runs", "reason": "depart"}]
    assert [(e["t"], e["task"], e["reason"]) for e in of(lines, "task_end")] == [
        (400, "waits", "depart"), (500, "runs", "depart")]
    assert of(lines, "ready", "waits") == []
    assert ends(lines) == [(500, 10)]


# ------------------------------------------------------------ programs

def test_run_sleep_exit(run):
    lines = run(workload([proc(10)], [thread("a", 10, [RUN(10), RUN(5), SLEEP(100), RUN(7), EXIT])]))
    assert lines[1:] == [
        {"event": "task_arrive", "t": 0, "task": "a", "source": "file"},
        {"event": "ready", "t": 0, "task": "a", "cause": "arrive"},
        {"event": "run_start", "t": 0, "task": "a"},
        {"event": "run_end", "t": 15, "task": "a", "reason": "block", "blocked_on": "sleep"},
        {"event": "ready", "t": 115, "task": "a", "cause": "sleep_end"},
        {"event": "run_start", "t": 115, "task": "a"},
        {"event": "run_end", "t": 122, "task": "a", "reason": "exit"},
        {"event": "task_end", "t": 122, "task": "a", "reason": "exit"},
        {"event": "process_end", "t": 122, "pid": 10}]


def test_wakes_are_held_with_depth_and_each_completes_one_wait(run):
    body = [WAIT("input:a"), RUN(100)]
    lines = run(workload([proc(10)], [thread("a", 10, body * 3 + [EXIT])]
                         + [wake(t, "a", "input:a") for t in (10, 20, 30)]))
    assert [(e["t"], e["cause"]) for e in of(lines, "ready", "a")] == [(10, "wake"), (110, "wake"), (210, "wake")]
    assert times(lines, "run_start", "a") == [10]
    assert times(lines, "task_end", "a") == [310]


def test_a_wait_first_task_has_no_ready_line_at_its_arrival(run):
    lines = run(workload([proc(10)], [thread("a", 10, [WAIT("event:a"), RUN(1), EXIT]), wake(50, "a", "event:a")]))
    assert [(e["t"], e["cause"]) for e in of(lines, "ready", "a")] == [(50, "wake")]


def test_a_wake_before_the_arrival_is_held_and_its_line_follows_the_arrival(run):
    lines = run(workload([proc(10)], [wake(5, "a", "event:a"),
                                      thread("a", 10, [WAIT("event:a"), RUN(1), EXIT], t=40)]))
    assert [(e["t"], e["cause"]) for e in of(lines, "ready", "a")] == [(40, "arrive"), (40, "wake")]


def test_a_timer_channel_holds_one_wake_and_drops_the_next(run):
    pair = [WAIT("timer:a"), RUN(100)]
    lines = run(workload([proc(10)], [thread("a", 10, pair * 4 + [EXIT])]
                         + [wake(t, "a", "timer:a") for t in (10, 20, 30, 500)]))
    assert of(lines, "wake_drop") == [{"event": "wake_drop", "t": 30, "task": "a", "channel": "timer:a"}]
    assert times(lines, "ready", "a") == [10, 110, 500]
    assert held(lines, "a") == 300


def test_wait_until_blocks_to_its_time_or_passes_at_once(run):
    lines = run(workload([proc(10)], [thread("a", 10, [UNTIL(100), RUN(50), UNTIL(120), RUN(1), UNTIL(300), EXIT])]))
    assert [(e["t"], e["cause"]) for e in of(lines, "ready", "a")] == [(100, "wake"), (150, "wake"), (300, "wake")]
    assert times(lines, "run_start", "a") == [100]
    assert times(lines, "task_end", "a") == [300]


def test_a_wake_naming_a_channel_ends_the_wait_on_that_channel_alone(run):
    lines = run(workload([proc(10)], [
        thread("a", 10, [WAIT("event:a@x"), RUN(1), WAIT("event:a@y"), RUN(1), EXIT]),
        thread("y", 10, [RUN(10), WAKE("a", "event:a@y"), EXIT]),
        thread("x", 10, [SLEEP(50), RUN(10), WAKE("a", "event:a@x"), EXIT])]))
    assert times(lines, "ready", "a") == [60, 61]


def test_cycle_wakes_complete_the_waits_in_turn(run):
    lines = run(workload([proc(10, t_depart=900)],
                         [thread("a", 10, [WAIT("cycle:a"), RUN(150)] * 3 + [WAIT("cycle:a")], depart=900)]
                         + [wake(t, "a", "cycle:a") for t in (100, 200, 300)]))
    assert times(lines, "ready", "a") == [100, 250, 400]


def test_fork_holds_to_the_cap_and_the_children_wait_ends_with_the_last(run):
    lines = run(workload([proc(10)], [
        thread("make", 10, [RUN(10), FORK, FORK, FORK, WAIT("children:make"), RUN(5), EXIT], fork_cap=2,
               spawn_table=[child(f"c{i}", [RUN(100), EXIT]) for i in range(3)])]))
    assert [(e["t"], e["task"], e["parent"]) for e in of(lines, "task_arrive") if e["source"] == "spawn"] == [
        (10, "c0", "make"), (10, "c1", "make"), (110, "c2", "make")]
    assert [(e["t"], e["cause"]) for e in of(lines, "ready", "make")] == [
        (0, "arrive"), (10, "fork_slot"), (10, "fork_slot"), (110, "fork_slot"), (310, "wake")]
    assert [e["blocked_on"] for e in of(lines, "run_end", "make") if e["reason"] == "block"] == ["fork_slot"]
    assert ends(lines) == [(315, 10)]


def test_a_children_wait_with_none_live_passes_with_its_line(run):
    lines = run(workload([proc(10)], [
        thread("make", 10, [FORK, SLEEP(500), WAIT("children:make"), RUN(1), EXIT], fork_cap=1,
               spawn_table=[child("c", [RUN(10), EXIT])])]))
    assert [(e["t"], e["cause"]) for e in of(lines, "ready", "make")][-2:] == [(500, "sleep_end"), (500, "wake")]


def test_a_wake_to_a_child_not_yet_forked_is_taken_at_its_birth(run):
    lines = run(workload([proc(10)], [
        thread("make", 10, [FORK, SLEEP(100), FORK, WAIT("children:make"), EXIT], fork_cap=2,
               spawn_table=[child("c0", [RUN(10), WAKE("c1"), EXIT]),
                            child("c1", [WAIT("job:c1"), RUN(10), EXIT])])]))
    assert [(e["t"], e["cause"]) for e in of(lines, "ready", "c1")] == [(100, "arrive"), (100, "wake")]


def test_a_periodic_task_ticks_on_its_grid_and_skips_the_ticks_it_missed(run):
    lines = run(workload([proc(10, t_depart=950)], [
        thread("a", 10, [{"op": "TIMER", "period_us": 100}, RUN(250),
                         LOOP("unbounded", {"op": "TIMER", "period_us": 100}, RUN(10))], depart=950)]))
    assert times(lines, "ready", "a")[:5] == [0, 0, 250, 300, 400]
    assert [(e["t"], e["due"], e["met"], e["slack_us"]) for e in of(lines, "deadline")][:3] == [
        (250, 100, False, -150), (250, 200, False, -50), (260, 300, True, 40)]


def test_a_counted_loop(run):
    lines = run(workload([proc(10)], [thread("a", 10, [LOOP(3, RUN(10), SLEEP(5)), EXIT])]))
    assert times(lines, "run_start", "a") == [0, 15, 30]
    assert times(lines, "task_end", "a") == [45]


# ------------------------------------------------------------ the values

def share(lines, a, b, since=0, until=END):
    return held(lines, a, since, until) / held(lines, b, since, until)


def test_weights_divide_the_lane(run):
    lines = run(workload([proc(10), proc(20, nice=5)], hogs(10, 20)))
    assert share(lines, "h10", "h20") == pytest.approx(NICE_WEIGHT[20] / NICE_WEIGHT[25], rel=0.02)


def test_equal_weights_take_turns_of_a_base_slice(run):
    lines = run(workload([proc(10), proc(20)], hogs(10, 20)), schedule(base=300))
    assert times(lines, "run_start", "h10")[:3] == [0, 600, 1200]
    assert times(lines, "run_start", "h20")[:3] == [300, 900, 1500]


def test_a_switch_costs_lane_time_and_the_same_thread_pays_none(run):
    lines = run(workload([proc(10)], [thread("a", 10, [RUN(100), SLEEP(50), RUN(100), EXIT]),
                                      thread("b", 10, [RUN(100), EXIT], t=400)]), schedule(switch=2))
    assert times(lines, "run_start") == [0, 152, 400]
    assert times(lines, "run_end") == [102, 252, 502]


def test_a_process_starts_with_its_parents_values_and_its_own_field_stands(run):
    # 10 is nice 5; 20 takes it from 10, through 11, which has no thread; 30 sets its own nice under 10
    lines = run(workload([proc(10, nice=5), proc(11, 10), proc(20, 11), proc(30, 10, nice=0)], hogs(20, 30)))
    assert share(lines, "h30", "h20") == pytest.approx(NICE_WEIGHT[20] / NICE_WEIGHT[25], rel=0.02)


def test_a_process_starting_later_takes_its_parents_values_of_that_instant(run):
    doc = workload([proc(10), proc(20), proc(21, 20, t=1000)], hogs(10) + [thread("h21", 21, [RUN(END), EXIT], t=1000)])
    before = run(doc, schedule((500, [{"pid": 20, "nice": 5}])))
    assert share(before, "h10", "h21", since=1000) == pytest.approx(1024 / 335, rel=0.02)
    # an entry at the instant of the start comes after it: the parent's new value is not taken
    at_once = run(doc, schedule((1000, [{"pid": 20, "nice": 5}])))
    assert share(at_once, "h10", "h21", since=1000) == pytest.approx(1, rel=0.02)
    # a value set on the parent after the start does not reach a listed process
    after = run(doc, schedule((1500, [{"pid": 20, "nice": 5}])))
    assert share(after, "h10", "h21", since=2000) == pytest.approx(1, rel=0.02)


def test_an_entry_at_the_instant_of_a_start_names_the_process(run):
    doc = workload([proc(10), proc(20, t=1000)], hogs(10) + [thread("h20", 20, [RUN(END), EXIT], t=1000)])
    lines = run(doc, schedule((1000, [{"pid": 20, "nice": 5}])))
    assert of(lines, "config_applied") == [{"event": "config_applied", "t": 1000, "index": 0, "ignored": []}]
    assert share(lines, "h10", "h20", since=1000) == pytest.approx(1024 / 335, rel=0.02)


def test_a_child_started_mid_run_follows_an_entry_applied_while_it_runs(run):
    doc = workload([proc(10), proc(20)], hogs(10) + [
        thread("make", 20, [FORK, WAIT("children:make"), EXIT], fork_cap=1,
               spawn_table=[child("c", [RUN(END), EXIT])])])
    lines = run(doc, schedule((400_000, [{"pid": 20, "nice": 5}])))
    assert share(lines, "h10", "c", until=400_000) == pytest.approx(1, rel=0.02)
    assert share(lines, "h10", "c", since=400_000) == pytest.approx(1024 / 335, rel=0.02)


def test_an_entry_changes_a_running_thread_at_once(run):
    doc = workload([proc(10), proc(20)], hogs(10, 20))
    lines = run(doc, schedule((100, [{"pid": 10, "policy": "idle"}])))
    assert of(lines, "run_end", "h10")[0] == {"event": "run_end", "t": 100, "task": "h10", "reason": "preempt"}
    assert times(lines, "run_start", "h20")[0] == 100


def test_a_field_not_given_is_left_and_a_later_entry_of_one_time_stands(run):
    doc = workload([proc(10), proc(20, policy="idle", nice=19)], hogs(10, 20))
    still_idle = run(doc, schedule((0, [{"pid": 20, "nice": 0}])))
    assert share(still_idle, "h20", "h10") == pytest.approx(3 / 1024, rel=0.3)
    back = run(doc, schedule((0, [{"pid": 20, "nice": -5}]), (0, [{"pid": 20, "nice": 5}]),
                             (0, [{"pid": 20, "policy": "normal"}])))
    assert share(back, "h10", "h20") == pytest.approx(1024 / 335, rel=0.02)
    assert [e["index"] for e in of(back, "config_applied")] == [0, 1, 2]


def test_a_normal_thread_that_wakes_preempts_an_idle_one(run):
    doc = workload([proc(10), proc(20, policy="idle")],
                   hogs(20) + [thread("a", 10, [WAIT("input:a"), RUN(50), EXIT]), wake(123, "a", "input:a")])
    lines = run(doc)
    assert of(lines, "run_end", "h20")[0]["t"] == 123
    assert times(lines, "run_start") == [0, 123, 173]


def test_an_idle_thread_that_wakes_preempts_nothing(run):
    doc = workload([proc(10), proc(20, policy="idle")], [
        thread("h10", 10, [RUN(500), EXIT]), thread("a", 20, [WAIT("input:a"), RUN(50), EXIT]),
        wake(123, "a", "input:a")])
    assert times(run(doc), "run_start") == [0, 500]


def test_a_normal_thread_that_wakes_does_not_preempt_a_normal_one(run):
    doc = workload([proc(10), proc(20)], [
        thread("h10", 10, [RUN(500), EXIT]), thread("a", 20, [WAIT("input:a"), RUN(50), EXIT]),
        wake(123, "a", "input:a")])
    assert times(run(doc), "run_start") == [0, 500]


# ------------------------------------------------------------ the schedule: what is ignored, what is refused

def test_an_element_naming_an_ended_process_is_ignored_and_listed(run):
    doc = workload([proc(10), proc(20)], hogs(10) + hogs(20, us=5))
    lines = run(doc, schedule((50_000, [{"pid": 20, "nice": 3}, {"pid": 10, "nice": 3}])))
    assert of(lines, "config_applied") == [{"event": "config_applied", "t": 50_000, "index": 0, "ignored": [20]}]


def test_an_entry_at_the_instant_of_an_end_comes_after_it(run):
    lines = run(workload([proc(10)], hogs(10, us=100)), schedule((100, [{"pid": 10, "nice": 3}])))
    assert [e["event"] for e in lines[-2:]] == ["process_end", "config_applied"]
    assert lines[-1]["ignored"] == [10]


def test_an_empty_schedule_is_valid(run):
    assert of(run(workload([proc(10)], hogs(10, us=5))), "config_applied") == []


def _without(field):
    s = schedule()
    del s[field]
    return s


GOOD = {"pid": 10, "nice": 1}
REFUSED = {
    "a pid not in the table": schedule((0, [{"pid": 99, "nice": 1}])),
    "a pid that is no integer": schedule((0, [{"pid": "10", "nice": 1}])),
    "a process not started": schedule((99, [{"pid": 20, "nice": 1}])),
    "a nice above 19": schedule((0, [{"pid": 10, "nice": 20}])),
    "a nice below -20": schedule((0, [{"pid": 10, "nice": -21}])),
    "a nice that is a float": schedule((0, [{"pid": 10, "nice": 1.0}])),
    "a nice that is a boolean": schedule((0, [{"pid": 10, "nice": True}])),
    "a nice that is null": schedule((0, [{"pid": 10, "nice": None}])),
    "another policy": schedule((0, [{"pid": 10, "policy": "batch"}])),
    "an element that sets nothing": schedule((0, [{"pid": 10}])),
    "an element with no pid": schedule((0, [{"nice": 1}])),
    "an element with another field": schedule((0, [{**GOOD, "weight": 3}])),
    "an element that is no object": schedule((0, [10])),
    "an entry with no set": {**schedule(), "schedule": [{"t_us": 0}]},
    "an entry with no time": {**schedule(), "schedule": [{"set": [GOOD]}]},
    "an entry of the old form": {**schedule(), "schedule": [{"t_us": 0, "config": {}, "provenance": "fallback"}]},
    "an entry with a time below zero": schedule((-1, [GOOD])),
    "entries out of time order": schedule((5, [GOOD]), (4, [GOOD])),
    "a fault in an entry past the end": schedule((END + 1, [{"pid": 99, "nice": 1}])),
    "no list of entries": _without("schedule"),
    "no base_slice_us": _without("base_slice_us"),
    "no context_switch_us": _without("context_switch_us"),
    "another workload's schedule": {**schedule(), "workload_id": "other"},
}


@pytest.mark.parametrize("why", REFUSED)
def test_the_whole_file_is_refused(tmp_path, run, why):
    doc = workload([proc(10), proc(20, t=100)], hogs(10))
    with pytest.raises(MockSimulatorError):
        run(doc, REFUSED[why])
    assert not (tmp_path / "t.jsonl").exists()


@pytest.mark.parametrize("break_it", [
    lambda d: d["meta"].pop("duration_us"),
    lambda d: d.pop("processes"),
    lambda d: d["processes"][1].update(ppid=77),
    lambda d: d["events"][0].update(process="10"),
    lambda d: d["events"][0].update(program=[{"op": "JUMP"}]),
    lambda d: d["events"][0].update(program=[WAKE("nobody"), EXIT]),
], ids=["no duration", "no process table", "an unlisted parent", "a string process", "an unknown op",
        "an unknown target"])
def test_a_malformed_workload_is_refused(run, break_it):
    doc = workload([proc(10)], hogs(10))
    break_it(doc)
    with pytest.raises(MockSimulatorError):
        run(doc)


# ------------------------------------------------------------ when a listed process has ended

def test_a_process_ends_with_its_last_thread_one_yet_to_arrive_included(run):
    lines = run(workload([proc(10)], [thread("a", 10, [RUN(5), EXIT]), thread("b", 10, [RUN(5), EXIT], t=100)]))
    assert ends(lines) == [(105, 10)]


def test_a_process_ends_with_the_last_child_it_started_mid_run(run):
    lines = run(workload([proc(10)], [thread("a", 10, [FORK, EXIT], fork_cap=1,
                                             spawn_table=[child("c", [RUN(400), EXIT])])]))
    assert times(lines, "task_end", "a") == [0]
    assert ends(lines) == [(400, 10)]


def test_the_wrappers_above_a_job_end_with_it_each_after_its_child(run):
    # a shell of the file's start; two sudo and the job start under it at 100; a wrapper's pid says nothing of its place
    lines = run(workload([proc(10), proc(42, 10, t=100), proc(41, 42, t=100), proc(43, 41, t=100)],
                         [thread("job", 43, [RUN(50), EXIT], t=100)]))
    assert ends(lines) == [(150, 43), (150, 41), (150, 42)]
    assert [e["event"] for e in lines[-4:]] == ["task_end"] + ["process_end"] * 3


def test_a_process_waits_for_the_listed_process_below_it(run):
    lines = run(workload([proc(10), proc(20, 10, t=50)], [thread("a", 10, [RUN(10), EXIT]),
                                                          thread("b", 20, [RUN(10), EXIT], t=50)]))
    assert ends(lines) == [(60, 20), (60, 10)]


def test_a_threadless_process_of_the_files_start_ends_at_its_t_depart_alone(run):
    lines = run(workload([proc(10), proc(11, 10, t_depart=700), proc(12, 11, t_depart=700)],
                         [thread("a", 12, [WAIT("input:a")], depart=700)]))
    assert ends(lines) == [(700, 12), (700, 11)]


def test_a_process_that_lasts_to_the_files_end_has_no_line(run):
    assert ends(run(workload([proc(10)], hogs(10, us=2 * END)))) == []


# ------------------------------------------------------------ the file: determinism, gzip, the command

MIXED = workload(
    [proc(10, t_depart=90_000), proc(20, nice=5), proc(21, 20, t=1000), proc(30, policy="idle")],
    [thread("ui", 10, [WAIT("input:ui"), RUN(900)] * 5 + [WAIT("input:ui")], depart=90_000),
     *[wake(t, "ui", "input:ui") for t in (500, 700, 9000, 9000, 30_000)],
     thread("make", 21, [FORK, RUN(30), FORK, FORK, WAIT("children:make"), EXIT], t=1000, fork_cap=2,
            spawn_table=[child(f"c{i}", [RUN(3000 * (i + 1)), SLEEP(100), RUN(5), EXIT]) for i in range(3)]),
     thread("index", 30, [RUN(4000), SLEEP(10), RUN(4000), EXIT])], duration=100_000)
MIXED_SCHEDULE = schedule((2000, [{"pid": 21, "policy": "idle"}, {"pid": 10, "nice": -5}]),
                          (8000, [{"pid": 30, "policy": "normal"}]), switch=2)


def _command(tmp_path, out, doc=MIXED, sched=MIXED_SCHEDULE, drop=None):
    w, s = tmp_path / "w.json", tmp_path / "s.json"
    w.write_text(json.dumps(doc))
    s.write_text(json.dumps(sched))
    flags = {"--workload": w, "--schedule": s, "--out-trace": out}
    argv = [str(x) for flag, value in flags.items() if flag != drop for x in (flag, value)]
    return subprocess.run([sys.executable, str(SCRIPT), *argv], capture_output=True, text=True, cwd=tmp_path)


def test_one_workload_and_schedule_give_one_trace_byte_for_byte(tmp_path):
    outs = [tmp_path / name for name in ("one.jsonl", "two.jsonl", "one.jsonl.gz", "two.jsonl.gz")]
    for out in outs:
        done = _command(tmp_path, out)
        assert (done.returncode, done.stdout, done.stderr) == (0, "", "")
    assert outs[0].read_bytes() == outs[1].read_bytes()
    assert outs[2].read_bytes() == outs[3].read_bytes()
    assert gzip.decompress(outs[2].read_bytes()) == outs[0].read_bytes()


def test_a_record_up_to_an_instant_rests_on_the_entries_up_to_it(run):
    whole = run(MIXED, MIXED_SCHEDULE)
    shorter = run(MIXED, {**copy.deepcopy(MIXED_SCHEDULE), "schedule": MIXED_SCHEDULE["schedule"][:1]})
    assert [e for e in whole[1:] if e["t"] < 8000] == [e for e in shorter[1:] if e["t"] < 8000]
    assert whole[1:] != shorter[1:]


def test_the_command_refuses_on_stderr(tmp_path):
    out = tmp_path / "t.jsonl"
    done = _command(tmp_path, out, sched=schedule((0, [{"pid": 99, "nice": 1}])))
    assert done.returncode != 0 and "99" in done.stderr and done.stdout == ""
    assert not out.exists()


@pytest.mark.parametrize("flag", ["--workload", "--schedule", "--out-trace"])
def test_every_flag_of_the_command_is_required(tmp_path, flag):
    assert _command(tmp_path, tmp_path / "t.jsonl", drop=flag).returncode != 0


# ------------------------------------------------------------ files of the dataset, where they are built

def _waits(program):
    return sum(op["op"] in ("WAIT", "WAIT_UNTIL") for op in program)


@pytest.mark.parametrize("name", [
    "none--train-terminal--alone",
    "none--package-lists--alone",
    "gimp--export--alone",
    "none--package-lists--upgrade-terminal+module-build-terminal--alone",
])
def test_a_file_of_the_dataset_runs_to_its_end(tmp_path, name):
    path = BUILD / f"{name}.workload.json"
    if not path.exists():
        pytest.skip(f"{path.name} is not built")
    doc = json.loads(path.read_text())
    s, out = tmp_path / "s.json", tmp_path / "t.jsonl"
    s.write_text(json.dumps({**schedule(switch=2), "workload_id": doc["meta"]["id"]}))
    generate(path, s, out)
    lines = [json.loads(line) for line in out.read_text().splitlines()][1:]

    stamps = [e["t"] for e in lines]
    assert stamps == sorted(stamps) and stamps[-1] <= doc["meta"]["duration_us"]
    ended = {e["pid"]: e["t"] for e in of(lines, "process_end")}
    for job in doc["ground_truth"]:
        assert ended[job["pid"]] < doc["meta"]["duration_us"]

    holder, exited, met, ran = None, set(), {}, {}
    for e in lines:
        if e["event"] == "run_start":
            assert holder is None
            holder, since = e["task"], e["t"]
        elif e["event"] == "run_end":
            assert holder == e["task"]
            ran[holder] = ran.get(holder, 0) + e["t"] - since
            holder = None
        elif e["event"] == "ready" and e["cause"] == "wake":
            met[e["task"]] = met.get(e["task"], 0) + 1
        elif e["event"] == "task_end" and e["reason"] == "exit":
            exited.add(e["task"])
    tasks = [t for ev in doc["events"] if ev["op"] == "arrive" for t in (ev, *ev.get("spawn_table", ()))]
    for task in tasks:
        if task["id"] in exited:                    # one ready(wake) line for each WAIT, and the whole demand served
            assert met.get(task["id"], 0) == _waits(task["program"])
            assert ran.get(task["id"], 0) >= sum(op.get("us", 0) for op in task["program"] if op["op"] == "RUN")
