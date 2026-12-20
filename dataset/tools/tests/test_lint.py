"""Linter behavior: repo lints on the real repo, the freeze gate, the
registry subset rule, and timeline structural rules."""

import pytest
import yaml

from wlc import Timeline, TimelineError, compile_timeline
from wlc.linter import lint_bound_sources, lint_canonical, lint_repo


def test_real_repo_lint_clean(repo_root):
    errors = lint_repo(repo_root / "dataset" / "archetypes.yaml",
                       repo_root / "dataset" / "sources.yaml",
                       repo_root / "docs" / "references.md")
    assert errors == []


def test_repo_is_freeze_clean(repo_root):
    """All meas-pending placeholders have been folded in (cli:3/gui:2)."""
    errors = lint_repo(repo_root / "dataset" / "archetypes.yaml",
                       repo_root / "dataset" / "sources.yaml",
                       repo_root / "docs" / "references.md", freeze=True)
    assert errors == []


PROBE_ENTRY = (
    "archetypes:\n"
    "  probe:\n"
    "    category_source: meas\n"
    "    pattern: {{program: []}}\n"
    "    params:\n"
    "      x: {{dist: constant, value_us: 1, sampling: per-task,\n"
    "          source: {source}}}\n"
    "    lifetime: finite\n"
    "    binding_params: []\n"
    "    scalable: []\n"
    "    validation_stats: {{}}\n"
    "    modeling_notes: probe\n")


def test_freeze_rejects_meas_pending(repo_root, tmp_path):
    archetypes = tmp_path / "archetypes.yaml"
    archetypes.write_text(PROBE_ENTRY.format(source="meas-pending"))
    sources = repo_root / "dataset" / "sources.yaml"
    references = repo_root / "docs" / "references.md"
    assert lint_repo(archetypes, sources, references, freeze=False) == []
    errors = lint_repo(archetypes, sources, references, freeze=True)
    assert errors == ["probe.x: meas-pending after freeze"]


def test_repo_lint_refuses_declared_class(repo_root, tmp_path):
    """Sub-task 14.7: no entry carries `declared_class` — a process's values are the process table's."""
    sources = repo_root / "dataset" / "sources.yaml"
    references = repo_root / "docs" / "references.md"
    archetypes = tmp_path / "archetypes.yaml"
    text = PROBE_ENTRY.format(source="meas-ci:background:2026-09-19")
    archetypes.write_text(text)
    assert lint_repo(archetypes, sources, references) == []
    archetypes.write_text(text.replace("    category_source: meas\n", "    category_source: meas\n    declared_class: idle\n"))
    errors = lint_repo(archetypes, sources, references)
    assert len(errors) == 1 and errors[0].startswith("probe: declared_class"), errors


def test_repo_lint_requires_each_operation_s_largest_run_and_its_channel(repo_root, tmp_path):
    """Timer wakes by origin, decision 17: an operation carries its largest run's table and the channel it takes."""
    sources = repo_root / "dataset" / "sources.yaml"
    references = repo_root / "docs" / "references.md"
    data = yaml.safe_load((repo_root / "dataset" / "archetypes.yaml").read_text())
    op = data["archetypes"]["image-editor"]["params"]["operations"]["unsharp-mask"]
    del op["largest_run"]
    op["largest_run_channel"] = "input"
    archetypes = tmp_path / "archetypes.yaml"
    archetypes.write_text(yaml.safe_dump(data))
    errors = lint_repo(archetypes, sources, references)
    assert "image-editor.operations.unsharp-mask: missing 'largest_run'" in errors
    assert "image-editor.operations.unsharp-mask: bad largest_run_channel 'input'" in errors


def canonical_of(program, spawned=None):
    """A minimal schema-valid file around one task's program — with `spawned`, the task forks one child carrying it.
    The process table holds the root (pid 1) and the task's process (pid 2), the latter closed at 1 s."""
    task = {"t": 0, "op": "arrive", "id": "a", "name": "x", "process": 2, "program": program}
    if spawned is not None:
        task["program"] = [{"op": "FORK"}, {"op": "WAIT", "channel": "children:a"}, {"op": "EXIT"}]
        task["spawn_table"] = [{"id": "a.c", "name": "y", "program": spawned}]
        task["fork_cap"] = 1
    else:
        task["depart"] = 1_000_000
    return {"meta": {"id": "t", "derived_from": "t.timeline.yaml@abcdef1",
                     "sampled": {"seed": 1, "archetypes": "archetypes.yaml@abcdef1"}, "duration_us": 1_000_000},
            "ground_truth": [], "focus": [],
            "processes": [{"pid": 1, "ppid": None, "name": "systemd", "cmdline": "/sbin/init", "t_arrive": 0},
                          {"pid": 2, "ppid": 1, "name": "x", "cmdline": "/usr/bin/x", "t_arrive": 0,
                           "t_depart": 1_000_000}],
            "events": [task]}


