"""The per-thread fold-in (13.3; changelog D1–D6): the record read thread by thread, the threads matched across
repeats, the interrupt test of the pairs, the keystrokes' chains with the hops the record does not show placed, the
quiescent points, and the pooled landings."""

import collections
import gzip
import json
import math

import pytest

from meas import thread_fold_in
from meas.threads import pairs
from meas.threads.chains import common_path, event_chains, keystroke_chains, served_paths
from meas.threads.match import keys
from meas.threads.quiet import busy_stretches, next_quiescent
from meas.threads.read import process_kind, read_phase


def _gz(path, text):
    with gzip.open(path, "wt") as f:
        f.write(text)


def _row(t_in, run_ms, comm, tid, pid, state="S", delay_ms=0.0, cpu=3):
    """A `perf sched timehist` row: printed at the switch-out, t_in + run."""
    return f"{t_in + run_ms / 1000:15.6f} [{cpu:04d}]  {comm}[{tid}/{pid}]  0.000  {delay_ms:.3f}  {run_ms:.3f}  {state}\n"


def _wake(t, waker, wakee):
    return f"{t:15.6f} [0001]  {waker}  awakened: {wakee}\n"


def _landing(D, phase, rows, wakes, procs):
    _gz(D / f"perf.{phase}.timehist.txt.gz", "".join(rows))
    _gz(D / f"perf.{phase}.wakeups.txt.gz", "".join(wakes))
    (D / f"snap.{phase}.before.json").write_text(json.dumps({"procs": procs}))


PROCS = [{"pid": 100, "comm": "code", "cmd": "/usr/share/code/code --no-sandbox"},
         {"pid": 200, "comm": "code", "cmd": "/usr/share/code/code --type=renderer --lang=en-US"}]


def test_under_the_comm_rule_a_process_kind_is_its_comm():
    # D12: Thunderbird's crash helper takes its parent's pid as its first argument, which the chromium rule reads
    cmd = "/snap/thunderbird/1274/usr/lib/thunderbird/crashhelper 7216 6 /home/runner/snap"
    assert process_kind(cmd) == "main:7216"
    assert process_kind(cmd, "crashhelper", "comm") == "crashhelper"
    assert process_kind("/usr/lib/libreoffice/program/soffice.bin --norestore /tmp/doc/large.odt", "soffice.bin",
                        "comm") == "soffice.bin"


def test_the_kind_check_stops_on_repeats_that_list_the_same_processes_under_different_kinds():
    def ph(kinds):
        return {"procs": {i: {"comm": c, "kind": k, "cmd": "x"} for i, (c, k) in enumerate(kinds)},
                "threads": {i: {"pid": i} for i in range(len(kinds))}}
    a = ph([("thunderbird-bin", "main:tbprofile"), ("crashhelper", "main:7158")])
    b = ph([("thunderbird-bin", "main:tbprofile"), ("crashhelper", "main:7181")])
    assert thread_fold_in.kind_check([(1, "driven", a), (2, "driven", b)]) == [("driven", [1, 2], ["main:7158", "main:7181"])]
    c = ph([("thunderbird-bin", "thunderbird-bin"), ("crashhelper", "crashhelper")])
    d = ph([("thunderbird-bin", "thunderbird-bin"), ("crashhelper", "crashhelper")])
    assert thread_fold_in.kind_check([(1, "driven", c), (2, "driven", d)]) == []
    # a repeat with another process set is not held against the others
    e = ph([("thunderbird-bin", "main:tbprofile")])
    assert thread_fold_in.kind_check([(1, "driven", a), (3, "driven", e)]) == []


def test_a_process_kind_is_its_role_its_utility_sub_type_and_the_program_it_runs():
    assert process_kind("/usr/share/code/code --no-sandbox") == "main"
    assert process_kind("/usr/share/code/code --type=renderer") == "renderer"
    assert process_kind("/usr/share/code/code --type=utility --utility-sub-type=node.mojom.NodeService") \
        == "utility:node.mojom.NodeService"
    assert process_kind("/usr/share/code/code /usr/share/code/resources/app/extensions/node_modules/typescript/lib/"
                        "tsserver.js --serverMode") == "main:tsserver.js"


