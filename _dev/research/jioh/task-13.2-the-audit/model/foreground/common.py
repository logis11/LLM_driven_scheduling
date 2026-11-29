"""Shared reading of one released campaign repeat for the foreground audit (13.2, the model strand).

A repeat's run directory (run.sh output) is extracted from the release's zip into its own directory under
`sources/<release>/x-foreground/`; nothing inside it is executed. The rows are read with the campaign's own parser
(`dataset/tools/meas/campaign/analyze.py`: `load_rows`, `merge_resumes`, `load_all_wakeups`, `pid_roles`), so a
segment, a wake and a process role mean here what they mean in the carried values (9.5 D21, D39, D67).

Added here: the wakeup rows with their waker (`perf sched timehist -w`: `time [cpu] waker[tid/pid] ... awakened:
wakee[tid/pid]`), so each wake can be given the thread that woke it — the chain the audit reads.

Run with `python3 -I` from the repository root; the module puts the campaign tooling on the path itself.
"""

import bisect
import gzip
import json
import os
import re
import sys
import zipfile

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), *[".."] * 6))
sys.path.insert(0, os.path.join(ROOT, "dataset", "tools", "meas", "campaign"))
import analyze as A  # noqa: E402  the campaign's own parser

SOURCES = os.path.join(ROOT, "_dev", "research", "jioh", "task-13.2-the-audit", "sources")
WAKE = re.compile(r"^\s*(\d+\.\d+)\s+\[(\d+)\]\s+(.*?)\s+awakened:\s+(.*?)\s*$")


def members(zip_path, pattern):
    """Names in the zip whose path matches the regex."""
    rx = re.compile(pattern)
    with zipfile.ZipFile(zip_path) as z:
        return [n for n in z.namelist() if rx.search(n)]


def extract(zip_path, names, release):
    """Extract the named members into sources/<release>/x-foreground/ (their own directory); return that root."""
    out = os.path.join(SOURCES, release, "x-foreground")
    os.makedirs(out, exist_ok=True)
    with zipfile.ZipFile(zip_path) as z:
        for n in names:
            if ".." in n.split("/") or n.startswith("/"):
                raise ValueError(f"unsafe member {n!r}")
            dest = os.path.join(out, n)
            if not os.path.exists(dest):
                z.extract(n, out)
    return out


def find(D, stem):
    for p in (stem + ".gz", stem):
        if os.path.exists(os.path.join(D, p)):
            return os.path.join(D, p)
    return None


def phase_pids(D, phase):
    pids = set()
    for snap in (f"snap.{phase}.before.json", f"snap.{phase}.after.json"):
        p = os.path.join(D, snap)
        if os.path.exists(p):
            pids |= {pr["pid"] for pr in json.load(open(p))["procs"]}
    return pids


def snap_procs(D, phase):
    """pid -> (comm, cmd) from the phase's snapshots."""
    out = {}
    for snap in (f"snap.{phase}.before.json", f"snap.{phase}.after.json", "snap.launch.json"):
        p = os.path.join(D, snap)
        if os.path.exists(p):
            for pr in json.load(open(p))["procs"]:
                out.setdefault(pr["pid"], (pr.get("comm", ""), pr.get("cmd", "")))
    return out


def load_phase(D, phase, rx=None):
    """(segments, wakes, (t0, t1), tree pids, roles) of one phase, as analyze.py reads it."""
    th = find(D, f"perf.{phase}.timehist.txt")
    pids = phase_pids(D, phase)
    segments, span, extra = A.load_rows(th, pids, rx)
    tree = pids | set(extra)
    wk = find(D, f"perf.{phase}.wakeups.txt")
    report = json.load(open(os.path.join(D, "report.json")))
    # 9.5 D40: for thunderbird-send the recorded switch-out state decides a wake, as analyze.py reads it
    by_state = report.get("app") in A.STATE_WAKE_APPS and any(r.state for r in segments)
    wakes, _ = A.merge_resumes(segments, A.load_all_wakeups(wk, tree), None, by_state)
    return segments, wakes, span, tree, A.pid_roles(D, phase)


def load_wakers(D, phase, tree):
    """wakee tid -> sorted [(t, waker comm, waker tid, waker pid)] for every wakee in the tree."""
    out = {}
    with A.open_text(find(D, f"perf.{phase}.wakeups.txt")) as handle:
        for line in handle:
            m = WAKE.match(line)
            if not m:
                continue
            t, _, waker, wakee = m.groups()
            km = A.TASK.match(wakee.strip())
            if not km:
                continue
            ktid = int(km.group(2))
            kpid = int(km.group(3)) if km.group(3) else ktid
            if kpid not in tree:
                continue
            wm = A.TASK.match(waker.strip())
            if wm:
                wtid = int(wm.group(2)); wpid = int(wm.group(3)) if wm.group(3) else wtid; wcomm = wm.group(1)
            else:
                wtid = wpid = -1; wcomm = waker.strip()
            out.setdefault(ktid, []).append((float(t), wcomm, wtid, wpid))
    for v in out.values():
        v.sort()
    return out


_TS = {}


def waker_of(wakers, row, prev_t_in):
    """The last wakeup row for the wake's thread after its previous wake and at or before its schedule-in (the
    window merge_resumes uses); None where there is none."""
    ev = wakers.get(row.tid, [])
    key = (id(wakers), row.tid)
    if key not in _TS:
        _TS[key] = [e[0] for e in ev]
    ts = _TS[key]
    hi = bisect.bisect_right(ts, row.t_in + A.EPS)
    lo = bisect.bisect_right(ts, prev_t_in) if prev_t_in is not None else 0
    return ev[hi - 1] if hi > lo else None


def attach_wakers(wakes, wakers):
    """[(row, waker or None)] in t_in order."""
    prev, out = {}, []
    for r in wakes:
        out.append((r, waker_of(wakers, r, prev.get(r.tid))))
        prev[r.tid] = r.t_in
    return out


def pct(v, q):
    return A.pct(v, q)


def runs_between_blocks(segments):
    """Per thread, the CPU between voluntary blocks: consecutive segments of one thread joined while the switch-out
    state of the earlier one is R (preempted, still runnable); a segment ending in any other state ends the stretch.
    Returns tid -> [(t_start, t_end, cpu_ms)]. Rows without a recorded state end a stretch (none is assumed)."""
    by = {}
    cur = {}
    for r in segments:
        c = cur.get(r.tid)
        if c is None:
            c = [r.t_in, r.t_end, 0.0]
        c[1] = r.t_end; c[2] += r.run
        if r.state[:1] == "R":
            cur[r.tid] = c
        else:
            by.setdefault(r.tid, []).append(tuple(c)); cur.pop(r.tid, None)
    for tid, c in cur.items():
        by.setdefault(tid, []).append(tuple(c))
    return by
