"""The runner (8.6 spec): the matrix from the per-experiment spec, invocation
through contract 10 with both programs executed twice, the execution cache,
the run directories and manifests, and the pipeline through the report on a
handful of coreset files via the generated smoke spec."""

import hashlib
import json
import os
import subprocess
import sys
import textwrap

import pytest
import yaml

from conftest import FIXTURES, REPO, TOOLS
from harness import guards as guards_mod
from harness.evaluator import GateError
from harness.outputs import read_csv
from harness.runner import (Machine, Program, RunError, cache_key, expand, invoke, load_machine,
                            run_experiment, write_smoke_spec)

FX = FIXTURES / "mock-experiment"
BUILD = REPO / "dataset" / "build" / "coreset-single"
EXAMPLE = REPO / "harness" / "runner.example.yaml"
needs_build = pytest.mark.skipif(not BUILD.exists(), reason="compiled coreset absent")
# three small scored files for the pipeline tests (the first scored files by name include c1-compile, whose
# records take minutes a run); one of them where a test needs a single file
SMALL = ["c1-office", "c1-photo", "c7-mail"]


def _machine(tmp_path, **override):
    m = load_machine(EXAMPLE, REPO)
    fields = {"daemon": m.daemon, "simulator": m.simulator, "build_dir": m.build_dir,
              "boot_defaults_dir": m.boot_defaults_dir, "runs_dir": tmp_path / "runs",
              "cache_dir": tmp_path / "cache"}
    fields.update(override)
    return Machine(**fields)


# ------------------------------------------------------------------ matrix

def test_expand_gives_one_run_per_cell_of_the_matrix(tmp_path):
    runs = expand(FX / "experiment.yaml", _machine(tmp_path), REPO)
    assert [(r.condition, r.seed, r.boot_default) for r in runs] == [
        ("fixed", "", ""), ("fixed", "", "alt"), ("oracle", "", ""), ("random", "1", ""), ("random", "2", "")]
    assert {r.workload_id for r in runs} == {"mock-score"}
    assert [r.table for r in runs] == ["", "", "calibrated", "calibrated", "calibrated"]   # fixed: none
    assert runs[0].boot_file.name == "ostep.json" and runs[1].boot_file.name == "alt.json"
    assert {r.telemetry for r in runs} == {"names"}                                  # the one shape the spec lists
    assert [r.name for r in runs] == ["fixed~names", "fixed+alt~names", "oracle~names", "random-1~names",
                                      "random-2~names"]


def test_expand_runs_every_condition_under_every_telemetry_shape(tmp_path):
    """9.17: the telemetry shape is an axis of the matrix, orthogonal to the condition."""
    doc = yaml.safe_load((FX / "experiment.yaml").read_text())
    doc["telemetry"] = ["focus", "names"]
    spec = tmp_path / "two-shapes.yaml"
    spec.write_text(yaml.safe_dump(doc))
    runs = expand(spec, _machine(tmp_path), REPO)
    assert [(r.condition, r.seed, r.boot_default, r.telemetry) for r in runs] == [
        ("fixed", "", "", "focus"), ("fixed", "", "alt", "focus"), ("oracle", "", "", "focus"),
        ("random", "1", "", "focus"), ("random", "2", "", "focus"),
        ("fixed", "", "", "names"), ("fixed", "", "alt", "names"), ("oracle", "", "", "names"),
        ("random", "1", "", "names"), ("random", "2", "", "names")]
    assert len({r.identity for r in runs}) == 10 and len({r.name for r in runs}) == 10


def test_load_machine_resolves_paths_against_the_root():
    m = load_machine(EXAMPLE, REPO)
    assert m.daemon.version and m.simulator.version == "mock-simulator@3"
    assert m.daemon.command[-1].endswith("mock_daemon.py") and m.build_dir == BUILD
    assert m.boot_defaults_dir == REPO / "harness" / "boot-defaults"


# ------------------------------------------------------------------- cache

