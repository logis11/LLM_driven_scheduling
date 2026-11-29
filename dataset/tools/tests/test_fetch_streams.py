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
