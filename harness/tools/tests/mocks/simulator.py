"""Mock simulator — a test double of the simulator, to the contracts as they
stand (`docs/data-contracts.md` §4, §5 rule 5, §7, §9 and §11;
`docs/simulator/interpretation-contract.md`; the spec of sub-task 14.11, the
harness, decisions 18 and 19).

It runs every thread of a workload file through its program on one lane, under
a schedule of nice values and policies, and writes the trace. Its scheduling is
not EEVDF: it is a plain weighted fair sharing of the lane that honours the
values. It is a test fixture, and no value of it is a result.

**Programs.** The leading instructions of a program run in the task's arrival
step, without the lane, up to its first RUN or its first block. A primitive that
completes without blocking — a WAIT on a held wake, a TIMER whose tick has
passed, a FORK that finds a slot — writes its `ready` line at that instant, and
RUNs joined without a block are one occupancy. A wake on a channel with no WAIT
on it is held with depth; on a `timer:` channel one is held, the first, and a
later one is dropped with a `wake_drop` line, its WAIT and RUN passing with no
line. A WAKE with no channel ends the target's WAIT on any channel, or is held
for its next WAIT; one sent before its target exists is held for it.

**One instant** `t` is worked in this order: the listed processes that start,
with their starting values; the departs; the end of the lane's RUN or slice;
the sleeps, ticks and WAIT_UNTILs that are over; the arrivals and wakes of the
file, in file order; the `process_end` lines, a process before its parent; the
schedule's entries; and last the lane, given once.

**The end** is `meta.duration_us`. The instant of the end is worked without
schedule entries and without giving the lane, and nothing follows it.
"""

import contextlib
import gzip
import heapq
import io
import json
import pathlib
from collections import defaultdict, deque

SIM = "mock-simulator@5"

# `sched_prio_to_weight` (data-contracts §7, Weights): nice -20 first
NICE_WEIGHT = (88761, 71755, 56483, 46273, 36291,
               29154, 23254, 18705, 14949, 11916,
               9548, 7620, 6100, 4904, 3906,
               3121, 2501, 1991, 1586, 1277,
               1024, 820, 655, 526, 423,
               335, 272, 215, 172, 137,
               110, 87, 70, 56, 45,
               36, 29, 23, 18, 15)
IDLE_WEIGHT = 3
POLICIES = ("normal", "idle")

_VR = 1 << 20            # virtual runtime units per µs of lane time at weight 1
_STEP_LIMIT = 1_000_000  # instructions one step may pass without reaching a RUN or a block
_CAUSE = {"wait": "wake", "children": "wake", "sleep": "sleep_end", "timer": "timer_tick"}
_WAKE_KINDS = ("input", "event", "app")


class MockSimulatorError(ValueError):
    """A refused invocation: an input the contracts do not admit."""


def _is_int(v) -> bool:
    return isinstance(v, int) and not isinstance(v, bool)


def _load(path) -> dict:
    try:
        with open(path, "r", encoding="utf-8") as f:
            doc = json.load(f)
    except (OSError, ValueError) as exc:
        raise MockSimulatorError(f"{path}: {exc}") from None
    if not isinstance(doc, dict):
        raise MockSimulatorError(f"{path}: not a JSON object")
    return doc


# ------------------------------------------------------------ the workload file

class Process:
    """A listed process: its record, its values in force, and what must end before it has ended."""

    __slots__ = ("pid", "ppid", "nice_own", "policy_own", "t_arrive", "t_depart", "depth",
                 "nice", "policy", "open", "ends_itself", "ended", "threads")

    def __init__(self, rec):
        self.pid, self.ppid = rec["pid"], rec["ppid"]
        self.nice_own, self.policy_own = rec.get("nice"), rec.get("policy")
        self.t_arrive, self.t_depart = rec["t_arrive"], rec.get("t_depart")
        self.depth = 0
        self.nice, self.policy = 0, "normal"
        self.open = 0             # threads, children started mid-run and listed children that have not ended
        self.ends_itself = False  # whether the end of the last of them ends it
        self.ended = False
        self.threads = {}         # its live threads and its live children started mid-run, by task index

    @property
    def weight(self) -> int:
        return IDLE_WEIGHT if self.policy == "idle" else NICE_WEIGHT[self.nice + 20]


