#!/usr/bin/env python3
"""The daemon: at each query point, a nice value or a policy for the processes that matter.

    daemon.py --workload WORKLOAD.json --condition CONDITION
              --out-schedule SCHEDULE.json --out-record RECORD.json
              [--front N] [--raised N] [--lowered N|idle]    # combined_rule; focus_rule takes --front
              [--catalogue DIR]                              # catalogue: the CachyOS catalogue's checkout
              [--responses STORE.jsonl --model ID --effort LEVEL --sample N]     # the two LLM conditions
              [--schedule-in SCHEDULE.json --trace TRACE.jsonl[.gz]]             # an LLM condition's later steps
              [--latency-us N] [--offline]                                       # the two LLM conditions

It reads the process table and the focus intervals of a workload file (`docs/data-contracts.md` §4),
makes at each query point the snapshot the LLM and the rules are shown (§5), and writes the schedule
the simulator applies (§7) and a record of what it did. The seven conditions
(`_dev/docs/spec/jioh/phase-14-the-pivot.md`, decision 10):

| condition | what it does |
|---|---|
| `linux_default`   | nothing: a schedule with no entry |
| `focus_rule`      | the whole-app focus rule: the application holding the focus at `--front` |
| `catalogue`       | what ananicy-cpp gives with the CachyOS catalogue, to each process as it starts |
| `combined_rule`   | the combined rule at one setting, `--front`, `--raised` and `--lowered` |
| `llm_two_answers` | the LLM names the processes that can give way; they are put in SCHED_IDLE |
| `llm_nice`        | the LLM gives the processes it moves a nice value |
| `ground_truth`    | each job labelled as one that can be put off, put in SCHED_IDLE as it starts |

Under the five conditions that are not the LLM a process's value rests on nothing that another
process's end changes, so the schedule is written whole in one invocation, with no trace, at the
query points the file fixes: a start, a close by the user, a move of the focus (§5, rule 6). The two
rules are fixed in `docs/daemon/combined-rule.md`.

The two LLM conditions read the whole list, so the daemon has to know which processes have ended on
their own, and that is an outcome of scheduling. One invocation is one step (§5, rule 7): given the
schedule written so far and the trace of the run under it, the daemon reads the trace's `process_end`
lines (§9), asks at every query point the trace still holds for, and writes the schedule one entry
longer; the runner runs the simulator under it and starts the daemon again, until the record says
`complete`. The first step is given neither. An answer takes effect when it arrives — the query point
plus the time the answer took, measured at the call and kept in the store, or `--latency-us` in its
place — and one that arrives after the answer to a later question was applied is not applied (§7,
**Time**). Every answer is kept in the store (`--responses`), so a step asks again nothing a step
before it asked; `--offline` refuses a question the store does not hold.

Every required flag must be given, nothing goes to standard output, and exit 0 means both files were
written.
"""

import argparse
import gzip
import heapq
import json
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent / "tools"))

from conditions import llm as llm_condition  # noqa: E402
from conditions import rules  # noqa: E402
from conditions.catalogue import Catalogue  # noqa: E402
from conditions.table import DaemonError, Table, ground_truth_jobs  # noqa: E402
from conditions.values import Values, new_schedule  # noqa: E402

ONE_STEP = ("linux_default", "focus_rule", "catalogue", "combined_rule", "ground_truth")
LLM = ("llm_two_answers", "llm_nice")
CONDITIONS = ONE_STEP + LLM
EFFORTS = ("low", "medium", "high", "xhigh", "max")

# the options each condition takes; one it does not take is refused, one it takes is required
SETTINGS = {"linux_default": (), "focus_rule": ("front",), "catalogue": ("catalogue",),
            "combined_rule": ("front", "raised", "lowered"), "ground_truth": ()}


def knob(text, allowed, name):
    value = "idle" if text == "idle" else int(text)
    if value not in allowed:
        raise DaemonError(f"--{name} {text}: one of {', '.join(map(str, allowed))}")
    return value


