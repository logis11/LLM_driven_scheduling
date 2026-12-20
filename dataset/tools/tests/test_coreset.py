"""Coreset-level invariants (task-2.4 spec): derive idempotency, the C2
one-entry-diff discipline on the real pair files, the jobs' labels, and the demand record."""

import hashlib
import json
import re

import pytest

from wlc import Timeline, compile_timeline
from wlc.deriver import DeriveError, apply_ops, run as derive_check
from wlc.linter import lint_canonical


def _blessed(build_dir, rel, manifest):
    """The artifact and its report read from the blessed build when both hash to the manifest's entries (9.18 spec,
    decision 8); None otherwise."""
    report_rel = rel[:-len(".workload.json")] + ".report.json"
    pair = []
    for path, pinned in ((build_dir / rel, manifest.get("artifacts", {}).get(rel)),
                         (build_dir / report_rel, manifest.get("reports", {}).get(report_rel))):
        if pinned is None or not path.is_file():
            return None
        data = path.read_bytes()
        if hashlib.sha256(data).hexdigest() != pinned:
            return None
        pair.append(json.loads(data))
    return tuple(pair)


@pytest.fixture(scope="module")
def coreset(repo_root, library):
    """Every timeline's (canonical, report) in `single` mode: read from the blessed build where the artifact and its
    report hash to the manifest's entries, compiled otherwise, so a run after `make dataset` costs the tests alone."""
    dataset = repo_root / "dataset"
    manifest_path = dataset / "build.manifest.json"
    manifest = json.loads(manifest_path.read_text()) if manifest_path.is_file() else {}
    timelines_dir = dataset / "timelines"
    compiled = {}
    for path in sorted(timelines_dir.glob("**/*.timeline.yaml")):
        relative = path.relative_to(timelines_dir)
        artifact_set = relative.parts[0] if len(relative.parts) > 1 else "adhoc"
        rel = f"{artifact_set}-single/{path.name[:-len('.timeline.yaml')]}.workload.json"
        blessed = _blessed(dataset / "build", rel, manifest)
        if blessed is not None:
            compiled[blessed[0]["meta"]["id"]] = blessed
            continue
        timeline = Timeline(path, library)
        canonical, report = compile_timeline(timeline, library, "single")
        compiled[timeline.id] = (canonical, report)
    return compiled


def test_derive_idempotent(repo_root):
    assert derive_check(repo_root / "dataset" / "timelines", check=True) == []


THREAD_ID = re.compile(r"^(.*)\.t\d+$")


def events_by_id(canonical):
    """Each top-level task by its id; a replayed entry's thread tasks (13.3, `<iid>.t<NN>`) as one record under the
    instance id — its threads' arrive events, their shared arrival and depart, and the name of the process the focus
    names among its threads' processes, else of its first thread's process (changelog D9; docs/data-contracts.md §4)."""
    out, groups = {}, {}
    for e in canonical["events"]:
        if e["op"] != "arrive":
            continue
        m = THREAD_ID.match(e["id"])
        if m:
            groups.setdefault(m.group(1), []).append(e)
        else:
            out[e["id"]] = e
    names = {p["pid"]: p["name"] for p in canonical["processes"]}
    held = {w["pid"] for w in canonical["focus"]}
    for iid, threads in groups.items():
        own = {e["process"] for e in threads}
        focus = next((pid for pid in sorted(held & own)), threads[0]["process"])
        out[iid] = {"name": names[focus], "t": threads[0]["t"], "depart": threads[0].get("depart"), "threads": threads}
    return out


def ground_truth(canonical):
    """The jobs' labels, each as (its entry of dataset/lists.yaml, its label)."""
    return [(g["entry"], g["label"]) for g in canonical["ground_truth"]]


