#!/usr/bin/env python3
"""Does reweighting improve performance? A standalone check on branch exp/cfs-weights.

    perf_eval.py --files c2-p1a,c7-office,… --out DIR
                 [--conditions fixed,focus,random,mlfq] [--seeds 1,2,3]
                 [--responses STORE.jsonl --offline]   # adds llm when given
                 [--context-switch-us N] [--max-mb 20]

It uses none of RQ0's judging: no scoring spec, no oracle normalisation, no K-of-N. The coreset files
supply CPU usage patterns. Each run is the daemon's schedule plus the simulator's trace. This program
measures performance from the trace itself and compares every condition with `fixed` (CFS, every task at
weight 100: the same scheduler, knowing nothing).

Measured per run (from the trace's lines alone):

- `fg_wake_*`: wakeup latency of a task while it holds the focus (the workload's focus track, which
  the recognizer also sees). The latency runs from the `ready` line that makes the task runnable to
  its next `run_start`. A `ready` the running holder writes inside its occupancy is not a wait.
- `fg_delay_s`: the time a task holding the focus was runnable but not on the lane, preemptions
  included — Linux's schedstat run_delay, over the focus windows. Wakeup preemption serves a waking
  foreground task at once under CFS whatever the weights, so wakeup latency barely moves. What a
  weight changes is the share under sustained contention: a foreground with more work queued than its
  share covers stays runnable and waits. This is where that shows.
- `fg_cont_*`: the same latency over the contended wakes alone — those where another task held the
  lane at the wake. This is the headline: a file's foreground often runs alone most of the time, and a
  p99 over every wake then hides the stretch where scheduling decides anything.
- `all_wake_p99`: the same latency over every task.
- `miss_rate`: missed `deadline` lines over all deadline lines (the periodic jobs: frames, audio, calls).
- `bg_cpu_s`: lane time received by the tasks that never hold the focus (the background work).
- `turnaround_s`: the mean arrive-to-exit time of the tasks that exit (builds, renders, jobs).
- `switches`: handovers of the lane to a different task.
- `frame_*`: end-to-end latency of the multi-stage periodic pipelines (a game's frame chain). A chain
  is read from the programs: a task with a TIMER, then the single WAKE target of each stage in turn,
  to the stage that wakes nobody. Frame k runs from the head's k-th `ready(timer_tick)` to the last
  stage's k-th completion of its RUN (its `run_end(block)`, or a `ready` it writes while holding the
  lane when its next WAIT is met at once). Chain WAKEs are never dropped, so the k-th start pairs with
  the k-th completion. `frame_late_rate` is the share of frames longer than the head's period.
  Single-stage periodic tasks (audio, video playback) are left to `miss_rate`.

Conditions:
- `fixed`, `focus`, `random`, and `llm` (when given) are the daemon's own conditions.
- `mlfq` is `main`'s scheduler (the OSTEP boot default, MLFQ), for reference.

Output: DIR/runs.csv (one row per run) and DIR/summary.md (each condition against fixed per file, and
the count of files improved). One run at a time, each simulator capped (`--mem-gb`).
"""

import argparse
import bisect
import collections
import csv
import json
import os
import pathlib
import resource
import subprocess
import sys

REPO = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "daemon"))
import daemon as dm  # noqa: E402

BUILD = REPO / "dataset" / "build" / "coreset-single"
CFS_BOOT = REPO / "harness" / "boot-defaults" / "cfs.json"
MLFQ_BOOT = REPO / "harness" / "boot-defaults" / "ostep.json"
FIELDS = ("workload", "condition", "seed", "fg_delay_s", "fg_wakes", "fg_contended", "fg_cont_p50_us", "fg_cont_p99_us",
          "fg_wake_p50_us", "fg_wake_p99_us", "fg_wake_max_us",
          "all_wake_p99_us", "deadlines", "miss_rate", "bg_cpu_s", "exited", "turnaround_s", "switches",
          "frames", "frame_p50_us", "frame_p99_us", "frame_late_rate", "frames_incomplete")


def pct(v, p):
    if not v:
        return None
    v = sorted(v)
    return v[min(len(v) - 1, int(len(v) * p))]


def _flat(program):
    out = []
    for op in program:
        out.extend(_flat(op["body"]) if op["op"] == "LOOP" else [op])
    return out


