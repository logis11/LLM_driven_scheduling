#!/usr/bin/env python3
"""The second RQ0 gate run's launcher (12.7 spec, decisions 1, 2, 4, 5, 6, 8 and 9): the second RQ0 gate spec's
full matrix through `harness/tools/run.py` on the machine configuration's real programs, the blind reading chained
to its finish. A copy of the first run's launcher (`_dev/research/jioh/task-10.5-the-rq0-run/rq0_run.py`), which
stays as it ran. Run from the repository root:

    python3 _dev/research/jioh/task-12.7-the-second-rq0-gate-run/rq0_run.py start --detach
    python3 _dev/research/jioh/task-12.7-the-second-rq0-gate-run/rq0_run.py resume --detach
    python3 _dev/research/jioh/task-12.7-the-second-rq0-gate-run/rq0_run.py stop --cause TEXT
    python3 _dev/research/jioh/task-12.7-the-second-rq0-gate-run/rq0_run.py status
    python3 _dev/research/jioh/task-12.7-the-second-rq0-gate-run/rq0_run.py open

`--detach` (decision 2) starts the launcher again in a session and process group of its own, its standard input
closed and its output appended to `runs/<experiment>.launcher.log`, and returns: no terminal, tunnel or Claude
session holds it. While it lives, `caffeinate -i -s -m -w <its pid>` holds the machine awake — the runner and the
blind reading after it.

`start` refuses when a start is on record, when the experiment's directory, its cache or its sealed folder exists,
or the 12.6 smoke's outputs or cache (decision 1: the run is cold), when the harness, simulator, daemon or dataset
trees hold an uncommitted change, or with less free space than `--min-free-gb` (200.0, the 12.6 record's upper
disk projection).

`resume` starts a stopped run again from its own caches (decision 4) and refuses unless the trees of `harness`,
`simulator`, `daemon` and `dataset` at HEAD, the spec's hash, the machine configuration's hash and both program
versions equal the first start's. A commit that touches only `docs/` or `_dev/` leaves those trees as they were.

`stop` (decision 5) is the deliberate stop: the cause is written where the launcher reads it, the launcher is sent
SIGTERM, and it records the stop with that cause, its time and the runs finished.

While the run goes, the runner's progress lines are written to `runs/<experiment>.log`. At the first failed run
the runner is stopped (10.5 spec, decision 10). A run that takes more than `SLOW_MULTIPLE` times its file's slowest
run in the 12.6 smoke (`smoke-run-times.csv` beside this file, the smoke's first part) is flagged — time alone — in
`flags.jsonl` (10.5 spec, decision 11).

The verdict stays unread: the runner's standard output, which carries the verdict line, and its exit code go to
`runs/<experiment>.sealed/` and are never echoed; when the experiment finishes, those two files and the
experiment's `report.json`, `report.md` and `scores.csv` are set unreadable. Then the blind reading
(`blind_reading.py` beside this file) runs at once, unattended (decision 6), its output into the record folder.
`open` makes the sealed files readable and prints the verdict line — only once the blind reading has written
`blind-reading.json` and its outcome is `clear` or `answered` (decision 8); an answered reading is opened with
its settlement named. A reading that is not clear opens nothing.

Every start, stop, flag, reading and opening is a line in the record folder (`run/` beside this file):
`starts.jsonl` (time, kind, commit, trees, hashes, versions, workers, free space, the memory free percentage and
the swap in use), `stops.jsonl` (time, cause, runs finished), `flags.jsonl`, `readings.jsonl`, `opens.jsonl`."""
import argparse
import csv
import hashlib
import json
import os
import pathlib
import re
import shutil
import signal
import subprocess
import sys
import time

import yaml

HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE.parents[3]
SMOKE_TIMES = HERE / "smoke-run-times.csv"
# The 10.5 record's multiple: the largest ratio between one run's slowest and fastest time over the three smoke
# passes of 10.4 that built it, 6.0.
SLOW_MULTIPLE = 6.0
SEALED = ("report.json", "report.md", "scores.csv")
LINE = re.compile(r"^\[(\d+)/(\d+)\] ([^/ ]+)/(\S+) (.*)$")
BUILT = re.compile(r"in (\d+) s$")
TRACKED = ("harness", "simulator", "daemon", "dataset")
COLD = ("runs/second-gate-smoke", "runs/second-gate-smoke.cache")      # decision 1: deleted before the start
# Decision 8: the settlement an answered reading is opened with.
SETTLEMENT = "docs/memos/2026-11-27-the-compile-wait-and-the-starvation-net.md"


