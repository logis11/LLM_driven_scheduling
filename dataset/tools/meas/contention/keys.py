#!/usr/bin/env python3
"""keys.py <stream.jsonl> <start_s> <seconds> <out.jsonl> — type one stretch of a recorded stream into the window under
the pointer, each key one XTEST press and release from this one process, at its recorded gap.

run.py runs it at a real-time priority: a keyboard's interrupt does not queue behind the desktop's load. One row per
key: its due and sent time on CLOCK_MONOTONIC, in seconds."""

import json
import sys
import time

from Xlib import X, XK, display
from Xlib.ext import xtest

sys.path.insert(0, __file__.rsplit("/", 1)[0])
from stream import key_times  # noqa: E402

KEYS = list("abcdefghijklmnopqrstuvwxyz") + ["space"]   # probe/replay_stream.py's letter cycle: timing only


def main():
    path, start, seconds, out = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]), sys.argv[4]
    times = [t - start for t in key_times(path) if start <= t < start + seconds]
    d = display.Display()
    codes = [d.keysym_to_keycode(XK.string_to_keysym(k)) for k in KEYS]
    rows, t0 = [], time.monotonic()
    for n, t in enumerate(times):
        while (left := t0 + t - time.monotonic()) > 0:
            time.sleep(left)
        sent = time.monotonic()
        for kind in (X.KeyPress, X.KeyRelease):
            xtest.fake_input(d, kind, codes[n % len(codes)])
        d.flush()
        rows.append({"due": t0 + t, "sent": sent})
    d.sync()
    time.sleep(max(0.0, t0 + seconds - time.monotonic()))
    with open(out, "w") as f:
        f.writelines(json.dumps(r) + "\n" for r in rows)


if __name__ == "__main__":
    main()
