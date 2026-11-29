#!/usr/bin/env python3
"""13.2, the model strand, the build-batch group: one batch program's measured tree against the dataset's one task.

batch_tree.py RUN_DIR PHASE [--workload WORKLOAD.json --task ID] [--json OUT]

From one released repeat of a background campaign (run.sh output, extracted): the program's threads on the measured
CPU, chosen as dataset/tools/meas/background/analyze.py chooses them (the launched root, the fork tree, the program's
processes), and

- the time share of the job's span with k of the program's threads runnable at once (on the CPU or waiting for it:
  from the wakeup, timehist's scheduling delay before the schedule-in, to the schedule-out, and on after a
  preemption until the next schedule-in) — how much CPU the tree asks for at once on the pinned venue;
- the share of the program's CPU received while k of its threads were runnable;
- per thread, the runs between voluntary blocks (9.6's shapes.runs_between_blocks: CPU summed until a schedule-out
  asleep, S or D) and the share of the thread's CPU past one slice since its last voluntary block, at 10, 50 and
  100 ms — what rule B1 (the executor's batch class rule) would read on each thread as its own task;
- the merged stream as the records give it: the program-level busy periods (no gap with every thread off the CPU
  and not runnable, 9.6 D22/D25's gap), the CPU in each, and the share past each slice — what B1 reads on the one
  task built from the program's runs and the block after each;
- with --workload/--task: the compiled task's RUN and SLEEP ops in a committed core-set workload and the same share.

Run from the repository root with `python3 -I`; it imports the campaign's own loaders from dataset/tools.
"""

import argparse
import json
import os
import sys
from collections import defaultdict

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), *[".."] * 6))
sys.path.insert(0, os.path.join(ROOT, "dataset", "tools"))
from meas.background import analyze as bg   # noqa: E402
from meas.build import shapes                # noqa: E402

SLICES_MS = (10.0, 50.0, 100.0)


def read_kv(path):
    out = {}
    for line in open(path, errors="replace"):
        if "=" in line:
            k, v = line.rstrip("\n").split("=", 1)
            out[k] = v
    return out


def runnable_spans(rows):
    """Per thread: (t_wake, t_end) for each row, and (t_end, next t_in) after a preemption (state R)."""
    by_tid = defaultdict(list)
    for s in rows:
        by_tid[s.tid].append(s)
    spans = []
    for ss in by_tid.values():
        ss.sort(key=lambda s: s.t_in)
        own = []
        for i, s in enumerate(ss):
            own.append((s.t_wake, s.t_end))
            if s.state[:1] == "R" and i + 1 < len(ss):
                own.append((s.t_end, ss[i + 1].t_in))
        # one thread is counted once: timehist's scheduling delay after a preemption is the preempted gap itself
        # (perf's timehist sets ready_to_run at a sched-out in R), so the two spans overlap and are merged
        own.sort()
        cur = None
        for a, b in own:
            if cur is not None and a <= cur[1]:
                cur[1] = max(cur[1], b)
            else:
                if cur is not None:
                    spans.append(tuple(cur))
                cur = [a, b]
        if cur is not None:
            spans.append(tuple(cur))
    return spans


def sweep(spans, oncpu, start, end):
    """Time with k threads runnable, and on-CPU time of the program while k were runnable (s, by k)."""
    ev = []
    for a, b in spans:
        a, b = max(a, start), min(b, end)
        if b > a:
            ev.append((a, 0, 1)); ev.append((b, 0, -1))
    for a, b in oncpu:
        a, b = max(a, start), min(b, end)
        if b > a:
            ev.append((a, 1, 1)); ev.append((b, 1, -1))
    ev.sort()
    k, on, prev = 0, 0, start
    t_by, cpu_by = defaultdict(float), defaultdict(float)
    for t, kind, d in ev:
        dt = t - prev
        if dt > 0:
            t_by[k] += dt
            if on > 0:
                cpu_by[k] += dt
        if kind == 0:
            k += d
        else:
            on += d
        prev = t
    if end > prev:
        t_by[k] += end - prev
    return t_by, cpu_by


def shares(by):
    tot = sum(by.values()) or 1.0
    return {str(k): round(v / tot, 4) for k, v in sorted(by.items())}


def past(runs_ms):
    return {f"{int(s)}ms": (round(shapes.share_past_slice(runs_ms, s), 4) if runs_ms else None) for s in SLICES_MS}


def qs(v):
    v = sorted(v)
    if not v:
        return None
    pick = lambda p: v[min(len(v) - 1, int(p * (len(v) - 1) + 0.5))]
    return {"n": len(v), "p50": round(pick(0.5), 3), "p90": round(pick(0.9), 3), "p99": round(pick(0.99), 3),
            "max": round(v[-1], 3), "sum": round(sum(v), 3)}


def busy_periods(rows, start, end):
    """Program-level busy periods between gaps (shapes._gap_spans), with the program's CPU in each (ms)."""
    gaps = shapes._gap_spans(rows, start, end)
    edges, t = [], start
    for a, b in gaps:
        if a > t:
            edges.append((t, a))
        t = b
    if end > t:
        edges.append((t, end))
    cpu = [0.0] * len(edges)
    import bisect
    starts = [a for a, _ in edges]
    for s in rows:
        i = bisect.bisect_right(starts, s.t_in + 1e-9) - 1
        if 0 <= i < len(edges):
            cpu[i] += s.run
    return [c for c in cpu if c > 0], len(gaps)