def test_a_keystroke_s_chain_is_read_as_wakes_at_their_recorded_point_in_the_waker_s_run(tmp_path):
    rows = [_row(0.9999, 0.1, "Runner.Worker", 900, 900),                       # the capture's first row: t0 = 1.0
            _row(1.1000, 1.0, "code", 100, 100),                                  # main: woken by X, runs 1 ms
            _row(1.1010, 0.5, "Compositor", 201, 200, state="R"),                 # preempted ...
            _row(1.1020, 0.5, "Compositor", 201, 200),                            # ... then blocks: one stretch
            _row(1.1016, 2.0, "code", 200, 200, cpu=2)]
    wakes = [_wake(1.1000, "Xvfb[50]", "code[100/100]"),
             _wake(1.1005, "code[100/100]", "Compositor[201/200]"),
             _wake(1.1013, "Compositor[201/200]", "code[200/200]")]
    _landing(tmp_path, "driven", rows, wakes, PROCS)
    ph = read_phase(str(tmp_path), "driven", 0.0)
    th = ph["threads"]
    assert set(th) == {100, 200, 201}
    main, comp, rend = th[100]["stretches"], th[201]["stretches"], th[200]["stretches"]
    assert main[0]["waker"] == "x" and main[0]["sends"] == [(500, 201, 0)]
    assert len(comp) == 1 and comp[0]["cpu"] == 1000 and len(comp[0]["segs"]) == 2
    assert comp[0]["waker"] == 100 and comp[0]["sends"] == [(300, 200, 0)]
    assert rend[0]["waker"] == 201 and rend[0]["ready"] == pytest.approx(101300, abs=1)


def test_a_thread_s_first_run_in_the_read_is_anchored_at_its_run_before_the_read_s_start(tmp_path):
    rows = [_row(0.9999, 0.1, "Runner.Worker", 900, 900),                       # t0 = 1.0; the read from 1.05
            _row(1.0100, 10.0, "pool", 300, 100),                                 # before the read: wakes 301 at 1.015
            _row(1.0600, 1.0, "pool", 301, 100, delay_ms=45.0),
            _row(1.2000, 1.0, "pool", 300, 100)]
    wakes = [_wake(1.0050, "swapper[0]", "pool[300/100]"),                       # ended the block before 1.010
             _wake(1.0150, "pool[300/100]", "pool[301/100]"),
             _wake(1.2000, "swapper[0]", "pool[300/100]")]
    _landing(tmp_path, "idle", rows, wakes, PROCS)
    ph = read_phase(str(tmp_path), "idle", 0.05)
    s300, s301 = ph["threads"][300]["stretches"], ph["threads"][301]["stretches"]
    assert len(s300) == 1 and s300[0]["waker"] == "swapper"
    assert s300[0]["ready"] == pytest.approx(150000, abs=1)          # 1.200 s, not the wakeup of 1.005 s
    assert s301[0]["waker"] == "unread" and s301[0]["sends"] == []
    assert ph["odd"]["waker's run before the read"] == 1


def test_threads_are_matched_across_repeats_by_kind_with_ties_broken_by_cpu():
    def phase(cpu_by_tid):
        return {"procs": {10: {"kind": "renderer"}, 20: {"kind": "renderer"}},
                "threads": {tid: {"pid": pid, "comm": comm, "stretches": [{"cpu": cpu}]}
                            for tid, (pid, comm, cpu) in cpu_by_tid.items()}}
    tkey, prank = keys([phase({10: (10, "code", 5), 11: (10, "pool", 1), 12: (10, "pool", 3),
                               20: (20, "code", 50)})])
    assert prank[20] == ("renderer", 0) and prank[10] == ("renderer", 1)
    assert tkey[20] == ("renderer", 0, "code", 0)
    assert tkey[12] == ("renderer", 1, "pool", 0) and tkey[11] == ("renderer", 1, "pool", 1)


