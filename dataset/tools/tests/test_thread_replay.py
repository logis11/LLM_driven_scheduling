"""Per-thread replay compiled (13.3 spec, decisions 4–10; changelog D2–D8): the segments and slices a task draws,
each run's wait and its WAKEs on the channels D3 and D7 give, a keystroke's chain on `input:` channels with D4's
placed hops, and the file the linter takes."""

import gzip
import json
import types

import pytest

from wlc import compiler, threads
from wlc.linter import lint_canonical

D, C, S, U = (["main", 0, "code", 0], ["renderer", 0, "Compositor", 0], ["renderer", 0, "code", 0],
              ["utility", 0, "Worker", 0])
ID = {"D": "e.t000", "C": "e.t001", "S": "e.t002", "U": "e.t003"}   # the keys' order


def _stream():
    procs = [{"pid": 10, "kind": "main", "rank": 0, "comm": "code"}, {"pid": 20, "kind": "renderer", "rank": 0, "comm": "code"},
             {"pid": 30, "kind": "zygote", "rank": 0, "comm": "code"},   # the zygote runs no thread (decision 8)
             {"pid": 40, "kind": "utility", "rank": 0, "comm": "code"}]
    driven = {"span_us": 2000, "busy": [[100, 400], [1000, 1400]], "procs": procs, "threads": [
        {"key": D, "runs": [[100, 100, 50, "x", [[40, 1, 0]]], [1000, 1000, 50, "x", []]]},
        {"key": C, "runs": [[140, 150, 60, 0, [[30, 2, 0]]], [1100, 1100, 50, "swapper", []]]},
        {"key": S, "runs": [[180, 210, 40, 1, [[30, 3, 0]]], [1200, 1200, 40, "swapper", []]]},
        {"key": U, "runs": [[240, 260, 20, 2, []]]}],   # woken by the serving thread, off every keystroke's chain
        "keystrokes": [
            {"i": 1, "kind": "key", "sent": 90, "wake": 100, "how": "served", "seed": [0, 0], "served": [2, 0],
             "hops": [[0, 0, 40, 1, 0, 0, "recorded"], [1, 0, 30, 2, 0, 0, "recorded"]]},
            {"i": 2, "kind": "key", "sent": 990, "wake": 1000, "how": "placed", "seed": [0, 1], "served": [2, 1],
             "hops": [[0, 1, 50, 1, 1, 0, "placed"], [1, 1, 50, 2, 1, 0, "placed"]]}]}
    idle = {"span_us": 1000, "busy": [[500, 600]], "procs": procs, "threads": [{"key": D, "runs": [[500, 500, 20, "swapper", []]]}]}
    return {"repeat": 1, "phases": {"driven": driven, "idle": idle}}


@pytest.fixture
def stream(tmp_path, monkeypatch):
    (tmp_path / "threads").mkdir()
    with gzip.open(tmp_path / "threads" / "s.json.gz", "wt") as f:
        json.dump(_stream(), f)
    monkeypatch.setattr(threads, "CACHE", tmp_path / "threads")
    monkeypatch.setattr(threads, "_REGISTRY", {"e": {"assets": [{"name": "s.json.gz", "repeat": 1,
                                                                 "phases": {"driven": 2000, "idle": 1000}}]}})
    threads._DOCS.clear()
    yield
    threads._DOCS.clear()


TIMELINE = types.SimpleNamespace(seed=1, duration_us=3000, input=[{"from": 0, "to": 2000, "task": "e"}])
TASK = {"id": "e", "name": "code", "archetype": "x", "arrive": 0, "depart": 3000, "count": 1}
PARAMS = {"threads": {"entry": "e", "deliver": D, "serve": S, "sampling": "per-task", "source": "t"}}


def test_a_task_s_lifetime_is_driven_inside_its_input_windows_and_idle_outside():
    """Each segment with the span its slices are drawn over and the draw's key: an idle segment its own, by its
    order; a driven one its window's, or for a window that is a slice of a stream window (9.18 spec, decision 1)
    that window's, so a derived file replays its base's draw over its own span."""
    assert threads.segments(0, 10, [{"from": 2, "to": 5}, {"from": 7, "to": 20}]) == [
        (0, 2, "idle", (0, 2, ("idle", 0))), (2, 5, "driven", (2, 5, ("driven", 0))),
        (5, 7, "idle", (5, 7, ("idle", 1))), (7, 10, "driven", (7, 20, ("driven", 1)))]
    sliced = [{"from": 2, "to": 4, "slice_of": {"from": 2, "to": 9, "index": 0}}]
    assert threads.segments(0, 6, sliced)[1] == (2, 4, "driven", (2, 9, ("driven", 0)))


