"""lindley.py RUN_DIR PHASE [--idle-from S] — what the merged program would make each replayed input wait, alone on
a CPU, on the repeat's own inputs and runs.

The archetype's program is `WAIT input`, then `RUN` one input_run (9.5 D9, D13, D14): an input is served when the
previous input's run has ended. With each input's run taken as the repeat's own window-rule value (the tree's CPU from
s_i to s_{i+1}, less the idle phase's rate, bounded at zero) and nothing else on the CPU, the wait of input i+1 is
Lindley's recursion W_{i+1} = max(0, W_i + run_i − gap_i). Printed beside it: the share of inputs that would wait at
all, and the wait's quantiles. Timer components are left out (they would add to the wait), so this is a lower bound
of the merged model's queueing behind its own work.
"""
import bisect
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C  # noqa: E402

D, phase = sys.argv[1], sys.argv[2]
skip = float(sys.argv[sys.argv.index("--idle-from") + 1]) if "--idle-from" in sys.argv else 0.0
segments, wakes, (t0, t1), tree, roles = C.load_phase(D, phase)
iseg, _, (a, b), _, _ = C.load_phase(D, "idle")
a += skip
idle = sum(r.run for r in iseg if r.t_in >= a) / ((b - a) * 1000)
sent = [json.loads(l) for l in open(os.path.join(D, "replay.jsonl")) if l.strip()]
s = [e["sent_us"] / 1e6 for e in sent if t0 <= e["sent_us"] / 1e6 <= t1]
seg_t = [r.t_in for r in segments]
runs = []
for i in range(len(s) - 1):
    x, y = bisect.bisect_left(seg_t, s[i]), bisect.bisect_left(seg_t, s[i + 1])
    T = sum(r.run for r in segments[x:y])
    runs.append(max(0.0, T - idle * (s[i + 1] - s[i]) * 1000))
W = [0.0]
for i in range(len(runs) - 1):
    gap = (s[i + 1] - s[i]) * 1000
    W.append(max(0.0, W[-1] + runs[i] - gap))
pos = [w for w in W if w > 0]
print(json.dumps({"run_dir": os.path.relpath(D, C.ROOT), "inputs": len(W), "idle_rate": idle,
                  "run_p50_ms": C.pct(runs, .5),
                  "share_waiting": round(len(pos) / len(W), 4),
                  "wait_ms": {"p50": C.pct(W, .5), "p90": C.pct(W, .9), "p99": C.pct(W, .99), "max": max(W)}}, indent=1))