def test_the_process_that_starts_the_named_one_ranks_first_of_its_kind():
    ph = {"procs": {10: {"kind": "utility"}, 20: {"kind": "utility"}},
          "threads": {tid: {"pid": pid, "comm": comm, "stretches": [{"cpu": cpu}]}
                      for tid, pid, comm, cpu in ((10, 10, "code", 5), (11, 10, "cpuUsage.sh", 1), (20, 20, "code", 50))}}
    assert keys([ph])[1] == {20: ("utility", 0), 10: ("utility", 1)}
    tkey, prank = keys([ph], first="cpuUsage.sh")
    assert prank == {10: ("utility", 0), 20: ("utility", 1)} and tkey[10] == ("utility", 0, "code", 0)


def test_the_poisson_tail_matches_its_sum_and_stays_finite_far_past_the_mean():
    for k, lam in ((5, 2.0), (50, 10.0), (3, 0.5)):
        brute = sum(math.exp(-lam + i * math.log(lam) - math.lgamma(i + 1)) for i in range(k, 400))
        assert pairs.poisson_sf(k, lam) == pytest.approx(brute, rel=1e-9)
    assert pairs.poisson_sf(5000, 10.0) == 0.0
    assert pairs.poisson_sf(828, 1098.0) == pytest.approx(1.0)


def _interrupt_phase(by_waker):
    """Thread 1 holds the CPU half of the first second; thread 2 has ten timer wakes and `by_waker` wakes the record
    gives to thread 1."""
    t2 = [{"ready": 1000 * i, "t_in": 1000 * i, "t_end": 1000 * i + 1, "cpu": 1, "waker": "swapper"} for i in range(10)]
    t2 += [{"ready": 20000 + 1000 * i, "t_in": 20000 + 1000 * i, "t_end": 20000 + 1000 * i + 1, "cpu": 1, "waker": 1}
           for i in range(by_waker)]
    return {"t0": 0.0, "t1": 1.0,
            "threads": {1: {"stretches": [{"ready": 0, "t_in": 0, "t_end": 500000, "cpu": 500000, "waker": None}]},
                        2: {"stretches": t2}}}


def test_a_pair_is_an_edge_only_well_above_what_interrupts_alone_give():
    tkey = {1: "busy", 2: "woken"}
    obs, exp = pairs.counts(_interrupt_phase(10), tkey)
    # ten timer wakes on a half-busy lane: twenty interrupts, half of them landing on thread 1
    assert exp[("busy", "woken")] == pytest.approx(10.0, rel=1e-3) and obs[("busy", "woken")] == 10
    assert not pairs.verdicts([(_interrupt_phase(10), tkey)])[("busy", "woken")]["edge"]
    assert pairs.verdicts([(_interrupt_phase(100), tkey)])[("busy", "woken")]["edge"]


KD, KC, KS = ("main", 0, "code", 0), ("renderer", 0, "Compositor", 0), ("renderer", 0, "code", 0)
TKEY = {1: KD, 2: KC, 3: KS}


def _st(ready, t_in, cpu, waker, sends=()):
    return {"ready": ready, "t_in": t_in, "t_end": t_in + cpu, "cpu": cpu, "segs": [(t_in, t_in + cpu)],
            "waker": waker, "sends": list(sends)}


def _chain_phase():
    return {"threads": {
        1: {"stretches": [_st(1000, 1000, 100, "x", [(50, 2, 0)]), _st(5000, 5000, 100, "x")]},
        2: {"stretches": [_st(1050, 1100, 100, 1, [(80, 3, 0)]), _st(5300, 5300, 100, "swapper")]},
        3: {"stretches": [_st(1180, 1200, 100, 2), _st(7000, 7000, 100, "swapper")]}}}


