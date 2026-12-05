"""Trace reader and run-file reader, checked against the four mock pairs
(docs/harness/metrics.md §3; data-contracts §9 for the trace, §4 for the
run-file view)."""

import gzip
import itertools
import json

import pytest

from conftest import MOCKS
from harness.reader import (RESERVED_ENTITIES, RunFileError, ScheduleError,
                            TraceError, read_config_schedule, read_run_file,
                            read_trace)


# ------------------------------------------------------------------ trace

EXPECTED_HEADER = {
    "mock-office": ("mock-office", "fixed", 1),
    "mock-media": ("mock-media", "oracle", 2),
    "mock-p1a": ("mock-p1a", "llm_vocab", 3),
    "mock-chain": ("mock-chain", "oracle", 2),
    "mock-switch": ("mock-switch", "llm_algo", 4),
    "mock-wakes": ("mock-wakes", "fixed", 1),
}


@pytest.mark.parametrize("mock", MOCKS)
def test_header_is_captured(fixture_dir, mock):
    trace = read_trace(fixture_dir(mock) / "trace.jsonl")
    wid, cond, entries = EXPECTED_HEADER[mock]
    assert trace.meta.workload_id == wid
    assert trace.meta.condition == cond
    assert trace.meta.sim == "mock@0"
    assert trace.meta.schedule_entries == entries


def test_events_are_yielded_in_order_with_counts(fixture_dir):
    events = list(read_trace(fixture_dir("mock-media") / "trace.jsonl"))
    kinds = [e["event"] for e in events]
    assert "meta" not in kinds                      # the header is not an event
    assert kinds.count("config_applied") == 2
    assert kinds.count("task_arrive") == 3
    assert kinds.count("task_end") == 3
    assert kinds.count("ready") == 10                # the skipped tick has no line
    assert kinds.count("deadline") == 8
    times = [e["t"] for e in events]
    assert times == sorted(times)


def test_gzip_and_plain_read_identically(fixture_dir, tmp_path):
    plain = fixture_dir("mock-chain") / "trace.jsonl"
    gz = tmp_path / "trace.jsonl.gz"
    with gzip.open(gz, "wb") as f:
        f.write(plain.read_bytes())
    assert list(read_trace(gz)) == list(read_trace(plain))
    assert read_trace(gz).meta == read_trace(plain).meta


def test_x_prefixed_lines_are_ignored(fixture_dir, tmp_path):
    src = (fixture_dir("mock-office") / "trace.jsonl").read_text().splitlines()
    src.insert(3, json.dumps({"event": "x_mlfq_boost", "t": 0, "queue": 2}))
    src.insert(9, json.dumps({"event": "x_debug", "anything": [1, 2]}))
    p = tmp_path / "trace.jsonl"
    p.write_text("\n".join(src) + "\n")
    assert list(read_trace(p)) == list(read_trace(fixture_dir("mock-office") / "trace.jsonl"))


def test_sha256_is_of_the_file_bytes(fixture_dir):
    import hashlib
    p = fixture_dir("mock-p1a") / "trace.jsonl"
    assert read_trace(p).sha256 == hashlib.sha256(p.read_bytes()).hexdigest()


def _write(tmp_path, lines):
    p = tmp_path / "trace.jsonl"
    p.write_text("\n".join(json.dumps(l) for l in lines) + "\n")
    return p


HEADER = {"event": "meta", "workload_id": "w", "condition": "fixed",
          "sim": "mock@0", "schedule_entries": 1}


def test_missing_header_is_refused(tmp_path):
    p = _write(tmp_path, [{"event": "config_applied", "t": 0, "index": 0,
                           "algorithm": "MLFQ", "provenance": "fallback"}])
    with pytest.raises(TraceError, match="line 1"):
        read_trace(p)


def test_unknown_event_type_is_refused(tmp_path):
    p = _write(tmp_path, [HEADER, {"event": "context_switch", "t": 5, "task": "a"}])
    with pytest.raises(TraceError, match="line 2"):
        list(read_trace(p))


def test_missing_required_field_is_refused(tmp_path):
    p = _write(tmp_path, [HEADER, {"event": "ready", "t": 5, "task": "a"}])  # no cause
    with pytest.raises(TraceError, match="cause"):
        list(read_trace(p))


