"""stretches.py RUN_DIR PHASE [N] — per thread (the N holding the most CPU), its stretches of CPU between voluntary
blocks: consecutive segments joined while the switch-out state is R (preempted, still runnable), ended by any other
state (common.runs_between_blocks). Rule B1's premise read on the real threads: a thread that runs a long stretch
without a voluntary block. For the op phase, the operation's windows (ops.jsonl) are read too: the longest stretch of
each thread inside each window.

python3 -I _dev/research/jioh/task-13.2-the-audit/model/foreground/stretches.py <run-dir> driven 12
"""
import collections
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C  # noqa: E402
import window_test as W  # noqa: E402

D, phase = sys.argv[1], sys.argv[2]
N = int(sys.argv[3]) if len(sys.argv) > 3 else 12
report = json.load(open(os.path.join(D, "report.json")))
segments, wakes, (t0, t1), tree, roles = C.load_phase(D, phase, report.get("rx") if phase == "op" else None)
lab = W.labels(D, phase, roles)
if any(r.state for r in segments):
    st = C.runs_between_blocks(segments)
    basis = "switch-out state (9.5 D39)"
else:   # no state recorded: a stretch is a wake's run, resumes after preemption folded in (9.5 D21)
    st = {}
    for r in wakes:
        st.setdefault(r.tid, []).append((r.t_in, r.t_end, r.run))
    basis = "wakeup rows (9.5 D21), no state recorded"
cpu = collections.Counter()
info = {}
for r in segments:
    cpu[r.tid] += r.run
    info.setdefault(r.tid, (r.comm, r.pid))
out = {"run_dir": os.path.relpath(D, C.ROOT), "phase": phase, "state_rows": round(sum(1 for r in segments if r.state) / max(len(segments), 1), 4), "basis": basis,
       "threads": []}
for tid, c in cpu.most_common(N):
    comm, pid = info[tid]
    v = [x[2] for x in st.get(tid, [])]
    longest = max(st.get(tid, []), key=lambda x: x[2]) if v else None
    out["threads"].append({"tid": tid, "pid": pid, "proc": lab.get(pid, roles.get(pid, "main")), "comm": comm,
                           "main_thread": tid == pid, "cpu_s": round(c / 1000, 3), "stretches": len(v),
                           "p50_ms": C.pct(v, .5), "p99_ms": C.pct(v, .99), "max_ms": round(max(v), 3) if v else None,
                           "n_ge_100ms": sum(1 for x in v if x >= 100),
                           "longest_wall_ms": round((longest[1] - longest[0]) * 1000, 3) if longest else None})
if phase == "op" and os.path.exists(os.path.join(D, "ops.jsonl")):
    ops = [json.loads(l) for l in open(os.path.join(D, "ops.jsonl")) if l.strip()]
    wins = [(o["trigger_us"] / 1e6, o["done_us"] / 1e6) for o in ops if o.get("rc") == 0 and o.get("trigger_us") and o.get("done_us")]
    per = collections.defaultdict(list)
    for tid, v in st.items():
        for a, b, c in v:
            for wa, wb in wins:
                if wa <= a < wb:
                    per[(info[tid][0], info[tid][1] == tid, lab.get(info[tid][1], roles.get(info[tid][1], "main")))].append(c)
    out["op_windows"] = len(wins)
    out["op_stretches"] = [{"comm": k[0], "main_thread": k[1], "proc": k[2], "n": len(v), "p50_ms": C.pct(v, .5),
                            "p99_ms": C.pct(v, .99), "max_ms": round(max(v), 3), "n_ge_100ms": sum(1 for x in v if x >= 100)}
                           for k, v in sorted(per.items(), key=lambda kv: -sum(kv[1]))[:N]]
print(json.dumps(out, indent=1))
