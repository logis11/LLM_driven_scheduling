"""extract.py ZIP RELEASE REGEX — extract the zip's members matching REGEX into sources/<release>/x-foreground/ and
print each run directory holding a report.json, with its app, repeat and the snapshots' processes.

python3 -I _dev/research/jioh/task-13.2-the-audit/model/foreground/extract.py <zip> <release> '<regex>'
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C  # noqa: E402

zp, release, rx = sys.argv[1:4]
names = C.members(zp, rx)
root = C.extract(zp, names, release)
dirs = sorted({os.path.dirname(os.path.join(root, n)) for n in names if n.endswith("report.json")})
for D in dirs:
    r = json.load(open(os.path.join(D, "report.json")))
    print("==", os.path.relpath(D, C.ROOT), r.get("app"), "r", r.get("repeat"), "rx", r.get("rx"))
    if "-v" in sys.argv:
        for pid, (comm, cmd) in sorted(C.snap_procs(D, "driven" if os.path.exists(os.path.join(D, "snap.driven.before.json")) else "op").items()):
            print("  ", pid, comm, cmd[:160])
