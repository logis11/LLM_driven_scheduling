#!/usr/bin/env python3
"""A replayed application alone on the lane against its own record (13.3 spec, decision 21; plan step 1.7).

alone.py <worktree> <entry> <repeat> <phase> <out-dir> [--sim PATH] [--boot PATH] [--closed-edges] [--keep-trace]

The entry's stream of one pooled repeat, the phase read whole — from its first quiescent point to its end (D2) — is
compiled to its thread tasks (dataset/tools/wlc/threads.py, the slice given in place of a seeded draw), alone in the
file, and run in the simulator under the boot default. The trace is read by the harness's reader and primitives. The
record is the same repeat's stream, the application alone on its pinned CPU (13.3 spec, decision 3). Written to
<out-dir>/<entry>-r<NN>-<phase>.json:

  replay     what the replay must reproduce exactly — per thread its CPU and its runs, the run file's against the
             trace's; the WAKEs the threads send; every WAIT but each thread's last completed;
  timing     what the simulator's scheduling sets and the record's set by Linux — each run's wait from its wake to its
             first schedule-in (the record's `t_in - ready`, the trace's `ready_wait` rows), per thread and pooled;
             the keystrokes' latency to the input-serving thread's service (the record's served run's `t_in` less
             the X server's wake, the trace's `input_latency` rows); the outside events' and the input-serving
             thread's timer wakes' latency to its service (D17: the record's served run's `t_in` less the seed's
             `ready`, the trace's `app_latency` rows); the last run's end against the record's.
"""

import argparse
import collections
import json
import pathlib
import subprocess
import sys
import time