def test_each_run_waits_on_its_recorded_waker_s_channel_and_the_keystrokes_on_input(stream):
    wakes = []
    ths, head, report, processes = threads.unroll(TIMELINE, TASK, "e", PARAMS, wakes)
    assert processes == [{"id": "e:main#0", "name": "code"}, {"id": "e:renderer#0", "name": "code"},
                         {"id": "e:utility#0", "name": "code"}, {"id": "e:zygote#0", "name": "code"}] and report["focus_process"] == "e:main#0"
    prog = {t.id: t.program for t in ths}
    assert head == ID["D"] and report["serve"] == ID["S"] and report["keystrokes_marked"] == 2
    # the first keystroke: the X wake on input:<deliver>, the recorded hops on the chain's input channels
    assert prog[ID["D"]][:3] == [{"op": "WAIT", "channel": "input:e.t000"}, {"op": "RUN", "us": 40},
                                  {"op": "WAKE", "target": ID["C"], "channel": "input:e.t001@e.t000"}]
    assert prog[ID["C"]][:3] == [{"op": "WAIT", "channel": "input:e.t001@e.t000"}, {"op": "RUN", "us": 30},
                                  {"op": "WAKE", "target": ID["S"], "channel": "input:e.t002"}]
    assert prog[ID["S"]][0] == {"op": "WAIT", "channel": "input:e.t002"}
    # the second: placed hops — a WAKE at the end of the sender's run, a WAIT after the receiver's own
    assert prog[ID["D"]][4:7] == [{"op": "WAIT", "channel": "input:e.t000"}, {"op": "RUN", "us": 50},
                                   {"op": "WAKE", "target": ID["C"], "channel": "input:e.t001@e.t000"}]
    assert prog[ID["C"]][4:8] == [{"op": "WAIT_UNTIL", "t": 1100}, {"op": "WAIT", "channel": "input:e.t001@e.t000"},
                                   {"op": "RUN", "us": 50}, {"op": "WAKE", "target": ID["S"], "channel": "input:e.t002"}]
    # the serving thread's run a timer woke is its own outside event on app:<serve> (D17)
    assert prog[ID["S"]][2:5] == [{"op": "WAIT", "channel": "app:e.t002"}, {"op": "WAIT", "channel": "input:e.t002"},
                                   {"op": "RUN", "us": 40}] and report["timers_marked"] == 1
    # the outside wakes at their recorded times, each a WAIT_UNTIL (D14), the keystrokes' on input:<deliver>; the
    # idle slice after the window places its run at the window's end plus its offset
    # a recorded wake off every keystroke's chain keeps its recorded time, as an outside wake does (D10): no WAKE
    assert prog[ID["U"]] == [{"op": "WAIT_UNTIL", "t": 240}, {"op": "RUN", "us": 20},
                             {"op": "WAIT", "channel": "event:e.t003"}]
    assert not any(i["op"] == "WAKE" and i["target"] == ID["U"] for t in ths for i in t.program)
    assert sorted(wakes) == [(100, ID["D"], "input:e.t000"), (1000, ID["D"], "input:e.t000"),
                             (1200, ID["S"], "app:e.t002")]
    assert [op for op in prog[ID["D"]] if op["op"] == "WAIT_UNTIL"] == [{"op": "WAIT_UNTIL", "t": 2500}]
    assert all(t.program[-1] == {"op": "WAIT", "channel": f"event:{t.id}"} for t in ths)


def test_a_thread_s_outside_waits_take_its_wake_times_in_order_across_a_seam(stream):
    """D14: at a seam the leaving recording runs on past the entering one's start (D2), so a run later in the
    program can be woken earlier; the k-th WAIT_UNTIL takes the k-th of the thread's wake times, the pairing the
    mailbox gave a WAIT on event:<self> and its wakes."""
    timeline = types.SimpleNamespace(seed=1, duration_us=3000, input=[{"from": 0, "to": 1050, "task": "e"}])
    ths, *_ = threads.unroll(timeline, TASK, "e", PARAMS, [])
    for t in ths:
        until = [op["t"] for op in t.program if op["op"] == "WAIT_UNTIL"]
        assert until == sorted(until), (t.id, until)


