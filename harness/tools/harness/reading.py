"""The reading: what an LLM's answers did with each labelled work, and what the daemon's record says of a run.

The measure of the reading sets an answer against the labels (metrics doc §8). For each answer that
could be read, and each labelled job and the application in front that its snapshot holds, it records
whether the answer lowered the work, left it or raised it against its default, and where the snapshot
holds work of both kinds, whether every job that can be put off stands below every waited-for work.
An answer that was not applied is counted: the reading is the answer, not its effect.

The answers are in the store of answers (data-contracts §11), one JSON line each under the key the
daemon's record names (§8). The snapshot an answer was asked on is read from the prompt the store
keeps with it.
"""

import json
import re
from typing import Dict, List, Optional

from . import index as idx
from . import primitives

NICE = (-20, 19)
_LINE = re.compile(r"^\s*(\d+) ")
LOWERED, LEFT, RAISED, PART = "lowered", "left", "raised", "lowered in part"
_STORES: Dict[str, tuple] = {}             # a store's path → (its size when read, {key: row})


class StoreError(ValueError):
    """The store of answers does not hold what the daemon's record names."""


def _store(path) -> dict:
    """{key: (the answer's text, the pids of its snapshot)} of a store, read again when it has grown."""
    import os
    size = os.path.getsize(path)
    cached = _STORES.get(str(path))
    if cached is not None and cached[0] == size:
        return cached[1]
    rows = {}
    with open(path, encoding="utf-8") as f:
        for line in f:
            if line.strip():
                row = json.loads(line)
                rows[row["key"]] = (row.get("answer"), snapshot_pids(row["prompt"]))
    _STORES[str(path)] = (size, rows)
    return rows


def snapshot_pids(prompt) -> List[int]:
    """The processes of the snapshot a prompt shows: one line a process, its `pid` first
    (`docs/daemon/llm-conditions.md` §2)."""
    out = []
    for line in prompt.split("\n"):
        if line.startswith("Focus:"):
            break
        m = _LINE.match(line)
        if m:
            out.append(int(m.group(1)))
    return out


def said(condition, text, pids) -> Optional[dict]:
    """What a readable answer says, as the daemon's check leaves it (`docs/daemon/llm-conditions.md` §6):
    {pid: nice} under `llm_nice`, a nice value outside the range brought to its end; {pid: "idle"} under
    `llm_two_answers`. An element that is not an integer or names a `pid` not of the snapshot is left
    out, and of one `pid` named twice the later stands. None where the answer cannot be read."""
    if text is None:
        return None
    try:
        answer = json.loads(text)
    except (TypeError, json.JSONDecodeError):
        return None
    name = "nice" if condition == "llm_nice" else "can_give_way"
    if not isinstance(answer, dict) or not isinstance(answer.get(name), list):
        return None
    pids, out = set(pids), {}

    def whole(x):
        return isinstance(x, int) and not isinstance(x, bool)

    for item in answer[name]:
        if condition == "llm_nice":
            pid, nice = (item.get("pid"), item.get("nice")) if isinstance(item, dict) else (None, None)
            if whole(pid) and pid in pids and whole(nice):
                out[pid] = min(max(nice, NICE[0]), NICE[1])
        elif whole(item) and item in pids:
            out[item] = "idle"
    return out


def default(processes, pid) -> tuple:
    """(nice, policy) a process would have had the daemon done nothing: what its program sets on
    itself, else what its nearest ancestor that set one carries, else nice 0 and the normal policy —
    each on its own (data-contracts §7, **Start**)."""
    nice = policy = None
    while pid is not None and (nice is None or policy is None):
        p = processes[pid]
        nice = p.get("nice") if nice is None else nice
        policy = p.get("policy") if policy is None else policy
        pid = p.get("ppid")
    return (0 if nice is None else nice), (policy or "normal")


def _below(processes, pid) -> List[int]:
    children: Dict[int, list] = {}
    for p in processes.values():
        if p.get("ppid") is not None:
            children.setdefault(p["ppid"], []).append(p["pid"])
    out, stack = [], list(children.get(pid, []))
    while stack:
        x = stack.pop()
        out.append(x)
        stack.extend(children.get(x, []))
    return sorted(out)