def read_setting(condition, front=None, raised=None, lowered=None, catalogue=None) -> dict:
    given = {"front": front, "raised": raised, "lowered": lowered, "catalogue": catalogue}
    takes = SETTINGS[condition]
    for name, value in given.items():
        if name in takes and value is None:
            raise DaemonError(f"condition {condition!r} needs --{name}")
        if name not in takes and value is not None:
            raise DaemonError(f"--{name} does not belong to condition {condition!r}")
    setting = {}
    if "front" in takes:
        setting["front"] = knob(front, rules.FRONT if condition == "combined_rule" else rules.FOCUS_RULE_FRONT, "front")
    if "raised" in takes:
        setting["raised"] = knob(raised, rules.RAISED, "raised")
    if "lowered" in takes:
        setting["lowered"] = knob(lowered, rules.LOWERED, "lowered")
    if "catalogue" in takes:
        setting["catalogue"] = str(catalogue)
    return setting


def one_step(doc, condition, setting) -> tuple[dict, dict]:
    """(schedule, record) of a condition that needs no trace, written whole."""
    table = Table(doc)
    schedule = new_schedule(table.workload_id, condition)
    record = {"workload_id": table.workload_id, "condition": condition,
              "setting": {k: v for k, v in setting.items() if k != "catalogue"}, "complete": True, "queries": []}
    if condition == "linux_default":
        return schedule, record

    names = rules.NameList() if condition in ("focus_rule", "combined_rule") else None
    catalogue = Catalogue(setting["catalogue"]) if condition == "catalogue" else None
    put_off = set()
    if condition == "ground_truth":
        for job in ground_truth_jobs(doc):
            if job["label"] == "can be put off":
                put_off.update((job["pid"], *table.below(job["pid"])))

    values, before = Values(table), None
    for t in table.fixed_times():
        if table.duration_us is not None and t >= table.duration_us:
            break                           # the file is over: nothing is asked at its end
        listed, focus = table.listed_at(t), table.focus_at(t)
        if (listed, focus) == before:
            continue
        before = (listed, focus)
        values.start_through(t)
        if condition == "combined_rule":
            decided = rules.combined_rule(table, names, listed, focus, **setting)
        elif condition == "focus_rule":
            decided = rules.focus_rule(table, names, listed, focus, setting["front"])
        elif condition == "catalogue":      # ananicy-cpp writes a process when it starts, and no other time
            decided = {pid: d for pid in listed if table.processes[pid].t_arrive == t
                       for d in [catalogue.decide(table.processes[pid])] if d is not None}
        else:                               # ground_truth
            decided = {pid: {"policy": "idle", "clause": "can be put off"} for pid in listed if pid in put_off}
        elements, why = [], []
        for pid in listed:
            d = decided.get(pid)
            if d is None:
                continue
            element = values.element(pid, nice=d.get("nice"), policy=d.get("policy"))
            if element is not None:
                elements.append(element)
                why.append({"pid": pid, "clause": d["clause"]})
        query = {"t_us": t, "processes": len(listed), "focus": focus, "entry": None, "set": why}
        if elements:
            query["entry"] = len(schedule["schedule"])
            schedule["schedule"].append({"t_us": t, "set": elements})
        record["queries"].append(query)
    return schedule, record


def read_ends(path, table) -> dict:
    """{pid: the time the process ended}, from the trace's `process_end` lines (§9) — the one line
    of the trace the daemon reads."""
    ended = {}
    opener = gzip.open if str(path).endswith(".gz") else open
    with opener(path, "rt", encoding="utf-8") as f:
        for line in f:
            if '"process_end"' not in line:
                continue
            ev = json.loads(line)
            if ev.get("event") != "process_end":
                continue
            pid = int(ev["pid"])
            if pid not in table.processes:
                raise DaemonError(f"the trace's process_end line names pid {pid}, which is not in the process table")
            ended[pid] = int(ev["t"])
    return ended


