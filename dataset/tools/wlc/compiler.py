"""timeline + archetypes.yaml -> canonical workload (interpretation-contract §2–§7; docs/data-contracts.md §4).

Compile time resolves all randomness; run time resolves all timing that
scheduling can influence. A task compiles by one of four paths, chosen from
its library entry (`_compile_instance`); an entry that matches none of them
is refused:

- The module build (`constructor: module-build`, module-build-orchestrator):
  the measured build's jobs in the order it ran them, each a spawn-table job
  tree after one dispatch run, then the build's serial tail as a batch loop.
- A measured entry (timer components, replayed stimulus, operations or a
  measured per-cycle run): one explicit time-ordered stream of wakes, or of
  TIMER cycles, over the task's lifetime.
- A fork loop (build-orchestrator): one dispatch run and one six-member
  object job per spawn, the spawn table unrolled at compile time.
- A batch loop (`constructor: batch-loop`): runs drawn from the bound
  program's measured runs between drawn blocks until the bound CPU total is
  spent.

An entry that replays its recorded threads compiles to one task per thread (wlc/threads.py). The file's process
table, the `pid` every thread names, the focus and the jobs' labels are made from the processes the tasks list, the
desktop record and the lists (wlc/process_table.py).
"""

import bisect
import collections
import copy
import functools
import gzip
import json
import math
import pathlib

from . import sampling
from . import threads as thread_replay
from . import process_table
from .program import Program
from .units import parse_us

MODES = ("single",)


class _TaskBuild:
    def __init__(self, task_id, name):
        self.id = task_id
        self.name = name
        self.program = []
        self.spawn_table = None
        self.fork_cap = None
        self.depart = None
        self.replay = None   # 13.3: a replayed task's draws, on the thread the focus track names
        self.demand_us = 0  # exact static CPU demand, accumulated in-context
        self.process = None  # 13.3 decision 5: the recorded process a thread task belongs to; then its pid
        self.head = False    # 13.3: the thread task the focus track names (decision 23's process, its delivering thread)


def compile_timeline(timeline, library, mode, rel_path=None, text=False):
    """Returns (canonical_dict, demand_report). `text`: a replayed thread's program stays the text it was written as
    (wlc/program.py), which `canonical_chunks` and the linter read; without it, a list of ops as any other."""
    if mode not in MODES:
        raise ValueError(f"mode must be one of {MODES}")
    builds, wakes, instances, focus_ref, unheaded = [], [], [], {}, {}
    for task in timeline.tasks:
        instance_ids = ([task["id"]] if task["count"] == 1 else
                        [f"{task['id']}.{n}" for n in range(1, task["count"] + 1)])
        for iid in instance_ids:
            own, inst = _compile_instance(timeline, library, task, iid, mode, wakes)
            builds.extend(own)
            if inst is not None:   # 13.3 D9, D41: a replayed entry's processes, the focus on the one input reaches
                instances.append((task, iid, inst["processes"]))
                if inst["focus_process"] is not None:
                    focus_ref.setdefault(task["id"], inst["focus_process"])
                if not any(b.head for b in own):   # no thread of it runs in its draws: its record under its id
                    unheaded[iid] = inst["report"]
            else:
                instances.append((task, iid, []))
                for b in own:
                    b.process = iid
            focus_ref.setdefault(task["id"], iid)
    processes, pids, starts, ground_truth, windows = process_table.build(timeline, instances)
    woken = {}
    for t, target, _channel in wakes:
        woken[target] = min(t, woken.get(target, t))
    for b in builds:
        b.process = pids[b.process]
        # a thread of a process that starts after its task's arrival — an operation's process — arrives with its
        # process; no wake reaches it before
        if starts[b.process] > b.arrive:
            if woken.get(b.id, starts[b.process]) < starts[b.process]:
                raise ValueError(f"{b.id}: woken before its process {b.process} starts")
            b.arrive = starts[b.process]
    holder = []
    for w in timeline.focus:
        task = w["task"]
        if w.get("window_of") is not None:   # the window a job was started in: a process, or an application's own
            window = windows.get(w["window_of"])
            if isinstance(window, int):
                holder.append(window)
                continue
            library_of = next((e["library"] for e in process_table.load_lists().values()
                               if e["kind"] == "applications" and window in e["library"]), ())
            task = next((t["id"] for t in timeline.tasks if t["archetype"] in library_of), None)
        if task not in focus_ref:
            raise ValueError(f"the focus names {w!r}, which compiles to no task and no process")
        holder.append(pids[focus_ref[task]])

    if not text:
        for b in builds:
            if isinstance(b.program, Program):
                b.program = b.program.ops()
            b.spawn_table = copy.deepcopy(b.spawn_table)   # the caller's own, not the kept job's
    events = [_arrive_event(b) for b in builds]
    events += [{"t": t, "op": "wake", "target": target, "channel": channel}
               for (t, target, channel) in wakes]
    events.sort(key=lambda e: (e["t"], e["op"],
                               e.get("id", e.get("target", ""))))

    rel = rel_path or timeline.path.name
    duration = timeline.duration_us
    canonical = {
        "meta": {
            "id": timeline.id,
            "derived_from": f"{rel}@{timeline.blob_hex}",
            "sampled": {"seed": timeline.seed,
                        "archetypes": f"archetypes.yaml@{library.blob_hex}"},
            "duration_us": duration,
        },
        "ground_truth": ground_truth,
        "focus": [{"t_start": w["from"], "t_end": w["to"], "pid": pid} for w, pid in zip(timeline.focus, holder)],
        "processes": processes,
        "events": events,
    }
    per_task = {b.id: b.demand_us for b in builds}
    report = {
        "duration_us": duration,
        "demand_us": sum(per_task.values()),
        "utilization": sum(per_task.values()) / duration,
        "per_task": per_task,
        "operations": {b.id: b.operations for b in builds if getattr(b, "operations", None)},
        "demand_class": timeline.demand_class,
    }
    replay = {**{b.id: b.replay for b in builds if b.replay}, **unheaded}
    if replay:   # 13.3: each replayed task's draws
        report["replay"] = replay
    return canonical, report


