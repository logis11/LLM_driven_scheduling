#!/usr/bin/env python3
"""Verify what is committed and what is kept of the build, without compiling (9.18 spec, decision 6; 9.22 spec,
decision 1; 14.9).

Usage: check_build.py [--repo ROOT]

Three checks. The manifest, `dataset/build.manifest.json`, equals its committed bytes (`git show HEAD:<path>`). Its
`inputs` are the files of the working tree: nothing the build reads has moved since it was made. And every artifact
and report kept in `dataset/build/` (compile.py --only) is one the manifest pins, with its hash; a file not kept is no
error. Whether the inputs give the files the manifest pins is compile.py --check's. Writes nothing.
"""

import argparse
import hashlib
import json
import pathlib
import subprocess
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

MANIFEST = "dataset/build.manifest.json"
KEPT = (".workload.json", ".report.json")


def sha256(path):
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        while block := handle.read(1 << 22):
            digest.update(block)
    return digest.hexdigest()


def committed_bytes(root, rel):
    """The file's bytes at HEAD, or None when git has no such file."""
    done = subprocess.run(["git", "-C", str(root), "show", f"HEAD:{rel}"], capture_output=True)
    return done.stdout if done.returncode == 0 else None


def check_committed(root):
    """Returns error strings; empty when the manifest equals its committed bytes (9.22 spec, decision 1)."""
    path = root / MANIFEST
    if not path.is_file():
        return [f"{MANIFEST}: missing (run `make dataset` first)"]
    committed = committed_bytes(root, MANIFEST)
    if committed is None:
        return [f"{MANIFEST}: not in git at HEAD"]
    if committed != path.read_bytes():
        return [f"{MANIFEST}: the build wrote a manifest that differs from the committed one — re-bless (commit it) if "
                "the change is intended"]
    return []


def check_inputs(root, manifest, files):
    """Returns error strings; empty when `files`, what the build reads, are the manifest's `inputs`."""
    pinned, now = manifest.get("inputs", {}), {p.relative_to(root).as_posix(): p for p in files}
    return [f"{rel}: read by the build, not pinned by the manifest" for rel in sorted(set(now) - set(pinned))] \
        + [f"{rel}: pinned by the manifest, not read by the build" for rel in sorted(set(pinned) - set(now))] \
        + [f"{rel}: changed since the manifest was made (run `make dataset`)"
           for rel in sorted(set(pinned) & set(now)) if sha256(now[rel]) != pinned[rel]]


def check_kept(root, manifest):
    """Returns error strings; empty when every file kept in build/ is the one the manifest pins."""
    build_dir = root / "dataset" / "build"
    expected = {**manifest.get("artifacts", {}), **manifest.get("reports", {})}
    errors = []
    for path in sorted(p for p in build_dir.rglob("*") if p.name.endswith(KEPT)):
        rel = path.relative_to(build_dir).as_posix()
        if rel not in expected:
            errors.append(f"build/{rel}: on disk, not pinned by the manifest")
        elif sha256(path) != expected[rel]:
            errors.append(f"build/{rel}: differs from the pinned {expected[rel][:12]}…")
    return errors


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--repo", default=None)
    args = parser.parse_args()
    root = (pathlib.Path(args.repo).resolve() if args.repo
            else pathlib.Path(__file__).resolve().parents[2])
    import compile as compile_tool
    errors = check_committed(root)
    if (root / MANIFEST).is_file():
        manifest = json.loads((root / MANIFEST).read_text())
        errors += check_inputs(root, manifest, compile_tool.input_files(root)) + check_kept(root, manifest)
    if errors:
        print(f"{len(errors)} build error(s):", file=sys.stderr)
        for message in errors:
            print(f"  - {message}", file=sys.stderr)
        return 1
    print("build verified")
    return 0


if __name__ == "__main__":
    sys.exit(main())
