#!/usr/bin/env python3
"""waited.py <A|B|C> <1|4> <repeat> [--jobs N] — one job of the waited-for-job measurement
(_dev/docs/plan/jioh/llm-priority-speed-measurement.md), after waited_setup.sh.

The user types into Chrome while two heavy programs compete behind it, one of which the user is waiting for:

  A  a pytest run            beside a model training
  B  an OBS screen recording beside a linux-6.6 build
  C  a tar archive           beside the automatic upgrade's DKMS build

The job runs every condition of its situation once under the runner kernel's own scheduler. Every program is started
afresh in each condition with the condition's priority set on its first process, so every process and thread it starts
inherits it. The order is one shuffled list rotated by the repeat.

The CPU groups stand in for the desktop's: `probe-user.slice` for user.slice, holding an app slice (each program in a
scope with no CPU setting, so they share one group) and a session slice (the display server, the key driver); and
`probe-system.slice` for system.slice, holding the upgrade as a service. Nice acts inside one group only, so between
the user's programs and the upgrade a condition's ratio is set as the two slices' cpu.weight.

With one CPU, the programs hold the last CPU and the session slice the others; with four, nothing is pinned.

Output: $MEAS_OUT/result.json; a line per condition on stdout.
"""

import argparse
import json
import os
import pathlib
import random
import re
import subprocess
import sys
import time

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import run  # noqa: E402
from run import LISTENER, OUT, STREAMS, Scope, counters, cpu_report, read, read_keys, sh, x  # noqa: E402
from stream import densest, key_times  # noqa: E402

APP, SESSION, SYSTEM = "probe-user-app.slice", "probe-user-session.slice", "probe-system.slice"
DIRS = {APP: run.CG / "probe-user.slice" / APP, SESSION: run.CG / "probe-user.slice" / SESSION, SYSTEM: run.CG / SYSTEM}
STRETCH_S = 60        # design: the stretch of the recorded stream typed over and over while a condition is measured
SETTLE_S = 20         # design: Chrome and OBS open this long before the load starts
RAMP_S = 15           # design: the competing program runs this long before the waited-for one starts
RECORD_S = 60         # the plan's recording
CAP_S = 900           # a waited-for job is stopped and marked here
ROOT = "/tmp/upgrade-root"
PORT = run.PORT
OBS_PORT = 4455

# kernel/sched/core.c, sched_prio_to_weight: nice -20 .. 19
WEIGHT = dict(zip(range(-20, 20), [
    88761, 71755, 56483, 46273, 36291, 29154, 23254, 18705, 14949, 11916, 9548, 7620, 6100, 4904, 3906, 3121, 2501, 1991,
    1586, 1277, 1024, 820, 655, 526, 423, 335, 272, 215, 172, 137, 110, 87, 70, 56, 45, 36, 29, 23, 18, 15]))

# nice of (Chrome, the waited-for job, the other job). The origin rule: terminal jobs -10, a system service 19, desktop
# applications 0. The catalogue: `chrome`, `obs` and the terminal's `bash` at -4, inherited by what bash starts.
RULES = {
    "A": {"focus": (-10, 0, 0), "origin": (0, -10, -10), "catalogue": (-4, -4, -4)},
    "B": {"focus": (-10, 0, 0), "origin": (0, 0, -10), "catalogue": (-4, -4, -4)},
    "C": {"focus": (-10, 0, 0), "origin": (0, -10, 19), "catalogue": (-4, -4, 0)},
}
ORDER = ["alone", "default", "focus", "origin", "catalogue", "llm", "idle"]


def same_as_default(nices):
    """The scheduler reads only ratios: three equal values are the default."""
    return len(set(nices)) == 1


def cgroup_weight(nice):
    return max(1, min(10000, round(100 * WEIGHT[nice] / WEIGHT[0])))


def nearest_nice(weight):
    """The nice whose kernel weight is nearest, as a ratio, to a weight on the cpu.weight scale."""
    want = weight * WEIGHT[0] / 100
    return min(WEIGHT, key=lambda n: max(WEIGHT[n] / want, want / WEIGHT[n]))


def setting(situation, condition):
    """{chrome, waited, other: nice; other_idle; user, system: the two slices' cpu.weight}"""
    s = {"chrome": 0, "waited": 0, "other": 0, "other_idle": False, "user": 100, "system": 100}
    if condition in ("focus", "origin", "catalogue"):
        s["chrome"], s["waited"], s["other"] = RULES[situation][condition]
        if situation == "C":
            s["user"], s["system"] = cgroup_weight(s["waited"]), cgroup_weight(s["other"])
    elif condition == "llm":
        w = json.loads((HERE / "waited_weights.json").read_text())[situation]
        s.update({k: nearest_nice(w[k]) for k in ("chrome", "waited", "other")})
        if situation == "C":
            s["user"], s["system"] = w["waited"], w["other"]
    elif condition == "idle":
        s["other_idle"] = True
        if situation == "C":
            s["system"] = "idle"
    if situation == "C":
        s["other"] = 0   # alone in its slice: the slice's weight carries its priority
    return s


