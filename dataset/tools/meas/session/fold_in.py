#!/usr/bin/env python3
"""Generate the four 9.9 archetype entries from the session campaign's pooled record (changelog D2–D7, D26–D30).

  fold_in.py <pooled.json> <out.yaml> [--control <record>]     (reads `within-run.json` beside the pooled record)

One entry per program of the Ubuntu desktop session, in 9.5's measured form: `components`, one per process instance
and thread comm of the `steady` phase (D4, D6, D7), each with its `wakes_per_s` and its pooled `gap` and `run`
quantile tables; no residual, no `focus_components`, no `stimulus`. The scope states what method §7 and the changelog
require of each entry: the machine, the package versions, the state and what it is not, the limits of the
observation, the instances that never woke or woke only sporadically, the wakes that left the components by cause
(D27) and the cron session (D23, D26), each stated and not carried, the components carried with their half-widths
under D29 with both spreads (D28), and the foreign work on the measured CPU (D20, D22). The output is a YAML fragment
for `dataset/archetypes.yaml`.
"""

import json
import os
import statistics
import sys

TOOLS = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))   # dataset/tools
if TOOLS not in sys.path:
    sys.path.insert(0, TOOLS)
from meas.distribution import yaml_table  # noqa: E402
from meas import corrected  # noqa: E402  — what the library states of each entry 13.3 corrected (decisions 16, 26)

TAG = "meas-ci:session:2026-09-24"
PHASE = "steady"
CONTROL = {}   # archetype id -> the untraced control's reading for its notes
# 13.3: what the per-thread replay states of the entry beside meas/corrected.py's statement (decision 19)
THREAD_NOTES = {
    "compositor-shell": "Limit (the 13.3 spec, decision 19; 13.2's audit, open measurement 9): how often the main thread wakes its helpers in a session in use is not measured. The records hold the locked, blanked session alone, where the main thread wakes the `JS Helper` threads 412 to 432 times in a 1800 s phase (13.2's audit).",
}
IDS = {"gnome-shell": "compositor-shell", "pipewire": "audio-server", "systemd": "service-manager",
       "dbus-daemon": "message-bus"}
# 13.3 spec, decisions 4–10: the entries that replay their recorded threads (dataset/tools/wlc/threads.py), each the
# `threads` param ahead of its pooled tables
THREADS = {
    "compositor-shell": [
        '      # 13.3: the entry replays its recorded threads (wlc/threads.py) — one task per thread, each its own stream from',
        '      # the 24 pooled repeats, its steady phase over its lifetime; the main thread is the one the focus names',
        '      # (dataset/thread-streams.yaml; the 13.3 spec, decisions 9 and 23; changelog D1, D27)',
        '      threads:',
        '        {entry: compositor-shell, deliver: [gnome-shell, 0, gnome-shell, 0], sampling: per-task, source: "meas-ci:session:2026-09-24"}',
    ],
}
LABEL = {"wakes/s": "wake rate", "gap mean (ms)": "gap mean", "run mean (ms)": "run mean"}

OBSERVED = ("an Ubuntu 24.04 desktop session — ubuntu-desktop-minimal from the runner's own archive, a dedicated user "
            "logged in by GDM's automatic login after a 300 s priming login and a logout (D16) — in its terminal idle "
            "state: nobody present past idle-delay, the shield up and locked, the monitor blanked by the power daemon, "
            "each checked at the steady edge 420 s after the measured login (D9, D13, D18); a 1800 s steady phase "
            "(D22)")

MACHINE = ("a GitHub-hosted ubuntu-24.04 runner (4 vCPU AMD EPYC 7763, kernel 6.17.0-1022-azure), the four entries' "
           "processes confined to one CPU and every other process of the session, the system and the harness kept on "
           "the others, the placement read from the processes after the pin and at the steady edge (D10, D21), perf "
           "sched record on every CPU")

LIMITS = ("Limits of the observation (method §7): GNOME Shell started with --headless --virtual-monitor 1920x1080@60 by "
          "a unit drop-in, on a seat with no display device and no vblank; no sound device, WirePlumber's null sink; "
          "the cpuset controller delegated to the user manager by a drop-in on user@.service (D14); the four entries' "
          "units in a slice of their own and the other slices defaulted to the other CPUs (D17), the system bus "
          "restarted into that slice before any login (D21); the pinned units' other processes moved into a scope of "
          "their own (D15); per-CPU kernel threads sharing the measured CPU; a server VM with its own agents, off the "
          "measured CPU.")

