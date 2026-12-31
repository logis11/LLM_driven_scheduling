"""The report: per situation and per shape, with no number over shapes (metrics doc §10).

`write(runs_dir, index, out)` reads every file's kept values under a plan's directory and writes:

- `situations.csv` — one row for each work of each file under each condition: its number under the
  Linux default, in its solo run and under the condition, the harm, the amount removed and the share,
  every value as computed; a rule condition at the setting that work did best at; an LLM condition once
  a run; a work that is not scored at the setting each scored work did best at, and as its least and
  greatest over the settings;
- `distributions.csv` — the distribution of a run's responses or of its cycles, reported and not scored;
- `askings.csv` — per work, LLM condition and delay: the least, the median, the greatest and the mean of its askings;
- `comparisons.csv` — each run of an LLM condition against each other condition's value, work by work;
- `dominance.csv` — for each run of an LLM condition and each rule, whether one setting is at least as
  good on every scored work and better on one;
- `shapes.csv`, `by_application.csv`, `by_job.csv` — for a shape and a level, per kind of measure and
  condition: the sum of the harm, the sum of the amount removed and their ratio; the distribution of the
  amount removed over the situations; and in how many runs the LLM was better than each other condition.
  A situation enters a sum at the mean of its askings. A sum is formed within one kind of measure and
  one level, and never over shapes;
- `reading.csv`, `reading_order.csv` and `reading_unlabelled.csv` — what the answers did with each
  labelled work, by label; where a snapshot held work of both kinds, whether every job that can be put
  off stood below every waited-for work; and how many processes with no label the answers moved;
- `record.csv` — what the daemon's record says of each LLM run.

The numbers describe the set the rule composes, every combination once, and no frequency on a desktop.
"""

import json
import pathlib
import statistics
from typing import Dict, List

from . import index as idx
from . import outputs, primitives, scorer
from .runner import LLM, MEASURED

SITUATION_COLUMNS = ("file", "situation", "level", "shape", "front", "work", "kind", "scored", "label", "condition",
                     "basis", "setting", "asking", "delay", "observations", "default", "solo", "harm", "value",
                     "removed", "share")
DISTRIBUTION_COLUMNS = ("file", "work", "measure", "run", "n", "sum", "censored", "p50", "p95", "p99", "max",
                        "cycles", "late", "unfinished")
ASKING_COLUMNS = ("file", "level", "shape", "work", "kind", "condition", "delay", "askings", "least", "median",
                  "greatest", "mean")
COMPARISON_COLUMNS = ("file", "level", "shape", "work", "kind", "condition", "asking", "delay", "against", "value",
                      "other", "outcome")
DOMINANCE_COLUMNS = ("file", "level", "shape", "condition", "asking", "delay", "rule", "matched", "setting")
GROUP_COLUMNS = ("shape", "level", "by", "kind", "condition", "delay", "situations", "harm_zero", "sum_harm",
                 "sum_removed", "ratio", "removed_min", "removed_q1", "removed_median", "removed_q3", "removed_max")
BETTER_COLUMNS = ("shape", "level", "by", "kind", "condition", "delay", "against", "runs", "better", "equal", "worse")
READING_COLUMNS = ("shape", "level", "condition", "label", "side", "answers")
ORDER_COLUMNS = ("shape", "level", "condition", "answers_with_both", "put_off_below_waited")
UNLABELLED_COLUMNS = ("shape", "level", "condition", "answers", "answers_that_moved_one", "processes_moved")
RECORD_COLUMNS = ("file", "condition", "asking", "delay", "steps", "questions", "entries", "unread",
                  "brought_into_range", "left_out", "named_twice", "fell_on_ended", "took_least_us", "took_median_us",
                  "took_greatest_us")


def _delay(d):
    return MEASURED if d == MEASURED else str(d)


def _situation_rows(s) -> List[dict]:
    rows = []
    base = {k: s[k] for k in ("file", "situation", "level", "shape", "front")}
    for key, work in s["works"].items():
        head = {**base, "work": key, "kind": work["kind"], "scored": int(work["scored"]), "label": work["label"],
                "observations": work["observations"], "default": work["default"], "solo": work["solo"],
                "harm": work["harm"]}
        rows.append({**head, "condition": "linux_default", "value": work["default"],
                     "removed": 0 if work["scored"] else None})
        for condition, found in work["conditions"].items():
            if "runs" in found:
                for run in found["runs"].values():
                    rows.append({**head, "condition": condition, "asking": run["asking"], "delay": _delay(run["delay"]),
                                 "value": run["value"], "removed": run.get("removed"), "share": run.get("share")})
            elif "at_best_of" in found:
                for other, at in found["at_best_of"].items():
                    rows.append({**head, "condition": condition, "basis": f"at the best setting of {other}",
                                 "setting": at["setting"], "value": at["value"]})
                rows.append({**head, "condition": condition, "basis": "least over the settings", "value": found["least"]})
                rows.append({**head, "condition": condition, "basis": "greatest over the settings",
                             "value": found["greatest"]})
            else:
                rows.append({**head, "condition": condition, "setting": found.get("setting"),
                             "basis": "the setting this work did best at" if "setting" in found else None,
                             "value": found["value"], "removed": found.get("removed"), "share": found.get("share")})
    return rows