def test_the_thread_tasks_carry_their_process_and_lint_clean(stream, schema):
    wakes = []
    builds = compiler._thread_tasks(TIMELINE, TASK, "e", {"declared_class": "normal"}, PARAMS, wakes)
    assert {b.process for b in builds} == {"e:main#0", "e:renderer#0", "e:utility#0"} and sum(b.head for b in builds) == 1
    events = [compiler._arrive_event(b) for b in builds] + \
        [{"t": t, "op": "wake", "target": target, "channel": ch} for t, target, ch in wakes]
    events.sort(key=lambda e: (e["t"], e["op"], e.get("id", e.get("target", ""))))
    doc = {"meta": {"id": "t", "derived_from": "t.timeline.yaml@abcdef1",
                    "sampled": {"seed": 1, "archetypes": "archetypes.yaml@abcdef1"}},
           "ground_truth": [], "focus": [{"t_start": 0, "t_end": 3000, "process": "e:main#0"}], "events": events,
           "processes": [{**p, "declared_class": "normal", "t_arrive": 0, "t_depart": 3000}
                         for p in next(b for b in builds if b.head).processes]}
    assert lint_canonical(doc, schema) == []
    # a thread task naming a process the list lacks, a process listed twice, a focus on an unknown process
    bad = json.loads(json.dumps(doc))
    bad["processes"] = bad["processes"][:1] + bad["processes"][:1]
    bad["focus"][0]["process"] = "e:nobody#0"
    errors = lint_canonical(bad, schema)
    assert any("listed more than once" in e for e in errors)
    assert any("'e:renderer#0' is not in the processes list" in e for e in errors)
    assert any("not a listed process" in e for e in errors)


def _phase(span, busy, runs):
    procs = [{"pid": 10, "kind": "main", "rank": 0, "comm": "code"}, {"pid": 20, "kind": "renderer", "rank": 0, "comm": "code"}]
    return {"span_us": span, "busy": busy, "procs": procs, "threads": [{"key": D, "runs": runs}]}


@pytest.fixture
def staged(tmp_path, monkeypatch):
    """A steady stream, a launch stream and one with an operation phase of two recorded operations (D13, D15)."""
    (tmp_path / "threads").mkdir()
    docs = {
        "s.json.gz": {"repeat": 1, "phases": {"idle": _phase(5000, [[100, 200]], [[100, 100, 50, "x", []]])}},
        "l.json.gz": {"repeat": 1, "phases": {"launch": _phase(800, [[0, 300]], [[0, 0, 300, "x", []]])}},
        "o.json.gz": {"repeat": 1, "phases": {"op": {**_phase(4000, [[1000, 1200], [3000, 3400]],
                                                              [[1000, 1000, 200, "x", []], [3000, 3000, 400, "x", []]]),
                                                     "ops": [[1000, 1300, "page-load"], [3000, 3500, "page-load"]]}}}}
    for name, doc in docs.items():
        with gzip.open(tmp_path / "threads" / name, "wt") as f:
            json.dump(doc, f)
    monkeypatch.setattr(threads, "CACHE", tmp_path / "threads")
    monkeypatch.setattr(threads, "_REGISTRY", {"e": {"assets": [
        {"name": "s.json.gz", "repeat": 1, "phases": {"idle": 5000}},
        {"name": "l.json.gz", "repeat": 1, "phases": {"launch": 800}},
        {"name": "o.json.gz", "repeat": 1, "phases": {"op": 4000}}]}})
    threads._DOCS.clear()
    yield
    threads._DOCS.clear()


def test_the_span_left_around_an_operation():
    assert threads._minus(0, 10, [(3, 5), (8, 12)]) == [(0, 3), (5, 8)]
    assert threads._minus(0, 10, []) == [(0, 10)] and threads._minus(4, 6, [(0, 10)]) == []


def test_a_task_arriving_mid_file_replays_a_launch_then_its_steady_state(staged):
    """D13: from its arrival, one launch from the application's exec for the launch's length; then steady. A task at
    0 s starts steady (9.10 D21)."""
    sl = threads.draw_slices("e", 1, "e", 1000, 4000, [])
    assert sl[0] == {"file_from": 1000, "take": 800, "asset": "l.json.gz", "repeat": 1, "phase": "launch", "q": 0,
                     "end": 800}
    assert [s["phase"] for s in sl[1:]] == ["idle"] and sl[1]["file_from"] == 1800
    assert threads.draw_slices("e", 1, "e", 0, 3000, [])[0]["phase"] == "idle"


def test_an_operation_replays_a_recorded_one_from_its_trigger_and_cuts_its_span_out(staged):
    """D15: the operation replays one recorded operation of its name, trigger to completion, at its authored time; the
    segment it falls in is cut around it and re-enters its own draw past it."""
    sl = threads.draw_slices("e", 1, "e", 0, 4000, [], [{"at": 1000, "task": "e", "name": "page-load"}])
    op = next(s for s in sl if s["phase"] == "op")
    assert op["file_from"] == 1000 and op["operation"] == "page-load" and (op["q"], op["take"]) in ((1000, 300), (3000, 500))
    idle = [s for s in sl if s["phase"] == "idle"]
    assert idle[0]["file_from"] == 0 and idle[0]["take"] == 1000
    assert idle[1]["file_from"] == 1000 + op["take"] and idle[1]["q"] >= idle[0]["q"] + 1000 + op["take"]
    with pytest.raises(ValueError, match="records no 'send' operation"):
        threads.draw_slices("e", 1, "e", 0, 4000, [], [{"at": 1000, "task": "e", "name": "send"}])


