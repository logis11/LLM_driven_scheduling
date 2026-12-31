"""The measures of one run, on traces written by hand (metrics doc §4)."""

from conftest import front, record_of
from harness import index as idx
from harness import primitives
from harness.reader import FileInfo, Instance, Thread

PROCESSES = {1: {"pid": 1, "ppid": None, "t_arrive": 0}, 10: {"pid": 10, "ppid": 1, "t_arrive": 0},
             20: {"pid": 20, "ppid": 1, "t_arrive": 100}, 21: {"pid": 21, "ppid": 20, "t_arrive": 150}}


def info(instances=None, threads=None, ground_truth=(), duration=1000):
    return FileInfo(id="hand--alone", duration_us=duration, processes=PROCESSES, ground_truth=list(ground_truth),
                    focus=[], thread_pids=[10, 20, 21], app_pids={}, instances=instances or {}, threads=threads or {})


def ready(t, task, cause="wake"):
    return {"event": "ready", "t": t, "task": task, "cause": cause}


def start(t, task):
    return {"event": "run_start", "t": t, "task": task}


def block(t, task):
    return {"event": "run_end", "t": t, "task": task, "reason": "block", "blocked_on": "wait"}


def arrive(task):
    return {"event": "task_arrive", "t": 0, "task": task, "source": "file"}


TYPED = record_of(front("ed", "keys"))
KEYS = {"app:ed": {"ed": Instance(deliver="ed.t1", serve="ed.t2", input_wakes=[100, 200, 300, 900])}}


def test_a_keystroke_s_response_runs_from_the_key_to_the_start_of_its_service():
    """The k-th keystroke is served by the serving thread's k-th line on its own input channel: at the run_start after
    it, or at the line itself where it falls inside the thread's occupancy. A keystroke never served is censored at
    the file's end, a lower bound."""
    threads = {"ed.t2": Thread(waits=["serve", "serve", "serve", "serve"], first_op="WAIT")}
    trace = [arrive("ed.t2"),
             ready(110, "ed.t2"), start(140, "ed.t2"),      # the first keystroke, of t=100: served at 140
             ready(210, "ed.t2"),                           # the second, of t=200: reached inside the occupancy
             block(260, "ed.t2"),
             ready(310, "ed.t2"), start(330, "ed.t2"), block(340, "ed.t2")]   # the third: 330; the fourth never
    out = primitives.measure(info(KEYS, threads), TYPED, trace)
    assert out["guards"] == []
    values = out["works"]["app:ed"]["input_latency"]
    assert values == {"n": 4, "sum": 40 + 10 + 30 + 100, "censored": 1, "p50": 30, "p95": 100, "p99": 100, "max": 100}
    assert primitives.number(TYPED.works[0], out["works"]["app:ed"]) == 180
    assert primitives.count(TYPED.works[0], out["works"]["app:ed"]) == 4


def test_ready_lines_with_no_run_between_them_are_served_where_they_stand():
    threads = {"ed.t2": Thread(waits=["serve", "serve"], first_op="WAIT")}
    keys = {"app:ed": {"ed": Instance(deliver="ed.t1", serve="ed.t2", input_wakes=[100, 200])}}
    trace = [arrive("ed.t2"), ready(120, "ed.t2"), ready(230, "ed.t2"), start(250, "ed.t2")]
    values = primitives.measure(info(keys, threads), TYPED, trace)["works"]["app:ed"]["input_latency"]
    assert (values["sum"], values["censored"]) == (20 + 50, 0)


def test_a_thread_that_serves_its_own_keystrokes_is_read_on_its_input_lines():
    threads = {"ed.t1": Thread(waits=["input", "event", "input"], first_op="WAIT")}
    keys = {"app:ed": {"ed": Instance(deliver="ed.t1", serve="ed.t1", input_wakes=[100, 500])}}
    trace = [arrive("ed.t1"), ready(100, "ed.t1"), start(100, "ed.t1"), block(110, "ed.t1"),
             ready(300, "ed.t1"), start(300, "ed.t1"), block(310, "ed.t1"),     # its own event wake: no keystroke
             ready(500, "ed.t1"), start(560, "ed.t1")]
    values = primitives.measure(info(keys, threads), TYPED, trace)["works"]["app:ed"]["input_latency"]
    assert (values["n"], values["sum"]) == (2, 60)


def test_a_pointer_driven_application_is_read_on_all_its_outside_events():
    record = record_of(front("gimp", "pointer"))
    apps = {"app:gimp": {"gimp": Instance(app_serve="gimp.t1", app_wakes=[100, 300])}}
    threads = {"gimp.t1": Thread(waits=["app", "apphop", "app"], first_op="WAIT")}
    trace = [arrive("gimp.t1"), ready(100, "gimp.t1"), start(125, "gimp.t1"), block(130, "gimp.t1"),
             ready(200, "gimp.t1"), start(200, "gimp.t1"), block(210, "gimp.t1"),    # a hop: not a service
             ready(300, "gimp.t1"), start(305, "gimp.t1")]
    out = primitives.measure(info(apps, threads), record, trace)
    assert out["works"]["app:gimp"]["app_latency"]["sum"] == 25 + 5 and out["guards"] == []


