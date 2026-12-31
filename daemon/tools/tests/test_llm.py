"""The daemon's tests for the two LLM conditions: the step, the answer's check, the store, the wording's form.
No test calls a model: the call is a function the tests give."""

import gzip
import json

import pytest

import daemon
from conditions import llm
from conditions.table import DaemonError, Table
from test_daemon import Guarded, cli, entry_at
from workloads import S, desk, values_after

N, IDLE = "normal", "idle"


class Model:
    """A stand-in for the call. `answers` is a function of the prompt, or a list taken in the order of the
    calls, its last standing for the rest; `took` the same, in microseconds, half a second where it says nothing."""

    def __init__(self, answers, took=None, field="nice"):
        self.answers, self.took, self.field, self.prompts = answers, took, field, []

    def __call__(self, model, effort, system, prompt, schema):
        n = len(self.prompts)
        self.prompts.append(prompt)
        answer = self.answers(prompt) if callable(self.answers) else self.answers[min(n, len(self.answers) - 1)]
        took = self.took(prompt) if callable(self.took) else (self.took or {}).get(n, 500_000)
        text = answer if isinstance(answer, str) or answer is None else json.dumps({"reading": f"asking {n}", self.field: answer})
        return text, ("end_turn" if text is not None else "refusal"), {"input_tokens": 1, "output_tokens": 1}, took


def build_alone(prompt):
    """An answer by what the prompt shows: the build raised where it is in the list."""
    return [{"pid": 3100, "nice": -5}] if "3100 make" in prompt else []


def options(model, tmp_path=None, sample=0, offline=False):
    path = str(tmp_path / "store.jsonl") if tmp_path else None
    return {"store": llm.ResponseStore(path, offline), "model": "a-model", "effort": "medium", "sample": sample,
            "call": model}


def simulator(schedule):
    """A stand-in for the simulator's `process_end` lines: the upgrade ends at 30 s with its wrapper after it,
    and the build at 50 s if it was raised within its first 10 s, at 90 s if not."""
    raised = any(el["pid"] == 3100 and el.get("nice", 0) < 0
                 for e in schedule["schedule"] if e["t_us"] <= 10 * S for el in e["set"])
    return {3201: 30 * S, 3200: 30 * S, 3100: (50 if raised else 90) * S}


def to_the_end(condition, model, doc=None, latency_us=None, tmp_path=None, sample=0):
    """The loop the runner drives: a step, the simulator, a step, until the record says complete."""
    doc = doc or desk()
    opts = options(model, tmp_path, sample)
    schedule, record = daemon.llm_step(doc, condition, opts, latency_us=latency_us)
    steps = 1
    while not record["complete"]:
        schedule, record = daemon.llm_step(doc, condition, opts, schedule, simulator(schedule), latency_us)
        steps += 1
        assert steps < 50
    return schedule, record, steps


# -------------------------------------------------------------------- the step

def test_the_first_step_has_no_trace_asks_the_question_at_the_files_start_alone_and_applies_nothing_late():
    model = Model([[{"pid": 2000, "nice": -10}]])
    schedule, record = daemon.llm_step(desk(), "llm_nice", options(model))
    assert len(model.prompts) == 1 and record["complete"] is False
    assert schedule["schedule"] == []               # who ends before half a second is not known without a trace
    assert [(q["t_us"], q["took_us"], q["arrives_us"], q["entry"], q["why"]) for q in record["queries"]] == \
        [(0, 500_000, 500_000, None, "the step ended before the answer arrived")]
    schedule, record = daemon.llm_step(desk(), "llm_nice", options(model), latency_us=0)
    assert schedule["schedule"] == [{"t_us": 0, "set": [{"pid": 2000, "nice": -10}]}]      # an answer that arrives at once


