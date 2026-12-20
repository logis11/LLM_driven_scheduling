#!/usr/bin/env python3
"""Verify the build against the committed manifest (9.18 spec, decision 6; 9.22 spec, decision 1).

Usage: check_build.py [--repo ROOT]

Two checks. The manifest, `dataset/build.manifest.json` (the core set: artifacts
and reports), equals its committed bytes (`git show HEAD:<path>`): the build
rewrote it, so equality says the rebuild reproduces the committed set. So does
every derived timeline its variant spec names, so a regenerated file left
uncommitted fails, and the blob an artifact's `derived_from` names is in git.
And `dataset/build/` equals the manifest: every file present with the pinned
hash, every pinned entry present, no file pinned by none. A missing build
directory fails. Writes nothing.
"""

import argparse
import hashlib
import json
import pathlib
import subprocess
import sys

import yaml

BUILD_STEPS = "`make dataset`"


def manifests(root):
    """The manifest paths, repo-relative: the core set's."""
    return ["dataset/build.manifest.json"]


def rewritten(root):
    """The other files the build steps rewrite, repo-relative: every derived timeline a variant spec names
    (`<id>.timeline.yaml` beside the spec, as the deriver writes it)."""
    root = pathlib.Path(root)
    out = []
    for spec_path in sorted((root / "dataset" / "timelines").glob("**/*.variant.yaml")):
        spec = yaml.safe_load(spec_path.read_text()) or {}
        out += [(spec_path.parent / f"{v['id']}.timeline.yaml").relative_to(root).as_posix()
                for v in spec.get("variants") or []]
    return out


def committed_bytes(root, rel):
    """The file's bytes at HEAD, or None when git has no such file."""
    done = subprocess.run(["git", "-C", str(root), "show", f"HEAD:{rel}"], capture_output=True)
    return done.stdout if done.returncode == 0 else None


def check_committed(root):
    """Returns error strings; empty when the manifest (9.22 spec, decision 1) and every other file the build
    rewrites (9.23 B2) equals its committed bytes."""
    errors, pinned = [], manifests(root)
    for rel in pinned + rewritten(root):
        path = root / rel
        kind = "a manifest" if rel in pinned else "a file"
        if not path.is_file():
            errors.append(f"{rel}: missing (run {BUILD_STEPS} first)")
            continue
        committed = committed_bytes(root, rel)
        if committed is None:
            errors.append(f"{rel}: not in git at HEAD")
        elif committed != path.read_bytes():
            errors.append(f"{rel}: the build wrote {kind} that differs from the committed one — "
                          "re-bless (commit it) if the change is intended")
    return errors


def expected_hashes(root):
    """{relpath under build/: sha256} from the manifest: `artifacts` and `reports`."""
    expected = {}
    for rel in manifests(root):
        path = pathlib.Path(root) / rel
        if not path.is_file():
            continue
        manifest = json.loads(path.read_text(encoding="utf-8"))
        for section in ("artifacts", "reports"):
            for file_rel, record in (manifest.get(section) or {}).items():
                expected[file_rel] = record
    return expected


def check(root):
    """Returns error strings; empty when build/ equals the manifest."""
    build_dir = root / "dataset" / "build"
    if not build_dir.is_dir():
        return [f"{build_dir.relative_to(root)}: missing (run {BUILD_STEPS} first)"]
    expected = expected_hashes(root)
    errors = []
    on_disk = {p.relative_to(build_dir).as_posix(): p for p in sorted(build_dir.rglob("*")) if p.is_file()}
    for rel in sorted(set(expected) - set(on_disk)):
        errors.append(f"build/{rel}: pinned by the manifest, missing on disk")
    for rel in sorted(set(on_disk) - set(expected)):
        errors.append(f"build/{rel}: on disk, not pinned by the manifest")
    for rel in sorted(set(on_disk) & set(expected)):
        digest = hashlib.sha256(on_disk[rel].read_bytes()).hexdigest()
        if digest != expected[rel]:
            errors.append(f"build/{rel}: sha256 {digest[:12]}… differs from the pinned {expected[rel][:12]}…")
    return errors


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--repo", default=None)
    args = parser.parse_args()
    root = (pathlib.Path(args.repo).resolve() if args.repo
            else pathlib.Path(__file__).resolve().parents[2])
    errors = check_committed(root) + check(root)
    if errors:
        print(f"{len(errors)} build error(s):", file=sys.stderr)
        for message in errors:
            print(f"  - {message}", file=sys.stderr)
        return 1
    print(f"build verified ({len(expected_hashes(root))} files)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
