#!/usr/bin/env python3
"""Print the ancestor chain of the processes a pattern matches.

    chain.py SNAPSHOT.json PATTERN [--first]

PATTERN is a regular expression searched in "name argv". With --first only
the matched processes whose parent does not match are printed (the job's or
the program's first process). Each line of a chain: pid, name, nice, policy,
the command line, and the cgroup of the first process.
"""
import json, re, sys


def main():
    snap, pat = json.load(open(sys.argv[1])), re.compile(sys.argv[2])
    first = "--first" in sys.argv
    by = {p["pid"]: p for p in snap["processes"]}
    hit = lambda p: bool(pat.search(p["name"] + " " + " ".join(p["argv"])))
    for p in snap["processes"]:
        if not hit(p) or (first and p["ppid"] in by and hit(by[p["ppid"]])):
            continue
        chain, x = [], p
        while x:
            chain.append(x)
            x = by.get(x["ppid"])
        print(f"== {p['pid']} {p['name']}  cgroup {p['cgroup'].split('::')[-1]}")
        for q in reversed(chain):
            print(f"   {q['pid']:>6} {q['name']:<16} nice={q['nice']:<3} {q['policy']:<6} {' '.join(q['argv'])[:160]}")


if __name__ == "__main__":
    main()
