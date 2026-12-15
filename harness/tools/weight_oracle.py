#!/usr/bin/env python3
"""The search-based oracle of branch exp/cfs-weights: the best weights a recognizer could have answered.

    weight_oracle.py --workload W.workload.json --boot-default harness/boot-defaults/cfs.json
                     --out W.oracle.json [--sim simulator/src/sim] [--scoring-spec …]
                     [--grid -15,-10,-5,0,5,10,15] [--passes 2] [--context-switch-us N]
                     [--allow-big] [--mem-gb 3.5]

On `main` the oracle read the ground truth's (mode, attribute) and the driver table composed its
configuration. On this branch the recognizer answers a weight per running name at each query point,
and there is no per-task "right weight" in the ground truth. So the oracle is found, not read: a search
over the recognizer's own action space for the answers that score the file best.

- **Action space.** For each query point (the daemon's telemetry snapshots, §5), a weight for every name
  running at it. That is what any recognizer can say and when. Query points at or after the workload's
  end are left out: the simulator never applies them (stage AD).
- **Objective.** The scoring spec's terms for the file, each a relative improvement over `fixed`,
  weighted as the spec weighs them:
      J = Σ_term weight · improvement(term) / max(|fixed value|, floor(aggregate))
  The improvement has the sign of the term's direction, and the floors are the scorer's. `fixed`
  normalises J because the oracle cannot normalise itself; the scorer later normalises every condition
  by the oracle this search finds.
- **Search.** Coordinate descent on a grid of nice values (converted as cgroup v2 does). Every
  coordinate starts at 100, the boot default, so the start is `fixed` and J = 0. Coordinates are
  visited in time order, then name order. A move is kept only when it improves J by more than 1e-9;
  ties keep the earlier value. Passes repeat until none moves or `--passes` is reached. The result is
  therefore deterministic for a given simulator, spec, grid and workload.

Every candidate is evaluated the way the runner evaluates a run: the daemon's own `run()` writes the
schedule (condition `oracle`), the simulator writes the trace, and the harness's records and aggregates
read it. Output: the weights per query point, J, the per-term values under `fixed` and the oracle, and
the search log. Pass that file to `daemon.py --condition oracle --oracle FILE`.

Cost: one simulator run plus one records build per candidate — Σ over query points of (names × grid
size − 1) per pass. Use small files freely. A file over 50 MB is refused unless --allow-big: its
records build holds gigabytes (memory note: one heavy job at a time on this machine).
"""

import argparse
import json
import os
import pathlib
import resource
import subprocess
import sys
import tempfile
from fractions import Fraction

HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE.parents[1]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(REPO / "daemon"))

import daemon as dm  # noqa: E402
from harness import aggregates as agg  # noqa: E402
from harness import records, scoring  # noqa: E402
from harness.scorer import FLOOR, _lookup, _term_key, index_rows, reads  # noqa: E402

BIG = 50 << 20
EPS = 1e-9


def t_end(doc):
    """The run file's latest time — the simulator's T_end (stage AD): arrivals, departs, wakes."""
    end = 0
    for e in doc.get("events", []):
        end = max(end, int(e.get("t", 0)), int(e.get("depart", 0) or 0))
    return end


class Evaluator:
    """Runs one candidate end to end and reads the file's scoring terms from it."""

    def __init__(self, workload, doc, boot, spec, sim, cs_us, mem_gb, workdir):
        self.workload, self.doc, self.boot, self.spec, self.sim = workload, doc, boot, spec, sim
        self.cs_us, self.mem = cs_us, int(mem_gb * (1 << 30))
        self.wid = dm.workload_id(doc)
        if self.wid not in spec["files"]:
            raise SystemExit(f"{self.wid}: no scoring entry in the spec — nothing to optimise")
        self.terms = spec["files"][self.wid]["terms"]
        self.read = reads(spec)
        self.dir = pathlib.Path(workdir)
        self.cache, self.runs = {}, 0

    def _limit(self):
        resource.setrlimit(resource.RLIMIT_AS, (self.mem, self.mem))

    def values(self, condition, oracle=None):
        """{term key: Fraction} for the schedule the daemon writes under `condition`."""
        key = json.dumps(oracle, sort_keys=True) if oracle is not None else condition
        if key in self.cache:
            return self.cache[key]
        schedule, _ = dm.run(self.doc, condition, self.boot, oracle=oracle, context_switch_us=self.cs_us)
        s, t = self.dir / "schedule.json", self.dir / "trace.jsonl"
        s.write_text(json.dumps(schedule))
        p = subprocess.run([self.sim, "--workload", self.workload, "--schedule", str(s), "--out-trace", str(t)],
                           stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, text=True, preexec_fn=self._limit)
        if p.returncode != 0:
            raise SystemExit(f"simulator exit {p.returncode}: {p.stderr.strip()[-400:]}")
        rows, _ = records.build(self.workload, t, schedule_path=s)
        aggs = agg.compute_aggregates(rows, scoring.windows_from_spec(self.spec, self.wid),
                                      scoring.interactive_from_spec(self.spec, self.wid))
        del rows
        run = next(iter(index_rows(aggs, self.read, {}).values()))
        out = {}
        for term in self.terms:
            tk = _term_key(term)
            out[tk] = _lookup(run, tk, f"{self.wid} {condition}")[0]
        t.unlink(missing_ok=True)
        self.cache[key] = out
        self.runs += 1
        return out

    def objective(self, fixed, cand):
        j = Fraction(0)
        for term in self.terms:
            tk = _term_key(term)
            imp = fixed[tk] - cand[tk] if term["direction"] == "lower" else cand[tk] - fixed[tk]
            j += Fraction(str(term["weight"])) * imp / max(abs(fixed[tk]), FLOOR[tk[2]])
        return j


