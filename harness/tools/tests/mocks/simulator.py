"""Mock simulator — a trivial generator and a replay (Phase 8 spec, decision
10; 8.5 spec, decisions 17–18).

The generator emits a contract-valid trace (data-contracts §9) for any
workload and config schedule from one rule that models no scheduling: at every
stimulus instant — a pinned arrival, a pinned wake, a periodic task's tick, and
each chain stage's wake in turn — the stimulated task is `ready`, runs for
exactly 1 µs, and ends its run. A wake sent to a task before its arrival is no
stimulus at its own instant: it is stored for the task, as the reference
simulator stores one on its channel or in the task's mailbox
(`simulator/src/sim.cpp` `on_ext_wake`, `deliver`), and taken in the arrival
step, its `ready(wake)` line written at the arrival beside `ready(arrive)` —
the zero-wait line of the WAIT it completes (metrics doc §11, item 1); the
generator pairs a wake with its target, whatever its channel. A task whose
first instruction is a WAIT (a LOOP's body counting), a spawn child included,
completes that WAIT in its arrival step on a stored wake, its arrival then a
stimulus like any other's; with none stored it blocks there, as the reference
simulator's does (`step`'s WAIT, `on_arrive`, `spawn`): its arrival is no
stimulus, with no `ready` line and no run, and its first run is the wake that
completes that WAIT. A finite task exits after its last
stimulus run, a segment-bound task departs at its pinned depart, spawn children
arrive with their parent, every periodic job gets a met `deadline` line, and each
schedule entry before the workload's end gets its `config_applied` line at its
stamped time. A timer-channel wake that comes while one is held is dropped
(2026-10-31, timer wakes by origin, decisions 2 and 5; the interpretation
contract's WAIT(channel) row): at one instant the first timer wake for a task
completes the WAIT it is blocked on and the second, finding the task not
blocked, is held, its `ready(wake)` line written after the instant's other
lines; a third or later gets a `wake_drop` line at its time in place of a
`ready` line, as does every timer wake sent before the task's arrival but the
first, which is stored. Same-instant lines: config entries in list order, then arrivals
in file order, then the rest, a run closing before a run opening.

The replay copies a hand-written fixture trace after checking that it belongs
to the workload named. Both paths validate every input before writing.
"""

import gzip
import json
import pathlib
from collections import defaultdict

from harness.reader import RunFileError, read_run_file, wait_until_as_wakes

SIM = "mock-simulator@3"
_RANK = {"config_applied": 0, "task_arrive": 1, "run_end": 2, "deadline": 3,
         "wake_drop": 4, "ready": 4, "run_start": 5, "task_end": 6}


class MockSimulatorError(ValueError):
    """A refused invocation: contract-invalid input, mismatched identities."""


def _load(path):
    try:
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError) as exc:
        raise MockSimulatorError(f"{path}: {exc}") from None


def _workload_id(doc) -> str:
    return ((doc.get("meta") or {}).get("id")) or doc.get("workload_id") or ""


def _check_schedule(sched, wid):
    entries = sched.get("schedule") if isinstance(sched, dict) else None
    if not isinstance(entries, list) or not entries:
        raise MockSimulatorError("config schedule: no 'schedule' list")
    if sched.get("workload_id") != wid:
        raise MockSimulatorError(f"config schedule: workload_id {sched.get('workload_id')!r} "
                                 f"is not the workload's {wid!r}")
    if int(entries[0].get("t_us", -1)) != 0:
        raise MockSimulatorError("config schedule: the first entry must be at t_us 0")
    for i, e in enumerate(entries):
        cfg = e.get("config") or {}
        if "algorithm" not in cfg or "params" not in cfg or "provenance" not in e:
            raise MockSimulatorError(f"config schedule: entry {i} is malformed")


def _open_text(path):
    path = pathlib.Path(path)
    return gzip.open(path, "rt", encoding="utf-8") if path.suffix == ".gz" else open(path, "r", encoding="utf-8")


