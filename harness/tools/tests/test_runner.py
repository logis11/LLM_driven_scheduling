"""The runner, and files of the dataset run to the end on the mock simulator under all seven conditions
(14.11 spec, decision 24). No model is asked: the answers are a hand-written answerer's (decision 23)."""

import json
import pathlib
import sys

import pytest

from conftest import JOBS, MOCKS, PLAYS, POINTER, REPO, TYPED, built
from harness import index as idx
from harness import outputs, primitives, report, runner, scorer

sys.path.insert(0, str(REPO / "daemon" / "tools"))


def test_the_settings_the_runner_goes_through_are_the_daemon_s():
    from conditions import rules
    assert runner.FOCUS_FRONT == tuple(rules.FOCUS_RULE_FRONT)
    assert (runner.FRONT, runner.RAISED, runner.LOWERED) == (tuple(rules.FRONT), tuple(rules.RAISED), tuple(rules.LOWERED))
    sys.path.insert(0, str(REPO / "daemon"))
    import daemon
    assert (runner.ONE_STEP, runner.LLM) == (daemon.ONE_STEP, daemon.LLM)
    for knob, values in runner.CUT.items():
        assert set(values) <= set(getattr(runner, knob.upper()))


def test_the_kept_values_key_moves_with_the_modules_they_come_from_alone():
    """A change to the scorer or to the report needs no run made again."""
    assert sorted(p.stem for p in runner.HARNESS_SOURCES) == ["index", "primitives", "reader", "reading", "runner"]
    assert all(p.exists() for p in runner.HARNESS_SOURCES)


def test_the_runs_of_a_file():
    """The Linux default, the focus rule's four, the catalogue, the combined rule's 150, the ground truth, and each LLM
    condition at each asking and each delay."""
    plan = runner.Plan(name="p", files=[], askings=3)
    runs = runner.runs_of(plan)
    by = {}
    for r in runs:
        by[r.condition] = by.get(r.condition, 0) + 1
    assert by == {"linux_default": 1, "focus_rule": 4, "catalogue": 1, "combined_rule": 150, "ground_truth": 1,
                  "llm_two_answers": 6, "llm_nice": 6}
    assert len({r.id for r in runs}) == len(runs)
    assert sum(1 for r in runner.runs_of(runner.Plan(name="p", files=[], settings="cut")) if r.condition == "combined_rule") == 27
    spec = next(r for r in runs if r.id == "llm_nice/asking=2/delay=0")
    plan = runner.Plan(name="p", files=[], model="m", effort="medium", store="/s.jsonl", offline=True)
    machine = runner.Machine(runner.Program(["d"], "d"), runner.Program(["s"], "s"), pathlib.Path("."), pathlib.Path("."))
    assert spec.options(plan, machine) == ["--condition", "llm_nice", "--responses", "/s.jsonl", "--model", "m",
                                           "--effort", "medium", "--sample", "2", "--latency-us", "0", "--offline"]
    timed = next(r for r in runs if r.id == "llm_nice/asking=2/delay=measured")
    assert "--latency-us" not in timed.options(plan, machine)
    rule = next(r for r in runs if r.id == "combined_rule/front=-5,raised=0,lowered=idle")
    assert rule.options(plan, machine) == ["--condition", "combined_rule", "--front", "-5", "--raised", "0", "--lowered", "idle"]


def test_the_files_a_plan_names_and_their_situations(index):
    files = runner.select(index, ["code--al*", "gimp--export--alone", "gimp--export--open"])
    assert set(files) == {"code--alone", "gimp--export--alone", "gimp--export--open"}
    assert files == [f for f in index if f in files]                     # in the index's order
    groups = runner.situations(index, files)
    assert ["gimp--export--alone", "gimp--export--open"] in groups       # one worker, the file with nothing else open first
    with pytest.raises(runner.RunError, match="no file of the index"):
        runner.select(index, ["no-such-file"])


