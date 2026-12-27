"""Per-thread replay: a replayed entry compiled to one task per recorded thread (13.3 spec, decisions 4–10, 14;
changelog D1–D8).

An entry whose params carry `threads: {entry, sampling: per-task, source}` compiles each of its tasks from the
per-thread streams dataset/tools/meas/thread_fold_in.py writes, listed in dataset/thread-streams.yaml and fetched into
dataset/threads/ (dataset/tools/fetch_streams.py). The task's lifetime is cut by its input windows into driven
segments (inside a window) and idle segments (outside); each segment replays slices of the streams' phase of that
name (decision 10):

  - a slice draws one repeat holding the phase by the file's seed, and an offset by the seed over the phase's span
    less what the segment still needs; it starts at the first quiescent point at or after the offset (D2), and the
    segment's next part continues in another seed-drawn repeat where the repeat runs out;
  - the slice's leaving recording runs on past the slice's end until its busy stretch ends, to the next quiescent
    point (D2): every run whose `ready` falls between the slice's start and that point is replayed, at the file
    time the slice places it (the slice's file start plus the run's offset from the slice's quiescent start).

Each thread key (D1) is a task, `<iid>.t<NN>`, named by its comm, its arrival the entry's, carrying its process
(decision 5). A run compiles to the wait that ends the block before it and the run's CPU, with the `WAKE`s of the
keystroke chains it carries at their recorded offsets (decision 6 as amended, D10):

  - a run off a keystroke's chain — woken from outside, by another thread of the tree (D10), through a pair the
    interrupt test drops, from before the read's start, or with no wake shown — waits until its recorded time,
    `WAIT_UNTIL` (decision 9, D7, D14: a `WAIT` on `event:<self>` ended by an exogenous wake at that time, as one step);
  - a keystroke the slice's input window holds (its seed and its served run in the slice, D8's rows) marks its chain
    on `input:` channels (D3): the X server's wake of the delivering thread is the exogenous wake on
    `input:<deliver>`, each hop on the chain's path a `WAKE` on `input:<receiver>@<sender>`, the hop into the served
    run on `input:<serve>` — the k-th rule's channel (metrics doc §6.12) — and a hop the record does not show (D4)
    a `WAKE` at the end of the sender's run and a `WAIT` at its receiver's recorded offset;
  - an injected event the slice holds (D17: the measurement's own input — `xdotool`'s keys, clicks and drags through
    the X server, the driver's requests — in a phase with no keystroke stream) marks its chain on `app:` channels as
    a keystroke's on `input:`: its own wake the exogenous wake on `app:<serve>` where it falls on the input-serving
    thread and on `app:<seed>@in` where it falls on another, each hop a `WAKE` on `app:<receiver>@<sender>`, the hop
    into the served run on `app:<serve>` — `app_latency`'s k-th rule's channel (metrics doc §6.13) — and a hop the
    record does not show placed as D4 places a keystroke's (D18);
  - a run of the input-serving thread whose chain starts at a timer (decision 14, D19) is its own wake on
    `app:<serve>` at its recorded time, the hops before it at theirs (D10);
  - a periodic entry's reference thread (decision 15, D22) has each run that starts a cycle (the stream's `cycles`)
    wait on `cycle:<thread>`, ended by an exogenous wake at its recorded time; the entry plays its one `play` phase
    over its whole lifetime.

A run whose file time falls at or past the task's end is not compiled; every thread waits on `event:<self>` at the
end of its program until the entry departs.

A corner set of the sensitivity variants (decision 18) gives the entry's `threads` a `scale` list, each item naming
recorded threads by process kind and comm (`scale_factors`): `runs` multiplies each of their runs' CPU and the offsets
inside it, `gaps` every gap between their outside wakes (D14's `WAIT_UNTIL` times), the thread reading the record
over the slice's span over the factor and, where a steady phase ends first, on from the phase's start (13.3 Q50).
"""

import array
import bisect
import collections
import gzip
import itertools
import json
import pathlib

import yaml

from . import sampling
from .packed import Stream, as_runs, in_order, kept
from .program import Program

DATASET = pathlib.Path(__file__).resolve().parents[2]
REGISTRY = DATASET / "thread-streams.yaml"
CACHE = DATASET / "threads"
_DOCS = {}   # stream documents held whole, in place of the files (the tests')
_REGISTRY = {}


def registry():
    if not _REGISTRY:
        _REGISTRY.update(yaml.safe_load(REGISTRY.read_text())["entries"] or {})
    return _REGISTRY


def _records(entry, phase):
    return any(phase in x.get("phases", {}) for x in registry()[entry]["assets"])


def _holding(entry, phase, iid):
    """The recorded repeats — the entry's assets — holding `phase` that a draw picks from. Called where a draw is
    made; an entry that records no such phase is refused."""
    holding = [x for x in registry()[entry]["assets"] if phase in x.get("phases", {})]
    if not holding:
        raise ValueError(f"{iid}: no {entry} stream holds a {phase} phase")
    return holding


def drawn(report):
    """{entry: [asset, …]} — the recorded repeats a compiled file's replayed tasks replay, from its report."""
    out = collections.defaultdict(set)
    for rep in (report.get("replay") or {}).values():
        if "entry" not in rep:
            continue
        out[rep["entry"]].update(s["asset"] for s in rep["slices"])
    return {e: sorted(a) for e, a in sorted(out.items())}


def _load(name):
    if name in _DOCS:
        return _DOCS[name]
    path = CACHE / name
    if not path.exists():
        raise ValueError(f"no stream {name} in dataset/threads/ (run dataset/tools/fetch_streams.py)")
    pinned = next((a.get("sha256") for e in registry().values() for a in e["assets"] if a["name"] == name), None)
    if not pinned:
        _DOCS[name] = json.loads(gzip.decompress(path.read_bytes()))
        return _DOCS[name]
    return Stream(path, pinned)


def _next_quiescent(busy, t):
    lo, hi = 0, len(busy)
    while lo < hi:                       # the last stretch starting at or before t
        mid = (lo + hi) // 2
        if busy[mid][0] <= t:
            lo = mid + 1
        else:
            hi = mid
    i = lo - 1
    return busy[i][1] if i >= 0 and busy[i][1] > t else t


def segments(t0, t1, windows):
    """[(from, to, phase, draw)] covering [t0, t1): `driven` inside each input window, `idle` between. `draw` is
    what the segment's slices are drawn over — (from, to, the draw's key): a driven segment's its window, an idle
    segment's its own span, each keyed by its order."""
    out, t, n_idle = [], t0, 0
    for j, w in enumerate(sorted(windows, key=lambda w: w["from"])):
        a, b = max(t0, w["from"]), min(t1, w["to"])
        if b <= a:
            continue
        if a > t:
            out.append((t, a, "idle", (t, a, ("idle", n_idle))))
            n_idle += 1
        out.append((a, b, "driven", (w["from"], w["to"], ("driven", j))))
        t = b
    if t < t1:
        out.append((t, t1, "idle", (t, t1, ("idle", n_idle))))
    return out


