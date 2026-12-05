"""The driver table tuning set (12.4 spec, decisions 1–4): the seeds, the definition, the length rule's transform,
and — once `make tuning-set` has run — every file against its core file: the same timeline but for its id, its seed
and the lengths its core file's rule re-derives under that seed; every length against its rule; the manifest's
records; no artifact shared with the core set's or the variants manifest."""

import copy
import json
import pathlib

import pytest
import yaml

from conftest import REPO
import tuning_set as ts
from wlc.deriver import apply_ops
from wlc.units import parse_us

MANIFEST = REPO / "dataset" / "build.tuning-set.manifest.json"
GENERATED = REPO / "dataset" / "generated" / "tuning-set"
CORESET = REPO / "dataset" / "timelines" / "coreset"
built = pytest.mark.skipif(not MANIFEST.exists() or not GENERATED.is_dir(),
                           reason="the tuning set is not built (make -C dataset tuning-set)")


def _manifest():
    return json.loads(MANIFEST.read_text())


def test_each_seed_is_the_keyed_hash_of_the_mode_and_the_draw_and_none_is_a_core_files():
    import hashlib
    assert ts.seed_of("compile", 1) == int.from_bytes(hashlib.sha256(b"seed|tuning-set|compile|1").digest()[:4], "big")
    modes = ts.modes_of(REPO)
    seeds = [ts.seed_of(m, i) for m in modes for i in range(1, 6)]
    assert len(modes) == 16 and len(set(seeds)) == 80
    assert not set(seeds) & set(ts.core_seeds(REPO))


def test_a_redraw_is_the_keyed_hash_with_its_index_and_draw_0_is_the_draws_own():
    import hashlib
    assert ts.seed_of("indexing", 3, 0) == ts.seed_of("indexing", 3)
    assert ts.seed_of("indexing", 3, 2) == int.from_bytes(
        hashlib.sha256(b"seed|tuning-set|indexing|3|2").digest()[:4], "big")
    assert len({ts.seed_of("indexing", 3, k) for k in range(ts.MAX_REDRAWS + 1)}) == ts.MAX_REDRAWS + 1


def test_the_keystroke_scored_entities_are_the_scoring_specs_input_latency_terms():
    wanted = ts.keystroke_entities(REPO)
    assert wanted["c1-indexing"] == wanted["c7-indexing"] == ["editor"]
    assert wanted["c7-browsing"] == ["browser"] and "c1-render" not in wanted and "c1-idle" not in wanted
    canonical = {"events": [{"op": "arrive", "id": "editor", "t": 0, "program": []},
                            {"op": "wake", "channel": "input:editor", "target": "editor", "t": 1},
                            {"op": "wake", "channel": "timer:editor", "target": "editor", "t": 2}]}
    assert ts.keystrokes(canonical, "editor") == 1 and ts.keystrokes(canonical, "browser") == 0
    compiled = [("single", dict(canonical, meta={"id": "tune-c1-x-1"}), {})]
    assert ts._no_keystroke(compiled, "c1-indexing", wanted) == []
    assert ts._no_keystroke(compiled, "c7-browsing", wanted) == ["tune-c1-x-1: browser"]


def test_a_replayed_applications_keystrokes_are_the_wakes_on_its_thread_tasks_own_input_channels():
    """13.3 spec, decision 14: a replayed application is its term's entity by its instance id; its keystrokes wake
    its delivering thread task on that task's own `input:` channel."""
    canonical = {"events": [
        {"op": "arrive", "id": "browser.t193", "process": "browser:main#0", "t": 0, "program": []},
        {"op": "arrive", "id": "browser.t200", "process": "browser:renderer#1", "t": 0, "program": []},
        {"op": "arrive", "id": "other", "t": 0, "program": []},
        {"op": "wake", "channel": "input:browser.t193", "target": "browser.t193", "t": 1},
        {"op": "wake", "channel": "input:browser.t193", "target": "browser.t193", "t": 2},
        {"op": "wake", "channel": "timer:browser.t200", "target": "browser.t200", "t": 3},
        {"op": "wake", "channel": "input:other", "target": "other", "t": 4}]}
    assert ts.keystrokes(canonical, "browser") == 2 and ts.keystrokes(canonical, "other") == 1