def test_a_file_not_built_with_no_way_to_write_it_is_refused(machine, index):
    machine.dataset_dir = machine.runs_dir / "nowhere"
    plan = runner.Plan(name="p", files=["code--alone"], conditions=("linux_default",))
    assert "is not built" in runner._run_group((machine, plan, idx.INDEX, ["code--alone"], {}))[0][1]


def test_two_executions_that_write_different_bytes_are_refused(machine, tmp_path):
    """The guard of determinism: every program is started twice and its outputs held equal (metrics doc §9)."""
    built(JOBS)
    fickle = tmp_path / "fickle.py"
    fickle.write_text("import sys, os\nopen(sys.argv[sys.argv.index('--out-trace') + 1], 'w').write(str(os.getpid()))\n")
    machine.simulator = runner.Program([sys.executable, str(fickle)], "mock-simulator@5")
    machine.repeat = True
    plan = runner.Plan(name="p", files=[JOBS], conditions=("linux_default",))
    why = runner._run_group((machine, plan, idx.INDEX, [JOBS], {}))[0][1]
    assert "two executions of one command line wrote different bytes" in why


# ---------------------------------------------------------------- files of the dataset, run to the end

STORE = "answers.jsonl"


def _plan(name, files, store, askings=1, **more):
    return runner.Plan(name=name, files=files, settings="cut", model="hand-written", effort="medium", askings=askings,
                       store=str(store), **more)


def _machine(runs_dir, daemon):
    return runner.Machine(daemon=runner.Program([sys.executable, str(daemon)], "daemon@test"),
                          simulator=runner.Program([sys.executable, str(MOCKS / "mock_simulator.py")], "mock-simulator@5"),
                          dataset_dir=REPO / "dataset", runs_dir=runs_dir,
                          catalogue_dir=REPO / "daemon" / "catalogue" / "ananicy-rules", build_command=None, repeat=False)


@pytest.fixture(scope="module")
def ran(tmp_path_factory):
    """The four files run once under all seven conditions, the combined rule at its 27 settings, the hand-written
    answerer filling the store: {file: its kept values}, with the directory of the runs and the store."""
    for fid in (TYPED, POINTER, PLAYS, JOBS):
        built(fid)
    if not (REPO / "daemon" / "catalogue" / "ananicy-rules").is_dir():
        pytest.skip("the CachyOS catalogue is not fetched: make -C daemon catalogue")
    where = tmp_path_factory.mktemp("runs")
    machine = _machine(where, MOCKS / "scripted_daemon.py")
    results = runner.run(machine, _plan("apps", [TYPED, POINTER, PLAYS], where / STORE))
    results.update(runner.run(machine, _plan("jobs", [JOBS], where / STORE, askings=2)))
    assert results == {fid: None for fid in (TYPED, POINTER, PLAYS, JOBS)}
    out = {fid: json.loads((where / plan / fid / "measures.json").read_text())
           for plan, fids in (("apps", (TYPED, POINTER, PLAYS)), ("jobs", (JOBS,))) for fid in fids}
    return out, where


@pytest.mark.slow
def test_every_file_has_every_run_and_every_work_a_value(ran, index):
    out, _where = ran
    for fid, measures in out.items():
        record = index[fid]
        askings = 2 if fid == JOBS else 1
        assert len(measures["runs"]) == 1 + 4 + 1 + 27 + 1 + 2 * askings * 2
        for run_id in measures["runs"]:
            values = scorer.resolve(measures["runs"], run_id)["works"]
            assert set(values) == {w.key for w in record.works}
            assert all(primitives.number(w, values[w.key]) >= 0 for w in record.works)
        assert set(measures["solo"]) == {w.key for w in record.scored()}
        if not record.jobs:           # with no job a knob of the combined rule moves nothing: the same entries ran once
            assert sum(1 for r in measures["runs"].values() if "same_as" in r) >= 18


