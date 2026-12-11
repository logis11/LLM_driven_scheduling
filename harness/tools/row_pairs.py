#!/usr/bin/env python3
"""row_pairs: an RQ0 gate spec's own reader of a judging file's two rows, on a driver table's bytes — no run, no
score (sub-task 13.6, decision 6).

    row_pairs.py --spec experiments/rq0-third-gate.yaml [--table PATH] [--json] [--root REPO]

For a spec whose criterion names `row_pair: attribute_flipped` (the third RQ0 gate spec; 13.5 decision 3) it prints,
per judging file, its scored segment's row and the same mode's row with `background_wanted` flipped, and whether
the two compose byte-identical default configurations — the file then counting as not meeting g — with the count of
judging files whose rows differ. For a spec whose criterion names `label_pairs` (the second) it reads those pairs
instead. The table is the spec's pinned path unless `--table` names another file, read by the same reader
(`harness.evaluator.flipped_row_pairs`, `label_pair_rows`). Exit 1 when the spec names neither or the reader refuses."""
import argparse
import copy
import json
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

from harness.evaluator import GateError, flipped_row_pairs, label_pair_rows, load_spec  # noqa: E402

REPO = pathlib.Path(__file__).resolve().parents[2]


def read(spec_path, root, table=None) -> dict:
    """{table, pairs: [{workload_id, rows, identical, ...}], judging, differing}: the spec's reader on the table."""
    spec = load_spec(spec_path)
    if table is not None:
        spec = copy.deepcopy(spec)
        spec["pins"]["driver_table"] = {"path": str(pathlib.Path(table).resolve())}
    crit = spec.get("criterion") or {}
    if crit.get("row_pair") == "attribute_flipped":
        pairs = flipped_row_pairs(spec, root)
    elif crit.get("label_pairs"):
        pairs = label_pair_rows(spec, root)
    else:
        raise GateError(f"{spec_path}: the criterion names neither row_pair nor label_pairs")
    return {"spec": str(spec_path), "table": spec["pins"]["driver_table"]["path"], "pairs": pairs,
            "judging": len(pairs), "differing": sum(1 for p in pairs if not p["identical"])}


def render(doc) -> str:
    lines = [f"{doc['spec']} on {doc['table']}:"]
    for p in doc["pairs"]:
        rows = " | ".join(f"{r['mode']}, {str(r['background_wanted']).lower()}" for r in p["rows"])
        lines.append(f"  {p['workload_id']:<28} {rows:<40} {'identical' if p['identical'] else 'differ'}")
    lines.append(f"{doc['differing']} of {doc['judging']} judging files' two rows differ; "
                 f"{doc['judging'] - doc['differing']} compose one default configuration")
    return "\n".join(lines)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--spec", required=True)
    ap.add_argument("--table", default=None)
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--root", default=str(REPO))
    args = ap.parse_args()
    try:
        doc = read(args.spec, args.root, args.table)
    except (GateError, OSError, KeyError, ValueError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    print(json.dumps(doc, indent=1) if args.json else render(doc))
    return 0


if __name__ == "__main__":
    sys.exit(main())
