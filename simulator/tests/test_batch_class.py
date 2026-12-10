#!/usr/bin/env python3
"""The batch-class rule's two unit tests (docs/memos/2026-09-09-batch-class-rule-for-the-simulator.md
§7 item 6), black-box on the binary.

    python3 simulator/tests/test_batch_class.py [path/to/sim]      # default simulator/src/sim

The class itself is not in the trace, but the cap shows it: under a `batch_bandwidth_cap` the
executor parks only batch-class tasks, each park an `x_cap_park` line with `in: true` naming the
task (stage V). So "never batch-class" reads as "never parked while the cap bites", and a positive
control in each test, a task that is batch-class, must be parked, or the test proves nothing.

(a) A task running 1 ms then sleeping 5.7 ms in a loop is never batch-class, however long it runs
    (B1: its CPU since its last voluntary block never reaches a slice). Positive control: a hog.
(b) A TIMER head waking a two-stage chain whose stages run longer than a slice is never
    batch-class (B2: reachable from a TIMER through WAKE targets). A plain task with the same bursts
    is batch-class a slice into each burst and non-batch again after it blocks: each of its parks
    comes at least one slice (10 ms, the boot slice; the memo's "2 ms" predates it, boot-default
    memo §5) after the start of its burst. Run under FIFO: the cap bites only while a non-batch task
    is runnable, and under MLFQ the chain takes the lane whenever it is, so the plain task's batch
    stretches never overlap it and the positive control would not fire (it did not, 2026-11-11).
(c) An idle-class task does not turn the cap on (docs/recognition-vocabulary.md §2, 2026-11-13;
    stage AE): beside a runnable idle task alone, a batch-class task of the normal class is never
    parked, and the lane is never free while one of the two is runnable. Positive control: with a
    non-batch task of the normal class beside them, the same task is parked.
(d) A fork-slot wait is a voluntary block (B1, the task giving the CPU back on its own; stage AF): a
    parent whose FORK finds fork_cap reached and waits for a slot is out of the batch class after the
    wait, as after a WAIT on its children. The parent runs 15 ms, forks a child that sleeps 30 ms,
    forks again into the cap and waits for the slot, then runs 9 ms — under a slice, so never batch
    class after the wait; it is never parked after the wait. Positive control: the parent is parked
    in its first burst, a slice into it. Run under FIFO, as (b): under MLFQ the short task the cap
    protects preempts the parent at every wake, so the parent never spends while capped.
(e) A WAIT met at once resets the counter too (stage AI, 13.4; `banga-osdi99`): a serving task whose
    requests come every 2 ms and take 6 ms each works through a backlog, every WAIT after the first
    met from its channel's mailbox with no block. Each request runs under a slice, so it is never
    batch class and never parked. Positive control: the same backlog of 15 ms requests, every 5 ms —
    each runs past a slice, and the task is parked, each park a slice into its request. Run under
    FIFO, as (b): the server holds the lane through the backlog while the short task waits runnable.
"""
import json
import os
import subprocess
import sys
import tempfile

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
SLICE = 10000
MLFQ = {"num_queues": 3, "timeslice_us": SLICE, "timeslice_growth": 2, "boost_interval_us": 100000}


def run(sim, name, events, cap=0.05, algorithm="MLFQ"):
    with tempfile.TemporaryDirectory() as d:
        w = os.path.join(d, "w.json"); s = os.path.join(d, "s.json"); t = os.path.join(d, "t.jsonl")
        json.dump({"meta": {"id": name}, "ground_truth": {}, "events": events}, open(w, "w"))
        json.dump({"workload_id": name, "condition": "fixed", "schedule": [
            {"t_us": 0, "config": {"algorithm": algorithm, "params": MLFQ if algorithm == "MLFQ" else {},
                                   "batch_bandwidth_cap": cap},
             "provenance": "fallback"}]}, open(s, "w"))
        subprocess.run([sim, "--workload", w, "--schedule", s, "--out-trace", t], check=True,
                       stderr=subprocess.DEVNULL)
        return [json.loads(l) for l in open(t)]


def poke(end):
    """A short non-batch task woken every 3 ms (200 us, then a WAIT). It is runnable whenever a
    batch-class task holds the lane, so the cap bites on every batch stretch, whoever holds it —
    without it a test can pass because nothing was runnable, not because the class was right (the
    first draft of (b) passed with B2 switched off, 2026-11-11)."""
    prog = [{"op": "LOOP", "count": "unbounded", "body": [{"op": "WAIT", "channel": "input:poke"}, {"op": "RUN", "us": 200}]}]
    return ([{"op": "arrive", "t": 0, "id": "poke", "name": "poke", "depart": end, "program": prog}]
            + [{"op": "wake", "t": t, "channel": "input:poke", "target": "poke"} for t in range(1500, end, 3000)])