def test_cache_key_depends_on_version_prefix_condition_seed_and_input_bytes(tmp_path):
    a = tmp_path / "a.json"; a.write_text("{}")
    b = tmp_path / "b.json"; b.write_text("{ }")
    p = Program(command=["x"], version="v1")
    k = cache_key(p, "daemon", "oracle", "", {"workload": a})
    assert k == cache_key(p, "daemon", "oracle", "", {"workload": a})
    assert k != cache_key(p, "daemon", "oracle", "", {"workload": b})
    assert k != cache_key(p, "daemon", "random", "1", {"workload": a})
    assert k != cache_key(Program(command=["x"], version="v2"), "daemon", "oracle", "", {"workload": a})
    assert k != cache_key(Program(command=["x", "--flag"], version="v1"), "daemon", "oracle", "", {"workload": a})
    assert k != cache_key(p, "simulator", "oracle", "", {"workload": a})
    assert k != cache_key(p, "daemon", "oracle", "", {"workload": a}, telemetry="focus")        # 9.17: the shape
    assert cache_key(p, "daemon", "oracle", "", {"workload": a}, "focus") != \
        cache_key(p, "daemon", "oracle", "", {"workload": a}, "names")


FAKE = textwrap.dedent('''
    import argparse, pathlib, sys
    ap = argparse.ArgumentParser()
    ap.add_argument("--workload"); ap.add_argument("--out-a", dest="a"); ap.add_argument("--out-b", dest="b")
    ap.add_argument("--condition"); ap.add_argument("--seed", default=None); ap.add_argument("--telemetry", default=None)
    args = ap.parse_args()
    side = pathlib.Path(sys.argv[0]).with_suffix(".calls")
    side.write_text(side.read_text() + "x" if side.exists() else "x")
    mode = pathlib.Path(sys.argv[0]).with_suffix(".mode").read_text().strip()
    if mode == "fail":
        print("boom", file=sys.stderr); sys.exit(3)
    payload = str(side.stat().st_size) if mode == "flaky" else "stable"
    pathlib.Path(args.a).write_text(payload + "\\n"); pathlib.Path(args.b).write_text("b\\n")
    print("noise on stdout")
''')


def _fake(tmp_path, mode):
    script = tmp_path / "fake.py"
    script.write_text(FAKE)
    script.with_suffix(".mode").write_text(mode)
    return Program(command=[sys.executable, str(script)], version="fake@1"), script.with_suffix(".calls")


def _invoke(tmp_path, program, condition="oracle", seed=""):
    wl = tmp_path / "w.json"; wl.write_text("{}")
    out = tmp_path / "run"; out.mkdir(exist_ok=True)
    return invoke(program, "daemon", tmp_path / "cache", condition, seed,
                  inputs={"workload": wl}, outputs={"out-a": out / "a.txt", "out-b": out / "b.txt"},
                  stderr_log=out / "stderr.log")


def test_invoke_executes_twice_then_serves_from_the_cache(tmp_path):
    program, calls = _fake(tmp_path, "stable")
    first = _invoke(tmp_path, program)
    assert first.cached is False and calls.read_text() == "xx"          # both executions
    assert (tmp_path / "run" / "a.txt").read_text() == "stable\n"
    assert (tmp_path / "run" / "stderr.log").exists()
    entry = tmp_path / "cache" / first.key
    assert (entry / "first" / "a.txt").exists() and (entry / "second" / "a.txt").exists()
    meta = json.loads((entry / "meta.json").read_text())
    assert meta["program"] == "daemon" and meta["version"] == "fake@1" and "workload" in meta["inputs"]
    (tmp_path / "run" / "a.txt").unlink()
    second = _invoke(tmp_path, program)
    assert second.cached is True and second.key == first.key and calls.read_text() == "xx"
    assert (tmp_path / "run" / "a.txt").read_text() == "stable\n"


def test_a_non_zero_exit_is_a_failure_with_nothing_cached_or_left_behind(tmp_path):
    program, calls = _fake(tmp_path, "fail")
    with pytest.raises(RunError, match="exit 3"):
        _invoke(tmp_path, program)
    assert not (tmp_path / "run" / "a.txt").exists()
    assert not any((tmp_path / "cache").iterdir()) if (tmp_path / "cache").exists() else True
    assert "boom" in (tmp_path / "run" / "stderr.log").read_text()
    assert calls.read_text() == "x"                                       # no second execution