def test_a_keystroke_is_served_where_its_recorded_chain_reaches_the_input_serving_thread():
    ch = keystroke_chains(_chain_phase(), [900, 4900, 9000], {(KD, KC), (KC, KS)}, TKEY, 1, 3)
    assert ch[0]["how"] == "served" and ch[0]["served"] == (3, 0)
    assert [h[6] for h in ch[0]["hops"]] == ["recorded", "recorded"]
    assert ch[1]["how"] == "unserved"
    path, share = common_path(served_paths(ch, TKEY))
    assert path == [KD, KC, KS] and share == 1.0


def test_a_hop_the_record_does_not_show_is_placed_on_the_path_at_the_sender_s_end():
    ch = keystroke_chains(_chain_phase(), [900, 4900, 9000], {(KD, KC), (KC, KS)}, TKEY, 1, 3, path=[KD, KC, KS])
    c = ch[1]
    assert c["how"] == "placed" and c["placed"] == [1, 2] and c["served"] == (3, 1)
    assert c["hops"] == [(1, 1, 100, 2, 1, 0, "placed"), (2, 1, 100, 3, 1, 0, "placed")]


def test_a_wake_through_a_pair_the_interrupt_test_drops_does_not_carry_a_chain():
    ch = keystroke_chains(_chain_phase(), [900, 4900, 9000], {(KD, KC)}, TKEY, 1, 3)
    assert ch[0]["how"] == "unserved"


def test_quiescent_points_are_the_gaps_in_the_tree_s_runnable_time():
    ph = {"threads": {1: {"stretches": [{"ready": 0, "t_end": 10}, {"ready": 30, "t_end": 40}]},
                      2: {"stretches": [{"ready": 5, "t_end": 20}]}}}
    busy = busy_stretches(ph)
    assert busy == [(0, 20), (30, 40)]
    assert next_quiescent(busy, 7) == 20 and next_quiescent(busy, 25) == 25 and next_quiescent(busy, 40) == 40


def test_the_fold_in_reads_every_pooled_landing_and_leaves_out_the_pool_s_exclusions(tmp_path):
    rel = tmp_path / "meas-ci-x"
    for run, rep in (("111", 1), ("111", 2), ("222", 3), ("333", 3)):
        (rel / "batch" / run / f"meas-interactive-code-r{rep}-full").mkdir(parents=True)
    spec = {"release": "meas-ci-x", "landing": "meas-interactive-code-r*-full", "exclude": {(3, "333")}, "repeats": 3}
    got = thread_fold_in.landings(str(tmp_path), spec)
    assert [(i, r, run) for i, r, run, _, _ in got] == [(1, 1, "111"), (2, 2, "111"), (3, 3, "222")]
    with pytest.raises(SystemExit):
        thread_fold_in.landings(str(tmp_path), {**spec, "exclude": set()})
    assert collections.Counter(r for _, r, _, _, _ in got) == {1: 1, 2: 1, 3: 1}


def test_a_placed_hop_carries_the_keystroke_on_only_from_its_wait():
    """D4: a hop placed partway into the receiver's run — it was already running when the sender passed the input
    on — continues the chain only by a send at or after that point; a send earlier in the run went before the
    keystroke reached it, so the next hop is placed at the run's end."""
    seg = lambda a, b: (a, b)
    ph = {"threads": {
        1: {"stretches": [_st(1000, 1000, 100, "x")]},                         # the keystroke's seed, no send
        2: {"stretches": [{"ready": 800, "t_in": 800, "t_end": 1300, "cpu": 250, "segs": [seg(800, 900), seg(1150, 1300)],
                           "waker": "swapper", "sends": [(20, 3, 0)]}]},       # running at the keystroke; sends early
        3: {"stretches": [_st(820, 840, 30, 2), _st(2000, 2000, 30, "swapper")]}}}
    ch = keystroke_chains(ph, [900, 5000], {(KD, KC), (KC, KS)}, TKEY, 1, 3, path=[KD, KC, KS])
    c = ch[0]
    assert c["how"] == "placed" and c["served"] == (3, 1)
    assert c["hops"] == [(1, 0, 100, 2, 0, 100, "placed"), (2, 0, 250, 3, 1, 0, "placed")]


