#!/usr/bin/env python3
"""The mutants of `simulator/src/sim.cpp` that each behavioural unit test must fail on: a simulator
without the behaviour the test asserts (the integration gate's spec, decision 8,
_dev/docs/spec/jioh/task-10.2-integration-gate.md).

    python3 simulator/tests/mutants.py [--only NAME] [--keep DIR] [--json]

Each mutant is one textual replacement in the current source — the line that gives the behaviour,
taken out — compiled with the flags `simulator/src/Makefile` uses, and the test run on it must exit
non-zero. A replacement that no longer matches the source exactly once is an error, not a pass: the
source moved and the mutant has to be restated. Exit 0 when every test fails on its mutant.
`--json` prints one JSON list instead, a row per mutant with the test's output.
"""
import argparse
import json
import os
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "..", "src")

# (name, test file, what the mutant takes out, [(old, new), ...])
MUTANTS = [
    ("idle-band-off", "test_idle_class.py",
     "the idle band (stage Z) never holds an idle task out: idle_gate() returns at once",
     [("  void idle_gate() {\n    if (!has_idle_) return;\n", "  void idle_gate() {\n    return;\n")]),
    ("idle-held-preempts", "test_idle_class.py",
     "a task the idle band holds out may still preempt: the holder comes off the lane and is picked straight back (stage AK)",
     [("    if (running_ < 0 || idle_held(challenger) || !pol_->preempts(challenger, running_)) return;\n",
       "    if (running_ < 0 || !pol_->preempts(challenger, running_)) return;\n")]),
    ("chain-no-deadline", "test_edf_chain.py",
     "a WAKE carries no deadline: a woken chain stage is never in EDF's deadline class",
     [("    const i64 dl = deadline(waker);\n", "    const i64 dl = -1;\n")]),
    ("spawn-wake-dropped", "test_spawn_children.py",
     "a WAKE naming a spawn-table entry not yet born is dropped, not held for its birth (stage W)",
     [("      if (live < 0) { spawn_mail_[slot].push_back(deadline(waker)); return; }",
       "      if (live < 0) { return; }")]),
    ("children-never-complete", "test_spawn_children.py",
     "the last child's task_end does not complete the orchestrator's WAIT children:<id> (stage AA)",
     [("    else if (p.blocked_by == 'c' && p.live_children == 0) on_unblock(t.parent);   // (g)\n", "")]),
    ("children-always-block", "test_spawn_children.py",
     "a WAIT children:<id> reached with no child live blocks instead of completing at once (stage AA)",
     [("            if (t.live_children == 0) { t.chain_dl = -1; ++t.pc;   // none live → zero-wait line\n",
       "            if (false) { t.chain_dl = -1; ++t.pc;   // none live → zero-wait line\n")]),
    ("channel-wake-task-addressed", "test_channel_wake.py",
     "a WAKE naming a channel ends its target's WAIT on any channel, as stage M's does (stage AG)",
     [("        case Op::WAKE: if (t.prog[t.pc].chan >= 0) deliver_on(id, t.prog[t.pc].target, t.prog[t.pc].chan);\n",
       "        case Op::WAKE: if (false) deliver_on(id, t.prog[t.pc].target, t.prog[t.pc].chan);\n")]),
    ("channel-wake-dropped", "test_channel_wake.py",
     "a WAKE naming a channel its target is not waiting on is dropped, not held in that channel's mailbox (stage AG)",
     [("    } else { ++chan_pending_[(std::size_t)c]; chan_dl_[(std::size_t)c].push_back(dl); }\n", "    }\n")]),
    ("wake-app-refused", "test_channel_wake.py",
     "the loader admits a WAKE on an input: or event: channel only, refusing app: (13.3 changelog D17, stage AG)",
     [('                                if (kind != "input" && kind != "event" && kind != "app")\n',
       '                                if (kind != "input" && kind != "event")\n')]),
    ("wait-until-never-woken", "test_wait_until.py",
     "the loader writes no wake for a WAIT_UNTIL: the task blocks for good at its first one (stage AH)",
     [("      until->push_back({t, owner, i.chan});\n", "")]),
    ("wait-until-out-of-order", "test_wait_until.py",
     "WAIT_UNTIL's wakes at one instant are queued by target backwards, not in the compiler's order (stage AH)",
     [("    return a.t != b.t ? a.t < b.t : a.sid < b.sid; });\n", "    return a.t != b.t ? a.t < b.t : a.sid > b.sid; });\n")]),
    ("weights-ignored", "test_cfs_weights.py",
     "every task weighs the default: the config's weights never reach CFS (branch exp/cfs-weights)",
     [("    return it == weights_.end() ? kWeightDefault : it->second;\n", "    (void)it; return kWeightDefault;\n")]),
    ("switch-free", "test_ctx_switch.py",
     "a new holder's RUN work starts at once: the context-switch cost is never paid (branch exp/cfs-weights)",
     [("      cs_until_ = now_ + cs_us_;\n", "      cs_until_ = now_;\n")]),
    ("cycle-not-periodic", "test_cycle_class.py",
     "a WAIT on a task's own cycle: channel seeds no periodic class: only a TIMER does (stage AJ)",
     [("      if (has(tasks_[k].prog, Op::TIMER) || cycles(tasks_[k].prog)) mark((int)k);\n",
       "      if (has(tasks_[k].prog, Op::TIMER)) mark((int)k);\n")]),
    ("cycle-due-own-start", "test_cycle_class.py",
     "a cycle's job is due at its own start, not at the next (stage AJ)",
     [("    t.cycle_dl = k + 1 < v.size() ? v[k + 1] : -1;\n", "    t.cycle_dl = k < v.size() ? v[k] : -1;\n")]),
    ("cycle-last-due", "test_cycle_class.py",
     "the last cycle start, with no next start, opens a job due at itself (stage AJ)",
     [("    t.cycle_dl = k + 1 < v.size() ? v[k + 1] : -1;\n", "    t.cycle_dl = k + 1 < v.size() ? v[k + 1] : v.back();\n")]),
    ("cycle-late-unseen", "test_cycle_class.py",
     "a cycle WAIT met at once from the mailbox opens no new job: the late cycle keeps the last one's deadline (stage AJ)",
     [("                                                   if (chan_cycle_[(std::size_t)c]) cycle_start(id, c);   // AJ\n", "")]),
]


