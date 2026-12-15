"""Readers for the harness's two inputs.

`read_trace` streams a simulator trace (data-contracts §9): a `meta` header
line, then the seven runtime event types, `x_`-prefixed lines skipped. It
validates the closed event set, each type's required fields and enums, and
time order, refusing the file with a line number on the first violation.

`read_run_file` reads the run-file view of a workload (data-contracts §4) for
the facts a trace does not carry (metrics doc §3): `T_end`, chain topology,
per-task demand, the channel of each task's WAITs in program order and its
program's first instruction, and the times of each task's input wake events.

`read_config_schedule` reads the daemon's config schedule (data-contracts §7)
for the one fact neither of the other two carries: the params of each applied
entry, looked up by `index` — what the `switch_window` primitive needs for a
switch into MLFQ.

`read_recognition_log` reads the daemon's recognition log (data-contracts §8)
for the query sequence: each query's `t_set_change`, `validation`, and
`latency_us` — what the guards (8.3) and the grader (8.4) read. Nothing here
computes a metric.
"""

import gzip
import hashlib
import itertools
import json
from dataclasses import dataclass, field
from typing import Dict, Iterator, List, Optional

RESERVED_ENTITIES = ("lane", "schedule", "recognizer")

# data-contracts §9 — required fields per event type, and the closed enums.
_EVENT_FIELDS = {
    "task_arrive": ("t", "task", "source"),
    "task_end": ("t", "task", "reason"),
    "ready": ("t", "task", "cause"),
    "run_start": ("t", "task"),
    "run_end": ("t", "task", "reason"),
    "deadline": ("t", "task", "due", "met", "slack_us"),
    "config_applied": ("t", "index", "algorithm", "provenance"),
    "wake_drop": ("t", "task", "channel"),   # a timer-channel wake arriving while one is held (2026-10-31, decision 5)
}
_ENUMS = {
    ("task_arrive", "source"): {"file", "spawn"},
    ("task_end", "reason"): {"exit", "depart"},
    ("ready", "cause"): {"arrive", "wake", "sleep_end", "timer_tick", "fork_slot"},
    ("run_end", "reason"): {"block", "preempt", "exit", "depart"},
    ("run_end", "blocked_on"): {"wait", "sleep", "timer", "fork_slot"},
    ("config_applied", "provenance"): {"unmodified", "clamped", "held", "fallback"},
    ("config_applied", "algorithm"): {"MLFQ", "EDF", "CFS", "FIFO"},   # exp/cfs-weights: CFS for LOTTERY
}
_HEADER_FIELDS = ("workload_id", "condition", "sim", "schedule_entries")


class TraceError(ValueError):
    """The trace violates the frozen format. The message names the line."""


class RunFileError(ValueError):
    """The run file cannot be used as the reader's second input."""


class ScheduleError(ValueError):
    """The config schedule cannot be used as the reader's third input."""


class LogError(ValueError):
    """The recognition log cannot be used as the guards' or the grader's input."""


@dataclass(frozen=True)
class TraceMeta:
    workload_id: str
    condition: str
    sim: str
    schedule_entries: int


def _open(path):
    path = str(path)
    if path.endswith(".gz"):
        return gzip.open(path, "rt", encoding="utf-8")
    return open(path, "r", encoding="utf-8")


