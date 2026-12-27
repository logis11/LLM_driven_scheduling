"""Dataset linter — building-plan §6 + the schema-declared canonical invariants.

Three lint layers, each returning a list of error strings:
  repo lints       registry subset, archetype provenance, meas-pending freeze,
                   every meas-ci campaign mapped to its release
  timeline lints   structural rules (delegated to Timeline's loader)
  canonical lints  event ordering, id uniqueness, FORK <-> spawn_table,
                   channel resolution, the comm limit, programs' ends,
                   JSON-Schema validation
"""

import collections
import json
import pathlib
import re

import jsonschema_rs
import yaml

from .program import Program
from .timeline import Timeline, TimelineError

REQUIRED_ARCHETYPE_FIELDS = (
    "category_source", "pattern", "params", "lifetime", "binding_params",
    "scalable", "validation_stats", "modeling_notes")
LIFETIMES = {"segment-bound", "finite", "spawned"}
COMM_LIMIT = 15   # TASK_COMM_LEN 16 less the terminator (linux-sched-h)
SAMPLING = {"per-instance", "per-task", "per-iteration"}


# ---- repo lints -------------------------------------------------------------

def reference_ids(references_md):
    text = pathlib.Path(references_md).read_text()
    return set(re.findall(r"^### `([^`]+)`", text, flags=re.M))


def lint_repo(archetypes_path, sources_path, references_md, freeze=False):
    errors = []
    registry = yaml.safe_load(pathlib.Path(sources_path).read_text())["sources"]
    known_refs = reference_ids(references_md)
    for sid in registry:
        if sid not in known_refs:
            errors.append(f"registry id {sid!r} has no docs/references.md entry "
                          "(subset lint)")

    archetypes = yaml.safe_load(
        pathlib.Path(archetypes_path).read_text())["archetypes"]
    for aid, entry in archetypes.items():
        for field in REQUIRED_ARCHETYPE_FIELDS:
            if field not in entry:
                errors.append(f"{aid}: missing field {field!r}")
        if entry.get("lifetime") not in LIFETIMES:
            errors.append(f"{aid}: bad lifetime {entry.get('lifetime')!r}")
        if "declared_class" in entry:
            errors.append(f"{aid}: declared_class — a process's values are the process table's (sub-task 14.7)")
        if entry.get("lifetime") == "spawned" and "spawned_by" not in entry:
            errors.append(f"{aid}: spawned but no spawned_by")
        for pname, param in (entry.get("params") or {}).items():
            where = f"{aid}.{pname}"
            if pname in ("components", "focus_components"):
                # 9.5 fold-in (D16): a list of measured timer components, each with gap and run distributions
                if not isinstance(param, list) or not param:
                    errors.append(f"{where}: must be a non-empty list of components")
                    continue
                for i, comp in enumerate(param):
                    for field in ("comm", "gap", "run"):
                        if field not in comp:
                            errors.append(f"{where}[{i}]: missing {field!r}")
                    if comp.get("channel", "timer") not in ("timer", "event"):   # timer wakes by origin, decision 4
                        errors.append(f"{where}[{i}]: bad channel {comp['channel']!r}")
                    for field in ("gap", "run"):
                        if field in comp:
                            errors.extend(_check_param(f"{where}[{i}].{field}", comp[field], registry, freeze))
                continue
            if pname == "operations":
                # 9.5 follow-ups (spec decision 8): named operations, each with a measured duration table and components
                if not isinstance(param, dict) or not param:
                    errors.append(f"{where}: must be a non-empty map of operations")
                    continue
                for oname, op in param.items():
                    # timer wakes by origin, decision 17: the operation's largest run, its table and its channel
                    for field in ("duration", "largest_run"):
                        if field not in op:
                            errors.append(f"{where}.{oname}: missing {field!r}")
                        else:
                            errors.extend(_check_param(f"{where}.{oname}.{field}", op[field], registry, freeze))
                    if op.get("largest_run_channel") not in ("timer", "event"):
                        errors.append(f"{where}.{oname}: bad largest_run_channel {op.get('largest_run_channel')!r}")
                    comps = op.get("components")
                    if not isinstance(comps, list) or not comps:
                        errors.append(f"{where}.{oname}: must carry a non-empty list of components")
                        continue
                    for i, comp in enumerate(comps):
                        for field in ("comm", "gap", "run"):
                            if field not in comp:
                                errors.append(f"{where}.{oname}.components[{i}]: missing {field!r}")
                        for field in ("gap", "run"):
                            if field in comp:
                                errors.extend(_check_param(f"{where}.{oname}.components[{i}].{field}", comp[field], registry, freeze))
                continue
            if pname == "heavy_events":
                # 9.5 D64: a rare run carried as its own stated event, not as a component's wake — what was measured
                # (the runs, their count and the span counted over) and no interval, none having been measured
                if not isinstance(param, list) or not param:
                    errors.append(f"{where}: must be a non-empty list of events")
                    continue
                for i, ev in enumerate(param):
                    for field in ("comm", "count", "span_s", "rate_per_s", "run"):
                        if field not in ev:
                            errors.append(f"{where}[{i}]: missing {field!r}")
                    if "run" in ev:
                        errors.extend(_check_param(f"{where}[{i}].run", ev["run"], registry, freeze))
                    if "gap" in ev:
                        errors.append(f"{where}[{i}]: a heavy event states no gap — none is measured (D64)")
                continue
            if pname == "stimulus":
                # 9.5 fold-in (D18): a replayed stream; the file must exist beside the library
                stream = param.get("stream")
                path = pathlib.Path(archetypes_path).resolve().parent / "stimulus" / f"{stream}.jsonl"
                if not stream or not path.exists():
                    errors.append(f"{where}: stream {stream!r} has no file at dataset/stimulus/")
                for kind in param.get("kinds") or []:
                    if kind not in STIMULUS_KINDS:
                        errors.append(f"{where}: kind {kind!r} is not an event kind of the streams")
            if pname == "launch":
                # 9.10 D136: the observed launch phase, replayed; its streams' file must exist beside the library
                stream = param.get("stream")
                path = pathlib.Path(archetypes_path).resolve().parent / "launch" / f"{stream}.json.gz"
                if not stream or not path.exists():
                    errors.append(f"{where}: stream {stream!r} has no file at dataset/launch/")
            errors.extend(_check_param(where, param, registry, freeze))
    return errors


