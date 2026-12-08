"""Primitives on synthetic event lists — the edge rules the fixtures do not
isolate (docs/harness/metrics.md §4, §6)."""

import pytest

from harness.primitives import compute
from harness.reader import ConfigSchedule, RunFile, ScheduleEntry, TaskInfo


def task(id, name="x", arrive=0, depart=None, demand=None, period=None, targets=(), waits=(),
         first_op=None):
    """`waits`: the channel kinds of the task's WAITs in program order."""
    return TaskInfo(id=id, name=name, arrive=arrive, depart=depart, demand=demand,
                    period_us=period, wake_targets=list(targets), waits=list(waits),
                    first_op=first_op)


def runfile(t_end, tasks, chains=(), input_wakes=None, timer_wakes=None, event_wakes=None):
    """`input_wakes`, `timer_wakes`, `event_wakes`: per task, the times of its wake events on that channel, ascending."""
    return RunFile(workload_id="w", t_end=t_end,
                   tasks={t.id: t for t in tasks}, chains=[list(c) for c in chains],
                   input_wakes=input_wakes or {}, timer_wakes=timer_wakes or {}, event_wakes=event_wakes or {})


def schedule(*entries):
    """entries: (index, algorithm, params) — t_us and provenance do not matter here."""
    return ConfigSchedule(workload_id="w", condition="llm_full", entries=[
        ScheduleEntry(index=i, t_us=0, algorithm=alg, params=dict(params),
                      batch_bandwidth_cap=None, provenance="unmodified")
        for (i, alg, params) in entries])


MLFQ_2MS = {"num_queues": 3, "timeslice_us": 2000, "timeslice_growth": 2,
             "boost_interval_us": 100000}


def cfg(t, index, algorithm):
    return {"event": "config_applied", "t": t, "index": index, "algorithm": algorithm,
            "provenance": "unmodified"}


def rows_of(result, metric, entity=None):
    return [r for r in result.rows if r["metric"] == metric
            and (entity is None or r["entity"] == entity)]


def test_ready_without_run_start_before_t_end_is_dropped():
    run = runfile(1000, [task("a")])
    events = [
        {"event": "task_arrive", "t": 0, "task": "a", "source": "file"},
        {"event": "ready", "t": 0, "task": "a", "cause": "arrive"},
        {"event": "run_start", "t": 0, "task": "a"},
        {"event": "run_end", "t": 10, "task": "a", "reason": "block", "blocked_on": "wait"},
        {"event": "ready", "t": 900, "task": "a", "cause": "wake"},
        {"event": "run_start", "t": 1500, "task": "a"},          # past T_end
        {"event": "run_end", "t": 1600, "task": "a", "reason": "exit"},
        {"event": "task_end", "t": 1600, "task": "a", "reason": "exit"},
    ]
    r = compute(run, events)
    assert [(x["t"], x["value"]) for x in rows_of(r, "ready_wait", "a")] == [(0, 0)]
    assert rows_of(r, "completed", "a")[0]["value"] == 0      # exit past T_end
    assert rows_of(r, "turnaround", "a") == []
    assert rows_of(r, "cpu_delivered", "a")[0]["value"] == 10


def test_occupancy_open_at_t_end_is_clipped_and_preempts_counted():
    run = runfile(100, [task("h", demand=500)])
    events = [
        {"event": "task_arrive", "t": 0, "task": "h", "source": "file"},
        {"event": "ready", "t": 0, "task": "h", "cause": "arrive"},
        {"event": "run_start", "t": 0, "task": "h"},
        {"event": "run_end", "t": 30, "task": "h", "reason": "preempt"},
        {"event": "run_start", "t": 40, "task": "h"},
        {"event": "run_end", "t": 250, "task": "h", "reason": "preempt"},   # after T_end
    ]
    r = compute(run, events)
    assert rows_of(r, "cpu_delivered", "h")[0]["value"] == 30 + (100 - 40)
    assert rows_of(r, "preempt_count", "h")[0]["value"] == 1
    assert rows_of(r, "demand", "h")[0] == {"entity": "h", "metric": "demand",
                                            "t": 100, "value": 500}
    assert rows_of(r, "busy", "lane")[0]["value"] == 90


def test_spawned_child_turnaround_from_its_spawn_arrival():
    run = runfile(10000, [task("build", demand=200),
                          task("build.c1", arrive=None, demand=500)])
    events = [
        {"event": "task_arrive", "t": 0, "task": "build", "source": "file"},
        {"event": "ready", "t": 0, "task": "build", "cause": "arrive"},
        {"event": "run_start", "t": 0, "task": "build"},
        {"event": "run_end", "t": 100, "task": "build", "reason": "block", "blocked_on": "fork_slot"},
        {"event": "task_arrive", "t": 100, "task": "build.c1", "source": "spawn", "parent": "build"},
        {"event": "ready", "t": 100, "task": "build.c1", "cause": "arrive"},
        {"event": "run_start", "t": 100, "task": "build.c1"},
        {"event": "run_end", "t": 600, "task": "build.c1", "reason": "exit"},
        {"event": "task_end", "t": 600, "task": "build.c1", "reason": "exit"},
    ]
    r = compute(run, events)
    assert rows_of(r, "turnaround", "build.c1")[0] == {"entity": "build.c1", "metric": "turnaround",
                                                       "t": 600, "value": 500}
    assert rows_of(r, "completed", "build.c1")[0] == {"entity": "build.c1", "metric": "completed",
                                                      "t": 600, "value": 1}
    assert rows_of(r, "demand", "build.c1")[0]["value"] == 500


def test_no_demand_row_for_unbounded_program():
    run = runfile(100, [task("v", demand=None, period=50)], chains=[["v"]])
    events = [
        {"event": "task_arrive", "t": 0, "task": "v", "source": "file"},
        {"event": "ready", "t": 0, "task": "v", "cause": "arrive"},
        {"event": "run_start", "t": 0, "task": "v"},
        {"event": "ready", "t": 0, "task": "v", "cause": "timer_tick"},
        {"event": "run_end", "t": 10, "task": "v", "reason": "block", "blocked_on": "timer"},
        {"event": "deadline", "t": 10, "task": "v", "due": 50, "met": True, "slack_us": 40},
    ]
    r = compute(run, events)
    assert rows_of(r, "demand", "v") == []
    assert rows_of(r, "job", "v") == [{"entity": "v", "metric": "job", "t": 0, "value": 10,
                                       "period_us": 50, "skipped": 0}]
    assert r.guards == []


CHAIN_TASKS = [task("h", period=100, targets=["t"]), task("t", waits=["chain"] * 3)]


def _chain_trace(lines):
    """A two-stage chain h -> t, both arriving at 0, h's TIMER consuming tick 0 at once."""
    return [
        {"event": "task_arrive", "t": 0, "task": "h", "source": "file"},
        {"event": "task_arrive", "t": 0, "task": "t", "source": "file"},
        {"event": "ready", "t": 0, "task": "h", "cause": "arrive"},
        {"event": "ready", "t": 0, "task": "t", "cause": "arrive"},
        {"event": "run_start", "t": 0, "task": "h"},
        {"event": "ready", "t": 0, "task": "h", "cause": "timer_tick"},
        {"event": "run_end", "t": 5, "task": "h", "reason": "block", "blocked_on": "timer"},
        {"event": "run_start", "t": 5, "task": "t"},
        {"event": "ready", "t": 5, "task": "t", "cause": "wake"},
        {"event": "run_end", "t": 20, "task": "t", "reason": "block", "blocked_on": "wait"},
    ] + lines


def test_a_frame_still_running_at_t_end_is_no_chain_guard():
    """The head consumes tick 1 at 100 and the tail's iteration for it is still running at
    T_end = 110: not completed within the window (metrics doc §4), no job row, no guard
    (9.16 D3)."""
    run = runfile(110, CHAIN_TASKS, chains=[["h", "t"]])
    events = _chain_trace([
        {"event": "ready", "t": 100, "task": "h", "cause": "timer_tick"},
        {"event": "run_start", "t": 100, "task": "h"},
        {"event": "run_end", "t": 105, "task": "h", "reason": "block", "blocked_on": "timer"},
        {"event": "run_start", "t": 105, "task": "t"},
        {"event": "ready", "t": 105, "task": "t", "cause": "wake"},
        {"event": "run_end", "t": 125, "task": "t", "reason": "block", "blocked_on": "wait"},   # past T_end
    ])
    r = compute(run, events)
    assert [x["value"] for x in rows_of(r, "job", "h")] == [20]
    assert r.guards == []


