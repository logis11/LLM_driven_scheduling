#!/usr/bin/env python3
"""One snapshot of the whole machine's process tree, read from /proc.

Run inside the guest (as root, so every process's fields are readable):
    sudo python3 snapshot.py LABEL > snapshot.json

For each process: pid, ppid, name (comm), the command line uncut (argv),
uid, the cgroup, and its threads, each with tid, name, nice, policy,
real-time priority and CPU time (utime + stime, clock ticks). A process's own
nice and policy are its main thread's (tid == pid). Kernel threads (empty
command line) are kept in the snapshot and marked; the table leaves them out
(spec decision 8).
"""
import json, os, sys, time

POLICY = {0: "normal", 1: "fifo", 2: "rr", 3: "batch", 5: "idle", 6: "deadline"}
CLK_TCK = os.sysconf("SC_CLK_TCK")


def read(path, mode="r"):
    try:
        with open(path, mode) as f:
            return f.read()
    except (FileNotFoundError, ProcessLookupError, PermissionError):
        return None


def readlink(path):
    try:
        return os.readlink(path)
    except OSError:
        return None


def stat_fields(path):
    s = read(path)
    if s is None:
        return None
    lpar, rpar = s.index("("), s.rindex(")")
    comm = s[lpar + 1:rpar]
    rest = s[rpar + 2:].split()
    # rest[0] is field 3 (state); field n is rest[n - 3]
    f = lambda n: rest[n - 3]
    return {
        "comm": comm, "state": f(3), "ppid": int(f(4)),
        "utime": int(f(14)), "stime": int(f(15)),
        "nice": int(f(19)), "starttime": int(f(22)),
        "rt_priority": int(f(40)), "policy": POLICY.get(int(f(41)), f(41)),
    }


def process(pid):
    base = f"/proc/{pid}"
    st = stat_fields(f"{base}/stat")
    if st is None:
        return None
    raw = read(f"{base}/cmdline", "rb") or b""
    argv = [a.decode("utf-8", "backslashreplace") for a in raw.split(b"\0")[:-1]] if raw else []
    status = read(f"{base}/status") or ""
    uid = next((int(l.split()[1]) for l in status.splitlines() if l.startswith("Uid:")), None)
    threads = []
    for tid in sorted(int(t) for t in os.listdir(f"{base}/task") if t.isdigit()) \
            if os.path.isdir(f"{base}/task") else []:
        ts = stat_fields(f"{base}/task/{tid}/stat")
        if ts:
            threads.append({"tid": tid, "name": ts["comm"], "nice": ts["nice"],
                            "policy": ts["policy"], "rt_priority": ts["rt_priority"],
                            "cpu_ticks": ts["utime"] + ts["stime"]})
    return {
        "pid": pid, "ppid": st["ppid"], "name": st["comm"], "argv": argv,
        "kernel_thread": not argv, "uid": uid, "state": st["state"],
        "nice": st["nice"], "policy": st["policy"], "rt_priority": st["rt_priority"],
        "starttime_ticks": st["starttime"],
        "cgroup": (read(f"{base}/cgroup") or "").strip(),
        "exe": readlink(f"{base}/exe"),
        "threads": threads,
    }


def main():
    label = sys.argv[1] if len(sys.argv) > 1 else ""
    procs = []
    for d in sorted(int(p) for p in os.listdir("/proc") if p.isdigit()):
        try:
            p = process(d)
        except OSError:
            p = None
        if p:
            procs.append(p)
    uname = os.uname()
    json.dump({
        "label": label, "taken_at": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
        "uptime_s": float(read("/proc/uptime").split()[0]), "clk_tck": CLK_TCK,
        "kernel": f"{uname.sysname} {uname.release} {uname.version} {uname.machine}",
        # the focus-recorder extension's line, when it is installed: pid, WM class,
        # GTK application id, sandboxed app id, title
        "focus": (read("/run/user/1000/focus-recorder") or "").rstrip("\n").split("\t") or None,
        "processes": procs,
    }, sys.stdout, indent=1)


if __name__ == "__main__":
    main()
