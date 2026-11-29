#!/usr/bin/env python3
"""13.2, the model strand, the build-batch group: a measured build's process tree against the dataset's tasks.

build_tree.py RUN_DIR PHASE {kernel|dkms} [--workload WORKLOAD.json --task ID] [--json OUT]

From one released repeat (run.sh output, extracted) — the 9.6 kernel build (`build-j8-warm`, the tree under `make`,
dataset/tools/meas/build/analyze.py's build_tree) or the 9.10 DKMS build (`dkms-install`, the hook run that built
the module, dataset/tools/meas/background/analyze.py's hook_subtrees) — on the measured CPU:

- the time share of the build's span with k of its threads runnable at once (on the CPU or waiting for it, as
  batch_tree.py reads it), over every process of the tree, over the `cc1` processes, over the `make` processes, and
  the number of make jobs (a non-make child of a make and its subtree, 9.6 D2) with a thread runnable at once;
- the live jobs over time (9.6's concurrency: fork to last exit);
- per role, the runs between voluntary blocks (9.6's shapes.runs_between_blocks) and the share of the role's CPU
  past one slice since a voluntary block at 10, 50 and 100 ms — rule B1's reading of each process as its own task;
- the `make` processes as one merged stream (the orchestrator task merges every make of the build): their
  program-level busy periods and the share past each slice;
- DKMS only: the serial tail (modbuild's: after the last object or link job, outside the jobs and the makes) — its
  processes, the runnable count in it, and its runs;
- with --workload/--task: the compiled orchestrator in a committed core-set workload — its RUN ops, `fork_cap`, the
  spawn table's members per job, and the jobs the fork cap holds in flight at once with every slot taken (the
  members of consecutive jobs in spawn order summed to `fork_cap`, the last job counted when its first member fits),
  and per spawned role the share of its RUN CPU past each slice.

Run from the repository root with `python3 -I`.
"""

import argparse
import json
import os
import sys
from collections import defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, *[".."] * 6))
sys.path.insert(0, os.path.join(ROOT, "dataset", "tools"))
sys.path.insert(0, HERE)
from meas.background import analyze as bg     # noqa: E402
from meas.background import modbuild          # noqa: E402
from meas.build import analyze as ba          # noqa: E402
from meas.build import shapes                 # noqa: E402
import batch_tree as bt                       # noqa: E402


def job_runnable(rows, member_job, start, end):
    """Time share with k jobs having a runnable thread."""
    ev = []
    by_job = defaultdict(list)
    for s in rows:
        j = member_job.get(s._pid)
        if j is not None:
            by_job[j].append(s)
    for j, rs in by_job.items():
        spans = bt.runnable_spans(rs)
        # union of the job's spans
        spans.sort()
        cur = None
        for a, b in spans:
            if cur and a <= cur[1]:
                cur[1] = max(cur[1], b)
            else:
                if cur:
                    ev.append((cur[0], 1)); ev.append((cur[1], -1))
                cur = [a, b]
        if cur:
            ev.append((cur[0], 1)); ev.append((cur[1], -1))
    ev.sort()
    k, prev, t_by = 0, start, defaultdict(float)
    for t, d in ev:
        t = min(max(t, start), end)
        if t > prev:
            t_by[k] += t - prev
        k += d
        prev = max(prev, t)
    return t_by


def runnable(rows, start, end):
    t_by, cpu_by = bt.sweep(bt.runnable_spans(rows), [(s.t_in, s.t_end) for s in rows], start, end)
    busy = sum(v for k, v in t_by.items() if k > 0)
    return {"time_share": bt.shares(t_by), "cpu_share": bt.shares(cpu_by),
            "mean_while_any": round(sum(k * v for k, v in t_by.items() if k > 0) / busy, 3) if busy else None,
            "max": max(t_by) if t_by else 0}


