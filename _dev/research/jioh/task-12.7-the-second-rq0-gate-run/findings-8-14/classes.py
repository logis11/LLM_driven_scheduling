"""Pair review findings 8 and 14: each task's CPU split by rule 2's class (batch from the instant its CPU since its
last voluntary block reaches one slice), and, at every pick of a new tenure, which classes were runnable — the only
instants LOTTERY's share acts. Also the foreground's p99 of its scored latency from the run's records.
    python3 classes.py RUN_DIR FOREGROUND SLICE_US METRIC"""
import collections, csv, gzip, json, sys, pathlib
run, fg, slice_us, metric = pathlib.Path(sys.argv[1]), sys.argv[2], int(sys.argv[3]), sys.argv[4]
since = collections.defaultdict(int); cpu = collections.Counter(); bcpu = collections.Counter()
running = {}; ready = set(); picks = collections.Counter()
def batch(t): return since[t] >= slice_us
for line in gzip.open(run / "trace.jsonl.gz", "rb"):
    e = json.loads(line); ev = e.get("event"); t = e.get("task")
    if ev == "ready": ready.add(t)
    elif ev == "run_start":
        ready.discard(t); running[t] = e["t"]
        others = [x for x in ready if x != t]
        if others:   # a contested pick: the classes of the picked task and of those left waiting
            picks[("fg" if t == fg else "bg") + ("-batch" if batch(t) else "-nonbatch") + " over " +
                  ",".join(sorted({("fg" if x == fg else "bg") + ("-batch" if batch(x) else "-nonbatch") for x in others}))] += 1
    elif ev == "run_end":
        a = running.pop(t, None)
        if a is None: continue
        d = e["t"] - a; before = since[t]; since[t] += d
        cpu[t] += d; bcpu[t] += max(0, since[t] - max(before, slice_us))
        if e.get("reason") == "block": since[t] = 0
        if e.get("reason") in ("preempt", "slice"): ready.add(t)
    elif ev == "x_block": since[t] = 0; ready.discard(t)
    elif ev == "task_end": ready.discard(t)
for t in sorted(cpu, key=lambda x: -cpu[x])[:4]:
    print(f"  {t}: CPU {cpu[t]/1e6:.1f} s, of it batch class {bcpu[t]/1e6:.1f} s ({bcpu[t]/max(1,cpu[t]):.0%})")
print("  contested picks:", dict(picks.most_common(6)))
v = sorted(float(r["value"]) for r in csv.DictReader(gzip.open(run / "records.csv.gz", "rt"))
           if r["entity"] == fg and r["metric"] == metric)
if v: print(f"  {fg} {metric}: n {len(v)}, p50 {v[len(v)//2]/1e3:.0f} ms, p99 {v[min(len(v)-1, int(.99*len(v)))]/1e3:.0f} ms")