TIMER, RUN = {"op": "TIMER", "period_us": 10}, {"op": "RUN", "us": 5}


@pytest.mark.parametrize("program,ok", [
    ([TIMER, RUN, TIMER], True),                                            # TIMER literally first (the last, 9.23 N1)
    ([{"op": "LOOP", "count": "unbounded", "body": [TIMER, RUN]}], True),   # a LOOP head whose body begins with TIMER
    ([RUN, TIMER], False),                                                  # a run before the first tick
    ([{"op": "LOOP", "count": "unbounded", "body": [RUN, TIMER]}], False),
    ([{"op": "WAIT", "channel": "timer:a"}, RUN, TIMER], False),            # a wait before the first tick
    ([{"op": "WAIT", "channel": "timer:a"}, RUN, {"op": "WAIT", "channel": "timer:a"}], True),   # no TIMER: no rule
])
def test_timer_first_invariant(schema, program, ok):
    """9.11 D11, D33 (9.13 spec decision 8): a program that contains a TIMER anywhere has a TIMER as its first
    executed instruction, descending LOOP heads, so TIMER's t₀ — its first execution — is the task's arrival."""
    errors = lint_canonical(canonical_of(program), schema)
    assert (errors == []) == ok, errors
    if not ok:
        assert len(errors) == 1 and errors[0].startswith("a: TIMER") and "first executed" in errors[0]


def test_timer_first_invariant_covers_spawned_tasks(schema):
    errors = lint_canonical(canonical_of(None, spawned=[RUN, TIMER, {"op": "EXIT"}]), schema)
    assert len(errors) == 1 and errors[0].startswith("a.c: TIMER")
    assert lint_canonical(canonical_of(None, spawned=[TIMER, RUN, {"op": "EXIT"}]), schema) == []


def test_registry_subset_rule(repo_root, tmp_path):
    sources = tmp_path / "sources.yaml"
    sources.write_text((repo_root / "dataset" / "sources.yaml").read_text()
                       + "\n  ghost-source:\n    type: scholarly\n"
                         "    notes: not in references\n")
    errors = lint_repo(repo_root / "dataset" / "archetypes.yaml", sources,
                       repo_root / "docs" / "references.md")
    assert errors == ["registry id 'ghost-source' has no docs/references.md "
                      "entry (subset lint)"]


BASE = {
    "meta": {"id": "bad", "seed": 1, "duration": "10s", "demand": "calibration"},
    "tasks": [{"id": "player", "name": "mpv", "archetype": "audio-player", "entry": "mpv-audio",
               "arrive": "0s", "depart": "10s"}],
}


def load_bad(tmp_path, mutate):
    data = {"meta": dict(BASE["meta"]),
            "tasks": [dict(t) for t in BASE["tasks"]], "input": [], "focus": []}
    mutate(data)
    path = tmp_path / "bad.timeline.yaml"
    path.write_text(yaml.safe_dump(data))
    return path


