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
"""

import collections
import gzip
import hashlib
import json
import pathlib

import yaml

from . import sampling

DATASET = pathlib.Path(__file__).resolve().parents[2]
REGISTRY = DATASET / "thread-streams.yaml"
CACHE = DATASET / "threads"
_DOCS = collections.OrderedDict()   # a few parsed streams at a time: each is a repeat of every thread
_KEEP = 3
_REGISTRY = {}


def registry():
    if not _REGISTRY:
        _REGISTRY.update(yaml.safe_load(REGISTRY.read_text())["entries"] or {})
    return _REGISTRY


def _records(entry, phase):
    return any(phase in x.get("phases", {}) for x in registry()[entry]["assets"])


def _holding(entry, phase, pool, iid):
    """The recorded repeats — the entry's assets — holding `phase` that a draw picks from: every one, or with `pool`
    ({entry: asset names}) those on the compiled set's side of the entry's pool (13.3 spec, decisions 11 and 12).
    Called where a draw is made; a side that leaves none is refused, as is an entry that records no such phase."""
    holding = [x for x in registry()[entry]["assets"] if phase in x.get("phases", {})]
    if not holding:
        raise ValueError(f"{iid}: no {entry} stream holds a {phase} phase")
    if pool is not None:
        side = pool.get(entry, ())
        holding = [x for x in holding if x["name"] in side]
        if not holding:
            raise ValueError(f"{iid}: no {entry} repeat holding a {phase} phase is on this set's side of the pool "
                             f"(13.3 spec, decisions 11 and 12)")
    return holding


def drawn(report):
    """{entry: [asset, …]} — the recorded repeats a compiled file's replayed tasks replay, from its report; a
    trace-replay variant's stream record (an entry still on tables, 13.3 spec, decision 18) is no recorded repeat."""
    out = collections.defaultdict(set)
    for rep in (report.get("replay") or {}).values():
        if "entry" not in rep:
            continue
        out[rep["entry"]].update(s["asset"] for s in rep["slices"])
    return {e: sorted(a) for e, a in sorted(out.items())}


def core_side(*manifests):
    """{entry: {asset, …}} — every recorded repeat a file of the given manifests' `draws` replays: of the core set's
    and its variants' manifests, everything but the tuning set's side of each pool (13.3 spec, decisions 11, 12)."""
    out = collections.defaultdict(set)
    for manifest in manifests:
        for per_file in (manifest.get("draws") or {}).values():
            for entry, assets in per_file.items():
                out[entry].update(assets)
    return dict(out)


def tuning_side(core):
    """{entry: {asset, …}} — each replayed entry's recorded repeats no core or variant file replays (decision 11)."""
    return {entry: {a["name"] for a in e["assets"]} - core.get(entry, set()) for entry, e in registry().items()}


def _load(name):
    if name in _DOCS:
        _DOCS.move_to_end(name)
        return _DOCS[name]
    path = CACHE / name
    if not path.exists():
        raise ValueError(f"no stream {name} in dataset/threads/ (run dataset/tools/fetch_streams.py)")
    data = path.read_bytes()
    pinned = next((a.get("sha256") for e in registry().values() for a in e["assets"] if a["name"] == name), None)
    if pinned and hashlib.sha256(data).hexdigest() != pinned:
        raise ValueError(f"stream {name} differs from its SHA-256 in dataset/thread-streams.yaml")
    doc = json.loads(gzip.decompress(data))
    _DOCS[name] = doc
    while len(_DOCS) > _KEEP:
        _DOCS.popitem(last=False)
    return doc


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
    what the segment's slices are drawn over — (outer from, outer to, the draw's key): a driven segment's its window,
    or for a window that is a slice of a stream window (`slice_of`, 9.18 spec, decision 1) that window, so a derived
    file's driven replay is its base's over the derived span; an idle segment's its own span, keyed by its order."""
    out, t, n_idle = [], t0, 0
    for j, w in enumerate(sorted(windows, key=lambda w: w["from"])):
        a, b = max(t0, w["from"]), min(t1, w["to"])
        if b <= a:
            continue
        if a > t:
            out.append((t, a, "idle", (t, a, ("idle", n_idle))))
            n_idle += 1
        outer = w.get("slice_of") or {"from": w["from"], "to": w["to"], "index": j}
        out.append((a, b, "driven", (outer["from"], outer["to"], ("driven", outer["index"]))))
        t = b
    if t < t1:
        out.append((t, t1, "idle", (t, t1, ("idle", n_idle))))
    return out