def _join_parts(timeline, task, build):
    """One start's two parts (14.9 spec, decision 3): the second begins when the first's work is done, and the first's
    process, which started it, ends once it has ended. The second's task arrives no later than the first can be done and
    waits for it; each is woken by the other on an `event:` channel of its own."""
    second = next((t for t in timeline.tasks if t.get("after") == task["id"]), None)
    first = task.get("after")
    if first is None and second is None:
        return
    if build.program[-1] != {"op": "EXIT"}:
        raise ValueError(f"{build.id}: a part of one start is one finite task compiled from its tables")
    if second is not None:
        if second["arrive"] > task["arrive"] + build.demand_us:
            raise ValueError(f"{second['id']}: arrives after {task['id']} can have ended")
        build.program[-1:] = [{"op": "WAKE", "target": second["id"], "channel": f"event:{second['id']}@{task['id']}"},
                              {"op": "WAIT", "channel": f"event:{task['id']}@{second['id']}"}, {"op": "EXIT"}]
    if first is not None:
        build.program.insert(0, {"op": "WAIT", "channel": f"event:{task['id']}@{first}"})
        build.program[-1:] = [{"op": "WAKE", "target": first, "channel": f"event:{first}@{task['id']}"}, {"op": "EXIT"}]


def canonical_chunks(canonical):
    """The byte form the manifest hashes and the invariants diff, in pieces: one event at a time, a program written as
    text spliced in where it stands."""
    dump = functools.partial(json.dumps, sort_keys=True, separators=(",", ":"))
    for n, key in enumerate(sorted(canonical)):
        yield ("," if n else "{").encode() + dump(key).encode() + b":"
        if key != "events":
            yield dump(canonical[key]).encode()
            continue
        yield b"["
        for i, event in enumerate(canonical["events"]):
            if i:
                yield b","
            program = event.get("program")
            if not isinstance(program, Program):
                yield dump(event).encode()
                continue
            head, tail = dump({**event, "program": 0}).split('"program":0', 1)
            yield (head + '"program":').encode()
            yield from program.parts()
            yield tail.encode()
        yield b"]"
    yield b"}\n"


def canonical_bytes(canonical):
    return b"".join(canonical_chunks(canonical))


def _arrive_event(build):
    event = {"t": build.arrive, "op": "arrive", "id": build.id, "name": build.name,
             "process": build.process, "program": build.program}
    if build.depart is not None:
        event["depart"] = build.depart
    if build.spawn_table is not None:
        event["spawn_table"] = build.spawn_table
        event["fork_cap"] = build.fork_cap
    return event


# ---- per-instance synthesis -------------------------------------------------