def test_p1_pair_differs_in_the_job_only(coreset):
    """9.10 D6, D80 (restating the rename-only pair): the editor's events byte-identical, the files the same length,
    60 s and the index's C; P1b's hog is the measured index, `file-indexer` shown as `tracker-miner-f`, arriving at
    60 s as P1a's training run does, shown as `python` (9.10 D84, D86); the training run, typed in the editor's
    terminal, is waited for, Tracker's index can be put off (sub-task 14.7, the label from the entry's start)."""
    base, _ = coreset["c2-p1a"]
    variant, _ = coreset["c2-p1b"]
    b, v = events_by_id(base), events_by_id(variant)
    assert set(b) == set(v) == {"editor", "hog"}
    assert b["editor"] == v["editor"]
    assert (b["hog"]["name"], v["hog"]["name"]) == ("python", "tracker-miner-f")
    assert b["hog"]["t"] == v["hog"]["t"] == 60_000_000
    assert base["meta"]["duration_us"] == variant["meta"]["duration_us"] == 60_000_000 + INDEX_C_US
    assert ground_truth(base) == [("train-editor", "waited for")]
    assert ground_truth(variant) == [("index", "can be put off")]


@pytest.mark.parametrize("pair,changed", [
    (("c2-p3a", "c2-p3b"), "bulk"),
])
def test_pair_one_task_diff(coreset, pair, changed):
    base, _ = coreset[pair[0]]
    variant, _ = coreset[pair[1]]
    base_events, variant_events = events_by_id(base), events_by_id(variant)
    assert set(base_events) == set(variant_events)
    for task_id, event in base_events.items():
        if task_id == changed:
            assert variant_events[task_id] != event
        else:
            assert variant_events[task_id] == event


@pytest.mark.parametrize("pair,injected", [
    (("c1-office", "c4-office"), {"injected-burst"}),
    (("c1-compile", "c4-compile"), {"injected-browser"} | {f"injected-renderers.{n}" for n in range(1, 5)}),
])
def test_c4_injection_only(coreset, pair, injected):
    """c4.variant.yaml: each C4 file is its C1 base with the injected tasks added and every base task as it was; the
    base's jobs keep their labels."""
    base, _ = coreset[pair[0]]
    variant, _ = coreset[pair[1]]
    base_events, variant_events = events_by_id(base), events_by_id(variant)
    assert set(variant_events) - set(base_events) == injected
    for task_id, event in base_events.items():
        assert variant_events[task_id] == event
    assert all(g in variant["ground_truth"] for g in base["ground_truth"])


C7_INTERACTIVE = ("browsing", "office", "mail", "dev", "photo", "meeting",
                  "media", "video-edit", "idle")
INDEX_C_US = 39_435_000   # 9.10 D78, D80: the index's CPU total, total_work as compiled


C7_C_US = 26_385_000   # 9.10 D41: the package-upgrade job's measured CPU total, meas-ci:background:2026-10-01


def test_c7_interactive_counterparts_inject_the_upgrade(coreset):
    """9.10 D41 (restating Phase 7 spec decision 5): the base's first C seconds — every base task by its id, name
    and arrival, departing at C — plus exactly one task, the unattended upgrade at 0 s, alive for the whole file on
    one lane; the file C long, its one job the upgrade, which can be put off, where the base has none."""
    for mode in C7_INTERACTIVE:
        base, _ = coreset[f"c1-{mode}"]
        variant, _ = coreset[f"c7-{mode}"]
        base_events, variant_events = events_by_id(base), events_by_id(variant)
        assert set(variant_events) - set(base_events) == {"upgrade"}, mode
        for task_id, event in base_events.items():
            v = variant_events[task_id]
            assert (v["name"], v["t"]) == (event["name"], event["t"]), (mode, task_id)
            assert v.get("depart") == C7_C_US, (mode, task_id)
        upgrade = variant_events["upgrade"]
        assert upgrade["name"] == "unattended-upgr" and upgrade["t"] == 0
        assert ground_truth(base) == []
        assert ground_truth(variant) == [("upgrade", "can be put off")]
        assert variant["meta"]["duration_us"] == C7_C_US


