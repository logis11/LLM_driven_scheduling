"""The unattended upgrade unpinned: the parallelism its tree used in 9.10's upgrade probe (session 95, run 37579102734,
release meas-ci-probes-2026-10-07), where the job ran through pid 1 on the harness CPUs, not pinned to one.

The job's tree is selected as dataset/tools/meas/session/upgrade_probe.py selects it (pid 1's children inside the
`job` window that execute apt-helper or apt.systemd.daily, and their descendants). Over the job window it reads the
number of the tree's threads on a CPU at once (every CPU) and runnable at once, time-weighted, and the CPU by
executed program; and the per-thread and tree-level runs between voluntary blocks as batch_tree.py reads them.

Usage: python3 -I probe_parallel.py <probe-dir> [--json out.json]
"""

import argparse
import json
import os
import sys
from collections import defaultdict, namedtuple

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), *([".."] * 6)))
sys.path.insert(0, os.path.join(REPO, "dataset", "tools"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from meas.session import upgrade_probe as up  # noqa: E402
from meas.build import analyze as build  # noqa: E402
import batch_tree as bt  # noqa: E402

Seg = namedtuple("Seg", "t_in t_wake t_end run comm tid pid state cpu")


def sweep(intervals, start, end):
    ev = []
    for a, b in intervals:
        a, b = max(a, start), min(b, end)
        if b > a:
            ev += [(a, 1), (b, -1)]
    ev.sort()
    k, tp, hist = 0, start, defaultdict(float)
    for t, d in ev:
        hist[k] += t - tp
        tp = t
        k += d
    hist[k] += end - tp
    return hist


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("dir")
    ap.add_argument("--json")
    a = ap.parse_args()
    D = a.dir
    wins = up.windows(D)
    rows_cpu, _span = up.load_trace(os.path.join(D, "perf.upgrade-probe.timehist.txt.gz"))
    fp = os.path.join(D, "perf.upgrade-probe.forks.txt.gz")
    forks, _exits = build.load_forks(fp)
    execs = up.load_execs(fp)
    rows_pid = {r.tid: r.pid for r, _c in rows_cpu}
    parent = up.tree(forks, rows_pid)
    execs_of = defaultdict(list)
    for _t, pid, f in execs:
        execs_of[pid].append(f)
    j0, j1 = wins["job"]
    roots = [c for c, (t, p) in parent.items() if p == 1 and t is not None and j0 <= t <= j1
             and any(f.rsplit("/", 1)[-1] in up.JOB_EXECS for f in execs_of.get(c, ()))]
    job = up.descendants(roots, parent)
    segs = [Seg(r.t_in, r.t_wake, r.t_end, r.run, r.comm, r.tid, r.pid, r.state, cpu)
            for r, cpu in rows_cpu if r.pid in job and r.t_in < j1 + 5]
    segs.sort(key=lambda s: s.t_in)
    start, end = min(s.t_in for s in segs), max(s.t_end for s in segs)
    tot = sum(s.run for s in segs) / 1000
    on_cpu = sweep([(s.t_in, s.t_end) for s in segs], start, end)
    runnable = defaultdict(float)
    conc = bt.concurrency(segs, start, end)
    cpus = defaultdict(float)
    for s in segs:
        cpus[s.cpu] += s.run / 1000
    by_exec = defaultdict(float)
    last_exec = {pid: fs[-1].rsplit("/", 1)[-1] for pid, fs in execs_of.items()}
    for s in segs:
        by_exec[last_exec.get(s.pid, s.comm)] += s.run / 1000
    by_tid = defaultdict(list)
    for s in segs:
        by_tid[s.tid].append(s)
    per_thread = [r for rs in by_tid.values() for r in bt.shapes.runs_between_blocks(rs)]
    span = end - start
    busy = sum(v for k, v in on_cpu.items() if k >= 1)
    out = {"dir": os.path.basename(D), "job_window_s": round(j1 - j0, 3), "roots": roots, "processes": len(job),
           "threads_with_cpu": len(by_tid), "tree_cpu_s": round(tot, 3), "span_s": round(span, 3),
           "cpu_over_span": round(tot / span, 4),
           "cpu_s_by_cpu": {str(k): round(v, 3) for k, v in sorted(cpus.items())},
           "on_cpu_at_once_share_of_span": {str(k): round(v / span, 4) for k, v in sorted(on_cpu.items())},
           "share_of_on_cpu_time_with_2plus_on_cpu": round(sum(v for k, v in on_cpu.items() if k >= 2) / busy, 4),
           "runnable_concurrency": conc,
           "cpu_by_exec_top": {k: round(v / tot, 4) for k, v in sorted(by_exec.items(), key=lambda kv: -kv[1])[:8]},
           "per_thread_runs": bt.run_stats(per_thread),
           "tree_level_runs": bt.run_stats(bt.tree_level_runs(segs, start, end))}
    if a.json:
        json.dump(out, open(a.json, "w"), indent=1)
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