class Task:
    """A thread or a child started mid-run, and where it stands in its program."""

    __slots__ = ("id", "index", "process", "program", "depart", "parent", "table", "fork_cap", "forked", "children",
                 "pc", "loops", "state", "blocked_on", "channel", "block_no", "mail", "fate", "run_left",
                 "tick_next", "job_tick", "vr", "place")

    def __init__(self, tid, process, program, depart=None, parent=None, table=(), fork_cap=0):
        self.id, self.process, self.program, self.depart = tid, process, program, depart
        self.index = -1                 # the order of arrival, the tie-break of equal virtual runtimes
        self.parent, self.table, self.fork_cap = parent, table, fork_cap
        self.forked = self.children = 0
        self.pc, self.loops = 0, []
        self.state = "new"              # new | stepping | blocked | waiting | running | done
        self.blocked_on = self.channel = None
        self.block_no = 0               # the block a timed wake was set for
        self.mail = defaultdict(int)    # held wakes by channel; None: those that name no channel
        self.fate = {}                  # a timer channel's wakes not yet met by a WAIT: True held, False dropped
        self.run_left = 0
        self.tick_next = self.job_tick = None
        self.vr = 0
        self.place = 0                  # the ready-queue entry in force; an entry with another number is void


def _program(ops, owner, targets, children, top=True, out=None, last_until=None) -> list:
    """A program as a flat list of tuples, a LOOP as a jump pair."""
    out = [] if out is None else out
    last_until = [0] if last_until is None else last_until
    for op in ops:
        kind = op.get("op")
        if kind in ("RUN", "SLEEP"):
            if not _is_int(op.get("us")) or op["us"] < 0:
                raise MockSimulatorError(f"{owner}: {kind} of {op.get('us')!r} us")
            out.append((kind, op["us"]))
        elif kind == "WAIT":
            channel = op.get("channel")
            if not isinstance(channel, str):
                raise MockSimulatorError(f"{owner}: a WAIT names no channel")
            if channel.startswith("children:"):
                if channel != f"children:{owner}":
                    raise MockSimulatorError(f"{owner}: a WAIT on {channel}, another task's children")
                out.append(("CHILDREN",))
            else:
                out.append(("WAIT", channel, channel.startswith("timer:")))
        elif kind == "WAIT_UNTIL":
            if not top or not _is_int(op.get("t")) or op["t"] < last_until[0]:
                raise MockSimulatorError(f"{owner}: a WAIT_UNTIL in a loop or a spawn table, or its times go back")
            last_until[0] = op["t"]
            out.append(("WAIT_UNTIL", op["t"]))
        elif kind == "WAKE":
            target, channel = op.get("target"), op.get("channel")
            if target not in targets:
                raise MockSimulatorError(f"{owner}: a WAKE to {target!r}, not a task of the file")
            if channel is not None:
                name, _, who = channel.partition(":")
                if target in children or name not in _WAKE_KINDS or not (who + "@").startswith(target + "@"):
                    raise MockSimulatorError(f"{owner}: a WAKE to {target} on {channel}, not a channel of its own")
            out.append(("WAKE", target, channel))
        elif kind == "TIMER":
            if not _is_int(op.get("period_us")) or op["period_us"] < 1:
                raise MockSimulatorError(f"{owner}: a TIMER of period {op.get('period_us')!r}")
            out.append(("TIMER", op["period_us"]))
        elif kind in ("FORK", "EXIT"):
            out.append((kind,))
        elif kind == "LOOP":
            count = op.get("count")
            if count != "unbounded" and (not _is_int(count) or count < 0):
                raise MockSimulatorError(f"{owner}: a LOOP of count {count!r}")
            begin = len(out)
            out.append(None)
            _program(op["body"], owner, targets, children, top=False, out=out, last_until=last_until)
            out.append(("AGAIN", begin + 1))
            out[begin] = ("LOOP", None if count == "unbounded" else count, len(out))
        else:
            raise MockSimulatorError(f"{owner}: no op {kind!r}")
    return out


