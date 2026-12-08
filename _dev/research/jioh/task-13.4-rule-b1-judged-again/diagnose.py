"""The trace diagnostics of 13.4 (spec decisions 1, 3, 5 and 7), committed before the runs they read.

Per run of the experiment spec (`experiment.yaml`, its runs listed in `<runs_dir>/<experiment>/runs.csv` by `runs.py`),
two class quantities and nothing else — no latency value, no miss count, no P99, no record or score:

  1. each task's CPU and the part of it received in the batch class (`tasks.csv.gz`): per application instance and
     task name, the tasks' count, their CPU and their batch-class CPU; per thread for every thread of a scored
     application;
  2. per scored term, the count of its wakes that met a batch-class thread on their path (`terms.csv`): the wakes, how
     many were followed to their service, and how many met a batch-class thread, by cause —
       own     a thread holding the wake (`paths.py`: a hop of its chain, its serving thread, a cycle's reference
               thread) was itself in the batch class, running or runnable, while it held it: the cap or LOTTERY's
               batch share reached the path's own thread (spec decision 1);
       behind  a thread holding the wake was runnable and waiting while the lane was held by another task in the batch
               class: by that task's instance — another thread of the same application (`same-app`) or another
               instance (the background job, a service, another application);
       parked  the cap parked a thread holding the wake (an `x_cap_park` line with `in: true`, the simulator's only
               trace of the cap biting) — a subset of `own`, the cap seen acting on the path.
     A wake met by more than one cause counts once in `met` and once under each cause.

The batch class is rule B1 rebuilt from the trace (the batch-class memo §3; the simulator's `batch()`,
simulator/src/sim.cpp): a task not in rule B2's periodic class (`paths.periodic`) is batch class while its CPU since
its last voluntary block — reset at a `run_end` with reason `block` and at an `x_block`, kept across a preemption —
is at least the running configuration's slice: MLFQ's and LOTTERY's `timeslice_us`, EDF's `residual_timeslice_us`,
FIFO's the boot default's 10 ms (sim.cpp), read from the run's schedule at each `config_applied`.

Where each wake is: the k-th `ready(cause=wake)` line of a task completes its k-th WAIT or WAIT_UNTIL in program
order (docs/harness/metrics.md §11, items 1–2); a WAIT's wake is the k-th delivery on its channel to its task, by time
— an exogenous wake at its time, a WAKE at the instant the sender's CPU since its service start reaches the WAKE's
offset; the service starts at the ready line when it falls inside the task's occupancy, else at its next run_start.

    python3 -I diagnose.py --runs <runs_dir>/<experiment>/runs.csv --out diagnostics/ [--workers N] [--set core|tuning]

Writes `diagnostics/terms.csv` and `diagnostics/tasks.csv.gz`."""

import argparse
import bisect
import collections
import csv
import gzip
import heapq
import json
import pathlib
import sys
from array import array
from concurrent.futures import ProcessPoolExecutor

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import paths  # noqa: E402

FIFO_SLICE_US = 10000
TERM_FIELDS = ("set", "workload_id", "run", "term", "kind", "wakes", "followed", "met", "own", "behind", "parked",
               "own_by", "behind_by", "algorithm", "cap")
TASK_FIELDS = ("set", "workload_id", "run", "instance", "name", "task", "tasks", "periodic", "cpu_us", "batch_cpu_us")


def slice_of(config):
    a, p = config["algorithm"], config.get("params") or {}
    if a == "EDF":
        return int(p["residual_timeslice_us"])
    if a == "FIFO":
        return FIFO_SLICE_US
    return int(p["timeslice_us"])


def instance(tid, tasks):
    t = tasks.get(tid)
    return paths.instance_of(tid, t) if t else tid.split(".", 1)[0]