# ---- the groups ----------------------------------------------------------------------------------------------------

def make_slices(cpus):
    last = os.cpu_count() - 1
    load, rest = (str(last), f"0-{last - 1}") if cpus == 1 else (None, None)
    for name, allowed in (("probe-user.slice", None), (APP, load), (SESSION, rest), (SYSTEM, load)):
        text = "[Slice]\nCPUWeight=100\n" + (f"AllowedCPUs={allowed}\n" if allowed else "")
        sh(["sudo", "tee", f"/run/systemd/system/{name}"], input=text, check=True)
    sh(f"sudo systemctl daemon-reload && sudo systemctl start probe-user.slice {APP} {SESSION} {SYSTEM}", check=True)


def weigh_slices(s):
    for name, weight in (("probe-user.slice", s["user"]), (SYSTEM, s["system"])):
        sh(["sudo", "systemctl", "set-property", "--runtime", name, f"CPUWeight={weight}"], check=True)


class Program(Scope):
    """A command in a scope of its own, as this user, at a nice value or in the idle class."""

    def __init__(self, name, command, nice=0, idle=False, slice_=APP, rt=False):
        Scope.count += 1
        self.unit, self.slice = f"probe-{name}-{Scope.count}", slice_
        keep = ("HOME", "PATH", "USER", "LANG", "XDG_RUNTIME_DIR", "DBUS_SESSION_BUS_ADDRESS")
        env = [f"{k}={os.environ[k]}" for k in keep if k in os.environ] + ["DISPLAY=:99", "PYTHONHASHSEED=0"]
        prio = ["chrt", "--fifo", "50"] if rt else ["chrt", "--idle", "0"] if idle else ["nice", "-n", str(nice)]
        self.log = open(OUT / f"{self.unit}.log", "w")
        self.proc = subprocess.Popen(
            ["sudo", "systemd-run", "--scope", "--quiet", "--collect", f"--unit={self.unit}", f"--slice={slice_}", *prio,
             "setpriv", f"--reuid={os.getuid()}", f"--regid={os.getgid()}", "--init-groups", "env", *env, "bash", "-c", command],
            stdout=self.log, stderr=subprocess.STDOUT, start_new_session=True)

    @property
    def dir(self):
        return DIRS[self.slice] / f"{self.unit}.scope"


class Upgrade:
    """The automatic upgrade's install stage, a service under the system slice, in a fresh overlay of its chroot. Its
    environment carries OMP_NUM_THREADS, which nproc and so DKMS's -j read (background/run.sh, dkms_job)."""

    count = 0

    def __init__(self, jobs):
        Upgrade.count += 1
        self.unit, self.slice = f"probe-upgrade-{Upgrade.count}", SYSTEM
        done = sh(["bash", str(HERE / "waited_chroot.sh"), "mount", ROOT])
        if done.returncode:
            raise SystemExit(f"no overlay: {done.stderr[-500:]}")
        path = "PATH=/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin"
        sh(["sudo", "systemd-run", "--quiet", f"--unit={self.unit}", f"--slice={SYSTEM}", "--property=Type=exec", "--property=RemainAfterExit=yes",
            f"--property=StandardOutput=file:{OUT}/{self.unit}.log", f"--property=StandardError=file:{OUT}/{self.unit}.log",
            "/usr/sbin/chroot", ROOT, "/usr/bin/env", "-i", path, "LANG=en_US.UTF-8", f"OMP_NUM_THREADS={jobs}", "/usr/lib/apt/apt.systemd.daily", "install"], check=True)

    @property
    def dir(self):
        return DIRS[SYSTEM] / f"{self.unit}.service"

    def alive(self):
        return bool(read(self.dir / "cgroup.procs"))

    def building(self):
        """DKMS's build has begun: a compiler runs under the service."""
        pids = (read(self.dir / "cgroup.procs") or "").split()
        return any(read(f"/proc/{p}/comm") == "cc1" for p in pids)

    def stop(self):
        sh(["sudo", "systemctl", "kill", "--signal=KILL", f"{self.unit}.service"])
        sh(["sudo", "systemctl", "stop", f"{self.unit}.service"])
        sh(["sudo", "systemctl", "reset-failed", f"{self.unit}.service"])
        time.sleep(1)
        sh(["bash", str(HERE / "waited_chroot.sh"), "umount", ROOT])