class Workload:
    """The run file's view of a canonical workload file: its id, its length, the process table and the events."""

    def __init__(self, path):
        doc = _load(path)
        try:
            self._read(doc)
        except (KeyError, TypeError, AttributeError) as exc:
            raise MockSimulatorError(f"{path}: malformed ({type(exc).__name__}: {exc})") from None
        except MockSimulatorError as exc:
            raise MockSimulatorError(f"{path}: {exc}") from None

    def _read(self, doc):
        self.id, self.duration_us = doc["meta"]["id"], doc["meta"]["duration_us"]
        if not _is_int(self.duration_us) or self.duration_us < 0:
            raise MockSimulatorError(f"meta.duration_us is {self.duration_us!r}")
        self.processes = self._process_table(doc["processes"])
        arrivals = [ev for ev in doc["events"] if ev["op"] == "arrive"]
        children = {c["id"] for ev in arrivals for c in ev.get("spawn_table", ())}
        targets = children | {ev["id"] for ev in arrivals}
        if len(targets) != len(arrivals) + sum(len(ev.get("spawn_table", ())) for ev in arrivals):
            raise MockSimulatorError("a task id stands twice")
        self.tasks, self.events = {}, []        # the top-level tasks by id; (t, "arrive", task) and (t, "wake", …)
        for ev in doc["events"]:
            if ev["op"] == "arrive":
                self.events.append((ev["t"], "arrive", self._task(ev, targets, children)))
            elif ev["op"] == "wake":
                if ev["target"] not in targets or ev["channel"].startswith("children:"):
                    raise MockSimulatorError(f"a wake to {ev['target']!r} on {ev['channel']}")
                self.events.append((ev["t"], "wake", ev["target"], ev["channel"]))
            else:
                raise MockSimulatorError(f"no event op {ev['op']!r}")
        self.events.sort(key=lambda e: e[0])    # stable: file order within an instant
        for p in self.processes.values():
            p.ends_itself = p.t_depart is None and p.open > 0 and (p.t_arrive > 0 or self.has_thread[p.pid])

    def _process_table(self, records) -> dict:
        table = {}
        for rec in records:
            if not _is_int(rec["pid"]) or rec["pid"] in table:
                raise MockSimulatorError(f"process table: pid {rec['pid']!r} is no integer or stands twice")
            if not _values_ok(rec):
                raise MockSimulatorError(f"process table: pid {rec['pid']} carries a value outside its range")
            table[rec["pid"]] = Process(rec)
        for p in table.values():
            above, seen = p, set()
            while above.ppid is not None:
                if above.ppid not in table or above.pid in seen:
                    raise MockSimulatorError(f"process table: pid {p.pid} has no path to the root")
                seen.add(above.pid)
                above = table[above.ppid]
            p.depth = len(seen)
            if p.ppid is not None:
                if table[p.ppid].t_arrive > p.t_arrive:
                    raise MockSimulatorError(f"process table: pid {p.pid} starts before its parent")
                table[p.ppid].open += 1
        self.has_thread = dict.fromkeys(table, False)
        return table

    def _task(self, ev, targets, children) -> Task:
        tid, process = ev["id"], self.processes.get(ev["process"])
        if process is None or process.t_arrive > ev["t"]:
            raise MockSimulatorError(f"{tid}: its process {ev['process']!r} is not listed, or starts after it")
        table = [(c["id"], _program(c["program"], c["id"], targets, children, top=False))
                 for c in ev.get("spawn_table", ())]
        if table and (not _is_int(ev.get("fork_cap")) or ev["fork_cap"] < 1):
            raise MockSimulatorError(f"{tid}: a spawn table with fork_cap {ev.get('fork_cap')!r}")
        task = Task(tid, process, _program(ev["program"], tid, targets, children), depart=ev.get("depart"),
                    table=table, fork_cap=ev.get("fork_cap", 0))
        process.open += 1
        self.has_thread[process.pid] = True
        self.tasks[tid] = task
        return task


