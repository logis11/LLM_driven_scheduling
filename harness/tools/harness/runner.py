"""The runner: every run of a file, from the workload file to the values of its measures.

A **run** is one workload file under one condition at one setting (data-contracts §11). For a file the
runner makes (metrics doc §6):

- the Linux default;
- a **solo run** of each scored work: the file with that work alone, under the Linux default (§5) —
  made once a situation, from its file with nothing else open, and shared by its two levels;
- the whole-app focus rule at its four settings, the CachyOS catalogue, the combined rule at its 150
  settings (or the 27 of `docs/daemon/combined-rule.md` §7), the ground truth;
- each LLM condition at each asking and each delay — the time each answer took, and zero.

A condition written in one step is the daemon once and the simulator once. Under an LLM condition the
two take turns until a record says `complete` (data-contracts §5, rule 7). Two runs of a file whose
schedules hold the same entries are one run of the simulator.

What a run keeps (metrics doc §9): its schedule and the daemon's record, the hash of its trace, the
values of its measures; an LLM run also what its answers did with each labelled work (§8). The trace,
the solo views and a workload file the runner wrote are deleted once the values are taken. Nothing
crosses to a program but its command line, the files it names and its exit code.
"""

import contextlib
import fcntl
import fnmatch
import hashlib
import json
import os
import pathlib
import shutil
import subprocess
import time
from dataclasses import dataclass, field
from typing import Dict, List, Optional

import yaml

from . import index as idx
from . import primitives, reader, reading

REPO = pathlib.Path(__file__).resolve().parents[3]
# the modules a file's kept values come from; the scorer and the report read the kept values alone
HARNESS_SOURCES = [pathlib.Path(__file__).resolve().parent / f"{name}.py"
                   for name in ("index", "primitives", "reader", "reading", "runner")]

# the conditions and their settings (data-contracts §11; docs/daemon/combined-rule.md §7 and §9)
ONE_STEP = ("linux_default", "focus_rule", "catalogue", "combined_rule", "ground_truth")
LLM = ("llm_two_answers", "llm_nice")
CONDITIONS = ONE_STEP + LLM
FOCUS_FRONT = (-5, -10, -15, -20)
FRONT = RAISED = (0, -5, -10, -15, -20)
LOWERED = (0, 5, 10, 15, 19, "idle")
CUT = {"front": (0, -10, -20), "raised": (0, -10, -20), "lowered": (10, 19, "idle")}   # the 27, if the 150 cannot be run
MEASURED = "measured"
DELAYS = (MEASURED, 0)                       # the time each answer took, and zero (metrics doc §6)
MAX_STEPS = 100_000


class RunError(RuntimeError):
    """A run could not be made, or its trace could not be measured."""


@dataclass
class Program:
    command: List[str]
    version: str


@dataclass
class Machine:
    """How this machine runs the programs: never anything of the experiment."""
    daemon: Program
    simulator: Program
    dataset_dir: pathlib.Path
    runs_dir: pathlib.Path
    catalogue_dir: Optional[pathlib.Path] = None
    build_command: Optional[List[str]] = None      # writes the file `{id}` names into the dataset's build directory
    repeat: bool = True                            # every program started twice and its outputs held equal

    @property
    def build_dir(self) -> pathlib.Path:
        return self.dataset_dir / "build" / "shapes-single"

    def workload(self, file_id) -> pathlib.Path:
        return self.build_dir / f"{file_id}.workload.json"


def load_machine(path) -> Machine:
    doc = yaml.safe_load(pathlib.Path(path).read_text())

    def resolve(p):
        return None if p is None else (REPO / p if not os.path.isabs(str(p)) else pathlib.Path(p))

    def program(name):
        entry = doc.get(name) or {}
        if not isinstance(entry.get("command"), list) or not entry.get("version"):
            raise RunError(f"{path}: `{name}` needs a `command` list and a `version`")
        command = [str(resolve(c)) if (REPO / str(c)).exists() else str(c) for c in entry["command"]]
        return Program(command, str(entry["version"]))

    return Machine(daemon=program("daemon"), simulator=program("simulator"),
                   dataset_dir=resolve(doc.get("dataset_dir", "dataset")), runs_dir=resolve(doc.get("runs_dir", "runs")),
                   catalogue_dir=resolve(doc.get("catalogue_dir")), build_command=doc.get("build_command"),
                   repeat=bool(doc.get("repeat", True)))


