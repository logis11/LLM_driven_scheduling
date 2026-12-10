"""A hand-made fixture with a known answer for `diagnose.py` and `static_reading.py`: an application of two threads, its
delivering thread `app.t0` and its input-serving thread `app.t1`, and a hog `bg`, one lane, a 10 ms slice.

  - keystroke 0 at 5 ms: `app.t1` is in a 30 ms run that started at 0, batch class from 10 ms; the hop reaches it at
    20.1 ms and its service starts at 40.1 ms, the run's end — `own`, the serving thread's own run;
  - keystroke 1 at 100 ms: `app.t0` waits from 100 ms to 120 ms while `bg`, past its slice, holds the lane — `behind`
    `bg`; `app.t1` is waiting on its channel and serves at once.

    python3 -I -m pytest test_diagnose.py -q"""

import gzip
import json
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import diagnose  # noqa: E402
import paths  # noqa: E402
import static_reading  # noqa: E402

WORKLOAD = {"events": [
    {"op": "arrive", "t": 0, "id": "app.t0", "name": "main", "process": "app:main#0", "declared_class": "normal",
     "program": [{"op": "WAIT", "channel": "input:app.t0"}, {"op": "RUN", "us": 100},
                 {"op": "WAKE", "target": "app.t1", "channel": "input:app.t1"},
                 {"op": "WAIT", "channel": "input:app.t0"}, {"op": "RUN", "us": 100},
                 {"op": "WAKE", "target": "app.t1", "channel": "input:app.t1"},
                 {"op": "WAIT", "channel": "event:app.t0"}]},
    {"op": "arrive", "t": 0, "id": "app.t1", "name": "serve", "process": "app:main#0", "declared_class": "normal",
     "program": [{"op": "RUN", "us": 30000}, {"op": "WAIT", "channel": "input:app.t1"}, {"op": "RUN", "us": 500},
                 {"op": "WAIT", "channel": "input:app.t1"}, {"op": "RUN", "us": 500},
                 {"op": "WAIT", "channel": "event:app.t1"}]},
    {"op": "arrive", "t": 0, "id": "bg", "name": "hog", "declared_class": "normal",
     "program": [{"op": "RUN", "us": 200000}, {"op": "EXIT"}]},
    {"op": "wake", "t": 5000, "target": "app.t0", "channel": "input:app.t0"},
    {"op": "wake", "t": 100000, "target": "app.t0", "channel": "input:app.t0"},
]}

TRACE = [
    {"event": "meta", "workload_id": "fx", "condition": "fixed", "sim": "simulator@fixture"},
    {"event": "config_applied", "t": 0, "index": 0, "algorithm": "MLFQ", "provenance": "fallback"},
    {"event": "task_arrive", "t": 0, "task": "app.t0", "source": "file"},
    {"event": "x_block", "t": 0, "task": "app.t0"},
    {"event": "task_arrive", "t": 0, "task": "app.t1", "source": "file"},
    {"event": "ready", "t": 0, "task": "app.t1", "cause": "arrive"},
    {"event": "task_arrive", "t": 0, "task": "bg", "source": "file"},
    {"event": "ready", "t": 0, "task": "bg", "cause": "arrive"},
    {"event": "run_start", "t": 0, "task": "app.t1"},
    {"event": "ready", "t": 5000, "task": "app.t0", "cause": "wake"},
    {"event": "run_end", "t": 10000, "task": "app.t1", "reason": "preempt"},
    {"event": "run_start", "t": 10000, "task": "bg"},
    {"event": "run_end", "t": 20000, "task": "bg", "reason": "preempt"},
    {"event": "run_start", "t": 20000, "task": "app.t0"},
    {"event": "run_end", "t": 20100, "task": "app.t0", "reason": "block", "blocked_on": "wait"},
    {"event": "run_start", "t": 20100, "task": "app.t1"},
    {"event": "ready", "t": 40100, "task": "app.t1", "cause": "wake"},
    {"event": "run_end", "t": 40600, "task": "app.t1", "reason": "block", "blocked_on": "wait"},
    {"event": "run_start", "t": 40600, "task": "bg"},
    {"event": "ready", "t": 100000, "task": "app.t0", "cause": "wake"},
    {"event": "run_end", "t": 120000, "task": "bg", "reason": "preempt"},
    {"event": "run_start", "t": 120000, "task": "app.t0"},
    {"event": "ready", "t": 120100, "task": "app.t1", "cause": "wake"},
    {"event": "run_end", "t": 120100, "task": "app.t0", "reason": "block", "blocked_on": "wait"},
    {"event": "run_start", "t": 120100, "task": "app.t1"},
    {"event": "run_end", "t": 120600, "task": "app.t1", "reason": "block", "blocked_on": "wait"},
    {"event": "run_start", "t": 120600, "task": "bg"},
    {"event": "run_end", "t": 231200, "task": "bg", "reason": "exit"},
    {"event": "task_end", "t": 231200, "task": "bg", "reason": "exit"},
]

SCHEDULE = {"workload_id": "fx", "condition": "fixed", "schedule": [
    {"t_us": 0, "config": {"algorithm": "MLFQ", "params": {"num_queues": 3, "timeslice_us": 10000,
                                                         "timeslice_growth": 2, "boost_interval_us": 100000},
                           "batch_bandwidth_cap": None}, "provenance": "fallback"}]}

SPEC = {"files": {"fx": {"terms": [{"entity": "app", "metric": "input_latency", "aggregate": "p99"}]}}}


