#!/usr/bin/env python3
"""Generate the generated layer and compile it, one manifest per set (9.19 spec).

Usage: generate.py [--check] [--sets NAME,…] [--jobs N] [--repo ROOT]
  --check   regenerate and recompile in memory and fail if any set's committed
            manifest would change (an independent verification; the gate
            compares the manifest the build wrote with the committed one —
            check_build.py; 9.22)
  --jobs N  worker processes, one cell each (default: the CPU count)
  --sets    the named sets only (their manifests alone are written)

The cells come from `dataset/grids.yaml` over the sixteen C1 timelines (`gen.cells`); each becomes a timeline under
`dataset/generated/<set>/` (not committed; `gen.compose`), compiled like any other timeline — the schema, the lints,
the compile report beside the artifact — into `dataset/build/<set>-<mode>/`. The set's manifest,
`dataset/build.<set>.manifest.json`, pins the compile's inputs plus the definition, the generator and the C1
timelines by content, every artifact and report by hash, the demand per file, and under `grid` each file's
coordinates and split (decisions 4–6) with its placements and its segments' labels (9.21 decisions 1 and 4). The compile mirrors `compile.compile_one` over a different root so the core
compiler and the core set's manifest stay as they are (spec invariant).

A replayed entry draws only the recorded repeats a core or variant file replays — the core side of its pool, read
from the `draws` of `dataset/build.manifest.json` and `dataset/build.variants.manifest.json`, which the set's
`inputs` pin (13.3 spec, decision 12). The manifest's `draws` name, per artifact, the repeats each replayed entry
replays.

A familiarity-ladder file renames, beside the timeline's names its cell substitutes, the other names its replayed
tasks' processes show, with the application they belong to (13.3 decision 24, D43): drawn from the composed file's
own seed against the same pool before it is written, carried as each task's `process_names`, listed in the grid
record's `renamed_processes`, and checked in the compiled file — a real name the cell renames left showing fails it.
"""

import argparse
import concurrent.futures
import json
import os
import pathlib
import sys
import tempfile

import yaml

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

import compile as compile_tool  # noqa: E402
from gen import c1_sets, cells, lint_grids, load_definition, modes_of  # noqa: E402
from gen.cells import known_names, process_renames  # noqa: E402
from gen.compose import compose_full, grid_record, render_bytes  # noqa: E402
from wlc import Timeline, TimelineError, compile_timeline  # noqa: E402
from wlc.compiler import MODES, canonical_bytes, replay_spec, spawned_names  # noqa: E402
from wlc.grid import shown_tiers  # noqa: E402
from wlc.threads import core_side, drawn, instance_processes  # noqa: E402
from wlc.linter import lint_bound_sources, lint_canonical  # noqa: E402

sha256 = compile_tool.sha256


def generated_dir(root):
    return pathlib.Path(root) / "dataset" / "generated"


def manifest_path(root, set_name):
    return pathlib.Path(root) / "dataset" / f"build.{set_name}.manifest.json"


def generator_inputs(root):
    """The files the generation reads besides the compile's inputs: the definition, the generator, the C1 timelines."""
    dataset = pathlib.Path(root) / "dataset"
    files = [dataset / "grids.yaml", dataset / "tools" / "generate.py"]
    files += sorted((dataset / "tools" / "gen").glob("*.py"))
    files += sorted((dataset / "timelines" / "coreset").glob("c1-*.timeline.yaml"))
    files += [dataset / "build.manifest.json", dataset / "build.variants.manifest.json"]   # the pool's core side
    return files


def pool_of(root):
    """{entry: [asset, …]} — the core side of each replayed entry's pool, the generated sets' draws (decision 12)."""
    dataset = pathlib.Path(root) / "dataset"
    manifests = [json.loads((dataset / name).read_text(encoding="utf-8"))
                 for name in ("build.manifest.json", "build.variants.manifest.json")]
    return {entry: sorted(assets) for entry, assets in sorted(core_side(*manifests).items())}


def write_timelines(root, defn, by_set):
    """Writes every cell's timeline under generated/<set>/, removes stale ones; returns {set: [(cell, path, record)]},
    the record what the manifest's grid section carries beside the cell's coordinates (9.21: the placements and the
    segments' labels, `gen.compose.grid_record`)."""
    sets = c1_sets(pathlib.Path(root) / "dataset" / "timelines" / "coreset")
    library, pool, known = None, None, None
    out = {}
    for set_name, set_cells in by_set.items():
        directory = generated_dir(root) / set_name
        directory.mkdir(parents=True, exist_ok=True)
        wanted = set()
        out[set_name] = []
        for cell in set_cells:
            path = directory / f"{cell['id']}.timeline.yaml"
            composed, placements = compose_full(cell, sets, defn)
            if cell["set"] == "familiarity-ladder":
                if library is None:
                    library, pool, known = compile_tool._tools(root)[0], pool_of(root), known_names(defn, sets)
                names = ladder_process_names(cell, composed, library, pool, defn, known)
                if names:
                    cell["process_names"] = names
                    cell["grid"]["renamed_processes"] = {real: new for mapping in names.values()
                                                         for real, new in mapping.items() if real not in cell["rename"]}
                    composed, placements = compose_full(cell, sets, defn)
            data = render_bytes(cell, composed)
            if not path.is_file() or path.read_bytes() != data:
                path.write_bytes(data)
            wanted.add(path.name)
            out[set_name].append((cell, path, grid_record(composed, placements)))
        for stale in directory.glob("*.timeline.yaml"):
            if stale.name not in wanted:
                stale.unlink()
    return out


