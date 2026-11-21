#!/usr/bin/env python3
"""pin_diff: the diff check (12.3 decision 4) — a spec at its final pin against its first pin, the commit that
added it; every difference classified as one of the final pin's four items or outside them.

    pin_diff.py --spec experiments/rq0-second-gate.yaml [--first-pin REV] [--root REPO]

`--first-pin` names the first pin's commit; by default the commit that added the spec. Prints the first pin's
commit and both versions' SHA-256, one line per difference with its item or `OUTSIDE THE LIST`, and, once the
driver table is pinned by its SHA-256, the C2 pairs whose rows compose one configuration against the C2 pair
exemptions entered (decision 18). A deviation (decision 6) is reported as outside the list. Exit 0 when every
difference is in the list and the C2 pair exemptions agree with the table, 1 otherwise."""
import argparse
import hashlib
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

import yaml  # noqa: E402

from harness import pindiff  # noqa: E402
from harness.evaluator import GateError, at_first_pin  # noqa: E402

REPO = pathlib.Path(__file__).resolve().parents[2]


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--spec", required=True)
    ap.add_argument("--first-pin", default=None, dest="first_pin")
    ap.add_argument("--root", default=str(REPO))
    args = ap.parse_args()
    spec_path = pathlib.Path(args.spec).resolve()
    rev = args.first_pin or pindiff.first_pin_commit(spec_path, args.root)
    first_text = pindiff.text_at(rev, spec_path, args.root)
    final_text = spec_path.read_text(encoding="utf-8")
    first, final = yaml.safe_load(first_text), yaml.safe_load(final_text)
    sha = lambda t: hashlib.sha256(t.encode("utf-8")).hexdigest()      # noqa: E731
    print(f"{spec_path.name}: first pin {rev[:12]}, SHA-256 {sha(first_text)}; now {sha(final_text)}")
    changes = pindiff.compare(first, final, first_text, final_text)
    outside = 0
    for where, item, what in changes:
        if item is None:
            outside += 1
        print(f"  {where}: {what} — " + (f"item {item}, {pindiff.ITEMS[item]}" if item else "OUTSIDE THE LIST"))
    if not changes:
        print("  no difference")
    findings = []
    if at_first_pin(final):
        print("  the driver table is pinned by its path alone: the spec is still at its first pin")
    else:
        try:
            identical = pindiff.c2_pair_exemptions(final, args.root)
            findings = pindiff.c2_pair_findings(first, final, args.root)
        except (GateError, OSError, KeyError, ValueError) as exc:
            findings = [f"the C2 pairs could not be read: {exc}"]
            identical = {}
        print("  C2 pairs composing one configuration on the pinned table: "
              + (", ".join(f"{a}/{b}" for (a, b), same in sorted(identical.items()) if same) or "none"))
        for f in findings:
            print(f"  decision 18: {f}")
    ok = not outside and not findings
    print("in the list" if ok else f"{outside} difference(s) outside the list" + (
        f", {len(findings)} C2 pair finding(s)" if findings else ""))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
