"""inventory.py RUN_DIR PHASE — one phase of one repeat, per process and per thread: the CPU each holds, the share of
the tree's CPU, its wakes, and who wakes it (the waker's comm, process role and whether it is in the tree); which
threads the X server wakes (input delivery, method §4); whether the rows carry the switch-out state (9.5 D39).

python3 -I _dev/research/jioh/task-13.2-the-audit/model/foreground/inventory.py <run-dir> driven
"""
import collections
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C  # noqa: E402

D, phase = sys.argv[1], sys.argv[2]
report = json.load(open(os.path.join(D, "report.json")))
rx = report.get("rx") if phase == "op" else None
segments, wakes, (t0, t1), tree, roles = C.load_phase(D, phase, rx)
procs = C.snap_procs(D, phase)
total = sum(r.run for r in segments)
span = t1 - t0
print(f"{report.get('app')} r{report.get('repeat')} {phase}: span {span:.1f} s, tree CPU {total/1000:.2f} s "
      f"({total/1000/span:.4f} of one CPU), {len(segments)} segments, {len(wakes)} wakes; "
      f"rows with a switch-out state {sum(1 for r in segments if r.state)/max(len(segments),1):.3f}")

by_pid = collections.defaultdict(float)
for r in segments:
    by_pid[r.pid] += r.run
print("-- per process")
for pid, run in sorted(by_pid.items(), key=lambda kv: -kv[1]):
    comm, cmd = procs.get(pid, ("?", ""))
    print(f"  pid {pid:6d} role {roles.get(pid, 'main'):10s} cpu {run/1000:8.3f} s {run/total:6.3f}  {comm} | {cmd[:110]}")

by_tid = collections.defaultdict(lambda: [0.0, 0, None, None])
for r in segments:
    c = by_tid[r.tid]; c[0] += r.run; c[2] = r.comm; c[3] = r.pid
for r in wakes:
    by_tid[r.tid][1] += 1
wakers = C.load_wakers(D, phase, tree)
who = collections.defaultdict(collections.Counter)
for r, w in C.attach_wakers(wakes, wakers):
    if w is None:
        who[r.tid]["(no wakeup row)"] += 1
    else:
        wt = "tree" if w[3] in tree else "out"
        lab = f"{w[1]}[{'main' if w[2]==w[3] else 'thr'}:{roles.get(w[3], '-') if w[3] in tree else wt}#{w[3] if w[3] in tree else ''}]"
        who[r.tid][lab] += 1
print("-- per thread (top 25 by CPU)")
for tid, (run, n, comm, pid) in sorted(by_tid.items(), key=lambda kv: -kv[1][0])[:25]:
    main = "main" if tid == pid else "thr"
    top = ", ".join(f"{k} {v}" for k, v in who[tid].most_common(4))
    print(f"  tid {tid:6d} pid {pid:6d} {roles.get(pid,'main'):9s} {comm:18s} {main:4s} cpu {run/1000:8.3f} s {run/total:6.3f} "
          f"wakes {n:6d}  woken by: {top}")

xs = collections.Counter()
for tid, evs in wakers.items():
    for t, wcomm, wtid, wpid in evs:
        if wcomm in ("Xvfb", "Xorg"):
            xs[(tid, by_tid[tid][2], by_tid[tid][3])] += 1
print("-- threads the X server wakes")
for (tid, comm, pid), n in xs.most_common(10):
    print(f"  tid {tid} pid {pid} {roles.get(pid,'main')} {comm} {'main' if tid==pid else 'thr'}: {n}")
