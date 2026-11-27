#!/usr/bin/env python3
"""Whether a same-mode pair's direction on the calibrated table is a preference of the tuning set's scores or a tie:
for each mode named, on each of its two cells, the row's picked point beside the other row's picked point read on
this cell's five tuning files — each one's mean quantity, whether the cell's best point beats it by the floor
(the procedure's decision 12), its terms' readings — and the picked configuration's quantity at every cap of the
grid. Reads the committed points file alone (tuning files; no core file, no run). Run from the repository root:

    pair_directions.py [MODE ...]      # default: ml-train transcode render mail photo video-edit

Writes `pair-directions.json` and `pair-directions.md` beside this file."""
import collections
import json
import pathlib
import sys
from fractions import Fraction

HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE.parents[3]
sys.path.insert(0, str(REPO / "harness" / "tools"))
from harness import search, tuning  # noqa: E402

PROC = REPO / "harness/experiments/calibrated-table-tuning.yaml"
EXP = REPO / "harness/experiments/calibrated-table-tuning"
MODES = ["ml-train", "transcode", "render", "mail", "photo", "video-edit"]


def f(x, n=3):
    return "—" if x is None else f"{float(x):.{n}f}"


def main():
    modes = sys.argv[1:] or MODES
    proc = tuning.load_procedure(PROC)
    plan = tuning.plan(proc, REPO, verify_bytes=False)
    floors = tuning.floors_of(proc)
    points = tuning.read_points(tuning.output_file(EXP, "points.csv"))
    configs = {p.id: p.config for p in plan.points}
    rows = {(m, b): tuning.read_row(plan, (m, b), points) for m in modes for b in (True, False)}

    def terms_reading(cell, pid):
        """{(entity, aggregate, weight): the term's mean reading over the cell's files} — improvement over the boot
        default as a fraction of it, 0 under the floor."""
        acc = collections.defaultdict(list)
        for w in plan.cells[cell]:
            fixed = points[w][plan.boot]["values"]
            for t, fx, v in zip(plan.terms(w), fixed, points[w][pid]["values"]):
                imp = search._improve(t["direction"], fx, v)
                r = Fraction(0) if abs(imp) < floors[t["aggregate"]] or fx == 0 else imp / fx
                acc[(t["entity"], t["aggregate"], t["weight"])].append(r)
        return {k: sum(v, Fraction(0)) / len(v) for k, v in acc.items()}

    def at(cell, pid):
        row, pick = rows[cell], rows[cell]["pick"]
        if pid not in pick.quantity:
            failed = next((o["failed"] for o in row["out"] if o["point"] == pid), [])
            return {"point": pid, "out": failed[:2], "out_count": len(failed)}
        files = plan.cells[cell]
        vals = {p: {w: points[w][p]["values"] for w in files} for p in (pick.best, pid)}
        beaten = any(tuning.beats(vals[pick.best][w], vals[pid][w], plan.terms(w), floors) for w in files)
        q = pick.quantity[pid]
        return {"point": pid, "quantity": None if q.inf is not None else float(q.value), "infinite": q.inf is not None,
                "tied_with_best": not beaten,
                "terms": {" ".join(k): float(v) for k, v in terms_reading(cell, pid).items()}}

    def cap_sweep(cell, pid):
        base = {k: v for k, v in configs[pid].items() if k != "batch_bandwidth_cap"}
        sib = [p for p, c in configs.items() if {k: v for k, v in c.items() if k != "batch_bandwidth_cap"} == base]
        sib.sort(key=lambda p: (configs[p]["batch_bandwidth_cap"] is None, configs[p]["batch_bandwidth_cap"] or 0))
        return [{"cap": configs[p]["batch_bandwidth_cap"], **at(cell, p)} for p in sib]

    doc, md = {}, ["# The same-mode pairs' direction, read on the tuning set", "",
                   "Each row's picked point beside the other row's, on this row's five tuning files. `quantity`: the "
                   "mean over the files of the weighted improvement over the boot default, as a fraction of it. "
                   "`tied`: the cell's best point does not beat it by the floor on any term of any file.", ""]
    for m in modes:
        doc[m] = {}
        own = {b: rows[(m, b)]["point"] for b in (True, False)}
        md += [f"## {m}", ""]
        for b in (True, False):
            cell, other = (m, b), own[not b]
            pick = rows[cell]["pick"]
            a, o = at(cell, own[b]), at(cell, other)
            sweep = cap_sweep(cell, own[b])
            doc[m][str(b).lower()] = {"files": plan.cells[cell], "best": pick.best, "tied": len(pick.tied),
                                      "read": pick.candidates, "picked": a, "the_other_rows_point": o,
                                      "cap_sweep": sweep}
            md += [f"### `{m}/{str(b).lower()}` — {len(pick.tied)} of {pick.candidates} points tied with the best "
                   f"(`{pick.best}`)", "", "| point | quantity | tied |", "|---|---|---|"]
            for label, x in (("picked", a), ("the other row's", o)):
                if "out" in x:
                    md.append(f"| {label}: `{x['point']}` | out of the pick ({x['out_count']} failure(s): "
                              f"{'; '.join(x['out'])}) | |")
                else:
                    md.append(f"| {label}: `{x['point']}` | {'∞' if x['infinite'] else f(x['quantity'])} | "
                              f"{x['tied_with_best']} |")
            keys = [k for k in a.get("terms", {})]
            if keys:
                md += ["", "| term (entity, aggregate, weight) | picked | the other row's |", "|---|---|---|"]
                md += [f"| {k} | {f(a['terms'][k])} | {f(o.get('terms', {}).get(k))} |" for k in keys]
            md += ["", "The picked configuration at each cap: " + ", ".join(
                f"{'none' if s['cap'] is None else s['cap']}: "
                + ("out" if "out" in s else ("∞" if s["infinite"] else f(s["quantity"]))
                   + ("" if "out" in s or s["tied_with_best"] else "*")) for s in sweep)
                + " (`*`: beaten by the best by the floor).", ""]
    (HERE / "pair-directions.json").write_text(json.dumps(doc, indent=1) + "\n")
    (HERE / "pair-directions.md").write_text("\n".join(md) + "\n")
    print("\n".join(md))
    return 0


if __name__ == "__main__":
    sys.exit(main())
