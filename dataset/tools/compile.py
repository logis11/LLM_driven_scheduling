#!/usr/bin/env python3
"""Compose and compile the dataset's files and write the build manifest (14.9 spec, decisions 4 and 15).

Usage: compile.py [--jobs N] [--check] [--sample N] [--repo ROOT]
       compile.py --only ID [--only ID …]
  (no option)  every file the rule gives (wlc/compose.py) composed, compiled, linted and hashed, and
               dataset/build.manifest.json written. No file is kept: together they are terabytes. A run that was
               stopped goes on from dataset/build/progress.jsonl where the inputs are the same.
  --check      fail where a file differs from dataset/build.manifest.json; writes nothing
  --sample N   with --check: N files drawn by the hash of the committed inputs in place of all
  --only ID    write the files named — a file's id or a pattern over them (`gimp--*--alone`) — into
               dataset/build/shapes-single/, each with its report and its timeline, and hold them against the manifest
  --jobs N     worker processes (default 5: the largest file takes some 3 GB to compile)

The manifest pins, per file, the SHA-256 of the artifact, of the artifact without its `meta` (`bodies`: what is left
the same when only the library's hash moves) and of its compile report; its demand, its length and its size; and in
`draws` the recorded repeats each replayed entry replays (13.3 spec, decisions 11 and 12). Its `inputs` pin by content
everything the build reads: the rule, the lists, the library, the schema, the desktop record, the compiler's sources
and the streams (9.18 spec, decisions 5 and 8).
"""

import argparse
import collections
import concurrent.futures
import fnmatch
import hashlib
import json
import pathlib
import random
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

from wlc import Library, compile_timeline  # noqa: E402
from wlc.compiler import canonical_chunks  # noqa: E402
from wlc.compose import SET, Composer  # noqa: E402
from wlc.linter import lint_canonical, load_schema  # noqa: E402
from wlc.threads import drawn  # noqa: E402

JOBS = 5
MODE = "single"
SECTIONS = ("artifacts", "bodies", "reports", "demand", "draws")


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def report_path(artifact_rel):
    """The compile report's path beside its artifact: `<set>-<mode>/<id>.report.json`."""
    assert artifact_rel.endswith(".workload.json"), artifact_rel
    return artifact_rel[:-len(".workload.json")] + ".report.json"


def artifact_path(file_id):
    return f"{SET}-{MODE}/{file_id}.workload.json"


def report_bytes(report):
    """The byte form of a compile report the manifest hashes (9.18 spec, decision 8)."""
    return (json.dumps(report, sort_keys=True, indent=2) + "\n").encode()


def input_files(root):
    """The files the build reads, pinned by content in the manifest's `inputs` (9.18 spec, decision 5): the rule and
    the lists it composes from (14.9), the library, the schema, the compiler's sources, the desktop record the process
    table is made from (14.7), the stimulus and launch streams (9.23 B1), and the per-thread streams' registry, which
    pins each stream by its SHA-256 (13.3 spec, decision 13; the streams themselves are fetched into dataset/threads/
    and verified against it)."""
    dataset = root / "dataset"
    files = [dataset / "shapes.yaml", dataset / "lists.yaml", dataset / "archetypes.yaml",
             dataset / "schema" / "workload.schema.json", dataset / "tools" / "compile.py", dataset / "desktop.yaml",
             dataset / "thread-streams.yaml"]
    files += sorted((dataset / "tools" / "wlc").glob("*.py"))
    files += sorted((dataset / "stimulus").glob("*.jsonl"))
    files += sorted((dataset / "launch").glob("*.json.gz"))
    return files


def pinned_inputs(root):
    return {path.relative_to(root).as_posix(): sha256(path.read_bytes()) for path in input_files(root)}


# ---- one file ------------------------------------------------------------------

_TOOLS = {}   # root -> (composer, {id: file}, schema), made once a worker process


