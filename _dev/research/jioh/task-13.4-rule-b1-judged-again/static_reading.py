"""The static reading (13.4 spec, decisions 3, 5 and 6): with no run, the scored wakes of every corrected core and tuning
file that meet batch-class time of a thread on their path, at each of the tuning grid's eight slices.

Each scored application's threads are walked as the compiled file places them, every thread on a lane of its own: a
RUN takes its CPU at once, a WAIT_UNTIL waits for its recorded time, a WAIT for its wake, and a WAKE delivers at once —
the recorded runs at their recorded times, with nothing else on the machine. Rule B1's counter (the batch-class memo §3:
the CPU since the thread's last voluntary block or its last WAIT met at once — reset at every WAIT and WAIT_UNTIL it
completes, stage AI) is kept per thread; a thread in rule B2's periodic class (`paths.periodic`) is never in the batch
class. A scored wake is followed hop by hop (`paths.py`); it is an instance at a slice when
a thread holding it ran while in the batch class under that slice — a run already past one slice when the wake
reached the thread, or the thread's own run on the path crossing it. With nothing else on the machine, every instance
is the thread's own run; it is a lower bound of what a run on the whole file meets.

    python3 -I static_reading.py --out static/ [--workers N] [--only WID,...]

Writes `static/static.csv` — per file, slice and term: the wakes, how many were followed to their service, and the
instances, by the role and name of the thread whose batch-class time each met — and `static/instances.csv.gz`, one row
per wake and thread whose batch-class time it met at some slice: the file, the term, the wake's ordinal, the thread,
its role, and at each slice whether it holds (1) or not (0). No latency value is computed or written."""

import argparse
import collections
import csv
import gzip
import heapq
import pathlib
import sys
from concurrent.futures import ProcessPoolExecutor

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import paths  # noqa: E402

HEAVY_BYTES = 150 * 1024 * 1024


class Thread:
    __slots__ = ("id", "name", "prog", "pc", "blocked", "stretch", "carry", "runs")

    def __init__(self, tid, task):
        self.id, self.name, self.prog = tid, task["name"], task["program"]
        self.pc, self.blocked, self.stretch, self.carry = 0, None, 0, None
        self.runs = paths.Runs()


def follow(f, term):
    """Walk the term's application alone; return [(token ordinal, wake time, in window, [(thread, role, a, f)],
    served)] and the threads (with their runs)."""
    app = term["app"]
    th = {t: Thread(t, f["tasks"][t]) for t in app["threads"]}
    end_thread, end_ch = term["end"]
    family = term["family"]
    seeds = term["seed"]
    q, seq = [], 0
    tokens = []
    mailbox = collections.defaultdict(collections.deque)

    def push(t, kind, data):
        nonlocal seq
        heapq.heappush(q, (t, seq, kind, data))
        seq += 1

    for t, target, ch in f["wakes"]:
        if target not in th:
            continue
        tok = None
        if ch in seeds:
            tok = len(tokens)
            tokens.append({"t": t, "in": term["lo"] <= t < term["hi"], "hops": [], "served": False})
        push(t, 0, (target, ch, tok))
    for t in th.values():
        push(f["tasks"][t.id]["arrive"], 1, t.id)

    def role(tid):
        if tid == end_thread:
            return "serve" if term["kind"] != "cycle" else "ref"
        if tid == app["deliver"]:
            return "deliver"
        return "hop"

    cycle = {"open": None}   # a cycle job's token, open from its start until its thread reaches the next cycle WAIT

    def consume(x, ch, item, now):
        tok, arrival = item
        if term["kind"] == "cycle":
            if tok is not None:
                tokens[tok]["hops"].append([x.id, role(x.id), arrival, None])
                cycle["open"] = tok
            return
        x.carry = tok
        if tok is None:
            return
        hop = [x.id, role(x.id), arrival, None]
        tokens[tok]["hops"].append(hop)
        if (x.id, ch) == (end_thread, end_ch):
            hop[3] = now
            tokens[tok]["served"] = True
            x.carry = None

    def run(x, now):
        while x.pc < len(x.prog):
            op = x.prog[x.pc]
            o = op["op"]
            if o == "RUN":
                us = int(op["us"])
                x.pc += 1
                if us > 0:
                    x.runs.add(now, now + us, x.stretch)
                    x.stretch += us
                    push(now + us, 1, x.id)
                    return
            elif o == "WAIT":
                ch = op["channel"]
                if term["kind"] == "cycle" and (x.id, ch) == (end_thread, end_ch) and cycle["open"] is not None:
                    tokens[cycle["open"]]["hops"][-1][3] = now   # the job's completion: its next cycle WAIT reached
                    tokens[cycle["open"]]["served"] = True
                    cycle["open"] = None
                box = mailbox[(x.id, ch)]
                if box:
                    x.pc += 1
                    x.stretch = 0                       # stage AI: a WAIT met at once resets the counter
                    consume(x, ch, box.popleft(), now)
                    continue
                x.blocked, x.stretch = ch, 0
                return
            elif o == "WAIT_UNTIL":
                t = int(op["t"])
                x.pc += 1
                if t <= now:
                    x.carry = None
                    x.stretch = 0                       # stage AI
                    continue
                x.blocked, x.stretch = "until", 0
                push(t, 2, x.id)
                return
            elif o == "WAKE":
                x.pc += 1
                ch = op["channel"]
                tok = x.carry if (x.carry is not None and ch.startswith(family)) else None
                if tok is not None:
                    hop = tokens[tok]["hops"][-1]
                    if hop[3] is None:
                        hop[3] = now
                deliver(op["target"], ch, (tok, now), now)
            elif o == "EXIT":
                x.pc = len(x.prog)
                return
            else:
                raise ValueError(f"{x.id}: op {o} outside a replayed thread's four")
        return

    def deliver(target, ch, item, now):
        y = th.get(target)
        if y is None:
            return
        if y.blocked == ch:
            y.blocked = None
            y.pc += 1
            consume(y, ch, item, now)
            push(now, 1, y.id)
        else:
            mailbox[(target, ch)].append(item)

    while q:
        now, _, kind, data = heapq.heappop(q)
        if kind == 0:
            target, ch, tok = data
            deliver(target, ch, (tok, now), now)
        elif kind == 2:
            x = th[data]
            if x.blocked == "until":
                x.blocked = None
                x.carry = None
                run(x, now)
        else:
            x = th[data]
            if x.blocked is None:
                run(x, now)
    return tokens, th