def _distribution_rows(measures) -> List[dict]:
    rows = []

    def add(work, run, values):
        for name in ("input_latency", "app_latency"):
            if name in values:
                rows.append({"file": measures["file"], "work": work, "measure": name, "run": run, **values[name]})
        if "cycles" in values:
            c = values["cycles"]
            rows.append({"file": measures["file"], "work": work, "measure": "cycle", "run": run, **c["took"],
                         "cycles": c["cycles"], "late": c["late"], "unfinished": c["unfinished"]})

    for work, solo in measures["solo"].items():
        add(work, f"solo/{work}", solo["values"])
    for run_id, run in measures["runs"].items():
        for work, values in run.get("works", {}).items():
            add(work, run_id, values)
    return rows


def _quartiles(values):
    ordered = sorted(values)
    return (ordered[0], primitives.percentile(ordered, 25), primitives.percentile(ordered, 50),
            primitives.percentile(ordered, 75), ordered[-1])


def _groups(scores, by) -> tuple:
    """The sums of a shape and a level, per kind of measure and condition, broken down by `by` — a
    function from a file's score and a work key to the keys it is counted under."""
    sums: Dict[tuple, dict] = {}
    better: Dict[tuple, dict] = {}
    for s in scores:
        for key, work in s["works"].items():
            if not work["scored"]:
                continue
            for group in by(s, key):
                for condition, found in work["conditions"].items():
                    entries = {}
                    if "runs" in found:             # a situation enters at the mean of its askings, delay by delay
                        for run in found["runs"].values():
                            entries.setdefault(_delay(run["delay"]), []).append(run)
                    else:
                        entries[""] = [found]
                    for delay, runs in entries.items():
                        cell = sums.setdefault((s["shape"], s["level"], group, work["kind"], condition, delay),
                                               {"harm": [], "removed": []})
                        cell["harm"].append(work["harm"])
                        cell["removed"].append(statistics.fmean(r["removed"] for r in runs))
                        for run in runs:
                            for against, outcome in run.get("against", {}).items():
                                tally = better.setdefault((s["shape"], s["level"], group, work["kind"], condition, delay,
                                                           against), {"better": 0, "equal": 0, "worse": 0})
                                tally[outcome] += 1
    group_rows = []
    for (shape, level, group, kind, condition, delay), cell in sorted(sums.items()):
        harm, removed = sum(cell["harm"]), sum(cell["removed"])
        low, q1, median, q3, high = _quartiles(cell["removed"])
        group_rows.append({"shape": shape, "level": level, "by": group, "kind": kind, "condition": condition,
                           "delay": delay, "situations": len(cell["harm"]),
                           "harm_zero": sum(1 for h in cell["harm"] if h == 0), "sum_harm": harm, "sum_removed": removed,
                           "ratio": None if harm == 0 else removed / harm, "removed_min": low, "removed_q1": q1,
                           "removed_median": median, "removed_q3": q3, "removed_max": high})
    better_rows = [{"shape": shape, "level": level, "by": group, "kind": kind, "condition": condition, "delay": delay,
                    "against": against, "runs": sum(t.values()), **t}
                   for (shape, level, group, kind, condition, delay, against), t in sorted(better.items())]
    return group_rows, better_rows


def _reading_rows(index, all_measures) -> tuple:
    sides: Dict[tuple, int] = {}
    order: Dict[tuple, list] = {}
    unlabelled: Dict[tuple, list] = {}
    for measures in all_measures:
        record = index[measures["file"]]
        labels = {w.key: (w.label or "the application in front") for w in record.works}
        for run in measures["runs"].values():
            # the answers of an asking are the same at either delay wherever the snapshots are: counted at the time taken
            if run["condition"] not in LLM or run.get("delay") != MEASURED:
                continue
            for answer in run["reading"]:
                moved = unlabelled.setdefault((record.shape, record.level, run["condition"]), [0, 0, 0])
                moved[0] += 1
                moved[1] += int(answer["moved_unlabelled"] > 0)
                moved[2] += answer["moved_unlabelled"]
                for work, side in answer["works"].items():
                    key = (record.shape, record.level, run["condition"], labels[work], side)
                    sides[key] = sides.get(key, 0) + 1
                if "put_off_below_waited" in answer:
                    cell = order.setdefault((record.shape, record.level, run["condition"]), [0, 0])
                    cell[0] += 1
                    cell[1] += int(answer["put_off_below_waited"])
    side_rows = [dict(zip(READING_COLUMNS, (*k, n))) for k, n in sorted(sides.items())]
    order_rows = [dict(zip(ORDER_COLUMNS, (*k, *v))) for k, v in sorted(order.items())]
    unlabelled_rows = [dict(zip(UNLABELLED_COLUMNS, (*k, *v))) for k, v in sorted(unlabelled.items())]
    return side_rows, order_rows, unlabelled_rows