def _write_text(text, out):
    out = pathlib.Path(out)
    if out.suffix == ".gz":
        with gzip.open(out, "wt", encoding="utf-8") as f:
            f.write(text)
    else:
        out.write_text(text, encoding="utf-8")


def _write_lines(lines, out):
    """One JSON line per trace line, streamed to the file: a large workload's trace (c6-dual's millions of lines) is
    never held as one string beside its line objects (9.21 D12)."""
    out = pathlib.Path(out)
    opener = (lambda: gzip.open(out, "wt", encoding="utf-8")) if out.suffix == ".gz" else \
        (lambda: open(out, "w", encoding="utf-8"))
    with opener() as f:
        for line in lines:
            f.write(json.dumps(line, separators=(",", ":")))
            f.write("\n")


def generate(workload_path, schedule_path, out_path, replay=None):
    """Write the trace for (workload, schedule) to `out_path`; with `replay`,
    copy that trace instead. Nothing is written until every input passed."""
    doc = _load(workload_path)
    wid = _workload_id(doc)
    sched = _load(schedule_path)
    _check_schedule(sched, wid)
    if replay is not None:
        with _open_text(replay) as f:
            text = f.read()
        try:
            head = json.loads(text.splitlines()[0])
        except (IndexError, ValueError):
            raise MockSimulatorError(f"{replay}: no header line") from None
        if head.get("event") != "meta" or head.get("workload_id") != wid:
            raise MockSimulatorError(f"{replay}: header workload_id {head.get('workload_id')!r} "
                                     f"is not the workload's {wid!r}")
        _write_text(text, out_path)
        return
    try:
        run = read_run_file(workload_path)
    except RunFileError as exc:
        raise MockSimulatorError(f"{workload_path}: {exc}") from None
    lines = _lines(doc, run, sched)
    del doc, run                       # the trace alone is written; a large workload's objects go first (9.21 D12)
    _write_lines(lines, out_path)


def _first_op(program):
    """The op a program executes first, a LOOP's body counting."""
    for op in program:
        if op.get("op") != "LOOP":
            return op.get("op")
        if op.get("count") != 0:
            inner = _first_op(op.get("body", []))
            if inner is not None:
                return inner
    return None


