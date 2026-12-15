#!/usr/bin/env python3
"""The recognition daemon — branch `exp/cfs-weights`: the recognizer weighs processes.

    daemon.py --workload WORKLOAD.json
              --condition fixed|random|focus|llm|oracle
              --telemetry focus|names
              --boot-default BOOT.json
              --out-schedule SCHEDULE.json --out-log LOG.json
              [--seed N]                       # random only
              [--responses CACHE.jsonl]        # llm only: the record/replay store
              [--model ID] [--effort LEVEL]    # llm only
              [--offline]                      # llm only: a cache miss is an error, never a call
              [--oracle WEIGHTS.json]          # oracle only: the searched weights (harness/tools/weight_oracle.py)
              [--context-switch-us N]          # written into the schedule for the simulator

On `main` the recognizer named a (mode, background_wanted) pair and a driver table turned it into an
algorithm, params and a batch-class cap. On this branch there is no table and no batch class: the
scheduler is CFS throughout, and what the recognizer says at each query point is how much each
running process matters — a weight per process name on the cgroup v2 `cpu.weight` scale (1–10000,
100 the default, nice 0). CFS shares the lane in proportion to those weights. Only the weights
change from one schedule entry to the next; the algorithm and its params are the boot default's.

The pipeline is the one the daemon guide draws, the driver table taken out:

    workload --> visible projection --> telemetry snapshots --> recognizer (weights)
             --> validator (names, range) --> config (boot CFS + weights)
             --> config schedule + recognition log

Conditions:

| condition | what it proposes at each query point |
|---|---|
| `fixed`  | nothing: the boot default alone, every task at 100 — the control |
| `random` | a seeded draw per name: a nice value uniform in [-20, 19], converted as cgroup v2 does |
| `focus`  | the focus holder's name at FOCUS_WEIGHT, the rest at 100 — the foreground boost shipping desktops use; nothing under `--telemetry names` |
| `llm`    | Claude reads the snapshot and answers a weight per name (structured output) |
| `oracle` | the weights a search found best for this file (`harness/tools/weight_oracle.py`): at each query point, a weight per running name — the recognizer's own action space — chosen to maximise the file's scoring terms against `fixed`. It reads the searched file, never the ground truth |

`llm` keeps every answer in a record/replay store (`--responses`, JSON lines keyed by the SHA-256 of
the model, effort and prompt), so a rerun reads the store and is byte-identical without the network;
`--offline` refuses a miss. Entries are stamped at their query point (`latency_us` 0, as on `main`):
the model's real latency is logged, not simulated.

Every required flag must be given, nothing goes to standard output, and exit 0 means both files were
written (`docs/data-contracts.md` §11).
"""

import argparse
import hashlib
import json
import os
import pathlib
import random
import sys
import time
from collections import Counter, defaultdict

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent / "tools"))

from schedconfig.config_schema import (WEIGHT_DEFAULT, WEIGHT_RANGE, check_params,  # noqa: E402
                                       check_weights, nice_to_cpu_weight)

CONDITIONS = ("fixed", "random", "focus", "llm", "oracle")
DRAWING = ("random",)                   # the conditions that take a seed
TELEMETRY = ("focus", "names")          # the shapes of §5 rule 6
FOCUS_WEIGHT = nice_to_cpu_weight(-10)  # 932: Windows-style foreground boost, as a nice -10
DEFAULT_MODEL = "claude-opus-5-5"
# the models with a server-side refusal fallback; the rest are called without one
FALLBACK_MODELS = ("claude-fable-5-2", "claude-fable-5-1", "claude-opus-5-5", "claude-opus-5", "claude-sonnet-5-5")
EFFORTS = ("low", "medium", "high", "xhigh", "max")


class DaemonError(ValueError):
    """A refused invocation or an unusable input: the caller exits non-zero."""


# ----------------------------------------------------- the visible projection

