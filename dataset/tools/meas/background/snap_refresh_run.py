#!/usr/bin/env python3
"""snap_refresh_run.py <out dir> <phase> — the snap refresh's driver (14.8), run as root on the harness CPUs.

Starts snapd, whose record of its last refresh run.sh set two days back, and waits for the change snapd makes by
itself, of kind `auto-refresh`, to end, reading /v2/changes on snapd's socket. The job is the daemon's work from that
change's spawn time to its ready time, as snapd records them: written to window.<phase>.json on the monotonic clock,
which analyze.py cuts the daemon's rows to, so the daemon's own start is not in it. Exit status: 0 the refresh ended
Done; 1 it ended otherwise; 2 no refresh within 900 s; 3 it did not end within 3600 s.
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


class Snapd(http.client.HTTPConnection):
    def __init__(self):
        super().__init__("localhost", timeout=20)

    def connect(self):
        self.sock = socket.socket(socket.AF_UNIX)
        self.sock.settimeout(20)
        self.sock.connect("/run/snapd.socket")


def changes():
    try:
        c = Snapd()
        c.request("GET", "/v2/changes?select=all")
        return json.loads(c.getresponse().read()).get("result") or []
    except (OSError, ValueError, http.client.HTTPException):
        return []


def real_ns(stamp):
    """An RFC 3339 time with up to nine digits of a second, in ns since the epoch."""
    m = re.fullmatch(r"(\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d)(?:\.(\d{1,9}))?(Z|[+-]\d\d:\d\d)", stamp)
    t = datetime.datetime.fromisoformat(m.group(1) + ("+00:00" if m.group(3) == "Z" else m.group(3)))
    return int(t.timestamp()) * 10**9 + int((m.group(2) or "0").ljust(9, "0"))


def main():
    out, phase = sys.argv[1], sys.argv[2]
    rec = {}

    def done(rc):
        rec["rc"] = rc
        json.dump(rec, open(os.path.join(out, "snap_refresh_run.json"), "w"), indent=1)
        sys.exit(rc)

    began = time.time_ns()
    rec["start"] = {"mono_ns": time.monotonic_ns(), "real_ns": began}
    subprocess.run(["systemctl", "start", "snapd.socket", "snapd.service"], check=False)
    change, end = None, time.monotonic() + 900
    while time.monotonic() < end:
        new = [c for c in changes() if c["kind"] == "auto-refresh" and real_ns(c["spawn-time"]) >= began]
        if new:
            change = new[0]
            if len(new) > 1:
                rec["more_changes"] = len(new)
            if "seen" not in rec:
                rec["seen"] = time.monotonic_ns()
                end = time.monotonic() + 3600
            if change.get("ready"):
                break
        time.sleep(0.5)
    rec["change"] = change
    if change is None:
        done(2)
    if not change.get("ready"):
        done(3)
    offset = time.monotonic_ns() - time.time_ns()
    json.dump({"start_mono_ns": real_ns(change["spawn-time"]) + offset, "end_mono_ns": real_ns(change["ready-time"]) + offset},
              open(os.path.join(out, f"window.{phase}.json"), "w"))
    done(0 if change.get("status") == "Done" else 1)


if __name__ == "__main__":
    main()