def test_bad_enum_value_is_refused(tmp_path):
    p = _write(tmp_path, [HEADER, {"event": "run_end", "t": 5, "task": "a",
                                   "reason": "killed"}])
    with pytest.raises(TraceError, match="reason"):
        list(read_trace(p))


def test_out_of_order_line_is_refused(tmp_path):
    p = _write(tmp_path, [HEADER,
                          {"event": "task_arrive", "t": 10, "task": "a", "source": "file"},
                          {"event": "ready", "t": 9, "task": "a", "cause": "arrive"}])
    with pytest.raises(TraceError, match="line 3"):
        list(read_trace(p))


def test_reserved_task_id_in_trace_is_refused(tmp_path):
    p = _write(tmp_path, [HEADER, {"event": "task_arrive", "t": 0, "task": "lane",
                                   "source": "file"}])
    with pytest.raises(TraceError, match="reserved"):
        list(read_trace(p))


# --------------------------------------------------------------- run file

EXPECTED_T_END = {"mock-office": 60000, "mock-media": 95000,
                  "mock-p1a": 120000, "mock-chain": 50000,
    "mock-switch": 100000, "mock-wakes": 20000,
}


@pytest.mark.parametrize("mock", MOCKS)
def test_t_end_is_the_largest_pinned_time(fixture_dir, mock):
    run = read_run_file(fixture_dir(mock) / "run.json")
    assert run.workload_id == mock
    assert run.t_end == EXPECTED_T_END[mock]


def test_chain_topology_follows_wake_targets(fixture_dir):
    run = read_run_file(fixture_dir("mock-chain") / "run.json")
    assert run.chains == [["input", "engine", "display"]]
    media = read_run_file(fixture_dir("mock-media") / "run.json")
    assert sorted(media.chains) == [["music"], ["video"]]
    for mock in ("mock-office", "mock-p1a"):
        assert read_run_file(fixture_dir(mock) / "run.json").chains == []


def test_a_chain_holds_every_member_of_a_fan_before_its_join_and_the_tail_last(tmp_path):
    """Metrics doc §3 (13.3 spec, decision 2): the game chain's wineserver wakes a fan, each member wakes the join on
    its own `event:` channel of the join's; the chain is the head and every task its stages wake, breadth first, and
    the join's WAITs read `edge`."""
    def task(tid, body):
        return {"op": "arrive", "t": 0, "id": tid, "name": tid, "declared_class": "normal", "depart": 1000,
                "program": [{"op": "LOOP", "count": "unbounded", "body": body}]}
    fan = ["g.f1", "g.f2"]
    doc = {"meta": {"id": "w"}, "ground_truth": [], "focus": [], "events": [
        task("g.head", [{"op": "TIMER", "period_us": 100}, {"op": "RUN", "us": 1}, {"op": "WAKE", "target": "g.ws"}]),
        task("g.ws", [{"op": "WAIT", "channel": "chain:g.ws"}, {"op": "RUN", "us": 1}] +
             [{"op": "WAKE", "target": f} for f in fan]),
        *[task(f, [{"op": "WAIT", "channel": f"chain:{f}"}, {"op": "RUN", "us": 1},
                   {"op": "WAKE", "target": "g.join", "channel": f"event:g.join@{f}"}]) for f in fan],
        task("g.join", [{"op": "WAIT", "channel": f"event:g.join@{f}"} for f in fan] +
             [{"op": "RUN", "us": 1}, {"op": "WAKE", "target": "g.tail"}]),
        task("g.tail", [{"op": "WAIT", "channel": "chain:g.tail"}, {"op": "RUN", "us": 1}])]}
    path = tmp_path / "w.json"
    path.write_text(json.dumps(doc))
    run = read_run_file(path)
    assert run.chains == [["g.head", "g.ws", "g.f1", "g.f2", "g.join", "g.tail"]]
    assert list(itertools.islice(run.tasks["g.join"].wait_channels(), 3)) == ["edge", "edge", "edge"]
    assert run.event_wakes == {}