def fixture(tmp_path, monkeypatch):
    wf = tmp_path / "fx.workload.json"
    wf.write_text(json.dumps(WORKLOAD))
    rd = tmp_path / "run"
    rd.mkdir()
    (rd / "schedule.json").write_text(json.dumps(SCHEDULE))
    with gzip.open(rd / "trace.jsonl.gz", "wt") as fh:
        for line in TRACE:
            fh.write(json.dumps(line) + "\n")
    monkeypatch.setattr(paths, "scoring_spec", lambda: SPEC)
    return wf, rd


def test_diagnose_own_and_behind(tmp_path, monkeypatch):
    wf, rd = fixture(tmp_path, monkeypatch)
    rows, trows = diagnose.analyse(("core", "fx", "fixed", str(rd), str(wf), None))
    (r,) = rows
    assert (r["wakes"], r["followed"], r["met"], r["own"], r["behind"], r["parked"]) == (2, 2, 2, 1, 1, 0)
    assert r["own_by"] == "serve:serve 1"
    assert r["behind_by"] == "bg 1"
    hog = next(t for t in trows if t["task"] == "" and t["instance"] == "bg")
    assert (hog["cpu_us"], hog["batch_cpu_us"]) == (200000, 190000)
    serve = next(t for t in trows if t["task"] == "app.t1")
    # its 30 ms run is batch class from 10 ms of CPU, 20 000 µs; the WAIT it meets at once at 40.1 ms, keystroke 0's
    # wake already there, resets the counter (stage AI), so the 500 µs served after it are not
    assert (serve["cpu_us"], serve["batch_cpu_us"]) == (31000, 20000)


def test_static_reading(tmp_path, monkeypatch):
    """Alone, `app.t1`'s 30 ms run starts at 0: keystroke 0's hop reaches it at 5.1 ms, its counter 5.1 ms — an
    instance at every slice under 30 ms (the run past the slice before it ends), none at 50 and 100 ms; keystroke 1
    meets nothing."""
    wf, _ = fixture(tmp_path, monkeypatch)
    rows, inst = static_reading.analyse(("fx", wf, None))
    got = {r["slice_us"]: r["instances"] for r in rows}
    assert got == {500: 1, 1000: 1, 2000: 1, 5000: 1, 10000: 1, 20000: 1, 50000: 0, 100000: 0}
    assert {(i["wake"], i["role"]) for i in inst} == {(0, "serve")}


SIM = paths.REPO / "simulator" / "src" / "sim"


def simulate(tmp_path, monkeypatch, cap):
    import copy
    import subprocess
    w = copy.deepcopy(WORKLOAD)
    for e in w["events"]:
        if e["op"] == "arrive" and e.get("process"):
            e["depart"] = 300000
    w.update({"meta": {"id": "fx"},
              "processes": [{"declared_class": "normal", "id": "app:main#0", "name": "main", "t_arrive": 0,
                             "t_depart": 300000}],
              "ground_truth": [{"attributes": {"background": "x", "background_wanted": False}, "mode": "dev",
                                "t_start": 0, "t_end": 300000}],
              "focus": [{"process": "app:main#0", "t_start": 0, "t_end": 300000}]})
    wf = tmp_path / "fx.workload.json"
    wf.write_text(json.dumps(w))
    rd = tmp_path / "run"
    rd.mkdir()
    sched = copy.deepcopy(SCHEDULE)
    sched["schedule"][0]["config"]["batch_bandwidth_cap"] = cap
    (rd / "schedule.json").write_text(json.dumps(sched))
    subprocess.run([str(SIM), "--workload", str(wf), "--schedule", str(rd / "schedule.json"),
                    "--out-trace", str(rd / "trace.jsonl")], check=True, capture_output=True)
    subprocess.run(["gzip", "-f", str(rd / "trace.jsonl")], check=True)
    monkeypatch.setattr(paths, "scoring_spec", lambda: SPEC)
    return diagnose.analyse(("core", "fx", "fixed", str(rd), str(wf), None))


def test_on_the_simulators_trace(tmp_path, monkeypatch):
    """The fixture run by the simulator: `app.t1` is preempted at the end of its 30 ms run, the WAIT already passed,
    and its service starts at 60.1 ms after `bg`'s turn — keystroke 0 meets its own run and `bg`; keystroke 1 waits
    for `app.t1`'s service behind `bg`, past its slice."""
    if not SIM.is_file():
        import pytest
        pytest.skip("no simulator binary")
    (r,), _ = simulate(tmp_path, monkeypatch, None)
    assert (r["wakes"], r["followed"], r["met"], r["own"], r["behind"], r["parked"]) == (2, 2, 2, 1, 2, 0)


def test_a_park_on_the_path(tmp_path, monkeypatch):
    """A cap park of the serving thread inside keystroke 0's serve hop (20.1–40.1 ms) is counted under `parked`; one
    of `bg`, off every path thread, is not."""
    global TRACE
    kept = TRACE
    TRACE = kept[:16] + [{"event": "x_cap_park", "t": 30000, "task": "app.t1", "in": True, "allow_us": 0},
                         {"event": "x_cap_park", "t": 30000, "task": "bg", "in": True, "allow_us": 0}] + kept[16:]
    try:
        wf, rd = fixture(tmp_path, monkeypatch)
        (r,), _ = diagnose.analyse(("core", "fx", "fixed", str(rd), str(wf), None))
    finally:
        TRACE = kept
    assert (r["own"], r["parked"]) == (1, 1)
