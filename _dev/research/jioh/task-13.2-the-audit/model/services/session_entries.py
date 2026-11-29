"""The four session entries' released records read for what merging their processes and threads into one task can
change (13.2 spec, decision 2): GNOME Shell (`compositor-shell`), the PipeWire stack (`audio-server`), systemd's
two managers (`service-manager`), dbus-daemon's two buses (`message-bus`).

One repeat directory of meas-ci:session:2026-09-24 is read through the campaign's own analyzer
(dataset/tools/meas/session/analyze.py, analyze_phase with keep_rows) — its wakes, its cron-session and cause rules —
and for each entry, over the rows the carried components are built from (`kept`) and over every row (`all`):

- per thread (instance/comm/tid): wakes, CPU, the longest run of one wake;
- coupling: wakes of one thread that arrive while another thread of the same entry is runnable (on the CPU or
  waiting for it) — in one merged task such a wake waits behind the other thread's work; split by whether the other
  thread is of another instance (another process: a merge of services) or of the same one; with the time the other
  thread still had to run;
- concurrency: the share of the entry's busy time with two or more of its threads runnable;
- wakes between threads of the entry (from the wakeup rows): the thread that woke another of the same entry.

The four entries were pinned together to one CPU (the campaign's D10, D21), so the records show runnable overlap,
never two threads running at once.

Usage: python3 -I session_entries.py <repeat-dir> [--json out.json]
"""

import argparse
import bisect
import gzip
import json
import os
import re
import sys
from collections import defaultdict

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), *([".."] * 6)))
sys.path.insert(0, os.path.join(REPO, "dataset", "tools"))

from meas.session import analyze as sa  # noqa: E402

WAKE = re.compile(r"^\s*(\d+\.\d+)\s+\[(\d+)\]\s+(.*?)\s+awakened:\s+(.*?)\s*$")
TASK = re.compile(r"^(.*)\[(\d+)(?:/(\d+))?\]$")
SLICE_MS = 10.0


def coupling(rows, inst_of):
    rows = sorted(rows, key=lambda r: r.t_wake)
    starts = [r.t_wake for r in rows]
    maxlen = max((r.t_end - r.t_wake for r in rows), default=0)
    out = {"wakes": len(rows), "behind_other_instance": 0, "behind_same_instance_other_thread": 0,
           "remaining_ms_other_instance": [], "remaining_ms_same_instance": []}
    for r in rows:
        lo = bisect.bisect_left(starts, r.t_wake - maxlen)
        best = None
        for q in rows[lo:]:
            if q.t_wake > r.t_wake:
                break
            if q is r or q.tid == r.tid:
                continue
            if q.t_wake <= r.t_wake < q.t_end:
                rem = (q.t_end - r.t_wake) * 1000
                if best is None or rem > best[0]:
                    best = (rem, q)
        if best:
            other = inst_of(best[1].pid) != inst_of(r.pid)
            key = "other_instance" if other else "same_instance"
            out["behind_" + ("other_instance" if other else "same_instance_other_thread")] += 1
            out["remaining_ms_" + key].append(round(best[0], 4))
    return out


def busy_share_2plus(rows):
    ev = []
    for r in rows:
        if r.t_end > r.t_wake:
            ev += [(r.t_wake, 1), (r.t_end, -1)]
    ev.sort()
    k, tp, h = 0, None, defaultdict(float)
    for t, d in ev:
        if tp is not None:
            h[k] += t - tp
        tp = t
        k += d
    busy = sum(v for kk, v in h.items() if kk >= 1)
    return (round(sum(v for kk, v in h.items() if kk >= 2) / busy, 5) if busy else None), round(busy, 4)


def intra_wakes(D, pids_by_inst):
    pid_inst = {p: i for i, ps in pids_by_inst.items() for p in ps}
    p = os.path.join(D, "perf.steady.wakeups.txt.gz")
    pairs = defaultdict(int)
    if not os.path.exists(p):
        return {}
    with gzip.open(p, "rt", errors="replace") as h:
        for line in h:
            m = WAKE.match(line)
            if not m:
                continue
            a, b = TASK.match(m.group(3).strip()), TASK.match(m.group(4).strip())
            if not a or not b:
                continue
            apid = int(a.group(3) or a.group(2))
            bpid = int(b.group(3) or b.group(2))
            if apid in pid_inst and bpid in pid_inst and int(a.group(2)) != int(b.group(2)):
                pairs[f"{pid_inst[apid]}/{a.group(1)} -> {pid_inst[bpid]}/{b.group(1)}"] += 1
    return dict(sorted(pairs.items(), key=lambda kv: -kv[1]))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("dir")
    ap.add_argument("--json")
    a = ap.parse_args()
    D = a.dir
    report = json.load(open(os.path.join(D, "report.json")))
    meas_cpu = int(report.get("pin.load_cpu") or 0)
    res = sa.analyze_phase(D, "steady", meas_cpu, keep_rows=True)
    out = {"dir": os.path.basename(D), "span_s": res["span_s"], "meas_cpu": meas_cpu,
           "entry_cpus_seen": res["entry_cpus_seen"], "entries": {}}
    for e, r in res["entries"].items():
        inst = r["instances"]
        pid_inst = {p: i for i, ps in inst.items() for p in ps}
        ent = {"instances": inst}
        for label, rows in (("kept", r["_rows_kept"]), ("all", r["_rows_all"])):
            per = defaultdict(lambda: {"wakes": 0, "cpu_ms": 0.0, "max_run_ms": 0.0})
            for x in rows:
                k = f"{pid_inst.get(x.pid, '?')}/{x.comm.split('[')[0]}/{x.tid}"
                per[k]["wakes"] += 1
                per[k]["cpu_ms"] = round(per[k]["cpu_ms"] + x.run, 4)
                per[k]["max_run_ms"] = max(per[k]["max_run_ms"], x.run)
            share2, busy = busy_share_2plus(rows)
            ent[label] = {"wakes": len(rows), "cpu_ms": round(sum(x.run for x in rows), 3),
                          "runs_ge_slice": sum(1 for x in rows if x.run >= SLICE_MS),
                          "threads": dict(sorted(per.items(), key=lambda kv: -kv[1]["wakes"])),
                          "busy_s": busy, "share_busy_with_2plus_runnable": share2,
                          "coupling": coupling(rows, lambda p: pid_inst.get(p))}
        ent["wakes_between_threads_of_entry"] = intra_wakes(D, inst)
        out["entries"][e] = ent
    if a.json:
        json.dump(out, open(a.json, "w"), indent=1)
    for e, ent in out["entries"].items():
        k = ent["kept"]
        print(e, "kept wakes", k["wakes"], "cpu_ms", k["cpu_ms"], "2+ share", k["share_busy_with_2plus_runnable"],
              "behind other inst", k["coupling"]["behind_other_instance"], "behind same inst",
              k["coupling"]["behind_same_instance_other_thread"], "| all wakes", ent["all"]["wakes"],
              "behind other inst", ent["all"]["coupling"]["behind_other_instance"])


if __name__ == "__main__":
    main()
