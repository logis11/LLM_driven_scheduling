"""One repeat's phase read thread by thread (13.3 spec, decisions 4, 6, 8, 9; changelog D1–D5).

A phase of a landing — `perf.<phase>.timehist.txt.gz` (one row per schedule-in, with the switch-out state) and
`perf.<phase>.wakeups.txt.gz` (`perf sched timehist -w`: one row per `sched_waking`, the waker the task the sample was
taken on, `linux-perf-sched`) — becomes, for every thread of the tree with at least one run (decision 8), its
*stretches*: the CPU between two voluntary blocks, its segments joined while the switch-out state is R (preempted,
still runnable). Each stretch carries

  - `ready`: the instant it became runnable — the wakeup event that ended the block before it, or, for the thread's
    first stretch in the capture, its first schedule-in less its scheduling delay;
  - `waker`: who ended that block — a thread of the tree (its tid), or an outside kind (`swapper`, `x`, `kernel`,
    `harness`, `other`), `unread` where a thread of the tree woke it from a run that started before the read's
    start, or `None` where no wakeup event is found (the thread's first stretch in the capture, or a block the
    capture shows no wake for);
  - `cpu`: its CPU, µs;
  - `sends`: the wakes it makes of other threads of the tree, each (its CPU offset into the stretch, µs, the wakee's
    stretch index), at the recorded point in its run (decision 6);
  - `injected`: woken by the measurement's own input (D17, `wakeups`).

The interrupt test of D5 and the keystrokes' chains of D4 are applied later (`pairs.py`, `chains.py`); this module
reads the record as it stands.
"""

import bisect
import collections
import gzip
import json
import os
import re

from meas.campaign.analyze import DRIVER_COMMS, HARNESS_COMMS, KERNEL_COMM, TASK, WAKE, X_SERVER_COMMS, load_rows

EPS = 1e-6   # timehist prints microseconds


def us(seconds):
    return round(seconds * 1e6)


# ---- the tree and its processes ------------------------------------------------------------------------------------

def _program_of(cmd):
    """The program a process runs where its command line names one past the executable: a script or module path's
    base name (`tsserver.js`, `typingsInstaller.js`, `jsonServerMain`, `index.js` under its package), else None."""
    for tok in cmd.split()[1:]:
        if tok.startswith("-"):
            continue
        base = os.path.basename(tok.rstrip("/"))
        parent = os.path.basename(os.path.dirname(tok.rstrip("/")))
        return f"{parent}/{base}" if base in ("index.js", "main.js") else base
    return None


KIND_RULES = ("chromium", "comm")
SNAPSHOT_CMD = 120   # the width a snapshot holds a command line at (meas/probe/snapshot.py)


def process_kind(cmd, comm=None, rule="chromium"):
    """D1's kind under the entry's rule (D12). `chromium`: the role read from the command line — `main`, or the
    Chromium `--type=` with a utility's sub-type — and the program it runs where one is named. `comm`: the process's
    comm, where the program names each of its processes by its role."""
    if rule == "comm":
        return comm
    if rule != "chromium":
        raise ValueError(f"no kind rule {rule!r} (one of {', '.join(KIND_RULES)})")
    m = re.search(r"--type=(\S+)", cmd)
    kind = m.group(1) if m else "main"
    s = re.search(r"--utility-sub-type=(\S+)", cmd)
    if s:
        kind += ":" + s.group(1)
    if not m:
        prog = _program_of(cmd)
        if prog:
            kind += ":" + prog
    return kind


def census_tree(D, phase, program, kind_rule="comm"):
    """pid -> {comm, kind, cmd} of one program of the session campaign (meas/session/census.py): the pids its census
    names at the phase's two edges, under the program's instances, as meas/session/analyze.py reads them."""
    procs = {}
    for edge in ("start", "end"):
        p = os.path.join(D, f"census.{phase}.{edge}.json")
        if not os.path.exists(p):
            continue
        c = json.load(open(p))
        pids = {pid for ps in (c.get("instances") or {}).get(program, {}).values() for pid in ps}
        for pr in c.get("procs") or []:
            if pr["pid"] in pids:
                cmd = pr.get("cmd", "")
                procs[pr["pid"]] = {"comm": pr["comm"], "kind": process_kind(cmd, pr["comm"], kind_rule), "cmd": cmd}
    if not procs:
        raise SystemExit(f"{D}: no census of {program} in the {phase} phase")
    return procs


