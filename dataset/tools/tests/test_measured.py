"""Measured archetypes (9.5 fold-in): the quantiles distribution (D17), the
merged event stream (D9, D16) with its timer wakes on the task's timer channel
(D74), the periodic playback jobs (D75), the replayed stimulus (D18) and the
linter's checks on components and stimulus."""

import json

import pytest
import yaml

from conftest import without_threads

from wlc import Timeline, compile_timeline, sampling
from wlc.compiler import canonical_bytes
from wlc.linter import lint_repo


Q = {"dist": "quantiles", "p": [10, 20, 30, 50, 100, 150, 200, 300, 500, 1000],
     "sampling": "per-iteration", "source": "meas-ci:interactive:3"}


def test_quantiles_reproduce_the_table():
    values = sorted(sampling.sample(Q, 7, "t", i) for i in range(20000))
    assert abs(values[10000] - 100) <= 3 and abs(values[18000] - 200) <= 6
    assert values[0] >= 10 and values[-1] <= 1000
    assert abs(sampling.mean_us(Q) - sum(values) / len(values)) < 3


def test_quantiles_are_keyed_and_deterministic():
    assert sampling.sample(Q, 7, "a", 1) == sampling.sample(Q, 7, "a", 1)
    assert [sampling.sample(Q, 7, "a", i) for i in range(50)] != [sampling.sample(Q, 7, "b", i) for i in range(50)]


def _timeline(tmp_path, tasks, windows, seed=3):
    """A one-segment timeline whose keystroke windows are `windows`; each is also its task's focus interval
    (9.17: the `input` track for the keystrokes, the `focus` track for the window in front)."""
    data = {"meta": {"id": "x-measured", "seed": seed, "demand": "calibration"},
            "segments": [{"from": "0s", "to": "20s", "mode": "office", "attributes": {"background_wanted": True}}],
            "tasks": tasks, "input": windows, "focus": [dict(w) for w in windows]}
    path = tmp_path / "x-measured.timeline.yaml"
    path.write_text(yaml.safe_dump(data))
    return path


def test_measured_task_is_one_explicit_stream(tmp_path, tables_library):
    library = tables_library
    path = _timeline(tmp_path, [{"id": "ed", "name": "soffice.bin", "archetype": "office-writer",
                                 "arrive": "0s", "depart": "20s"}],
                     [{"from": "2s", "to": "12s", "task": "ed"}])
    canonical, report = compile_timeline(Timeline(path, library), library, "single", rel_path="fx")
    arrive = next(e for e in canonical["events"] if e["op"] == "arrive")
    ops = [step["op"] for step in arrive["program"]]
    # 9.5 D74: no TIMER — a timer wake is a WAIT on the task's timer channel, woken at its absolute time
    assert set(ops) <= {"WAIT", "RUN"} and ops.count("RUN") <= ops.count("WAIT")
    wakes = [e for e in canonical["events"] if e["op"] == "wake"]
    # one WAIT per wake and the one past the last, on its channel, until the depart (9.23 N1)
    assert len(wakes) + 1 == ops.count("WAIT") > 1
    assert arrive["program"][-1] == {"op": "WAIT", "channel": wakes[-1]["channel"]}
    waits = [s["channel"] for s in arrive["program"] if s["op"] == "WAIT"]
    assert set(waits) == {"timer:ed", "input:ed"}
    timer = [w["t"] for w in wakes if w["channel"] == "timer:ed"]
    assert timer and all(0 <= t < 20_000_000 for t in timer)
    # input wakes only inside the focus window
    assert all(2_000_000 <= w["t"] < 12_000_000 for w in wakes if w["channel"] == "input:ed")
    assert report["per_task"]["ed"] == sum(s["us"] for s in arrive["program"] if s["op"] == "RUN")


def test_stimulus_slice_preserves_recorded_gaps(tmp_path, tables_library):
    library = tables_library
    # mail-client replays its stream's keys alone, as office-writer, web-browser and code-editor do (9.5 D71, D72, D79):
    # every simulated gap is a gap between two consecutive keys of the recording (a contiguous slice of its keys)
    path = _timeline(tmp_path, [{"id": "ed", "name": "thunderbird", "archetype": "mail-client",
                                 "arrive": "0s", "depart": "20s"}],
                     [{"from": "0s", "to": "20s", "task": "ed"}])
    canonical, _ = compile_timeline(Timeline(path, library), library, "single", rel_path="fx")
    wakes = sorted(e["t"] for e in canonical["events"] if e["op"] == "wake" and e["channel"] == "input:ed")
    gaps = {b - a for a, b in zip(wakes, wakes[1:])}
    events = [json.loads(l) for l in open(library.path.parent / "stimulus" / "swell-outlook-c23.jsonl") if l.strip()]
    keys = [e["t_us"] for e in events if e["kind"] == "key"]
    recorded = {b - a for a, b in zip(keys, keys[1:])}
    assert gaps and gaps <= recorded