def _compile_instance(timeline, library, task, iid, mode, wakes):
    entry = library.entry(task["archetype"])
    constructor = entry["pattern"].get("constructor")
    params = entry.get("params") or {}
    if replay_spec(library, task) is not None:   # 13.3: a replayed entry is its recorded threads, one task each
        return _thread_tasks(timeline, task, iid, entry, params, wakes)
    # a finite job compiled from its tables is the same program wherever its file starts it
    finite = task["depart"] is None
    key = (timeline.seed, iid, json.dumps([task["archetype"], task["bind"], task["name"], task.get("process_names"), task.get("after")]),
           next((t["id"] for t in timeline.tasks if t.get("after") == task["id"]), None), id(library))
    if finite and key in _FINITE:
        _FINITE.move_to_end(key)
        build = copy.copy(_FINITE[key])
        build.arrive = task["arrive"]
        return [build], None
    build = _TaskBuild(iid, task["name"])
    build.arrive = task["arrive"]
    build.depart = task["depart"]
    seed = timeline.seed
    program = entry["pattern"]["program"]

    if constructor == "module-build":
        _module_build_unroll(build, library, task, iid, seed, params, entry)
    elif library.is_measured(task["archetype"]):
        _measured_unroll(build, timeline, task, iid, params, wakes)
    elif _is_fork_loop(program):
        _orchestrator_unroll(build, library, task, iid, seed, params, program)
    elif constructor == "batch-loop":
        _batch_loop(build, params, task, seed, iid)
    else:
        raise ValueError(f"{iid}: archetype {task['archetype']!r} matches no compile path — it is not the module-build "
                         "constructor, not a measured entry, not a fork loop and not a batch loop")
    shown = task.get("process_names") or {}
    for child in build.spawn_table or ():   # 13.3 D43: a spawned member shows the name the task's map gives it
        child["name"] = shown.get(child["name"], child["name"])
    if finite:
        _join_parts(timeline, task, build)
        build.program = Program.of(build.program)
        _FINITE[key] = copy.copy(build)
        while len(_FINITE) > 4:
            _FINITE.popitem(last=False)
    return [build], None


_FINITE = collections.OrderedDict()   # the last finite jobs compiled


def spawned_names(library, task):
    """The names a task's spawn table carries (13.3 D43): a fork loop's object-job roles, a module build's job trees'
    members by its `names` map, `cc1` the bound child's name in both; none for any other task."""
    entry = library.entry(task["archetype"])
    pattern = entry["pattern"]
    if pattern.get("constructor") == "module-build":
        child = library.entry(entry["spawns"])
        names = dict(child["pattern"].get("names") or {})
        names["cc1"] = task["bind"].get("child_name", names.get("cc1", "cc1"))
        return {names.get(mid, mid) for tree in child["pattern"]["trees"].values() for mid, _p, _k in _tree_nodes(tree)}
    if pattern.get("constructor") is None and not library.is_measured(task["archetype"]) and \
            _is_fork_loop(pattern.get("program") or []):
        return {role for role, _ in OBJECT_JOB if role != "cc1"} | {task["bind"].get("child_name", "cc1")}
    return set()


def named_processes(processes, focus, task):
    """D25, 13.3 D43: where the timeline names a task otherwise than its record (9.20 decision 8, the familiarity
    tiers), the process the focus names shows the task's name, and so does every other process bearing that process's
    recorded name — one real name, one shown name within a file (9.20 decisions 5–7); the task's `process_names`
    gives its other recorded names theirs."""
    recorded = next((p["name"] for p in processes if p["id"] == focus), None)
    shown = dict(task.get("process_names") or {})
    if recorded is not None:
        shown[recorded] = task["name"]
    return [{**p, "name": shown.get(p["name"], p["name"])} for p in processes]


def replay_spec(library, task):
    """13.3: (params, batch) where the task compiles to its recorded threads — `batch` for a replayed batch job
    (D29–D31) — None where it compiles otherwise. D29: `cpu-batch` replays its `kdenlive_render` binding alone, its
    `python3` binding stays on tables."""
    entry = library.entry(task["archetype"])
    pattern = entry.get("pattern") or {}
    params = entry.get("params") or {}
    replayed = params.get("threads")
    if not replayed or \
            replayed.get("program") not in (None, (task.get("bind") or {}).get("program")):
        return None
    return params, pattern.get("constructor") == "batch-loop"


def _thread_tasks(timeline, task, iid, entry, params, wakes):
    """13.3 decisions 4–10: one task per recorded thread, replaying its stream (wlc/threads.py); a batch job one
    drawn repeat of its recorded job (D29–D31, D33). Returns (builds, the instance's processes, focus process, report
    and class): a placement none of whose threads runs in its draws is no task, its processes still listed (D41)."""
    if (entry.get("pattern") or {}).get("constructor") == "batch-loop":
        threads, head, report, processes = thread_replay.unroll_batch(timeline, task, iid, params, wakes)
    else:
        threads, head, report, processes = thread_replay.unroll(timeline, task, iid, params, wakes)
    # a process shown under another name than its record's (D25, D43: `named_processes`) takes it as an exec under
    # that name sets it, with each of its threads recorded under the process's own comm; the threads the program
    # names itself keep theirs
    named = named_processes(processes, report["focus_process"], task)
    rename = {p["id"]: (p["name"], q["name"]) for p, q in zip(processes, named) if p["name"] != q["name"]}
    processes = named
    builds = []
    for th in threads:
        old, new = rename.get(th.process, (None, None))
        b = _TaskBuild(th.id, new if th.name == old else th.name)
        b.arrive, b.depart = task["arrive"], task["depart"]
        b.program, b.demand_us, b.process = th.program, th.demand_us, th.process
        b.head = th.id == head
        if b.head:
            b.replay = report
            b.operations = report["operations"]   # D15: each operation's window, as the compile report states one
        builds.append(b)
    return builds, {"processes": processes, "focus_process": report["focus_process"], "report": report}