def work_pids(info, record) -> Dict[str, List[int]]:
    """The processes a work is judged by: a job's first process and the listed processes below it, and
    the processes of an application's threads — in both, those that carry a thread (metrics doc §8)."""
    carrying = set(info.thread_pids)
    out = {}
    for work in record.works:
        if work.what == "job":
            first = primitives.job_pid(info, work)
            out[work.key] = [p for p in (first, *_below(info.processes, first)) if p in carrying]
    for key, pids in info.app_pids.items():
        out[key] = list(pids)
    return out


def _standing(processes, condition, answer, pid):
    """A process's value under an answer, as a rank: greater is weaker. The idle policy is weaker than
    any nice value."""
    nice, policy = default(processes, pid)
    if condition == "llm_nice":
        nice = answer.get(pid, nice)
    elif pid in answer:
        policy = "idle"
    return (1, 0) if policy == "idle" else (0, nice)


def _side(processes, condition, answer, pids) -> str:
    sides = set()
    for pid in pids:
        nice, policy = default(processes, pid)
        was = (1, 0) if policy == "idle" else (0, nice)
        now = _standing(processes, condition, answer, pid)
        sides.add(LOWERED if now > was else RAISED if now < was else LEFT)
    if sides == {LOWERED}:
        return LOWERED
    if LOWERED in sides:
        return PART
    return RAISED if sides == {RAISED} else LEFT if sides == {LEFT} else "raised in part"


def read(info, record, daemon_record, condition, store_path) -> List[dict]:
    """One row for each answer of a run that could be read: its query point, each labelled work of its
    snapshot with the side the answer put it on, whether every job that can be put off stands below
    every waited-for work, and how many processes with no label it moved."""
    rows = _store(store_path)
    pids_of = work_pids(info, record)
    labelled = {p for pids in pids_of.values() for p in pids}
    out = []
    for query in daemon_record["queries"]:
        if query["key"] not in rows:
            raise StoreError(f"{store_path}: no answer under the key {query['key']} the record names")
        text, shown = rows[query["key"]]
        answer = said(condition, text, shown)
        if answer is None:
            continue
        shown = set(shown)
        works, put_off, waited = {}, [], []
        for work in record.works:
            present = [p for p in pids_of.get(work.key, []) if p in shown]
            if not present:
                continue
            ranks = [_standing(info.processes, condition, answer, p) for p in present]
            works[work.key] = _side(info.processes, condition, answer, present)
            (put_off if work.label == idx.PUT_OFF else waited).append(ranks)
        row = {"t_us": query["t_us"], "applied": query.get("entry") is not None, "works": works,
               "moved_unlabelled": sum(1 for p in answer if p not in labelled)}
        if put_off and waited:      # every process of every job that can be put off, weaker than every waited-for one
            row["put_off_below_waited"] = min(r for ranks in put_off for r in ranks) > max(r for ranks in waited for r in ranks)
        out.append(row)
    return out


def record_summary(daemon_record) -> dict:
    """What the harness reads of the daemon's record of an LLM run (data-contracts §8): how many
    questions were asked, how long the answers took, how many could not be read, how many values were
    brought into range or left out, and why a question made no entry."""
    queries = daemon_record["queries"]
    took = sorted(q["took_us"] for q in queries)
    why: Dict[str, int] = {}
    faults: Dict[str, int] = {}
    for q in queries:
        if q.get("entry") is None:
            why[q.get("why", "")] = why.get(q.get("why", ""), 0) + 1
        for f in q.get("faults", []):
            faults[f["fault"]] = faults.get(f["fault"], 0) + 1
    out = {"questions": len(queries), "entries": sum(1 for q in queries if q.get("entry") is not None),
           "unread": why.get("the answer could not be read", 0), "no_entry": why, "faults": faults,
           "query_times_us": [q["t_us"] for q in queries]}
    if took:
        out["took_us"] = {"least": took[0], "median": primitives.percentile(took, 50), "greatest": took[-1]}
    return out