class Track:
    """A path thread's trace: its ready(wake) lines, its occupancies with rule B1's counter and the slice at each
    start, its runnable-and-waiting spans with the counter while waiting, its cap parks."""

    def __init__(self):
        self.ready = array("q")
        self.os, self.oe, self.ob, self.osl = array("q"), array("q"), array("q"), array("q")
        self.ws, self.we, self.wb, self.wsl = array("q"), array("q"), array("q"), array("q")
        self.parks = array("q")
        self.ticks = array("q")
        self.wait_from = None

    def running_batch(self, a, f):
        i = max(0, bisect.bisect_right(self.os, a) - 1)
        tot = 0
        while i < len(self.os) and self.os[i] < f:
            s, e, b, sl = self.os[i], self.oe[i], self.ob[i], self.osl[i]
            x0, x1 = max(s, a), min(e, f)
            if x1 > x0:
                tot += max(0, x1 - max(x0, s + max(0, sl - b)))
            i += 1
        return tot

    def waits_in(self, a, f):
        """The runnable-and-waiting spans inside [a, f]: [(from, to, in class)]."""
        i = max(0, bisect.bisect_right(self.ws, a) - 1)
        out = []
        while i < len(self.ws) and self.ws[i] < f:
            x0, x1 = max(self.ws[i], a), min(self.we[i], f)
            if x1 > x0:
                out.append((x0, x1, self.wb[i] >= self.wsl[i]))
            i += 1
        return out

    def service_start(self, r):
        """The instant the work after a WAIT completed at r begins."""
        i = bisect.bisect_right(self.os, r) - 1
        if i >= 0 and self.os[i] <= r < self.oe[i]:
            return r
        j = bisect.bisect_left(self.os, r)
        return self.os[j] if j < len(self.os) else None

    def at_cpu(self, start, off):
        """The instant this thread's CPU since `start` reaches `off`."""
        if off <= 0:
            return start
        i = max(0, bisect.bisect_right(self.os, start) - 1)
        left = off
        while i < len(self.os):
            s, e = max(self.os[i], start), self.oe[i]
            if e > s:
                if e - s >= left:
                    return s + left
                left -= e - s
            i += 1
        return None

    def reach(self, j, prev_r):
        """When the thread reached its WAIT j (completed at ready line j): the line itself inside an occupancy, else
        the end of its last occupancy before it, or the completion of the WAIT before it, whichever is later."""
        r = self.ready[j]
        i = bisect.bisect_right(self.os, r) - 1
        if i >= 0 and self.os[i] <= r < self.oe[i]:
            return r
        last = self.oe[i] if i >= 0 else 0
        return max(last, prev_r if prev_r is not None else 0)


def index_program(tid, program):
    """A path thread's WAITs in program order (a WAIT_UNTIL as a WAIT on `event:<tid>`) and, after each, its WAKEs:
    [(channel, [(CPU offset after the WAIT, target, channel)])]."""
    waits = []
    cur, cpu = None, 0
    for op in program:
        o = op["op"]
        if o == "RUN":
            cpu += int(op["us"])
        elif o in ("WAIT", "WAIT_UNTIL"):
            cur = []
            waits.append((op["channel"] if o == "WAIT" else f"event:{tid}", cur))
            cpu = 0
        elif o == "WAKE" and cur is not None:
            cur.append((cpu, op["target"], op["channel"]))
        elif o == "LOOP":
            raise ValueError(f"{tid}: a LOOP in a replayed thread")
    return waits


def stream(path):
    with gzip.open(path, "rt", encoding="utf-8") as fh:
        for line in fh:
            yield json.loads(line)


