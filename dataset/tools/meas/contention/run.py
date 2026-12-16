#!/usr/bin/env python3
"""run.py <A|B> <1|4> <repeat> [--seconds N] — one job of the headroom probe
(_dev/docs/plan/jioh/linux-headroom-probe.md), after setup.sh.

Situation A types a recorded stream into VS Code while linux-6.6 builds; situation B waits for a build while
HandBrakeCLI encodes. The job runs every condition of its situation once under the runner kernel's own scheduler, the
order one shuffled list rotated by the repeat, so over the repeats no condition keeps a position.

The CPU groups stand in for a systemd user session's. `probe-app.slice` (weight 100) holds each program in a scope of
its own with no CPU setting, so the programs share the slice's one group; `probe-background.slice` (weight 30) takes a
program in the `weight30` condition; `probe-session.slice` (weight 100) holds the display server and the key driver.
With one CPU, the two program slices hold the last CPU and the session slice the others; with four, nothing is pinned.

A key is timed inside VS Code's renderer, over its debugging port: a listener stamps when the main thread starts on the
key and when the frame after it has been handed over, and the browser's own Event Timing gives the time to the next
paint (in steps of 8 ms, and none under 16 ms). The renderer's clock is CLOCK_MONOTONIC with an offset read before and
after each condition, so a key's latency runs from the instant the driver sent it.

Output: $MEAS_OUT/result.json, every key and every counter; a summary on stdout and in the job's summary page.
"""

import argparse
import collections
import json
import os
import pathlib
import random
import shlex
import subprocess
import sys
import time
import urllib.request

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from stream import densest, key_times  # noqa: E402

OUT = pathlib.Path(os.environ.get("MEAS_OUT", "/tmp/meas"))
STREAMS = HERE.parents[2] / "meas" / "streams"
KERNEL = "/tmp/linux-6.6"
CG = pathlib.Path("/sys/fs/cgroup/probe.slice")
PORT = 9222
RAMP_S = 15          # design: the background runs this long before the first key, past make's serial start
SETTLE_S = 30        # campaign/run.sh's settle for code
# `-jn`: the build with as many jobs as the situation has CPUs, where every other condition builds with -j8
CONDITIONS = {"A": ["alone", "default", "nice19", "idle", "weight30", "default-jn", "nice19-jn"],
              "B": ["alone", "default", "nice19", "idle", "weight30", "both19"]}
PREFIX = {"nice19": "nice -n 19 ", "both19": "nice -n 19 ", "idle": "chrt --idle 0 "}

LISTENER = """(() => {
  if (window.__probe) return true;
  const p = window.__probe = {keys: [], paints: []};
  window.addEventListener('keydown', e => {
    const k = {ts: e.timeStamp, start: performance.now()};
    p.keys.push(k);
    requestAnimationFrame(() => {
      const c = new MessageChannel();
      c.port1.onmessage = () => { k.frame = performance.now(); };
      c.port2.postMessage(0);
    });
  }, true);
  new PerformanceObserver(l => {
    for (const x of l.getEntries()) if (x.name === 'keydown') p.paints.push({ts: x.startTime, duration: x.duration});
  }).observe({type: 'event', durationThreshold: 16});
  return true;
})()"""


def sh(cmd, check=False, **kw):
    return subprocess.run(cmd, shell=isinstance(cmd, str), capture_output=True, text=True, check=check, **kw)


# ---- the groups ----------------------------------------------------------------------------------------------------

def make_slices(cpus):
    last = os.cpu_count() - 1
    load, rest = (str(last), f"0-{last - 1}") if cpus == 1 else (None, None)
    for name, weight, allowed in (("probe-app", 100, load), ("probe-background", 30, load), ("probe-session", 100, rest)):
        text = f"[Slice]\nCPUWeight={weight}\n" + (f"AllowedCPUs={allowed}\n" if allowed else "")
        sh(["sudo", "tee", f"/run/systemd/system/{name}.slice"], input=text, check=True)
    sh("sudo systemctl daemon-reload && sudo systemctl start probe-app.slice probe-background.slice probe-session.slice", check=True)