def test_a_lost_wake_mid_run_is_not_caught_by_the_chain_guard():
    """The guard's stated weakness (metrics doc §6.2): the head consumes tick 1 at 100, the
    wake to the tail is lost, and the tail falls short as it would at T_end — no guard."""
    run = runfile(200, CHAIN_TASKS, chains=[["h", "t"]])
    events = _chain_trace([
        {"event": "ready", "t": 100, "task": "h", "cause": "timer_tick"},
        {"event": "run_start", "t": 100, "task": "h"},
        {"event": "run_end", "t": 105, "task": "h", "reason": "block", "blocked_on": "timer"},
        # the wake to t is lost: no ready(wake), no second iteration
    ])
    r = compute(run, events)
    assert [x["value"] for x in rows_of(r, "job", "h")] == [20]
    assert r.guards == []


def test_more_tail_completions_than_consumed_ticks_trips_the_chain_guard():
    """The head consumes one tick inside the window and the tail completes two iterations:
    a wake the head never sent."""
    run = runfile(90, CHAIN_TASKS, chains=[["h", "t"]])
    events = _chain_trace([
        {"event": "ready", "t": 30, "task": "t", "cause": "wake"},
        {"event": "run_start", "t": 30, "task": "t"},
        {"event": "run_end", "t": 40, "task": "t", "reason": "block", "blocked_on": "wait"},
    ])
    r = compute(run, events)
    assert any(g.startswith("chain h: tail t completed 2 iteration(s) for 1 consumed head tick(s)")
               for g in r.guards)


def test_deadline_disagreement_on_single_stage_is_a_guard():
    run = runfile(100, [task("v", period=50)], chains=[["v"]])
    events = [
        {"event": "task_arrive", "t": 0, "task": "v", "source": "file"},
        {"event": "ready", "t": 0, "task": "v", "cause": "arrive"},
        {"event": "run_start", "t": 0, "task": "v"},
        {"event": "ready", "t": 0, "task": "v", "cause": "timer_tick"},
        {"event": "run_end", "t": 10, "task": "v", "reason": "block", "blocked_on": "timer"},
        {"event": "deadline", "t": 12, "task": "v", "due": 50, "met": True, "slack_us": 38},
    ]
    r = compute(run, events)
    assert rows_of(r, "job", "v")[0]["value"] == 10
    assert any("deadline" in g for g in r.guards)


def test_config_interval_ignores_entries_at_or_after_t_end():
    run = runfile(100, [])
    events = [
        {"event": "config_applied", "t": 0, "index": 0, "algorithm": "MLFQ", "provenance": "fallback"},
        {"event": "config_applied", "t": 40, "index": 1, "algorithm": "EDF", "provenance": "held"},
        {"event": "config_applied", "t": 100, "index": 2, "algorithm": "FIFO", "provenance": "unmodified"},
    ]
    r = compute(run, events)
    assert [(x["t"], x["value"], x["provenance"], x["algorithm"], x["index"])
            for x in rows_of(r, "config_interval")] == [(0, 40, "fallback", "MLFQ", 0),
                                                        (40, 60, "held", "EDF", 1)]


def test_stimulus_guard_a_task_blocked_on_input_with_a_wake_sent_lost_it():
    """A task that ends blocked on an input WAIT while an input wake sent to it before
    then went unconsumed lost that wake (metrics doc §8)."""
    run = runfile(100, [task("e", waits=["input", "input"])], input_wakes={"e": [10, 50]})
    events = [
        {"event": "task_arrive", "t": 0, "task": "e", "source": "file"},
        {"event": "ready", "t": 0, "task": "e", "cause": "arrive"},
        {"event": "run_start", "t": 0, "task": "e"},
        {"event": "run_end", "t": 0, "task": "e", "reason": "block", "blocked_on": "wait"},
        {"event": "ready", "t": 10, "task": "e", "cause": "wake"},
        {"event": "run_start", "t": 10, "task": "e"},
        {"event": "run_end", "t": 12, "task": "e", "reason": "block", "blocked_on": "wait"},
        # blocked on its second input WAIT from 12; the keystroke at 50 never produced a ready line
    ]
    r = compute(run, events)
    assert r.guards == ["task e: blocked on an input WAIT at its end (t=100) with 1 input wake "
                        "event(s) sent before then unconsumed"]


def test_stimulus_guard_a_task_behind_its_program_at_its_end_is_no_guard():
    """A task that ends with keystrokes it has not reached — still running the RUN before its
    next input WAIT, or ready behind another task — is no guard: the shortfall is the
    schedule's, not a lost wake."""
    run = runfile(100, [task("e", depart=100, waits=["input", "input", "input"])],
                  input_wakes={"e": [10, 20, 30]})
    running = [
        {"event": "task_arrive", "t": 0, "task": "e", "source": "file"},
        {"event": "ready", "t": 0, "task": "e", "cause": "arrive"},
        {"event": "run_start", "t": 0, "task": "e"},
        {"event": "run_end", "t": 5, "task": "e", "reason": "block", "blocked_on": "wait"},
        {"event": "ready", "t": 10, "task": "e", "cause": "wake"},
        {"event": "run_start", "t": 10, "task": "e"},
        {"event": "run_end", "t": 100, "task": "e", "reason": "depart"},     # its RUN outlasts the segment
        {"event": "task_end", "t": 100, "task": "e", "reason": "depart"},
    ]
    assert compute(run, running).guards == []
    ready = running[:4] + [
        {"event": "ready", "t": 10, "task": "e", "cause": "wake"},
        {"event": "run_start", "t": 10, "task": "e"},
        {"event": "run_end", "t": 40, "task": "e", "reason": "preempt"},     # ready from 40 to its depart
        {"event": "task_end", "t": 100, "task": "e", "reason": "depart"},
    ]
    assert compute(run, ready).guards == []


def test_stimulus_guard_more_input_lines_than_wakes():
    run = runfile(1000, [task("e", waits=["input", "input"])], input_wakes={"e": [100]})
    guards = compute(run, _wake_events((100, 110), (200, 210))).guards
    assert guards == ["task e: 2 input ready(wake) line(s) for 1 input wake event(s) in the run file"]


def test_stimulus_guard_a_wait_first_task_never_woken():
    """A task whose first instruction is a WAIT blocks in its arrival step (metrics doc §11
    item 5); still blocked at its end with a keystroke sent, it lost it."""
    run = runfile(100, [task("e", waits=["input"], first_op="WAIT")], input_wakes={"e": [10]})
    events = [{"event": "task_arrive", "t": 0, "task": "e", "source": "file"}]
    assert compute(run, events).guards == [
        "task e: blocked on an input WAIT at its end (t=100) with 1 input wake event(s) sent "
        "before then unconsumed"]


def _wake_events(*wakes):
    """Task `e` arrives at 0 and blocks; each (ready_t, run_start_t) is one
    ready(wake) line, served by a 10 µs occupancy (run_start None: the line
    falls inside the previous occupancy, which it extends by 10 µs)."""
    events = [
        {"event": "task_arrive", "t": 0, "task": "e", "source": "file"},
        {"event": "ready", "t": 0, "task": "e", "cause": "arrive"},
        {"event": "run_start", "t": 0, "task": "e"},
    ]
    end = 5
    for ready_t, start in wakes:
        if start is None:
            events.append({"event": "ready", "t": ready_t, "task": "e", "cause": "wake"})
            end = ready_t + 10
            continue
        events.append({"event": "run_end", "t": end, "task": "e", "reason": "block",
                       "blocked_on": "wait"})
        events.append({"event": "ready", "t": ready_t, "task": "e", "cause": "wake"})
        events.append({"event": "run_start", "t": start, "task": "e"})
        end = start + 10
    events.append({"event": "run_end", "t": end, "task": "e", "reason": "block",
                   "blocked_on": "wait"})
    return events


