"""window_test.py RUN_DIR PHASE SERVING [--json OUT] — decision 1's test on one typing repeat's replayed inputs.

SERVING names the input-serving thread: `x` — the thread the X server wakes most (input delivery, method §4);
`role:<role>` — the main thread of the process of that role holding the most CPU (Electron's and Chrome's renderer,
which runs the page's or editor's key handlers; the X server wakes the browser process, which forwards the input).

Per replayed input i, send time s_i, next send s_{i+1} (the window of 9.5 D13, the window rule):
- the window's CPU split by group — the serving thread, the other threads of its process, every other process (by role
  and, for a utility process, by what its command line runs: the TypeScript server, the extension host, …);
- the input's service: the serving thread's first wake at or after s_i, its latency from s_i;
- the dependency test: at s_i, each other group's thread is "busy" when s_i falls inside one of its stretches of CPU
  between voluntary blocks (consecutive segments joined while the switch-out state is R). A busy group whose stretch
  ends after the serving thread's service of input i began is one the serving thread did not wait for: it served the
  input while that work was still in progress. (On the campaign's one CPU the order is the kernel's choice; a service
  inside another thread's stretch shows that no dependency held it, the converse shows nothing.)
- the serving thread's own CPU from s_i to its service of input i+1 — the work it does before it serves the next —
  against the window's whole-tree CPU, which the archetype charges to input i (D13; the idle-rate deduction is applied
  to the tree's total only, as D13 applies it).
- rule B1's premise: the serving thread's stretches between voluntary blocks; whether it blocks inside each window.
"""
import bisect
import collections
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C  # noqa: E402

KEYS = ("tsserver", "typingsInstaller", "extensionHost", "fileWatcher", "ptyHost", "sharedProcess", "jsonServerMain",
        "watcherService", "copilot", "node.mojom", "network.mojom", "storage.mojom", "audio.mojom")


def labels(D, phase, roles):
    procs = C.snap_procs(D, phase)
    out = {}
    for pid, (comm, cmd) in procs.items():
        tag = next((k for k in KEYS if k in cmd), None)
        if tag is None and "typescript/lib/tss" in cmd:   # the snapshot's command line is cut short of `tsserver.js`
            tag = "tsserver"
        role = roles.get(pid, "main")
        # a utility process, or a node child (role main by its command line), is named with its pid: VS Code's four
        # NodeService utilities and its two TypeScript servers are told apart by who wakes whom, not by the snapshot
        many = role == "utility" or (tag is not None and role == "main")
        out[pid] = role + (f"<{tag}>" if tag else "") + (f"#{pid}" if many else "")
    return out