def _draw(entry, seed, iid, phase, lo, hi, key):
    """The slices covering the file span [lo, hi) of one draw, each placed at its file start."""
    holding = _holding(entry, phase, iid)
    out, t, k = [], lo, 0
    while t < hi:
        asset = holding[int(sampling.uniform(seed, iid, "threads", *key, k, "repeat") * len(holding))]
        span = asset["phases"][phase]
        need = hi - t
        offset = round(sampling.uniform(seed, iid, "threads", *key, k, "offset") * max(0, span - need))
        q = _next_quiescent(_load(asset["name"])["phases"][phase]["busy"], offset)
        take = min(need, span - q)
        if take <= 0:
            raise ValueError(f"{iid}: {asset['name']}'s {phase} phase has no quiescent point before its end "
                             f"past offset {offset}")
        out.append({"file_from": t, "take": take, "asset": asset["name"], "repeat": asset.get("repeat"),
                    "phase": phase, "q": q})
        t += take
        k += 1
    return out


def _launch_slice(entry, seed, iid, t0, t1):
    """D13: a task the file starts mid-file — arriving after 0 s; one at 0 s is already steady (9.10 D21) — replays one
    seed-drawn launch repeat from the application's exec, its own recorded start, for the launch's length; None for a
    task at 0 s or an entry with no launch streams."""
    if t0 <= 0 or not _records(entry, "launch"):
        return None
    holding = _holding(entry, "launch", iid)
    asset = holding[min(int(sampling.uniform(seed, iid, "threads", "launch", "repeat") * len(holding)), len(holding) - 1)]
    take = min(asset["phases"]["launch"], t1 - t0)
    busy = _load(asset["name"])["phases"]["launch"]["busy"]
    return {"file_from": t0, "take": take, "asset": asset["name"], "repeat": asset.get("repeat"), "phase": "launch",
            "q": 0, "end": _next_quiescent(busy, take)}


def _op_slices(entry, seed, iid, ops, t0, t1):
    """D15: each of the task's operations replays one seed-drawn recorded operation of its name — a repeat's operation
    phase, one of its operations — from its trigger, the driver's action, to its completion (D2); a later operation
    starts no earlier than the one before it ends."""
    holding = None
    out, free = [], t0
    for j, op in enumerate(ops):
        at = max(op["at"], free)
        if at >= t1:
            break
        if holding is None:
            holding = _holding(entry, "op", iid)
        asset = holding[min(int(sampling.uniform(seed, iid, "threads", "op", j, "repeat") * len(holding)), len(holding) - 1)]
        ph = _load(asset["name"])["phases"]["op"]
        named = [o for o in ph.get("ops", []) if o[2] == op["name"]]
        if not named:
            raise ValueError(f"{iid}: {asset['name']} records no {op['name']!r} operation")
        trigger, done, _name = named[min(int(sampling.uniform(seed, iid, "threads", "op", j, "which") * len(named)),
                                         len(named) - 1)]
        take = min(done - trigger, t1 - at)
        out.append({"file_from": at, "take": take, "asset": asset["name"], "repeat": asset.get("repeat"), "phase": "op",
                    "q": trigger, "end": _next_quiescent(ph["busy"], trigger + take), "operation": op["name"]})
        free = at + take
    return out


# 14.9 spec, decision 12: an editor whose built-in terminal a job prints in. The phases recorded while it does, by the
# one the editor would be in otherwise: typed into, or not. Each starts one second before the job's Enter (the
# campaigns' methods, §4).
PRINTING = {"driven": "driven-build", "idle": "play"}
PRINT_LEAD_US = 1_000_000


def _print_slices(entry, seed, iid, at, t0, t1, windows):
    """The slices of the editor from the instant a job starts printing in it, `at`, to the end of the recording: one
    seed-drawn repeat of each phase of `PRINTING` the file is in, each replayed once from its start and read at the
    time passed since — the job is one, so where the user's typing stops or goes on, the other recording is entered
    at the same point of the job, at the first quiescent point there (D2)."""
    start, drawn, out = max(t0, at - PRINT_LEAD_US), {}, []
    for a, b, phase, _draw_over in segments(start, t1, windows):
        phase = PRINTING[phase]
        if phase not in drawn:
            holding = _holding(entry, phase, iid)
            drawn[phase] = holding[min(int(sampling.uniform(seed, iid, "threads", phase, "repeat") * len(holding)),
                                       len(holding) - 1)]
        asset = drawn[phase]
        b = min(b, start + asset["phases"][phase])
        if b <= a:
            continue
        busy = _load(asset["name"])["phases"][phase]["busy"]
        q = _next_quiescent(busy, a - start) if a > start else 0
        out.append({"file_from": a, "take": b - a, "asset": asset["name"], "repeat": asset.get("repeat"),
                    "phase": phase, "q": q, "end": _next_quiescent(busy, q + b - a), "prints": True})
    return out


def _minus(a, b, cuts):
    """[a, b) less the intervals in cuts, as [(from, to)]."""
    out, t = [], a
    for c0, c1 in sorted(cuts):
        if c1 <= t or c0 >= b:
            continue
        if c0 > t:
            out.append((t, c0))
        t = max(t, c1)
    if t < b:
        out.append((t, b))
    return out


def draw_slices(entry, seed, iid, t0, t1, windows, ops=(), prints=None):
    """The slices a task replays: [{file_from, take, asset, phase, q, end}] — q the slice's quiescent start in the
    record, `take` the file time it covers before the next slice, `end` where its leaving recording stops (D2). A
    segment drawn over a longer span keeps the part of that draw it covers; where its start falls inside a slice, it
    enters that slice's recording at the first quiescent point at or after the instant it starts at (D2). A task
    arriving mid-file replays its launch first, its steady segments from the launch's end (D13); an operation cuts
    its span out of the segment it falls in, which re-enters its own draw past it (D15), and so does the recording of a
    job that prints in it from the time `prints` on (`_print_slices`)."""
    slices = []
    launch = _launch_slice(entry, seed, iid, t0, t1)
    if launch is not None:
        slices.append(launch)
        t0 += launch["take"]
    op_slices = _op_slices(entry, seed, iid, [o for o in ops if o["at"] >= t0], t0, t1)
    if prints is not None:
        op_slices += _print_slices(entry, seed, iid, prints, t0, t1, windows)
    cuts = [(o["file_from"], o["file_from"] + o["take"]) for o in op_slices]
    # an entry whose record carries one phase — a periodic entry's `play` (D22), a desktop client's idle, shown or
    # steady phase (D27) — plays it over its whole lifetime, its input windows aside, as its pooled tables did
    carried = {p for x in registry()[entry]["assets"] for p in x.get("phases", {}) if p != "launch"}
    one = next(iter(carried)) if len(carried) == 1 else None
    spans = [(t0, t1, one, (t0, t1, (one, 0)))] if one and t1 > t0 else segments(t0, t1, windows)
    for a0, b0, phase, (lo, hi, key) in spans:
        for a, b in _minus(a0, b0, cuts):
            for s in _draw(entry, seed, iid, phase, lo, hi, key):
                f0, f1 = max(a, s["file_from"]), min(b, s["file_from"] + s["take"])
                if f1 <= f0:
                    continue
                busy = _load(s["asset"])["phases"][phase]["busy"]
                q = s["q"] + (f0 - s["file_from"])
                if f0 > s["file_from"]:
                    q = _next_quiescent(busy, q)
                take = f1 - f0
                slices.append({**s, "file_from": f0, "take": take, "q": q, "end": _next_quiescent(busy, q + take)})
    return sorted(slices + op_slices, key=lambda s: s["file_from"])


