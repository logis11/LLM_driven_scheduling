#!/bin/bash
# Two typed jobs at once, each in a terminal of its own, recorded while both run (14.9 spec, decision 17).
# Usage: run-two-typed.sh WHERE
#   terminal  two windows of the terminal application, the second opened with Ctrl+Shift+N
#   editor    two terminals of VS Code's built-in panel, the second opened with Ctrl+Shift+`
# `make -j8` in the first, `HandBrakeCLI` in the second. Records records/job-two-typed-WHERE.json 15 s after the
# second starts. The session is one logged in at the login screen; the VM is ../../task-14.5-to-14.8-…/README.md's.
set -euo pipefail
WHERE=$1
HERE="$(cd "$(dirname "$0")" && pwd)"
REC="$HERE/../../task-14.5-to-14.8-the-datasets-material/scripts/desktop-record"
VM_DIR=${VM_DIR:-$HOME/vms/ubuntu-2404-desktop-arm64}
SHOT=${SHOT:-/tmp}
V() { python3 "$VM_DIR/vmctl.py" "$@" >/dev/null; }
SSH=(ssh -i "$VM_DIR/vm_key" -p 2222 -o UserKnownHostsFile="$VM_DIR/known_hosts" desktop-user@127.0.0.1)
if [ "$WHERE" = terminal ]; then V click 33 580; sleep 5; else V click 33 132; sleep 16; V key ctrl-grave_accent; sleep 6; fi
V type "cd ~/linux-6.6"; V key ret; sleep 1; V type "make -j8"; V key ret; sleep 3
if [ "$WHERE" = terminal ]; then V key ctrl-shift-n; else V key ctrl-shift-grave_accent; fi
sleep 5
V type "cd ~"; V key ret; sleep 1; V type "HandBrakeCLI -i input.mp4 -o output-two.mp4"; V key ret; sleep 15
python3 "$VM_DIR/vmctl.py" shot "$SHOT/two-$WHERE.png" >/dev/null
OUT="$HERE/../records/job-two-typed-$WHERE.json"
"${SSH[@]}" "echo recorder | sudo -S -p '' python3 /home/desktop-user/snapshot.py job-two-typed-$WHERE" > "$OUT"
python3 "$REC/chain.py" "$OUT" '^(make -j8|HandBrakeCLI)' --first 2>/dev/null || true
python3 "$REC/chain.py" "$OUT" '^(make|HandBrakeCLI) ' --first