def tree(D, phase, kind_rule="chromium", census=None):
    """pid -> {comm, kind, cmd} over the phase's snapshots (before and after; the later one wins on a field), the kind
    by the entry's rule (D12); the harness's own processes (campaign/analyze.py's HARNESS_COMMS, whose rows its
    `load_rows` drops) left out."""
    if census:   # the session campaign's processes, named by its census, not by snapshots
        return census_tree(D, phase, census, kind_rule)
    procs = {}
    for snap in (f"snap.{phase}.before.json", f"snap.{phase}.after.json"):
        p = os.path.join(D, snap)
        if not os.path.exists(p):
            continue
        for pr in json.load(open(p))["procs"]:
            if pr["comm"] in HARNESS_COMMS:   # the measurement's own processes the snapshot roots share the tree with
                continue
            cmd = pr.get("cmd", "")
            procs[pr["pid"]] = {"comm": pr["comm"], "kind": process_kind(cmd, pr["comm"], kind_rule), "cmd": cmd}
    if not procs:
        raise SystemExit(f"{D}: no snapshot of the {phase} phase")
    if phase == "op":   # an operation's transient processes, which the snapshots never see: ops.jsonl's lists, by
        for op in operations(D):   # their Chromium type (campaign/analyze.py's pid_roles); the comm from the rows
            for pid, kind in (op.get("procs") or {}).items():
                procs.setdefault(int(pid), {"comm": None, "kind": kind if kind_rule == "chromium" else None,
                                            "cmd": kind, "transient": True})
    return procs


def operations(D):
    """The operation phase's operations as the driver logged them (ops.jsonl), in order."""
    p = os.path.join(D, "ops.jsonl")
    return [json.loads(line) for line in open(p) if line.strip()] if os.path.exists(p) else []


# ---- the record ------------------------------------------------------------------------------------------------------

def _waker_kind(wcomm, wpid, pids):
    if wpid in pids:
        return "tree"
    if wcomm in X_SERVER_COMMS:
        return "x"
    if wcomm in HARNESS_COMMS:
        return "harness"
    if wcomm.startswith("swapper"):
        return "swapper"
    if KERNEL_COMM.match(wcomm):
        return "kernel"
    return "other"


# the measurement's own input (D17): the harness's processes but the X server, whose wake of a thread of the tree
# right after one of them woke it is an injected event — `xdotool`'s keys, clicks and drags; and a harness process's
# own wake of the driver's channel into the application (campaign/analyze.py's DRIVER_COMMS: GIMP's `script-fu`).
# A harness process's other wakes are the peers' answers to the application's own requests — the SMTP peer's to
# Thunderbird's send, the local page server's to Chrome's page load — and not input
INPUT_COMMS = frozenset(HARNESS_COMMS) - frozenset(X_SERVER_COMMS)


def wakeups(D, phase, pids, joined=None):
    """wakee tid -> sorted [(t, waker kind, waker tid, injected)] for every wakee of the tree; the waker tid is -1
    outside it. `injected` (D17): a wake by the measurement's own input — a harness process's of the driver's
    channel, or the X server's where the last wake of that X server thread before it was a harness process's
    (campaign/analyze.py's chain walk, its first hop: the X server relays). `joined` (join_short's): each joined
    process's wakes are its joined thread's, the ones among them left out."""
    path = os.path.join(D, f"perf.{phase}.wakeups.txt.gz")
    out = collections.defaultdict(list)
    x_last = {}   # X server tid -> the comm of its last waker
    with gzip.open(path, "rt") as handle:
        for line in handle:
            m = WAKE.match(line)
            if not m:
                continue
            t, _cpu, waker, wakee = m.groups()
            km = TASK.match(wakee.strip())
            if not km:
                continue
            ktid = int(km.group(2))
            kpid = int(km.group(3)) if km.group(3) else ktid
            wm = TASK.match(waker.strip())
            wcomm = wm.group(1) if wm else waker.strip()
            if km.group(1) in X_SERVER_COMMS:
                x_last[ktid] = wcomm
            wtid = int(wm.group(2)) if wm else -1
            wpid = (int(wm.group(3)) if wm.group(3) else wtid) if wm else -1
            if joined:
                if wpid in joined and kpid in joined:
                    continue
                ktid, kpid = joined.get(kpid, (ktid, kpid))
                wtid, wpid = joined.get(wpid, (wtid, wpid))
            if kpid not in pids:
                continue
            kind = _waker_kind(wcomm, wpid, pids)
            injected = (kind == "harness" and km.group(1) in DRIVER_COMMS) or \
                (kind == "x" and x_last.get(wtid) in INPUT_COMMS)
            out[ktid].append((float(t), kind, wtid if kind == "tree" else -1, injected))
    for v in out.values():
        v.sort()
    return out