def test_a_rerun_that_differs_is_a_failure_and_is_not_cached(tmp_path):
    program, calls = _fake(tmp_path, "flaky")
    with pytest.raises(RunError, match="byte-identical"):
        _invoke(tmp_path, program)
    assert calls.read_text() == "xx"
    assert not (tmp_path / "run" / "a.txt").exists()
    assert not any((tmp_path / "cache").iterdir()) if (tmp_path / "cache").exists() else True


# ---------------------------------------------------------------- pipeline

@pytest.mark.slow
@needs_build
def test_the_pipeline_runs_a_handful_of_files_through_to_the_report(tmp_path):
    machine = _machine(tmp_path)
    spec = write_smoke_spec(tmp_path / "smoke.yaml", machine, REPO, only=SMALL)
    doc = yaml.safe_load(spec.read_text())
    assert len(doc["files"]["judging"]) == 3 and doc["boot_defaults"]["alternatives"] == []
    result = run_experiment(spec, machine, REPO)
    assert result.failed == [] and result.report["verdict"] in ("pass", "fail", "invalid")
    exp = machine.runs_dir / doc["experiment"]
    for name in ("aggregates.csv", "scores.csv", "guards.csv", "grades.csv", "guards-manifest.json",
                 "grade-manifest.json", "report.json", "report.md"):
        assert (exp / name).exists(), name
    wid = doc["files"]["judging"][0]
    run_dir = exp / wid / "random-1~focus"   # <condition>-<seed>~<shape> (9.17); the smoke spec's one shape is focus
    for name in ("schedule.json", "log.json", "trace.jsonl.gz", "trace.rerun.sha256", "daemon.stderr.log",
                 "simulator.stderr.log", "records.csv.gz", "recognition-records.csv"):
        assert (run_dir / name).exists(), name
    # 10.4 decision 5: the trace once, gzipped, the rerun as its hash, the records gzipped; nothing unpacked left
    assert not (run_dir / "trace.jsonl").exists() and not (run_dir / "records.csv").exists()
    import gzip
    raw = gzip.decompress((run_dir / "trace.jsonl.gz").read_bytes())
    assert (run_dir / "trace.rerun.sha256").read_text().strip() == hashlib.sha256(raw).hexdigest()
    entry = next(p.parent.parent for p in machine.cache_dir.glob("*/first/trace.jsonl.gz")
                 if os.path.samefile(p, run_dir / "trace.jsonl.gz"))
    assert sorted(x.name for x in (entry / "second").iterdir()) == ["trace.jsonl.sha256"]
    guard_rows = read_csv(exp / "guards.csv", guards_mod.COLUMNS)
    det = [r for r in guard_rows if r["guard"] == "determinism"]
    assert det and all(r["result"] == "pass" for r in det)
    assert {r["condition"] for r in guard_rows} == {"fixed", "oracle", "random"}
    assert len({(r["workload_id"], r["condition"], r["seed"]) for r in guard_rows}) == 3 * 4
    manifest = json.loads((exp / "guards-manifest.json").read_text())
    assert all(r["guard_messages"] == [] and r["rerun_trace"] and r["trace"] for r in manifest["runs"])
    assert result.executed > 0 and result.cached == 0
    again = run_experiment(spec, machine, REPO)
    assert again.executed == 0 and again.cached == result.executed
    assert again.report == result.report


@pytest.mark.slow
@needs_build
def test_a_failed_run_stops_the_pipeline_before_scoring(tmp_path):
    machine = _machine(tmp_path, simulator=Program(command=[sys.executable, "-c", "import sys; sys.exit(9)"],
                                                    version="broken@0"))
    spec = write_smoke_spec(tmp_path / "smoke.yaml", machine, REPO, only=SMALL[:1])
    result = run_experiment(spec, machine, REPO)
    assert result.report is None and len(result.failed) >= 1
    assert "exit 9" in result.failed[0].reason
    exp = machine.runs_dir / yaml.safe_load(spec.read_text())["experiment"]
    assert not (exp / "scores.csv").exists() and (exp / "failures.json").exists()


