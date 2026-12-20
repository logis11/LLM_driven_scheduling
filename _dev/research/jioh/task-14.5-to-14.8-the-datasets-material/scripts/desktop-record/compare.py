#!/usr/bin/env python3
"""Compare a program's subtree in the desktop record with its measurement
record (spec decision 4): the processes' names, the tree's form, the nice
values and the policies.

    compare.py CENSUS.zip DESKTOP.json ROOT_REGEX [--meas-root REGEX]

CENSUS.zip is a 9.11 class-census artifact (release meas-ci-probes-2026-10-07b),
its classes.tsv one row per thread when first seen and on each change (pid,
tid, ppid, proc_comm, comm, policy, rt_priority, nice, cmdline cut at 200).
DESKTOP.json is a desktop-record snapshot. ROOT_REGEX, searched in
"name cmdline", picks the program's first process: a matching process whose
parent does not match; --meas-root overrides it for the measurement side.

For each side, the union of every subtree so rooted (the measurement job may
start the program more than once):
  - processes by name, with counts
  - the tree's form as parent-name -> child-name edges
  - each process name's own (nice, policy) values, from its main thread
  - threads whose (nice, policy) differ from their process's, by thread name
A thread's values in the census are its first-seen row; later change rows are
listed apart. Names are compared as the kernel reports them (comm, 15 chars).
"""
import csv, io, json, re, sys, zipfile
from collections import Counter, defaultdict

POL = {"0": "normal", "1": "fifo", "2": "rr", "3": "batch", "5": "idle", "6": "deadline"}


def subtrees(procs, parent, root_re):
    """procs: pid -> dict(name, cmd); parent: pid -> ppid. Returns the pids of every subtree."""
    hit = lambda p: bool(root_re.search(procs[p]["name"] + " " + procs[p]["cmd"]))
    kids = defaultdict(list)
    for p, pp in parent.items():
        kids[pp].append(p)
    roots = [p for p in procs if hit(p) and not (parent.get(p) in procs and hit(parent[p]))]
    seen = set()
    for r in roots:
        stack = [r]
        while stack:
            x = stack.pop()
            if x in seen:
                continue
            seen.add(x)
            stack += kids.get(x, [])
    return roots, seen


def summarise(procs, parent, threads, pids):
    names = Counter(procs[p]["name"] for p in pids)
    edges = Counter((procs[parent[p]]["name"], procs[p]["name"]) for p in pids if parent.get(p) in pids)
    own = defaultdict(set)
    odd = defaultdict(set)
    for p in pids:
        own[procs[p]["name"]].add(procs[p]["vals"])
        for tname, vals in threads.get(p, []):
            if vals != procs[p]["vals"]:
                odd[(procs[p]["name"], tname)].add(vals)
    return names, edges, own, odd


def from_census(path):
    with zipfile.ZipFile(path) as z:
        rows = list(csv.DictReader(io.TextIOWrapper(z.open("classes.tsv"), encoding="utf-8"), delimiter="\t"))
    procs, parent, threads, changes = {}, {}, defaultdict(list), []
    for r in rows:
        pid, tid = int(r["pid"]), int(r["tid"])
        vals = (int(r["nice"]), POL.get(r["policy"], r["policy"]))
        if r["event"] != "new":
            changes.append((pid, r["proc_comm"], r["comm"], vals, r["t_mono_s"]))
            continue
        if pid == tid and pid not in procs:
            procs[pid] = {"name": r["proc_comm"], "cmd": r["cmdline"], "vals": vals}
            parent[pid] = int(r["ppid"])
        threads[pid].append((r["comm"], vals))
    return procs, parent, threads, changes


def from_desktop(path):
    d = json.load(open(path))
    procs, parent, threads = {}, {}, {}
    for p in d["processes"]:
        if p["kernel_thread"]:
            continue
        procs[p["pid"]] = {"name": p["name"], "cmd": " ".join(p["argv"]), "vals": (p["nice"], p["policy"])}
        parent[p["pid"]] = p["ppid"]
        threads[p["pid"]] = [(t["name"], (t["nice"], t["policy"])) for t in p["threads"]]
    return procs, parent, threads


def show(title, a, b, presence=False):
    """presence: counts are shown but only a key present on one side alone is marked;
    the measurement job may start the program several times, the desktop once."""
    print(f"-- {title}")
    keys = sorted(set(a) | set(b), key=str)
    for k in keys:
        same = (k in a) == (k in b) and (presence or a.get(k) == b.get(k))
        mark = "  " if same else "≠ "
        print(f"  {mark}{k}: meas {a.get(k, '—')}  desktop {b.get(k, '—')}")


def main():
    census, desktop, root = sys.argv[1], sys.argv[2], re.compile(sys.argv[3])
    mroot = re.compile(sys.argv[sys.argv.index("--meas-root") + 1]) if "--meas-root" in sys.argv else root
    mp, mpar, mth, mchg = from_census(census)
    dp, dpar, dth = from_desktop(desktop)
    mroots, mpids = subtrees(mp, mpar, mroot)
    droots, dpids = subtrees(dp, dpar, root)
    print(f"measurement: {len(mroots)} roots {[mp[r]['cmd'][:80] for r in mroots[:3]]}, {len(mpids)} processes")
    print(f"desktop:     {len(droots)} roots {[dp[r]['cmd'][:80] for r in droots[:3]]}, {len(dpids)} processes")
    mn, me, mo, modd = summarise(mp, mpar, mth, mpids)
    dn, de, do, dodd = summarise(dp, dpar, dth, dpids)
    show("process names (count; marked only where one side lacks it)", dict(mn), dict(dn), presence=True)
    show("tree form (parent -> child: count; marked only where one side lacks it)", dict(me), dict(de), presence=True)
    show("own values (nice, policy)", {k: sorted(v) for k, v in mo.items()}, {k: sorted(v) for k, v in do.items()})
    show("threads whose values differ from their process's", {k: sorted(v) for k, v in modd.items()}, {k: sorted(v) for k, v in dodd.items()})
    ch = [c for c in mchg if c[0] in mpids]
    if ch:
        print(f"-- measurement change rows within the subtree: {len(ch)}")
        for c in ch[:10]:
            print("   ", c)


if __name__ == "__main__":
    main()
