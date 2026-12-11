"""Mock daemon — faithful for `fixed`, `oracle`, `oracle_attribute_flipped` and
`random` (Phase 8 spec, decision 11; 8.5 spec, decisions 13–16; 13.5 spec,
decision 7).

`projection` extracts the visible projection (data-contracts §4, contract 3b)
from a canonical workload, each task with its `declared_class` and its focus
intervals; `snapshots` walks its pinned events under the six telemetry rules of
§5 — the sixth (9.17) makes a focus change a set change and lets the shape
shown hide the holder; `run` answers every snapshot through the driver table
and returns a contract-valid config schedule (§7) and recognition log (§8).
It emits `unmodified` only — no validator, no clamping, no `held`, no LLM
path. `oracle_attribute_flipped` answers the oracle's mode with its
`background_wanted` negated (13.5, decisions 1 and 2). Where the oracle's answer is undefined (an `ambiguous` segment, the
terminal snapshot, any row the table cannot serve) the query carries a null
proposal and `fallback`, and the schedule entry repeats the boot default.
"""

import json
import random
from collections import Counter, defaultdict

from harness.drivertable import compose_row

CONDITIONS = ("fixed", "oracle", "oracle_attribute_flipped", "random")
DRAWING = ("random",)                   # the conditions that take a seed
TELEMETRY = ("focus", "names")          # the telemetry shapes (§5, rule 6; 9.17): the multiset with the focus
                                        # holder, or the multiset alone


class MockDaemonError(ValueError):
    """A refused invocation: a condition the mock does not implement, a seed
    where none belongs or none where one does, an unusable input."""


def workload_id(doc) -> str:
    meta = doc.get("meta") or {}
    return meta.get("id") or doc.get("workload_id") or ""


# ------------------------------------------------------ the visible projection

def projection(doc) -> dict:
    """One entry per canonical task instance, never folded, each with its
    `declared_class` (§4, contract 3b, 2026-10-09) and, when the focus track
    names it, its pinned focus intervals (2026-10-11, 9.17); a spawn table's
    children folded by name and class under their parent. A replayed
    application is one entry per listed process with pinned times and none for
    its thread tasks (13.3, changelog D9), a child process folded by name and
    class under its parent entry (D41); a focus interval names a task or a
    process."""
    focus = defaultdict(list)
    for win in doc.get("focus") or []:
        held = ("process", win["process"]) if "process" in win else ("task", win["task"])
        focus[held].append({"t_start": int(win["t_start"]), "t_end": int(win["t_end"])})
    tasks = []
    listed = doc.get("processes") or []
    under = defaultdict(Counter)   # 13.3 D41: a child process, counted by name and class under its parent entry
    for p in listed:
        if p.get("parent") is not None:
            under[p["parent"]][(p["name"], p["declared_class"])] += 1
    for p in listed:
        if p.get("parent") is not None:
            continue
        entry = {"name": p["name"], "declared_class": p["declared_class"], "t_arrive": int(p["t_arrive"])}
        if p.get("t_depart") is not None:
            entry["t_depart"] = int(p["t_depart"])
        if ("process", p["id"]) in focus:
            entry["focus"] = sorted(focus[("process", p["id"])], key=lambda w: w["t_start"])
        if under[p["id"]]:
            entry["children"] = [{"name": n, "declared_class": k, "count": c}
                                 for (n, k), c in sorted(under[p["id"]].items())]
        tasks.append(entry)
    for ev in doc.get("events", []):
        if ev.get("op") != "arrive" or ev.get("process") is not None:
            continue
        task = {"name": ev["name"], "declared_class": ev["declared_class"], "t_arrive": int(ev["t"])}
        if ev.get("depart") is not None:
            task["t_depart"] = int(ev["depart"])
        if ("task", ev["id"]) in focus:
            task["focus"] = sorted(focus[("task", ev["id"])], key=lambda w: w["t_start"])
        if ev.get("spawn_table"):
            counts = Counter((child["name"], child["declared_class"]) for child in ev["spawn_table"])
            task["children"] = [{"name": n, "declared_class": k, "count": c}
                                for (n, k), c in sorted(counts.items())]
        tasks.append(task)
    return {"workload_id": workload_id(doc), "tasks": tasks}


# ------------------------------------------------------------- telemetry (§5)