def test_a_process_with_no_command_line_and_no_thread_running_is_not_listed():
    """D11 (`linux-proc-pid-cmdline`): a zombie — no command line in the snapshots, no thread that runs — is not a
    telemetry entry; a live process whose threads do not run (a zygote) still is (decision 8)."""
    ph = {"procs": {1: {"comm": "code", "kind": "main", "cmd": "/usr/share/code/code"},
                    2: {"comm": "code", "kind": "zygote", "cmd": "/usr/share/code/code --type=zygote"},
                    3: {"comm": "gsettings", "kind": "main", "cmd": ""}},
          "threads": {1: {"pid": 1, "comm": "code", "stretches": []}}}
    assert thread_fold_in.unlisted(ph) == {3: "gsettings"}
    doc = thread_fold_in.phase_doc({**ph, "t0": 0.0, "t1": 1.0}, {1: ("main", 0, "code", 0)},
                                   {1: ("main", 0), 2: ("zygote", 0), 3: ("main", 1)}, set())
    assert [p["comm"] for p in doc["procs"]] == ["code", "code"]


def test_an_entry_pools_several_sources_numbered_in_pool_order(tmp_path):
    """Thunderbird's driven phase and send from one campaign, its idle phase from another over two releases: the files
    numbered by source, then repeat, from 1; each landing's own repeat beside the file's number; an excluded landing
    and a short pool refused."""
    for rel, run, rep in [("A", "1", 1), ("A", "1", 2), ("B", "7", 1), ("C", "8", 3), ("B", "9", 2)]:
        (tmp_path / rel / run / f"meas-x-r{rep}-full").mkdir(parents=True)
    spec = {"kind": "comm", "sources": [
        {"release": "A", "source": "a", "assets": ["a.zip"], "landing": "meas-x-r*-full", "repeats": 2, "phases": {"driven": 0.0}},
        {"releases": ["B", "C"], "source": "b", "assets": {"B": ["b.zip"], "C": ["c.zip"]}, "landing": "meas-x-r*-full",
         "exclude": {(2, "9")}, "repeats": 2, "phases": {"idle": 0.0}}]}
    got = [(i, rep, run, src["release"], src["source"], src["kind"]) for i, rep, run, D, src in thread_fold_in.landings(str(tmp_path), spec)]
    assert got == [(1, 1, "1", "A", "a", "comm"), (2, 2, "1", "A", "a", "comm"), (3, 1, "7", "B", "b", "comm"),
                   (4, 3, "8", "C", "b", "comm")]
    spec["sources"][1]["repeats"] = 3
    with pytest.raises(SystemExit, match="2 landings for 3 pooled repeats of b"):
        thread_fold_in.landings(str(tmp_path), spec)


def test_a_wake_by_the_measurement_s_input_is_read_as_injected(tmp_path):
    """D17: the X server's wake of a thread right after `xdotool` woke that X server thread is injected, one right
    after a thread of the tree woke it (a reply) is not; a harness process's own wake of the driver's channel (the
    driver's request) is, and of another thread (a peer's answer, the SMTP peer's to Thunderbird) is not."""
    procs = [{"pid": 100, "comm": "gimp", "cmd": "gimp"}, {"pid": 300, "comm": "script-fu", "cmd": "script-fu"}]
    rows = [_row(0.9999, 0.1, "Runner.Worker", 900, 900),
            _row(1.1000, 0.1, "gimp", 100, 100), _row(1.2000, 0.1, "gimp", 100, 100),
            _row(1.3000, 0.1, "script-fu", 300, 300), _row(1.4000, 0.1, "gimp", 100, 100)]
    wakes = [_wake(1.0990, "xdotool[700]", "Xvfb[50]"), _wake(1.1000, "Xvfb[50]", "gimp[100/100]"),
             _wake(1.1990, "gimp[100/100]", "Xvfb[50]"), _wake(1.2000, "Xvfb[50]", "gimp[100/100]"),
             _wake(1.3000, "python3[800]", "script-fu[300/300]"), _wake(1.4000, "python3[810]", "gimp[100/100]")]
    _landing(tmp_path, "op", rows, wakes, procs)
    th = read_phase(str(tmp_path), "op", 0.0, "comm")["threads"]
    assert [(s["waker"], s["injected"]) for s in th[100]["stretches"]] == [("x", True), ("x", False), ("harness", False)]
    assert [(s["waker"], s["injected"]) for s in th[300]["stretches"]] == [("harness", True)]


