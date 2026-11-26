"""Every wait of one trace at or over a floor — `simulator/tools/wait_check.py`'s four readings (a `ready` or a
`preempt` wait, ended by a `run_start` or left open at T_end or the task's end), each wait listed with its start and
its end rather than only the longest of each kind (12.6 spec, decision 19: the 15 s to 30 s band; decision 7: where
a wait over 30 s falls). The parse is wait_check's, line for line; `check` holds its longest of each kind against
wait_check's own `waits`. Shared by the smoke's reading (`read_smoke.py`) and the coverage runs (`coverage.py`)."""
import gzip
import pathlib
import sys

REPO = pathlib.Path(__file__).resolve().parents[4]
sys.path.insert(0, str(REPO / "simulator" / "tools"))
import wait_check  # noqa: E402


def band(lines, t_end, floor):
    """[(length µs, kind, task, start, end)] for every wait at or over `floor`, kind one of ready_done,
    preempt_done, ready_open, preempt_open; and {kind: longest} over every wait, for the check."""
    since = {"ready": {}, "preempt": {}}
    out, longest = [], {"ready_done": 0, "preempt_done": 0, "ready_open": 0, "preempt_open": 0}
    running, t = None, 0
    for line in lines:
        if line[10:13] not in (b"rea", b"run", b"tas", b"x_b"):
            continue
        q = line.split(b'"')
        ev = q[3]
        if ev == b"task_arrive":
            continue
        t = int(q[6][1:-1])
        if t > t_end:
            break
        task = q[9].decode()
        if ev == b"ready":
            if task != running:
                since["ready"].setdefault(task, t)
        elif ev == b"run_start":
            for kind in ("ready", "preempt"):
                a = since[kind].pop(task, None)
                if a is not None:
                    longest[f"{kind}_done"] = max(longest[f"{kind}_done"], t - a)
                    if t - a >= floor:
                        out.append((t - a, f"{kind}_done", task, a, t))
            running = task
        elif ev == b"run_end":
            running = None
            if q[13] == b"preempt":
                since["preempt"][task] = t
        elif ev == b"x_block":
            since["ready"].pop(task, None); since["preempt"].pop(task, None)
        elif ev == b"task_end":
            for kind in ("ready", "preempt"):
                a = since[kind].pop(task, None)
                if a is not None:
                    longest[f"{kind}_open"] = max(longest[f"{kind}_open"], t - a)
                    if t - a >= floor:
                        out.append((t - a, f"{kind}_open", task, a, t))
    for kind in ("ready", "preempt"):
        for task, a in since[kind].items():
            longest[f"{kind}_open"] = max(longest[f"{kind}_open"], t_end - a)
            if t_end - a >= floor:
                out.append((t_end - a, f"{kind}_open", task, a, t_end))
    return sorted(out, reverse=True), longest


def read(trace_gz, workload, floor):
    """`band` over a gzipped trace, checked against wait_check's own `waits`: the longest of each kind equal."""
    t_end = wait_check.t_end_of(str(workload))
    with gzip.open(trace_gz, "rb") as f:
        waits, longest = band(f, t_end, floor)
    with gzip.open(trace_gz, "rb") as f:
        ref = wait_check.waits(f, t_end, wait_check.FLOOR)
    for kind in longest:
        if longest[kind] != int(ref[kind][0]):
            raise AssertionError(f"{trace_gz}: {kind} {longest[kind]} != wait_check's {ref[kind][0]}")
    return waits, longest
