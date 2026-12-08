#!/usr/bin/env python3
"""Stage AH, WAIT_UNTIL (13.3 changelog D14), black-box on the binary.

    python3 simulator/tests/test_wait_until.py [path/to/sim]      # default simulator/src/sim

(1) A WAIT_UNTIL(t) reached before t blocks until t; reached after t it passes at once. `hog` holds the
    lane under FIFO from 0 to 8,000 µs; `th` waits until 2,000, then runs at 8,000, reaches its
    WAIT_UNTIL(3,000) at 8,100, past it, and goes on, then waits until 20,000. Its ready(wake) lines
    are at 2,000, 8,100 and 20,000.
(2) The trace is the one the two-part form gives — a WAIT on `event:<task>` with a run-file wake at t,
    the wakes in the compiler's order (time, then target) — with two tasks woken at one instant.
(3) The loader refuses the file, exit 2 with the refusal on stderr, for WAIT_UNTIL times that go back,
    a WAIT_UNTIL in a LOOP or a spawn-table program, and a WAIT or a wake on an `until:` channel.
"""
import json
import os
import subprocess
import sys
import tempfile

import blackbox as bb


def workload():
    hog = [{"op": "RUN", "us": 8000}, {"op": "EXIT"}]
    th = [{"op": "WAIT_UNTIL", "t": 2000}, {"op": "RUN", "us": 100}, {"op": "WAIT_UNTIL", "t": 3000},
          {"op": "RUN", "us": 100}, {"op": "WAIT_UNTIL", "t": 20000}, {"op": "RUN", "us": 100},
          {"op": "WAIT", "channel": "event:th"}]
    a = [{"op": "WAIT_UNTIL", "t": 30000}, {"op": "RUN", "us": 50}, {"op": "WAIT", "channel": "event:a"}]
    b = [{"op": "WAIT_UNTIL", "t": 30000}, {"op": "RUN", "us": 50}, {"op": "WAIT", "channel": "event:b"}]
    return [{"op": "arrive", "t": 0, "id": "hog", "name": "hog", "program": hog},
            {"op": "arrive", "t": 0, "id": "th", "name": "th", "depart": 100_000, "program": th},
            {"op": "arrive", "t": 0, "id": "b", "name": "b", "depart": 100_000, "program": b},
            {"op": "arrive", "t": 0, "id": "a", "name": "a", "depart": 100_000, "program": a}]


def ordered(events):
    """Events in the order dataset/tools/wlc/compiler.py writes them: by time, then op, then task."""
    return sorted(events, key=lambda e: (e["t"], e["op"], e.get("id", e.get("target", ""))))


def two_part(events):
    """The same file with each WAIT_UNTIL(t) a WAIT on event:<task> and a run-file wake at t, sorted as
    dataset/tools/wlc/compiler.py sorts its events."""
    out, wakes = [], []
    for e in events:
        prog = []
        for op in e["program"]:
            if op["op"] == "WAIT_UNTIL":
                prog.append({"op": "WAIT", "channel": f"event:{e['id']}"})
                wakes.append({"op": "wake", "t": op["t"], "target": e["id"], "channel": f"event:{e['id']}"})
            else:
                prog.append(op)
        out.append({**e, "program": prog})
    return ordered(out + wakes)


def readies(trace, task):
    return [e["t"] for e in trace if e["event"] == "ready" and e["task"] == task and e.get("cause") == "wake"]


def test_a_wait_until_blocks_until_t_or_passes_once_t_is_past(sim):
    r = readies(bb.run(sim, "ah-until", workload(), [bb.entry("FIFO")]), "th")
    assert r == [2000, 8100, 20000], f"th's ready(wake) lines at {r}, not at 2000, 8100 and 20000"
    return "ready(wake) at 2000 µs (blocked until t), 8100 µs (t past, at once), 20000 µs"


def test_the_trace_is_the_two_part_form_s(sim):
    one = bb.run(sim, "ah-same", ordered(workload()), [bb.entry("FIFO")])
    two = bb.run(sim, "ah-same", two_part(workload()), [bb.entry("FIFO")])
    assert one == two, next(f"line {i}: {x} against {y}" for i, (x, y) in enumerate(zip(one, two)) if x != y) \
        if len(one) == len(two) else f"{len(one)} lines against {len(two)}"
    return f"{len(one)} lines, the same as a WAIT on event:<task> with its wake, a and b woken at one instant"


def test_the_loader_refuses_a_wait_until_out_of_its_rules(sim):
    bad = {}
    back = workload(); back[1]["program"][2] = {"op": "WAIT_UNTIL", "t": 1000}
    bad["times that go back"] = back
    loop = workload(); loop[1]["program"].insert(0, {"op": "LOOP", "count": 1, "body": [{"op": "WAIT_UNTIL", "t": 1}]})
    bad["in a LOOP"] = loop
    spawn = workload()
    spawn[0]["program"] = [{"op": "FORK"}, {"op": "EXIT"}]
    spawn[0]["spawn_table"] = [{"id": "kid", "name": "kid", "program": [{"op": "WAIT_UNTIL", "t": 5}, {"op": "EXIT"}]}]
    spawn[0]["fork_cap"] = 1
    bad["in a spawn-table program"] = spawn
    wait = workload(); wait[1]["program"][-1] = {"op": "WAIT", "channel": "until:th"}
    bad["a WAIT on until:"] = wait
    bad["a wake on until:"] = workload() + [{"op": "wake", "t": 5, "target": "th", "channel": "until:th"}]
    wrong = []
    with tempfile.TemporaryDirectory() as d:
        for name, events in bad.items():
            w, s, t = (os.path.join(d, f) for f in ("w.json", "s.json", "t.jsonl"))
            json.dump({"meta": {"id": "ah"}, "ground_truth": {}, "events": events}, open(w, "w"))
            json.dump({"workload_id": "ah", "condition": "fixed", "schedule": [bb.entry("FIFO")]}, open(s, "w"))
            p = subprocess.run([sim, "--workload", w, "--schedule", s, "--out-trace", t],
                               stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, text=True)
            if p.returncode != 2 or not ("WAIT_UNTIL" in p.stderr or "until:" in p.stderr):
                wrong.append(f"{name}: exit {p.returncode}, {p.stderr.strip()!r}")
    assert not wrong, "; ".join(wrong)
    return f"{len(bad)} refusals, each exit 2 naming WAIT_UNTIL or its channel"


if __name__ == "__main__":
    sys.exit(bb.main([("ah-until", test_a_wait_until_blocks_until_t_or_passes_once_t_is_past),
                      ("ah-same", test_the_trace_is_the_two_part_form_s),
                      ("ah-refused", test_the_loader_refuses_a_wait_until_out_of_its_rules)], sys.argv))
