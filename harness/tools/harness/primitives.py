"""The measures of one run, read from its trace (metrics doc §4).

`measure(info, record, trace)` makes one pass over a trace and gives, for each work of the file:

- an application typed into — the response to each keystroke (`input_latency`), and, reported and
  not scored, to each of its other outside events (`app_latency`);
- an application driven by the pointer — the response to each of its outside events (`app_latency`);
- a video or a call — each cycle of its reference thread, late or not;
- a job — the time from its first process's start to that process's `process_end` line.

Only the threads the file's `FileInfo` names are followed: the ones whose lines start a service, and
the cycle threads. A guard is a reason the trace cannot be measured — a line the workload file has no
WAIT for, a service before its wake, a job with no end; `measure` returns them, and the runner refuses
a run that has one.
"""

import bisect
import math
from dataclasses import dataclass, field
from typing import Dict, Iterator, List, Optional

from . import index as idx
from .reader import expand

QUANTILES = (("p50", 50), ("p95", 95), ("p99", 99))


@dataclass
class _State:
    waits: Iterator[str]
    first_op: Optional[str]
    timer_wakes: List[int]
    pending: List[tuple] = field(default_factory=list)          # (t, channel) of ready lines awaiting a run_start
    running_since: Optional[int] = None
    blocked_wait: bool = False      # blocked on a WAIT: its arrival step or a run_end(block, wait), no line since
    last_block: Optional[int] = None
    served: Dict[str, List[int]] = field(default_factory=lambda: {"input": [], "serve": [], "app": []})
    ready_on: Dict[str, int] = field(default_factory=lambda: {"input": 0, "serve": 0, "app": 0, "timer": 0})
    cycle_reached: List[int] = field(default_factory=list)      # when the thread reached each cycle WAIT
    timer_waits: int = 0
    dropped: set = field(default_factory=set)
    dropped_sorted: List[int] = field(default_factory=list)
    unmatched: List[int] = field(default_factory=list)          # ready(wake) lines past the program's last WAIT
    end: Optional[int] = None
    seen: bool = False


def percentile(ordered, p):
    """The p-th percentile of an ascending list by nearest rank: the least value with at least p per
    cent of the values at or below it."""
    return ordered[max(math.ceil(p * len(ordered) / 100), 1) - 1]


def distribution(values, censored=0) -> dict:
    ordered = sorted(values)
    out = {"n": len(ordered), "sum": sum(ordered), "censored": censored}
    if ordered:
        out.update({name: percentile(ordered, p) for name, p in QUANTILES})
        out["max"] = ordered[-1]
    return out


def drop_wake(times, t, dropped, dropped_sorted, timer_ready):
    """Which of a task's timer wakes a `wake_drop` line at `t` names: one of the file's timer wakes at
    `t` (`times`, ascending), dropped because one is held — a timer wake before it, not itself dropped,
    whose WAIT no line has completed yet. Of the task's timer wakes at that time not yet dropped, it is
    the first after the held one. Returns (index, problem): problem None; "unnamed" (index None) when no
    timer wake at `t` is left; "none_held" when none of them has a wake held before it."""
    same = [j for j in range(bisect.bisect_left(times, t), bisect.bisect_right(times, t)) if j not in dropped]
    if not same:
        return None, "unnamed"
    for j in same:
        if j - bisect.bisect_left(dropped_sorted, j) - timer_ready >= 1:
            return j, None
    return same[-1], "none_held"


