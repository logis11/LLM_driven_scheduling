"""`check_build.py` (9.18 spec, decision 6): build/ equals the core set's manifest, and the manifest and every derived
timeline equal their committed bytes."""

import hashlib
import importlib
import json

check_build = importlib.import_module("check_build")


def sha(data):
    return hashlib.sha256(data).hexdigest()


def make_repo(tmp_path):
    dataset = tmp_path / "dataset"
    build = dataset / "build" / "coreset-single"
    build.mkdir(parents=True)
    files = {"coreset-single/a.workload.json": b"A\n", "coreset-single/a.report.json": b"RA\n",
             "coreset-single/b.workload.json": b"B\n"}
    for rel, data in files.items():
        (dataset / "build" / rel).write_bytes(data)
    (dataset / "build.manifest.json").write_text(json.dumps({
        "inputs": {}, "artifacts": {"coreset-single/a.workload.json": sha(b"A\n"),
                                    "coreset-single/b.workload.json": sha(b"B\n")},
        "reports": {"coreset-single/a.report.json": sha(b"RA\n")}, "demand": {}}))
    return tmp_path


def test_a_build_equal_to_the_manifest_passes(tmp_path):
    assert check_build.check(make_repo(tmp_path)) == []


def test_a_missing_build_fails(tmp_path):
    root = make_repo(tmp_path)
    import shutil
    shutil.rmtree(root / "dataset" / "build")
    assert check_build.check(root) == ["dataset/build: missing (run `make dataset` first)"]


def test_a_missing_pinned_file_an_unpinned_file_and_a_drifted_file_are_each_named(tmp_path):
    root = make_repo(tmp_path)
    build = root / "dataset" / "build" / "coreset-single"
    (build / "a.report.json").unlink()
    (build / "stale.workload.json").write_bytes(b"S\n")
    (build / "b.workload.json").write_bytes(b"B2\n")
    errors = check_build.check(root)
    assert [e.split(":")[0] for e in errors] == ["build/coreset-single/a.report.json",
                                                 "build/coreset-single/stale.workload.json",
                                                 "build/coreset-single/b.workload.json"]
    assert "missing on disk" in errors[0] and "not pinned by the manifest" in errors[1] and "differs" in errors[2]


def test_a_rewritten_file_left_uncommitted_fails_as_the_manifest_does(tmp_path):
    """9.23 B2: every derived timeline a variant spec names equals its committed bytes."""
    import subprocess
    root = make_repo(tmp_path)
    coreset = root / "dataset" / "timelines" / "coreset"
    coreset.mkdir(parents=True)
    (coreset / "c9.variant.yaml").write_text(json.dumps({"variants": [{"id": "c9-x", "from": "c9.timeline.yaml"}]}))
    (coreset / "c9-x.timeline.yaml").write_text("derived\n")
    assert check_build.rewritten(root) == ["dataset/timelines/coreset/c9-x.timeline.yaml"]
    git = ["git", "-C", str(root), "-c", "user.name=t", "-c", "user.email=t@t"]
    subprocess.run(git[:3] + ["init", "-q"], check=True)
    subprocess.run(git + ["add", "-A"], check=True)
    subprocess.run(git + ["commit", "-q", "-m", "bless"], check=True)
    assert check_build.check_committed(root) == []
    (coreset / "c9-x.timeline.yaml").write_text("re-derived\n")
    (root / "dataset" / "build.manifest.json").unlink()
    errors = check_build.check_committed(root)
    assert [e.split(":")[0] for e in errors] == ["dataset/build.manifest.json",
                                                 "dataset/timelines/coreset/c9-x.timeline.yaml"]
    assert "missing" in errors[0] and "the build wrote a file that differs" in errors[1]
