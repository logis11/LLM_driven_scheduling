#!/bin/bash
# 13.6's smoke (_dev/docs/spec/jioh/task-13.6-the-tuning-run-and-the-freeze.md, decision 12; the 12.4 spec, decision
# 21): the 160 tuning files once under the boot default through the tuning tool's full pipeline, read for guards,
# waits and cost alone, their scores unopened — before the second tuning procedure's commit. Run from the repository
# root on the home machine, detached:
#
#     nohup bash _dev/research/jioh/task-13.6-the-tuning-run/smoke.sh > runs/calibrated-table-second-tuning.smoke.launcher.log 2>&1 &
#
# Writes start.json and stop.json beside this file (date, commit, versions, workers, free space; exit code), the
# smoke's reading in smoke/ (smoke.json, smoke.md: per file its guards, its longest wait and its cost; the run's
# projection), its progress lines in runs/calibrated-table-second-tuning.smoke.log. No term is opened: the tool's
# smoke reads none.
set -u
HERE=_dev/research/jioh/task-13.6-the-tuning-run
MACHINE=runs/calibrated-table-second-tuning.machine.yaml
PROCEDURE=harness/experiments/calibrated-table-second-tuning.yaml
FREE_KB=$(df -k . | tail -1 | awk '{print $4}')
python3 - "$FREE_KB" "$MACHINE" > "$HERE/start.json" <<'PY'
import json, subprocess, sys, time, yaml
m = yaml.safe_load(open(sys.argv[2]))
git = lambda *a: subprocess.run(["git", *a], capture_output=True, text=True).stdout.strip()
print(json.dumps({"started": time.strftime("%Y-%m-%dT%H:%M:%S%z"), "commit": git("rev-parse", "HEAD"),
                  "dirty": git("status", "--porcelain", "harness/tools", "daemon", "simulator/src", "dataset"),
                  "simulator": m["simulator"]["version"], "daemon": m["daemon"]["version"],
                  "workers": m["workers"], "heavy_workers": m["heavy_workers"], "heavy_mb": m["heavy_mb"],
                  "free_gb": round(int(sys.argv[1]) / 1e6, 1)}, indent=1))
PY
caffeinate -is python3 harness/tools/tune.py --procedure "$PROCEDURE" --machine "$MACHINE" --smoke \
  --out-dir "$HERE/smoke" 2> runs/calibrated-table-second-tuning.smoke.log
CODE=$?
python3 -c "import json,sys,time; print(json.dumps({'stopped': time.strftime('%Y-%m-%dT%H:%M:%S%z'), 'exit': int(sys.argv[1])}, indent=1))" "$CODE" > "$HERE/stop.json"
exit $CODE
