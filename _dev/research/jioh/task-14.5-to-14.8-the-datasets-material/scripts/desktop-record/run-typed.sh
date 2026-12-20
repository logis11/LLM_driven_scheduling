#!/bin/bash
# Carry out one typed job's start and record it twice while it runs.
# Usage: run-typed.sh JOB WHERE
#   JOB   build | mnist | archive | transcode
#   WHERE terminal (gnome-terminal, opened from the dock)
#         editor   (VS Code from the dock, its built-in terminal opened with Ctrl+`)
# Records records/job-JOB-WHERE-a.json at 15 s and -b.json 60 s later; the
# difference of the two gives the terminal's CPU time over the 60 s
# (spec decision 9). Then interrupts the job and closes what it opened.
set -euo pipefail
JOB=$1 WHERE=$2
HERE="$(cd "$(dirname "$0")" && pwd)"
VM_DIR=${VM_DIR:-$HOME/vms/ubuntu-2404-desktop-arm64}
V() { python3 "$VM_DIR/vmctl.py" "$@" >/dev/null; }
case $JOB in
  build)     CD="cd ~/linux-6.6";               CMD="make -j8" ;;
  mnist)     CD="cd ~/pytorch-examples/mnist && source ~/venv/bin/activate"; CMD="python main.py --save-model" ;;
  archive)   CD="cd ~";                         CMD="7z a archive-$WHERE.7z linux-6.6 -mmt8" ;;
  transcode) CD="cd ~";                         CMD="HandBrakeCLI -i input.mp4 -o output-$WHERE.mp4" ;;
esac
"$HERE/stop-app-scopes.sh" baseline /tmp/scopes-typed.txt
if [ "$WHERE" = terminal ]; then
  V click 33 580; sleep 6
else
  V click 33 132; sleep 20
  V key ctrl-grave_accent; sleep 8
fi
V type "$CD"; V key ret; sleep 1
V type "$CMD"; V key ret
sleep 15
python3 "$VM_DIR/vmctl.py" shot "$VM_DIR/shots/job-$JOB-$WHERE.png" >/dev/null
"$HERE/record.sh" "job-$JOB-$WHERE-a"
sleep 60
"$HERE/record.sh" "job-$JOB-$WHERE-b"
V key ctrl-c; sleep 3
if [ "$WHERE" = terminal ]; then
  V type "exit"; V key ret; sleep 3
fi
"$HERE/stop-app-scopes.sh" stop /tmp/scopes-typed.txt
sleep 5