def _lines(doc, run, sched):
    t_end = run.t_end
    entries = sched["schedule"]
    out = []

    def emit(t, obj):
        out.append((t, _RANK[obj["event"]], len(out), obj))

    for i, e in enumerate(entries):
        t = int(e["t_us"])
        if t < t_end:
            emit(t, {"event": "config_applied", "t": t, "index": i,
                     "algorithm": e["config"]["algorithm"], "provenance": e["provenance"]})

    # stimuli per task, in file order of first appearance
    stimuli = defaultdict(list)
    order, parent_of, wait_first = [], {}, set()
    for ev in doc["events"]:
        if ev.get("op") == "arrive":
            order.append(ev["id"])
            stimuli[ev["id"]].append((int(ev["t"]), "arrive"))
            if _first_op(ev["program"]) in ("WAIT", "WAIT_UNTIL"):
                wait_first.add(ev["id"])
            for t_until in wait_until_as_wakes(ev["id"], ev["program"])[1]:   # 13.3 D14: its wake at t
                stimuli[ev["id"]].append((t_until, "wake"))
            for child in ev.get("spawn_table", []):
                order.append(child["id"])
                parent_of[child["id"]] = ev["id"]
                stimuli[child["id"]].append((int(ev["t"]), "arrive"))
                if _first_op(child["program"]) == "WAIT":
                    wait_first.add(child["id"])
        elif ev.get("op") == "wake":
            stimuli[ev["target"]].append((int(ev["t"]), "timer" if str(ev["channel"]).startswith("timer:") else "wake"))
    ticks = {}
    for chain in run.chains:
        head = run.tasks[chain[0]]
        period = head.period_us
        until = head.depart if head.depart is not None else t_end
        grid = [head.arrive + k * period for k in range((min(until, t_end) - head.arrive + period - 1) // period)]
        grid = [t for t in grid if t < until and t < t_end]
        ticks[chain[0]] = (grid, period)
        for t in grid:
            stimuli[chain[0]].append((t, "timer_tick"))
            for stage in chain[1:]:
                stimuli[stage].append((t, "wake"))

    for tid in order:
        info = run.tasks[tid]
        arrive_t = next(t for t, cause in stimuli[tid] if cause == "arrive")
        arrival = {"event": "task_arrive", "t": arrive_t, "task": tid, "source": "file"}
        if tid in parent_of:
            arrival["source"] = "spawn"
            arrival["parent"] = parent_of[tid]
        emit(arrive_t, arrival)
        # a wake sent before the arrival is stored for the task and taken in its arrival step; on its timer
        # channel one is stored, the first, and a later one, coming while that one is held, is dropped at its time
        before = sorted((t, cause) for t, cause in stimuli[tid] if cause in ("wake", "timer") and t < arrive_t)
        stored_timer = [t for t, cause in before if cause == "timer"]
        for t in stored_timer[1:]:
            emit(t, {"event": "wake_drop", "t": t, "task": tid, "channel": f"timer:{tid}"})
        stored = len(before) - len(stored_timer[1:])
        groups = defaultdict(list)
        for t, cause in sorted(stimuli[tid], key=lambda s: s[0]):
            if t < arrive_t:
                continue                   # a stored wake: no ready line before the task exists
            if cause == "arrive":
                if tid in wait_first and not stored:
                    continue               # blocked in its arrival step: no ready line, no run
                groups[t] += [cause] + ["wake"] * stored   # each stored wake's zero-wait line
                continue
            groups[t].append(cause)
        finite = info.depart is None and info.period_us is None
        instants = sorted(groups)
        for t in instants:
            # the timer wakes at one instant: the first completes the WAIT the task is blocked on (at the
            # arrival, a stored one does), the next finds the task not blocked and is held, its WAIT completing
            # at once in the same run, and a later one comes while that one is held and is dropped
            timers = 1 if t == arrive_t and stored_timer else 0
            held = False
            for cause in groups[t]:
                if cause == "timer":
                    timers += 1
                    if timers == 2:
                        held = True
                        continue
                    if timers > 2:
                        emit(t, {"event": "wake_drop", "t": t, "task": tid, "channel": f"timer:{tid}"})
                        continue
                    cause = "wake"
                emit(t, {"event": "ready", "t": t, "task": tid, "cause": cause})
            if held:
                emit(t, {"event": "ready", "t": t, "task": tid, "cause": "wake"})
            emit(t, {"event": "run_start", "t": t, "task": tid})
            if finite and t == instants[-1]:
                emit(t + 1, {"event": "run_end", "t": t + 1, "task": tid, "reason": "exit"})
                emit(t + 1, {"event": "task_end", "t": t + 1, "task": tid, "reason": "exit"})
            else:
                blocked = "timer" if info.period_us is not None else "wait"
                emit(t + 1, {"event": "run_end", "t": t + 1, "task": tid, "reason": "block",
                             "blocked_on": blocked})
        if info.depart is not None:
            emit(info.depart, {"event": "task_end", "t": info.depart, "task": tid, "reason": "depart"})
        if tid in ticks:
            grid, period = ticks[tid]
            for t in grid:
                emit(t + 1, {"event": "deadline", "t": t + 1, "task": tid, "due": t + period,
                             "met": True, "slack_us": period - 1})

    out.sort(key=lambda x: x[:3])
    meta = {"event": "meta", "workload_id": _workload_id(doc), "condition": sched.get("condition", ""),
            "sim": SIM, "schedule_entries": len(entries)}
    return [meta] + [obj for _, _, _, obj in out]
