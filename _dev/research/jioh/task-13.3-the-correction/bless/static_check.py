#!/usr/bin/env python3
"""Decision 21's second static check (13.3 spec): every compiled thread task against the record it replays.

static_check.py <worktree> <build-dir> [--out FILE] [--only GLOB]

For each compiled workload under <build-dir> (its `.report.json` beside it), every replayed placement's thread tasks —
the tasks carrying a `process` — are read back against the per-thread streams their slices name (dataset/threads/):

  cpu      a thread task's RUN steps sum to the CPU of the record's runs its slices replay: in a steady phase, a
           launch or an operation, each run whose ready lies in [q, end) placed at file_from + (ready - q) before the
           task's end; in a batch job, every run of the drawn repeat, or the runs in order of first schedule-in until
           the bound's CPU is spent (13.3 changelog D30, D33);
  outside  each WAIT_UNTIL's time is the placed ready of one of the thread's replayed runs (D14), or in a job whose
           blocks end at their recorded time its recorded ready from the job's arrival (D37);
  wakes    on every channel a task WAITs on, the wakes the file sends it — the top-level wakes and the WAKE steps —
           are as many as its WAITs there, less the thread's last WAIT on its own `event:` channel, which nothing
           ends; no wake reaches a channel no WAIT of its target names.

A file with no compile report beside it — a sensitivity variant, whose corner sets scale runs and gaps (decision 18)
— is read for the wakes alone. Writes one JSON summary to --out.
"""
import argparse
import collections
import fnmatch
import gzip
import json
import pathlib
import sys

_STREAMS = {}


