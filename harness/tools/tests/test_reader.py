"""The readers: a workload file as a stream, what the measures need of it, a solo view, the trace."""

import gzip
import json

import pytest

from conftest import TYPED, built, canonical, front, record_of
from harness import index as idx
from harness import reader

PROCESSES = [{"pid": 1, "ppid": None, "name": "systemd", "cmdline": "/sbin/init", "t_arrive": 0},
             {"pid": 10, "ppid": 1, "name": "ed", "cmdline": "ed", "t_arrive": 0, "t_depart": 1000},
             {"pid": 20, "ppid": 1, "name": "job", "cmdline": "job", "t_arrive": 100}]


def hand_file(events=None):
    """An editor of two threads — one the keystrokes wake, one that serves them and the editor's other outside
    events — and a job of one thread."""
    events = events if events is not None else [
        {"op": "arrive", "t": 0, "id": "ed.t1", "name": "ed", "process": 10, "depart": 1000, "program": [
            {"op": "WAIT", "channel": "input:ed.t1"}, {"op": "RUN", "us": 2},
            {"op": "WAKE", "target": "ed.t2", "channel": "input:ed.t2"}, {"op": "WAIT", "channel": "input:ed.t1"}]},
        {"op": "arrive", "t": 0, "id": "ed.t2", "name": "ed", "process": 10, "depart": 1000, "program": [
            {"op": "WAIT", "channel": "input:ed.t2"}, {"op": "RUN", "us": 5}, {"op": "WAIT", "channel": "app:ed.t2"},
            {"op": "RUN", "us": 3}, {"op": "WAIT_UNTIL", "t": 900}, {"op": "WAIT", "channel": "app:ed.t2"}]},
        {"op": "arrive", "t": 100, "id": "job", "name": "job", "process": 20,
         "program": [{"op": "RUN", "us": 300}, {"op": "EXIT"}]},
        {"op": "wake", "t": 200, "channel": "input:ed.t1", "target": "ed.t1"},
        {"op": "wake", "t": 400, "channel": "app:ed.t2", "target": "ed.t2"}]
    return {"events": events, "focus": [{"pid": 10, "t_start": 0, "t_end": 1000}],
            "ground_truth": [{"pid": 20, "entry": "job", "label": "waited for"}],
            "meta": {"id": "hand--alone", "duration_us": 1000}, "processes": PROCESSES}


RECORD = record_of(front("ed", "keys"), [{"start": ["job"], "label": idx.WAITED}])


@pytest.mark.parametrize("chunk", [16, 64, 1 << 22])
def test_a_file_is_read_one_event_at_a_time_in_the_bytes_it_holds(tmp_path, chunk):
    doc = hand_file()
    path = tmp_path / "w.json"
    path.write_text(canonical(doc))
    pieces = list(reader.stream(path, chunk=chunk))
    events = [p for p in pieces if p[0] == "event"]
    assert [e[1] for e in events] == doc["events"]
    assert '{"events":[' + ",".join(e[2] for e in events) + "]" + pieces[-1][2] == canonical(doc)
    assert pieces[-1][0] == "tail" and set(pieces[-1][1]) == {"focus", "ground_truth", "meta", "processes"}


def test_a_file_with_no_event_and_a_file_that_is_not_canonical(tmp_path):
    path = tmp_path / "w.json"
    path.write_text(canonical(hand_file(events=[])))
    assert [p[0] for p in reader.stream(path)] == ["tail"]
    path.write_text(json.dumps(hand_file(), indent=1))
    with pytest.raises(reader.WorkloadError, match="not a canonical workload file"):
        list(reader.stream(path))
    path.write_text(canonical(hand_file())[:200])
    with pytest.raises(reader.WorkloadError, match="ends inside"):
        list(reader.stream(path))


def test_what_the_measures_need_of_a_file(tmp_path):
    path = tmp_path / "w.json"
    path.write_text(canonical(hand_file()))
    info = reader.prepare(path, RECORD)
    assert (info.id, info.duration_us) == ("hand--alone", 1000)
    assert info.thread_pids == [10, 20] and info.app_pids == {"app:ed": [10]}
    inst = info.instances["app:ed"]["ed"]
    assert (inst.deliver, inst.serve, inst.app_serve) == ("ed.t1", "ed.t2", "ed.t2")
    assert (inst.input_wakes, inst.app_wakes) == ([200], [400])
    # the serving thread's WAITs in program order: its own input channel is where a keystroke's service starts,
    # and a WAIT_UNTIL is a wait on its event channel
    assert set(info.threads) == {"ed.t2"}
    assert list(reader.expand(info.threads["ed.t2"].waits)) == ["serve", "app", "event", "app"]
    assert reader.FileInfo.from_json(json.loads(json.dumps(info.to_json()))) == info


def test_a_thread_the_keystrokes_wake_serves_them_itself_where_no_other_does(tmp_path):
    doc = hand_file()
    doc["events"] = [doc["events"][0], doc["events"][3]]
    doc["events"][0]["program"] = [{"op": "WAIT", "channel": "input:ed.t1"}, {"op": "RUN", "us": 2},
                                   {"op": "WAIT", "channel": "input:ed.t1"}]
    path = tmp_path / "w.json"
    path.write_text(canonical(doc))
    info = reader.prepare(path, record_of(front("ed", "keys")))
    inst = info.instances["app:ed"]["ed"]
    assert inst.deliver == inst.serve == "ed.t1"
    assert list(reader.expand(info.threads["ed.t1"].waits)) == ["input", "input"]