def main():
    D, phase, serving = sys.argv[1], sys.argv[2], sys.argv[3]
    jout = sys.argv[sys.argv.index("--json") + 1] if "--json" in sys.argv else None
    report = json.load(open(os.path.join(D, "report.json")))
    segments, wakes, (t0, t1), tree, roles = C.load_phase(D, phase)
    lab = labels(D, phase, roles)
    wakers = C.load_wakers(D, phase, tree)
    # idle rate (D13) if the idle phase is present
    idle_rate = None
    if C.find(D, "perf.idle.timehist.txt"):
        iseg, _, (a, b), _, _ = C.load_phase(D, "idle")
        skip = float(sys.argv[sys.argv.index("--idle-from") + 1]) if "--idle-from" in sys.argv else 0.0   # D83
        a += skip
        idle_rate = sum(r.run for r in iseg if r.t_in >= a) / ((b - a) * 1000)   # ms of CPU per ms
    # the serving thread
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
    spid = next(r.pid for r in segments if r.tid == stid)
    scomm = next(r.comm for r in segments if r.tid == stid)

    def group(r):
        if r.tid == stid:
            return "SERVING"
        if r.pid == spid:
            return f"{lab.get(r.pid, roles.get(r.pid, 'main'))}:same-process:{r.comm}"
        return f"{lab.get(r.pid, roles.get(r.pid, 'main'))}:{'main' if r.tid == r.pid else r.comm}"

    def gclass(g):   # coarser: serving thread, its process, each other process label
        if g == "SERVING":
            return g
        p = g.split(":")[0]
        return f"{p}:same-process" if ":same-process:" in g else p

    sent = [json.loads(l) for l in open(os.path.join(D, "replay.jsonl" if phase == "driven" else "replay-alt.jsonl")) if l.strip()]
    s_times = [e["sent_us"] / 1e6 for e in sent if t0 <= e["sent_us"] / 1e6 <= t1]
    seg_t = [r.t_in for r in segments]
    serving_wakes = [r.t_in for r in wakes if r.tid == stid]
    stretches = C.runs_between_blocks(segments)
    st_by_class = collections.defaultdict(list)     # class -> [(start, end)] for stretches of threads outside SERVING
    tid_class = {}
    for r in segments:
        tid_class.setdefault(r.tid, gclass(group(r)))
    for tid, sts in stretches.items():
        c = tid_class.get(tid)
        if c and c != "SERVING":
            for a, b, cpu in sts:
                st_by_class[c].append((a, b))
    for c in st_by_class:
        st_by_class[c].sort()
    starts = {c: [a for a, _ in v] for c, v in st_by_class.items()}

    def busy_end(c, s):
        """The latest end among class c's stretches containing s, or None."""
        v = st_by_class[c]
        k = bisect.bisect_right(starts[c], s)
        best = None
        for a, b in v[max(0, k - 200):k]:
            if a <= s < b and (best is None or b > best):
                best = b
        return best

    win_cpu = collections.defaultdict(list)    # class -> per-window CPU
    tot, net, own_to_next, lat, blocked_in_window = [], [], [], [], 0
    dep = collections.defaultdict(lambda: [0, 0])   # class -> [busy at s_i, serving served before the stretch ended]
    service = []
    for i, s in enumerate(s_times):
        k = bisect.bisect_left(serving_wakes, s)
        service.append(serving_wakes[k] if k < len(serving_wakes) else None)
    n = 0
    for i, s in enumerate(s_times[:-1]):
        e = s_times[i + 1]
        a, b = bisect.bisect_left(seg_t, s), bisect.bisect_left(seg_t, e)
        per = collections.Counter()
        for r in segments[a:b]:
            per[gclass(group(r))] += r.run
        T = sum(per.values())
        tot.append(T)
        net.append(max(0.0, T - idle_rate * (e - s) * 1000) if idle_rate is not None else None)
        for c in set(per) | set(win_cpu):
            win_cpu[c].append(per.get(c, 0.0))
        sv = service[i]
        if sv is not None:
            lat.append((sv - s) * 1000)
        sv_next = service[i + 1]
        if sv_next is not None:
            a2, b2 = bisect.bisect_left(seg_t, s), bisect.bisect_left(seg_t, sv_next)
            own_to_next.append(sum(r.run for r in segments[a2:b2] if r.tid == stid))
        # does the serving thread block (voluntarily) inside the window?
        if any(r.tid == stid and r.state and r.state[:1] != "R" for r in segments[a:b]):
            blocked_in_window += 1
        if sv is not None:
            for c in st_by_class:
                be = busy_end(c, s)
                if be is not None:
                    dep[c][0] += 1
                    if sv < be:
                        dep[c][1] += 1
        n += 1
    # the same test over every wake of the serving thread (not only an input's service): at the wake's time, a busy
    # group's stretch still in progress when the serving thread was scheduled in
    dep_all = collections.defaultdict(lambda: [0, 0])
    for r in wakes:
        if r.tid != stid:
            continue
        for c in st_by_class:
            be = busy_end(c, r.t_wake)
            if be is not None:
                dep_all[c][0] += 1
                if r.t_in < be:
                    dep_all[c][1] += 1
    sts = [cpu for a, b, cpu in stretches.get(stid, [])]
    res = {"app": report.get("app"), "repeat": report.get("repeat"), "phase": phase, "run_dir": os.path.relpath(D, C.ROOT),
           "serving": {"tid": stid, "pid": spid, "comm": scomm, "label": lab.get(spid)}, "inputs": n,
           "idle_rate_ms_per_ms": idle_rate,
           "window_cpu_ms": {"total": C.pct(tot, .5), "total_mean": sum(tot) / max(len(tot), 1),
                             "net_p50": C.pct([x for x in net if x is not None], .5) if idle_rate is not None else None},
           "share_of_window_cpu": {c: round(sum(v) / max(sum(tot), 1e-9), 4) for c, v in
                                   sorted(win_cpu.items(), key=lambda kv: -sum(kv[1]))},
           "serving_latency_ms": {"p50": C.pct(lat, .5), "p90": C.pct(lat, .9), "p99": C.pct(lat, .99)},
           "serving_own_cpu_to_next_service_ms": {"p50": C.pct(own_to_next, .5), "p90": C.pct(own_to_next, .9),
                                                  "p99": C.pct(own_to_next, .99), "mean": sum(own_to_next) / max(len(own_to_next), 1)},
           "window_tree_cpu_ms": {"p50": C.pct(tot, .5), "p90": C.pct(tot, .9), "p99": C.pct(tot, .99)},
           "serving_blocks_inside_window": round(blocked_in_window / max(n, 1), 4),
           "dependency": {c: {"busy_at_input": v[0], "served_inside_busy_stretch": v[1]} for c, v in
                          sorted(dep.items(), key=lambda kv: -kv[1][0])},
           "dependency_every_serving_wake": {c: {"busy_at_wake": v[0], "scheduled_inside_busy_stretch": v[1]} for c, v in
                                             sorted(dep_all.items(), key=lambda kv: -kv[1][0])},
           "serving_stretch_cpu_ms": {"n": len(sts), "p50": C.pct(sts, .5), "p99": C.pct(sts, .99), "max": max(sts) if sts else None},
           "state_rows": round(sum(1 for r in segments if r.state) / max(len(segments), 1), 4)}
    print(json.dumps(res, indent=1))
    if jout:
        json.dump(res, open(jout, "w"), indent=1)


if __name__ == "__main__":
    main()