def test_a_step_adds_one_entry_and_the_loop_ends_complete_with_every_query_point_asked():
    model = Model(build_alone)
    schedule, record, steps = to_the_end("llm_nice", model)
    asked = [q["t_us"] for q in record["queries"]]
    assert asked == [0, 2 * S, 3 * S, 4 * S, 5 * S, 30 * S, 50 * S, 400 * S]      # the fixed instants, and the two ends the trace gives
    assert schedule["schedule"] == [{"t_us": 2 * S + 500_000, "set": [{"pid": 3100, "nice": -5}]}]   # the query point plus the time it took
    assert steps == 3                               # no trace; the trace under the empty schedule; the trace under the one entry
    assert record["complete"] is True and record["queries"][1]["entry"] == 0
    assert record["queries"][0] | {"key": 0} == {"t_us": 0, "processes": 13, "focus": 2000, "key": 0, "stop_reason": "end_turn",
                                                  "took_us": 500_000, "delay_us": 500_000, "arrives_us": 500_000,
                                                  "entry": None, "why": "the answer changed no value", "faults": []}


def test_a_process_that_has_ended_is_in_no_later_snapshot():
    model = Model([[]])
    _, record, _ = to_the_end("llm_nice", model)
    key = {q["t_us"]: q["key"] for q in record["queries"]}
    assert sorted(key)[-3:] == [30 * S, 90 * S, 400 * S]             # never raised: the build ends at 90 s
    with_upgrade = [p for p in model.prompts if "3201 unattended-upgr" in p]
    assert len(with_upgrade) == 1 and "3200 apt.systemd.dai" in with_upgrade[0]    # the snapshot of 5 s alone
    assert key[30 * S] == key[2 * S]                # the upgrade and its wrapper gone: the list of 2 s again, the same question
    assert key[90 * S] == key[0]                    # the build gone too: the list of the file's start again
    assert len(model.prompts) == 5                  # five different snapshots over eight query points
    at400 = model.prompts[-1]
    assert "2000 code" not in at400 and at400.endswith("Focus: 950 gnome-shell")   # the focus is shown as the file has it


def test_the_entries_of_the_schedule_given_come_out_again_and_another_store_is_refused():
    opts = options(Model([[{"pid": 2000, "nice": -10}]]))
    empty, _ = daemon.llm_step(desk(), "llm_nice", opts)
    first, _ = daemon.llm_step(desk(), "llm_nice", opts, empty, simulator(empty))
    assert first["schedule"] == [{"t_us": 500_000, "set": [{"pid": 2000, "nice": -10}]}]
    second, _ = daemon.llm_step(desk(), "llm_nice", opts, first, simulator(first))
    assert second["schedule"][:1] == first["schedule"]
    other = options(Model([[{"pid": 2000, "nice": -7}]]))
    with pytest.raises(DaemonError, match="another store, model or option"):
        daemon.llm_step(desk(), "llm_nice", other, first, simulator(first))
    with pytest.raises(DaemonError, match="given together"):
        daemon.llm_step(desk(), "llm_nice", opts, first, None)


# ------------------------------------------------------- which answer is applied

def still(doc=None):
    """The desk with the focus on VS Code throughout: the query points are the starts and the ends alone."""
    doc = doc or desk()
    doc["focus"] = [{"pid": 2000, "t_start": 0, "t_end": 600 * S}]
    return doc


def test_an_answer_takes_effect_when_it_arrives_and_changes_only_the_processes_it_was_asked_on():
    # the question of the file's start takes 3 s and names the shell; the build starts at 2 s, under that shell
    model = Model(lambda prompt: [] if "3100 make" in prompt else [{"pid": 1250, "nice": 7}],
                  took=lambda prompt: 5 * S if "3100 make" in prompt else 3 * S)
    schedule, record, _ = to_the_end("llm_nice", model, still())
    assert schedule["schedule"][0] == {"t_us": 3 * S, "set": [{"pid": 1250, "nice": 7}]}   # the build is not in it: it was not shown
    assert schedule["schedule"][1] == {"t_us": 7 * S, "set": [{"pid": 1250, "nice": 0}]}   # the question of 2 s, five seconds on
    assert record["queries"][0]["arrives_us"] == 3 * S and record["queries"][1]["arrives_us"] == 7 * S


