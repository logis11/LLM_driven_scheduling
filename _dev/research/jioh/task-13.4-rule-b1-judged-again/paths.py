"""What a scored wake's path is on a corrected file, read from the compiled file alone (13.4 spec, decisions 1, 4, 5).

Shared by the static reading (`static_reading.py`), the periodic-class check (`periodic_class.py`) and the trace
diagnostics (`diagnose.py`).

A scored wake is a wake event of the file that starts a row of a scored term (docs/harness/metrics.md §6.2, §6.12,
§6.13) on the entity the scoring spec names, inside the term's window:

  - `input_latency` on a replayed application: each keystroke, the exogenous wake on `input:<deliver>`; its service the
    input-serving thread's WAIT on `input:<serve>` that the keystroke's chain ends (the delivering thread's own
    `input:<deliver>` WAIT where no other thread serves);
  - `app_latency` on a replayed application: each exogenous wake on an `app:` channel of its threads; its service the
    WAIT on `app:<app_serve>` its chain ends;
  - `job` on a replayed periodic entry: each cycle start, the exogenous wake on `cycle:<ref>`; its path the reference
    thread's work from the wake until it reaches its next `cycle:` WAIT, the job's completion (§6.2).

A wake is followed through the file as a token: the WAIT that consumes it passes it to the thread, and the thread's
WAKEs on a channel of the same family (`input:`, `app:`) before its next consuming WAIT carry it on — the hops of the
recorded chain (13.3 changelog D3, D4, D17, D18). Each hop is the thread that held the token and the stretch of time it
held it: from the token's arrival in its mailbox (or its wake) to the WAKE that carried it on, or, on the serving
thread, to the start of its service; on a cycle's reference thread, to the next cycle WAIT.

The game chain's jobs (a TIMER head, rule B2's periodic class) are not followed: rule B2 keeps every member of the chain
out of the batch class (the batch-class memo §3), which `periodic_class.py` checks.

Every judgement here is the metrics doc's or the batch-class memo's; nothing reads a latency value."""

import bisect
import collections
import json
import pathlib
import sys
import tempfile

import yaml

REPO = pathlib.Path(__file__).resolve().parents[4]
sys.path.insert(0, str(REPO / "harness/tools"))
from harness import scoring  # noqa: E402

SLICES_US = (500, 1000, 2000, 5000, 10000, 20000, 50000, 100000)   # the tuning grid's slice axis
LATENCY = ("input_latency", "app_latency")


# ------------------------------------------------------------------ the file

def load(path):
    """The compiled file's tasks and wakes: {id: {name, process, program, arrive, depart, spawn}}, [(t, target,
    channel)] sorted, the file's end."""
    with open(path, "r", encoding="utf-8") as f:
        doc = json.load(f)
    tasks, wakes, t_end = {}, [], 0
    for ev in doc["events"]:
        if ev["op"] == "arrive":
            tasks[ev["id"]] = {"name": ev["name"], "process": ev.get("process"), "program": ev["program"],
                               "arrive": int(ev["t"]), "depart": ev.get("depart"),
                               "spawn": ev.get("spawn_table") or []}
            t_end = max(t_end, int(ev["t"]), int(ev.get("depart") or 0))
        elif ev["op"] == "wake":
            wakes.append((int(ev["t"]), ev["target"], ev["channel"]))
            t_end = max(t_end, int(ev["t"]))
    wakes.sort(key=lambda w: w[0])
    gt = doc.get("ground_truth") or []
    return {"tasks": tasks, "wakes": wakes, "t_end": t_end, "ground_truth": gt,
            "processes": doc.get("processes") or []}


def instance_of(tid, task):
    """A task's application instance: a replayed thread's process prefix (`<instance>:<kind>#<rank>`), else the task
    id up to its first dot (a spawned child's or a chain stage's instance), else the id."""
    if task.get("process"):
        return task["process"].split(":", 1)[0]
    return tid.split(".", 1)[0]


def walk(program):
    for op in program:
        yield op
        if op.get("op") == "LOOP":
            yield from walk(op.get("body", []))