@dataclass
class Plan:
    """What is run: the files, the conditions, the rules' settings, and how the LLM is asked."""
    name: str
    files: List[str]
    conditions: tuple = CONDITIONS
    settings: str = "all"                          # the combined rule's: `all`, the 150, or `cut`, the 27
    model: Optional[str] = None
    effort: Optional[str] = None
    askings: int = 1
    store: Optional[str] = None                    # the store of answers, a file outside git
    offline: bool = False
    delays: tuple = DELAYS

    def to_json(self) -> dict:
        return {"conditions": list(self.conditions), "settings": self.settings, "model": self.model,
                "effort": self.effort, "askings": self.askings, "offline": self.offline, "delays": list(self.delays)}


def harness_version() -> str:
    h = hashlib.sha256()
    for path in HARNESS_SOURCES:
        h.update(path.name.encode() + b"\0" + path.read_bytes())
    return "harness@" + h.hexdigest()[:12]


# ------------------------------------------------------------------ the runs of a file

@dataclass(frozen=True)
class RunSpec:
    id: str
    condition: str
    setting: tuple = ()                            # ((name, value), …), as the daemon's options
    asking: Optional[int] = None
    delay: Optional[object] = None

    def options(self, plan, machine) -> List[str]:
        out = ["--condition", self.condition]
        for name, value in self.setting:
            out += [f"--{name}", str(value)]
        if self.condition == "catalogue":
            if machine.catalogue_dir is None:
                raise RunError("the catalogue condition needs `catalogue_dir` in the machine configuration")
            out += ["--catalogue", str(machine.catalogue_dir)]
        if self.condition in LLM:
            for name in ("model", "effort", "store"):
                if getattr(plan, name) is None:
                    raise RunError(f"an LLM condition needs the plan's `{name}`")
            out += ["--responses", str(plan.store), "--model", plan.model, "--effort", plan.effort,
                    "--sample", str(self.asking)]
            if self.delay != MEASURED:
                out += ["--latency-us", str(self.delay)]
            if plan.offline:
                out += ["--offline"]
        return out


def combined_settings(which="all"):
    front, raised, lowered = (CUT["front"], CUT["raised"], CUT["lowered"]) if which == "cut" else (FRONT, RAISED, LOWERED)
    return [(("front", f), ("raised", r), ("lowered", l)) for f in front for r in raised for l in lowered]


def _setting_id(setting):
    return ",".join(f"{k}={v}" for k, v in setting)


def runs_of(plan) -> List[RunSpec]:
    """The runs of one file under a plan, the solo runs aside."""
    out = []
    for condition in plan.conditions:
        if condition not in CONDITIONS:
            raise RunError(f"condition {condition!r}: one of {', '.join(CONDITIONS)}")
        if condition == "focus_rule":
            out += [RunSpec(f"focus_rule/front={f}", condition, (("front", f),)) for f in FOCUS_FRONT]
        elif condition == "combined_rule":
            out += [RunSpec(f"combined_rule/{_setting_id(s)}", condition, s) for s in combined_settings(plan.settings)]
        elif condition in LLM:
            out += [RunSpec(f"{condition}/asking={k}/delay={d}", condition, asking=k, delay=d)
                    for k in range(plan.askings) for d in plan.delays]
        else:
            out.append(RunSpec(condition, condition))
    return out


# ------------------------------------------------------------------ starting a program

def _execute(command, args, log):
    with open(log, "ab") as err:
        done = subprocess.run([*command, *args], stdout=subprocess.DEVNULL, stderr=err)
    if done.returncode != 0:
        tail = pathlib.Path(log).read_text(errors="replace").strip().splitlines()[-3:]
        raise RunError(f"{' '.join(command)} exited {done.returncode}: {' | '.join(tail)} (log: {log})")


def _same(a, b, what):
    if reader.sha256_file(a) != reader.sha256_file(b):
        raise RunError(f"{what}: two executions of one command line wrote different bytes ({a}, {b}) — "
                       "the determinism the contract requires does not hold (data-contracts §11)")


