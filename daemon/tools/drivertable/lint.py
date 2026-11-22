"""Driver table lint — structure and legality of one table file.

Everything JSON Schema can say lives in driver-table.schema.json; this module
adds the cross-checks it cannot: the 32-row key space, default ∈ entries,
role-specific entry counts, LOTTERY's batch_share ≤ cap, the byte-identical
wanted-pair check — which a calibrated table's pair passes only when both rows
carry the identical-pair statement with the same case, the statement allowed on
a calibrated table alone and on no row whose pair is not identical (12.4
decisions 18 and 19) — and `sources`: every id resolves to a heading in
docs/references.md, and the prior table carries a non-empty list on every row
and every `basis: theory` entry (a judgement rests on a reference).
"""

import json
import pathlib
import re

import jsonschema
import yaml

from .config_schema import ALGORITHMS, CAP_RANGE, MODES

REFERENCES = pathlib.Path(__file__).resolve().parents[3] / "docs" / "references.md"
_HEADING = re.compile(r"^### `([^`]+)`\s*$", re.M)


def reference_ids(path=REFERENCES):
    """The ids docs/references.md defines, one per `### \`id\`` heading."""
    try:
        return set(_HEADING.findall(pathlib.Path(path).read_text(encoding="utf-8")))
    except OSError:
        return set()


def load_schema(path):
    return json.loads(pathlib.Path(path).read_text())


def _key(row):
    return f"({row.get('mode')}, background_wanted={str(row.get('background_wanted')).lower()})"


def compose(row, algorithm):
    """The configuration a condition receives from this row for `algorithm`:
    the envelope the simulator sees. Canonical bytes, for the pair check."""
    entry = row["entries"][algorithm]
    config = {"algorithm": algorithm, "params": entry["params"],
              "batch_bandwidth_cap": row["batch_bandwidth_cap"]}
    return json.dumps(config, sort_keys=True, separators=(",", ":"))


def lint_table(path, schema_path, references_path=REFERENCES):
    """Returns a list of error strings; empty means the table is legal."""
    path = pathlib.Path(path)
    known = reference_ids(references_path)
    try:
        table = yaml.safe_load(path.read_text())
    except yaml.YAMLError as err:
        return [f"{path.name}: YAML error: {err}"]

    schema = load_schema(schema_path)
    validator = jsonschema.Draft202012Validator(schema)
    errors = []
    for err in sorted(validator.iter_errors(table), key=lambda e: [str(p) for p in e.absolute_path]):
        errors.append(f"{path.name}: {_describe_path(table, err.absolute_path)}{_phrase(err)}")
    if errors:
        return errors   # structural problems first; the cross-checks assume shape

    role = table["role"]
    rows = table["rows"]

    # --- key space: every (mode, background_wanted) exactly once
    seen = {}
    for row in rows:
        key = (row["mode"], row["background_wanted"])
        if key in seen:
            errors.append(f"{path.name}: duplicate row {_key(row)}")
        seen[key] = row
    for mode in MODES:
        for wanted in (True, False):
            if (mode, wanted) not in seen:
                errors.append(f"{path.name}: row ({mode}, background_wanted="
                              f"{str(wanted).lower()}) missing")

    # --- per-row legality
    for row in rows:
        k = _key(row)
        entries = row["entries"]
        if row["default"] not in entries:
            errors.append(f"{path.name}: row {k}: default {row['default']!r} has no entry")
        cap = row["batch_bandwidth_cap"]
        if cap is not None and not CAP_RANGE[0] <= cap <= CAP_RANGE[1]:
            errors.append(f"{path.name}: row {k}: batch_bandwidth_cap {cap} outside "
                          f"[{CAP_RANGE[0]}, {CAP_RANGE[1]}]")
        if "identical_pair" in row and role != "calibrated":
            errors.append(f"{path.name}: row {k}: identical_pair is allowed on a calibrated table only")
        if role == "prior" and len(entries) != 1:
            errors.append(f"{path.name}: prior table: row {k} must carry exactly one entry "
                          f"(has {len(entries)})")
        if role == "calibrated":
            for alg in ALGORITHMS:
                if alg not in entries:
                    errors.append(f"{path.name}: calibrated table: row {k} missing entry for {alg}")
        for src in row.get("sources", []):
            if src not in known:
                errors.append(f"{path.name}: row {k}: sources: {src!r} is not a heading in "
                              f"docs/references.md")
        if role == "prior" and not row.get("sources"):
            errors.append(f"{path.name}: prior table: row {k}: sources required (the row's "
                          f"judgement rests on a docs/references.md id)")
        for alg, entry in entries.items():
            if entry.get("basis") != "schema-default" and not entry.get("justification"):
                errors.append(f"{path.name}: row {k}: entry {alg}: justification required "
                              f"unless basis is schema-default")
            for src in entry.get("sources", []):
                if src not in known:
                    errors.append(f"{path.name}: row {k}: entry {alg}: sources: {src!r} is not "
                                  f"a heading in docs/references.md")
            if role == "prior" and entry.get("basis") == "theory" and not entry.get("sources"):
                errors.append(f"{path.name}: prior table: row {k}: entry {alg}: sources required "
                              f"on a theory entry")
            if alg == "LOTTERY" and cap is not None:
                share = entry["params"].get("batch_share")
                if isinstance(share, (int, float)) and share > cap:
                    errors.append(f"{path.name}: row {k}: LOTTERY batch_share {share} "
                                  f"exceeds batch_bandwidth_cap {cap}")

    # --- a derived table (variant_of): its base must sit beside it; the pair check below is what it varies
    base = table.get("variant_of")
    if base is not None:
        if not (path.parent / base).is_file():
            errors.append(f"{path.name}: variant_of {base!r} is not a file beside it")
        return errors

    # --- byte-identical wanted pairs on the default configuration
    for mode in MODES:
        a, b = seen.get((mode, True)), seen.get((mode, False))
        if a is None or b is None:
            continue
        if a["default"] in a["entries"] and b["default"] in b["entries"]:
            identical = compose(a, a["default"]) == compose(b, b["default"])
            stated = a.get("identical_pair"), b.get("identical_pair")
            if identical:
                if role == "calibrated" and stated[0] is not None and stated[0] == stated[1]:
                    continue
                if role == "calibrated" and stated != (None, None):
                    errors.append(f"{path.name}: {mode}: wanted=true and wanted=false default "
                                  f"configurations are byte-identical and the two rows' identical_pair "
                                  f"differ ({stated[0]!r}, {stated[1]!r})")
                else:
                    errors.append(f"{path.name}: {mode}: wanted=true and wanted=false default "
                                  f"configurations are byte-identical")
            else:
                for r in (a, b):
                    if "identical_pair" in r:
                        errors.append(f"{path.name}: row {_key(r)}: identical_pair, but its pair's default "
                                      f"configurations are not byte-identical")
    return errors


