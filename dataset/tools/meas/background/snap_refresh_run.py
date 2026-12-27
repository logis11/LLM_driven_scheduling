#!/usr/bin/env python3
"""snap_refresh_run.py <out dir> <phase> <snap> — the snap refresh's driver (14.8), run as root on the harness CPUs.

Starts snapd, waits until it answers and twenty seconds more, its start's own work over, asks it on its socket to
refresh the snap (POST /v2/snaps, the request `snap refresh` makes), and reads the change until it ends. The job is the
daemon's work from the change's spawn time to its ready time, as snapd records them: written to window.<phase>.json on
the monotonic clock, which analyze.py cuts the daemon's rows to. Writes snap_refresh_run.json: the change with its
tasks, and every other change of the phase. Exit status: 0 the refresh ended Done; 1 it ended otherwise; 2 snapd did
not answer or refused; 3 the change did not end within 3600 s.
"""

import datetime
import http.client
import json
import os
import re
import socket
import subprocess
import sys
import time

SETTLE_S = 20


class Snapd(http.client.HTTPConnection):
    def __init__(self):
        super().__init__("localhost", timeout=20)

    def connect(self):
        self.sock = socket.socket(socket.AF_UNIX)
        self.sock.settimeout(20)
        self.sock.connect("/run/snapd.socket")


def ask(method, path, body=None):
    """snapd's answer, or None while it does not answer."""
    try:
        c = Snapd()
        c.request(method, path, json.dumps(body) if body else None, {"Content-Type": "application/json"} if body else {})
        return json.loads(c.getresponse().read())
    except (OSError, ValueError, http.client.HTTPException):
        return None


def real_ns(stamp):
    """An RFC 3339 time with up to nine digits of a second, in ns since the epoch."""
    m = re.fullmatch(r"(\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d)(?:\.(\d{1,9}))?(Z|[+-]\d\d:\d\d)", stamp)
    t = datetime.datetime.fromisoformat(m.group(1) + ("+00:00" if m.group(3) == "Z" else m.group(3)))
    return int(t.timestamp()) * 10**9 + int((m.group(2) or "0").ljust(9, "0"))


def main():
    out, phase, snap = sys.argv[1], sys.argv[2], sys.argv[3]
    rec = {}

    def done(rc):
        rec["rc"] = rc
        json.dump(rec, open(os.path.join(out, "snap_refresh_run.json"), "w"), indent=1)
        sys.exit(rc)

    began = time.time_ns()
    rec["start"] = {"mono_ns": time.monotonic_ns(), "real_ns": began}
    subprocess.run(["systemctl", "start", "snapd.socket", "snapd.service"], check=False)
    end = time.monotonic() + 120
    while ask("GET", "/v2/system-info") is None:
        if time.monotonic() > end:
            done(2)
        time.sleep(0.5)
    time.sleep(SETTLE_S)
    rec["answer"] = ask("POST", "/v2/snaps", {"action": "refresh", "snaps": [snap]})
    cid = (rec["answer"] or {}).get("change")
    if not cid:
        done(2)
    change, end = None, time.monotonic() + 3600
    while time.monotonic() < end:
        change = (ask("GET", f"/v2/changes/{cid}") or {}).get("result") or change
        if change and change.get("ready"):
            break
        time.sleep(0.5)
    rec["change"] = change
    rec["others"] = [c for c in (ask("GET", "/v2/changes?select=all") or {}).get("result") or []
                     if c["id"] != cid and real_ns(c["spawn-time"]) >= began]
    if not (change and change.get("ready")):
        done(3)
    offset = time.monotonic_ns() - time.time_ns()
    json.dump({"start_mono_ns": real_ns(change["spawn-time"]) + offset, "end_mono_ns": real_ns(change["ready-time"]) + offset},
              open(os.path.join(out, f"window.{phase}.json"), "w"))
    done(0 if change.get("status") == "Done" else 1)


if __name__ == "__main__":
    main()