@contextlib.contextmanager
def _locked(path):
    """One holder at a time, across processes: a question is asked once, runs in parallel included."""
    with open(str(path) + ".lock", "w") as handle:
        fcntl.flock(handle, fcntl.LOCK_EX)
        try:
            yield
        finally:
            fcntl.flock(handle, fcntl.LOCK_UN)


class _File:
    """The runs of one workload file."""

    def __init__(self, machine, plan, record, workload, out):
        self.machine, self.plan, self.record, self.workload, self.out = machine, plan, record, workload, out
        self.by_schedule: Dict[str, str] = {}        # what the simulator reads of a schedule → the run that ran it

    def daemon(self, spec, where, workload=None, extra=()):
        """The daemon once: (schedule, record), the two files in `where`."""
        where.mkdir(parents=True, exist_ok=True)
        args = ["--workload", str(workload or self.workload), *spec.options(self.plan, self.machine), *extra]

        def once(target):
            target.mkdir(parents=True, exist_ok=True)
            outs = [target / "schedule.json", target / "record.json"]
            call = [*args, "--out-schedule", str(outs[0]), "--out-record", str(outs[1])]
            if spec.condition in LLM:
                with _locked(self.plan.store):
                    _execute(self.machine.daemon.command, call, target / "daemon.log")
            else:
                _execute(self.machine.daemon.command, call, target / "daemon.log")
            return outs

        outs = once(where)
        if self.machine.repeat:
            again = once(where / "again")
            for a, b in zip(outs, again):
                _same(a, b, f"the daemon, {spec.id}")
            shutil.rmtree(where / "again")
        return reader.read_json(outs[0]), reader.read_json(outs[1])

    def simulate(self, schedule_path, where, workload=None) -> pathlib.Path:
        """The simulator once: the trace's path."""
        def once(trace):
            _execute(self.machine.simulator.command,
                     ["--workload", str(workload or self.workload), "--schedule", str(schedule_path),
                      "--out-trace", str(trace)], where / "simulator.log")
            return trace

        trace = once(where / "trace.jsonl")
        if self.machine.repeat:
            again = once(where / "trace.again.jsonl")
            _same(trace, again, "the simulator")
            again.unlink()
        return trace

    def measure(self, info, trace_path, only=None) -> dict:
        trace = reader.read_trace(trace_path)
        if trace.meta.sim != self.machine.simulator.version:
            raise RunError(f"{trace_path}: the trace is of {trace.meta.sim!r}, and the machine configuration names "
                           f"{self.machine.simulator.version!r}")
        measured = primitives.measure(info, self.record, trace, only=only)
        if measured["guards"]:
            raise RunError(f"{trace_path}: " + "; ".join(measured["guards"][:5])
                           + (f"; and {len(measured['guards']) - 5} more" if len(measured["guards"]) > 5 else ""))
        return {"trace_sha256": trace.sha256, "works": measured["works"], "applied": measured["applied"]}

    def one_step(self, spec, info) -> dict:
        where = self.out / spec.id
        schedule, record = self.daemon(spec, where)
        result = {"condition": spec.condition, "setting": dict(spec.setting), "queries": len(record["queries"]),
                  "entries": len(schedule["schedule"])}
        key = reader.schedule_key(schedule)
        if key in self.by_schedule:                  # the same entries as a run before it: one run of the simulator
            result["same_as"] = self.by_schedule[key]
            return result
        trace = self.simulate(where / "schedule.json", where)
        result.update(self.measure(info, trace))
        trace.unlink()
        self.by_schedule[key] = spec.id
        return result

    def loop(self, spec, info) -> dict:
        """An LLM condition: the daemon's steps and the simulator, until a record says `complete`."""
        where = self.out / spec.id
        schedule_in = trace = None
        for step in range(MAX_STEPS):
            here = where / f"step-{step}"
            extra = [] if schedule_in is None else ["--schedule-in", str(schedule_in), "--trace", str(trace)]
            schedule, record = self.daemon(spec, here, extra=extra)
            if record["complete"]:
                break
            new_trace = self.simulate(here / "schedule.json", here)
            if trace is not None:
                trace.unlink()
            schedule_in, trace = here / "schedule.json", new_trace
        else:
            raise RunError(f"{spec.id}: no record said complete in {MAX_STEPS} steps")
        for name in ("schedule.json", "record.json"):
            shutil.copyfile(here / name, where / name)
        result = {"condition": spec.condition, "asking": spec.asking, "delay": spec.delay, "steps": step + 1,
                  "entries": len(schedule["schedule"]), "record": reading.record_summary(record),
                  "reading": reading.read(info, self.record, record, spec.condition, self.plan.store)}
        result.update(self.measure(info, trace))
        for d in where.glob("step-*"):
            shutil.rmtree(d)
        return result


