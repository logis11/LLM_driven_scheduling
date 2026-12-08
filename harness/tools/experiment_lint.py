#!/usr/bin/env python3
"""experiment_lint: a per-experiment spec against its schema, the compiled files,
the pinned scoring spec's terms, the guard registry, the registries of criterion
and reporting-line types, and the pins' bytes (sub-task 8.7).

    experiment_lint.py [--spec EXPERIMENT.yaml] [--build dataset/build/coreset-single] [--root REPO]

Without --spec, every spec under harness/experiments/ is linted. Exit 1 on any error.

An executed spec — one whose run record is committed beside it, `<experiment>/runs.sha256.csv` — is linted the
same way but for its pins: they name the tree its run read, so a pin the working tree no longer matches is printed
as a note, not an error (the harness changelog, 2026-11-20).

A spec at its first pin — its driver table pinned by its path alone, before the table exists (12.3 decision 2) — is
linted as every spec but for that pin, and the lint says it is at its first pin; the runner refuses to run it.

A search spec (a top-level `search` key; `harness/tools/harness/search.py`) is linted by the search's own lint —
its schema, the files against the compiled build and the scoring terms, the grid, the pins — and, once its report
is committed beside it (`<search>/report.json`), its pins are read as an executed spec's are.

A tuning procedure (a top-level `tuning` key; `harness/tools/harness/tuning.py`) is linted by the tuning's own lint —
its schema, the pins, the second RQ0 gate spec at its pinned commit, the grid, the tuning set's files against their
manifest — and, once its record is committed beside it (`<tuning>/record.json`, or `record.json.gz`, the committed
copy `tune.py --out-dir` writes), its pins are read as an executed spec's are."""
import argparse
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

from harness import reruns, search, tuning  # noqa: E402
from harness.evaluator import EXPERIMENTS, SPEC_SCHEMA, at_first_pin, lint_spec, load_spec  # noqa: E402

REPO = pathlib.Path(__file__).resolve().parents[2]


def run_record(spec_path, spec):
    """The committed record of the spec's run, `<the spec's directory>/<experiment>/runs.sha256.csv` — for a search
    spec `<search>/report.json`, for a tuning procedure `<tuning>/record.json` or its gzipped copy — or None."""
    spec = spec or {}
    if search.is_search_spec(spec):
        path = pathlib.Path(spec_path).parent / str(spec.get("search")) / "report.json"
    elif tuning.is_tuning_procedure(spec):
        path = pathlib.Path(spec_path).parent / str(spec.get("tuning")) / "record.json"
        if not path.is_file():   # the committed copy, gzipped (tools/tune.py)
            path = path.with_name("record.json.gz")
    else:
        path = pathlib.Path(spec_path).parent / str(spec.get("experiment")) / "runs.sha256.csv"
    return path if path.is_file() else None


def lint_search(spec_path, spec, build, root):
    errors = search.lint_spec(spec, root, build)
    record = run_record(spec_path, spec)
    print(f"{pathlib.Path(spec_path).name}: search {spec.get('search')}, {len(spec.get('files') or [])} files, "
          f"{(spec.get('grid') or {}).get('points')} points"
          + (f"; executed, its report in {record.parent.name}/{record.name}" if record else ""))
    return errors, record


def lint_tuning(spec_path, proc, root):
    errors = tuning.lint_with_set(proc, root)
    record = run_record(spec_path, proc)
    print(f"{pathlib.Path(spec_path).name}: tuning procedure {proc.get('tuning')}, "
          f"{(proc.get('grid') or {}).get('points')} points"
          + (f"; executed, its record in {record.parent.name}/{record.name}" if record else ""))
    return errors, record


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--spec", default=None)
    ap.add_argument("--schema", default=str(SPEC_SCHEMA))
    ap.add_argument("--build", default=str(REPO / "dataset" / "build" / "coreset-single"))
    ap.add_argument("--root", default=str(REPO))
    args = ap.parse_args()
    specs = [pathlib.Path(args.spec)] if args.spec else sorted(EXPERIMENTS.glob("*.yaml"))
    if not specs:
        print("no experiment specs under harness/experiments/")
        return 0
    total = 0
    for spec_path in specs:
        try:
            doc = load_spec(spec_path)
        except Exception:                              # the experiment lint reports an unreadable file
            doc = None
        if reruns.is_reruns_spec(doc):
            errors = reruns.lint(doc, args.root)
            print(f"{spec_path.name}: reruns {doc.get('reruns')}, {len(doc.get('cells') or {})} cells")
            for e in errors:
                print(f"  {e}")
            total += len(errors)
            continue
        if search.is_search_spec(doc) or tuning.is_tuning_procedure(doc):
            errors, record = (lint_search(spec_path, doc, args.build, args.root) if search.is_search_spec(doc)
                              else lint_tuning(spec_path, doc, args.root))
            notes = [e for e in errors if record and e.startswith("pins/")]
            errors = [e for e in errors if e not in notes]
            for e in errors:
                print(f"  {e}")
            for n in notes:
                print(f"  note: {n} — the pin names the tree the {'search' if 'search' in doc else 'tuning'} read")
            total += len(errors)
            continue
        errors = lint_spec(spec_path, args.schema, args.build, args.root)
        record = None
        try:
            spec = load_spec(spec_path)
            record = run_record(spec_path, spec)
            files = spec.get("files") or {}
            print(f"{spec_path.name}: experiment {spec.get('experiment')}, {len(spec.get('conditions') or [])} "
                  f"conditions, {len(files.get('judging') or [])} judging + {len(files.get('reporting') or [])} "
                  f"reporting files, criterion {(spec.get('criterion') or {}).get('type')}"
                  + (f"; executed, its run recorded in {record.parent.name}/{record.name}" if record else "")
                  + (f"; at its first pin — the driver table pinned by its path alone, "
                     f"{spec['pins']['driver_table'].get('path')}; the runner refuses it"
                     if at_first_pin(spec) else ""))
        except Exception:                              # the lint already reported it
            pass
        notes = [e for e in errors if record and e.startswith("pins/")]
        errors = [e for e in errors if e not in notes]
        for e in errors:
            print(f"  {e}")
        for n in notes:
            print(f"  note: {n} — the pin names the tree the run read")
        total += len(errors)
    print("lint clean" if not total else f"{total} error(s)")
    return 1 if total else 0


if __name__ == "__main__":
    sys.exit(main())
