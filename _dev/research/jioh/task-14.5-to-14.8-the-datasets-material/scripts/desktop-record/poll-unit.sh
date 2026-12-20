#!/bin/bash
# Start a system unit and snapshot the machine every INTERVAL seconds while it
# runs — for a run too short or too long to catch with record.sh's SSH round
# trips. Run inside the guest as root:
#     sudo bash poll-unit.sh UNIT LABEL INTERVAL [MAX]
# Writes /tmp/LABEL/N.json, N from 1, until the unit leaves "activating"/"active".
UNIT=$1 LABEL=$2 INTERVAL=$3 MAX=${4:-2000}
mkdir -p "/tmp/$LABEL"
systemctl start --no-block "$UNIT"
sleep 0.3
i=0
while s=$(systemctl is-active "$UNIT"); [ "$s" = activating ] || [ "$s" = active ]; do
  i=$((i + 1))
  python3 /home/desktop-user/snapshot.py "$LABEL-$i" > "/tmp/$LABEL/$i.json"
  [ "$i" -ge "$MAX" ] && break
  sleep "$INTERVAL"
done
echo "$i snapshots, unit $(systemctl is-active "$UNIT")"