def ladder_process_names(cell, composed, library, pool, defn, known):
    """13.3 D43: {task id: process_names} for a composed ladder file — each replayed task's drawn processes, from the
    file's own seed against `pool` as the compile draws them, and each other task's spawned members (`make`'s object
    jobs), renamed by `cells.process_renames`; a name the composition already substituted (the bound child's) left
    out."""
    renamed = set(cell["rename"].values())
    with tempfile.TemporaryDirectory() as tmp:
        path = pathlib.Path(tmp) / f"{cell['id']}.timeline.yaml"
        path.write_bytes(render_bytes(cell, composed))
        timeline = Timeline(path, library)
    shown = {}
    for task in timeline.tasks:
        spec = replay_spec(library, task)
        if spec is None:
            members = spawned_names(library, task) - renamed
            if members:
                shown[task["id"]] = (task["name"] in renamed, members)
            continue
        names = set()
        iids = [task["id"]] if task["count"] == 1 else [f"{task['id']}.{n}" for n in range(1, task["count"] + 1)]
        for iid in iids:
            processes, focus = instance_processes(timeline, task, iid, spec[0], spec[1], pool)
            recorded = next(p["name"] for p in processes if p["id"] == focus)
            names |= {p["name"] for p in processes if p["name"] != recorded}
        shown[task["id"]] = (task["name"] in renamed, names)
    return process_renames(cell, shown, defn, known)


def shown_names(canonical):
    """The names a compiled file's projection shows (contract §4): its listed processes', its tasks' other than a
    replayed application's threads, and their spawn tables' children's."""
    names = {p["name"] for p in canonical.get("processes") or []}
    for ev in canonical["events"]:
        if ev.get("op") == "arrive" and ev.get("process") is None:
            names.add(ev["name"])
            names.update(c["name"] for c in ev.get("spawn_table") or [])
    return names


def compile_generated_one(root, set_name, path, pool, renamed=()):
    """One generated timeline in every mode — `compile.compile_one` over the generated root, its replayed entries
    drawn from `pool`. `renamed`: the real names a ladder cell substitutes, none of which may show in the compiled
    file's projection (13.3 D43)."""
    root, path = pathlib.Path(root), pathlib.Path(path)
    library, schema = compile_tool._tools(root)
    rel_path = path.relative_to(root).as_posix()
    try:
        timeline = Timeline(path, library)
    except TimelineError as err:
        return [str(err)], []
    errors, built = [], []
    for mode in MODES:
        try:
            canonical, report = compile_timeline(timeline, library, mode, rel_path=rel_path, pool=pool)
        except ValueError as err:
            return [str(err)], []
        errors.extend(lint_canonical(canonical, schema, report=report, mode=mode, name=f"{timeline.id}[{mode}]"))
        left = sorted(shown_names(canonical) & set(renamed))
        if left:
            errors.append(f"{timeline.id}[{mode}]: shows {left}, real names its familiarity-ladder cell renames "
                          "(13.3 D43)")
        out = f"{set_name}-{mode}/{timeline.id}.workload.json"
        demand = {"utilization": round(report["utilization"], 4),
                  "demand_class": report["demand_class"],
                  "segments": [{"index": seg["index"], "t_start_us": seg["t_start_us"],
                                "t_end_us": seg["t_end_us"], "utilization": round(seg["utilization"], 4)}
                               for seg in report["per_segment"]]}
        built.append((out, canonical_bytes(canonical), demand, report, timeline.id, mode, shown_tiers(canonical)))
    return errors, built


def _job(args):
    return compile_generated_one(*args)