class Trace:
    """A streamed trace. `meta` is read eagerly; iterating yields each
    runtime event as a dict, in file order, validated line by line."""

    def __init__(self, path):
        self.path = path
        self.meta = self._read_header()

    def _read_header(self) -> TraceMeta:
        with _open(self.path) as f:
            line = f.readline()
        if not line.strip():
            raise TraceError("line 1: empty trace, expected a meta header")
        obj = _parse_line(line, 1)
        if obj.get("event") != "meta":
            raise TraceError("line 1: expected the meta header, got "
                             f"{obj.get('event')!r}")
        missing = [k for k in _HEADER_FIELDS if k not in obj]
        if missing:
            raise TraceError(f"line 1: meta header missing {missing}")
        return TraceMeta(obj["workload_id"], obj["condition"], obj["sim"],
                         int(obj["schedule_entries"]))

    def __iter__(self) -> Iterator[dict]:
        last_t = None
        with _open(self.path) as f:
            for lineno, line in enumerate(f, start=1):
                if lineno == 1 or not line.strip():
                    continue
                obj = _parse_line(line, lineno)
                kind = obj.get("event")
                if isinstance(kind, str) and kind.startswith("x_"):
                    continue
                if kind not in _EVENT_FIELDS:
                    raise TraceError(f"line {lineno}: unknown event {kind!r}")
                for key in _EVENT_FIELDS[kind]:
                    if key not in obj:
                        raise TraceError(f"line {lineno}: {kind} missing {key!r}")
                for (k, key), allowed in _ENUMS.items():
                    if k == kind and key in obj and obj[key] not in allowed:
                        raise TraceError(f"line {lineno}: {kind}.{key} = "
                                         f"{obj[key]!r} not in {sorted(allowed)}")
                if "task" in obj and obj["task"] in RESERVED_ENTITIES:
                    raise TraceError(f"line {lineno}: task id {obj['task']!r} "
                                     "is a reserved entity name")
                t = obj["t"]
                if not isinstance(t, int):
                    raise TraceError(f"line {lineno}: t must be an integer µs")
                if last_t is not None and t < last_t:
                    raise TraceError(f"line {lineno}: t={t} precedes t={last_t} "
                                     "(trace lines must be ordered by t)")
                last_t = t
                yield obj

    @property
    def sha256(self) -> str:
        h = hashlib.sha256()
        with open(self.path, "rb") as f:
            for chunk in iter(lambda: f.read(1 << 20), b""):
                h.update(chunk)
        return h.hexdigest()


def _parse_line(line, lineno):
    try:
        obj = json.loads(line)
    except json.JSONDecodeError as exc:
        raise TraceError(f"line {lineno}: not JSON ({exc.msg})") from None
    if not isinstance(obj, dict):
        raise TraceError(f"line {lineno}: expected an object")
    return obj


def read_trace(path) -> Trace:
    return Trace(path)


# ---------------------------------------------------------------- run file

@dataclass
class TaskInfo:
    id: str
    name: str
    arrive: Optional[int]          # pinned arrival; None for a spawn-table child (contract §5: spawned)
    depart: Optional[int]          # pinned depart for segment-bound tasks
    demand: Optional[int]          # total RUN work; None when unbounded
    period_us: Optional[int]       # the TIMER period, when the program has one
    wake_targets: List[str] = field(default_factory=list)
    waits: list = field(default_factory=list, repr=False)   # channel kinds of its WAITs; a LOOP is (count, body)
    first_op: Optional[str] = None  # its program's first instruction, read for a WAIT-first arrival (§11 item 5)

    def wait_channels(self) -> Iterator[str]:
        """The channel kind of each WAIT the task completes, in program order."""
        return _expand(self.waits)


@dataclass
class RunFile:
    workload_id: str
    t_end: int
    tasks: Dict[str, TaskInfo]
    chains: List[List[str]]        # each from a TIMER head to its tail
    input_wakes: Dict[str, List[int]]   # times of the exogenous wake events on an input channel, per target task, ascending
    timer_wakes: Dict[str, List[int]] = field(default_factory=dict)   # the same on a timer channel
    event_wakes: Dict[str, List[int]] = field(default_factory=dict)   # the same on an event channel (decision 4)
    # 13.3 D17: the same on an `app:` channel — a replayed application's outside events other than keystrokes and its
    # input-serving thread's timer wakes, per thread task they wake (`app:<task>` or `app:<task>@in`)
    app_wakes: Dict[str, List[int]] = field(default_factory=dict)
    # 13.3 D22: the same on a `cycle:` channel — a periodic entry's reference thread's cycle starts, at their recorded
    # times, per thread task
    cycle_wakes: Dict[str, List[int]] = field(default_factory=dict)
    # 13.3: each replayed application by its instance id — {"deliver": the thread its keystrokes wake, "serve": the
    # thread whose `serve` lines start their service, "app_serve": the thread whose `app:<own>` lines start its
    # outside events' service (D17), "threads": its thread tasks, "job": every thread task ends in its EXIT, a
    # replayed batch job (D31)} (metrics doc §6.3–§6.6, §6.12, §6.13)
    apps: Dict[str, dict] = field(default_factory=dict)