def snapshots(proj, telemetry="focus") -> list:
    """The telemetry snapshots: the set after every pinned instant at which it
    changed. Rule 1: counts matter. Rule 2: all events at one instant give one
    snapshot. Rule 3: sorted by name. Rule 4: the final instant is emitted like
    any other. Rule 5: nothing else emits. Rule 6 (9.17): the set is the
    name→count multiset together with the focus holder's name — `None` when no
    window holds it — so a focus move is a set change; a move between two
    instances of one name changes nothing. The shape shown, `telemetry`, is
    `focus` (the holder beside the multiset) or `names` (the multiset alone):
    the query points are the same under both, and under `names` a focus-only
    change repeats the previous snapshot byte for byte. Children enter with
    their parent and never leave (8.5 spec, decision 16)."""
    if telemetry not in TELEMETRY:
        raise MockDaemonError(f"telemetry shape {telemetry!r}: one of {', '.join(TELEMETRY)}")
    deltas = defaultdict(Counter)
    gains, losses = defaultdict(list), defaultdict(list)
    for task in proj["tasks"]:
        deltas[task["t_arrive"]][task["name"]] += 1
        for child in task.get("children", []):
            deltas[task["t_arrive"]][child["name"]] += child["count"]
        if "t_depart" in task:
            deltas[task["t_depart"]][task["name"]] -= 1
        for win in task.get("focus", []):
            gains[win["t_start"]].append(task["name"])
            losses[win["t_end"]].append(task["name"])
    live, holder = Counter(), None
    out = []
    for t in sorted(set(deltas) | set(gains) | set(losses)):
        before = (dict(live), holder)
        live.update(deltas.get(t, {}))
        live = Counter({n: c for n, c in live.items() if c > 0})
        if losses.get(t):                 # the intervals never overlap: an end at t precedes a start at t
            holder = None
        if gains.get(t):
            holder = gains[t][0]
        if (dict(live), holder) != before:
            snap = {"t_us": t, "processes": [{"name": n, "count": c} for n, c in sorted(live.items())]}
            if telemetry == "focus":
                snap["focus"] = holder
            out.append(snap)
    return out


# ----------------------------------------------------------------- the run

def _covering(segments, t):
    return next((s for s in segments if int(s["t_start"]) <= t < int(s["t_end"])), None)


def _config(row) -> dict:
    """The row's default entry as the simulator receives it — the harness's
    own composition, pinned to the daemon's by test."""
    return json.loads(compose_row(row))


def run(doc, condition, table, boot, seed=None, telemetry="focus"):
    """(config schedule, recognition log) for one workload under one condition
    and one telemetry shape. `table` is a harness `DriverTable`, `boot` the
    boot-default configuration."""
    if telemetry not in TELEMETRY:
        raise MockDaemonError(f"telemetry shape {telemetry!r}: one of {', '.join(TELEMETRY)}")
    if condition not in CONDITIONS:
        raise MockDaemonError(f"condition {condition!r}: the mock daemon implements "
                              f"{', '.join(CONDITIONS)} only")
    if condition in DRAWING and seed is None:
        raise MockDaemonError(f"condition {condition!r} draws and needs a seed")
    if condition not in DRAWING and seed is not None:
        raise MockDaemonError(f"condition {condition!r} does not draw; no seed belongs")
    wid = workload_id(doc)
    schedule = {"workload_id": wid, "condition": condition,
                "schedule": [{"t_us": 0, "config": boot, "provenance": "fallback"}]}
    log = {"workload_id": wid, "condition": condition, "seed": seed, "telemetry": telemetry, "queries": []}
    if condition == "fixed":
        return schedule, log

    segments = doc.get("ground_truth") or []
    ordered = sorted(table.rows)
    rng = random.Random(seed)
    for snap in snapshots(projection(doc), telemetry):
        t = snap["t_us"]
        if condition in ("oracle", "oracle_attribute_flipped"):
            seg = _covering(segments, t)
            attrs = (seg or {}).get("attributes") or {}
            wanted = (bool(attrs["background_wanted"]) != (condition == "oracle_attribute_flipped")
                      if seg is not None and "background_wanted" in attrs else None)
            row = table.row(seg["mode"], wanted) if wanted is not None else None
            source = {"segment": seg}
            system = None if row is None else {"mode": seg["mode"], "background_wanted": wanted}
        else:
            draw = rng.randrange(len(ordered))
            mode, wanted = ordered[draw]
            row = table.rows[(mode, wanted)]
            source = {"draw": draw, "row": {"mode": mode, "background_wanted": wanted}}
            system = {"mode": mode, "background_wanted": wanted}
        if row is None:
            proposal, validation, config = None, "fallback", boot
        else:
            proposal, validation, config = {"system": system}, "unmodified", _config(row)
        log["queries"].append({"t_set_change": t, "telemetry": snap, "proposal": proposal,
                               "validation": validation, "latency_us": 0, "source": source})
        schedule["schedule"].append({"t_us": t, "config": config, "provenance": validation})
    return schedule, log


def write(obj, path):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(obj, f, indent=1)
        f.write("\n")