def _check_param(where, param, registry, freeze):
    errors = []
    tag = param.get("source")
    if tag is None:
        errors.append(f"{where}: numeric param without source tag")
    else:
        errors.extend(_check_tag(where, tag, registry))
        if freeze and tag == "meas-pending":
            errors.append(f"{where}: meas-pending after freeze")
    if param.get("sampling") not in SAMPLING:
        errors.append(f"{where}: bad sampling {param.get('sampling')!r}")
    if param.get("dist") == "quantiles":
        q = param.get("p")
        if not isinstance(q, list) or len(q) != 10 or any((not isinstance(v, (int, float))) or v < 0 for v in q) \
                or any(b < a for a, b in zip(q, q[1:])):
            errors.append(f"{where}: quantiles need 10 non-decreasing non-negative values (p1 … p99.9, µs)")
        else:
            errors.extend(_check_table_extremes(where, param, q))
    return errors


def _check_table_extremes(where, param, q):
    """A measured table's `min`, `max` and eleven interval `means` (the fidelity fix): all three or none; the
    extremes bound the quantiles; each mean inside its interval, to the microsecond the knots are rounded to."""
    have = {k for k in ("min", "max", "means") if k in param}
    if not have:
        return []
    if have != {"min", "max", "means"}:
        return [f"{where}: a table carries min, max and means together"]
    errors = []
    lo, hi, means = param["min"], param["max"], param["means"]
    if lo > q[0]:
        errors.append(f"{where}: min above p1")
    if hi < q[-1]:
        errors.append(f"{where}: max below p99.9")
    if not isinstance(means, list) or len(means) != 11:
        return errors + [f"{where}: eleven interval means (min … p1 … p99.9 … max)"]
    bounds = [lo, *q, hi]
    for i, m in enumerate(means):
        if not bounds[i] - 1 <= m <= bounds[i + 1] + 1:
            errors.append(f"{where}: interval mean {i} ({m}) outside [{bounds[i]}, {bounds[i + 1]}]")
    return errors


