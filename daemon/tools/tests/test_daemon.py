"""The daemon's tests for the five conditions that need no trace, and for its command line."""

import copy
import json
import re
import subprocess
import sys

import pytest
import yaml
from conftest import REPO

import daemon
from conditions import rules
from conditions.catalogue import Catalogue
from conditions.table import DaemonError, Process, Table
from workloads import END, S, VSCODE_SHELL, desk, values_after

DAEMON = REPO / "daemon" / "daemon.py"
N, IDLE = "normal", "idle"


def run(condition, doc=None, **setting):
    return daemon.one_step(doc or desk(), condition, daemon.read_setting(condition, **setting))


def entry_at(schedule, t):
    return {el["pid"]: {k: v for k, v in el.items() if k != "pid"}
            for e in schedule["schedule"] if e["t_us"] == t for el in e["set"]}


# --------------------------------------------------------------- the table

def test_a_snapshot_lists_who_has_started_and_not_ended_by_pid_with_the_focus():
    table = Table(desk())
    snap = table.snapshot(2 * S)
    assert [p["pid"] for p in snap["processes"]] == sorted(p["pid"] for p in desk()["processes"] if p["t_arrive"] <= 2 * S)
    assert snap["focus"] == 2000
    assert {"pid": 2400, "ppid": 900, "name": "tracker-miner-f", "cmdline": "/usr/libexec/tracker-miner-fs-3",
            "nice": 19, "policy": "idle"} in snap["processes"]
    assert 2000 not in table.listed_at(400 * S)                       # closed by the user at its t_depart
    assert 3100 not in table.listed_at(90 * S, ended={3100: 80 * S})   # ended on its own, by the simulator's record
    assert 3100 in table.listed_at(70 * S, ended={3100: 80 * S})


def test_a_default_is_the_programs_own_value_then_the_nearest_ancestors_then_zero_and_normal():
    doc = desk()
    doc["processes"].append({"pid": 2401, "ppid": 2400, "name": "tracker-extract", "cmdline": "/usr/libexec/tracker-extract-3",
                             "t_arrive": 0, "nice": 10})
    table = Table(doc)
    assert table.default(2400) == (19, IDLE)
    assert table.default(2401) == (10, IDLE)        # each field on its own
    assert table.default(3100) == (0, N)
    assert table.sets_its_own(2401) and not table.sets_its_own(3100)


def test_a_table_with_a_parent_it_does_not_list_is_refused():
    doc = desk()
    doc["processes"][1]["ppid"] = 77
    with pytest.raises(DaemonError, match="parent 77"):
        Table(doc)


# ----------------------------------------------------- the schedule's form

@pytest.mark.parametrize("condition, setting", [
    ("linux_default", {}), ("ground_truth", {}), ("focus_rule", {"front": "-10"}),
    ("combined_rule", {"front": "-10", "raised": "-5", "lowered": "idle"})])
def test_a_schedule_carries_the_two_settings_and_names_only_started_processes_in_time_order(condition, setting):
    schedule, record = run(condition, **setting)
    assert (schedule["base_slice_us"], schedule["context_switch_us"]) == (700, 2)
    assert (schedule["workload_id"], schedule["condition"]) == ("desk", condition)
    times = [e["t_us"] for e in schedule["schedule"]]
    assert times == sorted(times) and len(times) == len(set(times))
    values_after(schedule, desk())                                    # asserts no element names a process before it starts
    for e in schedule["schedule"]:
        assert e["set"] and set(e) == {"t_us", "set"}                 # no provenance on an entry
        for el in e["set"]:
            assert set(el) - {"pid"} and set(el) <= {"pid", "nice", "policy"}
            assert el.get("nice", 0) in range(-20, 20) and el.get("policy", N) in (N, IDLE)
    assert record["complete"] is True
    assert [q["entry"] for q in record["queries"] if q["entry"] is not None] == list(range(len(times)))


def test_the_linux_default_writes_no_entry_and_asks_nothing():
    schedule, record = run("linux_default")
    assert schedule["schedule"] == [] and record["queries"] == []


def test_the_query_points_are_the_instants_the_file_fixes_and_none_at_the_files_end():
    _, record = run("focus_rule", front="-10")
    assert [q["t_us"] for q in record["queries"]] == [0, 2 * S, 3 * S, 4 * S, 5 * S, 400 * S]