def _app_unroll(tmp_path, monkeypatch, placed=False):
    """D17: in a phase with no keystroke stream, an injected event whose recorded chain reaches the input-serving
    thread is its own wake on `app:<seed>@in` off that thread, its hop on `app:<serve>`; the serving thread's run a
    timer woke is its own wake on `app:<serve>`; an unserved event, and a run the X server woke with no input
    behind it, keep their recorded times."""
    procs = [{"pid": 10, "kind": "kdenlive", "rank": 0, "comm": "kdenlive"}]
    R, M = ["kdenlive", 0, "QXcbEventQueue", 0], ["kdenlive", 0, "kdenlive", 0]
    driven = {"span_us": 2000, "busy": [[100, 400]], "procs": procs, "threads": [
        {"key": R, "runs": [[100, 100, 10, "x", [[8, 1, 0]]], [300, 300, 10, "x", []]]},
        {"key": M, "runs": [[110, 112, 50, 0, []], [200, 200, 30, "swapper", []], [320, 320, 30, "x", []]]}],
        "events": [{"kind": "x", "seed": [0, 0], "served": [1, 0], "how": "served",
                    "hops": [[0, 0, 8, 1, 0, 0, "recorded"]]},
                   {"kind": "x", "seed": [0, 1], "served": None, "how": "unserved", "hops": []}]}
    if placed:   # D18: the second event's hop placed — a WAKE at the end of the reader's run, the main thread's WAIT
        driven["events"][1] = {"kind": "x", "seed": [0, 1], "served": [1, 2], "how": "placed", "placed": [1],
                               "hops": [[0, 1, 10, 1, 2, 5, "placed"]]}
    (tmp_path / "threads").mkdir()
    with gzip.open(tmp_path / "threads" / "k.json.gz", "wt") as f:
        json.dump({"repeat": 1, "phases": {"driven": driven}}, f)
    monkeypatch.setattr(threads, "CACHE", tmp_path / "threads")
    monkeypatch.setattr(threads, "_REGISTRY", {"k": {"assets": [{"name": "k.json.gz", "repeat": 1,
                                                                 "phases": {"driven": 2000}}]}})
    threads._DOCS.clear()
    tl = types.SimpleNamespace(seed=1, duration_us=1000, input=[{"from": 0, "to": 1000, "task": "k"}])
    task = {"id": "k", "name": "kdenlive", "archetype": "x", "arrive": 0, "depart": 1000, "count": 1}
    params = {"threads": {"entry": "k", "deliver": R, "serve": M, "sampling": "per-task", "source": "t"}}
    wakes = []
    slices = [{"file_from": 0, "take": 1000, "asset": "k.json.gz", "repeat": 1, "phase": "driven", "q": 0, "end": 2000}]
    ths, _head, report, _procs = threads.unroll(tl, task, "k", params, wakes, slices=slices)
    threads._DOCS.clear()
    return {t.key: t.program for t in ths}, wakes, report


def test_an_injected_event_and_a_timer_wake_mark_their_chains_on_app_channels(tmp_path, monkeypatch):
    R, M = ("kdenlive", 0, "QXcbEventQueue", 0), ("kdenlive", 0, "kdenlive", 0)
    prog, wakes, report = _app_unroll(tmp_path, monkeypatch)
    assert prog[R][:3] == [{"op": "WAIT", "channel": "app:k.t000@in"}, {"op": "RUN", "us": 8},
                                  {"op": "WAKE", "target": "k.t001", "channel": "app:k.t001"}]
    assert prog[R][3:5] == [{"op": "RUN", "us": 2}, {"op": "WAIT_UNTIL", "t": 300}]
    assert [op for op in prog[M] if op["op"].startswith("WAIT")][:3] == [
        {"op": "WAIT", "channel": "app:k.t001"}, {"op": "WAIT", "channel": "app:k.t001"},
        {"op": "WAIT_UNTIL", "t": 320}]
    assert sorted(wakes) == [(100, "k.t000", "app:k.t000@in"), (200, "k.t001", "app:k.t001")]
    assert report["events_marked"] == 1 and report["timers_marked"] == 1


def test_an_event_hop_d4_placed_is_a_wake_at_the_sender_s_end_and_a_wait_at_the_receiver_s_offset(tmp_path, monkeypatch):
    """D18: a placed hop of an injected event's chain compiles as a keystroke's: the reader's WAKE on app:<serve> at
    the end of its run, the main thread's WAIT on app:<serve> at its recorded offset into its run."""
    R, M = ("kdenlive", 0, "QXcbEventQueue", 0), ("kdenlive", 0, "kdenlive", 0)
    prog, wakes, report = _app_unroll(tmp_path, monkeypatch, placed=True)
    assert prog[R][4:7] == [{"op": "WAIT", "channel": "app:k.t000@in"}, {"op": "RUN", "us": 10},
                            {"op": "WAKE", "target": "k.t001", "channel": "app:k.t001"}]
    assert prog[M][-5:-1] == [{"op": "WAIT_UNTIL", "t": 320}, {"op": "RUN", "us": 5},
                              {"op": "WAIT", "channel": "app:k.t001"}, {"op": "RUN", "us": 25}]
    assert (300, "k.t000", "app:k.t000@in") in wakes and report["events_marked"] == 2


