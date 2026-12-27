#!/usr/bin/env python3
"""backup_now_run.py <out dir> <phase> -- <session command...> — the "Back Up Now" job's driver (14.8), run on the
harness CPUs.

Starts the session command — the user's session bus on the measured CPU, the keyring unlocked and Déjà Dup's window
opened in it (dejadup-session.sh window) — waits for the window and ten seconds of quiet after it, and presses the
"Back Up Now" button by its mnemonic, Alt+B (data/ui/OverviewPage.ui: `_Back Up Now`, use_underline). The button's
action runs the backup in the window's own process (app/main.vala, backup_full(false)), which stays open after it: the
job is from the press to the exit of the last duplicity, the backup's verify, taken once no duplicity has run for 30 s.
Both go to window.<phase>.json on the monotonic clock, which analyze.py cuts the process's rows to. Writes run.json in
dejadup_run.py's form. Exit status: 0 the backup ran; 2 no window; 3 no duplicity within 60 s of the press; 4 still
running at the cap.
"""

import json
import os
import subprocess
import sys
import time

from dejadup_run import CAP_S, PROGRAM, comms, out_of, pids_named, read, stamp
from kdenlive_export import geometry, xdo

QUIET_S = 30


def main():
    a = sys.argv[1:]
    out, phase, cmd = a[0], a[1], a[a.index("--") + 1:]
    rec = {"steps": {}, "notes": [], "session": cmd, "children": []}

    def shot(name):
        subprocess.run(["import", "-window", "root", os.path.join(out, f"backup-now.{name}.png")], capture_output=True)

    def done(rc):
        rec["rc"] = rc
        json.dump(rec, open(os.path.join(out, "run.json"), "w"), indent=1)
        sys.exit(rc)

    rec["steps"]["session"] = stamp()
    subprocess.Popen(cmd, stdout=open(os.path.join(out, "dejadup.session.log"), "w"), stderr=subprocess.STDOUT,
                     stdin=subprocess.DEVNULL, start_new_session=True)
    wid, end = None, time.monotonic() + 180
    while wid is None and time.monotonic() < end:
        ids = [w for p in pids_named(PROGRAM) for w in xdo("search", "--onlyvisible", "--pid", str(p)).stdout.split()]
        wid = max(ids, key=lambda w: geometry(w)[2] * geometry(w)[3]) if ids else None
        time.sleep(0.25)
    if wid is None:
        shot("no-window")
        rec["notes"].append("no deja-dup window within 180 s")
        done(2)
    rec["steps"]["seen"] = stamp()
    pid = pids_named(PROGRAM)[0]
    time.sleep(10)
    rec["pid"] = pid
    rec["argv"] = [x.decode(errors="replace") for x in read(f"/proc/{pid}/cmdline").split(b"\0") if x]
    rec["comm"] = read(f"/proc/{pid}/comm").decode(errors="replace").strip()
    ppid = read(f"/proc/{pid}/stat").decode(errors="replace").rsplit(")", 1)[-1].split()[1]
    rec["ppid"], rec["parent_comm"] = ppid, read(f"/proc/{ppid}/comm").decode(errors="replace").strip()
    rec["policy"], rec["io_class"] = out_of("chrt", "-p", str(pid)), out_of("ionice", "-p", str(pid))
    rec["affinity"] = out_of("taskset", "-pc", str(pid))
    x, y, w, h = geometry(wid)
    rec["window"] = {"wid": wid, "geometry": [x, y, w, h]}
    xdo("mousemove", str(x + w // 2), str(y + 10))
    xdo("windowfocus", wid)
    time.sleep(1)
    shot("before")
    rec["steps"]["press"] = stamp()
    xdo("key", "alt+b")
    seen, last, cap, pictured = set(), None, time.monotonic() + CAP_S, False
    while True:
        now = stamp()
        alive = {p: c for p, c in comms().items() if c in ("duplicity", "gpg")}
        for p, c in alive.items():
            if p not in seen:
                seen.add(p)
                argv = [v.decode(errors="replace") for v in read(f"/proc/{p}/cmdline").split(b"\0") if v]
                rec["children"].append({"pid": p, "comm": c, "argv": argv, **now})
        if "duplicity" in alive.values():
            last = None
        elif seen and last is None:
            last = now
        t = time.monotonic()
        if not pictured and t > rec["steps"]["press"]["mono_ns"] / 1e9 + 20:
            shot("running")
            pictured = True
        if not seen and t > rec["steps"]["press"]["mono_ns"] / 1e9 + 60:
            shot("not-started")
            rec["notes"].append("no duplicity within 60 s of the press")
            done(3)
        if last and now["mono_ns"] - last["mono_ns"] > QUIET_S * 1e9:
            break
        if t > cap:
            shot("cap")
            rec["notes"].append(f"still running after {CAP_S} s")
            done(4)
        time.sleep(0.05)
    shot("after")
    rec["steps"]["gone"] = last
    json.dump({"start_mono_ns": rec["steps"]["press"]["mono_ns"], "end_mono_ns": last["mono_ns"]},
              open(os.path.join(out, f"window.{phase}.json"), "w"))
    done(0)


if __name__ == "__main__":
    main()