@pytest.mark.slow
@needs_build
def test_a_trace_header_that_names_another_simulator_is_a_failure(tmp_path):
    machine = _machine(tmp_path)
    machine = _machine(tmp_path, simulator=Program(command=machine.simulator.command, version="other@9"))
    spec = write_smoke_spec(tmp_path / "smoke.yaml", machine, REPO, only=SMALL[:1])
    result = run_experiment(spec, machine, REPO)
    assert result.report is None and any("other@9" in f.reason for f in result.failed)


# --------------------------------------------------------------- commands

@pytest.mark.slow
@needs_build
def test_run_cli(tmp_path):
    machine_path = tmp_path / "machine.yaml"
    doc = yaml.safe_load(EXAMPLE.read_text())
    doc["runs_dir"] = str(tmp_path / "runs"); doc["cache_dir"] = str(tmp_path / "cache")
    machine_path.write_text(yaml.safe_dump(doc))
    spec = write_smoke_spec(tmp_path / "smoke.yaml", load_machine(machine_path, REPO), REPO, only=SMALL[:1])
    proc = subprocess.run([sys.executable, str(TOOLS / "run.py"), "--spec", str(spec),
                           "--machine", str(machine_path)], capture_output=True, text=True)
    assert proc.returncode in (0, 2), proc.stderr
    assert "verdict:" in proc.stdout
    assert (tmp_path / "runs" / yaml.safe_load(spec.read_text())["experiment"] / "report.json").exists()


@pytest.mark.slow
@needs_build
def test_smoke_cli_generates_runs_and_discards_the_spec(tmp_path):
    machine_path = tmp_path / "machine.yaml"
    doc = yaml.safe_load(EXAMPLE.read_text())
    doc["runs_dir"] = str(tmp_path / "runs"); doc["cache_dir"] = str(tmp_path / "cache")
    machine_path.write_text(yaml.safe_dump(doc))
    specs = lambda: sorted(p.name for p in (REPO / "harness" / "experiments").glob("*.yaml"))   # noqa: E731
    before = specs()
    proc = subprocess.run([sys.executable, str(TOOLS / "smoke.py"), "--machine", str(machine_path),
                           "--workloads", SMALL[0]], capture_output=True, text=True)
    assert proc.returncode == 0, proc.stderr                  # the smoke's code is not the verdict's
    assert "verdict:" in proc.stdout
    # the generated spec is gone; only the pre-registered specs remain, as they were before the smoke
    assert specs() == before and "rq0-gate.yaml" in before
    assert not list(tmp_path.glob("*.yaml")) or all(p.name == "machine.yaml" for p in tmp_path.glob("*.yaml"))


def test_expand_adds_the_cap_band_s_runs_under_each_alternative_table(tmp_path):
    """10.1: every condition but fixed on the judging files under each pinned alternative table, labelled
    `<role>@<stem>` in the table column, the daemon reading the alternative's file; the matrix is otherwise as it was."""
    doc = yaml.safe_load((FX / "experiment.yaml").read_text())
    doc["pins"]["driver_table_alternatives"] = {"x": dict(doc["pins"]["driver_table"])}
    spec = tmp_path / "cap-band.yaml"
    spec.write_text(yaml.safe_dump(doc))
    runs = expand(spec, _machine(tmp_path), REPO)
    extra = [r for r in runs if r.table_file is not None]
    assert [(r.condition, r.seed, r.table, r.boot_default) for r in extra] == [
        ("oracle", "", "calibrated@x", ""), ("random", "1", "calibrated@x", ""), ("random", "2", "calibrated@x", "")]
    assert [r.name for r in extra] == ["oracle@x~names", "random-1@x~names", "random-2@x~names"]
    assert all(r.table_file == REPO / doc["pins"]["driver_table"]["path"] and r.table_stem == "x" for r in extra)
    assert [r.name for r in runs if r.table_file is None] == ["fixed~names", "fixed+alt~names", "oracle~names",
                                                             "random-1~names", "random-2~names"]
    assert len({r.identity for r in runs}) == 8


