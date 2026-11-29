"""The audit's reading of one batch-loop job's released per-thread records (13.2 spec, decision 2: demand and
parallelism).

For one repeat directory of a background campaign (meas-ci:background:*), the job's tree is selected exactly as the
campaign's own analyzer selects it (dataset/tools/meas/background/analyze.py: launched_root, phase_tree, the Tracker
window, the Deja Dup end), then read for what the merged batch loop cannot carry:

- concurrency: the number of the tree's threads runnable at once (on the CPU or waiting for it), time-weighted over
  the job's span. The job was pinned to one CPU, so at most one ran at a time; a count of k runnable says k CPUs
  could have been used at that instant on an unpinned machine, a lower bound on the parallel demand (a thread that
  would have run in parallel might have woken others sooner);
- blocking: the per-thread runs between voluntary blocks (shapes.runs_between_blocks, the rule the tables carry) and
  the tree-level runs (the tree's CPU between instants when no thread of it is runnable — what one merged task's RUN
  stands for once zero blocks join runs), each with its share of CPU past a slice (rule B1's 10 ms boot slice,
  harness/boot-defaults/ostep.json) and the longest;
- threads: alive, with CPU, and the busiest threads' shares.

Usage: python3 -I batch_tree.py <repeat-dir> <phase> [--json out.json]
Reads only; never runs anything from the record.
"""

import argparse
import json
import os
import sys
from collections import defaultdict

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), *([".."] * 6)))
sys.path.insert(0, os.path.join(REPO, "dataset", "tools"))

from meas.background import analyze as bg  # noqa: E402
from meas.build import analyze as build  # noqa: E402
from meas.build import shapes  # noqa: E402

SLICE_MS = 10.0   # the boot slice, harness/boot-defaults/ostep.json (rule B1 memo, correction of 2026-10-17)


def job_rows(D, phase, meas_cpu):
    base = os.path.join(D, f"perf.{phase}")
    segs = build.load_segments(base + ".timehist.txt.gz")
    forks, _exits = build.load_forks(base + ".forks.txt.gz")
    exec_rows = bg.load_exec_rows(base + ".forks.txt.gz")
    execs = {pid: f for _t, pid, f in exec_rows}
    job = bg.job_of(phase)
    root, tree, tid2pid, last_comm, _out = bg.phase_tree(job, segs, forks, meas_cpu, bg.launched_root(job, exec_rows))
    rows = [s for s in segs if s.cpu == meas_cpu and s.tid in tree]
    if job == "dejadup":
        ends = [s.t_end for s in segs if tid2pid.get(s.tid, s.tid) == root]
        if ends:
            rows = [s for s in rows if s.t_in < max(ends)]
    if job == "tracker":
        edges = build.load_edges(D)
        _trk, rows = bg.tracker_window(D, phase, edges, exec_rows, root, rows, execs, tid2pid)
    off_cpu = sum(s.run for s in segs if s.cpu != meas_cpu and s.tid in tree)
    return rows, tid2pid, last_comm, execs, off_cpu


def busy_spans(rows):
    """Per row, the span the thread is runnable: from its wake (or its preemption) to its sched-out, and after a
    preemption (sched-out in R) until its next sched-in — the spans shapes._gap_spans reads."""
    by_tid = defaultdict(list)
    for s in rows:
        by_tid[s.tid].append(s)
    spans = []
    for tid, ss in by_tid.items():
        ss.sort(key=lambda s: s.t_in)
        for i, s in enumerate(ss):
            spans.append((s.t_wake, s.t_end, tid))
            if s.state[:1] == "R" and i + 1 < len(ss):
                spans.append((s.t_end, ss[i + 1].t_in, tid))
    return spans


def concurrency(rows, start, end):
    """Time-weighted distribution of the number of distinct tree threads runnable at once over [start, end] (s)."""
    ev = []
    for a, b, tid in busy_spans(rows):
        a, b = max(a, start), min(b, end)
        if b > a:
            ev.append((a, 1, tid))
            ev.append((b, -1, tid))
    ev.sort(key=lambda e: (e[0], e[1]))
    count = defaultdict(int)   # tid -> overlapping spans (a thread's spans may touch)
    k, t_prev, hist = 0, start, defaultdict(float)
    for t, d, tid in ev:
        hist[k] += t - t_prev
        t_prev = t
        before = count[tid] > 0
        count[tid] += d
        after = count[tid] > 0
        k += (after and not before) - (before and not after)
    hist[k] += end - t_prev
    span = end - start
    busy = sum(v for kk, v in hist.items() if kk >= 1)
    return {"span_s": round(span, 3),
            "share_of_span": {str(kk): round(v / span, 4) for kk, v in sorted(hist.items())},
            "share_of_busy_with_2plus": round(sum(v for kk, v in hist.items() if kk >= 2) / busy, 4) if busy else None,
            "share_of_busy_with_3plus": round(sum(v for kk, v in hist.items() if kk >= 3) / busy, 4) if busy else None,
            "mean_runnable_when_busy": round(sum(kk * v for kk, v in hist.items()) / busy, 3) if busy else None,
            "max_runnable": max(hist) if hist else 0}