STIMULUS_KINDS = {"key", "click", "wheel", "drag"}   # the event kinds of dataset/stimulus/ streams


def _check_tag(where, tag, registry):
    m = re.fullmatch(r"([a-z0-9-]+)(?::(.+))?", tag)
    if not m:
        return [f"{where}: malformed source tag {tag!r}"]
    sid, locator = m.group(1), m.group(2)
    if sid not in registry:
        return [f"{where}: source id {sid!r} not in registry"]
    pattern = registry[sid].get("locator_pattern")
    if locator and not pattern:
        return [f"{where}: {tag!r} has a locator but {sid!r} declares no pattern"]
    if locator and pattern and not re.fullmatch(pattern, locator):
        return [f"{where}: locator {locator!r} violates {sid} pattern {pattern}"]
    return []


# ---- timeline lints ---------------------------------------------------------

BOUND_LABELS = ("design", "convention", "arithmetic")   # 9.10 D32: a value no source states is labelled for what it is


def bound_values(lists, rule):
    """The values the composed files bind, in the form a timeline's tasks carry them: each job's of dataset/lists.yaml,
    and each count of dataset/shapes.yaml."""
    jobs = [{"id": e["id"], "bind": e.get("bind"), "source": e.get("bind_source")} for e in lists["jobs"]]
    counts = [{"id": t[0], "count": t[3], "source": {"count": app["count_source"]} if "count_source" in app else None}
              for app in rule["applications"].values() for t in app["tasks"] if len(t) > 3]
    return {"tasks": jobs + counts}


def lint_bound_sources(raw, name, registry, freeze=False):
    """9.18 spec, decision 4 (9.10 D32): every value a timeline binds — the `bind` keys and the task's `count` when
    stated — has an entry in the task's `source` map, and nothing else does; an entry is one source tag, a list of
    source tags, or one of BOUND_LABELS. Tags are checked against the registry as the library's are, and under
    `freeze` a bound value tagged meas-pending fails as a library param does. `raw` is a timeline document or the
    lists' `bound_values`, `name` what the errors call it."""
    errors = []
    for task in raw.get("tasks") or []:
        where = f"{name}: task {task.get('id')!r}"
        bound = set(task.get("bind") or {}) | ({"count"} if "count" in task else set())
        source = task.get("source")
        if source is None:
            if bound:
                errors.append(f"{where}: bound values {sorted(bound)} carry no source map")
            continue
        if not isinstance(source, dict):
            errors.append(f"{where}: source must be a map keyed by the bound values")
            continue
        missing, extra = bound - set(source), set(source) - bound
        if missing:
            errors.append(f"{where}: bound values {sorted(missing)} have no source entry")
        if extra:
            errors.append(f"{where}: source entries {sorted(extra)} name no bound value")
        for key in sorted(set(source) & bound):
            value = source[key]
            tags = value if isinstance(value, list) else [value]
            if not tags:
                errors.append(f"{where}: source of {key!r} is empty")
            for tag in tags:
                if not isinstance(tag, str):
                    errors.append(f"{where}: source of {key!r} is not a tag or a label: {tag!r}")
                elif tag in BOUND_LABELS:
                    if isinstance(value, list):
                        errors.append(f"{where}: source of {key!r} lists the label {tag!r}; a label stands alone")
                else:
                    errors.extend(_check_tag(f"{where}.{key}", tag, registry))
                    if freeze and tag == "meas-pending":
                        errors.append(f"{where}.{key}: meas-pending after freeze")
    return errors


