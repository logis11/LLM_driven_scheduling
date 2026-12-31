"""The process table (docs/data-contracts.md §4; sub-task 14.7, _dev/docs/spec/jioh/task-14.5-to-14.8-the-datasets-material.md,
decisions 3, 5, 8, 9, 15, 17, 18, 19).

The compiler hands this module, for each task instance of a timeline, the processes its compile lists in their
recorded form — `{id, name, parent?|t_arrive?}`, `id` `<iid>:<kind>#<rank>[/<n>]` for a replayed entry, the instance's
id for an entry compiled from tables — and this module returns the file's `processes`, the `pid` of each recorded
process, the `pid` each thread names, the `focus` pid and the jobs' labels.

- **The session.** Every user-space process of the session with nothing opened (dataset/desktop.yaml `session`), each a
  listed process from the file's start under the `pid` the desktop record shows (decisions 8, 18). A session entry's
  task (`compositor-shell`, `audio-server`, `service-manager`, `message-bus`) is the session process whose wakes it
  carries (`measured`).
- **An application.** Each process its compile lists as an entry — not as a child (§4, "an entry as a listed process,
  a child as a child started mid-run") — is a listed process: its name, command line and values from
  dataset/desktop.yaml `programs` (decision 5), its parent among the application's processes by the measurement's
  tree (decision 3), the first process's parent the session process the dock starts it under.
- **A job.** The task names its entry of dataset/lists.yaml (`entry`). Its first process takes the entry's desktop
  record: its name, command line and values (`jobs`); its ancestors between it and the session, or the editor's first
  process for a job typed in an editor's built-in terminal, are its start's processes, each a listed process with no
  thread (decisions 3, 9). Of a start typed in a terminal or an editor's built-in terminal, the terminal's host and its
  shell are open from the file's start, an editor's closing with the editor; the processes past the shell — the two
  `sudo` of a typed upgrade — are the command's own and start with the job, as a mechanism's processes do, with no
  close of their own. Two jobs typed in one application
  have a shell each under its one terminal host, as the desktop record of two shows (14.9 spec, decision 17). A job
  that is the second part of one start (`after`) hangs under the first part's processes, its own ancestors past them
  starting with it. A job run by its window's own process (Déjà Dup's button) has that process from the file's start. A job whose first process is a session process (Tracker's miner) is that
  process, started with the job.
- **A child started mid-run** — a process the compile lists as a child, and a spawn table's entries — is not listed.
  Each of its threads names its nearest listed ancestor (§4, §7).
- **pid.** The session's processes keep the record's; every other process is numbered from the session's greatest
  plus one, in the order of start within the file, a parent before its child (decision 18); processes that start at
  one instant in the timeline's order of tasks, each task's parent first.
- **Values.** A process's `nice` and `policy` are written where they differ from its parent's (decision 19). A policy
  other than `normal` and `idle` is carried as `normal`.
- **The label.** Each job's label follows from its entry's start (docs/workload/ground-truth-criteria.md §3): a start by
  the user's action is waited for, one by a mechanism can be put off (decision 17).
"""

import functools
import pathlib
import re

import yaml

DATASET = pathlib.Path(__file__).resolve().parents[2]
SESSION_ENTRIES = ("compositor-shell", "audio-server", "service-manager", "message-bus")
POLICIES = ("normal", "idle")
LABEL = {"user": "waited for", "mechanism": "can be put off"}
TYPED = ("terminal", "editor")
SHELL_DEPTH = 2   # a typed start's ancestors begin with the terminal's host and its shell (dataset/desktop.yaml `jobs`)
HOST = {"editor": "code-editor", "kdenlive": "video-editor"}   # the application whose window a start's action takes place in


@functools.lru_cache(maxsize=4)
def load_desktop(path=None):
    return yaml.safe_load(pathlib.Path(path or DATASET / "desktop.yaml").read_text())