def test_a_serving_thread_run_whose_chain_starts_at_a_timer_is_found_walking_back_its_wakes():
    """D19: walked back through the recorded wakes between threads, a run of the input-serving thread whose chain
    starts at a run a timer woke (`swapper`) is a timer's row; one whose chain starts at the X server is not."""
    ph = {"threads": [
        {"key": ["main", 0, "Timer", 0], "runs": [[100, 100, 5, "swapper", [[4, 1, 0]]], [500, 500, 5, "x", [[3, 1, 1]]]]},
        {"key": ["main", 0, "main", 0], "runs": [[104, 110, 20, 0, []], [503, 503, 20, 0, []], [900, 900, 9, "swapper", []]]}]}
    assert threads.timer_runs(ph, 1) == {0, 2}


def test_a_keystroke_s_served_run_keeps_its_input_wait_whatever_its_chain_s_origin(stream):
    """D19 beside D3: a run of the input-serving thread a keystroke's chain ends in keeps its WAIT on input:<serve>,
    though its own recorded chain starts at a timer; it carries no timer row."""
    doc = threads._load("s.json.gz")
    ph = doc["phases"]["driven"]
    ph["threads"][2]["runs"][0][3] = "swapper"   # the keystroke's served run, as if a timer woke it
    ph.pop("_timer_runs", None)
    ths, _head, report, _p = threads.unroll(TIMELINE, TASK, "e", PARAMS, [])
    prog = {t.id: t.program for t in ths}
    assert prog[ID["S"]][0] == {"op": "WAIT", "channel": "input:e.t002"} and report["keystrokes_marked"] == 2


def test_a_periodic_entry_marks_its_reference_thread_s_cycle_starts_and_plays_over_its_lifetime(tmp_path, monkeypatch):
    """D22: the `play` phase is drawn over the task's whole lifetime, its input windows aside; each cycle start of the
    reference thread waits on cycle:<thread>, ended by an exogenous wake at its recorded time; its other runs keep
    theirs."""
    procs = [{"pid": 1, "kind": "mpv", "rank": 0, "comm": "mpv"}]
    play = {"span_us": 3000, "busy": [[100, 1000], [1100, 1510], [2100, 2700]], "procs": procs, "threads": [
        {"key": ["mpv", 0, "mpv", 0], "runs": [[90, 90, 5, "swapper", []]]},
        {"key": ["mpv", 0, "vo", 0], "runs": [[100, 100, 900, 0, []], [1100, 1100, 300, 0, []], [1500, 1500, 10, "x", []],
                                               [2100, 2100, 600, 0, []]]}],
        "cycles": [1, [0, 1, 3]]}
    (tmp_path / "threads").mkdir()
    with gzip.open(tmp_path / "threads" / "p.json.gz", "wt") as f:
        json.dump({"repeat": 1, "phases": {"play": play}}, f)
    monkeypatch.setattr(threads, "CACHE", tmp_path / "threads")
    monkeypatch.setattr(threads, "_REGISTRY", {"p": {"assets": [{"name": "p.json.gz", "repeat": 1, "phases": {"play": 3000}}]}})
    threads._DOCS.clear()
    tl = types.SimpleNamespace(seed=1, duration_us=3000, input=[{"from": 0, "to": 1000, "task": "v"}])
    task = {"id": "v", "name": "mpv", "archetype": "x", "arrive": 0, "depart": 3000, "count": 1}
    wakes = []
    ths, head, report, _procs = threads.unroll(tl, task, "v", {"threads": {"entry": "p", "deliver": ["mpv", 0, "mpv", 0],
                                                                         "sampling": "per-task", "source": "t"}}, wakes)
    threads._DOCS.clear()
    vo = next(t for t in ths if t.key[2] == "vo")
    waits = [op for op in vo.program if op["op"].startswith("WAIT")]
    assert [w.get("channel", "until") for w in waits][:4] == [f"cycle:{vo.id}", f"cycle:{vo.id}", "until", f"cycle:{vo.id}"]
    assert report["cycles_marked"] == 3 and {s["phase"] for s in report["slices"]} == {"play"}
    assert sorted(t for t, tg, ch in wakes if ch.startswith("cycle:")) == [100, 1100, 2100] and head == ths[0].id