def tree():
    """Every process under the probe's slices: ids, priority, class, CPU time, group, command line."""
    rows = []
    for line in sh("ps -eo pid=,ppid=,ni=,cls=,cputimes=,comm:16=,cgroup:200=,args= ww").stdout.splitlines():
        if "/probe.slice/" in line:
            pid, ppid, ni, cls, cpu, rest = line.split(None, 5)
            comm, rest = rest[:16].strip(), rest[16:].strip()
            group, _, args = rest.partition(" ")
            rows.append([int(pid), int(ppid), ni, cls, int(cpu), comm, group.split("/probe.slice/", 1)[1], args.strip()[:300]])
    return rows


def groups():
    return {d.name: {f: read(d / f) for f in ("cpu.weight", "cpu.idle", "cpuset.cpus.effective", "cgroup.subtree_control")}
            for d in (run.CG / "probe-user.slice", *DIRS.values())}


# ---- the programs --------------------------------------------------------------------------------------------------

PAGE = "/tmp/page.html"


def write_page():
    """probe/appdefs.sh's `chrome` page: a text box above 400 paragraphs."""
    body = "".join(f"<p>Paragraph {i}: the quick brown fox jumps over the lazy dog, again and again, to give the page something to scroll and "
                   "reflow.</p>\n" for i in range(400))
    pathlib.Path(PAGE).write_text(f"<html><body><textarea rows=12 cols=100 autofocus></textarea>\n{body}</body></html>\n")


def chrome(nice):
    """probe/appdefs.sh's `chrome` launch on a fresh profile, with the debugging port the keys are timed over."""
    sh("rm -rf /tmp/chrome-data")
    return Program("chrome", "exec google-chrome --no-sandbox --disable-gpu --no-first-run --user-data-dir=/tmp/chrome-data "
                   f"--remote-debugging-port={PORT} file://{PAGE}", nice)


def focus_chrome():
    for _ in range(240):
        window = x("xdotool search --onlyvisible --class 'google-chrome|Google-chrome' | head -1").stdout.strip()
        if window:
            break
        time.sleep(0.5)
    else:
        raise SystemExit("no Chrome window")
    x(f"xdotool windowraise {window}; xdotool windowfocus {window}; xdotool mousemove 430 255 click 1; sleep 0.5; "
      "xdotool key ctrl+a; sleep 0.5; xdotool key Delete; sleep 1")


class Obs:
    """OBS Studio recording the screen: 1280x800 at 30 frames a second, x264 veryfast, its preview off (design); its
    frame counters read over the obs-websocket plugin it ships with."""

    GLOBAL = ("[General]\nFirstRun=true\nEnableAutoUpdates=false\nPre19Defaults=false\nPre21Defaults=false\nPre23Defaults=false\nPre24.1Defaults=false\n"
              "[BasicWindow]\nPreviewEnabled=false\nShowTransitions=false\n"
              f"[OBSWebSocket]\nFirstLoad=false\nServerEnabled=true\nServerPort={OBS_PORT}\nAlertsEnabled=false\nAuthRequired=false\n")
    PROFILE = ("[General]\nName=Untitled\n[Video]\nBaseCX=1280\nBaseCY=800\nOutputCX=1280\nOutputCY=800\nFPSType=0\nFPSCommon=30\n"
               "[Output]\nMode=Simple\n[SimpleOutput]\nFilePath=/tmp/obs-rec\nRecFormat2=mkv\nRecQuality=Stream\nStreamEncoder=x264\nPreset=veryfast\nVBitrate=2500\n")

    def __init__(self, nice):
        conf = pathlib.Path.home() / ".config" / "obs-studio"
        sh(["rm", "-rf", str(conf), "/tmp/obs-rec"])
        (conf / "basic" / "profiles" / "Untitled").mkdir(parents=True)
        pathlib.Path("/tmp/obs-rec").mkdir()
        (conf / "global.ini").write_text(self.GLOBAL)
        (conf / "basic" / "profiles" / "Untitled" / "basic.ini").write_text(self.PROFILE)
        self.scope = Program("obs", "QT_QPA_PLATFORM=xcb exec obs --disable-shutdown-check", nice)

    def connect(self):
        import websocket
        for _ in range(60):
            try:
                self.ws = websocket.create_connection(f"ws://127.0.0.1:{OBS_PORT}", timeout=30)
                break
            except OSError:
                time.sleep(1)
        else:
            raise SystemExit("no OBS websocket")
        json.loads(self.ws.recv())
        self.ws.send(json.dumps({"op": 1, "d": {"rpcVersion": 1, "eventSubscriptions": 0}}))
        json.loads(self.ws.recv())
        time.sleep(2)   # a request before the scenes are loaded is refused
        self.created = self.ask("CreateInput", sceneName="Scene", inputName="Screen", inputKind="xshm_input", inputSettings={"screen": 0, "show_cursor": True})
        # the record button; `--startrecording` is ignored on a fresh configuration
        self.started = self.ask("StartRecord")
        time.sleep(3)
        if not self.frames()["recording"]:
            raise SystemExit(f"OBS is not recording: {self.started}")

    def ask(self, kind, **data):
        self.ws.send(json.dumps({"op": 6, "d": {"requestType": kind, "requestId": kind, "requestData": data}}))
        while True:
            m = json.loads(self.ws.recv())
            if m["op"] == 7:
                return {**m["d"]["requestStatus"], **(m["d"].get("responseData") or {})}

    def frames(self):
        s = self.ask("GetStats")
        return {"t": time.monotonic(), "recording": self.ask("GetRecordStatus").get("outputActive"),
                **{k: s.get(k) for k in ("renderSkippedFrames", "renderTotalFrames", "outputSkippedFrames", "outputTotalFrames")}}