def search(ev, points, grid, passes, log):
    """Coordinate descent from all-default. `points` is [(t_us, [names])]; returns (weights, J)."""
    fixed = ev.values("fixed")
    w = {t: {n: dm.WEIGHT_DEFAULT for n in names} for t, names in points}
    best = ev.objective(fixed, ev.values("oracle", w))
    log.append({"pass": 0, "J": float(best), "runs": ev.runs})
    for k in range(1, passes + 1):
        moved = 0
        for t, names in points:
            for n in names:
                start = keep = w[t][n]
                for v in grid:
                    if v == start:
                        continue
                    w[t][n] = v
                    j = ev.objective(fixed, ev.values("oracle", w))
                    if j > best + EPS:
                        best, keep = j, v
                w[t][n] = keep
                moved += int(keep != start)
        log.append({"pass": k, "J": float(best), "moved": moved, "runs": ev.runs,
                    "weights": {str(t): dict(ws) for t, ws in w.items()}})
        if moved == 0:
            break
    return w, best, fixed


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--workload", required=True)
    ap.add_argument("--boot-default", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--sim", default=str(REPO / "simulator" / "src" / "sim"))
    ap.add_argument("--scoring-spec", default=str(REPO / "harness" / "scoring" / "scoring-spec.yaml"))
    ap.add_argument("--grid", default="-15,-10,-5,0,5,10,15", help="nice values")
    ap.add_argument("--passes", type=int, default=2)
    ap.add_argument("--context-switch-us", type=int, default=None)
    ap.add_argument("--allow-big", action="store_true")
    ap.add_argument("--mem-gb", type=float, default=3.5, help="address-space cap of each simulator run")
    a = ap.parse_args(argv)

    if os.path.getsize(a.workload) > BIG and not a.allow_big:
        raise SystemExit(f"{a.workload}: over 50 MB — pass --allow-big, and run nothing else beside it")
    with open(a.workload, encoding="utf-8") as f:
        doc = json.load(f)
    with open(a.boot_default, encoding="utf-8") as f:
        boot = json.load(f)
    if boot.get("algorithm") != "CFS":
        raise SystemExit("the oracle reweights CFS: the boot default must be CFS")
    grid = sorted({dm.nice_to_cpu_weight(int(x)) for x in a.grid.split(",")}, reverse=True)
    end = t_end(doc)
    # every query point the daemon meets; one at or after the end carries no coordinate (never applied)
    points = [(s["t_us"], [p["name"] for p in s["processes"]] if s["t_us"] < end or s["t_us"] == 0 else [])
              for s in dm.snapshots(dm.projection(doc))]
    spec = scoring.load_spec(a.scoring_spec)

    with tempfile.TemporaryDirectory() as d:
        ev = Evaluator(os.path.abspath(a.workload), doc, boot, spec, a.sim, a.context_switch_us, a.mem_gb, d)
        log = []
        weights, best, fixed = search(ev, points, grid, a.passes, log)
        oracle_vals = ev.values("oracle", weights)

    entries = [{"t_us": t, "weights": dict(sorted(ws.items()))} for t, ws in weights.items()]
    out = {"workload_id": ev.wid, "objective": "sum of weight x improvement / max(|fixed|, floor) over the scoring terms",
           "J": float(best), "runs": ev.runs, "grid_nice": a.grid, "passes": a.passes,
           "context_switch_us": a.context_switch_us, "sim": a.sim,
           "terms": [{"term": list(map(str, _term_key(t))), "fixed": float(fixed[_term_key(t)]),
                      "oracle": float(oracle_vals[_term_key(t)])} for t in ev.terms],
           "entries": entries, "search": log}
    with open(a.out, "w", encoding="utf-8") as f:
        json.dump(out, f, indent=1)
        f.write("\n")
    print(f"{ev.wid}: J {float(best):.4f} after {ev.runs} runs", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