def test_periods_are_read_for_chain_heads(fixture_dir):
    run = read_run_file(fixture_dir("mock-media") / "run.json")
    assert run.tasks["video"].period_us == 16667
    assert run.tasks["music"].period_us == 50000
    chain = read_run_file(fixture_dir("mock-chain") / "run.json")
    assert chain.tasks["input"].period_us == 16667
    assert chain.tasks["engine"].period_us is None


def test_demand_is_finite_run_total_or_absent(fixture_dir):
    office = read_run_file(fixture_dir("mock-office") / "run.json")
    assert office.tasks["writer"].demand == 16000
    assert office.tasks["browser"].demand == 0
    media = read_run_file(fixture_dir("mock-media") / "run.json")
    assert media.tasks["video"].demand is None          # unbounded LOOP
    assert media.tasks["scan"].demand == 46666
    p1a = read_run_file(fixture_dir("mock-p1a") / "run.json")
    assert p1a.tasks["hog"].demand == 90000


def test_input_wake_times_are_read_per_target(fixture_dir):
    run = read_run_file(fixture_dir("mock-p1a") / "run.json")
    assert run.input_wakes == {"editor": [8000, 30000, 54500, 71000]}


def test_input_wakes_count_the_input_channel_only(tmp_path):
    """9.5 D74: a measured timer wake is an exogenous wake event on the task's
    timer channel; the stimuli are the input channel's events alone."""
    p = tmp_path / "run.json"
    p.write_text(json.dumps({"workload_id": "w", "events": [
        {"op": "arrive", "t": 0, "id": "e", "name": "code", "depart": 100,
         "program": [{"op": "WAIT", "channel": "input:e"}, {"op": "WAIT", "channel": "timer:e"},
                     {"op": "WAIT", "channel": "timer:e"}, {"op": "WAIT", "channel": "input:e"}]},
        {"op": "arrive", "t": 0, "id": "d", "name": "dbus-daemon", "depart": 100,
         "program": [{"op": "WAIT", "channel": "timer:d"}, {"op": "WAIT", "channel": "event:d"}]},
        {"op": "wake", "t": 10, "channel": "input:e", "target": "e"},
        {"op": "wake", "t": 20, "channel": "timer:e", "target": "e"},
        {"op": "wake", "t": 30, "channel": "timer:e", "target": "e"},
        {"op": "wake", "t": 40, "channel": "input:e", "target": "e"},
        {"op": "wake", "t": 50, "channel": "timer:d", "target": "d"},
        {"op": "wake", "t": 60, "channel": "event:d", "target": "d"},
    ]}))
    run = read_run_file(p)
    assert run.input_wakes == {"e": [10, 40]}
    assert run.timer_wakes == {"e": [20, 30], "d": [50]}     # app_latency's timer-channel wake events (metrics doc §6.13)
    assert run.event_wakes == {"d": [60]}                    # and its event-channel ones (2026-10-31, decision 4)
    assert run.tasks["e"].first_op == "WAIT"


def test_wait_channels_follow_program_order_through_loops(tmp_path):
    """A task's WAITs complete in program order (metrics doc §11, items 1–2), so
    the reader gives each WAIT's channel kind — the name before its colon — in
    that order, repeating a bounded LOOP's body and an unbounded one's forever."""
    p = tmp_path / "run.json"
    p.write_text(json.dumps({"workload_id": "w", "events": [
        {"op": "arrive", "t": 0, "id": "e", "name": "code", "depart": 100,
         "program": [{"op": "WAIT", "channel": "timer:e"}, {"op": "RUN", "us": 5},
                     {"op": "LOOP", "count": 2, "body": [
                         {"op": "WAIT", "channel": "input:e"}, {"op": "RUN", "us": 5},
                         {"op": "WAIT", "channel": "timer:e"}]},
                     {"op": "LOOP", "count": 3, "body": [{"op": "RUN", "us": 5}]},
                     {"op": "SLEEP", "us": 10},
                     {"op": "WAIT", "channel": "children:e"}]},
        {"op": "arrive", "t": 0, "id": "stage", "name": "game.exe", "depart": 100,
         "program": [{"op": "LOOP", "count": "unbounded", "body": [
             {"op": "WAIT", "channel": "chain:stage"}, {"op": "RUN", "us": 5}]}]},
        {"op": "arrive", "t": 0, "id": "hog", "name": "python3",
         "program": [{"op": "RUN", "us": 50}, {"op": "EXIT"}]},
    ]}))
    run = read_run_file(p)
    assert list(run.tasks["e"].wait_channels()) == [
        "timer", "input", "timer", "input", "timer", "children"]
    assert list(itertools.islice(run.tasks["stage"].wait_channels(), 4)) == ["chain"] * 4
    assert list(run.tasks["hog"].wait_channels()) == []