def apps(f):
    """The replayed applications, as the harness reader reads them (harness/tools/harness/reader.py, _replayed_apps):
    {instance: {deliver, serve, app_serve, threads}}."""
    input_targets = {t for _, t, ch in f["wakes"] if ch.startswith("input:")}
    out = {}
    for tid, task in f["tasks"].items():
        if not task.get("process"):
            continue
        a = out.setdefault(instance_of(tid, task), {"deliver": None, "serve": None, "app_serve": None,
                                                    "ref": None, "threads": []})
        a["threads"].append(tid)
        chans = {op.get("channel") for op in walk(task["program"]) if op.get("op") == "WAIT"}
        if f"app:{tid}" in chans:
            a["app_serve"] = tid
        if tid in input_targets:
            a["deliver"] = tid
        elif f"input:{tid}" in chans:
            a["serve"] = tid
        if f"cycle:{tid}" in chans:
            a["ref"] = tid
    return out


def periodic(f):
    """Rule B2 as the simulator computes it (simulator/src/sim.cpp, classify_periodic): every task whose program holds
    a TIMER or a WAIT on its own `cycle:` channel (stage AJ), and every task reachable from one through WAKE targets; a
    spawn-table child whose own program holds a TIMER."""
    tasks = f["tasks"]
    out, work = set(), []

    def mark(t):
        if t in tasks and t not in out:
            out.add(t)
            work.append(t)
    for tid, task in tasks.items():
        if any(op.get("op") == "TIMER" or (op.get("op") == "WAIT" and op.get("channel", "").startswith("cycle:"))
               for op in walk(task["program"])):
            mark(tid)
        for c in task["spawn"]:
            if any(op.get("op") == "TIMER" for op in walk(c.get("program", []))):
                out.add(c.get("id"))
    while work:
        t = work.pop()
        for op in walk(tasks[t]["program"]):
            if op.get("op") == "WAKE":
                mark(op["target"])
    return out


# ------------------------------------------------------------------ the scored wakes

def scoring_spec():
    return yaml.safe_load((REPO / "harness/scoring/scoring-spec.yaml").read_text())


def terms_of(spec, wid, core=None):
    """A file's scored terms: its entry's; a variant's, its base file's with each window moved to the variant's own
    segment by the harness's rule (harness/tools/harness/scoring.py, `with_variants`); a tuning file's, its core
    file's."""
    files = spec["files"]
    key = core or wid
    if key in files:
        return files[key].get("terms") or []
    if "@" in key:
        path = dict(core_files()).get(key)
        if path is not None:
            base = scoring.base_id(key)
            with tempfile.TemporaryDirectory() as d:
                stand_in = {}
                for wid_, src_ in ((key, path), (base, path.parent / f"{base}.workload.json")):
                    stand_in[wid_] = pathlib.Path(d) / f"{wid_}.workload.json"
                    stand_in[wid_].write_text(json.dumps({"ground_truth": ground_truth_of(src_)}))
                moved = scoring.with_variants(spec, {key: stand_in[key]})
            return (moved["files"].get(key) or {}).get("terms") or []
    return []


def ground_truth_of(path, tail=1 << 20):
    """A compiled file's ground-truth segments, read from its tail, where the compiler writes them (the whole file
    when the tail does not hold them)."""
    with open(path, "rb") as fh:
        fh.seek(0, 2)
        fh.seek(max(0, fh.tell() - tail))
        text = fh.read().decode("utf-8", errors="replace")
    at = text.rfind('"ground_truth"')
    if at >= 0:
        rest = text[at + len('"ground_truth"'):].lstrip()
        if rest.startswith(":"):
            try:
                return json.JSONDecoder().raw_decode(rest[1:].lstrip())[0] or []
            except ValueError:
                pass
    with open(path, encoding="utf-8") as fh:
        return json.load(fh).get("ground_truth") or []


