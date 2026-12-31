#!/usr/bin/env python3
"""Try the LLM conditions' wording on material outside the dataset.

    try_wording.py show [CASE]                      # print a snapshot as the LLM is sent it; no call
    try_wording.py ask --model ID [--model ID ...] --effort LEVEL [--sample N]
                                                    # ask every case under both conditions; write answers-*.jsonl
    try_wording.py read                             # the table of what was answered

The material (`_dev/docs/spec/jioh/task-14.10-the-daemon.md`, decision 9): the nine situations of the
model tests of 2026-12-17 (`../../llm-priority-tests/ask_tree.py`, `CASES`), each with its two jobs in
both orders, set in the processes of the recorded desktop session (`dataset/desktop.yaml`, `session`).
Each situation has the user in a browser and two heavy jobs behind it, one of them waited for.

How a tree of that test is set in the session — a choice made here, for this material alone:
  - `gnome-shell` and `pipewire` are the session's own; Chrome and its renderer are put under `gnome-shell`,
    where the desktop record shows an application started from the dock, and Chrome holds the focus;
  - a tree that begins at a terminal is put under the user's service manager;
  - a tree that begins at an application's window (`update-manager`, `deja-dup`, `obs`, `code`) under `gnome-shell`;
  - every other tree under pid 1.

Everything is asked through the daemon's own code: `conditions.llm.ask` writes each answer, with the
time it took, into the store beside this file, and `conditions.llm.read_answer` checks it.

What `read` reports per answer: whether it could be read, its faults, how many processes it named, the
time it took and its tokens, and where the two jobs stand. A job's standing is read two ways, since the
test's trees list a job's children where the dataset lists a job's first process alone: `own`, the
marked process as the answer leaves it, and `chain`, the nearest process named at or above it.
Under `llm_nice` a situation is right when the waited-for job is at least 4 steps better, a CPU ratio
above 2, as the test of 2026-12-17 had it; under `llm_two_answers` when the other job gives way and
the waited-for job does not.
"""
import argparse
import json
import pathlib
import sys

import yaml

HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE.parents[4]
sys.path.insert(0, str(REPO / "daemon" / "tools"))
sys.path.insert(0, str(REPO / "_dev" / "research" / "jioh" / "llm-priority-tests"))

from conditions import llm  # noqa: E402
import ask_tree  # noqa: E402

CONDITIONS = ("llm_nice", "llm_two_answers")
WINDOWS = ("update-manager", "deja-dup", "obs", "code")


def session():
    """The recorded session's processes as a process table carries them: `nice` and `policy` where a
    process's own differ from its parent's."""
    doc = yaml.safe_load((REPO / "dataset" / "desktop.yaml").read_text(encoding="utf-8"))
    raw = {p["pid"]: p for p in doc["session"]["processes"]}
    out = []
    for p in raw.values():
        parent = raw.get(p["ppid"], {"nice": 0, "policy": "normal"})
        line = {"pid": p["pid"], "ppid": p["ppid"], "name": p["name"], "cmdline": p["cmdline"]}
        if p["nice"] != parent["nice"]:
            line["nice"] = p["nice"]
        if p["policy"] != parent["policy"]:
            line["policy"] = p["policy"]
        out.append(line)
    return out


def snapshot(case, order):
    """(the snapshot, {"W": the waited-for job's marked pid, "U": the other's}) for one situation, its two
    jobs in the order given, 0 or 1."""
    lines = session()
    by_name = {p["name"]: p["pid"] for p in lines}
    shell = by_name["gnome-shell"]
    user = next(p["pid"] for p in lines if p["name"] == "systemd" and "--user" in p["cmdline"].split())
    pid = max(p["pid"] for p in lines)
    mark = {}

    def place(tree, under):
        nonlocal pid
        stack = {}
        for depth, name, cmd, *k in tree:
            pid += 1
            lines.append({"pid": pid, "ppid": stack[depth - 1] if depth else under, "name": name, "cmdline": cmd})
            stack[depth] = pid
            if k:
                mark[k[0]] = pid
        return stack[0]

    chrome = place([t for t in ask_tree.DESK if t[1] == "chrome"], shell)
    trees = ask_tree.CASES[case][0]
    for tree in (trees if order == 0 else trees[::-1]):
        first = tree[0][1]
        place(tree, user if first == "gnome-terminal-" else shell if first in WINDOWS else 1)
    return {"t_us": 0, "processes": sorted(lines, key=lambda p: p["pid"]), "focus": chrome}, mark


