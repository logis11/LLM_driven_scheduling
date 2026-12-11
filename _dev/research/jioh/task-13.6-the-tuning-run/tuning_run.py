#!/usr/bin/env python3
"""The second tuning run's launcher (13.6 spec, decision 12, carrying the 12.5 spec's decisions 1 and 2): the
committed second tuning procedure through `harness/tools/tune.py` on the machine configuration's real programs. Run from the repository root on the home
machine; it runs unattended:

    nohup python3 _dev/research/jioh/task-13.6-the-tuning-run/tuning_run.py start > /dev/null 2>&1 &
    nohup python3 _dev/research/jioh/task-13.6-the-tuning-run/tuning_run.py restart --cause "…" > /dev/null 2>&1 &
    nohup python3 _dev/research/jioh/task-13.6-the-tuning-run/tuning_run.py redo --defect "…" > /dev/null 2>&1 &
    python3 _dev/research/jioh/task-13.6-the-tuning-run/tuning_run.py status

`start` refuses unless the branch is `main` with nothing uncommitted, no start is on record, and the disk holds
`--min-free-gb`. It records the launch commit and the hashes of what the restart stamp covers — the harness package,
the tuning tool, the procedure and its schemas, the tuning set's manifest, the boot default, the machine
configuration and the two programs' versions — then runs the tool under `caffeinate`, the record's copies to
`harness/experiments/calibrated-table-second-tuning/` and the table at the procedure's path. `restart` (decision 2: a
machine cause — a killed process, a full disk, a restart of the machine) refuses unless every one of those hashes
equals the last launch's and none of their paths holds a change since its commit; the tool then reads every
finished run's kept outcome and runs the rest. `redo` (decision 2: anything else, a program defect, fixed, its pin
moved by a harness changelog entry naming it) launches again from a clean main, naming the defect; the tool reads a
kept outcome only under an equal stamp, so every run the fixed program changes runs again. Docs and `_dev/` work on
`main` go on meanwhile.

The tool's progress lines go to `runs/calibrated-table-second-tuning.log`; its standard output, which names the
table's SHA-256, to `runs/calibrated-table-second-tuning.stdout`. Every start, restart and stop is a line in `run/` beside this
file: `starts.jsonl` (time, kind, cause or defect, commit, hashes, versions, workers, free space) and `stops.jsonl` (time,
exit code, finished runs). `status` prints the last progress line and the record. Nothing here reads a quantity."""
import argparse
import hashlib
import json
import pathlib
import shutil
import subprocess
import sys
import time

import yaml

HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE.parents[3]
RECORD = HERE / "run"
PROCEDURE = "harness/experiments/calibrated-table-second-tuning.yaml"
MACHINE = "runs/calibrated-table-second-tuning.machine.yaml"
OUT_DIR = "harness/experiments/calibrated-table-second-tuning"
LOG = REPO / "runs" / "calibrated-table-second-tuning.log"
STDOUT = REPO / "runs" / "calibrated-table-second-tuning.stdout"
# What the restart stamp covers (decision 1), as paths in the tree: held still from the launch to the table. Docs
# (`*.md`) stay free to change on main meanwhile.
HELD = ("harness/tools/harness", "harness/tools/tune.py", "harness/experiments/calibrated-table-second-tuning.yaml",
        "harness/experiments/calibrated-table-tuning.yaml",
        "harness/experiments/schema", "harness/boot-defaults", "harness/scoring", "harness/guards",
        "dataset/build.tuning-set.manifest.json", "dataset/tuning-set.yaml", "dataset/tools", "simulator/src", "daemon",
        ":(exclude)*.md")


def now():
    return time.strftime("%Y-%m-%dT%H:%M:%S%z")


def git(*args) -> str:
    return subprocess.run(["git", "-C", str(REPO), *args], capture_output=True, text=True).stdout.strip()


