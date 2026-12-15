"""Aggregates — docs/harness/metrics.md §8, the trace-derived ones, over one run's records.

`compute_aggregates` takes the typed rows of one records file (what
`records.read_csv` returns) and yields aggregate rows: one per
(entity, metric, aggregate, cause, channel, window, index) with a value. The
`ready_wait` aggregates come per cause and, for cause `wake`, per channel kind
as well (§8). Interaction latency is `input_latency`'s, one row per keystroke
from its wake event (§6.12), and an application's own timer and event wakes'
`app_latency`'s (§6.13), each with the count of its censored rows beside the
statistics, and `app_latency`'s with the count of its dropped timer wakes' rows. Every trace
aggregate §8 lists is here whether a scoring term weights it or not, so the
scorer, the guards, and the report read one file (`harness/aggregates/schema/`).
The recognition aggregates are the grader's (sub-task 8.4), not this module's.

Windows: the whole file always; plus, per (entity, metric), any windows the
scoring spec's terms name — the caller passes them. A window keeps rows whose
anchor `t` lies in the closed interval, as the observation window keeps
observations "at or before" `T_end`.

The per-switch excess and its boost variant (§8) need the interactive task the
scoring spec names for the file — the caller passes `interactive`, each entity
of the file's latency terms with the metric its term reads, `input_latency` or
`app_latency` — and the `boost_window` rows the primitives emit (§6.10,
sub-task 8.10). Its rows are that metric's, a censored one at its lower bound.
Inside a switch window (or the boost windows of that config interval) means the
row's `t`, its wake, lies in it; "the rest of that config interval outside any
window" is the interval's rows in neither. A variant is written only when both
sides have rows.

The flip aggregates (9.21 spec, decision 7; the hold-time plan's step 1) are
three more rows over the config schedule, computed by `flip_aggregates` from
what already exists — the schedule, the recognition log, the run's graded
queries and the per-switch excess rows above: the number of configuration
changes the daemon applied (an applied entry whose algorithm, params or cap
differ from the entry before it), the number of those whose query the grader
marked `config_correct` 0 (one query yields one schedule entry, data-contracts
§7, so entry k is query k − 1's), and the sum of the per-switch excess over the
wrong changes that were switches into MLFQ, where the excess is defined. They
are emitted for a recognizing run only; `fixed` consults no recognizer.

Values are written as decimal strings at a fixed precision (`fmt`) so identical
records give identical files: twelve places here, because the scorer divides
these values and its own six-place shares must be exact to their last digit
(a six-place progress made an exact −0.5 share read −0.499995). Percentiles are
computed exactly on the integer records with numpy's "linear" convention
(position (n − 1)·p/100 on the sorted values, interpolate between the two
neighbours; R type 7), so no float noise reaches the file.
"""

import bisect
import json
from decimal import ROUND_HALF_EVEN, Decimal
from fractions import Fraction

import numpy as np
import pandas as pd

T_INTERACTION_US = 100_000          # metrics doc §10
PERCENTILE_METHOD = "linear"        # numpy's linear interpolation, R type 7 (metrics doc §8)
PLACES = 12                         # decimal places in the aggregates file

IDENTITY = ("workload_id", "condition", "table", "seed", "boot_default", "telemetry")
COLUMNS = IDENTITY + ("entity", "metric", "aggregate", "cause", "channel",
                      "window_start_us", "window_end_us", "index", "value")
PROVENANCES = ("unmodified", "clamped", "held", "fallback")
FLIP_AGGREGATES = ("change_count", "wrong_change_count", "wrong_switch_excess_sum")   # 9.21 decision 7


def fmt(x, places=PLACES) -> str:
    """A number as a decimal string with `places` places, exactly rounded (half to even)."""
    if isinstance(x, Fraction):
        d = Decimal(x.numerator) / Decimal(x.denominator)
    elif isinstance(x, (int, np.integer)):
        d = Decimal(int(x))
    else:
        d = Decimal(repr(float(x)))
    return format(d.quantize(Decimal(1).scaleb(-places), rounding=ROUND_HALF_EVEN), "f")