def now():
    return time.strftime("%Y-%m-%dT%H:%M:%S%z")


def sh(*argv):
    return subprocess.run(argv, capture_output=True, text=True, cwd=REPO).stdout.strip()


def sha(path):
    return hashlib.sha256(pathlib.Path(path).read_bytes()).hexdigest()


def append(path, doc):
    with open(path, "a", encoding="utf-8") as f:
        f.write(json.dumps(doc, ensure_ascii=False) + "\n")


def lines_of(path):
    return [json.loads(x) for x in path.read_text().splitlines()] if path.exists() else []


class Run:
    def __init__(self, args):
        self.args = args
        self.spec = (REPO / args.spec).resolve()
        self.machine = (REPO / args.machine).resolve()
        self.record = (REPO / args.record).resolve()
        self.min_free_gb = args.min_free_gb
        self.smoke_times = (REPO / args.smoke_times).resolve()
        self.cold = [REPO / p for p in (args.cold if args.cold is not None else COLD)]
        m = yaml.safe_load(self.machine.read_text())
        self.machine_doc = m
        runs_dir = pathlib.Path(m["runs_dir"])
        self.runs_dir = runs_dir if runs_dir.is_absolute() else REPO / runs_dir
        cache = pathlib.Path(m["cache_dir"])
        self.cache_dir = cache if cache.is_absolute() else REPO / cache
        self.experiment = yaml.safe_load(self.spec.read_text())["experiment"]
        self.exp_dir = self.runs_dir / self.experiment
        self.log = self.runs_dir / f"{self.experiment}.log"
        self.launcher_log = self.runs_dir / f"{self.experiment}.launcher.log"
        self.sealed_dir = self.runs_dir / f"{self.experiment}.sealed"
        self.pidfile = self.record / "running.pid"
        self.stopfile = self.record / "stop-cause.txt"

    # ---------------------------------------------------------------- what a start is held to
    def trees(self):
        return {t: sh("git", "rev-parse", f"HEAD:{t}") for t in TRACKED}

    def identity(self):
        m = self.machine_doc
        return {"trees": self.trees(), "spec_sha256": sha(self.spec), "machine_sha256": sha(self.machine),
                "simulator": m["simulator"]["version"], "daemon": m["daemon"]["version"]}

    def free_gb(self):
        probe = self.runs_dir if self.runs_dir.exists() else self.runs_dir.parent
        return round(shutil.disk_usage(probe).free / 1e9, 1)

    def start_doc(self, kind):
        m = self.machine_doc
        pressure = sh("memory_pressure").splitlines()
        return {"started": now(), "kind": kind, "commit": sh("git", "rev-parse", "HEAD"), **self.identity(),
                "workers": m.get("workers", 1), "heavy_workers": m.get("heavy_workers", 1),
                "heavy_mb": m.get("heavy_mb", 50), "free_gb": self.free_gb(),
                "memory_free": pressure[-1] if pressure else "", "swap": sh("sysctl", "-n", "vm.swapusage"),
                "pid": os.getpid()}

    def finished_runs(self):
        """The runs the log's progress lines name as finished and not failed, each once."""
        done = set()
        if self.log.exists():
            for line in self.log.read_text(errors="replace").splitlines():
                m = LINE.match(line)
                if m and not m.group(5).startswith("FAILED"):
                    done.add((m.group(3), m.group(4)))
        return len(done)

    def running_pid(self):
        if self.pidfile.exists():
            pid = int(self.pidfile.read_text())
            try:
                os.kill(pid, 0)
            except OSError:
                return None
            return pid
        return None

    def refuse_if_running(self):
        pid = self.running_pid()
        if pid:
            sys.exit(f"refused: a launcher is running (pid {pid})")
        self.pidfile.unlink(missing_ok=True)

    def refuse_if_dirty(self):
        dirty = sh("git", "status", "--porcelain", "--", *TRACKED)
        if dirty:
            sys.exit(f"refused: uncommitted changes under {', '.join(TRACKED)}:\n{dirty}")

    # ---------------------------------------------------------------- start, resume, stop
    def start(self):
        self.refuse_if_running()
        if (self.record / "starts.jsonl").exists():
            sys.exit(f"refused: {self.record / 'starts.jsonl'} holds a start; `resume` continues that run")
        for path in (self.exp_dir, self.cache_dir, self.sealed_dir, *self.cold):
            if path.exists():
                sys.exit(f"refused: {path} exists; the run is cold")
        self.refuse_if_dirty()
        free = self.free_gb()
        if free < self.min_free_gb:
            sys.exit(f"refused: {free} GB free, under {self.min_free_gb} GB")
        self.record.mkdir(parents=True, exist_ok=True)
        return self.detach("start") if self.args.detach else self.go("start")

    def resume(self):
        self.refuse_if_running()
        starts = lines_of(self.record / "starts.jsonl")
        if not starts:
            sys.exit(f"refused: no start on record in {self.record}")
        first, here = starts[0], self.identity()
        differs = [f"{k}: {first[k]} at the first start, {here[k]} now" for k in here if first[k] != here[k]]
        if differs:
            sys.exit("refused: not the same run —\n  " + "\n  ".join(differs))
        self.refuse_if_dirty()
        if (self.sealed_dir / "exit-code").exists():
            sys.exit("refused: the run finished; nothing to resume")
        if not self.args.detach and len(lines_of(self.record / "stops.jsonl")) < len(starts):
            append(self.record / "stops.jsonl",                           # the last start left no stop: the
                   {"stopped": now(), "cause": "no stop was recorded: the launcher did not end by itself; "
                    "cause unknown, recorded at the resume", "runs_finished": self.finished_runs()})
        return self.detach("resume") if self.args.detach else self.go("resume")

    def detach(self, command):
        """The same command again, in a session of its own, its output to the launcher log (decision 2)."""
        argv = [sys.executable, str(pathlib.Path(__file__).resolve()), command, *self.passthrough()]
        self.runs_dir.mkdir(parents=True, exist_ok=True)
        with open(self.launcher_log, "a") as out:
            proc = subprocess.Popen(argv, cwd=REPO, stdin=subprocess.DEVNULL, stdout=out, stderr=subprocess.STDOUT,
                                    start_new_session=True, close_fds=True)
        for _ in range(50):                      # until the child has written its start, or has refused
            time.sleep(0.2)
            if proc.poll() is not None:
                sys.exit(f"the detached {command} ended at once (exit {proc.returncode}); see {self.launcher_log}")
            if self.running_pid() == proc.pid:
                break
        print(f"{command} detached: pid {proc.pid}, process group {proc.pid}; "
              f"log {self.log}, launcher log {self.launcher_log}, record {self.record}")
        return 0

    def passthrough(self):
        a = self.args
        out = ["--spec", str(self.spec), "--machine", str(self.machine), "--record", str(self.record),
               "--min-free-gb", str(a.min_free_gb), "--smoke-times", str(self.smoke_times),
               "--reading-workers", str(a.reading_workers)]
        if a.cold is not None:
            out += ["--cold", *a.cold]
        if a.no_reading:
            out.append("--no-reading")
        return out

    def stop(self, cause):
        pid = self.running_pid()
        if not pid:
            sys.exit("no launcher is running")
        self.stopfile.write_text(cause)
        os.kill(pid, signal.SIGTERM)
        for _ in range(600):
            if self.running_pid() is None:
                break
            time.sleep(0.5)
        last = lines_of(self.record / "stops.jsonl")[-1:]
        print(json.dumps(last[0] if last else {"stopped": "not yet recorded"}, ensure_ascii=False))
        return 0

    def status(self):
        starts, stops = lines_of(self.record / "starts.jsonl"), lines_of(self.record / "stops.jsonl")
        progress = [l for l in self.log.read_text(errors="replace").splitlines() if LINE.match(l)] \
            if self.log.exists() else []
        print(json.dumps({"running_pid": self.running_pid(), "starts": len(starts), "stops": len(stops),
                          "last_stop": stops[-1] if stops else None,
                          "last_progress": progress[-1] if progress else None,
                          "runs_finished": self.finished_runs(), "flags": len(lines_of(self.record / "flags.jsonl")),
                          "readings": lines_of(self.record / "readings.jsonl"), "free_gb": self.free_gb()},
                         indent=1, ensure_ascii=False))
        return 0

    # ---------------------------------------------------------------- the run
    def slowest(self):
        slow = {}
        if self.smoke_times.exists():
            with open(self.smoke_times, newline="") as f:
                for r in csv.DictReader(f):
                    slow[r["workload_id"]] = max(slow.get(r["workload_id"], 0.0), float(r["seconds"]))
        return slow

    def sealed_paths(self):
        return [self.exp_dir / n for n in SEALED] + [self.sealed_dir / "stdout.txt", self.sealed_dir / "exit-code"]

    def unseal(self):
        for path in self.sealed_paths():
            if path.exists():
                path.chmod(0o644)

    def seal(self):
        for path in self.sealed_paths():
            if path.exists():
                path.chmod(0o000)

    def hold_awake(self):
        """Decision 2: no idle, system or disk sleep while this launcher lives."""
        if shutil.which("caffeinate"):
            return subprocess.Popen(["caffeinate", "-i", "-s", "-m", "-w", str(os.getpid())],
                                    stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        return None

    def go(self, kind):
        append(self.record / "starts.jsonl", self.start_doc(kind))
        self.pidfile.write_text(str(os.getpid()))
        self.stopfile.unlink(missing_ok=True)
        awake = self.hold_awake()
        self.runs_dir.mkdir(parents=True, exist_ok=True)
        self.sealed_dir.mkdir(exist_ok=True)
        self.unseal()
        slow = self.slowest()
        argv = [sys.executable, str(REPO / "harness/tools/run.py"), "--spec", str(self.spec),
                "--machine", str(self.machine), "--root", str(REPO)]
        sealed_out = open(self.sealed_dir / "stdout.txt", "a")
        proc = subprocess.Popen(argv, cwd=REPO, stdin=subprocess.DEVNULL, stdout=sealed_out, stderr=subprocess.PIPE,
                                text=True, errors="replace", start_new_session=True)
        cause = {}

        def stop_group(why):
            cause.setdefault("cause", why)
            try:
                os.killpg(proc.pid, signal.SIGTERM)
            except ProcessLookupError:
                pass

        def on_signal(signum, _frame):
            given = self.stopfile.read_text().strip() if self.stopfile.exists() else ""
            stop_group(f"stopped deliberately: {given}" if given
                       else f"interrupted: the launcher took {signal.Signals(signum).name}")

        for s in (signal.SIGINT, signal.SIGTERM, signal.SIGHUP):
            signal.signal(s, on_signal)
        print(f"=== {kind} {now()}: pid {os.getpid()}, runner pid {proc.pid}", flush=True)
        with open(self.log, "a", encoding="utf-8") as log:
            log.write(f"=== {kind} {now()}\n")
            for line in proc.stderr:
                log.write(line)
                log.flush()
                m = LINE.match(line.rstrip("\n"))
                if not m:
                    continue
                wid, run, what = m.group(3), m.group(4), m.group(5)
                if what.startswith("FAILED"):
                    append(self.record / "flags.jsonl", {"time": now(), "flag": "failed run", "workload_id": wid,
                                                         "run": run, "line": what})
                    stop_group(f"a run failed: {wid}/{run}: {what}")
                    continue
                b = BUILT.search(what)
                if b and wid in slow and int(b.group(1)) > SLOW_MULTIPLE * slow[wid]:
                    append(self.record / "flags.jsonl",
                           {"time": now(), "flag": "slow run", "workload_id": wid, "run": run,
                            "seconds": int(b.group(1)), "file_slowest_smoke_seconds": slow[wid],
                            "multiple": SLOW_MULTIPLE})
                    print(f"  FLAGGED slow: {wid}/{run} {b.group(1)} s against {slow[wid]} s in the smoke", flush=True)
        try:
            code = proc.wait(timeout=30)
        except subprocess.TimeoutExpired:
            os.killpg(proc.pid, signal.SIGKILL)
            code = proc.wait()
        sealed_out.close()
        finished = code in (0, 2) and "cause" not in cause       # 0 and 2 differ by the verdict alone
        if finished:
            (self.sealed_dir / "exit-code").write_text(f"{code}\n")
            self.seal()
            why = "finished: every run and the end stages; the verdict line and the exit code sealed"
        else:
            why = cause.get("cause") or (f"the runner exited {code}: see the log's last lines" if code >= 0
                                         else f"the runner was ended by {signal.Signals(-code).name}")
        append(self.record / "stops.jsonl", {"stopped": now(), "cause": why, "runs_finished": self.finished_runs()})
        print(f"\n{why}; {self.finished_runs()} runs finished", flush=True)
        if finished and not self.args.no_reading:
            for s in (signal.SIGINT, signal.SIGTERM, signal.SIGHUP):
                signal.signal(s, signal.SIG_DFL)
            self.blind_reading()
        self.pidfile.unlink(missing_ok=True)
        self.stopfile.unlink(missing_ok=True)
        if awake:
            awake.terminate()
        return 0 if finished else 1

    def blind_reading(self):
        """Decision 6: chained to the finish, unattended; its output into the record folder."""
        t0 = now()
        argv = [sys.executable, str(HERE / "blind_reading.py"), "--experiment-dir", str(self.exp_dir),
                "--spec", str(self.spec), "--record", str(self.record), "--workers", str(self.args.reading_workers)]
        with open(self.record / "blind-reading.log", "w") as out:
            code = subprocess.run(argv, cwd=REPO, stdin=subprocess.DEVNULL, stdout=out, stderr=subprocess.STDOUT).returncode
        doc = self.record / "blind-reading.json"
        outcome = json.loads(doc.read_text())["outcome"] if doc.exists() else None
        append(self.record / "readings.jsonl", {"started": t0, "ended": now(), "exit": code, "outcome": outcome})
        print(f"the blind reading: {outcome or 'no output'} (exit {code}); {self.record / 'blind-reading.md'}", flush=True)

    # ---------------------------------------------------------------- the opening
    def open(self):
        reading = self.record / "blind-reading.json"
        if not reading.exists():
            sys.exit(f"refused: {reading} is absent; the blind reading comes first (12.7 spec, decision 6)")
        doc = json.loads(reading.read_text())
        if doc["outcome"] not in ("clear", "answered"):
            sys.exit(f"refused: the blind reading is {doc['outcome']}; a reading that is not clear opens nothing "
                     "(12.7 spec, decisions 6 and 8)")
        self.unseal()
        code = (self.sealed_dir / "exit-code").read_text().strip()
        settled = SETTLEMENT if doc["outcome"] == "answered" else ""
        append(self.record / "opens.jsonl", {"opened": now(), "blind_reading": doc["outcome"],
                                             "settled": settled, "exit_code": int(code)})
        print((self.sealed_dir / "stdout.txt").read_text(), end="")
        print(f"exit code {code}; the report: {self.exp_dir / 'report.md'}" + (f"; settled by {settled}" if settled else ""))
        return 0


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("command", choices=["start", "resume", "stop", "status", "open"])
    ap.add_argument("--detach", action="store_true")
    ap.add_argument("--cause", default=None)
    ap.add_argument("--spec", default="harness/experiments/rq0-second-gate.yaml")
    ap.add_argument("--machine", default=str(HERE / "machine.yaml"))
    ap.add_argument("--record", default=str(HERE / "run"))
    ap.add_argument("--min-free-gb", type=float, default=200.0)
    ap.add_argument("--smoke-times", default=str(SMOKE_TIMES))
    ap.add_argument("--cold", nargs="*", default=None, help="paths that must be absent at the start")
    ap.add_argument("--reading-workers", type=int, default=6)
    ap.add_argument("--no-reading", action="store_true")
    args = ap.parse_args()
    run = Run(args)
    if args.command == "start":
        return run.start()
    if args.command == "resume":
        return run.resume()
    if args.command == "stop":
        if not args.cause:
            sys.exit("`stop` takes --cause TEXT (12.7 spec, decision 5)")
        return run.stop(args.cause)
    if args.command == "status":
        return run.status()
    return run.open()


if __name__ == "__main__":
    sys.exit(main())