# --------------------------------------------------------- the combined rule

def test_the_combined_rule_decides_each_process_by_the_first_clause_that_applies():
    schedule, _ = run("combined_rule", front="-10", raised="-5", lowered="idle")
    now = values_after(schedule, desk())
    assert now[1] == (0, N)             # the name list's exception: systemd
    assert now[300] == (0, IDLE)        # origin: under the system's service manager
    assert now[310] == (-1, N)          # the exception: it set its own value
    assert now[900] == (0, N)           # the user's service manager is not under the origin clause
    assert now[910] == (-11, N)         # the exception stands before the name clause's sound-server
    assert now[921] == (0, IDLE)        # name: its parent is gnome-session-binary
    assert now[950] == (-10, N)         # name: desktop-environment
    assert now[2400] == (19, IDLE)      # never returned to the normal policy
    assert now[3100] == (-5, N)         # origin stands before the name clause's batch entry for make
    assert now[3200] == (0, IDLE) and now[3201] == (0, IDLE)


def test_the_focus_clause_raises_the_focused_process_and_its_descendants_and_lets_go_when_the_focus_moves():
    schedule, _ = run("combined_rule", front="-10", raised="-5", lowered="idle")
    assert entry_at(schedule, 0)[2000] == {"nice": -10} and entry_at(schedule, 0)[2001] == {"nice": -10}
    at3 = entry_at(schedule, 3 * S)                                   # the focus moves to the terminal
    assert at3 == {1200: {"nice": -10}, 1250: {"nice": -10}, 2000: {"nice": 0}, 2001: {"nice": 0}}
    assert 3100 not in at3                                            # make keeps the origin clause's value


def test_a_focus_on_the_compositor_names_no_application():
    schedule, _ = run("combined_rule", front="-10", raised="-5", lowered="idle")
    assert entry_at(schedule, 400 * S) == {}                          # gnome-shell holds the focus; its children are not raised
    doc = desk()
    doc["focus"] = [{"pid": 950, "t_start": 0, "t_end": END}]
    schedule, _ = run("focus_rule", doc, front="-10")
    assert schedule["schedule"] == []


def test_a_child_that_starts_with_the_value_the_rule_gives_it_is_not_written():
    doc = desk()
    next(p for p in doc["processes"] if p["pid"] == 3201)["t_arrive"] = 6 * S
    schedule, record = run("combined_rule", doc, front="-10", raised="-5", lowered="idle")
    assert entry_at(schedule, 5 * S) == {3200: {"policy": "idle"}}
    assert entry_at(schedule, 6 * S) == {}                            # it starts with its parent's idle policy
    assert values_after(schedule, doc)[3201] == (0, IDLE)
    assert [q["set"] for q in record["queries"] if q["t_us"] == 5 * S] == [[{"pid": 3200, "clause": "origin:system-service"}]]


def test_processes_that_start_at_one_instant_are_each_written_at_that_instant():
    schedule, _ = run("combined_rule", front="-10", raised="-5", lowered="idle")
    assert entry_at(schedule, 5 * S) == {3200: {"policy": "idle"}, 3201: {"policy": "idle"}}


def test_at_zero_a_knobs_clauses_still_decide_and_give_the_default():
    schedule, _ = run("combined_rule", front="0", raised="0", lowered="0")
    assert schedule["schedule"] == []


@pytest.mark.parametrize("cmdline, interactive", [
    ("bash", True), ("-bash", True), ("/usr/bin/zsh -l", True), (VSCODE_SHELL, True),
    ("bash -c make", False), ("/bin/sh /usr/lib/apt/apt.systemd.daily install", False),
    ("bash script.sh", False), ("bash -i script.sh", True), ("bash -O extglob", True),
    ("bash -o pipefail build.sh", False), ("bash --rcfile /tmp/rc", True), ("bash -O -l", True)])
def test_an_interactive_shell_is_read_from_its_command_line(cmdline, interactive):
    name = cmdline.split()[0].rsplit("/", 1)[-1].lstrip("-")
    assert rules.is_interactive_shell(Process(1, None, name, cmdline, 0)) is interactive


