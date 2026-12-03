"""Trace primitives — docs/harness/metrics.md §4 and §6.

`compute(run, events, schedule=None)` folds a trace's event stream, with the
run file's `T_end`, chains, and demands, into raw observation rows: one dict
per row with `entity`, `metric`, `t`, `value`, and the attributes that metric
carries. It knows nothing about which file, task role, or condition it is
looking at. The config schedule is the third input (§3): `switch_window` and `boost_window` read
the incoming entry's params from it by `index`.

A `ready(cause = wake)` line completes the task's next WAIT in program order,
so its row carries that WAIT's channel kind from the run file (`input`, `timer`,
`event`, `chain`, …; metrics doc §6.1). Each keystroke — an input wake event of the run
file — also gets an `input_latency` row (§6.12), and each wake event on an event
or a timer channel an `app_latency` row (§6.13): on the input and event channels
the k-th line completes the WAIT the k-th wake serves, wakes queuing with depth;
on a timer channel one wake is held and one arriving while it is held is dropped —
the simulator's `wake_drop` line names it, its WAIT is passed without a line, and
its row runs to the held wake's service, marked `skipped` (2026-10-31). A row runs
from the wake event to the start of that service; a wake its task never serves by
its end is censored there.

Alongside the rows it returns the guard messages the metrics doc names: more
tail iterations than consumed head ticks per chain, the `deadline` cross-check on
single-stage chains, the stimulus guard — more `input`- or `event`-channel wake lines than
the run file's wake events on that channel, more timer-channel wake lines and
drops than timer wake events, a `wake_drop` line naming no timer wake or none
held, or a task ending blocked on a WAIT while a wake sent to it on that
channel before then went unconsumed (guard spec 1.4) — a wake line past
the last WAIT of its task's program, and the schedule cross-check (an applied entry the schedule does not
carry, or carries with another algorithm; a switch into MLFQ with no schedule
given).
"""

import bisect
import sys
from dataclasses import dataclass, field
from typing import Dict, Iterable, Iterator, List, Optional

_BLOCKING_END = {"block", "exit", "depart"}


def w_single(params) -> int:
    """Lane time for one CPU-bound task to fall from the top MLFQ queue to the
    bottom: one full slice at each upper level (memo 2026-09-08 §4, revised
    2026-09-09), `timeslice_us · Σ_{l=0}^{num_queues−2} growth^l`, rounded down
    to whole µs. The switch window ends when every hog has received this much
    CPU since t_apply."""
    levels = int(params["num_queues"]) - 1
    growth = params["timeslice_growth"]
    return int(params["timeslice_us"] * sum(growth ** l for l in range(levels)))


@dataclass
class _TaskState:
    arrive_t: Optional[int] = None
    running_since: Optional[int] = None
    pending_ready: List[tuple] = field(default_factory=list)   # (t, cause, channel)
    cpu: int = 0
    preempts: int = 0
    end: Optional[tuple] = None                                 # (t, reason)
    run_ends: List[tuple] = field(default_factory=list)         # (t, reason), for hog counting
    occupancy: List[tuple] = field(default_factory=list)        # (start, end) clipped at T_end
    # chain bookkeeping
    ticks: List[int] = field(default_factory=list)              # ready(timer_tick) times
    waits: Optional[Iterator[str]] = None                       # channel kinds of the WAITs still to complete
    input_ready: int = 0                                        # ready(wake) lines on an input channel
    unmatched: List[int] = field(default_factory=list)         # ready(wake) times past the program's last WAIT
    iter_open: Optional[int] = None                             # start t of the open iteration
    iter_ends: List[int] = field(default_factory=list)          # completion t per iteration
    deadlines: List[dict] = field(default_factory=list)
    blocked_wait: bool = False      # blocked on a WAIT: its arrival step or a run_end(block, wait), no line since
    served: Dict[str, List[int]] = field(default_factory=lambda: {"input": [], "timer": [], "event": [], "serve": [], "app": []})   # service start per input-, timer-, event-, serve- and app-channel ready line, in order
    ready_on: Dict[str, int] = field(default_factory=lambda: {"timer": 0, "event": 0, "serve": 0, "app": 0})   # ready(wake) lines on those channels
    timer_waits: int = 0                                        # timer-channel WAITs of the program reached so far
    dropped: set = field(default_factory=set)                   # indices of its timer wakes a wake_drop line names
    dropped_sorted: List[int] = field(default_factory=list)     # the same indices, ascending, for drop_wake's count
    drop_guards: List[str] = field(default_factory=list)        # wake_drop lines the run file or the held wake contradicts
    after_end: Optional[tuple] = None                           # (kind,) of the WAIT next in program order at the end, read once
    last_block: Optional[int] = None                            # 13.3 D22: the last run_end(block, wait)
    cycle_reached: List[int] = field(default_factory=list)      # 13.3 D22: when the task reached each cycle WAIT


