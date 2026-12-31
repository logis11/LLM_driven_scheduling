"""The two LLM conditions: what the LLM is sent, the form of its answer, the check on an answer, and
the store that keeps every answer with the time it took.

`_dev/docs/spec/jioh/task-14.10-the-daemon.md` settles what is here: an answer names only the
processes it moves (decision 2); the nice-value condition writes nice values and the two-answer
condition policies (decision 3); the LLM is told how the machine divides the CPU and what the aim
is, and not how a waited-for job is told from one that can be put off (decision 8); the snapshot is
written as an indented tree (decision 10); an answer with a fault is repaired in its range alone
(decision 11).

THE WORDING BELOW WAS FIXED ON 2026-12-29, before any condition was run on the dataset (decision 9),
and is not changed: `SYSTEM_PROMPT`, `RESPONSE_SCHEMA` and what `render` writes. A change to any of
them changes every answer's key. What it was tried on, and how a fault found later is entered:
`docs/daemon/llm-conditions.md` §8 and §9.
"""

import hashlib
import json
import os
import time

from .table import NICE_RANGE, DaemonError

_SHOWN = """You are shown every process running now, as a tree: one line per process, `pid name [command line]`, \
a child indented under its parent. `(nice N)` or `(policy idle)` at the end of a line is a value the program set \
on itself. The last line names the process whose window holds the user's focus, or none."""

_AIM = """The aim: what the user is waiting for is not held up, and what nobody is waiting for gives way. \
Delaying a process now harms the user when they are using it or waiting for its result; a user can be waiting \
for a result while they attend to something else. It harms nobody when nobody is waiting for it."""

SYSTEM_PROMPT = {
    "llm_nice": f"""You set the priorities of the processes of a personal Linux computer with one CPU. Every \
process has a nice value, an integer from -20, the most favoured, to 19, the least, and 0 is the default. When \
several processes want the CPU at once, each receives CPU time by its nice value, about 1.25 times more for each \
step lower. A process that is not asking for the CPU loses nothing to the others: nice values matter only when \
processes compete.

{_SHOWN}

{_AIM}

Answer with a one-sentence reading of what the machine is being used for, and then the processes you move away \
from the default, each with its nice value. A process you do not name stays at its default. Name a process by a \
pid of the list.""",
    "llm_two_answers": f"""You decide which processes of a personal Linux computer with one CPU can give way. A \
process that gives way runs when the others leave the CPU free, and is set aside as soon as another wants it; \
the rest share the CPU as Linux shares it by default. A process that is not asking for the CPU loses nothing to \
the others: giving way matters only when processes compete.

{_SHOWN}

{_AIM}

Answer with a one-sentence reading of what the machine is being used for, and then the pids of the processes \
that can give way now. A process you do not name does not give way. Name a process by a pid of the list.""",
}

RESPONSE_SCHEMA = {
    "llm_nice": {
        "type": "object",
        "properties": {
            "reading": {"type": "string"},
            "nice": {"type": "array", "items": {
                "type": "object",
                "properties": {"pid": {"type": "integer"}, "nice": {"type": "integer"}},
                "required": ["pid", "nice"], "additionalProperties": False}},
        },
        "required": ["reading", "nice"], "additionalProperties": False,
    },
    "llm_two_answers": {
        "type": "object",
        "properties": {
            "reading": {"type": "string"},
            "can_give_way": {"type": "array", "items": {"type": "integer"}},
        },
        "required": ["reading", "can_give_way"], "additionalProperties": False,
    },
}


def render(snapshot) -> str:
    """The snapshot as the LLM is sent it: an indented tree, a child under its parent, by `pid`. A
    process whose parent is not in the snapshot stands at the left."""
    lines = {p["pid"]: p for p in snapshot["processes"]}
    children = {pid: [] for pid in lines}
    top = []
    for pid in sorted(lines):
        ppid = lines[pid]["ppid"]
        (children[ppid] if ppid in lines else top).append(pid)
    out = []

    def walk(pid, depth):
        p = lines[pid]
        own = [f"nice {p['nice']}"] if "nice" in p else []
        own += [f"policy {p['policy']}"] if "policy" in p else []
        out.append("  " * depth + f"{pid} {p['name']} [{p['cmdline']}]" + (f" ({', '.join(own)})" if own else ""))
        for child in children[pid]:
            walk(child, depth + 1)

    for pid in top:
        walk(pid, 0)
    focus = snapshot.get("focus")
    held = f"{focus} {lines[focus]['name']}" if focus in lines else "none"
    return "Process tree:\n" + "\n".join(out) + f"\nFocus: {held}"


# ------------------------------------------------------------------ the store

class ResponseStore:
    """One JSON line per answer, keyed by the SHA-256 of what was asked and the number of the asking.
    A stored answer is read back as it came, with the time it took, so a run that reads the store
    needs no network and writes the same schedule."""

    def __init__(self, path, offline=False):
        self.path, self.offline, self.rows = path, offline, {}
        if path and os.path.exists(path):
            with open(path, encoding="utf-8") as f:
                for line in f:
                    if line.strip():
                        row = json.loads(line)
                        self.rows[row["key"]] = row

    @staticmethod
    def key(model, effort, condition, prompt, sample):
        asked = [model, effort, condition, SYSTEM_PROMPT[condition], RESPONSE_SCHEMA[condition], prompt, sample]
        return hashlib.sha256(json.dumps(asked, sort_keys=True).encode()).hexdigest()

    def get(self, key):
        return self.rows.get(key)

    def put(self, row):
        self.rows[row["key"]] = row
        if self.path:
            with open(self.path, "a", encoding="utf-8") as f:
                f.write(json.dumps(row, sort_keys=True) + "\n")


