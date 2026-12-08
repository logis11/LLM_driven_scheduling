"""By when a file's batch job ends on one lane under every work-conserving policy (end_bound.py; 9.10 D78, D162)."""
import end_bound


def _artifact():
    # an editor woken at 1, 3 and 9 ms for 2 ms each, and a job arriving at 2 ms: 4 ms of CPU, a 1 ms block
    editor = {"op": "arrive", "id": "editor", "t": 0,
              "program": [{"op": "WAIT", "channel": "timer:editor"}, {"op": "RUN", "us": 2000}] * 3}
    job = {"op": "arrive", "id": "bulk", "t": 2000,
           "program": [{"op": "RUN", "us": 3000}, {"op": "SLEEP", "us": 1000}, {"op": "RUN", "us": 1000}, {"op": "EXIT"}]}
    wakes = [{"op": "wake", "channel": "timer:editor", "target": "editor", "t": t} for t in (1000, 3000, 9000)]
    return {"events": [editor, job, *wakes]}


def test_the_bound_is_the_arrival_the_job_and_the_other_tasks_cpu_after_it():
    r = end_bound.end_bound(_artifact(), "bulk")
    assert (r["a"], r["C"], r["S"], r["others_after"]) == (2000, 4000, 1000, 4000)
    assert r["bound"] == 11000


def test_the_backlog_at_the_arrival_counts_a_run_released_before_it():
    # the editor's run released at 1 ms still holds 1 ms of the lane at the job's arrival
    assert end_bound.end_bound(_artifact(), "bulk")["B"] == 1000


def test_the_fixed_point_counts_only_what_is_released_before_it():
    # 2 + 4 + 1 + 1 (the backlog) = 8 ms; the 3 ms wake's 2 ms makes 10 ms, and the 9 ms wake's 2 ms 12 ms
    assert end_bound.end_bound(_artifact(), "bulk")["fixed_point"] == 12000


def test_a_wait_no_wake_answers_blocks_the_task_for_good():
    # a segment-bound program ends on a blocking instruction no wake answers (9.23 D16): the editor waits there
    # until it departs, and nothing after it is released; the bound is the one without that last WAIT
    art = _artifact()
    art["events"][0]["program"].append({"op": "WAIT", "channel": "timer:editor"})
    r = end_bound.end_bound(art, "bulk")
    assert (r["others_after"], r["bound"], r["fixed_point"]) == (4000, 11000, 12000)


def test_a_replayed_batch_job_is_its_thread_tasks_summed():
    # 13.3 D29–D31: the job `b` is two thread tasks, a hand-off between them its own; 4 ms of CPU, a 1 ms sleep
    art = _artifact()
    art["events"][1] = {"op": "arrive", "id": "b.t000", "t": 2000, "process": "b:enc#0",
                        "program": [{"op": "RUN", "us": 2000}, {"op": "WAKE", "target": "b.t001",
                                                                "channel": "event:b.t001@b.t000"}, {"op": "EXIT"}]}
    art["events"].append({"op": "arrive", "id": "b.t001", "t": 2000, "process": "b:enc#0",
                          "program": [{"op": "WAIT", "channel": "event:b.t001@b.t000"}, {"op": "RUN", "us": 1000},
                                      {"op": "SLEEP", "us": 1000}, {"op": "RUN", "us": 1000}, {"op": "EXIT"}]})
    r = end_bound.end_bound(art, "b")
    assert (r["a"], r["C"], r["S"], r["others_after"], r["bound"]) == (2000, 4000, 1000, 4000, 11000)


def test_a_job_whose_blocks_end_at_their_recorded_time_starts_the_sum_at_the_latest_of_them():
    # 13.3 D37: the lane idles while the job is alive only before its last WAIT_UNTIL (U, 4.5 ms) or in a SLEEP (none):
    # U + C 2 ms + S 0 + the editor's 4 ms after the arrival = 10.5 ms; with no WAIT_UNTIL, U is the arrival
    art = _artifact()
    art["events"][1] = {"op": "arrive", "id": "g.t000", "t": 2000, "process": "g:steamcmd#0",
                        "program": [{"op": "RUN", "us": 1000}, {"op": "WAIT_UNTIL", "t": 4500}, {"op": "RUN", "us": 1000},
                                    {"op": "EXIT"}]}
    r = end_bound.end_bound(art, "g")
    assert (r["a"], r["U"], r["C"], r["S"], r["others_after"], r["bound"]) == (2000, 4500, 2000, 0, 4000, 10500)
    assert end_bound.end_bound(_artifact(), "bulk")["U"] == 2000


def test_a_run_a_hand_off_releases_beside_the_job_counts_in_full_from_its_arrival():
    # 13.3: a replayed editor thread's run after a hand-off WAIT has no release time of its own; counted at the job's
    # arrival, all 500 µs of it count against the job
    art = _artifact()
    art["events"].append({"op": "arrive", "id": "e.t001", "t": 0, "process": "e:main#0",
                          "program": [{"op": "WAIT", "channel": "event:e.t001@editor"}, {"op": "RUN", "us": 500}]})
    art["events"][0]["program"].append({"op": "WAKE", "target": "e.t001", "channel": "event:e.t001@editor"})
    r = end_bound.end_bound(art, "bulk")
    assert (r["others_after"], r["bound"]) == (4500, 11500)
