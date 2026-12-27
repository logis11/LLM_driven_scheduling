#!/usr/bin/env python3
"""The desktop record folded into what the compiler reads: dataset/desktop.yaml (sub-task 14.7;
_dev/docs/spec/jioh/task-14.5-to-14.8-the-datasets-material.md, decisions 3, 5, 8, 9, 18, 19).

Usage: desktop_fold_in.py [--check] [--repo ROOT]
  --check   re-fold and fail if dataset/desktop.yaml would change (writes nothing)

Reads dataset/desktop-map.yaml and the desktop records it names (sub-task 14.5). Writes, for the compiler:

  session   every user-space process of the session with nothing opened, as the record holds it: pid, parent,
            name, command line uncut, nice value and policy (decision 8). A process with no command line — a kernel
            thread — is not listed; nor is the recorder's SSH daemon or any process under it (the record's README).
  measured  for each session entry of the library, the session process it carries the wakes of.
  programs  for each entry that replays its recorded processes, each process's name, command line, nice value,
            policy, its parent among them, and where its line comes from (decision 5); the first process's parent,
            a session process (decision 3).
  tables    for each entry compiled from tables whose process is another entry's child, the same.
  jobs      for each job of the lists, its first process, and the processes of its start between that process and
            the first ancestor that is a session process or an application's first process (decision 3).

A record's process is a session process when its name and command line are a session process's.
"""

import argparse
import json
import pathlib
import sys

import yaml

HEADER = """\
# dataset/desktop.yaml — written by dataset/tools/desktop_fold_in.py from dataset/desktop-map.yaml and the desktop
# records it names; do not edit. Read by the workload compiler (dataset/tools/wlc/process_table.py).
"""

RECORDER = "sshd"   # the recorder's SSH daemon: every record is read over SSH, and it and its descendants are left out


def load_record(records, name):
    path = records / f"{name}.json"
    data = json.loads(path.read_text())
    return {p["pid"]: p for p in data["processes"]}


def cmdline(proc):
    return " ".join(proc["argv"])


def values(proc):
    return {"nice": proc["nice"], "policy": proc["policy"]}


def session_processes(procs):
    """The session's listed processes: a command line, and not the recorder's."""
    def recorder(pid):
        while pid in procs:
            if procs[pid]["name"] == RECORDER:
                return True
            pid = procs[pid]["ppid"]
        return False
    out = []
    for pid in sorted(procs):
        p = procs[pid]
        if p.get("kernel_thread") or not p["argv"] or recorder(pid):
            continue
        out.append({"pid": pid, "ppid": p["ppid"] or None, "name": p["name"], "cmdline": cmdline(p), **values(p)})
    for p in out:
        if p["ppid"] is not None and p["ppid"] not in {q["pid"] for q in out}:
            raise SystemExit(f"session process {p['pid']} {p['name']}: its parent {p['ppid']} is not listed")
    return out


def session_index(session):
    index = {}
    for p in session:
        key = (p["name"], p["cmdline"])
        if key in index:
            raise SystemExit(f"two session processes are {key}")
        index[key] = p["pid"]
    return index


def as_session(index, proc, where):
    pid = index.get((proc["name"], cmdline(proc)))
    if pid is None:
        raise SystemExit(f"{where}: {proc['pid']} {proc['name']} {cmdline(proc)!r} is no session process")
    return pid