def channel_kind(channel) -> str:
    """A channel's kind: its name before the colon (`input:editor` → `input`). A replayed thread's channel named for
    its waker (13.3, changelog D3) is a hop of a keystroke's chain (`input:<task>@<waker>` → `hop`), a recorded
    wake between two threads (`event:<task>@<waker>` → `edge`), or a hop or a seed off the input-serving thread of
    an outside event's chain (`app:<task>@<waker>`, `app:<task>@in` → `apphop`, D17): none is a serving channel.
    The game chain's join waits on `event:<task>@<waker>` too, one channel per member of the fan (13.3 spec,
    decision 2): `edge`."""
    kind, _, rest = str(channel).partition(":")
    if "@" in rest:
        return {"input": "hop", "event": "edge", "app": "apphop"}.get(kind, kind)
    return kind


def _replayed_apps(threads, input_wakes, tasks):
    """13.3: the replayed applications of the file, by instance id — a thread task's `process` is
    `<instance>:<role>#<rank>` (docs/data-contracts.md §4). An application's delivering thread is the one its
    keystrokes wake; its input-serving thread waits on its own `input:` channel with no keystroke of its own, and its
    WAITs there are relabelled `serve`."""
    apps: Dict[str, dict] = {}
    for tid, (process, program) in threads.items():
        app = apps.setdefault(process.split(":", 1)[0], {"deliver": None, "serve": None, "app_serve": None,
                                                         "threads": [], "job": True})
        app["threads"].append(tid)
        # D31: a replayed batch job — every thread task ends in its EXIT — has its lifetime rows under its instance
        app["job"] = app["job"] and bool(program) and program[-1].get("op") == "EXIT"
        if any(op.get("op") == "WAIT" and op.get("channel") == f"app:{tid}" for op in _walk(program)):
            if app["app_serve"] is not None:
                raise RunFileError(f"replayed application has two app-serving threads: {app['app_serve']}, {tid}")
            app["app_serve"] = tid
        if tid in input_wakes:
            app["deliver"] = tid
        elif any(op.get("op") == "WAIT" and op.get("channel") == f"input:{tid}" for op in _walk(program)):
            if app["serve"] is not None:
                raise RunFileError(f"replayed application has two input-serving threads: {app['serve']}, {tid}")
            app["serve"] = tid
            tasks[tid].waits = ["serve" if w == "input" else w for w in tasks[tid].waits]
    return apps


def _walk(program):
    """Yield every op in a program, descending into LOOP bodies."""
    for op in program:
        yield op
        if op.get("op") == "LOOP":
            yield from _walk(op.get("body", []))


def _wait_plan(program) -> list:
    """The channel kinds of a program's WAITs in program order; a LOOP whose body
    waits is kept as (count, body plan), so an unbounded one stays finite here."""
    plan = []
    for op in program:
        kind = op.get("op")
        if kind == "WAIT":
            plan.append(channel_kind(op["channel"]))
        elif kind == "LOOP":
            body = _wait_plan(op.get("body", []))
            if body:
                plan.append((op["count"], body))
    return plan


def _expand(plan) -> Iterator[str]:
    for item in plan:
        if isinstance(item, tuple):
            count, body = item
            for _ in (itertools.count() if count == "unbounded" else range(int(count))):
                yield from _expand(body)
        else:
            yield item


def _run_total(program) -> Optional[int]:
    """Sum of RUN work; None if any LOOP is unbounded."""
    total = 0
    for op in program:
        kind = op.get("op")
        if kind == "RUN":
            total += int(op["us"])
        elif kind == "LOOP":
            if op.get("count") == "unbounded":
                return None
            inner = _run_total(op.get("body", []))
            if inner is None:
                return None
            total += int(op["count"]) * inner
    return total


def _task_info(tid, name, program, arrive=None, depart=None):
    if tid in RESERVED_ENTITIES:
        raise RunFileError(f"task id {tid!r} is a reserved entity name")
    period = next((int(op["period_us"]) for op in _walk(program)
                   if op.get("op") == "TIMER"), None)
    targets = [op["target"] for op in _walk(program) if op.get("op") == "WAKE"]
    return TaskInfo(id=tid, name=name, arrive=arrive, depart=depart,
                    demand=_run_total(program), period_us=period,
                    wake_targets=targets, waits=_wait_plan(program),
                    first_op=program[0].get("op") if program else None)


