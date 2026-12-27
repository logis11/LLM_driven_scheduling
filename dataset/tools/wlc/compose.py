"""The rule that gives the dataset's files (14.9 spec; dataset/shapes.yaml, dataset/lists.yaml).

A situation is the application in front, or none, and the jobs taken from the lists. Every combination the starts
admit is a situation, and each is built twice: `alone`, with nothing else open, and `open`, with every other
application that has a measured state out of use open behind. No situation, pair or seed is chosen by hand.

- **A start** (decision 3) is one action of the user or one run a mechanism starts: an entry of the lists' jobs, or an
  entry and the one that `follows` it, placed one after the other.
- **What may be together** (decisions 5, 6, 8): a job whose window is an application's needs that application open, in
  front or behind, so it is in no file without one in front; two starts of one measured run are never together; a pair
  shapes.yaml sets `apart` is left out in the order its mechanism keeps from overlapping; the session's own start is
  never the second.
- **The timing** (decisions 9 to 11, 13, 16): the first job starts after the lead-in, the second when half of the
  first's CPU total has passed since; the focus is on the window an action takes place in for one stay, the start at its
  middle; an operation recurs at its period of use, the first half a period in; the file lasts until its last job has
  ended under every condition.
- **The seed** (decision 14) is read from the situation's id, so both levels of a situation draw alike.

`Composer(...).files()` lists the files; `.timeline(file)` writes one as a timeline document.
"""

import collections
import hashlib
import itertools
import json
import math
import pathlib
import types

import yaml

from . import compiler
from . import process_table
from . import threads as thread_replay
from .program import Program
from .timeline import Timeline
from .units import parse_us

DATASET = pathlib.Path(__file__).resolve().parents[2]
SET = "shapes"
LEVELS = ("alone", "open")
LABEL = {"waited for": "waited", "can be put off": "put off"}

Situation = collections.namedtuple("Situation", "front starts")   # `starts`: each a tuple of entries, in order
File = collections.namedtuple("File", "id situation level")


GOES_ON = ("RUN", "WAKE", "EXIT")   # the ops a task does not block in


def program_stops(program, children=None):
    """How many times a task starts or blocks, at most: its own start and every op it can block in, and its
    children's."""
    counts = program.counts if isinstance(program, Program) else collections.Counter(op["op"] for op in program)
    return 1 + sum(n for op, n in counts.items() if op not in GOES_ON) + sum(program_stops(c["program"]) for c in children or ())


def stops(builds):
    return sum(program_stops(b.program, b.spawn_table) for b in builds)


