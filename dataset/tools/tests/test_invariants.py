"""The task-2.3 spec's invariant charter: determinism, keyed isolation,
one-entry diffs, and the one compile mode (the native mode left in 9.13)."""

import pytest
import yaml

from wlc import Timeline, compile_timeline
from wlc.compiler import MODES, canonical_bytes


def compile_fixture(path, library, mode, rel="fx"):
    timeline = Timeline(path, library)
    return compile_timeline(timeline, library, mode, rel_path=rel)


def arrivals_by_id(canonical):
    return {e["id"]: e for e in canonical["events"] if e["op"] == "arrive"}


def wakes(canonical):
    return [e for e in canonical["events"] if e["op"] == "wake"]


def rewrite(tmp_path, source, mutate):
    data = yaml.safe_load(source.read_text())
    mutate(data)
    out = tmp_path / source.name
    out.write_text(yaml.safe_dump(data))
    return out


def test_byte_determinism(fixture_path, library):
    path = fixture_path("fx-mixed.timeline.yaml")
    first, _ = compile_fixture(path, library, "single")
    second, _ = compile_fixture(path, library, "single")
    assert canonical_bytes(first) == canonical_bytes(second)


def test_keyed_isolation_unrelated_task(fixture_path, library, tmp_path):
    """Adding a task must not shift any other task's draws (spec §5)."""
    base_path = fixture_path("fx-mixed.timeline.yaml")
    base, _ = compile_fixture(base_path, library, "single")
    extended_path = rewrite(tmp_path, base_path, lambda d: d["tasks"].append(
        {"id": "extra", "name": "sleepd", "archetype": "service-manager",
         "arrive": "0s", "depart": "60s"}))
    extended, _ = compile_fixture(extended_path, library, "single")

    base_arrivals, new_arrivals = arrivals_by_id(base), arrivals_by_id(extended)
    assert set(new_arrivals) == set(base_arrivals) | {"extra"}
    for task_id, event in base_arrivals.items():
        assert new_arrivals[task_id] == event
    # the added task brings wakes of its own (a measured task's own wakes, 9.5 D74, on its timer or event channel); every
    # other task's are unchanged
    assert [w for w in wakes(extended) if w["target"] != "extra"] == wakes(base)
    assert all(w["channel"] in ("timer:extra", "event:extra") for w in wakes(extended) if w["target"] == "extra")


def test_one_entry_diff(fixture_path, library, tmp_path):
    """C2 discipline: a one-field edit changes exactly that task's event — for a replayed job (the fixture's
    `kdenlive_render` export, 13.3 D29–D31) its thread tasks, the name on those that carry the recorded process's own
    comm (`dataset/tools/wlc/compiler.py`, `_thread_tasks`); the process table, whose job's first process takes its
    name from its desktop record (docs/data-contracts.md §4), the wakes and the ground truth stay as they were."""
    base_path = fixture_path("fx-mixed.timeline.yaml")
    base, _ = compile_fixture(base_path, library, "single")

    def rename(data):
        for task in data["tasks"]:
            if task["id"] == "transcode":
                task["name"] = "HandBrakeCLI"
    variant, _ = compile_fixture(rewrite(tmp_path, base_path, rename),
                                 library, "single")

    base_arrivals, variant_arrivals = arrivals_by_id(base), arrivals_by_id(variant)
    assert set(base_arrivals) == set(variant_arrivals)
    job = lambda task_id: task_id == "transcode" or task_id.startswith("transcode.")
    for task_id in base_arrivals:
        if job(task_id):
            was = base_arrivals[task_id]["name"]
            assert variant_arrivals[task_id]["name"] == ("HandBrakeCLI" if was == "ffmpeg" else was)
            assert {**variant_arrivals[task_id], "name": was} == base_arrivals[task_id]
        else:
            assert variant_arrivals[task_id] == base_arrivals[task_id]
    assert any(job(t) and a["name"] == "HandBrakeCLI" for t, a in variant_arrivals.items())
    assert variant["processes"] == base["processes"]
    assert wakes(variant) == wakes(base)
    assert variant["ground_truth"] == base["ground_truth"]


def test_single_is_the_only_mode(fixture_path, library):
    """9.5 spec decision 14 (9.13): the dataset ships the single-lane set only; the native mode is gone."""
    assert MODES == ("single",)
    with pytest.raises(ValueError, match="mode must be one of"):
        compile_fixture(fixture_path("fx-mixed.timeline.yaml"), library, "native")