def _follow(info, events, guards):
    """The followed threads' states after the trace, with the `process_end` times and the applied
    entries: (states, ends, applied)."""
    t_end = info.duration_us
    states = {tid: _State(waits=expand(th.waits), first_op=th.first_op, timer_wakes=th.timer_wakes)
              for tid, th in info.threads.items()}
    ends: Dict[int, int] = {}
    applied = {"entries": 0, "ignored": 0}

    def next_wait(st):
        """The channel kind of the next WAIT the thread completes with a line: a timer WAIT whose wake
        a `wake_drop` line named is passed without one."""
        while True:
            c = next(st.waits, None)
            if c != "timer":
                return c
            j = st.timer_waits
            st.timer_waits += 1
            if j not in st.dropped:
                return c

    for ev in events:
        kind, t = ev["event"], ev["t"]
        if kind == "process_end":
            ends[int(ev["pid"])] = t
            continue
        if kind == "config_applied":
            applied["entries"] += 1
            applied["ignored"] += len(ev["ignored"])
            continue
        st = states.get(ev.get("task"))
        if st is None:
            continue
        st.seen = True
        if kind == "task_arrive":
            st.blocked_wait = st.first_op == "WAIT"
        elif kind == "ready":
            if st.running_since is None and st.pending and st.pending[-1][0] < t:
                # no run_start since the thread's last ready lines, now past: no RUN lay between them
                # and this one, so each waited for nothing and was served where it stood
                for (rt, channel) in st.pending:
                    if rt <= t_end and channel in st.served:
                        st.served[channel].append(rt)
                st.pending = []
            was_blocked, st.blocked_wait = st.blocked_wait, False
            channel = None
            if ev["cause"] == "wake":
                channel = next_wait(st)
                if channel == "cycle":      # reached at its block, or at once where its wake was held
                    st.cycle_reached.append(st.last_block if st.running_since is None and was_blocked
                                            and st.last_block is not None else t)
                if channel is None:
                    st.unmatched.append(t)
                elif channel in st.ready_on:
                    st.ready_on[channel] += 1
            if st.running_since is not None:                  # inside its own occupancy
                if t <= t_end and channel in st.served:
                    st.served[channel].append(t)
            else:
                st.pending.append((t, channel))
        elif kind == "run_start":
            if t <= t_end:
                for (_rt, channel) in st.pending:
                    if channel in st.served:
                        st.served[channel].append(t)
            st.pending = []
            st.running_since = t
            st.blocked_wait = False
        elif kind == "run_end":
            st.running_since = None
            st.blocked_wait = ev["reason"] == "block" and ev.get("blocked_on") == "wait"
            if st.blocked_wait:
                st.last_block = t
        elif kind == "task_end":
            st.end = t
        elif kind == "wake_drop":
            j, problem = drop_wake(st.timer_wakes, t, st.dropped, st.dropped_sorted, st.ready_on["timer"])
            if problem == "unnamed":
                guards.append(f"thread {ev['task']}: wake_drop at t={t} names no timer wake of the workload file")
                continue
            if problem == "none_held":
                guards.append(f"thread {ev['task']}: wake_drop at t={t} with no timer wake held")
            st.dropped.add(j)
            bisect.insort(st.dropped_sorted, j)
    return states, ends, applied


def _latency(tid, st, line, times, t_end, noun, guards) -> dict:
    """One value per wake of `times`: the k-th is served by the thread's k-th line on the channel `line`,
    wakes queuing with depth, the value from the wake to the start of that service. A wake no line
    served inside the file is censored: its value runs to the thread's end or the file's, a lower bound.
    A wake at or after the thread's end has no value."""
    served = st.served[line] if st is not None else []
    end = min(st.end, t_end) if st is not None and st.end is not None else t_end
    values, censored = [], 0
    for k, wake in enumerate(times):
        if k < len(served):
            if served[k] < wake:
                guards.append(f"thread {tid}: its {line} line {k} is served at t={served[k]}, before its {noun} at t={wake}")
                continue
            values.append(served[k] - wake)
        elif wake < end:
            values.append(end - wake)
            censored += 1
    if st is not None and st.ready_on[line] > len(times):
        guards.append(f"thread {tid}: {st.ready_on[line]} {line} ready(wake) line(s) for {len(times)} {noun}(s) in the "
                      "workload file")
    return distribution(values, censored)


def _cycles(tid, st, starts, t_end, guards) -> dict:
    """A cycle starts at its wake and is due at the next cycle's; it completes when the thread reaches
    its next cycle WAIT, its own work of the cycle done. Late: it had not completed by the next
    cycle's start. A cycle not completed inside the file is late, and counted as unfinished as well.
    The last cycle of the file, with no next start, is not counted."""
    reached = st.cycle_reached if st is not None else []
    late = unfinished = 0
    values = []
    for k in range(len(starts) - 1):
        if k + 1 >= len(reached) or reached[k + 1] > t_end:
            unfinished += 1
            late += 1
            continue
        done = reached[k + 1]
        if done < starts[k]:
            guards.append(f"thread {tid}: cycle {k} completed at t={done}, before its start at t={starts[k]}")
            continue
        values.append(done - starts[k])
        if done - starts[k] > starts[k + 1] - starts[k]:
            late += 1
    if st is not None and len(reached) > len(starts):
        guards.append(f"thread {tid}: {len(reached)} cycle WAIT(s) completed for {len(starts)} cycle wake(s)")
    return {"cycles": max(len(starts) - 1, 0), "late": late, "unfinished": unfinished, "took": distribution(values)}