def _phrase(err):
    """One phrasing for schema violations, independent of the jsonschema version."""
    leaf = err.absolute_path[-1] if len(err.absolute_path) else None
    sub = err.schema if isinstance(err.schema, dict) else {}
    if err.validator == "enum":
        return f"{leaf} {err.instance!r} not one of {sub.get('enum')}"
    if err.validator == "required":
        missing = [k for k in sub.get("required", []) if k not in err.instance]
        return "missing " + ", ".join(repr(m) for m in missing)
    if err.validator == "additionalProperties":
        extra = [k for k in err.instance if k not in sub.get("properties", {})]
        return "unexpected " + ", ".join(repr(x) for x in extra)
    if err.validator in ("minimum", "maximum"):
        return f"{leaf} {err.instance} outside [{sub.get('minimum')}, {sub.get('maximum')}]"
    if err.validator == "type":
        kinds = sub.get("type"); kinds = kinds if isinstance(kinds, list) else [kinds]
        names = {"integer": "an integer", "number": "a number", "null": "null",
                 "string": "a string", "boolean": "a boolean", "object": "an object",
                 "array": "a list"}
        return f"{leaf} must be " + " or ".join(names.get(k, k) for k in kinds)
    if err.validator == "minLength":
        return f"{leaf} must not be empty"
    if err.validator == "minProperties":
        return f"{leaf} needs at least one entry"
    return err.message


def _describe_path(table, abs_path):
    """'row (mode, background_wanted=…): ' prefix when the error sits inside a row."""
    parts = list(abs_path)
    if len(parts) >= 2 and parts[0] == "rows" and isinstance(parts[1], int):
        try:
            row = table["rows"][parts[1]]
            rest = "/".join(str(p) for p in parts[2:])
            return f"row {_key(row)}: {rest + ': ' if rest else ''}"
        except (KeyError, IndexError, TypeError):
            pass
    return ("/".join(str(p) for p in parts) + ": ") if parts else ""


__all__ = ["lint_table", "load_schema", "compose", "reference_ids"]
