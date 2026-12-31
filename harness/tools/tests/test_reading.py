"""The measure of the reading: an answer set against the labels (metrics doc §8)."""

import json
import sys

import pytest

from conftest import JOBS, REPO, built, front, record_of
from harness import index as idx
from harness import reader, reading
from harness.reader import FileInfo

sys.path.insert(0, str(REPO / "daemon" / "tools"))

PROCESSES = {p["pid"]: p for p in [
    {"pid": 1, "ppid": None, "name": "systemd", "t_arrive": 0},
    {"pid": 10, "ppid": 1, "name": "ed", "t_arrive": 0},
    {"pid": 20, "ppid": 1, "name": "apt", "t_arrive": 0},                     # the waited-for job's first process
    {"pid": 21, "ppid": 20, "name": "dpkg", "t_arrive": 0},                   # a wrapper below it, with no thread
    {"pid": 22, "ppid": 21, "name": "dkms", "t_arrive": 0},
    {"pid": 30, "ppid": 1, "name": "tracker", "t_arrive": 0, "nice": 19, "policy": "idle"},   # sets its own values
    {"pid": 31, "ppid": 30, "name": "extract", "t_arrive": 0},
    {"pid": 40, "ppid": 1, "name": "backup", "t_arrive": 0},
    {"pid": 50, "ppid": 1, "name": "cups", "t_arrive": 0}]}
RECORD = record_of(front("ed", "keys"), [{"start": ["up"], "label": idx.WAITED}, {"start": ["bak"], "label": idx.PUT_OFF}])
INFO = FileInfo(id="hand--alone", duration_us=1000, processes=PROCESSES, focus=[], thread_pids=[10, 20, 22, 31, 40, 50],
                ground_truth=[{"pid": 20, "entry": "up", "label": idx.WAITED}, {"pid": 40, "entry": "bak", "label": idx.PUT_OFF}],
                app_pids={"app:ed": [10]}, instances={}, threads={})
ALL = sorted(PROCESSES)


def prompt(pids):
    return "Process tree:\n" + "\n".join(f"  {pid} {PROCESSES[pid]['name']} [cmd {pid}]" for pid in pids) + "\nFocus: 10 ed"


def store(tmp_path, answers):
    """A store of answers and the daemon's record that names them: one question an answer."""
    path = tmp_path / "answers.jsonl"
    queries = []
    with open(path, "w") as f:
        for i, (pids, answer) in enumerate(answers):
            text = answer if answer is None or isinstance(answer, str) else json.dumps(answer)
            f.write(json.dumps({"key": f"k{i}", "prompt": prompt(pids), "answer": text, "latency_us": 5}) + "\n")
            queries.append({"t_us": i * 100, "key": f"k{i}", "entry": i if i % 2 == 0 else None, "took_us": 5})
    return path, {"queries": queries}


def test_a_process_s_default_is_its_own_value_else_its_nearest_ancestor_s():
    assert reading.default(PROCESSES, 10) == (0, "normal")
    assert reading.default(PROCESSES, 30) == (19, "idle") and reading.default(PROCESSES, 31) == (19, "idle")


def test_the_processes_a_work_is_judged_by_carry_a_thread():
    """A job is its first process and the listed processes below it; a wrapper with no thread divides no CPU."""
    assert reading.work_pids(INFO, RECORD) == {"job:up": [20, 22], "job:bak": [40], "app:ed": [10]}


def test_the_snapshot_is_read_from_the_prompt_the_store_keeps():
    assert reading.snapshot_pids(prompt([1, 10, 20])) == [1, 10, 20]


def test_a_nice_answer_puts_each_work_on_a_side_against_its_default(tmp_path):
    answers = [(ALL, {"reading": "r", "nice": [{"pid": 40, "nice": 10}, {"pid": 10, "nice": -5}, {"pid": 50, "nice": 5}]}),
               (ALL, {"reading": "r", "nice": [{"pid": 20, "nice": 3}, {"pid": 22, "nice": 3}, {"pid": 40, "nice": 3}]}),
               (ALL, {"reading": "r", "nice": [{"pid": 20, "nice": 4}]}),      # one of the job's two processes
               (ALL, {"reading": "r", "nice": []})]
    path, record = store(tmp_path, answers)
    rows = reading.read(INFO, RECORD, record, "llm_nice", path)
    assert rows[0]["works"] == {"app:ed": reading.RAISED, "job:up": reading.LEFT, "job:bak": reading.LOWERED}
    assert rows[0]["put_off_below_waited"] is True and rows[0]["moved_unlabelled"] == 1
    assert rows[1]["works"] == {"app:ed": reading.LEFT, "job:up": reading.LOWERED, "job:bak": reading.LOWERED}
    assert rows[1]["put_off_below_waited"] is False          # the job that can be put off stands with the waited-for one
    assert rows[2]["works"]["job:up"] == reading.PART
    assert set(rows[3]["works"].values()) == {reading.LEFT} and rows[3]["put_off_below_waited"] is False
    assert [r["applied"] for r in rows] == [True, False, True, False]         # an answer not applied is counted too