def wait_until_as_wakes(tid, program):
    """13.3 D14: a top-level program with its `WAIT_UNTIL(t)` steps read as what each stands for, a WAIT on
    `event:<tid>` and an exogenous wake on it at t (the simulator's stage AH): (program, [t, …]). A program with
    none is returned as it is."""
    if not any(op.get("op") == "WAIT_UNTIL" for op in program):
        return program, []
    times, out = [], []
    for op in program:
        if op.get("op") == "WAIT_UNTIL":
            times.append(int(op["t"]))
            out.append({"op": "WAIT", "channel": f"event:{tid}"})
        else:
            out.append(op)
    return out, times


def read_run_file(path) -> RunFile:
    with open(path, "r", encoding="utf-8") as f:
        doc = json.load(f)
    if "events" not in doc:
        raise RunFileError("run file has no 'events'")
    tasks: Dict[str, TaskInfo] = {}
    input_wakes: Dict[str, List[int]] = {}
    timer_wakes: Dict[str, List[int]] = {}
    event_wakes: Dict[str, List[int]] = {}
    app_wakes: Dict[str, List[int]] = {}
    cycle_wakes: Dict[str, List[int]] = {}
    threads: Dict[str, tuple] = {}   # 13.3: a replayed application's thread tasks, (process, program)
    pinned = [0]
    for ev in doc["events"]:
        op = ev.get("op")
        if op == "arrive":
            tid = ev["id"]
            if tid in tasks:
                raise RunFileError(f"duplicate task id {tid!r}")
            program, until = wait_until_as_wakes(tid, ev["program"])
            tasks[tid] = _task_info(tid, ev["name"], program,
                                    arrive=int(ev["t"]), depart=ev.get("depart"))
            if ev.get("process") is not None:
                threads[tid] = (ev["process"], program)
            if until:
                event_wakes.setdefault(tid, []).extend(until)
                pinned.extend(until)
            pinned.append(int(ev["t"]))
            if ev.get("depart") is not None:
                pinned.append(int(ev["depart"]))
            for child in ev.get("spawn_table", []):
                cid = child["id"]
                if cid in tasks:
                    raise RunFileError(f"duplicate task id {cid!r}")
                tasks[cid] = _task_info(cid, child["name"], child["program"])
        elif op == "wake":
            pinned.append(int(ev["t"]))
            kind = channel_kind(ev["channel"])
            by_kind = {"input": input_wakes, "timer": timer_wakes, "event": event_wakes, "cycle": cycle_wakes}
            if str(ev["channel"]).startswith("app:"):   # D17: the serving channel or a seed off it, one family
                app_wakes.setdefault(ev["target"], []).append(int(ev["t"]))
            elif kind in by_kind:
                by_kind[kind].setdefault(ev["target"], []).append(int(ev["t"]))
        else:
            raise RunFileError(f"unknown event op {op!r}")
    for times in (*input_wakes.values(), *timer_wakes.values(), *event_wakes.values(), *app_wakes.values(),
                  *cycle_wakes.values()):
        times.sort()
    apps = _replayed_apps(threads, input_wakes, tasks)
    chains = []
    for tid, info in tasks.items():
        if info.period_us is None or tid in threads:   # a replayed thread's WAKEs are its record's, not a chain's
            continue
        # metrics doc §3: the head, then each task the stages before it wake, breadth first — every member of a fan
        # (the game chain's four task workers, 13.3 spec decision 2) before the member that joins it — until a stage
        # wakes no one, the tail, last
        chain, seen, k = [tid], {tid}, 0
        while k < len(chain):
            for nxt in tasks[chain[k]].wake_targets:
                if nxt in tasks and nxt not in seen:
                    chain.append(nxt)
                    seen.add(nxt)
            k += 1
        chains.append(chain)
    return RunFile(workload_id=doc.get("workload_id", ""), t_end=max(pinned),
                   tasks=tasks, chains=chains, input_wakes=input_wakes, timer_wakes=timer_wakes,
                   event_wakes=event_wakes, app_wakes=app_wakes, cycle_wakes=cycle_wakes, apps=apps)


# ---------------------------------------------------------- config schedule