def test_an_injected_event_s_chain_runs_to_the_input_serving_thread_before_the_next_one():
    """D17: each injected event is seeded where it lands and walked as a keystroke's chain, bounded by the next
    injected event; one whose chain does not reach the input-serving thread is unserved, and no hop is placed."""
    ph = _chain_phase()
    for tid, j in ((1, 0), (1, 1)):
        ph["threads"][tid]["stretches"][j]["injected"] = True
    ch = event_chains(ph, {(KD, KC), (KC, KS)}, TKEY, 3)
    assert [(c["seed"], c["how"], c.get("served")) for c in ch] == [((1, 0), "served", (3, 0)), ((1, 1), "unserved", None)]
    assert ch[0]["kind"] == "x" and [h[6] for h in ch[0]["hops"]] == ["recorded", "recorded"]


def test_an_injected_event_whose_chain_stops_short_is_placed_on_the_event_path():
    """D18: where the record shows no hop — the X reader hands the event to a main thread already running — the
    missing hops are placed on the entry's event path as D4 places a keystroke's."""
    ph = _chain_phase()
    for tid, j in ((1, 0), (1, 1)):
        ph["threads"][tid]["stretches"][j]["injected"] = True
    ch = event_chains(ph, {(KD, KC), (KC, KS)}, TKEY, 3, path=[KD, KC, KS])
    assert [(c["how"], c.get("served")) for c in ch] == [("served", (3, 0)), ("placed", (3, 1))]
    assert ch[1]["placed"] == [1, 2] and [h[6] for h in ch[1]["hops"]] == ["placed", "placed"]


def test_an_operation_s_own_processes_are_ranked_within_their_operation():
    """D20: Kdenlive starts one `kdenlive_render` a render; each is ranked among its own operation's processes, after
    the kind's lasting ones, so the busiest of every render takes one key."""
    st = lambda cpu: {"stretches": [{"cpu": cpu}]}
    ph = {"procs": {1: {"kind": "kdenlive"}, 10: {"kind": "kdenlive_render", "transient": True, "op": 0},
                    11: {"kind": "kdenlive_render", "transient": True, "op": 0},
                    20: {"kind": "kdenlive_render", "transient": True, "op": 1}},
          "threads": {1: {"pid": 1, "comm": "kdenlive", **st(5)}, 10: {"pid": 10, "comm": "kdenlive_render", **st(1)},
                      11: {"pid": 11, "comm": "kdenlive_render", **st(9)}, 20: {"pid": 20, "comm": "kdenlive_render", **st(7)}}}
    tkey, prank = keys([ph])
    assert prank[11] == ("kdenlive_render", 0) and prank[10] == ("kdenlive_render", 1) and prank[20] == ("kdenlive_render", 0)
    assert tkey[11] == tkey[20] == ("kdenlive_render", 0, "kdenlive_render", 0)