def scored(f, terms):
    """Each followed term: (term key, the application, the seed channels' test, the end test, kind), with its window.
    A term on a TIMER chain head is listed with kind `chain`, not followed."""
    out = []
    a = apps(f)
    for term in terms:
        ent, met = term["entity"], term["metric"]
        w = term.get("window") or {}
        lo, hi = w.get("start_us", float("-inf")), w.get("end_us", float("inf"))
        key = f"{ent}/{met}"
        app = a.get(ent)
        if met == "input_latency" and app:
            serve = app["serve"] or app["deliver"]
            out.append({"key": key, "kind": "input", "app": app, "seed": {f"input:{app['deliver']}"},
                        "family": "input:", "end": (serve, f"input:{serve}"), "lo": lo, "hi": hi})
        elif met == "app_latency" and app:
            seeds = {ch for _, t, ch in f["wakes"] if ch.startswith("app:") and t in set(app["threads"])}
            out.append({"key": key, "kind": "app", "app": app, "seed": seeds, "family": "app:",
                        "end": (app["app_serve"], f"app:{app['app_serve']}"), "lo": lo, "hi": hi})
        elif met == "job" and app and app["ref"]:
            ref = app["ref"]
            out.append({"key": key, "kind": "cycle", "app": app, "seed": {f"cycle:{ref}"}, "family": "cycle:",
                        "end": (ref, f"cycle:{ref}"), "lo": lo, "hi": hi})
        elif met == "job":
            out.append({"key": key, "kind": "chain", "app": None, "lo": lo, "hi": hi})
        elif met in LATENCY:
            out.append({"key": key, "kind": "unread", "app": None, "lo": lo, "hi": hi})
    return out


# ------------------------------------------------------------------ batch-class time

class Runs:
    """One task's occupancies, each (start, end, burst at its start): rule B1's counter — the CPU since the task's last
    voluntary block — at the run's start (the batch-class memo §3)."""

    def __init__(self):
        self.s, self.e, self.b = [], [], []

    def add(self, s, e, b):
        self.s.append(s)
        self.e.append(e)
        self.b.append(b)

    def batch_time(self, a, f, slice_us):
        """The time inside [a, f] this task ran while in the batch class under `slice_us`."""
        if f <= a:
            return 0
        i = max(0, bisect.bisect_right(self.s, a) - 1)
        total = 0
        while i < len(self.s) and self.s[i] < f:
            s, e, b = self.s[i], self.e[i], self.b[i]
            x0, x1 = max(s, a), min(e, f)
            if x1 > x0:
                enter = s + max(0, slice_us - b)      # the instant its counter reaches the slice
                total += max(0, x1 - max(x0, enter))
            i += 1
        return total

    def burst_at(self, t):
        """The counter at instant t, inside or after a run; None before the first run."""
        i = bisect.bisect_right(self.s, t) - 1
        if i < 0:
            return None
        return self.b[i] + (min(t, self.e[i]) - self.s[i])


def chains(f):
    """docs/harness/metrics.md §3, as the harness reader builds them: a TIMER task not a replayed thread heads a chain,
    its members the tasks the stages before them wake, breadth first."""
    tasks = f["tasks"]
    out = []
    for tid, task in tasks.items():
        if task.get("process") or not any(op.get("op") == "TIMER" for op in walk(task["program"])):
            continue
        chain, seen, k = [tid], {tid}, 0
        while k < len(chain):
            for op in walk(tasks[chain[k]]["program"]):
                n = op.get("target") if op.get("op") == "WAKE" else None
                if n in tasks and n not in seen:
                    chain.append(n)
                    seen.add(n)
            k += 1
        out.append(chain)
    return out


def write_csv(path, rows, fields):
    import csv
    with open(path, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=fields, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def core_files():
    """The core set's 51 base files and 78 sensitivity variants: (workload id, artifact path)."""
    out = []
    for name in ("build.manifest.json", "build.variants.manifest.json"):
        m = json.loads((REPO / "dataset" / name).read_text())
        for art in m["artifacts"]:
            p = pathlib.Path(art)
            if p.name.endswith(".workload.json") and "coreset-single" in art:
                out.append((p.name.removesuffix(".workload.json"), REPO / "dataset/build" / art))
    return sorted(set(out))


def tuning_files():
    """The tuning set's 160 files: (workload id, artifact path, its core file)."""
    m = json.loads((REPO / "dataset/build.tuning-set.manifest.json").read_text())
    out = []
    for art, rec in m["tuning"].items():
        p = pathlib.Path(art)
        out.append((p.name.removesuffix(".workload.json"), REPO / "dataset/build" / art, rec["core"]))
    return sorted(out)


def counter(rows, key):
    return collections.Counter(r[key] for r in rows)