def analyse(job):
    set_, wid, run, run_dir, workload_file, core = job
    run_dir = pathlib.Path(run_dir)
    f = paths.load(workload_file)
    tasks = f["tasks"]
    spec = paths.scoring_spec()
    terms = paths.scored(f, paths.terms_of(spec, wid, core))
    followed_terms = [t for t in terms if t["kind"] in ("input", "app", "cycle")]
    periodic = paths.periodic(f)
    schedule = json.loads((run_dir / "schedule.json").read_text())["schedule"]
    trace = run_dir / "trace.jsonl.gz"
    path_threads = set()
    for t in followed_terms:
        path_threads.update(t["app"]["threads"])
    chain_of = {c[0]: c for c in paths.chains(f)}
    chain_terms = [t for t in terms if t["kind"] == "chain" and t["key"].split("/")[0] in chain_of]
    members = {m for t in chain_terms for m in chain_of[t["key"].split("/")[0]]}
    track = {tid: Track() for tid in path_threads | members}

    # pass 1: the path threads' lines; every task's CPU and batch-class CPU
    burst = collections.Counter()
    cpu, bcpu = collections.Counter(), collections.Counter()
    running, state = {}, {}
    slice_us = slice_of(schedule[0]["config"])
    algo = {schedule[0]["config"]["algorithm"]}
    caps = {schedule[0]["config"].get("batch_bandwidth_cap")}
    for e in stream(trace):
        ev = e.get("event")
        t = e.get("t")
        task = e.get("task")
        if ev == "run_start":
            running[task] = t
            tr = track.get(task)
            if tr is not None and tr.wait_from is not None:
                tr.ws.append(tr.wait_from); tr.we.append(t); tr.wb.append(burst[task]); tr.wsl.append(slice_us)
                tr.wait_from = None
        elif ev == "run_end":
            s = running.pop(task, None)
            if s is None:
                continue
            d = t - s
            cpu[task] += d
            b0 = burst[task]
            if task not in periodic:
                bcpu[task] += max(0, (b0 + d) - max(b0, slice_us))
            tr = track.get(task)
            if tr is not None:
                tr.os.append(s); tr.oe.append(t); tr.ob.append(b0); tr.osl.append(slice_us)
            burst[task] = b0 + d
            reason = e.get("reason")
            if reason == "block":
                burst[task] = 0
            elif reason == "preempt" and tr is not None:
                tr.wait_from = t
        elif ev == "x_block":
            burst[task] = 0
            tr = track.get(task)
            if tr is not None:
                tr.wait_from = None
        elif ev == "ready":
            tr = track.get(task)
            if tr is not None:
                if e.get("cause") == "wake":
                    tr.ready.append(t)
                elif e.get("cause") == "timer_tick":
                    tr.ticks.append(t)
                if task not in running and tr.wait_from is None:
                    tr.wait_from = t
        elif ev in ("task_end",):
            tr = track.get(task)
            if tr is not None:
                tr.wait_from = None
        elif ev == "x_cap_park":
            tr = track.get(task)
            if tr is not None and e.get("in"):
                tr.parks.append(t)
        elif ev == "config_applied":
            c = schedule[e["index"]]["config"]
            slice_us = slice_of(c)
            algo.add(c["algorithm"])
            caps.add(c.get("batch_bandwidth_cap"))

    # the wakes' paths, from the program and the ready lines
    progs = {tid: index_program(tid, tasks[tid]["program"]) for tid in path_threads}
    on_channel = collections.defaultdict(list)          # (task, channel) -> [WAIT index]
    for tid, ws in progs.items():
        for j, (ch, _) in enumerate(ws):
            on_channel[(tid, ch)].append(j)
        if len(track[tid].ready) > len(ws):
            raise ValueError(f"{wid}/{run}: {tid} completes more WAITs than its program holds")
    deliveries = collections.defaultdict(list)          # (task, channel) -> [(time, order, source)]
    for k, (t, target, ch) in enumerate(f["wakes"]):
        if target in path_threads:
            deliveries[(target, ch)].append((t, 0, ("exo", k)))
    for tid, ws in progs.items():
        tr = track[tid]
        for j, (_, wakes) in enumerate(ws):
            if not wakes or j >= len(tr.ready):
                continue
            s0 = tr.service_start(tr.ready[j])
            if s0 is None:
                continue
            for n, (off, target, ch) in enumerate(wakes):
                at = tr.at_cpu(s0, off)
                if at is not None and target in path_threads:
                    deliveries[(target, ch)].append((at, 1, ("wake", tid, j, n)))
    paired = {}                                        # (task, WAIT index) -> (delivery time, source)
    by_source = {}
    for key, ds in deliveries.items():
        ds.sort(key=lambda d: (d[0], d[1]))
        for d, j in zip(ds, on_channel.get(key, [])):
            paired[(key[0], j)] = (d[0], d[2])
            by_source[d[2]] = (key[0], j)

    results = []
    queries = []                                       # (from, to, task, term index, wake ordinal)
    for ti, term in enumerate(followed_terms):
        end_task, end_ch = term["end"]
        fam = term["family"]
        app_threads = set(term["app"]["threads"])
        seeds = [(k, t, target, ch) for k, (t, target, ch) in enumerate(f["wakes"])
                 if ch in term["seed"] and target in app_threads]
        stat = {"wakes": 0, "followed": 0, "met": set(), "own": set(), "behind": collections.defaultdict(set),
                "parked": set(), "own_by": collections.Counter()}
        for ordinal, (k, t_w, target, ch) in enumerate(seeds):
            if not (term["lo"] <= t_w < term["hi"]):
                continue
            stat["wakes"] += 1
            hops = []
            node = by_source.get(("exo", k))
            seen = set()
            served = False
            while node is not None and node not in seen:
                seen.add(node)
                tid, j = node
                tr = track[tid]
                if j >= len(tr.ready):
                    break
                a = paired[node][0]
                if term["kind"] == "cycle":
                    nxt = next((jj for jj in on_channel[(tid, end_ch)] if jj > j), None)
                    if nxt is None or nxt >= len(tr.ready):
                        break
                    hops.append((tid, "ref", a, tr.reach(nxt, tr.ready[nxt - 1])))
                    served = True
                    break
                if (tid, progs[tid][j][0]) == (end_task, end_ch):
                    s0 = tr.service_start(tr.ready[j])
                    if s0 is None:
                        break
                    hops.append((tid, "serve", a, s0))
                    served = True
                    break
                nxt_node, fwd = None, None
                s0 = tr.service_start(tr.ready[j])
                for n, (off, tgt, wch) in enumerate(progs[tid][j][1]):
                    if wch.startswith(fam) and ("wake", tid, j, n) in by_source:
                        nxt_node = by_source[("wake", tid, j, n)]
                        fwd = tr.at_cpu(s0, off) if s0 is not None else None
                        break
                if nxt_node is None or fwd is None:
                    break
                hops.append((tid, "deliver" if tid == term["app"]["deliver"] else "hop", a, fwd))
                node = nxt_node
            if not served:
                continue
            stat["followed"] += 1
            for tid, role, a, fwd in hops:
                tr = track[tid]
                waits = tr.waits_in(a, fwd)
                if tr.running_batch(a, fwd) > 0 or any(inc for _, _, inc in waits):
                    stat["own"].add(ordinal)
                    stat["met"].add(ordinal)
                    stat["own_by"][f"{role}:{tasks[tid]['name']}"] += 1
                i = bisect.bisect_left(tr.parks, a)
                if i < len(tr.parks) and tr.parks[i] < fwd:
                    stat["parked"].add(ordinal)
                for x0, x1, _ in waits:
                    queries.append((x0, x1, tid, ti, ordinal))
        results.append(stat)

    # the game chain's frames (a TIMER head, rule B2's periodic class): each consumed tick's job, from its tick to the
    # next (its deadline, metrics doc §6.2), every member of the chain on its path; rule B2 keeps them out of the class,
    # so only `behind` can hold
    for term in chain_terms:
        head = term["key"].split("/")[0]
        period = next(int(op["period_us"]) for op in paths.walk(tasks[head]["program"]) if op.get("op") == "TIMER")
        tr = track[head]
        stat = {"wakes": 0, "followed": 0, "met": set(), "own": set(), "behind": collections.defaultdict(set),
                "parked": set(), "own_by": collections.Counter()}
        ti = len(followed_terms)
        followed_terms.append(term)
        t0 = tr.ticks[0] if len(tr.ticks) else None
        for ordinal, r in enumerate(tr.ticks):
            m = t0 + (r - t0) // period * period
            if not (term["lo"] <= m < term["hi"]):
                continue
            stat["wakes"] += 1
            stat["followed"] += 1
            for tid in chain_of[head]:
                for x0, x1, _ in track[tid].waits_in(m, m + period):
                    queries.append((x0, x1, tid, ti, ordinal))
        results.append(stat)

    # pass 2: the lane's batch-class holders against the path threads' waits
    queries.sort()
    qi, active = 0, []
    burst = collections.Counter()
    running = {}
    slice_us = slice_of(schedule[0]["config"])
    if queries:
        for e in stream(trace):
            ev = e.get("event")
            if ev == "run_start":
                running[e["task"]] = e["t"]
            elif ev == "run_end":
                x = e["task"]
                s = running.pop(x, None)
                if s is None:
                    continue
                t1 = e["t"]
                b0 = burst[x]
                burst[x] = 0 if e.get("reason") == "block" else b0 + (t1 - s)
                if x in periodic:
                    continue
                x0 = s + max(0, slice_us - b0)
                if x0 >= t1:
                    continue
                while qi < len(queries) and queries[qi][0] < t1:
                    heapq.heappush(active, (queries[qi][1], qi))
                    qi += 1
                while active and active[0][0] <= x0:
                    heapq.heappop(active)
                for _, n in active:
                    q0, q1, qtask, ti, ordinal = queries[n]
                    if qtask != x and q0 < t1 and q1 > x0:
                        term = followed_terms[ti]
                        inst = instance(x, tasks)
                        who = "same-app" if inst == instance(qtask, tasks) else inst
                        results[ti]["behind"][who].add(ordinal)
                        results[ti]["met"].add(ordinal)
                if qi >= len(queries) and not active:
                    break
            elif ev == "x_block":
                burst[e["task"]] = 0
            elif ev == "config_applied":
                slice_us = slice_of(schedule[e["index"]]["config"])

    rows = []
    cap_s = ",".join(sorted("none" if c is None else str(c) for c in caps))
    for term, stat in zip(followed_terms, results):
        behind_all = set().union(*stat["behind"].values()) if stat["behind"] else set()
        rows.append({"set": set_, "workload_id": wid, "run": run, "term": term["key"], "kind": term["kind"],
                     "wakes": stat["wakes"], "followed": stat["followed"], "met": len(stat["met"]),
                     "own": len(stat["own"]), "behind": len(behind_all), "parked": len(stat["parked"]),
                     "own_by": "; ".join(f"{k} {v}" for k, v in stat["own_by"].most_common()),
                     "behind_by": "; ".join(f"{k} {len(v)}" for k, v in
                                            sorted(stat["behind"].items(), key=lambda kv: -len(kv[1]))),
                     "algorithm": ",".join(sorted(algo)), "cap": cap_s})
    for term in terms:
        if term["kind"] == "unread" or (term["kind"] == "chain" and term not in chain_terms):
            rows.append({"set": set_, "workload_id": wid, "run": run, "term": term["key"], "kind": term["kind"],
                         "algorithm": ",".join(sorted(algo)), "cap": cap_s})

    agg = collections.defaultdict(lambda: [0, 0, 0, False])
    trows = []
    for x, c in cpu.items():
        inst = instance(x, tasks)
        name = tasks[x]["name"] if x in tasks else x.rsplit(".", 1)[-1]
        a = agg[(inst, name)]
        a[0] += 1
        a[1] += c
        a[2] += bcpu[x]
        a[3] = a[3] or x in periodic
        if x in path_threads:
            trows.append({"set": set_, "workload_id": wid, "run": run, "instance": inst, "name": name, "task": x,
                          "tasks": 1, "periodic": int(x in periodic), "cpu_us": c, "batch_cpu_us": bcpu[x]})
    for (inst, name), (n, c, b, p) in sorted(agg.items()):
        trows.append({"set": set_, "workload_id": wid, "run": run, "instance": inst, "name": name, "task": "",
                      "tasks": n, "periodic": int(p), "cpu_us": c, "batch_cpu_us": b})
    return rows, trows