def job_pid(info, work) -> int:
    """The `pid` of a job's first process: the `ground_truth` record of its first entry. The records of
    its other entries are below it in the process table — one start, one job (metrics doc §4.4)."""
    by_entry = {g["entry"]: int(g["pid"]) for g in info.ground_truth}
    missing = [e for e in work.entries if e not in by_entry]
    if missing:
        raise ValueError(f"{info.id}: the job {work.key} has no ground_truth record for {missing}")
    first = by_entry[work.entries[0]]
    for entry in work.entries[1:]:
        pid = info.processes[by_entry[entry]]["ppid"]
        while pid is not None and pid != first:
            pid = info.processes[pid]["ppid"]
        if pid != first:
            raise ValueError(f"{info.id}: {entry} is not below {work.entries[0]} in the process table: not one start")
    return first


def measure(info, record, trace, only=None) -> dict:
    """{"works": {work key: its values}, "guards": [...], "applied": {entries, ignored}} for one trace.
    `only` names the works to measure — a solo run holds one."""
    guards: List[str] = []
    states, ends, applied = _follow(info, trace, guards)
    t_end = info.duration_us
    out = {}
    for work in record.works:
        if only is not None and work.key not in only:
            continue
        if work.kind == idx.JOB:
            pid = job_pid(info, work)
            start = int(info.processes[pid]["t_arrive"])
            if pid not in ends:
                guards.append(f"job {work.key}: its first process, pid {pid}, has no process_end line: the job did not "
                              "end inside the file")
                continue
            out[work.key] = {"start": start, "end": ends[pid], "time": ends[pid] - start}
            continue
        tasks = info.instances.get(work.key, {})
        values = {}
        if work.kind in (idx.KEYSTROKE, idx.POINTER):
            keys, apps = [], []
            for task, inst in sorted(tasks.items()):
                if inst.input_wakes:
                    line = "serve" if inst.serve != inst.deliver else "input"
                    keys.append(_latency(inst.serve, states.get(inst.serve), line, inst.input_wakes, t_end,
                                         "keystroke", guards))
                if inst.app_wakes:
                    if inst.app_serve is None:
                        guards.append(f"{task}: {len(inst.app_wakes)} app: wake event(s) and no thread waiting on its own "
                                      "app: channel")
                        continue
                    apps.append(_latency(inst.app_serve, states.get(inst.app_serve), "app", inst.app_wakes, t_end,
                                         "outside event", guards))
            for name, found in (("input_latency", keys), ("app_latency", apps)):
                if len(found) > 1:
                    guards.append(f"{work.key}: {name} on {len(found)} of its tasks; one is expected")
                elif found:
                    values[name] = found[0]
            needed = "input_latency" if work.kind == idx.KEYSTROKE else "app_latency"
            if needed not in values:
                guards.append(f"{work.key}: no {needed} to measure — the workload file holds no such wake of it")
        else:
            found = [_cycles(tid, states.get(tid), starts, t_end, guards)
                     for _task, inst in sorted(tasks.items()) for tid, starts in sorted(inst.cycles.items())]
            if len(found) != 1:
                guards.append(f"{work.key}: {len(found)} cycle thread(s); one is expected")
            else:
                values["cycles"] = found[0]
        out[work.key] = values
    for tid, st in states.items():
        if st.unmatched:
            guards.append(f"thread {tid}: {len(st.unmatched)} ready(wake) line(s) past the last WAIT of its program, "
                          f"the first at t={st.unmatched[0]}")
    return {"works": out, "guards": guards, "applied": applied}


def number(work, values) -> Optional[int]:
    """A run's number for a work (metrics doc §4): the sum of its responses, its count of late cycles,
    or its time to finish."""
    if work.kind == idx.KEYSTROKE:
        return values["input_latency"]["sum"]
    if work.kind == idx.POINTER:
        return values["app_latency"]["sum"]
    if work.kind in (idx.VIDEO, idx.AUDIO):
        return values["cycles"]["late"]
    return values["time"]


def count(work, values) -> Optional[int]:
    """How many observations a run's number is of: the same under every run of a file, which the
    scorer holds."""
    if work.kind == idx.KEYSTROKE:
        return values["input_latency"]["n"]
    if work.kind == idx.POINTER:
        return values["app_latency"]["n"]
    if work.kind in (idx.VIDEO, idx.AUDIO):
        return values["cycles"]["cycles"]
    return 1
