#!/usr/bin/env python3
"""The pair review's frame (12.5 spec, decisions 8–11): everything the calibrated table's pair review reads that is
not a judgement, from the files decision 10 allows — the table, the tuning record, the dataset's designs (the
compiled core files the second RQ0 gate spec's pinned manifest holds, the scoring spec's terms and weights) — and
none it excludes: no configuration search point or report, no RQ0 gate report. Run from the repository root:

    python3 _dev/research/jioh/task-12.5-the-tuning-run/pair-review/frame.py [--table PATH] [--record PATH]
            [--out DIR]

For each of the three lists — the 16 same-mode pairs, the three C2 row-pairs as their files exercise them, the 16
C7 pairs (the C1 base against its counterpart) — the two rows' default configurations as the daemon composes them,
the values that differ between them, and every scored term of every core file that reads each row: the term, its
weight, whether the file judges, and for an input-latency term the keystrokes its entity receives in the term's
window. Decision 11's count: per judging file, whether the two rows of its label pair compose one configuration,
read by the second RQ0 gate spec's own reader (`evaluator.label_pair_rows`) over the table at `--table`, and how
many of the 19 judging files can still meet g against the criterion's k. With `--record` (the tuning record,
`record.json` or `record.json.gz`), each row's picked point, whether it moved, its entries' bases and the identical
pairs' cases.

Writes `frame.json` and `frame.md` to `--out` (default: this folder's `out/`, not committed). The judgement columns
are left for the review itself: which of the differing knobs reaches each term by the executor's rules, and whether
the difference runs the way the weights say (decision 9). No run, no score."""
import argparse
import copy
import gzip
import json
import pathlib
import sys

import yaml

HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE.parents[4]
sys.path.insert(0, str(REPO / "harness" / "tools"))
from harness import drivertable, evaluator  # noqa: E402

GATE = REPO / "harness" / "experiments" / "rq0-second-gate.yaml"
SCORING = REPO / "harness" / "scoring" / "scoring-spec.yaml"
C2_PAIRS = (("p1", "c2-p1a", "c2-p1b"), ("p2", "c2-p2a", "c2-p2b"), ("p3", "c2-p3a", "c2-p3b"))


def composed(table, row):
    return json.loads(drivertable.compose_row(table.rows[row]))


def differs(a, b):
    """The values that differ between two composed configurations: the algorithm (every parameter with it), the
    cap, each parameter of a shared algorithm."""
    out = []
    if a["algorithm"] != b["algorithm"]:
        out.append(f"algorithm {a['algorithm']} / {b['algorithm']} (every parameter with it)")
    else:
        for k in sorted(set(a["params"]) | set(b["params"])):
            if a["params"].get(k) != b["params"].get(k):
                out.append(f"{k} {a['params'].get(k)} / {b['params'].get(k)}")
    if a["batch_bandwidth_cap"] != b["batch_bandwidth_cap"]:
        out.append(f"cap {a['batch_bandwidth_cap']} / {b['batch_bandwidth_cap']}")
    return out


def show(config):
    params = ", ".join(f"{k} {v}" for k, v in sorted(config["params"].items()))
    return f"{config['algorithm']} ({params}), cap {config['batch_bandwidth_cap']}"


def keystrokes(doc, entity, window):
    lo, hi = (window["start_us"], window["end_us"]) if window else (0, float("inf"))
    return sum(1 for e in doc["events"] if e.get("op") == "wake" and e.get("channel") == f"input:{entity}"
               and lo <= e["t"] < hi)


def core_terms(gate, root):
    """{core file: [{row, term, weight, window, keystrokes}]} — each scored term with the row or rows it reads: a
    windowed term the segment holding its window, an unwindowed one every segment of its file."""
    spec = yaml.safe_load(SCORING.read_text())["files"]
    judging = set(gate["files"]["judging"])
    out = {}
    for wid in gate["files"]["judging"] + gate["files"]["reporting"]:
        doc = json.loads(evaluator._compiled(gate, root, wid).read_text())
        segments = doc.get("ground_truth") or []
        rows, seen = [], set()
        for t in (spec.get(wid) or {}).get("terms") or []:
            w = t.get("window")
            held = [s for s in segments if not w or (s["t_start"] <= w["start_us"] and w["end_us"] <= s["t_end"])]
            for s in held:
                row = [s["mode"], bool((s.get("attributes") or {}).get("background_wanted"))]
                term = f"{t['entity']} {t['metric']} {t['aggregate']}"
                if (tuple(row), term) in seen:
                    continue
                seen.add((tuple(row), term))
                entry = {"file": wid, "judging": wid in judging, "row": row, "term": term, "weight": t["weight"],
                         "window": w}
                if t["metric"] == "input_latency":
                    entry["keystrokes"] = keystrokes(doc, t["entity"], w)
                rows.append(entry)
        out[wid] = rows
    return out


def terms_on(terms, row, files=None):
    return [e for wid, es in terms.items() if files is None or wid in files for e in es if tuple(e["row"]) == row]


def label_count(gate, root, table_path):
    """Decision 11: the second RQ0 gate spec's own reader over the table at `table_path`."""
    spec = copy.deepcopy(gate)
    spec["pins"]["driver_table"] = {"path": str(pathlib.Path(table_path).resolve().relative_to(root.resolve()))}
    rows = evaluator.label_pair_rows(spec, root)
    identical = [r["workload_id"] for r in rows if r["identical"]]
    k = gate["criterion"]["k"]
    can = len(gate["files"]["judging"]) - len(identical)
    return {"files": rows, "identical": identical, "can_meet_g": can, "k": k, "pass_impossible": can < k}