class Composer:
    def __init__(self, library, rule=None, lists=None):
        self.library = library
        self.rule = rule or yaml.safe_load((DATASET / "shapes.yaml").read_text())
        self.lists = lists or process_table.load_lists()
        self.apps = self.rule["applications"]
        unknown = set(self.apps) ^ {e["id"] for e in self.lists.values() if e["kind"] == "applications"}
        if unknown:
            raise ValueError(f"applications in one of shapes.yaml and lists.yaml alone: {sorted(unknown)}")
        self.lead_in, self.stay = parse_us(self.rule["lead_in"]), parse_us(self.rule["stay"])
        self.apart = {(a, b) for r in self.rule["apart"] for a in r["first"] for b in r["second"]}

    # ---- what the rule gives

    def starts(self):
        jobs = [e for e in self.lists.values() if e["kind"] == "jobs"]
        follower = {e["follows"]: e["id"] for e in jobs if "follows" in e}
        out = []
        for e in jobs:
            if "follows" not in e:
                out.append((e["id"],))
                if e["id"] in follower:
                    out.append((e["id"], follower[e["id"]]))
        return out

    def host(self, start):
        """The application whose window the start's action takes place in, or None."""
        archetype = process_table.HOST.get(self.lists[start[0]]["start"].get("where"))
        return next((a for a, e in self.apps.items() if any(t[1] == archetype for t in e["tasks"])), None)

    def window(self, start):
        """What names the window: the host application, `terminal`, the job's own, or None for a mechanism's start."""
        s = self.lists[start[0]]["start"]
        if s["by"] != "user":
            return None
        return self.host(start) or ("terminal" if s["where"] == "terminal" else start[0])

    def label(self, start):
        labels = {process_table.LABEL[self.lists[e]["start"]["by"]] for e in start}
        assert len(labels) == 1, start
        return LABEL[labels.pop()]

    def together(self, first, second):
        """Whether the second may start while the first runs."""
        a, b = first[0], second[0]
        return (a, b) not in self.apart and b not in self.rule["first_only"] \
            and self.measured(a) != self.measured(b)

    def measured(self, entry):
        """The measured run a job's entry places: its library entries, and the program it binds where one holds several."""
        e = self.lists[entry]
        return e["library"], e["bind"].get("program")

    def situations(self):
        starts = self.starts()
        jobs = [(), *((s,) for s in starts), *((a, b) for a in starts for b in starts if self.together(a, b))]
        fronts = [None, *(a for a, e in self.apps.items() if "front" in e)]
        return [Situation(front, js) for js in jobs for front in fronts
                if front is not None or js and not any(self.host(s) for s in js)]

    def shape(self, situation):
        """(jobs behind, whether an application is in front): one of the eleven."""
        kinds = sorted(self.label(s) for s in situation.starts)[::-1]
        return " + ".join(kinds) or "none", situation.front is not None

    @staticmethod
    def situation_id(situation):
        return "--".join([situation.front or "none", *("+".join(s) for s in situation.starts)])

    def files(self):
        return [File(f"{self.situation_id(s)}--{level}", s, level) for s in self.situations() for level in LEVELS]

    # ---- one file

    def seed(self, situation):
        return int.from_bytes(hashlib.sha256(self.situation_id(situation).encode()).digest()[:4], "big")

    def open_apps(self, file):
        """[(application, in front)]: the application in front, what it runs in, the jobs' hosts and, in the level with
        everything else open, every other with a state out of use, in the lists' order."""
        front = file.situation.front
        needed = {self.host(s) for s in file.situation.starts} - {None}
        if front and "needs" in self.apps[front]:
            needed.add(self.apps[front]["needs"])
        behind = [a for a, e in self.apps.items() if a != front and (a in needed or file.level == "open" and e.get("behind"))]
        return ([(front, True)] if front else []) + [(a, False) for a in behind]

    def jobs(self, file, seed):
        """[(task, its work)] in the order they start, a start's second part `after` its first."""
        out, at = [], self.lead_in
        for start in file.situation.starts:
            t, spent = at, 0
            for k, entry in enumerate(start):
                e = self.lists[entry]
                task = {"id": entry, "name": process_table.load_desktop()["jobs"][entry]["first"]["name"], "archetype": e["library"][0],
                        "entry": entry, "arrive": t, **({"after": start[k - 1]} if k else {}), "bind": e["bind"],
                        "source": e["bind_source"]}
                work = self.work(task, seed)
                out.append((task, work))
                spent += work["cpu"]
                t += work["cpu"]        # the second part no sooner than the first can be done
            at += spent // 2            # half of the first job's CPU total
        return out

    def work(self, task, seed):
        """{cpu, blocks, until, stops} of a job: its CPU, the most its SLEEPs can add to its end and the latest time it
        waits for, µs, and how many times a task of it starts or blocks."""
        full = {**task, "arrive": 0, "depart": None, "count": 1, "process_names": {}}
        timeline = types.SimpleNamespace(seed=seed, input=[], operations=[], duration_us=1, tasks=[])
        spec = compiler.replay_spec(self.library, full)
        if spec is not None:
            if thread_replay.batch_bound(task["bind"]["total_work"])[0] != "whole":
                raise ValueError(f"{task['id']}: a replayed job's entry binds it whole")
            asset = thread_replay.batch_repeat(timeline, full, task["id"], spec[0])
            work = thread_replay.job_work(asset, spec[0]["threads"].get("blocks"))
            return {**work, "until": task["arrive"] + work["until"] if work["until"] else 0}
        (b,), _ = compiler._compile_instance(timeline, self.library, full, task["id"], "single", [])
        # one task and the children it forks: every SLEEP counted
        blocks = b.program.slept + sum(op["us"] for c in b.spawn_table or () for op in c["program"] if op["op"] == "SLEEP")
        return {"cpu": b.demand_us, "blocks": blocks, "until": 0, "stops": stops([b])}

    def replayed_jobs(self, situation, seed):
        """[(its CPU and blocks, µs, its id, its repeat's asset)] for each job that replays a recorded repeat."""
        out = []
        for entry in (e for s in situation.starts for e in s):
            e = self.lists[entry]
            task = {"archetype": e["library"][0], "bind": e["bind"]}
            spec = compiler.replay_spec(self.library, task)
            if spec is not None:
                asset = thread_replay.batch_repeat(types.SimpleNamespace(seed=seed), task, entry, spec[0])
                work = thread_replay.job_work(asset, spec[0]["threads"].get("blocks"))
                out.append((work["cpu"] + work["blocks"], entry, asset["name"]))
        return out

    def focus(self, situation, jobs, end):
        """The focus intervals: the application in front but for a stay at each window an action takes place in, or with
        none in front the window of the last action, from the file's start."""
        starts = {t["id"]: t["arrive"] for t, _w in jobs}
        acts = [(starts[s[0]], self.window(s), s[0]) for s in situation.starts if self.window(s) is not None]
        half = self.stay // 2
        front, out = situation.front, []
        if front is None:
            for k, (at, window, job) in enumerate(acts):
                if out and acts[k - 1][1] == window:
                    continue
                if out:
                    out[-1]["to"] = at - half
                out.append({"from": at - half if out else 0, "to": end, "window_of": job})
            return out
        t = 0
        away = [(at, window, job) for at, window, job in acts if window != front]
        for k, (at, window, job) in enumerate(away):
            leave = at + half if k + 1 == len(away) else min(at + half, away[k + 1][0] - half)
            if at - half > t:
                out.append({"from": t, "to": at - half, "task": front})
            if out and out[-1].get("window_of") and away[k - 1][1] == window and out[-1]["to"] == at - half:
                out[-1]["to"] = leave
            else:
                out.append({"from": at - half, "to": leave, "window_of": job})
            t = leave
        out.append({"from": t, "to": end, "task": front})
        return out

    def operations(self, front, focus):
        """The front application's operation at its period of use, the time the focus is elsewhere not counted."""
        op = self.rule["operations"].get(front)
        if op is None:
            return []
        period = 3_600_000_000 / op["per_hour"]
        out, used, k = [], 0, 0
        for w in (w for w in focus if w.get("task") == front):
            while (k + 0.5) * period < used + w["to"] - w["from"]:
                out.append({"at": round(w["from"] + (k + 0.5) * period - used), "task": op["task"], "name": op["name"]})
                k += 1
            used += w["to"] - w["from"]
        return out

    def document(self, file, jobs, end):
        """The timeline as a document of plain values, times in µs."""
        situation = file.situation
        tasks, prints = [], self.rule["prints"]
        printed = next((t["id"] for t, _w in jobs if t["id"] == prints["job"]), None)
        for app, _front in self.open_apps(file):
            for tid, archetype, name, *count in self.apps[app]["tasks"]:
                task = {"id": tid, "name": name, "archetype": archetype, "entry": app, "arrive": 0, "depart": end}
                if app == prints["application"] and printed:
                    task.update(archetype=prints["archetype"], prints=printed)
                if count:
                    task.update(count=count[0], source={"count": self.apps[app]["count_source"]})
                tasks.append(task)
        focus = self.focus(situation, jobs, end)
        typed = situation.front and self.apps[situation.front]["front"] == "input"
        return {
            "meta": {"id": file.id, "seed": self.seed(situation), "duration": end,
                     "demand": "oversubscribed" if jobs else "calibration"},
            "tasks": tasks + [t for t, _w in jobs],
            "input": [{"from": w["from"], "to": w["to"], "task": w["task"]} for w in focus if typed and "task" in w],
            "focus": focus,
            "operations": self.operations(situation.front, focus)}

    def applications_work(self, timeline):
        """(the CPU, µs, the applications of a timeline release over the file, how many times a task of them starts or
        blocks)."""
        cpu = stopped = 0
        for task in timeline.tasks:
            if task["depart"] is None:
                continue
            spec = compiler.replay_spec(self.library, task)
            if spec is None:
                for n in range(1, task["count"] + 1):
                    iid = task["id"] if task["count"] == 1 else f"{task['id']}.{n}"
                    builds, _ = compiler._compile_instance(timeline, self.library, task, iid, "single", [])
                    cpu += sum(b.demand_us for b in builds)
                    stopped += stops(builds)
                continue
            slices = thread_replay.task_slices(timeline, task, task["id"], spec[0])
            spent, blocks = thread_replay.slices_work(slices, timeline.duration_us)
            cpu += spent
            stopped += blocks
        return cpu, stopped

    def end_bound(self, jobs, cpu, stopped):
        """By when the jobs of a file have ended under every policy that leaves no runnable thread waiting beside an
        idle lane, µs, `cpu` the CPU released in the file and `stopped` how many times a task in it starts or blocks:
        the lead-in — or the latest time a job waits for, where that is later — and after it the most the jobs' blocks
        add, all the CPU, and the lane time of the context switches. The lane goes to another thread when one blocks,
        when one wakes, or when one has used its slice."""
        run = self.rule["run"]
        switches = 2 * stopped + cpu // run["base_slice_us"] + 1
        return max([self.lead_in] + [w["until"] for _t, w in jobs]) + sum(w["blocks"] for _t, w in jobs) \
            + cpu + run["context_switch_us"] * switches

    def compose(self, file, least=0):
        """The file's document, as long as its last job can take (decision 9): a whole second its bound fits in, found
        from below, as what the applications release grows with the length, and `least` or more, µs. How many times
        the applications' tasks block is counted before they are joined into programs, within a fraction of a percent
        of the compiled file's, so the length is settled by `verify`: a file it fails is composed again a second
        longer (compile.py)."""
        jobs = self.jobs(file, self.seed(file.situation))
        if not jobs:
            return self.document(file, jobs, parse_us(self.rule["alone"]))
        cpu, stopped = sum(w["cpu"] for _t, w in jobs), sum(w["stops"] for _t, w in jobs)
        whole = lambda us: math.ceil(us / 1e6) * 1_000_000
        end = max(whole(self.end_bound(jobs, cpu, stopped)), least)
        while True:
            doc = self.document(file, jobs, end)
            more = self.applications_work(self.parse(doc))
            need = whole(self.end_bound(jobs, cpu + more[0], stopped + more[1]))
            if need <= end:
                return doc
            end = need

    def verify(self, file, canonical, report):
        """What a compiled file breaks of decision 9: its length against the bound read off its own programs."""
        jobs = self.jobs(file, self.seed(file.situation))
        if not jobs:
            return []
        stopped = 0
        for e in canonical["events"]:
            if e["op"] == "arrive":
                stopped += program_stops(e["program"], e.get("spawn_table"))
        bound, length = self.end_bound(jobs, report["demand_us"], stopped), canonical["meta"]["duration_us"]
        return [] if bound <= length else [f"{file.id}: its jobs can end at {bound} us, past its {length} us"]

    def parse(self, doc):
        text = self.text(doc)
        blob = hashlib.sha1(b"blob %d\0" % len(text) + text).hexdigest()
        return Timeline.of(doc, self.path(doc["meta"]["id"]), blob, self.library)

    @staticmethod
    def path(file_id):
        """Where compile.py writes the file's timeline when it is asked for it."""
        return f"dataset/build/{SET}-single/{file_id}.timeline.yaml"

    @staticmethod
    def text(doc):
        """The document as the timeline file it is, its times in µs."""
        lines = [f"# {doc['meta']['id']} — composed by dataset/tools/wlc/compose.py from dataset/shapes.yaml and dataset/lists.yaml; times in µs"]
        flow = lambda v: json.dumps(v, ensure_ascii=False)
        lines.append(f"meta: {flow(doc['meta'])}")
        for track in ("tasks", "input", "focus", "operations"):
            lines.append(f"{track}:" + ("" if doc[track] else " []"))
            lines += [f"  - {flow(row)}" for row in doc[track]]
        return ("\n".join(lines) + "\n").encode()
