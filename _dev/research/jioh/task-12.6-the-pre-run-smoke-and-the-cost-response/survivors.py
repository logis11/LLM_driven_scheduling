"""How many of the grid's points survive an out-of-pick rule over every scored tuning file (12.6 spec, decision 2): the
points file's `out` column alone, no quantity. Run from the repository root: survivors.py PROCEDURE"""
import sys, pathlib, collections
sys.path.insert(0, "harness/tools")
from harness import tuning
proc = tuning.load_procedure(sys.argv[1])
plan = tuning.plan(proc, pathlib.Path("."), verify_bytes=False)
pts = tuning.read_points(tuning.output_file("harness/experiments/calibrated-table-tuning", "points.csv"))
files = [w for c, fs in plan.cells.items() if plan.scored(c) for w in fs]
print("scored files", len(files))
out = {p.id for p in plan.points if any(pts[w][p.id]["out"] for w in files)}
surv = collections.Counter(p.config["algorithm"] for p in plan.points if p.id not in out)
tot = collections.Counter(p.config["algorithm"] for p in plan.points)
print(len(plan.points) - len(out), dict(surv), dict(tot))
