"""The rule that gives the dataset's files (14.9 spec; wlc/compose.py, dataset/shapes.yaml)."""

import collections

import pytest

from wlc import compile_timeline, threads
from wlc.compose import LEVELS, Composer, File, Situation
from wlc.linter import lint_canonical

S = 1_000_000
JOB = {"cpu": 100 * S, "blocks": 0, "until": 0, "stops": 0}

needs_streams = pytest.mark.skipif(not list(threads.CACHE.glob("*.json.gz")),
                                   reason="the per-thread streams are not fetched (dataset/tools/fetch_streams.py)")


@pytest.fixture(scope="module")
def composer(library):
    return Composer(library)


@pytest.fixture(scope="module")
def files(composer):
    return {f.id: f for f in composer.files()}


def starts_at(*jobs):
    return [({"id": j, "arrive": t}, JOB) for j, t in jobs]


# ---- which files there are (decisions 1 to 8, 13 to 15)

def test_every_shape_holds_its_situations_and_every_situation_two_files(composer, files):
    shapes = collections.Counter(composer.shape(s) for s in composer.situations())
    assert shapes == {
        ("none", True): 8,
        ("waited", True): 112, ("waited", False): 7,
        ("put off", True): 48, ("put off", False): 6,
        ("waited + put off", True): 1056, ("waited + put off", False): 65,
        ("waited + waited", True): 1296, ("waited + waited", False): 40,
        ("put off + put off", True): 152, ("put off + put off", False): 19}
    assert len(files) == 2 * sum(shapes.values()) == 5618
    assert len({composer.seed(s) for s in composer.situations()}) == sum(shapes.values())   # no two share a seed


def test_a_job_started_in_an_application_needs_one_in_front(composer):
    """Decisions 5, 6 and 17: such a job is in a file with its host in front or behind, never in one with none in
    front."""
    for s in composer.situations():
        hosts = {composer.host(start) for start in s.starts} - {None}
        assert not (hosts and s.front is None), s
        for level in LEVELS:
            assert hosts <= {a for a, _front in composer.open_apps(File("", s, level))}, s


def test_the_pairs_left_out(composer):
    """Decisions 8 and 13: no measured run twice, no pair a mechanism keeps apart, the index never second; the typed
    upgrade stays after the package lists' refresh, whose CPU falls half in a stage that takes the lists' lock alone."""
    pairs = {(s.starts[0][0], s.starts[1][0]) for s in composer.situations() if len(s.starts) == 2}
    assert not any(b == "index" for _a, b in pairs) and ("index", "backup") in pairs
    for a, b in (("build-terminal", "build-editor"), ("train-editor", "train-terminal"), ("backup", "backup-now"),
                 ("backup-now", "backup"), ("upgrade", "upgrade-terminal"), ("upgrade-editor", "upgrade"),
                 ("upgrade-terminal", "package-lists"), ("package-lists", "upgrade"), ("upgrade", "package-lists")):
        assert (a, b) not in pairs, (a, b)
    assert {("package-lists", "upgrade-terminal"), ("package-lists", "upgrade-editor"), ("train-terminal", "export"),
            ("export", "train-terminal")} <= pairs
    # but those, every ordered pair of starts is a file's
    starts = {s[0] for s in composer.starts()}
    assert {(a, b) for a in starts for b in starts} - pairs == \
        {(a, b) for a in starts for b in starts if not composer.together((a,), (b,))}


def test_an_upgrade_that_brings_a_kernel_is_one_start(composer):
    """Decision 3: its two entries are one job of a shape, the second following the first."""
    brings = [s for s in composer.starts() if len(s) == 2]
    assert brings == [("upgrade-terminal", "module-build-terminal"), ("upgrade-editor", "module-build-editor"),
                      ("upgrade", "module-build")]
    assert composer.shape(Situation(None, (brings[0],))) == ("waited", False)
    assert composer.shape(Situation(None, (brings[2],))) == ("put off", False)