def _draw(entry, seed, iid, phase, lo, hi, key, pool=None):
    """The slices covering the file span [lo, hi) of one draw, each placed at its file start."""
    holding = _holding(entry, phase, pool, iid)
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


def _launch_slice(entry, seed, iid, t0, t1, pool=None):
    """D13: a task the file starts mid-file — arriving after 0 s; one at 0 s is already steady (9.10 D21) — replays one
    seed-drawn launch repeat from the application's exec, its own recorded start, for the launch's length; None for a
    task at 0 s or an entry with no launch streams."""
    if t0 <= 0 or not _records(entry, "launch"):
        return None
    holding = _holding(entry, "launch", pool, iid)
    asset = holding[min(int(sampling.uniform(seed, iid, "threads", "launch", "repeat") * len(holding)), len(holding) - 1)]
    take = min(asset["phases"]["launch"], t1 - t0)
    busy = _load(asset["name"])["phases"]["launch"]["busy"]
    return {"file_from": t0, "take": take, "asset": asset["name"], "repeat": asset.get("repeat"), "phase": "launch",
            "q": 0, "end": _next_quiescent(busy, take)}


def _op_slices(entry, seed, iid, ops, t0, t1, pool=None):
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
            holding = _holding(entry, "op", pool, iid)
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


def draw_slices(entry, seed, iid, t0, t1, windows, ops=(), pool=None):
    """The slices a task replays: [{file_from, take, asset, phase, q, end}] — q the slice's quiescent start in the
    record, `take` the file time it covers before the next slice, `end` where its leaving recording stops (D2). A
    segment drawn over a longer span keeps the part of that draw it covers; where its start falls inside a slice, it
    enters that slice's recording at the first quiescent point at or after the instant it starts at (D2). A task
    arriving mid-file replays its launch first, its steady segments from the launch's end (D13); an operation cuts
    its span out of the segment it falls in, which re-enters its own draw past it (D15)."""
    slices = []
    launch = _launch_slice(entry, seed, iid, t0, t1, pool)
    if launch is not None:
        slices.append(launch)
        t0 += launch["take"]
    op_slices = _op_slices(entry, seed, iid, [o for o in ops if o["at"] >= t0], t0, t1, pool)
    cuts = [(o["file_from"], o["file_from"] + o["take"]) for o in op_slices]
    # an entry whose record carries one phase — a periodic entry's `play` (D22), a desktop client's idle, shown or
    # steady phase (D27) — plays it over its whole lifetime, its input windows aside, as its pooled tables did
    carried = {p for x in registry()[entry]["assets"] for p in x.get("phases", {}) if p != "launch"}
    one = next(iter(carried)) if len(carried) == 1 else None
    spans = [(t0, t1, one, (t0, t1, (one, 0)))] if one and t1 > t0 else segments(t0, t1, windows)
    for a0, b0, phase, (lo, hi, key) in spans:
        for a, b in _minus(a0, b0, cuts):
            for s in _draw(entry, seed, iid, phase, lo, hi, key, pool):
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