def test_spawn_table_children_are_tasks_with_demand(tmp_path):
    run_file = {"workload_id": "w", "events": [
        {"op": "arrive", "t": 0, "id": "build", "name": "make", "fork_cap": 2,
         "program": [{"op": "RUN", "us": 100}, {"op": "FORK"},
                     {"op": "RUN", "us": 100}, {"op": "FORK"},
                     {"op": "WAIT", "channel": "children:build"}, {"op": "EXIT"}],
         "spawn_table": [
             {"id": "build.c1", "name": "cc1",
              "program": [{"op": "RUN", "us": 500}, {"op": "EXIT"}]},
             {"id": "build.c2", "name": "cc1",
              "program": [{"op": "RUN", "us": 700}, {"op": "SLEEP", "us": 10},
                          {"op": "RUN", "us": 5}, {"op": "EXIT"}]}]},
        {"op": "arrive", "t": 0, "id": "editor", "name": "code", "depart": 5000,
         "program": [{"op": "LOOP", "count": 3,
                      "body": [{"op": "WAIT", "channel": "input:editor"},
                               {"op": "RUN", "us": 40}]}]},
        {"op": "wake", "t": 1000, "channel": "input:editor", "target": "editor"},
    ]}
    p = tmp_path / "run.json"
    p.write_text(json.dumps(run_file))
    run = read_run_file(p)
    assert run.t_end == 5000
    assert run.tasks["build"].demand == 200
    assert run.tasks["build.c1"].demand == 500
    assert run.tasks["build.c1"].arrive is None      # a spawn-table child has no pinned arrival
    assert run.tasks["build.c2"].demand == 705
    assert run.tasks["editor"].demand == 120                 # bounded LOOP
    assert run.tasks["build"].arrive == 0


def test_reserved_task_id_in_run_file_is_refused(tmp_path):
    for name in RESERVED_ENTITIES:
        p = tmp_path / f"{name}.json"
        p.write_text(json.dumps({"workload_id": "w", "events": [
            {"op": "arrive", "t": 0, "id": name, "name": "x", "program": [{"op": "EXIT"}]}]}))
        with pytest.raises(RunFileError, match="reserved"):
            read_run_file(p)


# --------------------------------------------------------- config schedule

def test_config_schedule_entries_are_read_by_index(fixture_dir):
    sched = read_config_schedule(fixture_dir("mock-switch") / "config-schedule.json")
    assert sched.workload_id == "mock-switch"
    assert sched.condition == "llm_algo"
    assert [e.index for e in sched.entries] == [0, 1, 2, 3]
    assert [e.algorithm for e in sched.entries] == ["MLFQ", "MLFQ", "FIFO", "MLFQ"]
    assert [e.t_us for e in sched.entries] == [0, 600, 10600, 40600]
    assert sched.entries[3].params == {"num_queues": 3, "timeslice_us": 2000,
                                       "timeslice_growth": 2, "boost_interval_us": 20000}
    assert sched.entries[2].params == {}
    assert sched.entries[2].batch_bandwidth_cap == 0.15
    assert sched.entries[0].provenance == "fallback"
    assert sched.entry(3).algorithm == "MLFQ"
    assert sched.entry(7) is None


def test_config_schedule_refuses_a_malformed_file(tmp_path):
    bad = tmp_path / "s.json"
    bad.write_text(json.dumps({"workload_id": "w", "condition": "fixed"}))
    with pytest.raises(ScheduleError, match="schedule"):
        read_config_schedule(bad)
    bad.write_text(json.dumps({"workload_id": "w", "condition": "fixed",
                               "schedule": [{"t_us": 0, "provenance": "fallback"}]}))
    with pytest.raises(ScheduleError, match="config"):
        read_config_schedule(bad)
    bad.write_text(json.dumps({"workload_id": "w", "condition": "fixed",
                               "schedule": [{"t_us": 0, "provenance": "fallback",
                                             "config": {"algorithm": "RR", "params": {}}}]}))
    with pytest.raises(ScheduleError, match="algorithm"):
        read_config_schedule(bad)


