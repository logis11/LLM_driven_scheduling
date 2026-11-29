"""SteamCMD's download (9.7, meas-ci:background:2026-09-19), read as batch_tree.py reads the other batch jobs, but
streaming: the carried phase's timehist holds tens of millions of rows, too many for the campaign loader's namedtuples.

The program is the process(es) that executed SteamCMD's binary (not /usr/games/steamcmd or steamcmd.sh, the shell
wrappers), as dataset/tools/meas/background/analyze.py's is_program selects it; its rows on the measured CPU are kept
as arrays. Readings: the number of the program's threads runnable at once (time-weighted), the share of its CPU
delivered while another of its threads waited, the per-thread runs between voluntary blocks (S or D sched-out) and
the program-level runs (CPU between instants when none of its threads is runnable), each with its CPU share past the
10 ms boot slice.

Usage: python3 -I steam_tree.py <repeat-dir> [--phase steam-fresh-shaped] [--json out.json]
"""

import argparse
import gzip
import json
import os
import re

import numpy as np

ROW = re.compile(rb"^\s*(\d+\.\d+)\s+\[(\d+)\]\s+(.*?)\[(\d+)(?:/(\d+))?\]\s+(\d+\.\d+)\s+(\d+\.\d+)\s+(\d+\.\d+)(?:\s+(\S+))?\s*$")
EXEC = re.compile(r"^\s*(\d+\.\d+):\s+sched:sched_process_exec:\s+filename=(.*?)\s+pid=(\d+)\s+old_pid=(\d+)")
SLICE_MS = 10.0


def program_pids(forks_path):
    out = set()
    with gzip.open(forks_path, "rt", errors="replace") as h:
        for line in h:
            m = EXEC.match(line)
            if m:
                f = m.group(2)
                if f.rsplit("/", 1)[-1] == "steamcmd" and not f.startswith("/usr/games/"):
                    out.add(int(m.group(3)))
    return out


def load(th_path, pids, cpu):
    t_end, run, delay, tid, vol, pre = [], [], [], [], [], []
    with gzip.open(th_path, "rb") as h:
        for line in h:
            m = ROW.match(line)
            if not m or int(m.group(2)) != cpu:
                continue
            a, b = int(m.group(4)), m.group(5)
            pid = int(b) if b else a
            if pid not in pids:
                continue
            st = (m.group(9) or b"")[:1]
            t_end.append(float(m.group(1)))
            delay.append(float(m.group(7)))
            run.append(float(m.group(8)))
            tid.append(a)
            vol.append(st in (b"S", b"D"))
            pre.append(st == b"R")
    t_end = np.array(t_end)
    run = np.array(run)
    delay = np.array(delay)
    t_in = t_end - run / 1000.0
    t_wake = t_in - delay / 1000.0
    return t_in, t_wake, t_end, run, np.array(tid), np.array(vol), np.array(pre)


def runnable_spans(t_in, t_wake, t_end, tid, pre):
    """Per row [t_wake, t_end], plus after a preemption [t_end, the thread's next t_in]."""
    starts, ends, tids = [t_wake], [t_end], [tid]
    order = np.lexsort((t_in, tid))
    nxt = np.full(len(t_in), np.nan)
    same = tid[order][1:] == tid[order][:-1]
    nxt_sorted = np.where(same, t_in[order][1:], np.nan)
    nxt[order[:-1]] = nxt_sorted
    m = pre & ~np.isnan(nxt)
    starts.append(t_end[m]); ends.append(nxt[m]); tids.append(tid[m])
    return np.concatenate(starts), np.concatenate(ends), np.concatenate(tids)


def concurrency(starts, ends, tids, t0, t1):
    """Distinct threads runnable at once: spans of one thread are unioned first, then all threads swept."""
    s_all, e_all = [], []
    for t in np.unique(tids):
        m = tids == t
        s, e = starts[m], ends[m]
        o = np.argsort(s)
        s, e = s[o], np.maximum.accumulate(e[o])
        brk = np.ones(len(s), bool)
        brk[1:] = s[1:] > e[:-1]
        idx = np.flatnonzero(brk)
        s_all.append(s[idx])
        e_all.append(np.append(e[idx[1:] - 1], e[-1]))
    s = np.clip(np.concatenate(s_all), t0, t1)
    e = np.clip(np.concatenate(e_all), t0, t1)
    times = np.concatenate([s, e])
    deltas = np.concatenate([np.ones(len(s)), -np.ones(len(e))])
    o = np.lexsort((deltas, times))
    times, deltas = times[o], deltas[o]
    k = np.cumsum(deltas)
    dur = np.diff(np.append(times, t1))
    hist = {}
    for kk in np.unique(k):
        hist[int(kk)] = float(dur[k == kk].sum())
    hist[0] = hist.get(0, 0.0) + float(times[0] - t0)
    return hist, times, k


