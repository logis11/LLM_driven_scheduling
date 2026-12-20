#!/usr/bin/env python3
"""The processes of a measurement run, read from its taskstats record.

taskstats writes one row per task as it exits: its tid (`pid`), `ppid`,
`tgid`, `comm`, `nice` and `sched` (the policy). A process is a tgid; its name
is its main thread's comm (tid == tgid), its parent the main thread's ppid. A
task that had not exited when the listener stopped has no row, and a process
whose main thread has no row is shown by its other threads' tgid alone.

Usage: meas-procs.py TASKSTATS.tsv
Prints one line per process: tgid, ppid, name, the threads' count, and each
distinct (comm, nice, policy) among its threads.
"""
import collections
import sys

POL = {"0": "normal", "1": "fifo", "2": "rr", "3": "batch", "5": "idle", "6": "deadline"}


def read(path):
    rows = []
    with open(path) as f:
        head = None
        for line in f:
            if line.startswith("#"):
                continue
            cols = line.rstrip("\n").split("\t")
            if head is None:
                head = cols
                continue
            r = dict(zip(head, cols))
            if r.get("type") != "pid":
                continue
            rows.append(r)
    return rows


def processes(rows):
    procs = collections.OrderedDict()
    for r in rows:
        p = procs.setdefault(r["tgid"], {"tgid": r["tgid"], "ppid": None, "name": None, "threads": []})
        p["threads"].append(r)
        if r["pid"] == r["tgid"]:
            p["ppid"] = r["ppid"]
            p["name"] = r["comm"]
    return procs


def main():
    procs = processes(read(sys.argv[1]))
    for p in procs.values():
        vals = sorted({(t["comm"], t["nice"], POL.get(t["sched"], t["sched"])) for t in p["threads"]})
        main_vals = [(t["nice"], POL.get(t["sched"], t["sched"])) for t in p["threads"] if t["pid"] == p["tgid"]]
        print(f'{p["tgid"]:>7} ppid={p["ppid"] or "?":>7} {p["name"] or "?":<16} '
              f'threads={len(p["threads"]):<3} main={main_vals[0] if main_vals else "?"} '
              f'values={sorted({(v[1], v[2]) for v in vals})}')


if __name__ == "__main__":
    main()