def fold_program(records, index, entry, spec):
    procs = load_record(records, spec["record"])
    out, root = {}, None
    for key, m in spec["processes"].items():
        if "desktop" in m:
            p = procs[m["desktop"]]
            rec = {"name": p["name"], "cmdline": cmdline(p), **values(p),
                   "from": f"desktop {spec['record']} pid {m['desktop']}"}
        else:
            rec = {"name": None, "cmdline": m["cmdline"], "nice": 0, "policy": "normal",
                   "from": f"measurement {m['census']}"}
        if m.get("outside"):
            rec["parent_session"] = as_session(index, procs[procs[m["desktop"]]["ppid"]], f"{entry} {key}")
        elif "parent" in m:
            if m["parent"] not in spec["processes"]:
                raise SystemExit(f"{entry} {key}: parent {m['parent']} is not one of the entry's processes")
            rec["parent"] = m["parent"]
        else:
            if root is not None:
                raise SystemExit(f"{entry}: two first processes, {root} and {key}")
            root = key
        out[key] = rec
    if root is None:
        raise SystemExit(f"{entry}: no first process")
    first = spec["processes"][root]
    if "desktop" in first:
        parent = procs[procs[first["desktop"]]["ppid"]]
    else:   # no counterpart: the record's process the map names as the one the dock starts it under
        parent = procs[first["under"]]
    if spec.get("terminal") not in (None, *out):
        raise SystemExit(f"{entry}: the built-in terminal's host {spec['terminal']} is not one of the entry's processes")
    return {"root": root, "parent_session": as_session(index, parent, entry), "processes": out,
            **({"terminal": spec["terminal"]} if spec.get("terminal") else {})}   # the shell's parent (14.8)


def fold_job(records, index, roots, job, spec):
    procs = load_record(records, spec["record"])
    first = procs[spec["first"]]
    rec = {"record": spec["record"], "first": {"name": first["name"], "cmdline": cmdline(first), **values(first)}}
    if (first["name"], cmdline(first)) in index:   # the job's process is a session process (Tracker's miner)
        rec["first"]["session"] = index[(first["name"], cmdline(first))]
        return rec
    chain, pid = [], first["ppid"]
    while True:
        p = procs[pid]
        key = (p["name"], cmdline(p))
        if key in index:
            rec["anchor"] = {"session": index[key]}
            break
        if key in roots:
            rec["anchor"] = {"entry": roots[key][0], "process": roots[key][1]}
            break
        chain.append({"name": p["name"], "cmdline": cmdline(p), **values(p)})
        pid = p["ppid"]
    rec["chain"] = chain[::-1]
    return rec


def fold(root):
    dataset = root / "dataset"
    spec = yaml.safe_load((dataset / "desktop-map.yaml").read_text())
    records = root / spec["records"]
    session = session_processes(load_record(records, spec["session"]["record"]))
    index = session_index(session)
    pids = {p["pid"] for p in session}
    for entry, pid in spec["session"]["measured"].items():
        if pid not in pids:
            raise SystemExit(f"session entry {entry}: {pid} is no session process")
    programs = {entry: fold_program(records, index, entry, s) for entry, s in spec["programs"].items()}
    roots = {}
    for entry, prog in programs.items():   # an application's first process, as a typed job's start reaches it
        p = prog["processes"][prog["root"]]
        if p["name"] is not None:
            roots.setdefault((p["name"], p["cmdline"]), (entry, prog["root"]))
    tables = {}
    for entry, s in (spec.get("tables") or {}).items():
        p = load_record(records, s["record"])[s["desktop"]]
        tables[entry] = {"name": p["name"], "cmdline": cmdline(p), **values(p),
                         "from": f"desktop {s['record']} pid {s['desktop']}",
                         "parent_entry": s["parent_entry"], "parent": s["parent"]}
        if s["parent"] not in programs[s["parent_entry"]]["processes"]:
            raise SystemExit(f"{entry}: {s['parent_entry']} has no process {s['parent']}")
    jobs = {job: fold_job(records, index, roots, job, s) for job, s in spec["jobs"].items()}
    return {"session": {"record": spec["session"]["record"], "processes": session},
            "measured": spec["session"]["measured"], "programs": programs, "tables": tables, "jobs": jobs}


def render(doc):
    return HEADER + yaml.safe_dump(doc, sort_keys=False, allow_unicode=True, width=10_000)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--repo", default=None)
    args = parser.parse_args()
    root = (pathlib.Path(args.repo).resolve() if args.repo
            else pathlib.Path(__file__).resolve().parents[2])
    text = render(fold(root))
    out = root / "dataset" / "desktop.yaml"
    if args.check:
        if not out.exists() or out.read_text() != text:
            print("dataset/desktop.yaml drift: re-fold with dataset/tools/desktop_fold_in.py", file=sys.stderr)
            return 1
        print("desktop.yaml verified")
        return 0
    out.write_text(text)
    print(f"wrote dataset/desktop.yaml ({len(text.splitlines())} lines)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