class _Thread:
    def __init__(self, key, tid, name, process):
        self.key, self.id, self.name, self.process = key, tid, name, process
        self.program, self.demand_us = [], 0
        self.wait_record = []   # per WAIT in program order: the file time the record shows its run ready, or None
        #                         for a placed hop's WAIT and the closing one (the alone-on-the-lane check reads it)

    def run(self, us):
        if us > 0:
            self.program.append({"op": "RUN", "us": int(us)})
            self.demand_us += int(us)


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
    if serve in memo:
        return memo[serve]
    th = ph["threads"]
    back = {}
    for i, t in enumerate(th):
        for j, r in enumerate(t["runs"]):
            for _off, rt, rr in r[4]:
                back[(rt, rr)] = (i, j)
    out = set()
    for j, r in enumerate(th[serve]["runs"]):
        node, seen = (serve, j), 0
        while isinstance(th[node[0]]["runs"][node[1]][3], int) and node in back and seen < 1000:
            node, seen = back[node], seen + 1
        if th[node[0]]["runs"][node[1]][3] == "swapper":
            out.add(j)
    memo[serve] = out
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
        for j, r in enumerate(th[serve]["runs"]):
            # a run a keystroke's chain already ends its wait in (`taken`) keeps that wait, and carries no timer row
            if j in timed and q <= r[0] < cut and (serve, j) not in seeds and (serve, j) not in wait_on \
                    and (serve, j) not in taken:
                seeds[(serve, j)] = "app"
                timers += 1
    return wait_on, extra_wakes, placed_waits, seeds, n, timers


def _channel(kind, me, waker_id):
    return f"{kind}:{me}" if waker_id is None else f"{kind}:{me}@{waker_id}"