# ------------------------------------------------------------ the schedule

def _values_ok(rec) -> bool:
    return (("nice" not in rec or _is_int(rec["nice"]) and -20 <= rec["nice"] <= 19)
            and ("policy" not in rec or rec["policy"] in POLICIES))


class Schedule:
    """The schedule file, refused whole on any fault (data-contracts §7, Refusal)."""

    def __init__(self, path, workload):
        doc = _load(path)
        for field, least in (("base_slice_us", 1), ("context_switch_us", 0)):
            if not _is_int(doc.get(field)) or doc[field] < least:
                raise MockSimulatorError(f"schedule: {field} is {doc.get(field)!r}")
        if doc.get("workload_id") != workload.id:
            raise MockSimulatorError(f"schedule: workload_id {doc.get('workload_id')!r} is not the workload's "
                                     f"{workload.id!r}")
        if not isinstance(doc.get("schedule"), list):
            raise MockSimulatorError("schedule: no 'schedule' list")
        self.condition = doc.get("condition", "")
        self.base_slice_us, self.context_switch_us = doc["base_slice_us"], doc["context_switch_us"]
        self.entries = doc["schedule"]
        before = 0
        for i, entry in enumerate(self.entries):
            if (not isinstance(entry, dict) or set(entry) != {"t_us", "set"} or not _is_int(entry["t_us"])
                    or not isinstance(entry["set"], list)):
                raise MockSimulatorError(f"schedule: entry {i} is not {{t_us, set}}")
            if entry["t_us"] < before:
                raise MockSimulatorError(f"schedule: entry {i} at {entry['t_us']} is out of time order")
            before = entry["t_us"]
            for element in entry["set"]:
                self._check(i, entry["t_us"], element, workload.processes)

    @staticmethod
    def _check(i, t, element, processes):
        if not isinstance(element, dict) or "pid" not in element or not {"nice", "policy"} & set(element) \
                or set(element) - {"pid", "nice", "policy"}:
            raise MockSimulatorError(f"schedule: entry {i}: an element is not {{pid, nice?, policy?}}: {element!r}")
        pid = element["pid"]
        if not _is_int(pid) or pid not in processes:
            raise MockSimulatorError(f"schedule: entry {i} names pid {pid!r}, not in the process table")
        if processes[pid].t_arrive > t:
            raise MockSimulatorError(f"schedule: entry {i} at {t} names pid {pid}, which starts at "
                                     f"{processes[pid].t_arrive}")
        if not _values_ok(element):
            raise MockSimulatorError(f"schedule: entry {i} gives pid {pid} a value outside its range: {element!r}")


# ------------------------------------------------------------ the run