PROGRAM = {
    "gnome-shell": ("GNOME Shell {gnome-shell} with Mutter {mutter} (libmutter-14-0, D45) — Mutter and the shell in "
                    "one process (D3)",
                    ["gnome-shell"]),
    "pipewire": ("the PipeWire stack — pipewire {pipewire}, wireplumber {wireplumber}, pipewire-pulse "
                 "{pipewire-pulse} — its three user services in one task (D4)",
                 ["pipewire", "wireplumber", "pipewire-pulse"]),
    "systemd": ("systemd {systemd} — pid 1 and the user manager in one task (D7)", ["pid1", "user-manager"]),
    "dbus-daemon": ("dbus-daemon {dbus-daemon} — the system bus and the session bus in one task (D6)",
                    ["system-bus", "session-bus"]),
}

STATE_NOT = {
    "gnome-shell": ("Not covered: drawing. The monitor is off, and Mutter's frame clock is inhibited while the output "
                    "is off (S2-12); no source states a compositor's per-frame CPU cost on a GPU desktop (9.5 D24). "
                    "Nor a session in use — an application open, the screen on, a notification — nor the session's "
                    "start-up (D9)."),
    "pipewire": "Not covered: playback or capture, nor the session's start-up (D9).",
    "systemd": "Not covered: unit starts and stops of a session in use, nor boot and login (D9).",
    "dbus-daemon": "Not covered: the bus traffic of a session in use, nor the session's start-up (D9).",
}

BINDING = {
    "gnome-shell": "the timelines' `gnome-shell` task",
    "pipewire": "the timelines' `pipewire` task, which stands for the three services (D4)",
    "systemd": "the timelines' `systemd` task, which stands for both managers (D7)",
    "dbus-daemon": "the timelines' `dbus-daemon` task, which stands for both buses (D6)",
}

# D26: the rows a cron session's window held left each component (D23); what caused them, read from the four repeats'
# journals: the runner image's sphinxsearch indexer job at 00:00 UTC, no package of the desktop install.
CRON_CAUSE = ("the session of the sphinxsearch indexer's cron job at 00:00 UTC — a package of the runner image, not of "
              "the desktop install —")


def thread_count(t):
    lo, hi = min(t), max(t)
    return str(lo) if lo == hi else f"[{lo}, {hi}]"


def component(comm, t, tab, indent="        ", event=False):
    return [f"{indent}- comm: {json.dumps(comm)}"] + ([f"{indent}  channel: event"] if event else []) + [
            f"{indent}  threads: {thread_count(t['threads'])}",
            f"{indent}  wakes_per_s: {statistics.fmean(t['wakes_per_s']):.5g}",
            f"{indent}  gap: {yaml_table(tab['gap_ms']['table'], TAG)}",
            f"{indent}  run: {yaml_table(tab['run_ms']['table'], TAG)}"]


def within_figures(w):
    """D28, D35: where a carried component's spread lies — `within_run.py`'s record beside the pooled one: within one
    run, the unpolled region of the long-phase probes 36, 41 and 44 read under the pool's causes, a window of the
    phase's 1800 s every 60 s, against across the 24 repeats; half the range over the mean. Its three values' ranges
    within, then their spreads across."""
    pct = lambda x: f"{x * 100:.1f}"
    within = [[probe[label] for probe in w["within"].values()] for label in LABEL]
    return (tuple(f"±{pct(min(v))}–{pct(max(v))} %" for v in within)
            + tuple(f"±{pct(w['across'][label])} %" for label in LABEL))


def split_list(prog, stab):
    """The entry's values: (passing [(half-width, component, label)], the components carried under D29). A carried
    component's three values are carried together (9.5 D57), those that pass on their own with them."""
    rows = []
    for key, c in stab["quantities"].items():
        if key.startswith(prog + " "):
            rest = key[len(prog) + 1:]
            label = next(lb for lb in LABEL if rest.endswith(" " + lb))
            rows.append((rest[:-len(label) - 1], label, c))
    carried = [comp for comp, _l, c in rows if not c["passes"] and c.get("carried")]
    carried = list(dict.fromkeys(carried))
    ok = [(c["half_width"], comp, label) for comp, label, c in rows if comp not in carried]
    return ok, carried