@pytest.mark.parametrize("expect,mutate", [
    ("unknown archetype",
     lambda d: d["tasks"][0].update(archetype="nonesuch")),
    ("not in 'audio-player' binding_params",
     lambda d: d["tasks"][0].update(bind={"burst_len": 5})),
    ("missing bind keys",
     lambda d: d["tasks"].append({"id": "job", "name": "7z",
                                  "archetype": "file-archiver", "entry": "archive-terminal",
                                  "arrive": "0s"})),
    ("depart missing but archetype lifetime is 'segment-bound'",
     lambda d: d["tasks"][0].pop("depart")),
    ("depart present but archetype lifetime is 'finite'",
     lambda d: d["tasks"].append({"id": "job", "name": "python3",
                                  "archetype": "cpu-batch", "entry": "train-terminal",
                                  "arrive": "0s", "depart": "5s",
                                  "bind": {"total_work": "1s", "program": "python3"}})),
    ("spawned-only",
     lambda d: d["tasks"].append({"id": "kid", "name": "cc1",
                                  "archetype": "compiler-child", "arrive": "0s"})),
    ("duplicate task id",
     lambda d: d["tasks"].append(dict(d["tasks"][0]))),
    # sub-task 14.7: the file's length is meta.duration; no segments track; a task names its entry of the lists
    ("meta missing 'duration'",
     lambda d: d["meta"].pop("duration")),
    ("meta.duration must be positive",
     lambda d: d["meta"].update(duration="0s")),
    ("a segments track",
     lambda d: d.update(segments=[{"from": "0s", "to": "10s", "mode": "office"}])),
    ("outside the file's duration",
     lambda d: d["tasks"][0].update(depart="11s")),
    ("entry must name an entry of dataset/lists.yaml",
     lambda d: d["tasks"][0].update(entry=7)),
    ("no input channel",
     lambda d: d["input"].append({"from": "1s", "to": "2s", "task": "player"})),
    ("input windows overlap",
     lambda d: (d["tasks"].append({"id": "ed", "name": "code",
                                   "archetype": "code-editor", "entry": "code",
                                   "arrive": "0s", "depart": "10s"}),
                d["focus"].append({"from": "0s", "to": "10s", "task": "ed"}),
                d["input"].extend([{"from": "1s", "to": "5s", "task": "ed"},
                                   {"from": "4s", "to": "6s", "task": "ed"}]))),
    ("input window outside task",
     lambda d: (d["tasks"].append({"id": "ed", "name": "code",
                                   "archetype": "code-editor", "entry": "code",
                                   "arrive": "2s", "depart": "10s"}),
                d["focus"].append({"from": "2s", "to": "10s", "task": "ed"}),
                d["input"].append({"from": "1s", "to": "5s", "task": "ed"}))),
    # 9.17: the window-focus track
    ("missing focus track",
     lambda d: d.pop("focus")),
    ("focus targets unknown task",
     lambda d: d["focus"].append({"from": "1s", "to": "2s", "task": "nobody"})),
    ("a counted task",
     lambda d: (d["tasks"].append({"id": "tabs", "name": "chrome", "archetype": "renderer-hidden",
                                   "entry": "chrome", "arrive": "0s", "depart": "10s", "count": 3}),
                d["focus"].append({"from": "0s", "to": "10s", "task": "tabs"}))),
    ("focus interval outside task",
     lambda d: d["focus"].append({"from": "0s", "to": "11s", "task": "player"})),
    ("focus intervals overlap",
     lambda d: (d["tasks"].append({"id": "ed", "name": "code", "archetype": "code-editor", "entry": "code",
                                   "arrive": "0s", "depart": "10s"}),
                d["focus"].extend([{"from": "0s", "to": "6s", "task": "player"},
                                   {"from": "5s", "to": "10s", "task": "ed"}]))),
    ("lies outside its focus intervals",
     lambda d: (d["tasks"].append({"id": "ed", "name": "code", "archetype": "code-editor", "entry": "code",
                                   "arrive": "0s", "depart": "10s"}),
                d["focus"].append({"from": "0s", "to": "4s", "task": "ed"}),
                d["input"].append({"from": "1s", "to": "5s", "task": "ed"}))),
    # 9.18: a window that is a slice of a stream window
    ("slice_of missing 'index'",
     lambda d: (d["tasks"].append({"id": "ed", "name": "code", "archetype": "code-editor", "entry": "code",
                                   "arrive": "0s", "depart": "10s"}),
                d["focus"].append({"from": "0s", "to": "10s", "task": "ed"}),
                d["input"].append({"from": "1s", "to": "5s", "task": "ed", "slice_of": {"from": "1s", "to": "9s"}}))),
    ("slice_of.index must be a non-negative integer",
     lambda d: (d["tasks"].append({"id": "ed", "name": "code", "archetype": "code-editor", "entry": "code",
                                   "arrive": "0s", "depart": "10s"}),
                d["focus"].append({"from": "0s", "to": "10s", "task": "ed"}),
                d["input"].append({"from": "1s", "to": "5s", "task": "ed",
                                   "slice_of": {"from": "1s", "to": "9s", "index": -1}}))),
    ("lies outside the stream window it names as slice_of",
     lambda d: (d["tasks"].append({"id": "ed", "name": "code", "archetype": "code-editor", "entry": "code",
                                   "arrive": "0s", "depart": "10s"}),
                d["focus"].append({"from": "0s", "to": "10s", "task": "ed"}),
                d["input"].append({"from": "1s", "to": "5s", "task": "ed",
                                   "slice_of": {"from": "2s", "to": "9s", "index": 0}}))),
    ("meta.demand",
     lambda d: d["meta"].update(demand="whatever")),
])
def test_timeline_rules(tmp_path, library, expect, mutate):
    with pytest.raises(TimelineError, match=expect):
        Timeline(load_bad(tmp_path, mutate), library)