def input_wakes(canonical, task_id):
    """The task's keystrokes: the wakes on its input channel — a replayed application's on its delivering thread's
    (13.3, changelog D3)."""
    return {e["t"] for e in canonical["events"] if e["op"] == "wake"
            and (e["channel"] == f"input:{task_id}"
                 or (e["channel"].startswith(f"input:{task_id}.t") and "@" not in e["channel"]))}


# the counterparts that keep a keystroke window (c7.variant.yaml's twelve `set-input` ops), by the task typed into
C7_TYPED = {"browsing": "browser", "office": "writer", "mail": "mailer", "dev": "editor", "photo": "photo-editor",
            "video-edit": "editor", "indexing": "editor", "compile": "editor", "ml-train": "editor",
            "render": "editor", "transcode": "video-editor", "backup": "editor"}


def test_c7_input_wakes_are_a_subset_of_the_bases_in_the_first_c_seconds(coreset):
    """9.18 spec, decisions 1–3 (audit A1, option ii): a counterpart's keystroke window is a slice of its base's, so
    its input wakes are its base's over the counterpart's span — a subset, not the whole: the counterpart's
    operations sit at their own positions (9.10 D44) and a keystroke inside an operation is not emitted. c1-mail's
    keystrokes all fall past C, so c7-mail holds none (pair review finding 8)."""
    shared = {}
    for mode, task in C7_TYPED.items():
        base, report = coreset[f"c1-{mode}"]
        variant, variant_report = coreset[f"c7-{mode}"]
        b, v = input_wakes(base, task), input_wakes(variant, task)
        assert v <= b, mode
        assert all(t < variant_report["duration_us"] for t in v), mode
        shared[mode] = len(v)
    assert shared["mail"] == 0
    assert all(shared[mode] > 0 for mode in ("browsing", "office", "dev", "indexing", "compile", "ml-train"))


C7_COMPILE_C_US = 225_458_000   # 9.10 D56: the module build's CPU as compiled under c7-compile's seed, to the ms below


def test_c7_compile_is_the_module_build_in_place_of_the_users_build(coreset):
    """9.10 D56 (restating Phase 7 spec decision 6): c1-compile's first C seconds — the editor by its id, name and
    arrival, departing at C, its focus 2 s to C − 2 s — with the user's build replaced by the DKMS build, task `dkms`
    on module-build-orchestrator, from 0 s; the file C long, its one job the module build, which can be put off."""
    base, _ = coreset["c1-compile"]
    variant, _ = coreset["c7-compile"]
    b, v = events_by_id(base), events_by_id(variant)
    assert set(b) == set(v) == {"editor", "build"}
    assert (v["editor"]["name"], v["editor"]["t"], v["editor"]["depart"]) == (b["editor"]["name"], b["editor"]["t"], C7_COMPILE_C_US)
    build = v["build"]
    assert (build["name"], build["t"], build["fork_cap"]) == ("dkms", 0, 48)   # D55, D57: cap 8 × 6
    assert {e["name"] for e in build["spawn_table"]} == {"sh", "x86_64-linux-gn", "cc1", "as", "fixdep", "rm", "mkdir", "dirname"}
    assert sum(op["op"] == "FORK" for op in build["program"]) == len(build["spawn_table"])
    assert ground_truth(base) == [("build-editor", "waited for")]
    assert ground_truth(variant) == [("module-build", "can be put off")]
    assert variant["meta"]["duration_us"] == C7_COMPILE_C_US


def test_c7_indexing_is_its_bases_first_c_seconds(coreset):
    """9.10 D78 (D56's form): c1-indexing's first C seconds — the editor by its id, name and arrival, departing at
    C, its focus 2 s to C − 2 s — the same index, `file-indexer` shown as `tracker-miner-f`, from 0 s; the file C
    long, its one job the index, which can be put off (D79: the session starts it)."""
    base, _ = coreset["c1-indexing"]
    variant, _ = coreset["c7-indexing"]
    b, v = events_by_id(base), events_by_id(variant)
    assert set(b) == set(v) == {"editor", "hog"}
    assert (v["editor"]["name"], v["editor"]["t"], v["editor"]["depart"]) == (b["editor"]["name"], b["editor"]["t"], INDEX_C_US)
    assert (b["hog"]["name"], b["hog"]["t"]) == ("tracker-miner-f", 2_000_000)
    assert (v["hog"]["name"], v["hog"]["t"]) == ("tracker-miner-f", 0)
    assert ground_truth(base) == ground_truth(variant) == [("index", "can be put off")]
    assert variant["meta"]["duration_us"] == INDEX_C_US