# ---- measurement releases ---------------------------------------------------

MEAS_CI_TAG = re.compile(r"meas-ci:([a-z0-9_-]+:[0-9a-z-]+)")
SHA256_HEX = re.compile(r"[0-9a-f]{64}")


def _strings(node):
    if isinstance(node, dict):
        for value in node.values():
            yield from _strings(value)
    elif isinstance(node, list):
        for value in node:
            yield from _strings(value)
    elif isinstance(node, str):
        yield node


def meas_ci_tags(paths):
    """{`meas-ci:<workflow>:<campaign>` tag: [file names carrying it]} over the YAML values of `paths` — every
    source tag and referee with a campaign locator; a bare `meas-ci` names no campaign and is not collected."""
    tags = {}
    for path in paths:
        path = pathlib.Path(path)
        for value in _strings(yaml.safe_load(path.read_text())):
            if MEAS_CI_TAG.fullmatch(value):
                tags.setdefault(value, [])
                if path.name not in tags[value]:
                    tags[value].append(path.name)
    return tags


def lint_releases(releases_path, paths):
    """9.15 (W-0732): every `meas-ci` campaign tag the data carries resolves to at least one GitHub release in the
    release map (dataset/meas-releases.yaml), and every mapped release states its tag, its URL and each asset's
    sha256. A workflow's artifacts are deleted after 90 days, so a campaign without a release fails here."""
    errors = []
    campaigns = (yaml.safe_load(pathlib.Path(releases_path).read_text()) or {}).get("campaigns") or {}
    for campaign, releases in sorted(campaigns.items()):
        if not MEAS_CI_TAG.fullmatch(str(campaign)):
            errors.append(f"release map: {campaign!r} is not a meas-ci:<workflow>:<campaign> tag")
        if not isinstance(releases, list) or not releases:
            errors.append(f"release map: {campaign} names no release")
            continue
        for release in releases:
            tag = release.get("release")
            if not tag:
                errors.append(f"release map: {campaign}: a release without its tag")
                continue
            url = str(release.get("url", ""))
            if not (url.startswith("https://github.com/") and url.endswith(f"/releases/tag/{tag}")):
                errors.append(f"release map: {campaign}: {tag}'s url {url!r} is not its GitHub release page")
            assets = release.get("assets")
            if not isinstance(assets, list) or not assets:
                errors.append(f"release map: {campaign}: {tag} lists no asset")
                continue
            for asset in assets:
                if not asset.get("name") or not SHA256_HEX.fullmatch(str(asset.get("sha256", ""))):
                    errors.append(f"release map: {campaign}: {tag}: asset {asset.get('name')!r} needs a name and a "
                                  "64-hex sha256")
    for tag, files in sorted(meas_ci_tags(paths).items()):
        if tag not in campaigns:
            errors.append(f"{tag} (in {', '.join(sorted(files))}) resolves to no release in the release map")
    return errors


def lint_timeline(path, library):
    try:
        Timeline(path, library)
        return []
    except TimelineError as err:
        return [str(err)]


# ---- canonical lints --------------------------------------------------------

def load_schema(schema_path):
    return json.loads(pathlib.Path(schema_path).read_text())


_VALIDATORS = {}   # id(schema) -> (schema, compiled validator); one compile per schema document per process


def _validator(schema):
    """The schema compiled by jsonschema-rs (9.22 spec, decision 3): the same 2020-12 validation as the Python
    jsonschema package gave, about a hundred times faster on the set's largest artifacts."""
    entry = _VALIDATORS.get(id(schema))
    if entry is None or entry[0] is not schema:
        entry = _VALIDATORS[id(schema)] = (schema, jsonschema_rs.validator_for(schema))
    return entry[1]