def test_wake_rows_carry_the_channel_of_the_wait_they_complete():
    """9.5 D74: the k-th ready(wake) line of a task completes its k-th WAIT, so the
    row carries that WAIT's channel kind — a keystroke `input`, a measured timer
    wake `timer` — whether the line waited or fell inside an occupancy."""
    run = runfile(1000, [task("e", waits=["input", "timer", "timer", "input"])],
                  input_wakes={"e": [100, 400]})
    events = _wake_events((100, 130), (135, None), (300, 320), (400, 450))
    r = compute(run, events)
    assert [(x["t"], x["value"], x["cause"], x.get("channel"))
            for x in rows_of(r, "ready_wait", "e")] == [
        (0, 0, "arrive", None),
        (100, 30, "wake", "input"),
        (135, 0, "wake", "timer"),
        (300, 20, "wake", "timer"),
        (400, 50, "wake", "input"),
    ]
    assert r.guards == []


def test_stimulus_guard_counts_the_input_channel_only():
    """Timer wakes are ready(wake) lines too since D74: three lines for one
    keystroke among two timer wakes is no guard, and a keystroke lost among
    timer wakes still is."""
    events = _wake_events((100, 110), (200, 210), (300, 310))
    run = runfile(1000, [task("e", waits=["timer", "input", "timer"])], input_wakes={"e": [200]})
    assert compute(run, events).guards == []
    run = runfile(1000, [task("e", waits=["timer", "input", "timer", "input"])],
                  input_wakes={"e": [200, 400]})
    guards = compute(run, events).guards
    assert len(guards) == 1 and "blocked on an input WAIT" in guards[0] and "with 1 input" in guards[0]


def test_wake_line_past_the_programs_last_wait_is_a_guard():
    """A ready(wake) line with no WAIT left to complete has no channel: the trace
    and the run file disagree, and the row is written without one."""
    run = runfile(1000, [task("e", waits=["input"])], input_wakes={"e": [100]})
    r = compute(run, _wake_events((100, 110), (200, 210)))
    assert [(x["t"], x.get("channel")) for x in rows_of(r, "ready_wait", "e")] == [
        (0, None), (100, "input"), (200, None)]
    assert len(r.guards) == 1 and r.guards[0].startswith("task e:") and "WAIT" in r.guards[0]


# ------------------------------------------------------------ switch_window
# docs/harness/metrics.md §6.9 — one row per config_applied whose algorithm differs
# from the previous entry's; into MLFQ the window runs until the last hog has
# received W_single of CPU since t_apply (lane time, read from occupancies);
# 0 otherwise.

def _switch_events():
    """FIFO in force; at 1000 a switch into MLFQ lands. Alive at 1000: `a` (running,
    its occupancy ends in a preempt), `b` (pending, first occupancy ends in a
    preempt), `e` (pending, first occupancy ends in a block), `gone` (ended before).
    `late` arrives after the switch and is never counted."""
    return [
        cfg(0, 0, "MLFQ"), cfg(10, 1, "FIFO"),
        {"event": "task_arrive", "t": 0, "task": "gone", "source": "file"},
        {"event": "ready", "t": 0, "task": "gone", "cause": "arrive"},
        {"event": "run_start", "t": 0, "task": "gone"},
        {"event": "run_end", "t": 50, "task": "gone", "reason": "exit"},
        {"event": "task_end", "t": 50, "task": "gone", "reason": "exit"},
        {"event": "task_arrive", "t": 100, "task": "a", "source": "file"},
        {"event": "ready", "t": 100, "task": "a", "cause": "arrive"},
        {"event": "run_start", "t": 100, "task": "a"},
        {"event": "task_arrive", "t": 200, "task": "b", "source": "file"},
        {"event": "ready", "t": 200, "task": "b", "cause": "arrive"},
        {"event": "task_arrive", "t": 300, "task": "e", "source": "file"},
        {"event": "ready", "t": 300, "task": "e", "cause": "arrive"},
        cfg(1000, 2, "MLFQ"),
        {"event": "run_end", "t": 2000, "task": "a", "reason": "preempt"},
        {"event": "run_start", "t": 2000, "task": "b"},
        {"event": "run_end", "t": 3000, "task": "b", "reason": "preempt"},
        {"event": "run_start", "t": 3000, "task": "e"},
        {"event": "run_end", "t": 3200, "task": "e", "reason": "block", "blocked_on": "wait"},
        {"event": "task_arrive", "t": 3200, "task": "late", "source": "file"},
        {"event": "ready", "t": 3200, "task": "late", "cause": "arrive"},
        {"event": "run_start", "t": 3200, "task": "late"},
        {"event": "run_end", "t": 4200, "task": "late", "reason": "preempt"},
        {"event": "run_start", "t": 4200, "task": "a"},
        {"event": "run_end", "t": 10200, "task": "a", "reason": "preempt"},
        {"event": "run_start", "t": 10200, "task": "b"},
        {"event": "run_end", "t": 16200, "task": "b", "reason": "block", "blocked_on": "wait"},
    ]


def test_switch_into_mlfq_window_ends_when_the_last_hog_has_w_single_of_cpu():
    run = runfile(20000, [task("gone"), task("a", arrive=100), task("b", arrive=200),
                          task("e", arrive=300), task("late", arrive=3200)])
    sched = schedule((0, "MLFQ", MLFQ_2MS), (1, "FIFO", {}),
                     (2, "MLFQ", {"num_queues": 4, "timeslice_us": 1000,
                                  "timeslice_growth": 2, "boost_interval_us": 50000}))
    r = compute(run, _switch_events(), sched)
    sw = rows_of(r, "switch_window")
    # W_single = 1000 · (1 + 2 + 4) = 7000. Since t_apply = 1000:
    #   a: [1000,2000] 1000 + [4200,10200] 6000 → reaches 7000 at 10200
    #   b: [2000,3000] 1000 + [10200,16200] 6000 → reaches 7000 at 16200  (last hog)
    # window [1000, 16200] → value 15200
    assert sw == [
        {"entity": "schedule", "metric": "switch_window", "t": 10, "value": 0,
         "algorithm": "FIFO", "index": 1, "hogs": 0},          # into FIFO: only `gone` is alive at 10, and it exits
        {"entity": "schedule", "metric": "switch_window", "t": 1000, "value": 15200,
         "algorithm": "MLFQ", "index": 2, "hogs": 2},
    ]
    assert r.guards == []


def test_hog_that_never_receives_w_single_clips_the_window_at_t_end_with_a_guard():
    run = runfile(5000, [task("a", arrive=100)])
    sched = schedule((0, "MLFQ", MLFQ_2MS), (1, "FIFO", {}), (2, "MLFQ", MLFQ_2MS))  # W = 6000
    events = [cfg(0, 0, "MLFQ"), cfg(10, 1, "FIFO"),
              {"event": "task_arrive", "t": 100, "task": "a", "source": "file"},
              {"event": "ready", "t": 100, "task": "a", "cause": "arrive"},
              {"event": "run_start", "t": 100, "task": "a"},
              cfg(1000, 2, "MLFQ"),
              {"event": "run_end", "t": 2000, "task": "a", "reason": "preempt"},
              {"event": "run_start", "t": 2500, "task": "a"}]          # open at T_end: 1000 + 2500 < 6000
    r = compute(run, events, sched)
    assert [x["value"] for x in rows_of(r, "switch_window")] == [0, 4000]   # clipped: 5000 − 1000
    assert any("a" in g and "W_single" in g and "T_end" in g for g in r.guards)