def task_slices(timeline, task, iid, params):
    """The slices a timeline's task replays (`draw_slices`), its input windows and its operations read off the tracks."""
    windows = [w for w in timeline.input if w["task"] == task["id"]]
    ops = [o for o in getattr(timeline, "operations", []) if o["task"] == task["id"]]
    return draw_slices(params["threads"]["entry"], timeline.seed, iid, task["arrive"], task["depart"] or timeline.duration_us,
                       windows, ops, task.get("prints_at"))


class _Thread:
    def __init__(self, key, tid, name, process):
        self.key, self.id, self.name, self.process = key, tid, name, process
        self.program, self.demand_us = Program(), 0
        self.scaled = [0.0, 0]  # a corner set's run scaling (decision 18): the exact scaled CPU so far, and the whole µs

    def run(self, us):
        if us > 0:
            self.program.run(int(us))
            self.demand_us += int(us)

    def scale(self, cpu, factor):
        """(CPU, offset map) of a run a corner set scales by `factor` (decision 18): whole µs, the remainder carried to
        the thread's next run so that its CPU moves by the factor; an offset inside the run in proportion."""
        if factor == 1.0:
            return cpu, (lambda off: off)
        self.scaled[0] += cpu * factor
        whole = int(round(self.scaled[0])) - self.scaled[1]
        self.scaled[1] += whole
        return whole, (lambda off: min(whole, int(round(off * whole / cpu))) if cpu else 0)


def _indexed(ph):
    """What the slices read of a loaded phase again and again, kept on it: each thread's `ready` times, None where they
    do not stand in order."""
    if "_ready" not in ph:
        for t in ph["threads"]:
            t["runs"] = as_runs(t["runs"])
        ph["_ready"] = [v if in_order(v) else None for v in (t["runs"].ready for t in ph["threads"])]
    return ph["_ready"]


def _senders(ph, rt, rr):
    """The runs, (thread, run) each, that wake run `rr` of thread `rt`, in order."""
    if "_senders" not in ph:
        def inverse():
            """For each thread the number of the wakes that reach it, then theirs by the run reached: that run, the
            waking thread and its run."""
            into = [[] for _ in ph["threads"]]
            for i, t in enumerate(ph["threads"]):
                for j, _off, to, run in as_runs(t["runs"]).sends:
                    into[to].append((run, i, j))
            for row in into:
                row.sort(key=lambda w: w[0])
            return [*map(len, into), *(w[k] for row in into for k in range(3) for w in row)]
        flat, at = kept(ph, "senders", inverse), len(ph["threads"])
        rows = []
        for n in flat[:at]:
            rows.append(tuple(flat[at + k * n:at + (k + 1) * n] for k in range(3)))
            at += 3 * n
        ph["_senders"] = rows
    run, frm, at = ph["_senders"][rt]
    k = bisect.bisect_left(run, rr)
    out = []
    while k < len(run) and run[k] == rr:
        out.append((frm[k], at[k]))
        k += 1
    return out


def _marked(ph, *marks):
    """{thread index: [run index, …]} in order: the runs a slice's marks touch — one a mark names, or one that wakes a
    run whose wait a mark names. Every other run is a timed wait and its CPU."""
    out = collections.defaultdict(set)
    for keys in marks:
        for i, j in keys:
            out[i].add(j)
    if marks[0]:
        for key in marks[0]:
            for i, j in _senders(ph, *key):
                out[i].add(j)
    return {i: sorted(js) for i, js in out.items()}


def _plain_runs(me, runs, lo, hi, shift, fixed):
    """Runs `lo` to `hi`, which no mark touches (D14): each the wait until its recorded time, `shift` from the record's to the file's,
    and its CPU. No later slice's wake falls before `fixed`: the waits up to it are written at once."""
    program = me.program
    pieces, at, times = program.pieces, program.at, program.times
    if hi <= lo:
        return
    if times and runs.ready[lo] + shift < times[-1]:
        program.ordered = False
    if program.ordered:
        k = bisect.bisect_right(runs.ready, fixed - shift, lo, hi)
        if k - lo >= 8:
            cpus = runs.cpu[lo:k].tolist()
            program.timed_runs([r + shift for r in runs.ready[lo:k]], cpus)
            me.demand_us += sum(cpus)
            lo = k
            pieces, at, times = program.pieces, program.at, program.times
    n, spent = 0, 0
    for ready, cpu in zip(runs.ready[lo:hi], runs.cpu[lo:hi]):
        t = ready + shift
        at.append(len(pieces))
        times.append(t)
        pieces.append('{"op":"WAIT_UNTIL","t":%d}' % t)
        if cpu > 0:
            pieces.append('{"op":"RUN","us":%d}' % cpu)
            spent += cpu
            n += 1
    me.demand_us += spent
    program.counts["WAIT_UNTIL"] += hi - lo
    program.counts["RUN"] += n


def _keystroke_marks(ph, q, cut):
    """The input marks of the keystrokes whose seed and served run fall in [q, cut) of the record (D8's rows):
    {(thread, run): channel spec} for the waits, {(thread, run): [(offset, receiver, channel spec)]} for the WAKEs,
    placed waits [(receiver, run, offset, sender)], the seeds, and the count of keystrokes marked."""
    th = ph["threads"]
    wait_on, extra_wakes, placed_waits, seeds = {}, collections.defaultdict(list), [], set()
    n = 0
    for k in ph.get("keystrokes", []):
        if k["how"] not in ("served", "placed") or not k["seed"] or not k["served"]:
            continue
        si, sr = k["seed"]
        vi, vr = k["served"]
        if not (q <= th[si]["runs"][sr][0] < cut and q <= th[vi]["runs"][vr][0] < cut):
            continue
        back = {(h[3], h[4]): h for h in k["hops"]}
        node, path = (vi, vr), []
        while node in back and node != (si, sr):
            h = back[node]
            path.append(h)
            node = (h[0], h[1])
        if node != (si, sr):
            continue                     # no path from the seed to the served run: not marked
        n += 1
        seeds.add((si, sr))
        for st, srun, off, rt, rr, roff, how in path:
            spec = ("input", None) if (rt, rr) == (vi, vr) else ("input", st)
            if how == "recorded":
                wait_on[(rt, rr)] = spec
            else:
                extra_wakes[(st, srun)].append((off, rt, spec))
                placed_waits.append((rt, rr, roff, spec))
    return wait_on, extra_wakes, placed_waits, {sd: "input" for sd in seeds}, n


