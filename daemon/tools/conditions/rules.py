"""The combined rule and the whole-app focus rule, as `docs/daemon/combined-rule.md` fixes them.

A process's value is decided from its own line, its ancestors and the focus, the first clause that
applies deciding (§2 there): the exception, the origin clause, the name clause, the focus clause,
and the default. Section numbers below are that document's.
"""

import fnmatch
import pathlib

import yaml

from .table import DaemonError, Process, Table

NAMES_FILE = pathlib.Path(__file__).resolve().parents[2] / "rules" / "names.yaml"

# §7: the values a knob takes. A number is a nice value under the normal policy; `idle` is SCHED_IDLE.
FRONT = (0, -5, -10, -15, -20)
RAISED = (0, -5, -10, -15, -20)
LOWERED = (0, 5, 10, 15, 19, "idle")
FOCUS_RULE_FRONT = (-5, -10, -15, -20)          # §9

SHELLS = ("bash", "sh", "dash", "zsh", "fish", "ksh", "tcsh", "csh")   # §4
COMM_LEN = 15                                   # the kernel cuts a process's name at 15


def words(cmdline) -> list[str]:
    return cmdline.split()


def basename_of_first_word(cmdline) -> str:
    w = words(cmdline)
    return w[0].rsplit("/", 1)[-1] if w else ""


def matches(entry, p: Process, wildcard=False) -> bool:
    """§5, "How a name is matched": the entry whole against the basename of the first word of
    `cmdline`; failing that, its first 15 characters against `name`. A wildcard applies to both."""
    base = basename_of_first_word(p.cmdline)
    if wildcard:
        return fnmatch.fnmatchcase(base, entry) or fnmatch.fnmatchcase(p.name, entry)
    return base == entry or p.name == entry[:COMM_LEN]


def is_interactive_shell(p: Process) -> bool:
    """§4: a shell's name, and a command line that after the first word has no `-c` and no word that
    is not an option or an option's argument, or has `-i`."""
    if p.name not in SHELLS:
        return False
    rest = words(p.cmdline)[1:]
    if "-i" in rest:
        return True
    if "-c" in rest:
        return False
    i = 0
    while i < len(rest):
        w = rest[i]
        if not w.startswith(("-", "+")):
            return False                         # a word that is not an option
        if w in ("--init-file", "--rcfile"):
            i += 1                               # the word after is its argument
        elif w in ("-o", "+o", "-O", "+O") and i + 1 < len(rest) and not rest[i + 1].startswith(("-", "+")):
            i += 1
        i += 1
    return True


def is_users_service_manager(p: Process) -> bool:
    """§4: a process whose name is `systemd` and whose command line carries `--user`."""
    return p.name == "systemd" and "--user" in words(p.cmdline)


class NameList:
    """The name clause's list (§5), read from `daemon/rules/names.yaml`."""

    def __init__(self, path=NAMES_FILE):
        with open(path, encoding="utf-8") as f:
            doc = yaml.safe_load(f)
        self.base = doc["base"]
        self.added = doc["added"]

    def desktop_environment(self, p: Process) -> bool:
        return any(matches(n, p) for n in self.base["desktop-environment"]["names"])

    def decide(self, p: Process, table: Table):
        """(what the entry gives, the entry) for the first process line, or None. An entry with
        words is looked up before an entry of the name alone. Where entries that give different
        things apply to one process the document does not say which stands, and the run is refused."""
        tail = words(p.cmdline)[1:]
        for e in self.added:
            if e.get("words") and matches(e["name"], p) and all(w in tail for w in e["words"]):
                return e["gives"], f"added:{e['name']} {' '.join(e['words'])}"
        found = []
        for e in self.added:
            if not e.get("words") and matches(e["name"], p):
                found.append((e["gives"], f"added:{e['name']}"))
        parent = table.processes[p.ppid] if p.ppid is not None else None
        ancestors = table.ancestors(p.pid)
        for profile, spec in self.base.items():
            if any(matches(n, p) for n in spec.get("names", [])) \
                    or any(matches(w, p, wildcard=True) for w in spec.get("wildcards", [])):
                found.append((spec["gives"], profile))
            elif parent is not None and any(matches(n, parent) for n in spec.get("parents", [])):
                found.append((spec["gives"], f"{profile}:parent"))
            elif any(matches(n, a) for n in spec.get("ancestors", []) for a in ancestors):
                found.append((spec["gives"], f"{profile}:ancestor"))
        if not found:
            return None
        if len({gives for gives, _ in found}) > 1:
            raise DaemonError(f"pid {p.pid} ({p.name}): entries of the name list that give different things apply "
                              f"({', '.join(sorted(entry for _, entry in found))}); "
                              "docs/daemon/combined-rule.md does not say which stands")
        return found[0]


def knob_target(value) -> dict:
    """§7: a number is a nice value under the normal policy; `idle` is the idle policy."""
    return {"policy": "idle"} if value == "idle" else {"nice": value, "policy": "normal"}


DEFAULT = {"nice": 0, "policy": "normal"}        # §2, clause 5


def focused_application(table: Table, names: NameList, focus) -> set[int]:
    """§6: the process the snapshot's `focus` names and its descendants. A focus on a process the
    `desktop-environment` profile matches names no application (§12, 2026-12-20)."""
    if focus is None or names.desktop_environment(table.processes[focus]):
        return set()
    return {focus, *table.below(focus)}


def combined_rule(table: Table, names: NameList, listed, focus, front, raised, lowered) -> dict:
    """{pid: {the fields to hold, "clause": which clause decided}} for every listed process the rule
    touches. A process the rule does not touch — the exception (§3), an exception of the name list —
    is not in the answer."""
    knobs = {"F": front, "R": raised, "L": lowered}
    app = focused_application(table, names, focus)
    out = {}
    for pid in listed:
        p = table.processes[pid]
        if table.sets_its_own(pid):                                    # 1, the exception
            continue
        ancestors = table.ancestors(pid)
        if any(is_interactive_shell(a) for a in ancestors):            # 2, the origin clause: raised
            out[pid] = {**knob_target(raised), "clause": "origin:interactive-shell"}
            continue
        if p.ppid is not None and not is_users_service_manager(p) \
                and not any(is_users_service_manager(a) for a in ancestors):   # lowered
            out[pid] = {**knob_target(lowered), "clause": "origin:system-service"}
            continue
        named = names.decide(p, table)                                 # 3, the name clause
        if named is not None:
            gives, entry = named
            if gives != "untouched":
                out[pid] = {**knob_target(knobs[gives]), "clause": f"name:{entry}"}
            continue
        if pid in app:                                                 # 4, the focus clause
            out[pid] = {**knob_target(front), "clause": "focus"}
            continue
        out[pid] = {**DEFAULT, "clause": "none"}                       # 5
    return out


def focus_rule(table: Table, names: NameList, listed, focus, front) -> dict:
    """§9: the focus clause alone. A process the exception covers is not touched."""
    app = focused_application(table, names, focus)
    out = {}
    for pid in listed:
        if table.sets_its_own(pid):
            continue
        out[pid] = {**knob_target(front), "clause": "focus"} if pid in app else {**DEFAULT, "clause": "none"}
    return out
