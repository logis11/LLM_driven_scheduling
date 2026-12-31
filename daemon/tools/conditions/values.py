"""The values every listed process holds as the schedule is written, and the schedule itself.

The daemon keeps, per process, the nice value and the policy the simulator will hold for it
(`docs/data-contracts.md` §7): a process starts with what its record carries, a field its record does
not carry taken from its parent as the parent stands at that instant; an entry changes the fields it
gives and no other. An entry holds only what changes, so the daemon has to know what stands.

A process that starts at an entry's time has started, with its starting values, when the entry
applies (§7, **Order**).
"""

from .table import NICE_RANGE, POLICIES, DaemonError, Table

# The run's two settings, written at the top of every schedule (§7, **The run's settings**):
# Linux v7.0's base slice at one CPU, and the cost of one context switch measured on the dataset's
# machine, rounded to a whole microsecond.
BASE_SLICE_US = 700
CONTEXT_SWITCH_US = 2


class Values:
    """{pid: [nice, policy]} for every process that has started, kept in step with the entries."""

    def __init__(self, table: Table):
        self.table = table
        self.now: dict[int, list] = {}
        self._starts = sorted(table.pids, key=lambda pid: (table.processes[pid].t_arrive, pid))
        self._next = 0

    def start_through(self, t):
        """Give every process that starts at or before `t` its starting values, a parent before its
        child: a `pid` is given in the order of start, a parent before its child (§4)."""
        while self._next < len(self._starts):
            pid = self._starts[self._next]
            p = self.table.processes[pid]
            if p.t_arrive > t:
                break
            parent = self.now.get(p.ppid, [0, "normal"]) if p.ppid is not None else [0, "normal"]
            self.now[pid] = [parent[0] if p.nice is None else p.nice,
                             parent[1] if p.policy is None else p.policy]
            self._next += 1

    def element(self, pid, nice=None, policy=None) -> dict | None:
        """The element that brings `pid` to the values given — the fields that change, and no other —
        applied here as the simulator will apply it. None where nothing changes."""
        if nice is not None and not (isinstance(nice, int) and NICE_RANGE[0] <= nice <= NICE_RANGE[1]):
            raise DaemonError(f"pid {pid}: nice {nice!r} is not an integer from -20 to 19")
        if policy is not None and policy not in POLICIES:
            raise DaemonError(f"pid {pid}: policy {policy!r} is neither normal nor idle")
        cur, out = self.now[pid], {"pid": pid}
        if nice is not None and nice != cur[0]:
            out["nice"], cur[0] = nice, nice
        if policy is not None and policy != cur[1]:
            out["policy"], cur[1] = policy, policy
        return out if len(out) > 1 else None


def new_schedule(workload_id, condition) -> dict:
    return {"workload_id": workload_id, "condition": condition,
            "base_slice_us": BASE_SLICE_US, "context_switch_us": CONTEXT_SWITCH_US, "schedule": []}