def test_an_entry_whose_record_carries_one_phase_plays_it_over_its_lifetime(tmp_path, monkeypatch):
    """D27: a desktop client's one recorded phase — here a shown phase — over the whole lifetime, its input windows
    aside, after a launch for a task arriving mid-file."""
    (tmp_path / "threads").mkdir()
    for name, doc in (("s.json.gz", {"repeat": 1, "phases": {"shown": _phase(5000, [[100, 200]], [[100, 100, 50, "x", []]])}}),
                      ("l.json.gz", {"repeat": 1, "phases": {"launch": _phase(800, [[0, 300]], [[0, 0, 300, "x", []]])}})):
        with gzip.open(tmp_path / "threads" / name, "wt") as f:
            json.dump(doc, f)
    monkeypatch.setattr(threads, "CACHE", tmp_path / "threads")
    monkeypatch.setattr(threads, "_REGISTRY", {"g": {"assets": [{"name": "s.json.gz", "repeat": 1, "phases": {"shown": 5000}},
                                                                {"name": "l.json.gz", "repeat": 1, "phases": {"launch": 800}}]}})
    threads._DOCS.clear()
    sl = threads.draw_slices("g", 1, "g", 1000, 4000, [{"from": 2000, "to": 3000}])
    threads._DOCS.clear()
    assert [s["phase"] for s in sl] == ["launch", "shown"] and sl[1]["file_from"] == 1800 and sl[1]["take"] == 2200


# ---- a replayed batch job (D29–D31, D33)

def _job():
    """A job of two threads: the main thread runs, hands off to the worker at 30 µs into its run, sleeps a recorded
    block ended from outside, runs again; the worker's second run is woken by an interrupt the test drops."""
    procs = [{"pid": 7, "kind": "enc", "rank": 0, "comm": "enc"}]
    job = {"span_us": 1000, "busy": [[0, 1000]], "procs": procs, "batch": True, "root": 0, "threads": [
        {"key": ["enc", 0, "enc", 0], "runs": [[0, 0, 100, None, [[30, 1, 0]], 0], [400, 400, 100, "swapper", [], 300]]},
        {"key": ["enc", 0, "worker", 0], "runs": [[30, 100, 200, 0, [], 30], [600, 600, 50, "interrupt", [], 300]]}]}
    return {"repeat": 1, "phases": {"job": job}}


@pytest.fixture
def job(tmp_path, monkeypatch):
    (tmp_path / "threads").mkdir()
    with gzip.open(tmp_path / "threads" / "j.json.gz", "wt") as f:
        json.dump(_job(), f)
    monkeypatch.setattr(threads, "CACHE", tmp_path / "threads")
    monkeypatch.setattr(threads, "_REGISTRY", {"j": {"assets": [{"name": "j.json.gz", "repeat": 1, "phases": {"job": 1000}}]}})
    threads._DOCS.clear()
    yield
    threads._DOCS.clear()


def _batch(total_work):
    tl = types.SimpleNamespace(seed=1, duration_us=5000, input=[])
    task = {"id": "b", "name": "enc", "archetype": "x", "arrive": 0, "depart": None, "count": 1,
            "bind": {"total_work": total_work}}
    return threads.unroll_batch(tl, task, "b", {"threads": {"entry": "j", "sampling": "per-task", "source": "t"}}, [])


def test_a_batch_job_hands_off_by_wake_sleeps_its_other_blocks_and_exits(job):
    """D29: a wake from another thread of the job on an edge is a WAKE at its recorded offset; every other block a
    SLEEP of its recorded length; D31: each thread exits after its last run, the job whole under `whole`."""
    ths, head, report, procs = _batch("whole")
    main, worker = ths
    assert main.program == [{"op": "RUN", "us": 30}, {"op": "WAKE", "target": "b.t001", "channel": "event:b.t001@b.t000"},
                            {"op": "RUN", "us": 70}, {"op": "SLEEP", "us": 300}, {"op": "RUN", "us": 100}, {"op": "EXIT"}]
    assert worker.program == [{"op": "WAIT", "channel": "event:b.t001@b.t000"}, {"op": "RUN", "us": 200},
                              {"op": "SLEEP", "us": 300}, {"op": "RUN", "us": 50}, {"op": "EXIT"}]
    assert head == "b.t000" and report["job_us"] == report["replayed_us"] == 450 and procs == [{"id": "b:enc#0", "name": "enc"}]


