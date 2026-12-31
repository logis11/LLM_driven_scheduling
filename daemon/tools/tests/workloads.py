"""A small workload file written by hand for the daemon's tests: the process table and the focus
intervals in the form `docs/data-contracts.md` §4 fixes, the ids and command lines made up."""

S = 1_000_000
END = 600 * S

VSCODE_SHELL = ("/usr/bin/bash --init-file "
                "/usr/share/code/resources/app/out/vs/workbench/contrib/terminal/common/scripts/shellIntegration-bash.sh")


def desk() -> dict:
    """A desktop with VS Code in front, a terminal, a build typed at 2 s in the terminal, and an
    unattended upgrade a timer's unit starts at 5 s under two wrapping shells."""
    processes = [
        {"pid": 1, "ppid": None, "name": "systemd", "cmdline": "/sbin/init splash", "t_arrive": 0},
        {"pid": 300, "ppid": 1, "name": "cupsd", "cmdline": "/usr/sbin/cupsd -l", "t_arrive": 0},
        {"pid": 310, "ppid": 1, "name": "systemd-journal", "cmdline": "/usr/lib/systemd/systemd-journald",
         "t_arrive": 0, "nice": -1},
        {"pid": 900, "ppid": 1, "name": "systemd", "cmdline": "/usr/lib/systemd/systemd --user", "t_arrive": 0},
        {"pid": 910, "ppid": 900, "name": "pipewire", "cmdline": "/usr/bin/pipewire", "t_arrive": 0, "nice": -11},
        {"pid": 920, "ppid": 900, "name": "gnome-session-b", "cmdline": "/usr/libexec/gnome-session-binary --session=ubuntu",
         "t_arrive": 0},
        {"pid": 921, "ppid": 920, "name": "gsd-power", "cmdline": "/usr/libexec/gsd-power", "t_arrive": 0},
        {"pid": 950, "ppid": 900, "name": "gnome-shell", "cmdline": "/usr/bin/gnome-shell", "t_arrive": 0},
        {"pid": 1200, "ppid": 900, "name": "gnome-terminal-", "cmdline": "/usr/libexec/gnome-terminal-server",
         "t_arrive": 0},
        {"pid": 1250, "ppid": 1200, "name": "bash", "cmdline": "bash", "t_arrive": 0},
        {"pid": 2000, "ppid": 950, "name": "code", "cmdline": "/usr/share/code/code", "t_arrive": 0, "t_depart": 400 * S},
        {"pid": 2001, "ppid": 2000, "name": "code", "cmdline": "/usr/share/code/code --type=renderer", "t_arrive": 0,
         "t_depart": 400 * S},
        {"pid": 2400, "ppid": 900, "name": "tracker-miner-f", "cmdline": "/usr/libexec/tracker-miner-fs-3",
         "t_arrive": 0, "nice": 19, "policy": "idle"},
        {"pid": 3100, "ppid": 1250, "name": "make", "cmdline": "make -j8", "t_arrive": 2 * S},
        {"pid": 3200, "ppid": 1, "name": "apt.systemd.dai", "cmdline": "/bin/sh /usr/lib/apt/apt.systemd.daily install",
         "t_arrive": 5 * S},
        {"pid": 3201, "ppid": 3200, "name": "unattended-upgr", "cmdline": "/usr/bin/python3 /usr/bin/unattended-upgrade",
         "t_arrive": 5 * S},
    ]
    return {
        "meta": {"id": "desk", "duration_us": END},
        "processes": processes,
        "focus": [{"pid": 2000, "t_start": 0, "t_end": 3 * S},
                  {"pid": 1200, "t_start": 3 * S, "t_end": 4 * S},
                  {"pid": 2000, "t_start": 4 * S, "t_end": 400 * S},
                  {"pid": 950, "t_start": 400 * S, "t_end": END}],
        "ground_truth": [{"pid": 3100, "entry": "build-terminal", "label": "waited for"},
                         {"pid": 3201, "entry": "upgrade", "label": "can be put off"}],
        "events": [],
    }


def values_after(schedule, table_doc) -> dict:
    """Every process's (nice, policy) once the whole schedule has applied, as the simulator holds them:
    a process starts with what its record carries and its parent's for the rest, and an entry changes
    the fields it gives."""
    procs = {p["pid"]: p for p in table_doc["processes"]}
    events = [(p["t_arrive"], 0, p["pid"], None) for p in procs.values()]
    events += [(e["t_us"], 1, i, e) for i, e in enumerate(schedule["schedule"])]
    now = {}
    for _t, kind, key, entry in sorted(events, key=lambda x: x[:3]):
        if kind == 0:
            p = procs[key]
            parent = now.get(p["ppid"], [0, "normal"])
            now[key] = [p.get("nice", parent[0]), p.get("policy", parent[1])]
        else:
            for el in entry["set"]:
                assert el["pid"] in now, f"an entry at {entry['t_us']} names pid {el['pid']} before it starts"
                if "nice" in el:
                    now[el["pid"]][0] = el["nice"]
                if "policy" in el:
                    now[el["pid"]][1] = el["policy"]
    return {pid: tuple(v) for pid, v in now.items()}