@functools.lru_cache(maxsize=4)
def load_lists(path=None):
    doc = yaml.safe_load(pathlib.Path(path or DATASET / "lists.yaml").read_text())
    out = {}
    for kind in ("applications", "jobs"):
        for e in doc[kind]:
            out[e["id"]] = {**e, "kind": kind}
    return out


def entry_of(lists, task):
    """The task's entry of the lists, checked against its library entry; None for a session entry's task."""
    if task["archetype"] in SESSION_ENTRIES:
        if task.get("entry") is not None:
            raise ValueError(f"task {task['id']!r}: a session entry's task names no entry of the lists")
        return None
    name = task.get("entry")
    if name is None:
        raise ValueError(f"task {task['id']!r}: names no entry of dataset/lists.yaml")
    e = lists.get(name)
    if e is None:
        raise ValueError(f"task {task['id']!r}: {name!r} is no entry of dataset/lists.yaml")
    if task["archetype"] not in e["library"]:
        raise ValueError(f"task {task['id']!r}: {task['archetype']!r} is not in entry {name!r}'s library {e['library']}")
    program = (task.get("bind") or {}).get("program")
    if "bind_program" in e and program != e["bind_program"]:
        raise ValueError(f"task {task['id']!r}: binds program {program!r}, entry {name!r} {e['bind_program']!r}")
    return e


def _key(pid_str, iid):
    """`<iid>:<kind>#<rank>[/<n>]` -> `<kind>#<rank>`."""
    return re.sub(r"/\d+$", "", pid_str[len(iid) + 1:])


class _Proc:
    __slots__ = ("ref", "parent", "name", "cmdline", "nice", "policy", "t_arrive", "t_depart", "pid", "order")

    def __init__(self, ref, parent, rec, t_arrive, t_depart, order):
        self.ref, self.parent = ref, parent
        self.name, self.cmdline = rec["name"], rec["cmdline"]
        self.nice = int(rec["nice"])
        self.policy = rec["policy"] if rec["policy"] in POLICIES else "normal"
        self.t_arrive, self.t_depart, self.order = t_arrive, t_depart, order
        self.pid = None