def _is_fork_loop(program):
    return any("FORK" in step
               for step in _flatten(program))


def _flatten(program):
    for step in program:
        (op, operand), = step.items()
        if op == "loop":
            yield from _flatten(operand)
        else:
            yield step


def _draw(params, name, seed, iid, k):
    param = params[name]
    index = 0 if param.get("sampling") == "per-task" else k
    return sampling.sample(param, seed, iid, name, index)


# ---- measured archetypes (9.5 fold-in: D9, D13, D16, D17, D18) ----------------
#
# One task, one explicit time-ordered event stream over its lifetime:
#   - timer components (`components`): each comm's wakes are sampled from its
#     measured gap quantiles over the whole lifetime, each wake's RUN from its
#     run quantiles; cadence archetypes (`focus_components`) swap to the
#     driven-phase components inside input windows (the timeline's `input`
#     track, the keystroke windows; 9.17 renamed it from `focus`); every
#     component starts as a stream already running — at arrival, and at each
#     input window's or operation's start (9.5 D77);
#   - replayed stimulus (`stimulus`): inside each input window a contiguous
#     slice of the named stream (dataset/stimulus/<stream>.jsonl) of the
#     window's length, at an offset drawn from the seed — for a window that is
#     a slice of a stream window (`slice_of`, 9.18), the offset drawn for that
#     window plus the slice's lead inside it; each input is an
#     exogenous wake on the task's input channel with a RUN from `input_run`.
# Timer wakes compile to WAIT steps on the task's timer channel, each woken by a
# `wake` event at its sampled absolute time, with no deadline (9.5 D74); input
# wakes to WAIT steps on the input channel plus `wake` events, as before.
# A periodic archetype (`period`, `cycle_run`: the playback and call entries,
# 9.5 D75) compiles to one TIMER step per medium cycle over the lifetime, each
# followed by its cycle's run — TIMER carries a period with a deadline only.

_STREAMS = {}


def _load_stream(name, kinds=None):
    """The stream's event times, or only those of the named kinds — the events the measurement replayed (9.5 D28,
    D65: `office-writer` and `web-browser` were measured with the keys alone)."""
    key = (name, tuple(kinds) if kinds else None)
    if key not in _STREAMS:
        path = pathlib.Path(__file__).resolve().parents[2] / "stimulus" / f"{name}.jsonl"
        events = [json.loads(line) for line in path.read_text().splitlines() if line.strip()]
        _STREAMS[key] = [e["t_us"] for e in events if not kinds or e.get("kind") in kinds]
    return _STREAMS[key]


def _heavy_events(heavy, seed, iid, t0, t1):
    """9.5 D64's heavy events, each at its carried rate at no fixed time: intervals drawn exponential (the
    measurement saw at most one per session, so no interval was measured and none is carried), each run from the
    event's measured run table."""
    events = []
    for index, ev in enumerate(heavy or []):
        rate = ev["rate_per_s"]
        if not rate:
            continue
        t, k = t0, 0
        while True:
            u = sampling.uniform(seed, iid, "heavy", index, k, "gap")
            t += max(1, round(-math.log(u) / rate * 1e6))
            if t >= t1:
                break
            events.append((t, sampling.sample(ev["run"], seed, iid, "heavy", index, k, "run"), "timer"))
            k += 1
    return events


KIND_ORDER = {"timer": 0, "event": 1, "input": 2}   # a same-instant tie: timer wakes first, keystrokes last


def _component_events(components, seed, iid, t0, t1, tag):
    """9.5 D77: each component over [t0, t1) — a task's lifetime, a focus window, an operation — is a stream already
    running at t0: its first wake falls one forward-recurrence gap after t0, then gap after gap from its table."""
    events = []
    for index, comp in enumerate(components):
        key = (tag, index, comp["comm"])
        t, k = t0 + sampling.sample_first_gap(comp["gap"], seed, iid, *key), 0
        while t < t1:
            run = sampling.sample(comp["run"], seed, iid, *key, k, "run")
            events.append((t, run, comp.get("channel", "timer")))   # timer wakes by origin, decision 4
            k += 1
            t += sampling.sample(comp["gap"], seed, iid, *key, k, "gap")
    return events