def tools(root):
    root = pathlib.Path(root)
    if root not in _TOOLS:
        dataset = root / "dataset"
        composer = Composer(Library(dataset / "archetypes.yaml"))
        _TOOLS[root] = composer, {f.id: f for f in composer.files()}, load_schema(dataset / "schema" / "workload.schema.json")
    return _TOOLS[root]


def compile_file(root, file_id, out=None):
    """One file's record: its hashes, demand, draws, length and size, and its lint errors. `out`, a directory: the
    artifact, its report and its timeline written there."""
    composer, files, schema = tools(root)
    least = 0
    for _again in range(3):   # the length settled by the compiled file (Composer.compose)
        document = composer.compose(files[file_id], least)
        timeline = composer.parse(document)
        canonical, report = compile_timeline(timeline, composer.library, MODE, rel_path=composer.path(file_id), text=True)
        short = composer.verify(files[file_id], canonical, report)
        if not short:
            break
        least = timeline.duration_us + 1_000_000
    errors = lint_canonical(canonical, schema, report=report, mode=MODE, name=file_id) + short
    whole, body, size = hashlib.sha256(), hashlib.sha256(), 0
    handle = open(pathlib.Path(out) / f"{file_id}.workload.json", "wb") if out else None
    try:
        for key, chunk in canonical_chunks(canonical, keys=True):
            whole.update(chunk)
            if key != "meta":
                body.update(chunk)
            size += len(chunk)
            if handle:
                handle.write(chunk)
    finally:
        if handle:
            handle.close()
    if out:
        (pathlib.Path(out) / f"{file_id}.report.json").write_bytes(report_bytes(report))
        (pathlib.Path(out) / f"{file_id}.timeline.yaml").write_bytes(composer.text(document))
    return {"id": file_id, "artifacts": whole.hexdigest(), "bodies": body.hexdigest(), "reports": sha256(report_bytes(report)),
            "demand": {"utilization": round(report["utilization"], 4), "demand_class": report["demand_class"],
                       "duration_us": timeline.duration_us, "bytes": size},
            "draws": drawn(report), "errors": errors}


def _compile_group(root, ids):
    return [compile_file(root, i) for i in ids]


# ---- the whole -----------------------------------------------------------------

def groups(composer, files):
    """The files in groups compiled by one process one after another: those whose longest replayed job is the same
    recorded repeat, which it compiles once; the groups with the most to compile first."""
    out = collections.defaultdict(list)
    for f in files:
        seed = composer.seed(f.situation)
        replayed = composer.replayed_jobs(f.situation, seed)   # [(its CPU and blocks, µs, its task's id, the repeat)]
        key = max(replayed)[1:] if replayed else (composer.situation_id(f.situation),)
        out[key].append((sum(r[0] for r in replayed), f.id))
    sized = sorted(out.values(), key=lambda g: (-sum(s for s, _i in g), g))
    limit = 40   # a group no longer than this, so that the last of them do not run alone
    return [[i for _s, i in g[k:k + limit]] for g in sized for k in range(0, len(g), limit)]


def build(root, ids=None, jobs=JOBS, progress=None):
    """{id: record} of the files named, or of every file. `progress`: a file each record is added to as it is made,
    and read first."""
    root = pathlib.Path(root)
    composer, files, _schema = tools(root)
    todo = [files[i] for i in ids] if ids is not None else list(files.values())
    records = {}
    handle = None
    if progress is not None:
        inputs = sha256(json.dumps(pinned_inputs(root), sort_keys=True).encode())
        lines = progress.read_text().splitlines() if progress.exists() else []
        if lines and json.loads(lines[0]) == {"inputs": inputs}:
            for line in lines[1:]:
                try:
                    record = json.loads(line)
                except ValueError:   # the line a stopped run left half written
                    continue
                records[record["id"]] = record
        else:
            progress.parent.mkdir(parents=True, exist_ok=True)
            progress.write_text(json.dumps({"inputs": inputs}) + "\n")
        handle = open(progress, "a", buffering=1)
        handle.write("\n")
        todo = [f for f in todo if f.id not in records]
    work = groups(composer, todo)
    with concurrent.futures.ProcessPoolExecutor(max_workers=max(1, min(jobs, len(work) or 1))) as pool:
        waiting = [pool.submit(_compile_group, root, g) for g in work]
        for n, done in enumerate(concurrent.futures.as_completed(waiting), 1):
            for record in done.result():
                records[record["id"]] = record
                if handle:
                    handle.write(json.dumps(record, sort_keys=True) + "\n")
            if progress is not None:
                print(f"  {len(records)} of {len(files)} files, group {n} of {len(work)}", flush=True)
    return records