_SCHEDULE_ALGORITHMS = ("MLFQ", "EDF", "CFS", "FIFO")   # exp/cfs-weights: CFS for LOTTERY


@dataclass(frozen=True)
class ScheduleEntry:
    index: int                     # position in the schedule = `index` on the trace's config_applied line
    t_us: int                      # when the daemon stamped it (t_return); the trace carries t_apply
    algorithm: str
    params: dict
    batch_bandwidth_cap: Optional[float]   # always None on exp/cfs-weights (the cap is gone); kept for the readers
    provenance: str
    weights: Optional[dict] = None         # exp/cfs-weights: CFS's name → weight, None when absent


@dataclass
class ConfigSchedule:
    workload_id: str
    condition: str
    entries: List[ScheduleEntry]

    def entry(self, index) -> Optional[ScheduleEntry]:
        return self.entries[index] if 0 <= index < len(self.entries) else None


def read_config_schedule(path) -> ConfigSchedule:
    with open(path, "r", encoding="utf-8") as f:
        doc = json.load(f)
    if not isinstance(doc, dict) or not isinstance(doc.get("schedule"), list):
        raise ScheduleError("config schedule has no 'schedule' list")
    entries = []
    for i, ent in enumerate(doc["schedule"]):
        cfg = ent.get("config") if isinstance(ent, dict) else None
        if not isinstance(cfg, dict):
            raise ScheduleError(f"schedule entry {i}: no 'config' object")
        alg = cfg.get("algorithm")
        if alg not in _SCHEDULE_ALGORITHMS:
            raise ScheduleError(f"schedule entry {i}: algorithm {alg!r} not in "
                                f"{list(_SCHEDULE_ALGORITHMS)}")
        params = cfg.get("params")
        if not isinstance(params, dict):
            raise ScheduleError(f"schedule entry {i}: config has no 'params' object")
        for key in ("t_us", "provenance"):
            if key not in ent:
                raise ScheduleError(f"schedule entry {i}: missing {key!r}")
        entries.append(ScheduleEntry(index=i, t_us=int(ent["t_us"]), algorithm=alg,
                                     params=dict(params),
                                     batch_bandwidth_cap=cfg.get("batch_bandwidth_cap"),
                                     provenance=ent["provenance"], weights=cfg.get("weights")))
    return ConfigSchedule(workload_id=doc.get("workload_id", ""),
                          condition=doc.get("condition", ""), entries=entries)


# --------------------------------------------------------- recognition log

_VALIDATIONS = ("unmodified", "clamped", "held", "fallback")


@dataclass(frozen=True)
class Query:
    index: int                     # position in `queries` = the schedule entry index minus one
    t_set_change: int              # the snapshot's t_us
    validation: str
    latency_us: int
    proposal: Optional[dict]       # None when the answer could not be parsed


@dataclass
class RecognitionLog:
    workload_id: str
    condition: str
    seed: Optional[str]
    telemetry: Optional[str]       # the shape shown (§8, 2026-10-11): `focus` or `names`; None when absent
    queries: List[Query]


def read_recognition_log(path) -> RecognitionLog:
    with open(path, "r", encoding="utf-8") as f:
        doc = json.load(f)
    if not isinstance(doc, dict) or not isinstance(doc.get("queries"), list):
        raise LogError("recognition log has no 'queries' list")
    queries = []
    for i, q in enumerate(doc["queries"]):
        if not isinstance(q, dict):
            raise LogError(f"query {i}: not an object")
        for key in ("t_set_change", "validation", "latency_us"):
            if key not in q:
                raise LogError(f"query {i}: missing {key!r}")
        if q["validation"] not in _VALIDATIONS:
            raise LogError(f"query {i}: validation {q['validation']!r} not in "
                           f"{list(_VALIDATIONS)}")
        proposal = q.get("proposal")
        queries.append(Query(index=i, t_set_change=int(q["t_set_change"]),
                             validation=q["validation"], latency_us=int(q["latency_us"]),
                             proposal=proposal if isinstance(proposal, dict) else None))
    seed = doc.get("seed")
    telemetry = doc.get("telemetry")
    return RecognitionLog(workload_id=doc.get("workload_id", ""),
                          condition=doc.get("condition", ""),
                          seed=None if seed is None else str(seed),
                          telemetry=None if telemetry is None else str(telemetry), queries=queries)