def parks(trace, task):
    return [e["t"] for e in trace if e["event"] == "x_cap_park" and e["task"] == task and e["in"]]


def test_a(sim):
    loop = [{"op": "LOOP", "count": "unbounded", "body": [{"op": "RUN", "us": 1000}, {"op": "SLEEP", "us": 5700}]}]
    ev = [{"op": "arrive", "t": 0, "id": "sleeper", "name": "s", "depart": 5_000_000, "program": loop},
          {"op": "arrive", "t": 0, "id": "hog", "name": "h", "program": [{"op": "RUN", "us": 3_000_000}, {"op": "EXIT"}]}] + poke(5_000_000)
    tr = run(sim, "batch-a", ev)
    assert parks(tr, "hog"), "positive control: the hog is never parked — the cap did not bite"
    assert not parks(tr, "sleeper"), f"the 1 ms / 5.7 ms sleeper was parked at {parks(tr, 'sleeper')[:3]}"
    return f"hog parked {len(parks(tr, 'hog'))}x, sleeper 0x"


def test_b(sim):
    head = [{"op": "LOOP", "count": "unbounded", "body": [
        {"op": "TIMER", "period_us": 50000}, {"op": "RUN", "us": 1000}, {"op": "WAKE", "target": "s1"}]}]
    s1 = [{"op": "LOOP", "count": "unbounded", "body": [
        {"op": "WAIT", "channel": "chain:s1"}, {"op": "RUN", "us": 15000}, {"op": "WAKE", "target": "s2"}]}]
    s2 = [{"op": "LOOP", "count": "unbounded", "body": [{"op": "WAIT", "channel": "chain:s2"}, {"op": "RUN", "us": 15000}]}]
    plain = [{"op": "LOOP", "count": "unbounded", "body": [{"op": "WAIT", "channel": "input:plain"}, {"op": "RUN", "us": 15000}]}]
    end = 3_000_000
    ev = [{"op": "arrive", "t": 0, "id": i, "name": i, "depart": end, "program": p}
          for i, p in (("head", head), ("s1", s1), ("s2", s2), ("plain", plain))]
    ev += [{"op": "wake", "t": t, "channel": "input:plain", "target": "plain"} for t in range(48000, end, 50000)]
    ev += poke(end)
    # the plain burst opens 2 ms before each tick, so its batch stretch (10-15 ms in) overlaps the head
    # and the chain waiting, runnable and non-batch: the cap bites there and only there
    tr = run(sim, "batch-b", ev, algorithm="FIFO")
    for stage in ("head", "s1", "s2"):
        assert not parks(tr, stage), f"chain member {stage} was parked at {parks(tr, stage)[:3]}"
    pk = parks(tr, "plain")
    assert pk, "positive control: the plain task is never parked — the cap did not bite"
    # its CPU since its last ready(wake) at each park: at least one slice
    cpu, since, early = 0, None, []
    for e in tr:
        if e.get("task") != "plain":
            continue
        if e["event"] == "ready" and e["cause"] == "wake":
            cpu = 0
        elif e["event"] == "run_start":
            since = e["t"]
        elif e["event"] == "run_end" and since is not None:
            cpu += e["t"] - since; since = None
        elif e["event"] == "x_cap_park" and e["in"]:
            got = cpu + (e["t"] - since if since is not None else 0)
            if got < SLICE:
                early.append((e["t"], got))
    assert not early, f"the plain task parked before a slice into its burst: {early[:3]}"
    return f"plain parked {len(pk)}x, each >= {SLICE} us into its burst; chain 0x"


def test_c(sim):
    end = 2_000_000
    work = [{"op": "LOOP", "count": "unbounded", "body": [{"op": "RUN", "us": 30000}, {"op": "SLEEP", "us": 2000}]}]
    idler = [{"op": "RUN", "us": 5_000_000}, {"op": "EXIT"}]      # more than the window holds: always runnable
    ev = [{"op": "arrive", "t": 0, "id": "work", "name": "w", "depart": end, "program": work},
          {"op": "arrive", "t": 0, "id": "idler", "name": "i", "depart": end, "declared_class": "idle",
           "program": idler}]
    tr = run(sim, "batch-c", ev)
    assert not parks(tr, "work"), f"the batch task was parked beside an idle task alone, at {parks(tr, 'work')[:3]}"
    busy, cpu, since = 0, {"work": 0, "idler": 0}, None
    for e in tr:
        if e["event"] == "run_start":
            since = e["t"]
        elif e["event"] == "run_end" and since is not None:
            busy += e["t"] - since; cpu[e["task"]] += e["t"] - since; since = None
    assert busy == end, f"the lane was free for {end - busy} us of {end} with a task runnable throughout"
    assert cpu["idler"] > 0, "the idle task never ran in the other's sleeps"
    ctl = run(sim, "batch-c-control", ev + poke(end))
    assert parks(ctl, "work"), "positive control: beside a non-batch normal task the batch task is never parked"
    return (f"work parked 0x beside the idle task alone, the lane busy {busy} of {end} us (idler {cpu['idler']}); "
            f"{len(parks(ctl, 'work'))}x with a non-batch normal task beside them")


