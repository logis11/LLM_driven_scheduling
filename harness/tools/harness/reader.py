"""Readers of the harness's inputs: the workload file, the trace, the schedule and the daemon's record.

`stream` reads a canonical workload file (data-contracts §4) one event at a time — a file of the dataset
is one line of up to 3 GB — and `prepare` makes from one pass over it what the measures need and no
more: the file's length, its process table and labels, and, for each application the index names a
work, the times of its wakes and the program order of the WAITs of the threads that serve them (metrics
doc §4). The same pass writes each scored work's solo view (metrics doc §5).

`read_trace` streams a simulator trace (data-contracts §9): a `meta` header line, then the ten runtime
event types, `x_`-prefixed lines skipped. It holds each line to the closed event set, its required
fields and enums, and time order, and refuses the file with a line number at the first that fails.

Nothing here computes a measure.
"""

import gzip
import hashlib
import itertools
import json
from dataclasses import dataclass, field
from typing import Dict, Iterator, List, Optional

# ------------------------------------------------------------------ the trace

# data-contracts §9 — required fields per event type, and the closed enums
_EVENT_FIELDS = {
    "task_arrive": ("t", "task", "source"),
    "task_end": ("t", "task", "reason"),
    "process_end": ("t", "pid"),
    "ready": ("t", "task", "cause"),
    "run_start": ("t", "task"),
    "run_end": ("t", "task", "reason"),
    "deadline": ("t", "task", "due", "met", "slack_us"),
    "config_applied": ("t", "index", "ignored"),
    "wake_drop": ("t", "task", "channel"),
}
_ENUMS = {
    ("task_arrive", "source"): {"file", "spawn"},
    ("task_end", "reason"): {"exit", "depart"},
    ("ready", "cause"): {"arrive", "wake", "sleep_end", "timer_tick", "fork_slot"},
    ("run_end", "reason"): {"block", "preempt", "exit", "depart"},
    ("run_end", "blocked_on"): {"wait", "sleep", "timer", "fork_slot"},
}
_HEADER_FIELDS = ("workload_id", "condition", "sim", "schedule_entries", "base_slice_us", "context_switch_us")


class TraceError(ValueError):
    """The trace is not of the frozen format. The message names the line."""


class WorkloadError(ValueError):
    """The workload file cannot be read as the harness's input."""


@dataclass(frozen=True)
class TraceMeta:
    workload_id: str
    condition: str
    sim: str
    schedule_entries: int
    base_slice_us: int
    context_switch_us: int


def _open(path):
    path = str(path)
    if path.endswith(".gz"):
        return gzip.open(path, "rt", encoding="utf-8")
    return open(path, "r", encoding="utf-8")