def _periodic_unroll(build, seed, iid, params, t0, t1, launch=None):
    """9.5 D75: one job per medium cycle — TIMER(period) at arrival + k·period over the lifetime (contract §3's absolute
    grid, tick 0 consumed at arrival), each followed by its cycle's run drawn from the measured per-cycle table. A launch
    phase (9.10 D138) is binned onto the grid: a cycle starting inside it runs the replay's CPU in its window."""
    period = sampling.sample(params["period"], seed, iid, "period", 0)
    phase_us, binned = 0, {}
    if launch:
        phase_us = launch[0]
        for t_rel, run, _ in launch[1]:
            if t_rel < phase_us:
                binned[t_rel // period] = binned.get(t_rel // period, 0) + run
    t, k = t0, 0
    while t < t1:
        build.program.append({"op": "TIMER", "period_us": period})
        if t - t0 < phase_us:
            run = binned.get(k, 0)
        else:
            run = sampling.sample(params["cycle_run"], seed, iid, "cycle", k, allow_zero=True)
        if run:
            build.program.append({"op": "RUN", "us": run})
            build.demand_us += run
        t += period
        k += 1
    # 9.23 N1: the next tick, at or past the depart, so the task waits on its next frame when the user closes it
    build.program.append({"op": "TIMER", "period_us": period})


def _measured_unroll(build, timeline, task, iid, params, wakes):
    seed = timeline.seed
    channel = f"input:{iid}"
    timer_channel = f"timer:{iid}"
    event_channel = f"event:{iid}"   # timer wakes by origin (2026-10-31), decision 4: the queued non-keystroke wakes
    t0 = task["arrive"]
    t1 = task["depart"] or timeline.duration_us
    launch = _launch_stream(task, iid, seed, params)
    if "cycle_run" in params:
        _periodic_unroll(build, seed, iid, params, t0, t1, launch)
        return
    t_steady = t0 + launch[0] if launch else t0   # D136: the steady stream begins at the launch phase's end
    windows = [w for w in timeline.input if w["task"] == task["id"]]
    # operations (spec decisions 8–9): a window from the authored start for a duration drawn from the measured
    # table; inside it the operation's components replace whatever is active and no input wake is emitted, and the
    # window's start takes one run of the operation's largest-run table (timer wakes by origin, decision 17)
    op_windows = []
    for j, op in enumerate(o for o in timeline.operations if o["task"] == task["id"]):
        spec = params["operations"][op["name"]]
        dur = sampling.sample(spec["duration"], seed, iid, "operation", j)
        op_windows.append({"from": op["at"], "to": min(op["at"] + dur, t1), "name": op["name"], "spec": spec})
    build.operations = [{"name": w["name"], "at_us": w["from"], "duration_us": w["to"] - w["from"]} for w in op_windows]

    def in_operation(t):
        return any(w["from"] <= t < w["to"] for w in op_windows)
    events = []
    focus_components = params.get("focus_components")
    # the launch phase's replay (9.10 D136): each observed wake a wake at its time from the arrival, on its own
    # channel (timer wakes by origin, decision 6); an operation's window replaces it as it replaces the components
    # (D137)
    if launch:
        for t_rel, run, kind in launch[1]:
            t = t0 + t_rel
            if t_rel >= launch[0] or t >= t1:
                break
            if not in_operation(t):
                events.append((t, run, kind))
    # timer components over the lifetime past any launch phase; cadence archetypes swap inside input windows
    for ev in _component_events(params.get("components") or [], seed, iid, t_steady, t1, "idle"):
        if focus_components and any(w["from"] <= ev[0] < w["to"] for w in windows):
            continue
        if in_operation(ev[0]):
            continue
        events.append(ev)
    events.extend(ev for ev in _heavy_events(params.get("heavy_events"), seed, iid, t_steady, t1)
                  if not in_operation(ev[0]))
    if focus_components:
        for j, w in enumerate(windows):
            events.extend(ev for ev in _component_events(focus_components, seed, iid, w["from"], w["to"], ("focus", j))
                          if not in_operation(ev[0]))
    for j, w in enumerate(op_windows):
        events.append((w["from"], sampling.sample(w["spec"]["largest_run"], seed, iid, "operation", j, "largest_run"),
                       w["spec"]["largest_run_channel"]))
        events.extend(_component_events(w["spec"]["components"], seed, iid, w["from"], w["to"], ("operation", j)))
    # replayed stimulus inside input windows
    stimulus = params.get("stimulus")
    if stimulus:
        stream = _load_stream(stimulus["stream"], stimulus.get("kinds"))
        span = stream[-1] if stream else 0
        k = 0
        for j, w in enumerate(windows):
            length = w["to"] - w["from"]
            # 9.18 spec, decision 1: a window that is a slice of a stream window takes that window's draw — its
            # length and its index — and the slice's lead inside it, so a derived file's keystrokes are its base's
            outer = w.get("slice_of") or {"from": w["from"], "to": w["to"], "index": j}
            offset = round(sampling.uniform(seed, iid, "stimulus", outer["index"])
                           * max(0, span - (outer["to"] - outer["from"]))) + (w["from"] - outer["from"])
            lo = bisect.bisect_left(stream, offset)
            for t_rel in stream[lo:]:
                if t_rel >= offset + length:
                    break
                t = w["from"] + (t_rel - offset)
                if in_operation(t):
                    continue
                run = sampling.sample(params["input_run"], seed, iid, "input", k, allow_zero=True)
                events.append((t, run, "input"))
                k += 1
    events.sort(key=lambda e: (e[0], KIND_ORDER[e[2]]))
    wake_channel = channel
    for t, run, kind in events:
        # D74: a timer wake carries no deadline; an event wake is queued as a keystroke is (decision 4)
        wake_channel = {"timer": timer_channel, "event": event_channel, "input": channel}[kind]
        wakes.append((t, iid, wake_channel))
        build.program.append({"op": "WAIT", "channel": wake_channel})
        if run:   # a zero input_run is measured, not missing: the input woke the task and cost no CPU (D48)
            build.program.append({"op": "RUN", "us": run})
            build.demand_us += run
    # alive but silent, or past its last wake (9.23 N1): it waits again, on its last wake's channel, until the user
    # closes it
    build.program.append({"op": "WAIT", "channel": wake_channel})


# ---- launch phases (9.10 D21, D133, D136–D138) -------------------------------
#
# An entry with a `launch` param carries its observed launch phase (dataset/launch/<stream>.json.gz): per pooled
# repeat, the phase's length and one or more streams of wakes, each [t_us from the phase's start, run_us, thread,
# channel], the channel 0 for a timer-caused wake and 1 for any other (timer wakes by origin, decision 6).
# A task the file starts mid-file — arriving after 0 s; one at 0 s is already steady (D21) — draws one repeat by the
# file's seed; a task group (`count`) draws one repeat and distinct streams of it, the four hidden tabs' renderers of
# one launch (D133).

_LAUNCH = {}


def _load_launch(name):
    if name not in _LAUNCH:
        path = pathlib.Path(__file__).resolve().parents[2] / "launch" / f"{name}.json.gz"
        with gzip.open(path, "rt") as handle:
            _LAUNCH[name] = json.load(handle)
    return _LAUNCH[name]


def _launch_stream(task, iid, seed, params):
    """(phase length µs, [(t_rel_us, run_us, kind), …] sorted) for this instance, kind `timer` or `event`; None without
    a launch phase."""
    spec = params.get("launch")
    if not spec or task["arrive"] <= 0:
        return None
    reps = _load_launch(spec["stream"])["repeats"]
    rep = reps[min(int(sampling.uniform(seed, task["id"], "launch", "repeat") * len(reps)), len(reps) - 1)]
    streams = rep["streams"]
    order = sorted(range(len(streams)), key=lambda i: sampling.uniform(seed, task["id"], "launch", "stream", i))
    n = int(iid.rsplit(".", 1)[1]) - 1 if task["count"] > 1 else 0
    if n >= len(order):
        raise ValueError(f"{iid}: {task['count']} tasks draw from a launch repeat of {len(order)} streams")
    return rep["phase_us"], [(w[0], w[1], "event" if w[3] else "timer") for w in streams[order[n]]]


# ---- finite jobs (cpu-batch and the one-table-set batch loops: file-archiver, game-download, incremental-backup, …) ----

def _batch_loop(build, params, task, seed, iid):
    """cpu-batch (D21, D22, D25): a RUN drawn from the bound program's measured runs between voluntary blocks,
    then the program's off-CPU time that followed such a run — the block table is zero-inclusive, a zero meaning
    another thread of the program ran on — until `total_work` of CPU is spent. The table set is chosen by the
    `program` binding, never by the task's display name. An archetype with one table set (9.7 D29: `file-archiver`,
    `game-download`; 9.10's measured jobs, `incremental-backup` among them) needs no `program` binding: its one set is
    taken."""
    program = task["bind"].get("program")
    if program is None:
        sets = sorted(name[:-len("_run")] for name in params if name.endswith("_run"))
        if len(sets) != 1:
            raise ValueError(f"{iid}: a batch loop with {len(sets)} table sets needs a `program` binding")
        program = sets[0]
    total = parse_us(task["bind"]["total_work"])
    ops = _batch_ops(params[f"{program}_run"], params[f"{program}_block"], total, seed, iid, "batch")
    ops.append({"op": "EXIT"})
    build.program, build.demand_us = ops, total


def _batch_ops(runs, blocks, total, seed, iid, tag):
    """The batch loop's ops (D21, D22, D25): runs drawn from `runs` and, after each, a block drawn from `blocks`,
    until `total` µs of CPU are spent; a zero block joins the runs on either side into one RUN."""
    spent, k, ops, pending = 0, 0, [], 0
    while spent < total:
        us = min(max(1, int(sampling.sample(runs, seed, iid, f"{tag}_run", str(k)))), total - spent)
        pending += us
        spent += us
        block = int(sampling.sample(blocks, seed, iid, f"{tag}_block", str(k), allow_zero=True))
        if block >= 1 and spent < total:
            ops.append({"op": "RUN", "us": pending})   # a zero block means the program ran on (D25): the runs it
            ops.append({"op": "SLEEP", "us": block})   # separates join one RUN, the same CPU between two blocks
            pending = 0
        k += 1
    if pending:
        ops.append({"op": "RUN", "us": pending})
    return ops


# ---- orchestrators (build-orchestrator) -------------------------------------

# D19, D20: one make job as six member processes — the roles in fork order, each with its structural step count
OBJECT_JOB = (("sh", 4), ("gcc", 3), ("cc1", 1), ("as", 1), ("fixdep", 1), ("rm", 1))


def _object_job(parent_iid, job_index, child_entry, seed, child_name):
    """One object job as six spawn-table entries (D19): `sh` runs first, every other member waits on its own
    channel and is woken in the job's parent-child order (D2) — sh, gcc, cc1, gcc, as, gcc, sh, fixdep, sh, rm, sh
    — each member's step CPU drawn from its own (role, step) table (D20). A member that has finished waits,
    without CPU, until `sh` ends the job, so `fork_cap` bounds the jobs in flight, as make's jobserver counts them.
    Returns (spawn-table entries in fork order, their CPU)."""
    params = child_entry["params"]
    ids = {role: f"{parent_iid}.j{job_index + 1}.{role}" for role, _ in OBJECT_JOB}
    names = {role: role for role, _ in OBJECT_JOB} | {"cc1": child_name}
    demand = 0

    def run(role, step):
        nonlocal demand
        us = int(sampling.sample(params[f"{role}_step_{step}"], seed, parent_iid,
                                 "job", str(job_index), role, str(step)))
        demand += us
        return {"op": "RUN", "us": us}

    def wait(role):
        return {"op": "WAIT", "channel": f"job:{ids[role]}"}

    def wake(role):
        return {"op": "WAKE", "target": ids[role]}

    bodies = {
        "sh": [run("sh", 1), wake("gcc"), wait("sh"), run("sh", 2), wake("fixdep"), wait("sh"),
               run("sh", 3), wake("rm"), wait("sh"), run("sh", 4)]
              + [wake(r) for r, _ in OBJECT_JOB if r != "sh"] + [{"op": "EXIT"}],
        "gcc": [wait("gcc"), run("gcc", 1), wake("cc1"), wait("gcc"), run("gcc", 2), wake("as"),
                wait("gcc"), run("gcc", 3), wake("sh"), wait("gcc"), {"op": "EXIT"}],
        "cc1": [wait("cc1"), run("cc1", 1), wake("gcc"), wait("cc1"), {"op": "EXIT"}],
        "as": [wait("as"), run("as", 1), wake("gcc"), wait("as"), {"op": "EXIT"}],
        "fixdep": [wait("fixdep"), run("fixdep", 1), wake("sh"), wait("fixdep"), {"op": "EXIT"}],
        "rm": [wait("rm"), run("rm", 1), wake("sh"), wait("rm"), {"op": "EXIT"}],
    }
    return [{"id": ids[role], "name": names[role], "program": bodies[role]}
            for role, _ in OBJECT_JOB], demand


def _orchestrator_unroll(build, library, task, iid, seed, params, program):
    spawn_count = int(task["bind"]["spawn_count"])
    build.fork_cap = int(task["bind"]["parallelism_cap"]) * len(OBJECT_JOB)   # D19: jobs in flight, six members each
    child_entry = library.entry(library.entry(task["archetype"])["spawns"])
    child_name = task["bind"].get("child_name", "cc1")

    build.spawn_table = []
    for i in range(spawn_count):
        entries, demand = _object_job(iid, i, child_entry, seed, child_name)
        build.spawn_table.extend(entries)
        build.demand_us += demand

    for i in range(spawn_count):   # one dispatch run per job, then its six members are forked together (D19)
        us = _draw(params, "dispatch_overhead", seed, iid, i)
        build.program.append({"op": "RUN", "us": us})
        build.program.extend({"op": "FORK"} for _ in OBJECT_JOB)
        build.demand_us += us
    build.program.append({"op": "WAIT", "channel": f"children:{iid}"})
    build.program.append({"op": "EXIT"})


# ---- the DKMS module build (module-build-orchestrator, 9.10 D52–D57) ---------------------------

def _tree_nodes(tree, parent=None):
    """A job tree from the child entry's pattern — a node is a member id, or {member id: [child nodes]} — as
    [(member id, parent id, [child ids])] depth-first, children in fork order."""
    out = []
    for node in tree if isinstance(tree, list) else [tree]:
        if isinstance(node, dict):
            (mid, kids), = node.items()
        else:
            mid, kids = node, []
        names = [next(iter(k)) if isinstance(k, dict) else k for k in kids]
        out.append((mid, parent, names))
        out.extend(_tree_nodes(kids, mid))
    return out


def _tree_job(parent_iid, job_index, kind, tree, params, seed, names):
    """One make job of `kind` as spawn-table entries, one per member of its tree (D53), in the object job's form
    (9.6 D19, D20; _object_job): the root runs first; every other member waits on its own channel until its parent
    wakes it; a member with children runs a step, wakes its next child and waits for it, runs its next step, and so
    on; a member wakes its parent when its last step is done and waits, without CPU, until the root ends the job.
    Each step's CPU is drawn from the kind's (member, step) table. Returns (entries in fork order, their CPU)."""
    nodes = _tree_nodes(tree)
    ids = {mid: f"{parent_iid}.j{job_index + 1}.{mid}" for mid, _p, _k in nodes}
    demand = 0

    def run(mid, step):
        nonlocal demand
        us = int(sampling.sample(params[f"{kind}_{mid}_step_{step}"], seed, parent_iid,
                                 "job", str(job_index), kind, mid, str(step)))
        demand += us
        return {"op": "RUN", "us": us}

    entries = []
    for mid, parent, kids in nodes:
        own = {"op": "WAIT", "channel": f"job:{ids[mid]}"}
        body = [] if parent is None else [own]
        body.append(run(mid, 1))
        for i, c in enumerate(kids):
            body += [{"op": "WAKE", "target": ids[c]}, own, run(mid, i + 2)]
        if parent is None:
            body += [{"op": "WAKE", "target": ids[m]} for m, _p, _k in nodes if m != mid]
        else:
            body += [{"op": "WAKE", "target": ids[parent]}, own]
        body.append({"op": "EXIT"})
        entries.append({"id": ids[mid], "name": names.get(mid, mid), "program": body})
    return entries, demand


def _job_order(rle):
    """The pattern's `job_order`, run-length coded ("p21 C2 c1 …"), as one kind letter per job."""
    out = []
    for tok in rle.split():
        out.extend(tok[0] * int(tok[1:] or 1))
    return out


def _module_build_unroll(build, library, task, iid, seed, params, entry):
    """module-build-orchestrator (9.10 D52–D57): the jobs of the measured build in the order it ran them (D53), each
    after one dispatch run (9.6 D19), at most `parallelism_cap` × 6 tasks in flight (D57); then, its children done,
    the build's serial tail as its own batch loop until the tail's CPU is spent (D54)."""
    pat = entry["pattern"]
    child = library.entry(entry["spawns"])
    trees, letters = child["pattern"]["trees"], child["pattern"]["letters"]
    names = dict(child["pattern"].get("names") or {})
    names["cc1"] = task["bind"].get("child_name", names.get("cc1", "cc1"))
    build.fork_cap = int(task["bind"]["parallelism_cap"]) * 6   # D57: 9.6 D19's rule, six members a job
    build.spawn_table = []
    for i, letter in enumerate(_job_order(pat["job_order"])):
        kind = letters[letter]
        entries, demand = _tree_job(iid, i, kind, trees[kind], child["params"], seed, names)
        build.spawn_table.extend(entries)
        build.demand_us += demand
        us = _draw(params, "dispatch_overhead", seed, iid, i)
        build.program.append({"op": "RUN", "us": us})
        build.program.extend({"op": "FORK"} for _ in entries)
        build.demand_us += us
    build.program.append({"op": "WAIT", "channel": f"children:{iid}"})
    tail = int(sampling.sample(params["tail_work"], seed, iid, "tail_work", 0))
    build.program += _batch_ops(params["tail_run"], params["tail_block"], tail, seed, iid, "tail")
    build.program.append({"op": "EXIT"})
    build.demand_us += tail
