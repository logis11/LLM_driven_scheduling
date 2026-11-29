"""blocks.py RUN_DIR PHASE SERVING — the input-serving thread's sleeps and who ends them.

For each wake of the serving thread (SERVING as in window_test.py), the sleep it ends (from the end of its previous
wake to this schedule-in) and the waker (perf sched timehist -w), grouped by the waker's thread kind: which other
threads the serving thread waits on, how often, and for how long. A thread that waits on another for a reply shows
short sleeps ended by that thread; a frame clock shows sleeps ended at its period.

python3 -I _dev/research/jioh/task-13.2-the-audit/model/foreground/blocks.py <run-dir> driven role:renderer
"""
import collections
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C  # noqa: E402
import window_test as W  # noqa: E402

D, phase, serving = sys.argv[1], sys.argv[2], sys.argv[3]
segments, wakes, (t0, t1), tree, roles = C.load_phase(D, phase)
lab = W.labels(D, phase, roles)
wakers = C.load_wakers(D, phase, tree)
if serving == "x":
    xs = collections.Counter()
    for tid, evs in wakers.items():
        xs[tid] += sum(1 for e in evs if e[1] in ("Xvfb", "Xorg"))
    stid = xs.most_common(1)[0][0]
else:
    role = serving.split(":", 1)[1]
    cpu = collections.Counter()
    for r in segments:
        if roles.get(r.pid, "main") == role and r.tid == r.pid:
            cpu[r.tid] += r.run
    stid = cpu.most_common(1)[0][0]
spid = stid
gaps = collections.defaultdict(list)
prev = None
for r, w in C.attach_wakers(wakes, wakers):
    if r.tid != stid:
        continue
    if prev is not None:
        if w is None:
            k = "(no wakeup row)"
        elif w[3] not in tree:
            k = "timer" if w[1].startswith("swapper") else f"outside:{w[1]}"
        else:
            k = f"{lab.get(w[3], roles.get(w[3], 'main'))}:{'main' if w[2] == w[3] else w[1]}" + (" (same process)" if w[3] == spid else "")
        gaps[k].append((r.t_in - prev.t_end) * 1000)
    prev = r
out = {"run_dir": os.path.relpath(D, C.ROOT), "phase": phase, "serving_tid": stid,
       "sleeps_ended_by": {k: {"n": len(v), "sleep_ms_p10": C.pct(v, .1), "sleep_ms_p50": C.pct(v, .5), "sleep_ms_p90": C.pct(v, .9)}
                           for k, v in sorted(gaps.items(), key=lambda kv: -len(kv[1]))}}
print(json.dumps(out, indent=1))
