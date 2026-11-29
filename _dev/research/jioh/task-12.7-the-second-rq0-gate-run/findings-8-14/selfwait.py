"""Of each scored wake's latency (input_latency or app_latency, the run's records), the part during which the
foreground task itself held the lane — the wake queued behind the task's own earlier work, the merged tree's
other threads and processes included (9.5 D13, D14) — against the part other tasks held it.
    python3 selfwait.py RUN_DIR FOREGROUND METRIC"""
import bisect, csv, gzip, json, pathlib, sys
run, fg, metric = pathlib.Path(sys.argv[1]), sys.argv[2], sys.argv[3]
occ, start = [], None
for line in gzip.open(run / "trace.jsonl.gz", "rb"):
    if fg.encode() not in line: continue
    e = json.loads(line)
    if e.get("task") != fg: continue
    if e["event"] == "run_start": start = e["t"]
    elif e["event"] == "run_end" and start is not None: occ.append((start, e["t"])); start = None
starts = [a for a, _ in occ]; cum = [0]
for a, b in occ: cum.append(cum[-1] + b - a)
def own(lo, hi):   # the foreground's occupancy inside [lo, hi)
    i = max(0, bisect.bisect_right(starts, lo) - 1); s = 0
    while i < len(occ) and occ[i][0] < hi:
        a, b = occ[i]; s += max(0, min(b, hi) - max(a, lo)); i += 1
    return s
rows = [r for r in csv.DictReader(gzip.open(run / "records.csv.gz", "rt")) if r["entity"] == fg and r["metric"] == metric]
lat = sorted(((float(r["value"]), own(int(float(r["t"])), int(float(r["t"]) + float(r["value"])))) for r in rows))
tot = sum(v for v, _ in lat) or 1; selfsum = sum(s for _, s in lat)
top = lat[int(0.9 * len(lat)):]   # the slowest tenth, where the P99 lives
ts = sum(v for v, _ in top) or 1
print(f"{run.parent.name}/{run.name} {fg} {metric}: {len(lat)} wakes, p99 {lat[min(len(lat)-1, int(.99*len(lat)))][0]/1e3:.0f} ms; "
      f"share of all latency spent behind its own work {selfsum/tot:.0%}; in the slowest tenth {sum(s for _, s in top)/ts:.0%}")