def test_window_is_clipped_at_the_next_algorithm_switch():
    run = runfile(20000, [task("a", arrive=100)])
    sched = schedule((0, "MLFQ", MLFQ_2MS), (1, "FIFO", {}), (2, "MLFQ", MLFQ_2MS),
                     (3, "EDF", {"residual_timeslice_us": 2000}))
    events = [cfg(0, 0, "MLFQ"), cfg(10, 1, "FIFO"),
              {"event": "task_arrive", "t": 100, "task": "a", "source": "file"},
              {"event": "ready", "t": 100, "task": "a", "cause": "arrive"},
              {"event": "run_start", "t": 100, "task": "a"},
              cfg(1000, 2, "MLFQ"),
              {"event": "run_end", "t": 2000, "task": "a", "reason": "preempt"},
              {"event": "run_start", "t": 2500, "task": "a"},
              cfg(4000, 3, "EDF"),                                    # before a has its 6000
              {"event": "run_end", "t": 9000, "task": "a", "reason": "block", "blocked_on": "wait"}]
    r = compute(run, events, sched)
    assert [(x["t"], x["value"]) for x in rows_of(r, "switch_window")] == [(10, 0), (1000, 3000), (4000, 0)]
    assert any("a" in g and "index 3" in g for g in r.guards)


def test_w_single_rounds_down_to_whole_microseconds():
    run = runfile(10000, [task("a", arrive=100)])
    sched = schedule((0, "MLFQ", MLFQ_2MS), (1, "FIFO", {}),
                     (2, "MLFQ", {"num_queues": 3, "timeslice_us": 1001,
                                  "timeslice_growth": 1.5, "boost_interval_us": 50000}))
    events = [cfg(0, 0, "MLFQ"), cfg(10, 1, "FIFO"),
              {"event": "task_arrive", "t": 100, "task": "a", "source": "file"},
              {"event": "ready", "t": 100, "task": "a", "cause": "arrive"},
              {"event": "run_start", "t": 100, "task": "a"},
              cfg(1000, 2, "MLFQ"),
              {"event": "run_end", "t": 2000, "task": "a", "reason": "preempt"},
              {"event": "run_start", "t": 2500, "task": "a"},
              {"event": "run_end", "t": 6000, "task": "a", "reason": "block", "blocked_on": "wait"}]
    r = compute(run, events, sched)
    # W_single = 1001 · (1 + 1.5) = 2502.5 → 2502; a has 1000 by 2000, the rest at 2500 + 1502 = 4002
    assert [x["value"] for x in rows_of(r, "switch_window")] == [0, 3002]
    assert r.guards == []


def test_same_algorithm_entry_is_not_a_switch():
    run = runfile(10000, [task("a", arrive=100)])
    sched = schedule((0, "MLFQ", MLFQ_2MS), (1, "MLFQ", MLFQ_2MS))
    events = [cfg(0, 0, "MLFQ"),
              {"event": "task_arrive", "t": 100, "task": "a", "source": "file"},
              {"event": "ready", "t": 100, "task": "a", "cause": "arrive"},
              {"event": "run_start", "t": 100, "task": "a"},
              cfg(1000, 1, "MLFQ"),
              {"event": "run_end", "t": 2000, "task": "a", "reason": "preempt"}]
    r = compute(run, events, sched)
    assert rows_of(r, "switch_window") == []
    assert len(rows_of(r, "config_interval")) == 2


def test_boost_grid_restarts_at_a_same_algorithm_entry():
    """The simulator restarts MLFQ's boost timer at every applied MLFQ entry, a
    same-algorithm one included (`simulator/src/sim.cpp`: `apply_config` voids the
    policy timers and `Mlfq::start` arms the boost at the applied time + its
    `boost_interval_us`), so the boost grid restarts at the entry (metrics doc §6.10)."""
    run = runfile(30000, [task("a", arrive=100)])
    sched = schedule((0, "MLFQ", MLFQ_2MS), (1, "FIFO", {}),
                     (2, "MLFQ", {"num_queues": 3, "timeslice_us": 3000,         # W_single 9000
                                  "timeslice_growth": 2, "boost_interval_us": 5000}),
                     (3, "MLFQ", {"num_queues": 2, "timeslice_us": 500,          # W_single 500
                                  "timeslice_growth": 2, "boost_interval_us": 4000}))
    events = [cfg(0, 0, "MLFQ"), cfg(10, 1, "FIFO"),
              {"event": "task_arrive", "t": 100, "task": "a", "source": "file"},
              {"event": "ready", "t": 100, "task": "a", "cause": "arrive"},
              {"event": "run_start", "t": 100, "task": "a"},
              cfg(1000, 2, "MLFQ")]
    for t in range(2000, 30001, 1000):                    # a holds the lane, preempted every 1000 µs
        if t == 8000:
            events.append(cfg(8000, 3, "MLFQ"))           # same algorithm: the boost timer restarts
        events.append({"event": "run_end", "t": t, "task": "a", "reason": "preempt"})
        if t < 30000:
            events.append({"event": "run_start", "t": t, "task": "a"})
    r = compute(run, events, sched)
    # Entry 2's grid from 1000 by 5000 gives 6000 before entry 3 applies at 8000; entry 3's
    # from 8000 by 4000 gives 12000 … 28000 before T_end. The 6000 window (W_single 9000,
    # reached at 15000) is clipped at the next boost, 12000; the rest close 500 µs after
    # their instant. Kept on the switch's grid (1000 + k · 5000) they would fall at 6000
    # (clipped at 11000), 11000, 16000, 21000 and 26000.
    assert [(x["t"], x["value"], x["index"], x["hogs"]) for x in rows_of(r, "boost_window")] == [
        (6000, 6000, 2, 1), (12000, 500, 3, 1), (16000, 500, 3, 1), (20000, 500, 3, 1),
        (24000, 500, 3, 1), (28000, 500, 3, 1)]
    assert [(x["t"], x["value"]) for x in rows_of(r, "switch_window")] == [(10, 0), (1000, 9000)]
    assert r.guards == []


def test_switch_at_or_after_t_end_is_ignored():
    run = runfile(1000, [])
    sched = schedule((0, "MLFQ", MLFQ_2MS), (1, "EDF", {"residual_timeslice_us": 2000}))
    r = compute(run, [cfg(0, 0, "MLFQ"), cfg(1000, 1, "EDF")], sched)
    assert rows_of(r, "switch_window") == []


def test_hog_whose_first_run_end_is_past_t_end_is_not_counted():
    run = runfile(1500, [task("a", arrive=100)])
    sched = schedule((0, "MLFQ", MLFQ_2MS), (1, "FIFO", {}), (2, "MLFQ", MLFQ_2MS))
    events = [cfg(0, 0, "MLFQ"), cfg(10, 1, "FIFO"),
              {"event": "task_arrive", "t": 100, "task": "a", "source": "file"},
              {"event": "ready", "t": 100, "task": "a", "cause": "arrive"},
              {"event": "run_start", "t": 100, "task": "a"},
              cfg(1000, 2, "MLFQ"),
              {"event": "run_end", "t": 2000, "task": "a", "reason": "preempt"}]   # past T_end
    r = compute(run, events, sched)
    assert [(x["value"], x["hogs"]) for x in rows_of(r, "switch_window")] == [(0, 0), (0, 0)]


def test_switch_into_mlfq_without_a_schedule_is_a_guard_and_no_row():
    run = runfile(10000, [task("a", arrive=100)])
    events = [cfg(0, 0, "MLFQ"), cfg(10, 1, "FIFO"),
              {"event": "task_arrive", "t": 100, "task": "a", "source": "file"},
              {"event": "ready", "t": 100, "task": "a", "cause": "arrive"},
              {"event": "run_start", "t": 100, "task": "a"},
              cfg(1000, 2, "MLFQ"),
              {"event": "run_end", "t": 2000, "task": "a", "reason": "preempt"}]
    r = compute(run, events)                      # no schedule
    sw = rows_of(r, "switch_window")
    assert [(x["t"], x["algorithm"], x["value"]) for x in sw] == [(10, "FIFO", 0)]
    assert any("schedule" in g and "index 2" in g for g in r.guards)


def test_schedule_disagreeing_with_the_trace_is_a_guard():
    run = runfile(10000, [])
    sched = schedule((0, "MLFQ", MLFQ_2MS), (1, "FIFO", {}))
    r = compute(run, [cfg(0, 0, "MLFQ"), cfg(10, 1, "EDF")], sched)
    assert any("index 1" in g and "EDF" in g and "FIFO" in g for g in r.guards)
    r = compute(run, [cfg(0, 0, "MLFQ"), cfg(10, 3, "EDF")], sched)
    assert any("index 3" in g for g in r.guards)