def compiled(workload, task_id):
    d = json.load(open(workload))
    ev = next(e for e in d["events"] if e.get("op") == "arrive" and e.get("id") == task_id)
    runs, sleeps = [], []
    for op in ev["program"]:
        if op["op"] == "RUN":
            runs.append(op["us"] / 1000.0)
        elif op["op"] == "SLEEP":
            sleeps.append(op["us"] / 1000.0)
    return {"task": task_id, "name": ev.get("name"), "runs_ms": qs(runs), "sleeps_ms": qs(sleeps),
            "share_past_slice": past(runs)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("run_dir"); ap.add_argument("phase")
    ap.add_argument("--workload"); ap.add_argument("--task"); ap.add_argument("--json")
    a = ap.parse_args()
    D, phase = a.run_dir, a.phase
    kv = read_kv(os.path.join(D, "report.kv"))
    meas_cpu = int(kv["pin.load_cpu"])
    job = bg.job_of(phase)
    base = os.path.join(D, f"perf.{phase}")
    segs = bg.load_segments(base + ".timehist.txt.gz")
    forks, _exits = bg.load_forks(base + ".forks.txt.gz")
    exec_rows = bg.load_exec_rows(base + ".forks.txt.gz")
    execs = {pid: f for _t, pid, f in exec_rows}
    ts_rows, _ = bg.load_taskstats(os.path.join(D, f"taskstats.{phase}.tsv"))
    recs = bg.process_records(ts_rows)
    root, tree, tid2pid, last_comm, _out = bg.phase_tree(job, segs, forks, meas_cpu, bg.launched_root(job, exec_rows))
    pids = sorted({tid2pid.get(t, t) for t in tree})
    role = {pid: (recs[pid]["comm"] if pid in recs else last_comm.get(pid, "?")) for pid in pids}
    prog = {p for p in pids if bg.is_program(job, execs.get(p), role.get(p))}
    rows = sorted((s for s in segs if s.cpu == meas_cpu and s.tid in tree and tid2pid.get(s.tid, s.tid) in prog),
                  key=lambda s: s.t_in)
    off_cpu = sum(s.run for s in segs if s.cpu != meas_cpu and s.tid in tree and tid2pid.get(s.tid, s.tid) in prog)
    start, end = rows[0].t_in, max(s.t_end for s in rows)
    cpu_ms = sum(s.run for s in rows)

    t_by, cpu_by = sweep(runnable_spans(rows), [(s.t_in, s.t_end) for s in rows], start, end)
    busy_t = sum(v for k, v in t_by.items() if k > 0)
    mean_k = sum(k * v for k, v in t_by.items() if k > 0) / busy_t if busy_t else None

    per_thread, all_thread_runs = {}, []
    by_tid = defaultdict(list)
    for s in rows:
        by_tid[s.tid].append(s)
    for tid, rs in sorted(by_tid.items(), key=lambda kv: -sum(s.run for s in kv[1])):
        runs = shapes.runs_between_blocks(rs)
        all_thread_runs.extend(runs)
        c = sum(s.run for s in rs)
        per_thread[f"{last_comm.get(tid, '?')}[{tid}/{tid2pid.get(tid, tid)}]"] = {
            "cpu_share": round(c / cpu_ms, 4), "runs_between_blocks_ms": qs(runs), "share_past_slice": past(runs)}
    merged_runs, n_gaps = busy_periods(rows, start, end)
    out = {"run_dir": os.path.relpath(D, ROOT), "phase": phase, "measured_cpu": meas_cpu,
           "processes": len(prog), "threads_with_rows": len(by_tid),
           "process_comms": sorted({role.get(p, "?") for p in prog}),
           "span_s": round(end - start, 3), "cpu_s": round(cpu_ms / 1000.0, 3),
           "cpu_off_measured_cpu_ms": round(off_cpu, 3),
           "saturation": round(cpu_ms / 1000.0 / (end - start), 5),
           "runnable_threads_time_share": shares(t_by),
           "runnable_threads_mean_while_any": round(mean_k, 3) if mean_k else None,
           "runnable_threads_max": max(t_by) if t_by else 0,
           "cpu_share_by_runnable_threads": shares(cpu_by),
           "per_thread_runs_pooled": {"runs_ms": qs(all_thread_runs), "share_past_slice": past(all_thread_runs)},
           "merged_stream_from_records": {"program_gaps": n_gaps, "busy_period_cpu_ms": qs(merged_runs),
                                          "share_past_slice": past(merged_runs)},
           "threads": dict(list(per_thread.items())[:12])}
    if a.workload:
        out["compiled"] = compiled(a.workload, a.task)
        out["compiled"]["workload"] = os.path.relpath(a.workload, ROOT)
    text = json.dumps(out, indent=1)
    if a.json:
        open(a.json, "w").write(text + "\n")
    print(text)


if __name__ == "__main__":
    main()
