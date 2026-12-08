#!/usr/bin/env python3
"""Stage AG, the channel-addressed WAKE (13.3 changelog D3), black-box on the binary.

    python3 simulator/tests/test_channel_wake.py [path/to/sim]      # default simulator/src/sim

(1) A WAKE naming a channel ends only its target's WAIT on that channel. `sender` runs, WAKEs
    `serve` on `event:serve@sender` (the per-waker form), runs on, then WAKEs it on
    `input:serve`; `serve` waits first on `input:serve`. Its first ready(wake) is at the second
    WAKE, not the first — a task-addressed WAKE (stage M) would end the WAIT at the first. The
    first wake waits in `event:serve@sender`'s mailbox, and `serve`'s later WAIT on that channel
    takes it at zero wait.
(2) A WAKE with no channel is M's: it ends the WAIT whatever its channel, as before.
(4) An `app:` channel (13.3 changelog D17) is admitted and keeps its wakes with depth: `serve` runs 3,000 µs
    while two exogenous wakes on `app:serve` come at 1,000 and 2,000 and a WAKE on `app:serve@sender` at
    1,500; its WAIT on `app:serve@sender` and its two WAITs on `app:serve` then pass at zero wait, in turn.
(3) The loader refuses the file, exit 2 with the refusal on stderr, for a WAKE naming a timer:
    channel, another task's channel (one only sharing the target's id as a prefix among them), or
    a channel on a spawn-table target.
"""
import json
import os
import subprocess
import sys
import tempfile

import blackbox as bb

RUN = 1000


def workload(first_channel):
    first = {"op": "WAKE", "target": "serve"}
    if first_channel:
        first["channel"] = first_channel
    sender = [{"op": "RUN", "us": RUN}, first, {"op": "RUN", "us": RUN},
              {"op": "WAKE", "target": "serve", "channel": "input:serve"}, {"op": "EXIT"}]
    serve = [{"op": "WAIT", "channel": "input:serve"}, {"op": "RUN", "us": 10},
             {"op": "WAIT", "channel": "event:serve@sender"}, {"op": "RUN", "us": 10},
             {"op": "WAIT", "channel": "input:serve"}, {"op": "EXIT"}]
    return [{"op": "arrive", "t": 0, "id": "sender", "name": "sender", "depart": 100_000, "program": sender},
            {"op": "arrive", "t": 0, "id": "serve", "name": "serve", "depart": 100_000, "program": serve}]


def wake_readies(trace):
    return [e["t"] for e in trace if e["event"] == "ready" and e["task"] == "serve" and e.get("cause") == "wake"]


def test_a_wake_ends_only_the_wait_on_its_channel(sim):
    tr = bb.run(sim, "ag-channel", workload("event:serve@sender"), [bb.entry("FIFO")])
    r = wake_readies(tr)
    assert r[:1] == [2 * RUN], f"serve's first WAIT on input:serve ended at {r[:1]}, not at the input WAKE ({2 * RUN})"
    assert len(r) >= 2 and r[1] == r[0] + 10, f"the held event:serve@sender wake was not taken at zero wait: {r}"
    return f"input WAIT ended at {r[0]} µs by its own channel; the event wake held and taken at {r[1]} µs"


def test_a_wake_with_no_channel_is_task_addressed(sim):
    tr = bb.run(sim, "ag-task", workload(None), [bb.entry("FIFO")])
    r = wake_readies(tr)
    assert r[:1] == [RUN], f"the task-addressed WAKE did not end serve's WAIT at {RUN}: {r[:1]}"
    return f"input WAIT ended at {r[0]} µs by the channel-less WAKE"


def test_the_loader_refuses_a_wake_off_its_target_s_channels(sim):
    bad = {"timer channel": workload("timer:serve"), "another task's channel": workload("event:sender@serve"),
           "a channel sharing the target's id as a prefix": workload("event:server")}
    spawn = workload(None)
    spawn[0]["program"] = [{"op": "FORK"}, {"op": "WAKE", "target": "kid", "channel": "event:kid"}, {"op": "EXIT"}]
    spawn[0]["spawn_table"] = [{"id": "kid", "name": "kid", "program": [{"op": "EXIT"}]}]
    spawn[0]["fork_cap"] = 1
    bad["spawn-table target"] = spawn
    wrong = []
    with tempfile.TemporaryDirectory() as d:
        for name, events in bad.items():
            w, s, t = (os.path.join(d, f) for f in ("w.json", "s.json", "t.jsonl"))
            json.dump({"meta": {"id": "ag"}, "ground_truth": {}, "events": events}, open(w, "w"))
            json.dump({"workload_id": "ag", "condition": "fixed", "schedule": [bb.entry("FIFO")]}, open(s, "w"))
            p = subprocess.run([sim, "--workload", w, "--schedule", s, "--out-trace", t],
                               stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, text=True)
            if p.returncode != 2 or "WAKE" not in p.stderr:
                wrong.append(f"{name}: exit {p.returncode}, {p.stderr.strip()!r}")
    assert not wrong, "; ".join(wrong)
    return f"{len(bad)} refusals, each exit 2 naming the WAKE"


def test_an_app_channel_keeps_its_wakes_with_depth(sim):
    sender = [{"op": "RUN", "us": 1500}, {"op": "WAKE", "target": "serve", "channel": "app:serve@sender"},
              {"op": "EXIT"}]
    serve = [{"op": "RUN", "us": 3000}, {"op": "WAIT", "channel": "app:serve@sender"}, {"op": "RUN", "us": 10},
             {"op": "WAIT", "channel": "app:serve"}, {"op": "RUN", "us": 10},
             {"op": "WAIT", "channel": "app:serve"}, {"op": "RUN", "us": 10}, {"op": "EXIT"}]
    events = [{"op": "arrive", "t": 0, "id": "sender", "name": "sender", "depart": 100_000, "program": sender},
              {"op": "arrive", "t": 0, "id": "serve", "name": "serve", "depart": 100_000, "program": serve},
              {"op": "wake", "t": 1000, "target": "serve", "channel": "app:serve"},
              {"op": "wake", "t": 2000, "target": "serve", "channel": "app:serve"}]
    tr = bb.run(sim, "ag-app", events, [bb.entry("FIFO")])
    readies = [e for e in tr if e["event"] == "ready" and e["task"] == "serve" and e.get("cause") == "wake"]
    drops = [e for e in tr if e["event"] == "wake_drop"]
    assert len(readies) == 3 and not drops, f"{len(readies)} ready(wake) lines and {len(drops)} drops, not 3 and 0"
    return f"three app: WAITs met in turn from the held wakes, none dropped"


if __name__ == "__main__":
    sys.exit(bb.main([("ag-channel", test_a_wake_ends_only_the_wait_on_its_channel),
                      ("ag-task", test_a_wake_with_no_channel_is_task_addressed),
                      ("ag-refused", test_the_loader_refuses_a_wake_off_its_target_s_channels),
                      ("ag-app", test_an_app_channel_keeps_its_wakes_with_depth)], sys.argv))
