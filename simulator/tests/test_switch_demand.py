#!/usr/bin/env python3
"""Demand is conserved across config switches (memo_261010 Part D2) — black-box on the binary.

    python3 simulator/tests/test_switch_demand.py [path/to/sim]      # default simulator/src/sim

Three finite tasks with RUNs longer than any slice, a sleeper and a periodic task, under a schedule
that walks every algorithm and back, entries landing mid-RUN, during a drain (out of MLFQ, EDF and
CFS a switch waits for the lane — U3, and since AB a RUN's end inside an occupancy), a
same-algorithm entry with a smaller slice (U2) and a CFS→CFS reweight mid-occupancy. Every task that
exits must have received exactly its program's RUN total, and the trace must pass every check of
tools/trace_check.py — run once with no context-switch cost and once with one, which trace_check
takes out of each occupancy as the simulator does.
"""
import json
import os
import subprocess
import sys
import tempfile

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
CHECK = os.path.join(ROOT, "simulator", "tools", "trace_check.py")


def mlfq(slice_us):
    return {"algorithm": "MLFQ", "params": {"num_queues": 3, "timeslice_us": slice_us, "timeslice_growth": 2,
                                            "boost_interval_us": 100000}}


def cfs(**weights):
    return {"algorithm": "CFS", "params": {"sched_latency_us": 6000, "min_granularity_us": 750,
                                           "wakeup_granularity_us": 1000}, "weights": weights}


SCHEDULE = [   # (t_us, config)
    (0, mlfq(10000)),
    (7300, {"algorithm": "FIFO", "params": {}}),                       # out of MLFQ: drains
    (19100, {"algorithm": "EDF", "params": {"residual_timeslice_us": 7000}}),   # out of FIFO: at once
    (41700, cfs(a=300, c=50)),                                         # out of EDF: drains
    (52345, cfs(a=50, b=2000)),                                        # CFS→CFS: a reweight
    (66600, mlfq(4000)),                                               # out of CFS: drains
    (70000, mlfq(2000)),                                               # same algorithm (U2)
    (93300, {"algorithm": "FIFO", "params": {}}),
    (120000, mlfq(10000)),
]


def once(sim, cs):
    run = lambda *us: [{"op": "RUN", "us": u} for u in us]
    ev = [
        {"op": "arrive", "t": 0, "id": "a", "name": "a", "program": run(23000, 17000, 9000) + [{"op": "EXIT"}]},
        {"op": "arrive", "t": 500, "id": "b", "name": "b", "program": run(41000) + [{"op": "SLEEP", "us": 3000}] + run(12000) + [{"op": "EXIT"}]},
        {"op": "arrive", "t": 900, "id": "c", "name": "c", "program": run(5000, 5000, 5000, 5000, 5000, 5000) + [{"op": "EXIT"}]},
        {"op": "arrive", "t": 0, "id": "p", "name": "p", "depart": 200000, "program": [
            {"op": "LOOP", "count": "unbounded", "body": [{"op": "TIMER", "period_us": 16667}, {"op": "RUN", "us": 2500}]}]},
    ]
    with tempfile.TemporaryDirectory() as d:
        w, s, t = (os.path.join(d, n) for n in ("w.json", "s.json", "t.jsonl"))
        json.dump({"meta": {"id": "switch-demand"}, "ground_truth": {}, "events": ev}, open(w, "w"))
        json.dump({"workload_id": "switch-demand", "condition": "fixed", "context_switch_us": cs, "schedule": [
            {"t_us": at, "config": c, "provenance": "unmodified" if k else "fallback"}
            for k, (at, c) in enumerate(SCHEDULE)]}, open(s, "w"))
        subprocess.run([sim, "--workload", w, "--schedule", s, "--out-trace", t], check=True, stderr=subprocess.DEVNULL)
        lines = [json.loads(l) for l in open(t)]
        applied = [e["index"] for e in lines if e["event"] == "config_applied"]
        ended = {e["task"] for e in lines if e["event"] == "task_end" and e["reason"] == "exit"}
        r = subprocess.run([sys.executable, CHECK, w, t], capture_output=True, text=True)
    ok = r.returncode == 0 and applied == list(range(len(SCHEDULE))) and ended == {"a", "b", "c"}
    print(("ok" if ok else "FAIL") + f" — switch cost {cs} µs: entries applied {applied}, exited {sorted(ended)};"
          f" trace_check: {r.stdout.strip()}")
    return ok


def main():
    sim = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, "simulator", "src", "sim")
    results = [once(sim, cs) for cs in (0, 37)]
    return 0 if all(results) else 1


if __name__ == "__main__":
    sys.exit(main())
