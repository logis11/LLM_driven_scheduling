#!/bin/bash
# Spec decision 7: start a program whose subtree differed (decision 4) again in
# the same virtual machine, the way the measurement harness started it — its
# command line as the 9.11 class census records it — and record it.
# Usage: run-as-harness.sh NAME     NAME: code | thunderbird | gimp
# The command line is typed in a gnome-terminal opened from the dock, so the
# program reaches the session's display and bus; its parent is that shell, and
# its own subtree is what is compared.
set -euo pipefail
NAME=$1
HERE="$(cd "$(dirname "$0")" && pwd)"
VM_DIR=${VM_DIR:-$HOME/vms/ubuntu-2404-desktop-arm64}
V() { python3 "$VM_DIR/vmctl.py" "$@" >/dev/null; }
case $NAME in
  code) CMD='code --no-sandbox --disable-gpu --user-data-dir=/tmp/vscode-data --disable-workspace-trust --skip-welcome --skip-release-notes /tmp/project /tmp/project/source/index.ts' ;;
  thunderbird) CMD='thunderbird --profile /tmp/tbprofile -compose to=someone@example.invalid,subject=measure,body=measure' ;;
  gimp) CMD='gimp --no-splash --new-instance -b '"'"'(plug-in-script-fu-server RUN-NONINTERACTIVE "127.0.0.1" 10008 "")'"'"' /tmp/photo.png' ;;
esac
"$HERE/stop-app-scopes.sh" baseline /tmp/scopes-harness.txt
V click 33 580; sleep 6
V type "$CMD"; V key ret
sleep 60
"$HERE/record.sh" "app-$NAME-as-harness"
"$HERE/stop-app-scopes.sh" stop /tmp/scopes-harness.txt || true
sleep 5
