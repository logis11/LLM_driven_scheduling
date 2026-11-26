#!/bin/bash
# 12.6's pre-run smoke (_dev/docs/spec/jioh/task-12.6-the-pre-run-smoke-and-the-cost-response.md, decisions 14–18):
# the daemon check, then the first part — the second RQ0 gate spec's run list at seed count 2, 1,026 runs, on the
# real simulator and daemon from an empty cache, the runner's stdout and exit code sealed — then the second part, the
# coverage runs. Run from the repository root, detached:
#
#     nohup bash _dev/research/jioh/task-12.6-the-pre-run-smoke-and-the-cost-response/smoke.sh \
#         > runs/second-gate-smoke.launcher.log 2>&1 &
#
# Writes start.json (date, commit, versions, workers, free space) and, per step, its start, end and outcome to
# steps.jsonl beside this file; the first part under runs/second-gate-smoke/, its progress lines (stderr) in
# runs/second-gate-smoke.log, its stdout and exit code in runs/second-gate-smoke.sealed/, which nothing opens.
set -u
HERE=_dev/research/jioh/task-12.6-the-pre-run-smoke-and-the-cost-response
MACHINE=runs/second-gate-smoke.machine.yaml
SPEC=runs/second-gate-smoke.spec.yaml
SEALED=runs/second-gate-smoke.sealed
if [ -e runs/second-gate-smoke ] || [ -e runs/second-gate-smoke.cache ] || [ -e runs/second-gate-smoke-coverage ] \
   || [ -e "$SEALED" ]; then
  echo "a smoke's output exists: the smoke starts from an empty cache and empty folders" >&2; exit 1
fi
FREE_KB=$(df -k . | tail -1 | awk '{print $4}')
python3 - "$FREE_KB" "$MACHINE" > "$HERE/start.json" <<'PY'
import hashlib, json, subprocess, sys, time, yaml
m = yaml.safe_load(open(sys.argv[2]))
git = lambda *a: subprocess.run(["git", *a], capture_output=True, text=True).stdout.strip()
print(json.dumps({"started": time.strftime("%Y-%m-%dT%H:%M:%S%z"), "commit": git("rev-parse", "HEAD"),
                  "dirty": bool(git("status", "--porcelain", "harness/tools", "daemon", "simulator/src")),
                  "simulator": m["simulator"]["version"], "daemon": m["daemon"]["version"],
                  "workers": m["workers"], "heavy_workers": m["heavy_workers"], "heavy_mb": m["heavy_mb"],
                  "table_sha256": hashlib.sha256(open("daemon/driver-table/calibrated.yaml", "rb").read()).hexdigest(),
                  "free_kb": int(sys.argv[1]), "free_gb": round(int(sys.argv[1]) * 1024 / 1e9, 1)}, indent=1))
PY
cat "$HERE/start.json"
step() {  # step NAME — writes its start and its end, with the exit code unless the step is sealed
  printf '{"step": "%s", "%s": "%s"%s}\n' "$1" "$2" "$(date +%Y-%m-%dT%H:%M:%S%z)" "${3:-}" >> "$HERE/steps.jsonl"
}
step daemon-check started
python3 "$HERE/daemon_check.py" --machine "$MACHINE" --spec "$SPEC" > runs/second-gate-smoke-daemon-check.log 2>&1
step daemon-check ended ", \"exit\": $?"
mkdir -p "$SEALED"
step part-1 started
python3 harness/tools/run.py --spec "$SPEC" --machine "$MACHINE" --seed-count 2 --experiment second-gate-smoke \
  > "$SEALED/stdout" 2> runs/second-gate-smoke.log
echo $? > "$SEALED/exit"
step part-1 ended
step part-2 started
python3 "$HERE/coverage.py" --machine "$MACHINE" > runs/second-gate-smoke-coverage.log 2>&1
step part-2 ended ", \"exit\": $?"