def test_real_timelines_bound_values_are_sourced(repo_root):
    """9.18 spec, decision 4 (9.10 D32): every value a core-set timeline binds carries a source tag or a label."""
    registry = yaml.safe_load((repo_root / "dataset" / "sources.yaml").read_text())["sources"]
    errors = []
    for path in sorted((repo_root / "dataset" / "timelines").glob("**/*.timeline.yaml")):
        errors.extend(lint_bound_sources(path, registry))
    assert errors == []


REGISTRY = {"meas-ci": {"type": "measurement", "locator_pattern": r"^[a-z0-9_-]+:\d{4}-\d{2}-\d{2}[a-z]?$"},
            "glam": {"type": "deployed-system"}}


def bound_task(bind=None, count=None, source=None):
    task = {"id": "job", "name": "x", "archetype": "cpu-batch", "entry": "train-terminal", "arrive": "0s"}
    if bind is not None:
        task["bind"] = bind
    if count is not None:
        task["count"] = count
    if source is not None:
        task["source"] = source
    return task


@pytest.mark.parametrize("task,expect", [
    (bound_task({"total_work": "1s"}, source={"total_work": "meas-ci:background:2026-10-01"}), []),
    (bound_task({"total_work": "1s"}, source={"total_work": "design"}), []),
    (bound_task({"total_work": "1s", "program": "p"},
                source={"total_work": "meas-ci:background:2026-10-01", "program": ["glam", "meas-ci:desktop:2026-10-04"]}), []),
    (bound_task(count=4, source={"count": ["glam", "meas-ci:desktop:2026-10-04"]}), []),
    (bound_task(), []),                                              # nothing bound, nothing to source
    (bound_task({"total_work": "1s"}), ["bound values ['total_work'] carry no source map"]),
    (bound_task(count=4), ["bound values ['count'] carry no source map"]),
    (bound_task({"total_work": "1s", "program": "p"}, source={"total_work": "design"}),
     ["bound values ['program'] have no source entry"]),
    (bound_task({"total_work": "1s"}, source={"total_work": "design", "lane_share": "design"}),
     ["source entries ['lane_share'] name no bound value"]),
    (bound_task({"total_work": "1s"}, source={"total_work": "guess"}), ["source id 'guess' not in registry"]),
    (bound_task({"total_work": "1s"}, source={"total_work": "meas-ci:background:yesterday"}),
     ["locator 'background:yesterday' violates meas-ci pattern"]),
    (bound_task({"total_work": "1s"}, source={"total_work": ["design", "glam"]}), ["a label stands alone"]),
    (bound_task({"total_work": "1s"}, source={"total_work": []}), ["source of 'total_work' is empty"]),
])
def test_bound_values_carry_a_source_tag_or_a_label(tmp_path, task, expect):
    """9.18 spec, decision 4: `source` mirrors the bound values — the `bind` keys and `count` when stated — each a
    registry tag, a list of tags, or one of the labels design / convention / arithmetic."""
    path = tmp_path / "probe.timeline.yaml"
    path.write_text(yaml.safe_dump({"meta": {"id": "probe", "seed": 1, "duration": "10s"}, "tasks": [task],
                                    "input": [], "focus": []}))
    errors = lint_bound_sources(path, REGISTRY)
    assert len(errors) == len(expect)
    for error, fragment in zip(errors, expect):
        assert fragment in error, error


