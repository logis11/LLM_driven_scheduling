"""chain.py RUN_DIR PHASE SERVING [--json OUT] — each replayed input's wakeup chain, and the input-serving thread's
service of it, on one repeat of a typing archetype.

The chain of input i: its seed is the first wake of the thread the X server wakes most (the delivering thread), woken
by the X server at or after s_i and before s_{i+1}; a later wake (before s_{i+1}) joins the chain when its waker is a
thread of the tree whose wake in progress at the wakeup event's time is in the chain (who wakes whom, `perf sched
timehist -w`). Timer-woken and outside-woken wakes start no chain. The input's service is the first wake of the
input-serving thread (SERVING as in window_test.py) in its chain.

Per input: the chain's CPU by group (the wakes' runs, resumes after preemption folded in, 9.5 D21) beside the
window's whole-tree CPU (9.5 D13); the service's latency from s_i; and, for each group outside the serving thread,
whether one of its stretches of CPU between voluntary blocks was in progress at s_i and still in progress when the
service began (the serving thread served the input inside that work).
"""
import bisect
import collections
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C  # noqa: E402
import window_test as W  # noqa: E402


def main():
    D, phase, serving = sys.argv[1], sys.argv[2], sys.argv[3]
    jout = sys.argv[sys.argv.index("--json") + 1] if "--json" in sys.argv else None
    report = json.load(open(os.path.join(D, "report.json")))
    segments, wakes, (t0, t1), tree, roles = C.load_phase(D, phase)
    lab = W.labels(D, phase, roles)
    wakers = C.load_wakers(D, phase, tree)
    xs = collections.Counter()
    for tid, evs in wakers.items():
        xs[tid] += sum(1 for e in evs if e[1] in ("Xvfb", "Xorg"))
    xtid = xs.most_common(1)[0][0]
    if "--deliver" in sys.argv:   # the delivering thread named: the main thread of that role the X server wakes most
        drole = sys.argv[sys.argv.index("--deliver") + 1].split(":", 1)[1]
        mains = {r.tid for r in segments if r.tid == r.pid and roles.get(r.pid, "main") == drole}
        xtid = max(mains, key=lambda t: xs.get(t, 0))
    if serving == "x":
        stid = xtid
    else:
        role = serving.split(":", 1)[1]
        cpu = collections.Counter(r.tid for r in segments for _ in range(0))
        cpu = collections.Counter()
        for r in segments:
            if roles.get(r.pid, "main") == role and r.tid == r.pid:
                cpu[r.tid] += r.run
        stid = cpu.most_common(1)[0][0]
    spid = next(r.pid for r in segments if r.tid == stid)

    def gname(r):
        if r.tid == stid:
            return "SERVING"
        p = lab.get(r.pid, roles.get(r.pid, "main"))
        return f"{p}:same-process" if r.pid == spid else p

    aw = C.attach_wakers(wakes, wakers)            # [(row, waker)] in t_in order
    idx_by_tid = collections.defaultdict(list)      # tid -> [index into aw]
    for k, (r, w) in enumerate(aw):
        idx_by_tid[r.tid].append(k)
    tin_by_tid = {tid: [aw[k][0].t_in for k in ks] for tid, ks in idx_by_tid.items()}
    tins = [r.t_in for r, _ in aw]

    def current(tid, t):
        """index of tid's wake in progress (latest schedule-in at or before t, not yet ended) at time t."""
        ts = tin_by_tid.get(tid)
        if not ts:
            return None
        j = bisect.bisect_right(ts, t + C.A.EPS) - 1
        if j < 0:
            return None
        k = idx_by_tid[tid][j]
        return k if aw[k][0].t_end + C.A.EPS >= t else None

    sent = [json.loads(l) for l in open(os.path.join(D, "replay.jsonl" if phase == "driven" else "replay-alt.jsonl")) if l.strip()]
    s_times = [e["sent_us"] / 1e6 for e in sent if t0 <= e["sent_us"] / 1e6 <= t1]
    seg_t = [r.t_in for r in segments]
    stretches = C.runs_between_blocks(segments)
    tid_g = {}
    for r in segments:
        tid_g.setdefault(r.tid, gname(r))
    st = collections.defaultdict(list)
    for tid, v in stretches.items():
        g = tid_g.get(tid)
        if g and g != "SERVING":
            st[g] += [(a, b) for a, b, _ in v]
    for g in st:
        st[g].sort()
    st_a = {g: [a for a, _ in v] for g, v in st.items()}

    def busy_end(g, s):
        k = bisect.bisect_right(st_a[g], s)
        best = None
        for a, b in st[g][max(0, k - 200):k]:
            if a <= s < b and (best is None or b > best):
                best = b
        return best

    chain_cpu = collections.defaultdict(list)
    win_cpu = collections.defaultdict(list)
    lat, no_seed, no_service, n = [], 0, 0, 0
    dep = collections.defaultdict(lambda: [0, 0])
    own_before_next = []
    services = []
    for i, s in enumerate(s_times[:-1]):
        e = s_times[i + 1]
        n += 1
        a, b = bisect.bisect_left(tins, s), bisect.bisect_left(tins, e)
        in_chain = set()
        seed = None
        for k in range(a, b):
            r, w = aw[k]
            if w is None:
                continue
            if seed is None:
                if r.tid == xtid and w[1] in ("Xvfb", "Xorg") and w[0] >= s - C.A.EPS:
                    seed = k; in_chain.add(k)
                continue
            if w[3] in tree:
                c = current(w[2], w[0])
                if c is not None and c in in_chain:
                    in_chain.add(k)
        if seed is None:
            no_seed += 1
            services.append(None)
            continue
        per = collections.Counter()
        for k in in_chain:
            per[gname(aw[k][0])] += aw[k][0].run
        for g in set(per) | set(chain_cpu):
            chain_cpu[g].append(per.get(g, 0.0))
        sa, sb = bisect.bisect_left(seg_t, s), bisect.bisect_left(seg_t, e)
        wp = collections.Counter()
        for r in segments[sa:sb]:
            wp[gname(r)] += r.run
        for g in set(wp) | set(win_cpu):
            win_cpu[g].append(wp.get(g, 0.0))
        sv = next((aw[k][0] for k in sorted(in_chain) if aw[k][0].tid == stid), None)
        services.append(sv.t_in if sv else None)
        if sv is None:
            no_service += 1
            continue
        lat.append((sv.t_in - s) * 1000)
        for g in st:
            be = busy_end(g, s)
            if be is not None:
                dep[g][0] += 1
                if sv.t_in < be:
                    dep[g][1] += 1
    for i in range(len(services) - 1):
        if services[i + 1] is not None:
            s = s_times[i]
            a2, b2 = bisect.bisect_left(seg_t, s), bisect.bisect_left(seg_t, services[i + 1])
            own_before_next.append(sum(r.run for r in segments[a2:b2] if r.tid == stid))
    tot_chain = sum(sum(v) for v in chain_cpu.values())
    tot_win = sum(sum(v) for v in win_cpu.values())
    res = {"app": report.get("app"), "repeat": report.get("repeat"), "phase": phase,
           "run_dir": os.path.relpath(D, C.ROOT), "serving_tid": stid, "delivering_tid": xtid,
           "inputs": n, "inputs_without_x_seed": no_seed, "inputs_without_service_in_chain": no_service,
           "chain_share_of_window_cpu": round(tot_chain / max(tot_win, 1e-9), 4),
           "chain_cpu_by_group_share_of_window": {g: round(sum(v) / max(tot_win, 1e-9), 4) for g, v in
                                                  sorted(chain_cpu.items(), key=lambda kv: -sum(kv[1]))},
           "window_cpu_by_group_share": {g: round(sum(v) / max(tot_win, 1e-9), 4) for g, v in
                                         sorted(win_cpu.items(), key=lambda kv: -sum(kv[1]))},
           "service_latency_ms": {"p50": C.pct(lat, .5), "p90": C.pct(lat, .9), "p99": C.pct(lat, .99)},
           "serving_cpu_from_input_to_next_service_ms": {"p50": C.pct(own_before_next, .5), "p90": C.pct(own_before_next, .9),
                                                         "p99": C.pct(own_before_next, .99)},
           "busy_at_input_and_served_inside": {g: v for g, v in sorted(dep.items(), key=lambda kv: -kv[1][0])}}
    print(json.dumps(res, indent=1))
    if jout:
        json.dump(res, open(jout, "w"), indent=1)


if __name__ == "__main__":
    main()
