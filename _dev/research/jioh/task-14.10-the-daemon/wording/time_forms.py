#!/usr/bin/env python3
"""Time the two forms of an answer once on a snapshot of the dataset.

    time_forms.py WORKLOAD_JSON --model ID [--model ID ...] [--effort LEVEL]

`_dev/docs/spec/jioh/task-14.10-the-daemon.md`, decision 19: before the sub-task closes, the two forms
of an answer — every process, and the moved processes alone — are timed once on a snapshot of the
dataset, the time and the tokens recorded. The daemon asks for the moved processes alone (decision 2);
the other form is asked here and nowhere else.

The snapshot is the one, among the file's fixed query points, that lists the most processes. Of an
answer only its form is read (decision 9): whether it parses, how many processes it names, the time
it took and its tokens. Every answer is kept whole in `forms-timing.jsonl` beside this file.

The form of every process differs from the daemon's wording in its last paragraph alone, and, under
the two-answer condition, in its schema: one line per process, saying whether it can give way.
"""
import argparse
import json
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE.parents[4]
sys.path.insert(0, str(REPO / "daemon" / "tools"))

from conditions import llm  # noqa: E402
from conditions.table import Table  # noqa: E402

LAST = {
    "llm_nice": "Answer with a one-sentence reading of what the machine is being used for, and then every process "
                "of the list with its nice value. Name a process by a pid of the list.",
    "llm_two_answers": "Answer with a one-sentence reading of what the machine is being used for, and then every "
                       "process of the list, saying of each whether it can give way now. Name a process by a pid of "
                       "the list.",
}
EVERY_SCHEMA = {
    "llm_nice": llm.RESPONSE_SCHEMA["llm_nice"],
    "llm_two_answers": {
        "type": "object",
        "properties": {
            "reading": {"type": "string"},
            "processes": {"type": "array", "items": {
                "type": "object",
                "properties": {"pid": {"type": "integer"}, "can_give_way": {"type": "boolean"}},
                "required": ["pid", "can_give_way"], "additionalProperties": False}},
        },
        "required": ["reading", "processes"], "additionalProperties": False,
    },
}


def every(condition):
    """The daemon's wording with its last paragraph asking for every process."""
    head = llm.SYSTEM_PROMPT[condition].rsplit("\n\n", 1)[0]
    return head + "\n\n" + LAST[condition]


def named(text):
    try:
        doc = json.loads(text)
    except (TypeError, ValueError):
        return None
    for field in ("nice", "can_give_way", "processes"):
        if isinstance(doc.get(field), list):
            return len(doc[field])
    return None


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("workload")
    ap.add_argument("--model", action="append", required=True)
    ap.add_argument("--effort", default="medium")
    args = ap.parse_args(argv)
    table = Table(json.loads(pathlib.Path(args.workload).read_text(encoding="utf-8")))
    t = max(table.fixed_times(), key=lambda at: (len(table.listed_at(at)), -at))
    snap = table.snapshot(t)
    prompt = llm.render(snap)
    print(f"# {pathlib.Path(args.workload).name} at t={t}: {len(snap['processes'])} processes, {len(prompt)} characters")
    print("model\tcondition\tform\tstop\tparses\tnamed\ttook_s\tin_tok\tout_tok")
    with open(HERE / "forms-timing.jsonl", "a", encoding="utf-8") as keep:
        for model in args.model:
            for condition in ("llm_nice", "llm_two_answers"):
                for form, system, schema in (("moved", llm.SYSTEM_PROMPT[condition], llm.RESPONSE_SCHEMA[condition]),
                                             ("every", every(condition), EVERY_SCHEMA[condition])):
                    text, stop, usage, us = llm.call_anthropic(model, args.effort, system, prompt, schema)
                    keep.write(json.dumps({"workload": pathlib.Path(args.workload).name, "t_us": t, "model": model,
                                           "effort": args.effort, "condition": condition, "form": form,
                                           "system": system, "prompt": prompt, "answer": text, "stop_reason": stop,
                                           "usage": usage, "latency_us": us}, sort_keys=True) + "\n")
                    keep.flush()
                    n = named(text)
                    print(model, condition, form, stop, n is not None, n, round(us / 1e6, 2), usage["input_tokens"],
                          usage["output_tokens"], sep="\t", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