def test_no_demand_window_gates_a_file(tmp_path, library, schema):
    """9.14 decision 4: the demand window is retired as a gate — an underloaded default-class file lints clean, its
    demand a measured fact the compile report states."""
    data = {"meta": {"id": "under", "seed": 1, "duration": "60s"},
            "tasks": [{"id": "job", "name": "python3", "archetype": "cpu-batch", "entry": "train-terminal",
                       "arrive": "0s",
                       "bind": {"total_work": "20s", "program": "python3"}}],
            "focus": []}
    path = tmp_path / "under.timeline.yaml"
    path.write_text(yaml.safe_dump(data))
    timeline = Timeline(path, library)

    canonical, report = compile_timeline(timeline, library, "single")
    assert lint_canonical(canonical, schema, report=report, mode="single") == []
    assert report["demand_class"] == "oversubscribed" and report["utilization"] == 20 / 60
    assert "per_segment" not in report


def test_a_heavy_event_states_its_runs_and_no_gap(tmp_path):
    # 9.5 D64: chrome's MemoryInfra pass is carried as its own stated event — its runs, their count and the span they
    # were counted over. It states no interval, because no repeat held two of them to measure one.
    import yaml
    from wlc import linter
    ev = {"comm": "MemoryInfra", "run_floor_ms": 30, "count": 8, "span_s": 22800.1, "rate_per_s": 0.000351,
          "run": {"dist": "quantiles", "p": [50939, 50939, 52001, 53255, 54695, 55068, 59377, 59997, 59997, 59997],
                  "sampling": "per-iteration", "source": "meas-ci"}}
    lib = {"archetypes": {"web-browser": {"category_source": "meas", "lifetime": "segment-bound",
                                          "pattern": {"program": []}, "params": {"heavy_events": [ev]}}}}
    a = tmp_path / "archetypes.yaml"; a.write_text(yaml.safe_dump(lib))
    src = tmp_path / "sources.yaml"; src.write_text(yaml.safe_dump({"sources": {"meas-ci": {"type": "measurement"}}}))
    refs = tmp_path / "references.md"; refs.write_text("- `meas-ci` — the campaign's own runs\n")
    errs = linter.lint_repo(str(a), str(src), str(refs))
    assert not [e for e in errs if "heavy_events" in e], errs

    ev_gap = dict(ev, gap=ev["run"])
    lib["archetypes"]["web-browser"]["params"]["heavy_events"] = [ev_gap]
    a.write_text(yaml.safe_dump(lib))
    errs = linter.lint_repo(str(a), str(src), str(refs))
    assert any("states no gap" in e for e in errs), errs


@pytest.mark.parametrize("focus,expect", [
    ([{"t_start": 0, "t_end": 1_000_000, "pid": 2}], None),
    ([{"t_start": 0, "t_end": 1_000_000, "pid": 9}], "not a listed process"),
    ([{"t_start": 0, "t_end": 2_000_000, "pid": 2}], "outside its pinned lifetime"),
    ([{"t_start": 500_000, "t_end": 1_000_000, "pid": 2}, {"t_start": 0, "t_end": 400_000, "pid": 2}],
     "not sorted"),
    ([{"t_start": 0, "t_end": 600_000, "pid": 2}, {"t_start": 500_000, "t_end": 1_000_000, "pid": 2}],
     "overlap"),
])
def test_canonical_focus_track_names_live_listed_processes_in_order(schema, focus, expect):
    """9.17 spec decisions 2 and 3 (docs/data-contracts.md §4): the canonical focus list names listed processes by pid
    within their pinned lifetimes, in time order, never overlapping."""
    doc = canonical_of([{"op": "WAIT", "channel": "input:a"}, {"op": "RUN", "us": 5}, {"op": "WAIT", "channel": "input:a"}])
    doc["focus"] = focus
    errors = lint_canonical(doc, schema)
    if expect is None:
        assert errors == []
    else:
        assert len(errors) == 1 and expect in errors[0], errors


def _proc(pid, ppid, t_arrive=0, **extra):
    return {"pid": pid, "ppid": ppid, "name": f"p{pid}", "cmdline": f"/usr/bin/p{pid}", "t_arrive": t_arrive, **extra}


def _table(*procs):
    return lambda d: d.update(processes=list(procs))


