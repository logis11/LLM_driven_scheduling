"""Threads matched across repeats (changelog D1).

A thread's key is (process kind, process rank, comm, thread rank): the kind is `read.process_kind`'s under the entry's
rule (D12); processes of
one kind are ranked by their CPU, the busiest first, ties by pid; inside a process, threads of one comm are ranked
the same way, ties by tid. The CPU ranked is the repeat's over every phase read, so a thread keeps one key across
the phases of its repeat. A process the snapshots never see, an operation's (D20), is ranked among those of its
own operation, after the kind's other processes: the k-th busiest of each operation takes one rank, so a thread of
it keeps one key in every operation that replays it.

`first`: a comm whose process ranks ahead of its kind whatever its CPU, for an entry whose recordings differ in which
process is the busiest.
"""

import collections


def keys(phases, first=None):
    """phases: [read.read_phase(...) of one repeat] -> tid -> key, pid -> (kind, rank)."""
    cpu_t, pid_of, comm_of = collections.Counter(), {}, {}
    procs = {}
    for ph in phases:
        procs.update(ph["procs"])
        for tid, th in ph["threads"].items():
            cpu_t[tid] += sum(s["cpu"] for s in th["stretches"])
            pid_of[tid], comm_of[tid] = th["pid"], th["comm"]
    cpu_p = collections.Counter()
    for tid, c in cpu_t.items():
        cpu_p[pid_of[tid]] += c
    ahead = {pid_of[tid] for tid, comm in comm_of.items() if first is not None and comm == first}
    by_kind = collections.defaultdict(list)
    for pid, info in procs.items():
        by_kind[info["kind"]].append(pid)
    prank = {}
    for kind, pids in by_kind.items():
        lasting = [p for p in pids if procs[p].get("op") is None]
        for i, pid in enumerate(sorted(lasting, key=lambda p: (p not in ahead, -cpu_p[p], p))):
            prank[pid] = (kind, i)
        per_op = collections.defaultdict(list)
        for p in pids:
            if procs[p].get("op") is not None:
                per_op[procs[p]["op"]].append(p)
        for op_pids in per_op.values():
            for i, pid in enumerate(sorted(op_pids, key=lambda p: (-cpu_p[p], p))):
                prank[pid] = (kind, len(lasting) + i)
    groups = collections.defaultdict(list)
    for tid in cpu_t:
        groups[(pid_of[tid], comm_of[tid])].append(tid)
    tkey = {}
    for (pid, comm), tids in groups.items():
        kind, pr = prank.get(pid, ("?", pid))
        for i, tid in enumerate(sorted(tids, key=lambda t: (-cpu_t[t], t))):
            tkey[tid] = (kind, pr, comm, i)
    return tkey, prank