def pct(vals, qs=(0.5, 0.9, 0.99)):
    v = sorted(vals)
    return {f"p{round(q * 100)}": (v[min(len(v) - 1, int(q * len(v)))] if v else None) for q in qs} | \
        {"n": len(v), "max": v[-1] if v else None}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("worktree")
    ap.add_argument("entry")
    ap.add_argument("repeat", type=int)
    ap.add_argument("phase")
    ap.add_argument("out")
    ap.add_argument("--sim", default=None)
    ap.add_argument("--boot", default=None)
    ap.add_argument("--keep-trace", action="store_true")
    ap.add_argument("--closed-edges", action="store_true", help="the comparison: every recorded wake between threads a WAKE (the form D10 replaced)")
    a = ap.parse_args()
    W = pathlib.Path(a.worktree)
    sys.path[:0] = [str(W / "dataset" / "tools"), str(W / "harness" / "tools")]
    from wlc import compiler, threads
    from wlc.linter import lint_canonical, load_schema
    from harness.primitives import compute
    from harness.reader import read_run_file, read_trace

    reg = threads.registry()[a.entry]
    asset = next(x for x in reg["assets"] if x.get("repeat") == a.repeat and a.phase in x.get("phases", {}))
    if a.phase == "job":
        return batch(a, W, threads, compiler, lint_canonical, load_schema, compute, read_run_file, read_trace, asset)
    doc = threads._load(asset["name"])
    ph = doc["phases"][a.phase]
    q = 0 if a.phase == "launch" else threads._next_quiescent(ph["busy"], 0)   # a launch from its own start (D13)
    span = ph["span_us"]
    take = span - q
    slices = [{"file_from": 0, "take": take, "asset": asset["name"], "repeat": a.repeat, "phase": a.phase,
               "q": q, "end": span}]
    timeline = type("T", (), {"seed": 0, "duration_us": take, "input": []})()
    task = {"id": "app", "name": "app", "archetype": a.entry, "arrive": 0, "depart": take, "count": 1}
    entry = None
    import yaml
    lib = yaml.safe_load((W / "dataset" / "archetypes.yaml").read_text())["archetypes"]
    entry = next(e for e in lib.values() if (e.get("params") or {}).get("threads", {}).get("entry") == a.entry)
    wakes = []
    ths, head, report, processes = threads.unroll(timeline, task, "app", entry["params"], wakes, slices=slices,
                                                    closed_edges=a.closed_edges)
    builds = []
    for th in ths:
        b = compiler._TaskBuild(th.id, th.name, entry["declared_class"])
        b.arrive, b.depart, b.program, b.demand_us, b.process = 0, take, th.program, th.demand_us, th.process
        builds.append(b)
    events = [compiler._arrive_event(b) for b in builds] + \
        [{"t": t, "op": "wake", "target": tg, "channel": ch} for t, tg, ch in wakes]
    events.sort(key=lambda e: (e["t"], e["op"], e.get("id", e.get("target", ""))))
    canonical = {"meta": {"id": f"alone-{a.entry}-r{a.repeat:02d}-{a.phase}", "derived_from": "alone@0000000",
                          "sampled": {"seed": 0, "archetypes": "archetypes.yaml@0000000"}},
                 "ground_truth": [], "focus": [], "events": events,
                 "processes": [{**p, "declared_class": entry["declared_class"], "t_arrive": 0, "t_depart": take}
                               for p in processes]}
    errors = lint_canonical(canonical, load_schema(W / "dataset" / "schema" / "workload.schema.json"))
    if errors:
        raise SystemExit(f"lint: {errors[:5]}")
    out = pathlib.Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    stem = f"{a.entry}-r{a.repeat:02d}-{a.phase}" + ("-closed-edges" if a.closed_edges else "")
    wl, sch, tr = out / f"{stem}.workload.json", out / f"{stem}.schedule.json", out / f"{stem}.trace.jsonl"
    wl.write_text(json.dumps(canonical))
    boot = json.loads(pathlib.Path(a.boot or W / "harness" / "boot-defaults" / "ostep.json").read_text())
    sch.write_text(json.dumps({"workload_id": canonical["meta"]["id"], "condition": "fixed",
                               "schedule": [{"t_us": 0, "config": boot, "provenance": "fallback"}]}))
    t = time.time()
    p = subprocess.run([a.sim or str(W / "simulator" / "src" / "sim"), "--workload", str(wl), "--schedule", str(sch),
                        "--out-trace", str(tr)], capture_output=True, text=True)
    wall = time.time() - t
    if p.returncode:
        raise SystemExit(f"sim exit {p.returncode}: {p.stderr[:400]}")
    run = read_run_file(wl)
    evs = list(read_trace(tr))
    res = compute(run, evs)

    # ---- replay: the run file's against the trace's
    cpu_file = {b.id: b.demand_us for b in builds}
    runs_file = {b.id: sum(1 for i in b.program if i["op"] in ("WAIT", "WAIT_UNTIL")) - 1 for b in builds}   # D14
    cpu_tr, ready_wake, open_at = collections.Counter(), collections.Counter(), {}
    last_end = 0
    for e in evs:
        k = e["event"]
        if k == "run_start":
            open_at[e["task"]] = e["t"]
        elif k == "run_end":
            cpu_tr[e["task"]] += e["t"] - open_at.pop(e["task"])
            last_end = max(last_end, e["t"])
        elif k == "ready" and e.get("cause") == "wake":
            ready_wake[e["task"]] += 1
    short = {tid: (cpu_file[tid], cpu_tr[tid]) for tid in cpu_file if cpu_file[tid] != cpu_tr[tid]}
    unfinished = {tid: (runs_file[tid], ready_wake[tid]) for tid in runs_file if ready_wake[tid] != runs_file[tid]}
    sends = sum(1 for b in builds for i in b.program if i["op"] == "WAKE")

    # ---- timing: the record's waits against the trace's
    th_by_key = {tuple(t["key"]): t for t in ph["threads"]}
    key_of = {th.id: th.key for th in ths}
    rec_wait, sim_wait = {}, collections.defaultdict(list)
    for tid, key in key_of.items():
        t = th_by_key.get(key)
        rec_wait[tid] = [r[1] - r[0] for r in t["runs"] if q <= r[0] < span] if t else []
    for r in res.rows:
        if r["metric"] == "ready_wait" and r.get("cause") == "wake":
            sim_wait[r["entity"]].append(r["value"])
    pooled_rec = [v for vs in rec_wait.values() for v in vs]
    pooled_sim = [v for vs in sim_wait.values() for v in vs]
    busiest = sorted(cpu_file, key=lambda t: -cpu_file[t])[:8]
    per_thread = {f"{tid} {'/'.join(map(str, key_of[tid][:3]))}": {
        "cpu_us": cpu_file[tid], "runs": runs_file[tid], "record_wait_us": pct(rec_wait[tid]),
        "sim_wait_us": pct(sim_wait.get(tid, []))} for tid in busiest}
    lat_sim = [r["value"] for r in res.rows if r["metric"] == "input_latency" and r["censored"] == 0]
    cens = sum(1 for r in res.rows if r["metric"] == "input_latency" and r["censored"] == 1)
    th = ph["threads"]
    lat_rec = []
    for k in ph.get("keystrokes", []):
        if k["how"] in ("served", "placed") and k["served"] and q <= k["wake"] < span:
            vi, vr = k["served"]
            lat_rec.append(th[vi]["runs"][vr][1] - k["wake"])
    rec_last = max(r[1] + r[2] for t in th for r in t["runs"] if q <= r[0] < span) - q
    # D17: the outside events' and the input-serving thread's timer wakes' latency to its service (the record's
    # served run's `t_in` less the seed's `ready`; the trace's `app_latency` rows)
    app_rec = []
    for ev in ph.get("events", []):
        if ev["how"] == "served" and q <= th[ev["seed"][0]]["runs"][ev["seed"][1]][0] < span:
            vi, vr = ev["served"]
            app_rec.append(th[vi]["runs"][vr][1] - th[ev["seed"][0]]["runs"][ev["seed"][1]][0])
    serve_key = tuple(entry["params"]["threads"].get("serve") or ())
    seeded = {tuple(ev["seed"]) for ev in ph.get("events", [])}
    for si, t in enumerate(th):
        if tuple(t["key"]) == serve_key:   # D19: from the serving thread's own wake, its chain starting at a timer
            app_rec += [t["runs"][j][1] - t["runs"][j][0] for j in sorted(threads.timer_runs(ph, si))
                        if q <= t["runs"][j][0] < span and (si, j) not in seeded]
    app_sim = [r["value"] for r in res.rows if r["metric"] == "app_latency" and r["censored"] == 0]
    # D22: a periodic entry's jobs — each cycle of the reference thread from its start to the end of its last run
    # before the next start (the record's `t_in` plus its CPU), and the share longer than the cycle
    job_rec, miss_rec = [], 0
    cyc = ph.get("cycles")
    if cyc:
        runs = th[cyc[0]]["runs"]
        starts = [j for j in cyc[1] if q <= runs[j][0] < span]
        for c0, c1 in zip(starts, starts[1:]):
            end = max(runs[j][1] + runs[j][2] for j in range(c0, c1))
            job_rec.append(end - runs[c0][0])
            miss_rec += job_rec[-1] > runs[c1][0] - runs[c0][0]
    jobs = [r for r in res.rows if r["metric"] == "job" and r.get("value") is not None]
    job_sim = [r["value"] for r in jobs]
    miss_sim = sum(r["value"] > r["period_us"] for r in jobs)
    app_cens = sum(1 for r in res.rows if r["metric"] == "app_latency" and r["censored"] == 1)

    # ---- lag: how far each thread runs behind its record — at each WAIT that opens a run, the trace's ready line
    # (the k-th ready(wake) line completes the k-th WAIT) less the file time the record shows the run ready
    lines = collections.defaultdict(list)
    for e in evs:
        if e["event"] == "ready" and e.get("cause") == "wake":
            lines[e["task"]].append(e["t"])
    lag, lag_t = {}, {}
    for th_ in ths:
        got = [(rec_t, lines[th_.id][k]) for k, rec_t in enumerate(th_.wait_record)
               if rec_t is not None and k < len(lines[th_.id])]
        lag[th_.id] = [s - r for r, s in got]
        lag_t[th_.id] = got
    pooled_lag = [v for vs in lag.values() for v in vs]
    outside = {th_.id: sum(1 for i in th_.program if i["op"] == "WAIT_UNTIL"
                           or (i["op"] == "WAIT" and "@" not in i["channel"])) - 1 for th_ in ths}
    app = run.apps.get("app", {})
    path_ids = [app.get("deliver")] + [t for t in key_of if key_of[t][2] == "Compositor" and key_of[t][0] == "renderer"] \
        + [app.get("serve")]
    by_window = {}
    for tid in [t for t in path_ids if t]:
        win = collections.defaultdict(list)
        for r, s in lag_t[tid]:
            win[r // 100_000_000].append(s - r)
        by_window[f"{tid} {'/'.join(map(str, key_of[tid][:3]))}"] = [pct(v, (0.5,)) for _k, v in sorted(win.items())]
    lag_summary = {
        "pooled_us": pct(pooled_lag), "share_over_1ms": round(sum(v > 1000 for v in pooled_lag) / len(pooled_lag), 4),
        "share_over_10ms": round(sum(v > 10000 for v in pooled_lag) / len(pooled_lag), 4),
        "by_100s_window_on_the_keystroke_path": by_window,
        "threads_by_median_lag": [(f"{t} {'/'.join(map(str, key_of[t][:3]))}", pct(v)) for t, v in
                                  sorted(lag.items(), key=lambda kv: -(sorted(kv[1])[len(kv[1]) // 2] if kv[1] else 0))[:8]],
        "threads_never_woken_from_outside": sorted(f"{t} {'/'.join(map(str, key_of[t][:3]))}" for t in outside
                                                   if outside[t] == 0 and runs_file[t] > 0),
    }
    summary = {
        "entry": a.entry, "repeat": a.repeat, "phase": a.phase, "record_from_us": q, "span_us": take,
        "file": {"tasks": len(builds), "processes": len(processes), "wake_events": len(wakes) + sum(1 for b in builds for i in b.program if i["op"] == "WAIT_UNTIL"), "wakes_sent": sends,
                 "bytes": wl.stat().st_size, "keystrokes_marked": report["keystrokes_marked"],
                 "events_marked": report.get("events_marked"), "timers_marked": report.get("timers_marked"),
                 "cycles_marked": report.get("cycles_marked")},
        "sim": {"exit": p.returncode, "wall_s": round(wall, 2), "trace_lines": len(evs), "guards": res.guards[:10],
                "guard_count": len(res.guards)},
        "replay": {"cpu_us_file": sum(cpu_file.values()), "cpu_us_trace": sum(cpu_tr.values()),
                   "threads_cpu_differ": dict(list(short.items())[:10]), "threads_cpu_differ_n": len(short),
                   "threads_with_runs_unended": dict(list(unfinished.items())[:10]),
                   "threads_with_runs_unended_n": len(unfinished)},
        "timing": {"wait_us_record": pct(pooled_rec), "wait_us_sim": pct(pooled_sim),
                   "busiest_threads": per_thread,
                   "keystroke_latency_us_record": pct(lat_rec), "keystroke_latency_us_sim": pct(lat_sim),
                   "keystroke_rows_censored": cens,
                   "app_latency_us_record": pct(app_rec), "app_latency_us_sim": pct(app_sim),
                   "app_rows_censored": app_cens,
                   "job_us_record": pct(job_rec), "job_us_sim": pct(job_sim),
                   "job_miss_record": round(miss_rec / len(job_rec), 5) if job_rec else None,
                   "job_miss_sim": round(miss_sim / len(job_sim), 5) if job_sim else None,
                   "last_run_end_us": {"record": rec_last, "sim": last_end}},
        "lag": lag_summary,
    }
    (out / f"{stem}.json").write_text(json.dumps(summary, indent=1))
    if not a.keep_trace:
        tr.unlink()
    print(json.dumps(summary, indent=1)[:6000])


def batch(a, W, threads, compiler, lint_canonical, load_schema, compute, read_run_file, read_trace, asset):
    """A batch job (D29–D31) alone on the lane: the repeat's job whole, from 0 s, its threads exiting after their last
    runs. replay: per thread its CPU, every hand-off WAIT answered, every thread exited. timing: each run's wait from
    ready to its first schedule-in, the record's against the trace's (`ready_wait` rows of every cause); the job's
    end — the record's last run's `t_in` plus its CPU, the trace's last `task_end` — and its turnaround row (D31)."""
    import yaml
    lib = yaml.safe_load((W / "dataset" / "archetypes.yaml").read_text())["archetypes"]
    entry = next(e for e in lib.values() if (e.get("params") or {}).get("threads", {}).get("entry") == a.entry)
    ph = threads._load(asset["name"])["phases"]["job"]
    horizon = 2 * max(r[1] + r[2] for t in ph["threads"] for r in t["runs"])
    timeline = type("T", (), {"seed": 0, "duration_us": None, "input": []})()
    task = {"id": "app", "name": "app", "archetype": a.entry, "arrive": 0, "depart": None, "count": 1,
            "bind": {"total_work": "whole"}}
    ths, head, report, processes = threads.unroll_batch(timeline, task, "app", entry["params"], [],
                                                        asset_name=asset["name"])
    builds = []
    for th in ths:
        b = compiler._TaskBuild(th.id, th.name, entry["declared_class"])
        b.arrive, b.depart, b.program, b.demand_us, b.process = 0, None, th.program, th.demand_us, th.process
        builds.append(b)
    # the window's end, the latest pinned time (the harness's reader): a task of one RUN arriving at twice the
    # record's end, after the job
    events = sorted((compiler._arrive_event(b) for b in builds), key=lambda e: e["id"]) + [
        {"t": horizon, "op": "arrive", "id": "horizon", "name": "horizon", "declared_class": "normal",
         "program": [{"op": "RUN", "us": 1}, {"op": "EXIT"}]}]
    canonical = {"meta": {"id": f"alone-{a.entry}-r{a.repeat:02d}-job", "derived_from": "alone@0000000",
                          "sampled": {"seed": 0, "archetypes": "archetypes.yaml@0000000"}},
                 "ground_truth": [], "focus": [], "events": events,
                 "processes": [{**p, "declared_class": entry["declared_class"], "t_arrive": 0} for p in processes]}
    errors = lint_canonical(canonical, load_schema(W / "dataset" / "schema" / "workload.schema.json"))
    if errors:
        raise SystemExit(f"lint: {errors[:5]}")
    out = pathlib.Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    stem = f"{a.entry}-r{a.repeat:02d}-job"
    wl, sch, tr = out / f"{stem}.workload.json", out / f"{stem}.schedule.json", out / f"{stem}.trace.jsonl"
    wl.write_text(json.dumps(canonical))
    boot = json.loads(pathlib.Path(a.boot or W / "harness" / "boot-defaults" / "ostep.json").read_text())
    sch.write_text(json.dumps({"workload_id": canonical["meta"]["id"], "condition": "fixed",
                               "schedule": [{"t_us": 0, "config": boot, "provenance": "fallback"}]}))
    t = time.time()
    p = subprocess.run([a.sim or str(W / "simulator" / "src" / "sim"), "--workload", str(wl), "--schedule", str(sch),
                        "--out-trace", str(tr)], capture_output=True, text=True)
    wall = time.time() - t
    if p.returncode:
        raise SystemExit(f"sim exit {p.returncode}: {p.stderr[:400]}")
    run = read_run_file(wl)
    evs = list(read_trace(tr))
    res = compute(run, evs)
    cpu_file = {b.id: b.demand_us for b in builds}
    cpu_tr, open_at, ended = collections.Counter(), {}, {}
    for e in evs:
        if e.get("task") == "horizon":
            continue
        if e["event"] == "run_start":
            open_at[e["task"]] = e["t"]
        elif e["event"] == "run_end":
            cpu_tr[e["task"]] += e["t"] - open_at.pop(e["task"])
        elif e["event"] == "task_end":
            ended[e["task"]] = (e["t"], e.get("reason"))
    short = {tid: (cpu_file[tid], cpu_tr[tid]) for tid in cpu_file if cpu_file[tid] != cpu_tr[tid]}
    not_exited = sorted(tid for tid in cpu_file if ended.get(tid, (None, None))[1] != "exit")
    th = ph["threads"]
    rec_wait = [r[1] - r[0] for t in th for r in t["runs"]]
    sim_wait = [r["value"] for r in res.rows if r["metric"] == "ready_wait" and r["entity"] != "horizon"]
    rec_end = max(r[1] + r[2] for t in th for r in t["runs"])
    rows = {r["metric"]: r["value"] for r in res.rows if r["entity"] == "app"}
    blocks = sum(1 for b in builds for i in b.program if i["op"] == "SLEEP")
    summary = {
        "entry": a.entry, "repeat": a.repeat, "phase": "job",
        "file": {"tasks": len(builds), "processes": len(processes), "wakes_sent": sum(
            1 for b in builds for i in b.program if i["op"] == "WAKE"), "handoff_waits": sum(
            1 for b in builds for i in b.program if i["op"] == "WAIT"), "sleeps": blocks, "bytes": wl.stat().st_size},
        "sim": {"exit": p.returncode, "wall_s": round(wall, 2), "trace_lines": len(evs), "guards": res.guards[:10],
                "guard_count": len(res.guards)},
        "replay": {"cpu_us_file": sum(cpu_file.values()), "cpu_us_trace": sum(cpu_tr.values()),
                   "threads_cpu_differ": dict(list(short.items())[:10]), "threads_cpu_differ_n": len(short),
                   "threads_not_exited": not_exited[:10], "threads_not_exited_n": len(not_exited)},
        "timing": {"wait_us_record": pct(rec_wait), "wait_us_sim": pct(sim_wait),
                   "job_end_us": {"record": rec_end, "sim": max((t for t, _r in ended.values()), default=None)},
                   "instance_rows": {k: rows.get(k) for k in ("arrival", "cpu_delivered", "demand", "completed",
                                                              "turnaround")}},
    }
    (out / f"{stem}.json").write_text(json.dumps(summary, indent=1))
    if not a.keep_trace:
        tr.unlink()
    print(json.dumps(summary, indent=1))


if __name__ == "__main__":
    main()