def join_short(D, phase, procs, segments, comm):
    """14.8: the processes a phase's tree starts and ends between its snapshots, joined into one thread named `comm` of
    the process that starts them (docs/data-contracts.md §4: a thread of a process started mid-run names its nearest
    listed ancestor). The joined thread is runnable while any of them is, from a process's fork or wake to its
    switch-out, and blocks when none is. Returns (the rows, theirs under the joined thread; pid -> (thread, process) of
    each joined process; the forks by which a listed process starts one, as wakes of the joined thread)."""
    from meas.build import analyze as _build
    from meas.campaign.analyze import forked
    path = os.path.join(D, f"perf.{phase}.forks.txt.gz")
    pid_of = {r.tid: r.pid for r in segments}
    forks, _exits = _build.load_forks(path)
    short = forked(path, set(pid_of) | set(procs)) - set(pid_of) - set(procs)
    rows, _span, _extra = load_rows(os.path.join(D, f"perf.{phase}.timehist.txt.gz"), short, keep_comms=True)
    if not rows:
        return segments, {}, []
    starts = [(t, pid_of.get(p, p), p, c) for t, p, _pc, c, _cc in forks if c in short and pid_of.get(p, p) in procs]
    owners = {pid for _t, pid, _p, _c in starts}
    if len(owners) != 1:   # one thread stands for them, so one process must start them
        raise SystemExit(f"{D}: {len(owners)} processes of the tree start the {phase} phase's short-lived ones")
    owner, thread = owners.pop(), min(short)
    born = {c: t for t, _p, _pc, c, _cc in forks}
    last, spans = {}, []   # each row's runnable span: from its wake, its fork or, preempted before, its last switch-out
    for r in rows:
        p = last.get(r.tid)
        ready = min(r.t_wake, born.get(r.tid, r.t_wake)) if p is None else p.t_end if p.state[:1] == "R" else r.t_wake
        spans.append((min(ready, r.t_in), r.t_end))
        last[r.tid] = r
    end, breaks = None, []   # the instants at which none is runnable: each block's start
    for a, b in sorted(spans):
        if end is not None and a > end + 2 * EPS:
            breaks.append(end)
        end = b if end is None else max(end, b)
    out = []
    for i, r in enumerate(rows):
        later = rows[i + 1].t_in if i + 1 < len(rows) else None
        k = bisect.bisect_left(breaks, r.t_end - EPS)
        blocks = later is None or (k < len(breaks) and breaks[k] < later)
        out.append(r._replace(tid=thread, pid=owner, comm=comm, state="S" if blocks else "R", t_wake=spans[i][0]))
    joined = {pid: (thread, owner) for pid in short}
    return sorted(segments + out, key=lambda r: r.t_in), joined, [(t, p) for t, _pid, p, _c in starts]


Stretch = collections.namedtuple("Stretch", "tid ready t_in t_end cpu waker waker_tid segs injected stateless",
                                 defaults=(False, False))