def test_an_answer_that_arrives_after_a_later_questions_answer_was_applied_is_not_applied():
    # the question of 2 s takes 4 s and arrives at 6 s; the question of 5 s takes half a second and arrives at 5.5 s
    def answers(prompt):
        return [{"pid": 3100, "nice": 3}] if "3201 unattended-upgr" in prompt else build_alone(prompt)
    model = Model(answers, took=lambda prompt: 4 * S if "3100 make" in prompt and "3201" not in prompt else 500_000)
    schedule, record, _ = to_the_end("llm_nice", model, still())
    assert schedule["schedule"][0] == {"t_us": 5 * S + 500_000, "set": [{"pid": 3100, "nice": 3}]}
    assert 6 * S not in [e["t_us"] for e in schedule["schedule"]]
    late = next(q for q in record["queries"] if q["t_us"] == 2 * S)
    assert late["entry"] is None and late["why"] == "the answer to a later question had been applied"


def test_a_given_delay_stands_in_place_of_the_time_an_answer_took_the_answers_the_same(tmp_path):
    model = Model([[{"pid": 2000, "nice": -10}]], took=lambda prompt: 3 * S)
    measured, _, _ = to_the_end("llm_nice", model, tmp_path=tmp_path)
    asked = len(model.prompts)
    at_once, record, _ = to_the_end("llm_nice", model, latency_us=0, tmp_path=tmp_path)
    assert measured["schedule"][0]["t_us"] == 3 * S and at_once["schedule"][0]["t_us"] == 0
    assert measured["schedule"][0]["set"] == at_once["schedule"][0]["set"]
    assert len(model.prompts) == asked                               # the store held every answer
    assert record["queries"][0]["took_us"] == 3 * S and record["queries"][0]["delay_us"] == 0
    assert record["setting"]["latency_us"] == 0


# ----------------------------------------------------- what an answer may change

def test_a_process_an_answer_does_not_name_is_returned_to_its_default():
    doc = still()
    model = Model([[{"pid": 2000, "nice": -10}, {"pid": 910, "nice": 5}], []])
    schedule, _, _ = to_the_end("llm_nice", model, doc)
    assert entry_at(schedule, 500_000) == {2000: {"nice": -10}, 910: {"nice": 5}}   # pipewire's own -11 may be written over
    assert entry_at(schedule, 2 * S + 500_000) == {2000: {"nice": 0}, 910: {"nice": -11}}
    assert all("policy" not in el for e in schedule["schedule"] for el in e["set"])  # the nice condition never writes a policy


def test_the_two_answer_condition_writes_policies_alone_and_returns_only_what_it_put_in_idle():
    doc = still()
    model = Model([[300, 2400], []], field="can_give_way")
    schedule, _, _ = to_the_end("llm_two_answers", model, doc)
    assert entry_at(schedule, 500_000) == {300: {"policy": "idle"}}                  # the miner is in idle already
    assert entry_at(schedule, 2 * S + 500_000) == {300: {"policy": "normal"}}        # the miner is not returned
    assert values_after(schedule, doc)[2400] == (19, IDLE)
    assert all("nice" not in el for e in schedule["schedule"] for el in e["set"])


def test_an_answer_that_cannot_be_read_writes_no_entry_and_the_earlier_values_stay():
    doc = still()
    model = Model([[{"pid": 2000, "nice": -10}], "not json", None, [{"pid": 2000, "nice": -10}]])
    schedule, record, _ = to_the_end("llm_nice", model, doc)
    assert [e["t_us"] for e in schedule["schedule"]] == [500_000]
    assert [q["why"] for q in record["queries"][1:3]] == ["the answer could not be read"] * 2
    assert record["queries"][1]["faults"] == [{"fault": "does not parse"}]
    assert record["queries"][2]["stop_reason"] == "refusal"


