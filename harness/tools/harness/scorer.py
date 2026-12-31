"""The share of the harm removed, and the comparison with the rules, for one file (metrics doc §7).

`score(record, measures)` reads the values the runner kept of a file's runs and gives, for each work:

- its number under the Linux default, in its solo run and under each condition, each in its own unit;
- the **harm**, the Linux default's number less the solo run's; the amount a condition **removed**, the
  Linux default's less the condition's; and the **share**, the one over the other, as computed —
  below zero and above one alike — and not formed where the harm is exactly zero;
- for a rule condition with settings, the value at the setting at which that work's number is lowest;
- for each run of an LLM condition, whether it was better than, equal to or worse than each other
  condition's value;

and for each run of an LLM condition, whether any one setting of a rule is at least as good on every
scored work and better on one. A work that is not scored has its number under a rule condition at the
setting each scored work did best at, and as its least and greatest over the settings.

No value is cut, floored or left out here, and nothing is summed over files: that is the report's.
"""

from typing import Dict, List, Optional

from . import primitives
from .runner import LLM

RULES_WITH_SETTINGS = ("focus_rule", "combined_rule")


class ScoreError(ValueError):
    """The kept values of a file cannot be scored."""


def resolve(runs, run_id) -> dict:
    """A run's values: its own, or those of the run whose schedule held the same entries."""
    run = runs[run_id]
    return runs[run["same_as"]] if "same_as" in run else run


def _share(harm, removed) -> Optional[float]:
    return None if harm is None or harm == 0 else removed / harm


def _outcome(value, other) -> str:
    return "better" if value < other else "worse" if value > other else "equal"


def _setting(run_id) -> str:
    return run_id.split("/", 1)[1] if "/" in run_id else ""


def score(record, measures) -> dict:
    runs = measures["runs"]
    if "linux_default" not in runs:
        raise ScoreError(f"{record.id}: no run under the Linux default, which every share is formed against")
    by_condition: Dict[str, List[str]] = {}
    for run_id, run in runs.items():
        by_condition.setdefault(run["condition"], []).append(run_id)

    def number(work, run_id):
        return primitives.number(work, resolve(runs, run_id)["works"][work.key])

    scored = record.scored()
    for work in record.works:       # the same observations under every run: the sums are of the same inputs
        counts = {primitives.count(work, resolve(runs, r)["works"][work.key]) for r in runs}
        if len(counts) != 1:
            raise ScoreError(f"{record.id}: {work.key} has {sorted(counts)} observations under different runs; "
                             "a share is formed over the same observations")

    best = {}                       # (rule condition, scored work key) → the run at which the work did best
    for condition in RULES_WITH_SETTINGS:
        for work in scored:
            if condition in by_condition:
                best[condition, work.key] = min(by_condition[condition], key=lambda r: (number(work, r), r))

    works = {}
    for work in record.works:
        default = number(work, "linux_default")
        solo = None
        if work.scored:
            if work.key not in measures["solo"]:
                raise ScoreError(f"{record.id}: no solo run of {work.key}")
            solo_values = measures["solo"][work.key]["values"]
            if primitives.count(work, solo_values) != primitives.count(work, runs["linux_default"]["works"][work.key]):
                raise ScoreError(f"{record.id}: {work.key}'s solo run holds another number of observations than the file's")
            solo = primitives.number(work, solo_values)
        harm = None if solo is None else default - solo

        def entry(value, **more):
            out = {"value": value}
            if work.scored:
                out.update(removed=default - value, share=_share(harm, default - value))
            out.update(more)
            return out

        conditions = {}
        for condition, ids in by_condition.items():
            if condition == "linux_default":
                continue
            if condition in RULES_WITH_SETTINGS:
                if work.scored:
                    run_id = best[condition, work.key]
                    conditions[condition] = entry(number(work, run_id), setting=_setting(run_id))
                else:
                    values = [number(work, r) for r in ids]
                    conditions[condition] = {
                        "least": min(values), "greatest": max(values),
                        "at_best_of": {w.key: {"value": number(work, best[condition, w.key]),
                                               "setting": _setting(best[condition, w.key])} for w in scored}}
            elif condition in LLM:
                conditions[condition] = {"runs": {_setting(r): entry(number(work, r), asking=runs[r]["asking"],
                                                                     delay=runs[r]["delay"]) for r in ids}}
            else:
                conditions[condition] = entry(number(work, ids[0]))
        if work.scored:             # each run of an LLM condition against every other condition's value
            for condition in LLM:
                for run in conditions.get(condition, {}).get("runs", {}).values():
                    run["against"] = {"linux_default": _outcome(run["value"], default)}
                    for other, found in conditions.items():
                        if other not in LLM:
                            run["against"][other] = _outcome(run["value"], found["value"])
        works[work.key] = {"kind": work.kind, "what": work.what, "scored": work.scored, "label": work.label,
                           "default": default, "solo": solo, "harm": harm, "conditions": conditions,
                           "observations": primitives.count(work, runs["linux_default"]["works"][work.key])}

    dominance = {}                  # an LLM run → a rule condition → the setting that is as good everywhere and better somewhere
    for condition in LLM:
        for run_id in by_condition.get(condition, []):
            if not scored:
                continue
            mine = {w.key: number(w, run_id) for w in scored}
            found = {}
            for rule in RULES_WITH_SETTINGS:
                if rule not in by_condition:
                    continue
                found[rule] = None
                for other in by_condition[rule]:
                    theirs = {w.key: number(w, other) for w in scored}
                    if all(theirs[k] <= mine[k] for k in mine) and any(theirs[k] < mine[k] for k in mine):
                        found[rule] = _setting(other)
                        break
            dominance[run_id] = found
    return {"file": record.id, "situation": record.situation, "level": record.level, "shape": record.shape,
            "front": record.front["application"] if record.front else None,
            "jobs": ["+".join(j) for j in record.jobs], "works": works, "dominance": dominance}
