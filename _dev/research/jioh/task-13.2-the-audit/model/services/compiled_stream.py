"""What the compiled stream of one merged task does: the run lengths between its voluntary blocks and, for a
measured-components task, how often one component's wake lands while the task is still busy with another's.

Two readings:

  batch <workload.json> <task-id>     a batch-loop task in a built file (dataset/build/...): its RUN lengths (each
                                      RUN ends at a SLEEP, the program's only voluntary block), the CPU share past
                                      rule B1's 10 ms boot slice, the longest, the SLEEPs
  components <archetype> <hours>      a components entry of dataset/archetypes.yaml, its wakes drawn by the compiler's
                                      own sampler (wlc.compiler._component_events) over <hours>, then served by one
                                      task alone on an idle lane: per component, the wakes that arrive while the task
                                      is busy with a wake of another component (the merge's coupling: in the real
                                      system each is its own thread), the delay that adds, and the timer-channel wakes
                                      the contract drops (a timer wake arriving while one is already held,
                                      docs/simulator/interpretation-contract.md, WAIT)

Usage: python3 -I compiled_stream.py batch|components ...
"""

import json
import os
import sys
from collections import defaultdict

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), *([".."] * 6)))
sys.path.insert(0, os.path.join(REPO, "dataset", "tools"))

SLICE_US = 10000


def batch(path, task_id):
    w = json.load(open(path))
    t = next(e for e in w["events"] if e.get("op") == "arrive" and e.get("id") == task_id)
    runs = [op["us"] for op in t["program"] if op["op"] == "RUN"]
    sleeps = [op["us"] for op in t["program"] if op["op"] == "SLEEP"]
    tot = sum(runs)
    v = sorted(runs)
    return {"file": os.path.basename(path), "task": task_id, "name": t.get("name"),
            "declared_class": t.get("declared_class"), "runs": len(runs), "cpu_s": round(tot / 1e6, 3),
            "run_mean_ms": round(tot / len(runs) / 1000, 4), "run_p50_ms": round(v[len(v) // 2] / 1000, 4),
            "run_max_ms": round(v[-1] / 1000, 3),
            "share_cpu_past_slice": round(sum(max(0, r - SLICE_US) for r in runs) / tot, 4),
            "share_cpu_in_runs_ge_slice": round(sum(r for r in runs if r >= SLICE_US) / tot, 4),
            "sleeps": len(sleeps), "sleep_total_s": round(sum(sleeps) / 1e6, 3)}


def components(archetype, hours, seed=1):
    from wlc import compiler
    from wlc.library import Library
    lib = Library(os.path.join(REPO, "dataset", "archetypes.yaml"))
    comps = lib.entry(archetype)["params"]["components"]
    t1 = int(hours * 3600e6)
    # the compiler's own draw, one key per component (as _measured_unroll calls it); events carry their component
    events = []
    for index, comp in enumerate(comps):
        for t, run, ch in compiler._component_events([comp], seed, "audit", 0, t1, ("idle", index)):
            events.append((t, int(run), ch, f"{comp['comm']}[{comp.get('channel', 'timer')}]"))
    events.sort()
    free_at, held_timer = 0, None
    stat = defaultdict(lambda: {"wakes": 0, "cpu_us": 0, "behind_other": 0, "behind_own": 0, "delay_us": 0,
                                "dropped": 0, "runs_ge_slice": 0})
    last_comp = None
    queue = []   # (wake time, run, channel, comp) waiting while busy
    # a simple single-task server: wakes are served in arrival order; a timer wake arriving while another timer
    # wake is already waiting (held) is dropped with its RUN
    for t, run, ch, comp in events:
        # serve the queue up to t
        while queue and free_at <= t:
            wt, wr, wch, wc = queue.pop(0)
            free_at = max(free_at, wt) + wr
            last_comp = wc
        s = stat[comp]
        s["wakes"] += 1
        if run >= SLICE_US:
            s["runs_ge_slice"] += 1
        if free_at <= t and not queue:
            free_at = t + run
            last_comp = comp
            s["cpu_us"] += run
            continue
        if ch == "timer" and any(q[2] == "timer" for q in queue):
            s["dropped"] += 1
            continue
        s["cpu_us"] += run
        start = free_at + sum(q[1] for q in queue)
        s["delay_us"] += start - t
        busy_with = queue[-1][3] if queue else last_comp
        s["behind_other" if busy_with != comp else "behind_own"] += 1
        queue.append((t, run, ch, comp))
    return {"archetype": archetype, "hours": hours, "components": {
        c: {**v, "share_behind_other": round(v["behind_other"] / v["wakes"], 6) if v["wakes"] else None,
            "delay_per_wake_us": round(v["delay_us"] / v["wakes"], 3) if v["wakes"] else None}
        for c, v in stat.items()}}


def main():
    if sys.argv[1] == "batch":
        print(json.dumps(batch(sys.argv[2], sys.argv[3])))
    else:
        print(json.dumps(components(sys.argv[2], float(sys.argv[3])), indent=1))


if __name__ == "__main__":
    main()