def stats(runs):
    runs = np.asarray(runs)
    tot = runs.sum()
    return {"n": int(len(runs)), "cpu_s": round(float(tot) / 1000, 3), "mean_ms": round(float(tot / len(runs)), 4),
            "p50_ms": round(float(np.median(runs)), 4), "max_ms": round(float(runs.max()), 3),
            "share_cpu_past_slice": round(float(np.clip(runs - SLICE_MS, 0, None).sum() / tot), 4),
            "share_cpu_in_runs_ge_slice": round(float(runs[runs >= SLICE_MS].sum() / tot), 4)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("dir")
    ap.add_argument("--phase", default="steam-fresh-shaped")
    ap.add_argument("--json")
    a = ap.parse_args()
    D = a.dir
    rep = json.load(open(os.path.join(D, "report.json")))
    cpu = int(rep.get("pin.load_cpu", 3))
    pids = program_pids(os.path.join(D, f"perf.{a.phase}.forks.txt.gz"))
    t_in, t_wake, t_end, run, tid, vol, pre = load(os.path.join(D, f"perf.{a.phase}.timehist.txt.gz"), pids, cpu)
    o = np.argsort(t_in)
    t_in, t_wake, t_end, run, tid, vol, pre = (x[o] for x in (t_in, t_wake, t_end, run, tid, vol, pre))
    t0, t1 = float(t_in[0]), float(t_end.max())
    starts, ends, tids = runnable_spans(t_in, t_wake, t_end, tid, pre)
    hist, times, k = concurrency(starts, ends, tids, t0, t1)
    span = t1 - t0
    busy = sum(v for kk, v in hist.items() if kk >= 1)
    # CPU while another thread waits: run segments overlapped with k >= 2 (one CPU: running implies one of the k)
    seg_k = np.searchsorted(times, t_in, side="right") - 1
    # approximate per segment by the runnable count at its start and at its end (segments are short)
    k_start = np.where(seg_k >= 0, k[np.clip(seg_k, 0, None)], 0)
    cpu_while = float(run[k_start >= 2].sum() / run.sum())
    # per-thread runs between voluntary blocks
    per = []
    acc = {}
    for i in range(len(run)):
        t = tid[i]
        acc[t] = acc.get(t, 0.0) + run[i]
        if vol[i]:
            per.append(acc.pop(t))
    per.extend(v for v in acc.values() if v > 0)
    # program-level runs: CPU between gaps where k == 0
    gap_start = times[(k == 0)]
    stretch = np.searchsorted(gap_start, t_in, side="right")
    tree_runs = np.bincount(stretch, weights=run)
    tree_runs = tree_runs[tree_runs > 0]
    cpu_by_tid = {}
    for t in np.unique(tid):
        cpu_by_tid[int(t)] = float(run[tid == t].sum())
    tot = float(run.sum())
    top = sorted(cpu_by_tid.items(), key=lambda kv: -kv[1])[:6]
    out = {"dir": os.path.basename(D), "phase": a.phase, "meas_cpu": cpu, "program_pids": sorted(pids),
           "rows": int(len(run)), "threads_with_cpu": len(cpu_by_tid), "cpu_s": round(tot / 1000, 3),
           "span_s": round(span, 3), "cpu_over_span": round(tot / 1000 / span, 4),
           "top_thread_shares": [round(c / tot, 4) for _t, c in top],
           "concurrency": {"share_of_span": {str(kk): round(v / span, 4) for kk, v in sorted(hist.items())},
                           "share_of_busy_with_2plus": round(sum(v for kk, v in hist.items() if kk >= 2) / busy, 4),
                           "share_of_busy_with_3plus": round(sum(v for kk, v in hist.items() if kk >= 3) / busy, 4),
                           "mean_runnable_when_busy": round(sum(kk * v for kk, v in hist.items()) / busy, 3),
                           "max_runnable": max(hist)},
           "cpu_share_while_another_thread_waits_at_segment_start": round(cpu_while, 4),
           "per_thread_runs": stats(per), "program_level_runs": stats(tree_runs)}
    if a.json:
        json.dump(out, open(a.json, "w"), indent=1)
    print(json.dumps(out))


if __name__ == "__main__":
    main()
