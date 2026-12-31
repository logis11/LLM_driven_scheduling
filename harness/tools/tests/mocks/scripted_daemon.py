#!/usr/bin/env python3
"""The daemon with a hand-written answerer in place of the model: how the harness's tests fill a store
of answers without asking one (14.11 spec, decision 23).

It is `daemon/daemon.py` itself — the same snapshots, keys, checks, schedule and record — with the one
function that calls the API replaced. The answers are written by the rules below, from the names in
the snapshot alone, and vary with the number of the asking so that two askings of a file differ. Once a
store is filled, the daemon proper reads it with `--offline` and writes the same files.

No answer here is a model's, and nothing a run under it gives is a result.
"""

import json
import pathlib
import re
import sys

REPO = pathlib.Path(__file__).resolve().parents[4]
sys.path.insert(0, str(REPO / "daemon"))

import daemon  # noqa: E402
from conditions import llm as llm_condition  # noqa: E402

_LINE = re.compile(r"^\s*(\d+) (\S+) ")
GIVES_WAY = ("apt.systemd.dai", "unattended-upgr", "tracker-miner-f", "deja-dup", "snap", "snapd")
WAITED = ("apt", "dkms", "make", "python", "kdenlive_render", "melt-7", "HandBrakeCLI", "7z")


def _sample(argv) -> int:
    return int(argv[argv.index("--sample") + 1]) if "--sample" in argv else 0


def answerer(sample):
    def call(model, effort, system, prompt, schema):
        lines = [m.groups() for m in map(_LINE.match, prompt.split("\n")) if m]
        focus = prompt.rsplit("Focus: ", 1)[-1].split(" ")[0]
        way = [int(pid) for pid, name in lines if name in GIVES_WAY]
        waited = [int(pid) for pid, name in lines if name in WAITED]
        if sample % 2:                      # an odd asking reads the waited-for jobs as ones that can give way too
            way += waited
        took = 2_000_000 + 250_000 * (len(lines) % 5) + 400_000 * sample
        if "can_give_way" in schema["properties"]:
            answer = {"reading": "a desktop with work behind", "can_give_way": way}
        else:
            nice = [{"pid": pid, "nice": 10} for pid in way]
            if sample % 2 == 0:
                nice += [{"pid": pid, "nice": -5} for pid in waited]
            if focus.isdigit():
                nice.append({"pid": int(focus), "nice": -10})
            if sample == 2:                 # an asking with faults: a value out of range, a pid not of the snapshot
                nice += [{"pid": way[0], "nice": 25}] if way else []
                nice.append({"pid": 999999, "nice": 3})
            answer = {"reading": "a desktop with work behind", "nice": nice}
        return json.dumps(answer), "end_turn", {"input_tokens": len(prompt) // 4, "output_tokens": 50}, took
    return call


if __name__ == "__main__":
    llm_condition.call_anthropic = answerer(_sample(sys.argv))
    sys.exit(daemon.main())