@dataclass
class Switch:
    """One algorithm switch (§6.9): the applied entry, the hogs counted at it, and
    the window length (0 unless the switch is into MLFQ)."""
    t: int
    index: int
    algorithm: str
    hogs: List[str]
    value: int


@dataclass
class Result:
    rows: List[dict]
    guards: List[str]
    switches: List[Switch] = field(default_factory=list)


def compute(run, events: Iterable[dict], schedule=None) -> Result:
    t_end = run.t_end
    chain_of: Dict[str, List[str]] = {}
    for chain in run.chains:
        for tid in chain:
            chain_of[tid] = chain
    heads = {chain[0] for chain in run.chains}

    tasks: Dict[str, _TaskState] = {}
    rows: List[dict] = []
    configs: List[dict] = []
    order: List[str] = []           # task ids in first-seen order

    def state(tid):
        if tid not in tasks:
            info = run.tasks.get(tid)
            tasks[tid] = _TaskState(waits=info.wait_channels() if info is not None else iter(()))
            order.append(tid)
        return tasks[tid]

    def iteration_start(tid, ev):
        """Is this ready line the start of a chain iteration for its stage?"""
        if tid not in chain_of:
            return False
        if tid in heads:
            return ev["cause"] == "timer_tick"
        return ev["cause"] == "wake"

    def next_wait(st):
        """The channel kind of the next WAIT the task completes with a line: a timer WAIT whose wake a wake_drop
        line named is passed without one (2026-10-31, decision 5)."""
        while True:
            c = next(st.waits, None)
            if c != "timer":
                return c
            j = st.timer_waits
            st.timer_waits += 1
            if j not in st.dropped:
                return c

    def wait_at_end(st):
        """The channel kind of the WAIT the task would complete next, read once when the guards ask."""
        if st.after_end is None:
            st.after_end = (next_wait(st),)
        return st.after_end[0]

    def close_iteration(st, t):
        if st.iter_open is not None:
            st.iter_ends.append(t)
            st.iter_open = None

    for ev in events:
        kind, t = ev["event"], ev["t"]
        # one string object per task id and cause, however many lines name it: every row keeps a reference
        # to them, and a parsed line's strings are its own (10.4 decision 2; the values are unchanged)
        for key in ("task", "cause"):
            if type(ev.get(key)) is str:
                ev[key] = sys.intern(ev[key])
        if kind == "config_applied":
            if t < t_end:
                configs.append(ev)
            continue
        st = state(ev["task"])
        if kind == "task_arrive":
            st.arrive_t = t
            info = run.tasks.get(ev["task"])
            st.blocked_wait = info is not None and info.first_op == "WAIT"
        elif kind == "ready":
            if st.running_since is None and st.pending_ready and st.pending_ready[-1][0] < t:
                # no run_start since the task's last ready lines, now past: no RUN lay
                # between them and this one, so the task went on to its next blocking
                # primitive at once. Each waited for nothing (§6.1), and an iteration
                # opened there ended there (§6.2: a TIMER directly after the TIMER)
                for (rt, cause, channel) in st.pending_ready:
                    if rt <= t_end:
                        rows.append(_ready_row(ev["task"], rt, 0, cause, channel))
                        if channel in st.served:
                            st.served[channel].append(rt)
                st.pending_ready = []
                if st.iter_open is not None:
                    close_iteration(st, st.iter_open)
            was_blocked = st.blocked_wait
            st.blocked_wait = False
            channel = None
            if ev["cause"] == "wake":
                channel = next_wait(st)
                if channel == "cycle":   # D22: reached at its block, or at once where its wake was held
                    st.cycle_reached.append(st.last_block if st.running_since is None and was_blocked
                                            and st.last_block is not None else t)
                if channel is None:
                    st.unmatched.append(t)
                elif channel == "input":
                    st.input_ready += 1
                elif channel in st.ready_on:
                    st.ready_on[channel] += 1
            if st.running_since is not None:              # inside own occupancy
                if t <= t_end:
                    rows.append(_ready_row(ev["task"], t, 0, ev["cause"], channel))
                    if channel in st.served:
                        st.served[channel].append(t)
            else:
                st.pending_ready.append((t, ev["cause"], channel))
            if ev["cause"] == "timer_tick":
                st.ticks.append(t)
            if iteration_start(ev["task"], ev):
                close_iteration(st, t)                    # zero-wait boundary
                st.iter_open = t
        elif kind == "run_start":
            if t <= t_end:
                for (rt, cause, channel) in st.pending_ready:
                    rows.append(_ready_row(ev["task"], rt, t - rt, cause, channel))
                    if channel in st.served:
                        st.served[channel].append(t)
            st.pending_ready = []
            st.running_since = t
            st.blocked_wait = False
        elif kind == "run_end":
            if st.running_since is not None:
                start = st.running_since
                if start < t_end:
                    st.cpu += min(t, t_end) - start
                    st.occupancy.append((start, min(t, t_end)))
                st.running_since = None
            st.blocked_wait = ev["reason"] == "block" and ev.get("blocked_on") == "wait"
            if st.blocked_wait:
                st.last_block = t
            if t <= t_end:
                st.run_ends.append((t, ev["reason"]))
            if ev["reason"] == "preempt" and t <= t_end:
                st.preempts += 1
            if ev["reason"] in _BLOCKING_END:
                close_iteration(st, t)
        elif kind == "task_end":
            st.end = (t, ev["reason"])
        elif kind == "deadline":
            st.deadlines.append(ev)
        elif kind == "wake_drop":
            j, problem = drop_wake(run.timer_wakes.get(ev["task"], []), t, st.dropped, st.dropped_sorted,
                                   st.ready_on["timer"])
            if problem == "unnamed":
                st.drop_guards.append(f"task {ev['task']}: wake_drop at t={t} names no timer wake of the run file")
                continue
            if problem == "none_held":
                st.drop_guards.append(f"task {ev['task']}: wake_drop at t={t} with no timer wake held")
            st.dropped.add(j)
            bisect.insort(st.dropped_sorted, j)

    # open occupancy at T_end
    for st in tasks.values():
        if st.running_since is not None and st.running_since < t_end:
            st.cpu += t_end - st.running_since
            st.occupancy.append((st.running_since, t_end))

    # ---- lifetime rows
    busy = 0
    for tid in order:
        st = tasks[tid]
        if st.arrive_t is None or st.arrive_t > t_end:
            continue
        info = run.tasks.get(tid)
        # the task_arrive line's time, the arrival §9's censored turnaround reads: a task
        # whose first instruction is a WAIT has no ready(cause = arrive) line (§11 item 5)
        rows.append(_row(tid, "arrival", t_end, st.arrive_t))
        rows.append(_row(tid, "cpu_delivered", t_end, st.cpu))
        busy += st.cpu
        if info is not None and info.demand is not None:
            rows.append(_row(tid, "demand", t_end, info.demand))
        completed = st.end is not None and st.end[1] == "exit" and st.end[0] <= t_end
        if completed:
            rows.append(_row(tid, "completed", st.end[0], 1))
            rows.append(_row(tid, "turnaround", st.end[0], st.end[0] - st.arrive_t))
        else:
            rows.append(_row(tid, "completed", t_end, 0))
        rows.append(_row(tid, "preempt_count", t_end, st.preempts))
    # 13.3 D31: a replayed batch job's lifetime rows under its instance id — its arrival the earliest of its thread
    # tasks', its CPU and demand their sums, complete when the last of them exits (metrics doc §6.3–§6.6)
    for iid, app in sorted(run.apps.items()):
        members = [tasks[t] for t in app["threads"] if t in tasks and tasks[t].arrive_t is not None]
        if not app.get("job") or not members or min(st.arrive_t for st in members) > t_end:
            continue
        arrive = min(st.arrive_t for st in members)
        rows.append(_row(iid, "arrival", t_end, arrive))
        rows.append(_row(iid, "cpu_delivered", t_end, sum(st.cpu for st in members)))
        demands = [run.tasks[t].demand for t in app["threads"] if t in run.tasks]
        if demands and all(d is not None for d in demands):
            rows.append(_row(iid, "demand", t_end, sum(demands)))
        ends = [st.end for st in members]
        if len(members) == len(app["threads"]) and all(e is not None and e[1] == "exit" and e[0] <= t_end
                                                       for e in ends):
            done = max(e[0] for e in ends)
            rows.append(_row(iid, "completed", done, 1))
            rows.append(_row(iid, "turnaround", done, done - arrive))
        else:
            rows.append(_row(iid, "completed", t_end, 0))
    rows.append(_row("lane", "busy", t_end, busy))

    # ---- schedule rows
    for i, ev in enumerate(configs):
        until = configs[i + 1]["t"] if i + 1 < len(configs) else t_end
        rows.append(_row("schedule", "config_interval", ev["t"], until - ev["t"],
                         provenance=ev["provenance"], algorithm=ev["algorithm"],
                         index=ev["index"]))

    # ---- switch rows (§6.9) and the schedule cross-check
    guards: List[str] = []
    switches: List[Switch] = []
    for i, ev in enumerate(configs):
        entry = schedule.entry(ev["index"]) if schedule is not None else None
        if schedule is not None:
            if entry is None:
                guards.append(f"config_applied index {ev['index']} at t={ev['t']}: the "
                              f"config schedule has no entry {ev['index']}")
            elif entry.algorithm != ev["algorithm"]:
                guards.append(f"config_applied index {ev['index']} at t={ev['t']} says "
                              f"{ev['algorithm']} but schedule entry {ev['index']} is "
                              f"{entry.algorithm}")
                entry = None
        if i == 0 or ev["algorithm"] == configs[i - 1]["algorithm"]:
            continue
        t_apply = ev["t"]
        hogs = [tid for tid in order if _is_hog(tasks[tid], t_apply)]
        if ev["algorithm"] == "MLFQ":
            if entry is None or entry.algorithm != "MLFQ":
                if schedule is None:
                    guards.append(f"switch into MLFQ at t={t_apply} (index {ev['index']}): "
                                  "no config schedule given, switch_window row omitted")
                continue
            # the window ends when the last hog has received W_single of CPU since
            # t_apply; clipped at the next algorithm switch or T_end
            limit, limit_name = t_end, "T_end"
            for later in configs[i + 1:]:
                if later["algorithm"] != ev["algorithm"]:
                    limit, limit_name = later["t"], f"the switch at index {later['index']}"
                    break
            need = w_single(entry.params)
            end = t_apply
            for tid in hogs:
                reached = _time_of_cpu_since(tasks[tid].occupancy, t_apply, need)
                if reached is None or reached > limit:
                    guards.append(f"switch into MLFQ at t={t_apply} (index {ev['index']}): hog "
                                  f"{tid} had not received W_single = {need} µs by {limit_name} "
                                  f"({limit}); window clipped there")
                    reached = limit
                end = max(end, reached)
            value = end - t_apply
            # ---- boost windows (§6.10): the boost timer restarts at every applied MLFQ
            # entry of this interval, a same-algorithm one included, as in the reference
            # simulator (`apply_config` voids the policy timers, `Mlfq::start` arms the
            # boost at the applied time + boost_interval_us). So the instants are
            # t_e + k·boost_interval_us (k ≥ 1) of the latest applied entry e, before the
            # next entry applies and before the interval's end; each window is sized by the
            # same rule from its instant with e's params, clipped at the next boost instant
            # (or the interval's end). An entry the schedule does not carry as MLFQ (a guard
            # above) keeps the params before it.
            segments = [(ev, entry.params)]
            for later in configs[i + 1:]:
                if later["algorithm"] != ev["algorithm"]:
                    break
                later_entry = schedule.entry(later["index"])
                ok = later_entry is not None and later_entry.algorithm == "MLFQ"
                segments.append((later, later_entry.params if ok else segments[-1][1]))
            instants = []                               # (t_b, entry in force, its params)
            for j, (e, params) in enumerate(segments):
                stop = segments[j + 1][0]["t"] if j + 1 < len(segments) else limit
                boost = int(params["boost_interval_us"])
                t_b = e["t"] + boost
                while t_b < stop:
                    instants.append((t_b, e, params))
                    t_b += boost
            for n, (t_b, in_force, params) in enumerate(instants):
                t_next = instants[n + 1][0] if n + 1 < len(instants) else limit
                need_b = w_single(params)
                hogs_b = [tid for tid in order if _is_hog(tasks[tid], t_b)]
                end_b = t_b
                for tid in hogs_b:
                    reached = _time_of_cpu_since(tasks[tid].occupancy, t_b, need_b)
                    if reached is None or reached > t_next:
                        reached = t_next
                    end_b = max(end_b, reached)
                rows.append(_row("schedule", "boost_window", t_b, end_b - t_b,
                                 algorithm="MLFQ", index=in_force["index"], hogs=len(hogs_b)))
        else:
            value = 0
        switches.append(Switch(t=t_apply, index=ev["index"], algorithm=ev["algorithm"],
                               hogs=hogs, value=value))
        rows.append(_row("schedule", "switch_window", t_apply, value,
                         algorithm=ev["algorithm"], index=ev["index"], hogs=len(hogs)))

    # ---- job rows and chain guards (§6.2 under the TIMER skip rule; 9.11 D3, D17; 9.14 decision 1)
    for chain in run.chains:
        head, tail = chain[0], chain[-1]
        if head not in tasks:
            continue
        hs, ts = tasks[head], tasks[tail]
        period = run.tasks[head].period_us
        # Each ready(timer_tick) line marks the consumption of one tick: the latest
        # grid tick at or before the line's time, the grid being t0 + k*period with
        # t0 the task's first TIMER execution — its first ready(timer_tick) line,
        # at its arrival: the TIMER-first invariant makes the TIMER the task's first
        # instruction and the executor executes it in the arrival step, on a free
        # lane or a busy one (metrics doc §11, assumption 4). A tick consumed late sits
        # before its line, never at it. Every unconsumed tick between two
        # consumptions was skipped: a job with no work and no completion, missed.
        # The j-th consumption is the tail's j-th iteration, since a skipped tick
        # sends no wake down the chain and wakes queue with depth.
        # The tail can fall short at T_end and that is no error: an iteration still
        # running there is not completed within the window (metrics doc §4), and a
        # tick consumed shortly before T_end has no time to finish its frame (9.16
        # D3). So only a tail with more completions than consumed ticks fails; a
        # wake lost mid-run, which also leaves the tail short, is not caught here.
        consumed = [tk for tk in hs.ticks if tk <= t_end]
        if not consumed:
            continue
        t0 = consumed[0]
        indices = [(tk - t0) // period for tk in consumed]
        ends = [e for e in ts.iter_ends if e <= t_end]
        if len(ends) > len(consumed):
            guards.append(f"chain {head}: tail {tail} completed {len(ends)} iteration(s) "
                          f"for {len(consumed)} consumed head tick(s) inside the window")
        jobs = []                                   # (tick index, completion or None, skipped)
        prev = -1
        for j, k in enumerate(indices):
            if k <= prev:
                guards.append(f"chain {head}: ready(timer_tick) at t={consumed[j]} consumes tick {k}, "
                              f"not after tick {prev}")
                continue
            for s in range(prev + 1, k):
                jobs.append((s, None, True))
            jobs.append((k, ends[j] if j < len(ends) else None, False))
            prev = k
        for k, completion, skipped in jobs:
            tick = t0 + k * period
            if skipped:
                rows.append(_row(head, "job", tick, None, period_us=period, skipped=1))
            elif completion is not None:
                rows.append(_row(head, "job", tick, completion - tick, period_us=period, skipped=0))
        if len(chain) == 1:
            # one deadline line per tick, consumed or skipped, in tick order; a skipped
            # tick's line is read by `met` alone (9.11 D17), a consumed tick's by its
            # completion and slack
            lines = [dl for dl in hs.deadlines if dl["t"] <= t_end]
            for n, (k, completion, skipped) in enumerate(jobs):
                if n >= len(lines):
                    break
                dl = lines[n]
                tick = t0 + k * period
                if skipped:
                    if dl["met"]:
                        guards.append(f"deadline line {n} for {head} (t={dl['t']}) says met where "
                                      f"tick {k} was skipped")
                elif completion is not None:
                    if dl["t"] != completion or dl["slack_us"] != period - (completion - tick):
                        guards.append(f"deadline line for {head} job {k} (t={dl['t']}, "
                                      f"slack={dl['slack_us']}) disagrees with the job row "
                                      f"(completion {completion}, value {completion - tick})")

    # ---- input_latency (§6.12) and app_latency (§6.13): one row per wake event on an input
    # channel (a keystroke), or on an event or a timer channel, at the wake. On the input and event
    # channels the k-th line served the k-th wake (wakes queue with depth, §11 item 2); on a timer
    # channel the k-th line served the k-th wake no wake_drop line names, and a dropped wake's row
    # runs to the service of the wake held when it arrived, marked skipped (2026-10-31, decisions
    # 2, 3, 11); a wake served by no line inside the window is censored at its task's end or T_end
    def latency_rows(tid, kind, metric, times, noun, dropped=frozenset(), entity=None):
        st = tasks.get(tid)
        served = st.served[kind] if st is not None else []
        end = min(st.end[0], t_end) if st is not None and st.end is not None else t_end
        extra = {} if kind in ("input", "serve") else {"channel": kind, "skipped": 0}

        def _row(_tid, *a, **k):   # a replayed application's rows are its own, under its instance id
            return _plain_row(entity or _tid, *a, **k)
        kept = [j for j in range(len(times)) if j not in dropped]
        service = {j: (served[k] if k < len(served) else None) for k, j in enumerate(kept)}
        for j, wt in enumerate(times):
            if j in dropped:
                k = bisect.bisect_left(kept, j) - 1
                s = service[kept[k]] if k >= 0 else None
                if s is not None:
                    rows.append(_row(tid, metric, wt, max(s - wt, 0), censored=0, **{**extra, "skipped": 1}))
                elif wt < end:
                    rows.append(_row(tid, metric, wt, end - wt, censored=1, **{**extra, "skipped": 1}))
                continue
            s = service[j]
            if s is not None:
                if s < wt:
                    guards.append(f"task {tid}: {kind} line {kept.index(j)} served at t={s}, before its "
                                  f"{noun} at t={wt}")
                    continue
                rows.append(_row(tid, metric, wt, s - wt, censored=0, **extra))
            elif wt < end:
                rows.append(_row(tid, metric, wt, end - wt, censored=1, **extra))

    # 13.3 (decision 14; changelog D3): a replayed application's keystroke is a wake on its delivering thread, and the
    # k-th one is served by the k-th `serve` line of its input-serving thread — the row the application's, under its
    # instance id; its threads' own wakes, from outside the tree, are not rows
    # where the delivering thread serves its keystrokes itself (Writer's main thread), the row is its input line's
    deliver_of = {a["deliver"]: (iid, a) for iid, a in run.apps.items() if a["deliver"]}
    thread_tasks = {t for a in run.apps.values() for t in a["threads"]}
    for tid, times in run.input_wakes.items():
        if tid in deliver_of and deliver_of[tid][1]["serve"]:
            iid, app = deliver_of[tid]
            latency_rows(app["serve"], "serve", "input_latency", times, "keystroke", entity=iid)
        elif tid in deliver_of:
            latency_rows(tid, "input", "input_latency", times, "keystroke", entity=deliver_of[tid][0])
        else:
            latency_rows(tid, "input", "input_latency", times, "keystroke")
    for tid, times in run.event_wakes.items():
        if tid not in thread_tasks:
            latency_rows(tid, "event", "app_latency", times, "event wake")
    for tid, times in run.timer_wakes.items():
        if tid in thread_tasks:
            continue
        st = tasks.get(tid)
        latency_rows(tid, "timer", "app_latency", times, "timer wake", st.dropped if st is not None else frozenset())
    # 13.3 D17: a replayed application's other outside events — `xdotool`'s clicks and drags, the driver's requests —
    # and its input-serving thread's timer wakes, each an exogenous wake on an `app:` channel of the thread it
    # wakes: the k-th of the application's, in time order, is served by the k-th `app` line of its input-serving
    # thread, the row `app_latency`'s under the instance id, a wait at any hop of its chain inside it (§6.13)
    for iid, app in run.apps.items():
        times = sorted(t for tid in app["threads"] for t in run.app_wakes.get(tid, []))
        if not times:
            continue
        if app["app_serve"] is None:
            guards.append(f"{iid}: {len(times)} app: wake event(s) and no thread waiting on its own app: channel")
            continue
        latency_rows(app["app_serve"], "app", "app_latency", times, "outside event", entity=iid)
        st = tasks.get(app["app_serve"])
        if st is not None and st.ready_on["app"] > len(times):
            guards.append(f"{iid}: {st.ready_on['app']} app ready(wake) line(s) on {app['app_serve']} for "
                          f"{len(times)} app: wake event(s) in the run file")
    # 13.3 D22: a periodic entry's job — one cycle of its reference thread: job k starts at the k-th cycle wake, is
    # due at the (k+1)-th, and completes when the thread reaches its (k+1)-th cycle WAIT, its own work of the cycle
    # done (metrics doc §6.2); the row the entry's, under its instance id; a cycle with no next start has no row
    iid_of = {t: iid for iid, a in run.apps.items() for t in a["threads"]}
    for tid, starts in run.cycle_wakes.items():
        st = tasks.get(tid)
        reached = st.cycle_reached if st is not None else []
        for k in range(len(starts) - 1):
            if k + 1 >= len(reached) or reached[k + 1] > t_end:
                continue
            done = reached[k + 1]
            if done < starts[k]:
                guards.append(f"task {tid}: cycle {k} completed at t={done}, before its start at t={starts[k]}")
                continue
            rows.append(_row(iid_of.get(tid, tid), "job", starts[k], done - starts[k],
                             period_us=starts[k + 1] - starts[k], skipped=0))
        if st is not None and len(st.cycle_reached) > len(starts):
            guards.append(f"task {tid}: {len(st.cycle_reached)} cycle WAIT(s) completed for {len(starts)} cycle wake(s)")
    for tid, (iid, app) in deliver_of.items():   # the stimulus guard on the serving side: one service per keystroke
        st = tasks.get(app["serve"])
        if st is not None and st.ready_on["serve"] > len(run.input_wakes.get(tid, [])):
            guards.append(f"{iid}: {st.ready_on['serve']} serve ready(wake) line(s) on {app['serve']} for "
                          f"{len(run.input_wakes.get(tid, []))} keystroke(s) in the run file")

    # ---- stimulus guard (§8), and wake lines the run file has no WAIT for. A task that
    # ends with input it has not reached, behind its program, is no guard; one that ends
    # blocked on an input WAIT while an input wake sent to it before then went unconsumed
    # lost that wake
    for tid, times in run.input_wakes.items():
        st = tasks.get(tid)
        if st is None:
            guards.append(f"task {tid}: {len(times)} input wake event(s) in the run file and "
                          "no line in the trace")
            continue
        if st.input_ready > len(times):
            guards.append(f"task {tid}: {st.input_ready} input ready(wake) line(s) for "
                          f"{len(times)} input wake event(s) in the run file")
        if st.blocked_wait and st.running_since is None and not st.pending_ready:
            end = min(st.end[0], t_end) if st.end is not None else t_end
            sent = bisect.bisect_left(times, end)
            if sent > st.input_ready and wait_at_end(st) == "input":
                guards.append(f"task {tid}: blocked on an input WAIT at its end (t={end}) with "
                              f"{sent - st.input_ready} input wake event(s) sent before then "
                              "unconsumed")
    # ---- the stimulus guard on the event and timer channels (guard spec 1.4; decision 12): an event
    # channel as an input one; on a timer channel every wake served or dropped at most once, and a
    # task ending blocked on a timer WAIT with a timer wake sent before then neither served nor
    # dropped lost it
    for kind, wakes in (("event", run.event_wakes), ("timer", run.timer_wakes)):
        for tid, times in wakes.items():
            st = tasks.get(tid)
            if st is None:
                guards.append(f"task {tid}: {len(times)} {kind} wake event(s) in the run file and no line in the trace")
                continue
            dropped = len(st.dropped) if kind == "timer" else 0
            if st.ready_on[kind] + dropped > len(times):
                guards.append(f"task {tid}: {st.ready_on[kind]} {kind} ready(wake) line(s) and {dropped} wake_drop "
                              f"line(s) for {len(times)} {kind} wake event(s) in the run file")
            if st.blocked_wait and st.running_since is None and not st.pending_ready:
                end = min(st.end[0], t_end) if st.end is not None else t_end
                # a dropped timer wake was consumed by its drop: it is not owed a ready line
                sent = bisect.bisect_left(times, end) - (sum(1 for j in st.dropped if times[j] < end) if kind == "timer" else 0)
                if sent > st.ready_on[kind] and wait_at_end(st) == kind:
                    guards.append(f"task {tid}: blocked on a {kind} WAIT at its end (t={end}) with "
                                  f"{sent - st.ready_on[kind]} {kind} wake event(s) sent before then unconsumed")
    for tid in order:
        guards.extend(tasks[tid].drop_guards)
    for tid in order:
        extra = tasks[tid].unmatched
        if extra:
            guards.append(f"task {tid}: {len(extra)} ready(wake) line(s) past the last WAIT "
                          f"of its program, the first at t={extra[0]}")

    return Result(rows=rows, guards=guards, switches=switches)


def drop_wake(times, t, dropped, dropped_sorted, timer_ready):
    """Which of a task's timer wakes a `wake_drop` line at `t` names (decision 5 of 2026-10-31): one of the run
    file's timer wakes at `t` (`times`, ascending), dropped because one is held — a timer wake before it, not itself
    dropped, whose WAIT no line has completed yet. Of the task's timer wakes at that time not yet dropped, it is the
    first after the held one: those before it completed a WAIT or are the held wake. `dropped` holds the indices
    dropped so far, `dropped_sorted` the same ascending, `timer_ready` the task's timer-channel ready(wake) lines.

    Returns (index, problem): problem None; "unnamed" (index None) when no timer wake at `t` is left; "none_held"
    when none of them has a wake held before it, the index then the last of them. The wakes held before index j are
    j less the drops before it (by bisection, 10.4 decision 1) less the timer lines."""
    same = [j for j in range(bisect.bisect_left(times, t), bisect.bisect_right(times, t)) if j not in dropped]
    if not same:
        return None, "unnamed"
    for j in same:
        if j - bisect.bisect_left(dropped_sorted, j) - timer_ready >= 1:
            return j, None
    return same[-1], "none_held"


def _is_hog(st, t_apply) -> bool:
    """Memo §4: a task alive at t_apply whose first occupancy to end after
    t_apply (inside the window) ends with `run_end(reason = preempt)`."""
    if st.arrive_t is None or st.arrive_t > t_apply:
        return False
    if st.end is not None and st.end[0] <= t_apply:
        return False
    # run_ends is in trace order, so the first run end past t_apply is found by bisection — the boost-window loop
    # asks this per hog per boost instant, and a long file's task holds millions of run ends (9.14 D14)
    i = bisect.bisect_right(st.run_ends, t_apply, key=lambda e: e[0])
    return i < len(st.run_ends) and st.run_ends[i][1] == "preempt"


def _time_of_cpu_since(occupancy, t0, need) -> Optional[int]:
    """The instant a task's CPU received since t0 reaches `need`, from its
    occupancy intervals; None if it never does inside the window. The intervals
    are in trace order and disjoint, so those ending at or before t0 are a prefix
    skipped by bisection (9.14 D14)."""
    got = 0
    for j in range(bisect.bisect_right(occupancy, t0, key=lambda iv: iv[1]), len(occupancy)):
        start, end = occupancy[j]
        start = max(start, t0)
        if got + (end - start) >= need:
            return start + (need - got)
        got += end - start
    return None


def _ready_row(entity, t, value, cause, channel):
    if channel is None:
        return _row(entity, "ready_wait", t, value, cause=cause)
    return _row(entity, "ready_wait", t, value, cause=cause, channel=channel)


def _row(entity, metric, t, value, **attrs):
    r = {"entity": entity, "metric": metric, "t": t, "value": value}
    r.update(attrs)
    return r


_plain_row = _row   # latency_rows' name for it, its own `_row` placing a replayed application's rows under its id
