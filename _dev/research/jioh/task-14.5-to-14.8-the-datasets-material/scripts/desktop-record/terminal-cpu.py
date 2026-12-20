#!/usr/bin/env python3
"""The terminal's CPU time while a typed job runs (spec decision 9).

    terminal-cpu.py A.json B.json

A and B are two snapshots of one run, taken while the job ran. For the
terminal application (gnome-terminal-server) and for the editor (every
process of VS Code but the job's own subtree), the CPU its threads used
between A and B is printed, as seconds and as a share of one CPU over the wall
time between the snapshots. Threads alive in both snapshots only; a thread
that started or ended between them is not counted. The figure is of the
virtual machine and is no value of the dataset.
"""
import json, sys


def load(path):
    return json.load(open(path))


def cpu_by_tid(snap, pids):
    out = {}
    for p in snap["processes"]:
        if p["pid"] in pids:
            for t in p["threads"]:
                out[t["tid"]] = t["cpu_ticks"]
    return out


def subtree(snap, root):
    kids = {}
    for p in snap["processes"]:
        kids.setdefault(p["ppid"], []).append(p["pid"])
    seen, stack = set(), [root]
    while stack:
        x = stack.pop()
        seen.add(x)
        stack += kids.get(x, [])
    return seen


def main():
    a, b = load(sys.argv[1]), load(sys.argv[2])
    wall = b["uptime_s"] - a["uptime_s"]
    hz = a["clk_tck"]
    by = {p["pid"]: p for p in a["processes"]}
    term = [p["pid"] for p in a["processes"] if p["name"].startswith("gnome-terminal")]
    code = [p["pid"] for p in a["processes"] if p["exe"] and p["exe"].startswith("/usr/share/code/")]
    # the job's shell: an interactive bash whose parent is the terminal or a VS Code process
    shells = [p["pid"] for p in a["processes"] if p["name"] == "bash" and p["ppid"] in set(term) | set(code)]
    job = set().union(*(subtree(a, s) for s in shells)) if shells else set()
    for label, pids in (("terminal application", set(term)), ("editor", set(code) - job)):
        if not pids:
            continue
        ca, cb = cpu_by_tid(a, pids), cpu_by_tid(b, pids)
        used = sum(cb[t] - ca[t] for t in ca if t in cb) / hz
        print(f"{label}: {len(pids)} processes, {used:.2f} s CPU over {wall:.1f} s wall = {100 * used / wall:.2f} % of one CPU")
    print("job shells:", [(s, " ".join(by[s]["argv"])) for s in shells])


if __name__ == "__main__":
    main()