def call_anthropic(model, effort, system, prompt, schema):
    """One request to Anthropic's API, the one provider the daemon calls (decision 18). Returns
    (the answer's text or None, the stop reason, the usage, the time it took in microseconds). A
    refusal is the model's answer and is passed to no other model. An answer that does not come — the
    network, a rate limit, a server's fault — ends the run."""
    try:
        import anthropic
    except ImportError as exc:                                   # pragma: no cover
        raise DaemonError("an LLM condition needs the anthropic SDK (pip install -r tools/requirements.txt)") from exc
    # no retry inside the SDK: the time measured is of one request, and an answer that does not come
    # fails the step (`docs/data-contracts.md` §11, **Exit code**)
    client = anthropic.Anthropic(max_retries=0)
    t0 = time.monotonic()
    try:
        response = client.messages.create(
            model=model, max_tokens=16000, system=system,
            output_config={"effort": effort, "format": {"type": "json_schema", "schema": schema}},
            messages=[{"role": "user", "content": prompt}])
    except anthropic.APIConnectionError as exc:
        raise DaemonError(f"llm: no answer came, the API could not be reached: {exc}") from exc
    except anthropic.APIStatusError as exc:
        raise DaemonError(f"llm: no answer came, the API answered {exc.status_code}: {exc.message}") from exc
    latency_us = int((time.monotonic() - t0) * 1_000_000)
    usage = {"input_tokens": response.usage.input_tokens, "output_tokens": response.usage.output_tokens}
    text = next((b.text for b in response.content if b.type == "text"), None)
    return (text if response.stop_reason == "end_turn" else None), response.stop_reason, usage, latency_us


def ask(snapshot, condition, llm) -> dict:
    """The stored row for this snapshot under this condition, asked if the store does not hold it.
    `llm` is {store, model, effort, sample, call}."""
    prompt = render(snapshot)
    key = ResponseStore.key(llm["model"], llm["effort"], condition, prompt, llm["sample"])
    row = llm["store"].get(key)
    if row is None:
        if llm["store"].offline:
            raise DaemonError(f"--offline and no stored answer for the snapshot at t={snapshot['t_us']}")
        text, stop, usage, latency_us = llm["call"](llm["model"], llm["effort"], SYSTEM_PROMPT[condition], prompt,
                                                    RESPONSE_SCHEMA[condition])
        row = {"key": key, "model": llm["model"], "effort": llm["effort"], "condition": condition,
               "sample": llm["sample"], "prompt": prompt, "answer": text, "stop_reason": stop, "usage": usage,
               "latency_us": latency_us}
        llm["store"].put(row)
    return row


# ------------------------------------------------------------------ the check

def _is_int(x):
    return isinstance(x, int) and not isinstance(x, bool)


def read_answer(condition, text, pids):
    """(what the answer says, the faults found) — or (None, [why]) where the answer cannot be read
    whole. For `llm_nice` what it says is {pid: nice}; for `llm_two_answers` the set of pids that can
    give way. `pids` are the processes of the snapshot the question was asked on.

    A nice value outside -20 to 19 is brought to the end of the range; a value that is not an
    integer, or a `pid` not in the snapshot, is left out; where one `pid` is named twice the later
    stands. Each is a fault in the list returned (decision 11)."""
    if text is None:
        return None, [{"fault": "no answer to read"}]
    try:
        answer = json.loads(text)
    except (TypeError, json.JSONDecodeError):
        return None, [{"fault": "does not parse"}]
    field = "nice" if condition == "llm_nice" else "can_give_way"
    if not isinstance(answer, dict) or not isinstance(answer.get(field), list):
        return None, [{"fault": f"carries no list `{field}`"}]
    pids, faults = set(pids), []
    if condition == "llm_nice":
        said = {}
        for item in answer[field]:
            pid, nice = (item.get("pid"), item.get("nice")) if isinstance(item, dict) else (None, None)
            if not _is_int(pid) or pid not in pids:
                faults.append({"pid": pid, "fault": "not in the snapshot"})
                continue
            if not _is_int(nice):
                faults.append({"pid": pid, "fault": "not an integer", "from": nice})
                continue
            if pid in said:
                faults.append({"pid": pid, "fault": "named twice", "from": said[pid]})
            ranged = min(max(nice, NICE_RANGE[0]), NICE_RANGE[1])
            if ranged != nice:
                faults.append({"pid": pid, "fault": "brought into range", "from": nice, "to": ranged})
            said[pid] = ranged
        return said, faults
    said = set()
    for pid in answer[field]:
        if not _is_int(pid) or pid not in pids:
            faults.append({"pid": pid, "fault": "not in the snapshot"})
        elif pid in said:
            faults.append({"pid": pid, "fault": "named twice"})
        else:
            said.add(pid)
    return said, faults


def reading_of(text):
    try:
        return json.loads(text).get("reading")
    except (TypeError, AttributeError, json.JSONDecodeError):
        return None