def test_a_job_whose_blocks_end_at_their_recorded_time_waits_until_them_from_its_arrival(job):
    """D37: under `blocks: recorded-time` a block no hand-off ends is a WAIT_UNTIL at the run's recorded ready from
    the job's arrival; the hand-off stays a WAIT. Any other value is refused."""
    tl = types.SimpleNamespace(seed=1, duration_us=5000, input=[])
    task = {"id": "b", "name": "enc", "archetype": "x", "arrive": 1000, "depart": None, "count": 1,
            "bind": {"total_work": "whole"}}
    spec = {"entry": "j", "blocks": "recorded-time", "sampling": "per-task", "source": "t"}
    main, worker = threads.unroll_batch(tl, task, "b", {"threads": spec}, [])[0]
    assert main.program == [{"op": "RUN", "us": 30}, {"op": "WAKE", "target": "b.t001", "channel": "event:b.t001@b.t000"},
                            {"op": "RUN", "us": 70}, {"op": "WAIT_UNTIL", "t": 1400}, {"op": "RUN", "us": 100}, {"op": "EXIT"}]
    assert worker.program == [{"op": "WAIT", "channel": "event:b.t001@b.t000"}, {"op": "RUN", "us": 200},
                              {"op": "WAIT_UNTIL", "t": 1600}, {"op": "RUN", "us": 50}, {"op": "EXIT"}]
    with pytest.raises(ValueError, match="blocks"):
        threads.unroll_batch(tl, task, "b", {"threads": {**spec, "blocks": "until"}}, [])


def test_a_design_bound_cuts_the_job_in_the_record_s_order_and_a_fraction_of_whole_scales_its_own_total(job):
    """D30: a duration cuts the job when that much of its CPU, in the order of first schedule-in, is spent; D33: a
    fraction of `whole` is that share of the repeat's own total."""
    ths, _h, report, _p = _batch("0.000250s")
    assert report["replayed_us"] == 250
    assert [op for op in ths[1].program if op["op"] == "RUN"] == [{"op": "RUN", "us": 150}]
    assert ths[0].program[-1] == {"op": "EXIT"} and sum(op["us"] for op in ths[0].program if op["op"] == "RUN") == 100
    assert _batch("0.5 whole")[2]["replayed_us"] == 225
    with pytest.raises(ValueError, match="more than the drawn repeat"):
        _batch("0.001s")


def test_a_hand_off_whose_sending_run_the_cut_leaves_out_sleeps_its_block(job):
    """D29, D30: a kept run woken by a run the cut drops would wait for good; it sleeps its recorded block instead."""
    ths, _h, _r, _p = threads.unroll_batch(types.SimpleNamespace(seed=1, duration_us=5000, input=[]),
                                           {"id": "b", "name": "enc", "archetype": "x", "arrive": 0, "depart": None,
                                            "count": 1, "bind": {"total_work": "0.000100s"}},
                                           "b", {"threads": {"entry": "j", "sampling": "per-task", "source": "t"}}, [])
    assert [t.id for t in ths] == ["b.t000"] and ths[0].program == [{"op": "RUN", "us": 100}, {"op": "EXIT"}]


def test_a_block_whose_wake_precedes_its_switch_out_sleeps_zero(tmp_path, monkeypatch):
    """Decision 9: a block ended from outside sleeps its recorded length, 0 where the wake's whole-µs timestamp falls
    before the switch-out's, and stays a block; the thread's first run, with none before it, opens with no sleep."""
    (tmp_path / "threads").mkdir()
    doc = {"repeat": 1, "phases": {"job": {"span_us": 200, "busy": [[0, 200]], "batch": True, "root": 0,
                                           "procs": [{"pid": 7, "kind": "dup", "rank": 0, "comm": "duplicity"}],
                                           "threads": [{"key": ["dup", 0, "duplicity", 0], "runs": [
                                               [0, 0, 100, None, [], 0], [99, 112, 50, "kernel", [], 0]]}]}}}
    with gzip.open(tmp_path / "threads" / "j.json.gz", "wt") as f:
        json.dump(doc, f)
    monkeypatch.setattr(threads, "CACHE", tmp_path / "threads")
    monkeypatch.setattr(threads, "_REGISTRY", {"j": {"assets": [{"name": "j.json.gz", "repeat": 1, "phases": {"job": 200}}]}})
    threads._DOCS.clear()
    try:
        (main,), _h, _r, _p = _batch("whole")
    finally:
        threads._DOCS.clear()
    assert main.program == [{"op": "RUN", "us": 100}, {"op": "SLEEP", "us": 0}, {"op": "RUN", "us": 50}, {"op": "EXIT"}]


def test_the_bound_forms():
    assert threads.batch_bound("whole") == ("whole", None) and threads.batch_bound("1 whole") == ("whole", None)
    assert threads.batch_bound("0.2109 whole") == ("fraction", 0.2109) and threads.batch_bound("6s") == ("us", 6_000_000)
    with pytest.raises(ValueError):
        threads.batch_bound("1.5 whole")