def percentile(values, p) -> Fraction:
    """The p-th percentile by numpy's `linear` method, computed exactly on the sorted values."""
    v = sorted(int(x) for x in values)
    if not v:
        raise ValueError("percentile of no values")
    h = Fraction(len(v) - 1) * Fraction(p, 100)
    k = int(h)                                   # floor; h ≥ 0
    if k + 1 >= len(v):
        return Fraction(v[-1])
    return Fraction(v[k]) + (h - k) * (v[k + 1] - v[k])


def run_identity(rows) -> dict:
    ids = {tuple(str(r.get(k, "")) for k in IDENTITY) for r in rows}
    if len(ids) != 1:
        raise ValueError(f"records of more than one run: {sorted(ids)}")
    return dict(zip(IDENTITY, next(iter(ids))))


def _in_window(t, window):
    start, end = window
    return (start is None or t >= start) and (end is None or t <= end)


def _within_any(windows):
    """Whether a time lies in any of the closed windows [a, b], as `any(a <= t <= b for a, b in windows)`: the
    windows sorted by start once, each beside the latest end among the windows starting at or before it, so t is
    in one exactly when the last start at or before t carries an end at or after t."""
    windows = sorted(windows)
    starts, reach, latest = [a for a, _ in windows], [], None
    for _, b in windows:
        latest = b if latest is None or b > latest else latest
        reach.append(latest)

    def within(t):
        i = bisect.bisect_right(starts, t) - 1
        return i >= 0 and reach[i] >= t
    return within


FRAME_CHUNK = 1 << 20          # rows per chunk when the frame consumes its rows


def _frame_consuming(rows):
    """`pd.DataFrame(rows)` built a chunk at a time, each chunk of rows released from the list once its frame
    exists, so the rows and the whole frame never coexist (10.4 decision 2: c6-dual's fourteen million rows).
    The chunks are joined in order with their columns in order of first appearance, as one frame from the whole
    list has them; a column a chunk lacks is NaN there, as a key a row lacks is."""
    if len(rows) <= FRAME_CHUNK:
        df = pd.DataFrame(rows)
        rows.clear()
        return df
    chunks = []
    while rows:
        part = rows[:FRAME_CHUNK]
        del rows[:FRAME_CHUNK]
        chunks.append(pd.DataFrame(part))
        del part
    columns = list(dict.fromkeys(c for chunk in chunks for c in chunk.columns))
    df = pd.concat(chunks, ignore_index=True, sort=False)
    return df[columns] if list(df.columns) != columns else df


