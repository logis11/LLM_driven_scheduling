#!/usr/bin/env python3
"""Read one released campaign run folder for the demand-and-parallelism test and the frame-serving thread's waits
(13.2 audit, model strand, playback-and-game group).

records.py RUN_DIR PHASE [--ref COMPONENT] [--cycle-rule silence_ms|min_run_ms --cycle-value V --cycle-spacing S]
           [--sat-share 0.9] [--json OUT]

RUN_DIR is an extracted run folder of a released archive (run.sh's output: report.json, snap.<phase>.*.json,
perf.<phase>.timehist.txt.gz with rows `time [cpu] comm[tid/pid] wait sch_delay run [state]`, perf.<phase>.wakeups.txt.gz
with `timehist -w` rows `time [cpu] waker[tid/pid] ... awakened: wakee[tid/pid]`). The folder is data: it is parsed,
nothing in it is executed. The parsers are the campaign's own (dataset/tools/meas/campaign/analyze.py: load_rows,
load_all_wakeups, merge_resumes, pid_roles, component_name), imported from the repository by absolute path.

Per phase, over the application's process tree (the snapshots' pids, harness comms dropped as analyze.py drops them):

- cpus: the CPUs the tree's rows ran on — one CPU is the single-core pin (9.5 D21).
- demand at once: k(t), the number of the tree's threads runnable at t (running or waiting to run), each segment
  runnable over [schedule-in - sch_delay, schedule-in + run]; time-weighted shares of the phase with k >= 1, 2, 3, 4
  and the CPU-seconds the tree asked for per second it asked for any (mean k over k >= 1). On a one-CPU record k >= 2
  is time the tree asked for more than the one CPU it had; on a multi-CPU record running(t), the threads actually on
  a CPU at once, is reported beside it.
- when it blocks: the tree's busy stretches — the union of its runnable intervals, each stretch the tree asked for CPU
  without a pause, what one merged task fed the same work at the same wakes would run without a voluntary block on
  one CPU; against each thread's longest wake (merge_resumes: a wake's run summed across preemptions, i.e. a thread's
  stretch between voluntary blocks).
- the reference thread (the medium's frame-serving or audio thread, the cycle starts of pool.py's CYCLES): who wakes it
  (waker kind: an idle CPU's interrupt = timer, a tree thread by comm, another process), its sch_delay, and its
  inter-wake interval; the same inside saturated seconds (the tree's CPU over one second >= --sat-share).
- cycles (D75's rule, pool.py cycle_windows): the tree's work per cycle, the part of it the reference thread did, and
  the share of cycles whose work exceeds the period (the merged job's own overrun).
- the in-tree wakeup graph: the most frequent waker -> wakee pairs inside the tree.
"""
import argparse
import bisect
import gzip
import json
import os
import re
import statistics
import sys

REPO = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "..", "..", ".."))
sys.path.insert(0, os.path.join(REPO, "dataset", "tools", "meas", "campaign"))
import analyze  # noqa: E402  (the campaign's own parsers)


def pct(v, q):
    return analyze.pct(v, q)


def load_wake_edges(path, pids):
    """[(t, waker_comm, waker_tid, waker_pid, wakee_tid)] for wakees in the tree."""
    out = []
    with analyze.open_text(path) as h:
        for line in h:
            m = analyze.WAKE.match(line)
            if not m:
                continue
            t, _, waker, wakee = m.groups()
            km, wm = analyze.TASK.match(wakee.strip()), analyze.TASK.match(waker.strip())
            if not km:
                continue
            kpid = int(km.group(3)) if km.group(3) else int(km.group(2))
            if kpid not in pids:
                continue
            if wm:
                wc, wt = wm.group(1), int(wm.group(2))
                wp = int(wm.group(3)) if wm.group(3) else wt
            else:
                wc, wt, wp = waker.strip(), -1, -1
            out.append((float(t), wc, wt, wp, int(km.group(2))))
    out.sort()
    return out


def sweep(intervals):
    """Time-weighted distribution of overlap count, and the union's stretches."""
    ev = []
    for a, b in intervals:
        if b > a:
            ev.append((a, 1))
            ev.append((b, -1))
    ev.sort()
    k, last, dist, spans, s0, merged_spans = 0, None, {}, [], None, []
    for t, d in ev:
        if last is not None and k > 0:
            dist[k] = dist.get(k, 0.0) + (t - last)
        if k == 0 and d > 0:
            s0 = t
        k += d
        if k == 0 and s0 is not None:
            spans.append((s0, t))
            s0 = None
        last = t
    # timehist prints whole microseconds: a stretch that ends where the next begins (within 2 us) is one stretch
    for a_, b_ in spans:
        if merged_spans and a_ - merged_spans[-1][1] <= 2e-6:
            merged_spans[-1][1] = b_
        else:
            merged_spans.append([a_, b_])
    stretches = [b_ - a_ for a_, b_ in merged_spans]
    return dist, stretches