def _record_rows(measures) -> List[dict]:
    rows = []
    for run in measures["runs"].values():
        if run["condition"] not in LLM:
            continue
        rec, took = run["record"], run["record"].get("took_us", {})
        faults = rec["faults"]
        rows.append({"file": measures["file"], "condition": run["condition"], "asking": run["asking"],
                     "delay": _delay(run["delay"]), "steps": run["steps"], "questions": rec["questions"],
                     "entries": rec["entries"], "unread": rec["unread"],
                     "brought_into_range": faults.get("brought into range", 0),
                     "left_out": faults.get("not in the snapshot", 0) + faults.get("not an integer", 0),
                     "named_twice": faults.get("named twice", 0), "fell_on_ended": run["applied"]["ignored"],
                     "took_least_us": took.get("least"), "took_median_us": took.get("median"),
                     "took_greatest_us": took.get("greatest")})
    return rows


def load(runs_dir) -> List[dict]:
    return [json.loads(p.read_text()) for p in sorted(pathlib.Path(runs_dir).glob("*/measures.json"))]


def write(runs_dir, out, index_path=idx.INDEX) -> Dict[str, int]:
    """Write the report's tables into `out`: {table: its rows}."""
    index = idx.load(index_path)
    all_measures = load(runs_dir)
    scores = [scorer.score(index[m["file"]], m) for m in all_measures]
    out = pathlib.Path(out)
    out.mkdir(parents=True, exist_ok=True)
    tables = {}

    def table(name, columns, rows):
        outputs.write_csv(rows, columns, out / f"{name}.csv")
        tables[name] = len(rows)

    table("situations", SITUATION_COLUMNS, [r for s in scores for r in _situation_rows(s)])
    table("distributions", DISTRIBUTION_COLUMNS, [r for m in all_measures for r in _distribution_rows(m)])
    comparisons, dominance, askings = [], [], []
    for s in scores:
        for key, work in s["works"].items():
            for condition in LLM:
                by_delay: Dict[str, list] = {}
                for run in work["conditions"].get(condition, {}).get("runs", {}).values():
                    by_delay.setdefault(_delay(run["delay"]), []).append(run["value"])
                for delay, values in by_delay.items():
                    ordered = sorted(values)
                    askings.append({"file": s["file"], "level": s["level"], "shape": s["shape"], "work": key,
                                    "kind": work["kind"], "condition": condition, "delay": delay, "askings": len(ordered),
                                    "least": ordered[0], "median": statistics.median(ordered), "greatest": ordered[-1],
                                    "mean": statistics.fmean(ordered)})
                for run in work["conditions"].get(condition, {}).get("runs", {}).values():
                    for against, outcome in run.get("against", {}).items():
                        other = work["default"] if against == "linux_default" else work["conditions"][against]["value"]
                        comparisons.append({"file": s["file"], "level": s["level"], "shape": s["shape"], "work": key,
                                            "kind": work["kind"], "condition": condition, "asking": run["asking"],
                                            "delay": _delay(run["delay"]), "against": against, "value": run["value"],
                                            "other": other, "outcome": outcome})
        for run_id, found in s["dominance"].items():
            condition, asking, delay = run_id.split("/")
            for rule, setting in found.items():
                dominance.append({"file": s["file"], "level": s["level"], "shape": s["shape"], "condition": condition,
                                  "asking": asking.split("=")[1], "delay": delay.split("=")[1], "rule": rule,
                                  "matched": int(setting is not None), "setting": setting})
    table("askings", ASKING_COLUMNS, askings)
    table("comparisons", COMPARISON_COLUMNS, comparisons)
    table("dominance", DOMINANCE_COLUMNS, dominance)
    for name, by in (("shapes", lambda s, key: [""]),
                     ("by_application", lambda s, key: [s["front"] or "none in front"]),
                     ("by_job", lambda s, key: s["jobs"] or ["no job"])):
        groups, better = _groups(scores, by)
        table(name, GROUP_COLUMNS, groups)
        table(f"{name}_better", BETTER_COLUMNS, better)
    sides, order, unlabelled = _reading_rows(index, all_measures)
    table("reading", READING_COLUMNS, sides)
    table("reading_order", ORDER_COLUMNS, order)
    table("reading_unlabelled", UNLABELLED_COLUMNS, unlabelled)
    table("record", RECORD_COLUMNS, [r for m in all_measures for r in _record_rows(m)])
    return tables