def stretches(segments):
    """tid -> [Stretch] in time order, the waker fields left empty. A stretch's `segs` are its (t_in, t_end) pairs."""
    by = collections.defaultdict(list)
    for r in segments:
        by[r.tid].append(r)
    out = {}
    for tid, rows in by.items():
        rows.sort(key=lambda r: r.t_in)
        cur, acc = None, []
        for r in rows:
            if cur is None:
                cur = {"ready": r.t_wake, "t_in": r.t_in, "cpu": 0.0, "segs": []}
            cur["cpu"] += r.run / 1000.0
            cur["segs"].append((r.t_in, r.t_end))
            if r.state[:1] != "R":   # a voluntary block (or no state recorded) ends the stretch
                acc.append(Stretch(tid, cur["ready"], cur["t_in"], r.t_end, cur["cpu"], None, -1, tuple(cur["segs"]),
                                   stateless=not r.state))
                cur = None
        if cur is not None:          # still running or preempted at the capture's end
            acc.append(Stretch(tid, cur["ready"], cur["t_in"], cur["segs"][-1][1], cur["cpu"], None, -1,
                               tuple(cur["segs"])))
        out[tid] = acc
    return out


def attach_wakers(by_tid, wakes, since=None):
    """Each stretch's waker: the first wakeup event for its thread after the previous stretch's last schedule-in and
    at or before this stretch's first (a `sched_waking` may precede the sleeper's own switch-out by microseconds,
    merge_resumes' window). `since`, a job's start inside a longer-lived process (14.8): a stretch that starts after it
    takes no wakeup from before it where one follows — a thread woken while it still ran, then asleep until the job
    reached it, was woken by the later one. Returns (by_tid with wakers, counts of the oddities met)."""
    odd = collections.Counter()
    out = {}
    for tid, sts in by_tid.items():
        ev = wakes.get(tid, [])
        times = [e[0] for e in ev]
        fixed = []
        prev_last_in = None
        for s in sts:
            lo = bisect.bisect_right(times, prev_last_in) if prev_last_in is not None else 0
            hi = bisect.bisect_right(times, s.t_in + EPS)
            if hi > lo:
                if since is not None and times[lo] < since <= s.t_in:
                    later = bisect.bisect_left(times, since, lo, hi)
                    if later < hi:
                        lo = later
                        odd["woken before the job, and again in it"] += 1
                t, kind, wtid, injected = ev[lo]
                if hi - lo > 1:
                    odd["several wakeups for one block"] += 1
                fixed.append(s._replace(ready=min(t, s.t_in), waker=kind, waker_tid=wtid, injected=injected))
            else:
                odd["first stretch" if prev_last_in is None else "block with no wakeup"] += 1
                fixed.append(s)
            prev_last_in = s.segs[-1][0]
        out[tid] = fixed
    return out, odd


def fold_resumes(by_tid):
    """D21: where the record carries no switch-out state (the 2026-09-18 campaign), a stretch with no wakeup event
    after the one before it is that stretch resumed after preemption, folded into it — campaign/analyze.py's
    merge_resumes, the row deciding (9.5 D21, D39). Returns (by_tid, the number folded)."""
    out, n = {}, 0
    for tid, sts in by_tid.items():
        acc = []
        for s in sts:
            if acc and s.waker is None and acc[-1].stateless:
                p = acc[-1]
                acc[-1] = p._replace(t_end=s.t_end, cpu=p.cpu + s.cpu, segs=p.segs + s.segs, stateless=s.stateless)
                n += 1
            else:
                acc.append(s)
        out[tid] = acc
    return out, n


def _offset_in(st, t, index=None):
    """CPU µs the stretch had run before instant t (t clamped into the stretch). `index`, from _segment_index, spares
    the scan from the stretch's start: one stretch of the backup's holds hundreds of thousands of segments (14.8)."""
    acc, segs = 0.0, st.segs
    if index is not None:
        starts, before = index
        k = max(0, bisect.bisect_left(starts, t) - 2)   # two back: rounding can overlap neighbours by a microsecond
        acc, segs = before[k], segs[k:k + 3]
    for a, b in segs:
        if t <= a:
            break
        acc += min(t, b) - a
    return us(acc)


def _segment_index(st):
    """(each segment's start, the CPU before each) of a stretch, summed in the scan's own order."""
    before, acc = [], 0.0
    for a, b in st.segs:
        before.append(acc)
        acc += b - a
    return [a for a, _b in st.segs], before