def test_where_no_switch_out_state_is_recorded_a_resume_after_preemption_is_folded_into_its_run(tmp_path):
    """D21: the 2026-09-18 campaign records no switch-out state; a schedule-in with no wakeup event since the one
    before it is the run resumed after preemption (9.5 D21), one stretch with it, not a run of its own."""
    rows = [_row(0.9999, 0.1, "Runner.Worker", 900, 900),
            _row(1.1000, 1.0, "gimp", 100, 100, state=""), _row(1.1050, 1.0, "gimp", 100, 100, state=""),
            _row(1.2000, 1.0, "gimp", 100, 100, state="")]
    wakes = [_wake(1.1000, "Xvfb[50]", "gimp[100/100]"), _wake(1.2000, "swapper[0]", "gimp[100/100]")]
    _landing(tmp_path, "op", rows, wakes, [{"pid": 100, "comm": "gimp", "cmd": "gimp"}])
    ph = read_phase(str(tmp_path), "op", 0.0, "comm")
    st = ph["threads"][100]["stretches"]
    assert [(s["waker"], s["cpu"], len(s["segs"])) for s in st] == [("x", 2000, 2), ("swapper", 1000, 1)]
    assert ph["odd"]["resumes folded"] == 1


def test_a_video_cycle_starts_at_the_frame_s_timer_wake_before_its_copy():
    """D23: `vo` wakes on its timer about 1 ms before each frame copy (a run of 1 ms or more); the cycle starts there,
    or at the copy where no timer wake of it lies within 5 ms before."""
    st = lambda ready, cpu, waker: {"ready": ready, "cpu": cpu, "waker": waker}
    runs = [st(0, 50, "swapper"), st(100, 50, "x"), st(1100, 2500, "x"), st(20000, 5, 1),
            st(33000, 50, "swapper"), st(34100, 2400, "x"), st(70000, 2600, "x")]
    assert thread_fold_in.cycle_runs(runs, "timer-frame") == [0, 4, 6]
    assert thread_fold_in.cycle_runs(runs, "frame") == [2, 5, 6]


def test_a_repeat_pooled_from_two_runs_is_two_landings(tmp_path):
    # D27 (9.8 D24): Element's repeat 17 pooled from two runs; the count still holds the pool to its repeats
    rel = tmp_path / "meas-ci-x"
    for run, rep in (("a", 1), ("a", 2), ("b", 2)):
        (rel / f"meas-desktop-element-r{rep}-{run}" / f"meas-desktop-element-r{rep}-full").mkdir(parents=True)
    spec = {"release": "meas-ci-x", "landing": "meas-desktop-element-r*-full", "exclude": set(), "repeats": 3}
    got = thread_fold_in.landings(str(tmp_path), spec)
    assert [(i, r, run) for i, r, run, _, _ in got] == [
        (1, 1, "meas-desktop-element-r1-a"), (2, 2, "meas-desktop-element-r2-a"), (3, 2, "meas-desktop-element-r2-b")]
    with pytest.raises(SystemExit):
        thread_fold_in.landings(str(tmp_path), {**spec, "repeats": 2})


def test_the_session_s_processes_are_the_ones_its_census_names_for_the_program(tmp_path):
    # D27: the session recording holds no snapshot; its census names each program's instances by cgroup
    from meas.threads.read import tree
    procs = [{"pid": 7, "comm": "gnome-shell", "cmd": "/usr/bin/gnome-shell --headless"},
             {"pid": 8, "comm": "pipewire", "cmd": "/usr/bin/pipewire"}]
    for edge in ("start", "end"):
        (tmp_path / f"census.steady.{edge}.json").write_text(json.dumps(
            {"instances": {"gnome-shell": {"gnome-shell": [7]}, "pipewire": {"pipewire": [8]}}, "procs": procs}))
    assert tree(str(tmp_path), "steady", "comm", census="gnome-shell") == {
        7: {"comm": "gnome-shell", "kind": "gnome-shell", "cmd": "/usr/bin/gnome-shell --headless"}}
    with pytest.raises(SystemExit):
        tree(str(tmp_path), "steady", "comm", census="tracker-miner-fs")


