#!/usr/bin/env python3
"""By when a file's batch job ends on one lane under every work-conserving policy (9.10 D78's arithmetic).

The job's arrival a, plus its CPU C (its RUNs) and its blocks S (its SLEEPs), plus the other tasks' CPU released
after a, as compiled under the file's seed: a + C + S + O, a bound while the other tasks hold no backlog at a (B = 0).
A job whose blocks end at their recorded times (`WAIT_UNTIL`, 13.3 D37) starts the sum at the latest of them, U,
in place of a: the lane idles while the job is alive only before U or while a thread of it sleeps.
The changelogs' "ends by … under every policy" and the smallest whole second a segment takes from it are this report.
A task beside the job releases each RUN at the wake its WAIT consumes (the k-th WAIT on a channel, the k-th wake on
it); the job's end is also bounded by the least E with E = max(a, U) + C + S + B + (that CPU released in [a, E]),
B the other tasks' backlog at a (9.10 D162).

end_bound.py <artifact.workload.json> <job id> [segment end s]   (from dataset/)
"""

import bisect
import json
import sys


def releases(task, wakes, handed=frozenset(), unknown=None):
    """[(t_us, run_us)] for a task of WAITs and RUNs: each RUN at the time of the wake its WAIT consumes. A WAIT on a
    channel another task's `WAKE` answers (`handed`; a replayed thread's hand-off, 13.3 D3, D29) or a SLEEP has no
    release time of its own: the RUNs after it until the next timed wait are released at `unknown` — the job's
    arrival, so each counts in full against the job."""
    seen, out, t = {}, [], task["t"]
    for op in task["program"]:
        if op["op"] == "WAIT":
            if op["channel"] in handed and unknown is not None:
                t = unknown
                continue
            k = seen.get(op["channel"], 0)
            seen[op["channel"]] = k + 1
            on_channel = wakes.get((task["id"], op["channel"]), [])
            if k >= len(on_channel):   # no wake answers it: the task blocks here for good (9.23 D16)
                break
            t = on_channel[k]
        elif op["op"] == "WAIT_UNTIL":   # 13.3 D14: its own wake at t
            t = op["t"]
        elif op["op"] == "SLEEP" and unknown is not None:
            t = unknown
        elif op["op"] == "RUN":
            out.append((t, op["us"]))
        elif op["op"] not in ("EXIT", "WAKE"):
            sys.exit(f"{task['id']}: {op['op']} beside the job; its RUNs have no release time of their own")
    return out


def members(tasks, job_id):
    """The arrive events that are the job `job_id`: the task of that id, or a replayed application's thread tasks,
    whose `process` is `<instance>:<role>#<rank>` (13.3 D31; docs/data-contracts.md §4)."""
    return [t for t in tasks if t["id"] == job_id or str(t.get("process", "")).split(":", 1)[0] == job_id]


def end_bound(artifact, job_id):
    """{a, U, C, S, B, others_after, bound, fixed_point} in µs for the job `job_id` of a compiled artifact. A replayed
    batch job (13.3 D29–D31) is named by its instance id: its thread tasks are the job, C their RUNs and S their
    SLEEPs summed, U the latest of their `WAIT_UNTIL` times (D37; a where none) — the lane idles while the job is
    alive only when every thread of it is blocked, one of them in a SLEEP or waiting until a time still ahead, every
    other waiting on a hand-off from another — and their hand-off WAITs are the job's own."""
    wakes = {}
    for e in artifact["events"]:
        if e["op"] == "wake":
            wakes.setdefault((e["target"], e["channel"]), []).append(e["t"])
    for v in wakes.values():
        v.sort()
    tasks = [e for e in artifact["events"] if e["op"] == "arrive"]
    job_tasks = members(tasks, job_id)
    if not job_tasks:
        raise SystemExit(f"no task or replayed job {job_id!r} in the artifact")
    ids = {t["id"] for t in job_tasks}
    a = min(t["t"] for t in job_tasks)
    C = sum(o["us"] for t in job_tasks for o in t["program"] if o["op"] == "RUN")
    S = sum(o["us"] for t in job_tasks for o in t["program"] if o["op"] == "SLEEP")
    U = max([a] + [o["t"] for t in job_tasks for o in t["program"] if o["op"] == "WAIT_UNTIL"])
    handed = {o["channel"] for t in tasks for o in t["program"] if o["op"] == "WAKE"}
    rel = sorted(r for t in tasks if t["id"] not in ids for r in releases(t, wakes, handed, a))
    ts = [t for t, _ in rel]
    cum = [0]
    for _, u in rel:
        cum.append(cum[-1] + u)
    i_a = bisect.bisect_left(ts, a)
    # the busy period that holds a starts at a release s: what came in over [s, a) less the time to a
    B = max([0] + [cum[i_a] - cum[i] - (a - ts[i]) for i in range(i_a)])
    E = U + C + S + B
    while True:
        nxt = U + C + S + B + cum[bisect.bisect_right(ts, E)] - cum[i_a]
        if nxt == E:
            break
        E = nxt
    after = cum[-1] - cum[i_a]
    return {"a": a, "U": U, "C": C, "S": S, "B": B, "others_after": after, "bound": U + C + S + after, "fixed_point": E}


def main():
    r = end_bound(json.load(open(sys.argv[1])), sys.argv[2])
    s = {k: v / 1e6 for k, v in r.items()}
    start = f"arrival {s['a']:.3f} s" if r["U"] == r["a"] else f"the last recorded-time block {s['U']:.6f} s (arrival {s['a']:.3f} s)"
    line = (f"{sys.argv[2]}: {start} + CPU {s['C']:.6f} s + blocks {s['S']:.6f} s + the other tasks' "
            f"{s['others_after']:.6f} s after it = {s['bound']:.6f} s; backlog at the arrival {s['B']:.6f} s; "
            f"fixed point {s['fixed_point']:.6f} s")
    if len(sys.argv) > 3:
        line += f"; margin to {float(sys.argv[3]):g} s: {float(sys.argv[3]) - s['bound']:.6f} s"
    print(line)


if __name__ == "__main__":
    main()