def unroll(timeline, task, iid, params, wakes, slices=None, closed_edges=False, pool=None):
    """The entry's thread tasks for this instance: ([_Thread], head id, report, processes). `slices`, when given,
    replaces the seeded draw — the alone-on-the-lane check replays a chosen repeat's phase whole (decision 21).
    `pool` restricts the draw to the compiled set's side of each entry's recorded repeats (`_holding`).
    `closed_edges` (the check's comparison only, not a compile mode): every recorded wake between two threads a WAKE,
    the form D10 replaced."""
    spec = params["threads"]
    entry = spec["entry"]
    seed = timeline.seed
    t0, t1 = task["arrive"], task["depart"] or timeline.duration_us
    windows = [w for w in timeline.input if w["task"] == task["id"]]
    if slices is None:
        ops = [o for o in getattr(timeline, "operations", []) if o["task"] == task["id"]]
        slices = draw_slices(entry, seed, iid, t0, t1, windows, ops, pool)
    keys, procs = set(), {}
    for s in slices:
        ph = _load(s["asset"])["phases"][s["phase"]]
        for t in ph["threads"]:
            keys.add(tuple(t["key"]))
        for p in ph["procs"]:   # every process of the tree, one running no thread among them (decision 8, D9)
            procs.setdefault((p["kind"], p["rank"]), p["comm"])
    ordered = sorted(keys)
    # a thread task's id is its key's place among every key of the entry's repeats, so one thread keeps its id in
    # every file that replays it, a derived file's and its base's alike; without the list, among the keys drawn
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
    marked = events_marked = timers_marked = cycles_marked = 0
    for s in slices:
        ph = _load(s["asset"])["phases"][s["phase"]]
        th = ph["threads"]
        q, end, base = s["q"], s["end"], s["file_from"]
        cut = q + s["take"]
        ids = [threads[tuple(t["key"])].id for t in th]
        wait_on, extra_wakes, placed_waits, seeds, n = ({}, {}, [], {}, 0) if s["phase"] != "driven" \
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

        def compiled(i, j, q=q, end=end, base=base, th=th):
            ready = th[i]["runs"][j][0]
            return q <= ready < end and base + (ready - q) < t1
        for i, t in enumerate(th):
            me = threads[tuple(t["key"])]
            for j, r in enumerate(t["runs"]):
                ready, _t_in, cpu, frm, sends = r
                if not (q <= ready < end):
                    continue
                ft = base + (ready - q)
                if ft >= t1:
                    continue
                # the wait that ends the block before the run
                if (i, j) in seeds:   # the outside event's own wake: on the seed's channel, `@in` off the serving thread
                    kind = seeds[(i, j)]
                    ch = _channel(kind, me.id, "in" if kind == "app" and i != serve else None)
                    wakes.append((ft, me.id, ch))
                elif (i, j) in wait_on:
                    kind, sender = wait_on[(i, j)]
                    ch = _channel(kind, me.id, None if sender is None else ids[sender])
                elif isinstance(frm, int) and closed_edges:
                    ch = _channel("event", me.id, ids[frm])
                else:   # D14: an outside wake at its recorded time, the wait and its wake one step
                    ch = None
                me.program.append({"op": "WAIT", "channel": ch} if ch is not None else {"op": "WAIT_UNTIL", "t": ft})
                me.wait_record.append(ft)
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
                    points.append((min(off, cpu), 2, {"op": "WAKE", "target": ids[rt], "channel": wch}))
                for roff, (kind, sender) in placed_at.get((i, j), []):
                    wch = _channel(kind, me.id, None if sender is None else ids[sender])
                    points.append((min(roff, cpu), 0, {"op": "WAIT", "channel": wch}))
                at = 0
                for off, _order, op in sorted(points, key=lambda p: (p[0], p[1])):
                    me.run(off - at)
                    at = max(at, off)
                    me.program.append(op)
                    if op["op"] == "WAIT":
                        me.wait_record.append(None)
                me.run(cpu - at)
    head = threads[deliver_key].id if deliver_key in threads else None
    for me in threads.values():
        # D14: the k-th outside wait ends at the k-th of the thread's outside wake times — their pairing as the
        # simulator's mailbox gives it (contract §3, the WAIT row), where a seam's overlap (D2) puts the entering
        # recording's first wakes before the leaving one's last
        steps = [op for op in me.program if op["op"] == "WAIT_UNTIL"]
        for op, t in zip(steps, sorted(op["t"] for op in steps)):
            op["t"] = t
        me.program.append({"op": "WAIT", "channel": _channel("event", me.id, None)})
        me.wait_record.append(None)
    report = {"entry": entry, "keystrokes_marked": marked, "events_marked": events_marked,
              "timers_marked": timers_marked, "cycles_marked": cycles_marked,
              "operations": [{"name": s["operation"], "at_us": s["file_from"], "duration_us": s["take"]}
                             for s in slices if s.get("operation")],
              "slices": [{k: s[k] for k in ("file_from", "take", "asset", "repeat", "phase", "q", "end")} for s in slices],
              "serve": threads[serve_key].id if serve_key in threads else None, "deliver": head}
    missing = sorted({key[:2] for key in ordered} - set(procs))
    if missing:
        raise ValueError(f"{iid}: threads of processes no snapshot lists: {missing}")
    processes =[{"id": f"{iid}:{kind}#{rank}", "name": comm} for (kind, rank), comm in sorted(procs.items())]
    report["focus_process"] = threads[deliver_key].process if deliver_key in threads else None
    return [threads[k] for k in ordered], head, report, processes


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