def manifest_of(root, records):
    out = {"inputs": pinned_inputs(root)}
    for section in SECTIONS:
        out[section] = {(report_path if section == "reports" else str)(artifact_path(i)): records[i][section]
                        for i in sorted(records) if records[i][section]}
    return out


def manifest_bytes(manifest):
    """One line a file, in every section."""
    lines = []
    for section in sorted(manifest):
        rows = [f"  {json.dumps(k)}: {json.dumps(v, sort_keys=True)}" for k, v in sorted(manifest[section].items())]
        lines.append(f"{json.dumps(section)}: {{\n" + ",\n".join(rows) + "\n}")
    return ("{\n" + ",\n".join(lines) + "\n}\n").encode()


def differences(manifest, committed):
    """The files of `manifest` whose records are not the committed manifest's."""
    return [f"{rel}: its {section} entry differs from the committed manifest's" for section in SECTIONS
            for rel, value in manifest[section].items() if committed.get(section, {}).get(rel) != value]


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--sample", type=int, default=None)
    parser.add_argument("--only", action="append", default=None)
    parser.add_argument("--jobs", type=int, default=JOBS)
    parser.add_argument("--repo", default=None)
    args = parser.parse_args()
    root = pathlib.Path(args.repo).resolve() if args.repo else pathlib.Path(__file__).resolve().parents[2]
    manifest_path = root / "dataset" / "build.manifest.json"
    committed = json.loads(manifest_path.read_text()) if manifest_path.exists() else {}
    _composer, files, _schema = tools(root)

    if args.only:
        ids = [i for i in files if any(fnmatch.fnmatchcase(i, p) for p in args.only)]
        if not ids:
            parser.error("no file of the rule has such an id")
        out = root / "dataset" / "build" / f"{SET}-{MODE}"
        out.mkdir(parents=True, exist_ok=True)
        records = {i: compile_file(root, i, out) for i in ids}
    elif args.check:
        ids = None
        if args.sample is not None:
            ids = random.Random(sha256(json.dumps(pinned_inputs(root), sort_keys=True).encode())).sample(sorted(files), args.sample)
        records = build(root, ids, args.jobs)
    else:
        records = build(root, None, args.jobs, root / "dataset" / "build" / "progress.jsonl")

    errors = [e for i in sorted(records) for e in records[i]["errors"]]
    manifest = manifest_of(root, records)
    if args.only or args.check:
        errors += differences(manifest, committed)
        if manifest["inputs"] != committed.get("inputs"):
            errors.append("the build's inputs are not the committed manifest's")
        if args.check and args.sample is None and manifest["artifacts"].keys() != committed.get("artifacts", {}).keys():
            errors.append("the rule gives other files than the committed manifest holds")
    if errors:
        print(f"{len(errors)} error(s):", file=sys.stderr)
        for message in errors[:50]:
            print(f"  - {message}", file=sys.stderr)
        return 1
    if args.only or args.check:
        print(f"{len(records)} file(s) as the manifest holds them")
        return 0
    manifest_path.write_bytes(manifest_bytes(manifest))
    print(f"wrote the manifest of {len(records)} files")
    return 0


if __name__ == "__main__":
    sys.exit(main())
