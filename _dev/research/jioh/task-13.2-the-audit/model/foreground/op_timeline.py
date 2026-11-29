"""op_timeline.py RUN_DIR [--show K] — the operation phase of an application with an operation (GIMP's unsharp
mask, Kdenlive's preview render), read per operation window ([trigger, completion), ops.jsonl) as analyze.py's
`operation_windows` cuts it.

Per window: the CPU of each thread group (the application's main thread, its other threads by comm, each other
process by comm); the window's largest run (the wake the archetype carries as `largest_run`) — whose thread it is and
its offset from the trigger; the main thread's blocks inside the window (a gap between two of its wakes) and who woke
it out of each (the thread it waited on); every wake of another group inside the window — its scheduling delay, and
whether the main thread or the largest run's thread was in a run at that wake's time (the other group served while
that work was in progress, not after it).

A wake is a segment preceded by a wakeup row, resumes after preemption folded in (9.5 D21, analyze.py merge_resumes),
so a wake's run is its CPU until it next sleeps; this campaign's rows carry no switch-out state (9.5 D39 began
later), so "until it next sleeps" is read from the wakeup rows alone.
"""
import bisect
import collections
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C  # noqa: E402

D = sys.argv[1]
show = int(sys.argv[sys.argv.index("--show") + 1]) if "--show" in sys.argv else 0
report = json.load(open(os.path.join(D, "report.json")))
segments, wakes, (t0, t1), tree, roles = C.load_phase(D, "op", report.get("rx"))
wakers = C.load_wakers(D, "op", tree)
aw = C.attach_wakers(wakes, wakers)
main_pid = max(collections.Counter(r.pid for r in segments if r.tid == r.pid).items(), key=lambda kv: 0)[0]
# the application's main process: the snapshot's first non-harness process of the appdef's command
procs = C.snap_procs(D, "op")
app = report.get("app")
cands = [pid for pid, (comm, cmd) in procs.items() if comm.startswith(app[:6])]
main_pid = min(cands) if cands else main_pid


def group(r):
    if r.pid == main_pid:
        return "MAIN" if r.tid == r.pid else f"main-process:{r.comm}"
    return f"other-process:{r.comm}"


ops = [json.loads(l) for l in open(os.path.join(D, "ops.jsonl")) if l.strip()]
wins = sorted((o["trigger_us"] / 1e6, o["done_us"] / 1e6) for o in ops if o.get("rc") == 0 and o.get("trigger_us") and o.get("done_us"))
tins = [r.t_in for r, _ in aw]
main_wakes = [r for r, _ in aw if r.tid == main_pid]
mw_tin = [r.t_in for r in main_wakes]

cpu_tot = collections.Counter()
largest_by = collections.Counter()
largest_off, largest_run = [], []
blocks_wokenby = collections.Counter()
block_ms = collections.defaultdict(list)
other = collections.defaultdict(lambda: {"wakes": 0, "delay_ms": [], "during_main_run": 0, "during_largest": 0, "cpu": 0.0})
dur = []
examples = []
# the reverse: each MAIN wake inside a window, its scheduling delay, and whether another group's thread was in a run
# (a wake in progress) at the MAIN wake's wakeup — the main thread served while that work was in progress
by_tid_wakes = collections.defaultdict(list)
for r, _ in aw:
    by_tid_wakes[r.tid].append(r)
bt_tin = {tid: [r.t_in for r in v] for tid, v in by_tid_wakes.items()}


seg_by_tid = collections.defaultdict(list)
for r in segments:
    seg_by_tid[r.tid].append(r.t_in)


def interleaved(tid, t_wake, t_in):
    """Strict reading: tid's wake in progress at t_wake (begun before it, its wall span under 2 s, so a wake that
    absorbed resumes across lost wakeup rows cannot count) has a segment after t_in — that thread's work went on after
    the main thread was served."""
    v = bt_tin[tid]
    k = bisect.bisect_right(v, t_wake) - 1
    if k < 0:
        return False
    W = by_tid_wakes[tid][k]
    if not (W.t_end > t_wake and W.t_end - W.t_in < 2.0):
        return False
    sv = seg_by_tid[tid]
    j = bisect.bisect_right(sv, t_in)
    return j < len(sv) and sv[j] <= W.t_end


def in_run(tid, t):
    v = bt_tin[tid]
    k = bisect.bisect_right(v, t) - 1
    return k >= 0 and by_tid_wakes[tid][k].t_end > t


