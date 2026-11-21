"""The diff check (12.3 decision 4): a spec at its final pin against its first pin.

The second RQ0 gate spec's first pin is the commit on `main` that adds it, complete but for its driver table, which
it pins by path alone (decision 2). Its final pin may touch four things only (decision 3):

1. the calibrated table's SHA-256 — `pins.driver_table` gains its `sha256`, its path unchanged;
2. a program's version string, where a defect fix moved it — `pins.simulator`, `pins.daemon`;
3. a guard exemption that guard evidence forces, with its reason — entries appended to `guard_exemptions`, the
   first pin's entries unchanged; the C2 pair guard's conditional exemption (decision 18) is entered the same way,
   from the frozen table's bytes alone;
4. reporting lines shed for cost (decision 5) — a sheddable line gaining `not_run` with its cost evidence, its
   variant files leaving `files.variants`, the boot-default sweep's points leaving `boot_defaults.alternatives`.

`compare` reads both versions and classifies every difference: in the list, with its item, or outside it. The
comments are compared as text, every full-line comment and every comment after a value: a changed comment is
outside the list. A deviation (decision 6) is a change outside the list, and the check reports it so.

`c2_pair_exemptions` reads, from the pinned table's bytes and the compiled files' ground truth, the C2 pairs whose
two rows compose byte-identical default configurations — the pairs decision 18 exempts — and the check reports an
entered exemption the table does not call for, or one it calls for that is not entered.
"""

import pathlib
import subprocess

import yaml

from . import drivertable, evaluator

ITEMS = {1: "the calibrated table's SHA-256", 2: "a program's version string",
         3: "a guard exemption, with its reason (the C2 pair guard's from the table's bytes, decision 18)",
         4: "reporting lines shed for cost"}


def first_pin_commit(spec_path, repo):
    """The commit that added the spec, the earliest when it was added more than once."""
    rel = pathlib.Path(spec_path).resolve().relative_to(pathlib.Path(repo).resolve())
    out = subprocess.run(["git", "-C", str(repo), "log", "--diff-filter=A", "--format=%H", "--", str(rel)],
                         check=True, capture_output=True, text=True).stdout.split()
    if not out:
        raise ValueError(f"{rel}: no commit adds it")
    return out[-1]


def text_at(rev, spec_path, repo):
    rel = pathlib.Path(spec_path).resolve().relative_to(pathlib.Path(repo).resolve())
    return subprocess.run(["git", "-C", str(repo), "show", f"{rev}:{rel.as_posix()}"],
                          check=True, capture_output=True, text=True).stdout


def comments(text):
    """Every comment in a YAML text, in order: full-line comments and the comment after a value, a block scalar's
    content skipped. A `#` inside a quoted or flow value is not read as a comment unless it follows a space."""
    out, block = [], None
    for raw in text.splitlines():
        stripped = raw.lstrip()
        indent = len(raw) - len(stripped)
        if block is not None:
            if not stripped or indent > block:
                continue
            block = None
        if stripped.startswith("#"):
            out.append(stripped)
            continue
        code, comment = _split_comment(raw)
        if comment:
            out.append(comment)
        if code.rstrip().endswith((">", "|", ">-", "|-", ">+", "|+")):
            block = indent
    return out


def _split_comment(line):
    quote = None
    for i, ch in enumerate(line):
        if quote:
            if ch == quote:
                quote = None
        elif ch in "'\"":
            quote = ch
        elif ch == "#" and i > 0 and line[i - 1] in " \t":
            return line[:i], line[i:].strip()
    return line, ""


def _shed(lines):
    return [l for l in lines if l.get("not_run")]