def read_phase(D, phase, read_from_s=0.0, kind_rule="chromium", census=None, short=None):
    """The phase thread by thread: {procs, threads, t0, t1, odd} with threads tid -> {pid, comm, stretches: [...]},
    each stretch {ready, t_in, cpu, waker, sends}, times µs from the phase's read start (`read_from_s` past the
    capture's first row), the waker a tid within the tree, an outside kind, or None. `short` (14.8): the name the
    tree's short-lived processes are joined under (join_short)."""
    procs = tree(D, phase, kind_rule, census)
    # D20: in the operation phase, the processes the snapshots never see are also admitted by the landing's own
    # pattern (`report.json`'s `rx`, campaign/analyze.py's load_rows), as the campaign reads them: Kdenlive's
    # `kdenlive_render`, one a render, starts after the trigger the driver logs its process list at
    rx = None
    if phase == "op" and os.path.exists(os.path.join(D, "report.json")):
        rx = json.load(open(os.path.join(D, "report.json"))).get("rx")
    segments, (c0, c1), extra = load_rows(os.path.join(D, f"perf.{phase}.timehist.txt.gz"), set(procs), rx)
    for pid in extra:
        procs.setdefault(pid, {"comm": None, "kind": None, "cmd": "", "transient": True})
    ops = operations(D) if phase == "op" else []
    triggers = [o["trigger_us"] / 1e6 for o in ops]
    first = {}
    for r in segments:
        if r.pid not in first or r.t_in < first[r.pid]:
            first[r.pid] = r.t_in
    last = {}
    for r in sorted(segments, key=lambda r: r.t_in):
        last[r.tid] = r.comm
    for pid, p in list(procs.items()):
        if p.get("transient"):   # its comm the main thread's in the rows, the one it ends with (a forked child that
            # runs a new program — Kdenlive's `kdenlive_render` — first runs under its parent's), its kind that under
            # the comm rule (D13, D20)
            p["comm"] = last.get(pid) or next((last[r.tid] for r in segments if r.pid == pid), "")
            if not p["comm"]:    # no thread of it runs in the phase and no snapshot names it: not seen
                del procs[pid]
                continue
            if p["kind"] is None:
                p["kind"] = p["comm"]
            # the operation it first runs in (D20): the last trigger at or before its first run
            p["op"] = max(bisect.bisect_right(triggers, first[pid] + EPS) - 1, 0) if triggers else None
    joined, starts = None, []
    if short:
        segments, joined, starts = join_short(D, phase, procs, segments, short)
    ph = _read(D, phase, procs, segments, c0 + read_from_s, c1, None, joined=joined, starts=starts)
    for tid, th in ph["threads"].items():   # an operation's own process's threads under the comm they end with
        if procs.get(th["pid"], {}).get("transient"):
            th["comm"] = last.get(tid, th["comm"])
    return ph


