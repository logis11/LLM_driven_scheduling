"""Pair review findings 8 and 14, on a gate run's trace: where the lane goes, per kind of task and per 10 s
window, and how the foreground task's runs end. Kinds: the foreground task (argv[2]), the build's long-running
jobs (tasks whose CPU between voluntary blocks reaches 100 ms at least once), every other task.
    python3 lane.py TRACE_GZ FOREGROUND_TASK [SLICE_US]"""
import collections, gzip, json, sys
trace, fg = sys.argv[1], sys.argv[2]
slice_us = int(sys.argv[3]) if len(sys.argv) > 3 else 100_000
fg_batch = 0
occ = collections.defaultdict(int); since_block = collections.defaultdict(int); longest_run = collections.defaultdict(int)
win = collections.defaultdict(lambda: collections.Counter())
running = {}; ends = collections.Counter(); fg_runs = []; arrive = {}; end = {}; cfg = []
for line in gzip.open(trace, "rb"):
    e = json.loads(line); ev = e.get("event")
    if ev == "config_applied": cfg.append((e["t"], e["algorithm"]))
    elif ev == "task_arrive": arrive[e["task"]] = e["t"]
    elif ev == "task_end": end[e["task"]] = e["t"]
    elif ev == "run_start": running[e["task"]] = e["t"]
    elif ev == "run_end":
        a = running.pop(e["task"], None)
        if a is None: continue
        d = e["t"] - a; t = e["task"]
        occ[t] += d; since_block[t] += d; longest_run[t] = max(longest_run[t], since_block[t])
        for w in range(a // 10_000_000, e["t"] // 10_000_000 + 1):       # clip to 10 s windows
            lo, hi = max(a, w * 10_000_000), min(e["t"], (w + 1) * 10_000_000)
            if hi > lo: win[w][t] += hi - lo
        if t == fg:
            ends[e.get("reason")] += 1; fg_runs.append(d)
            # rule 2: batch class from the instant its CPU since the last voluntary block reaches one slice
            before = since_block[t] - d
            fg_batch += max(0, since_block[t] - max(before, slice_us))
        if e.get("reason") == "block": since_block[t] = 0
    elif ev == "x_block": since_block[e["task"]] = 0
long_jobs = {t for t, v in longest_run.items() if v >= 100_000 and t != fg}
def kind(t): return "fg" if t == fg else ("long" if t in long_jobs else "other")
tot = collections.Counter()
for t, v in occ.items(): tot[kind(t)] += v
print("configs applied:", cfg)
print(f"tasks: {len(arrive)}; long-running jobs (a run of >=100 ms between blocks): {len(long_jobs)}")
print("lane seconds:", {k: round(v / 1e6, 1) for k, v in tot.items()})
print(f"{fg}: {len(fg_runs)} runs, run_end reasons {dict(ends)}, longest CPU between voluntary blocks "
      f"{longest_run[fg] / 1e3:.1f} ms, mean run {sum(fg_runs) / max(1, len(fg_runs)) / 1e3:.1f} ms")
last_build = max((v for t, v in end.items() if t != fg), default=None)
print("last non-foreground task end:", last_build / 1e6 if last_build else None, "s")
print(f"{fg}'s CPU received while batch class (slice {slice_us/1e3:g} ms): {fg_batch/1e6:.1f} s of {occ[fg]/1e6:.1f} s")
print("per 10 s window: fg / long / other lane share")
for w in sorted(win):
    c = collections.Counter()
    for t, v in win[w].items(): c[kind(t)] += v
    s = sum(c.values()) or 1
    print(f"  {w*10:>4}-{w*10+10:<4}s  fg {c['fg']/1e5:5.1f}%  long {c['long']/1e5:5.1f}%  other {c['other']/1e5:5.1f}%  busy {s/1e5:5.1f}%")