@pytest.mark.parametrize("mutate,expect", [
    (lambda d: None, None),
    (_table(_proc(1, None), _proc(2, 1, t_depart=1_000_000), _proc(2, 1)), "pid 2 listed more than once"),
    (_table(_proc(1, None), _proc(3, 1), _proc(2, 1, t_depart=1_000_000)), "processes not sorted by pid"),
    (_table(_proc(1, None), _proc(2, None, t_depart=1_000_000)), "2 processes without a parent"),
    (_table(_proc(1, None), _proc(2, 5, t_depart=1_000_000)), "process 2: its parent 5 is not listed"),
    (_table(_proc(1, None, t_arrive=10), _proc(2, 1, t_depart=1_000_000)), "process 2 starts before its parent 1"),
    (_table(_proc(1, None), _proc(2, 1, t_depart=0)), "process 2: t_depart <= t_arrive"),
    (_table(_proc(1, None), _proc(3, 1, t_depart=1_000_000)), "a: process 2 is not listed"),
    (_table(_proc(1, None), _proc(2, 1, t_arrive=10, t_depart=1_000_000)), "a: arrives before its process 2"),
    (lambda d: d.update(ground_truth=[{"pid": 7, "entry": "index", "label": "can be put off"}]),
     "ground_truth names 7"),
])
def test_canonical_process_table(schema, mutate, expect):
    """docs/data-contracts.md §4: each pid listed once, sorted by pid; one root, the only process without a parent;
    every parent listed and started no later than its child; a closed process closed after it starts; every thread
    names a listed process started by its arrival; every ground_truth record names a listed process."""
    doc = canonical_of([{"op": "WAIT", "channel": "input:a"}, {"op": "RUN", "us": 5}, {"op": "WAIT", "channel": "input:a"}])
    mutate(doc)
    errors = lint_canonical(doc, schema)
    if expect is None:
        assert errors == []
    else:
        assert any(expect in e for e in errors), errors


def test_freeze_rejects_a_bound_value_tagged_meas_pending(tmp_path):
    """9.15 (W-0750): a value awaiting measurement carries meas-pending, which the freeze rejects in a timeline's bound
    values as in the library's params."""
    registry = dict(REGISTRY, **{"meas-pending": {"type": "measurement"}})
    path = tmp_path / "probe.timeline.yaml"
    path.write_text(yaml.safe_dump({"meta": {"id": "probe", "seed": 1, "duration": "10s"}, "input": [], "focus": [],
                                    "tasks": [bound_task({"total_work": "1s", "program": "p"},
                                                         source={"total_work": "meas-pending",
                                                                 "program": ["glam", "meas-pending"]})]}))
    assert lint_bound_sources(path, registry) == []
    assert lint_bound_sources(path, registry, freeze=True) == [
        "probe.timeline.yaml: task 'job'.program: meas-pending after freeze",
        "probe.timeline.yaml: task 'job'.total_work: meas-pending after freeze"]


def test_real_timelines_are_freeze_clean(repo_root):
    registry = yaml.safe_load((repo_root / "dataset" / "sources.yaml").read_text())["sources"]
    errors = []
    for path in sorted((repo_root / "dataset" / "timelines").glob("**/*.timeline.yaml")):
        errors.extend(lint_bound_sources(path, registry, freeze=True))
    assert errors == []


def _cited(dataset):
    return [dataset / "archetypes.yaml",
            *sorted((dataset / "timelines").glob("**/*.timeline.yaml")),
            *sorted((dataset / "timelines").glob("**/*.variant.yaml"))]


def test_every_cited_campaign_has_its_release(repo_root):
    """9.15 (W-0732): every meas-ci campaign the data cites resolves to a release in dataset/meas-releases.yaml, each
    release with its page and each asset's sha256."""
    from wlc.linter import lint_releases, meas_ci_tags
    dataset = repo_root / "dataset"
    assert lint_releases(dataset / "meas-releases.yaml", _cited(dataset)) == []
    mapped = yaml.safe_load((dataset / "meas-releases.yaml").read_text())["campaigns"]
    assert set(meas_ci_tags(_cited(dataset))) <= set(mapped)