def projection(doc) -> dict:
    """The visible projection (`docs/data-contracts.md` §4, "The two derived
    views"): one entry per canonical task, each with the name the recognizer
    sees, its declared class and its pinned lifetime times, plus the focus
    intervals the focus track gives it. A spawn table's children are folded by
    name and class under their parent — they enter telemetry with the parent and
    never leave. `ground_truth` is not read here, and on this branch no
    condition reads it.

    A replayed application (13.3, changelog D9) is its listed processes: one
    entry per `processes` entry with pinned times, a process none of whose
    threads runs among them, and none for its thread tasks — the threads are
    scheduled, the processes are what a recognizer sees. A process the
    program's progress starts (D41) is a child: folded by name and class under
    the entry it names as its parent, as a spawn table's children are. A focus
    interval names a task or a process.
    """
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
        task = {"name": ev["name"], "declared_class": ev["declared_class"],
                "t_arrive": int(ev["t"])}
        if ev.get("depart") is not None:
            task["t_depart"] = int(ev["depart"])
        if ("task", ev["id"]) in focus:
            task["focus"] = sorted(focus[("task", ev["id"])], key=lambda w: w["t_start"])
        if ev.get("spawn_table"):
            counts = Counter((c["name"], c["declared_class"]) for c in ev["spawn_table"])
            task["children"] = [{"name": n, "declared_class": k, "count": c}
                                for (n, k), c in sorted(counts.items())]
        tasks.append(task)
    return {"workload_id": workload_id(doc), "tasks": tasks}


def workload_id(doc) -> str:
    return (doc.get("meta") or {}).get("id") or doc.get("workload_id") or ""


# ------------------------------------------------------------- telemetry (§5)

def snapshots(proj, telemetry="focus") -> list:
    """The telemetry snapshots, one per pinned instant at which the set changed,
    under the six rules of `docs/data-contracts.md` §5:

    1. the set is the name->count multiset, so a count-only change is a change;
    2. every pinned event at one instant is applied first and yields one snapshot;
    3. `processes` is sorted by name, so reruns are byte-identical;
    4. the snapshot at the final instant is emitted like any other — the
       projection carries no duration and the daemon cannot know it is the end;
    5. nothing else emits: no timers, no periodic re-asks;
    6. the set also holds the focus holder, so a focus change is a set change,
       while a move between two instances of one name changes nothing.

    `telemetry` is the shape shown to the recognizer, `focus` (the holder beside
    the multiset) or `names` (the multiset alone). The query points are the same
    under both, because they are defined on the full set; under `names` a
    focus-only change repeats the previous snapshot byte for byte.
    """
    if telemetry not in TELEMETRY:
        raise DaemonError(f"telemetry shape {telemetry!r}: one of {', '.join(TELEMETRY)}")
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
        if losses.get(t):          # the intervals never overlap: an end at t precedes a start at t
            holder = None
        if gains.get(t):
            holder = gains[t][0]
        if (dict(live), holder) == before:
            continue
        snap = {"t_us": t, "processes": [{"name": n, "count": c} for n, c in sorted(live.items())]}
        if telemetry == "focus":
            snap["focus"] = holder
        out.append(snap)
    return out


# --------------------------------------------------------- the recognizer seat
#
# A recognizer is a function (snapshot, ctx) -> (proposal, source): `proposal` is {"weights": {name:
# number}} or None (nothing to say: the entry falls back to the boot default), `source` what the log
# keeps of how it was reached.

def snapshot_names(snap):
    return [p["name"] for p in snap["processes"]]


def recognize_fixed(_snap, _ctx):
    """`fixed` consults no recognizer: `run` returns its one-entry schedule before the walk."""
    return None, None


def recognize_random(snap, ctx):
    """A nice value per name, uniform over [-20, 19], from the seed alone — the floor a recognizer
    has to beat. Names are drawn in the snapshot's sorted order, so a seed gives one sequence."""
    draws = {n: ctx["rng"].randint(-20, 19) for n in snapshot_names(snap)}
    return {"weights": {n: nice_to_cpu_weight(v) for n, v in draws.items()}}, {"nice": draws}


def recognize_focus(snap, _ctx):
    """The focus holder at FOCUS_WEIGHT, the rest at the default: what a desktop's foreground boost
    does without any reading of the workload. Under `names` telemetry there is no holder to see."""
    holder = snap.get("focus")
    if holder is None:
        return None, {"focus": None}
    return {"weights": {n: (FOCUS_WEIGHT if n == holder else WEIGHT_DEFAULT)
                        for n in snapshot_names(snap)}}, {"focus": holder}


# ----------------------------------------------------------------- the LLM

