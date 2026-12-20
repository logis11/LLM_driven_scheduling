#!/bin/bash
# Tracker's index after `tracker3 reset --filesystem`, the miner started by its
# user unit, the machine snapshotted every INTERVAL seconds until Tracker reports
# its index complete — record.sh's two snapshots held the miner alone, where the
# measurement record holds the extractor processes it starts. Run inside the
# guest as the desktop user, from a session that holds the user's service manager:
#     bash poll-index.sh LABEL INTERVAL [MAX]
# Writes /tmp/LABEL/N.json, N from 1 (snapshot.py run as root through sudo).
LABEL=$1 INTERVAL=$2 MAX=${3:-3000}
mkdir -p "/tmp/$LABEL"
tracker3 reset --filesystem
sleep 2
systemctl --user start tracker-miner-fs-3.service
sleep 0.3
i=0
while :; do
  i=$((i + 1))
  echo recorder | sudo -S -p '' python3 /home/desktop-user/snapshot.py "$LABEL-$i" > "/tmp/$LABEL/$i.json"
  [ "$i" -ge "$MAX" ] && break
  if [ $((i % 10)) -eq 0 ] && tracker3 status 2>/dev/null | grep -q "indexing complete"; then break; fi
  sleep "$INTERVAL"
done
echo "$i snapshots; $(tracker3 status 2>&1 | tail -1)"