@pytest.mark.slow
@needs_build
def test_a_cap_band_run_goes_through_to_the_report_with_its_label_in_every_row(tmp_path):
    """10.4 decision 11: a run under an alternative driver table builds its records and its guard, aggregate,
    score and grade rows, each row's table column `<role>@<stem>` (the experiment-spec schema's
    driver_table_alternatives), and the report is written."""
    machine = _machine(tmp_path)
    spec = write_smoke_spec(tmp_path / "smoke.yaml", machine, REPO, only=SMALL[2:])
    doc = yaml.safe_load(spec.read_text())
    gate = yaml.safe_load((REPO / "harness" / "experiments" / "rq0-gate.yaml").read_text())
    doc["pins"]["driver_table_alternatives"] = {"floor-0.2": gate["pins"]["driver_table_alternatives"]["floor-0.2"]}
    spec.write_text(yaml.safe_dump(doc))
    result = run_experiment(spec, machine, REPO)
    assert result.failed == [] and result.report is not None
    exp = machine.runs_dir / doc["experiment"]
    assert (exp / SMALL[2] / "oracle@floor-0.2~focus" / "records.csv.gz").exists()
    from harness import aggregates as agg_mod, grader, scorer
    for name, columns in (("guards.csv", guards_mod.COLUMNS), ("aggregates.csv", agg_mod.COLUMNS),
                          ("scores.csv", scorer.COLUMNS), ("grades.csv", grader.COLUMNS)):
        tables = {r["table"] for r in read_csv(exp / name, columns)}
        assert "prior@floor-0.2" in tables, name


def _pinned_spec(tmp_path, **versions):
    doc = yaml.safe_load((FX / "experiment.yaml").read_text())
    for role, version in versions.items():
        doc["pins"][role] = {"version": version}
    spec = tmp_path / "pinned.yaml"
    spec.write_text(yaml.safe_dump(doc))
    return spec


def test_a_spec_pinning_another_program_version_is_refused_before_any_run(tmp_path):
    """10.2 decision 11: the runner checks the spec's program pins against the machine configuration."""
    m = _machine(tmp_path)
    for role in ("simulator", "daemon"):
        spec = _pinned_spec(tmp_path, **{role: f"{role}@0123456789ab"})
        with pytest.raises(RunError, match=f"pins/{role}"):
            run_experiment(spec, m, REPO)
    assert not m.runs_dir.exists() and not m.cache_dir.exists()       # nothing ran, nothing was made


def test_program_pins_naming_the_configured_versions_pass_and_are_optional(tmp_path):
    from harness.runner import program_pin_errors
    m = _machine(tmp_path, simulator=Program(["sim"], "simulator@0123456789ab"),
                 daemon=Program(["d"], "daemon@0123456789ab"))
    both = yaml.safe_load(_pinned_spec(tmp_path, simulator="simulator@0123456789ab",
                                       daemon="daemon@0123456789ab").read_text())
    assert program_pin_errors(both, m) == []
    assert program_pin_errors(yaml.safe_load((FX / "experiment.yaml").read_text()), m) == []
    assert len(program_pin_errors({"pins": {"daemon": {"version": "daemon@ffffffffffff"}}}, m)) == 1


def test_a_relative_program_path_resolves_against_the_root(tmp_path):
    doc = yaml.safe_load(EXAMPLE.read_text())
    doc["simulator"] = {"command": ["simulator/src/Makefile"], "version": "simulator@0123456789ab"}
    path = tmp_path / "machine.yaml"
    path.write_text(yaml.safe_dump(doc))
    assert load_machine(path, REPO).simulator.command == [str(REPO / "simulator" / "src" / "Makefile")]