def read_launch(D, kind_rule="comm"):
    """A launch landing (the desktop campaign's, meas/desktop/launch.py) as read_phase reads a phase, under the name
    `launch` (D13): the tree the launched process and every descendant by the fork rows (D135), every comm of it
    kept — the launch's own `sh`, `sed` and `grep` among them — from the application's exec to the settle's end. The
    processes are the tree's, each with its argv from the settle's tree listing, or its last executed file for one
    that exited before. The call's launch is the call opened in the running browser (9.10 D134, as
    meas/desktop/launch.py reads it): the threads launch.seed.tsv lists and their descendants, from the opening. Each
    command line is read as the steady state's snapshots hold it, cut at their width (SNAPSHOT_CMD), so a process
    has one D1 key in both (D13)."""
    from meas.build import analyze as _build
    from meas.desktop import launch as dl
    kv, edges = dl.read_kv(D), dl.read_edges(D)
    base = os.path.join(D, "perf.launch")
    forks, _exits = _build.load_forks(base + ".forks.txt.gz")
    execs = dl.exec_rows(base + ".forks.txt.gz")
    t1 = edges.get(("traced.settle", "end"))
    if kv.get("app") == "launch-webrtc":
        tids, t0 = dl.descendants(dl.seed_roots(D), forks), edges.get(("traced.call", "open"))
    else:
        tids = dl.descendants({int(kv.get("launch.traced.root", "0") or 0)}, forks)
        ex = dl.app_exec(execs, tids)
        t0 = ex[0] if ex else edges.get(("traced.exec", "mark"))
    if t0 is None or t1 is None or t1 <= t0:
        raise SystemExit(f"{D}: no launch phase (a missing start or settle edge)")
    segments, _c, _extra = load_rows(base + ".timehist.txt.gz", tids, keep_comms=True)
    segments = [r for r in segments if r.tid in tids and r.t_in < t1]
    listed = {p["pid"]: p for p in json.load(open(os.path.join(D, "launch.tree.traced.json")))} \
        if os.path.exists(os.path.join(D, "launch.tree.traced.json")) else {}
    last_exec = {pid: f for _t, pid, f in execs}
    comm_of = {}
    for r in segments:
        if r.tid == r.pid:
            comm_of[r.pid] = r.comm
    procs = {}
    for pid in sorted({r.pid for r in segments} | (set(listed) & tids)):
        comm = listed[pid]["comm"] if pid in listed else comm_of.get(pid, "")
        cmd = (" ".join(listed[pid]["argv"]) if pid in listed else last_exec.get(pid, ""))[:SNAPSHOT_CMD]
        procs[pid] = {"comm": comm, "kind": process_kind(cmd, comm, kind_rule), "cmd": cmd}
    ph = _read(D, "launch", procs, segments, t0, t1, t1)
    last_comm = {}
    for r in sorted(segments, key=lambda r: r.t_in):
        last_comm[r.tid] = r.comm
    # a thread under the comm it ends the launch with, the one it continues into the steady state under (D13): a
    # process that execs takes the new program's
    ph["threads"] = {tid: {**th, "comm": last_comm[tid]} for tid, th in ph["threads"].items() if th["stretches"]}
    return ph


def read_batch(D, phase):
    """A batch landing's job (the background campaign's, meas/background/analyze.py) as read_phase reads a phase
    (D29): the tree of the process the phase launched and every descendant by the fork rows, its rows on the measured
    CPU, from the tree's first schedule-in; Déjà Dup's job to the last row of its launched process (9.10 D118). Each
    process under its comm (D12's `comm`), the last file it executed its command."""
    from meas.background import analyze as bg
    kv = bg.read_kv(os.path.join(D, "report.kv"))
    meas_cpu = int(kv.get("pin.load_cpu", 3))
    job = bg.job_of(phase)
    base = os.path.join(D, f"perf.{phase}")
    # the measured CPU's rows alone: the job runs pinned there (9.10's analyzer reads its tree's rows on it alone);
    # the other CPUs hold the harness
    segs = bg.load_segments(base + ".timehist.txt.gz", only_cpu=meas_cpu)
    forks, _exits = bg.load_forks(base + ".forks.txt.gz")
    exec_rows = bg.load_exec_rows(base + ".forks.txt.gz")
    execs = {pid: f for _t, pid, f in exec_rows}
    held = bg.window_process(D, job)   # 14.8: Déjà Dup's open window, by the driver's record
    root, tids, _tid2pid, last_comm, _out = bg.phase_tree(job, segs, forks, meas_cpu, held or bg.launched_root(job, exec_rows),
                                                          held is not None)
    rows = [s for s in segs if s.cpu == meas_cpu and s.tid in tids]
    del segs
    if not rows:
        raise SystemExit(f"{D}: no row of the {phase} job on CPU {meas_cpu}")
    stop = max(s.t_end for s in rows if s.pid == root) if job == "dejadup" else None
    window = bg.job_window(D, phase)
    if window:   # 14.8: a job inside a process that lives before and after it
        rows, stop = [s for s in rows if window[0] <= s.t_in], window[1]
    procs = {}
    for pid in sorted({s.pid for s in rows}):
        comm = last_comm.get(pid, "")
        procs[pid] = {"comm": comm, "kind": comm, "cmd": execs.get(pid, comm)}
    ph = _read(D, phase, procs, rows, rows[0].t_in, max(s.t_end for s in rows), stop,
               window[0] if window else None)
    # a thread under the comm it ends the job with, as the campaign keys it (`comm#rank`): a forked child that execs
    # takes the new program's
    ph["threads"] = {tid: {**th, "comm": last_comm.get(tid, th["comm"])} for tid, th in ph["threads"].items()}
    ph["root"] = root
    return ph


