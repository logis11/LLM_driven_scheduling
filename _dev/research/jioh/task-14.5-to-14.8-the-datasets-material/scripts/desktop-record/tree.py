#!/usr/bin/env python3
"""Print a snapshot's user-space process tree.

    tree.py SNAPSHOT.json [--argv] [--threads]

Kernel threads (no command line) are left out, as the table leaves them out.
The recorder's own processes — every sshd (openssh-server was installed for
the recording) and everything under them, the sudo/python3 that took the
snapshot among them — are marked [recorder]. A process whose own nice or policy differs from its
parent's is shown with its values.
"""
import json, sys


def recorder_pids(procs):
    by_pid = {p["pid"]: p for p in procs}
    kids = {}
    for p in procs:
        kids.setdefault(p["ppid"], []).append(p["pid"])
    marked = set()
    for p in procs:
        parent = by_pid.get(p["ppid"])
        # every sshd (the listener exists only because openssh-server was
        # installed and a connection came) and everything under it
        if p["name"].startswith("sshd") and p["pid"] not in marked:
            stack = [p["pid"]]
            while stack:
                x = stack.pop()
                marked.add(x)
                stack += kids.get(x, [])
    return marked


def main():
    path = sys.argv[1]
    show_argv = "--argv" in sys.argv
    show_threads = "--threads" in sys.argv
    d = json.load(open(path))
    procs = [p for p in d["processes"] if not p["kernel_thread"]]
    by_pid = {p["pid"]: p for p in d["processes"]}
    kids = {}
    for p in procs:
        kids.setdefault(p["ppid"], []).append(p)
    rec = recorder_pids(procs)

    def show(p, depth):
        parent = by_pid.get(p["ppid"])
        vals = ""
        if not parent or (p["nice"], p["policy"]) != (parent["nice"], parent["policy"]):
            vals = f" nice={p['nice']} policy={p['policy']}" + (f" rt={p['rt_priority']}" if p["rt_priority"] else "")
        tag = " [recorder]" if p["pid"] in rec else ""
        line = f"{'  ' * depth}{p['pid']} {p['name']}{vals}{tag}"
        if show_argv:
            line += "  :: " + " ".join(p["argv"])
        print(line)
        if show_threads:
            for t in p["threads"]:
                if (t["nice"], t["policy"]) != (p["nice"], p["policy"]):
                    print(f"{'  ' * depth}    thread {t['tid']} {t['name']} nice={t['nice']} policy={t['policy']} rt={t['rt_priority']}")
        for c in sorted(kids.get(p["pid"], []), key=lambda c: c["pid"]):
            show(c, depth + 1)

    for root in sorted((p for p in procs if p["ppid"] not in {q["pid"] for q in procs}), key=lambda p: p["pid"]):
        show(root, 0)
    n = len(procs)
    print(f"\n{n} processes with a command line; {len(rec)} the recorder's; {n - len(rec)} left")


if __name__ == "__main__":
    main()