@pytest.fixture
def pooled(tmp_path, monkeypatch):
    """Two steady recordings, two launch recordings and two jobs: an entry's pool of recorded repeats."""
    (tmp_path / "threads").mkdir()
    docs = {f"s{k}.json.gz": {"repeat": k, "phases": {"idle": _phase(5000, [[100, 200]], [[100, 100, 50, "x", []]])}}
            for k in (1, 2)}
    docs.update({f"l{k}.json.gz": {"repeat": k, "phases": {"launch": _phase(800, [[0, 300]], [[0, 0, 300, "x", []]])}}
                 for k in (1, 2)})
    docs.update({f"j{k}.json.gz": _job() for k in (1, 2)})
    for name, doc in docs.items():
        with gzip.open(tmp_path / "threads" / name, "wt") as f:
            json.dump(doc, f)
    monkeypatch.setattr(threads, "CACHE", tmp_path / "threads")
    monkeypatch.setattr(threads, "_REGISTRY", {
        "e": {"assets": [{"name": f"s{k}.json.gz", "repeat": k, "phases": {"idle": 5000}} for k in (1, 2)] +
                        [{"name": f"l{k}.json.gz", "repeat": k, "phases": {"launch": 800}} for k in (1, 2)]},
        "j": {"assets": [{"name": f"j{k}.json.gz", "repeat": k, "phases": {"job": 1000}} for k in (1, 2)]}})
    threads._DOCS.clear()
    yield
    threads._DOCS.clear()


def test_a_set_s_side_of_the_pool_is_all_its_draws_pick_from(pooled):
    """13.3 spec, decisions 11 and 12: with a side given, every draw — a steady slice, a launch, a batch job — picks
    from its repeats alone, under any seed; with none, from every repeat."""
    side = {"e": ["s2.json.gz", "l2.json.gz"], "j": ["j2.json.gz"]}
    tl = types.SimpleNamespace(seed=0, duration_us=5000, input=[])
    task = {"id": "b", "name": "enc", "archetype": "x", "arrive": 0, "depart": None, "count": 1,
            "bind": {"total_work": "whole"}}
    spec = {"threads": {"entry": "j", "sampling": "per-task", "source": "t"}}
    seen, every = set(), set()
    for seed in range(1, 30):
        seen |= {s["asset"] for s in threads.draw_slices("e", seed, "e", 1000, 9000, [], pool=side)}
        every |= {s["asset"] for s in threads.draw_slices("e", seed, "e", 1000, 9000, [])}
        tl.seed = seed
        seen |= {s["asset"] for s in threads.unroll_batch(tl, task, "b", spec, [], pool=side)[2]["slices"]}
    assert seen == {"s2.json.gz", "l2.json.gz", "j2.json.gz"}
    assert every == {"s1.json.gz", "s2.json.gz", "l1.json.gz", "l2.json.gz"}


def test_a_side_that_leaves_a_draw_nothing_is_refused_and_one_it_need_not_make_is_not(pooled):
    """Decision 11: an entry with nothing left on the set's side comes back as its own question — the compile refuses
    it. A task at 0 s draws no launch, so a side without one is no refusal there."""
    with pytest.raises(ValueError, match="side of the pool"):
        threads.draw_slices("e", 1, "e", 1000, 4000, [], pool={"e": ["s1.json.gz"]})
    assert {s["asset"] for s in threads.draw_slices("e", 1, "e", 0, 4000, [], pool={"e": ["s1.json.gz"]})} == \
        {"s1.json.gz"}
    with pytest.raises(ValueError, match="side of the pool"):
        threads.draw_slices("e", 1, "e", 0, 4000, [], pool={})


def test_the_core_side_is_every_repeat_a_core_or_variant_file_replays_and_the_tuning_side_the_rest(pooled):
    report = {"replay": {"e.t000": {"entry": "e", "slices": [{"asset": "s1.json.gz"}, {"asset": "l1.json.gz"},
                                                             {"asset": "s1.json.gz"}]},
                         "b.t000": {"entry": "j", "slices": [{"asset": "j2.json.gz"}]}}}
    assert threads.drawn(report) == {"e": ["l1.json.gz", "s1.json.gz"], "j": ["j2.json.gz"]}
    assert threads.drawn({"replay": {}}) == {} and threads.drawn({}) == {}
    # a trace-replay variant's stream record (an entry still on tables, 13.3 spec, decision 18) is no recorded repeat
    mixed = {"replay": {**report["replay"], "browser": {"stream": "replay-web-browser", "offset_us": 1000}}}
    assert threads.drawn(mixed) == threads.drawn(report)
    core = threads.core_side({"draws": {"a.workload.json": threads.drawn(report)}},
                             {"draws": {"a@x.workload.json": {"e": ["s2.json.gz"]}}})
    assert core == {"e": {"s1.json.gz", "s2.json.gz", "l1.json.gz"}, "j": {"j2.json.gz"}}
    assert threads.tuning_side(core) == {"e": {"l2.json.gz"}, "j": {"j1.json.gz"}}