def _read(D, phase, procs, segments, t0, c1, stop, since=None, joined=None, starts=()):
    pids = set(procs)
    # the stretches and their wakers are read over the whole capture, so a thread's first stretch in the read is
    # anchored at its run before the read's start; the read keeps the stretches whose first schedule-in is in it
    wakes = wakeups(D, phase, pids, joined)
    if joined:   # the forks that start the joined thread's work, the parent's hand-offs to it
        thread = next(iter(joined.values()))[0]
        wakes[thread] = sorted(wakes.get(thread, []) + [(t, "tree", parent, False) for t, parent in starts])
    whole, odd_all = attach_wakers(stretches(segments), wakes, since)
    whole, folded = fold_resumes(whole)
    odd_all["resumes folded"] = folded
    keep = {tid: [k for k, s in enumerate(sts) if s.t_in >= t0 - EPS and (stop is None or s.t_in < stop)]
            for tid, sts in whole.items()}
    keep = {tid: ks for tid, ks in keep.items() if ks}
    new_index = {(tid, k): i for tid, ks in keep.items() for i, k in enumerate(ks)}
    odd = collections.Counter()
    pid_of = {r.tid: r.pid for r in segments}
    comm_of = {}
    for r in segments:
        comm_of.setdefault(r.tid, r.comm)
    # where each tree thread was in its run when it woke another: its stretch running at the wakeup's instant
    starts = {tid: [s.t_in for s in sts] for tid, sts in whole.items()}
    sends = collections.defaultdict(list)   # (waker tid, its read index) -> [(offset µs, wakee tid, wakee read index)]
    waker_of = {}                           # (tid, read index) -> the waker as the read gives it
    indexed = {}                            # (waker tid, its stretch) -> _segment_index, of the long ones
    for tid, ks in keep.items():
        for i, k in enumerate(ks):
            s = whole[tid][k]
            waker_of[(tid, i)] = s.waker
            if s.waker != "tree":
                continue
            ws = whole.get(s.waker_tid)
            j = bisect.bisect_right(starts[s.waker_tid], s.ready + EPS) - 1 if ws else -1
            if j < 0 or (s.waker_tid, j) not in new_index:
                # the sending run is not in the read (it started before the read's start): woken at its recorded time
                odd["waker's run before the read"] += 1
                waker_of[(tid, i)] = "unread"
                continue
            if ws[j].t_end + EPS < s.ready:
                odd["waker not running at its wakeup"] += 1
            waker_of[(tid, i)] = s.waker_tid
            if len(ws[j].segs) > 16 and (s.waker_tid, j) not in indexed:
                indexed[(s.waker_tid, j)] = _segment_index(ws[j])
            sends[(s.waker_tid, new_index[(s.waker_tid, j)])].append(
                (_offset_in(ws[j], s.ready, indexed.get((s.waker_tid, j))), tid, i))
    threads = {}
    for tid, ks in keep.items():
        rows = []
        for i, k in enumerate(ks):
            s = whole[tid][k]
            if s.waker is None:
                odd["first stretch" if k == 0 else "block with no wakeup"] += 1
            rows.append({"ready": us(s.ready - t0), "t_in": us(s.t_in - t0), "t_end": us(s.t_end - t0),
                         "cpu": us(s.cpu), "segs": [(us(a - t0), us(b - t0)) for a, b in s.segs],
                         "waker": waker_of[(tid, i)], "sends": sorted(sends.get((tid, i), [])),
                         "injected": s.injected})
        threads[tid] = {"pid": pid_of[tid], "comm": comm_of[tid], "stretches": rows}
    odd["several wakeups for one block"] = odd_all.get("several wakeups for one block", 0)
    odd["resumes folded"] = odd_all.get("resumes folded", 0)
    return {"procs": procs, "threads": threads, "t0": t0, "t1": c1, "odd": dict(odd)}
