#!/usr/bin/env python3
"""What the compiled task does when it runs alone on one CPU — the merged stream's own run/block pattern, before any
policy acts (13.2 audit, model strand, playback-and-game group).

isolated.py [--set coreset-single]

For every core-set file with a timeline under dataset/timelines/coreset/ and every task bound to one of the group's
archetypes, from dataset/build/<set>/<file>.workload.json:

- a WAIT/RUN task (chat-client, game-client, renderer-hidden): the wakes in time order, each WAIT completing at
  max(its wake, the end of the task's previous RUN), the RUN then executing at once (the task alone, a CPU always
  free). Reported: CPU share of its lifetime; wakes; the share of wakes that arrive while the task is still running
  an earlier wake's RUN (they queue behind the task's own work — the merge serialises them); the longest stretch the
  task runs without a voluntary block (a WAIT that has to wait); how many stretches reach 10 ms and 100 ms (the boot
  slice and the rows' longest slice, rule B1's entry).
- a TIMER task (video-player, audio-player, video-call): ticks on the grid arrival + k*period, the TIMER skip rule
  (metrics doc §6.2: at a TIMER, consume the latest tick at or before now, skip the earlier ones). Reported: CPU
  share; jobs; the share of jobs that complete after their deadline (the next tick) or are skipped, alone; the
  largest RUN; the longest stretch with no TIMER that has to wait (B2 keeps such a task out of the batch class
  whatever its length; reported for the record).
- a chain (game-task-chain): per-frame demand (sum of members' RUN) against the frame period; at most one member
  runnable at once while the frame's demand is under the period, by construction of the relay.

Reads only the repository's compiled dataset; no measurement. Run from the repository root with python3 -I.
"""
import argparse
import json
import pathlib
import sys

import yaml

GROUP = {"video-player", "audio-player", "video-call", "renderer-hidden", "chat-client", "game-client",
         "game-task-chain"}


def flat(program):
    out = []
    for s in program:
        if s["op"] == "LOOP":
            out.append(s)
        else:
            out.append(s)
    return out


def wait_task(prog, wakes, t0, t1, steady_from=None):
    runs = [s["us"] for s in prog if s["op"] == "RUN"]
    waits = [s for s in prog if s["op"] == "WAIT"]
    # the k-th WAIT completes on the k-th wake of its channel; the compiler emits WAIT, RUN pairs in time order
    # (zero runs are omitted, so pair by walking the program)
    seq, wi = [], 0
    i = 0
    while i < len(prog):
        s = prog[i]
        if s["op"] == "WAIT":
            run = prog[i + 1]["us"] if i + 1 < len(prog) and prog[i + 1]["op"] == "RUN" else 0
            seq.append(run)
            i += 2 if run else 1
        else:
            i += 1
    n = min(len(seq), len(wakes))
    end, queued, stretch, longest, s10, s100 = None, 0, 0, 0, 0, 0
    stretches = []
    steady = []   # stretches that start at or after steady_from (past the longest launch phase the entry carries)
    s_start = None
    for k in range(n):
        w, run = wakes[k], seq[k]
        if end is not None and w < end:
            queued += 1
            start = end
            stretch += run
        else:
            if stretch:
                stretches.append(stretch)
                if steady_from is not None and s_start >= steady_from:
                    steady.append(stretch)
            start = w
            s_start = w
            stretch = run
        end = start + run
    if stretch:
        stretches.append(stretch)
        if steady_from is not None and s_start is not None and s_start >= steady_from:
            steady.append(stretch)
    life = (t1 - t0) or 1
    extra = {}
    if steady_from is not None:
        extra = {"steady_from_s": round(steady_from / 1e6, 3), "steady_stretches": len(steady),
                 "steady_longest_stretch_ms": round(max(steady, default=0) / 1000, 3),
                 "steady_stretch_p99_ms": round(sorted(steady)[int(0.99 * (len(steady) - 1))] / 1000, 3) if steady else None,
                 "steady_stretches_ge_10ms": sum(1 for x in steady if x >= 10000)}
    return {"kind": "wait", "wakes": n, "cpu_share": round(sum(seq[:n]) / life, 6),
            "queued_share": round(queued / n, 4) if n else None,
            "longest_stretch_ms": round(max(stretches, default=0) / 1000, 3),
            "stretches_ge_10ms": sum(1 for s in stretches if s >= 10000),
            "stretches_ge_100ms": sum(1 for s in stretches if s >= 100000),
            "largest_run_ms": round(max(seq[:n], default=0) / 1000, 3), **extra}


