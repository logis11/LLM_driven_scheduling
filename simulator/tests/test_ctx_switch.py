#!/usr/bin/env python3
"""The context-switch cost (branch exp/cfs-weights) — black-box on the binary.

    python3 simulator/tests/test_ctx_switch.py [path/to/sim]      # default simulator/src/sim

(a) two CPU-bound tasks of 50 ms each under MLFQ and under CFS, cost 40 µs: the lane hands over
    between them N times (a run_start of a task other than the last holder, the first dispatch
    included), and the last exit lands at exactly 100 ms + N · 40 µs — the cost is lane time on
    top of the demand, never taken out of it;
(b) a task alone keeps the lane across its slice expiries and blocks: it pays the cost once, at its
    first dispatch, however many slices and sleeps follow;
(c) the header carries the cost, and tools/trace_check.py, which takes the cost out of each
    occupancy as the simulator does, finds every exited task's demand delivered;
(d) at cost 0 the trace is the one the pre-cost model gives: completion at exactly the demand.
"""
import json
import os
import subprocess
import sys
import tempfile

import blackbox as bb

CS = 40
DEMAND = 50_000
CHECK = os.path.join(bb.ROOT, "simulator", "tools", "trace_check.py")


def two(sim, cs, algo):
    ev = [{"op": "arrive", "t": 0, "id": n, "name": n, "program": [{"op": "RUN", "us": DEMAND}, {"op": "EXIT"}]}
          for n in ("p", "q")]
    return ev, bb.run(sim, f"cs-{algo}", ev, [bb.entry(algo)], ctx_switch_us=cs)


def handovers(tr):
    n, last = 0, None
    for e in tr:
        if e["event"] == "run_start":
            if e["task"] != last:
                n += 1
            last = e["task"]
    return n


def last_exit(tr):
    return max(e["t"] for e in tr if e["event"] == "task_end")


def test_two(sim):
    out = []
    for algo in ("MLFQ", "CFS"):
        _ev, tr = two(sim, CS, algo)
        n = handovers(tr)
        assert n >= 3, f"{algo}: only {n} handovers — the test needs the lane to change hands"
        assert last_exit(tr) == 2 * DEMAND + n * CS, f"{algo}: last exit {last_exit(tr)}, {n} handovers"
        out.append(f"{algo} {n} handovers, last exit {last_exit(tr)}")
    return "; ".join(out)


def test_alone(sim):
    ev = [{"op": "arrive", "t": 0, "id": "s", "name": "s", "program":
           [{"op": "RUN", "us": 35_000}, {"op": "SLEEP", "us": 2000}, {"op": "RUN", "us": 35_000}, {"op": "EXIT"}]}]
    tr = bb.run(sim, "cs-alone", ev, [bb.entry("MLFQ")], ctx_switch_us=CS)
    assert last_exit(tr) == 72_000 + CS, f"exit at {last_exit(tr)}, expected {72_000 + CS}"
    return f"exit at {last_exit(tr)}: one cost for {sum(1 for e in tr if e['event'] == 'run_start')} occupancies"


def test_check(sim):
    ev, tr = two(sim, CS, "CFS")
    assert tr[0]["event"] == "meta" and tr[0]["context_switch_us"] == CS, f"header {tr[0]}"
    with tempfile.TemporaryDirectory() as d:
        w, t = os.path.join(d, "w.json"), os.path.join(d, "t.jsonl")
        json.dump({"meta": {"id": "cs"}, "ground_truth": {}, "events": ev}, open(w, "w"))
        with open(t, "w") as f:
            f.writelines(json.dumps(e) + "\n" for e in tr)
        r = subprocess.run([sys.executable, CHECK, w, t], capture_output=True, text=True)
    assert r.returncode == 0, r.stdout
    return r.stdout.strip()


def test_zero(sim):
    _ev, tr = two(sim, 0, "CFS")
    assert last_exit(tr) == 2 * DEMAND, f"last exit {last_exit(tr)}"
    return f"last exit {last_exit(tr)} after {handovers(tr)} free handovers"


if __name__ == "__main__":
    sys.exit(bb.main([("a", test_two), ("b", test_alone), ("c", test_check), ("d", test_zero)], sys.argv))