def compute_aggregates(rows, windows=None, interactive=None, consume=False):
    """Aggregate rows for one run. `windows`: {(entity, metric): [(start_us, end_us), …]};
    `interactive`: {entity: latency metric}, whose rows the per-switch excess aggregates measure.
    With `consume` the list of rows is emptied as it is read, its memory going to the frame (the runner's
    records build, which writes the rows before it aggregates them)."""
    windows = windows or {}
    interactive = interactive or {}
    identity = run_identity(rows)
    df = _frame_consuming(rows) if consume else pd.DataFrame(rows)
    for col in ("cause", "channel", "provenance", "algorithm", "index", "period_us", "skipped", "censored"):
        if col not in df.columns:
            df[col] = np.nan
    out = []

    def emit(entity, metric, aggregate, value, cause="", window=(None, None), index="", channel=""):
        start, end = window
        out.append({**identity, "entity": entity, "metric": metric, "aggregate": aggregate,
                    "cause": cause, "channel": channel,
                    "window_start_us": "" if start is None else str(start),
                    "window_end_us": "" if end is None else str(end),
                    "index": "" if index == "" else str(index),
                    "value": fmt(value)})

    busy = df[df["metric"] == "busy"]
    t_end = int(busy["t"].iloc[0]) if len(busy) else None

    def windows_for(entity, metric):
        return [(None, None)] + list(windows.get((entity, metric), []))

    # --- ready_wait: per entity, per cause (and any cause), wake per channel too, per window
    rw = df[df["metric"] == "ready_wait"]
    for entity, g in rw.groupby("entity", sort=True):
        filters = [("", "")] + [(c, "") for c in sorted(g["cause"].dropna().unique())]
        wake = g[g["cause"] == "wake"]
        filters += [("wake", ch) for ch in sorted(wake["channel"].dropna().unique())]
        for window in windows_for(entity, "ready_wait"):
            for cause, channel in filters:
                sel = g if cause == "" else g[g["cause"] == cause]
                if channel:
                    sel = sel[sel["channel"] == channel]
                sel = sel[[_in_window(int(t), window) for t in sel["t"]]]
                if sel.empty:
                    continue
                vals = sel["value"].astype(int).tolist()
                kw = dict(cause=cause, window=window, channel=channel)
                emit(entity, "ready_wait", "count", len(vals), **kw)
                emit(entity, "ready_wait", "mean", Fraction(sum(vals), len(vals)), **kw)
                for p, name in ((50, "p50"), (95, "p95"), (99, "p99")):
                    emit(entity, "ready_wait", name, percentile(vals, p), **kw)
                emit(entity, "ready_wait", "max", max(vals), **kw)
                over = sum(1 for v in vals if v > T_INTERACTION_US)
                emit(entity, "ready_wait", "over_threshold", Fraction(over, len(vals)), **kw)

    # --- input_latency and app_latency: per entity, per window; a censored row's value is its
    # lower bound (§6.12, §6.13), an app_latency row of a dropped timer wake (skipped) is counted
    # with the rest, its two channels pooled (2026-10-31, decisions 3, 7). The interaction
    # threshold is a keystroke's (§10)
    for metric in ("input_latency", "app_latency"):
        il = df[df["metric"] == metric]
        for entity, g in il.groupby("entity", sort=True):
            for window in windows_for(entity, metric):
                sel = g[[_in_window(int(t), window) for t in g["t"]]]
                if sel.empty:
                    continue
                vals = sel["value"].astype(int).tolist()
                kw = dict(window=window)
                emit(entity, metric, "count", len(vals), **kw)
                emit(entity, metric, "censored_count", int((sel["censored"].fillna(0).astype(int) == 1).sum()), **kw)
                if metric == "app_latency":
                    emit(entity, metric, "skipped_count", int((sel["skipped"].fillna(0).astype(int) == 1).sum()), **kw)
                emit(entity, metric, "mean", Fraction(sum(vals), len(vals)), **kw)
                for p, name in ((50, "p50"), (95, "p95"), (99, "p99")):
                    emit(entity, metric, name, percentile(vals, p), **kw)
                emit(entity, metric, "max", max(vals), **kw)
                if metric == "input_latency":
                    over = sum(1 for v in vals if v > T_INTERACTION_US)
                    emit(entity, metric, "over_threshold", Fraction(over, len(vals)), **kw)

    # --- job: per entity, per window. A skipped tick (metrics doc §6.2, the TIMER skip
    # rule) is a job row with no completion: it counts, it is missed, it has no latency.
    jobs = df[df["metric"] == "job"]
    for entity, g in jobs.groupby("entity", sort=True):
        for window in windows_for(entity, "job"):
            sel = g[[_in_window(int(t), window) for t in g["t"]]]
            if sel.empty:
                continue
            is_skipped = sel["skipped"].fillna(0).astype(int) == 1
            done = sel[~is_skipped]
            vals = done["value"].astype(int).tolist()
            periods = done["period_us"].astype(int).tolist()
            n = len(sel)
            emit(entity, "job", "count", n, "", window)
            missed = sum(1 for v, per in zip(vals, periods) if v > per) + int(is_skipped.sum())
            emit(entity, "job", "miss_rate", Fraction(missed, n), "", window)
            if vals:
                emit(entity, "job", "latency_p50", percentile(vals, 50), "", window)
                emit(entity, "job", "latency_p99", percentile(vals, 99), "", window)

    # --- lifetime rows: progress, completion, turnaround (and the censored bound), preempts
    per_entity = {}
    for metric in ("cpu_delivered", "demand", "completed", "turnaround", "preempt_count"):
        for _, r in df[df["metric"] == metric].iterrows():
            per_entity.setdefault(r["entity"], {})[metric] = (int(r["t"]), int(r["value"]))
    # the censored bound's arrival is the task's `arrival` row, its task_arrive line's time
    # (metrics doc §6.6, §9) — a WAIT-first task has no ready(cause = arrive) row
    arrivals = {r["entity"]: int(r["value"]) for _, r in df[df["metric"] == "arrival"].iterrows()}
    lane_preempts = 0
    for entity in sorted(per_entity):
        m = per_entity[entity]
        if "cpu_delivered" in m and "demand" in m and m["demand"][1] > 0:
            emit(entity, "cpu_delivered", "progress", Fraction(m["cpu_delivered"][1], m["demand"][1]))
        if "completed" in m:
            emit(entity, "completed", "completion", m["completed"][1])
        if "turnaround" in m:
            emit(entity, "turnaround", "turnaround", m["turnaround"][1])
        elif "completed" in m and m["completed"][1] == 0 and entity in arrivals and t_end is not None:
            emit(entity, "turnaround", "turnaround_censored", t_end - arrivals[entity])
        if "preempt_count" in m:
            emit(entity, "preempt_count", "preempt_count", m["preempt_count"][1])
            lane_preempts += m["preempt_count"][1]
    if any("preempt_count" in m for m in per_entity.values()):
        emit("lane", "preempt_count", "preempt_count", lane_preempts)

    # --- config_interval: provenance shares, fallback share, config age
    ci = df[df["metric"] == "config_interval"]
    if len(ci):
        vals = ci["value"].astype(int).tolist()
        total = sum(vals)
        n = len(vals)
        for prov in PROVENANCES:
            sel = ci[ci["provenance"] == prov]
            t_share = Fraction(int(sel["value"].astype(int).sum()), total) if total else Fraction(0)
            emit("schedule", "config_interval", f"time_share_{prov}", t_share)
            emit("schedule", "config_interval", f"count_share_{prov}", Fraction(len(sel), n))
        fb = ci[ci["provenance"].isin(["fallback", "held"])]
        emit("schedule", "config_interval", "fallback_share",
             Fraction(int(fb["value"].astype(int).sum()), total) if total else Fraction(0))
        emit("schedule", "config_interval", "config_age_count", n)
        emit("schedule", "config_interval", "config_age_mean", Fraction(total, n))
        for p, name in ((50, "config_age_p50"), (99, "config_age_p99")):
            emit("schedule", "config_interval", name, percentile(vals, p))
        emit("schedule", "config_interval", "config_age_max", max(vals))

    # --- switch_window: share of the window inside switch windows; per-switch excess (two variants)
    sw = df[df["metric"] == "switch_window"]
    if len(sw) and t_end:
        inside = sum(min(int(v), t_end - int(t)) for t, v in zip(sw["t"], sw["value"]))
        emit("schedule", "switch_window", "share_inside_switch_windows", Fraction(inside, t_end))
        bw = df[df["metric"] == "boost_window"]
        ci = df[df["metric"] == "config_interval"]
        for _, s_row in sw[sw["algorithm"] == "MLFQ"].iterrows():
            t_s, v_s, idx = int(s_row["t"]), int(s_row["value"]), int(s_row["index"])
            interval = ci[ci["index"].astype("Int64") == idx]
            if interval.empty:
                continue
            t_i_end = int(interval["t"].iloc[0]) + int(interval["value"].iloc[0])
            in_boosts = _within_any([(int(t), int(t) + int(v)) for t, v in zip(bw["t"], bw["value"])
                                     if t_s <= int(t) <= t_i_end])
            for entity, metric in interactive.items():
                g = df[(df["metric"] == metric) & (df["entity"] == entity)]
                pts = [(int(t), int(v)) for t, v in zip(g["t"], g["value"]) if t_s <= int(t) <= t_i_end]
                in_switch = [v for t, v in pts if t <= t_s + v_s]
                in_boost = [v for t, v in pts if in_boosts(t)]
                outside = [v for t, v in pts if t > t_s + v_s and not in_boosts(t)]
                if not outside:
                    continue
                mean_out = Fraction(sum(outside), len(outside))
                if in_switch:
                    emit(entity, "switch_window", "excess_switch",
                         Fraction(sum(in_switch), len(in_switch)) - mean_out, index=idx)
                if in_boost:
                    emit(entity, "switch_window", "excess_boost",
                         Fraction(sum(in_boost), len(in_boost)) - mean_out, index=idx)

    # --- busy: utilisation and idle
    if t_end:
        b = int(busy["value"].iloc[0])
        emit("lane", "busy", "utilisation", Fraction(b, t_end))
        emit("lane", "busy", "idle", t_end - b)
        emit("lane", "busy", "t_end", t_end)

    out.sort(key=sort_key)
    return out