def test_raising_what_is_waited_for_and_leaving_the_rest_is_read_by_the_order(tmp_path):
    """The gap of judging against the default alone (14.11 spec, decision 16): the job that can be put off is left, and
    stands below everything waited for all the same."""
    path, record = store(tmp_path, [(ALL, {"reading": "r", "nice": [{"pid": 10, "nice": -5}, {"pid": 20, "nice": -5},
                                                                    {"pid": 22, "nice": -5}]})])
    row = reading.read(INFO, RECORD, record, "llm_nice", path)[0]
    assert row["works"]["job:bak"] == reading.LEFT and row["put_off_below_waited"] is True


def test_a_two_answer_names_the_processes_that_give_way(tmp_path):
    path, record = store(tmp_path, [(ALL, {"reading": "r", "can_give_way": [40, 50, 31]}),
                                    (ALL, {"reading": "r", "can_give_way": [20, 22]})])
    rows = reading.read(INFO, RECORD, record, "llm_two_answers", path)
    assert rows[0]["works"] == {"app:ed": reading.LEFT, "job:up": reading.LEFT, "job:bak": reading.LOWERED}
    assert rows[0]["put_off_below_waited"] is True and rows[0]["moved_unlabelled"] == 2
    assert rows[1]["works"]["job:up"] == reading.LOWERED and rows[1]["put_off_below_waited"] is False


def test_only_the_works_of_the_snapshot_are_judged_and_an_unreadable_answer_is_no_row(tmp_path):
    answers = [([1, 10], {"reading": "r", "nice": [{"pid": 10, "nice": -5}]}),      # before the jobs start
               (ALL, None), (ALL, "not json"), (ALL, {"reading": "r"})]
    path, record = store(tmp_path, answers)
    rows = reading.read(INFO, RECORD, record, "llm_nice", path)
    assert len(rows) == 1 and rows[0]["works"] == {"app:ed": reading.RAISED} and "put_off_below_waited" not in rows[0]
    record["queries"].append({"t_us": 900, "key": "missing", "entry": None})
    with pytest.raises(reading.StoreError):
        reading.read(INFO, RECORD, record, "llm_nice", path)


def test_the_check_on_an_answer_is_the_daemon_s():
    """`said` reads an answer as the daemon's own check leaves it (`docs/daemon/llm-conditions.md` §6)."""
    from conditions import llm as daemon_llm
    cases = [("llm_nice", {"reading": "r", "nice": [{"pid": 10, "nice": 25}, {"pid": 99, "nice": 1}, {"pid": 20, "nice": "x"},
                                                    {"pid": 40, "nice": 1}, {"pid": 40, "nice": 7}, {"pid": 50, "nice": -30}]}),
             ("llm_two_answers", {"reading": "r", "can_give_way": [40, 40, 99, "x", 50]}),
             ("llm_nice", {"reading": "r"}), ("llm_two_answers", ["not", "an", "object"])]
    for condition, answer in cases:
        text = json.dumps(answer)
        theirs, _faults = daemon_llm.read_answer(condition, text, ALL)
        ours = reading.said(condition, text, ALL)
        if theirs is None:
            assert ours is None
        elif condition == "llm_nice":
            assert ours == theirs
        else:
            assert set(ours) == theirs


def test_the_default_and_the_snapshot_are_the_daemon_s_on_a_file_of_the_dataset(index):
    from conditions import llm as daemon_llm
    from conditions.table import Table
    path = built(JOBS)
    info = reader.prepare(path, index[JOBS])
    table = Table(json.loads(path.read_text()))
    assert all(reading.default(info.processes, pid) == table.default(pid) for pid in table.pids)
    for t in (0, 60_000_000, 90_000_000):
        assert sorted(reading.snapshot_pids(daemon_llm.render(table.snapshot(t, {})))) == table.listed_at(t)   # a tree, not a list


def test_what_the_record_says_of_a_run():
    record = {"queries": [
        {"t_us": 0, "took_us": 3, "entry": 0, "faults": [{"pid": 4, "fault": "brought into range", "from": 25, "to": 19}]},
        {"t_us": 5, "took_us": 9, "entry": None, "why": "the answer could not be read", "faults": [{"fault": "does not parse"}]},
        {"t_us": 8, "took_us": 4, "entry": None, "why": "the answer changed no value", "faults": []}]}
    out = reading.record_summary(record)
    assert (out["questions"], out["entries"], out["unread"]) == (3, 1, 1)
    assert out["took_us"] == {"least": 3, "median": 4, "greatest": 9}
    assert out["faults"] == {"brought into range": 1, "does not parse": 1}