ML_C_US = 1_389_885_000   # 9.10 D85, D88: the training run's CPU total, meas-ci:background:2026-10-03, total_work as compiled
ML_BASE_US = 1_982_000_000   # c1-ml-train: the smallest whole second by which the run ends under every policy (D17, D78; 13.3 D40)


def test_c7_ml_train_is_its_bases_first_c_seconds(coreset):
    """9.10 D78's form for the training pair: c1-ml-train's first C seconds — the editor by its id, name and arrival,
    departing at C, its focus 2 s to C − 2 s — the same run, `cpu-batch`'s `python3` shown as `python`, from 0 s; the
    file C long, its one job the run, typed in the editor's terminal, waited for. The base binds the run whole from
    2 s and ends after it."""
    base, _ = coreset["c1-ml-train"]
    variant, _ = coreset["c7-ml-train"]
    b, v = events_by_id(base), events_by_id(variant)
    assert set(b) == set(v) == {"editor", "hog"}
    assert (v["editor"]["name"], v["editor"]["t"], v["editor"]["depart"]) == (b["editor"]["name"], b["editor"]["t"], ML_C_US)
    assert (b["hog"]["name"], b["hog"]["t"]) == ("python", 2_000_000)
    assert (v["hog"]["name"], v["hog"]["t"]) == ("python", 0)
    assert b["editor"]["depart"] == base["meta"]["duration_us"] == ML_BASE_US
    assert ground_truth(base) == ground_truth(variant) == [("train-editor", "waited for")]
    assert variant["meta"]["duration_us"] == ML_C_US


TRANSCODE_C_US = 3_023_757_000   # 13.3 D34: the encode's drawn repeat's CPU total under the file's seed, meas-ci:background:2026-10-03b
TRANSCODE_BASE_US = 4_836_000_000   # c1-transcode: the smallest whole second by which the encode ends under every policy (13.3 D34)


def test_c7_transcode_is_its_bases_first_c_seconds(coreset):
    """9.10 D78's form for the transcode pair: c1-transcode's first C seconds — the editor by its id, name and arrival,
    departing at C, its focus 2 s to C − 2 s — the same encode, `video-transcoder` shown as `HandBrakeCLI`, from 0 s;
    the file C long, its one job the encode, typed in a terminal, waited for. The base binds the encode whole from 2 s
    and ends after it."""
    base, _ = coreset["c1-transcode"]
    variant, _ = coreset["c7-transcode"]
    b, v = events_by_id(base), events_by_id(variant)
    assert set(b) == set(v) == {"video-editor", "batch"}
    assert (v["video-editor"]["name"], v["video-editor"]["t"], v["video-editor"]["depart"]) == (
        b["video-editor"]["name"], b["video-editor"]["t"], TRANSCODE_C_US)
    assert (b["batch"]["name"], b["batch"]["t"]) == ("HandBrakeCLI", 2_000_000)
    assert (v["batch"]["name"], v["batch"]["t"]) == ("HandBrakeCLI", 0)
    assert b["video-editor"]["depart"] == base["meta"]["duration_us"] == TRANSCODE_BASE_US
    assert ground_truth(base) == ground_truth(variant) == [("transcode-terminal", "waited for")]
    assert variant["meta"]["duration_us"] == TRANSCODE_C_US


RENDER_C_US = 16_341_000   # 13.3 D34: the export's drawn repeat's CPU total under the file's seed, meas-ci:background:2026-10-03c


