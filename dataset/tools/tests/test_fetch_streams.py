"""The per-thread streams' registry and fetch (13.3 spec, decision 13): each asset verified against its SHA-256."""

import pytest

import fetch_streams as fs


def _folded(tmp_path):
    d = tmp_path / "folded"
    d.mkdir()
    (d / "threads-code-editor-r01.json.gz").write_bytes(b"one")
    (d / "threads-code-editor-r02.json.gz").write_bytes(b"two")
    (d / "threads-other-r01.json.gz").write_bytes(b"not this entry")
    return d


def test_an_entry_is_registered_with_each_stream_s_hash_and_round_trips(tmp_path):
    entries = fs.register({}, "code-editor", str(_folded(tmp_path)), "threads-code-editor-x", "o/r",
                          "meas-ci:interactive:2026-09-25")
    a = entries["code-editor"]["assets"]
    assert [x["name"] for x in a] == ["threads-code-editor-r01.json.gz", "threads-code-editor-r02.json.gz"]
    assert a[0]["sha256"] == fs.sha256(str(tmp_path / "folded" / a[0]["name"])) and a[0]["bytes"] == 3
    fs.write(entries, str(tmp_path / "reg.yaml"))
    assert fs.load(str(tmp_path / "reg.yaml")) == entries


def test_a_stream_is_fetched_verified_kept_and_a_differing_one_refused(tmp_path):
    folded = _folded(tmp_path)
    entries = fs.register({}, "code-editor", str(folded), "t", "o/r", "c")
    cache = str(tmp_path / "cache")
    assert {s for _, s in fs.fetch(entries, source=str(folded), cache=cache)} == {"fetched"}
    assert {s for _, s in fs.fetch(entries, source=str(folded), cache=cache)} == {"kept"}
    (tmp_path / "cache" / "threads-code-editor-r02.json.gz").write_bytes(b"changed")
    assert dict(fs.fetch(entries, cache=cache, check=True))["threads-code-editor-r02.json.gz"] == "differs"
    (folded / "threads-code-editor-r02.json.gz").write_bytes(b"changed")
    with pytest.raises(SystemExit):
        fs.fetch(entries, source=str(folded), cache=cache)
    assert not (tmp_path / "cache" / "threads-code-editor-r02.json.gz").exists()


def test_an_entry_s_lasting_processes_are_those_its_steady_phases_list(tmp_path):
    """13.3 D41: the processes the steady phases' snapshots list, not a launch's, an operation's or a job's."""
    import gzip
    import json
    d = tmp_path / "folded"
    d.mkdir()
    proc = lambda kind, rank: {"pid": rank, "kind": kind, "rank": rank, "comm": kind}
    doc = {"repeat": 1, "phases": {
        "idle": {"span_us": 10, "procs": [proc("main", 0), proc("zygote", 0)], "threads": []},
        "op": {"span_us": 10, "procs": [proc("main", 0), proc("render", 0)], "threads": []}}}
    launch = {"repeat": 1, "phases": {"launch": {"span_us": 10, "procs": [proc("main", 0), proc("sh", 0)], "threads": []}}}
    for name, body in (("threads-e-r01.json.gz", doc), ("threads-e-launch-r01.json.gz", launch)):
        with gzip.open(d / name, "wt") as f:
            json.dump(body, f)
    entries = fs.register({}, "e", str(d), "t", "o/r", "c")
    assert entries["e"]["lasting"] == [["main", 0], ["zygote", 0]]


def test_a_process_of_the_print_alone_is_no_lasting_one(tmp_path):
    """14.9 spec, decision 12: where an editor's own states are recorded beside the phases a job prints in it, a
    process those alone list is none of its lasting ones; an entry whose one phase is `play` keeps its."""
    import gzip
    import json

    import fetch_streams

    def write(entry, n, phases):
        doc = {"repeat": n, "phases": {k: {"span_us": 1, "threads": [], "procs": [{"kind": p, "rank": 0} for p in procs]}
                                       for k, procs in phases.items()}}
        with gzip.open(tmp_path / f"threads-{entry}-r{n:02d}.json.gz", "wt") as f:
            json.dump(doc, f)
    write("ed", 1, {"idle": ["main"], "play": ["main", "script"]})
    write("ed", 2, {"driven": ["main", "tab"], "driven-build": ["main", "script"]})
    write("mpv", 1, {"play": ["mpv"]})
    entries = {}
    for entry in ("ed", "mpv"):
        fetch_streams.register(entries, entry, str(tmp_path), "r", "o/r", "s")
    assert entries["ed"]["lasting"] == [["main", 0], ["tab", 0]] and entries["mpv"]["lasting"] == [["mpv", 0]]