def jobs_of(runs_csv, set_filter=None):
    runs_csv = pathlib.Path(runs_csv)
    exp_dir = runs_csv.parent
    core_of = {w: c for w, _, c in paths.tuning_files()}
    files = {w: p for w, p in paths.core_files()}
    files.update({w: p for w, p, _ in paths.tuning_files()})
    out = []
    with open(runs_csv, newline="") as fh:
        for r in csv.DictReader(fh):
            if set_filter and r["set"] != set_filter:
                continue
            out.append((r["set"], r["workload_id"], r["run"], str(exp_dir / r["workload_id"] / r["run"]),
                        str(files[r["workload_id"]]), core_of.get(r["workload_id"])))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--runs", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--set", choices=("core", "tuning"))
    ap.add_argument("--only", default="")
    args = ap.parse_args()
    jobs = jobs_of(args.runs, args.set)
    if args.only:
        keep = set(args.only.split(","))
        jobs = [j for j in jobs if j[1] in keep]
    heavy = [j for j in jobs if pathlib.Path(j[4]).stat().st_size >= 150 * 1024 * 1024]
    light = [j for j in jobs if j not in heavy]
    rows, trows, done = [], [], 0
    for batch, n in ((light, args.workers), (heavy, 1)):
        with ProcessPoolExecutor(n) as ex:
            for (r, tr), job in zip(ex.map(analyse, batch, chunksize=1), batch):
                rows += r
                trows += tr
                done += 1
                print(f"[{done}/{len(jobs)}] {job[1]}/{job[2]}", file=sys.stderr, flush=True)
    out = pathlib.Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    suffix = f".{args.set}" if args.set else ""
    rows.sort(key=lambda r: (r["set"], r["workload_id"], r["run"], r["term"]))
    paths.write_csv(out / f"terms{suffix}.csv", rows, TERM_FIELDS)
    trows.sort(key=lambda r: (r["set"], r["workload_id"], r["run"], r["instance"], r["name"], r["task"]))
    with gzip.open(out / f"tasks{suffix}.csv.gz", "wt", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=TASK_FIELDS, lineterminator="\n")
        w.writeheader()
        w.writerows(trows)


if __name__ == "__main__":
    main()