def fmt_value(v, label, unit=True):
    if label == "wakes/s":
        return f"{v:.4f}" + (" wakes/s" if unit else "")
    if label.startswith("gap") and v >= 10000:
        return f"{v / 1000:.1f}" + (" s" if unit else "")
    return (f"{v:.1f}" if label.startswith("gap") else f"{v:.3f}") + (" ms" if unit else "")


# D42: where the steady phase does part of its work only in part of it, read in 100 s windows over the 24 repeats
# (meas/windows.py, `campaign/results-windows.md`) — stated beside the values, which stay the phase's means
WINDOWS_STATED = {
    "gnome-shell": ("Read in 100 s windows over the 24 repeats (D42): the first 100 s past the steady edge is the "
                    "phase's busiest — `JS Helper` wakes at 1.46 times its phase rate and `gnome-shell`'s run mean is "
                    "8.03 ms against 5.10–6.75 ms after — the phase's windows holding 5.7 % of its CPU above its "
                    "median window. The carried values are the phase's means."),
    "pipewire": ("Read in 100 s windows over the 24 repeats (D42, D47): `wireplumber/gmain` wakes at 3.13 times its "
                 "phase rate in the first 100 s past the steady edge — 56 of its 402 kept wakes fall in the phase's "
                 "first 22 s, a pair 0.1 s apart within the first 4 s, one wake 12–22 s in, or both — beside sysstat's "
                 "collector every 10 minutes (D47) and the midnight repeats' pairs (D38). The carried values are the "
                 "phase's means."),
}

# D38: a component that woke more in the repeats that crossed midnight UTC and met the cron session (D23), where no
# rule of D23 or D27 moves the extra wakes — the split stated, with what the trace shows of them; sparse until D47,
# held by the rule since
MIDNIGHT_SPLIT = {("pipewire", "wireplumber/gmain"): (
    "the extra wakes are pairs of the worker's own timer 100 ms apart, 496–1205 s into the phase, 14 of the 15 pairs "
    "starting within 0.2 s of one of the runner's `dockerd` bursts, three every 10 s; the trace names no waker for them "
    "(a timer or interrupt on an idle CPU), so D27's rules keep them (D38)")}


def midnight_split(prog, e, comp):
    what = MIDNIGHT_SPLIT.get((prog, comp))
    if not what:
        return ""
    reps, w = e["repeats"], e["threads"][comp]["wakes_per_s"]
    met = [r for r, c in zip(reps, e["cron_event"]["count"]) if c]
    a = [x for r, x in zip(reps, w) if r in met]
    b = [x for r, x in zip(reps, w) if r not in met]
    return (f"In the {len(met)} repeats that crossed midnight UTC and met the cron session "
            f"({', '.join(str(r) for r in met[:-1])} and {met[-1]}) `{comp}` woke {statistics.fmean(a):.4f} times a "
            f"second against {statistics.fmean(b):.4f} in the other {len(b)}: {what}. ")


# where each between-sessions component was decided: pid 1's run mean by D29 on D28's placement, re-read by D48 once
# sysstat's collector is the desktop's again (D47); the system bus by D48
SPREAD_DECIDED = {"pid1/systemd": "D28, D29, D48", "system-bus/dbus-daemon": "D48",
                  # timer wakes by origin (2026-10-31): the class follows its component into its event part (decision
                  # 14); WirePlumber's main loop's timer part, taken after its values were seen failing (decision 16)
                  "pid1/systemd [event]": "D28, D29, D48; its event part, the timer wakes by origin's decision 14",
                  "system-bus/dbus-daemon [event]": "D48; its event part, the timer wakes by origin's decision 14",
                  "wireplumber/gmain": "its timer part, the timer wakes by origin's decision 16, the class taken after "
                                       "its values were seen failing, 9.8 D28"}