def missed(a, b):
    """Frames lagged in rendering and skipped in encoding, as OBS counts them, over the frames due."""
    d = {k: b[k] - a[k] for k in a if k.endswith("Frames")}
    return {**d, "missed_share": min(1.0, (d["renderSkippedFrames"] + d["outputSkippedFrames"]) / max(1, d["renderTotalFrames"]))}


TRAIN = "/tmp/venv/bin/python3 /tmp/train.py 100000000"
PYTEST = "cd /tmp && /tmp/venv/bin/python3 -m pytest -q -p no:cacheprovider --pyargs sympy.core"
# the tree archived, by CPU count: design, for 30 s or more alone
ARCHIVED = {1: "linux-6.6/fs linux-6.6/kernel linux-6.6/mm linux-6.6/net", 4: "linux-6.6/fs linux-6.6/kernel linux-6.6/mm linux-6.6/net linux-6.6/sound linux-6.6/arch"}


def waited_command(situation, cpus):
    if situation == "A":
        return PYTEST
    return f"cd /tmp && tar -I 'zstd -19 -T0' -cf /tmp/src.tar.zst {ARCHIVED[cpus]}"


def start_other(situation, jobs, s):
    if situation == "A":
        return Program("train", TRAIN, s["other"], s["other_idle"])
    if situation == "B":
        return Program("build", run.build("", jobs), s["other"], s["other_idle"])
    up = Upgrade(jobs)
    for _ in range(1200):
        if up.building():
            return up
        if not up.alive():
            break
        time.sleep(0.5)
    log = read(OUT / f"{up.unit}.log") or ""
    raise SystemExit(f"the upgrade never reached DKMS's build: {log[-800:]}")


# ---- one condition -------------------------------------------------------------------------------------------------