def test_a_solo_view_holds_the_work_alone_and_the_rest_of_the_file_as_it_is(tmp_path):
    doc = hand_file()
    path = tmp_path / "w.json"
    path.write_text(canonical(doc))
    views = {"app:ed": tmp_path / "ed.json", "job:job": tmp_path / "job.json"}
    reader.prepare(path, RECORD, views)
    ed, job = (json.loads(views[k].read_text()) for k in ("app:ed", "job:job"))
    assert ed["events"] == [e for e in doc["events"] if e.get("id", e.get("target")).startswith("ed.")]
    assert job["events"] == [doc["events"][2]]
    for view in (ed, job):          # the process table whole: a pid stands for the process it stands for in the file
        assert {k: view[k] for k in view if k != "events"} == {k: doc[k] for k in doc if k != "events"}
    assert views["job:job"].read_text() == canonical(job)


def test_a_work_that_wakes_a_thread_of_another_cannot_be_run_alone(tmp_path):
    doc = hand_file()
    doc["events"][2]["program"].insert(1, {"op": "WAKE", "target": "ed.t2", "channel": "app:ed.t2"})
    path = tmp_path / "w.json"
    path.write_text(canonical(doc))
    with pytest.raises(reader.WorkloadError, match="wakes ed.t2, which is not of it"):
        reader.prepare(path, RECORD, {"job:job": tmp_path / "job.json"})


HEADER = {"event": "meta", "workload_id": "hand--alone", "condition": "linux_default", "sim": "mock-simulator@5",
          "schedule_entries": 0, "base_slice_us": 700, "context_switch_us": 2}


def write_trace(path, lines):
    opener = gzip.open if str(path).endswith(".gz") else open
    with opener(path, "wt", encoding="utf-8") as f:
        for line in [HEADER, *lines]:
            f.write(json.dumps(line) + "\n")
    return path


@pytest.mark.parametrize("name", ["t.jsonl", "t.jsonl.gz"])
def test_the_trace_s_lines_of_the_new_contracts_are_read(tmp_path, name):
    lines = [{"event": "task_arrive", "t": 0, "task": "a", "source": "file"},
             {"event": "config_applied", "t": 5, "index": 0, "ignored": [7]},
             {"event": "x_debug", "t": 6, "anything": 1},
             {"event": "task_end", "t": 9, "task": "a", "reason": "exit"},
             {"event": "process_end", "t": 9, "pid": 20}]
    trace = reader.read_trace(write_trace(tmp_path / name, lines))
    assert (trace.meta.base_slice_us, trace.meta.context_switch_us, trace.meta.sim) == (700, 2, "mock-simulator@5")
    assert [e["event"] for e in trace] == ["task_arrive", "config_applied", "task_end", "process_end"]


@pytest.mark.parametrize("line, why", [
    ({"event": "config_applied", "t": 5, "index": 0, "algorithm": "MLFQ", "provenance": "unmodified"}, "missing 'ignored'"),
    ({"event": "process_end", "t": 5}, "missing 'pid'"),
    ({"event": "swap", "t": 5}, "unknown event"),
    ({"event": "ready", "t": 5, "task": "a", "cause": "magic"}, "not in"),
    ({"event": "run_start", "t": -1, "task": "a"}, "precedes"),
])
def test_a_line_that_is_not_of_the_format_refuses_the_trace(tmp_path, line, why):
    path = write_trace(tmp_path / "t.jsonl", [{"event": "run_start", "t": 0, "task": "a"}, line])
    with pytest.raises(reader.TraceError, match=why):
        list(reader.read_trace(path))


def test_a_header_without_the_run_s_settings_refuses_the_trace(tmp_path):
    path = tmp_path / "t.jsonl"
    path.write_text(json.dumps({k: v for k, v in HEADER.items() if k != "base_slice_us"}) + "\n")
    with pytest.raises(reader.TraceError, match="base_slice_us"):
        reader.read_trace(path)


def test_two_schedules_of_the_same_entries_are_one_run():
    a = {"workload_id": "w", "condition": "focus_rule", "base_slice_us": 700, "context_switch_us": 2,
         "schedule": [{"t_us": 0, "set": [{"pid": 3, "nice": -5}]}]}
    b = {**a, "condition": "combined_rule"}
    assert reader.schedule_key(a) == reader.schedule_key(b)
    assert reader.schedule_key(a) != reader.schedule_key({**a, "schedule": []})


def test_an_application_alone_is_its_own_solo_view(tmp_path, index):
    """A file that holds the work and nothing else: the solo view is the file, byte for byte, so its solo run is its
    Linux default run and its harm is exactly zero (metrics doc §5)."""
    path = built(TYPED)
    view = tmp_path / "solo.json"
    reader.prepare(path, index[TYPED], {index[TYPED].scored()[0].key: view})
    assert reader.sha256_file(view) == reader.sha256_file(path)


def test_the_two_files_of_a_situation_hold_the_same_work(tmp_path, index):
    """14.11 spec, decision 2: a work's threads and wakes are the same with nothing else open and with every other
    application open behind, so the two levels share one solo run."""
    alone, with_others = built("code--alone"), built("code--open")
    views = {}
    for level, path in (("alone", alone), ("open", with_others)):
        views[level] = tmp_path / f"{level}.json"
        reader.prepare(path, index[f"code--{level}"], {"app:code": views[level]})
    events = {level: [text for what, _obj, text in reader.stream(v) if what == "event"] for level, v in views.items()}
    assert events["alone"] == events["open"] and len(events["alone"]) > 1000