def llm_step(doc, condition, llm, previous=None, ended=None, latency_us=None) -> tuple[dict, dict]:
    """(schedule, record) after one step of an LLM condition.

    `previous` is the schedule the step before wrote and `ended` what the trace of the run under it
    says, both None at the first step. The step works the file again from its start: the store gives
    back every answer already asked, so the entries of `previous` come out again as they were, and
    are held to it. The trace holds for the instants before the first entry this step adds — a run's
    record up to an instant rests only on the entries at or before it (§7, **Causality**) — so the
    step ends at that entry. With no trace nothing is known of who has ended: the one question that
    can be asked is the one at the file's start, and its answer is applied only if it arrives at once.
    """
    if (previous is None) != (ended is None):
        raise DaemonError("--schedule-in and --trace are given together, or neither at the first step")
    table = Table(doc)
    field = "nice" if condition == "llm_nice" else "policy"
    schedule = new_schedule(table.workload_id, condition)
    record = {"workload_id": table.workload_id, "condition": condition,
              "setting": {"model": llm["model"], "effort": llm["effort"], "sample": llm["sample"],
                          "latency_us": "measured" if latency_us is None else latency_us},
              "complete": False, "queries": []}
    before = previous["schedule"] if previous is not None else []
    end = table.duration_us if table.duration_us is not None else float("inf")
    horizon = float("inf") if ended is not None else 1          # no trace: the question at the file's start alone
    ended = ended or {}
    times = sorted(t for t in {*table.fixed_times(), *ended.values()} if t < end)
    values, shown, i = Values(table), None, 0
    arrivals, last_applied, added = [], -1, False               # (the time it arrives, the query's number)

    while not added:
        next_query = times[i] if i < len(times) and times[i] < horizon else None
        # an answer is applied only where the trace holds up to its arrival: every question before it has
        # then been asked, so no later question's answer can still come in ahead of it
        if arrivals and arrivals[0][0] < horizon and (next_query is None or arrivals[0][0] <= next_query):
            arrives, n = heapq.heappop(arrivals)                # an answer arrives
            query = record["queries"][n]
            said = query.pop("_said")
            listed = query.pop("_listed")
            if said is None:
                query["why"] = "the answer could not be read"
            elif arrives >= end:
                query["why"] = "the answer arrived after the file's end"
            elif n < last_applied:
                query["why"] = "the answer to a later question had been applied"
            else:
                last_applied = n
                values.start_through(arrives)
                elements = []
                for pid in listed:                              # only the processes of the snapshot it was asked on
                    default = table.default(pid)
                    if field == "nice":
                        element = values.element(pid, nice=said.get(pid, default[0]))
                    else:
                        element = values.element(pid, policy="idle" if pid in said else default[1])
                    if element is not None:
                        elements.append(element)
                if not elements:
                    query["why"] = "the answer changed no value"
                else:
                    entry = {"t_us": arrives, "set": elements}
                    k = len(schedule["schedule"])
                    if k < len(before):
                        if before[k] != entry:
                            raise DaemonError(f"entry {k} of the schedule given is not the one this step writes: it was "
                                              "written under another store, model or option")
                    else:
                        added = True                            # the trace holds for nothing after this entry
                    query["entry"] = k
                    schedule["schedule"].append(entry)
            continue
        if next_query is None:
            break
        t = next_query
        i += 1
        listed = [pid for pid in table.listed_at(t, ended)]
        focus = table.focus_at(t)
        if (listed, focus) == shown:
            continue
        shown = (listed, focus)
        row = llm_condition.ask(table.snapshot(t, ended), condition, llm)
        said, faults = llm_condition.read_answer(condition, row["answer"], listed)
        delay = row["latency_us"] if latency_us is None else latency_us
        record["queries"].append({"t_us": t, "processes": len(listed), "focus": focus, "key": row["key"],
                                  "stop_reason": row["stop_reason"], "took_us": row["latency_us"], "delay_us": delay,
                                  "arrives_us": t + delay, "entry": None, "why": "the step ended before the answer arrived",
                                  "faults": faults, "_said": said, "_listed": listed})
        heapq.heappush(arrivals, (t + delay, len(record["queries"]) - 1))

    for query in record["queries"]:
        query.pop("_said", None)
        query.pop("_listed", None)
        if query["entry"] is not None:
            del query["why"]
    if not added and len(schedule["schedule"]) != len(before):
        raise DaemonError(f"the schedule given holds {len(before)} entries and this step writes {len(schedule['schedule'])}: "
                          "it was written under another store, model or option")
    record["complete"] = previous is not None and not added
    return schedule, record