def test_a_replayed_batch_jobs_figures_are_its_thread_tasks_summed_and_its_neighbours_released_as_end_bound_does():
    """13.3 D31, D34, D37: the job is its instance's thread tasks; a RUN beside it after a hand-off or a sleep counts
    from the job's arrival; a block ending at its recorded time starts the bound."""
    canonical = {"meta": {"id": "x"}, "events": [
        {"op": "arrive", "id": "bulk.t001", "process": "bulk:main#0", "t": 2_000,
         "program": [{"op": "RUN", "us": 100}, {"op": "SLEEP", "us": 50}, {"op": "WAKE", "target": "bulk.t002",
                     "channel": "event:bulk.t002@bulk.t001"}, {"op": "EXIT"}]},
        {"op": "arrive", "id": "bulk.t002", "process": "bulk:worker#1", "t": 3_000,
         "program": [{"op": "WAIT", "channel": "event:bulk.t002@bulk.t001"}, {"op": "RUN", "us": 200},
                     {"op": "WAIT_UNTIL", "t": 9_000}, {"op": "RUN", "us": 10}, {"op": "EXIT"}]},
        {"op": "arrive", "id": "editor.t018", "process": "editor:main#0", "t": 0,
         "program": [{"op": "RUN", "us": 7}, {"op": "SLEEP", "us": 1_000}, {"op": "RUN", "us": 30}]}]}
    figs = ts.job_figures(canonical, "bulk")
    assert (figs["a_us"], figs["until_us"], figs["cpu_us"], figs["blocks_us"]) == (2_000, 9_000, 310, 50)
    assert figs["others_after_us"] == 30 and figs["bound_us"] == 9_000 + 310 + 50 + 30
    assert ts.job_figures(canonical, "bulk", with_others=False)["cpu_us"] == 310
    with pytest.raises(ts.TuningSetError, match="no task or replayed job 'hog'"):
        ts.job_figures(canonical, "hog")


def test_the_definition_is_clean_and_names_its_source():
    registry = yaml.safe_load((REPO / "dataset" / "sources.yaml").read_text())["sources"]
    defn = ts.load_definition(REPO)
    assert ts.lint_definition(defn, registry) == []
    assert defn["draws"] == {"count": 5, "source": "kalibera-ismm13"}
    bad = copy.deepcopy(defn)
    bad["lengths"]["c1-compile"]["rule"] = "guess"
    bad["draws"]["source"] = "nope"
    errors = ts.lint_definition(bad, registry)
    assert any("rule 'guess'" in e for e in errors) and any("'nope' is not in" in e for e in errors)


def test_every_core_file_with_a_job_has_its_length_rule():
    defn = ts.load_definition(REPO)
    assert sorted(defn["lengths"]) == sorted(
        [f"c1-{m}" for m in ("compile", "ml-train", "transcode", "backup", "indexing", "render")]
        + [f"c7-{m}" for m in ts.modes_of(REPO)])


def test_relength_moves_the_end_the_departs_the_margins_and_the_operations_fraction():
    doc = yaml.safe_load((CORESET / "c1-transcode.timeline.yaml").read_text())
    new = ts.relength(doc, 4_836_000_000, 4_727_000_000)   # c1-transcode's end (13.3 D34)
    assert new["segments"][0]["to"] == "4727s" and new["tasks"][0]["depart"] == "4727s"
    assert new["tasks"][1]["arrive"] == "2s" and "depart" not in new["tasks"][1]
    assert new["input"] == [{"from": "2s", "to": "4725s", "task": "video-editor"}]
    assert new["focus"] == [{"from": "0s", "to": "4727s", "task": "video-editor"}]
    assert new["operations"][0]["at"] == "2363.5s"                       # the window's middle, (2 + 4725) / 2
    assert ts.relength(doc, 4_836_000_000, 4_836_000_000) == doc
    mail = yaml.safe_load((CORESET / "c1-mail.timeline.yaml").read_text())
    assert ts.relength(mail, 60_000_000, 26_385_000)["operations"][0]["at"] == "17.189821s"   # c7-mail's 38/56
    with pytest.raises(ts.TuningSetError):
        ts.relength(doc, 4_000_000_000, 4_727_000_000)