def test_what_is_open_in_the_two_levels(composer, files):
    """Decision 7: nothing else but what the file needs; and every other application with a state out of use — no
    video and no call."""
    apps = lambda i: composer.open_apps(files[i])
    assert apps("writer--alone") == [("writer", True)]
    assert apps("chrome-call--alone") == [("chrome-call", True), ("chrome", False)]
    assert apps("gimp--export--build-editor--alone") == [("gimp", True), ("code", False), ("kdenlive", False)]
    behind = {"writer", "code", "thunderbird", "chrome", "gimp", "kdenlive", "mpv-audio", "element"}
    for front in ("mpv-video", "chrome-call", "code"):
        assert {a for a, f in apps(f"{front}--open") if not f} == behind - {front}
    assert {a for a, _f in apps("none--index--open")} == behind


# ---- the timing (decisions 9 to 11, 16)

def test_the_focus_goes_to_the_window_of_each_start_and_back(composer):
    away = Situation("chrome", (("export",), ("train-terminal",)))
    half = composer.stay // 2
    assert composer.focus(away, starts_at(("export", 60 * S), ("train-terminal", 110 * S)), 300 * S) == [
        {"from": 0, "to": 60 * S - half, "task": "chrome"}, {"from": 60 * S - half, "to": 60 * S + half, "window_of": "export"},
        {"from": 60 * S + half, "to": 110 * S - half, "task": "chrome"},
        {"from": 110 * S - half, "to": 110 * S + half, "window_of": "train-terminal"},
        {"from": 110 * S + half, "to": 300 * S, "task": "chrome"}]
    # two stays that would overlap: the first ends where the second begins, or is one with it in one window
    near = composer.focus(away, starts_at(("export", 60 * S), ("train-terminal", 65 * S)), 300 * S)
    assert [(w["from"], w["to"]) for w in near][1:3] == [(60 * S - half, 65 * S - half), (65 * S - half, 65 * S + half)]
    same = Situation("chrome", (("upgrade-terminal",), ("train-terminal",)))
    assert len(composer.focus(same, starts_at(("upgrade-terminal", 60 * S), ("train-terminal", 65 * S)), 300 * S)) == 3


def test_the_focus_stays_on_a_host_in_front_and_moves_for_no_mechanism(composer):
    whole = lambda front: [{"from": 0, "to": 300 * S, "task": front}]
    assert composer.focus(Situation("code", (("build-editor",), ("backup",))),
                          starts_at(("build-editor", 60 * S), ("backup", 110 * S)), 300 * S) == whole("code")
    assert composer.focus(Situation("kdenlive", (("export",),)), starts_at(("export", 60 * S)), 300 * S) == whole("kdenlive")