main_in_win = {"strict": collections.Counter(), "wakes": 0, "delay_ms": [], "while_other_in_run": collections.Counter(), "delay_ms_while_other": collections.defaultdict(list)}
for wi, (a, b) in enumerate(wins):
    dur.append((b - a) * 1000)
    lo, hi = bisect.bisect_left(tins, a), bisect.bisect_left(tins, b)
    inside = aw[lo:hi]
    if not inside:
        continue
    for r, _ in inside:
        cpu_tot[group(r)] += r.run
    big = max(inside, key=lambda x: x[0].run)[0]
    largest_by[group(big)] += 1
    largest_off.append((big.t_in - a) * 1000); largest_run.append(big.run)
    # main thread's blocks inside the window
    ms = [r for r, w in inside if r.tid == main_pid]
    for (p, _), (q, w) in zip([(x, None) for x in ms], [(y, z) for y, z in inside if y.tid == main_pid][1:]):
        gap = (q.t_in - p.t_end) * 1000
        lab = "(none)" if w is None else (("MAIN" if w[2] == main_pid else (f"main-process:{w[1]}" if w[3] == main_pid else
               (f"other-process:{w[1]}" if w[3] in tree else f"outside:{w[1]}"))))
        blocks_wokenby[lab] += 1
        block_ms[lab].append(gap)
    tids_in = {(r.tid, group(r)) for r, _ in inside if group(r) != "MAIN"}
    for r, w in inside:
        if group(r) != "MAIN":
            continue
        main_in_win["wakes"] += 1
        main_in_win["delay_ms"].append((r.t_in - r.t_wake) * 1000)
        gs = {g for tid, g in tids_in if in_run(tid, r.t_wake)}
        for g in {g for tid, g in tids_in if interleaved(tid, r.t_wake, r.t_in)}:
            main_in_win["strict"][g] += 1
        for g in gs:
            main_in_win["while_other_in_run"][g] += 1
            main_in_win["delay_ms_while_other"][g].append((r.t_in - r.t_wake) * 1000)
    for r, w in inside:
        g = group(r)
        if g == "MAIN":
            continue
        o = other[g]
        o["wakes"] += 1; o["cpu"] += r.run
        o["delay_ms"].append((r.t_in - r.t_wake) * 1000)
        k = bisect.bisect_right(mw_tin, r.t_wake) - 1
        if k >= 0 and main_wakes[k].t_end > r.t_wake:
            o["during_main_run"] += 1
        if big.t_in <= r.t_wake < big.t_end and r.tid != big.tid:
            o["during_largest"] += 1
    if wi < show:
        ex = []
        for r, w in inside:
            if r.run >= 1.0 or r.tid != main_pid:
                ex.append(f"{(r.t_in-a)*1000:9.1f} {group(r):28s} tid {r.tid} run {r.run:9.3f} delay {(r.t_in-r.t_wake)*1000:7.3f} by {w[1] if w else '-'}")
        examples.append({"window": wi, "duration_ms": round((b - a) * 1000, 1), "rows": ex[:60]})
tot = sum(cpu_tot.values())
res = {"app": app, "repeat": report.get("repeat"), "run_dir": os.path.relpath(D, C.ROOT), "main_pid": main_pid,
       "windows": len(wins), "duration_ms_p50": C.pct(dur, .5),
       "cpu_share_inside_windows": {g: round(v / tot, 4) for g, v in cpu_tot.most_common()},
       "largest_run_thread": dict(largest_by), "largest_run_ms_p50": C.pct(largest_run, .5),
       "largest_run_offset_ms_p50": C.pct(largest_off, .5),
       "main_blocks_inside_windows_woken_by": {k: {"n": v, "gap_ms_p50": C.pct(block_ms[k], .5), "gap_ms_max": round(max(block_ms[k]), 3)}
                                              for k, v in blocks_wokenby.most_common()},
       "other_groups_inside_windows": {g: {"wakes": o["wakes"], "cpu_ms": round(o["cpu"], 1),
                                           "sched_delay_ms_p50": C.pct(o["delay_ms"], .5), "sched_delay_ms_p99": C.pct(o["delay_ms"], .99),
                                           "woken_while_main_in_a_run": o["during_main_run"],
                                           "woken_inside_the_largest_run": o["during_largest"]}
                                       for g, o in sorted(other.items(), key=lambda kv: -kv[1]["cpu"])},
       "main_wakes_inside_windows": {"wakes": main_in_win["wakes"], "sched_delay_ms_p50": C.pct(main_in_win["delay_ms"], .5),
                                     "sched_delay_ms_p99": C.pct(main_in_win["delay_ms"], .99),
                                     "served_while_other_work_went_on_after_strict": dict(main_in_win["strict"].most_common()),
                                     "woken_while_other_in_a_run": {g: {"n": n, "sched_delay_ms_p50": C.pct(main_in_win["delay_ms_while_other"][g], .5),
                                                                        "sched_delay_ms_p99": C.pct(main_in_win["delay_ms_while_other"][g], .99)}
                                                                    for g, n in main_in_win["while_other_in_run"].most_common()}},
       "examples": examples}
print(json.dumps(res, indent=1))