def test_a_shell_that_is_not_a_shells_name_is_no_interactive_shell():
    assert not rules.is_interactive_shell(Process(1, None, "python3", "python3", 0))


def test_a_name_is_matched_by_the_first_words_basename_then_by_fifteen_characters_of_the_name():
    upgrade = Process(1, None, "unattended-upgr", "/usr/bin/python3 /usr/bin/unattended-upgrade", 0)
    assert rules.matches("python3", upgrade) and rules.matches("unattended-upgrade", upgrade)
    assert not rules.matches("unattended", upgrade)
    assert rules.matches("apt-*", Process(1, None, "apt-get", "/usr/bin/apt-get update", 0), wildcard=True)
    assert not rules.matches("apt-*", Process(1, None, "apt", "apt upgrade", 0), wildcard=True)


def test_an_entry_with_words_applies_when_each_word_is_an_element_of_the_command_line():
    names, table = rules.NameList(), Table(desk())
    due = Process(5000, 900, "deja-dup", "deja-dup --backup --auto", 0)
    asked = Process(5001, 900, "deja-dup", "/usr/bin/deja-dup --gapplication-service", 0)
    table.processes.update({5000: due, 5001: asked})
    assert names.decide(due, table) == ("L", "added:deja-dup --backup --auto")
    assert names.decide(asked, table) is None


def test_entries_that_give_different_things_for_one_process_are_refused():
    doc = desk()
    doc["processes"] += [{"pid": 4000, "ppid": 900, "name": "nice", "cmdline": "nice -n 5 make", "t_arrive": 0},
                         {"pid": 4001, "ppid": 4000, "name": "make", "cmdline": "make", "t_arrive": 0}]
    with pytest.raises(DaemonError, match="does not say which stands"):
        run("combined_rule", doc, front="-10", raised="-5", lowered="idle")


def _backticked(text):
    return re.findall(r"`([^`]+)`", text)


def test_the_name_list_file_equals_the_documents_tables():
    """`daemon/rules/names.yaml` against `docs/daemon/combined-rule.md` §5, "The base" and "The changes"."""
    text = (REPO / "docs" / "daemon" / "combined-rule.md").read_text(encoding="utf-8")
    section = text.split("## 5. The name clause")[1].split("## 6.")[0]
    here = {"F": "F", "L": "L", "R": "R", "not touched": "untouched"}
    base = {}
    for row in section.split("### The base")[1].split("Left out of the base")[0].splitlines():
        cells = [c.strip() for c in row.strip().strip("|").split("|")]
        if len(cells) != 4 or not (cells[0].startswith("`") or cells[0] == "exceptions"):
            continue
        spec = {"gives": here[cells[3]]}
        for clause in cells[2].split(";"):
            tokens = [t for t in _backticked(clause) if "/" not in t]
            key = ("ancestors" if "ancestor named" in clause else "parents" if "parent is named" in clause
                   else "wildcards" if "names matching" in clause else "names")
            spec[key] = tokens
        base[cells[0].strip("`")] = spec
    added = []
    for row in section.split("### The changes")[1].split("Considered and not added")[0].splitlines():
        cells = [c.strip() for c in row.strip().strip("|").split("|")]
        if len(cells) != 3 or not cells[0].startswith("`"):
            continue
        tokens = _backticked(cells[0])
        entry = {"name": tokens[0], "gives": cells[1]}
        if len(tokens) > 1:
            entry["words"] = tokens[1:]
        added.append(entry)
    file = yaml.safe_load(rules.NAMES_FILE.read_text(encoding="utf-8"))
    assert len(base) == 8 and len(added) == 3
    assert file["base"] == base
    assert file["added"] == added


def test_the_knobs_take_the_documents_values_and_no_other():
    assert len(rules.FRONT) * len(rules.RAISED) * len(rules.LOWERED) == 150
    with pytest.raises(DaemonError, match="--lowered 7"):
        run("combined_rule", front="-10", raised="-5", lowered="7")
    with pytest.raises(DaemonError, match="--front 0"):
        run("focus_rule", front="0")                                  # the focus rule's F takes -5 to -20


# ----------------------------------------------------- the whole-app focus rule