def test_the_focus_with_no_application_in_front(composer):
    """Decision 2: on the window of the job from the file's start; on nothing where no user started one."""
    focus = lambda *jobs: composer.focus(Situation(None, tuple((j,) for j, _t in jobs)), starts_at(*jobs), 300 * S)
    assert focus(("index", 60 * S), ("backup", 80 * S)) == []
    assert focus(("backup", 60 * S), ("train-terminal", 90 * S)) == [{"from": 0, "to": 300 * S, "window_of": "train-terminal"}]
    assert focus(("train-terminal", 60 * S), ("backup-now", 90 * S)) == [
        {"from": 0, "to": 90 * S - composer.stay // 2, "window_of": "train-terminal"},
        {"from": 90 * S - composer.stay // 2, "to": 300 * S, "window_of": "backup-now"}]


def test_an_operation_recurs_over_the_time_in_use(composer):
    """Decision 16: the first half a period in, then period after period, the time the focus is elsewhere not
    counted."""
    ops = composer.operations("chrome", [{"from": 0, "to": 55 * S, "task": "chrome"},
                                         {"from": 55 * S, "to": 65 * S, "window_of": "x"},
                                         {"from": 65 * S, "to": 100 * S, "task": "chrome"}])
    period = 3600 / 163.2
    assert [round(o["at"] / S, 3) for o in ops] == [round(t, 3) for t in (period / 2, 1.5 * period, 2.5 * period + 10, 3.5 * period + 10)]
    assert composer.operations("kdenlive", [{"from": 0, "to": 3600 * S, "task": "kdenlive"}]) == []


@needs_streams
def test_the_second_job_starts_at_half_the_first_s_cpu(composer, files):
    """Decision 10; decision 3: a start's second part is placed where the first can be done at the earliest."""
    file = files["none--upgrade-terminal+module-build-terminal--backup--alone"]
    jobs = composer.jobs(file, composer.seed(file.situation))
    (up, w1), (module, w2), (backup, _w3) = jobs
    assert up["arrive"] == 60 * S and module["arrive"] == 60 * S + w1["cpu"] and module["after"] == "upgrade-terminal"
    assert backup["arrive"] == 60 * S + (w1["cpu"] + w2["cpu"]) // 2


@needs_streams
def test_the_two_files_of_a_situation_draw_alike(composer, files):
    """Decision 14: the seed is the situation's, so its two files hold the same jobs at the same times."""
    docs = [composer.compose(files[f"gimp--package-lists--export--{level}"]) for level in ("alone", "open")]
    jobs = [[t for t in d["tasks"] if t.get("depart") is None] for d in docs]
    assert jobs[0] == jobs[1] and docs[0]["meta"]["seed"] == docs[1]["meta"]["seed"]
    assert docs[0]["meta"]["duration"] <= docs[1]["meta"]["duration"]


# ---- compiled

@needs_streams
@pytest.mark.parametrize("file_id", [
    "writer--alone", "chrome-call--alone",
    "none--package-lists--upgrade-terminal+module-build-terminal--alone",
    "gimp--backup--snap-refresh--open", "chrome--upgrade-editor--export--open"])
def test_a_file_compiles_clean_ends_its_jobs_and_shows_the_focus_s_holder(composer, files, schema, file_id):
    file = files[file_id]
    timeline = composer.parse(composer.compose(file))
    canonical, report = compile_timeline(timeline, composer.library, "single", rel_path=composer.path(file_id), text=True)
    assert lint_canonical(canonical, schema, report=report, mode="single", name=file_id) == []
    assert composer.verify(file, canonical, report) == []
    assert sorted(g["entry"] for g in canonical["ground_truth"]) == sorted(e for s in file.situation.starts for e in s)
    process = {p["pid"]: p for p in canonical["processes"]}
    held = [process[w["pid"]]["name"] for w in canonical["focus"]]
    assert held == {
        "writer--alone": ["soffice.bin"], "chrome-call--alone": ["chrome"],
        "none--package-lists--upgrade-terminal+module-build-terminal--alone": ["gnome-terminal-"],
        "gimp--backup--snap-refresh--open": ["gimp-2.10"],
        "chrome--upgrade-editor--export--open": ["chrome", "code", "chrome", "kdenlive", "chrome"]}[file_id]


@needs_streams
def test_two_typed_jobs_have_a_shell_each_under_one_terminal(composer, files):
    """The desktop record of two typed jobs at once (_dev/research/jioh/task-14.9-the-eleven-shapes/records/): one
    terminal process with a shell for each window."""
    file = files["none--upgrade-terminal--train-terminal--alone"]
    canonical, _report = compile_timeline(composer.parse(composer.compose(file)), composer.library, "single", text=True)
    by_pid = {p["pid"]: p for p in canonical["processes"]}
    jobs = [by_pid[g["pid"]] for g in canonical["ground_truth"]]
    above = [[], []]
    for up, p in zip(above, jobs):
        while p["ppid"] is not None:
            p = by_pid[p["ppid"]]
            up.append((p["pid"], p["name"]))
    shells = [next(x for x in up if x[1] == "bash") for up in above]
    hosts = [next(x for x in up if x[1] == "gnome-terminal-") for up in above]
    assert shells[0] != shells[1] and hosts[0] == hosts[1]


@needs_streams
@pytest.mark.parametrize("file_id, host", [("none--upgrade-terminal--train-terminal--alone", "gnome-terminal-"),
                                           ("chrome--upgrade-editor--export--open", "code")])
def test_a_typed_upgrade_s_sudo_starts_with_it_and_its_terminal_is_open_before(composer, files, file_id, host):
    """`docs/data-contracts.md` §4: a terminal and its shell are open from the file's start; the processes past the
    shell are the command's own and start with the job, with no close of their own."""
    canonical, _report = compile_timeline(composer.parse(composer.compose(files[file_id])), composer.library, "single",
                                          text=True)
    by_pid = {p["pid"]: p for p in canonical["processes"]}
    job = by_pid[next(g["pid"] for g in canonical["ground_truth"] if g["entry"].startswith("upgrade-"))]
    above, p = [], job
    while by_pid[p["ppid"]]["name"] != host:
        p = by_pid[p["ppid"]]
        above.append(p)
    assert [p["name"] for p in above] == ["sudo", "sudo", "bash"]
    assert job["t_arrive"] > 0
    assert [p["t_arrive"] for p in above] == [job["t_arrive"], job["t_arrive"], 0]
    assert all("t_depart" not in p for p in above[:2])
    assert by_pid[above[-1]["ppid"]]["t_arrive"] == 0


@needs_streams
@pytest.mark.parametrize("file_id", ["none--upgrade-terminal+module-build-terminal--alone",
                                     "gimp--upgrade-editor+module-build-editor--alone"])
def test_the_processes_between_the_two_parts_of_one_start_carry_no_close(composer, files, file_id):
    """`docs/data-contracts.md` §4 and §5, rule 5: the processes the upgrade starts the module build under are the
    upgrade's children and end with the build, typed in a terminal application or in an editor's built-in terminal
    alike. One that carried the editor's close would hold the upgrade's own end to the file's."""
    canonical, _report = compile_timeline(composer.parse(composer.compose(files[file_id])), composer.library, "single",
                                          text=True)
    by_pid = {p["pid"]: p for p in canonical["processes"]}
    first, second = (next(g["pid"] for g in canonical["ground_truth"] if g["entry"].startswith(part))
                     for part in ("upgrade-", "module-build-"))
    between, p = [], by_pid[second]
    while p["ppid"] != first:
        p = by_pid[p["ppid"]]
        between.append(p)
    assert [p["name"] for p in between] == ["dkms_autoinstal", "run-parts", "linux-headers-7", "dpkg"]
    assert all("t_depart" not in p and p["t_arrive"] == by_pid[second]["t_arrive"] for p in between)
    assert "t_depart" not in by_pid[first] and "t_depart" not in by_pid[second]


@needs_streams
def test_the_two_parts_of_one_start_hand_off(composer, files):
    """Decision 3: the module build begins when the upgrade's work is done, and the upgrade's process ends after it."""
    file = files["none--upgrade+module-build--alone"]
    canonical, _report = compile_timeline(composer.parse(composer.compose(file)), composer.library, "single")
    tasks = {e["id"]: e for e in canonical["events"] if e["op"] == "arrive"}
    first, second = tasks["upgrade"]["program"], tasks["module-build"]["program"]
    assert first[-3:] == [{"op": "WAKE", "target": "module-build", "channel": "event:module-build@upgrade"},
                          {"op": "WAIT", "channel": "event:upgrade@module-build"}, {"op": "EXIT"}]
    assert second[0] == {"op": "WAIT", "channel": "event:module-build@upgrade"}
    assert second[-2:] == [{"op": "WAKE", "target": "upgrade", "channel": "event:upgrade@module-build"}, {"op": "EXIT"}]
    done = tasks["upgrade"]["t"] + sum(op["us"] for op in first if op["op"] == "RUN")
    assert tasks["module-build"]["t"] == done


def test_a_job_s_blocks_add_no_more_than_its_longest_path_of_them(monkeypatch):
    """threads._job_work: two threads that sleep side by side add the longer sleep; one that waits for the other adds
    its own past the wake."""
    def ph(*runs):
        return {"threads": [{"key": ["j", 0, "j", i], "runs": r} for i, r in enumerate(runs)]}
    side = ph([[0, 0, 5, None, [], 0], [105, 105, 5, "swapper", [], 100]], [[0, 0, 5, None, [], 0], [75, 75, 5, "swapper", [], 70]])
    assert threads._job_work(side, False) == [20, 100, 0]
    # thread 0 sleeps 100 and wakes thread 1's second run, which sleeps 70 more
    chain = ph([[0, 0, 5, None, [], 0], [105, 105, 5, "swapper", [[5, 1, 1]], 100]],
               [[0, 0, 5, None, [], 0], [110, 110, 5, 0, [], 105], [185, 185, 5, "swapper", [], 70]])
    assert threads._job_work(chain, False) == [25, 170, 0]
    assert threads._job_work(chain, True) == [25, 0, 185]