def write(obj, path):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(obj, f, indent=1)
        f.write("\n")


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="daemon.py", description=__doc__.split("\n\n")[0])
    ap.add_argument("--workload", required=True, help="canonical workload file")
    ap.add_argument("--condition", required=True)
    ap.add_argument("--out-schedule", required=True, dest="out_schedule")
    ap.add_argument("--out-record", required=True, dest="out_record")
    ap.add_argument("--front", default=None, help="combined_rule, focus_rule: the front knob")
    ap.add_argument("--raised", default=None, help="combined_rule: the raised knob")
    ap.add_argument("--lowered", default=None, help="combined_rule: the lowered knob, a number or idle")
    ap.add_argument("--catalogue", default=None, help="catalogue: the directory of the CachyOS catalogue")
    ap.add_argument("--responses", default=None, help="llm: the store of answers (JSON lines)")
    ap.add_argument("--model", default=None, help="llm: the model")
    ap.add_argument("--effort", default=None, choices=EFFORTS, help="llm: the effort the model is asked at")
    ap.add_argument("--sample", type=int, default=None, help="llm: the number of the asking, 0 the first")
    ap.add_argument("--schedule-in", default=None, dest="schedule_in", help="llm: the schedule the step before wrote")
    ap.add_argument("--trace", default=None, help="llm: the trace of the run under --schedule-in")
    ap.add_argument("--latency-us", type=int, default=None, dest="latency_us",
                    help="llm: the delay every answer is given, in place of the time it took")
    ap.add_argument("--offline", action="store_true", help="llm: refuse a question the store does not hold")
    args = ap.parse_args(argv)
    llm_options = ("responses", "model", "effort", "sample", "schedule_in", "trace", "latency_us")
    try:
        if args.condition not in CONDITIONS:
            raise DaemonError(f"condition {args.condition!r}: one of {', '.join(CONDITIONS)}")
        with open(args.workload, encoding="utf-8") as f:
            doc = json.load(f)
        if args.condition in LLM:
            for name in ("front", "raised", "lowered", "catalogue"):
                if getattr(args, name) is not None:
                    raise DaemonError(f"--{name} does not belong to condition {args.condition!r}")
            for name in ("responses", "model", "effort", "sample"):
                if getattr(args, name) is None:
                    raise DaemonError(f"condition {args.condition!r} needs --{name}")
            if args.latency_us is not None and args.latency_us < 0:
                raise DaemonError("--latency-us is not negative")
            if (args.schedule_in is None) != (args.trace is None):
                raise DaemonError("--schedule-in and --trace are given together, or neither at the first step")
            previous = ended = None
            if args.schedule_in is not None:
                with open(args.schedule_in, encoding="utf-8") as f:
                    previous = json.load(f)
                ended = read_ends(args.trace, Table(doc))
            llm = {"store": llm_condition.ResponseStore(args.responses, args.offline), "model": args.model,
                   "effort": args.effort, "sample": args.sample, "call": llm_condition.call_anthropic}
            schedule, record = llm_step(doc, args.condition, llm, previous, ended, args.latency_us)
        else:
            for name in llm_options:
                if getattr(args, name) is not None:
                    raise DaemonError(f"--{name.replace('_', '-')} belongs to the two LLM conditions")
            if args.offline:
                raise DaemonError("--offline belongs to the two LLM conditions")
            setting = read_setting(args.condition, args.front, args.raised, args.lowered, args.catalogue)
            schedule, record = one_step(doc, args.condition, setting)
    except (DaemonError, OSError, ValueError, KeyError) as exc:
        print(f"daemon: {exc}", file=sys.stderr)
        return 1
    write(schedule, args.out_schedule)
    write(record, args.out_record)
    return 0


if __name__ == "__main__":
    sys.exit(main())