def stability_text(prog, e, stab, k, within):
    ok, carried = split_list(prog, stab)
    text = ""
    if ok:
        hw, comp, label = max(ok)
        text = (f"Stability rule (9.5 D78): {'all ' if not carried else ''}{len(ok)} value{'s' if len(ok) > 1 else ''} "
                f"on the list — a table read by the mean it carries, over every repeat's samples — "
                f"hold{'s' if len(ok) == 1 else ''} within 5 % or 1 µs over the {k} repeats, the widest `{comp}` "
                f"{LABEL[label]} ±{hw * 100:.2f} %. ")
        for comp in sorted({c for _, c, _ in ok}):
            text += midnight_split(prog, e, comp)
    for comp in carried:
        th, parts = e["threads"][comp], []
        for i, label in enumerate(LABEL):
            q = stab["quantities"][f"{prog} {comp} {label}"]
            vals = th["wakes_per_s"] if label == "wakes/s" else [x["mean"] for x in th[
                "gap_ms" if label.startswith("gap") else "run_ms"] if x]
            parts.append(f"{LABEL[label]} {fmt_value(q['mean'], label)} ±{q['half_width'] * 100:.1f} % "
                         f"({fmt_value(min(vals), label, False)}–{fmt_value(max(vals), label)}"
                         + (f" over the {len(vals)} repeats it woke in" if len(vals) != k else "") + ")")
        n = [round(r * statistics.fmean(e["span_s"])) for r in th["wakes_per_s"]]
        if stab["quantities"][f"{prog} {comp} wakes/s"].get("sparse"):
            without = next((x["repeats_without"] for x in e["components"].get("sparse", []) if x["comm"] == comp), [])
            text += (f"`{comp}` is carried as a sparse component, its three values together with their half-widths "
                     f"and its count (9.8 D27; D33): {'; '.join(parts)}. It wakes {min(n)}–{max(n)} times a phase"
                     + (f", none at all in {len(without)} of the {k} repeats — its gap table is over the {k} repeats "
                        f"laid end to end and wrapped round, the silent ones adding their time (9.5 D71), so the entry "
                        f"compiles at the rate it carries" if without else "")
                     + ", and is the entry's whole activity once the wakes owed to outside causes are out (D27, D32); "
                       "its spread is the count's own, which the within-run test cannot place. ")
            text += midnight_split(prog, e, comp)
            continue
        w = within_figures(within[f"{prog} {comp}"])
        text += (f"`{comp}`'s three values are carried together with their half-widths under 9.5 D57 as 9.8 D21 "
                 f"extended it ({SPREAD_DECIDED[comp]}): {'; '.join(parts)}. Within one run (the long-phase probes 36, 41 and 44, "
                 f"a window of the phase every 60 s) they move by {w[0]}, {w[1]} and {w[2]} of their mean, against "
                 f"{w[3]}, {w[4]} and {w[5]} across the repeats (half the range over the mean): the spread lies in "
                 f"part within a run. It wakes {min(n)}–{max(n)} times a phase and "
                 + ("is the entry's whole activity" if len(e["components"]["selected"]) == 1 else
                    # timer wakes by origin, decision 10: a component's two parts each carried
                    f"holds {within[f'{prog} {comp}']['weight']['share_of_entry_wakes'] * 100:.1f} % of the entry's wakes")
                 + " once the wakes owed to outside causes are out (D27). ")
        text += midnight_split(prog, e, comp)
    return text


def causes_text(e, k):
    c = e.get("causes") or {}
    rng = lambda ns: f"{min(ns)}–{max(ns)}" if min(ns) != max(ns) else f"{min(ns)}"
    text = ""
    if c.get("outside"):
        text += ("Wakes traced to a cause outside the observed desktop — a package Ubuntu 24.04's desktop manifest "
                 "does not hold, a desktop package's unit that a stock install leaves disabled and the runner image "
                 "enabled, or the harness — left the components and are stated (D27, D37): "
                 + "; ".join(f"{lab} {rng(ns)} a phase" for lab, ns in c["outside"].items()) + ". ")
    if c.get("event"):
        text += ("Desktop jobs bound to a clock time are events of the phase, stated and not carried (D27, D47, in D23's "
                 f"form): " + "; ".join(f"{lab} {sum(ns)} over the {k} repeats" for lab, ns in c["event"].items())
                 + ". ")
    if c.get("unknown"):
        text += ("Kept, their cause not resolved by the trace: "
                 + "; ".join(f"{lab} {sum(ns)} over the {k} repeats" for lab, ns in c["unknown"].items()) + ". ")
    return text