@pytest.mark.slow
@needs_build
def test_the_smoke_spec_takes_named_files(tmp_path):
    """10.2 decision 12: the short run's seven files, by name."""
    files = ["c1-office", "c2-p2b"]
    spec = write_smoke_spec(tmp_path / "smoke.yaml", _machine(tmp_path), REPO, only=files)
    assert yaml.safe_load(spec.read_text())["files"]["judging"] == sorted(files)
    with pytest.raises(RunError, match="no-such-file"):
        write_smoke_spec(tmp_path / "smoke2.yaml", _machine(tmp_path), REPO, only=["no-such-file"])


# ------------------------------------------------- runs at once, the results cache

COMPARED = ("aggregates.csv", "scores.csv", "guards.csv", "grades.csv", "report.json", "report.md")
PER_RUN = ("schedule.json", "log.json", "trace.jsonl.gz", "trace.rerun.sha256", "records.csv.gz",
           "records-messages.json", "recognition-records.csv")


def _outputs(exp):
    """Every file the comparison holds the two runners to, by path inside the experiment directory."""
    files = {name: (exp / name).read_bytes() for name in COMPARED}
    for path in sorted(exp.glob("*/*/*")):
        if path.name in PER_RUN:
            files[str(path.relative_to(exp))] = path.read_bytes()
    return files


@pytest.mark.slow
@needs_build
def test_runs_spread_over_processes_write_the_same_files_as_runs_one_at_a_time(tmp_path):
    """The stages after the runs read them sorted by identity, so how many ran at once changes no byte."""
    one = _machine(tmp_path / "one")
    spec = write_smoke_spec(tmp_path / "smoke.yaml", one, REPO, only=SMALL)
    exp = yaml.safe_load(spec.read_text())["experiment"]
    first = run_experiment(spec, one, REPO)
    many = _machine(tmp_path / "many", workers=3, heavy_workers=1, heavy_mb=0)   # every file heavy
    third = _machine(tmp_path / "third", workers=3, heavy_workers=1, heavy_mb=1000)  # every file light
    second = run_experiment(spec, many, REPO)
    light = run_experiment(spec, third, REPO)
    assert first.failed == [] and second.failed == [] and light.failed == []
    assert first.results_cached == second.results_cached == light.results_cached == 0   # three caches, all built
    assert _outputs(one.runs_dir / exp) == _outputs(many.runs_dir / exp) == _outputs(third.runs_dir / exp)
    times = (many.runs_dir / exp / "run-times.csv").read_text().splitlines()
    assert times[0] == "workload_id,run,seconds,records,peak_rss_mb,bytes" and len(times) == 1 + 3 * 4
    for line in times[1:]:                                        # 10.4 decision 7: memory and bytes per run
        peak_mb, size = (int(x) for x in line.split(",")[4:])
        assert peak_mb > 10 and size > 0


@pytest.mark.slow
@needs_build
def test_a_run_met_again_is_served_from_the_results_cache_until_the_harness_changes(tmp_path, monkeypatch):
    machine = _machine(tmp_path)
    spec = write_smoke_spec(tmp_path / "smoke.yaml", machine, REPO, only=SMALL[:1])
    exp = machine.runs_dir / yaml.safe_load(spec.read_text())["experiment"]
    first = run_experiment(spec, machine, REPO)
    built = _outputs(exp)
    again = run_experiment(spec, machine, REPO)
    assert again.results_cached == 4 and again.report == first.report       # fixed, oracle, two random seeds
    assert _outputs(exp) == built
    for run_dir in exp.glob("*/*"):                                          # the records placed as if built
        assert (run_dir / "records.csv.gz").is_file()
    import harness.runner as runner_mod
    monkeypatch.setattr(runner_mod, "harness_version", lambda: "another harness")
    rebuilt = run_experiment(spec, machine, REPO)
    assert rebuilt.results_cached == 0 and _outputs(exp) == built