def timer_task(prog, t0, t1):
    period = next(s["period_us"] for s in prog if s["op"] == "TIMER")
    jobs, i = [], 0
    while i < len(prog):
        if prog[i]["op"] == "TIMER":
            run = prog[i + 1]["us"] if i + 1 < len(prog) and prog[i + 1]["op"] == "RUN" else 0
            jobs.append(run)
            i += 2 if run else 1
        else:
            i += 1
    now, k_last, miss, skipped, consumed = t0, -1, 0, 0, 0
    busy, longest = 0, 0
    for run in jobs:
        # reach the TIMER at `now`: consume the latest tick at or before now (skip rule), or block until the next
        k = max(k_last + 1, (now - t0) // period) if now >= t0 + (k_last + 1) * period else k_last + 1
        tick = t0 + k * period
        if tick > now:          # a TIMER not yet due: a voluntary block
            longest = max(longest, busy)
            busy = 0
            now = tick
        skipped += k - k_last - 1
        k_last = k
        if tick >= t1:
            break
        consumed += 1
        now += run
        busy += run
        if now > tick + period:
            miss += 1
    longest = max(longest, busy)
    total = consumed + skipped
    return {"kind": "timer", "period_ms": period / 1000, "jobs": total, "cpu_share": round(sum(jobs[:consumed]) / ((t1 - t0) or 1), 5),
            "late_or_skipped_share": round((miss + skipped) / total, 4) if total else None,
            "skipped": skipped, "largest_run_ms": round(max(jobs, default=0) / 1000, 3),
            "longest_no_block_ms": round(longest / 1000, 3)}


def chain(members, period):
    runs = []
    for m in members:
        body = m["program"][0]["body"]
        runs.append(sum(s["us"] for s in body if s["op"] == "RUN"))
    return {"kind": "chain", "members": len(members), "frame_period_ms": period / 1000,
            "frame_demand_ms": round(sum(runs) / 1000, 3), "demand_over_period": round(sum(runs) / period, 3),
            "member_run_ms": [round(r / 1000, 3) for r in runs]}


def launch_max():
    import gzip
    out = {}
    for arch in GROUP:
        p = pathlib.Path("dataset") / "launch" / f"launch-{arch}.json.gz"
        if p.exists():
            d = json.load(gzip.open(p, "rt"))
            out[arch] = max(r["phase_us"] for r in d["repeats"])
    return out


LAUNCH_MAX = {}


def main():
    LAUNCH_MAX.update(launch_max())
    ap = argparse.ArgumentParser()
    ap.add_argument("--set", default="coreset-single")
    a = ap.parse_args()
    root = pathlib.Path("dataset")
    out = []
    for tl in sorted((root / "timelines" / "coreset").glob("*.timeline.yaml")):
        fid = tl.name[:-len(".timeline.yaml")]
        tasks = (yaml.safe_load(tl.read_text()) or {}).get("tasks") or []
        mine = {t["id"]: t["archetype"] for t in tasks if t.get("archetype") in GROUP}
        if not mine:
            continue
        wl = root / "build" / a.set / f"{fid}.workload.json"
        if not wl.exists():
            continue
        w = json.loads(wl.read_text())
        arrivals = [e for e in w["events"] if e["op"] == "arrive"]
        wakes = {}
        for e in w["events"]:
            if e["op"] == "wake":
                wakes.setdefault(e["target"], []).append(e["t"])
        for base, arch in mine.items():
            group = [e for e in arrivals if e["id"] == base or e["id"].startswith(base + ".")]
            if arch == "game-task-chain":
                members = sorted(group, key=lambda e: e["id"])
                period = next(s["period_us"] for s in group[0]["program"][0]["body"] if s["op"] == "TIMER") \
                    if group[0]["id"].endswith("chain.1") else \
                    next(s["period_us"] for e in group for s in e["program"][0]["body"] if s["op"] == "TIMER")
                r = chain(members, period)
                out.append({"file": fid, "task": base, "archetype": arch, **r})
                continue
            for e in group:
                prog = e["program"]
                t0, t1 = e["t"], e.get("depart") or w["meta"].get("duration_us") or e["t"]
                if any(s["op"] == "TIMER" for s in prog):
                    r = timer_task(prog, t0, t1)
                else:
                    # a task the file starts mid-file replays its launch phase first (9.10 D136); the steady part
                    # is read past the longest launch phase the entry carries
                    lmax = LAUNCH_MAX.get(arch)
                    sf = t0 + lmax if (t0 > 0 and lmax) else (t0 if t0 == 0 else None)
                    r = wait_task(prog, sorted(wakes.get(e["id"], [])), t0, t1, sf if sf is not None and sf < t1 else None)
                out.append({"file": fid, "task": e["id"], "archetype": arch, "lifetime_s": (t1 - t0) / 1e6, **r})
    json.dump(out, sys.stdout, indent=1)


if __name__ == "__main__":
    main()