class Run:
    """One run of a workload under a schedule; `emit` takes each trace line in order."""

    def __init__(self, workload, schedule, emit):
        self.w, self.s, self.emit = workload, schedule, emit
        self.now = 0
        self.tasks = dict(workload.tasks)       # a child joins at its birth
        self.early = {}                         # wakes sent to a child before its birth: [channel, …] by id
        self.n_tasks = 0
        self.timed = []                         # (t, order, task, block number): a sleep, a tick or a WAIT_UNTIL
        self.n_timed = 0
        self.leaving = []                       # (-depth, pid) of the processes that may end at this instant
        self.arriving = None                    # (task, causes): the zero-wait lines held in an arrival step
        # the lane
        self.running = None
        self.last_holder = None
        self.charged_to = 0                     # the holder's lane time is charged up to here
        self.work_from = 0                      # the switch is paid, and the RUN's work begins, here
        self.slice_left = 0
        self.lane_at = None                     # the next end of a RUN or of a slice
        self.queue = {p: [] for p in POLICIES}  # (virtual runtime, task index, place, task)
        self.waiting = dict.fromkeys(POLICIES, 0)
        self.least_vr = 0
        self.normal_first = False               # a normal thread became runnable at this instant

    # ---- lines

    def line(self, event, **fields):
        self.emit({"event": event, "t": self.now, **fields})

    def ready(self, task, cause):
        """A `ready` line; in the task's own arrival step it is held, to follow `ready(arrive)`."""
        if self.arriving is not None and self.arriving[0] is task:
            self.arriving[1].append(cause)
        else:
            self.line("ready", task=task.id, cause=cause)

    # ---- the loop

    def run(self):
        self.emit({"event": "meta", "workload_id": self.w.id, "condition": self.s.condition, "sim": SIM,
                   "schedule_entries": len(self.s.entries), "base_slice_us": self.s.base_slice_us,
                   "context_switch_us": self.s.context_switch_us})
        end, events = self.w.duration_us, self.w.events
        starts = sorted(self.w.processes.values(), key=lambda p: (p.t_arrive, p.depth, p.pid))
        departs = sorted((task.depart, i, task) for i, task in enumerate(self.w.tasks.values())
                         if task.depart is not None)
        closes = sorted((p.t_depart, p.pid) for p in starts if p.t_depart is not None)
        entries = [e for e in self.s.entries if e["t_us"] < end]
        i_start = i_depart = i_close = i_event = i_entry = 0
        while True:
            nexts = []
            if i_start < len(starts):
                nexts.append(starts[i_start].t_arrive)
            if i_depart < len(departs):
                nexts.append(departs[i_depart][0])
            if i_close < len(closes):
                nexts.append(closes[i_close][0])
            if i_event < len(events):
                nexts.append(events[i_event][0])
            if i_entry < len(entries):
                nexts.append(entries[i_entry]["t_us"])
            if self.timed:
                nexts.append(self.timed[0][0])
            if self.lane_at is not None:
                nexts.append(self.lane_at)
            if not nexts or min(nexts) > end:
                return
            t = self.now = min(nexts)

            while i_start < len(starts) and starts[i_start].t_arrive == t:
                self.start_process(starts[i_start])
                i_start += 1
            while i_depart < len(departs) and departs[i_depart][0] == t:
                self.depart(departs[i_depart][2])
                i_depart += 1
            while i_close < len(closes) and closes[i_close][0] == t:
                pid = closes[i_close][1]
                heapq.heappush(self.leaving, (-self.w.processes[pid].depth, pid))
                i_close += 1
            self.charge()
            if self.running is not None and self.running.run_left == 0:
                self.run_over(self.running)
            self.timed_wakes()
            while i_event < len(events) and events[i_event][0] == t:
                ev = events[i_event]
                if ev[1] == "arrive":
                    self.arrive(ev[2], source="file")
                else:
                    self.wake(ev[2], ev[3])
                i_event += 1
            self.timed_wakes()                  # a SLEEP of 0 begun at this instant
            self.end_processes()
            if t == end:
                return
            while i_entry < len(entries) and entries[i_entry]["t_us"] == t:
                self.apply(i_entry, entries[i_entry])
                i_entry += 1
            self.give_lane()

    # ---- processes and their values

    def start_process(self, p):
        parent = self.w.processes.get(p.ppid)
        p.nice = p.nice_own if p.nice_own is not None else parent.nice if parent else 0
        p.policy = p.policy_own if p.policy_own is not None else parent.policy if parent else "normal"

    def apply(self, index, entry):
        ignored = []
        for element in entry["set"]:
            p = self.w.processes[element["pid"]]
            if p.ended:
                ignored.append(p.pid)
            else:
                self.set_values(p, element.get("nice", p.nice), element.get("policy", p.policy))
        self.line("config_applied", index=index, ignored=ignored)

    def set_values(self, p, nice, policy):
        """The values of a process, on every thread of it and every child it started: the lane time held so far is
        charged at the old weight, and what a thread is ahead by keeps its worth in lane time at the new one."""
        if (nice, policy) == (p.nice, p.policy):
            return
        self.charge()
        self.advance_least()
        old_weight, old_policy = p.weight, p.policy
        p.nice, p.policy = nice, policy
        for task in p.threads.values():
            waits = task.state == "waiting"
            if waits:
                self.waiting[old_policy] -= 1
            task.vr = self.least_vr + max(0, task.vr - self.least_vr) * old_weight // p.weight
            if waits:
                self.enqueue(task)
            if policy != old_policy and (waits if policy == "normal" else task is self.running):
                self.normal_first = True        # judged as a normal thread's wake is

    def close_one(self, p):
        """One thread, child or listed child of `p` has ended."""
        p.open -= 1
        if p.open == 0 and p.ends_itself:
            heapq.heappush(self.leaving, (-p.depth, p.pid))

    def end_processes(self):
        while self.leaving:
            p = self.w.processes[heapq.heappop(self.leaving)[1]]
            p.ended = True
            self.line("process_end", pid=p.pid)
            if p.ppid is not None:
                self.close_one(self.w.processes[p.ppid])

    # ---- tasks

    def arrive(self, task, **source):
        task.index = self.n_tasks
        self.n_tasks += 1
        task.process.threads[task.index] = task
        self.line("task_arrive", task=task.id, **source)
        outer, self.arriving = self.arriving, (task, [])
        runs = self.step(task)
        (_, held), self.arriving = self.arriving, outer
        for cause in (["arrive"] if runs else []) + held:
            self.line("ready", task=task.id, cause=cause)
        self.settle(task, runs)

    def fork(self, parent):
        tid, program = parent.table[parent.forked]
        parent.forked += 1
        parent.children += 1
        parent.process.open += 1
        child = self.tasks[tid] = Task(tid, parent.process, program, parent=parent)
        for channel in self.early.pop(tid, ()):
            self.hold(child, channel)
        self.arrive(child, source="spawn", parent=parent.id)

    def settle(self, task, runs):
        """After a step taken off the lane: to the ready queue, ended, or left blocked."""
        if runs:
            self.advance_least()
            task.vr = max(task.vr, self.least_vr)
            self.enqueue(task)
            if task.process.policy == "normal":
                self.normal_first = True
        elif task.state == "done":
            self.end_task(task, "exit")

    def end_task(self, task, reason):
        task.state = "done"
        del task.process.threads[task.index]
        self.line("task_end", task=task.id, reason=reason)
        self.close_one(task.process)
        parent = task.parent
        if parent is not None:
            parent.children -= 1
            if parent.state == "blocked" and (parent.blocked_on == "fork_slot"
                                              or parent.blocked_on == "children" and parent.children == 0):
                self.unblock(parent)

    def depart(self, task):
        if task.state in ("done", "new"):
            return
        if task is self.running:
            self.charge()
            self.running = None
            self.line("run_end", task=task.id, reason="depart")
        elif task.state == "waiting":
            self.waiting[task.process.policy] -= 1
            task.place += 1
        self.end_task(task, "depart")

    def unblock(self, task):
        """The primitive a task is blocked on is over: its line, then the program to the next RUN or block. A FORK
        that waited for a slot is taken again, and writes its line itself."""
        if task.blocked_on != "fork_slot":
            self.line("ready", task=task.id, cause=_CAUSE[task.blocked_on])
            task.pc += 1
        self.settle(task, self.step(task))

    def block(self, task, on, channel=None, until=None):
        task.state, task.blocked_on, task.channel = "blocked", on, channel
        task.block_no += 1
        if until is not None:
            heapq.heappush(self.timed, (until, self.n_timed, task, task.block_no))
            self.n_timed += 1

    def timed_wakes(self):
        while self.timed and self.timed[0][0] <= self.now:
            _, _, task, block_no = heapq.heappop(self.timed)
            if task.state == "blocked" and task.block_no == block_no:
                self.unblock(task)

    def step(self, task) -> bool:
        """The program from where it stands to its next RUN (True), or to a block or its end (False)."""
        program = task.program
        task.state = "stepping"
        for _ in range(_STEP_LIMIT):
            if task.pc >= len(program):
                task.state = "done"
                return False
            op = program[task.pc]
            kind = op[0]
            if kind == "RUN":
                if op[1] > 0:
                    task.run_left = op[1]
                    return True
            elif kind == "WAIT":
                channel, timer = op[1], op[2]
                fate = task.fate.get(channel) if timer else None
                if fate:
                    if not fate.popleft():      # dropped: its WAIT and the RUN compiled for it pass, with no line
                        task.pc += 1
                        if task.pc < len(program) and program[task.pc][0] == "RUN":
                            task.pc += 1
                        continue
                elif task.mail[channel] > 0:
                    task.mail[channel] -= 1
                elif task.mail[None] > 0:
                    task.mail[None] -= 1
                else:
                    self.block(task, "wait", channel=channel)
                    return False
                self.ready(task, "wake")
            elif kind == "WAIT_UNTIL":
                if self.now < op[1]:
                    self.block(task, "wait", channel="until:", until=op[1])
                    return False
                self.ready(task, "wake")
            elif kind == "WAKE":
                self.wake(op[1], op[2])
            elif kind == "SLEEP":
                self.block(task, "sleep", until=self.now + op[1])
                return False
            elif kind == "FORK":
                if task.forked < len(task.table):
                    if task.children >= task.fork_cap:
                        self.block(task, "fork_slot")
                        return False
                    self.ready(task, "fork_slot")
                    self.fork(task)
            elif kind == "CHILDREN":
                if task.children > 0:
                    self.block(task, "children")
                    return False
                self.ready(task, "wake")
            elif kind == "TIMER":
                if not self.tick(task, op[1]):
                    return False
            elif kind == "LOOP":
                if op[1] == 0:
                    task.pc = op[2]
                    continue
                task.loops.append(op[1])
            elif kind == "AGAIN":
                left = task.loops[-1]
                if left is None or left > 1:
                    task.loops[-1] = None if left is None else left - 1
                    task.pc = op[1]
                    continue
                task.loops.pop()
            elif kind == "EXIT":
                task.state = "done"
                return False
            task.pc += 1
        raise MockSimulatorError(f"{task.id}: its program does not advance")

    def tick(self, task, period) -> bool:
        """A TIMER reached: the open job judged, the ticks passed but the last skipped, and that one consumed (True),
        or the wait for the next (False)."""
        if task.job_tick is not None:
            self.deadline(task, task.job_tick + period, self.now <= task.job_tick + period)
        if task.tick_next is None:
            task.tick_next = self.now
        passed = self.now >= task.tick_next
        if passed:
            latest = task.tick_next + (self.now - task.tick_next) // period * period
            for skipped in range(task.tick_next, latest, period):
                self.deadline(task, skipped + period, False)
            task.tick_next = latest
        task.job_tick = task.tick_next
        task.tick_next += period
        if passed:
            self.ready(task, "timer_tick")
        else:
            self.block(task, "timer", until=task.job_tick)
        return passed

    def deadline(self, task, due, met):
        self.line("deadline", task=task.id, due=due, met=met, slack_us=due - self.now)

    # ---- wakes

    def wake(self, tid, channel):
        """A wake to a task, on one of its channels or, with None, on whichever it waits."""
        task = self.tasks.get(tid)
        if task is None:
            self.early.setdefault(tid, []).append(channel)
        elif task.state == "blocked" and task.channel is not None and channel in (None, task.channel):
            self.unblock(task)
        elif task.state != "done":
            self.hold(task, channel)

    def hold(self, task, channel):
        if channel is None or not channel.startswith("timer:"):
            task.mail[channel] += 1
            return
        fate = task.fate.setdefault(channel, deque())
        held = True not in fate
        fate.append(held)
        if not held:
            self.line("wake_drop", task=task.id, channel=channel)

    # ---- the lane

    def charge(self):
        """The holder's lane time since the last charge, on its virtual runtime, its slice and its RUN; the time the
        switch took is on the first alone."""
        task = self.running
        if task is None or self.charged_to == self.now:
            return
        worked = max(0, self.now - max(self.charged_to, self.work_from))
        task.vr += (self.now - self.charged_to) * _VR // task.process.weight
        task.run_left -= worked
        self.slice_left -= worked
        if self.slice_left < 0:                 # alone on the lane, one slice followed another
            self.slice_left %= self.s.base_slice_us
        self.charged_to = self.now

    def advance_least(self):
        """The least virtual runtime of the runnable threads, never going back: where a thread that wakes begins."""
        self.charge()
        least = [self.running.vr] if self.running is not None else []
        least += [head[0] for head in map(self.head, POLICIES) if head is not None]
        if least:
            self.least_vr = max(self.least_vr, min(least))

    def enqueue(self, task):
        task.state = "waiting"
        task.place += 1
        policy = task.process.policy
        self.waiting[policy] += 1
        heapq.heappush(self.queue[policy], (task.vr, task.index, task.place, task))

    def head(self, policy):
        queue = self.queue[policy]
        while queue and (queue[0][3].place != queue[0][2] or queue[0][3].state != "waiting"):
            heapq.heappop(queue)
        return queue[0] if queue else None

    def run_over(self, task):
        """The holder's RUN is done: the program goes on inside the occupancy to its next RUN, or the occupancy ends."""
        task.pc += 1
        if self.step(task):
            task.state = "running"
            return
        self.running = None
        if task.state == "done":
            self.line("run_end", task=task.id, reason="exit")
            self.end_task(task, "exit")
        else:
            on = "wait" if task.blocked_on == "children" else task.blocked_on
            self.line("run_end", task=task.id, reason="block", blocked_on=on)

    def give_lane(self):
        """The lane for the time after this instant. The holder keeps it to the end of its slice; then, and on a free
        lane, the runnable thread of least virtual runtime has it, the earlier arrival at a tie. An `idle` holder
        loses it at once to a `normal` thread that became runnable at this instant."""
        self.charge()
        holder, normal_first = self.running, self.normal_first and self.waiting["normal"] > 0
        self.normal_first = False
        preempted = holder is not None and normal_first and holder.process.policy == "idle"
        if holder is None or preempted or self.slice_left == 0:
            heads = [self.head("normal")] if normal_first else [self.head(p) for p in POLICIES]
            best = min((h for h in heads if h is not None), default=None)
            if best is not None and (holder is None or preempted or best[:2] < (holder.vr, holder.index)):
                if holder is not None:
                    self.line("run_end", task=holder.id, reason="preempt")
                    self.enqueue(holder)
                self.dispatch(best[3])
            elif holder is not None:
                self.slice_left = self.s.base_slice_us
        self.lane_at = None
        if self.running is not None:
            work = self.running.run_left
            if self.waiting["normal"] or self.waiting["idle"]:
                work = min(work, self.slice_left)
            self.lane_at = max(self.now, self.work_from) + work

    def dispatch(self, task):
        self.waiting[task.process.policy] -= 1
        task.place += 1
        task.state = "running"
        self.running, self.charged_to = task, self.now
        self.work_from = self.now + (self.s.context_switch_us if task is not self.last_holder else 0)
        self.last_holder = task
        self.slice_left = self.s.base_slice_us
        self.line("run_start", task=task.id)


# ------------------------------------------------------------ the trace file

@contextlib.contextmanager
def _open_trace(path):
    """The trace's text stream, gzipped where the path ends in `.gz` — with no name and no time in the gzip header, so
    the same trace is the same bytes."""
    path = pathlib.Path(path)
    if path.suffix != ".gz":
        with open(path, "w", encoding="utf-8", newline="\n") as f:
            yield f
        return
    with open(path, "wb") as raw, gzip.GzipFile(filename="", mode="wb", fileobj=raw, mtime=0) as packed:
        with io.TextIOWrapper(packed, encoding="utf-8", newline="\n") as f:
            yield f


def generate(workload_path, schedule_path, out_path):
    """Write the trace of a workload under a schedule to `out_path`. Nothing is written until both inputs passed."""
    workload = Workload(workload_path)
    schedule = Schedule(schedule_path, workload)
    encode = json.JSONEncoder(separators=(",", ":")).encode
    with _open_trace(out_path) as f:
        Run(workload, schedule, lambda line: f.write(encode(line) + "\n")).run()