def analyse(job):
    wid, path, core = job
    f = paths.load(path)
    spec = paths.scoring_spec()
    rows, inst = [], []
    periodic = paths.periodic(f)
    for term in paths.scored(f, paths.terms_of(spec, wid, core)):
        base = {"workload_id": wid, "core": core or "", "term": term["key"], "kind": term["kind"]}
        if term["kind"] in ("chain", "unread"):
            rows.append({**base, "slice_us": "", "wakes": "", "followed": "", "instances": "", "by_thread": ""})
            continue
        tokens, th = follow(f, term)
        counted = [k for k, tk in enumerate(tokens) if tk["in"]]
        followed = [k for k in counted if tokens[k]["served"]]
        per_slice = {s: collections.Counter() for s in paths.SLICES_US}
        hits = {s: 0 for s in paths.SLICES_US}
        for k in followed:
            bt = collections.defaultdict(dict)
            for tid, role, a, fwd in tokens[k]["hops"]:
                if fwd is None or tid in periodic:
                    continue
                for s in paths.SLICES_US:
                    b = th[tid].runs.batch_time(a, fwd, s)
                    if b > 0:
                        bt[(tid, role)][s] = bt[(tid, role)].get(s, 0) + b
            for s in paths.SLICES_US:
                who = [(tid, role) for (tid, role), v in bt.items() if v.get(s, 0) > 0]
                if who:
                    hits[s] += 1
                    for tid, role in who:
                        per_slice[s][f"{role}:{th[tid].name}"] += 1
            for (tid, role), v in bt.items():
                inst.append({**base, "wake": k, "thread": tid, "name": th[tid].name, "role": role,
                             **{f"at@{s}": int(v.get(s, 0) > 0) for s in paths.SLICES_US}})
        for s in paths.SLICES_US:
            rows.append({**base, "slice_us": s, "wakes": len(counted), "followed": len(followed),
                         "instances": hits[s],
                         "by_thread": "; ".join(f"{n} {c}" for n, c in per_slice[s].most_common())})
    if not rows:
        rows.append({"workload_id": wid, "core": core or "", "term": "", "kind": "no scored term", "slice_us": "",
                     "wakes": "", "followed": "", "instances": "", "by_thread": ""})
    return rows, inst


FIELDS = ("workload_id", "core", "term", "kind", "slice_us", "wakes", "followed", "instances", "by_thread")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--only", default="")
    args = ap.parse_args()
    jobs = [(w, p, None) for w, p in paths.core_files()] + list(paths.tuning_files())
    if args.only:
        keep = set(args.only.split(","))
        jobs = [j for j in jobs if j[0] in keep]
    light = [j for j in jobs if j[1].stat().st_size < HEAVY_BYTES]
    heavy = [j for j in jobs if j[1].stat().st_size >= HEAVY_BYTES]
    out = pathlib.Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    rows, inst = [], []
    done = 0
    for batch, workers in ((light, args.workers), (heavy, 1)):
        with ProcessPoolExecutor(workers) as ex:
            for (r, i), job in zip(ex.map(analyse, batch, chunksize=1), batch):
                rows += r
                inst += i
                done += 1
                print(f"[{done}/{len(jobs)}] {job[0]}", file=sys.stderr, flush=True)
    rows.sort(key=lambda r: (r["workload_id"], r["term"], r["slice_us"] if r["slice_us"] != "" else 0))
    paths.write_csv(out / "static.csv", rows, FIELDS)
    ifields = ("workload_id", "core", "term", "kind", "wake", "thread", "name", "role",
               *(f"at@{s}" for s in paths.SLICES_US))
    inst.sort(key=lambda r: (r["workload_id"], r["term"], r["wake"], r["thread"]))
    with gzip.open(out / "instances.csv.gz", "wt", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=ifields, lineterminator="\n")
        w.writeheader()
        w.writerows(inst)


if __name__ == "__main__":
    main()