def share_ge(dist, span, n):
    return round(sum(v for k, v in dist.items() if k >= n) / span, 5)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("run_dir")
    ap.add_argument("phase")
    ap.add_argument("--ref")
    ap.add_argument("--cycle-rule")
    ap.add_argument("--cycle-value", type=float)
    ap.add_argument("--cycle-spacing", type=float, default=0.0)
    ap.add_argument("--sat-share", type=float, default=0.9)
    ap.add_argument("--only-role", help="keep only this process role (pid_roles); with renderer, the page renderers of "
                    "renderers.tsv, as desktop/analyze.py keeps them, and the control tab (the fastest) dropped")
    ap.add_argument("--per-process", action="store_true", help="demand and stretches per process, summarised")
    ap.add_argument("--json")
    a = ap.parse_args()
    D, ph = a.run_dir, a.phase
    report = json.load(open(os.path.join(D, "report.json")))
    pids = set()
    for snap in (f"snap.{ph}.before.json", f"snap.{ph}.after.json"):
        p = os.path.join(D, snap)
        if os.path.exists(p):
            pids |= {pr["pid"] for pr in json.load(open(p))["procs"]}
    th = os.path.join(D, f"perf.{ph}.timehist.txt.gz")
    wk = os.path.join(D, f"perf.{ph}.wakeups.txt.gz")
    segs, (t0, t1), _ = analyze.load_rows(th, pids)
    span = t1 - t0
    roles = analyze.pid_roles(D, ph)
    cpus = {}
    # the CPU column: load_rows drops it, so re-read it for the tree's rows
    with analyze.open_text(th) as h:
        for line in h:
            m = analyze.ROW.match(line)
            if not m:
                continue
            tm = analyze.TASK.match(m.group(3).strip())
            if not tm:
                continue
            pid = int(tm.group(3)) if tm.group(3) else int(tm.group(2))
            if pid in pids and tm.group(1) not in analyze.HARNESS_COMMS:
                cpus[int(m.group(2))] = cpus.get(int(m.group(2)), 0) + float(m.group(6))
    if a.only_role:
        segs = [x for x in segs if roles.get(x.pid, "main") == a.only_role]
        if a.only_role == "renderer":
            sys.path.insert(0, os.path.join(REPO, "dataset", "tools"))
            from meas.desktop.analyze import page_renderers, drop_control_tab
            pages = page_renderers(D)
            if pages is not None:
                segs = [x for x in segs if x.pid in pages]
            segs, _ = drop_control_tab(segs, span)
        pids_kept = {x.pid for x in segs}
    wakeups = analyze.load_all_wakeups(wk, pids)
    wakes, merged = analyze.merge_resumes(segs, wakeups)
    name = lambda r: analyze.component_name(roles.get(r.pid, "main"), r.comm)

    # demand at once and the tree's busy stretches
    runnable = [(s.t_wake, s.t_end) for s in segs]
    running = [(s.t_in, s.t_end) for s in segs]
    kdist, stretches = sweep(runnable)
    rdist, _ = sweep(running)
    asked = sum(k * v for k, v in kdist.items())
    anyt = sum(kdist.values())
    out = {"run_dir": os.path.basename(os.path.normpath(D)), "app": report.get("app"), "repeat": report.get("repeat"),
           "phase": ph, "span_s": round(span, 3), "tree_threads": len({s.tid for s in segs}),
           "cpus_ms": {str(c): round(v, 1) for c, v in sorted(cpus.items())},
           "cpu_share": round(sum(s.run for s in segs) / 1000 / span, 5),
           "segments": len(segs), "wakes": len(wakes), "resumes_merged": merged,
           "demand": {"share_k_ge": {n: share_ge(kdist, span, n) for n in (1, 2, 3, 4)},
                      "mean_k_when_any": round(asked / anyt, 4) if anyt else None,
                      "max_k": max(kdist) if kdist else 0},
           "running": {"share_ge": {n: share_ge(rdist, span, n) for n in (1, 2, 3, 4)},
                       "max": max(rdist) if rdist else 0},
           "tree_busy_stretch_ms": {"n": len(stretches), "p50": pct([x * 1000 for x in stretches], .5),
                                    "p99": pct([x * 1000 for x in stretches], .99),
                                    "max": round(max(stretches, default=0) * 1000, 3),
                                    "n_ge_10ms": sum(1 for x in stretches if x >= 0.010),
                                    "n_ge_100ms": sum(1 for x in stretches if x >= 0.100)}}
    per = {}
    for w in wakes:
        per.setdefault(name(w), []).append(w.run)
    out["thread_longest_wake_ms"] = dict(sorted(((c, round(max(v), 3)) for c, v in per.items()),
                                                key=lambda kv: -kv[1])[:8])
    # each thread's own runnable stretches — consecutive segments whose runnable intervals touch (a preempted thread
    # stays runnable: timehist's sch_delay after a switch-out in state R runs from that switch-out), i.e. the thread's
    # stretch between voluntary blocks read without the wakeup rows; its CPU inside the stretch
    byt = {}
    for x in segs:
        byt.setdefault(x.tid, []).append(x)
    best = {}
    for tid, xs in byt.items():
        xs.sort(key=lambda r: r.t_wake)
        a0, a1, cpu = xs[0].t_wake, xs[0].t_end, xs[0].run
        for x in xs[1:] + [None]:
            if x is not None and x.t_wake <= a1 + 2e-6:
                a1, cpu = max(a1, x.t_end), cpu + x.run
                continue
            c = name(xs[0])
            if cpu > best.get(c, (0, 0))[0]:
                best[c] = (cpu, (a1 - a0) * 1000)
            if x is not None:
                a0, a1, cpu = x.t_wake, x.t_end, x.run
    out["thread_longest_runnable_cpu_ms"] = {c: [round(v[0], 3), round(v[1], 3)] for c, v in
                                             sorted(best.items(), key=lambda kv: -kv[1][0])[:8]}
    out["thread_cpu_ms"] = dict(sorted(((c, round(sum(v), 1)) for c, v in per.items()), key=lambda kv: -kv[1])[:10])

    # in-tree wakeup graph
    edges = load_wake_edges(wk, pids)
    tid_name = {s.tid: name(s) for s in segs}
    pair = {}
    kind = {}
    for t, wc, wt, wp, kt in edges:
        wn = tid_name.get(wt, wc) if wp in pids else ("timer" if wc.startswith("swapper") else
                                                      ("irq" if analyze.KERNEL_COMM.match(wc) else "ext:" + wc))
        key = (wn if wp in pids else wn, tid_name.get(kt, "?"))
        pair[key] = pair.get(key, 0) + 1
    out["wake_graph_top"] = [{"waker": k[0], "wakee": k[1], "n": n, "in_tree": k[0] in set(tid_name.values())}
                             for k, n in sorted(pair.items(), key=lambda kv: -kv[1])[:20]]

    # per-second tree CPU, for the saturated seconds
    nsec = int(span) + 1
    sec = [0.0] * nsec
    for s in segs:
        i = int(s.t_in - t0)
        if 0 <= i < nsec:
            sec[i] += s.run / 1000
    sat = {i for i, v in enumerate(sec[:-1]) if v >= a.sat_share}
    out["saturated_seconds"] = len(sat)
    out["per_second_cpu"] = {"p50": pct(sec[:-1], .5), "p90": pct(sec[:-1], .9), "max": round(max(sec[:-1] or [0]), 4)}

    if a.ref:
        ref = [w for w in wakes if name(w) == a.ref]
        ref_ids = {w.tid for w in ref}
        # who woke it
        who = {}
        for t, wc, wt, wp, kt in edges:
            if kt in ref_ids:
                k = (tid_name.get(wt, wc) if wp in pids else
                     ("timer" if wc.startswith("swapper") else ("irq" if analyze.KERNEL_COMM.match(wc) else "ext:" + wc)))
                who[k] = who.get(k, 0) + 1
        tot = sum(who.values()) or 1
        rs = sorted(ref, key=lambda r: r.t_in)
        delay = [(r.t_in - r.t_wake) * 1000 for r in rs]
        ivl = [(b.t_wake - a_.t_wake) * 1000 for a_, b in zip(rs, rs[1:])]
        in_sat = [i for i, r in enumerate(rs) if int(r.t_in - t0) in sat]
        out["ref"] = {"component": a.ref, "wakes": len(rs), "cpu_ms": round(sum(r.run for r in rs), 1),
                      "woken_by": {k: round(v / tot, 4) for k, v in sorted(who.items(), key=lambda kv: -kv[1])[:8]},
                      "sch_delay_ms": {"p50": pct(delay, .5), "p99": pct(delay, .99), "max": round(max(delay or [0]), 3),
                                       "share_over_ms": {str(h): round(sum(1 for x in delay if x > h) / (len(delay) or 1), 5)
                                                              for h in (1.0, 5.0, 10.0)}},
                      "interval_ms": {"p1": pct(ivl, .01), "p50": pct(ivl, .5), "p99": pct(ivl, .99),
                                      "max": round(max(ivl or [0]), 3)},
                      "run_ms": {"p50": pct([r.run for r in rs], .5), "p99": pct([r.run for r in rs], .99),
                                 "max": round(max([r.run for r in rs] or [0]), 3)}}
        if in_sat:
            d2 = [delay[i] for i in in_sat]
            i2 = [ivl[i] for i in in_sat if i < len(ivl)]
            out["ref"]["in_saturated_seconds"] = {
                "wakes": len(in_sat), "sch_delay_ms": {"p50": pct(d2, .5), "p99": pct(d2, .99), "max": round(max(d2), 3)},
                "interval_ms": {"p50": pct(i2, .5), "p99": pct(i2, .99), "max": round(max(i2 or [0]), 3)}}
        if a.cycle_rule:
            rr = sorted((r.t_in, r.run) for r in ref)
            if a.cycle_rule == "silence_ms":
                found = [t for i, (t, _) in enumerate(rr) if i == 0 or t - rr[i - 1][0] > a.cycle_value / 1000]
            else:
                found = [t for t, run in rr if run >= a.cycle_value]
            starts = []
            for t in found:
                if not starts or t - starts[-1] >= a.cycle_spacing / 1000:
                    starts.append(t)
            seg = sorted((s.t_in, s.run, name(s), s.t_end) for s in segs)
            times = [x[0] for x in seg]
            work, refwork, length, spread, over, sat_over, sat_n = [], [], [], [], 0, 0, 0
            for s_, e_ in zip(starts, starts[1:]):
                i, j = bisect.bisect_left(times, s_), bisect.bisect_left(times, e_)
                wsum = sum(x[1] for x in seg[i:j])
                rsum = sum(x[1] for x in seg[i:j] if x[2] == a.ref)
                L = (e_ - s_) * 1000
                work.append(wsum); refwork.append(rsum); length.append(L)
                if j > i:
                    spread.append((max(x[3] for x in seg[i:j]) - s_) * 1000)
                if wsum > L:
                    over += 1
                if int(s_ - t0) in sat:
                    sat_n += 1
                    sat_over += wsum > L
            n = len(work) or 1
            out["cycles"] = {"n": len(work), "period_ms": round(statistics.fmean(length), 4) if length else None,
                             "work_ms": {"mean": round(statistics.fmean(work), 4) if work else None, "p50": pct(work, .5),
                                         "p99": pct(work, .99), "max": round(max(work or [0]), 3)},
                             "ref_share_of_work": round(sum(refwork) / (sum(work) or 1), 4),
                             "last_segment_end_from_start_ms": {"p50": pct(spread, .5), "p99": pct(spread, .99)},
                             "work_over_period_share": round(over / n, 5),
                             # D75's reading: the cycle's work against the mean period, the constant the entry carries
                             "work_over_mean_period_share": round(sum(1 for w_ in work if length and w_ > statistics.fmean(length)) / n, 5),
                             "in_saturated_seconds": {"cycles": sat_n, "work_over_period": sat_over}}
    if a.per_process:
        rows = []
        for pid in sorted({x.pid for x in segs}):
            mine = [x for x in segs if x.pid == pid]
            kd, st = sweep([(x.t_wake, x.t_end) for x in mine])
            rows.append({"pid": pid, "threads": len({x.tid for x in mine}),
                         "k_ge_2": share_ge(kd, span, 2), "k_ge_1": share_ge(kd, span, 1),
                         "max_stretch_ms": round(max(st, default=0) * 1000, 3)})
        out["per_process"] = {"n": len(rows),
                              "k_ge_2_max": max((r["k_ge_2"] for r in rows), default=None),
                              "k_ge_2_over_k_ge_1_max": max((r["k_ge_2"] / r["k_ge_1"] for r in rows if r["k_ge_1"]), default=None),
                              "max_stretch_ms": max((r["max_stretch_ms"] for r in rows), default=None),
                              "threads": sorted({r["threads"] for r in rows})}
    js = json.dumps(out, indent=1)
    if a.json:
        open(a.json, "w").write(js)
    print(js)


if __name__ == "__main__":
    main()