def timer_runs(ph, serve):
    """D19: the input-serving thread's runs whose chain starts at a timer — walked back through the recorded wakes
    between threads (each run's `from` and its sender's `sends`) to a run woken from outside, that run's waker
    `swapper` (campaign/analyze.py's chain-origin walk, decision 8 of timer wakes by origin)."""
    memo = ph.setdefault("_timer_runs", {})   # kept on the loaded phase: its slices read it again
    if serve not in memo:
        memo[serve] = frozenset(kept(ph, f"timers-{serve}", lambda: sorted(_timer_runs(ph, serve))))
    return memo[serve]


def _timer_runs(ph, serve):
    runs = [as_runs(t["runs"]) for t in ph["threads"]]
    out = set()
    for j in range(len(runs[serve])):
        node, seen = (serve, j), 0
        while seen < 1000 and isinstance(runs[node[0]].waker(node[1]), int) and (wakers := _senders(ph, *node)):
            node, seen = wakers[-1], seen + 1
        if runs[node[0]].waker(node[1]) == "swapper":
            out.add(j)
    return out


def _event_marks(ph, q, cut, serve, taken=frozenset()):
    """D17: the `app:` marks of the slice — each injected event whose seed and served run fall in [q, cut) of the
    record (D8's rows), its recorded chain's hops on `app:<receiver>@<sender>` and the hop into the served run on
    `app:<serve>`, and each run of the input-serving thread whose chain starts at a timer (D19) in [q, cut), its own
    wake on `app:<serve>`; a hop D4 placed (D18) a `WAKE` at the end of the sender's run and a `WAIT` at its
    receiver's recorded offset, as a keystroke's. Returns (wait_on, extra_wakes, placed_waits, seeds
    {(thread, run): "app"}, events marked, timers marked)."""
    th = ph["threads"]
    wait_on, extra_wakes, placed_waits, seeds, n = {}, collections.defaultdict(list), [], {}, 0
    for ev in ph.get("events", []):
        if ev["how"] not in ("served", "placed") or not ev["served"]:
            continue
        si, sr = ev["seed"]
        vi, vr = ev["served"]
        if not (q <= th[si]["runs"][sr][0] < cut and q <= th[vi]["runs"][vr][0] < cut):
            continue
        back = {(h[3], h[4]): h for h in ev["hops"]}
        node, path = (vi, vr), []
        while node in back and node != (si, sr):
            h = back[node]
            path.append(h)
            node = (h[0], h[1])
        if node != (si, sr):
            continue
        n += 1
        seeds[(si, sr)] = "app"
        for st, srun, off, rt, rr, roff, how in path:
            spec = ("app", None) if (rt, rr) == (vi, vr) else ("app", st)
            if how == "recorded":
                wait_on[(rt, rr)] = spec
            else:
                extra_wakes[(st, srun)].append((off, rt, spec))
                placed_waits.append((rt, rr, roff, spec))
    timers = 0
    if serve is not None:   # D19: its own wake at its recorded time, the hops before it at theirs (D10)
        timed = timer_runs(ph, serve)
        ready = as_runs(th[serve]["runs"]).ready
        for j in sorted(timed):
            # a run a keystroke's chain already ends its wait in (`taken`) keeps that wait, and carries no timer row
            if q <= ready[j] < cut and (serve, j) not in seeds and (serve, j) not in wait_on \
                    and (serve, j) not in taken:
                seeds[(serve, j)] = "app"
                timers += 1
    return wait_on, extra_wakes, placed_waits, seeds, n, timers


def _channel(kind, me, waker_id):
    return f"{kind}:{me}" if waker_id is None else f"{kind}:{me}@{waker_id}"


def scale_factors(entry, scale):
    """{thread key: (run factor, gap factor)} for the threads a corner set names (13.3 spec, decision 18): each item
    of `scale` names threads by their process kind (optional) and comm, and scales their runs (`runs`) or the gaps
    between their outside wakes (`gaps`); two items on one thread multiply. An item naming no thread of the entry's
    repeats is refused."""
    out = {}
    keys = [tuple(k) for k in registry()[entry].get("keys") or ()]
    for item in scale or ():
        hit = [k for k in keys if k[2] == item["comm"] and item.get("process") in (None, k[0])]
        if not hit:
            raise ValueError(f"{entry}: no recorded thread {item.get('process') or '*'}/{item['comm']} to scale")
        for k in hit:
            r, g = out.get(k, (1.0, 1.0))
            out[k] = (r * float(item.get("runs", 1.0)), g * float(item.get("gaps", 1.0)))
    return out