# ---- the TIMER skip rule (metrics doc §6.2; 9.11 D3, D17; 9.14 decision 1)

def _timer_trace(lines):
    return [{"event": "task_arrive", "t": 0, "task": "v", "source": "file"},
            {"event": "ready", "t": 0, "task": "v", "cause": "arrive"}] + lines


def test_skipped_ticks_are_missed_job_rows_without_a_value():
    """A head that reaches its TIMER after two ticks passed consumes the latest and skips
    the one before: one job row per tick, the skipped one with no value and skipped 1."""
    run = runfile(1000, [task("v", period=100)], chains=[["v"]])
    # a TIMER reached at 250 with ticks 100 and 200 passed consumes 200 at once and skips 100:
    events = _timer_trace([
        {"event": "run_start", "t": 0, "task": "v"},
        {"event": "ready", "t": 0, "task": "v", "cause": "timer_tick"},           # tick 0 consumed at 0
        {"event": "deadline", "t": 250, "task": "v", "due": 100, "met": False, "slack_us": -150},   # job 0 missed
        {"event": "deadline", "t": 250, "task": "v", "due": 200, "met": False, "slack_us": -50},    # tick 1 skipped
        {"event": "ready", "t": 250, "task": "v", "cause": "timer_tick"},         # tick 2 consumed at 250
        {"event": "run_end", "t": 270, "task": "v", "reason": "block", "blocked_on": "timer"},
        {"event": "deadline", "t": 270, "task": "v", "due": 300, "met": True, "slack_us": 30},     # job 2 met
        {"event": "ready", "t": 300, "task": "v", "cause": "timer_tick"},         # tick 3 on time
        {"event": "run_start", "t": 300, "task": "v"},
        {"event": "run_end", "t": 310, "task": "v", "reason": "block", "blocked_on": "timer"},
        {"event": "deadline", "t": 310, "task": "v", "due": 400, "met": True, "slack_us": 90},
    ])
    r = compute(run, events)
    jobs = rows_of(r, "job", "v")
    assert [(j["t"], j.get("value"), j["skipped"]) for j in jobs] == [
        (0, 250, 0), (100, None, 1), (200, 70, 0), (300, 10, 0)]
    assert r.guards == []


def test_t0_is_the_first_timer_tick_line_at_the_arrival_not_the_first_dispatch():
    """A head arriving on a busy lane executes its leading TIMER in its arrival step: its first
    ready(timer_tick) line is at the arrival, before its first dispatch, and the grid starts
    there (metrics doc §11, item 4)."""
    run = runfile(1000, [task("v", period=100)], chains=[["v"]])
    events = _timer_trace([
        {"event": "ready", "t": 0, "task": "v", "cause": "timer_tick"},           # t0 = 0, tick 0, at the arrival
        {"event": "run_start", "t": 40, "task": "v"},                              # first dispatch: the lane frees at 40
        {"event": "run_end", "t": 50, "task": "v", "reason": "block", "blocked_on": "timer"},
        {"event": "deadline", "t": 50, "task": "v", "due": 100, "met": True, "slack_us": 50},
        {"event": "ready", "t": 100, "task": "v", "cause": "timer_tick"},         # tick 1 at 100
        {"event": "run_start", "t": 100, "task": "v"},
        {"event": "run_end", "t": 110, "task": "v", "reason": "block", "blocked_on": "timer"},
        {"event": "deadline", "t": 110, "task": "v", "due": 200, "met": True, "slack_us": 90},
    ])
    r = compute(run, events)
    assert [(j["t"], j["value"]) for j in rows_of(r, "job", "v")] == [(0, 50), (100, 10)]
    assert [(w["cause"], w["value"]) for w in rows_of(r, "ready_wait", "v") if w["t"] == 0] == \
        [("arrive", 40), ("timer_tick", 40)]                                      # both wait for the dispatch
    assert r.guards == []


def test_an_iteration_with_no_run_ends_when_its_tick_is_consumed():
    """A TIMER directly after the TIMER: the task consumes the tick and reaches its next
    TIMER at once, with no occupancy. The job completes at the consumption, and its ready
    line, followed by the next one with no run_start between, is a zero wait (metrics doc
    §6.1, §6.2) — the simulator's deadline line at that instant agrees."""
    run = runfile(1000, [task("v", period=100)], chains=[["v"]])
    events = [
        {"event": "task_arrive", "t": 0, "task": "v", "source": "file"},
        {"event": "deadline", "t": 0, "task": "v", "due": 100, "met": True, "slack_us": 100},
        {"event": "ready", "t": 0, "task": "v", "cause": "timer_tick"},           # job 0: no work
        {"event": "ready", "t": 100, "task": "v", "cause": "timer_tick"},         # job 1
        {"event": "run_start", "t": 130, "task": "v"},
        {"event": "deadline", "t": 140, "task": "v", "due": 200, "met": True, "slack_us": 60},
        {"event": "run_end", "t": 140, "task": "v", "reason": "block", "blocked_on": "timer"},
        {"event": "ready", "t": 200, "task": "v", "cause": "timer_tick"},         # job 2: no work
        {"event": "deadline", "t": 200, "task": "v", "due": 300, "met": True, "slack_us": 100},
        {"event": "ready", "t": 300, "task": "v", "cause": "timer_tick"},         # job 3
        {"event": "run_start", "t": 300, "task": "v"},
        {"event": "deadline", "t": 310, "task": "v", "due": 400, "met": True, "slack_us": 90},
        {"event": "run_end", "t": 310, "task": "v", "reason": "block", "blocked_on": "timer"},
    ]
    r = compute(run, events)
    assert [(j["t"], j["value"]) for j in rows_of(r, "job", "v")] == [(0, 0), (100, 40), (200, 0), (300, 10)]
    assert [(w["t"], w["value"]) for w in rows_of(r, "ready_wait", "v")] == [
        (0, 0), (100, 30), (200, 0), (300, 0)]
    assert r.guards == []


def test_a_skipped_ticks_deadline_line_is_read_by_met_alone():
    run = runfile(1000, [task("v", period=100)], chains=[["v"]])
    events = _timer_trace([
        {"event": "run_start", "t": 0, "task": "v"},
        {"event": "ready", "t": 0, "task": "v", "cause": "timer_tick"},
        {"event": "deadline", "t": 250, "task": "v", "due": 100, "met": False, "slack_us": -150},
        {"event": "deadline", "t": 250, "task": "v", "due": 200, "met": True, "slack_us": 0},      # wrong: skipped, says met
        {"event": "ready", "t": 250, "task": "v", "cause": "timer_tick"},
        {"event": "run_end", "t": 270, "task": "v", "reason": "block", "blocked_on": "timer"},
        {"event": "deadline", "t": 270, "task": "v", "due": 300, "met": True, "slack_us": 30},
    ])
    r = compute(run, events)
    assert [g for g in r.guards if "says met where tick 1 was skipped" in g]


def test_a_consumption_that_does_not_advance_the_tick_is_a_guard():
    run = runfile(1000, [task("v", period=100)], chains=[["v"]])
    events = _timer_trace([
        {"event": "run_start", "t": 0, "task": "v"},
        {"event": "ready", "t": 0, "task": "v", "cause": "timer_tick"},
        {"event": "run_end", "t": 10, "task": "v", "reason": "block", "blocked_on": "timer"},
        {"event": "ready", "t": 50, "task": "v", "cause": "timer_tick"},          # before tick 1 at 100: still tick 0
        {"event": "run_start", "t": 50, "task": "v"},
        {"event": "run_end", "t": 60, "task": "v", "reason": "block", "blocked_on": "timer"},
    ])
    r = compute(run, events)
    assert any("consumes tick 0, not after tick 0" in g for g in r.guards)


# ---- the hog test and the CPU-since reading on long runs (9.14 D14) --------------------------------------------