def test_the_results_key_moves_with_each_thing_a_run_s_results_read():
    from harness.runner import RunContext, RunSpec, result_key
    base = RunSpec("mock-score", "oracle", "prior", "", "", REPO / "b.json", REPO / "w.json", "focus")
    ctx = RunContext(machine=None, exp_dir=REPO, table_path=REPO, scoring_spec={"files": {}}, harness="h1")
    k = result_key(ctx, base, "d1", "s1")
    assert k == result_key(ctx, base, "d1", "s1")
    assert k != result_key(ctx, base, "d2", "s1") and k != result_key(ctx, base, "d1", "s2")
    other = RunSpec("mock-score", "oracle", "prior", "", "", REPO / "b.json", REPO / "w.json", "names")
    assert k != result_key(ctx, other, "d1", "s1")
    assert k != result_key(RunContext(None, REPO, REPO, {"files": {}}, "h2"), base, "d1", "s1")


def test_the_machine_configuration_names_its_workers(tmp_path):
    doc = yaml.safe_load(EXAMPLE.read_text())
    assert load_machine(EXAMPLE, REPO).workers == 1                          # one at a time unless named
    doc.update(workers=6, heavy_workers=2, heavy_mb=40)
    path = tmp_path / "machine.yaml"
    path.write_text(yaml.safe_dump(doc))
    m = load_machine(path, REPO)
    assert (m.workers, m.heavy_workers, m.heavy_mb) == (6, 2, 40)



# ------------------------------------------------------------- 10.4: what a run keeps

def test_a_packed_output_is_kept_gzipped_with_its_rerun_as_a_hash_and_not_copied_out(tmp_path):
    import gzip
    from harness.runner import packed_output, packed_rerun_sha256
    program, calls = _fake(tmp_path, "stable")
    wl = tmp_path / "w.json"
    wl.write_text("{}")
    out = tmp_path / "run"
    inv = invoke(program, "simulator", tmp_path / "cache", "fixed", "", inputs={"workload": wl},
                 outputs={"out-a": out / "a.txt", "out-b": out / "b.txt"}, stderr_log=out / "stderr.log",
                 packed=("a.txt",))
    assert not (out / "a.txt").exists() and (out / "b.txt").read_text() == "b\n"
    assert sorted(x.name for x in (inv.entry / "first").iterdir()) == ["a.txt.gz", "b.txt"]
    assert sorted(x.name for x in (inv.entry / "second").iterdir()) == ["a.txt.sha256", "b.txt"]
    gz = packed_output(inv.entry, "a.txt")
    assert gzip.decompress(gz.read_bytes()) == b"stable\n"
    assert packed_rerun_sha256(inv.entry, "a.txt") == hashlib.sha256(b"stable\n").hexdigest()
    assert gz.read_bytes()[4:8] == b"\0\0\0\0"                     # mtime 0: the bytes are the content's alone


def test_an_entry_from_before_the_storage_change_is_packed_in_place_when_read(tmp_path):
    from harness.runner import packed_output, packed_rerun_sha256
    entry = tmp_path / "entry"
    for which in ("first", "second"):
        (entry / which).mkdir(parents=True)
        (entry / which / "trace.jsonl").write_text("line\n")
    gz = packed_output(entry, "trace.jsonl")
    assert gz.name == "trace.jsonl.gz" and not (entry / "first" / "trace.jsonl").exists()
    assert packed_rerun_sha256(entry, "trace.jsonl") == hashlib.sha256(b"line\n").hexdigest()
    assert not (entry / "second" / "trace.jsonl").exists()


def test_gzipped_records_read_back_as_the_plain_ones(tmp_path):
    import gzip
    from harness import records
    d = REPO / "harness" / "tools" / "tests" / "fixtures" / "mock-office"
    rows, _ = records.build(d / "run.json", d / "trace.jsonl")
    records.write_csv(rows, tmp_path / "records.csv")
    records.write_csv(rows, tmp_path / "records.csv.gz")
    assert gzip.decompress((tmp_path / "records.csv.gz").read_bytes()) == (tmp_path / "records.csv").read_bytes()
    assert records.read_csv(tmp_path / "records.csv.gz") == records.read_csv(tmp_path / "records.csv")
    assert records.read_first(tmp_path / "records.csv.gz") == records.read_csv(tmp_path / "records.csv")[0]