def unroll(timeline, task, iid, params, wakes, slices=None, closed_edges=False):
    """The entry's thread tasks for this instance: ([_Thread], head id, report, processes). `slices`, when given,
    replaces the seeded draw — the alone-on-the-lane check replays a chosen repeat's phase whole (decision 21).
    `closed_edges` (the check's comparison only, not a compile mode): every recorded wake between two threads a WAKE,
    the form D10 replaced."""
    spec = params["threads"]
    entry = spec["entry"]
    seed = timeline.seed
    t0, t1 = task["arrive"], task["depart"] or timeline.duration_us
    if slices is None:
        slices = task_slices(timeline, task, iid, params)
    keys, procs = set(), {}
    for s in slices:
        ph = _load(s["asset"])["phases"][s["phase"]]
        for t in ph["threads"]:
            keys.add(tuple(t["key"]))
        for p in ph["procs"]:   # every process of the tree, one running no thread among them (decision 8, D9)
            procs.setdefault((p["kind"], p["rank"]), p["comm"])
    ordered = sorted(keys)
    # a thread task's id is its key's place among every key of the entry's repeats, so one thread keeps its id in
    # every file that replays it; without the list, among the keys drawn
    listed = {tuple(k): n for n, k in enumerate(registry()[entry].get("keys") or ordered)}
    unlisted = [k for k in ordered if k not in listed]
    if unlisted:
        raise ValueError(f"{iid}: thread keys missing from dataset/thread-streams.yaml's {entry} list: {unlisted[:3]}")
    threads = {}
    for key in ordered:
        kind, prank, comm, _trank = key
        threads[key] = _Thread(key, f"{iid}.t{listed[key]:03d}", comm, f"{iid}:{kind}#{prank}")
    serve_key = tuple(spec["serve"]) if spec.get("serve") else None
    deliver_key = tuple(spec["deliver"]) if spec.get("deliver") else None
    factors = scale_factors(entry, spec.get("scale"))
    spans = {a["name"]: a["phases"] for a in registry()[entry]["assets"]}
    marked = events_marked = timers_marked = cycles_marked = 0
    for s in slices:
        ph = _load(s["asset"])["phases"][s["phase"]]
        th = ph["threads"]
        q, end, base = s["q"], s["end"], s["file_from"]
        cut = q + s["take"]
        ids = [threads[tuple(t["key"])].id for t in th]
        runf = [factors.get(tuple(t["key"]), (1.0, 1.0))[0] for t in th]
        gapf = [factors.get(tuple(t["key"]), (1.0, 1.0))[1] for t in th]
        wait_on, extra_wakes, placed_waits, seeds, n = ({}, {}, [], {}, 0) if s["phase"] not in ("driven", "driven-build") \
            else _keystroke_marks(ph, q, cut)
        marked += n
        serve = next((i for i, t in enumerate(th) if tuple(t["key"]) == serve_key), None)
        app_wait, app_extra, app_placed, app_seeds, ne, nt = _event_marks(ph, q, cut, serve, set(wait_on) | set(seeds))
        events_marked, timers_marked = events_marked + ne, timers_marked + nt
        wait_on = {**app_wait, **wait_on}
        seeds = {**app_seeds, **seeds}
        # D22: a cycle start of the reference thread in [q, cut) of the record, its own wake on cycle:<thread> at its
        # recorded time — the k-th the start of the thread's job k, due at the (k+1)-th (metrics doc §6.2)
        cyc = ph.get("cycles")
        if cyc:
            ri = cyc[0]
            for j in cyc[1]:
                if q <= th[ri]["runs"][j][0] < cut:
                    seeds[(ri, j)] = "cycle"
                    wait_on.pop((ri, j), None)
                    cycles_marked += 1
        extra_wakes = collections.defaultdict(list, {k: list(v) for k, v in extra_wakes.items()})
        for k, v in app_extra.items():
            extra_wakes[k] += v
        placed_waits = list(placed_waits) + app_placed
        placed_at = collections.defaultdict(list)
        for rt, rr, roff, wspec in placed_waits:
            placed_at[(rt, rr)].append((roff, wspec))

        def placed(i, ready, q=q, end=end, base=base, gapf=gapf):
            """The run's file time, None where the slice does not replay it. A thread whose gaps a corner set scales
            (decision 18) replays the record from the slice's start for the slice's span over the factor, each wake
            at the slice's start plus the factor times its offset — every gap between its outside wakes scaled."""
            g = gapf[i]
            if g == 1.0:
                return base + (ready - q) if q <= ready < end else None
            return base + int(round(g * (ready - q))) if q <= ready < q + (end - q) / g else None

        def compiled(i, j, th=th):
            ft = placed(i, th[i]["runs"].ready[j])
            return ft is not None and ft < t1
        ready_of = _indexed(ph)
        marks = _marked(ph, wait_on, seeds, extra_wakes, placed_at)
        for me in threads.values():   # no later wake falls before this slice's start
            me.program.settle(base)
        for i, t in enumerate(th):
            me = threads[tuple(t["key"])]
            rf, runs = runf[i], t["runs"]
            if ready_of[i] is None or closed_edges or (rf, gapf[i]) != (1.0, 1.0):
                read = range(len(runs))
            else:   # the runs the slice replays; those no mark touches are written here, between those one does
                lo = bisect.bisect_left(ready_of[i], q)
                hi = bisect.bisect_left(ready_of[i], min(end, q + t1 - base))
                read = [j for j in marks.get(i, ()) if lo <= j < hi]
            plain_to = None if isinstance(read, range) else lo
            for j in list(read) + ([] if plain_to is None else [hi]):
                if plain_to is not None:
                    _plain_runs(me, runs, plain_to, j, base - q, base + s["take"])
                    plain_to = j + 1
                    if j == hi:
                        break
                cpu, sends = runs.cpu[j], runs.sends.get(j)
                ft = placed(i, runs.ready[j])
                if ft is None or ft >= t1:
                    continue
                cpu, scaled = me.scale(cpu, rf)
                if rf != 1.0:
                    sends = [(scaled(off), rt, rr) for off, rt, rr in sends]
                # the wait that ends the block before the run
                if (i, j) in seeds:   # the outside event's own wake: on the seed's channel, `@in` off the serving thread
                    kind = seeds[(i, j)]
                    ch = _channel(kind, me.id, "in" if kind == "app" and i != serve else None)
                    wakes.append((ft, me.id, ch))
                elif (i, j) in wait_on:
                    kind, sender = wait_on[(i, j)]
                    ch = _channel(kind, me.id, None if sender is None else ids[sender])
                elif closed_edges and runs.frm[j] >= 0:
                    ch = _channel("event", me.id, ids[runs.frm[j]])
                else:   # D14: an outside wake at its recorded time, the wait and its wake one step
                    ch = None
                if ch is None:
                    me.program.until(ft)
                else:
                    me.program.add({"op": "WAIT", "channel": ch})
                # the run: its WAKEs at their offsets, a placed hop's WAIT at its receiver offset
                points = []
                for off, rt, rr in sends:
                    if not compiled(rt, rr) or (not closed_edges and (rt, rr) not in wait_on):
                        continue
                    if (rt, rr) in wait_on:
                        kind, sender = wait_on[(rt, rr)]
                        wch = _channel(kind, ids[rt], None if sender is None else ids[sender])
                    else:
                        wch = _channel("event", ids[rt], ids[i])
                    points.append((off, 1, {"op": "WAKE", "target": ids[rt], "channel": wch}))
                for off, rt, (kind, sender) in extra_wakes.get((i, j), []):
                    wch = _channel(kind, ids[rt], None if sender is None else ids[sender])
                    points.append((min(scaled(off), cpu), 2, {"op": "WAKE", "target": ids[rt], "channel": wch}))
                for roff, (kind, sender) in placed_at.get((i, j), []):
                    wch = _channel(kind, me.id, None if sender is None else ids[sender])
                    points.append((min(scaled(roff), cpu), 0, {"op": "WAIT", "channel": wch}))
                at = 0
                for off, _order, op in sorted(points, key=lambda p: (p[0], p[1])):
                    me.run(off - at)
                    at = max(at, off)
                    me.program.add(op)
                me.run(cpu - at)
            # decision 18 (13.3 Q50): a thread whose shorter gaps need more of the record than its repeat's steady phase
            # holds past the slice's start continues from the phase's start, its runs timed waits at their scaled
            # offsets; a launch or an operation reads on in its own record alone
            g, span = gapf[i], spans[s["asset"]][s["phase"]]
            want = (end - q) / g if g < 1.0 else 0
            if s["phase"] in ("launch", "op") or q + want <= span or not t["runs"]:
                continue
            lap = span - q   # the offset from the slice's start at which the phase's start replays again
            while lap < want:
                for ready, _t_in, cpu, _frm, _sends in t["runs"]:
                    ft = base + int(round(g * (lap + ready)))
                    if lap + ready >= want or ft >= t1:
                        lap = want
                        break
                    me.program.until(ft)
                    me.run(me.scale(cpu, rf)[0])
                else:
                    lap += span
    head = threads[deliver_key].id if deliver_key in threads else None
    for me in threads.values():
        # D14: the k-th outside wait ends at the k-th of the thread's outside wake times — their pairing as the
        # simulator's mailbox gives it (contract §3, the WAIT row), where a seam's overlap (D2) puts the entering
        # recording's first wakes before the leaving one's last (Program.settle)
        me.program.add({"op": "WAIT", "channel": _channel("event", me.id, None)})
    report = {"entry": entry, "keystrokes_marked": marked, "events_marked": events_marked,
              "timers_marked": timers_marked, "cycles_marked": cycles_marked,
              "operations": [{"name": s["operation"], "at_us": s["file_from"], "duration_us": s["take"]}
                             for s in slices if s.get("operation")],
              "slices": [{k: s[k] for k in ("file_from", "take", "asset", "repeat", "phase", "q", "end")} for s in slices],
              "serve": threads[serve_key].id if serve_key in threads else None, "deliver": head}
    missing = sorted({key[:2] for key in ordered} - set(procs))
    if missing:
        raise ValueError(f"{iid}: threads of processes no snapshot lists: {missing}")
    focus = _focus_of(spec, slices, iid)
    report["focus_process"] = focus
    processes = process_list(entry, slices, iid, t1, focus)
    listed = {p["id"] for p in processes}   # but a process that runs in no part of the print the file replays
    return [threads[k] for k in ordered if threads[k].process in listed], head, report, processes