def cron_text(e):
    ce = e["cron_event"]
    hit = [(k, n) for k, n in zip(e["repeats"], ce["count"]) if n]
    if not hit:
        return ""
    at = [x for r in ce["at_s"] for x in r]
    counts = ", ".join(str(n) for _, n in hit)
    return (f"A cron job's session is stated, not carried (D23, D26): {CRON_CAUSE} met the phase in {len(hit)} of "
            f"{len(e['repeats'])} repeats ({', '.join(str(k) for k, _ in hit)}), {min(at):.0f}–{max(at):.0f} s into "
            f"it; the {sum(n for _, n in hit)} rows it held inside two seconds of each cron wakeup ({counts} per "
            f"repeat) left the components, which are read without them. ")


def entry(prog, e, run, within):
    comp = e["components"]
    k = len(e["repeats"])
    out = [f"  {IDS[prog]}:", "    category_source: meas", "    declared_class: normal", "    pattern:", "      program:",
           "        - loop:                    # measured components merged at compile time, each wake on the task's timer or event channel by its origin (9.5 D9, D16, D74; timer wakes by origin, decision 4)",
           "            - WAIT: timer", "            - RUN: event", "    params:",
           *THREADS.get(IDS[prog], []), "      components:"]   # 13.3: the per-thread replay, ahead of the tables
    suffix = " [event]"   # campaign/analyze.py's EVENT_SUFFIX: a component's event part (timer wakes by origin, decision 10)
    timer = [c for c in comp["selected"] if not c.endswith(suffix)]
    event = [c for c in comp["selected"] if c.endswith(suffix)]
    for comm in timer:
        out += component(comm, e["threads"][comm], e["tables"][comm])
    if comp["residual"] or comp.get("residual_event"):
        raise SystemExit(f"{prog}: a residual component — the generator writes none")
    n_sel = len(timer)
    if n_sel:
        out.append(f"        # {n_sel} component{'s' if n_sel > 1 else ''} cover{'' if n_sel > 1 else 's'} "
                   f"{comp['covered_share'] * 100:.2f} % of {comp['total_wakes_per_s']:.3f} timer-caused wakes/s (9.5 D16, target 95 %); no residual — every other wake "
                   f"sporadic (modeling_notes)")
    else:
        out.append("        # no timer-caused component: the timer-caused wakes sporadic (modeling_notes)")
    for comm in event:
        out += component(comm[:-len(suffix)], e["threads"][comm], e["tables"][comm], event=True)
    if event:
        ev = comp["event"]
        out.append(f"        # {len(event)} component{'s' if len(event) > 1 else ''} cover{'' if len(event) > 1 else 's'} "
                   f"{(ev['covered_share'] or 0) * 100:.2f} % of {ev['total_wakes_per_s']:.3f} wakes/s of other origins, queued on the "
                   f"event channel (9.5 D16 per channel); no residual — every other wake sporadic (modeling_notes)")
    out += ["    lifetime: segment-bound", "    binding_params: []", "    scalable: []", "    validation_stats:",
            "      referee: meas-ci"]
    runs = sorted(set(v for v in run["run_id"].values() if v))
    reps = ", ".join(str(x) for x in e["repeats"])
    out.append(f"      run: \"session:2026-09-24, repeats [{reps}], runs {', '.join(runs)}\"")
    stats = [f"{PHASE} wakes/s {min(e['wakes_per_s']):.4f}–{max(e['wakes_per_s']):.4f}",
             f"{PHASE} cpu-share {min(e['cpu_share']):.6f}–{max(e['cpu_share']):.6f}"]
    out.append("      stats: [" + ", ".join(json.dumps(s) for s in stats) + "]")

    versions = next(iter(run["versions"].values()))
    if any(v != versions for v in run["versions"].values()):
        raise SystemExit("package versions differ across repeats")
    what, instances = PROGRAM[prog]
    foreign = run["foreign"].values()
    share = [f["share_of_phase"] for f in foreign]
    kth = [f["kernel"]["schedule_ins"] for f in foreign]
    scope = (f"One observation (phase decision 2; D8): {what.format(**versions)}, in {OBSERVED}; on {MACHINE}; {k} "
             f"same-machine repeats, every landing pooled. {STATE_NOT[prog]} {LIMITS} ")
    scope += stability_text(prog, e, run["stability"], k, within)
    scope += causes_text(e, k)
    scope += cron_text(e)
    scope += (f"Foreign user-space work on the measured CPU {min(share) * 100:.5f}–{max(share) * 100:.4f} % of the "
              f"phase per repeat, under the 2 × 10⁻⁴ bound (D20, D22); per-CPU kernel threads "
              f"{min(kth):,}–{max(kth):,} schedule-ins on it per repeat, reported, not gated (D14). ")
    if prog in WINDOWS_STATED:
        scope += WINDOWS_STATED[prog] + " "
    scope += "Values are this software on this machine, not desktop truth (9.5 D10)."
    if IDS[prog] in corrected.CORRECTED:   # 13.3: the correction and the audit's verdict it answers (decision 26)
        scope += " " + corrected.scope(IDS[prog])
    out += ["      scope: >-", "        " + scope]

    woke = {c.split("/", 1)[0] for c in e["threads"]}
    every = e.get("instance_wakes_all") or {}
    silent = [i for i in instances if i not in woke and not sum(every.get(i, [0]))]
    left_only = [i for i in instances if i not in woke and sum(every.get(i, [0]))]
    notes = (f"Per-program archetype (D2, D5), bound by identity to {BINDING[prog]}: one task carries the program's "
             f"processes, each instance's threads its own components (D4, D6, D7; 9.5 D16), each sampled from its "
             f"measured gap and run quantiles (9.5 D17) over the task's lifetime and merged into one explicit event "
             f"stream at compile time (9.5 D9). No focus_components and no stimulus: nobody is present (D9).")
    if silent:
        notes += (" Present in every repeat and never woken in the phase: "
                  + ", ".join(f"`{i}`" for i in silent) + "; the entry carries no wake of "
                  + ("them." if len(silent) > 1 else "it."))
    for i in left_only:
        reps_with = [k for k, n in zip(e["repeats"], every[i]) if n]
        notes += (f" `{i}` woke only in repeats {', '.join(str(k) for k in reps_with)} ({sum(every[i])} wakes), every "
                  f"one of them taken out of the component by the cron session's window (D23) or by its cause (D27); "
                  f"the entry carries none.")
    spor = comp.get("sporadic") or []
    cron = {r for r, n in zip(e["repeats"], e["cron_event"]["count"]) if n}
    if spor:
        named = lambda c: f"`{c[:-len(' [event]')]}` (event)" if c.endswith(" [event]") else f"`{c}`"
        notes += " Sporadic wakes, not carried as components (9.5 D43): " + "; ".join(
            f"{named(c)} in {len(s['repeats'])} of {k} repeats ({', '.join(str(x) for x in s['repeats'])}"
            + (", the repeats that met the cron session" if set(s["repeats"]) == cron else "")
            + f"), {s['wakes_per_s']} wakes/s over the pool"
            for s in spor for c in s.get("comms", [s["comm"]])) + "."
    if IDS[prog] in CONTROL:   # the untraced control's reading (its record's `notes`)
        notes += " " + CONTROL[IDS[prog]]
    if IDS[prog] in corrected.CORRECTED:   # 13.3: the correction opens the notes, the pooled model after it (decisions
        #                                    16, 19, 26)
        notes = corrected.notes(IDS[prog], THREAD_NOTES.get(IDS[prog], "")) + " " + notes
    out += ["    modeling_notes: >-", "      " + notes]
    return "\n".join(out)