def sha256_file(path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


class Trace:
    """A streamed trace. `meta` is read at once; iterating yields each runtime event as a dict, in file
    order, each line checked as it is read."""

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
            raise TraceError(f"line 1: expected the meta header, got {obj.get('event')!r}")
        missing = [k for k in _HEADER_FIELDS if k not in obj]
        if missing:
            raise TraceError(f"line 1: meta header missing {missing}")
        return TraceMeta(obj["workload_id"], obj["condition"], obj["sim"], int(obj["schedule_entries"]),
                         int(obj["base_slice_us"]), int(obj["context_switch_us"]))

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
                fields = _EVENT_FIELDS.get(kind)
                if fields is None:
                    raise TraceError(f"line {lineno}: unknown event {kind!r}")
                for key in fields:
                    if key not in obj:
                        raise TraceError(f"line {lineno}: {kind} missing {key!r}")
                for (k, key), allowed in _ENUMS.items():
                    if k == kind and key in obj and obj[key] not in allowed:
                        raise TraceError(f"line {lineno}: {kind}.{key} = {obj[key]!r} not in {sorted(allowed)}")
                t = obj["t"]
                if not isinstance(t, int) or isinstance(t, bool):
                    raise TraceError(f"line {lineno}: t must be an integer µs")
                if last_t is not None and t < last_t:
                    raise TraceError(f"line {lineno}: t={t} precedes t={last_t} (trace lines must be ordered by t)")
                last_t = t
                yield obj

    @property
    def sha256(self) -> str:
        return sha256_file(self.path)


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


# ------------------------------------------------------ the workload file, as a stream

_HEAD = '{"events":['


def stream(path, chunk=1 << 22):
    """A canonical workload file, one piece at a time: `("event", event, text)` for each event in file
    order — the event parsed, and its bytes as the file writes them — then `("tail", doc, text)`, the
    rest of the file: `focus`, `ground_truth`, `meta` and `processes`, with their text from the comma
    that follows the events.

    A canonical file is one line with its keys sorted, so `events` comes first; the largest of the
    dataset is over 3 GB, and no more than one event of it is held at a time."""
    decoder = json.JSONDecoder()
    with open(path, "r", encoding="utf-8") as f:
        buf = f.read(chunk)
        if not buf.startswith(_HEAD):
            raise WorkloadError(f"{path}: not a canonical workload file — it does not open with {_HEAD}")
        i, grow = len(_HEAD), chunk
        while True:
            while i < len(buf) and buf[i] in ", \n\r\t":
                i += 1
            if i >= len(buf):
                more = f.read(chunk)
                if not more:
                    raise WorkloadError(f"{path}: the file ends inside `events`")
                buf, i = more, 0
                continue
            if buf[i] == "]":
                i += 1
                break
            try:
                event, end = decoder.raw_decode(buf, i)
            except json.JSONDecodeError:
                more = f.read(grow)
                if not more:
                    raise WorkloadError(f"{path}: the file ends inside an event") from None
                buf, i, grow = buf[i:] + more, 0, min(grow * 2, 1 << 28)
                continue
            yield "event", event, buf[i:end]
            i, grow = end, chunk
            if i > chunk:
                buf, i = buf[i:], 0
        rest = buf[i:] + f.read()
    if not rest.startswith(","):
        raise WorkloadError(f"{path}: nothing follows `events`")
    try:
        doc = json.loads("{" + rest[1:])
    except json.JSONDecodeError as exc:
        raise WorkloadError(f"{path}: what follows `events` is not JSON ({exc.msg})") from None
    yield "tail", doc, rest


# ------------------------------------------------------ the programs' WAITs

def channel_kind(channel) -> str:
    """A channel's kind: its name before the colon (`input:editor` → `input`). A replayed thread's
    channel named for its waker is a hop of a keystroke's chain (`input:<task>@<waker>` → `hop`), a
    recorded wake between two threads (`event:<task>@<waker>` → `edge`), or a hop or a seed off the
    input-serving thread of an outside event's chain (`app:<task>@<waker>`, `app:<task>@in` →
    `apphop`): none is a serving channel."""
    kind, _, rest = str(channel).partition(":")
    if "@" in rest:
        return {"input": "hop", "event": "edge", "app": "apphop"}.get(kind, kind)
    return kind


def _walk(program):
    for op in program:
        yield op
        if op.get("op") == "LOOP":
            yield from _walk(op.get("body", []))


def _wait_plan(tid, program) -> list:
    """The channel kinds of a program's WAITs in program order; a LOOP whose body waits is kept as
    [count, body plan], so an unbounded one stays finite here. A `WAIT_UNTIL` is read as what it
    stands for, a WAIT on `event:<tid>` and a wake on it at its time."""
    plan = []
    for op in program:
        kind = op.get("op")
        if kind == "WAIT":
            plan.append(channel_kind(op["channel"]))
        elif kind == "WAIT_UNTIL":
            plan.append("event")
        elif kind == "LOOP":
            body = _wait_plan(tid, op.get("body", []))
            if body:
                plan.append([op["count"], body])
    return plan


def expand(plan) -> Iterator[str]:
    """The channel kind of each WAIT a task completes, in program order."""
    for item in plan:
        if isinstance(item, list):
            count, body = item
            for _ in (itertools.count() if count == "unbounded" else range(int(count))):
                yield from expand(body)
        else:
            yield item


# ------------------------------------------------------ what the measures need of a file

@dataclass
class Thread:
    """A thread the measures follow through the trace: the order of its WAITs, and its timer wakes,
    which a `wake_drop` line names by time."""
    waits: list
    first_op: Optional[str]
    timer_wakes: List[int] = field(default_factory=list)


@dataclass
class Instance:
    """One task of an application, as the timeline names it: the thread its keystrokes wake, the thread
    whose lines start their service (the same where it serves them itself), the thread whose `app:`
    lines start the service of its other outside events, and its cycle threads."""
    deliver: Optional[str] = None
    serve: Optional[str] = None
    app_serve: Optional[str] = None
    input_wakes: List[int] = field(default_factory=list)
    app_wakes: List[int] = field(default_factory=list)
    cycles: Dict[str, List[int]] = field(default_factory=dict)


@dataclass
class FileInfo:
    id: str
    duration_us: int
    processes: Dict[int, dict]                 # the process table, by pid
    ground_truth: List[dict]
    focus: List[dict]
    thread_pids: List[int]                     # the listed processes that carry a thread
    app_pids: Dict[str, List[int]]             # an application work's key → the processes of its threads
    instances: Dict[str, Dict[str, Instance]]  # an application work's key → its tasks
    threads: Dict[str, Thread]                 # the threads the measures follow

    def to_json(self) -> dict:
        return {"id": self.id, "duration_us": self.duration_us,
                "processes": {str(k): v for k, v in self.processes.items()},
                "ground_truth": self.ground_truth, "focus": self.focus, "thread_pids": self.thread_pids,
                "app_pids": self.app_pids,
                "instances": {w: {t: vars(i) for t, i in ins.items()} for w, ins in self.instances.items()},
                "threads": {t: vars(th) for t, th in self.threads.items()}}

    @staticmethod
    def from_json(doc) -> "FileInfo":
        return FileInfo(id=doc["id"], duration_us=doc["duration_us"],
                        processes={int(k): v for k, v in doc["processes"].items()},
                        ground_truth=doc["ground_truth"], focus=doc["focus"], thread_pids=doc["thread_pids"],
                        app_pids=doc["app_pids"],
                        instances={w: {t: Instance(**i) for t, i in ins.items()} for w, ins in doc["instances"].items()},
                        threads={t: Thread(**th) for t, th in doc["threads"].items()})


class _Solo:
    """A scored work's solo view being written: the file with that work's threads and wakes alone
    (metrics doc §5), every kept event in the bytes the file holds it in."""

    def __init__(self, work, path):
        self.work, self.path, self.first = work, path, True
        self.out = open(path, "w", encoding="utf-8")
        self.out.write(_HEAD)

    def keep(self, text):
        self.out.write(text if self.first else "," + text)
        self.first = False

    def close(self, tail_text):
        self.out.write("]" + tail_text)
        self.out.close()


def _task_of(work, thread_id) -> Optional[str]:
    held = [t for t in work.tasks if thread_id == t or thread_id.startswith(t + ".")]
    return max(held, key=len) if held else None


def prepare(path, record, solo_paths=None) -> FileInfo:
    """One pass over a workload file: what the measures need of it, and the solo view of each work
    `solo_paths` names — {work key: the path to write}.

    `record` is the file's record of the index (`index.FileRecord`). A solo view keeps the arrive events
    of the work's threads and the wakes sent to them, and the rest of the file as it is — the process
    table whole, so every `pid` stands for the process it stands for in the file. A kept thread that
    wakes a thread not kept would wait for ever in the view, so it is refused."""
    apps = [w for w in record.works if w.what == "application"]
    solos = [_Solo(record.work(key), p) for key, p in (solo_paths or {}).items()]
    plans: Dict[str, Thread] = {}                  # every application thread with a WAIT on a serving channel
    own: Dict[str, set] = {}                       # the serving channels a thread waits on by its own name
    owner: Dict[str, tuple] = {}                   # thread → (work key, task)
    instances: Dict[str, Dict[str, Instance]] = {w.key: {} for w in apps}
    thread_pids = set()
    app_pids: Dict[str, set] = {w.key: set() for w in apps}
    tail = None
    try:
        for what, obj, text in stream(path):
            if what == "tail":
                tail = (obj, text)
                break
            op = obj.get("op")
            if op == "arrive":
                tid = obj["id"]
                if obj.get("process") is not None:
                    thread_pids.add(int(obj["process"]))
                work = next((w for w in apps if w.holds(tid)), None)
                kept = [s for s in solos if s.work.holds(tid)]
                if work is None and not kept:
                    continue
                channels, targets = set(), set()
                for step in itertools.chain(_walk(obj["program"]),
                                            *(_walk(c["program"]) for c in obj.get("spawn_table", []))):
                    kind = step.get("op")
                    if kind == "WAIT":
                        channels.add(step["channel"])
                    elif kind == "WAKE":
                        targets.add(step["target"])
                for s in kept:
                    stray = sorted(t for t in targets if not s.work.holds(t))
                    if stray:
                        raise WorkloadError(f"{path}: {tid}, of {s.work.key}, wakes {stray[0]}, which is not of it: "
                                            "the work cannot be run alone")
                    s.keep(text)
                if work is not None:
                    task = _task_of(work, tid)
                    owner[tid] = (work.key, task)
                    if obj.get("process") is not None:
                        app_pids[work.key].add(int(obj["process"]))
                    instances[work.key].setdefault(task, Instance())
                    serving = {k for k in ("input", "app", "cycle") if f"{k}:{tid}" in channels}
                    if serving:
                        own[tid] = serving
                        program = obj["program"]
                        plans[tid] = Thread(waits=_wait_plan(tid, program),
                                            first_op=program[0].get("op") if program else None)
            elif op == "wake":
                target = obj["target"]
                for s in solos:
                    if s.work.holds(target):
                        s.keep(text)
                if target not in owner:
                    continue
                key, task = owner[target]
                inst, t, channel = instances[key][task], int(obj["t"]), str(obj["channel"])
                if channel.startswith("app:"):      # the serving channel or a seed off it, one family (§6.13)
                    inst.app_wakes.append(t)
                else:
                    kind = channel_kind(channel)
                    if kind == "input":
                        if inst.deliver not in (None, target):
                            raise WorkloadError(f"{path}: {task}'s keystrokes wake two threads, {inst.deliver} and {target}")
                        inst.deliver = target
                        inst.input_wakes.append(t)
                    elif kind == "cycle":
                        inst.cycles.setdefault(target, []).append(t)
                    elif kind == "timer" and target in plans:
                        plans[target].timer_wakes.append(t)
            else:
                raise WorkloadError(f"{path}: unknown event op {op!r}")
    finally:
        for s in solos:
            if tail is None:
                s.out.close()
    if tail is None:
        raise WorkloadError(f"{path}: the file has no end")
    doc, tail_text = tail
    for s in solos:
        s.close(tail_text)
    for key in ("meta", "processes", "ground_truth", "focus"):
        if key not in doc:
            raise WorkloadError(f"{path}: no `{key}`")

    # which thread serves what (metrics doc §4): an application's input-serving thread waits on its own
    # `input:` channel and has no keystroke of its own; where no other thread does, the thread the
    # keystrokes wake serves them itself. Its `app:` lines start the service of its other outside events
    threads: Dict[str, Thread] = {}
    for tid, serving in own.items():
        key, task = owner[tid]
        inst = instances[key][task]
        if "app" in serving:
            if inst.app_serve is not None:
                raise WorkloadError(f"{path}: {task} has two threads waiting on their own app: channel")
            inst.app_serve = tid
        if "input" in serving and tid != inst.deliver:
            if inst.serve is not None:
                raise WorkloadError(f"{path}: {task} has two input-serving threads, {inst.serve} and {tid}")
            inst.serve = tid
            plans[tid].waits = _relabel(plans[tid].waits)
    for key, tasks in instances.items():
        for task, inst in tasks.items():
            if inst.deliver is not None and inst.serve is None:
                inst.serve = inst.deliver             # it serves its keystrokes itself, on its `input` lines
            for wakes in (inst.input_wakes, inst.app_wakes, *inst.cycles.values()):
                wakes.sort()
            for tid in {inst.serve, inst.app_serve, *inst.cycles} - {None}:
                if tid not in plans:
                    raise WorkloadError(f"{path}: {tid} is woken on a serving channel it never waits on")
                plans[tid].timer_wakes.sort()
                threads[tid] = plans[tid]

    processes = {int(p["pid"]): p for p in doc["processes"]}
    return FileInfo(id=doc["meta"]["id"], duration_us=int(doc["meta"]["duration_us"]), processes=processes,
                    ground_truth=doc["ground_truth"], focus=doc["focus"], thread_pids=sorted(thread_pids),
                    app_pids={k: sorted(v) for k, v in app_pids.items()}, instances=instances, threads=threads)


def _relabel(plan):
    """An input-serving thread's WAITs on its own `input:` channel, named `serve`: it has no keystroke
    of its own, and its lines there are where a keystroke's service starts."""
    return [[item[0], _relabel(item[1])] if isinstance(item, list) else ("serve" if item == "input" else item)
            for item in plan]


# ------------------------------------------------------ the schedule and the daemon's record

def read_json(path) -> dict:
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def schedule_key(schedule) -> str:
    """What the simulator reads of a schedule (data-contracts §7), hashed: two settings that write the
    same entries under the same run settings are one run."""
    body = {k: schedule[k] for k in ("base_slice_us", "context_switch_us", "schedule")}
    return hashlib.sha256(json.dumps(body, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