@pytest.mark.slow
def test_the_kinds_of_measure_the_four_files_hold(ran, index):
    out, _where = ran
    kinds = {fid: [w.kind for w in index[fid].works] for fid in out}
    assert kinds == {TYPED: [idx.KEYSTROKE], POINTER: [idx.POINTER, idx.JOB], PLAYS: [idx.VIDEO], JOBS: [idx.JOB, idx.JOB]}
    default = out[TYPED]["runs"]["linux_default"]["works"]["app:writer"]
    assert default["input_latency"]["n"] > 100 and default["app_latency"]["n"] > 100    # the second, not scored
    assert out[PLAYS]["runs"]["linux_default"]["works"]["app:mpv-video"]["cycles"]["cycles"] > 10_000
    assert [w.scored for w in index[JOBS].works] == [False, True]           # the package lists' refresh can be put off


@pytest.mark.slow
def test_an_application_alone_has_no_harm_and_is_read_against_the_default(ran, index):
    """The file is the work, so its solo run is its own Linux default run: the harm is exactly zero, no share is formed,
    and each condition stands by its difference from the Linux default (14.11 spec, decision 9)."""
    out, _where = ran
    for fid in (TYPED, PLAYS):
        assert all(s["whole"] for s in out[fid]["solo"].values())
        work = next(iter(scorer.score(index[fid], out[fid])["works"].values()))
        assert work["harm"] == 0
        assert work["conditions"]["ground_truth"]["share"] is None and "removed" in work["conditions"]["ground_truth"]


@pytest.mark.slow
def test_a_work_with_something_beside_it_has_a_solo_run_of_its_own(ran, index):
    out, _where = ran
    s = scorer.score(index[POINTER], out[POINTER])["works"]
    assert not any(v["whole"] for v in out[POINTER]["solo"].values())
    assert s["job:export"]["harm"] > 0 and s["job:export"]["solo"] < s["job:export"]["default"]
    assert s["app:gimp"]["conditions"]["combined_rule"]["setting"].startswith("front=")
    up = scorer.score(index[JOBS], out[JOBS])["works"]["job:upgrade-terminal+module-build-terminal"]
    assert up["harm"] > 0 and up["conditions"]["ground_truth"]["share"] > 0    # the refresh lowered, the upgrade gains


@pytest.mark.slow
def test_the_loop_ends_and_the_reading_is_kept(ran, index):
    out, _where = ran
    for run_id, run in out[JOBS]["runs"].items():
        if run["condition"] not in runner.LLM:
            continue
        assert run["steps"] >= 2 and run["record"]["questions"] >= run["record"]["entries"] >= 1
        assert run["reading"] and all(set(a) >= {"t_us", "applied", "works", "moved_unlabelled"} for a in run["reading"])
    # the answerer reads the refresh as one that can give way at every asking, and the upgrade so at the odd ones
    even, odd = (out[JOBS]["runs"][f"llm_two_answers/asking={k}/delay=measured"]["reading"] for k in (0, 1))
    both = [a for a in even if "put_off_below_waited" in a]
    assert both and all(a["put_off_below_waited"] for a in both)
    assert not any(a["put_off_below_waited"] for a in odd if "put_off_below_waited" in a)
    assert out[JOBS]["runs"]["llm_nice/asking=0/delay=0"]["record"]["took_us"]["least"] > 0


@pytest.mark.slow
def test_a_file_whose_values_are_kept_is_not_run_again(ran):
    out, where = ran
    machine = _machine(where, MOCKS / "scripted_daemon.py")
    machine.simulator = runner.Program(["false"], "mock-simulator@5")        # any run would fail
    assert runner.run(machine, _plan("jobs", [JOBS], where / STORE, askings=2)) == {JOBS: None}
    machine.simulator = runner.Program(["false"], "mock-simulator@6")        # another simulator: its values are not kept
    assert runner.run(machine, _plan("jobs2", [JOBS], where / STORE, askings=2,
                                     conditions=("linux_default",)))[JOBS] is not None