class Scope:
    """A command in a scope of its own, as this user, under one of the probe's slices."""

    count = 0

    def __init__(self, name, slice_, command, rt=False):
        Scope.count += 1
        self.unit, self.slice = f"probe-{name}-{Scope.count}", slice_
        env = [f"{k}={os.environ[k]}" for k in ("HOME", "PATH", "USER", "LANG", "XDG_RUNTIME_DIR", "DBUS_SESSION_BUS_ADDRESS") if k in os.environ] + ["DISPLAY=:99"]
        self.log = open(OUT / f"{self.unit}.log", "w")
        self.proc = subprocess.Popen(
            ["sudo", "systemd-run", "--scope", "--quiet", "--collect", f"--unit={self.unit}", f"--slice={slice_}"]
            + (["chrt", "--fifo", "50"] if rt else [])
            + ["setpriv", f"--reuid={os.getuid()}", f"--regid={os.getgid()}", "--init-groups", "env", *env, "bash", "-c", command],
            stdout=self.log, stderr=subprocess.STDOUT, start_new_session=True)

    @property
    def dir(self):
        return CG / f"{self.slice}" / f"{self.unit}.scope"

    def alive(self):
        return self.proc.poll() is None

    def stop(self):
        sh(["sudo", "systemctl", "kill", "--signal=KILL", f"{self.unit}.scope"])
        self.proc.wait()
        self.log.close()


def read(path):
    try:
        return pathlib.Path(path).read_text().strip()
    except OSError:
        return None


def counters(scopes):
    """The host's CPU ticks and each scope's CPU time and CPU pressure, at one instant."""
    out = {"t": time.monotonic(), "stat": read("/proc/stat").splitlines()[: os.cpu_count() + 1]}
    for s in scopes:
        stat = dict(line.split() for line in (read(s.dir / "cpu.stat") or "").splitlines())
        out[s.unit] = {"usage_us": int(stat.get("usage_usec", 0)), "pressure": read(s.dir / "cpu.pressure")}
    return out


def placement(scopes):
    """What the kernel holds for the condition: the groups' weights, and each thread's nice and class in the scopes."""
    groups = {}
    for d in [CG / n for n in ("probe-app.slice", "probe-background.slice", "probe-session.slice")] + [s.dir for s in scopes]:
        groups[d.name] = {f: read(d / f) for f in ("cpu.weight", "cpu.idle", "cgroup.subtree_control", "cpuset.cpus.effective")}
    threads = collections.Counter()
    for line in sh("ps -eLo ni,cls,comm:16,cgroup:200 --no-headers").stdout.splitlines():
        ni, cls, rest = line.split(None, 2)
        for s in scopes:
            if s.unit + ".scope" in rest:
                threads[f"{s.unit} ni={ni} cls={cls}"] += 1
    return {"groups": groups, "threads": dict(threads)}


def cpu_report(before, after, scopes):
    wall = after["t"] - before["t"]
    a, b = ([int(v) for v in c["stat"][0].split()[1:]] for c in (before, after))
    d = [y - x for x, y in zip(a, b)]
    return {"wall_s": wall, "host_steal_share": d[7] / sum(d[:8]), "host_idle_share": (d[3] + d[4]) / sum(d[:8]),
            "cpu_s": {s.unit: (after[s.unit]["usage_us"] - before[s.unit]["usage_us"]) / 1e6 for s in scopes},
            "pressure": {s.unit: [before[s.unit]["pressure"], after[s.unit]["pressure"]] for s in scopes}}


# ---- the programs --------------------------------------------------------------------------------------------------

def build(targets, jobs=8):
    return f"make -C {KERNEL} -j{jobs} {targets}"


ENCODE = 'while :; do HandBrakeCLI -i /tmp/clip.mp4 -o /tmp/hb-out.mp4 --preset "Fast 720p30"; done'


def launch(name, command, condition, lowered):
    """A program under a condition: lowered as the condition says, or at the default."""
    condition = condition.removesuffix("-jn")
    if not lowered:
        return Scope(name, "probe-app.slice", command)
    if condition == "weight30":
        return Scope(name, "probe-background.slice", command)
    # the priority is set on the scope's shell, so every process the command starts inherits it
    return Scope(name, "probe-app.slice", f"exec {PREFIX[condition]}bash -c {shlex.quote(command)}")