def cpu_while_others_wait(rows):
    """The share of the tree's CPU delivered while at least one other tree thread was runnable and waiting."""
    # one sweep: per tid, its runnable spans (busy_spans) and its on-CPU segments; on the one measured CPU a tree
    # thread is on it while another is runnable exactly when the runnable count is 2 or more and one is running
    ev = []
    for a, b, tid in busy_spans(rows):
        if b > a:
            ev += [(a, 0, 1, tid), (b, 0, -1, tid)]
    for s in rows:
        if s.t_end > s.t_in:
            ev += [(s.t_in, 1, 1, s.tid), (s.t_end, 1, -1, s.tid)]
    ev.sort(key=lambda e: (e[0], e[2]))
    cnt = defaultdict(int)
    k = running = 0
    tp, hit = None, 0.0
    for t, kind, d, tid in ev:
        if tp is not None and running >= 1 and k >= 2:
            hit += t - tp
        tp = t
        if kind == 1:
            running += d
        else:
            before = cnt[tid] > 0
            cnt[tid] += d
            after = cnt[tid] > 0
            k += (after and not before) - (before and not after)
    total = sum(s.run for s in rows) / 1000.0
    return round(hit / total, 4) if total else None


def tree_level_runs(rows, start, end):
    """The tree's CPU between program-level gaps (no tree thread runnable): the RUN one merged task would carry."""
    gaps = shapes._gap_spans(rows, start, end)
    import bisect
    gstarts = [g[0] for g in gaps]
    acc = defaultdict(float)
    for s in rows:
        i = bisect.bisect_right(gstarts, s.t_in)   # the stretch index: gaps before this row's start
        acc[i] += s.run
    return [v for v in acc.values() if v > 0]


def run_stats(runs_ms):
    if not runs_ms:
        return {"n": 0}
    v = sorted(runs_ms)
    tot = sum(v)
    return {"n": len(v), "cpu_s": round(tot / 1000, 3), "mean_ms": round(tot / len(v), 4),
            "p50_ms": round(v[len(v) // 2], 4), "max_ms": round(v[-1], 3),
            "share_cpu_past_slice": round(shapes.share_past_slice(v, SLICE_MS), 4),
            "share_cpu_in_runs_ge_slice": round(sum(x for x in v if x >= SLICE_MS) / tot, 4)}


def analyze(D, phase):
    report = json.load(open(os.path.join(D, "report.json"))) if os.path.exists(os.path.join(D, "report.json")) else {}
    meas_cpu = int(report.get("pin.load_cpu", 3))
    rows, tid2pid, last_comm, execs, off_cpu = job_rows(D, phase, meas_cpu)
    rows.sort(key=lambda s: s.t_in)
    start, end = rows[0].t_in, max(s.t_end for s in rows)
    cpu_by_tid = defaultdict(float)
    for s in rows:
        cpu_by_tid[s.tid] += s.run
    tot = sum(cpu_by_tid.values())
    by_tid_rows = defaultdict(list)
    for s in rows:
        by_tid_rows[s.tid].append(s)
    per_thread = []
    for rs in by_tid_rows.values():
        per_thread.extend(shapes.runs_between_blocks(rs))
    top = sorted(cpu_by_tid.items(), key=lambda kv: -kv[1])[:5]
    by_exec = defaultdict(float)
    for tid, c in cpu_by_tid.items():
        pid = tid2pid.get(tid, tid)
        by_exec[(execs.get(pid) or last_comm.get(tid) or "?").rsplit("/", 1)[-1]] += c
    return {"dir": os.path.basename(D), "phase": phase, "meas_cpu": meas_cpu,
            "tree_cpu_s": round(tot / 1000, 3), "tree_cpu_off_measured_cpu_ms": round(off_cpu, 3),
            "job_span_s": round(end - start, 3), "cpu_over_span": round(tot / 1000 / (end - start), 4),
            "threads_with_cpu": len(cpu_by_tid), "processes_with_cpu": len({tid2pid.get(t, t) for t in cpu_by_tid}),
            "top_threads": [{"tid": t, "comm": last_comm.get(t), "share": round(c / tot, 4)} for t, c in top],
            "cpu_by_exec_top": {k: round(v / tot, 4) for k, v in sorted(by_exec.items(), key=lambda kv: -kv[1])[:6]},
            "concurrency": concurrency(rows, start, end),
            "cpu_share_while_another_tree_thread_waits": cpu_while_others_wait(rows),
            "per_thread_runs": run_stats(per_thread),
            "tree_level_runs": run_stats(tree_level_runs(rows, start, end))}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("run_dir")
    ap.add_argument("phase")
    ap.add_argument("--json")
    a = ap.parse_args()
    out = analyze(a.run_dir, a.phase)
    if a.json:
        json.dump(out, open(a.json, "w"), indent=1)
    print(json.dumps(out))


if __name__ == "__main__":
    main()