def main():
    CONTROL.clear()   # a run without --control carries no reading, whatever a run before it read
    args = sys.argv[1:]
    if "--control" in args and args.index("--control") + 1 < len(args):
        i = args.index("--control")
        CONTROL.update({a: r["notes"] for a, r in json.load(open(args[i + 1]))["archetypes"].items()})
        del args[i:i + 2]
    if len(args) != 2:
        raise SystemExit(__doc__)
    sys.argv[1:] = args
    p = json.load(open(sys.argv[1]))
    if p.get("tag") != TAG:
        raise SystemExit(f"pooled record tagged {p.get('tag')!r}, expected {TAG!r}")
    run = p["runs"]["session"]
    if not run["stability"]["passes"]:
        raise SystemExit("the stability rule does not hold on this pooled record")
    entries = run["phases"][PHASE]["entries"]
    within = json.load(open(os.path.join(os.path.dirname(sys.argv[1]), "within-run.json")))
    blocks = [f"  # ---- session and system processes — 9.9 campaign ({TAG}) ----", ""]
    for prog in IDS:
        blocks += [entry(prog, entries[prog], run, within), ""]
    open(sys.argv[2], "w").write("\n".join(blocks))
    print(f"wrote {sys.argv[2]}: {len(IDS)} entries")


if __name__ == "__main__":
    main()