def test_the_focus_rule_is_the_focus_clause_alone_and_does_not_touch_a_process_that_set_its_own_values():
    schedule, _ = run("focus_rule", front="-15")
    now = values_after(schedule, desk())
    assert now[2000] == (-15, N) and now[3100] == (0, N) and now[300] == (0, N) and now[950] == (0, N)
    assert now[2400] == (19, IDLE) and now[910] == (-11, N)
    assert entry_at(schedule, 3 * S)[3100] == {"nice": -15}           # make is below the terminal that holds the focus
    assert entry_at(schedule, 4 * S)[3100] == {"nice": 0}


# ------------------------------------------------------------ the ground truth

def test_the_ground_truth_puts_each_job_that_can_be_put_off_in_idle_as_it_starts_and_raises_nothing():
    doc = desk()
    doc["ground_truth"][1]["pid"] = 3200                              # the label on the wrapper: the processes below follow
    schedule, record = run("ground_truth", doc)
    assert schedule["schedule"] == [{"t_us": 5 * S, "set": [{"pid": 3200, "policy": "idle"}, {"pid": 3201, "policy": "idle"}]}]
    assert values_after(schedule, doc)[3100] == (0, N)
    schedule, _ = run("ground_truth")
    assert schedule["schedule"] == [{"t_us": 5 * S, "set": [{"pid": 3201, "policy": "idle"}]}]


class Guarded(dict):
    """A workload document that fails the test when `ground_truth` is read."""

    def get(self, key, default=None):
        assert key != "ground_truth", "a condition other than the ground truth read ground_truth"
        return super().get(key, default)

    def __getitem__(self, key):
        assert key != "ground_truth", "a condition other than the ground truth read ground_truth"
        return super().__getitem__(key)


def test_no_condition_but_the_ground_truth_reads_ground_truth(catalogue_dir):
    for condition, setting in (("linux_default", {}), ("focus_rule", {"front": "-10"}),
                               ("combined_rule", {"front": "-10", "raised": "-5", "lowered": "idle"}),
                               ("catalogue", {"catalogue": str(catalogue_dir)})):
        run(condition, Guarded(desk()), **setting)
    with pytest.raises(AssertionError, match="read ground_truth"):
        run("ground_truth", Guarded(desk()))


# ------------------------------------------------------------- the catalogue

@pytest.fixture
def catalogue_dir(tmp_path):
    (tmp_path / "00-types.types").write_text(
        '# types\n'
        '{ "type": "Doc-View",   "nice": -4 }\n'
        '{ "type": "LowLatency_RT", "nice": -12, "ioclass": "best-effort" }\n'
        '{ "type": "BG_CPUIO", "nice": 16, "ioclass": "idle", "sched": "idle" }\n'
        '{ "type": "Game", "nice": -5, "ioclass": "best-effort", "sched": "normal" }\n', encoding="utf-8")
    rules_dir = tmp_path / "00-default" / "sub dir"
    rules_dir.mkdir(parents=True)
    (rules_dir / "a.rules").write_text(
        '{ "name": "code", "type": "Doc-View" }\n'
        '{ "name": "pipewire", "type": "LowLatency_RT" }\n'
        '\n'
        '  # a comment\n'
        '{ "name": "make", "type": "BG_CPUIO" }+\n'                    # a stray character after the last brace
        '{ "name": "tracker-miner-fs-3", "type": "Game" }\n'
        '{ "name": "gnome-shell", "nice": -6 }\n'
        '{ "name": "cupsd", "type": "NoSuchType" }\n'
        '{ "name": "twice", "type": "Doc-View" }\n', encoding="utf-8")
    (rules_dir / "b.rules").write_text('{ "name": "twice", "type": "BG_CPUIO" }\nnot a rule\n', encoding="utf-8")
    return tmp_path


def test_the_catalogue_writes_a_matched_process_as_it_starts_and_no_other(catalogue_dir):
    schedule, record = run("catalogue", catalogue=str(catalogue_dir))
    assert [e["t_us"] for e in schedule["schedule"]] == [0, 2 * S]    # nothing when the focus moves or a process is closed
    at0 = entry_at(schedule, 0)
    assert at0[2000] == {"nice": -4} and at0[2001] == {"nice": -4}
    assert at0[950] == {"nice": -6}                                   # a rule with no type, its own nice
    assert 300 not in at0                                             # a type the catalogue does not have gives nothing
    assert 1250 not in at0 and 3201 not in entry_at(schedule, 5 * S)   # no rule: not touched
    assert entry_at(schedule, 2 * S) == {3100: {"nice": 16, "policy": "idle"}}
    assert record["queries"][0]["set"][0]["clause"].split(":")[1] in ("Doc-View", "LowLatency_RT", "Game", "no type")