def clean():
    sh(f"make -C {KERNEL} clean")


class Renderer:
    """A window of VS Code or Chrome over its debugging port: the page whose address holds `match`."""

    def __init__(self, match="workbench"):
        import websocket
        page = None
        for _ in range(120):
            try:
                pages = json.load(urllib.request.urlopen(f"http://127.0.0.1:{PORT}/json", timeout=2))
                page = next((p for p in pages if p["type"] == "page" and match in p["url"]), None)
            except OSError:
                pass
            if page:
                break
            time.sleep(1)
        if not page:
            raise SystemExit(f"no window of {match} on the debugging port")
        self.ws = websocket.create_connection(page["webSocketDebuggerUrl"], suppress_origin=True, timeout=60)
        self.n = 0

    def eval(self, js):
        self.n += 1
        self.ws.send(json.dumps({"id": self.n, "method": "Runtime.evaluate", "params": {"expression": js, "returnByValue": True}}))
        while True:
            m = json.loads(self.ws.recv())
            if m.get("id") == self.n:
                if "exceptionDetails" in m.get("result", {}):
                    raise RuntimeError(m["result"]["exceptionDetails"])
                return m["result"]["result"].get("value")

    def offset(self):
        """CLOCK_MONOTONIC less performance.now(), s, from the fastest of 50 round trips, and that trip's length."""
        best = None
        for _ in range(50):
            a = time.monotonic()
            now = self.eval("performance.now()")
            b = time.monotonic()
            if best is None or b - a < best[1]:
                best = ((a + b) / 2 - now / 1000, b - a)
        return best


def percentile(values, q):
    v = sorted(values)
    i = (len(v) - 1) * q
    lo = int(i)
    return v[lo] + (v[min(lo + 1, len(v) - 1)] - v[lo]) * (i - lo)


def spread(values):
    if not values:
        return None
    return {"n": len(values), "mean": sum(values) / len(values),
            **{f"p{round(q * 100)}": percentile(values, q) for q in (0.5, 0.95, 0.99)}, "max": max(values),
            "over_100ms": sum(v > 100 for v in values) / len(values)}


# ---- situation A ---------------------------------------------------------------------------------------------------

def x(cmd):
    return sh(cmd, env={**os.environ, "DISPLAY": ":99"})


def situation_a(order, cpus, repeat, seconds):
    app = json.loads((OUT / "app.json").read_text())
    stream = STREAMS / f"word-r{repeat}.jsonl"
    start, expected = densest(key_times(stream), seconds)
    xvfb = Scope("xvfb", "probe-session.slice", "exec Xvfb :99 -screen 0 1280x800x24 -ac")
    time.sleep(2)
    code = Scope("code", "probe-app.slice", app["launch"].replace("code ", f"code --remote-debugging-port={PORT} ", 1) + "; sleep infinity")
    window = ""
    for _ in range(240):
        window = x(f"xdotool search --onlyvisible --class '{app['class']}' | head -1").stdout.strip()
        if window:
            break
        time.sleep(0.5)
    if not window:
        raise SystemExit("no VS Code window")
    x("xdotool mousemove 640 400")
    x(f"xdotool windowfocus {window}")
    x(app["postlaunch"])
    time.sleep(SETTLE_S)
    page = Renderer()
    page.eval(LISTENER)
    results = []
    for n, condition in enumerate(order):
        clean()
        x(app["altprelude"])
        x("xdotool mousemove 640 400")
        time.sleep(5)
        scopes = [code, xvfb]
        load = None
        if condition != "alone":
            jobs = cpus if condition.endswith("-jn") else 8
            load = launch("build", build("", jobs), condition, lowered=not condition.startswith("default"))
            scopes.append(load)
        time.sleep(RAMP_S)
        clock = [page.offset()]
        page.eval("(__probe.keys.length = 0, __probe.paints.length = 0, true)")
        before = counters(scopes)
        log = OUT / f"keys-{n}-{condition}.jsonl"
        driver = Scope("keys", "probe-session.slice", f"exec python3 {HERE}/keys.py {stream} {start} {seconds} {log}", rt=True)
        time.sleep(seconds / 2)
        held = placement(scopes)
        driver.proc.wait()
        after = counters(scopes)
        still = load.alive() if load else None
        time.sleep(3)
        data = page.eval("JSON.parse(JSON.stringify(__probe))")
        clock.append(page.offset())
        if load:
            load.stop()
        x(f"import -window root {OUT}/after-{n}-{condition}.png")
        sent = [json.loads(line)["sent"] for line in open(log)] if log.exists() else []
        results.append({"condition": condition, "position": n, "cpu": cpu_report(before, after, scopes), "placement": held,
                        "background_ran_throughout": still, "clock": clock, "sent": sent, **data})
        results[-1].update(read_keys(results[-1]))
        print(condition, json.dumps({k: results[-1][k] for k in ("matched", "start_ms", "frame_ms", "paint_ms")}), flush=True)
    code.stop()
    xvfb.stop()
    return {"stream": stream.name, "stretch_start_s": start, "keys_expected": expected, "results": results}


