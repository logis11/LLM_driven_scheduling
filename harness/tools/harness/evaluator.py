"""The RQ0 gate evaluator and the per-experiment spec (Phase 8 spec, decisions
1–8, 12–14, 21; sub-task 8.7).

A per-experiment spec (`harness/experiments/<id>.yaml`, schema in
`harness/experiments/schema/`) names, in its generic part, the conditions,
the seed count, the boot defaults, the judging and reporting files, the
derived Layer-1 exclusions, the guard exemptions, the reporting lines, and
the pins; its criterion section is typed. `lint_spec` checks it against the
schema, the compiled files, the pinned scoring spec's terms, the guard
registry, the registries of criterion and line types, and the pins' bytes.

`evaluate` reads a spec and the harness's four output files — aggregates,
scores, guards, grades — verifies the pins, expands the spec's selections
from the generated layer's manifests (9.21 decision 6; `manifests.py`),
computes every file's score per condition, applies the criterion, echoes the
spec's pre-registered statements, and returns the report: one JSON document
(schema `report.schema.json`) whose every number carries the fields that
locate it. A pin mismatch, an incomplete run set, or an unknown type is a
refusal (`GateError`), never a verdict. A non-exempt guard failure on a run
the criterion reads makes the verdict `invalid`, naming the guard and the
run; the per-file rows are still computed. `render` writes the report as
Markdown; nothing in the rendering is computed there.

Every judgement applied here is data in the spec, never a constant in code.
"""

import decimal
import hashlib
import json
import pathlib
from decimal import Decimal
from fractions import Fraction
from typing import Dict, List

import jsonschema
import yaml

from . import aggregates as agg
from . import drivertable, grader, guards, manifests, scorer, scoring
from .outputs import iter_csv, read_csv

HARNESS = pathlib.Path(__file__).resolve().parents[2]
EXPERIMENTS = HARNESS / "experiments"
SPEC_SCHEMA = EXPERIMENTS / "schema" / "experiment-spec.schema.json"
REPORT_SCHEMA = EXPERIMENTS / "schema" / "report.schema.json"

CONDITIONS = ("fixed", "random", "shipped_catalogue", "strongest_name_table", "llm_vocab", "llm_algo", "llm_full", "oracle",
              "oracle_attribute_flipped")
DRAWING = ("random",)                   # the conditions that take a seed: N runs per file, the rest one
PINS = ("scoring_spec", "guard_spec", "driver_table", "dataset")
PROVENANCE_AGGREGATES = tuple(f"time_share_{p}" for p in agg.PROVENANCES) + ("fallback_share",)
WAKE_COUNT_METRICS = ("input_latency", "app_latency", "ready_wait")     # the latency terms line_input_wake_count reads
PLACES = scorer.PLACES


class GateError(ValueError):
    """A refusal: the inputs are not the pre-registered experiment, or are incomplete."""


def load_spec(path):
    with open(path, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)


def fmt(x) -> str:
    return agg.fmt(x, PLACES)


def _sqrt(x: Fraction) -> Fraction:
    """The square root of a non-negative rational, correctly rounded at 40 digits."""
    with decimal.localcontext() as c:
        c.prec = 40
        return Fraction((Decimal(x.numerator) / Decimal(x.denominator)).sqrt())


