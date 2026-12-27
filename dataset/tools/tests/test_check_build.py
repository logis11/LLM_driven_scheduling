"""`check_build.py` (9.18 spec, decision 6; 14.9): the manifest equals its committed bytes, its inputs are the working
tree's, and every file kept in build/ is the one it pins."""

import hashlib
import importlib
import json
import subprocess

check_build = importlib.import_module("check_build")


def sha(data):
    return hashlib.sha256(data).hexdigest()


def make_repo(tmp_path):
    dataset = tmp_path / "dataset"
    build = dataset / "build" / "shapes-single"
    build.mkdir(parents=True)
    (build / "a.workload.json").write_bytes(b"A\n")
    (build / "a.report.json").write_bytes(b"RA\n")
    (build / "a.timeline.yaml").write_bytes(b"TA\n")
    (dataset / "lists.yaml").write_bytes(b"L\n")
    manifest = {"inputs": {"dataset/lists.yaml": sha(b"L\n")},
                "artifacts": {"shapes-single/a.workload.json": sha(b"A\n"), "shapes-single/b.workload.json": sha(b"B\n")},
                "reports": {"shapes-single/a.report.json": sha(b"RA\n")}}
    (dataset / "build.manifest.json").write_text(json.dumps(manifest))
    return tmp_path, manifest


def test_the_kept_files_are_the_manifest_s_and_a_file_not_kept_is_no_error(tmp_path):
    root, manifest = make_repo(tmp_path)
    assert check_build.check_kept(root, manifest) == []
    build = root / "dataset" / "build" / "shapes-single"
    (build / "stale.workload.json").write_bytes(b"S\n")
    (build / "a.workload.json").write_bytes(b"A2\n")
    errors = check_build.check_kept(root, manifest)
    assert [e.split(":")[0] for e in errors] == ["build/shapes-single/a.workload.json", "build/shapes-single/stale.workload.json"]
    assert "differs" in errors[0] and "not pinned" in errors[1]


def test_an_input_added_removed_or_changed_is_named(tmp_path):
    root, manifest = make_repo(tmp_path)
    lists, rule = root / "dataset" / "lists.yaml", root / "dataset" / "shapes.yaml"
    assert check_build.check_inputs(root, manifest, [lists]) == []
    lists.write_bytes(b"L2\n")
    rule.write_bytes(b"R\n")
    assert [e.split(": ")[1].split(" ")[0] for e in check_build.check_inputs(root, manifest, [lists, rule])] == ["read", "changed"]
    assert ["not read by the build" in e for e in check_build.check_inputs(root, manifest, [])] == [True]


def test_a_manifest_left_uncommitted_fails(tmp_path):
    root, _manifest = make_repo(tmp_path)
    git = ["git", "-C", str(root), "-c", "user.name=t", "-c", "user.email=t@t"]
    subprocess.run(git[:3] + ["init", "-q"], check=True)
    assert "not in git" in check_build.check_committed(root)[0]
    subprocess.run(git + ["add", "-A"], check=True)
    subprocess.run(git + ["commit", "-q", "-m", "bless"], check=True)
    assert check_build.check_committed(root) == []
    (root / "dataset" / "build.manifest.json").write_text("{}")
    assert "differs from the committed one" in check_build.check_committed(root)[0]
    (root / "dataset" / "build.manifest.json").unlink()
    assert "missing" in check_build.check_committed(root)[0]