def unroll_batch(timeline, task, iid, params, wakes, asset_name=None, pool=None):
    """A replayed batch job (D29–D31): one seed-drawn repeat of the job, from its start, whole or cut at its bound
    (D30, D33). Each thread with a run in it is a task, named by its comm, carrying its process, arriving with the
    job. A run woken by another thread of the job on an edge waits on `event:<self>@<waker>`, the waker's run making
    the `WAKE` at its recorded offset; every other run sleeps its recorded block first (decision 9) — or, where the
    binding's `blocks` is `recorded-time` (D37), waits until its recorded ready from the job's arrival. Each thread exits
    after its last run (D31). `asset_name`, when given, replaces the seeded draw — the alone-on-the-lane check
    replays a chosen repeat (decision 21); `pool` restricts the draw as unroll's does. Returns (threads, head id,
    report, processes) as unroll does."""
    spec = params["threads"]
    entry = spec["entry"]
    blocks = spec.get("blocks", "recorded-length")
    if blocks not in ("recorded-length", "recorded-time"):
        raise ValueError(f"{iid}: the threads binding's blocks is {blocks!r}, not recorded-length or recorded-time")
    at_time = blocks == "recorded-time"
    holding = _holding(entry, "job", None if asset_name else pool, iid)
    asset = next(x for x in holding if x["name"] == asset_name) if asset_name else \
        holding[min(int(sampling.uniform(timeline.seed, iid, "threads", "job", "repeat") * len(holding)), len(holding) - 1)]
    ph = _load(asset["name"])["phases"]["job"]
    th = ph["threads"]
    whole = sum(r[2] for t in th for r in t["runs"])
    kind, value = batch_bound(task["bind"]["total_work"])
    total = None if kind == "whole" else value if kind == "us" else int(round(whole * value))
    keep = _batch_cut(th, total)
    listed = {tuple(k): n for n, k in enumerate(registry()[entry].get("keys") or sorted(tuple(t["key"]) for t in th))}
    unlisted = [tuple(t["key"]) for t in th if tuple(t["key"]) not in listed]
    if unlisted:
        raise ValueError(f"{iid}: thread keys missing from dataset/thread-streams.yaml's {entry} list: {unlisted[:3]}")
    ids = [f"{iid}.t{listed[tuple(t['key'])]:03d}" for t in th]
    # the runs a kept run's WAKE reaches: a hand-off whose sending run the cut leaves out sleeps its block instead
    received = {(rt, rr) for i, (n, _c) in keep.items() for r in th[i]["runs"][:n] for _o, rt, rr in r[4]
                if rt in keep and rr < keep[rt][0]}
    out = []
    for i, t in enumerate(th):
        if i not in keep:
            continue
        kind_, prank, comm, _trank = t["key"]
        me = _Thread(tuple(t["key"]), ids[i], comm, f"{iid}:{kind_}#{prank}")
        n, last_cpu = keep[i]
        for j, r in enumerate(t["runs"][:n]):
            _ready, _t_in, cpu, frm, sends, block = r
            if j == n - 1:
                cpu = last_cpu
            if isinstance(frm, int) and (i, j) in received:   # D29: a hand-off from another thread of the job
                me.program.append({"op": "WAIT", "channel": _channel("event", me.id, ids[frm])})
            elif (j > 0 or block > 0) and at_time:   # D37: the block ends at its recorded time from the job's arrival
                me.program.append({"op": "WAIT_UNTIL", "t": task["arrive"] + max(0, int(_ready))})
            elif j > 0 or block > 0:   # decision 9: a block ended from outside the job, its recorded length — 0
                # where the recorded wake falls before the recorded switch-out, still a block (`sched_waking` can be
                # stamped while the sleeping CPU has yet to record its switch: docs/references.md, linux-perf-sched)
                me.program.append({"op": "SLEEP", "us": max(0, int(block))})
            at = 0
            for off, rt, rr in sorted(sends):
                if rt not in keep or rr >= keep[rt][0]:
                    continue
                off = min(off, cpu)
                me.run(off - at)
                at = max(at, off)
                me.program.append({"op": "WAKE", "target": ids[rt], "channel": _channel("event", ids[rt], ids[i])})
            me.run(cpu - at)
        me.program.append({"op": "EXIT"})
        out.append(me)
    root = ph.get("root")
    head = ids[root] if root is not None and root in keep else out[0].id
    procs = {}
    for p in ph["procs"]:
        procs.setdefault((p["kind"], p["rank"]), p["comm"])
    running = {th_.process for th_ in out}
    processes = [{"id": f"{iid}:{k}#{r}", "name": c} for (k, r), c in sorted(procs.items())
                 if total is None or f"{iid}:{k}#{r}" in running]
    focus = next(th_.process for th_ in out if th_.id == head)
    report = {"entry": entry, "slices": [{"repeat": asset.get("repeat"), "phase": "job", "asset": asset["name"]}],
              "bound": task["bind"]["total_work"], "job_us": whole, "replayed_us": sum(t.demand_us for t in out),
              "deliver": head, "serve": None, "focus_process": focus, "operations": []}
    return sorted(out, key=lambda t: t.id), head, report, processes