class Chains:
    """The multi-stage periodic pipelines: head (has a TIMER) → the single WAKE target of each stage."""

    def __init__(self, doc):
        progs = {e["id"]: _flat(e["program"]) for e in doc.get("events", []) if e.get("op") == "arrive"}
        self.chains = []
        for head, ops in sorted(progs.items()):
            timers = [o for o in ops if o["op"] == "TIMER"]
            if len(timers) != 1:
                continue
            chain, cur = [head], head
            while True:
                wakes = [o for o in progs.get(cur, []) if o["op"] == "WAKE"]
                if len(wakes) != 1 or wakes[0]["target"] in chain or wakes[0]["target"] not in progs:
                    break
                cur = wakes[0]["target"]
                chain.append(cur)
            if len(chain) > 1:
                self.chains.append({"head": head, "last": chain[-1], "period": timers[0]["period_us"],
                                    "stages": len(chain)})


class Focus:
    """Is task `sid` holding the focus at t? A focus window names a task or a process; a replayed thread
    holds it while its process does."""

    def __init__(self, doc):
        self.key = {}
        for e in doc.get("events", []):
            if e.get("op") == "arrive":
                self.key[e["id"]] = ("process", e["process"]) if e.get("process") else ("task", e["id"])
        self.win = collections.defaultdict(list)
        for w in doc.get("focus") or []:
            k = ("process", w["process"]) if "process" in w else ("task", w["task"])
            self.win[k].append((int(w["t_start"]), int(w["t_end"])))
        for v in self.win.values():
            v.sort()
        self.holders = {sid for sid, k in self.key.items() if k in self.win}

    def at(self, sid, t):
        v = self.win.get(self.key.get(sid))
        if not v:
            return False
        i = bisect.bisect_right(v, (t, float("inf"))) - 1
        return i >= 0 and v[i][0] <= t < v[i][1]


def measure(trace, focus, chains=None):
    """The run's metrics, streamed from the trace."""
    heads = {c["head"]: c for c in (chains.chains if chains else [])}
    lasts = {c["last"]: c for c in (chains.chains if chains else [])}
    starts = {c["head"]: collections.deque() for c in heads.values()}
    flat, late = [], 0
    holder, waiting = None, {}
    fg, fgc, allw = [], [], []
    fg_delay = 0
    deadlines = missed = 0
    cpu = collections.Counter()
    start, arrive, ends = {}, {}, []
    switches, last = 0, None
    with open(trace) as f:
        for line in f:
            e = json.loads(line)
            ev = e["event"]
            if ev in ("ready", "run_end") and e["task"] in lasts:     # a frame's last stage finishing
                c = lasts[e["task"]]
                if (ev == "run_end" and e["reason"] == "block") or (ev == "ready" and holder == e["task"]):
                    q = starts[c["head"]]
                    if q:
                        lat = e["t"] - q.popleft()
                        flat.append(lat)
                        late += lat > c["period"]
            if ev == "ready" and e["task"] in heads and e["cause"] == "timer_tick":
                starts[e["task"]].append(e["t"])                       # a frame begins
            if ev == "ready":
                sid = e["task"]
                if sid != holder and sid not in waiting:
                    waiting[sid] = (e["t"], True, holder is not None)   # a wake; contended if the lane is held
            elif ev == "run_end":
                sid = e["task"]
                cpu[sid] += e["t"] - start.pop(sid, e["t"])
                holder = None
                if e["reason"] == "preempt":
                    waiting[sid] = (e["t"], False, True)       # runnable again, not a wake
            elif ev == "run_start":
                sid, t = e["task"], e["t"]
                holder, start[sid] = sid, t
                if sid != last:
                    switches += 1
                last = sid
                w = waiting.pop(sid, None)
                if w and focus.at(sid, w[0]):
                    fg_delay += t - w[0]
                if w and w[1]:
                    allw.append(t - w[0])
                    if focus.at(sid, w[0]):
                        fg.append(t - w[0])
                        if w[2]:
                            fgc.append(t - w[0])
            elif ev == "deadline":
                deadlines += 1
                missed += not e["met"]
            elif ev == "task_arrive":
                arrive[e["task"]] = e["t"]
            elif ev == "task_end":
                waiting.pop(e["task"], None)
                if e["reason"] == "exit" and e["task"] in arrive:
                    ends.append(e["t"] - arrive[e["task"]])
    bg = sum(c for sid, c in cpu.items() if sid not in focus.holders)
    return {"fg_delay_s": round(fg_delay / 1e6, 6), "fg_wakes": len(fg), "fg_contended": len(fgc), "fg_cont_p50_us": pct(fgc, .5),
            "fg_cont_p99_us": pct(fgc, .99), "fg_wake_p50_us": pct(fg, .5), "fg_wake_p99_us": pct(fg, .99),
            "fg_wake_max_us": max(fg) if fg else None, "all_wake_p99_us": pct(allw, .99),
            "deadlines": deadlines, "miss_rate": round(missed / deadlines, 6) if deadlines else None,
            "bg_cpu_s": round(bg / 1e6, 3), "exited": len(ends),
            "turnaround_s": round(sum(ends) / len(ends) / 1e6, 3) if ends else None, "switches": switches,
            "frames": len(flat), "frame_p50_us": pct(flat, .5), "frame_p99_us": pct(flat, .99),
            "frame_late_rate": round(late / len(flat), 6) if flat else None,
            "frames_incomplete": sum(len(q) for q in starts.values()) if heads else None}