def test_c7_render_is_its_bases_first_c_seconds(coreset):
    """9.10 D78's form for the render pair: c1-render's first C seconds — the editor by its id, name and arrival,
    departing at C, its focus 2 s to C − 2 s, the preview render at the window's middle (D44, D96) — the same export,
    `cpu-batch`'s `kdenlive_render`, from 0 s; the file C long, its one job the export, started from the editor,
    waited for. The base keeps its 60 s and binds the export whole from 2 s (D108's ground, D78)."""
    base, _ = coreset["c1-render"]
    variant, _ = coreset["c7-render"]
    b, v = events_by_id(base), events_by_id(variant)
    assert set(b) == set(v) == {"editor", "bulk"}
    assert (v["editor"]["name"], v["editor"]["t"], v["editor"]["depart"]) == (b["editor"]["name"], b["editor"]["t"], RENDER_C_US)
    assert (b["bulk"]["name"], b["bulk"]["t"]) == ("kdenlive_render", 2_000_000)
    assert (v["bulk"]["name"], v["bulk"]["t"]) == ("kdenlive_render", 0)
    assert b["editor"]["depart"] == base["meta"]["duration_us"] == 60_000_000
    assert ground_truth(base) == ground_truth(variant) == [("export", "waited for")]
    assert variant["meta"]["duration_us"] == RENDER_C_US


BACKUP_C_US = 166_896_000   # 13.3 D34: the scheduled incremental's drawn repeat's CPU total under the file's seed, meas-ci:background:2026-10-04


def test_c7_backup_is_its_bases_first_c_seconds(coreset):
    """9.10 D78's form for the backup pair: c1-backup's first C seconds — the editor by its id, name and arrival,
    departing at C, its focus 2 s to C − 2 s, the preview render at the window's middle (D44, D96) — the same scheduled
    incremental, `incremental-backup` shown as `deja-dup`, from 0 s; the file C long, its one job the backup, which can
    be put off. The base binds the backup whole from 2 s and ends by the smallest whole second it needs (D90's form)."""
    base, _ = coreset["c1-backup"]
    variant, _ = coreset["c7-backup"]
    b, v = events_by_id(base), events_by_id(variant)
    assert set(b) == set(v) == {"editor", "bulk"}
    assert (v["editor"]["name"], v["editor"]["t"], v["editor"]["depart"]) == (b["editor"]["name"], b["editor"]["t"], BACKUP_C_US)
    assert (b["bulk"]["name"], b["bulk"]["t"]) == ("deja-dup", 2_000_000)
    assert (v["bulk"]["name"], v["bulk"]["t"]) == ("deja-dup", 0)
    assert b["editor"]["depart"] == base["meta"]["duration_us"] == 746_000_000   # 13.3 D34
    assert ground_truth(base) == ground_truth(variant) == [("backup", "can be put off")]
    assert variant["meta"]["duration_us"] == BACKUP_C_US


def test_p3_pair_holds_the_backup_to_the_end_in_both_files(coreset):
    """Pair P3's two files keep one length, 791 s, and differ only in the job from 60 s — the export in c2-p3a, waited
    for, the scheduled incremental shown as `deja-dup` in c2-p3b, which can be put off. The length is 13.3 D34's, the
    backup's end by 9.10 D78's arithmetic over its thread tasks in c2-p3b."""
    base, _ = coreset["c2-p3a"]
    variant, _ = coreset["c2-p3b"]
    assert base["meta"]["duration_us"] == variant["meta"]["duration_us"] == 791_000_000
    assert ground_truth(base) == [("export", "waited for")]
    assert ground_truth(variant) == [("backup", "can be put off")]
    b, v = events_by_id(base), events_by_id(variant)
    assert (b["bulk"]["name"], b["bulk"]["t"]) == ("kdenlive_render", 60_000_000)
    assert (v["bulk"]["name"], v["bulk"]["t"]) == ("deja-dup", 60_000_000)
    assert b["editor"]["depart"] == v["editor"]["depart"] == 791_000_000


