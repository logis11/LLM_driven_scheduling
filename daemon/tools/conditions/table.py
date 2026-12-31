"""The daemon's view of a workload file, and the snapshots made from it.

The view is the process table whole with the `focus` intervals, and nothing of the threads, the
programs or the children started mid-run (`docs/data-contracts.md` §4, "The two derived views").
`ground_truth` is read by `ground_truth_jobs` alone, for the ground-truth condition alone.

A snapshot is what the LLM and the rules are shown at a query point (§5): every listed process that
has started and has not ended, one line each, sorted by `pid`, and the process holding the focus.
"""

from dataclasses import dataclass

POLICIES = ("normal", "idle")
NICE_RANGE = (-20, 19)


class DaemonError(ValueError):
    """A refused invocation or an unusable input: the caller exits non-zero."""


@dataclass(frozen=True)
class Process:
    pid: int
    ppid: int | None
    name: str
    cmdline: str
    t_arrive: int
    t_depart: int | None = None
    nice: int | None = None        # the value the program sets on itself, where the table carries one
    policy: str | None = None

    def line(self) -> dict:
        """The process's line in a snapshot (§5, rule 2): the daemon's own values are never in it."""
        out = {"pid": self.pid, "ppid": self.ppid, "name": self.name, "cmdline": self.cmdline}
        if self.nice is not None:
            out["nice"] = self.nice
        if self.policy is not None:
            out["policy"] = self.policy
        return out


class Table:
    """The process table and the focus intervals of one workload file."""

    def __init__(self, doc):
        meta = doc.get("meta") or {}
        self.workload_id = meta.get("id") or doc.get("workload_id") or ""
        self.duration_us = meta.get("duration_us")
        self.processes: dict[int, Process] = {}
        for rec in doc.get("processes") or []:
            p = Process(pid=int(rec["pid"]), ppid=None if rec.get("ppid") is None else int(rec["ppid"]),
                        name=rec["name"], cmdline=rec["cmdline"], t_arrive=int(rec["t_arrive"]),
                        t_depart=None if rec.get("t_depart") is None else int(rec["t_depart"]),
                        nice=rec.get("nice"), policy=rec.get("policy"))
            if p.pid in self.processes:
                raise DaemonError(f"the process table names pid {p.pid} twice")
            if p.policy is not None and p.policy not in POLICIES:
                raise DaemonError(f"pid {p.pid}: policy {p.policy!r} is neither normal nor idle")
            self.processes[p.pid] = p
        if not self.processes:
            raise DaemonError("the workload file carries no process table")
        for p in self.processes.values():
            if p.ppid is not None and p.ppid not in self.processes:
                raise DaemonError(f"pid {p.pid}: its parent {p.ppid} is not in the process table")
        self.pids = sorted(self.processes)
        self.focus = sorted(({"pid": int(w["pid"]), "t_start": int(w["t_start"]), "t_end": int(w["t_end"])}
                             for w in doc.get("focus") or []), key=lambda w: w["t_start"])
        for w in self.focus:
            if w["pid"] not in self.processes:
                raise DaemonError(f"a focus interval names pid {w['pid']}, which is not in the process table")
        self.children: dict[int, list[int]] = {pid: [] for pid in self.pids}
        for pid in self.pids:
            ppid = self.processes[pid].ppid
            if ppid is not None:
                self.children[ppid].append(pid)

    # ------------------------------------------------------------ the tree

    def ancestors(self, pid) -> list[Process]:
        """The processes above `pid` in the chain of `ppid`, nearest first, up to the root."""
        out, ppid = [], self.processes[pid].ppid
        while ppid is not None:
            out.append(self.processes[ppid])
            ppid = self.processes[ppid].ppid
        return out

    def below(self, pid) -> list[int]:
        """Every listed process below `pid` in the chain of parents."""
        out, stack = [], list(self.children[pid])
        while stack:
            x = stack.pop()
            out.append(x)
            stack.extend(self.children[x])
        return sorted(out)

    def default(self, pid) -> tuple[int, str]:
        """The value a process would have had the daemon done nothing: the one its program sets on
        itself, else the one the nearest ancestor that set one carries, else nice 0 and the normal
        policy — nice and policy each on its own (`docs/data-contracts.md` §7, **Start**)."""
        chain = [self.processes[pid]] + self.ancestors(pid)
        nice = next((p.nice for p in chain if p.nice is not None), 0)
        policy = next((p.policy for p in chain if p.policy is not None), "normal")
        return nice, policy

    def sets_its_own(self, pid) -> bool:
        """The process's line, or the line of any of its ancestors, carries `nice` or `policy`."""
        return any(p.nice is not None or p.policy is not None
                   for p in [self.processes[pid]] + self.ancestors(pid))

    # ------------------------------------------------------- the snapshots

    def focus_at(self, t) -> int | None:
        for w in self.focus:
            if w["t_start"] <= t < w["t_end"]:
                return w["pid"]
        return None

    def fixed_times(self) -> list[int]:
        """The instants the file fixes at which the list or the focus can change: a start, a close
        by the user, a move of the focus."""
        times = set()
        for p in self.processes.values():
            times.add(p.t_arrive)
            if p.t_depart is not None:
                times.add(p.t_depart)
        for w in self.focus:
            times.update((w["t_start"], w["t_end"]))
        return sorted(times)

    def listed_at(self, t, ended=None) -> list[int]:
        """The listed processes that have started and have not ended at `t`, by `pid`. `ended` is
        {pid: the time it ended on its own}, read from the simulator's `process_end` lines."""
        ended = ended or {}
        out = []
        for pid in self.pids:
            p = self.processes[pid]
            if p.t_arrive > t:
                continue
            if p.t_depart is not None and p.t_depart <= t:
                continue
            if pid in ended and ended[pid] <= t:
                continue
            out.append(pid)
        return out

    def snapshot(self, t, ended=None) -> dict:
        return {"t_us": t, "processes": [self.processes[pid].line() for pid in self.listed_at(t, ended)],
                "focus": self.focus_at(t)}


def ground_truth_jobs(doc) -> list[dict]:
    """Each job's first process and its label. Read for the ground-truth condition, and by no other."""
    return [{"pid": int(g["pid"]), "entry": g["entry"], "label": g["label"]} for g in doc.get("ground_truth") or []]