def lint_canonical(canonical, schema, report=None, mode=None, name=""):
    errors = []
    prefix = f"{name}: " if name else ""

    # a program written as text is checked by one op of each kind it holds
    checked = canonical if not any(isinstance(e.get("program"), Program) for e in canonical["events"]) else {
        **canonical, "events": [{**e, "program": e["program"].sample()} if isinstance(e.get("program"), Program) else e
                                for e in canonical["events"]]}
    for err in _validator(schema).iter_errors(checked):
        errors.append(f"{prefix}schema: {err.message} at "
                      f"{'/'.join(map(str, err.instance_path))}")
    if errors:
        return errors  # structural failures make the rest unreliable

    events = canonical["events"]
    times = [e["t"] for e in events]
    if times != sorted(times):
        errors.append(f"{prefix}events not sorted by t")

    arrivals = [e for e in events if e["op"] == "arrive"]
    ids = [e["id"] for e in arrivals]
    for entry in arrivals:
        ids.extend(s["id"] for s in entry.get("spawn_table") or [])
    duplicates = {i for i, n in collections.Counter(ids).items() if n > 1}
    if duplicates:
        errors.append(f"{prefix}duplicate task ids: {sorted(duplicates)}")

    # 9.11 D11, D33 (9.13): a TIMER-carrying program begins, in execution order, with its TIMER — a LOOP head's body
    # counting — so TIMER's t₀, its first execution, is the task's arrival and the two cannot come apart silently
    for entry in arrivals:
        for record in [entry] + list(entry.get("spawn_table") or []):
            opens_with = _timer_first_violation(record["program"])
            if opens_with:
                errors.append(f"{prefix}{record['id']}: TIMER is not the first executed instruction — the program "
                              f"opens with {opens_with}, so TIMER's t₀ would not be the arrival (9.11 D11)")

    waits = {}  # task id -> set of channels its program waits on
    for entry in arrivals:
        forks = _count_ops(entry["program"], "FORK")
        table = entry.get("spawn_table")
        if forks and table is None:
            errors.append(f"{prefix}{entry['id']}: FORK without spawn_table")
        if table is not None and not forks:
            errors.append(f"{prefix}{entry['id']}: spawn_table without FORK")
        if table is not None and forks > len(table):
            errors.append(f"{prefix}{entry['id']}: {forks} FORKs > "
                          f"{len(table)} spawn entries")
        waits[entry["id"]] = _wait_channels(entry["program"])
        for spawn in table or []:
            waits[spawn["id"]] = _wait_channels(spawn["program"])

    for event in events:
        if event["op"] != "wake":
            continue
        target = event["target"]
        if target not in waits:
            errors.append(f"{prefix}wake targets unknown task {target!r}")
        elif event["channel"] not in waits[target]:
            errors.append(f"{prefix}wake channel {event['channel']!r} never "
                          f"awaited by {target!r}")

    known = set(waits)
    top = {entry["id"] for entry in arrivals}
    for entry in arrivals:   # 9.23 B4: a spawned child's WAKE resolves as a top-level task's does
        for record in [entry] + list(entry.get("spawn_table") or []):
            for target in _wake_targets(record["program"]):
                if target not in known:
                    errors.append(f"{prefix}{record['id']}: WAKE targets unknown "
                                  f"task {target!r}")
            # 13.3 D3: a WAKE naming a channel names its top-level target's own channel, one it waits on
            for target, channel in _channel_wakes(record["program"]):
                if target not in top:
                    errors.append(f"{prefix}{record['id']}: WAKE on {channel!r} targets {target!r}, "
                                  f"not a top-level task")
                elif channel.split(":", 1)[1].split("@", 1)[0] != target:   # <target> or <target>@<waker>
                    errors.append(f"{prefix}{record['id']}: WAKE on {channel!r} is not {target!r}'s own channel")
                elif channel not in waits[target]:
                    errors.append(f"{prefix}{record['id']}: WAKE channel {channel!r} never awaited by {target!r}")

    # 13.3 D14: a WAIT_UNTIL stands in a top-level program, outside a LOOP, its times in program order from the
    # arrival on; no step or wake names an `until:` channel, the simulator's own for it (stage AH)
    for entry in arrivals:
        last = entry["t"]
        if isinstance(entry["program"], Program):
            first = entry["program"].sample()[0]
            if first["op"] == "WAIT_UNTIL" and (first["t"] < last or not entry["program"].until_in_order):
                errors.append(f"{prefix}{entry['id']}: WAIT_UNTIL at {first['t']} before its arrival, or out of order")
            continue
        for op in entry["program"]:
            if op["op"] == "WAIT_UNTIL":
                if op["t"] < last:
                    errors.append(f"{prefix}{entry['id']}: WAIT_UNTIL at {op['t']} before "
                                  f"{'its arrival' if last == entry['t'] else 'the one before it'} ({last})")
                last = max(last, op["t"])
        nested = [op for top_op in entry["program"] if top_op["op"] == "LOOP" for op in _walk(top_op["body"])]
        for record, ops in [(entry, nested)] + [(spawn, list(_walk(spawn["program"])))
                                                for spawn in entry.get("spawn_table") or []]:
            if any(op["op"] == "WAIT_UNTIL" for op in ops):
                errors.append(f"{prefix}{record['id']}: WAIT_UNTIL inside a LOOP or a spawn-table program")
    for event in events:
        if event["op"] == "wake" and str(event["channel"]).startswith("until:"):
            errors.append(f"{prefix}wake on {event['channel']!r}: an until: channel is WAIT_UNTIL's own")
    for chans in waits.values():
        for ch in sorted(c for c in chans if c.startswith("until:")):
            errors.append(f"{prefix}WAIT on {ch!r}: an until: channel is WAIT_UNTIL's own")

    # 9.23 B4: a name within the kernel's comm limit, 15 characters and the terminator (linux-sched-h)
    for entry in arrivals:
        for record in [entry] + list(entry.get("spawn_table") or []):
            if len(record["name"]) > COMM_LIMIT:
                errors.append(f"{prefix}{record['id']}: name {record['name']!r} longer than "
                              f"{COMM_LIMIT} characters (the comm limit)")

    # 9.23 B4, N1: no program runs out — a task without a pinned depart ends with EXIT, a segment-bound task with
    # the blocking step its loop takes next (WAIT, TIMER) or an unbounded LOOP, so it is blocked when the user closes it
    for entry in arrivals:
        records = [(entry, entry.get("depart") is not None)]
        records += [(spawn, False) for spawn in entry.get("spawn_table") or []]
        for record, bound in records:
            ends_with = _end_violation(record["program"], bound)
            if ends_with:
                errors.append(f"{prefix}{record['id']}: the program ends with {ends_with}, so it runs out "
                              + ("before its depart" if bound else "without EXIT"))

    # docs/data-contracts.md §4: the process table — each pid once; every parent listed and started no later than
    # its child; the root alone without one; every thread naming a listed process started by its arrival
    processes = canonical["processes"]
    by_pid = {}
    for p in processes:
        if p["pid"] in by_pid:
            errors.append(f"{prefix}pid {p['pid']} listed more than once")
        by_pid[p["pid"]] = p
    if [p["pid"] for p in processes] != sorted(by_pid):
        errors.append(f"{prefix}processes not sorted by pid")
    roots = [p["pid"] for p in processes if p["ppid"] is None]
    if len(roots) != 1:
        errors.append(f"{prefix}{len(roots)} processes without a parent, the root alone has none")
    for p in processes:
        parent = by_pid.get(p["ppid"]) if p["ppid"] is not None else None
        if p["ppid"] is not None and parent is None:
            errors.append(f"{prefix}process {p['pid']}: its parent {p['ppid']} is not listed")
        elif parent is not None and parent["t_arrive"] > p["t_arrive"]:
            errors.append(f"{prefix}process {p['pid']} starts before its parent {p['ppid']}")
        if "t_depart" in p and p["t_depart"] <= p["t_arrive"]:
            errors.append(f"{prefix}process {p['pid']}: t_depart <= t_arrive")
    for entry in arrivals:
        p = by_pid.get(entry["process"])
        if p is None:
            errors.append(f"{prefix}{entry['id']}: process {entry['process']} is not listed")
        elif entry["t"] < p["t_arrive"]:
            errors.append(f"{prefix}{entry['id']}: arrives before its process {entry['process']}")
    for g in canonical["ground_truth"]:
        if g["pid"] not in by_pid:
            errors.append(f"{prefix}ground_truth names {g['pid']}, which is not listed")

    # 9.17: the focus track names a listed process within its pinned lifetime, in time order, never overlapping
    focus = canonical["focus"]
    for win in focus:
        held = by_pid.get(win["pid"])
        if held is None:
            errors.append(f"{prefix}focus names {win['pid']}, not a listed process")
            continue
        if win["t_start"] >= win["t_end"]:
            errors.append(f"{prefix}focus interval of {win['pid']}: t_start >= t_end")
        if win["t_start"] < held["t_arrive"] or ("t_depart" in held and win["t_end"] > held["t_depart"]):
            errors.append(f"{prefix}focus interval of {win['pid']} lies outside its pinned lifetime")
    starts = [w["t_start"] for w in focus]
    if starts != sorted(starts):
        errors.append(f"{prefix}focus intervals not sorted by t_start")
    else:
        for a, b in zip(focus, focus[1:]):
            if a["t_end"] > b["t_start"]:
                errors.append(f"{prefix}focus intervals overlap at {b['t_start']} (one user, one attention track)")

    return errors


