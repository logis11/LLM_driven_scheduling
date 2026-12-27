#!/bin/bash
# Snapshot the machine every INTERVAL seconds from the moment a process named NAME
# exists until none has for five seconds — for a run the user starts at the screen
# (sub-task 14.8). Run inside the guest as root, before the start:
#     sudo bash poll-process.sh NAME LABEL INTERVAL [WAIT]
# Writes /tmp/LABEL/N.json, N from 1.
NAME=$1 LABEL=$2 INTERVAL=$3 WAIT=${4:-600}
mkdir -p "/tmp/$LABEL"
end=$((SECONDS + WAIT))
until pgrep -x "$NAME" > /dev/null; do [ $SECONDS -ge $end ] && { echo "no $NAME in $WAIT s"; exit 1; }; sleep 0.1; done
i=0 last=$SECONDS
while [ $((SECONDS - last)) -lt 5 ]; do
  if pgrep -x "$NAME" > /dev/null; then
    last=$SECONDS i=$((i + 1))
    python3 /home/desktop-user/snapshot.py "$LABEL-$i" > "/tmp/$LABEL/$i.json"
  fi
  sleep "$INTERVAL"
done
echo "$i snapshots"
