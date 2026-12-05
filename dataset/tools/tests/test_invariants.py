"""The task-2.3 spec's invariant charter: determinism, keyed isolation,
one-entry diffs, and the single-lane scaling rule (the native mode left in 9.13)."""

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
    comm, and its process's name (`dataset/tools/wlc/compiler.py`, `_thread_tasks`)."""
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
    named = lambda c: [{**q, "name": None} if q["id"].startswith("transcode:") else q for q in c.get("processes") or []]
    assert named(variant) == named(base)
    assert {q["name"] for q in variant["processes"] if q["id"].startswith("transcode:")} >= {"HandBrakeCLI"}
    assert wakes(variant) == wakes(base)
    assert variant["ground_truth"] == base["ground_truth"]


def test_single_is_the_only_mode(fixture_path, library):
    """9.5 spec decision 14 (9.13): the dataset ships the single-lane set only; the native mode is gone."""
    assert MODES == ("single",)
    with pytest.raises(ValueError, match="mode must be one of"):
        compile_fixture(fixture_path("fx-mixed.timeline.yaml"), library, "native")


def test_lane_scaling_lands_chain_on_lane_share(fixture_path, library):
    """The lane-scaling pass: the chain's aggregate demand per frame is lane_share of the lane."""
    single, _ = compile_fixture(fixture_path("fx-game.timeline.yaml"), library, "single")
    single_run_total = 0
    frame = None
    for event in arrivals_by_id(single).values():
        for op in event["program"][0]["body"]:
            if op["op"] == "RUN":
                single_run_total += op["us"]
            if op["op"] == "TIMER":
                frame = op["period_us"]
    assert abs(single_run_total / frame - 0.6) < 0.01


def test_chain_population(fixture_path, library):
    canonical, _ = compile_fixture(fixture_path("fx-game.timeline.yaml"),
                                   library, "single")
    arrivals = arrivals_by_id(canonical)
    chain = [i for i in arrivals if ".chain." in i]
    wine = [i for i in arrivals if i.endswith(".wineserver")]
    assert len(chain) == 16 and len(wine) == 1 and len(arrivals) == 17  # no tail
    names = [arrivals[i]["name"] for i in sorted(chain, key=lambda i: int(i.rsplit(".", 1)[1]))]
    assert names == ["Troy.exe", "Task worker thr", "Task worker thr", "Task worker thr", "Task worker thr",
                     "dxvk-cs", "dxvk-submit", "winepulse_mainl", "winepulse_timer", "FAudio_AudioCli"] + \
        ["Troy.exe"] * 6   # 9.10 D26: the head is the task's name, the members the bound member_names
    assert arrivals[wine[0]]["name"] == "wineserver"
    # 13.3 spec, decision 2 (lavd-ossna24 slide 16): head -> wineserver -> the four task workers at once -> each on
    # its own event: channel of dxvk-cs, which waits for all four before it runs -> dxvk-submit -> ... -> chain.16
    def body(i):
        return arrivals[f"game.{i}"]["program"][0]["body"]
    assert body("chain.1") == [{"op": "TIMER", "period_us": 16667}, body("chain.1")[1],
                               {"op": "WAKE", "target": "game.wineserver"}]
    fan = [f"game.chain.{k}" for k in (2, 3, 4, 5)]
    assert [op for op in body("wineserver") if op["op"] == "WAKE"] == [{"op": "WAKE", "target": f} for f in fan]
    for f in fan:
        ops = body(f.split(".", 1)[1])
        assert ops[0] == {"op": "WAIT", "channel": f"chain:{f}"} and ops[1]["op"] == "RUN"
        assert ops[2:] == [{"op": "WAKE", "target": "game.chain.6", "channel": f"event:game.chain.6@{f}"}]
    join = body("chain.6")
    assert join[:4] == [{"op": "WAIT", "channel": f"event:game.chain.6@{f}"} for f in fan]
    assert [op["op"] for op in join[4:]] == ["RUN", "WAKE"] and join[5] == {"op": "WAKE", "target": "game.chain.7"}
    for k in range(7, 16):
        assert body(f"chain.{k}")[0] == {"op": "WAIT", "channel": f"chain:game.chain.{k}"}
        assert body(f"chain.{k}")[-1] == {"op": "WAKE", "target": f"game.chain.{k + 1}"}
    assert [op["op"] for op in body("chain.16")] == ["WAIT", "RUN"]   # the tail wakes no one