def test_release_lint_reports_an_unmapped_campaign_and_a_malformed_entry(tmp_path):
    from wlc.linter import lint_releases
    data = tmp_path / "probe.timeline.yaml"
    data.write_text(yaml.safe_dump({"tasks": [{"source": {"total_work": "meas-ci:background:2099-01-01",
                                                          "count": ["glam", "meas-ci:desktop:2099-01-02"]}}],
                                    "validation": {"referee": "meas-ci"}}))
    url = "https://github.com/o/r/releases/tag/{}"
    releases = tmp_path / "meas-releases.yaml"
    releases.write_text(yaml.safe_dump({"campaigns": {
        "meas-ci:desktop:2099-01-02": [{"release": "meas-ci-desktop-2099-01-02", "url": url.format("other"),
                                        "assets": [{"name": "a.zip", "sha256": "abc"}]}]}}))
    errors = lint_releases(releases, [data])
    assert len(errors) == 3, errors
    assert "meas-ci-desktop-2099-01-02's url" in errors[0]
    assert "asset 'a.zip' needs a name and a 64-hex sha256" in errors[1]
    assert errors[2].startswith("meas-ci:background:2099-01-01 (in probe.timeline.yaml) resolves to no release")
    releases.write_text(yaml.safe_dump({"campaigns": {
        "meas-ci:desktop:2099-01-02": [{"release": "meas-ci-desktop-2099-01-02",
                                        "url": url.format("meas-ci-desktop-2099-01-02"),
                                        "assets": [{"name": "a.zip", "sha256": "0" * 64}]}],
        "meas-ci:background:2099-01-01": [{"release": "meas-ci-background-2099-01-01",
                                           "url": url.format("meas-ci-background-2099-01-01"),
                                           "assets": [{"name": "b.zip", "sha256": "f" * 64}]}]}}))
    assert lint_releases(releases, [data]) == []


@pytest.mark.parametrize("channel,expect", [
    ("event:b", None),
    ("event:b@a", None),                       # the per-waker form
    ("input:b", "never awaited by 'b'"),       # b waits on event:b and event:b@a alone
    ("event:a", "not 'b''s own channel"),
    ("event:bb", "not 'b''s own channel"),     # sharing the id as a prefix
    ("timer:b", "schema"),                     # the schema admits input: and event: alone
])
def test_a_channel_wake_names_its_target_s_own_awaited_channel(schema, channel, expect):
    """13.3 changelog D3 (the simulator's stage AG): a WAKE naming a channel names its top-level target's own input:
    or event: channel, one the target's program waits on."""
    doc = canonical_of([RUN, {"op": "WAKE", "target": "b", "channel": channel}, {"op": "WAIT", "channel": "input:a"}])
    doc["events"].append({"t": 0, "op": "arrive", "id": "b", "name": "y", "process": 2,
                          "depart": 1_000_000, "program": [{"op": "WAIT", "channel": "event:b"}, RUN,
                                                           {"op": "WAIT", "channel": "event:b@a"}]})
    errors = lint_canonical(doc, schema)
    if expect is None:
        assert errors == []
    elif expect == "schema":
        assert errors
    else:
        assert len(errors) == 1 and expect in errors[0], errors


UNTIL = lambda t: {"op": "WAIT_UNTIL", "t": t}


@pytest.mark.parametrize("program,expect", [
    ([UNTIL(10), RUN, UNTIL(10), RUN, UNTIL(40), RUN, {"op": "WAIT", "channel": "event:a"}], None),
    ([UNTIL(40), RUN, UNTIL(10), RUN, UNTIL(50)], "WAIT_UNTIL at 10 before the one before it (40)"),
    ([{"op": "LOOP", "count": 2, "body": [UNTIL(10), RUN]}, {"op": "WAIT", "channel": "event:a"}],
     "WAIT_UNTIL inside a LOOP"),
    ([UNTIL(10), RUN, {"op": "WAIT", "channel": "until:a"}], "an until: channel is WAIT_UNTIL's own"),
    ([UNTIL(10), RUN, UNTIL(20)], None),   # a segment-bound program may end on one
])
def test_a_wait_until_stands_in_a_top_level_program_in_time_order(schema, program, expect):
    """13.3 changelog D14 (the simulator's stage AH): WAIT_UNTIL in a top-level program outside a LOOP, its times in
    program order from the arrival on; no step names an until: channel."""
    errors = lint_canonical(canonical_of(program), schema)
    if expect is None:
        assert errors == []
    else:
        assert len(errors) == 1 and expect in errors[0], errors


def test_a_wait_until_in_a_spawned_program_or_a_wake_on_its_channel_is_refused(schema):
    errors = lint_canonical(canonical_of(None, spawned=[UNTIL(10), {"op": "EXIT"}]), schema)
    assert errors == ["a.c: WAIT_UNTIL inside a LOOP or a spawn-table program"]
    doc = canonical_of([UNTIL(10), RUN, {"op": "WAIT", "channel": "event:a"}])
    doc["events"].append({"t": 5, "op": "wake", "target": "a", "channel": "until:a"})
    assert any("wake on 'until:a'" in e for e in lint_canonical(doc, schema))
