"""Which of the frozen table's distinct default configurations fail a guard or hold a wait over 30 s on a scored
tuning file of a cell other than their own row's — read from the points file's `out` column alone."""
import sys, pathlib, collections, yaml
sys.path.insert(0, "harness/tools")
from harness import tuning, search
# Run from the repository root: defaults_failing.py PROCEDURE TABLE
proc = tuning.load_procedure(sys.argv[1])
table = yaml.safe_load(open(sys.argv[2]))
plan = tuning.plan(proc, pathlib.Path("."), verify_bytes=False)
pts = tuning.read_points(tuning.output_file("harness/experiments/calibrated-table-tuning", "points.csv"))
by_key = {p.key: p.id for p in plan.points}
rows = collections.defaultdict(list)
for r in table["rows"]:
    a = r["default"]
    cfg = {"algorithm": a, "batch_bandwidth_cap": r["batch_bandwidth_cap"], "params": r["entries"][a]["params"]}
    rows[by_key[search.config_key(search.canonical(cfg))]].append((r["mode"], r["background_wanted"]))
fails = {}
for pid, cells in rows.items():
    own = {w for c in cells for w in plan.cells[c]}
    bad = sorted({w.rsplit("-", 1)[0] for c, fs in plan.cells.items() if plan.scored(c) for w in fs
                  if w not in own and pts[w][pid]["out"]})
    if bad:
        fails[pid] = (cells, bad)
print(f"{len(rows)} distinct default configurations; {len(fails)} fail elsewhere, on "
      f"{sum(len(c) for c, _ in fails.values())} rows")
for pid, (cells, bad) in fails.items():
    print(pid, cells, bad)
print("cells failed on:", sorted({b for _, bad in fails.values() for b in bad}))