# ------------------------------------------------------- recognition log (8.3)

from harness.reader import LogError, read_recognition_log  # noqa: E402


def test_recognition_log_reads_the_query_sequence(fixture_dir):
    log = read_recognition_log(fixture_dir("mock-guards") / "recognition-log.json")
    assert log.workload_id == "mock-guards" and log.condition == "llm_vocab"
    assert [q.t_set_change for q in log.queries] == [0, 50000, 100000, 3000000]
    assert [q.validation for q in log.queries] == ["unmodified", "held", "clamped", "unmodified"]
    assert [q.latency_us for q in log.queries] == [600, 40000, 600, 600]


def test_recognition_log_without_queries_is_refused(tmp_path):
    p = tmp_path / "log.json"
    p.write_text(json.dumps({"workload_id": "w", "condition": "oracle"}))
    with pytest.raises(LogError, match="queries"):
        read_recognition_log(p)


def test_recognition_log_bad_validation_is_refused(tmp_path):
    p = tmp_path / "log.json"
    p.write_text(json.dumps({"workload_id": "w", "condition": "oracle", "queries": [
        {"t_set_change": 0, "telemetry": {"t_us": 0, "processes": []},
         "proposal": None, "validation": "rejected", "latency_us": 0}]}))
    with pytest.raises(LogError, match="query 0.*validation"):
        read_recognition_log(p)


def test_recognition_log_missing_t_set_change_is_refused(tmp_path):
    p = tmp_path / "log.json"
    p.write_text(json.dumps({"workload_id": "w", "condition": "oracle", "queries": [
        {"telemetry": {"t_us": 0, "processes": []}, "proposal": None,
         "validation": "held", "latency_us": 0}]}))
    with pytest.raises(LogError, match="query 0.*t_set_change"):
        read_recognition_log(p)


def test_a_replayed_application_is_read_with_its_delivering_and_serving_threads(tmp_path):
    """13.3 (changelog D3, D9): thread tasks carry `process`, `<instance>:<role>#<rank>`; the thread the keystrokes
    wake delivers, the one waiting on its own input channel with none serves and its WAITs there read `serve`; a
    channel named for its waker is a hop (`input:`) or an edge (`event:`)."""
    wait = lambda ch: {"op": "WAIT", "channel": ch}
    doc = {"meta": {"id": "w"}, "ground_truth": [], "focus": [], "events": [
        {"op": "arrive", "t": 0, "id": "e.t000", "name": "code", "declared_class": "normal", "process": "e:main#0",
         "program": [wait("input:e.t000"), {"op": "WAKE", "target": "e.t001", "channel": "input:e.t001@e.t000"},
                     wait("event:e.t000")]},
        {"op": "arrive", "t": 0, "id": "e.t001", "name": "Compositor", "declared_class": "normal",
         "process": "e:renderer#0", "program": [wait("input:e.t001@e.t000"), wait("event:e.t001@e.t002"),
                                                 wait("event:e.t001")]},
        {"op": "arrive", "t": 0, "id": "e.t002", "name": "code", "declared_class": "normal", "process": "e:renderer#0",
         "program": [wait("input:e.t002"), wait("event:e.t002")]},
        {"op": "wake", "t": 100, "target": "e.t000", "channel": "input:e.t000"}]}
    path = tmp_path / "w.json"
    path.write_text(json.dumps(doc))
    run = read_run_file(path)
    assert run.apps == {"e": {"deliver": "e.t000", "serve": "e.t002", "app_serve": None,
                              "threads": ["e.t000", "e.t001", "e.t002"], "job": False}}
    assert list(run.tasks["e.t001"].wait_channels()) == ["hop", "edge", "event"]
    assert list(run.tasks["e.t002"].wait_channels()) == ["serve", "event"]
    assert list(run.tasks["e.t000"].wait_channels()) == ["input", "event"] and run.chains == []


