#!/usr/bin/env python3
"""Dataset linter CLI — the checks before a build: the repo lints, the values the composed files bind, the composition
rule and the measurement release map's.

The canonical lints run inside the build, on every file as it is compiled (compile.py); a `lint` pass repeats none of
it (9.22 spec, decision 2).

Usage: lint.py [--freeze] [--repo ROOT]
  --freeze   reject meas-pending source tags, the library's and the bound values (schema-freeze gate)
"""

import argparse
import pathlib
import sys

import yaml

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

from wlc import Library  # noqa: E402
from wlc.compose import Composer  # noqa: E402
from wlc.linter import bound_values, lint_bound_sources, lint_releases, lint_repo, reference_ids  # noqa: E402


def run(root, freeze=False):
    dataset = root / "dataset"
    errors = lint_repo(dataset / "archetypes.yaml", dataset / "sources.yaml",
                       root / "docs" / "references.md", freeze=freeze)
    registry = yaml.safe_load((dataset / "sources.yaml").read_text())["sources"]
    lists, rule = (yaml.safe_load((dataset / name).read_text()) for name in ("lists.yaml", "shapes.yaml"))
    errors.extend(lint_bound_sources(bound_values(lists, rule), "lists", registry, freeze=freeze))   # 9.18: every bound value tagged or labelled
    known = reference_ids(root / "docs" / "references.md")
    errors.extend(f"shapes.yaml: apart: {ref!r} has no docs/references.md entry"
                  for r in rule["apart"] for ref in r["references"] if ref not in known)
    errors.extend(f"shapes.yaml: operations: {app}: {ref!r} is not in dataset/sources.yaml"
                  for app, op in rule["operations"].items() for ref in op.get("rate_source") or [None] if ref not in registry)
    try:
        Composer(Library(dataset / "archetypes.yaml"), rule).situations()
    except ValueError as err:
        errors.append(f"shapes.yaml: {err}")
    # 9.15 (W-0732): every meas-ci campaign the library, the lists and the rule cite has its release mapped
    errors.extend(lint_releases(dataset / "meas-releases.yaml",
                                [dataset / name for name in ("archetypes.yaml", "lists.yaml", "shapes.yaml")]))
    return errors


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--freeze", action="store_true")
    parser.add_argument("--repo", default=None)
    args = parser.parse_args()
    root = (pathlib.Path(args.repo).resolve() if args.repo
            else pathlib.Path(__file__).resolve().parents[2])
    errors = run(root, freeze=args.freeze)
    if errors:
        print(f"{len(errors)} lint error(s):", file=sys.stderr)
        for message in errors:
            print(f"  - {message}", file=sys.stderr)
        return 1
    print("lint clean")
    return 0


if __name__ == "__main__":
    sys.exit(main())
