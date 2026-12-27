"""The build and its manifest (compile.py): what it pins of each file, and of what the build reads."""

import hashlib
import importlib
import json
import re

import pytest

from wlc import threads

compile_tool = importlib.import_module("compile")

FILES = ["none--upgrade--alone", "writer--package-lists--alone"]


@pytest.mark.skipif(not list(threads.CACHE.glob("*.json.gz")), reason="the per-thread streams are not fetched")
def test_a_file_s_record_is_read_off_the_file(repo_root, tmp_path):
    """The hashes of the artifact, of it without its `meta`, and of its report (9.18 spec, decision 8); its demand
    (9.14 decision 4), length and size; the recorded repeats it replays (13.3 spec, decisions 11 and 12)."""
    file_id = FILES[1]
    record = compile_tool.compile_file(repo_root, file_id, tmp_path)
    data, report_data = ((tmp_path / f"{file_id}.{kind}.json").read_bytes() for kind in ("workload", "report"))
    artifact, report = json.loads(data), json.loads(report_data)
    dump = lambda v: json.dumps(v, sort_keys=True, separators=(",", ":")).encode()
    assert data == dump(artifact) + b"\n" and record["artifacts"] == hashlib.sha256(data).hexdigest()
    assert record["bodies"] == hashlib.sha256(data.replace(b',"meta":' + dump(artifact["meta"]), b"")).hexdigest()
    assert record["reports"] == hashlib.sha256(report_data).hexdigest() and record["errors"] == []
    assert record["demand"] == {"utilization": round(report["utilization"], 4), "demand_class": report["demand_class"],
                                "duration_us": artifact["meta"]["duration_us"], "bytes": len(data)}
    assert record["draws"] == threads.drawn(report) and "office-writer" in record["draws"]
    # the timeline beside it is the one the artifact names, by its blob
    from wlc.library import git_blob_hex
    path, blob = artifact["meta"]["derived_from"].rsplit("@", 1)
    assert path == f"dataset/build/shapes-single/{file_id}.timeline.yaml"
    assert blob == git_blob_hex(tmp_path / f"{file_id}.timeline.yaml")


@pytest.mark.skipif(not list(threads.CACHE.glob("*.json.gz")), reason="the per-thread streams are not fetched")
def test_the_build_is_the_same_in_processes_and_goes_on_where_it_stopped(repo_root, tmp_path):
    here = {i: compile_tool.compile_file(repo_root, i) for i in FILES}
    progress = tmp_path / "progress.jsonl"
    assert json.loads(json.dumps(compile_tool.build(repo_root, FILES[:1], 2, progress))) == {FILES[0]: json.loads(json.dumps(here[FILES[0]]))}
    with open(progress, "a") as f:
        f.write('{"id": "half a line')
    assert json.loads(json.dumps(compile_tool.build(repo_root, FILES, 2, progress))) == json.loads(json.dumps(here))
    assert sum(1 for line in progress.read_text().splitlines() if line.startswith('{"artifacts"')) == 2
    # another input: nothing of the old run is read
    progress.write_text(json.dumps({"inputs": "0"}) + "\n" + json.dumps({"id": FILES[0], "artifacts": "stale"}) + "\n")
    assert compile_tool.build(repo_root, FILES[:1], 1, progress)[FILES[0]]["artifacts"] == here[FILES[0]]["artifacts"]


def test_the_manifest_pins_every_file_the_rule_gives(repo_root):
    manifest = json.loads((repo_root / "dataset" / "build.manifest.json").read_text())
    _composer, files, _schema = compile_tool.tools(repo_root)
    names = {compile_tool.artifact_path(i) for i in files}
    assert set(manifest["artifacts"]) == set(manifest["bodies"]) == set(manifest["demand"]) == names
    assert set(manifest["reports"]) == {compile_tool.report_path(n) for n in names}
    assert (repo_root / "dataset" / "build.manifest.json").read_bytes() == compile_tool.manifest_bytes(manifest)


def test_manifest_pins_the_compile_inputs_by_content(repo_root):
    """9.18 spec, decision 5: the library, the schema, the compiler's sources and the streams, each path → sha256."""
    pinned = {p.relative_to(repo_root).as_posix() for p in compile_tool.input_files(repo_root)}
    assert {"dataset/archetypes.yaml", "dataset/schema/workload.schema.json", "dataset/tools/compile.py",
            "dataset/tools/wlc/compiler.py", "dataset/tools/wlc/sampling.py"} <= pinned
    assert any(p.startswith("dataset/stimulus/") and p.endswith(".jsonl") for p in pinned)
    assert any(p.startswith("dataset/launch/") and p.endswith(".json.gz") for p in pinned)
    assert not any("__pycache__" in p for p in pinned)
    manifest = json.loads((repo_root / "dataset" / "build.manifest.json").read_text())
    assert set(manifest["inputs"]) == pinned
    for rel, digest in manifest["inputs"].items():
        assert compile_tool.sha256((repo_root / rel).read_bytes()) == digest, rel


def test_every_stream_directory_the_tools_open_is_pinned(repo_root):
    """9.23 B1: each kind of stream the compiler or the linter opens — `<dir>/<name><ext>` — has every such file
    pinned, so a stream directory added later cannot fall outside the manifest's inputs."""
    tools = repo_root / "dataset" / "tools"
    sources = [tools / "compile.py"] + sorted((tools / "wlc").glob("*.py"))
    opened = {m for path in sources
              for m in re.findall(r'(?:parents\[2\]|parent) / "([a-z-]+)" / f"\{\w+\}(\.[\w.]+)"', path.read_text())}
    assert {("stimulus", ".jsonl"), ("launch", ".json.gz")} <= opened
    pinned = {p.relative_to(repo_root).as_posix() for p in compile_tool.input_files(repo_root)}
    for directory, ext in sorted(opened):
        files = sorted((repo_root / "dataset" / directory).glob(f"*{ext}"))
        assert files, directory
        for path in files:
            assert path.relative_to(repo_root).as_posix() in pinned, path
