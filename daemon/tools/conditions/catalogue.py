"""The CachyOS catalogue condition: what ananicy-cpp does with the shipped rule catalogue.

Read at ananicy-cpp `v1.2.0` (commit `cf5ac2eb`) and the catalogue github.com/CachyOS/ananicy-rules
at `03ef03fb` (`docs/references.md`, `ananicy`, `ananicy-rules`). What is followed, and where:

- a line is cut from its first `{` to its last `}` and parsed; a line that is empty or starts with
  `#` is skipped (`src/rules.cpp`, the rule loader);
- a rule with a `name` is a program rule, a later one of the same name standing in place of an
  earlier; a line with a `type` and no `name` is a type (`src/rules.cpp`);
- a rule is looked up by the basename of the process's first command-line argument, whole and as
  written (`get_command_from_pid`, `src/platform/linux/process.cpp`);
- a rule's own fields stand over its type's (`Rules::get_rule`, `src/rules.cpp`);
- a process no rule matches is not touched, and a matched one is written without its present
  values being read (`src/worker.cpp`);
- a rule is applied when the process starts.

Of a rule's fields the schedule carries two: `nice`, and `sched` where it is `idle` or `normal`.
"""

import json
import pathlib

from .table import DaemonError, Process

SCHED_TO_POLICY = {"idle": "idle", "normal": "normal", "other": "normal"}


class Catalogue:
    def __init__(self, directory):
        root = pathlib.Path(directory)
        if not root.is_dir():
            raise DaemonError(f"the catalogue directory {directory} does not exist")
        self.types: dict[str, dict] = {}
        self.rules: dict[str, dict] = {}
        self._seen: dict[str, list[dict]] = {}
        # ananicy-cpp walks the directory in the file system's order, which no source fixes; the
        # walk here is sorted, and a name whose rules differ is refused where it matches (below)
        for path in sorted(p for p in root.rglob("*") if p.is_file() and p.suffix in (".types", ".rules")):
            with open(path, encoding="utf-8", errors="replace") as f:
                for line in f:
                    self._load(line.rstrip("\n"))
        if not self.rules:
            raise DaemonError(f"the catalogue directory {directory} holds no rule")

    def _load(self, line):
        if not line.strip(" \t\r") or line.lstrip(" \t\r").startswith("#"):
            return
        first, last = line.find("{"), line.rfind("}")
        if first < 0 or last < 0:
            return
        try:
            rule = json.loads(line[first:last + 1])
        except json.JSONDecodeError:
            return
        if not isinstance(rule, dict):
            return
        if isinstance(rule.get("name"), str):
            self.rules[rule["name"]] = rule
            self._seen.setdefault(rule["name"], []).append(rule)
        elif isinstance(rule.get("type"), str):
            self.types[rule["type"]] = rule

    def _resolved(self, rule) -> dict:
        return {**self.types.get(rule.get("type"), {}), **rule}

    def rule_for(self, p: Process):
        """The rule ananicy-cpp finds for the process, its type's fields under its own; or None."""
        argv0 = p.cmdline.split()[0] if p.cmdline.split() else ""
        name = argv0.rsplit("/", 1)[-1]
        if name not in self.rules:
            return None
        outcomes = {(r.get("nice"), r.get("sched")) for r in map(self._resolved, self._seen[name])}
        if len(outcomes) > 1:
            raise DaemonError(f"pid {p.pid}: the catalogue holds rules for {name!r} that give different values, and "
                              "which one ananicy-cpp keeps depends on the order it reads the files in")
        return self._resolved(self.rules[name])

    def decide(self, p: Process):
        """{the fields the rule writes, "clause": the rule} for a process a rule matches, else None."""
        rule = self.rule_for(p)
        if rule is None:
            return None
        out = {}
        if "nice" in rule:
            if not isinstance(rule["nice"], int) or isinstance(rule["nice"], bool):
                raise DaemonError(f"the catalogue's rule for {rule['name']!r} carries a nice that is not an integer")
            out["nice"] = min(max(rule["nice"], -20), 19)
        if "sched" in rule:
            if rule["sched"] not in SCHED_TO_POLICY:
                raise DaemonError(f"the catalogue's rule for {rule['name']!r} sets the policy {rule['sched']!r}, "
                                  "which the schedule does not carry")
            out["policy"] = SCHED_TO_POLICY[rule["sched"]]
        if not out:
            return None
        out["clause"] = f"{rule['name']}:{rule.get('type', 'no type')}"
        return out
