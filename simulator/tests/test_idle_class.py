#!/usr/bin/env python3
"""Conformance item (e) of the RQ0 gate spec (harness/experiments/rq0-gate.yaml,
`simulator-conformance`), black-box on the binary: the strict idle class, an idle task running only
when no other-class task is runnable and preempted at once when one wakes, under every algorithm
(docs/memos/2026-10-08-declared-scheduling-class.md §2).

    python3 simulator/tests/test_idle_class.py [path/to/sim]      # default simulator/src/sim

One workload, run under MLFQ, FIFO, EDF and CFS, with no context-switch cost:

- `idler`, declared idle, arrives first with more work than the window holds, so it is runnable
  throughout and holds the lane whenever the algorithm alone would give it;
- `ui`, a normal task woken every 10 ms for 3 ms — a wake comes while the idler holds the lane;
- `hog`, a normal task that sleeps 300 ms and then runs 200 ms, a CPU-bound stretch with no wake
  in it.

Asserted under each algorithm: no occupancy of the idler overlaps a span over which a normal task
is runnable (from the ready line that makes it runnable to the run_end that blocks or ends it); the
idler leaves the lane at the very µs of each wake that comes while it holds it, with
run_end(preempt) — at least one such wake, or the test proves nothing; and the lane is busy over
the whole window, the idler taking every gap (the band is below the algorithm, not a hole in it).
"""
import sys

import blackbox as bb

END = 1_000_000
PERIOD, BURST = 10_000, 3_000


def workload():
    ui = [{"op": "LOOP", "count": "unbounded", "body": [{"op": "WAIT", "channel": "input:ui"}, {"op": "RUN", "us": BURST}]}]
    return ([{"op": "arrive", "t": 0, "id": "idler", "name": "idler", "depart": END, "declared_class": "idle",
              "program": [{"op": "RUN", "us": 5 * END}, {"op": "EXIT"}]},
             {"op": "arrive", "t": 0, "id": "ui", "name": "ui", "depart": END, "program": ui},
             {"op": "arrive", "t": 0, "id": "hog", "name": "hog", "depart": END,
              "program": [{"op": "SLEEP", "us": 300_000}, {"op": "RUN", "us": 200_000}, {"op": "EXIT"}]}]
            + [{"op": "wake", "t": t, "channel": "input:ui", "target": "ui"} for t in range(5_000, END, PERIOD)])


def check(sim, algorithm):
    tr = bb.run(sim, f"idle-{algorithm.lower()}", workload(), [bb.entry(algorithm)])
    occ = bb.occupancies(tr)
    idle_occ = [(s, e, why) for task, s, e, why in occ if task == "idler"]
    spans = [(task, a, b) for task in ("ui", "hog") for a, b in bb.runnable_intervals(tr, task)]
    overlap = [(task, a, b, s, e) for task, a, b in spans for s, e, _ in idle_occ if max(a, s) < min(b, e)]
    assert not overlap, (f"{algorithm}: the idler held the lane while a normal task was runnable — "
                         f"(task, runnable from, to, idler from, to) {overlap[:3]}")
    wakes = [e["t"] for e in tr if e["event"] == "ready" and e["task"] == "ui"]
    at_wake = [(s, e, why) for s, e, why in idle_occ if e in wakes and s < e]
    assert at_wake, f"{algorithm}: no wake came while the idler held the lane — the preemption is not exercised"
    late = [(s, e, why) for s, e, why in at_wake if why != "preempt"]
    assert not late, f"{algorithm}: the idler left the lane at a wake other than by preemption: {late[:3]}"
    busy = sum(e - s for _task, s, e, _ in occ)
    assert busy == END, f"{algorithm}: the lane was free for {END - busy} µs with the idler runnable throughout"
    hog_cpu = bb.cpu(tr, "hog")
    assert hog_cpu == 200_000, f"{algorithm}: the hog received {hog_cpu} µs of its 200 000"
    return f"{algorithm} idler preempted at {len(at_wake)} wakes, {bb.cpu(tr, 'idler')} µs in the gaps"


def test_strict_idle_class(sim):
    done, failed = [], []
    for a in bb.ALGORITHMS:               # every algorithm judged, so a failure names each one it holds in
        try:
            done.append(check(sim, a))
        except AssertionError as e:
            failed.append(str(e))
    assert not failed, " | ".join(failed)
    return "; ".join(done)


def self_switches(tr):
    """Same-µs run_end(preempt) → run_start of the same task: a preemption that changed nothing. Read
    on the lines the harness reads — an x_idle_park line falls between the two"""
    out, prev = [], None
    for e in bb.kept(tr):
        if (prev is not None and prev["event"] == "run_end" and prev["reason"] == "preempt"
                and e["event"] == "run_start" and e["task"] == prev["task"] and e["t"] == prev["t"]):
            out.append(e["t"])
        prev = e
    return out


def test_idle_never_preempts(sim):
    """Stage AK: a task the idle band holds out never preempts. A normal task runs 20 ms and sleeps
    2 ms; in each gap an idle task runs 1 ms and sleeps 7 ms, so it wakes while the hog holds the lane
    — at MLFQ's top level, with CFS's sleeper credit — and the algorithm alone would hand it the lane.
    The band holds it out, so the holder keeps the lane: no run_end(preempt) of the hog at all, and no
    zero-length self-switch anywhere."""
    ev = [{"op": "arrive", "t": 0, "id": "hog", "name": "hog", "depart": END,
           "program": [{"op": "LOOP", "count": "unbounded",
                        "body": [{"op": "RUN", "us": 20000}, {"op": "SLEEP", "us": 2000}]}]},
          {"op": "arrive", "t": 0, "id": "tick", "name": "tick", "depart": END, "declared_class": "idle",
           "program": [{"op": "LOOP", "count": "unbounded",
                        "body": [{"op": "SLEEP", "us": 7000}, {"op": "RUN", "us": 1000}]}]}]
    done, failed = [], []
    for a in bb.ALGORITHMS:
        tr = bb.run(sim, f"idle-held-{a.lower()}", ev, [bb.entry(a)])
        wakes = sum(1 for e in tr if e["event"] == "ready" and e["task"] == "tick" and e["cause"] == "sleep_end")
        pre = [s for t, _s, s, why in bb.occupancies(tr) if t == "hog" and why == "preempt"]
        ss = self_switches(tr)
        if wakes < 10:
            failed.append(f"{a}: only {wakes} idle wakes — the test proves nothing")
        elif pre or ss:
            failed.append(f"{a}: the hog preempted {len(pre)} times, {len(ss)} self-switches, first {(pre + ss)[:3]}")
        else:
            done.append(f"{a} {wakes} idle wakes, hog never preempted")
    assert not failed, " | ".join(failed)
    return "; ".join(done)


if __name__ == "__main__":
    sys.exit(bb.main([("e", test_strict_idle_class), ("e-held", test_idle_never_preempts)], sys.argv))