def _walk(program):
    for instruction in program:
        if instruction["op"] == "LOOP":
            yield from _walk(instruction["body"])
        else:
            yield instruction


def _count_ops(program, op):
    if isinstance(program, Program):
        return program.counts[op]
    return sum(1 for i in _walk(program) if i["op"] == op)


def _first_executed(program):
    """The first instruction a program executes, descending LOOP heads; None for an empty program."""
    if isinstance(program, Program):
        program.settle()
        return program.first
    while program:
        head = program[0]
        if head["op"] != "LOOP":
            return head
        program = head["body"]
    return None


def _timer_first_violation(program):
    """None when the program holds no TIMER or executes one first; otherwise the op it opens with instead."""
    if not _count_ops(program, "TIMER"):
        return None
    first = _first_executed(program)
    if first is not None and first["op"] == "TIMER":
        return None
    return first["op"] if first is not None else "nothing"


def _end_violation(program, bound):
    """None when the program ends as its lifetime requires; otherwise what it ends with instead."""
    last = program.ends_with() if isinstance(program, Program) else program[-1] if program else None
    if bound:
        if last is not None and (last["op"] in ("WAIT", "WAIT_UNTIL", "TIMER")
                                 or (last["op"] == "LOOP" and last.get("count") == "unbounded")):
            return None
    elif last is not None and last["op"] == "EXIT":
        return None
    return last["op"] if last is not None else "nothing"


def _wait_channels(program):
    if isinstance(program, Program):
        return program.channels
    return {i["channel"] for i in _walk(program) if i["op"] == "WAIT"}


def _wake_targets(program):
    if isinstance(program, Program):
        return {t for t, _c in program.sent}
    return {i["target"] for i in _walk(program) if i["op"] == "WAKE"}


def _channel_wakes(program):
    if isinstance(program, Program):
        return {(t, c) for t, c in program.sent if c is not None}
    return {(i["target"], i["channel"]) for i in _walk(program) if i["op"] == "WAKE" and "channel" in i}