def test_fmt_s_writes_the_timelines_seconds():
    assert [ts.fmt_s(x) for x in (1_594_000_000, 138_500_000, 17_189_821, 225_458_000)] == \
        ["1594s", "138.5s", "17.189821s", "225.458s"]
    assert all(parse_us(ts.fmt_s(x)) == x for x in (1, 999_999, 1_000_001, 4_762_000_000))


@built
def test_the_manifest_holds_five_files_a_cell_with_their_records():
    m = _manifest()
    assert len(m["artifacts"]) == 160 and set(m["tuning"]) == set(m["artifacts"]) == set(m["demand"])
    cells = {}
    for rel, r in m["tuning"].items():
        cells.setdefault((r["cell"]["mode"], r["cell"]["background_wanted"]), []).append(r["draw"])
        kind = "c1" if r["cell"]["background_wanted"] else "c7"
        assert rel == f"tuning-set-single/tune-{kind}-{r['cell']['mode']}-{r['draw']}.workload.json"
        redraw = (r.get("redraw") or {}).get("index", 0)
        assert r["core"] == f"{kind}-{r['cell']['mode']}" and r["seed"] == ts.seed_of(r["cell"]["mode"], r["draw"],
                                                                                    redraw)
        if kind == "c7":
            assert r["base"] == f"tune-c1-{r['cell']['mode']}-{r['draw']}"
    assert len(cells) == 32 and all(sorted(v) == [1, 2, 3, 4, 5] for v in cells.values())
    for rel in m["artifacts"]:
        assert ts.compile_tool.report_path(rel) in m["reports"]
    assert set(m["inputs"]) >= {"dataset/tuning-set.yaml", "dataset/tools/tuning_set.py", "dataset/tools/end_bound.py",
                                "dataset/timelines/coreset/c7.variant.yaml", "dataset/archetypes.yaml",
                                "harness/scoring/scoring-spec.yaml"}


@built
def test_every_keystroke_scored_entity_has_a_keystroke_and_each_redraw_its_reason():
    """12.5's defect fix: every file gives each entity of its core file's input-latency terms a keystroke; a
    redrawn draw's two files carry the same record of the seeds passed over, each with the entities it left
    without one, and every draw not redrawn keeps its own seed."""
    m = _manifest()
    wanted = ts.keystroke_entities(REPO)
    build = REPO / "dataset" / "build"
    redrawn = {}
    for rel, r in m["tuning"].items():
        canonical = json.loads((build / rel).read_text())
        for entity in wanted.get(r["core"], []):
            assert ts.keystrokes(canonical, entity) > 0, (rel, entity)
        if "redraw" in r:
            key = (r["cell"]["mode"], r["draw"])
            assert redrawn.setdefault(key, r["redraw"]) == r["redraw"]
            assert r["redraw"]["index"] == len(r["redraw"]["passed_over"]) >= 1
            for k, passed in enumerate(r["redraw"]["passed_over"]):
                assert passed["redraw"] == k and passed["seed"] == ts.seed_of(*key, k) and passed["no_keystroke"]
    assert all(sum(1 for r in m["tuning"].values() if (r["cell"]["mode"], r["draw"]) == key) == 2 for key in redrawn)


@built
def test_no_tuning_artifact_is_a_core_or_variant_artifact():
    ours = set(_manifest()["artifacts"].values())
    for name in ("build.manifest.json", "build.variants.manifest.json"):
        other = json.loads((REPO / "dataset" / name).read_text())["artifacts"].values()
        assert not ours & {v["sha256"] if isinstance(v, dict) else v for v in other}