def test_measured_stream_is_deterministic_and_seed_dependent(tmp_path, library):
    tasks = [{"id": "ed", "name": "code", "archetype": "code-editor", "arrive": "0s", "depart": "20s"}]
    focus = [{"from": "1s", "to": "6s", "task": "ed"}]
    a, _ = compile_timeline(Timeline(_timeline(tmp_path, tasks, focus, seed=3), library), library, "single", rel_path="fx")
    b, _ = compile_timeline(Timeline(_timeline(tmp_path, tasks, focus, seed=3), library), library, "single", rel_path="fx")
    c, _ = compile_timeline(Timeline(_timeline(tmp_path, tasks, focus, seed=4), library), library, "single", rel_path="fx")
    assert canonical_bytes(a) == canonical_bytes(b) != canonical_bytes(c)


def test_cadence_archetype_swaps_components_in_focus(tmp_path, tables_library):
    library = tables_library   # the pooled tables' path: GIMP replays its recorded threads since 13.3 (changelog D17)
    path = _timeline(tmp_path, [{"id": "px", "name": "gimp", "archetype": "image-editor",
                                 "arrive": "0s", "depart": "20s"}],
                     [{"from": "5s", "to": "15s", "task": "px"}])
    canonical, _ = compile_timeline(Timeline(path, library), library, "single", rel_path="fx")
    wakes = [e for e in canonical["events"] if e["op"] == "wake"]
    assert not [w for w in wakes if w["channel"] not in ("timer:px", "event:px")]  # scripted stimulus: no input wakes
    assert wakes and all(5_000_000 <= w["t"] < 15_000_000 for w in wakes)  # GIMP idles silently outside focus