# ------------------------------------------------------------------ a file, and a situation

def _safe(key):
    return key.replace(":", "_").replace("+", "_")


def _build(machine, file_id) -> bool:
    """Make sure the file is in the build directory; True where the runner wrote it."""
    path = machine.workload(file_id)
    if path.exists():
        return False
    if machine.build_command is None:
        raise RunError(f"{path} is not built, and the machine configuration gives no `build_command`")
    command = [str(c).replace("{id}", file_id) for c in machine.build_command]
    log = machine.runs_dir / "build.log"
    log.parent.mkdir(parents=True, exist_ok=True)
    with open(log, "ab") as err:
        done = subprocess.run(command, cwd=REPO, stdout=err, stderr=err)
    if done.returncode != 0 or not path.exists():
        raise RunError(f"the file {file_id} could not be written: {' '.join(command)} exited {done.returncode} (log: {log})")
    return True


def _unbuild(machine, file_id):
    for suffix in (".workload.json", ".report.json", ".timeline.yaml"):
        (machine.build_dir / f"{file_id}{suffix}").unlink(missing_ok=True)


def _solo_dir(machine, plan, record):
    return machine.runs_dir / plan.name / "_solo" / record.situation


def _solos(machine, plan, alone, workload, info=None, default=None, views=None) -> Dict[str, dict]:
    """The solo runs of a situation's scored works, made from its file with nothing else open and kept:
    {work key: {values, trace_sha256, …}}. `views` are the solo views already written, with how many
    events each left out; where one left out none, the work is all the file holds and its solo run is
    the file's own Linux default run, `default`."""
    where = _solo_dir(machine, plan, alone)
    kept = where / "solo.json"
    if kept.exists():
        return json.loads(kept.read_text())
    where.mkdir(parents=True, exist_ok=True)
    scored = alone.scored()
    if views is None:
        views = {w.key: where / f"{_safe(w.key)}.workload.json" for w in scored}
        info = reader.prepare(workload, alone, views)
    spec = RunSpec("linux_default", "linux_default")
    out = {}
    for work in scored:
        view = pathlib.Path(views[work.key])
        if default is not None and view.stat().st_size == pathlib.Path(workload).stat().st_size:
            out[work.key] = {"values": default["works"][work.key], "trace_sha256": default["trace_sha256"],
                             "whole": True}
        else:
            runner = _File(machine, plan, alone, view, where / _safe(work.key))
            runner.daemon(spec, where / _safe(work.key), workload=view)
            trace = runner.simulate(where / _safe(work.key) / "schedule.json", where / _safe(work.key), workload=view)
            measured = runner.measure(info, trace, only={work.key})
            trace.unlink()
            out[work.key] = {"values": measured["works"][work.key], "trace_sha256": measured["trace_sha256"],
                             "whole": False}
        view.unlink()
    kept.write_text(json.dumps(out, indent=1, sort_keys=True) + "\n")
    return out


def file_key(machine, plan, file_id, artifact) -> str:
    asked = {"file": file_id, "artifact": artifact, "daemon": machine.daemon.version,
             "simulator": machine.simulator.version, "harness": harness_version(), "plan": plan.to_json()}
    return hashlib.sha256(json.dumps(asked, sort_keys=True).encode()).hexdigest()


