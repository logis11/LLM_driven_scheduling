"""Pair review findings 8 and 14: a cell's tuning files' foreground term across LOTTERY's slice x share grid
(no cap) and MLFQ's top slice (the boot default's other values), from the tuning run's committed points file.
    python3 grid.py CELL_PREFIX ENTITY  e.g. tune-c7-compile editor"""
import collections, csv, gzip, re, statistics, sys
prefix, entity = sys.argv[1], sys.argv[2]
P = "harness/experiments/calibrated-table-tuning/points.csv.gz"
val = collections.defaultdict(dict); out = collections.defaultdict(set)
for r in csv.DictReader(gzip.open(P, "rt")):
    if r["workload_id"].startswith(prefix + "-") and r["entity"] == entity:
        val[r["point"]][r["workload_id"]] = float(r["value"])
        if r["out"]: out[r["point"]].add(r["workload_id"])
files = sorted(val["mlfq-s10000-b100000-q3-x2-cnone"])
def mean(p): return statistics.mean(val[p][f] for f in files) / 1000
boot = mean("mlfq-s10000-b100000-q3-x2-cnone")
print(f"{prefix} {entity}: files {files}")
print(f"boot default mlfq-s10000-b100000-q3-x2-cnone: mean p99 {boot:.1f} ms; per file",
      [round(val['mlfq-s10000-b100000-q3-x2-cnone'][f]/1000, 1) for f in files])
lot = sorted({(int(m.group(1)), float(m.group(2))) for p in val if (m := re.match(r"lottery-s(\d+)-w([\d.]+)-cnone$", p))})
ss = sorted({s for s, _ in lot}); ws = sorted({w for _, w in lot})
print("LOTTERY, no cap — mean editor p99 ms (rows: slice ms; cols: batch share); * = out of the pick on some file")
print("slice\\w " + "".join(f"{w:>9}" for w in ws))
for s in ss:
    cells = []
    for w in ws:
        p = f"lottery-s{s}-w{w:g}-cnone"
        cells.append(f"{mean(p):8.1f}{'*' if out[p] else ' '}" if p in val else " " * 9)
    print(f"{s/1000:>7g} " + "".join(cells))
ml = sorted({int(m.group(1)) for p in val if (m := re.match(r"mlfq-s(\d+)-b100000-q3-x2-cnone$", p))})
print("MLFQ q3 x2 boost 100 ms, no cap — top slice ms: mean p99 ms")
print("  " + ", ".join(f"{s/1000:g}: {mean(f'mlfq-s{s}-b100000-q3-x2-cnone'):.1f}" for s in ml))
for p in sorted(x for x in val if x.startswith("fifo") and x.endswith("cnone")):
    print(f"{p}: {mean(p):.1f}{' *' if out[p] else ''}")