def sha256(path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def hashes() -> dict:
    sys.path.insert(0, str(REPO / "harness" / "tools"))
    from harness.runner import harness_version
    proc = yaml.safe_load((REPO / PROCEDURE).read_text())
    machine = yaml.safe_load((REPO / MACHINE).read_text())
    return {"harness": harness_version(), "tune.py": sha256(REPO / "harness/tools/tune.py"),
            "procedure": sha256(REPO / PROCEDURE),
            "carried_from": sha256(REPO / "harness/experiments/calibrated-table-tuning.yaml"),
            "procedure_schema": sha256(REPO / "harness/experiments/schema/tuning-procedure.schema.json"),
            "record_schema": sha256(REPO / "harness/experiments/schema/tuning-record.schema.json"),
            "tuning_set": sha256(REPO / proc["pins"]["tuning_set"]["path"]),
            "boot_default": sha256(REPO / proc["pins"]["boot_default"]["path"]),
            "machine": sha256(REPO / MACHINE), "simulator_binary": sha256(REPO / machine["simulator"]["command"][0]),
            "daemon_source": sha256(REPO / "daemon/daemon.py"),
            "simulator": machine["simulator"]["version"], "daemon": machine["daemon"]["version"],
            "workers": machine.get("workers"), "heavy_workers": machine.get("heavy_workers")}


def lines(name):
    path = RECORD / name
    return [json.loads(x) for x in path.read_text().splitlines() if x.strip()] if path.is_file() else []


def append(name, doc):
    RECORD.mkdir(parents=True, exist_ok=True)
    with open(RECORD / name, "a") as f:
        f.write(json.dumps(doc, ensure_ascii=False) + "\n")


def finished() -> int:
    if not LOG.is_file():
        return 0
    last = 0
    with open(LOG, errors="replace") as f:
        for line in f:
            if line.startswith("["):
                last += 1
    return last


def launch(kind, cause, args):
    free_gb = round(shutil.disk_usage(REPO).free / 1e9, 1)
    start = {"time": now(), "kind": kind, "cause": cause, "commit": git("rev-parse", "HEAD"),
             "branch": git("rev-parse", "--abbrev-ref", "HEAD"), "hashes": hashes(), "free_gb": free_gb}
    append("starts.jsonl", start)
    cmd = ["caffeinate", "-is", sys.executable, "harness/tools/tune.py", "--procedure", PROCEDURE, "--machine", MACHINE,
           "--out-dir", OUT_DIR, "--write-table"]
    with open(LOG, "a") as err, open(STDOUT, "a") as out:
        err.write(f"# {kind} {start['time']} at {start['commit']}\n")
        err.flush()
        code = subprocess.run(cmd, cwd=REPO, stdout=out, stderr=err).returncode
    append("stops.jsonl", {"time": now(), "kind": kind, "exit": code, "progress_lines": finished()})
    return code


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("what", choices=("start", "restart", "redo", "status"))
    ap.add_argument("--cause", default=None)
    ap.add_argument("--defect", default=None)
    ap.add_argument("--min-free-gb", type=float, default=10.0)
    args = ap.parse_args()
    starts = lines("starts.jsonl")
    if args.what == "status":
        print(json.dumps({"starts": starts, "stops": lines("stops.jsonl"), "progress_lines": finished()}, indent=1))
        if LOG.is_file():
            print(subprocess.run(["tail", "-1", str(LOG)], capture_output=True, text=True).stdout.strip())
        return 0
    if shutil.disk_usage(REPO).free / 1e9 < args.min_free_gb:
        print(f"refused: less than {args.min_free_gb} GB free", file=sys.stderr)
        return 1
    if args.what == "start":
        if starts:
            print("refused: a start is on record; a stopped run is restarted", file=sys.stderr)
            return 1
        if git("rev-parse", "--abbrev-ref", "HEAD") != "main" or git("status", "--porcelain"):
            print("refused: the run launches from a clean main (decision 1)", file=sys.stderr)
            return 1
        return launch("start", None, args)
    if args.what == "redo":
        if not starts or not args.defect:
            print("refused: a redo follows a start and names its defect (decision 2)", file=sys.stderr)
            return 1
        if git("rev-parse", "--abbrev-ref", "HEAD") != "main" or git("status", "--porcelain"):
            print("refused: the run launches from a clean main (decision 1)", file=sys.stderr)
            return 1
        return launch("redo", args.defect, args)
    if not starts:
        print("refused: no start on record", file=sys.stderr)
        return 1
    if not args.cause:
        print("refused: a restart names its machine cause (decision 2)", file=sys.stderr)
        return 1
    last = starts[-1]
    now_h = hashes()
    moved = [k for k, v in last["hashes"].items() if now_h.get(k) != v]
    changed = git("diff", "--name-only", last["commit"], "--", *HELD) + git("status", "--porcelain", "--", *HELD)
    if moved or changed:
        print(f"refused: what the restart stamp covers changed since the launch — {moved} {changed}", file=sys.stderr)
        return 1
    return launch("restart", args.cause, args)


if __name__ == "__main__":
    sys.exit(main())
