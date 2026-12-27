#!/usr/bin/env python3
"""VS Code while a build prints, compiled with the build typed in its built-in terminal (sub-task 14.8).

editor_build.py [seed ...]: per seed, a 300 s file of `code-editor-build-output` and the job `build-editor`. Checked: the
file's lint; the terminal's host listed once, the build's shell under it; the editor's compiled CPU against its drawn
repeat's over the same slice. Prints the editor's share of a CPU, its
joined `cpuUsage.sh` thread's part, and the repeat drawn.
"""
import collections
import pathlib
import sys
import tempfile

import yaml

R = pathlib.Path(__file__).resolve().parents[6]
sys.path.insert(0, str(R / "dataset" / "tools"))
from wlc import Library, Timeline, compile_timeline, threads  # noqa: E402
from wlc.linter import lint_canonical, load_schema  # noqa: E402

lib, schema = Library(R / "dataset" / "archetypes.yaml"), load_schema(R / "dataset" / "schema" / "workload.schema.json")
S, D = pathlib.Path(tempfile.mkdtemp()), 300
for seed in map(int, sys.argv[1:] or range(1, 5)):
    f = S / f"editor-build-{seed}.timeline.yaml"
    f.write_text(yaml.safe_dump({"meta": {"id": f"editor-build-{seed}", "seed": seed, "duration": f"{D}s", "demand": "calibration"},
        "focus": [{"task": "editor", "from": "0s", "to": f"{D}s"}],
        "tasks": [{"id": "editor", "name": "code", "archetype": "code-editor-build-output", "entry": "code", "arrive": "0s", "depart": f"{D}s"},
                  {"id": "build", "name": "make", "archetype": "build-orchestrator", "entry": "build-editor", "arrive": "1s",
                   "bind": {"parallelism_cap": 8, "spawn_count": 100, "child_name": "cc1"},
                   "source": {"parallelism_cap": "convention", "spawn_count": "convention"}}]}))
    c, rep = compile_timeline(Timeline(f, lib), lib, "single")
    err = lint_canonical(c, schema)
    P = {p["pid"]: p for p in c["processes"]}
    first = P[c["ground_truth"][0]["pid"]]
    chain, p = [], first
    while p and p["name"] != "gnome-shell":
        chain.append(p["name"] + ("(terminal's host)" if "NodeService" in p["cmdline"] else ""))
        p = P.get(p["ppid"])
    hosts = sum("NodeService" in p["cmdline"] for p in P.values())
    sl = next(iter(rep["replay"].values()))["slices"]
    want = 0
    for s in sl:
        ph = threads._load(s["asset"])["phases"][s["phase"]]
        want += sum(r[2] for t in ph["threads"] for r in t["runs"] if s["q"] <= r[0] < s["end"])
    ed = [e for e in c["events"] if e["op"] == "arrive" and str(e["id"]).startswith("editor.t")]
    cpu = {e["id"]: sum(o["us"] for o in e["program"] if o["op"] == "RUN") for e in ed}
    names = collections.Counter()
    for e in ed:
        names[e["name"]] += cpu[e["id"]]
    tot = sum(cpu.values())
    print(seed, "lint", len(err), err[:2], "| editor", f"{tot / D / 1e4:.2f} % of a CPU, cpuUsage.sh {names['cpuUsage.sh'] / D / 1e4:.2f} %",
          "| record's over the slice", f"{want / D / 1e4:.2f} %", "| repeats", [s["repeat"] for s in sl], "| NodeServices", hosts, "|", " < ".join(chain), c["ground_truth"][0]["label"])