def load_record(path):
    if not path:
        return None
    path = pathlib.Path(path)
    data = gzip.decompress(path.read_bytes()) if path.suffix == ".gz" else path.read_bytes()
    record = json.loads(data)
    rows = {(r["mode"], r["background_wanted"]): {"point": r["point"], "moved": r["moved"], "scored": r["scored"],
                                                   "entries": {a: e["basis"] for a, e in (r.get("entries") or {}).items()}}
            for r in record["rows"]}
    return {"rows": rows, "identical_pairs": record["identical_pairs"], "table_sha256": record["table_sha256"]}


def frame(table_path, record_path=None, root=REPO):
    root = pathlib.Path(root)
    gate = yaml.safe_load(GATE.read_text())
    table = drivertable.read_driver_table(table_path)
    terms = core_terms(gate, root)
    record = load_record(record_path)
    modes = sorted({m for m, _ in table.rows})

    def pair(a, b, files=None):
        ca, cb = composed(table, a), composed(table, b)
        doc = {"rows": [list(a), list(b)], "configs": [show(ca), show(cb)], "differs": differs(ca, cb),
               "identical": ca == cb, "terms": [terms_on(terms, a, files), terms_on(terms, b, files)]}
        for row in (a, b):
            ip = table.rows[row].get("identical_pair")
            if ip:
                doc.setdefault("identical_pair", {})[f"{row[0]}/{str(row[1]).lower()}"] = ip
        if record:
            doc["tuned"] = [record["rows"].get(a), record["rows"].get(b)]
        return doc

    same_mode = {m: pair((m, True), (m, False)) for m in modes}
    c2 = {}
    for name, fa, fb in C2_PAIRS:
        ra, rb = evaluator.pair_rows(evaluator._compiled(gate, root, fa), evaluator._compiled(gate, root, fb))
        c2[name] = dict(pair(ra, rb, files={fa, fb}), files=[fa, fb])
    c7 = {m: dict(pair((m, True), (m, False), files={f"c1-{m}", f"c7-{m}"}), files=[f"c1-{m}", f"c7-{m}"])
          for m in modes}
    return {"table": str(table_path), "role": table.role, "distinct_configurations":
            drivertable.distinct_configurations(table), "same_mode": same_mode, "c2": c2, "c7": c7,
            "decision_11": label_count(gate, root, table_path), "record": bool(record),
            "identical_pairs": (record or {}).get("identical_pairs")}


def term_cell(entries):
    if not entries:
        return "no scored term reads it"
    out = []
    for e in entries:
        k = f", {e['keystrokes']} keystrokes" if "keystrokes" in e else ""
        j = "" if e["judging"] else ", reporting"
        out.append(f"`{e['file']}` {e['term']} {e['weight']}{k}{j}")
    return "; ".join(out)


def render(f):
    lines = [f"# The pair review's frame — `{f['table']}` ({f['role']})", "",
             f"{f['distinct_configurations']} distinct default configurations. The judgement columns are the review's "
             "(decision 9).", ""]

    def section(title, pairs, label):
        lines.extend([f"## {title}", "", "| " + label + " | row a | row b | differs | terms on row a | terms on row b |"
                      + (" tuned (a / b) |" if f["record"] else ""),
                      "|---|---|---|---|---|---|" + ("---|" if f["record"] else "")])
        for name, p in pairs.items():
            ra, rb = (f"{r[0]}/{str(r[1]).lower()}" for r in p["rows"])
            diff = "; ".join(p["differs"]) or ("**identical**" + (f" ({p['identical_pair']})"
                                                                   if p.get("identical_pair") else ""))
            cells = [name, f"`{ra}`: {p['configs'][0]}", f"`{rb}`: {p['configs'][1]}", diff,
                     term_cell(p["terms"][0]), term_cell(p["terms"][1])]
            if f["record"]:
                cells.append(" / ".join("—" if t is None else f"`{t['point']}`{' moved' if t['moved'] else ''}"
                                        for t in p["tuned"]))
            lines.append("| " + " | ".join(cells) + " |")
        lines.append("")

    section("A. Same-mode pairs", f["same_mode"], "mode")
    section("B. The C2 row-pairs", f["c2"], "pair")
    section("C. The C7 pairs", f["c7"], "mode")
    d = f["decision_11"]
    lines += ["## Decision 11: the judging files' label pairs", "",
              "| judging file | across | rows | one configuration |", "|---|---|---|---|"]
    for r in d["files"]:
        rows = " / ".join(f"{x['mode']}/{str(x['background_wanted']).lower()}" for x in r["rows"])
        lines.append(f"| `{r['workload_id']}` | `{r['across']}` | {rows} | {'yes' if r['identical'] else 'no'} |")
    lines += ["", f"{len(d['identical'])} of {len(d['files'])} judging files on one configuration; {d['can_meet_g']} "
              f"can still meet g against k = {d['k']}"
              + (" — **a pass is impossible on this table**." if d["pass_impossible"] else "."), ""]
    return "\n".join(lines)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--table", default=str(REPO / "daemon" / "driver-table" / "calibrated.yaml"))
    ap.add_argument("--record", default=None)
    ap.add_argument("--out", default=str(HERE / "out"))
    args = ap.parse_args()
    f = frame(pathlib.Path(args.table).resolve(), args.record)
    out = pathlib.Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    (out / "frame.json").write_text(json.dumps(f, indent=1, ensure_ascii=False) + "\n")
    (out / "frame.md").write_text(render(f), encoding="utf-8")
    d = f["decision_11"]
    print(f"{out / 'frame.md'}: {f['distinct_configurations']} distinct configurations; decision 11: "
          f"{len(d['identical'])} of {len(d['files'])} judging files on one configuration, {d['can_meet_g']} can meet g "
          f"(k = {d['k']}){', a pass impossible' if d['pass_impossible'] else ''}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