def run_file(machine, plan, index, file_id, artifact=None, progress=None) -> dict:
    """Every run of one file: the values written to `<runs>/<plan>/<file>/measures.json`, and returned."""
    record = index[file_id]
    out = machine.runs_dir / plan.name / file_id
    kept = out / "measures.json"
    key = file_key(machine, plan, file_id, artifact)
    if kept.exists():
        done = json.loads(kept.read_text())
        if done.get("key") == key:
            return done
    if out.exists():
        shutil.rmtree(out)
    out.mkdir(parents=True)
    started = time.time()
    wrote = _build(machine, file_id)
    workload = machine.workload(file_id)
    try:
        scored = record.scored()
        views = {w.key: out / f"solo.{_safe(w.key)}.workload.json" for w in scored} if record.level == "alone" else None
        info = reader.prepare(workload, record, views)
        if info.id != file_id:
            raise RunError(f"{workload}: its meta.id is {info.id!r}")
        runner = _File(machine, plan, record, workload, out)
        runs = {}
        for spec in runs_of(plan):
            runs[spec.id] = runner.loop(spec, info) if spec.condition in LLM else runner.one_step(spec, info)
            if progress:
                progress(file_id, spec.id)
        solo = {}
        if scored:
            alone = index[record.alone_id]
            if record.level == "alone":
                solo = _solos(machine, plan, alone, workload, info, runs.get("linux_default"), views)
            else:
                wrote_alone = _build(machine, alone.id)
                try:
                    solo = _solos(machine, plan, alone, machine.workload(alone.id))
                finally:
                    if wrote_alone:
                        _unbuild(machine, alone.id)
    finally:
        for view in out.glob("solo.*.workload.json"):
            view.unlink()
        if wrote:
            _unbuild(machine, file_id)
    done = {"file": file_id, "key": key, "artifact": artifact, "duration_us": info.duration_us,
            "programs": {"daemon": machine.daemon.version, "simulator": machine.simulator.version,
                         "harness": harness_version()},
            "plan": plan.to_json(), "seconds": round(time.time() - started, 1), "runs": runs, "solo": solo}
    kept.write_text(json.dumps(done, indent=1, sort_keys=True) + "\n")
    return done


def select(index, patterns) -> List[str]:
    """The files of the index a list of ids or patterns names, in the index's order."""
    chosen = [fid for fid in index if any(fnmatch.fnmatchcase(fid, p) for p in patterns)]
    missing = [p for p in patterns if not any(fnmatch.fnmatchcase(fid, p) for fid in index)]
    if missing:
        raise RunError(f"no file of the index is named by {missing}")
    return chosen


def situations(index, files) -> List[List[str]]:
    """The files grouped by situation, the one with nothing else open first: a situation's files share
    their solo runs, so one worker runs them one after the other."""
    groups: Dict[str, List[str]] = {}
    for fid in files:
        groups.setdefault(index[fid].situation, []).append(fid)
    return [sorted(g, key=lambda f: index[f].level != "alone") for g in groups.values()]


def _artifacts(machine) -> dict:
    manifest = machine.dataset_dir / "build.manifest.json"
    if not manifest.exists():
        return {}
    return json.loads(manifest.read_text())["artifacts"]


def _run_group(args):
    machine, plan, index_path, group, artifacts = args
    index = idx.load(index_path)
    out = []
    for fid in group:
        try:
            run_file(machine, plan, index, fid, artifacts.get(f"shapes-single/{fid}.workload.json"))
            out.append((fid, None))
        except (RunError, reader.TraceError, reader.WorkloadError, ValueError, OSError) as exc:
            out.append((fid, f"{type(exc).__name__}: {exc}"))
    return out


def run(machine, plan, index_path=idx.INDEX, workers=1, progress=None) -> Dict[str, Optional[str]]:
    """Every file of the plan: {file: None, or why it has no values}."""
    index = idx.load(index_path)
    files = select(index, plan.files)
    artifacts = {k: v for k, v in _artifacts(machine).items()
                 if k in {f"shapes-single/{f}.workload.json" for f in files}}
    where = machine.runs_dir / plan.name
    where.mkdir(parents=True, exist_ok=True)
    (where / "plan.json").write_text(json.dumps({"name": plan.name, "files": files, **plan.to_json()}, indent=1) + "\n")
    groups = [(machine, plan, index_path, g, artifacts) for g in situations(index, files)]
    results: Dict[str, Optional[str]] = {}
    if workers <= 1:
        for g in groups:
            for fid, why in _run_group(g):
                results[fid] = why
                if progress:
                    progress(fid, why or "done")
    else:
        import multiprocessing
        with multiprocessing.get_context("spawn").Pool(workers) as pool:
            for done in pool.imap_unordered(_run_group, groups):
                for fid, why in done:
                    results[fid] = why
                    if progress:
                        progress(fid, why or "done")
    return results