def run(wid, doc, condition, seed, a, out, llm):
    workload = str((BUILD / f"{wid}.workload.json").resolve())
    if condition == "mlfq":
        schedule, _ = dm.run(doc, "fixed", json.loads(MLFQ_BOOT.read_text()), context_switch_us=a.context_switch_us)
    else:
        schedule, _ = dm.run(doc, condition, json.loads(CFS_BOOT.read_text()), seed=seed,
                             context_switch_us=a.context_switch_us, llm=llm if condition == "llm" else None)
    d = out / "runs" / wid
    d.mkdir(parents=True, exist_ok=True)
    name = condition + (f"-s{seed}" if seed is not None else "")
    s, t = d / f"{name}.schedule.json", d / f"{name}.trace.jsonl"
    s.write_text(json.dumps(schedule))
    mem = int(a.mem_gb * (1 << 30))
    p = subprocess.run([a.sim, "--workload", workload, "--schedule", str(s), "--out-trace", str(t)],
                       stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, text=True,
                       preexec_fn=lambda: resource.setrlimit(resource.RLIMIT_AS, (mem, mem)))
    if p.returncode != 0:
        raise SystemExit(f"{wid} {name}: simulator exit {p.returncode}: {p.stderr.strip()[-300:]}")
    m = measure(t, Focus(doc), Chains(doc))
    t.unlink()
    return {"workload": wid, "condition": condition, "seed": "" if seed is None else seed, **m}


def better(cond, base, key, lower=True):
    """+1 better, -1 worse, 0 same or not measurable — a 1 % band counts as the same."""
    x, y = cond.get(key), base.get(key)
    if x is None or y is None or x == "" or y == "":
        return 0
    x, y = float(x), float(y)
    if abs(x - y) <= 0.01 * max(abs(y), 1e-9):
        return 0
    return (1 if x < y else -1) if lower else (1 if x > y else -1)


