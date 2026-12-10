#!/usr/bin/env python3
"""Stage AJ (13.4), black-box on the binary: a WAIT on a task's own `cycle:` channel seeds B2's periodic class as
a TIMER does, each cycle's job due at the next cycle start (the 13.3 changelog's D22; docs/harness/metrics.md §6.2,
a replayed periodic entry's job).

    python3 simulator/tests/test_cycle_class.py [path/to/sim]      # default simulator/src/sim

Under EDF, the cap null. `ref` starts a cycle at each exogenous wake on `cycle:ref` — 1 000, 21 000 and 41 000 µs —
runs 3 ms and WAKEs stage `s1`, which runs 4 ms. `bulk`, with no TIMER and no cycle, arrives at 0 with more work
than the window holds: EDF's residual class, holding the lane when each cycle starts.

(1) The deadline class: `ref` takes the lane from `bulk` at its first cycle start, and `s1`, which `ref` woke, runs
    before `bulk` again — neither waits for the residual task's slice.
(2) The job's deadline is the next cycle start, pinned to the µs by a probe: a periodic task that arrives while
    `ref` runs its first cycle (at 2 000 µs). EDF preempts the holder only for an earlier deadline and a tie does not
    preempt, so a probe due at 20 999 µs takes the lane from `ref` at once and a probe due at 21 000 µs does not.
(3) The last cycle start, with no next start in the file, opens no deadline (a cycle with no next start has no
    job, metrics §6.2): at 41 000 µs `ref` does not take the lane from `bulk`.
(4) A late cycle: `ref`'s first cycle runs 25 ms, past the second start, so its second cycle WAIT is met at once from
    the mailbox at 26 000 µs, and that job is due at the third start. A probe arriving at 27 000 µs due at 40 999 µs
    takes the lane from `ref`; one due at 41 000 µs does not.
"""
import sys

import blackbox as bb

STARTS = (1_000, 21_000, 41_000)
DEPART = 60_000


def workload(probe=None, first_run=3_000):
    ref = []
    for k, _ in enumerate(STARTS):
        ref += [{"op": "WAIT", "channel": "cycle:ref"}, {"op": "RUN", "us": first_run if k == 0 else 3_000}]
        if first_run == 3_000:
            ref.append({"op": "WAKE", "target": "s1"})
    ref.append({"op": "WAIT", "channel": "cycle:ref"})
    s1 = [{"op": "LOOP", "count": "unbounded", "body": [{"op": "WAIT", "channel": "chain:s1"}, {"op": "RUN", "us": 4_000}]}]
    ev = [{"op": "arrive", "t": 0, "id": "bulk", "name": "bulk", "depart": DEPART,
           "program": [{"op": "RUN", "us": 1_000_000}, {"op": "EXIT"}]},
          {"op": "arrive", "t": 0, "id": "ref", "name": "ref", "depart": DEPART, "program": ref},
          {"op": "arrive", "t": 0, "id": "s1", "name": "s1", "depart": DEPART, "program": s1}]
    ev += [{"op": "wake", "t": t, "channel": "cycle:ref", "target": "ref"} for t in STARTS]
    if probe:
        at, period = probe
        ev.append({"op": "arrive", "t": at, "id": "probe", "name": "probe", "depart": DEPART,
                   "program": [{"op": "TIMER", "period_us": period}, {"op": "RUN", "us": 500}, {"op": "EXIT"}]})
    return ev


def holder_at(trace, t):
    for task, s, e, _ in bb.occupancies(trace):
        if s <= t < e:
            return task
    return None


def test_class(sim):
    tr = bb.run(sim, "cycle-class", workload(), [bb.entry("EDF")])
    occ = bb.occupancies(tr)
    first = next(s for task, s, e, _ in occ if task == "ref")
    assert first == STARTS[0], f"ref first ran at {first} µs, not at its cycle start {STARTS[0]} µs"
    order = [task for task, s, e, _ in occ if STARTS[0] <= s < STARTS[1]]
    assert order[:3] == ["ref", "s1", "bulk"], f"the lane from the first cycle start went {order[:3]}, not ref → s1 → bulk"
    return f"ref at {first} µs, then s1, then bulk"


def test_deadline(sim):
    at = 2_000
    early = bb.run(sim, "cycle-probe-early", workload((at, STARTS[1] - at - 1)), [bb.entry("EDF")])
    assert holder_at(early, at) == "probe", (
        f"a probe due at {STARTS[1] - 1} µs did not take the lane from ref at {at} µs (holder "
        f"{holder_at(early, at)!r}): ref's deadline is not after {STARTS[1] - 1}")
    tie = bb.run(sim, "cycle-probe-tie", workload((at, STARTS[1] - at)), [bb.entry("EDF")])
    assert holder_at(tie, at) == "ref", (
        f"a probe due at {STARTS[1]} µs took the lane from ref at {at} µs: ref's deadline is not {STARTS[1]} µs, "
        f"the next cycle start (a tie does not preempt)")
    return f"preempted by a probe due at {STARTS[1] - 1} µs, kept the lane against one due at {STARTS[1]} µs"


def test_last(sim):
    tr = bb.run(sim, "cycle-last", workload(), [bb.entry("EDF")])
    h = holder_at(tr, STARTS[2])
    assert h == "bulk", f"at the last cycle start ({STARTS[2]} µs) the lane went to {h!r}, not kept by bulk"
    ran = next(s for task, s, e, _ in bb.occupancies(tr) if task == "ref" and s >= STARTS[2])
    return f"bulk kept the lane at {STARTS[2]} µs, ref ran at {ran} µs"


def test_late(sim):
    at = 27_000
    early = bb.run(sim, "cycle-late-early", workload((at, STARTS[2] - at - 1), first_run=25_000), [bb.entry("EDF")])
    met = [e["t"] for e in early if e["event"] == "ready" and e["task"] == "ref" and e.get("cause") == "wake"]
    assert len(met) > 1 and met[1] == STARTS[0] + 25_000, (
        f"ref's second cycle WAIT was not met at once at {STARTS[0] + 25_000} µs: its wake lines at {met[:3]}")
    assert holder_at(early, at) == "probe", (
        f"a probe due at {STARTS[2] - 1} µs did not take the lane from ref at {at} µs (holder "
        f"{holder_at(early, at)!r}): the late cycle's deadline is not after {STARTS[2] - 1}")
    tie = bb.run(sim, "cycle-late-tie", workload((at, STARTS[2] - at), first_run=25_000), [bb.entry("EDF")])
    assert holder_at(tie, at) == "ref", (
        f"a probe due at {STARTS[2]} µs took the lane from ref at {at} µs: the late cycle's deadline is not "
        f"{STARTS[2]} µs")
    return f"second cycle met at once at {met[1]} µs, due at {STARTS[2]} µs"


if __name__ == "__main__":
    sys.exit(bb.main([("aj-class", test_class), ("aj-deadline", test_deadline), ("aj-last", test_last),
                      ("aj-late", test_late)], sys.argv))