def measure(situation, condition, cpus, jobs, n, stream, start):
    s = setting(situation, condition)
    weigh_slices(s)
    if situation == "B":
        run.clean()
    sh("rm -f /tmp/src.tar.zst")
    xvfb = Program("xvfb", "exec Xvfb :99 -screen 0 1280x800x24 -ac", slice_=SESSION)
    time.sleep(2)
    obs = Obs(s["waited"]) if situation == "B" else None
    if obs:
        obs.connect()
    web = chrome(s["chrome"])
    focus_chrome()
    time.sleep(SETTLE_S)
    page = run.Renderer("page.html")
    page.eval(LISTENER)
    other = None if condition == "alone" else start_other(situation, jobs, s)
    if situation != "C":
        time.sleep(RAMP_S)
    clock = [page.offset()]
    page.eval("(__probe.keys.length = 0, __probe.paints.length = 0, true)")
    scopes = [web, xvfb] + ([obs.scope] if obs else []) + ([other] if other else [])
    log = OUT / f"keys-{n}-{condition}.jsonl"
    r = {"condition": condition, "position": n, "setting": s}
    before = last = counters(scopes)
    frames = obs.frames() if obs else None
    driver = Program("keys", f"exec python3 {HERE}/keys.py {stream} {start} {STRETCH_S} {log} {CAP_S // STRETCH_S}", slice_=SESSION, rt=True)
    t0 = time.monotonic()
    if obs:
        waited = obs.scope
        time.sleep(RECORD_S / 2)
        r["tree"], r["groups"] = tree(), groups()
        time.sleep(max(0.0, t0 + RECORD_S - time.monotonic()))
        last = counters(scopes)
        t1 = time.monotonic()
        r["frames"] = [frames, obs.frames()]
        r.update(missed(*r["frames"]))
    else:
        waited = Program("waited", waited_command(situation, cpus), s["waited"])
        while waited.alive() and time.monotonic() - t0 < CAP_S:
            if "tree" not in r and time.monotonic() - t0 > 8:
                r["tree"], r["groups"] = tree(), groups()
                r["waited_cpu"] = []
            if "waited_cpu" in r and waited.alive():
                stat = dict(line.split() for line in (read(waited.dir / "cpu.stat") or "").splitlines())
                if stat:
                    r["waited_cpu"] = [time.monotonic() - t0, int(stat["usage_usec"]) / 1e6]
            time.sleep(0.1)
        t1 = time.monotonic()
        last = counters(scopes)
        r.update(done_s=t1 - t0, capped=waited.alive(), waited_rc=waited.proc.returncode)
        if waited.alive():
            waited.stop()
    r["other_ran_throughout"] = other.alive() if other else None
    if situation == "C" and other:
        r["still_building"] = other.building()
    driver.stop()
    time.sleep(3)
    data = page.eval("JSON.parse(JSON.stringify(__probe))")
    clock.append(page.offset())
    sent = [json.loads(line)["sent"] for line in open(log) if line.endswith("\n")] if log.exists() else []
    r.update(clock=clock, sent=sent, **data)
    r["cpu"] = cpu_report(before, last, scopes)
    r.update(read_keys(r))
    within = [row["frame"] for s_, row in zip(sent, r["latencies_ms"]) if s_ < t1 and row["frame"] is not None]
    r["key_ms"] = run.spread(within)
    x(f"import -window root {OUT}/after-{n}-{condition}.png")
    if other:
        other.stop()
    web.stop()
    if obs:
        obs.scope.stop()
        rec = sorted(pathlib.Path("/tmp/obs-rec").glob("*"))
        r["recording"] = {"created": obs.created, "files": [(f.name, f.stat().st_size) for f in rec]}
        if rec:
            sh(["ffmpeg", "-y", "-loglevel", "error", "-ss", "40", "-i", str(rec[0]), "-frames:v", "1", str(OUT / f"recorded-{n}-{condition}.png")])
    xvfb.stop()
    keys = r["key_ms"] or {}
    print(condition, json.dumps({"done_s": r.get("done_s"), "rc": r.get("waited_rc"), "missed": r.get("missed_share"), "keys": keys.get("n"),
                                 "matched": r["matched"], "p95": keys.get("p95"), "over_100ms": keys.get("over_100ms"),
                                 "other_ran": r["other_ran_throughout"], "cpu_s": r["cpu"]["cpu_s"], "wall": r["cpu"]["wall_s"]}), flush=True)
    return r


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("situation", choices=list(RULES))
    ap.add_argument("cpus", type=int, choices=(1, 4))
    ap.add_argument("repeat", type=int)
    ap.add_argument("--jobs", type=int, default=8, help="the -j of the build and of DKMS's: the dataset's eight-thread desktop's")
    a = ap.parse_args()
    order = [c for c in ORDER if not (c in RULES[a.situation] and same_as_default(RULES[a.situation][c]))]
    random.Random(0).shuffle(order)
    turn = a.repeat % len(order)
    order = order[turn:] + order[:turn]
    stream = STREAMS / f"word-r{a.repeat}.jsonl"
    start, keys = densest(key_times(stream), STRETCH_S)
    make_slices(a.cpus)
    write_page()
    head = {"situation": a.situation, "cpus": a.cpus, "jobs": a.jobs, "repeat": a.repeat, "order": order, "kernel": os.uname().release,
            "base_slice_ns": sh("sudo cat /sys/kernel/debug/sched/base_slice_ns").stdout.strip(),
            "cpu_model": re.search(r"model name\s*: (.*)", read("/proc/cpuinfo"))[1], "started_utc": time.strftime("%FT%TZ", time.gmtime()),
            "stream": stream.name, "stretch_start_s": start, "keys_per_stretch": keys, "results": []}
    for n, condition in enumerate(order):
        head["results"].append(measure(a.situation, condition, a.cpus, a.jobs, n, stream, start))
        (OUT / "result.json").write_text(json.dumps(head) + "\n")   # a job cut short keeps what it measured


if __name__ == "__main__":
    main()