def summarize(rows, conditions):
    by = collections.defaultdict(list)
    for r in rows:
        by[(r["workload"], r["condition"])].append(r)

    def mean(rs, k):
        v = [float(r[k]) for r in rs if r[k] not in (None, "")]
        return sum(v) / len(v) if v else None
    keys = ("fg_delay_s", "fg_cont_p99_us", "fg_wake_p99_us", "all_wake_p99_us", "miss_rate", "bg_cpu_s", "turnaround_s", "switches")
    agg = {(w, c): {k: mean(rs, k) for k in keys} for (w, c), rs in by.items()}
    files = sorted({w for w, _ in agg})
    lines = ["# Reweighting against fixed (CFS, every task at 100)", "",
             "Each cell is the condition's value; ▲ better than fixed, ▼ worse, = within 1 %. Lower is better "
             "for latency, miss rate, turnaround and switches; higher for background CPU. `random` is the mean "
             "over its seeds.", ""]
    tally = {c: collections.Counter() for c in conditions if c != "fixed"}
    for w in files:
        base = agg.get((w, "fixed"))
        if not base:
            continue
        lines += [f"## {w}", "", "| condition | fg delay s | fg contended p99 µs | fg wake p99 µs | all wake p99 µs | miss rate | bg CPU s | turnaround s | switches |",
                  "|---|---|---|---|---|---|---|---|---|"]
        for c in conditions:
            v = agg.get((w, c))
            if not v:
                continue
            cells = []
            for k in keys:
                lower = k != "bg_cpu_s"
                mark = "" if c == "fixed" else {1: " ▲", -1: " ▼", 0: " ="}[better(v, base, k, lower)]
                cells.append("–" if v[k] is None else f"{v[k]:.6g}{mark}")
            lines.append(f"| {c} | " + " | ".join(cells) + " |")
            if c != "fixed":
                tally[c]["delay"] += better(v, base, "fg_delay_s") > 0
                tally[c]["delay_worse"] += better(v, base, "fg_delay_s") < 0
                tally[c]["fg"] += better(v, base, "fg_cont_p99_us") > 0
                tally[c]["fg_worse"] += better(v, base, "fg_cont_p99_us") < 0
                tally[c]["miss"] += better(v, base, "miss_rate") > 0
                tally[c]["miss_worse"] += better(v, base, "miss_rate") < 0
                tally[c]["bg_worse"] += better(v, base, "bg_cpu_s", lower=False) < 0
        lines.append("")
    head = ["## Files improved against fixed", "",
            "| condition | fg delay better | worse | fg contended p99 better | worse | miss rate better | worse | bg CPU lower |",
            "|---|---|---|---|---|---|---|---|"]
    for c, t in tally.items():
        head.append(f"| {c} | {t['delay']} | {t['delay_worse']} | {t['fg']} | {t['fg_worse']} | {t['miss']} | {t['miss_worse']} | {t['bg_worse']} |")
    return "\n".join(lines[:4] + head + [""] + lines[4:]) + "\n"


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--files", default="all", help="comma-separated workload ids, or `all` (every core file under --max-mb)")
    ap.add_argument("--out", required=True)
    ap.add_argument("--conditions", default="fixed,focus,random,mlfq")
    ap.add_argument("--seeds", default="1,2,3")
    ap.add_argument("--responses", default=None)
    ap.add_argument("--offline", action="store_true")
    ap.add_argument("--model", default=dm.DEFAULT_MODEL, help="llm: the model")
    ap.add_argument("--effort", default="medium", choices=dm.EFFORTS, help="llm: output_config.effort")
    ap.add_argument("--context-switch-us", type=int, default=None)
    ap.add_argument("--max-mb", type=float, default=20)
    ap.add_argument("--mem-gb", type=float, default=3.5)
    ap.add_argument("--sim", default=str(REPO / "simulator" / "src" / "sim"))
    a = ap.parse_args(argv)

    conditions = a.conditions.split(",")
    if a.responses and "llm" not in conditions:
        conditions.append("llm")
    llm = ({"store": dm.ResponseStore(a.responses, a.offline), "model": a.model, "effort": a.effort,
            "call": dm.call_claude} if a.responses else None)
    if a.files == "all":
        files = sorted(p.name[:-len(".workload.json")] for p in BUILD.glob("*.workload.json")
                       if "@" not in p.name and p.stat().st_size <= a.max_mb * 1e6)
    else:
        files = a.files.split(",")
    out = pathlib.Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    rows_path = out / "runs.csv"
    done = set()
    rows = []
    if rows_path.exists():                                  # resume: a run already measured is kept
        with open(rows_path) as f:
            rows = list(csv.DictReader(f))
        done = {(r["workload"], r["condition"], str(r["seed"])) for r in rows}
    with open(rows_path, "a", newline="") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS)
        if not done:
            w.writeheader()
        for wid in files:
            path = BUILD / f"{wid}.workload.json"
            if os.path.getsize(path) > a.max_mb * 1e6:
                print(f"{wid}: over {a.max_mb} MB, skipped", file=sys.stderr)
                continue
            doc = json.loads(path.read_text())
            for c in conditions:
                for seed in ([int(s) for s in a.seeds.split(",")] if c in dm.DRAWING else [None]):
                    if (wid, c, "" if seed is None else str(seed)) in done:
                        continue
                    r = run(wid, doc, c, seed, a, out, llm)
                    w.writerow(r)
                    f.flush()
                    rows.append({k: ("" if v is None else v) for k, v in r.items()})
            del doc
            print(f"{wid} done", file=sys.stderr)
    (out / "summary.md").write_text(summarize(rows, conditions))
    return 0


if __name__ == "__main__":
    sys.exit(main())