def test_no_llm_condition_reads_ground_truth():
    daemon.llm_step(Guarded(desk()), "llm_nice", options(Model([[]])))
    daemon.llm_step(Guarded(desk()), "llm_two_answers", options(Model([[]], field="can_give_way")))


# -------------------------------------------------------------- the answer's check

def test_a_nice_value_is_brought_into_range_and_the_rest_is_left_out_each_recorded():
    text = json.dumps({"reading": "r", "nice": [{"pid": 2000, "nice": -25}, {"pid": 3100, "nice": 3.5},
                                                 {"pid": 9999, "nice": 0}, {"pid": 300, "nice": 4}, {"pid": 300, "nice": 6},
                                                 {"pid": 1250, "nice": True}, "x"]})
    said, faults = llm.read_answer("llm_nice", text, [300, 1250, 2000, 3100])
    assert said == {2000: -20, 300: 6}
    assert faults == [{"pid": 2000, "fault": "brought into range", "from": -25, "to": -20},
                      {"pid": 3100, "fault": "not an integer", "from": 3.5},
                      {"pid": 9999, "fault": "not in the snapshot"},
                      {"pid": 300, "fault": "named twice", "from": 4},
                      {"pid": 1250, "fault": "not an integer", "from": True},
                      {"pid": None, "fault": "not in the snapshot"}]


def test_an_answer_that_names_no_process_is_no_fault_and_one_without_its_list_cannot_be_read():
    assert llm.read_answer("llm_nice", '{"reading": "idle desktop", "nice": []}', [1]) == ({}, [])
    assert llm.read_answer("llm_two_answers", '{"reading": "r", "can_give_way": [1, 1, 7]}', [1]) == \
        ({1}, [{"pid": 1, "fault": "named twice"}, {"pid": 7, "fault": "not in the snapshot"}])
    assert llm.read_answer("llm_nice", '{"reading": "r"}', [1])[0] is None
    assert llm.read_answer("llm_nice", '[1, 2]', [1])[0] is None
    assert llm.read_answer("llm_nice", None, [1]) == (None, [{"fault": "no answer to read"}])


# ------------------------------------------------------------------- the store

def test_the_store_gives_an_answer_back_and_a_second_asking_is_a_new_call(tmp_path):
    model = Model([[{"pid": 2000, "nice": -10}], [{"pid": 2000, "nice": -3}]])
    snap = Table(desk()).snapshot(0)
    first = llm.ask(snap, "llm_nice", options(model, tmp_path))
    again = llm.ask(snap, "llm_nice", options(model, tmp_path))          # read from the file, no call
    assert first == again and len(model.prompts) == 1
    second = llm.ask(snap, "llm_nice", options(model, tmp_path, sample=1))
    assert second["key"] != first["key"] and len(model.prompts) == 2
    assert {"model", "effort", "sample", "prompt", "answer", "stop_reason", "usage", "latency_us"} <= set(first)
    with pytest.raises(DaemonError, match="--offline and no stored answer"):
        llm.ask(Table(desk()).snapshot(2 * S), "llm_nice", options(model, tmp_path, offline=True))


def test_the_two_conditions_ask_under_keys_of_their_own():
    snap = Table(desk()).snapshot(0)
    prompt = llm.render(snap)
    assert llm.ResponseStore.key("m", "medium", "llm_nice", prompt, 0) != \
        llm.ResponseStore.key("m", "medium", "llm_two_answers", prompt, 0)


# ------------------------------------------------------------ what the LLM is sent