def slices_work(slices, t1):
    """(the CPU, µs, of the runs the slices replay before `t1`; how many times a thread of them starts or blocks, at
    most: once a thread, once a run and once a wait D4 places inside one)."""
    total = runs = 0
    for s in slices:
        ph = _load(s["asset"])["phases"][s["phase"]]
        ready, spent = _spent(ph)
        runs += len(ph["threads"]) + sum(len(k["hops"]) for kind in ("keystrokes", "events") for k in ph.get(kind, ()))
        lo, hi = bisect.bisect_left(ready, s["q"]), bisect.bisect_left(ready, min(s["end"], s["q"] + t1 - s["file_from"]))
        total += spent[hi] - spent[lo] if hi > lo else 0
        runs += max(0, hi - lo)
    return total, runs


def _spent(ph):
    """(every run's ready time in order, the CPU of the runs before each), kept on the phase and beside its file."""
    if "_spent" not in ph:
        def merged():
            pairs = sorted((r, c) for t in ph["threads"] for r, c in zip(as_runs(t["runs"]).ready, as_runs(t["runs"]).cpu))
            return [*(r for r, _c in pairs), *itertools.accumulate((c for _r, c in pairs), initial=0)]
        flat = kept(ph, "spent", merged)
        ph["_spent"] = flat[:len(flat) // 2], flat[len(flat) // 2:]
    return ph["_spent"]


def _focus_of(spec, slices, iid):
    """Decision 23: the focus holder is the delivering thread's process, whether or not that thread runs in the
    draws — None where the entry names no delivering thread or no slice lists its process."""
    deliver = spec.get("deliver")
    if not deliver:
        return None
    key = tuple(deliver[:2])
    listed = any((p["kind"], p["rank"]) == key for s in slices for p in _load(s["asset"])["phases"][s["phase"]]["procs"])
    return f"{iid}:{deliver[0]}#{deliver[1]}" if listed else None


# a launch, an operation and a batch job: the phases whose processes start partway through a file (decision 22);
# every other phase is the application's steady state, its processes the snapshots list
PASSING = ("launch", "op", "job")


def _proc_of(t, ph):
    """The recorded process a stream thread belongs to: its `proc` index, or the first of its key's processes."""
    if "proc" in t:
        return ph["procs"][t["proc"]]
    return next(p for p in ph["procs"] if (p["kind"], p["rank"]) == tuple(t["key"][:2]))


def process_list(entry, slices, iid, t1, focus):
    """The instance's processes, `[{id, name, …}]` in their key order, each in one of decision 22's forms (D41):

      - a lasting process — one the entry's steady phases list (dataset/thread-streams.yaml's `lasting`, or a steady
        slice drawn here) — carries no times of its own: the application's arrival and departure (D9);
      - a process a launch starts that does not last starts by the program's progress: a child, `parent` the focus
        process, counted under it by the projection;
      - a process an operation starts arrives at the operation's start, with no departure — one entry for each
        recorded process of the key that runs in the file's operations, at the first that runs it, the first under
        the key's id and the thread tasks', each later one under `<id>/<n>`; a key none of whose processes runs in
        them, one entry at its first operation;
      - a process the editor starts to follow a job that prints in it (14.9 spec, decision 12) arrives with its first
        run there, one entry for its key.
    """
    lasting = {tuple(k) for k in registry()[entry].get("lasting") or ()}
    for s in slices:
        if s["phase"] not in PASSING and not s.get("prints"):
            lasting |= {(p["kind"], p["rank"]) for p in _load(s["asset"])["phases"][s["phase"]]["procs"]}
    names, seen = {}, collections.defaultdict(list)   # key -> [(file time, form, recorded process or None)]
    for s in slices:
        ph = _load(s["asset"])["phases"][s["phase"]]
        q, end, base = s["q"], s["end"], s["file_from"]
        last = min(end, q + t1 - base)
        running = {(s["asset"], _proc_of(t, ph)["pid"]) for t in ph["threads"] if s["phase"] in PASSING
                   and any(q <= r < last for r in as_runs(t["runs"]).ready)}
        for p in ph["procs"]:
            key = (p["kind"], p["rank"])
            names.setdefault(key, p["comm"])
            rec = (s["asset"], p["pid"])
            if key in lasting:
                continue
            if s["phase"] == "launch":
                seen[key].append((base, "child", rec))
            elif s["phase"] == "op":
                seen[key].append((base, "op", rec if rec in running else None))
            elif s.get("prints"):
                runs = [as_runs(t["runs"]).ready for t in ph["threads"] if _proc_of(t, ph)["pid"] == p["pid"]]
                first = min((r[k] for r in runs if (k := bisect.bisect_left(r, q)) < len(r) and r[k] < last), default=None)
                if first is not None:
                    seen[key].append((base + first - q, "op", ("prints", *key)))
    out = []
    for key in sorted(names):
        pid = f"{iid}:{key[0]}#{key[1]}"
        if key not in lasting and not seen[key]:   # the editor's, running in no part of the print the file replays
            continue
        if key in lasting:
            out.append({"id": pid, "name": names[key]})
            continue
        rows, taken = [], set()
        for t, form, rec in sorted(seen[key], key=lambda x: x[0]):
            if rec is None or rec not in taken:
                taken.add(rec)
                rows.append((t, form, rec))
        rows = [r for r in rows if r[2] is not None] or rows[:1]
        for n, (t, form, _rec) in enumerate(rows):
            if form == "child" and focus is None:
                raise ValueError(f"{iid}: a launch's process {names[key]!r} has no focus process to be counted under")
            out.append({"id": pid if n == 0 else f"{pid}/{n + 1}", "name": names[key],
                        **({"parent": focus} if form == "child" else {"t_arrive": t})})
    if focus is not None and any(p["id"] == focus and len(p) > 2 for p in out):
        raise ValueError(f"{iid}: the focus process {focus!r} is not one of the application's lasting processes")
    return out


# ---- the batch entries (D29–D31, D33) ---------------------------------------------------------------------------

def batch_bound(value):
    """A replayed batch job's `total_work` (D30, D33): ("whole", None), ("fraction", f) for `<f> whole`, or
    ("us", µs) for a duration."""
    from .units import parse_us
    text = str(value).strip()
    if text == "whole":
        return "whole", None
    if text.endswith(" whole"):
        f = float(text[:-len(" whole")])
        if not 0 < f <= 1:
            raise ValueError(f"total_work {value!r}: a fraction of the job is in (0, 1]")
        return ("whole", None) if f == 1 else ("fraction", f)
    return "us", parse_us(text)


def _batch_cut(th, total):
    """{thread index: (runs kept, the last one's CPU µs)}: the job's runs from its start, in the record's order of
    first schedule-in, until `total` µs of its CPU are spent (D30); None keeps the whole job."""
    if total is None:
        return {i: (len(t["runs"]), t["runs"][-1][2] if t["runs"] else 0) for i, t in enumerate(th)}
    order = sorted((r[1], i, j) for i, t in enumerate(th) for j, r in enumerate(t["runs"]))
    whole = sum(th[i]["runs"][j][2] for _t_in, i, j in order)
    if total > whole:
        raise ValueError(f"a bound of {total} µs is more than the drawn repeat's {whole} µs of CPU (D30)")
    out, spent = {}, 0
    for _t_in, i, j in order:
        if spent >= total:
            break
        cpu = min(th[i]["runs"][j][2], total - spent)
        spent += cpu
        out[i] = (j + 1, cpu)
    return out


def batch_repeat(timeline, task, iid, params, asset_name=None):
    """The recorded repeat a batch job draws by the seed, or the one named."""
    holding = _holding(params["threads"]["entry"], "job", iid)
    return next(x for x in holding if x["name"] == asset_name) if asset_name else \
        holding[min(int(sampling.uniform(timeline.seed, iid, "threads", "job", "repeat") * len(holding)), len(holding) - 1)]


def _batch_draw(timeline, task, iid, params, asset_name=None):
    """A batch job's draw: (asset, its job phase, the bound's total or None for whole, the kept runs, the whole's CPU)."""
    asset = batch_repeat(timeline, task, iid, params, asset_name)
    ph = _load(asset["name"])["phases"]["job"]
    whole = sum(sum(as_runs(t["runs"]).cpu) for t in ph["threads"])
    kind, value = batch_bound(task["bind"]["total_work"])
    total = None if kind == "whole" else value if kind == "us" else int(round(whole * value))
    return asset, ph, total, _batch_cut(ph["threads"], total), whole


def _batch_processes(ph, keep, total, iid):
    """(processes, focus process) of a batch job: decision 22 (D41) — the job's root starts by the script, with the
    job's arrival; every other process of the job starts by its progress, a child counted under the root. A cut job
    lists the processes a kept thread runs in. The root is the root thread's process, or where the cut leaves it
    out the first kept thread's."""
    th = ph["threads"]
    root = ph.get("root")
    head = root if root is not None and root in keep else min(keep)
    proc = lambda t: f"{iid}:{t['key'][0]}#{t['key'][1]}"
    focus = proc(th[head])
    running = {proc(th[i]) for i in keep}
    procs = {}
    for p in ph["procs"]:
        procs.setdefault((p["kind"], p["rank"]), p["comm"])
    processes = [{"id": f"{iid}:{k}#{r}", "name": c, **({} if f"{iid}:{k}#{r}" == focus else {"parent": focus})}
                 for (k, r), c in sorted(procs.items()) if total is None or f"{iid}:{k}#{r}" in running]
    return processes, focus


def unroll_batch(timeline, task, iid, params, wakes, asset_name=None):
    """A replayed batch job (D29–D31): one seed-drawn repeat of the job, from its start, whole or cut at its bound
    (D30, D33). Each thread with a run in it is a task, named by its comm, carrying its process, arriving with the
    job. A run woken by another thread of the job on an edge waits on `event:<self>@<waker>`, the waker's run making
    the `WAKE` at its recorded offset; every other run sleeps its recorded block first (decision 9) — or, where the
    binding's `blocks` is `recorded-time` (D37), waits until its recorded ready from the job's arrival. Each thread exits
    after its last run (D31). `asset_name`, when given, replaces the seeded draw — the alone-on-the-lane check
    replays a chosen repeat (decision 21). Returns (threads, head id,
    report, processes) as unroll does."""
    spec = params["threads"]
    entry = spec["entry"]
    blocks = spec.get("blocks", "recorded-length")
    if blocks not in ("recorded-length", "recorded-time"):
        raise ValueError(f"{iid}: the threads binding's blocks is {blocks!r}, not recorded-length or recorded-time")
    at_time = blocks == "recorded-time"
    asset, ph, total, keep, whole = _batch_draw(timeline, task, iid, params, asset_name)
    # a job whose blocks are lengths is the same text in every file that draws the same repeat under the same id; one
    # whose blocks end at a time moves with its arrival
    key = (asset["name"], asset.get("sha256"), iid, total, task["arrive"] if at_time else None)
    if asset.get("sha256") and key in _JOBS:
        _JOBS.move_to_end(key)
        out, head, processes, focus = _JOBS[key]
        return out, head, _batch_report(entry, asset, task, whole, out, head, focus), processes
    th = ph["threads"]
    listed = {tuple(k): n for n, k in enumerate(registry()[entry].get("keys") or sorted(tuple(t["key"]) for t in th))}
    unlisted = [tuple(t["key"]) for t in th if tuple(t["key"]) not in listed]
    if unlisted:
        raise ValueError(f"{iid}: thread keys missing from dataset/thread-streams.yaml's {entry} list: {unlisted[:3]}")
    ids = [f"{iid}.t{listed[tuple(t['key'])]:03d}" for t in th]
    # the runs a kept run's WAKE reaches: a hand-off whose sending run the cut leaves out sleeps its block instead
    received = collections.defaultdict(set)
    for i, (n, _c) in keep.items():
        for j, _off, rt, rr in as_runs(th[i]["runs"]).sends:
            if j < n and rt in keep and rr < keep[rt][0]:
                received[rt].add(rr)
    out = []
    for i, t in enumerate(th):
        if i not in keep:
            continue
        kind_, prank, comm, _trank = t["key"]
        me = _Thread(tuple(t["key"]), ids[i], comm, f"{iid}:{kind_}#{prank}")
        n, last_cpu = keep[i]
        runs, reached = as_runs(t["runs"]), received[i]
        sends_of = collections.defaultdict(list)
        for j, *send in runs.sends:
            sends_of[j].append(send)
        for j, (_ready, cpu, frm, block) in enumerate(zip(runs.ready[:n], runs.cpu[:n], runs.frm[:n], runs.block[:n])):
            if j == n - 1:
                cpu = last_cpu
            if frm >= 0 and j in reached:   # D29: a hand-off from another thread of the job
                me.program.add({"op": "WAIT", "channel": _channel("event", me.id, ids[frm])})
            elif (j > 0 or block > 0) and at_time:   # D37: the block ends at its recorded time from the job's arrival
                me.program.until(task["arrive"] + max(0, int(_ready)))
            elif j > 0 or block > 0:   # decision 9: a block ended from outside the job, its recorded length — 0
                # where the recorded wake falls before the recorded switch-out, still a block (`sched_waking` can be
                # stamped while the sleeping CPU has yet to record its switch: docs/references.md, linux-perf-sched)
                me.program.add({"op": "SLEEP", "us": max(0, int(block))})
            at = 0
            for off, rt, rr in sorted(sends_of.get(j, ())):
                if rt not in keep or rr >= keep[rt][0]:
                    continue
                off = min(off, cpu)
                me.run(off - at)
                at = max(at, off)
                me.program.add({"op": "WAKE", "target": ids[rt], "channel": _channel("event", ids[rt], ids[i])})
            me.run(cpu - at)
        me.program.add({"op": "EXIT"})
        out.append(me)
    root = ph.get("root")
    head = ids[root] if root is not None and root in keep else out[0].id
    processes, focus = _batch_processes(ph, keep, total, iid)
    out = sorted(out, key=lambda t: t.id)
    if asset.get("sha256"):
        for me in out:
            me.program.settle()
        _JOBS[key] = (out, head, processes, focus)
        while len(_JOBS) > _JOBS_KEPT:
            _JOBS.popitem(last=False)
    return out, head, _batch_report(entry, asset, task, whole, out, head, focus), processes


def job_work(asset, blocks):
    """{cpu, blocks, until, stops} of a recorded job replayed whole: its CPU, µs; the most its `SLEEP`s can add to its
    end, µs; where its blocks end at recorded times, the latest of them from its arrival, µs; and how many times a
    thread of it starts or blocks. Kept beside the record."""
    ph = _load(asset["name"])["phases"]["job"]
    at_time = blocks == "recorded-time"
    cpu, slept, until = kept(ph, "work-until" if at_time else "work", lambda: _job_work(ph, at_time))
    return {"cpu": cpu, "blocks": slept, "until": until, "stops": sum(len(as_runs(t["runs"])) + 1 for t in ph["threads"])}


def _job_work(ph, at_time):
    """`job_work`'s three values. The second is the largest sum of `SLEEP`s along one path of the job's threads, a path
    going on in a thread or crossing a `WAKE` to the `WAIT` it ends.

    From the job's last instant back, one thread at a time holds the end up: the one running or runnable then; where it
    was blocked waiting, the one whose `WAKE` ended the wait. While that thread is runnable a work-conserving lane is
    busy, so the lane idles only while it sleeps: a job ends by its start, the CPU spent from then on and this sum. The
    k-th `WAIT` of a task on a channel ends at the k-th `WAKE` on it, whatever the policy."""
    runs = [as_runs(t["runs"]) for t in ph["threads"]]
    cpu = sum(sum(r.cpu) for r in runs)
    received = [set() for _ in runs]
    for r in runs:
        for _j, _off, rt, rr in r.sends:
            received[rt].add(rr)
    waits = [[j in got and r.frm[j] >= 0 for j in range(len(r))] for r, got in zip(runs, received)]
    if at_time:   # its blocks end at a time or at a hand-off: none of it sleeps
        return [cpu, 0, max((max(0, r.ready[j]) for r, w in zip(runs, waits) for j in range(len(r))
                             if not w[j] and (j or r.block[j] > 0)), default=0)]
    at, slept = [0] * len(runs), [0] * len(runs)          # the next run of each thread; the sum along its longest path
    sent = collections.defaultdict(lambda: array.array("q"))   # (receiver, sender): the sum at each WAKE, in order
    taken = collections.Counter()
    blocked, ready = {}, list(range(len(runs)))
    while ready:
        i = ready.pop()
        r, w, j, total = runs[i], waits[i], at[i], slept[i]
        while j < len(r):
            if w[j]:
                key = (i, r.frm[j])
                k = taken[key]
                if k >= len(sent[key]):
                    blocked[i] = r.frm[j]
                    break
                total = max(total, sent[key][k])
                taken[key] = k + 1
            elif j or r.block[j] > 0:
                total += max(0, r.block[j])
            for _off, rt, _rr in sorted(r.sends.get(j)):
                sent[(rt, i)].append(total)
                if blocked.get(rt) == i:
                    del blocked[rt]
                    ready.append(rt)
            j += 1
        at[i], slept[i] = j, total
    if blocked:
        raise ValueError(f"threads wait for a wake no thread of the job sends: {sorted(blocked.items())[:3]}")
    return [cpu, max(slept, default=0), 0]


_JOBS, _JOBS_KEPT = collections.OrderedDict(), 4   # the last jobs compiled, whole


def _batch_report(entry, asset, task, whole, out, head, focus):
    return {"entry": entry, "slices": [{"repeat": asset.get("repeat"), "phase": "job", "asset": asset["name"]}],
            "bound": task["bind"]["total_work"], "job_us": whole, "replayed_us": sum(t.demand_us for t in out),
            "deliver": head, "serve": None, "focus_process": focus, "operations": []}
