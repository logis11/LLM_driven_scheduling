#!/bin/bash
# Take one snapshot of the guest's process tree over SSH.
# Usage: record.sh LABEL     -> records/LABEL.json (+ LABEL.session.txt)
# VM_DIR holds the VM's key and known_hosts (default ~/vms/ubuntu-2404-desktop-arm64).
set -euo pipefail
LABEL=$1
HERE="$(cd "$(dirname "$0")" && pwd)"
OUT="$HERE/../../records"
VM_DIR=${VM_DIR:-$HOME/vms/ubuntu-2404-desktop-arm64}
mkdir -p "$OUT"
SSH=(ssh -i "$VM_DIR/vm_key" -p 2222 -o UserKnownHostsFile="$VM_DIR/known_hosts" desktop-user@127.0.0.1)
"${SSH[@]}" "echo recorder | sudo -S -p '' python3 /home/desktop-user/snapshot.py '$LABEL'" > "$OUT/$LABEL.json"
"${SSH[@]}" 'loginctl list-sessions --no-legend; for s in $(loginctl list-sessions --no-legend | awk "{print \$1}"); do loginctl show-session "$s" -p Id -p Type -p Class -p Service -p Leader -p Remote; done' > "$OUT/$LABEL.session.txt"
python3 - "$OUT/$LABEL.json" <<'EOF'
import json, sys
d = json.load(open(sys.argv[1]))
ps = d["processes"]
print(f'{d["label"]}: {len(ps)} processes, {sum(not p["kernel_thread"] for p in ps)} with a command line, uptime {d["uptime_s"]:.0f}s')
EOF