@built
def test_every_length_meets_its_rule():
    for rel, r in _manifest()["tuning"].items():
        length, end = r["length"], r["length"]["length_us"]
        rule = length.get("rule")
        if rule == "end-bound":
            assert length["bound_us"] <= end and length["one_second_less_bound_us"] > end - 1_000_000, rel
            assert end % 1_000_000 == 0
            assert length["bound_us"] == length.get("until_us", length["a_us"]) + length["cpu_us"] + \
                length["blocks_us"] + length["others_after_us"]
        elif rule == "ends-inside":
            assert length["bound_us"] <= end and end >= length["core_us"], rel
            if end > length["core_us"]:                    # grown: the smallest whole second by which the job ends
                assert end % 1_000_000 == 0 and length["one_second_less_bound_us"] > end - 1_000_000, rel
        elif rule == "job-cpu":
            assert end == length["cpu_us"] // 1000 * 1000, rel
        elif rule == "measured":
            assert end == length["cpu_us"] == length["core_us"], rel
        else:
            assert "rule" not in length


def _timeline(wid):
    return yaml.safe_load((GENERATED / f"{wid}.timeline.yaml").read_text())


@built
def test_each_file_is_its_core_file_under_its_seed_and_its_lengths():
    """Decision 1: the C1 file is the core timeline but for its id, its seed and the length its rule gives; the C7
    file is the recipe applied to that file, its seed inherited, at its own length."""
    recipes = ts.recipes(REPO)
    for rel, r in _manifest()["tuning"].items():
        mode, draw = r["cell"]["mode"], r["draw"]
        if r["cell"]["background_wanted"]:
            core = yaml.safe_load((CORESET / f"c1-{mode}.timeline.yaml").read_text())
            want = ts.relength(core, ts.segment_end(core), r["length"]["length_us"])
            want["meta"].update(id=f"tune-c1-{mode}-{draw}", seed=r["seed"])
            assert _timeline(f"tune-c1-{mode}-{draw}") == want, rel
        else:
            base = _timeline(r["base"])
            want = apply_ops(base, recipes[mode]["ops"], "test")
            want["meta"]["id"] = f"tune-c7-{mode}-{draw}"
            want = ts.relength(want, ts.segment_end(want), r["length"]["length_us"])
            got = _timeline(f"tune-c7-{mode}-{draw}")
            assert got == want and got["meta"]["seed"] == base["meta"]["seed"] == r["seed"], rel


@built
def test_no_tuning_file_replays_a_repeat_a_core_or_variant_file_replays_and_the_remainder_is_stated_per_entry():
    """13.3 spec, decision 11: each replayed entry's tuning draws pick from the recorded repeats no core or variant
    file replays — the committed manifests' `draws` — and `pools` states each entry's remainder, its count per phase
    and the phases holding fewer than five, whose draws share repeats at different offsets."""
    from wlc.threads import core_side, registry
    m = _manifest()
    core = core_side(*(json.loads((REPO / "dataset" / n).read_text())
                       for n in ("build.manifest.json", "build.variants.manifest.json")))
    assert set(m["draws"]) <= set(m["artifacts"])
    entries = {e for per_entry in m["draws"].values() for e in per_entry}
    assert set(m["pools"]) == entries
    for rel, per_entry in m["draws"].items():
        for entry, assets in per_entry.items():
            assert not set(assets) & core.get(entry, set()), (rel, entry)
            assert set(assets) <= set(m["pools"][entry]["repeats"]), (rel, entry)
    for entry, stated in m["pools"].items():
        side = {a["name"] for a in registry()[entry]["assets"]} - core.get(entry, set())
        assert set(stated["repeats"]) == side
        assert stated["fewer_than_five"] == sorted(p for p, n in stated["phases"].items() if n < 5)