def build_set(root, set_name, placed, jobs=None):
    """Returns (manifest, artifacts {relpath: bytes}, errors, reports) for one set."""
    root = pathlib.Path(root)
    jobs = min(jobs or compile_tool.default_jobs(), max(1, len(placed)))
    pool = pool_of(root)
    args = [(root, set_name, path, pool,
             sorted(set(cell.get("rename") or {}) | set(cell["grid"].get("renamed_processes") or {})))
            for cell, path, _ in placed]
    if jobs == 1:
        results = [_job(a) for a in args]
    else:
        with concurrent.futures.ProcessPoolExecutor(max_workers=jobs) as executor:
            results = list(executor.map(_job, args, chunksize=8))
    artifacts, demand, errors, reports, report_of, grid = {}, {}, [], [], {}, {}
    for (cell, _, record), (cell_errors, built) in zip(placed, results):
        errors.extend(cell_errors)
        for out, data, entry, report, timeline_id, mode, shown in built:
            artifacts[out] = data
            demand[out] = entry
            reports.append((timeline_id, mode, report))
            report_of[out] = report
            coords = dict(cell["grid"])
            if "split" in cell:
                coords["split"] = cell["split"]
            coords.update(record)   # 9.21: the placements and the segments' labels
            # 13.3 decision 24 (D42): a segment's tier counts the replayed processes the compiled file shows in it
            coords["segments"] = [seg if tier is None else {**seg, "tier": max(int(seg["tier"]), tier)}
                                  for seg, tier in zip(record["segments"], shown)]
            grid[out] = coords
    reports.sort(key=lambda r: (r[0], r[1]))
    inputs = compile_tool.input_files(root) + generator_inputs(root)
    manifest = {
        "inputs": {p.relative_to(root).as_posix(): sha256(p.read_bytes()) for p in sorted(set(inputs))},
        "artifacts": {rel: sha256(data) for rel, data in sorted(artifacts.items())},
        "demand": {rel: demand[rel] for rel in sorted(demand)},
        "reports": {compile_tool.report_path(rel): sha256(compile_tool.report_bytes(report))
                    for rel, report in sorted(report_of.items())},
        "grid": {rel: grid[rel] for rel in sorted(grid)},
        "draws": {rel: drawn(report) for rel, report in sorted(report_of.items()) if drawn(report)},
    }
    for rel, per_entry in manifest["draws"].items():   # decision 12, held by the draw itself and checked here
        for entry, assets in per_entry.items():
            off = sorted(set(assets) - set(pool.get(entry, ())))
            if off:
                errors.append(f"{rel}: {entry} replays {off}, off the core side of its pool (13.3 spec, decision 12)")
    return manifest, artifacts, errors, reports


def manifest_bytes(manifest):
    return (json.dumps(manifest, indent=2, sort_keys=True) + "\n").encode()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--jobs", type=int, default=None)
    parser.add_argument("--sets", default=None)
    parser.add_argument("--repo", default=None)
    args = parser.parse_args()
    root = (pathlib.Path(args.repo).resolve() if args.repo
            else pathlib.Path(__file__).resolve().parents[2])
    dataset = root / "dataset"

    registry = yaml.safe_load((dataset / "sources.yaml").read_text())["sources"]
    errors = lint_grids(dataset / "grids.yaml", registry)
    if errors:
        print(f"{len(errors)} grid definition error(s):", file=sys.stderr)
        for message in errors:
            print(f"  - {message}", file=sys.stderr)
        return 1
    defn = load_definition(dataset / "grids.yaml")
    timelines = dataset / "timelines" / "coreset"
    by_set = cells(defn, modes_of(timelines), c1_sets(timelines))
    if args.sets:
        only = args.sets.split(",")
        unknown = sorted(set(only) - set(by_set))
        if unknown:
            print(f"unknown sets {unknown}; the definition names {sorted(by_set)}", file=sys.stderr)
            return 1
        by_set = {name: by_set[name] for name in only}
    placed = write_timelines(root, defn, by_set)

    status = 0
    for set_name, set_placed in placed.items():
        errors = []
        for _, path, _ in set_placed:
            errors.extend(lint_bound_sources(path, registry))
        manifest, artifacts, build_errors, reports = build_set(root, set_name, set_placed, jobs=args.jobs)
        errors.extend(build_errors)
        if errors:
            print(f"{set_name}: {len(errors)} error(s):", file=sys.stderr)
            for message in errors[:50]:
                print(f"  - {message}", file=sys.stderr)
            status = 1
            continue
        data = manifest_bytes(manifest)
        target = manifest_path(root, set_name)
        if args.check:
            if not target.is_file():
                print(f"{target.name}: no committed manifest to check against", file=sys.stderr)
                status = 1
            elif target.read_bytes() != data:
                print(f"{target.name} drift: the regenerated set does not match the committed manifest",
                      file=sys.stderr)
                status = 1
            else:
                print(f"{set_name}: manifest verified ({len(artifacts)} artifacts)")
            continue
        build_dir = dataset / "build"
        for rel, bytes_ in artifacts.items():
            out = build_dir / rel
            out.parent.mkdir(parents=True, exist_ok=True)
            out.write_bytes(bytes_)
        for timeline_id, mode, report in reports:
            rel = f"{set_name}-{mode}/{timeline_id}.workload.json"
            (build_dir / compile_tool.report_path(rel)).write_bytes(compile_tool.report_bytes(report))
        target.write_bytes(data)
        print(f"{set_name}: wrote {len(artifacts)} artifacts + reports + manifest")
    return status


if __name__ == "__main__":
    sys.exit(main())