SYSTEM_PROMPT = f"""You configure the CPU scheduler of a personal computer. It runs Linux's CFS: every \
process has a weight, and when several want the CPU at once each receives CPU time in proportion to \
its weight. A process that is not asking for CPU loses nothing to the others; weights matter only \
under contention.

You are shown the processes running right now — their names, how many instances of each, and, when \
known, which one holds the user's focus. First work out what the machine is being used for. Then \
give every listed process name a weight on the cgroup cpu.weight scale: an integer from \
{WEIGHT_RANGE[0]} to {WEIGHT_RANGE[1]}, where {WEIGHT_DEFAULT} is the default (nice 0).

- Raise the processes whose delay the user would notice: what they interact with, what plays \
audio or video, what renders frames, and background work the user is actively waiting on.
- Lower the background work the user is not waiting on, so it yields under contention.
- Leave system services and anything you cannot place at {WEIGHT_DEFAULT}.
- A ratio is what matters: 1000 against 100 gives ten times the CPU under contention.

Answer with every listed name exactly as written, once each, and a one-sentence reading of what the \
machine is doing."""

RESPONSE_SCHEMA = {
    "type": "object",
    "properties": {
        "reading": {"type": "string"},
        "weights": {"type": "array", "items": {
            "type": "object",
            "properties": {"name": {"type": "string"}, "weight": {"type": "integer"}},
            "required": ["name", "weight"], "additionalProperties": False}},
    },
    "required": ["reading", "weights"],
    "additionalProperties": False,
}


def llm_prompt(snap):
    """The user turn: the snapshot as the recognizer sees it, one line per name, sorted (§5 rule 3)."""
    lines = [f"- {p['name']}" + (f" (x{p['count']})" if p["count"] > 1 else "") for p in snap["processes"]]
    focus = ("Focus: " + (snap["focus"] or "none")) if "focus" in snap else "Focus: not shown"
    return "Running processes:\n" + "\n".join(lines) + "\n" + focus


class ResponseStore:
    """The record/replay store: one JSON line per answer, keyed by the SHA-256 of what was asked.
    A hit is read back verbatim, so a rerun needs no network and gives the same bytes."""

    def __init__(self, path, offline):
        self.path, self.offline, self.rows = path, offline, {}
        if path and os.path.exists(path):
            with open(path, encoding="utf-8") as f:
                for line in f:
                    if line.strip():
                        row = json.loads(line)
                        self.rows[row["key"]] = row

    @staticmethod
    def key(model, effort, prompt):
        return hashlib.sha256(json.dumps([model, effort, SYSTEM_PROMPT, prompt]).encode()).hexdigest()

    def get(self, key):
        return self.rows.get(key)

    def put(self, row):
        self.rows[row["key"]] = row
        if self.path:
            with open(self.path, "a", encoding="utf-8") as f:
                f.write(json.dumps(row, sort_keys=True) + "\n")


def call_claude(model, effort, prompt):
    """One structured-output request. Returns (answer dict or None, the stop reason, usage, ms).
    Refusals fall back server-side (`fallbacks: "default"`) on the models that have it; a final refusal
    or a cut-off answer returns None, and the entry falls back to the boot default."""
    try:
        import anthropic
    except ImportError as exc:                                   # pragma: no cover
        raise DaemonError("the llm condition needs the anthropic SDK "
                          "(pip install -r tools/requirements.txt)") from exc
    client = anthropic.Anthropic()
    t0 = time.monotonic()
    request = dict(model=model, max_tokens=16000, system=SYSTEM_PROMPT,
                   output_config={"effort": effort, "format": {"type": "json_schema", "schema": RESPONSE_SCHEMA}},
                   messages=[{"role": "user", "content": prompt}])
    try:
        if model in FALLBACK_MODELS:      # server-side refusal fallback where the model has one
            response = client.beta.messages.create(betas=["server-side-fallback-2026-07-01"],
                                                   fallbacks="default", **request)
        else:                             # Claude Haiku 5.5 has none: a refusal falls back to the boot default
            response = client.messages.create(**request)
    except anthropic.APIConnectionError as exc:
        raise DaemonError(f"llm: cannot reach the API: {exc}") from exc
    except anthropic.APIStatusError as exc:
        raise DaemonError(f"llm: the API answered {exc.status_code}: {exc.message}") from exc
    ms = int((time.monotonic() - t0) * 1000)
    usage = {"input_tokens": response.usage.input_tokens, "output_tokens": response.usage.output_tokens}
    if response.stop_reason != "end_turn":
        return None, response.stop_reason, usage, ms
    text = next((b.text for b in response.content if b.type == "text"), None)
    try:
        return json.loads(text), response.stop_reason, usage, ms
    except (TypeError, json.JSONDecodeError):
        return None, "unparsable", usage, ms


