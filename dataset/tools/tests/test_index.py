"""The index of the files (index.py): what the rule says each file holds."""

import collections
import importlib
import json

index_tool = importlib.import_module("index")

# 14.9 spec, decision 15: the situations of each shape, with an application in front and without
SHAPES = {("none", True): 8, ("waited", True): 112, ("waited", False): 7, ("put off", True): 48, ("put off", False): 6,
          ("waited + put off", True): 1056, ("waited + put off", False): 65, ("waited + waited", True): 1296,
          ("waited + waited", False): 40, ("put off + put off", True): 152, ("put off + put off", False): 19}


def test_the_committed_index_is_the_one_the_rule_gives(repo_root):
    assert index_tool.INDEX.read_bytes() == index_tool.index_bytes(index_tool.index(repo_root))


def test_the_index_names_every_file_the_manifest_pins(repo_root):
    files = json.loads(index_tool.INDEX.read_text())["files"]
    pinned = json.loads((repo_root / "dataset" / "build.manifest.json").read_text())["artifacts"]
    assert {f"shapes-single/{r['id']}.workload.json" for r in files} == set(pinned)
    assert len(files) == len(pinned) == len({r["id"] for r in files})


def test_the_shapes_hold_the_situations_the_spec_counts():
    files = json.loads(index_tool.INDEX.read_text())["files"]
    for level in ("alone", "open"):
        counted = collections.Counter((r["shape"]["jobs"], r["shape"]["front"]) for r in files if r["level"] == level)
        assert counted == SHAPES


def test_a_record_s_parts_agree():
    for r in json.loads(index_tool.INDEX.read_text())["files"]:
        assert r["id"] == f"{r['situation']}--{r['level']}"
        assert r["shape"]["front"] == (r["front"] is not None)
        labels = sorted(("waited" if j["label"] == "waited for" else "put off") for j in r["jobs"])[::-1]
        assert r["shape"]["jobs"] == (" + ".join(labels) or "none")
        open_now = {a["application"] for a in r["behind"]} | ({r["front"]["application"]} if r["front"] else set())
        for job in r["jobs"]:
            assert job["host"] is None or job["host"] in open_now     # a job started in an application has it open
            assert job["tasks"] == job["start"]
        if r["front"]:
            assert r["front"]["driven"] in ("keys", "pointer", "plays")
            assert (r["front"]["use"] == "plays") == (r["front"]["driven"] == "plays")
            assert r["front"]["needs"] is None or r["front"]["needs"] in open_now
        if r["level"] == "alone":                                     # nothing open but what the situation needs
            needed = {j["host"] for j in r["jobs"]} | {(r["front"] or {}).get("needs")}
            assert {a["application"] for a in r["behind"]} <= needed