def test_a_replayed_applications_app_channels_are_read_as_one_family(tmp_path):
    """13.3 changelog D17: an outside event other than a keystroke, and the input-serving thread's timer wake, is an
    exogenous wake on an `app:` channel — `app:<task>@in` off the input-serving thread, `app:<task>` on it — each
    gathered in `app_wakes` by the thread it wakes; the thread waiting on its own `app:` channel serves them, the hop
    into its served run on that channel too, and a hop or a seed off it reads `apphop`."""
    wait = lambda ch: {"op": "WAIT", "channel": ch}
    doc = {"meta": {"id": "w"}, "ground_truth": [], "focus": [], "events": [
        {"op": "arrive", "t": 0, "id": "k.t000", "name": "QXcbEventQueue", "declared_class": "normal",
         "process": "k:kdenlive#0", "program": [wait("app:k.t000@in"),
                                                {"op": "WAKE", "target": "k.t001", "channel": "app:k.t001"},
                                                wait("event:k.t000")]},
        {"op": "arrive", "t": 0, "id": "k.t001", "name": "kdenlive", "declared_class": "normal",
         "process": "k:kdenlive#0", "program": [wait("app:k.t001"), wait("app:k.t001"), wait("event:k.t001")]},
        {"op": "wake", "t": 50, "target": "k.t001", "channel": "app:k.t001"},
        {"op": "wake", "t": 100, "target": "k.t000", "channel": "app:k.t000@in"}]}
    path = tmp_path / "w.json"
    path.write_text(json.dumps(doc))
    run = read_run_file(path)
    assert run.app_wakes == {"k.t001": [50], "k.t000": [100]} and run.event_wakes == {} and run.input_wakes == {}
    assert run.apps["k"]["app_serve"] == "k.t001" and run.apps["k"]["serve"] is None
    assert list(run.tasks["k.t000"].wait_channels()) == ["apphop", "event"]
    assert list(run.tasks["k.t001"].wait_channels()) == ["app", "app", "event"]


def test_a_wait_until_reads_as_a_wait_on_its_event_channel_and_a_wake_at_t(tmp_path):
    """13.3 changelog D14: a WAIT_UNTIL(t) is what it stands for, a WAIT on `event:<task>` and an exogenous wake on
    it at t (the simulator's stage AH), so every term and guard reads it as before."""
    doc = {"meta": {"id": "w"}, "ground_truth": [], "focus": [], "events": [
        {"op": "arrive", "t": 0, "id": "e.t000", "name": "code", "declared_class": "normal", "process": "e:main#0",
         "depart": 1000, "program": [{"op": "WAIT_UNTIL", "t": 100}, {"op": "RUN", "us": 5},
                                     {"op": "WAIT_UNTIL", "t": 300}, {"op": "RUN", "us": 5},
                                     {"op": "WAIT", "channel": "event:e.t000"}]}]}
    path = tmp_path / "w.json"
    path.write_text(json.dumps(doc))
    run = read_run_file(path)
    assert run.event_wakes == {"e.t000": [100, 300]}
    assert list(run.tasks["e.t000"].wait_channels()) == ["event", "event", "event"]
    assert run.tasks["e.t000"].first_op == "WAIT"


def test_a_replayed_application_whose_every_thread_exits_is_a_batch_job(tmp_path):
    """13.3 D31: every thread task's program ends in EXIT — a replayed batch job, its lifetime rows its instance's."""
    doc = {"meta": {"id": "w"}, "ground_truth": [], "focus": [], "events": [
        {"op": "arrive", "t": 0, "id": "b.t000", "name": "enc", "declared_class": "normal", "process": "b:enc#0",
         "program": [{"op": "RUN", "us": 10}, {"op": "WAKE", "target": "b.t001", "channel": "event:b.t001@b.t000"},
                     {"op": "EXIT"}]},
        {"op": "arrive", "t": 0, "id": "b.t001", "name": "worker", "declared_class": "normal", "process": "b:enc#0",
         "program": [{"op": "WAIT", "channel": "event:b.t001@b.t000"}, {"op": "RUN", "us": 10}, {"op": "SLEEP", "us": 5},
                     {"op": "RUN", "us": 10}, {"op": "EXIT"}]}]}
    path = tmp_path / "w.json"
    path.write_text(json.dumps(doc))
    assert read_run_file(path).apps["b"]["job"] is True