def test_the_catalogue_writes_over_the_values_a_program_set_on_itself(catalogue_dir):
    schedule, _ = run("catalogue", catalogue=str(catalogue_dir))
    at0 = entry_at(schedule, 0)
    assert at0[910] == {"nice": -12}                                  # pipewire's own -11
    assert at0[2400] == {"nice": -5, "policy": "normal"}              # a type with a policy returns it from idle


def test_the_catalogue_looks_a_rule_up_by_the_first_arguments_basename_whole(catalogue_dir):
    catalogue = Catalogue(catalogue_dir)
    assert catalogue.rule_for(Process(1, None, "code", "/usr/share/code/code --type=renderer", 0))["type"] == "Doc-View"
    assert catalogue.rule_for(Process(1, None, "make", "/usr/bin/python3 make", 0)) is None    # the name is not looked at
    assert catalogue.rule_for(Process(1, None, "Code", "Code", 0)) is None                      # as written


def test_a_name_the_catalogue_gives_two_values_is_refused_where_it_matches(catalogue_dir):
    doc = desk()
    doc["processes"].append({"pid": 4000, "ppid": 900, "name": "twice", "cmdline": "twice", "t_arrive": 0})
    with pytest.raises(DaemonError, match="give different values"):
        run("catalogue", doc, catalogue=str(catalogue_dir))


# ------------------------------------------------------------ the command line

def cli(tmp_path, *args):
    workload = tmp_path / "desk.workload.json"
    workload.write_text(json.dumps(desk()), encoding="utf-8")
    out = [tmp_path / "schedule.json", tmp_path / "record.json"]
    done = subprocess.run([sys.executable, str(DAEMON), "--workload", str(workload), "--out-schedule", str(out[0]),
                           "--out-record", str(out[1]), *args], capture_output=True, text=True)
    return done, out


def test_exit_zero_writes_both_outputs_and_nothing_to_stdout(tmp_path):
    done, out = cli(tmp_path, "--condition", "combined_rule", "--front", "-10", "--raised", "-5", "--lowered", "idle")
    assert (done.returncode, done.stdout) == (0, "")
    schedule, record = (json.loads(p.read_text(encoding="utf-8")) for p in out)
    assert schedule["condition"] == "combined_rule"
    assert record["setting"] == {"front": -10, "raised": -5, "lowered": "idle"}


@pytest.mark.parametrize("args, says", [
    (["--condition", "random"], "one of"),
    (["--condition", "combined_rule", "--front", "-10"], "needs --raised"),
    (["--condition", "focus_rule", "--front", "-10", "--lowered", "5"], "does not belong"),
    (["--condition", "linux_default", "--front", "-10"], "does not belong"),
    (["--condition", "catalogue", "--catalogue", "/no/such/directory"], "does not exist")])
def test_a_refused_invocation_exits_non_zero_says_why_and_writes_nothing(tmp_path, args, says):
    done, out = cli(tmp_path, *args)
    assert done.returncode == 1 and says in done.stderr and not any(p.exists() for p in out)


def test_the_same_argument_line_gives_byte_identical_outputs(tmp_path):
    args = ("--condition", "combined_rule", "--front", "-20", "--raised", "-10", "--lowered", "19")
    _, out = cli(tmp_path, *args)
    first = [p.read_bytes() for p in out]
    _, out = cli(tmp_path, *args)
    assert first == [p.read_bytes() for p in out]


def test_the_schedule_is_the_same_whatever_ground_truth_says_under_every_condition_but_the_ground_truth():
    doc = copy.deepcopy(desk())
    del doc["ground_truth"]
    for condition, setting in (("focus_rule", {"front": "-10"}),
                               ("combined_rule", {"front": "-10", "raised": "-5", "lowered": "idle"})):
        assert run(condition, doc, **setting) == run(condition, **setting)