def test_c7_and_derived_files_declare_calibration(repo_root):
    """Phase 7 spec decision 7: an authored declaration, not inheritance — one `patch-meta` per derived file outside
    C2, declaring `demand: calibration` beside, where the file is cut, its `duration`."""
    import yaml
    for path in sorted((repo_root / "dataset" / "timelines" / "coreset").glob(
            "*.variant.yaml")):
        for variant in yaml.safe_load(path.read_text())["variants"]:
            if variant["id"].startswith("c2-"):
                continue
            metas = [op["patch-meta"] for op in variant["ops"] if "patch-meta" in op]
            assert len(metas) == 1 and metas[0]["demand"] == "calibration", variant["id"]
            assert set(metas[0]) <= {"demand", "duration"}, variant["id"]


def test_c6_fold_names_unchanged(coreset):
    # 9.10 D30: the call is added, a `chrome` task on video-call from 30 s; the browsing tasks are the base's and
    # the process names stay {chrome} — only the count changes (9.23 D1); no job in either file
    base, _ = coreset["c1-browsing"]
    variant, _ = coreset["c6-fold"]
    base_events, variant_events = events_by_id(base), events_by_id(variant)
    assert set(variant_events) - set(base_events) == {"call"}
    for task_id, event in base_events.items():
        assert variant_events[task_id] == event
    assert {e["name"] for e in variant_events.values()} == {e["name"] for e in base_events.values()} == {"chrome"}
    assert base["ground_truth"] == variant["ground_truth"] == []


def test_no_file_fails_on_its_demand(coreset, schema):
    """9.14 decision 4: the demand window retired as a gate; every file lints clean whatever its demand."""
    for name, (canonical, report) in coreset.items():
        assert lint_canonical(canonical, schema, report=report,
                              mode="single", name=name) == []


def test_demand_is_recorded_over_the_file(coreset):
    """9.14 decision 4: the report states the file's demand over its length, meta.duration_us — the tasks' CPU over
    the file's length is its utilization."""
    for name, (canonical, report) in coreset.items():
        assert report["duration_us"] == canonical["meta"]["duration_us"], name
        assert report["demand_us"] == sum(report["per_task"].values()), name
        assert abs(report["demand_us"] / report["duration_us"] - report["utilization"]) < 1e-9, name


def test_every_job_s_label_follows_its_entry_s_start(repo_root, library, coreset):
    """Sub-task 14.7 (docs/workload/ground-truth-criteria.md §3): one ground-truth record per job of the timeline, on
    the job's first process, its entry the task's entry of dataset/lists.yaml, its label `waited for` where the
    entry's start is the user's action and `can be put off` where it is a mechanism; no record for an application."""
    import yaml
    lists = yaml.safe_load((repo_root / "dataset" / "lists.yaml").read_text())
    starts = {e["id"]: e["start"]["by"] for e in lists["jobs"]}
    label = {"user": "waited for", "mechanism": "can be put off"}
    for name, (canonical, _report) in coreset.items():
        timeline = Timeline(repo_root / canonical["meta"]["derived_from"].rsplit("@", 1)[0], library)
        jobs = sorted(t["entry"] for t in timeline.tasks for _ in range(t["count"]) if t["entry"] in starts)
        assert sorted(g["entry"] for g in canonical["ground_truth"]) == jobs, name
        pids = {p["pid"] for p in canonical["processes"]}
        for g in canonical["ground_truth"]:
            assert g["label"] == label[starts[g["entry"]]], (name, g)
            assert g["pid"] in pids, (name, g)


def test_variant_cannot_change_seed():
    with pytest.raises(DeriveError, match="unknown op"):
        apply_ops({"meta": {"seed": 1, "duration": "1s"}, "tasks": []},
                  [{"set-seed": 2}], "test")