@pytest.mark.slow
def test_the_daemon_writes_the_same_from_the_store_alone(ran, tmp_path):
    """The store the answerer filled, read by the daemon itself with no way to ask: the same schedules, so the same
    traces and the same values (14.11 spec, decision 23; data-contracts §11, the store of answers)."""
    out, where = ran
    machine = _machine(tmp_path / "runs", REPO / "daemon" / "daemon.py")
    plan = _plan("jobs", [JOBS], where / STORE, askings=2, offline=True, conditions=("linux_default", *runner.LLM))
    assert runner.run(machine, plan) == {JOBS: None}
    again = json.loads((tmp_path / "runs" / "jobs" / JOBS / "measures.json").read_text())
    for run_id, run in again["runs"].items():
        first = out[JOBS]["runs"][run_id]
        assert (run["trace_sha256"], run["works"], run.get("reading")) == (first["trace_sha256"], first["works"], first.get("reading"))
    # a question the store does not hold is refused: another model's key is not there
    refused = _plan("other", [JOBS], where / STORE, offline=True, conditions=("llm_nice",))
    refused.model = "another"
    assert "--offline and no stored answer" in runner.run(machine, refused)[JOBS]


@pytest.mark.slow
def test_the_report_s_tables(ran, tmp_path):
    out, where = ran
    tables = report.write(where / "apps", tmp_path / "apps")
    tables_jobs = report.write(where / "jobs", tmp_path / "jobs")
    assert set(tables) == {"situations", "distributions", "askings", "comparisons", "dominance", "shapes", "shapes_better",
                           "by_application", "by_application_better", "by_job", "by_job_better", "reading",
                           "reading_order", "reading_unlabelled", "record"}
    assert all(n > 0 for name, n in tables.items() if name != "reading_order") and tables_jobs["reading_order"] > 0
    rows = outputs.read_csv(tmp_path / "apps" / "shapes.csv", report.GROUP_COLUMNS)
    assert {(r["shape"], r["kind"]) for r in rows} == {
        ("none, an application in front", idx.KEYSTROKE), ("none, an application in front", idx.VIDEO),
        ("waited, an application in front", idx.POINTER), ("waited, an application in front", idx.JOB)}
    alone = [r for r in rows if r["shape"].startswith("none")]
    assert all(r["harm_zero"] == r["situations"] == "1" and r["ratio"] == "" for r in alone)    # no ratio over no harm
    rows = outputs.read_csv(tmp_path / "jobs" / "situations.csv", report.SITUATION_COLUMNS)
    refresh = [r for r in rows if r["work"] == "job:package-lists" and r["condition"] == "combined_rule"]
    assert sorted(r["basis"] for r in refresh) == ["at the best setting of job:upgrade-terminal+module-build-terminal",
                                                   "greatest over the settings", "least over the settings"]
    assert all(r["share"] == "" and r["solo"] == "" for r in refresh)        # reported, and not scored
    rows = outputs.read_csv(tmp_path / "jobs" / "dominance.csv", report.DOMINANCE_COLUMNS)
    assert {r["rule"] for r in rows} == {"focus_rule", "combined_rule"} and len(rows) == 2 * 2 * 2 * 2


@pytest.mark.slow
def test_a_file_with_others_open_takes_its_solo_run_from_the_file_with_nothing_else_open(machine, index):
    """14.11 spec, decision 2: the two levels of a situation share one solo run."""
    for fid in ("code--alone", "code--open"):
        built(fid)
    plan = runner.Plan(name="levels", files=["code--open", "code--alone"], conditions=("linux_default",))
    assert runner.run(machine, plan) == {"code--alone": None, "code--open": None}
    alone, with_others = (json.loads((machine.runs_dir / "levels" / f / "measures.json").read_text())
                          for f in ("code--alone", "code--open"))
    assert alone["solo"] == with_others["solo"] and alone["solo"]["app:code"]["whole"]
    harm = scorer.score(index["code--open"], with_others)["works"]["app:code"]["harm"]
    assert scorer.score(index["code--alone"], alone)["works"]["app:code"]["harm"] == 0 and harm != 0