def build(name, out_dir, cxx=None):
    """Write the mutant's source into out_dir and compile it; return the binary's path."""
    m = next(m for m in MUTANTS if m[0] == name)
    with open(os.path.join(SRC, "sim.cpp")) as f:
        text = f.read()
    for old, new in m[3]:
        n = text.count(old)
        if n != 1:
            raise RuntimeError(f"mutant {name}: its replacement matches the source {n} times, not once — restate it")
        text = text.replace(old, new)
    os.makedirs(out_dir, exist_ok=True)
    shutil.copy(os.path.join(SRC, "mini_json.hpp"), out_dir)
    with open(os.path.join(out_dir, "sim.cpp"), "w") as f:
        f.write(text)
    binary = os.path.join(out_dir, "sim")
    cmd = [cxx or os.environ.get("CXX", "g++"), "-std=c++17", "-O2", "-Wall", "-Wextra",   # src/Makefile's
           f'-DSIM_VERSION="mutant@{name}"', "-o", binary, os.path.join(out_dir, "sim.cpp")]
    p = subprocess.run(cmd, capture_output=True, text=True)
    if p.returncode != 0:
        raise RuntimeError(f"mutant {name} does not compile: {p.stderr.strip()[-400:]}")
    return binary


def run(name, out_dir):
    """(failed as it must, the test's output) for one mutant."""
    m = next(m for m in MUTANTS if m[0] == name)
    binary = build(name, out_dir)
    p = subprocess.run([sys.executable, os.path.join(HERE, m[1]), binary], capture_output=True, text=True,
                       timeout=600)
    return p.returncode != 0, (p.stdout + p.stderr).strip()


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--only", nargs="*")
    ap.add_argument("--keep", help="build the mutants here and keep them")
    ap.add_argument("--json", action="store_true", help="one JSON list on stdout, a row per mutant")
    a = ap.parse_args()
    ok, rows = True, []
    base = a.keep or tempfile.mkdtemp(prefix="sim-mutants-")
    try:
        for name, test, what, _ in MUTANTS:
            if a.only and name not in a.only:
                continue
            try:
                failed, out = run(name, os.path.join(base, name))
            except RuntimeError as e:
                failed, out = False, f"ERROR — {e}"
            ok &= failed
            rows.append({"mutant": name, "test": test, "takes_out": what, "test_failed": failed, "output": out})
            if not a.json:
                print(f"{name:24} {test:24} {'fails as it must' if failed else 'DOES NOT FAIL — the test cannot see the change'}"
                      f" ({what})")
                for line in out.splitlines():
                    print("    " + line)
    finally:
        if not a.keep:
            shutil.rmtree(base, ignore_errors=True)
    if a.json:
        print(json.dumps(rows, ensure_ascii=False, indent=1))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