def test_d(sim):
    end = 200_000
    table = [{"id": "c1", "name": "c1", "program": [{"op": "SLEEP", "us": 30_000}, {"op": "EXIT"}]},
             {"id": "c2", "name": "c2", "program": [{"op": "RUN", "us": 100}, {"op": "EXIT"}]}]
    prog = [{"op": "RUN", "us": 15_000}, {"op": "FORK"}, {"op": "FORK"}, {"op": "RUN", "us": 9_000}, {"op": "EXIT"}]
    ev = [{"op": "arrive", "t": 0, "id": "par", "name": "par", "fork_cap": 1, "spawn_table": table,
           "program": prog}] + poke(end)
    tr = run(sim, "batch-d", ev, algorithm="FIFO")   # nothing preempts the holder, so the cap bites (test (b))
    waits = [e["t"] for e in tr if e["event"] == "run_end" and e["task"] == "par" and e.get("blocked_on") == "fork_slot"]
    assert waits, "the parent never waited for a fork slot — the test does not reach the case"
    slot = next(e["t"] for e in tr if e["event"] == "ready" and e["task"] == "par" and e.get("cause") == "fork_slot"
                and e["t"] > waits[0])
    pk = parks(tr, "par")
    before = [t for t in pk if t <= waits[0]]
    after = [t for t in pk if t > waits[0]]
    assert before, "positive control: the parent is never parked in its first burst — the cap did not bite"
    assert not after, f"the parent was parked at {after[:3]} after its fork-slot wait (slot at {slot} µs)"
    return (f"parent parked {len(before)}x in its first burst, 0x after its fork-slot wait "
            f"({waits[0]}–{slot} µs)")


def server(req_us, every_us, end):
    prog = [{"op": "LOOP", "count": "unbounded", "body": [{"op": "WAIT", "channel": "input:srv"}, {"op": "RUN", "us": req_us}]}]
    return ([{"op": "arrive", "t": 0, "id": "srv", "name": "srv", "depart": end, "program": prog}]
            + [{"op": "wake", "t": t, "channel": "input:srv", "target": "srv"} for t in range(1000, 400_000, every_us)])


def met_at_once(trace, task):
    """ready(wake) lines of `task` written inside its own occupancy: its WAIT met with no block."""
    holding, n = False, 0
    for e in trace:
        if e.get("task") != task:
            continue
        if e["event"] == "run_start":
            holding = True
        elif e["event"] == "run_end":
            holding = False
        elif e["event"] == "ready" and e.get("cause") == "wake" and holding:
            n += 1
    return n


def test_e(sim):
    end = 2_000_000
    tr = run(sim, "batch-e", server(6_000, 2_000, end) + poke(end), algorithm="FIFO")
    n = met_at_once(tr, "srv")
    assert n > 100, f"only {n} of the server's WAITs met at once — the test does not reach the backlog"
    assert not parks(tr, "srv"), f"the server of 6 ms requests was parked at {parks(tr, 'srv')[:3]}"
    ctl = run(sim, "batch-e-control", server(15_000, 5_000, end) + poke(end), algorithm="FIFO")
    pk = parks(ctl, "srv")
    assert met_at_once(ctl, "srv") > 50, "positive control: the 15 ms server never met a WAIT at once"
    assert pk, "positive control: the server of 15 ms requests is never parked — the cap did not bite"
    cpu, since, early = 0, None, []
    for e in ctl:
        if e.get("task") != "srv":
            continue
        if e["event"] == "ready" and e["cause"] == "wake":
            cpu = 0 if since is None else -(e["t"] - since)   # its count starts at the WAIT's line
        elif e["event"] == "run_start":
            since = e["t"]
        elif e["event"] == "run_end" and since is not None:
            cpu += e["t"] - since; since = None
        elif e["event"] == "x_cap_park" and e["in"]:
            got = cpu + (e["t"] - since if since is not None else 0)
            if got < SLICE:
                early.append((e["t"], got))
    assert not early, f"the 15 ms server parked before a slice into its request: {early[:3]}"
    return (f"6 ms server: {n} WAITs met at once, parked 0x; 15 ms server parked {len(pk)}x, "
            f"each >= {SLICE} us into its request")


def main():
    sim = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, "simulator", "src", "sim")
    ok = True
    for name, t in (("a", test_a), ("b", test_b), ("c", test_c), ("d", test_d), ("e", test_e)):
        try:
            print(f"test {name}: ok — {t(sim)}")
        except AssertionError as e:
            ok = False
            print(f"test {name}: FAIL — {e}")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