def test_the_hog_test_and_the_cpu_since_reading_match_their_scans_on_time_ordered_lists():
    """`run_ends` and `occupancy` are appended in trace order, so the first run end past an instant and the
    occupancy that reaches `need` are found by bisection; this pins them to the linear definitions (memo §4,
    §6.9) over random time-ordered lists, every instant between and on the entries."""
    import random
    from harness.primitives import _TaskState, _is_hog, _time_of_cpu_since

    def hog_scan(st, t):
        if st.arrive_t is None or st.arrive_t > t:
            return False
        if st.end is not None and st.end[0] <= t:
            return False
        first = next(((te, reason) for (te, reason) in st.run_ends if te > t), None)
        return first is not None and first[1] == "preempt"

    def cpu_since_scan(occupancy, t0, need):
        got = 0
        for (start, end) in occupancy:
            if end <= t0:
                continue
            start = max(start, t0)
            if got + (end - start) >= need:
                return start + (need - got)
            got += end - start
        return None

    rng = random.Random(914)
    for _ in range(200):
        t, occupancy, run_ends = 0, [], []
        for _ in range(rng.randint(0, 12)):
            start = t + rng.randint(1, 20)
            end = start + rng.randint(1, 20)
            occupancy.append((start, end))
            run_ends.append((end, rng.choice(("preempt", "block", "exit"))))
            t = end
        st = _TaskState(arrive_t=rng.choice((None, 0, 5)), end=rng.choice((None, (t + 3, "exit"), (t // 2 or 1, "exit"))),
                        run_ends=run_ends, occupancy=occupancy)
        instants = sorted({0, t, t + 10} | {x for (a, b) in occupancy for x in (a - 1, a, b - 1, b, b + 1)})
        for t_apply in instants:
            assert _is_hog(st, t_apply) == hog_scan(st, t_apply), (st, t_apply)
            for need in (1, 7, 30, 10_000):
                assert _time_of_cpu_since(occupancy, t_apply, need) == cpu_since_scan(occupancy, t_apply, need), \
                    (occupancy, t_apply, need)


# ------------------------------------------------------------ input_latency
# docs/harness/metrics.md §6.12 — one row per keystroke at its wake event, to the start of
# the service of the WAIT it completes; a keystroke its task never serves is censored

def test_input_latency_runs_from_the_keystroke_through_its_queueing():
    """Keystrokes queued while the task is mid-burst: their ready lines fall inside the
    occupancy and wait 0, their input_latency rows count the queueing."""
    run = runfile(1000, [task("e", waits=["input", "input", "input"])], input_wakes={"e": [100, 150, 160]})
    events = [
        {"event": "task_arrive", "t": 0, "task": "e", "source": "file"},
        {"event": "ready", "t": 100, "task": "e", "cause": "wake"},
        {"event": "run_start", "t": 120, "task": "e"},
        {"event": "ready", "t": 200, "task": "e", "cause": "wake"},       # keystroke 150, queued
        {"event": "ready", "t": 230, "task": "e", "cause": "wake"},       # keystroke 160, queued
        {"event": "run_end", "t": 260, "task": "e", "reason": "block", "blocked_on": "wait"},
    ]
    r = compute(run, events)
    assert [(x["t"], x["value"]) for x in rows_of(r, "ready_wait", "e")] == [(100, 20), (200, 0), (230, 0)]
    assert [(x["t"], x["value"], x["censored"]) for x in rows_of(r, "input_latency", "e")] == [
        (100, 20, 0), (150, 50, 0), (160, 70, 0)]
    assert r.guards == []


def test_input_latency_censors_a_keystroke_never_served():
    """A keystroke the task never reaches before its depart is censored at the depart; one
    whose line is still waiting for the lane at T_end is censored at T_end."""
    run = runfile(1000, [task("e", depart=500, waits=["input", "input"])], input_wakes={"e": [100, 300]})
    events = [
        {"event": "task_arrive", "t": 0, "task": "e", "source": "file"},
        {"event": "ready", "t": 100, "task": "e", "cause": "wake"},
        {"event": "run_start", "t": 100, "task": "e"},
        {"event": "run_end", "t": 500, "task": "e", "reason": "depart"},   # still in the first keystroke's RUN
        {"event": "task_end", "t": 500, "task": "e", "reason": "depart"},
    ]
    r = compute(run, events)
    assert [(x["t"], x["value"], x["censored"]) for x in rows_of(r, "input_latency", "e")] == [
        (100, 0, 0), (300, 200, 1)]
    assert r.guards == []
    run = runfile(1000, [task("e", waits=["input"])], input_wakes={"e": [900]})
    events = [
        {"event": "task_arrive", "t": 0, "task": "e", "source": "file"},
        {"event": "ready", "t": 900, "task": "e", "cause": "wake"},
        {"event": "run_start", "t": 1200, "task": "e"},                    # past T_end
        {"event": "run_end", "t": 1300, "task": "e", "reason": "block", "blocked_on": "wait"},
    ]
    r = compute(run, events)
    assert [(x["t"], x["value"], x["censored"]) for x in rows_of(r, "input_latency", "e")] == [(900, 100, 1)]


# ------------------------------------------------------------ app_latency
# docs/harness/metrics.md §6.13 — the same rule on a timer channel: one row per timer wake
# at its wake event, the k-th timer line serving the k-th timer wake, beside the keystrokes

def test_app_latency_pairs_timer_wakes_with_timer_lines_beside_the_keystrokes():
    """Timer and input wakes held mid-burst pair with their own channel's lines in order (the
    timer wake at 150 finds none held, so it is held, not dropped); a timer wake still held at the
    depart is censored there."""
    run = runfile(1000, [task("e", depart=500, waits=["timer", "input", "timer", "timer", "timer"])],
                  input_wakes={"e": [120]}, timer_wakes={"e": [100, 150, 400, 480]})
    events = [
        {"event": "task_arrive", "t": 0, "task": "e", "source": "file"},
        {"event": "ready", "t": 100, "task": "e", "cause": "wake"},
        {"event": "run_start", "t": 110, "task": "e"},
        {"event": "ready", "t": 200, "task": "e", "cause": "wake"},       # keystroke 120, queued
        {"event": "ready", "t": 210, "task": "e", "cause": "wake"},       # timer wake 150, queued
        {"event": "run_end", "t": 300, "task": "e", "reason": "block", "blocked_on": "wait"},
        {"event": "ready", "t": 400, "task": "e", "cause": "wake"},
        {"event": "run_start", "t": 450, "task": "e"},
        {"event": "run_end", "t": 500, "task": "e", "reason": "depart"},   # timer wake 480 never reached
        {"event": "task_end", "t": 500, "task": "e", "reason": "depart"},
    ]
    r = compute(run, events)
    assert [(x["t"], x["value"], x["channel"]) for x in rows_of(r, "ready_wait", "e")] == [
        (100, 10, "timer"), (200, 0, "input"), (210, 0, "timer"), (400, 50, "timer")]
    assert [(x["t"], x["value"], x["censored"], x["channel"], x["skipped"]) for x in rows_of(r, "app_latency", "e")] == [
        (100, 10, 0, "timer", 0), (150, 60, 0, "timer", 0), (400, 50, 0, "timer", 0), (480, 20, 1, "timer", 0)]
    assert [(x["t"], x["value"], x["censored"]) for x in rows_of(r, "input_latency", "e")] == [(120, 80, 0)]
    assert r.guards == []


# app_latency on a timer channel (2026-10-31, timer wakes by origin, decisions 2, 3, 5): one wake
# held; one arriving while it is held is dropped — its wake_drop line names it, its WAIT is passed
# without a line, and its row runs to the held wake's service, marked skipped

def test_a_dropped_timer_wake_is_passed_and_scored_to_the_held_wakes_service():
    run = runfile(1000, [task("e", waits=["timer", "timer", "timer", "timer"])],
                  timer_wakes={"e": [100, 150, 160, 400]})
    events = [
        {"event": "task_arrive", "t": 0, "task": "e", "source": "file"},
        {"event": "ready", "t": 100, "task": "e", "cause": "wake"},
        {"event": "run_start", "t": 110, "task": "e"},
        {"event": "wake_drop", "t": 160, "task": "e", "channel": "timer:e"},   # 150 held
        {"event": "ready", "t": 300, "task": "e", "cause": "wake"},           # 150, from the mailbox
        {"event": "run_end", "t": 350, "task": "e", "reason": "block", "blocked_on": "wait"},   # 160's pair passed
        {"event": "ready", "t": 400, "task": "e", "cause": "wake"},
        {"event": "run_start", "t": 420, "task": "e"},
        {"event": "run_end", "t": 430, "task": "e", "reason": "block", "blocked_on": "wait"},
    ]
    r = compute(run, events)
    assert [(x["t"], x["value"], x["censored"], x["skipped"]) for x in rows_of(r, "app_latency", "e")] == [
        (100, 10, 0, 0), (150, 150, 0, 0), (160, 140, 0, 1), (400, 20, 0, 0)]
    assert r.guards == []


def test_event_wakes_queue_with_depth_as_keystrokes_do():
    run = runfile(1000, [task("e", waits=["event", "event", "event"])], event_wakes={"e": [100, 120, 130]})
    events = [
        {"event": "task_arrive", "t": 0, "task": "e", "source": "file"},
        {"event": "ready", "t": 100, "task": "e", "cause": "wake"},
        {"event": "run_start", "t": 100, "task": "e"},
        {"event": "ready", "t": 200, "task": "e", "cause": "wake"},   # 120, held
        {"event": "ready", "t": 250, "task": "e", "cause": "wake"},   # 130, held behind it
        {"event": "run_end", "t": 300, "task": "e", "reason": "block", "blocked_on": "wait"},
    ]
    r = compute(run, events)
    assert [(x["t"], x["value"], x["channel"], x["skipped"]) for x in rows_of(r, "app_latency", "e")] == [
        (100, 0, "event", 0), (120, 80, "event", 0), (130, 120, "event", 0)]
    assert r.guards == []


def test_a_wake_drop_with_none_held_or_naming_no_wake_is_a_guard():
    run = runfile(1000, [task("e", waits=["timer", "timer", "timer"])], timer_wakes={"e": [100, 150, 300]})
    events = [
        {"event": "task_arrive", "t": 0, "task": "e", "source": "file"},
        {"event": "ready", "t": 100, "task": "e", "cause": "wake"},
        {"event": "run_start", "t": 110, "task": "e"},
        {"event": "run_end", "t": 120, "task": "e", "reason": "block", "blocked_on": "wait"},
        {"event": "wake_drop", "t": 150, "task": "e", "channel": "timer:e"},   # the task waits: nothing held
        {"event": "wake_drop", "t": 170, "task": "e", "channel": "timer:e"},   # no timer wake at 170
        {"event": "ready", "t": 300, "task": "e", "cause": "wake"},
        {"event": "run_start", "t": 300, "task": "e"},
        {"event": "run_end", "t": 310, "task": "e", "reason": "block", "blocked_on": "wait"},
    ]
    r = compute(run, events)
    assert any("wake_drop at t=150 with no timer wake held" in g for g in r.guards)
    assert any("wake_drop at t=170 names no timer wake" in g for g in r.guards)


def test_a_timer_wake_neither_served_nor_dropped_at_a_blocked_end_is_lost():
    run = runfile(1000, [task("e", depart=900, waits=["timer", "timer"])], timer_wakes={"e": [100, 500]})
    events = [
        {"event": "task_arrive", "t": 0, "task": "e", "source": "file"},
        {"event": "ready", "t": 100, "task": "e", "cause": "wake"},
        {"event": "run_start", "t": 100, "task": "e"},
        {"event": "run_end", "t": 110, "task": "e", "reason": "block", "blocked_on": "wait"},
        {"event": "task_end", "t": 900, "task": "e", "reason": "depart"},   # 500 never consumed
    ]
    r = compute(run, events)
    assert any("blocked on a timer WAIT at its end" in g for g in r.guards)


# ---- 10.4 decision 3: the drop count by bisection against the count it replaced

def _drop_wake_reference(times, t, dropped, timer_ready):
    """The count as it stood before 10.4: every earlier drop counted for each candidate wake."""
    import bisect
    same = [j for j in range(bisect.bisect_left(times, t), bisect.bisect_right(times, t)) if j not in dropped]
    if not same:
        return None, "unnamed"
    held = lambda j: j - sum(1 for d in dropped if d < j) - timer_ready
    j = next((j for j in same if held(j) >= 1), None)
    if j is None:
        return same[-1], "none_held"
    return j, None


def test_drop_wake_matches_the_reference_count_on_generated_sequences():
    import random
    from harness.primitives import drop_wake
    rng = random.Random(104)
    seen = set()
    for _case in range(400):
        n = rng.randint(1, 60)
        times = sorted(rng.choice(range(0, 40, rng.choice((1, 2, 5)))) for _ in range(n))   # ties among them
        dropped, dropped_sorted, timer_ready = set(), [], 0
        for _step in range(rng.randint(1, 80)):
            if rng.random() < 0.3:
                timer_ready += 1                     # a timer line completed a WAIT
                continue
            # a drop at one of the wakes' times, or at a time no wake has
            t = rng.choice(times) if rng.random() < 0.85 else rng.choice((41, 43, -1))
            got = drop_wake(times, t, dropped, dropped_sorted, timer_ready)
            want = _drop_wake_reference(times, t, dropped, timer_ready)
            assert got == want, (times, t, sorted(dropped), timer_ready)
            seen.add(got[1])
            if got[1] == "unnamed":
                continue
            dropped.add(got[0])
            import bisect
            bisect.insort(dropped_sorted, got[0])
    assert seen == {None, "unnamed", "none_held"}            # both guard branches were reached


def test_a_replayed_applications_keystroke_runs_to_its_input_serving_threads_service():
    """13.3 (decision 14; changelog D3): the keystroke wakes the delivering thread `e.t000`; the chain hops through
    `e.t001` to the input-serving thread `e.t002`, whose k-th `serve` line starts the k-th keystroke's service. The
    row is the application's, under its instance id, and runs to that service; a thread's own outside wake (on its
    event channel) is not a row."""
    tasks = [task("e.t000", waits=["input", "event"]), task("e.t001", waits=["hop", "event"]),
             task("e.t002", waits=["serve", "event"])]
    run = runfile(1000, tasks, input_wakes={"e.t000": [100]}, event_wakes={"e.t002": [600]})
    run.apps = {"e": {"deliver": "e.t000", "serve": "e.t002", "threads": ["e.t000", "e.t001", "e.t002"]}}
    events = [{"event": "task_arrive", "t": 0, "task": t, "source": "file"} for t in ("e.t000", "e.t001", "e.t002")]
    events += [
        {"event": "ready", "t": 100, "task": "e.t000", "cause": "wake"},
        {"event": "run_start", "t": 100, "task": "e.t000"},
        {"event": "ready", "t": 140, "task": "e.t001", "cause": "wake"},
        {"event": "run_end", "t": 150, "task": "e.t000", "reason": "block", "blocked_on": "wait"},
        {"event": "run_start", "t": 150, "task": "e.t001"},
        {"event": "ready", "t": 180, "task": "e.t002", "cause": "wake"},
        {"event": "run_end", "t": 200, "task": "e.t001", "reason": "block", "blocked_on": "wait"},
        {"event": "run_start", "t": 300, "task": "e.t002"},
        {"event": "run_end", "t": 340, "task": "e.t002", "reason": "block", "blocked_on": "wait"},
        {"event": "ready", "t": 600, "task": "e.t002", "cause": "wake"},
        {"event": "run_start", "t": 600, "task": "e.t002"},
        {"event": "run_end", "t": 610, "task": "e.t002", "reason": "block", "blocked_on": "wait"},
    ]
    r = compute(run, events)
    assert [(x["entity"], x["t"], x["value"], x["censored"]) for x in rows_of(r, "input_latency")] == [("e", 100, 200, 0)]
    assert rows_of(r, "app_latency") == []
    assert r.guards == []


def test_a_replayed_application_whose_delivering_thread_serves_has_its_rows_under_its_instance_id():
    """13.3: Writer's main thread is woken by the keystroke and serves it itself — no other thread waits on an
    `input:` channel — so the row is the delivering thread's input line, under the application's instance id."""
    tasks = [task("w.t000", waits=["input", "event"]), task("w.t001", waits=["event"])]
    run = runfile(1000, tasks, input_wakes={"w.t000": [100]})
    run.apps = {"w": {"deliver": "w.t000", "serve": None, "threads": ["w.t000", "w.t001"]}}
    events = [{"event": "task_arrive", "t": 0, "task": t, "source": "file"} for t in ("w.t000", "w.t001")]
    events += [
        {"event": "ready", "t": 100, "task": "w.t000", "cause": "wake"},
        {"event": "run_start", "t": 130, "task": "w.t000"},
        {"event": "run_end", "t": 160, "task": "w.t000", "reason": "block", "blocked_on": "wait"},
    ]
    r = compute(run, events)
    assert [(x["entity"], x["t"], x["value"], x["censored"]) for x in rows_of(r, "input_latency")] == [("w", 100, 30, 0)]
    assert r.guards == []


def test_a_replayed_applications_outside_events_and_timer_wakes_are_its_app_latency_rows():
    """13.3 (decision 14; changelog D17): a pointer event wakes the X reader `k.t000` (`app:k.t000@in`) and reaches the
    input-serving thread `k.t001` through one hop, on `app:k.t001`; a timer wakes `k.t001` itself (`app:k.t001`). In time order the
    k-th of them is served by `k.t001`'s k-th `app` line: each row runs to that service, a wait at the hop inside
    it, under the application's instance id; the thread's other outside wakes (its event channel) are not rows."""
    tasks = [task("k.t000", waits=["apphop", "event"]), task("k.t001", waits=["app", "app", "event"])]
    run = runfile(1000, tasks, event_wakes={"k.t001": [700]})
    run.app_wakes = {"k.t000": [100], "k.t001": [50]}
    run.apps = {"k": {"deliver": None, "serve": None, "app_serve": "k.t001", "threads": ["k.t000", "k.t001"]}}
    events = [{"event": "task_arrive", "t": 0, "task": t, "source": "file"} for t in ("k.t000", "k.t001")]
    events += [
        {"event": "ready", "t": 50, "task": "k.t001", "cause": "wake"},
        {"event": "run_start", "t": 60, "task": "k.t001"},
        {"event": "run_end", "t": 70, "task": "k.t001", "reason": "block", "blocked_on": "wait"},
        {"event": "ready", "t": 100, "task": "k.t000", "cause": "wake"},
        {"event": "run_start", "t": 100, "task": "k.t000"},
        {"event": "ready", "t": 110, "task": "k.t001", "cause": "wake"},
        {"event": "run_end", "t": 120, "task": "k.t000", "reason": "block", "blocked_on": "wait"},
        {"event": "run_start", "t": 400, "task": "k.t001"},
        {"event": "run_end", "t": 420, "task": "k.t001", "reason": "block", "blocked_on": "wait"},
        {"event": "ready", "t": 700, "task": "k.t001", "cause": "wake"},
        {"event": "run_start", "t": 700, "task": "k.t001"},
        {"event": "run_end", "t": 710, "task": "k.t001", "reason": "block", "blocked_on": "wait"},
    ]
    r = compute(run, events)
    assert [(x["entity"], x["t"], x["value"], x["censored"], x["channel"]) for x in rows_of(r, "app_latency")] == \
        [("k", 50, 10, 0, "app"), ("k", 100, 300, 0, "app")]
    assert r.guards == []


def test_a_periodic_entry_s_job_is_one_cycle_of_its_reference_thread():
    """13.3 (decision 15; changelog D22): job k starts at the reference thread's k-th cycle wake, is due at the
    (k+1)-th, and completes when the thread reaches its (k+1)-th cycle WAIT — at its block there, or at once where the
    next cycle's wake came while it still worked: the row the entry's, under its instance id."""
    tasks = [task("v.t001", waits=["cycle", "event", "cycle", "cycle"])]
    run = runfile(100000, tasks)
    run.cycle_wakes = {"v.t001": [0, 1000, 2000]}
    run.apps = {"v": {"deliver": None, "serve": None, "app_serve": None, "threads": ["v.t001"]}}
    events = [{"event": "task_arrive", "t": 0, "task": "v.t001", "source": "file"},
              {"event": "ready", "t": 0, "task": "v.t001", "cause": "wake"},          # cycle 0 starts
              {"event": "run_start", "t": 0, "task": "v.t001"},
              {"event": "run_end", "t": 300, "task": "v.t001", "reason": "block", "blocked_on": "wait"},
              {"event": "ready", "t": 400, "task": "v.t001", "cause": "wake"},        # a recorded wake inside it
              {"event": "run_start", "t": 400, "task": "v.t001"},
              {"event": "run_end", "t": 600, "task": "v.t001", "reason": "block", "blocked_on": "wait"},  # done at 600
              {"event": "ready", "t": 1000, "task": "v.t001", "cause": "wake"},       # cycle 1 starts
              {"event": "run_start", "t": 1000, "task": "v.t001"},
              {"event": "ready", "t": 2300, "task": "v.t001", "cause": "wake"},       # cycle 2's wake held: reached at 2300
              {"event": "run_end", "t": 2400, "task": "v.t001", "reason": "block", "blocked_on": "wait"}]
    r = compute(run, events)
    assert [(x["entity"], x["t"], x["value"], x["period_us"]) for x in rows_of(r, "job")] == \
        [("v", 0, 600, 1000), ("v", 1000, 1300, 1000)]
    assert r.guards == []


def test_a_replayed_batch_job_s_lifetime_rows_are_its_instance_s():
    """13.3 D31: a batch job's thread tasks each exit; the job's arrival is the earliest of theirs, its CPU and demand
    their sums, and it completes when the last exits — its turnaround to that exit, under its instance id. A job
    with a thread still alive at T_end is not completed."""
    tasks = [task("b.t000", arrive=100, demand=300, waits=[]), task("b.t001", arrive=100, demand=200, waits=["edge"])]
    run = runfile(10000, tasks)
    run.apps = {"b": {"deliver": None, "serve": None, "app_serve": None, "threads": ["b.t000", "b.t001"], "job": True}}
    events = [{"event": "task_arrive", "t": 100, "task": t, "source": "file"} for t in ("b.t000", "b.t001")]
    events += [
        {"event": "ready", "t": 100, "task": "b.t000", "cause": "arrive"},
        {"event": "run_start", "t": 100, "task": "b.t000"},
        {"event": "run_end", "t": 400, "task": "b.t000", "reason": "exit"},
        {"event": "task_end", "t": 400, "task": "b.t000", "reason": "exit"},
        {"event": "ready", "t": 400, "task": "b.t001", "cause": "wake"},
        {"event": "run_start", "t": 400, "task": "b.t001"},
        {"event": "run_end", "t": 600, "task": "b.t001", "reason": "exit"},
        {"event": "task_end", "t": 600, "task": "b.t001", "reason": "exit"},
    ]
    r = compute(run, events)
    got = {x["metric"]: (x["t"], x["value"]) for x in r.rows if x["entity"] == "b"}
    assert got == {"arrival": (10000, 100), "cpu_delivered": (10000, 500), "demand": (10000, 500),
                   "completed": (600, 1), "turnaround": (600, 500)}
    r = compute(run, events[:-2])
    got = {x["metric"]: (x["t"], x["value"]) for x in r.rows if x["entity"] == "b"}
    assert got["completed"] == (10000, 0) and "turnaround" not in got


def test_a_replayed_application_whose_threads_park_has_no_instance_lifetime_rows():
    """13.3 D31: an application whose thread tasks end parked (not every one in EXIT) is no batch job: no instance
    lifetime rows."""
    run = runfile(1000, [task("e.t000", waits=["event"])])
    run.apps = {"e": {"deliver": None, "serve": None, "app_serve": None, "threads": ["e.t000"], "job": False}}
    events = [{"event": "task_arrive", "t": 0, "task": "e.t000", "source": "file"}]
    assert [x for x in compute(run, events).rows if x["entity"] == "e"] == []
