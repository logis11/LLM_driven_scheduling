#!/usr/bin/env python3
"""Each task's runs as compiled: the CPU between two blocking steps of its program, the quantity rule B1 counts
(the batch-class memo, `docs/memos/2026-09-09-batch-class-rule-for-the-simulator.md` §3: a task is in the batch
class from one full slice of CPU since its last voluntary block). A RUN followed by another RUN, or by a step that
does not block (WAKE, FORK, EXIT), adds to the same run; a SLEEP, a TIMER or a WAIT ends it. A wake-driven task's
run is the CPU it does for one wake when it is served at once; queued wakes merge runs, which no compiled file
shows.

    python3 props.py <workload_id> [...] [--slice 10000]

Per task (a spawn table's children pooled under their parent's id and their own name): its CPU, its run count, the
run's median and largest, and the share of its CPU in runs past the slice — the CPU B1 puts in the batch class
when the task runs with nothing beside it."""
import argparse
import json
import pathlib
from collections import defaultdict

REPO = pathlib.Path(__file__).resolve().parents[4]
BUILD = REPO / "dataset" / "build" / "coreset-single"
BLOCKING = {"SLEEP", "TIMER", "WAIT"}


def runs_of(program):
    out, cur = [], 0
    for step in program:
        op = step.get("op")
        if op == "RUN":
            cur += int(step["us"])
        elif op in BLOCKING:
            if cur:
                out.append(cur)
            cur = 0
        elif op == "LOOP":
            out.extend(runs_of(step.get("body", [])))
    if cur:
        out.append(cur)
    return out


def summary(runs, slice_us):
    if not runs:
        return None
    s = sorted(runs)
    cpu = sum(s)
    past = sum(r for r in s if r > slice_us)
    return {"cpu_us": cpu, "runs": len(s), "median_us": s[len(s) // 2], "max_us": s[-1],
            "past_slice_share": round(past / cpu, 4) if cpu else 0.0}


def behind_own_run(workload, task_id, channels, slice_us):
    """The task alone on the lane, every wake served at once: the share of its wakes on `channels` that arrive
    while it is running a stretch begun more than one slice before, with no voluntary block since — a WAIT that
    finds its wake already queued does not block, so the stretch runs on. Of those wakes, the queueing behind the
    task's own work is what the cap can lengthen while B1 holds the task in the batch class. A lower bound: beside
    other work the stretches only lengthen."""
    task = next(e for e in workload["events"] if e["op"] == "arrive" and e["id"] == task_id)
    wakes = defaultdict(list)
    for e in workload["events"]:
        if e["op"] == "wake" and e.get("target") == task_id:
            wakes[e["channel"]].append(int(e["t"]))
    for ch in wakes:
        wakes[ch].sort()
    nxt = defaultdict(int)
    now, busy_from = int(task.get("t", 0)), None
    stretches = []                                   # (start, end) of each stretch run without a voluntary block
    for step in task["program"]:
        op = step.get("op")
        if op == "WAIT":
            ch = step["channel"]
            k = nxt[ch]
            if k >= len(wakes[ch]):
                break
            t = wakes[ch][k]
            nxt[ch] += 1
            if t > now:                              # it blocks: the stretch so far ends
                if busy_from is not None and now > busy_from:
                    stretches.append((busy_from, now))
                busy_from, now = t, t
        elif op == "RUN":
            if busy_from is None:
                busy_from = now
            now += int(step["us"])
        elif op in ("SLEEP", "TIMER"):
            break
    if busy_from is not None and now > busy_from:
        stretches.append((busy_from, now))
    scored = sorted(t for ch in channels for t in wakes.get(ch, []))
    behind, j = 0, 0
    for t in scored:
        while j < len(stretches) and stretches[j][1] <= t:
            j += 1
        if j < len(stretches) and stretches[j][0] + slice_us < t < stretches[j][1]:
            behind += 1
    return {"wakes": len(scored), "behind_past_slice": behind,
            "share": round(behind / len(scored), 4) if scored else None}


def file_props(wid, slice_us):
    d = json.loads((BUILD / f"{wid}.workload.json").read_text())
    tasks = defaultdict(list)
    names = {}
    for e in d["events"]:
        if e["op"] != "arrive":
            continue
        tasks[e["id"]].extend(runs_of(e["program"]))
        names[e["id"]] = e["name"]
        for child in e.get("spawn_table") or []:
            key = f"{e['id']}/{child.get('name', '?')}"
            tasks[key].extend(runs_of(child.get("program", [])))
            names[key] = child.get("name", "?")
    return {t: {"name": names[t], **(summary(r, slice_us) or {})} for t, r in tasks.items()}


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("workload_ids", nargs="+")
    ap.add_argument("--slice", type=int, default=10000)
    args = ap.parse_args()
    print(json.dumps({w: file_props(w, args.slice) for w in args.workload_ids}, indent=1))


if __name__ == "__main__":
    main()