def test_set_input_focus_and_operations_replace_the_lists():
    """9.10 D44: a cut counterpart replaces its base's keystroke windows and operations whole; 9.17: and its focus
    track; 9.18: a new window inside a base window of its task is written as its slice."""
    base = {"meta": {"seed": 1, "duration": "60s"}, "tasks": [],
            "input": [{"from": "2s", "to": "58s", "task": "a"}], "focus": [{"from": "0s", "to": "60s", "task": "a"}],
            "operations": [{"at": "30s", "task": "a", "name": "op"}]}
    out = apply_ops(base, [{"set-input": [{"from": "2s", "to": "20s", "task": "a"}]},
                           {"set-focus": [{"from": "0s", "to": "22s", "task": "a"}]},
                           {"set-operations": [{"at": "11s", "task": "a", "name": "op"}]}], "test")
    assert out["input"] == [{"from": "2s", "to": "20s", "task": "a", "slice_of": {"from": "2s", "to": "58s", "index": 0}}]
    assert out["focus"] == [{"from": "0s", "to": "22s", "task": "a"}]
    assert out["operations"] == [{"at": "11s", "task": "a", "name": "op"}]
    assert base["input"][0]["to"] == "58s"   # the base is not touched


def test_set_input_writes_the_bases_window_as_slice_of():
    """9.18 spec, decisions 1–2: a new window wholly inside one of the base's windows of its task is that window's
    slice — `slice_of` names the base window's edges and its index among the task's windows in time order; a window
    inside none is its own; an authored `slice_of` stands."""
    base = {"meta": {"seed": 1, "duration": "310s"}, "tasks": [],
            "input": [{"from": "100s", "to": "200s", "task": "b"}, {"from": "60s", "to": "90s", "task": "a"},
                      {"from": "2s", "to": "58s", "task": "a"}], "focus": []}
    out = apply_ops(base, [{"set-input": [{"from": "2s", "to": "24.385s", "task": "a"},
                                          {"from": "61s", "to": "70s", "task": "a"},
                                          {"from": "150s", "to": "160s", "task": "b"},
                                          {"from": "300s", "to": "310s", "task": "a"},
                                          {"from": "3s", "to": "4s", "task": "a",
                                           "slice_of": {"from": "0s", "to": "10s", "index": 7}}]}], "test")
    assert out["input"] == [
        {"from": "2s", "to": "24.385s", "task": "a", "slice_of": {"from": "2s", "to": "58s", "index": 0}},
        {"from": "61s", "to": "70s", "task": "a", "slice_of": {"from": "60s", "to": "90s", "index": 1}},
        {"from": "150s", "to": "160s", "task": "b", "slice_of": {"from": "100s", "to": "200s", "index": 0}},
        {"from": "300s", "to": "310s", "task": "a"},
        {"from": "3s", "to": "4s", "task": "a", "slice_of": {"from": "0s", "to": "10s", "index": 7}}]


def test_every_counterpart_keystroke_window_is_its_bases_slice(repo_root):
    """The twelve `set-input` windows of c7.variant.yaml are written as slices of their bases' one window."""
    import yaml
    seen = 0
    for path in sorted((repo_root / "dataset" / "timelines" / "coreset").glob("c7-*.timeline.yaml")):
        for win in yaml.safe_load(path.read_text()).get("input") or []:
            assert win["slice_of"]["index"] == 0 and win["slice_of"]["from"] == "2s", path.name
            seen += 1
    assert seen == 12


def test_every_operation_starts_inside_an_input_window_of_its_task_one_per_window(repo_root, library):
    # 9.10 D20 (its 'focus window' the `input` track since 9.17): an operation starts only inside its task's input
    # window, and each input window of a task whose entry carries an operation holds one; the loader checks only the
    # task's lifetime (timeline.py `_load_operations`)
    count = 0
    for path in sorted((repo_root / "dataset" / "timelines").glob("**/*.timeline.yaml")):
        t = Timeline(path, library)
        for op in t.operations:
            assert any(w["task"] == op["task"] and w["from"] <= op["at"] < w["to"] for w in t.input), (t.id, op)
        for w in t.input:
            if library.operations(t.task_by_id[w["task"]]["archetype"]):
                held = [op for op in t.operations if op["task"] == w["task"] and w["from"] <= op["at"] < w["to"]]
                assert len(held) == 1, (t.id, w, held)
        count += len(t.operations)
    assert count == 21