def test_the_offset_in_a_stretch_reads_the_same_through_its_index():
    # 14.8: the backup's stretches of hundreds of thousands of segments, read without a scan from their start
    import random
    import types
    from meas.threads import read
    rng, t, segs = random.Random(1), 1000.0, []
    for _ in range(400):
        a = t + rng.choice([0.0, 1e-6, 0.0004, -1e-6])
        b = round(a + rng.choice([4e-6, 0.0002, 0.01]), 6)
        segs.append((round(a, 6), b))
        t = b
    st = types.SimpleNamespace(segs=segs)
    index = read._segment_index(st)
    at = [x for s in segs for x in s] + [rng.uniform(999.99, t + 0.01) for _ in range(3000)]
    assert all(read._offset_in(st, x, index) == read._offset_in(st, x) for x in at)


def test_a_job_inside_a_longer_process_takes_the_wake_in_it_over_one_from_before_it():
    # 14.8: a thread woken again while it still ran, then asleep until the job reached it; without `since`, the first
    from meas.threads import read
    st = [read.stretches([types_seg(1, 0.0, 1.0, "S"), types_seg(1, 50.0, 51.0, "S")])]
    wakes = {1: [(0.5, "other", None, None), (49.9, "tree", 2, None)]}
    ready = lambda **k: [round(s.ready, 3) for s in read.attach_wakers(st[0], wakes, **k)[0][1]]
    assert ready()[1] == 0.5
    assert ready(since=40.0)[1] == 49.9
    assert ready(since=60.0)[1] == 0.5


def types_seg(tid, t_in, t_end, state):
    from meas.build.analyze import Seg
    return Seg(t_in, t_in, t_end, (t_end - t_in) * 1000, "a", tid, tid, state, 3)


def test_a_phases_short_lived_processes_are_one_thread_of_the_process_that_starts_them(tmp_path):
    # 14.8: `sh` (20), forked by the listed process 10, forks `cat` (21) and waits for it, sleeps, then forks `cat` (22);
    # one thread of 10's, runnable while either is, two stretches, its CPU theirs
    import gzip
    from meas.build.analyze import Seg
    from meas.threads import read
    row = lambda t, comm, tid, delay, run, state: f"  {t:.6f} [0003]  {comm}[{tid}]   0.000  {delay:.3f}  {run:.3f}  {state}\n"
    fork = lambda t, pc, p, cc, c: f" {t:.6f}: sched:sched_process_fork: comm={pc} pid={p} child_comm={cc} child_pid={c}\n"
    with gzip.open(tmp_path / "perf.play.timehist.txt.gz", "wt") as f:
        f.write(row(1.001, "code", 10, 0, 1.0, "S") + row(1.003, "sh", 20, 1.0, 2.0, "S") + row(1.007, "cat", 21, 0.5, 4.0, "Z")
                + row(1.008, "sh", 20, 0.0, 1.0, "S") + row(2.009, "sh", 20, 0.0, 1.0, "S") + row(2.012, "cat", 22, 0.2, 3.0, "Z"))
    with gzip.open(tmp_path / "perf.play.forks.txt.gz", "wt") as f:
        f.write(fork(1.0005, "code", 10, "code", 20) + fork(1.0025, "sh", 20, "sh", 21) + fork(2.0085, "sh", 20, "sh", 22))
    listed = {10: {"comm": "code", "kind": "main", "cmd": ""}}
    rows = [read.load_rows(str(tmp_path / "perf.play.timehist.txt.gz"), {10})[0]][0]
    out, joined, starts = read.join_short(str(tmp_path), "play", listed, rows, "cpuUsage.sh")
    mine = [r for r in out if r.comm == "cpuUsage.sh"]
    assert {(r.tid, r.pid) for r in mine} == {(20, 10)} and set(joined) == {20, 21, 22} and starts == [(1.0005, 10)]
    st = read.stretches(mine)[20]
    assert [round(s.cpu * 1000, 3) for s in st] == [7.0, 4.0] and [len(s.segs) for s in st] == [3, 2]
    assert sum(r.run for r in mine) == 11.0