def recognize_llm(snap, ctx):
    if not snap["processes"]:                  # nothing running: nothing to weigh, nothing to ask
        return {"weights": {}}, {"skipped": "no process running"}
    prompt = llm_prompt(snap)
    store, model, effort = ctx["store"], ctx["model"], ctx["effort"]
    key = ResponseStore.key(model, effort, prompt)
    row = store.get(key)
    hit = row is not None
    if not hit:
        if store.offline:
            raise DaemonError(f"--offline and no stored answer for the snapshot at t={snap['t_us']}")
        answer, stop, usage, ms = ctx["call"](model, effort, prompt)
        row = {"key": key, "model": model, "effort": effort, "prompt": prompt,
               "answer": answer, "stop_reason": stop, "usage": usage, "latency_ms": ms}
        store.put(row)
    source = {"model": model, "effort": effort, "cache_hit": hit, "key": key,
              "stop_reason": row["stop_reason"], "latency_ms": row["latency_ms"],
              "reading": (row["answer"] or {}).get("reading")}
    if row["answer"] is None:
        return None, source
    weights = {}
    for item in row["answer"].get("weights") or []:
        weights[item.get("name")] = item.get("weight")   # a repeated name: the last answer stands
    return {"weights": weights}, source


def recognize_oracle(snap, ctx):
    """The searched weights for this query point. The search ran on this file's own snapshots, so a query
    point it has no entry for is a mismatch — another file, or a projection that has changed since."""
    by_t = ctx["oracle"]
    if snap["t_us"] not in by_t:
        raise DaemonError(f"the oracle file has no entry at the query point t={snap['t_us']}")
    return {"weights": dict(by_t[snap["t_us"]])}, {"oracle": "searched"}


def read_oracle(path, wid):
    """{t_us: weights} from a weight_oracle.py output, checked to be this workload's."""
    with open(path, encoding="utf-8") as f:
        doc = json.load(f)
    if doc.get("workload_id") != wid:
        raise DaemonError(f"oracle file {path} is for {doc.get('workload_id')!r}, not {wid!r}")
    return {int(e["t_us"]): e["weights"] for e in doc["entries"]}


RECOGNIZERS = {"fixed": recognize_fixed, "random": recognize_random,
               "focus": recognize_focus, "llm": recognize_llm, "oracle": recognize_oracle}


# ------------------------------------------------------------- the validator

def validate(proposal, snap):
    """The proposal's weights against the snapshot: a name not running is dropped, a weight is
    rounded to an integer and clamped into WEIGHT_RANGE, and anything not a number is dropped.
    Returns (weights, provenance): `unmodified` when nothing had to change, `clamped` otherwise.
    A name left out keeps the default weight — that is not a change."""
    running = set(snapshot_names(snap))
    out, changed = {}, False
    for name, w in (proposal.get("weights") or {}).items():
        if name not in running or isinstance(w, bool) or not isinstance(w, (int, float)):
            changed = True
            continue
        v = min(max(int(round(w)), WEIGHT_RANGE[0]), WEIGHT_RANGE[1])
        changed |= v != w
        out[name] = v
    return dict(sorted(out.items())), ("clamped" if changed else "unmodified")


def compose(boot, weights):
    """The configuration an entry carries: the boot default's CFS and params, these weights."""
    config = {"algorithm": "CFS", "params": boot["params"], "weights": weights}
    errors = check_params("CFS", config["params"]) + check_weights("CFS", weights)
    if errors:
        raise DaemonError("composed an invalid configuration: " + "; ".join(errors))
    return config


# ------------------------------------------------------------------- the run