def test_playback_archetype_runs_the_whole_lifetime(tmp_path, tables_library):
    library = tables_library   # the pooled tables' path: mpv replays its recorded threads since 13.3 (changelog D22)
    path = _timeline(tmp_path, [{"id": "v", "name": "mpv", "archetype": "video-player",
                                 "arrive": "0s", "depart": "20s"}], [])
    canonical, report = compile_timeline(Timeline(path, library), library, "single", rel_path="fx")
    arrive = next(e for e in canonical["events"] if e["op"] == "arrive")
    # 9.5 D75: one periodic job per frame — TIMER at the measured period over the lifetime, each with its cycle's run
    period = library.entry("video-player")["params"]["period"]["value_us"]
    timers = [s for s in arrive["program"] if s["op"] == "TIMER"]
    # and the next tick, past the depart, the program's last step (9.23 N1)
    assert arrive["program"][-1]["op"] == "TIMER"
    assert {s["period_us"] for s in timers} == {period} and len(timers) == -(-20_000_000 // period) + 1
    assert not [e for e in canonical["events"] if e["op"] == "wake"]
    assert report["per_task"]["v"] == sum(s["us"] for s in arrive["program"] if s["op"] == "RUN")


def test_linter_checks_components_and_stimulus(tmp_path, repo_root):
    lib = without_threads(yaml.safe_load((repo_root / "dataset" / "archetypes.yaml").read_text()))
    entry = lib["archetypes"]["office-writer"]
    entry["params"]["stimulus"]["stream"] = "nonesuch"
    entry["params"]["components"][0]["gap"]["p"][3] = 10 ** 9  # not non-decreasing
    del entry["params"]["components"][0]["run"]
    path = tmp_path / "archetypes.yaml"
    path.write_text(yaml.safe_dump(lib))
    errors = lint_repo(path, repo_root / "dataset" / "sources.yaml", repo_root / "docs" / "references.md")
    joined = "\n".join(errors)
    assert "stream 'nonesuch'" in joined and "non-decreasing" in joined and "missing 'run'" in joined


# ---- operations (9.5 follow-ups spec, decisions 8–10) ----

OP_LIB_PATCH = {"unsharp-mask": {
    "duration": {"dist": "quantiles", "p": [900000, 950000, 1000000, 1050000, 1100000, 1150000, 1200000, 1250000, 1300000, 1400000],
                 "sampling": "per-iteration", "source": "meas-ci:interactive:3"},
    "largest_run": {"dist": "quantiles", "p": [800000, 810000, 820000, 830000, 840000, 850000, 860000, 870000, 880000, 890000],
                    "sampling": "per-iteration", "source": "meas-ci:interactive:3"},
    "largest_run_channel": "event",
    "components": [{"comm": "worker", "threads": 3, "wakes_per_s": 3000.0,
                    "gap": {"dist": "quantiles", "p": [100, 150, 200, 250, 300, 350, 400, 500, 800, 2000],
                            "sampling": "per-iteration", "source": "meas-ci:interactive:3"},
                    "run": {"dist": "quantiles", "p": [50, 60, 70, 80, 90, 100, 120, 150, 300, 4000],
                            "sampling": "per-iteration", "source": "meas-ci:interactive:3"}}]}}


def _library_with_operation(tmp_path, repo_root):
    from wlc import Library
    data = without_threads(yaml.safe_load((repo_root / "dataset" / "archetypes.yaml").read_text()))
    data["archetypes"]["image-editor"]["params"]["operations"] = OP_LIB_PATCH
    path = tmp_path / "archetypes.yaml"
    path.write_text(yaml.safe_dump(data))
    return Library(path)


def test_operation_replaces_components_for_its_measured_duration(tmp_path, repo_root):
    lib = _library_with_operation(tmp_path, repo_root)
    data = {"meta": {"id": "x-op", "seed": 5, "demand": "calibration"},
            "segments": [{"from": "0s", "to": "20s", "mode": "photo", "attributes": {"background_wanted": True}}],
            "tasks": [{"id": "g", "name": "gimp", "archetype": "image-editor", "arrive": "0s", "depart": "20s"}],
            "focus": [{"from": "1s", "to": "19s", "task": "g"}],
            "operations": [{"at": "5s", "task": "g", "name": "unsharp-mask"}]}
    path = tmp_path / "x-op.timeline.yaml"
    path.write_text(yaml.safe_dump(data))
    tl = Timeline(path, lib)
    assert tl.operations == [{"at": 5_000_000, "task": "g", "name": "unsharp-mask"}]
    canonical, report = compile_timeline(tl, lib, "single", rel_path="fx")
    arrive = next(e for e in canonical["events"] if e["op"] == "arrive")
    # count timer wakes inside the operation's window vs. an equal window before it
    timer = [e["t"] for e in canonical["events"] if e["op"] == "wake" and e["channel"] == "timer:g"]
    inside = sum(1 for t in timer if 5_000_000 <= t < 5_900_000)
    before = sum(1 for t in timer if 3_000_000 <= t < 3_900_000)
    # the operation's worker component wakes every ~0.3 ms; the focus components of image-editor wake far less often
    assert inside > 5 * max(before, 1)
    ops_report = report["operations"]["g"]
    assert ops_report[0]["name"] == "unsharp-mask" and 900_000 <= ops_report[0]["duration_us"] <= 1_400_000


def test_an_operation_window_s_start_takes_one_run_of_its_largest_run_table(tmp_path, repo_root):
    # timer wakes by origin, decision 17: one wake at the window's start, on the largest run's channel, its run drawn
    # from the table — every window, not by chance
    lib = _library_with_operation(tmp_path, repo_root)
    data = {"meta": {"id": "x-op3", "seed": 5, "demand": "calibration"},
            "segments": [{"from": "0s", "to": "20s", "mode": "photo", "attributes": {"background_wanted": True}}],
            "tasks": [{"id": "g", "name": "gimp", "archetype": "image-editor", "arrive": "0s", "depart": "20s"}],
            "focus": [{"from": "1s", "to": "19s", "task": "g"}],
            "operations": [{"at": "5s", "task": "g", "name": "unsharp-mask"}, {"at": "12s", "task": "g", "name": "unsharp-mask"}]}
    path = tmp_path / "x-op3.timeline.yaml"
    path.write_text(yaml.safe_dump(data))
    canonical, report = compile_timeline(Timeline(path, lib), lib, "single", rel_path="fx")
    arrive = next(e for e in canonical["events"] if e["op"] == "arrive")
    order = {"timer:g": 0, "event:g": 1, "input:g": 2}                  # the compiler's same-instant order
    wakes = sorted(((e["t"], e["channel"]) for e in canonical["events"] if e["op"] == "wake"), key=lambda w: (w[0], order[w[1]]))
    prog = arrive["program"]
    runs = [prog[i + 1]["us"] if prog[i + 1]["op"] == "RUN" else 0 for i, s in enumerate(prog[:-1]) if s["op"] == "WAIT"]
    for at in (5_000_000, 12_000_000):
        k = wakes.index((at, "event:g"))
        assert 800_000 <= runs[k] <= 890_000


def test_operation_must_exist_on_the_archetype(tmp_path, repo_root):
    lib = _library_with_operation(tmp_path, repo_root)
    data = {"meta": {"id": "x-op2", "seed": 5, "demand": "calibration"},
            "segments": [{"from": "0s", "to": "20s", "mode": "photo", "attributes": {"background_wanted": True}}],
            "tasks": [{"id": "g", "name": "gimp", "archetype": "image-editor", "arrive": "0s", "depart": "20s"}],
            "operations": [{"at": "5s", "task": "g", "name": "render"}]}
    path = tmp_path / "x-op2.timeline.yaml"
    path.write_text(yaml.safe_dump(data))
    from wlc.timeline import TimelineError
    with pytest.raises(TimelineError):
        Timeline(path, lib)