def stream(root, name):
    if name not in _STREAMS:
        _STREAMS.clear() if len(_STREAMS) > 40 else None
        with gzip.open(root / "dataset" / "threads" / name, "rt") as f:
            _STREAMS[name] = json.load(f)
    return _STREAMS[name]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("worktree")
    ap.add_argument("build")
    ap.add_argument("--out", required=True)
    ap.add_argument("--only", default="*")
    a = ap.parse_args()
    W = pathlib.Path(a.worktree)
    import yaml
    reg = yaml.safe_load((W / "dataset" / "thread-streams.yaml").read_text())["entries"]
    keys = {e: [tuple(k) for k in spec["keys"]] for e, spec in reg.items()}
    lib = yaml.safe_load((W / "dataset" / "archetypes.yaml").read_text())["archetypes"]
    at_time = {p["threads"]["entry"] for p in (v.get("params") or {} for v in lib.values())
               if p.get("threads", {}).get("blocks") == "recorded-time"}
    summary = {"files": 0, "placements": 0, "thread_tasks": 0, "cpu_us": 0, "outside_waits": 0, "waits_paired": 0,
               "problems": [], "per_file": {}}
    for wl in sorted(pathlib.Path(a.build).glob("*.workload.json")):
        wid = wl.name[:-len(".workload.json")]
        if not fnmatch.fnmatch(wid, a.only):
            continue
        rep_path = wl.with_name(wid + ".report.json")
        doc = json.loads(wl.read_text())
        # a file with no report beside it (a sensitivity variant) is read for the wakes alone
        rep = json.loads(rep_path.read_text()) if rep_path.exists() else {"replay": {}}
        dur = rep.get("duration_us")
        arrive = {ev["id"]: ev for ev in doc["events"] if ev["op"] == "arrive" and ev.get("process") is not None}
        problems = []
        n_tasks = cpu_total = outside = paired = 0
        # ---- wakes: per (task, channel) WAITs against the wakes sent
        waits, sent = collections.Counter(), collections.Counter()
        for tid, ev in arrive.items():
            for op in ev["program"]:
                if op["op"] == "WAIT":
                    waits[(tid, op["channel"])] += 1
                elif op["op"] == "WAKE" and "channel" in op:
                    sent[(op["target"], op["channel"])] += 1
        for ev in doc["events"]:
            if ev["op"] == "wake" and ev["target"] in arrive:
                sent[(ev["target"], ev["channel"])] += 1
        for (tid, ch), n in waits.items():
            want = n - 1 if ch == f"event:{tid}" else n
            got = sent.get((tid, ch), 0)
            if got != want:
                problems.append(f"{tid} {ch}: {n} WAIT(s), {got} wake(s) sent")
            paired += min(got, want)
        for (tid, ch), n in sent.items():
            if (tid, ch) not in waits:
                problems.append(f"{tid} {ch}: {n} wake(s) on a channel no WAIT names")
        # ---- cpu and outside waits, per placement
        for head, r in (rep.get("replay") or {}).items():
            iid = head.rsplit(".t", 1)[0]
            entry = r["entry"]
            ids = {f"{iid}.t{n:03d}": k for n, k in enumerate(keys[entry])}
            mine = {tid: ev for tid, ev in arrive.items() if tid in ids}
            summary["placements"] += 1
            n_tasks += len(mine)
            expect = collections.Counter()
            readies = collections.defaultdict(collections.Counter)
            if "bound" in r:   # a batch job (D29–D31, D33, D37)
                s = r["slices"][0]
                th = stream(W, s["asset"])["phases"]["job"]["threads"]
                job_arrive = min(int(ev["t"]) for ev in mine.values())
                whole = sum(x[2] for t in th for x in t["runs"])
                b = str(r["bound"]).strip()
                total = None if b == "whole" or b == "1 whole" else \
                    int(round(whole * float(b[:-len(" whole")]))) if b.endswith(" whole") else r["replayed_us"]
                order = sorted((x[1], i, j) for i, t in enumerate(th) for j, x in enumerate(t["runs"]))
                spent = 0
                for _tin, i, j in order:
                    if total is not None and spent >= total:
                        break
                    cpu = th[i]["runs"][j][2] if total is None else min(th[i]["runs"][j][2], total - spent)
                    spent += cpu
                    tid = f"{iid}.t{keys[entry].index(tuple(th[i]['key'])):03d}"
                    expect[tid] += cpu
                    if entry in at_time:
                        readies[tid][job_arrive + max(0, int(th[i]["runs"][j][0]))] += 1
                if r["replayed_us"] != spent:
                    problems.append(f"{iid}: the report's replayed {r['replayed_us']} µs against {spent} µs read")
            else:
                for s in r["slices"]:
                    ph = stream(W, s["asset"])["phases"][s["phase"]]
                    q, end, base = s["q"], s["end"], s["file_from"]
                    for t in ph["threads"]:
                        tid = f"{iid}.t{keys[entry].index(tuple(t['key'])):03d}"
                        ev = mine.get(tid)
                        t1 = (ev.get("depart") if ev else None) or dur
                        for x in t["runs"]:
                            if q <= x[0] < end and base + (x[0] - q) < t1:
                                expect[tid] += x[2]
                                readies[tid][base + (x[0] - q)] += 1
            for tid, ev in mine.items():
                got = sum(op["us"] for op in ev["program"] if op["op"] == "RUN")
                cpu_total += got
                if got != expect.get(tid, 0):
                    problems.append(f"{tid}: {got} µs compiled, {expect.get(tid, 0)} µs in the record")
                untils = collections.Counter(int(op["t"]) for op in ev["program"] if op["op"] == "WAIT_UNTIL")
                outside += sum(untils.values())
                if untils and (entry in at_time or "bound" not in r):
                    over = untils - readies[tid]
                    if over:
                        problems.append(f"{tid}: {sum(over.values())} WAIT_UNTIL time(s) no replayed run is ready at, "
                                        f"first {sorted(over)[:3]}")
            for tid in set(expect) - set(mine):
                if expect[tid]:
                    problems.append(f"{tid}: {expect[tid]} µs in the record and no task")
        if not rep_path.exists():
            n_tasks = len(arrive)
        summary["files"] += 1
        summary["thread_tasks"] += n_tasks
        summary["cpu_us"] += cpu_total
        summary["outside_waits"] += outside
        summary["waits_paired"] += paired
        summary["per_file"][wid] = {"report": rep_path.exists(), "thread_tasks": n_tasks, "cpu_us": cpu_total, "problems": len(problems)}
        summary["problems"] += [f"{wid}: {p}" for p in problems[:20]]
        print(f"{wid}: {n_tasks} thread tasks, {cpu_total} µs, {outside} outside waits, {paired} waits paired, "
              f"{len(problems)} problem(s)", flush=True)
        del doc
    pathlib.Path(a.out).write_text(json.dumps(summary, indent=1) + "\n")
    print(f"{summary['files']} files, {summary['placements']} placements, {summary['thread_tasks']} thread tasks, "
          f"{len(summary['problems'])} problem(s)")
    return 1 if summary["problems"] else 0


if __name__ == "__main__":
    sys.exit(main())