def build(timeline, instances, desktop=None, lists=None):
    """`instances`: [(task, iid, processes)], `processes` the instance's recorded processes as the compile lists them.
    Returns (processes, {recorded id: pid} for every listed and every child process, {pid: t_arrive}, ground_truth,
    {job's task id: the pid of the window it was started in, an application's archetype where that is the window})."""
    desktop = desktop or load_desktop()
    lists = lists or load_lists()
    session = {p["pid"]: p for p in desktop["session"]["processes"]}
    procs, by_ref, order = [], {}, [0]
    ref_pid = {}          # recorded id -> listed _Proc, or ("child", recorded id of the listed process it is under)
    gt = []

    def add(ref, parent, rec, t_arrive, t_depart=None):
        order[0] += 1
        p = _Proc(ref, parent, rec, t_arrive, t_depart, order[0])
        procs.append(p)
        if ref is not None:
            by_ref[ref] = p
        return p

    # the session, from the file's start
    for s in sorted(session.values(), key=lambda s: s["pid"]):
        p = add(("session", s["pid"]), None, s, 0)
        p.pid = s["pid"]
    for s in session.values():
        if s["ppid"] is not None:
            by_ref[("session", s["pid"])].parent = by_ref[("session", s["ppid"])]

    def session_proc(pid):
        return by_ref[("session", pid)]

    hosts, chains, windows = {}, {}, {}   # a terminal's host by its parent; a job's ancestors and first process; its window
    apps = {}   # archetype -> [(task, iid, {key: _Proc})] — for an editor's start and the hidden tabs' parent
    deferred = []
    for task, iid, recorded in instances:
        entry = entry_of(lists, task)
        arch = task["archetype"]
        if arch in SESSION_ENTRIES:
            s = session_proc(desktop["measured"][arch])
            for r in recorded or [{"id": iid}]:
                ref_pid[r["id"]] = s
            continue
        if entry["kind"] == "applications" and arch in desktop["programs"]:
            prog = desktop["programs"][arch]
            mine = {}
            # compiled from its tables (no recorded processes): one task, the program's first process
            listed = [r for r in recorded if "parent" not in r] or [{"id": f"{iid}:{prog['root']}", "name": arch}]
            keys = {_key(r["id"], iid): r for r in listed}
            for r in listed:
                key = _key(r["id"], iid)
                m = prog["processes"].get(key)
                if m is None:
                    raise ValueError(f"{iid}: recorded process {key!r} of {arch} is not in dataset/desktop-map.yaml")
            for r in sorted(listed, key=lambda r: _depth(prog, _key(r["id"], iid))):
                key = _key(r["id"], iid)
                m = prog["processes"][key]
                rec = {**m, "name": m["name"] or r["name"]}
                if "parent_session" in m:
                    parent = session_proc(m["parent_session"])
                else:
                    pk = m.get("parent")
                    while pk is not None and pk not in keys:   # a parent the file does not list: its nearest that is
                        pk = prog["processes"][pk].get("parent")
                    parent = mine[pk] if pk is not None else session_proc(prog["parent_session"])
                t_arrive = r.get("t_arrive", task["arrive"])
                t_depart = None if "t_arrive" in r else task["depart"]
                p = add(("rec", r["id"]), parent, rec, t_arrive, t_depart)
                ref_pid[r["id"]] = p
                mine.setdefault(key, p)
            for r in recorded:
                if "parent" in r:
                    ref_pid[r["id"]] = ("child", r["parent"])
            if not recorded:
                ref_pid[iid] = mine[prog["root"]]
            apps.setdefault(arch, []).append((task, iid, mine))
            continue
        deferred.append((task, iid, recorded, entry))

    for task, iid, recorded, entry in deferred:
        arch = task["archetype"]
        if entry["kind"] == "applications":   # an application compiled from tables: the hidden tabs' renderers
            t = desktop["tables"].get(arch)
            if t is None:
                raise ValueError(f"{iid}: {arch} has no process in dataset/desktop-map.yaml's tables")
            owners = apps.get(t["parent_entry"]) or []
            if len(owners) != 1:
                raise ValueError(f"{iid}: {arch}'s parent is {t['parent_entry']}'s, which the file holds "
                                 f"{len(owners)} times")
            parent = owners[0][2].get(t["parent"])
            if parent is None:
                raise ValueError(f"{iid}: {t['parent_entry']} lists no {t['parent']} in this file")
            p = add(("rec", iid), parent, t, task["arrive"], task["depart"])
            ref_pid[iid] = p
            continue
        job = desktop["jobs"][entry["id"]]
        start = entry["start"]
        if "session" in job["first"]:
            first = session_proc(job["first"]["session"])
            first.t_arrive = task["arrive"]
        else:
            if "anchor" not in job:
                raise ValueError(f"{iid}: entry {entry['id']!r} has no start in dataset/desktop.yaml")
            anchor, chain = job["anchor"], job["chain"]
            if "session" in anchor:
                parent = session_proc(anchor["session"])
            else:
                # the editor by any of its application's library entries (14.8: VS Code while a build prints)
                own = next(e["library"] for e in lists.values()
                           if e["kind"] == "applications" and anchor["entry"] in e["library"])
                owners = [(a, o) for a in own for o in apps.get(a) or ()]
                if len(owners) != 1:
                    raise ValueError(f"{iid}: typed in {anchor['entry']}'s built-in terminal, which the file holds "
                                     f"{len(owners)} times")
                (arch_e, owner), = owners
                parent = owner[2][anchor["process"]]
                host = desktop["programs"][arch_e].get("terminal")
                if host is not None:   # an entry that replays the terminal's host lists it: the start's first process
                    parent, chain = owner[2][host], chain[1:]
            typed = start.get("where") in TYPED
            t_start = 0 if typed else task["arrive"]
            t_end = parent.t_depart if "entry" in anchor else None   # an editor's terminal closes with the editor
            line = [] if len(chain) == len(job["chain"]) else [parent]
            if typed and chain and not line:
                host = hosts.get(id(parent))
                if host is None:
                    host = hosts[id(parent)] = add(None, parent, chain[0], t_start, t_end)
                line, parent, chain = [host], host, chain[1:]
            if task.get("after") is not None:   # one start's second part: under the first part's processes
                line = chains[task["after"]]
                names = [c["name"] for c in job["chain"]]
                if names[:len(line)] != [p.name for p in line]:
                    raise ValueError(f"{iid}: its ancestors {names} do not begin with {task['after']}'s "
                                     f"{[p.name for p in line]}")
                parent, chain, t_start = line[-1], job["chain"][len(line):], task["arrive"]
            for c in chain:
                # past the host and its shell a typed start's processes are the command's own: they start with the job.
                # A second part's are the first part's children, started with it: none carries a close of its own
                own = typed and task.get("after") is None and len(line) >= SHELL_DEPTH
                closes = None if own or task.get("after") is not None else t_end
                parent = add(None, parent, c, task["arrive"] if own else t_start, closes)
                line = line + [parent]
            window = start.get("where") == "window"
            first = add(("rec", iid), parent, job["first"], 0 if window else task["arrive"])
            chains[iid] = line + [first]
            if typed:
                windows[iid] = line[0] if start["where"] == "terminal" else anchor["entry"]
            elif window:
                windows[iid] = first
            elif start["by"] == "user":
                windows[iid] = HOST[start["where"]]
        roots = [r for r in recorded if "parent" not in r] if recorded else []
        if len(roots) > 1:
            raise ValueError(f"{iid}: a job of {len(roots)} first processes")
        for r in roots or [{"id": iid}]:
            ref_pid[r["id"]] = first
        ref_pid.setdefault(iid, first)
        for r in recorded or ():
            if "parent" in r:
                ref_pid[r["id"]] = ("child", r["parent"])
        gt.append((first, entry["id"], LABEL[start["by"]]))

    # pid: the session's kept; the rest from the session's greatest plus one, by start, a parent before its child
    nxt = max(session) + 1
    for p in procs:
        if p.parent is not None and p.t_arrive < p.parent.t_arrive:
            raise ValueError(f"{timeline.id}: process {p.name} starts at {p.t_arrive} µs before its parent "
                             f"{p.parent.name} at {p.parent.t_arrive} µs")
    for p in sorted((p for p in procs if p.pid is None), key=lambda p: (p.t_arrive, p.order)):
        p.pid = nxt
        nxt += 1

    def pid_of(ref):
        v = ref_pid[ref]
        while isinstance(v, tuple):
            v = ref_pid[v[1]]
        return v.pid
    pids = {ref: pid_of(ref) for ref in ref_pid}

    table = []
    for p in sorted(procs, key=lambda p: p.pid):
        rec = {"pid": p.pid, "ppid": p.parent.pid if p.parent else None, "name": p.name, "cmdline": p.cmdline,
               "t_arrive": p.t_arrive}
        base_nice, base_policy = (p.parent.nice, p.parent.policy) if p.parent else (0, "normal")
        if p.nice != base_nice:
            rec["nice"] = p.nice
        if p.policy != base_policy:
            rec["policy"] = p.policy
        if p.t_depart is not None:
            rec["t_depart"] = p.t_depart
        table.append(rec)
    ground_truth = [{"pid": p.pid, "entry": e, "label": lab} for p, e, lab in sorted(gt, key=lambda g: g[0].pid)]
    starts = {p.pid: p.t_arrive for p in procs}
    return table, pids, starts, ground_truth, {j: w if isinstance(w, str) else w.pid for j, w in windows.items()}


def _depth(prog, key):
    d = 0
    while key is not None:
        key = prog["processes"][key].get("parent")
        d += 1
    return d