def test_the_snapshot_is_written_as_a_tree_a_child_under_its_parent_with_the_focus_last():
    text = llm.render(Table(desk()).snapshot(2 * S))
    lines = text.splitlines()
    assert lines[0] == "Process tree:" and lines[1] == "1 systemd [/sbin/init splash]"
    assert "  900 systemd [/usr/lib/systemd/systemd --user]" in lines
    assert "    2400 tracker-miner-f [/usr/libexec/tracker-miner-fs-3] (nice 19, policy idle)" in lines
    assert "        3100 make [make -j8]" in lines                       # under bash, under the terminal
    assert lines[-1] == "Focus: 2000 code"
    assert len(lines) == 2 + 14
    assert llm.render({"t_us": 0, "processes": [{"pid": 7, "ppid": 3, "name": "x", "cmdline": "x"}], "focus": None}) == \
        "Process tree:\n7 x [x]\nFocus: none"


def test_the_wording_tells_the_aim_and_not_how_the_criteria_divide():
    for condition, prompt in llm.SYSTEM_PROMPT.items():
        assert "waiting for" in prompt
        for told in ("started", "service", "timer", "terminal", "shell", "typed"):
            assert told not in prompt, (condition, told)


# ---------------------------------------------------------------- the trace, the command line

def test_the_daemon_reads_the_traces_process_end_lines_and_no_other(tmp_path):
    lines = [{"event": "meta", "workload_id": "desk"}, {"event": "task_end", "t": 7, "task": "build", "reason": "exit"},
             {"event": "process_end", "t": 30 * S, "pid": 3201}, {"event": "process_end", "t": 30 * S, "pid": 3200}]
    plain, zipped = tmp_path / "t.jsonl", tmp_path / "t.jsonl.gz"
    plain.write_text("".join(json.dumps(x) + "\n" for x in lines), encoding="utf-8")
    with gzip.open(zipped, "wt", encoding="utf-8") as f:
        f.write(plain.read_text(encoding="utf-8"))
    table = Table(desk())
    assert daemon.read_ends(plain, table) == daemon.read_ends(zipped, table) == {3201: 30 * S, 3200: 30 * S}
    plain.write_text(json.dumps({"event": "process_end", "t": 1, "pid": 77}) + "\n", encoding="utf-8")
    with pytest.raises(DaemonError, match="pid 77"):
        daemon.read_ends(plain, table)


@pytest.mark.parametrize("args, says", [
    (["--condition", "llm_nice"], "needs --responses"),
    (["--condition", "llm_nice", "--responses", "s.jsonl", "--model", "m", "--effort", "medium", "--sample", "0",
      "--front", "-10"], "does not belong"),
    (["--condition", "llm_nice", "--responses", "s.jsonl", "--model", "m", "--effort", "medium", "--sample", "0",
      "--trace", "t.jsonl"], "given together"),
    (["--condition", "focus_rule", "--front", "-10", "--model", "m"], "belongs to the two LLM conditions"),
    (["--condition", "linux_default", "--offline"], "belongs to the two LLM conditions")])
def test_the_llm_options_are_required_by_the_llm_conditions_and_refused_elsewhere(tmp_path, args, says):
    done, out = cli(tmp_path, *args)
    assert done.returncode == 1 and says in done.stderr and not any(p.exists() for p in out)


def test_an_offline_step_runs_from_the_store_alone(tmp_path):
    store = tmp_path / "store.jsonl"
    snap = Table(desk()).snapshot(0)
    llm.ask(snap, "llm_nice", {"store": llm.ResponseStore(str(store)), "model": "m", "effort": "medium", "sample": 0,
                               "call": Model([[{"pid": 2000, "nice": -10}]])})
    done, out = cli(tmp_path, "--condition", "llm_nice", "--responses", str(store), "--model", "m", "--effort", "medium",
                    "--sample", "0", "--offline", "--latency-us", "0")
    assert done.returncode == 0, done.stderr
    assert json.loads(out[0].read_text())["schedule"] == [{"t_us": 0, "set": [{"pid": 2000, "nice": -10}]}]
    assert json.loads(out[1].read_text())["complete"] is False
