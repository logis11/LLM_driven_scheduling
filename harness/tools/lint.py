#!/usr/bin/env python3
"""Lint: what the harness commits holds together.

- the example machine configuration loads, and names two programs;
- the conditions' settings the runner goes through are those the daemon takes
  (`docs/daemon/combined-rule.md` §7 and §9; `docs/data-contracts.md` §11);
- the dataset's index reads, and gives every scored work a kind of measure;
- every boot-default file under harness/boot-defaults, which the simulator's tests read, validates
  against its schema.

Exit 1 on the first refusal."""
import json
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

import jsonschema  # noqa: E402

from harness import index, runner  # noqa: E402

HARNESS = pathlib.Path(__file__).resolve().parents[1]
REPO = HARNESS.parent


def main() -> int:
    failed = 0
    try:
        machine = runner.load_machine(HARNESS / "runner.example.yaml")
        print(f"  runner.example.yaml: {machine.daemon.version}, {machine.simulator.version}")
    except (runner.RunError, OSError, ValueError) as exc:
        failed += 1
        print(f"  runner.example.yaml: {exc}")

    sys.path.insert(0, str(REPO / "daemon" / "tools"))
    from conditions import rules  # noqa: E402
    theirs = (tuple(rules.FOCUS_RULE_FRONT), tuple(rules.FRONT), tuple(rules.RAISED), tuple(rules.LOWERED))
    ours = (runner.FOCUS_FRONT, runner.FRONT, runner.RAISED, runner.LOWERED)
    if sorted(map(str, theirs)) != sorted(map(str, ours)) or any(set(a) != set(b) for a, b in zip(ours, theirs)):
        failed += 1
        print(f"  the settings: the runner's {ours} are not the daemon's {theirs}")
    else:
        print(f"  the settings: {len(runner.combined_settings())} of the combined rule, {len(runner.FOCUS_FRONT)} of the "
              f"focus rule, {len(runner.combined_settings('cut'))} if cut")

    try:
        files = index.load()
        works = [w for r in files.values() for w in r.works]
        print(f"  dataset/build.index.json: {len(files)} files, {len(works)} works, "
              f"{sum(1 for w in works if w.scored)} scored")
    except index.IndexError_ as exc:
        failed += 1
        print(f"  dataset/build.index.json: {exc}")

    defaults = HARNESS / "boot-defaults"
    schema = json.loads((defaults / "schema" / "boot-default.schema.json").read_text())
    for f in sorted(defaults.glob("*.json")):
        try:
            jsonschema.validate(json.loads(f.read_text()), schema)
            print(f"  boot-defaults/{f.name}: valid")
        except (jsonschema.ValidationError, ValueError) as exc:
            failed += 1
            print(f"  boot-defaults/{f.name}: {getattr(exc, 'message', exc)}")
    print("lint clean" if not failed else f"lint: {failed} refused")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