def run(doc, condition, boot, seed=None, telemetry="focus", llm=None, context_switch_us=None, oracle=None):
    """(config schedule, recognition log) for one workload under one condition and one telemetry
    shape. The first entry is the boot default at t = 0, `fallback`; after it every query point
    yields exactly one entry (§7). `llm` is the llm condition's context: {store, model, effort,
    call}, `call` the function that asks the model (a stub in the tests)."""
    if telemetry not in TELEMETRY:
        raise DaemonError(f"telemetry shape {telemetry!r}: one of {', '.join(TELEMETRY)}")
    if condition not in CONDITIONS:
        raise DaemonError(f"condition {condition!r}: one of {', '.join(CONDITIONS)}")
    if condition in DRAWING and seed is None:
        raise DaemonError(f"condition {condition!r} draws and needs a seed")
    if condition not in DRAWING and seed is not None:
        raise DaemonError(f"condition {condition!r} does not draw; no seed belongs")
    if condition == "llm" and llm is None:
        raise DaemonError("condition 'llm' needs --responses (the record/replay store)")
    if (condition == "oracle") != (oracle is not None):
        raise DaemonError("--oracle belongs to the oracle condition, and the oracle condition needs it")
    if condition != "fixed" and boot.get("algorithm") != "CFS":
        raise DaemonError(f"condition {condition!r} reweights CFS; the boot default is {boot.get('algorithm')!r}")

    wid = workload_id(doc)
    schedule = {"workload_id": wid, "condition": condition,
                "schedule": [{"t_us": 0, "config": boot, "provenance": "fallback"}]}
    if context_switch_us is not None:
        schedule["context_switch_us"] = context_switch_us
    log = {"workload_id": wid, "condition": condition, "seed": seed,
           "telemetry": telemetry, "queries": []}
    if condition == "fixed":
        return schedule, log

    ctx = {"rng": random.Random(seed), "oracle": oracle, **(llm or {})}
    recognizer = RECOGNIZERS[condition]
    for snap in snapshots(projection(doc), telemetry):
        proposal, source = recognizer(snap, ctx)
        if proposal is None:
            config, provenance, weights = boot, "fallback", None
        else:
            weights, provenance = validate(proposal, snap)
            config = compose(boot, weights)
        log["queries"].append({"t_set_change": snap["t_us"], "telemetry": snap,
                               "proposal": proposal, "weights": weights, "validation": provenance,
                               "latency_us": 0, "source": source})
        schedule["schedule"].append({"t_us": snap["t_us"], "config": config,
                                     "provenance": provenance})
    return schedule, log


def write(obj, path):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(obj, f, indent=1)
        f.write("\n")


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="daemon.py", description=__doc__.split("\n\n")[0])
    ap.add_argument("--workload", required=True, help="canonical workload file")
    ap.add_argument("--condition", required=True)
    ap.add_argument("--telemetry", required=True, choices=TELEMETRY)
    ap.add_argument("--boot-default", required=True, dest="boot_default")
    ap.add_argument("--out-schedule", required=True, dest="out_schedule")
    ap.add_argument("--out-log", required=True, dest="out_log")
    ap.add_argument("--seed", type=int, default=None)
    ap.add_argument("--responses", default=None, help="llm: the record/replay store (JSON lines)")
    ap.add_argument("--model", default=DEFAULT_MODEL, help=f"llm: the model (default {DEFAULT_MODEL})")
    ap.add_argument("--effort", default="medium", choices=EFFORTS, help="llm: output_config.effort")
    ap.add_argument("--offline", action="store_true", help="llm: refuse a store miss instead of calling")
    ap.add_argument("--oracle", default=None, help="oracle: the searched weights (weight_oracle.py output)")
    ap.add_argument("--context-switch-us", type=int, default=None, dest="context_switch_us",
                    help="the simulator's context-switch cost, written into the schedule")
    args = ap.parse_args(argv)
    try:
        if args.condition != "llm" and (args.responses or args.offline):
            raise DaemonError("--responses and --offline belong to the llm condition")
        if args.context_switch_us is not None and not 0 <= args.context_switch_us <= 1000:
            raise DaemonError("--context-switch-us must be in [0, 1000]")
        with open(args.workload, "r", encoding="utf-8") as f:
            doc = json.load(f)
        with open(args.boot_default, "r", encoding="utf-8") as f:
            boot = json.load(f)
        llm = None
        if args.condition == "llm" and args.responses:
            llm = {"store": ResponseStore(args.responses, args.offline), "model": args.model,
                   "effort": args.effort, "call": call_claude}
        oracle = read_oracle(args.oracle, workload_id(doc)) if args.oracle else None
        schedule, log = run(doc, args.condition, boot, seed=args.seed, telemetry=args.telemetry,
                            llm=llm, context_switch_us=args.context_switch_us, oracle=oracle)
    except (DaemonError, OSError, ValueError, KeyError) as exc:
        print(f"daemon: {exc}", file=sys.stderr)
        return 1
    write(schedule, args.out_schedule)
    write(log, args.out_log)
    return 0


if __name__ == "__main__":
    sys.exit(main())