def test_a_typed_application_s_other_events_are_measured_beside_its_keystrokes():
    threads = {"ed.t2": Thread(waits=["serve", "app"], first_op="WAIT")}
    keys = {"app:ed": {"ed": Instance(deliver="ed.t1", serve="ed.t2", app_serve="ed.t2", input_wakes=[100],
                                      app_wakes=[400])}}
    trace = [arrive("ed.t2"), ready(100, "ed.t2"), start(101, "ed.t2"), block(110, "ed.t2"),
             ready(400, "ed.t2"), start(407, "ed.t2")]
    values = primitives.measure(info(keys, threads), TYPED, trace)["works"]["app:ed"]
    assert (values["input_latency"]["sum"], values["app_latency"]["sum"]) == (1, 7)


PLAYS = record_of(front("mpv-video", "plays", archetypes=("video-player",)))


def test_a_cycle_is_late_when_it_has_not_completed_by_the_next_cycle_s_start():
    """Cycle k starts at its wake and completes when the thread reaches its next cycle WAIT: at its block there, or at
    once where the next wake was already held. Four starts are three cycles; the last has no next start."""
    cycles = {"app:mpv-video": {"mpv-video": Instance(cycles={"mpv-video.t1": [0, 100, 200, 300]})}}
    threads = {"mpv-video.t1": Thread(waits=["cycle"] * 5, first_op="WAIT")}
    t = "mpv-video.t1"
    trace = [arrive(t),
             ready(0, t), start(0, t), block(40, t),          # cycle 0: done at 40, on time
             ready(100, t), start(100, t),                    # cycle 1: still working at 200 …
             ready(230, t),                                   # … reaches its WAIT at 230, the wake of 200 held: late
             block(260, t),                                   # cycle 2: done at 260, on time
             ready(300, t), start(300, t)]
    out = primitives.measure(info(cycles, threads), PLAYS, trace)
    assert out["guards"] == []
    values = out["works"]["app:mpv-video"]["cycles"]
    assert (values["cycles"], values["late"], values["unfinished"]) == (3, 1, 0)
    assert values["took"]["sum"] == 40 + 130 + 60
    assert idx.VIDEO == PLAYS.works[0].kind and primitives.number(PLAYS.works[0], out["works"]["app:mpv-video"]) == 1


def test_a_cycle_not_completed_inside_the_file_is_late():
    cycles = {"app:mpv-video": {"mpv-video": Instance(cycles={"mpv-video.t1": [0, 100, 200]})}}
    threads = {"mpv-video.t1": Thread(waits=["cycle"] * 4, first_op="WAIT")}
    t = "mpv-video.t1"
    trace = [arrive(t), ready(0, t), start(0, t), block(40, t), ready(100, t), start(100, t)]
    values = primitives.measure(info(cycles, threads), PLAYS, trace)["works"]["app:mpv-video"]["cycles"]
    assert (values["cycles"], values["late"], values["unfinished"]) == (2, 1, 1)


JOBS = record_of(None, [{"start": ["up", "mod"], "label": idx.WAITED}, {"start": ["bak"], "label": idx.PUT_OFF}])
TRUTH = [{"pid": 20, "entry": "up", "label": idx.WAITED}, {"pid": 21, "entry": "mod", "label": idx.WAITED},
         {"pid": 10, "entry": "bak", "label": idx.PUT_OFF}]


def test_a_job_s_time_runs_from_its_first_process_s_start_to_that_process_s_end():
    """One start of two entries is one job: the time is the first entry's process's, the second's process below it."""
    trace = [{"event": "process_end", "t": 700, "pid": 21}, {"event": "process_end", "t": 720, "pid": 20},
             {"event": "process_end", "t": 400, "pid": 10},
             {"event": "config_applied", "t": 800, "index": 0, "ignored": [10, 21]}]
    out = primitives.measure(info(ground_truth=TRUTH), JOBS, trace)
    assert out["works"] == {"job:up+mod": {"start": 100, "end": 720, "time": 620},
                            "job:bak": {"start": 0, "end": 400, "time": 400}}
    assert out["applied"] == {"entries": 1, "ignored": 2} and out["guards"] == []
    assert [w.scored for w in JOBS.works] == [True, False]


def test_a_job_with_no_end_is_a_guard_and_not_a_value():
    out = primitives.measure(info(ground_truth=TRUTH), JOBS, [{"event": "process_end", "t": 400, "pid": 10}])
    assert "job:up+mod" not in out["works"]
    assert any("did not end inside the file" in g for g in out["guards"])


def test_a_line_the_file_has_no_wait_for_and_a_service_before_its_wake_are_guards():
    threads = {"ed.t2": Thread(waits=["serve"], first_op="WAIT")}
    keys = {"app:ed": {"ed": Instance(deliver="ed.t1", serve="ed.t2", input_wakes=[100])}}
    trace = [arrive("ed.t2"), ready(50, "ed.t2"), start(50, "ed.t2"), block(60, "ed.t2"), ready(70, "ed.t2")]
    guards = primitives.measure(info(keys, threads), TYPED, trace)["guards"]
    assert any("before its keystroke" in g for g in guards)
    assert any("past the last WAIT of its program" in g for g in guards)


def test_only_the_named_works_of_a_solo_run_are_measured():
    out = primitives.measure(info(ground_truth=TRUTH), JOBS, [{"event": "process_end", "t": 400, "pid": 10}],
                             only={"job:bak"})
    assert list(out["works"]) == ["job:bak"] and out["guards"] == []


def test_a_percentile_is_the_nearest_rank():
    values = list(range(1, 101))
    assert [primitives.percentile(values, p) for p in (50, 95, 99)] == [50, 95, 99]
    assert primitives.percentile([7], 99) == 7 and primitives.percentile([1, 2, 3], 50) == 2
    assert primitives.distribution([]) == {"n": 0, "sum": 0, "censored": 0}