def _sha256(path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def _schema_errors(spec):
    schema = json.loads(SPEC_SCHEMA.read_text())
    validator = jsonschema.Draft202012Validator(schema)
    out = []
    for err in sorted(validator.iter_errors(spec), key=lambda e: [str(p) for p in e.absolute_path]):
        where = "/".join(str(p) for p in err.absolute_path)
        out.append(f"{where + ': ' if where else ''}{err.message}")
    return out


def at_first_pin(spec) -> bool:
    """Whether the spec is at its first pin: its driver table pinned by its path alone, before the table exists
    (the second RQ0 gate spec, 12.3 decision 2). The lint accepts such a spec and says so; the runner and the
    evaluator refuse it."""
    pin = ((spec or {}).get("pins") or {}).get("driver_table")
    return isinstance(pin, dict) and "sha256" not in pin


def _pin_errors(spec, root, first_pin_ok=False):
    """Each pin against its file's bytes. A driver table pinned by its path alone is the spec at its first pin:
    skipped where `first_pin_ok` (the lint), an error otherwise (the evaluator)."""
    errors = []
    pins = spec.get("pins") or {}
    if at_first_pin(spec):
        if not first_pin_ok:
            errors.append(f"pins/driver_table: {pins['driver_table'].get('path')!r} is pinned by its path alone — "
                          f"the spec is at its first pin, and nothing reads it before its final pin records the "
                          f"table's SHA-256")
        pins = {k: v for k, v in pins.items() if k != "driver_table"}
    named = [(name, pins.get(name)) for name in PINS]
    named += [(f"variants/{name}", pin) for name, pin in sorted((pins.get("variants") or {}).items())]
    named += [(f"generated/{name}", pin) for name, pin in sorted((pins.get("generated") or {}).items())]
    named += [(f"driver_table_alternatives/{name}", pin)
              for name, pin in sorted((pins.get("driver_table_alternatives") or {}).items())]
    for name, pin in named:
        if not isinstance(pin, dict):
            continue
        path = pathlib.Path(root) / pin.get("path", "")
        if not path.is_file():
            errors.append(f"pins/{name}: {pin.get('path')!r} is not a file under {root}")
            continue
        actual = _sha256(path)
        if actual != pin.get("sha256"):
            errors.append(f"pins/{name}: sha256 {actual} of {pin.get('path')} != pinned {pin.get('sha256')}")
    return errors


def _listed(spec):
    files = spec.get("files") or {}
    return list(files.get("judging") or []), list(files.get("reporting") or [])


def _expanded(spec, root):
    """The spec with its selections expanded (9.21 decision 6), the selected files' compiled paths and their axes;
    a selection that cannot be expanded is a `GateError`."""
    try:
        return manifests.expand(spec, root)
    except ValueError as err:
        raise GateError(str(err)) from None


def _variants(spec):
    """The variant files (9.14 decisions 10 and 12): rebuilt judging files the
    sensitivity lines read — run under the primary boot default, never judged."""
    return list((spec.get("files") or {}).get("variants") or [])


# --------------------------------------------------------------------- lint

def line_axis(line):
    """The axis a reporting line may be shed on (12.3 decision 5): a variant line's `axis`, `trace_replay` for the
    trace replay, `boot_default` for the boot-default sweep; None for a line that is never shed."""
    return {"variant_set": line.get("axis"), "trace_replay": "trace_replay",
            "sensitivity": "boot_default"}.get(line["type"])


def _line_runs(line):
    """What a sheddable line alone runs: its variant files, or the boot defaults of its sweep."""
    if line["type"] == "sensitivity":
        return list(line.get("boot_defaults") or [])
    return list((line.get("files") or {}).values())


def _shed_errors(spec, variants):
    """12.3 decision 5: a line marked `not_run` lies on an axis of `shed_order`; its runs are removed whole — its
    variant files out of `files.variants`, its boot defaults out of `boot_defaults.alternatives`; an axis is shed
    with every line on it, and only after every axis before it in the order."""
    order = list(spec.get("shed_order") or [])
    lines = spec["reporting_lines"]
    errors = []
    by_axis = {}
    for i, line in enumerate(lines):
        if line["type"] in LINES and line_axis(line) is not None:
            by_axis.setdefault(line_axis(line), []).append((i, line))
    for axis in order:
        if axis not in by_axis:
            errors.append(f"shed_order: {axis!r} names no reporting line")
    alternatives = list(spec["boot_defaults"]["alternatives"])
    for i, line in enumerate(lines):
        if not line.get("not_run"):
            continue
        axis = line_axis(line) if line["type"] in LINES else None
        if axis not in order:
            errors.append(f"reporting_lines/{i}: marked not run, but its axis {axis!r} is not in shed_order")
            continue
        listed = alternatives if line["type"] == "sensitivity" else variants
        still = [x for x in _line_runs(line) if x in listed]
        if still:
            errors.append(f"reporting_lines/{i}: marked not run, but its runs are still listed: {still}")
    shed = [a for a in order if a in by_axis and any(l.get("not_run") for _, l in by_axis[a])]
    for axis in shed:
        part = [i for i, l in by_axis[axis] if not l.get("not_run")]
        if part:
            errors.append(f"shed_order: axis {axis!r} shed in part — reporting_lines {part} still run")
    if shed != [a for a in order if a in by_axis][:len(shed)]:
        errors.append(f"shed_order: the axes shed, {shed}, are not the first in the order {order}")
    return errors


def lint_spec(spec_path, schema_path, build_dir, root):
    """Error strings; empty means the spec is legal. `build_dir` holds the
    compiled `<id>.workload.json` files, `root` resolves the pins' paths."""
    spec_path = pathlib.Path(spec_path)
    try:
        spec = load_spec(spec_path)
    except yaml.YAMLError as err:
        return [f"{spec_path.name}: YAML error: {err}"]
    if not isinstance(spec, dict):
        return [f"{spec_path.name}: not a mapping"]
    errors = _schema_errors(spec)
    if errors:
        return errors
    build_dir = pathlib.Path(build_dir)
    try:
        spec, paths, _axes = manifests.expand(spec, root)          # 9.21 decision 6: the selections as ids
    except ValueError as err:
        return [str(err)] + _pin_errors(spec, root, first_pin_ok=True)
    judging, reporting = _listed(spec)
    variants = _variants(spec)
    conditions = spec["conditions"]

    crit = spec["criterion"]
    if crit["type"] not in CRITERIA:
        errors.append(f"criterion type {crit['type']!r} is not registered ({', '.join(CRITERIA)})")
    else:
        for key in ("reference", "compared"):
            if crit.get(key) not in conditions:
                errors.append(f"criterion {key} {crit.get(key)!r} is not one of the experiment's conditions")
        # 13.5 decision 4: a compared condition that draws is read by its seeds' statistic; one that does not, by
        # its one run's score
        if crit.get("compared") in DRAWING and "seed_statistic" not in crit:
            errors.append(f"criterion compared {crit['compared']!r} draws: the criterion names its seed_statistic")
        if crit.get("compared") not in DRAWING and "seed_statistic" in crit:
            errors.append(f"criterion compared {crit.get('compared')!r} does not draw: no seed_statistic belongs")
        if crit.get("label_pairs") and crit.get("row_pair"):
            errors.append("criterion names both label_pairs and row_pair: a judging file's two rows are read one way")
    errors += _shed_errors(spec, variants)
    for i, line in enumerate(spec["reporting_lines"]):
        if line["type"] not in LINES:
            errors.append(f"reporting_lines/{i}: type {line['type']!r} is not registered ({', '.join(LINES)})")
        elif line.get("not_run"):
            continue                                   # 12.3 decision 5: its runs removed, checked by _shed_errors
        elif line["type"] == "sensitivity":
            for stem in line["boot_defaults"]:
                if stem not in spec["boot_defaults"]["alternatives"]:
                    errors.append(f"reporting_lines/{i}: boot default {stem!r} is not an alternative")
            for stem in line.get("reasons") or {}:
                if stem != spec["boot_defaults"]["primary"] and stem not in line["boot_defaults"]:
                    errors.append(f"reporting_lines/{i}: reason for {stem!r}, which is neither the primary "
                                  f"nor a boot default of the line")
        elif line["type"] == "note" and line["workload"] not in judging + reporting:
            errors.append(f"reporting_lines/{i}: note workload {line['workload']!r} is not a listed file")
        elif line["type"] == "random_reading":
            if line["compared"] not in conditions:
                errors.append(f"reporting_lines/{i}: {line['compared']!r} is not one of the experiment's conditions")
            elif line["compared"] not in DRAWING:
                errors.append(f"reporting_lines/{i}: {line['compared']!r} does not draw")
            elif line["compared"] in (crit.get("reference"), crit.get("compared")):
                errors.append(f"reporting_lines/{i}: {line['compared']!r} is read by the criterion; the line's "
                              f"condition runs on the judging files alone")
        elif line["type"] == "first_segment_rows":
            for wid in line["files"]:
                if wid not in judging:
                    errors.append(f"reporting_lines/{i}: {wid!r} is not a judging file")
        elif line["type"] == "attribute_flip_check" and line["condition"] not in conditions:
            errors.append(f"reporting_lines/{i}: {line['condition']!r} is not one of the experiment's conditions")
        elif line["type"] == "input_wake_count":
            for c in line.get("conditions") or []:
                if c not in conditions or c in DRAWING:
                    errors.append(f"reporting_lines/{i}: {c!r} is not one of the experiment's conditions that "
                                  f"run once per file")
            for v in line.get("variants") or []:
                if v not in variants:
                    errors.append(f"reporting_lines/{i}: {v!r} is not a listed variant file")
        elif line["type"] in ("variant_set", "trace_replay"):
            for base, variant in (line.get("files") or {}).items():
                if base not in judging:
                    errors.append(f"reporting_lines/{i}: {base!r} is not a judging file")
                if variant not in variants:
                    errors.append(f"reporting_lines/{i}: {variant!r} is not a listed variant file")
        elif line["type"] == "bounding_pair":
            for key in ("a", "b"):
                if line[key] not in judging + reporting + variants:
                    errors.append(f"reporting_lines/{i}: {line[key]!r} is not a listed file")
        elif line["type"] == "longest_wait":
            if int(line["reopen_us"]) > int(line["threshold_us"]):
                errors.append(f"reporting_lines/{i}: reopen_us lies past threshold_us")
            shed = {s for l in spec["reporting_lines"] if l["type"] == "sensitivity" and l.get("not_run")
                    for s in l.get("boot_defaults") or []}         # 12.3 decision 5: a point shed with the sweep
            for stem in line.get("reopen_excluded_boot_defaults") or []:
                if stem not in spec["boot_defaults"]["alternatives"] and stem not in shed:
                    errors.append(f"reporting_lines/{i}: reopen_excluded_boot_defaults: boot default {stem!r} "
                                  f"is not an alternative")
        elif line["type"] == "cap_band":
            pinned = (spec.get("pins") or {}).get("driver_table_alternatives") or {}
            for stem in line["tables"]:
                if stem not in pinned:
                    errors.append(f"reporting_lines/{i}: table {stem!r} is not pinned under "
                                  f"pins/driver_table_alternatives")
            for stem in line.get("reasons") or {}:
                if stem != "primary" and stem not in line["tables"]:
                    errors.append(f"reporting_lines/{i}: reason for {stem!r}, which is neither the primary "
                                  f"nor a table of the line")
    for i, ex in enumerate(spec["guard_exemptions"]):
        if ex["guard"] not in guards.GUARDS:
            errors.append(f"guard_exemptions/{i}: guard {ex['guard']!r} is not in the guard registry")
        if ex["workload"] not in judging + reporting:
            errors.append(f"guard_exemptions/{i}: workload {ex['workload']!r} is not a listed file")
        for c in ex.get("conditions") or []:
            if c not in conditions:
                errors.append(f"guard_exemptions/{i}: condition {c!r} is not one of the experiment's")
        pinned = (spec.get("pins") or {}).get("driver_table_alternatives") or {}
        for stem in ex.get("tables") or []:
            if stem not in pinned:
                errors.append(f"guard_exemptions/{i}: table {stem!r} is not pinned under "
                              f"pins/driver_table_alternatives")
    both = sorted(set(judging) & set(reporting))
    if both:
        errors.append(f"files listed as both judging and reporting: {both}")
    twice = sorted(set(variants) & set(judging + reporting))
    if twice:
        errors.append(f"files listed as variants and as judging or reporting: {twice}")

    # the compiled files and the derived exclusions
    with_miss = []
    for wid in judging + reporting + variants:
        path = manifests.workload_path(wid, paths, build_dir)
        if not path.is_file():
            errors.append(f"file {wid!r} is not in the build ({build_dir})")
            continue
        try:
            segments = grader.read_ground_truth(path)
        except (OSError, ValueError, KeyError) as exc:
            errors.append(f"file {wid!r}: unreadable ground truth: {exc}")
            continue
        if any(s.pre_committed_miss for s in segments) and wid not in variants:
            with_miss.append(wid)
    declared = sorted(spec["layer1_exclusions"])
    if declared != sorted(with_miss) and not any("is not in the build" in e for e in errors):
        errors.append(f"layer1_exclusions {declared} != the files carrying pre_committed_miss "
                      f"{sorted(with_miss)}; the list is derived, never authoritative")

    # the pinned scoring spec's terms
    errors.extend(_pin_errors(spec, root, first_pin_ok=True))
    scoring_path = pathlib.Path(root) / spec["pins"]["scoring_spec"]["path"]
    if scoring_path.is_file():
        try:
            terms = (scoring.load_spec(scoring_path) or {}).get("files") or {}
        except yaml.YAMLError as err:
            terms = {}
            errors.append(f"pins/scoring_spec: YAML error: {err}")
        for wid in judging:
            if not ((terms.get(wid) or {}).get("terms")):
                errors.append(f"judging file {wid!r} has no scoring terms in the pinned scoring spec")
        errors += _label_pair_errors(spec, judging, reporting, paths, build_dir, terms, root)
        for i, line in enumerate(spec["reporting_lines"]):
            if line["type"] == "random_reading":
                errors += [f"reporting_lines/{i}: {e}" for e in _label_pair_errors(
                    spec, judging, reporting, paths, build_dir, terms, root, pairs=line["label_pairs"])]
        if spec["criterion"].get("row_pair") == "attribute_flipped":
            errors += _row_pair_errors(judging, paths, build_dir, terms)
    return errors


def _row_pair_errors(judging, paths, build_dir, terms):
    """13.5 decision 3: a judging file's two rows are its scored segment's row and the same mode's row with the
    attribute flipped — so every judging file has one scored segment, and it carries `background_wanted`."""
    errors = []
    for wid in judging:
        path = manifests.workload_path(wid, paths, build_dir)
        if not path.is_file():
            continue                                    # reported with the build's files
        seg = scored_segment(grader.read_ground_truth(path), (terms.get(wid) or {}).get("terms") or [])
        if seg is None:
            errors.append(f"criterion row_pair: {wid} has no single scored segment")
        elif seg.background_wanted is None:
            errors.append(f"criterion row_pair: {wid}'s scored segment ({seg.mode}) carries no background_wanted")
    return errors


def _label_pair_errors(spec, judging, reporting, paths, build_dir, terms, root, pairs=None):
    """12.3 decision 11: the criterion's `label_pairs` names every judging file and no other, each with another
    listed core-set file across its label-varying pair — a C2 pair of the pinned guard spec, or two cells of one
    mode with the attribute flipped (a C1 base and its C7 counterpart) — the two first differing on the judging
    file's scored segment, so the two rows the pair exercises are the rows its term reads. `pairs` in place of the
    criterion's: a `random_reading` line's (13.5 decision 6)."""
    pairs = (spec["criterion"].get("label_pairs") or {}) if pairs is None else pairs
    if not pairs:
        return []
    guard_path = pathlib.Path(root) / spec["pins"]["guard_spec"]["path"]
    c2 = ({frozenset((p["a"], p["b"])) for p in (yaml.safe_load(guard_path.read_text()) or {}).get("pairs") or []}
          if guard_path.is_file() else set())
    errors = []
    if sorted(pairs) != sorted(judging):
        errors.append(f"criterion label_pairs names {sorted(pairs)}, not the judging files {sorted(judging)}")
    for wid, other in pairs.items():
        if other == wid or other not in judging + reporting:
            errors.append(f"criterion label_pairs: {wid}'s file across its pair, {other!r}, is not another listed "
                          f"core-set file")
            continue
        a, b = (manifests.workload_path(w, paths, build_dir) for w in (wid, other))
        if not (a.is_file() and b.is_file()):
            continue                                    # reported with the build's files
        try:
            own, across = pair_rows(a, b)
        except (OSError, ValueError, KeyError) as exc:
            errors.append(f"criterion label_pairs: {wid} and {other}: {exc}")
            continue
        if frozenset((wid, other)) not in c2 and not (own[0] == across[0] and own[1] != across[1]):
            errors.append(f"criterion label_pairs: {wid} and {other} are neither a C2 pair of the pinned guard spec "
                          f"nor two cells of one mode with the attribute flipped")
        seg = scored_segment(grader.read_ground_truth(a), (terms.get(wid) or {}).get("terms") or [])
        if seg is None or (seg.mode, bool(seg.background_wanted)) != own:
            errors.append(f"criterion label_pairs: {wid} and {other} first differ on a segment that is not "
                          f"{wid}'s scored segment")
    return errors


# ------------------------------------------------------------ the run set

def _identity(row):
    return tuple(row[k] for k in agg.IDENTITY)


def _read_inputs(aggregates_path, scores_path, guards_path, grades_path):
    """The aggregates as a stream of rows, read once by `_Set` (10.4 decision 14); the other three files whole."""
    return (iter_csv(aggregates_path, agg.COLUMNS), read_csv(scores_path, scorer.COLUMNS),
            read_csv(guards_path, guards.COLUMNS), read_csv(grades_path, grader.COLUMNS))


def table_label(role: str, stem: str) -> str:
    """The `table` column of a run under an alternative driver table (10.1): the primary's role and the
    alternative's stem, `prior@floor-0.2`; a run under the primary carries the role alone."""
    return f"{role}@{stem}"


def _unwanted_cap(doc) -> str:
    caps = {row.get("batch_bandwidth_cap") for row in (doc or {}).get("rows") or [] if not row.get("background_wanted")}
    return str(caps.pop()) if len(caps) == 1 else ""


def _tables(spec, root):
    """The driver tables the runs read — the primary and the cap band's alternatives (10.1) — each with the label
    its runs carry in the `table` column and its unwanted rows' cap, keyed by stem, the primary under `primary`."""
    pins = spec["pins"]
    root = pathlib.Path(root)
    primary = yaml.safe_load((root / pins["driver_table"]["path"]).read_text()) or {}
    role = str(primary.get("role", ""))
    out = {"primary": {"label": role, "unwanted_cap": _unwanted_cap(primary)}}
    for stem, pin in sorted((pins.get("driver_table_alternatives") or {}).items()):
        doc = yaml.safe_load((root / pin["path"]).read_text()) or {}
        out[stem] = {"label": table_label(role, stem), "unwanted_cap": _unwanted_cap(doc)}
    return out


class _Set:
    """The experiment's run set as the four files describe it."""

    def __init__(self, spec, agg_rows, score_rows, guard_rows, grade_rows, scoring_spec, alternatives=None,
                 pair_rows=()):
        self.spec = spec
        # 12.3 decision 11: the label-varying pairs read off the pinned table's bytes; a judging file (and its
        # variants) whose two rows compose one default configuration counts as not meeting g under that table.
        # 13.5 decision 3: or a judging file's scored segment's row and the same mode's row with the attribute flipped
        self.label_pairs = bool(spec["criterion"].get("label_pairs") or spec["criterion"].get("row_pair"))
        self.pair_rows = list(pair_rows)
        self.identical = {r["workload_id"] for r in self.pair_rows if r["identical"]}
        # 10.1: the cap band's alternative tables, stem -> the label their runs carry; a row whose table is none of
        # these is the primary's, whatever the primary's role is called
        self.alternatives = dict(alternatives or {})
        self.alt_labels = set(self.alternatives.values())
        self.judging, self.reporting = _listed(spec)
        self.variants = _variants(spec)
        self.listed = self.judging + self.reporting + self.variants
        # 13.5 decision 10: the input wake count's conditions and variant files, where a line names them
        wake_lines = [l for l in spec["reporting_lines"] if l["type"] == "input_wake_count" and not l.get("not_run")]
        self.wake_conditions = {"fixed"} | {c for l in wake_lines for c in l.get("conditions") or []}
        self.wake_variants = {v for l in wake_lines for v in l.get("variants") or []}
        self._read_aggregates(agg_rows, scoring_spec, score_rows)
        self.file_rows = {_identity(r): r for r in score_rows
                          if r["level"] == "file" and r["workload_id"] in self.listed}
        self.guard_rows = [r for r in guard_rows if r["workload_id"] in self.listed]
        self.grade_rows = grade_rows
        crit = spec["criterion"]
        self.reference, self.compared = crit["reference"], crit["compared"]
        self.n_seeds = int(spec["seed_count"])
        # 13.5 decision 6: the condition a `random_reading` line reads runs on the judging files alone, under the
        # primary boot default, and the criterion never reads it
        self.scoped = [l["compared"] for l in spec["reporting_lines"]
                       if l["type"] == "random_reading" and not l.get("not_run")]
        self.boots = [""] + list(spec["boot_defaults"]["alternatives"])
        # 9.17: the criterion is judged on the first telemetry shape the spec lists; runs under any other listed
        # shape are scored and graded beside it and read by no criterion
        self.telemetry = str(spec["telemetry"][0])

    def _read_aggregates(self, agg_rows, scoring_spec, score_rows=()):
        """The listed files' aggregate rows read once, in their order, into what the lines read of them (10.4
        decision 14: never held whole) — the scorer's index for the floor band, each latency term's count (and, for
        a condition a line names, its censored count; 13.5 decision 10) under the primary boot default, each run's
        longest `ready_wait` (the first in row order where two tie), each run's flip aggregates and its provenance
        shares. A variant file's latency terms are read off the scores file's term rows, its windows on its own
        segments as the scorer placed them."""
        listed, judging = set(self.listed), set(self.judging)
        read = scorer.reads(scoring_spec)
        self.wake_terms = []
        for wid in self.judging:
            for t in (scoring_spec["files"].get(wid) or {}).get("terms") or []:
                if t["metric"] in WAKE_COUNT_METRICS:
                    w = t.get("window") or {}
                    self.wake_terms.append((wid, t["entity"], t["metric"], t.get("cause", ""), t.get("channel", ""),
                                            str(w.get("start_us", "")), str(w.get("end_us", ""))))
        for r in score_rows:
            if (r["level"] == "term" and r["workload_id"] in self.wake_variants and r["condition"] == "fixed"
                    and r["boot_default"] == "" and r["metric"] in WAKE_COUNT_METRICS):
                term = (r["workload_id"], r["entity"], r["metric"], r["cause"], r["channel"],
                        str(r["window_start_us"]), str(r["window_end_us"]))
                if term not in self.wake_terms:
                    self.wake_terms.append(term)
        wake_terms = set(self.wake_terms)
        self.score_index, self.wake_counts, self.longest_wait, self.flips, self.provenance = {}, {}, {}, {}, {}
        for r in agg_rows:
            wid = r["workload_id"]
            if wid not in listed:
                continue
            scorer.index_row(r, read, self.score_index)
            if (r["aggregate"] in ("count", "censored_count") and r["condition"] in self.wake_conditions
                    and r["boot_default"] == "" and r["table"] not in self.alt_labels):
                term = (wid, r["entity"], r["metric"], r["cause"], r["channel"],
                        str(r["window_start_us"]), str(r["window_end_us"]))
                if term in wake_terms:
                    self.wake_counts.setdefault(term + (r["telemetry"], r["condition"], r["aggregate"]), r["value"])
            if r["window_start_us"] or r["window_end_us"]:
                continue
            if r["metric"] == "ready_wait" and r["aggregate"] == "max" and not r["cause"] and not r["channel"]:
                key, value = _identity(r), int(Decimal(r["value"]))
                if value > self.longest_wait.get(key, (-1, ""))[0]:
                    self.longest_wait[key] = (value, r["entity"])
            elif r["entity"] == "schedule" and r["metric"] == "config_interval":
                if r["aggregate"] in agg.FLIP_AGGREGATES:
                    self.flips.setdefault(_identity(r), {})[r["aggregate"]] = r["value"]
                if r["aggregate"] in PROVENANCE_AGGREGATES and not r["cause"]:
                    self.provenance.setdefault(_identity(r), {c: r[c] for c in agg.IDENTITY})[r["aggregate"]] \
                        = r["value"]

    def on_table(self, key, table):
        """Whether a score-row identity is under `table` (a label), or under the primary when `table` is None."""
        return key[2] == table if table is not None else key[2] not in self.alt_labels

    def scored(self, wid, condition, boot, table=None):
        """File-level score rows of `condition` on `wid` scored against `boot`, by seed, under the judged shape
        and the given table (the primary when none)."""
        return {k[3]: r for k, r in self.file_rows.items()
                if k[0] == wid and k[1] == condition and k[4] == boot and k[5] == self.telemetry
                and self.on_table(k, table)}

    def runs_feeding(self, wid, boot, table=None, compared=None):
        """Identities (own) of the runs a gap under `boot` (and `table`, the primary when none) reads, against the
        criterion's compared condition or `compared` (a `random_reading` line's; 13.5 decision 6)."""
        found = set()
        for key in self.file_rows:
            if key[0] != wid or key[5] != self.telemetry or not self.on_table(key, table):
                continue
            cond = key[1]
            if cond == "fixed" and key[4] == boot:
                # the scorer stamps fixed's rows with the group's table; the run itself has none
                found.add((wid, "fixed", "", "", boot, key[5]))
            elif cond in (self.reference, compared or self.compared) and key[4] == boot:
                found.add((wid, cond, key[2], key[3], "", key[5]))
        return found

    def n_runs(self, condition):
        """How many runs of `condition` one file carries under one boot default: the seed count for a drawing
        condition, one otherwise (13.5 decision 4)."""
        return self.n_seeds if condition in DRAWING else 1

    def check_complete(self):
        n = self.n_runs(self.compared)
        noun = "seed(s)" if self.compared in DRAWING else "run(s)"
        for wid in self.judging:
            for boot in self.boots:
                fixed = [k for k in self.file_rows
                         if k[0] == wid and k[1] == "fixed" and k[4] == boot and k[5] == self.telemetry]
                if not fixed:
                    raise GateError(f"{wid}: no fixed run scored against boot default {boot or 'the primary'!r}")
                if not self.scored(wid, self.reference, boot):
                    raise GateError(f"{wid}: no {self.reference} run scored against boot default "
                                    f"{boot or 'the primary'!r}")
                seeds = self.scored(wid, self.compared, boot)
                if len(seeds) != n:
                    raise GateError(f"{wid}: {len(seeds)} {self.compared} {noun} scored against boot default "
                                    f"{boot or 'the primary'!r}, the spec names {n}: "
                                    f"{sorted(seeds) or 'none'}"
                                    + (f"; missing among the expected" if len(seeds) < n else ""))
            guarded = {_identity(r) for r in self.guard_rows if r["workload_id"] == wid}
            for compared in [self.compared] + self.scoped:
                if compared != self.compared:            # 13.5 decision 6: the scoped condition, at the primary
                    seeds = self.scored(wid, compared, "")
                    if len(seeds) != self.n_runs(compared):
                        raise GateError(f"{wid}: {len(seeds)} {compared} seed(s) scored against the primary, the "
                                        f"spec names {self.n_runs(compared)} (a random_reading line)")
                for run in sorted(self.runs_feeding(wid, "", compared=compared)):
                    if run not in guarded:
                        raise GateError(f"{wid}: no guard rows for run {run[1]}"
                                        f"{' seed ' + run[3] if run[3] else ''}; the guards were not run on it")
            for stem, label in sorted(self.alternatives.items()):     # 10.1: the cap band's tables, primary boot
                if not self.scored(wid, self.reference, "", table=label):
                    raise GateError(f"{wid}: no {self.reference} run scored under table {stem!r}")
                seeds = self.scored(wid, self.compared, "", table=label)
                if len(seeds) != n:
                    raise GateError(f"{wid}: {len(seeds)} {self.compared} {noun} scored under table {stem!r}, "
                                    f"the spec names {n}: {sorted(seeds) or 'none'}")
                for run in sorted(self.runs_feeding(wid, "", table=label)):
                    if run not in guarded:
                        raise GateError(f"{wid}: no guard rows for run {run[1]}"
                                        f"{' seed ' + run[3] if run[3] else ''} under table {stem!r}; "
                                        f"the guards were not run on it")
        for wid in self.variants:                        # run under the primary boot default alone
            if not [k for k in self.file_rows
                    if k[0] == wid and k[1] == "fixed" and k[4] == "" and k[5] == self.telemetry]:
                raise GateError(f"{wid}: no fixed run scored against the primary boot default (a variant file)")
            if not self.scored(wid, self.reference, ""):
                raise GateError(f"{wid}: no {self.reference} run scored against the primary (a variant file)")
            seeds = self.scored(wid, self.compared, "")
            if len(seeds) != n:
                raise GateError(f"{wid}: {len(seeds)} {self.compared} {noun} scored against the primary, the spec "
                                f"names {n} (a variant file)")


# ------------------------------------------------------------- criterion

def _exempt(spec, row):
    """The reason of the first exemption naming the row's guard and file, and its condition and the stem of its
    driver table (`prior@floor-0.2` → `floor-0.2`) where the exemption names conditions or tables."""
    stem = row["table"].partition("@")[2]
    for ex in spec["guard_exemptions"]:
        if ex["guard"] != row["guard"] or ex["workload"] != row["workload_id"]:
            continue
        if ex.get("conditions") and row["condition"] not in ex["conditions"]:
            continue
        if ex.get("tables") and stem not in ex["tables"]:
            continue
        return ex["reason"]
    return None


def _gap_rows(rs: _Set, g: Fraction, file_rows=None, boots=None, unavailable=(), table=None, compared=None,
              files=None, identical=None):
    """One gap row per listed file (or each of `files`) per boot default, from `file_rows` (default the set's),
    under `table` (a label; the primary when none), against the criterion's compared condition or `compared`, a
    file whose two rows are one configuration (`identical`, default the criterion's) not meeting g. The compared
    value is its seeds' mean for a drawing condition, its one run's score otherwise (13.5 decision 4)."""
    file_rows = rs.file_rows if file_rows is None else file_rows
    compared = compared or rs.compared
    identical_set = rs.identical if identical is None else identical
    with_identical = rs.label_pairs or identical is not None
    rows = []
    for wid in (rs.listed if files is None else files):
        for boot in (rs.boots if boots is None else boots):
            ref = {k[3]: r for k, r in file_rows.items()
                   if k[0] == wid and k[1] == rs.reference and k[4] == boot and k[5] == rs.telemetry
                   and rs.on_table(k, table)}
            cmp = {k[3]: r for k, r in file_rows.items()
                   if k[0] == wid and k[1] == compared and k[4] == boot and k[5] == rs.telemetry
                   and rs.on_table(k, table)}
            if not ref or not cmp:
                continue
            ref_row = next(iter(ref.values()))
            ref_score = Fraction(ref_row["weight_sum"])
            scores = {seed: Fraction(r["score"]) for seed, r in sorted(cmp.items())}
            mean = sum(scores.values(), Fraction(0)) / len(scores)
            gap = 1 - mean / ref_score if ref_score else Fraction(0)
            n_terms, n_nh, n_ow = int(ref_row["n_terms"]), int(ref_row["n_no_headroom"]), int(ref_row["n_oracle_worse"])
            all_nh = n_terms > 0 and n_nh == n_terms
            same = table is None and wid.partition("@")[0] in identical_set
            rows.append({"workload_id": wid, "judging": wid in rs.judging, "boot_default": boot,
                         "reference_score": fmt(ref_score),
                         "compared_scores": [{"seed": s, "score": fmt(v)} for s, v in scores.items()],
                         "compared_mean": fmt(mean), "gap": fmt(gap),
                         "meets_g": bool(gap >= g and not all_nh and not same),
                         "all_no_headroom": all_nh, "n_no_headroom": n_nh, "n_oracle_worse": n_ow, "n_terms": n_terms,
                         "compared_beats_reference": bool(mean > ref_score),
                         "available": (wid, boot) not in unavailable,
                         **({"rows_identical": same} if with_identical else {})})
    return rows


def _count(gap_rows, boot, k):
    judging = [r for r in gap_rows if r["judging"] and r["boot_default"] == boot]
    met = sum(1 for r in judging if r["meets_g"])
    available = all(r["available"] for r in judging)
    verdict = ("pass" if met >= k else "fail") if available else None
    return {"met": met, "judging": len(judging), "verdict": verdict, "available": available}


def k_of_n_gap(rs: _Set, crit, guard_report):
    """RQ0's criterion (Phase 8 spec, decisions 2–6): at least K of the judging
    files show a gap of at least g, the gap being one minus the compared
    condition's score — its seeds' mean, or its one run's — over the reference's, with a failed non-exempt
    guard on a run the criterion reads making the verdict invalid. A failed
    non-exempt guard on a run any listed file's gap reads — judging, reporting or
    variant — marks that gap unavailable (10.3 decision 1). Where the criterion
    names `label_pairs`, a judging file whose two rows compose byte-identical
    default configurations on the pinned table counts as not meeting g (12.3
    decision 11); where it names `row_pair: attribute_flipped`, the two rows are the
    file's scored segment's and the same mode's with the attribute flipped (13.5
    decision 3)."""
    k, g = int(crit["k"]), Fraction(str(crit["g"]))
    failing_rows = [r for r in guard_report if r["result"] == "fail" and not r["exempt"]]
    failing = {_identity(r): r for r in failing_rows}
    unavailable = set()
    invalid_runs = []
    for wid in rs.listed:
        for boot in rs.boots:
            hit = sorted(run for run in rs.runs_feeding(wid, boot) if run in failing)
            if hit:
                unavailable.add((wid, boot))
            if boot == "" and wid in rs.judging:
                for run in hit:
                    row = failing[run]
                    row["invalidating"] = True
                    invalid_runs.append({**{c: row[c] for c in agg.IDENTITY}, "guard": row["guard"]})
    gaps = _gap_rows(rs, g, unavailable=unavailable)
    primary = _count(gaps, "", k)
    verdict = "invalid" if invalid_runs else primary["verdict"]
    detail = {"met": primary["met"], "judging": primary["judging"], "k": k, "invalid_runs": invalid_runs,
              **({"label_pairs": rs.pair_rows} if crit.get("label_pairs") else {}),
              **({"row_pairs": rs.pair_rows} if crit.get("row_pair") else {})}
    shown = {"type": "k_of_n_gap", "k": k, "g": fmt(g), "reference": crit["reference"],
             "compared": crit["compared"],
             **{key: crit[key] for key in ("seed_statistic", "row_pair") if key in crit}}
    return verdict, detail, gaps, shown, {"g": g, "k": k, "unavailable": unavailable, "failing": failing,
                                          "failing_rows": failing_rows}


CRITERIA = {"k_of_n_gap": k_of_n_gap}


# ------------------------------------------------------- reporting lines

def line_sensitivity(rs, params, ctx):
    reasons = dict(params.get("reasons") or {})
    primary = rs.spec["boot_defaults"]["primary"]
    rows = [dict(boot_default=b, **_count(ctx["gaps"], b, ctx["k"]), reason=reasons.get(b or primary, ""))
            for b in [""] + list(params["boot_defaults"])]
    return {"type": "sensitivity", "boot_defaults": list(params["boot_defaults"]), "reasons": reasons, "rows": rows}


def line_g_band(rs, params, ctx):
    """The verdict count under each gap threshold of the band (8.8): the same
    gap rows judged against a different g, on the primary boot default."""
    rows = []
    for g in params["gaps"]:
        gap_rows = _gap_rows(rs, Fraction(str(g)), boots=[""], unavailable=ctx["unavailable"])
        count = _count(gap_rows, "", ctx["k"])
        rows.append({"g": str(g), "met": count["met"], "judging": count["judging"], "verdict": count["verdict"]})
    return {"type": "g_band", "gaps": [str(g) for g in params["gaps"]], "rows": rows}


def _drawing_gaps(rs, ctx, line):
    """The gap rows of the drawing condition a seed line reads: the criterion's, when its compared condition draws;
    the `random_reading` line's otherwise (13.5 decision 6: the lines carried for that line alone)."""
    if rs.compared in DRAWING:
        return ctx["gaps"]
    if "random_gaps" not in ctx:
        raise GateError(f"a {line} line reads a drawing condition's seeds, and neither the criterion's compared "
                        f"condition nor a random_reading line draws")
    return ctx["random_gaps"]


def line_seed_standard_error(rs, params, ctx):
    """Per judging file on the primary boot default: the sample standard
    deviation of the drawing condition's per-seed file scores, its standard
    error (over the square root of the seed count), and that error as a share
    of the reference score — the precision the seed count buys (8.8)."""
    rows = []
    for r in _drawing_gaps(rs, ctx, "seed_standard_error"):
        if not r["judging"] or r["boot_default"] != "":
            continue
        scores = [Fraction(s["score"]) for s in r["compared_scores"]]
        n = len(scores)
        mean = sum(scores, Fraction(0)) / n
        ref = Fraction(r["reference_score"])
        if n > 1:
            variance = sum((s - mean) ** 2 for s in scores) / (n - 1)
            sd, se = _sqrt(variance), _sqrt(variance / n)
            row = {"workload_id": r["workload_id"], "n_seeds": n, "compared_mean": fmt(mean),
                   "standard_deviation": fmt(sd), "standard_error": fmt(se),
                   "standard_error_share": fmt(se / ref) if ref else ""}
        else:
            row = {"workload_id": r["workload_id"], "n_seeds": n, "compared_mean": fmt(mean),
                   "standard_deviation": "", "standard_error": "", "standard_error_share": ""}
        rows.append(row)
    return {"type": "seed_standard_error", "rows": rows}


def line_floor_band(rs, params, ctx):
    spec = scoring.load_spec(ctx["scoring_spec_path"])
    rows, gaps = [], []
    for floor in params["latency_floors_us"]:
        _, file_rows = scorer.score_index(rs.score_index, spec, floors=scorer.floors_for(latency_floor_us=floor))
        rescored = {_identity(r): r for r in file_rows if r["workload_id"] in rs.listed}
        gap_rows = _gap_rows(rs, ctx["g"], file_rows=rescored, boots=[""], unavailable=ctx["unavailable"])
        count = _count(gap_rows, "", ctx["k"])
        rows.append({"latency_floor_us": int(floor), "met": count["met"], "judging": count["judging"],
                     "verdict": count["verdict"]})
        for r in gap_rows:
            if r["judging"]:
                gaps.append({"latency_floor_us": int(floor), "workload_id": r["workload_id"],
                             "reference_score": r["reference_score"], "compared_mean": r["compared_mean"],
                             "gap": r["gap"], "meets_g": r["meets_g"], "all_no_headroom": r["all_no_headroom"]})
    return {"type": "floor_band", "latency_floors_us": [int(f) for f in params["latency_floors_us"]],
            "rows": rows, "gaps": gaps}


def _grade_stat(rows, condition, table, axis, statistic, excluded, over_seeds=1):
    return next((r for r in rows if r["condition"] == condition and r["table"] == table and r["seed"] == ""
                 and r["level"] == "statistic" and r["axis"] == axis and r["statistic"] == statistic
                 and int(r["pre_committed_miss_excluded"]) == excluded and int(r["over_seeds"]) == over_seeds),
                None)


def line_exclusion_accuracy(rs, params, ctx):
    rows = []
    for condition, table in sorted({(r["condition"], r["table"]) for r in rs.grade_rows}):
        for axis, statistic in sorted(grader.HEADLINE.items()):
            ex = _grade_stat(rs.grade_rows, condition, table, axis, statistic, 1)
            inc = _grade_stat(rs.grade_rows, condition, table, axis, statistic, 0)
            if ex is None or inc is None:
                continue
            rows.append({"condition": condition, "table": table, "axis": axis, "statistic": statistic,
                         "excluded": ex["value"], "included": inc["value"],
                         "n_excluded": int(ex["n"]), "n_included": int(inc["n"])})
    return {"type": "exclusion_accuracy", "rows": rows}


def line_layer1_headline(rs, params, ctx):
    rows = []
    for condition, table in sorted({(r["condition"], r["table"]) for r in rs.grade_rows}):
        head = _grade_stat(rs.grade_rows, condition, table, "attribute", "balanced_accuracy", 1)
        if head is None:
            continue
        cells = [{"seed": r["seed"], "truth": r["truth"], "predicted": r["predicted"], "count": int(r["n"])}
                 for r in rs.grade_rows
                 if r["condition"] == condition and r["table"] == table and r["level"] == "confusion"
                 and r["axis"] == "attribute" and int(r["pre_committed_miss_excluded"]) == 1
                 and int(r["over_seeds"]) == 0]                 # cells are counts, per seed only
        cells.sort(key=lambda c: (c["seed"], c["truth"], c["predicted"]))
        rows.append({"condition": condition, "table": table, "balanced_accuracy": head["value"],
                     "ci_low": head["ci_low"], "ci_high": head["ci_high"], "n": int(head["n"]),
                     "n_files": int(head["n_files"]), "n_seeds": int(head["n_seeds"]), "confusion": cells})
    return {"type": "layer1_headline", "rows": rows}


def line_random_beats_oracle(rs, params, ctx):
    rows = [{"workload_id": r["workload_id"], "flagged": r["compared_beats_reference"], "gap": r["gap"]}
            for r in _drawing_gaps(rs, ctx, "random_beats_oracle") if r["judging"] and r["boot_default"] == ""]
    return {"type": "random_beats_oracle", **({"reason": params["reason"]} if params.get("reason") else {}),
            "rows": rows}


def line_compared_beats_reference(rs, params, ctx):
    """13.5 decision 11, "the flipped row beats oracle": per judging file on the primary boot default, whether the
    criterion's compared condition scores above the reference, its gap negative."""
    rows = [{"workload_id": r["workload_id"], "flagged": r["compared_beats_reference"], "gap": r["gap"],
             "available": r["available"]}
            for r in ctx["gaps"] if r["judging"] and r["boot_default"] == ""]
    return {"type": "compared_beats_reference", "compared": rs.compared, "reference": rs.reference,
            **({"reason": params["reason"]} if params.get("reason") else {}), "rows": rows}


def random_reading(rs, params, ctx, pair_rows):
    """13.5 decision 6: the drawing condition's reading by the second RQ0 gate's criterion word for word — on the
    judging files under the primary boot default, its seeds' mean against the reference, a file whose two rows
    (the line's `label_pairs`, read off the pinned table's bytes) compose one configuration not meeting g — as a
    count beside K. The verdict never reads it. A failed non-exempt guard on a run a file's gap reads makes that
    gap, and the count, unavailable."""
    compared = params["compared"]
    unavailable = {(wid, "") for wid in rs.judging
                   if any(run in ctx["failing"] for run in rs.runs_feeding(wid, "", compared=compared))}
    gaps = _gap_rows(rs, ctx["g"], boots=[""], unavailable=unavailable, compared=compared, files=rs.judging,
                     identical={r["workload_id"] for r in pair_rows if r["identical"]})
    count = _count(gaps, "", ctx["k"])
    read = [wid for wid, _ in unavailable]
    failed = []
    for wid in sorted(read):
        feeding = rs.runs_feeding(wid, "", compared=compared)
        failed += [{**{c: r[c] for c in agg.IDENTITY}, "guard": r["guard"]}
                   for r in ctx["failing_rows"] if _identity(r) in feeding]
    return gaps, {"type": "random_reading", "compared": compared, "reference": rs.reference,
                  "n_seeds": rs.n_runs(compared), "k": ctx["k"], "g": fmt(ctx["g"]), "met": count["met"],
                  "judging": count["judging"], "available": count["available"], "label_pairs": list(pair_rows),
                  "failed": failed, "reason": params.get("reason", ""),
                  "rows": [{k: r[k] for k in ("workload_id", "reference_score", "compared_mean", "gap", "meets_g",
                                              "all_no_headroom", "rows_identical", "compared_beats_reference",
                                              "available")} for r in gaps]}


def line_random_reading(rs, params, ctx):
    return ctx["random_line"]


def line_compared_against_fixed(rs, params, ctx):
    """13.5 decision 4: per judging file on the primary boot default, the criterion's compared condition's score
    against fixed's — the file scores off the scores file, their difference, and the number of the file's terms
    where the compared condition is worse than fixed (its improvement over fixed negative) — beside whether the
    reference improves on fixed. Reads no new run."""
    rows = []
    for r in (r for r in ctx["gaps"] if r["judging"] and r["boot_default"] == ""):
        wid = r["workload_id"]
        fixed = next((f for k, f in rs.file_rows.items()
                      if k[0] == wid and k[1] == "fixed" and k[4] == "" and k[5] == rs.telemetry
                      and rs.on_table(k, None)), None)
        if fixed is None:
            raise GateError(f"{wid}: no fixed file score under the primary")
        worse = sum(1 for t in ctx["term_rows"].get((wid, rs.compared), [])
                    if Fraction(t["improvement_condition"]) < 0)
        compared, fixed_score = Fraction(r["compared_mean"]), Fraction(fixed["score"])
        rows.append({"workload_id": wid, "compared_score": r["compared_mean"], "fixed_score": fmt(fixed_score),
                     "reference_score": r["reference_score"], "difference": fmt(compared - fixed_score),
                     "compared_below_fixed": bool(compared < fixed_score), "terms_worse_than_fixed": worse,
                     "n_terms": r["n_terms"], "reference_improves": not r["all_no_headroom"],
                     "available": r["available"]})
    return {"type": "compared_against_fixed", "compared": rs.compared,
            **({"reason": params["reason"]} if params.get("reason") else {}), "rows": rows,
            "below_fixed": sum(1 for r in rows if r["compared_below_fixed"]),
            "below_fixed_without_headroom": sum(1 for r in rows
                                                if r["terms_worse_than_fixed"] and not r["reference_improves"])}


def line_differing_rows_count(rs, params, ctx):
    """13.5 decision 5: the number of judging files whose two rows compose different default configurations on the
    pinned table, and among those the number meeting g under the primary boot default; K beside them, not shrunk."""
    identical = {r["workload_id"] for r in rs.pair_rows if r["identical"]}
    primary = [r for r in ctx["gaps"] if r["judging"] and r["boot_default"] == ""]
    differing = [r for r in primary if r["workload_id"] not in identical]
    return {"type": "differing_rows_count", **({"reason": params["reason"]} if params.get("reason") else {}),
            "judging": len(primary), "differing": len(differing),
            "met_among_differing": sum(1 for r in differing if r["meets_g"]), "k": ctx["k"],
            "available": all(r["available"] for r in primary),
            "identical": sorted(identical)}


def line_attribute_flip_check(rs, params, ctx):
    """13.5 decision 11, read before the report is opened: in the Layer-1 grades of the condition's runs, every
    graded query is mode-correct and attribute-incorrect — every confusion cell of the mode axis on its diagonal and
    every cell of the attribute axis off it, over every query (the pre-committed-miss points included)."""
    condition = params["condition"]
    cells = [r for r in rs.grade_rows
             if r["condition"] == condition and r["level"] == "confusion" and int(r["over_seeds"]) == 0
             and int(r["pre_committed_miss_excluded"]) == 0 and r["axis"] in ("mode", "attribute")]
    by_axis = {axis: [c for c in cells if c["axis"] == axis] for axis in ("mode", "attribute")}
    queries = sum(int(c["n"]) for c in by_axis["mode"])
    mode_correct = sum(int(c["n"]) for c in by_axis["mode"] if c["truth"] == c["predicted"])
    attribute_incorrect = sum(int(c["n"]) for c in by_axis["attribute"] if c["truth"] != c["predicted"])
    holds = bool(queries) and mode_correct == queries and attribute_incorrect == queries \
        and sum(int(c["n"]) for c in by_axis["attribute"]) == queries
    return {"type": "attribute_flip_check", "condition": condition, "queries": queries,
            "mode_correct": mode_correct, "attribute_incorrect": attribute_incorrect, "holds": holds}


def line_first_segment_rows(rs, params, ctx):
    """13.5 decision 2, read off the pinned driver table's bytes, no score read: per named file, its first
    ground-truth segment's label and whether that mode's two rows — the attribute true and false — compose the same
    default configuration, the flipped row the condition runs the segment under."""
    spec, root = rs.spec, ctx["root"]
    table = drivertable.read_driver_table(pathlib.Path(root) / spec["pins"]["driver_table"]["path"])
    rows = []
    for wid in params["files"]:
        segments = sorted(grader.read_ground_truth(_compiled(spec, root, wid)), key=lambda s: s.t_start)
        first = segments[0]
        pair = [(first.mode, True), (first.mode, False)]
        if any(row not in table.rows for row in pair):
            raise GateError(f"{wid}: the first segment's mode {first.mode!r} has not both rows in the pinned table")
        rows.append({"workload_id": wid, "t_start": first.t_start, "t_end": first.t_end, "mode": first.mode,
                     "background_wanted": first.background_wanted,
                     "same_configuration": drivertable.compose_row(table.rows[pair[0]])
                     == drivertable.compose_row(table.rows[pair[1]])})
    return {"type": "first_segment_rows", **({"reason": params["reason"]} if params.get("reason") else {}),
            "table": spec["pins"]["driver_table"]["path"], "rows": rows}


def _compiled(spec, root, wid):
    """A core-set file's compiled bytes as the pinned dataset manifest pins them: `dataset/build/<artifact key>`
    beside the manifest, its SHA-256 the manifest's; a file the manifest does not hold, or whose bytes differ, is a
    refusal."""
    manifest_path = pathlib.Path(root) / spec["pins"]["dataset"]["path"]
    artifacts = (manifests.load(manifest_path).get("artifacts") or {})
    key = next((k for k in artifacts if manifests.workload_id(k) == wid), None)
    if key is None:
        raise GateError(f"{wid}: not an artifact of the pinned dataset manifest {manifest_path.name}")
    path = manifest_path.parent / "build" / key
    if _sha256(path) != artifacts[key]:
        raise GateError(f"{wid}: {path} differs from the pinned dataset manifest's SHA-256")
    return path


def pair_rows(a_path, b_path):
    """The two rows a label-varying pair exercises: each file's labels on the first segment whose mode or attributes
    differ between them (the C2 pair guard's differing segment), as (mode, background_wanted), the first file's
    first."""
    def segments(path):
        return json.loads(pathlib.Path(path).read_text()).get("ground_truth") or []
    for sa, sb in zip(segments(a_path), segments(b_path)):
        if (sa.get("mode"), sa.get("attributes") or {}) != (sb.get("mode"), sb.get("attributes") or {}):
            return ((sa["mode"], bool((sa.get("attributes") or {}).get("background_wanted"))),
                    (sb["mode"], bool((sb.get("attributes") or {}).get("background_wanted"))))
    raise ValueError(f"{pathlib.Path(a_path).name} and {pathlib.Path(b_path).name} differ in no segment")


def label_pair_rows(spec, root, pairs=None):
    """12.3 decision 11, read off the pinned driver table's bytes, no score read: one row per judging file the
    criterion's `label_pairs` (or `pairs`, a `random_reading` line's) names — the file across its label-varying
    pair, the two rows the pair exercises, and whether the two compose byte-identical default configurations, the
    file then counting as not meeting g."""
    pairs = (spec["criterion"].get("label_pairs") or {}) if pairs is None else pairs
    if not pairs:
        return []
    table = drivertable.read_driver_table(pathlib.Path(root) / spec["pins"]["driver_table"]["path"])
    out = []
    for wid, other in pairs.items():
        try:
            own, across = pair_rows(_compiled(spec, root, wid), _compiled(spec, root, other))
        except ValueError as exc:
            raise GateError(f"criterion label_pairs: {exc}") from None
        for row in (own, across):
            if row not in table.rows:
                raise GateError(f"criterion label_pairs: {wid}: the row {row} is not a row of the pinned driver table")
        out.append({"workload_id": wid, "across": other,
                    "rows": [{"mode": m, "background_wanted": w} for m, w in (own, across)],
                    "identical": drivertable.compose_row(table.rows[own]) == drivertable.compose_row(table.rows[across])})
    return out


def flipped_row_pairs(spec, root):
    """13.5 decision 3, read off the pinned driver table's bytes, no score read: where the criterion names
    `row_pair: attribute_flipped`, one row per judging file — its scored segment's row and the same mode's row with
    `background_wanted` negated, the two rows its gap reads (the reference's and the compared condition's), and
    whether they compose byte-identical default configurations, the file then counting as not meeting g."""
    if spec["criterion"].get("row_pair") != "attribute_flipped":
        return []
    table = drivertable.read_driver_table(pathlib.Path(root) / spec["pins"]["driver_table"]["path"])
    terms = scoring.load_spec(pathlib.Path(root) / spec["pins"]["scoring_spec"]["path"])["files"]
    out = []
    for wid in (spec.get("files") or {}).get("judging") or []:
        seg = scored_segment(grader.read_ground_truth(_compiled(spec, root, wid)),
                             (terms.get(wid) or {}).get("terms") or [])
        if seg is None or seg.background_wanted is None:
            raise GateError(f"criterion row_pair: {wid} has no single scored segment carrying background_wanted")
        own, flipped = (seg.mode, bool(seg.background_wanted)), (seg.mode, not seg.background_wanted)
        for row in (own, flipped):
            if row not in table.rows:
                raise GateError(f"criterion row_pair: {wid}: the row {row} is not a row of the pinned driver table")
        out.append({"workload_id": wid, "rows": [{"mode": m, "background_wanted": w} for m, w in (own, flipped)],
                    "identical": drivertable.compose_row(table.rows[own]) == drivertable.compose_row(table.rows[flipped])})
    return out


def scored_segment(segments, terms):
    """The segment a judging file's scored terms read: the one holding every windowed term's window, or the file's
    one segment when no term carries a window; None when neither picks one."""
    windows = {(int(w["start_us"]), int(w["end_us"])) for w in (t.get("window") for t in terms) if w}
    if not windows:
        return segments[0] if len(segments) == 1 else None
    holding = [s for s in segments if all(s.t_start <= a and b <= s.t_end for a, b in windows)]
    return holding[0] if len(holding) == 1 else None


def line_table_structure(rs, params, ctx):
    """12.3 decision 13: read off the pinned driver table's bytes, no score read — the table's number of distinct
    default configurations, and per judging file the row its scored segment maps to and how many of the table's
    rows compose the same default configuration as that row."""
    spec, root = rs.spec, ctx["root"]
    table = drivertable.read_driver_table(pathlib.Path(root) / spec["pins"]["driver_table"]["path"])
    terms = scoring.load_spec(ctx["scoring_spec_path"])["files"]
    rows = []
    for wid in rs.judging:
        seg = scored_segment(grader.read_ground_truth(_compiled(spec, root, wid)),
                             (terms.get(wid) or {}).get("terms") or [])
        if seg is None or (seg.mode, bool(seg.background_wanted)) not in table.rows:
            raise GateError(f"{wid}: no single scored segment mapping to a row of the pinned driver table")
        rows.append({"workload_id": wid, "mode": seg.mode, "background_wanted": bool(seg.background_wanted),
                     "same_configuration_rows": drivertable.same_configuration_rows(table, seg.mode,
                                                                                    seg.background_wanted)})
    return {"type": "table_structure", "reason": params.get("reason", ""),
            "table": spec["pins"]["driver_table"]["path"], "rows_total": len(table.rows),
            "distinct_configurations": drivertable.distinct_configurations(table), "rows": rows}


def not_run_line(line):
    """12.3 decision 5: a line shed for cost, as the report prints it — what it is and the cost evidence beside it."""
    return {"type": line["type"], "not_run": True, "cost_evidence": line["not_run"]["cost_evidence"],
            **{k: line[k] for k in ("name", "axis", "value", "boot_defaults") if k in line},
            **({"files": dict(line["files"])} if "files" in line else {})}


def line_note(rs, params, ctx):
    return {"type": "note", "workload_id": params["workload"], "text": params["text"]}


def _primary_gaps(ctx):
    return {r["workload_id"]: r for r in ctx["gaps"] if r["boot_default"] == ""}


def _failed_runs(rs, ctx, wids):
    """10.3 decision 2: the failed non-exempt guards on the runs the primary gaps of `wids` read, one row per
    run and guard."""
    out = []
    for wid in sorted(set(wids)):
        feeding = rs.runs_feeding(wid, "")
        out += [{**{c: r[c] for c in agg.IDENTITY}, "guard": r["guard"]}
                for r in ctx["failing_rows"] if _identity(r) in feeding]
    return out


def _gap_cell(r):
    return ({"gap": r["gap"], "meets_g": r["meets_g"], "all_no_headroom": r["all_no_headroom"],
             "available": r["available"]} if r is not None
            else {"gap": "", "meets_g": None, "all_no_headroom": None, "available": False})


def line_variant_set(rs, params, ctx):
    """9.14 decision 10: the verdict count with each named judging file's gap taken
    from its variant's runs — a rebuilt file (every measured RUN scaled, the chain
    scaled, a segment length changed, the carried half-widths at a bound). Files
    the line does not name keep their primary gap. A count that moves makes the
    verdict a range over this axis; a count that reads an unavailable gap is
    unavailable, the verdict not read over this axis and the failed runs named
    (10.3 decision 2)."""
    primary = _primary_gaps(ctx)
    files = dict(params["files"])
    rows = [{"workload_id": base, "variant": variant, "primary": _gap_cell(primary.get(base)),
             "variant_result": _gap_cell(primary.get(variant))} for base, variant in sorted(files.items())]
    met, judging, available, read = 0, 0, True, []
    for wid in rs.judging:
        r = primary.get(files.get(wid, wid))
        if r is None:
            available = False
            continue
        judging += 1
        met += bool(r["meets_g"])
        available = available and bool(r["available"])
        if not r["available"]:
            read.append(files.get(wid, wid))
    verdict = ("pass" if met >= ctx["k"] else "fail") if available else None
    return {"type": "variant_set", "name": params["name"], "axis": params["axis"], "value": str(params["value"]),
            "reason": params.get("reason", ""), "met": met, "judging": judging, "verdict": verdict,
            "available": available, "failed": _failed_runs(rs, ctx, read),
            "primary_met": _count(ctx["gaps"], "", ctx["k"])["met"], "rows": rows}


def line_trace_replay(rs, params, ctx):
    """9.14 decision 10: each named judging file built twice — as compiled, and
    on a pooled repeat's measured wake sequence — agrees when its gap falls on
    the same side of g under both and differs by less than the tolerance. A row
    that reads an unavailable gap on either side has no agreement, and the line's
    agreement is then unavailable, the failed runs named (10.3 decision 3)."""
    primary = _primary_gaps(ctx)
    tol = Fraction(str(params["tolerance"]))
    rows, read = [], []
    for base, variant in sorted(params["files"].items()):
        b, v = primary.get(base), primary.get(variant)
        available = b is not None and v is not None and b["available"] and v["available"]
        read += [wid for wid, r in ((base, b), (variant, v)) if r is not None and not r["available"]]
        if not available:
            rows.append({"workload_id": base, "variant": variant, "gap": b["gap"] if b else "",
                         "replayed_gap": v["gap"] if v else "", "difference": "", "same_side_of_g": None,
                         "within_tolerance": None, "agrees": None, "available": False})
            continue
        gb, gv = Fraction(b["gap"]), Fraction(v["gap"])
        same, within = b["meets_g"] == v["meets_g"], abs(gv - gb) < tol
        rows.append({"workload_id": base, "variant": variant, "gap": b["gap"], "replayed_gap": v["gap"],
                     "difference": fmt(gv - gb), "same_side_of_g": same, "within_tolerance": within,
                     "agrees": same and within, "available": True})
    decided = [r["agrees"] for r in rows if r["agrees"] is not None]
    return {"type": "trace_replay", "tolerance": str(params["tolerance"]), "reason": params.get("reason", ""),
            "rows": rows, "agreement": all(decided) if decided and len(decided) == len(rows) else None,
            "available": all(r["available"] for r in rows), "failed": _failed_runs(rs, ctx, read)}


def line_bounding_pair(rs, params, ctx):
    """9.14 decision 10 (9.11 D21): two files that differ in one task's declared
    class alone; each file's gap and verdict, and the difference between them —
    unavailable when either gap is, the failed runs named (10.3 decision 3)."""
    primary = _primary_gaps(ctx)
    a, b = primary.get(params["a"]), primary.get(params["b"])
    available = a is not None and b is not None and a["available"] and b["available"]
    difference = fmt(Fraction(b["gap"]) - Fraction(a["gap"])) if available else ""
    read = [params[x] for x, r in (("a", a), ("b", b)) if r is not None and not r["available"]]
    return {"type": "bounding_pair", "a": {"workload_id": params["a"], **_gap_cell(a)},
            "b": {"workload_id": params["b"], **_gap_cell(b)}, "difference": difference,
            "available": available, "failed": _failed_runs(rs, ctx, read), "reason": params.get("reason", "")}


def line_input_wake_count(rs, params, ctx):
    """9.14 decision 10: per judging file and latency term, the number of
    observations the P99 rests on — the count aggregate of the term's entity and
    metric (with a `ready_wait` term's cause and channel) inside its window, read on
    the fixed run under the primary boot default: an `input_latency` term's
    keystrokes, an `app_latency` term's timer and event wakes, a `ready_wait` term's wakes.
    13.5 decision 10: where the line names `conditions`, per condition the row count
    and the censored count (the term's wakes never served), on the judging files and
    the line's `variants`; no rule hangs on the line."""
    conditions = list(params.get("conditions") or [])
    variants = set(params.get("variants") or [])

    def value(term, condition, aggregate):
        v = rs.wake_counts.get(term + (rs.telemetry, condition, aggregate))
        return None if v is None else int(Decimal(v))
    rows = []
    for term in rs.wake_terms:
        wid, entity, _metric, cause, channel, start, end = term
        if wid not in rs.judging and wid not in variants:
            continue
        row = {"workload_id": wid, "entity": entity, "cause": cause, "channel": channel,
               "window_start_us": start, "window_end_us": end, "count": value(term, "fixed", "count")}
        if conditions:
            row["metric"] = term[2]
            row["by_condition"] = [{"condition": c, "count": value(term, c, "count"),
                                    "censored": value(term, c, "censored_count")} for c in conditions]
        rows.append(row)
    return {"type": "input_wake_count", **({"conditions": conditions} if conditions else {}),
            **({"variants": sorted(variants)} if variants else {}), "rows": rows}


def line_longest_wait(rs, params, ctx):
    """9.14 decision 10 (9.11 D19): per run, the longest `ready_wait` over every
    task and cause — what the starvation floor reads — its margin to the
    threshold, and whether it lies past the point at which the executor-net
    question reopens. The question reopens on a judging file's run past that
    point, under any boot default but those the line leaves out (10.4,
    decision 16 and 2026-11-15)."""
    threshold, reopen = int(params["threshold_us"]), int(params["reopen_us"])
    excluded = list(params.get("reopen_excluded_boot_defaults") or [])
    per_run = rs.longest_wait
    rows = []
    for key, (value, entity) in sorted(per_run.items()):
        ident = dict(zip(agg.IDENTITY, key))
        judging = ident["workload_id"] in rs.judging
        rows.append({**ident, "longest_wait_us": value, "entity": entity, "margin_us": threshold - value,
                     "past_reopen": value > reopen, "judging": judging,
                     "reopens": value > reopen and judging and ident["boot_default"] not in excluded})
    return {"type": "longest_wait", "threshold_us": threshold, "reopen_us": reopen,
            "reopen_excluded_boot_defaults": excluded, "rows": rows,
            "longest_us": max((r["longest_wait_us"] for r in rows), default=None),
            "any_past_reopen": any(r["past_reopen"] for r in rows),
            "reopens": any(r["reopens"] for r in rows)}


def line_flip_cost(rs, params, ctx):
    """9.21 decision 7 (the hold-time plan's step 1): per listed file and recognizing run, the number of
    configuration changes the daemon applied, the number of those whose query the grader marked `config_correct`
    0, the sum of the per-switch excess over the wrong changes that were switches into MLFQ (`aggregates.py`,
    `flip_aggregates`), and the run's file score beside them, read off the scores file (empty where the file has no
    scoring terms)."""
    per_run = rs.flips
    rows = []
    for key in sorted(per_run):
        values = per_run[key]
        if not all(a in values for a in agg.FLIP_AGGREGATES):
            continue
        score = rs.file_rows.get(key)
        rows.append({**dict(zip(agg.IDENTITY, key)),
                     "changes": int(Decimal(values["change_count"])),
                     "wrong_changes": int(Decimal(values["wrong_change_count"])),
                     "wrong_switch_excess_us": values["wrong_switch_excess_sum"],
                     "score": score["score"] if score else ""})
    return {"type": "flip_cost", "rows": rows,
            "changes_total": sum(r["changes"] for r in rows), "wrong_total": sum(r["wrong_changes"] for r in rows)}


def line_headroom_count(rs, params, ctx):
    """10.1 decision 1: the number of judging files with headroom under the primary — the oracle improving on
    fixed on at least one term, the scoring spec's no-headroom rule read per term — and whether that number is
    zero, the condition the spec's statement names as falsifying link 2 of the claims chain (fixed, the boot
    default scheduling by behaviour alone, reaching the oracle's outcome on every term of every judging file).
    Read apart from the criterion's gap: a file whose headroom the compared condition captures fails link 1's
    reading, not this one. A term whose oracle is worse than fixed past the floor is no headroom, counted apart
    in `n_oracle_worse` (11.1)."""
    rows = [{"workload_id": r["workload_id"], "n_terms": r["n_terms"], "n_no_headroom": r["n_no_headroom"],
             "n_oracle_worse": r["n_oracle_worse"],
             "has_headroom": not r["all_no_headroom"], "available": r["available"]}
            for r in ctx["gaps"] if r["judging"] and r["boot_default"] == ""]
    available = all(r["available"] for r in rows)
    with_headroom = sum(1 for r in rows if r["has_headroom"])
    return {"type": "headroom_count", "reason": params.get("reason", ""), "with_headroom": with_headroom,
            "judging": len(rows), "available": available,
            "none_has_headroom": (with_headroom == 0) if available else None, "rows": rows}


def line_cap_band(rs, params, ctx):
    """10.1 decisions 4–7: the verdict count under each alternative driver table of the band beside the
    primary's — the reference and compared conditions re-run on the judging files under that table at the run's
    N, fixed shared, each table's gaps recomputed from its own runs; a failed non-exempt guard on a run a table's
    gap reads makes that table's count unavailable, as a boot default's is. A count that moves makes the verdict
    a range over this axis (statement `sensitivity-lines`)."""
    reasons = dict(params.get("reasons") or {})
    rows, gaps = [], []
    for stem in ["primary"] + list(params["tables"]):
        t = ctx["tables"][stem]
        label = None if stem == "primary" else t["label"]
        if stem == "primary":
            unavailable = ctx["unavailable"]
        else:
            unavailable = {(wid, "") for wid in rs.judging
                           if any(run in ctx["failing"] for run in rs.runs_feeding(wid, "", table=label))}
        gap_rows = _gap_rows(rs, ctx["g"], boots=[""], unavailable=unavailable, table=label)
        count = _count(gap_rows, "", ctx["k"])
        rows.append({"table": stem, "label": t["label"], "unwanted_cap": t["unwanted_cap"], **count,
                     "reason": reasons.get(stem, "")})
        gaps += [{"table": stem, "workload_id": r["workload_id"], "reference_score": r["reference_score"],
                  "compared_mean": r["compared_mean"], "gap": r["gap"], "meets_g": r["meets_g"],
                  "all_no_headroom": r["all_no_headroom"], "available": r["available"]}
                 for r in gap_rows if r["judging"]]
    return {"type": "cap_band", "tables": list(params["tables"]), "reasons": reasons, "rows": rows, "gaps": gaps}


LINES = {"sensitivity": line_sensitivity, "g_band": line_g_band, "seed_standard_error": line_seed_standard_error,
         "floor_band": line_floor_band, "headroom_count": line_headroom_count, "cap_band": line_cap_band,
         "exclusion_accuracy": line_exclusion_accuracy, "layer1_headline": line_layer1_headline,
         "random_beats_oracle": line_random_beats_oracle, "note": line_note, "table_structure": line_table_structure,
         "variant_set": line_variant_set, "trace_replay": line_trace_replay, "bounding_pair": line_bounding_pair,
         "input_wake_count": line_input_wake_count, "longest_wait": line_longest_wait, "flip_cost": line_flip_cost,
         # 13.5 decisions 2, 4, 5, 6 and 11
         "random_reading": line_random_reading, "compared_beats_reference": line_compared_beats_reference,
         "compared_against_fixed": line_compared_against_fixed, "differing_rows_count": line_differing_rows_count,
         "attribute_flip_check": line_attribute_flip_check, "first_segment_rows": line_first_segment_rows}


# --------------------------------------------------------------- evaluate

def evaluate(spec_path, aggregates_path, scores_path, guards_path, grades_path, root, post_hoc=None):
    """The report for one experiment run, or a `GateError` refusal."""
    spec_path = pathlib.Path(spec_path)
    try:
        spec = load_spec(spec_path)
    except yaml.YAMLError as err:
        raise GateError(f"{spec_path.name}: YAML error: {err}") from None
    problems = _schema_errors(spec) if isinstance(spec, dict) else ["not a mapping"]
    if problems:
        raise GateError(f"{spec_path.name}: " + "; ".join(problems))
    pins = _pin_errors(spec, root)
    if pins:
        raise GateError("pin mismatch: " + "; ".join(pins))
    crit = spec["criterion"]
    if crit["type"] not in CRITERIA:
        raise GateError(f"criterion type {crit['type']!r} is not registered")
    for line in spec["reporting_lines"]:
        if line["type"] not in LINES:
            raise GateError(f"reporting line type {line['type']!r} is not registered")

    try:
        agg_rows, score_rows, guard_rows, grade_rows = _read_inputs(aggregates_path, scores_path,
                                                                    guards_path, grades_path)
    except (OSError, ValueError) as exc:
        raise GateError(str(exc)) from None
    expanded, _paths, axes = _expanded(spec, root)              # 9.21 decision 6
    tables = _tables(spec, root)                                # 10.1: the primary and the cap band's tables
    rs = _Set(expanded, agg_rows, score_rows, guard_rows, grade_rows,
              scoring.load_spec(pathlib.Path(root) / spec["pins"]["scoring_spec"]["path"]),
              alternatives={stem: t["label"] for stem, t in tables.items() if stem != "primary"},
              pair_rows=label_pair_rows(spec, root) + flipped_row_pairs(spec, root))   # 12.3 D11; 13.5 D3
    rs.check_complete()

    guard_report = []
    for r in sorted(rs.guard_rows, key=lambda r: (_identity(r), guards.GUARDS.index(r["guard"]))):
        reason = _exempt(spec, r) if r["result"] == "fail" else None
        guard_report.append({**{c: r[c] for c in guards.COLUMNS}, "exempt": reason is not None,
                             "exemption_reason": reason or "", "invalidating": False})

    verdict, detail, gaps, shown, ctx = CRITERIA[crit["type"]](rs, crit, guard_report)
    term_rows = {}                                               # 13.5 decision 4: the compared condition's terms
    for r in score_rows:
        if (r["level"] == "term" and r["condition"] == rs.compared and r["boot_default"] == ""
                and r["telemetry"] == rs.telemetry and r["table"] not in rs.alt_labels):
            term_rows.setdefault((r["workload_id"], r["condition"]), []).append(r)
    ctx.update({"gaps": gaps, "scoring_spec_path": pathlib.Path(root) / spec["pins"]["scoring_spec"]["path"],
                "axes": axes,                                    # {selected file: (manifest name, its axes)}
                "tables": tables, "root": root, "term_rows": term_rows})
    readings = [l for l in spec["reporting_lines"] if l["type"] == "random_reading" and not l.get("not_run")]
    if len(readings) > 1:
        raise GateError("more than one random_reading line")
    for line in readings:                                        # 13.5 decision 6
        ctx["random_gaps"], ctx["random_line"] = random_reading(rs, line, ctx,
                                                                label_pair_rows(spec, root, line["label_pairs"]))

    scores_out = [{**{c: r[c] for c in agg.IDENTITY}, "score": r["score"], "weight_sum": r["weight_sum"],
                   "n_terms": int(r["n_terms"]), "n_no_headroom": int(r["n_no_headroom"]),
                   "n_censored": int(r["n_censored"])}
                  for _, r in sorted(rs.file_rows.items())]
    provenance = rs.provenance
    prov_out = [provenance[k] for k in sorted(provenance) if all(a in provenance[k] for a in PROVENANCE_AGGREGATES)]

    lines = [not_run_line(line) if line.get("not_run") else LINES[line["type"]](rs, line, ctx)
             for line in spec["reporting_lines"]]
    return {"experiment": spec["experiment"], "spec_sha256": _sha256(spec_path), "pins": spec["pins"],
            "conditions": list(spec["conditions"]), "telemetry": list(spec["telemetry"]),
            "seed_count": int(spec["seed_count"]),
            "boot_defaults": spec["boot_defaults"], "criterion": shown,
            "verdict": verdict, "verdict_detail": detail, "gaps": gaps, "scores": scores_out,
            "provenance": prov_out, "guards": guard_report,
            "statements": [dict(s) for s in spec.get("statements") or []], "lines": lines,
            **({"post_hoc": post_hoc} if post_hoc else {})}


def write_report(report, path):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(report, f, indent=1, ensure_ascii=False)
        f.write("\n")


def validate_report(report):
    jsonschema.Draft202012Validator(json.loads(REPORT_SCHEMA.read_text())).validate(report)


# ------------------------------------------------------------------ render

def _table(headers, rows):
    out = ["| " + " | ".join(headers) + " |", "|" + "---|" * len(headers)]
    for r in rows:
        out.append("| " + " | ".join("" if v is None else " ".join(str(v).split()) for v in r) + " |")
    return "\n".join(out)


def _ident(r):
    return f"{r['workload_id']} · {r['condition']}" + (f" · {r['seed']}" if r["seed"] else "") \
        + (f" · boot {r['boot_default']}" if r["boot_default"] else "") \
        + (f" · table {r['table']}" if "@" in str(r.get("table", "")) else "") \
        + (f" · telemetry {r['telemetry']}" if r.get("telemetry") else "")


def _pin_rows(pins):
    """One row per pinned file; a nested block (`variants`, `generated`, `driver_table_alternatives`) one per entry;
    a program's version pin (`simulator`, `daemon`; 10.2) one row with its version alone."""
    rows = []
    for k, v in pins.items():
        if set(v) == {"version"}:
            rows.append([k, "", "", v["version"]])
        elif "path" in v:
            rows.append([k, v["path"], v["sha256"], v.get("version", "")])
        else:
            rows += [[f"{k}/{n}", p["path"], p["sha256"], p.get("version", "")] for n, p in v.items()]
    return rows


def _failed_lines(line):
    """10.3 decision 2: the failed non-exempt guards a line's unavailable gaps read, one bullet per run and guard,
    then a blank line; nothing when there are none."""
    if not line["failed"]:
        return []
    return (["Unavailable: failed non-exempt guards on the runs this line reads:", ""]
            + [f"- `{r['guard']}` on {_ident(r)}" for r in line["failed"]] + [""])


def render(report) -> str:
    """The report as Markdown. Every number is copied from the report; none is computed here."""
    c = report["criterion"]
    d = report["verdict_detail"]
    post_hoc = report.get("post_hoc")
    out = ([f"# Post hoc reading — {report['experiment']}", "", f"> {' '.join(post_hoc.split())}", ""] if post_hoc
           else [f"# Report — {report['experiment']}", ""]) + [
           f"**{'Post hoc reading' if post_hoc else 'Verdict'}: {report['verdict']}** — {d['met']} of {d['judging']} "
           f"judging files met the criterion "
           f"(K = {d['k']}). Spec `{report['spec_sha256'][:12]}`. Telemetry shape judged: "
           f"`{report['telemetry'][0]}`" + (f" (also run: {', '.join(f'`{t}`' for t in report['telemetry'][1:])})"
                                            if len(report["telemetry"]) > 1 else "") + ".", ""]
    if d["invalid_runs"]:
        out.append("Invalidating guard failures (non-exempt, on runs the criterion reads):")
        out.append("")
        for r in d["invalid_runs"]:
            out.append(f"- `{r['guard']}` on {_ident(r)}")
        out.append("")
    out += ["## Criterion", "", _table(["field", "value"], [[k, v] for k, v in c.items()]), ""]
    if "label_pairs" in d:
        out += ["Label-varying pairs on the pinned driver table: a judging file whose two rows compose one default "
                "configuration counts as not meeting g.", "",
                _table(["judging file", "across its pair", "its row", "the other row", "one configuration"],
                       [[p["workload_id"], p["across"]]
                        + [f"({r['mode']}, {str(r['background_wanted']).lower()})" for r in p["rows"]]
                        + [p["identical"]] for p in d["label_pairs"]]), ""]
    if "row_pairs" in d:
        out += ["A judging file's two rows on the pinned driver table — its scored segment's row and the same mode's row "
                "with the attribute flipped: a file whose two rows compose one default configuration counts as not "
                "meeting g.", "",
                _table(["judging file", "its row", "the flipped row", "one configuration"],
                       [[p["workload_id"]]
                        + [f"({r['mode']}, {str(r['background_wanted']).lower()})" for r in p["rows"]]
                        + [p["identical"]] for p in d["row_pairs"]]), ""]
    out += ["## Pins", "",
            _table(["pin", "path", "sha256", "version"], _pin_rows(report["pins"])), "",
            *(["## Statements", ""] + [f"**{s['id']}** — {s['text'].strip()}\n" for s in report["statements"]]
              if report["statements"] else []),
            "## Per-file gaps", "",
            _table(["workload", "judging", "boot default", "reference", "compared (per seed)", "mean", "gap",
                    "meets g", "no headroom", "oracle worse", "compared beats reference", "available"],
                   [[r["workload_id"], r["judging"], r["boot_default"] or "(primary)", r["reference_score"],
                     ", ".join(f"{s['seed']}: {s['score']}" for s in r["compared_scores"]),
                     r["compared_mean"], r["gap"],
                     f"{r['meets_g']} (rows identical)" if r.get("rows_identical") else r["meets_g"],
                     f"{r['n_no_headroom']}/{r['n_terms']}"
                     + (" (all)" if r["all_no_headroom"] else ""), r["n_oracle_worse"], r["compared_beats_reference"],
                     r["available"]]
                    for r in report["gaps"]]), ""]
    for line in report["lines"]:
        t = line["type"]
        out.append(f"## Line: {t}" + (f" — {line['name']}" if line.get("not_run") and "name" in line else ""))
        out.append("")
        if line.get("not_run"):
            out.append(f"Not run, shed for cost: {' '.join(line['cost_evidence'].split())}")
        elif t == "table_structure":
            out.append(f"`{line['table']}`: {line['distinct_configurations']} distinct default configurations over "
                       f"{line['rows_total']} rows." + (f" {line['reason'].strip()}" if line["reason"] else ""))
            out.append("")
            out.append(_table(["workload", "mode", "background wanted", "rows composing the same configuration"],
                              [[r["workload_id"], r["mode"], r["background_wanted"], r["same_configuration_rows"]]
                               for r in line["rows"]]))
        elif t == "sensitivity":
            out.append(_table(["boot default", "met", "judging", "verdict", "available", "reason"],
                              [[r["boot_default"] or "(primary)", r["met"], r["judging"], r["verdict"],
                                r["available"], r["reason"]] for r in line["rows"]]))
        elif t == "g_band":
            out.append(_table(["g", "met", "judging", "verdict"],
                              [[r["g"], r["met"], r["judging"], r["verdict"]] for r in line["rows"]]))
        elif t == "seed_standard_error":
            out.append(_table(["workload", "seeds", "mean", "sd", "standard error", "as share of reference"],
                              [[r["workload_id"], r["n_seeds"], r["compared_mean"], r["standard_deviation"],
                                r["standard_error"], r["standard_error_share"]] for r in line["rows"]]))
        elif t == "floor_band":
            out.append(_table(["latency floor (µs)", "met", "judging", "verdict"],
                              [[r["latency_floor_us"], r["met"], r["judging"], r["verdict"]] for r in line["rows"]]))
            out.append("")
            out.append(_table(["latency floor (µs)", "workload", "reference", "mean", "gap", "meets g", "all no headroom"],
                              [[r["latency_floor_us"], r["workload_id"], r["reference_score"], r["compared_mean"],
                                r["gap"], r["meets_g"], r["all_no_headroom"]] for r in line["gaps"]]))
        elif t == "headroom_count":
            out.append(f"Judging files with headroom under the primary: {line['with_headroom']} of {line['judging']}; "
                       f"none has headroom: {line['none_has_headroom']}."
                       + (f" {line['reason'].strip()}" if line["reason"] else ""))
            out.append("")
            out.append(_table(["workload", "terms", "no headroom", "oracle worse", "has headroom", "available"],
                              [[r["workload_id"], r["n_terms"], r["n_no_headroom"], r["n_oracle_worse"],
                                r["has_headroom"], r["available"]] for r in line["rows"]]))
        elif t == "cap_band":
            out.append(_table(["table", "label", "unwanted rows' cap", "met", "judging", "verdict", "available",
                               "reason"],
                              [[r["table"], r["label"], r["unwanted_cap"], r["met"], r["judging"], r["verdict"],
                                r["available"], r["reason"]] for r in line["rows"]]))
            out.append("")
            out.append(_table(["table", "workload", "reference", "mean", "gap", "meets g", "all no headroom",
                               "available"],
                              [[r["table"], r["workload_id"], r["reference_score"], r["compared_mean"], r["gap"],
                                r["meets_g"], r["all_no_headroom"], r["available"]] for r in line["gaps"]]))
        elif t == "exclusion_accuracy":
            out.append(_table(["condition", "table", "axis", "statistic", "excluded (headline)", "included",
                               "n excluded", "n included"],
                              [[r["condition"], r["table"], r["axis"], r["statistic"], r["excluded"], r["included"],
                                r["n_excluded"], r["n_included"]] for r in line["rows"]]))
        elif t == "layer1_headline":
            out.append(_table(["condition", "table", "balanced accuracy", "CI", "n", "files", "seeds"],
                              [[r["condition"], r["table"], r["balanced_accuracy"],
                                f"[{r['ci_low']}, {r['ci_high']}]" if r["ci_low"] else "", r["n"], r["n_files"],
                                r["n_seeds"]] for r in line["rows"]]))
            for r in line["rows"]:
                if r["confusion"]:
                    out.append("")
                    out.append(f"Confusion, attribute, {r['condition']} ({r['table']}):")
                    out.append("")
                    out.append(_table(["seed", "truth", "predicted", "count"],
                                      [[c["seed"] or "(one)", c["truth"], c["predicted"], c["count"]]
                                       for c in r["confusion"]]))
        elif t == "random_beats_oracle":
            if line.get("reason"):
                out.append(line["reason"].strip())
                out.append("")
            out.append(_table(["workload", "flagged", "gap"],
                              [[r["workload_id"], r["flagged"], r["gap"]] for r in line["rows"]]))
        elif t == "note":
            out.append(f"**{line['workload_id']}** — {line['text'].strip()}")
        elif t == "variant_set":
            verdict = (f"verdict {line['verdict']}" if line["available"]
                       else "unavailable — the verdict is not read over this axis")
            out.append(f"**{line['name']}** ({line['axis']} = {line['value']}): {line['met']} of {line['judging']} met, "
                       f"{verdict} (primary {line['primary_met']} met)."
                       + (f" {line['reason'].strip()}" if line["reason"] else ""))
            out.append("")
            out += _failed_lines(line)
            out.append(_table(["workload", "variant", "gap", "meets g", "variant gap", "variant meets g",
                               "variant no headroom", "variant available"],
                              [[r["workload_id"], r["variant"], r["primary"]["gap"], r["primary"]["meets_g"],
                                r["variant_result"]["gap"], r["variant_result"]["meets_g"],
                                r["variant_result"]["all_no_headroom"], r["variant_result"]["available"]]
                               for r in line["rows"]]))
        elif t == "trace_replay":
            out.append(f"Agreement: {line['agreement'] if line['available'] else 'unavailable'} "
                       f"(tolerance {line['tolerance']})."
                       + (f" {line['reason'].strip()}" if line["reason"] else ""))
            out.append("")
            out += _failed_lines(line)
            out.append(_table(["workload", "replayed as", "gap", "replayed gap", "difference", "same side of g",
                               "within tolerance", "agrees", "available"],
                              [[r["workload_id"], r["variant"], r["gap"], r["replayed_gap"], r["difference"],
                                r["same_side_of_g"], r["within_tolerance"], r["agrees"], r["available"]]
                               for r in line["rows"]]))
        elif t == "bounding_pair":
            out.append(_table(["file", "gap", "meets g", "all no headroom", "available"],
                              [[x["workload_id"], x["gap"], x["meets_g"], x["all_no_headroom"], x["available"]]
                               for x in (line["a"], line["b"])]))
            out.append("")
            out.append(f"Difference (b − a): {line['difference'] if line['available'] else 'unavailable'}."
                       + (f" {line['reason'].strip()}" if line["reason"] else ""))
            if line["failed"]:
                out.append("")
                out += _failed_lines(line)[:-1]
        elif t == "input_wake_count" and line.get("conditions"):
            out.append(_table(["workload", "entity", "metric", "window"]
                              + [f"{c}: rows / censored" for c in line["conditions"]],
                              [[r["workload_id"], r["entity"], r["metric"],
                                f"[{r['window_start_us']}, {r['window_end_us']}]" if r["window_start_us"] else "(whole file)"]
                               + [f"{x['count']} / {x['censored']}" for x in r["by_condition"]]
                               for r in line["rows"]]))
        elif t == "input_wake_count":
            out.append(_table(["workload", "entity", "cause", "channel", "window", "wakes the P99 rests on"],
                              [[r["workload_id"], r["entity"], r["cause"], r["channel"],
                                f"[{r['window_start_us']}, {r['window_end_us']}]" if r["window_start_us"] else "(whole file)",
                                r["count"]] for r in line["rows"]]))
        elif t == "random_reading":
            out.append(f"`{line['compared']}` against `{line['reference']}` at N = {line['n_seeds']}, read by the second "
                       f"RQ0 gate's criterion: {line['met']} of {line['judging']} judging files meet g = {line['g']} "
                       f"(K = {line['k']}); "
                       + ("available." if line["available"] else "unavailable — failed non-exempt guards below.")
                       + " The verdict never reads this line."
                       + (f" {line['reason'].strip()}" if line["reason"] else ""))
            out.append("")
            out += _failed_lines(line)
            out.append(_table(["workload", "reference", "mean", "gap", "meets g", "all no headroom", "rows identical",
                               "beats reference", "available"],
                              [[r["workload_id"], r["reference_score"], r["compared_mean"], r["gap"], r["meets_g"],
                                r["all_no_headroom"], r["rows_identical"], r["compared_beats_reference"],
                                r["available"]] for r in line["rows"]]))
        elif t == "compared_beats_reference":
            if line.get("reason"):
                out.append(line["reason"].strip())
                out.append("")
            out.append(_table(["workload", f"{line['compared']} beats {line['reference']}", "gap", "available"],
                              [[r["workload_id"], r["flagged"], r["gap"], r["available"]] for r in line["rows"]]))
        elif t == "compared_against_fixed":
            out.append(f"`{line['compared']}` below fixed on {line['below_fixed']} judging files; worse than fixed on a "
                       f"term where the reference has no headroom on {line['below_fixed_without_headroom']}."
                       + (f" {line['reason'].strip()}" if line.get("reason") else ""))
            out.append("")
            out.append(_table(["workload", "compared", "fixed", "reference", "compared − fixed", "below fixed",
                               "terms worse than fixed", "terms", "reference improves", "available"],
                              [[r["workload_id"], r["compared_score"], r["fixed_score"], r["reference_score"],
                                r["difference"], r["compared_below_fixed"], r["terms_worse_than_fixed"], r["n_terms"],
                                r["reference_improves"], r["available"]] for r in line["rows"]]))
        elif t == "differing_rows_count":
            out.append(f"Judging files whose two rows differ: {line['differing']} of {line['judging']}; of those "
                       f"meeting g: {line['met_among_differing']}; K = {line['k']}."
                       + (f" Rows identical: {', '.join(line['identical'])}." if line["identical"] else "")
                       + (f" {line['reason'].strip()}" if line.get("reason") else ""))
        elif t == "attribute_flip_check":
            out.append(f"`{line['condition']}`: {line['queries']} graded queries, {line['mode_correct']} mode-correct, "
                       f"{line['attribute_incorrect']} attribute-incorrect — the check "
                       f"{'holds' if line['holds'] else 'does not hold'}.")
        elif t == "first_segment_rows":
            if line.get("reason"):
                out.append(line["reason"].strip())
                out.append("")
            out.append(_table(["workload", "first segment", "mode", "background wanted",
                               "the mode's two rows one configuration"],
                              [[r["workload_id"], f"[{r['t_start']}, {r['t_end']}]", r["mode"], r["background_wanted"],
                                r["same_configuration"]] for r in line["rows"]]))
        elif t == "longest_wait":
            left_out = ", ".join(line["reopen_excluded_boot_defaults"]) or "none"
            out.append(f"Longest wait in any run: {line['longest_us']} µs against the {line['threshold_us']} µs floor; "
                       f"any run past the {line['reopen_us']} µs reopen point: {line['any_past_reopen']}; "
                       f"reopens the executor-net question (a judging file's run past it, boot defaults left out: "
                       f"{left_out}): {line['reopens']}.")
            out.append("")
            out.append(_table(["run", "task", "longest wait (µs)", "margin (µs)", "past reopen", "reopens"],
                              [[_ident(r), r["entity"], r["longest_wait_us"], r["margin_us"], r["past_reopen"],
                                r["reopens"]] for r in line["rows"]]))
        elif t == "flip_cost":
            out.append(f"Configuration changes over the listed files' recognizing runs: {line['changes_total']}, "
                       f"of which {line['wrong_total']} on a query graded config-incorrect.")
            out.append("")
            out.append(_table(["run", "changes", "wrong changes", "wrong-switch excess into MLFQ (µs)", "score"],
                              [[_ident(r), r["changes"], r["wrong_changes"], r["wrong_switch_excess_us"], r["score"]]
                               for r in line["rows"]]))
        out.append("")
    fails = [r for r in report["guards"] if r["result"] == "fail"]
    out += ["## Guards", "",
            f"{sum(1 for r in report['guards'] if r['result'] == 'pass')} pass, {len(fails)} fail, "
            f"{sum(1 for r in report['guards'] if r['result'] == 'not_applicable')} not applicable.", ""]
    if fails:
        out.append(_table(["run", "guard", "value", "threshold", "reason", "exempt", "invalidating"],
                          [[_ident(r), r["guard"], r["value"], r["threshold"], r["reason"],
                            (r["exemption_reason"] if r["exempt"] else "no"), r["invalidating"]] for r in fails]))
        out.append("")
    out += ["## Provenance breakdown", "",
            _table(["run", "unmodified", "clamped", "held", "fallback", "fallback share"],
                   [[_ident(r), r["time_share_unmodified"], r["time_share_clamped"], r["time_share_held"],
                     r["time_share_fallback"], r["fallback_share"]] for r in report["provenance"]]), "",
            "## Scores", "",
            _table(["run", "scored against", "score", "weight sum", "terms", "no headroom", "censored"],
                   [[f"{r['workload_id']} · {r['condition']}" + (f" · {r['seed']}" if r["seed"] else ""),
                     r["boot_default"] or "(primary)", r["score"], r["weight_sum"], r["n_terms"],
                     r["n_no_headroom"], r["n_censored"]] for r in report["scores"]]), ""]
    return "\n".join(out)


__all__ = ["CONDITIONS", "CRITERIA", "DRAWING", "EXPERIMENTS", "GateError", "LINES", "REPORT_SCHEMA", "SPEC_SCHEMA",
           "at_first_pin", "evaluate", "flipped_row_pairs", "label_pair_rows", "line_axis", "lint_spec", "load_spec",
           "not_run_line",
           "pair_rows", "render", "scored_segment", "table_label", "validate_report", "write_report"]
