#!/usr/bin/env python3
"""Compile one part of the dataset's files again and hold each against the committed manifest.

Usage: check_whole.py --shard K/N [--jobs J] [--out RESULT.json]
       check_whole.py --gather DIR [--out SUMMARY.json]

`compile.py --check` compiles every file in one process pool, some two hours on the machine the manifest was built
on. A hosted CI job is slower and ends at six hours, so the whole is divided: the groups `compile.py` forms, the
most to compile first, are dealt to N parts in turn, and part K of them is compiled here. Every file is in exactly
one part. Nothing is written but the result: the part, the system and the Python it ran under, how many files were
equal to the manifest's records, and each one that was not with the section that differs.

`--gather` reads the results of the parts from a directory and writes one summary: whether the parts together are
the manifest's files, each once, and every file that differed. It exits non-zero where a file differed, a part is
missing, or the parts ran under more than one system or Python.

This program is not an input of the build: `compile.py` and `wlc/` are, and are not changed by it.
"""

import argparse
import json
import pathlib
import platform
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

import compile as build_tool  # noqa: E402


def system() -> dict:
    out = {"python": platform.python_version(), "implementation": platform.python_implementation(),
           "machine": platform.machine(), "kernel": platform.release(), "system": platform.system()}
    try:
        release = platform.freedesktop_os_release()
        out["os"] = release.get("PRETTY_NAME") or f"{release.get('NAME')} {release.get('VERSION_ID')}"
    except OSError:
        out["os"] = platform.platform()
    return out


def part(root, k, n) -> list:
    """The ids of part `k` of `n`: the groups of the whole, dealt in turn."""
    composer, files, _schema = build_tool.tools(root)
    groups = build_tool.groups(composer, list(files.values()))
    return [file_id for group in groups[k - 1::n] for file_id in group]


def check(root, k, n, jobs) -> dict:
    committed = json.loads((root / "dataset" / "build.manifest.json").read_text())
    ids = part(root, k, n)
    records = build_tool.build(root, ids, jobs)
    manifest = build_tool.manifest_of(root, records)
    differing = build_tool.differences(manifest, committed)
    errors = [e for i in sorted(records) for e in records[i]["errors"]]
    return {"shard": k, "of": n, "system": system(), "files": sorted(records),
            "inputs_equal": manifest["inputs"] == committed.get("inputs"),
            "differing": differing, "lint_errors": errors}


def gather(root, directory) -> dict:
    committed = json.loads((root / "dataset" / "build.manifest.json").read_text())
    results = [json.loads(p.read_text()) for p in sorted(pathlib.Path(directory).rglob("*.json"))]
    problems = []
    of = {r["of"] for r in results}
    if len(of) != 1 or sorted(r["shard"] for r in results) != list(range(1, (of.pop() if len(of) == 1 else 0) + 1)):
        problems.append("the parts are not each part once")
    seen = [f for r in results for f in r["files"]]
    expected = sorted(pathlib.PurePosixPath(rel).name[:-len(".workload.json")] for rel in committed["artifacts"])
    if sorted(seen) != expected:
        problems.append(f"the parts hold {len(seen)} files, {len(set(seen))} distinct, and the manifest {len(expected)}")
    systems = sorted({json.dumps(r["system"], sort_keys=True) for r in results})
    if len(systems) != 1:
        problems.append("the parts ran under more than one system or Python")
    if not all(r["inputs_equal"] for r in results):
        problems.append("a part's inputs are not the committed manifest's")
    differing = [d for r in results for d in r["differing"]]
    errors = [e for r in results for e in r["lint_errors"]]
    return {"parts": len(results), "files": len(seen), "systems": [json.loads(s) for s in systems],
            "equal": len(seen) - len({d.split(":")[0] for d in differing}), "differing": differing,
            "lint_errors": errors, "problems": problems}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--shard", default=None, help="K/N: part K of N, 1 the first")
    parser.add_argument("--gather", default=None, help="a directory of the parts' results")
    parser.add_argument("--jobs", type=int, default=build_tool.JOBS)
    parser.add_argument("--out", default=None)
    parser.add_argument("--repo", default=None)
    args = parser.parse_args()
    root = pathlib.Path(args.repo).resolve() if args.repo else pathlib.Path(__file__).resolve().parents[2]
    if (args.shard is None) == (args.gather is None):
        parser.error("one of --shard and --gather")
    if args.gather:
        result = gather(root, args.gather)
        bad = bool(result["differing"] or result["lint_errors"] or result["problems"])
        print(f"{result['files']} files in {result['parts']} parts: {result['equal']} equal to the manifest's records, "
              f"{len(result['differing'])} differing entries, {len(result['lint_errors'])} lint errors")
        for s in result["systems"]:
            print(f"  ran under {s['os']}, kernel {s['kernel']}, {s['machine']}, {s['implementation']} {s['python']}")
    else:
        k, n = (int(x) for x in args.shard.split("/"))
        if not 1 <= k <= n:
            parser.error("--shard K/N with 1 <= K <= N")
        result = check(root, k, n, args.jobs)
        bad = bool(result["differing"] or result["lint_errors"] or not result["inputs_equal"])
        s = result["system"]
        print(f"part {k} of {n}: {len(result['files'])} files under {s['os']}, {s['implementation']} {s['python']}: "
              f"{len(result['differing'])} differing entries, {len(result['lint_errors'])} lint errors")
    for line in (result["differing"] + result["lint_errors"] + result.get("problems", []))[:50]:
        print(f"  - {line}", file=sys.stderr)
    if args.out:
        pathlib.Path(args.out).write_text(json.dumps(result, indent=1, sort_keys=True) + "\n")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