def compare(first, final, first_text, final_text):
    """Every difference between the first pin's spec and the final one: (where, item or None, what)."""
    out = []
    keys = sorted(set(first) | set(final))
    for k in keys:
        if k in ("pins", "guard_exemptions", "reporting_lines", "files", "boot_defaults"):
            continue
        if first.get(k) != final.get(k):
            out.append((k, None, "changed"))
    # pins
    p0, p1 = first.get("pins") or {}, final.get("pins") or {}
    for k in sorted(set(p0) | set(p1)):
        a, b = p0.get(k), p1.get(k)
        if a == b:
            continue
        if k == "driver_table" and isinstance(a, dict) and isinstance(b, dict) and set(a) == {"path"} \
                and set(b) == {"path", "sha256"} and a["path"] == b["path"]:
            out.append(("pins/driver_table", 1, f"sha256 {b['sha256']}"))
        elif k in ("simulator", "daemon") and isinstance(a, dict) and isinstance(b, dict) and set(a) == set(b) \
                == {"version"}:
            out.append((f"pins/{k}", 2, f"{a['version']} → {b['version']}"))
        else:
            out.append((f"pins/{k}", None, "changed"))
    # guard exemptions: the first pin's kept, in order; entries appended with a reason
    e0, e1 = first.get("guard_exemptions") or [], final.get("guard_exemptions") or []
    if e1[:len(e0)] != e0:
        out.append(("guard_exemptions", None, "an entry of the first pin changed or removed"))
    for ex in e1[len(e0):] if e1[:len(e0)] == e0 else []:
        where = f"guard_exemptions/+{ex.get('guard')} on {ex.get('workload')}"
        out.append((where, 3 if ex.get("reason") else None, "added" if ex.get("reason") else "added with no reason"))
    # reporting lines: the same lines in order; a sheddable one may gain not_run alone
    l0, l1 = first.get("reporting_lines") or [], final.get("reporting_lines") or []
    if len(l0) != len(l1):
        out.append(("reporting_lines", None, f"{len(l0)} lines → {len(l1)}"))
    for i, (a, b) in enumerate(zip(l0, l1)):
        if a == b:
            continue
        rest = {k: v for k, v in b.items() if k != "not_run"}
        if rest == a and "not_run" not in a and b.get("not_run") and evaluator.line_axis(a) is not None:
            out.append((f"reporting_lines/{i}", 4, f"{a['type']} {a.get('name', '')} not run".replace("  ", " ")))
        else:
            out.append((f"reporting_lines/{i}", None, "changed"))
    shed = _shed(l1)
    # files: judging and reporting unchanged; the variants of the shed lines removed, nothing else
    f0, f1 = first.get("files") or {}, final.get("files") or {}
    for k in sorted(set(f0) | set(f1)):
        if k == "variants":
            gone = {v for l in shed if l["type"] != "sensitivity" for v in (l.get("files") or {}).values()}
            expect = [v for v in f0.get(k) or [] if v not in gone]
            if f1.get(k) == f0.get(k):
                continue
            out.append(("files/variants", 4 if (f1.get(k) or []) == expect else None,
                        f"{len(f0.get(k) or []) - len(f1.get(k) or [])} variant files removed"))
        elif f0.get(k) != f1.get(k):
            out.append((f"files/{k}", None, "changed"))
    # boot defaults: the primary unchanged; the shed sweep's points removed, nothing else
    b0, b1 = first.get("boot_defaults") or {}, final.get("boot_defaults") or {}
    if b0.get("primary") != b1.get("primary") or set(b0) != set(b1):
        out.append(("boot_defaults", None, "changed"))
    elif b0.get("alternatives") != b1.get("alternatives"):
        gone = {s for l in shed if l["type"] == "sensitivity" for s in l.get("boot_defaults") or []}
        expect = [s for s in b0.get("alternatives") or [] if s not in gone]
        out.append(("boot_defaults/alternatives", 4 if b1.get("alternatives") == expect else None,
                    f"{len(b0.get('alternatives') or []) - len(b1.get('alternatives') or [])} removed"))
    # comments, as text
    c0, c1 = comments(first_text), comments(final_text)
    if c0 != c1:
        changed = sum(1 for a, b in zip(c0, c1) if a != b) + abs(len(c0) - len(c1))
        out.append(("comments", None, f"{changed} comment(s) changed"))
    return out


def c2_pair_exemptions(spec, root):
    """Decision 18, from the pinned table's bytes: {(a, b): identical} for every C2 pair of the pinned guard spec,
    identical when the two rows the pair exercises compose byte-identical default configurations."""
    root = pathlib.Path(root)
    table = drivertable.read_driver_table(root / spec["pins"]["driver_table"]["path"])
    pairs = (yaml.safe_load((root / spec["pins"]["guard_spec"]["path"]).read_text()) or {}).get("pairs") or []
    out = {}
    for p in pairs:
        ra, rb = evaluator.pair_rows(evaluator._compiled(spec, root, p["a"]), evaluator._compiled(spec, root, p["b"]))
        out[(p["a"], p["b"])] = (drivertable.compose_row(table.rows[ra]) == drivertable.compose_row(table.rows[rb]))
    return out


def c2_pair_findings(first, final, root):
    """The C2 pair exemptions the final pin entered against those the table's bytes call for: one string per
    mismatch, empty when they agree. An exemption here is one appended at the final pin on the `c2_pair` guard,
    its conditions `oracle` alone."""
    e0 = first.get("guard_exemptions") or []
    added = [ex for ex in (final.get("guard_exemptions") or [])[len(e0):]
             if ex.get("guard") == "c2_pair" and ex.get("conditions") == ["oracle"] and not ex.get("tables")]
    entered = {ex["workload"] for ex in added}
    found = []
    for (a, b), identical in sorted(c2_pair_exemptions(final, root).items()):
        want = {a, b} if identical else set()
        for wid in sorted(want - entered):
            found.append(f"{a}/{b}: the two rows compose one configuration; no exemption entered on {wid}")
        for wid in sorted(({a, b} & entered) - want):
            found.append(f"{a}/{b}: the two rows compose different configurations; an exemption entered on {wid}")
    return found


__all__ = ["ITEMS", "c2_pair_exemptions", "c2_pair_findings", "comments", "compare", "first_pin_commit", "text_at"]
