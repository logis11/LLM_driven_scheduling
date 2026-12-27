#!/bin/bash
# The refresh snapd starts by itself, the machine snapshotted every INTERVAL seconds
# from the moment its change appears until it ends (sub-task 14.8). Run inside the
# guest as root, before snapd's refresh is due:
#     sudo bash poll-snap-refresh.sh LABEL INTERVAL [WAIT]
# Writes /tmp/LABEL/N.json, N from 1, and /tmp/LABEL/changes.json, snapd's own record.
LABEL=$1 INTERVAL=$2 WAIT=${3:-900}
mkdir -p "/tmp/$LABEL"
changes() { python3 -c '
import http.client, json, socket, sys
c = http.client.HTTPConnection("localhost", timeout=10)
c.sock = socket.socket(socket.AF_UNIX)
c.sock.connect("/run/snapd.socket")
c.request("GET", "/v2/changes?select=all")
r = json.loads(c.getresponse().read()).get("result") or []
if sys.argv[1] == "all":
    print(json.dumps(r, indent=1))
else:
    r = sorted((x for x in r if x["kind"] == "auto-refresh"), key=lambda x: x["spawn-time"])
    print("none" if not r else "ended" if r[-1].get("ready") else "running")' "$1" 2>/dev/null; }
end=$((SECONDS + WAIT))
until [ "$(changes state)" = running ]; do
  [ $SECONDS -ge $end ] && { echo "no running refresh in $WAIT s: $(changes state)"; exit 1; }
  sleep 0.5
done
i=0
until [ "$(changes state)" = ended ]; do   # no answer while snapd restarts itself is not an end
  i=$((i + 1))
  python3 /home/desktop-user/snapshot.py "$LABEL-$i" > "/tmp/$LABEL/$i.json"
  [ $SECONDS -ge $((end + 3600)) ] && break
  sleep "$INTERVAL"
done
changes all > "/tmp/$LABEL/changes.json"
echo "$i snapshots"