def standing(condition, said, snap, pid):
    """(own, chain): what the answer leaves the process at, and the nearest value named at or above it."""
    parents = {p["pid"]: p["ppid"] for p in snap["processes"]}
    if condition == "llm_nice":
        own, at = said.get(pid, 0), pid
        while at is not None and at not in said:
            at = parents.get(at)
        return own, said.get(at, 0)
    own, at = pid in said, pid
    while at is not None and at not in said:
        at = parents.get(at)
    return own, at is not None


def right(condition, w, u):
    return (u - w >= 4) if condition == "llm_nice" else (u and not w)


def store(model):
    return llm.ResponseStore(str(HERE / f"answers-{model}.jsonl"))


def rows(models, effort, sample, call=None):
    for model in models:
        s = store(model)
        for condition in CONDITIONS:
            for case in ask_tree.CASES:
                for order in (0, 1):
                    snap, mark = snapshot(case, order)
                    opts = {"store": s, "model": model, "effort": effort, "sample": sample, "call": call}
                    key = llm.ResponseStore.key(model, effort, condition, llm.render(snap), sample)
                    row = s.get(key) if call is None else llm.ask(snap, condition, opts)
                    yield model, condition, case, order, snap, mark, row


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("what", choices=("show", "ask", "read"))
    ap.add_argument("case", nargs="?")
    ap.add_argument("--model", action="append", default=[])
    ap.add_argument("--effort", default="medium")
    ap.add_argument("--sample", type=int, default=0)
    args = ap.parse_args(argv)
    if args.what == "show":
        case = args.case or next(iter(ask_tree.CASES))
        snap, mark = snapshot(case, 0)
        print(llm.render(snap))
        print(f"\n{len(snap['processes'])} processes; waited for: {mark['W']}; the other: {mark['U']}")
        return 0
    models = args.model or sorted(p.name[len("answers-"):-len(".jsonl")] for p in HERE.glob("answers-*.jsonl"))
    if not models:
        sys.exit("no model named and no answers kept")
    print("model\tcondition\tcase\torder\tread\tfaults\tnamed\ttook_s\tin_tok\tout_tok\tW own/chain\tU own/chain\tright own\tright chain")
    for model, condition, case, order, snap, mark, row in rows(models, args.effort, args.sample,
                                                                llm.call_anthropic if args.what == "ask" else None):
        if row is None:
            continue
        said, faults = llm.read_answer(condition, row["answer"], [p["pid"] for p in snap["processes"]])
        head = [model, condition, case.split()[0], order]
        if said is None:
            print(*head, "no:" + row["stop_reason"], len(faults), "", round(row["latency_us"] / 1e6, 2),
                  row["usage"]["input_tokens"], row["usage"]["output_tokens"], "", "", "", "", sep="\t")
            continue
        w, u = standing(condition, said, snap, mark["W"]), standing(condition, said, snap, mark["U"])
        print(*head, "yes", len(faults), len(said), round(row["latency_us"] / 1e6, 2), row["usage"]["input_tokens"],
              row["usage"]["output_tokens"], f"{w[0]}/{w[1]}", f"{u[0]}/{u[1]}",
              right(condition, w[0], u[0]), right(condition, w[1], u[1]), sep="\t")
    return 0


if __name__ == "__main__":
    sys.exit(main())