def read_keys(r):
    """Each key's latencies in ms from its send, the k-th key sent being the k-th the renderer received."""
    off = (r["clock"][0][0] + r["clock"][1][0]) / 2
    paints = {round(p["ts"], 1): p["duration"] for p in r["paints"]}
    rows = [{"start": (k["start"] / 1000 + off - s) * 1000,
             "frame": (k["frame"] / 1000 + off - s) * 1000 if "frame" in k else None,
             "paint": ((k["ts"] + paints[round(k["ts"], 1)]) / 1000 + off - s) * 1000 if round(k["ts"], 1) in paints else None}
            for s, k in zip(r["sent"], r["keys"])]
    return {"matched": len(r["sent"]) == len(r["keys"]), "latencies_ms": rows,
            **{f"{m}_ms": spread([row[m] for row in rows if row[m] is not None]) for m in ("start", "frame", "paint")}}


# ---- situation B ---------------------------------------------------------------------------------------------------

def situation_b(order, targets):
    results = []
    for n, condition in enumerate(order):
        clean()
        time.sleep(5)
        scopes = []
        encode = None
        if condition != "alone":
            encode = launch("encode", ENCODE, condition, lowered=condition != "default")
            scopes.append(encode)
            time.sleep(RAMP_S)
        job = launch("build", build(targets), condition, lowered=condition == "both19")
        t0 = time.monotonic()
        while not job.dir.exists() and job.alive():
            time.sleep(0.01)
        scopes.append(job)
        before = counters(scopes)
        time.sleep(5)
        held = placement(scopes)
        last = counters(scopes)
        while job.alive():
            now = counters(scopes)
            if now[job.unit]["usage_us"]:   # the scope is gone once the build ends: the last reading inside it
                last = now
            time.sleep(0.2)
        wall = time.monotonic() - t0
        results.append({"condition": condition, "position": n, "build_s": wall, "build_rc": job.proc.returncode,
                        "cpu": cpu_report(before, last, scopes), "placement": held})
        if encode:
            encode.stop()
        print(condition, f"build {wall:.1f} s rc {job.proc.returncode}", json.dumps(results[-1]["cpu"]["cpu_s"]), flush=True)
    return {"targets": targets, "results": results}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("situation", choices=list(CONDITIONS))
    ap.add_argument("cpus", type=int, choices=(1, 4))
    ap.add_argument("repeat", type=int)
    ap.add_argument("--seconds", type=float, default=120)
    args = ap.parse_args()
    order = list(CONDITIONS[args.situation])
    random.Random(0).shuffle(order)
    turn = args.repeat % len(order)
    order = order[turn:] + order[:turn]
    make_slices(args.cpus)
    head = {"situation": args.situation, "cpus": args.cpus, "repeat": args.repeat, "order": order, "kernel": os.uname().release,
            "base_slice_ns": sh("sudo cat /sys/kernel/debug/sched/base_slice_ns").stdout.strip(),
            "started_utc": time.strftime("%FT%TZ", time.gmtime())}
    if args.situation == "A":
        body = situation_a(order, args.cpus, args.repeat, args.seconds)
    else:
        body = situation_b(order, os.environ.get("MEAS_BUILD_TARGETS", "init/ mm/"))
    (OUT / "result.json").write_text(json.dumps({**head, **body}) + "\n")


if __name__ == "__main__":
    main()