def compiled(workload, task_id):
    d = json.load(open(workload))
    ev = next(e for e in d["events"] if e.get("op") == "arrive" and e.get("id") == task_id)
    runs = [op["us"] / 1000.0 for op in ev["program"] if op["op"] == "RUN"]
    cap = ev.get("fork_cap")
    jobs = defaultdict(list)
    order = []
    role_runs = defaultdict(list)
    for m in ev.get("spawn_table", []):
        parts = m["id"].split(".")
        j = ".".join(parts[:2])
        if j not in jobs:
            order.append(j)
        jobs[j].append(m)
        # each RUN of a member is ended by its WAKE+WAIT or EXIT: a voluntary block follows every step
        for op in m["program"]:
            if op["op"] == "RUN":
                role_runs[m["name"]].append(op["us"] / 1000.0)
    sizes = [len(jobs[j]) for j in order]
    in_flight = []
    for i in range(len(sizes)):
        live, n = 0, 0
        for s in sizes[i:]:
            if live >= cap:
                break
            live += s; n += 1
        in_flight.append(n)
    tot = sum(sum(v) for v in role_runs.values())
    return {"task": task_id, "name": ev.get("name"), "fork_cap": cap, "jobs": len(order),
            "members_per_job": dict(sorted({str(s): sizes.count(s) for s in set(sizes)}.items())),
            "jobs_in_flight_with_every_slot_taken": bt.qs(in_flight),
            "orchestrator_runs_ms": bt.qs(runs), "orchestrator_share_past_slice": bt.past(runs),
            "spawned_cpu_s": round(tot / 1000.0, 3),
            "roles": {r: {"cpu_share": round(sum(v) / tot, 4), "runs_ms": bt.qs(v), "share_past_slice": bt.past(v)}
                      for r, v in sorted(role_runs.items(), key=lambda kv: -sum(kv[1]))}}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("run_dir"); ap.add_argument("phase"); ap.add_argument("kind", choices=("kernel", "dkms"))
    ap.add_argument("--workload"); ap.add_argument("--task"); ap.add_argument("--json")
    a = ap.parse_args()
    D, phase = a.run_dir, a.phase
    kv = bt.read_kv(os.path.join(D, "report.kv"))
    meas_cpu = int(kv["pin.load_cpu"])
    base = os.path.join(D, f"perf.{phase}")
    segs = ba.load_segments(base + ".timehist.txt.gz")
    forks, exits = ba.load_forks(base + ".forks.txt.gz")
    ts_rows, _ = ba.load_taskstats(os.path.join(D, f"taskstats.{phase}.tsv"))
    recs = ba.process_records(ts_rows)
    out = {"run_dir": os.path.relpath(D, ROOT), "phase": phase, "measured_cpu": meas_cpu}
    if a.kind == "kernel":
        root, tree, tid2pid, role, parent_pid, _o = ba.build_tree(phase, segs, forks, recs, meas_cpu)
        jobs, makes = ba.jobs_of(tree, tid2pid, role, parent_pid, forks, exits, recs)
    else:
        exec_rows = bg.load_exec_rows(base + ".forks.txt.gz")
        subs = bg.hook_subtrees(exec_rows, forks)
        on_all = [s for s in segs if s.cpu == meas_cpu]
        cpu_of = {r: sum(s.run for s in on_all if s.tid in seen) for r, (_f, seen) in subs.items()}
        hook_root = max(cpu_of, key=cpu_of.get)
        tree = subs[hook_root][1]
        last_comm = {s.tid: s.comm for s in segs}
        tid2pid, role, parent_pid = modbuild.hook_run(tree, segs, forks, recs, last_comm)
        jobs = modbuild.jobs_of(tree, tid2pid, role, parent_pid, forks, exits, recs)
        out["hook_runs_cpu_ms"] = {subs[r][0]: round(c, 3) for r, c in cpu_of.items()}
        out["hook_built"] = subs[hook_root][0]
    rows = sorted((s for s in segs if s.cpu == meas_cpu and s.tid in tree), key=lambda s: s.t_in)
    pid_of = lambda s: tid2pid.get(s.tid, s.tid)
    start, end = rows[0].t_in, max(s.t_end for s in rows)
    cpu_ms = sum(s.run for s in rows)
    role_of = lambda s: role.get(pid_of(s), "?")
    member_job = {}
    for i, j in enumerate(jobs):
        for x in j["members"]:
            member_job[x] = i

    class R:   # a row with its pid, for job_runnable
        __slots__ = ("t_in", "t_wake", "t_end", "run", "tid", "state", "_pid")

        def __init__(self, s):
            self.t_in, self.t_wake, self.t_end, self.run, self.tid, self.state = s.t_in, s.t_wake, s.t_end, s.run, s.tid, s.state
            self._pid = pid_of(s)
    rr = [R(s) for s in rows]
    make_rows = [s for s in rows if role_of(s) == "make"]
    out.update({
        "processes": len({pid_of(s) for s in rows}), "span_s": round(end - start, 3), "cpu_s": round(cpu_ms / 1000.0, 3),
        "jobs": len(jobs), "job_kinds": dict(sorted(defaultdict(int, {k: sum(1 for j in jobs if j["kind"] == k)
                                                                         for k in {j["kind"] for j in jobs}}).items())),
        "live_jobs": ba.concurrency(jobs),
        "runnable_threads_all": runnable(rows, start, end),
        "runnable_threads_cc1": runnable([s for s in rows if role_of(s) in ("cc1", "cc1plus")], start, end),
        "runnable_threads_make": runnable(make_rows, start, end),
        "jobs_with_a_runnable_thread_time_share": bt.shares(job_runnable(rr, member_job, start, end)),
    })
    # per role: runs between voluntary blocks per thread
    by_role = defaultdict(list)
    by_tid = defaultdict(list)
    for s in rows:
        by_tid[s.tid].append(s)
    for tid, rs in by_tid.items():
        by_role[role.get(tid2pid.get(tid, tid), "?")].extend(shapes.runs_between_blocks(rs))
    out["roles"] = {r: {"cpu_share": round(sum(v) / cpu_ms, 4), "runs_ms": bt.qs(v), "share_past_slice": bt.past(v)}
                    for r, v in sorted(by_role.items(), key=lambda kv: -sum(kv[1]))[:14]}
    all_runs = [x for v in by_role.values() for x in v]
    out["all_processes_share_past_slice"] = bt.past(all_runs)
    if make_rows:
        merged, n_gaps = bt.busy_periods(make_rows, make_rows[0].t_in, max(s.t_end for s in make_rows))
        out["make_merged"] = {"make_processes": len({pid_of(s) for s in make_rows}),
                              "cpu_s": round(sum(s.run for s in make_rows) / 1000.0, 3),
                              "program_gaps": n_gaps, "busy_period_cpu_ms": bt.qs(merged),
                              "share_past_slice": bt.past(merged)}
    if a.kind == "dkms":
        ends = [j["end"] for j in jobs if j["kind"] in ("object", "link") and j["end"] is not None]
        t_last = max(ends)
        in_job = {x for j in jobs for x in j["members"]}
        make_pids = {pid_of(s) for s in make_rows}
        tail = [s for s in rows if s.t_in >= t_last and pid_of(s) not in in_job and pid_of(s) not in make_pids]
        tail_by = defaultdict(float)
        for s in tail:
            tail_by[role_of(s)] += s.run
        tr = defaultdict(list)
        for s in tail:
            tr[s.tid].append(s)
        tail_runs = [x for rs in tr.values() for x in shapes.runs_between_blocks(rs)]
        merged, n_gaps = bt.busy_periods(tail, tail[0].t_in, max(s.t_end for s in tail))
        out["tail"] = {"start_s_into_build": round(t_last - start, 3), "processes": len({pid_of(s) for s in tail}),
                       "cpu_s": round(sum(s.run for s in tail) / 1000.0, 3),
                       "cpu_by_comm_ms": {k: round(v, 1) for k, v in sorted(tail_by.items(), key=lambda kv: -kv[1])[:10]},
                       "runnable_threads": runnable(tail, tail[0].t_in, max(s.t_end for s in tail)),
                       "per_process_runs_share_past_slice": bt.past(tail_runs),
                       "merged_busy_period_cpu_ms": bt.qs(merged), "merged_share_past_slice": bt.past(merged)}
    if a.workload:
        out["compiled"] = compiled(a.workload, a.task)
        out["compiled"]["workload"] = os.path.relpath(a.workload, ROOT)
    text = json.dumps(out, indent=1)
    if a.json:
        open(a.json, "w").write(text + "\n")
    print(text)


if __name__ == "__main__":
    main()