def _config_of(entry):
    return (entry.algorithm, json.dumps(entry.params, sort_keys=True), entry.batch_bandwidth_cap,
            json.dumps(entry.weights, sort_keys=True))   # exp/cfs-weights: a reweight is a change


def flip_aggregates(agg_rows, schedule, log, grade_rows):
    """The three flip rows (9.21 decision 7) for one recognizing run, from the run's aggregate rows (its identity, its
    `t_end`, its per-switch excess rows), its config schedule, its recognition log and its graded queries
    (`grader.grade_log` rows). An entry applied at or after `T_end` is ignored (data-contracts §7); a query without a
    `config_correct` row — ungraded, or no driver table — counts as a change but never as a wrong one."""
    if not agg_rows:
        return []
    identity = {k: agg_rows[0][k] for k in IDENTITY}
    t_end = next((int(Decimal(r["value"])) for r in agg_rows
                  if r["entity"] == "lane" and r["metric"] == "busy" and r["aggregate"] == "t_end"), None)
    wrong_at = {int(r["t"]) for r in grade_rows if r["metric"] == "config_correct" and int(r["value"]) == 0}
    excess = {}
    for r in agg_rows:
        if r["metric"] == "switch_window" and r["aggregate"] == "excess_switch" and r["index"] != "":
            excess[int(r["index"])] = excess.get(int(r["index"]), Fraction(0)) + Fraction(Decimal(r["value"]))
    changes = wrong = 0
    excess_sum = Fraction(0)
    entries = schedule.entries
    for k in range(1, len(entries)):
        entry = entries[k]
        if t_end is not None and entry.t_us >= t_end:
            continue
        if _config_of(entry) == _config_of(entries[k - 1]):
            continue
        changes += 1
        query = log.queries[k - 1] if k - 1 < len(log.queries) else None
        if query is None or query.t_set_change not in wrong_at:
            continue
        wrong += 1
        if entry.algorithm == "MLFQ" and entries[k - 1].algorithm != "MLFQ":
            excess_sum += excess.get(k, Fraction(0))
    rows = []
    for aggregate, value in zip(FLIP_AGGREGATES, (changes, wrong, excess_sum)):
        rows.append({**identity, "entity": "schedule", "metric": "config_interval", "aggregate": aggregate,
                     "cause": "", "channel": "", "window_start_us": "", "window_end_us": "", "index": "",
                     "value": fmt(value)})
    return rows


def sort_key(row):
    return (row["entity"], row["metric"], row["aggregate"], row["cause"], row["channel"],
            int(row["window_start_us"] or -1), int(row["window_end_us"] or -1),
            int(row["index"] or -1))
