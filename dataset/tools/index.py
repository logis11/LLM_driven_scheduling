#!/usr/bin/env python3
"""The index of the dataset's files: what each one holds, written from the rule that composes them.

    index.py            write dataset/build.index.json
    index.py --check    exit 1 where the committed index is not the one the rule gives

A workload file carries its jobs' labels and its focus intervals, and nothing that says which shape it is,
which application is in front, or which of its tasks are one work. The rule knows
(`dataset/shapes.yaml`, `dataset/lists.yaml`, read by `wlc/compose.py`), so this tool asks the composer
and writes what it answers, one record a file, in the files' order:

    id          the file's id, `<situation>--<level>`
    situation   the application in front, or `none`, and the starts
    level       `alone`, nothing else open; `open`, every other application with a state out of use behind
    shape       {jobs, front}: the jobs behind by label, most to least waited for, and whether an
                application is in front — one of the eleven
    front       the application in front, or null: {application, use, driven, tasks, archetypes, needs}.
                `use` is the rule's `front`: `input`, driven inside input windows, or `plays`. `driven` is
                `keys` where its library entry replays a keystroke stream, `pointer` where it is driven
                with no keystroke, `plays` for a video or a call. `needs` is the application it runs in,
                open with it.
    behind      the applications open behind, in the lists' order: [{application, tasks, archetypes}]
    jobs        the starts, in the order the situation names them: [{start, label, window, host, tasks}].
                `start` is the entries of one start, one after the other; `window` names the window the
                user's action takes place in — an application, `terminal`, the job's own entry — or is
                null for a start a mechanism makes; `host` is that application, or null.

A task is a timeline's task id: its threads in the compiled file are named by it — the id itself, or the
id and a suffix after a point. It reads the composer and changes none of the build's pinned inputs.
"""

import argparse
import json
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

from wlc.compose import Composer  # noqa: E402
from wlc.library import Library  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parents[2]
INDEX = ROOT / "dataset" / "build.index.json"
LABEL = {"waited": "waited for", "put off": "can be put off"}


def driven(composer, library, app):
    entry = composer.apps[app]
    if entry.get("front") == "plays":
        return "plays"
    params = library.entry(entry["tasks"][0][1]).get("params", {})
    return "keys" if "stimulus" in params else "pointer"


def application(composer, app):
    tasks = composer.apps[app]["tasks"]
    return {"application": app, "tasks": [t[0] for t in tasks], "archetypes": [t[1] for t in tasks]}


def record(composer, library, file):
    situation = file.situation
    jobs_shape, has_front = composer.shape(situation)
    front = None
    if situation.front:
        rule = composer.apps[situation.front]
        front = {**application(composer, situation.front), "use": rule["front"],
                 "driven": driven(composer, library, situation.front), "needs": rule.get("needs")}
    return {
        "id": file.id,
        "situation": composer.situation_id(situation),
        "level": file.level,
        "shape": {"jobs": jobs_shape, "front": has_front},
        "front": front,
        "behind": [application(composer, app) for app, in_front in composer.open_apps(file) if not in_front],
        "jobs": [{"start": list(start), "label": LABEL[composer.label(start)], "window": composer.window(start),
                  "host": composer.host(start), "tasks": list(start)} for start in situation.starts],
    }


def index(root=ROOT):
    library = Library(root / "dataset" / "archetypes.yaml")
    composer = Composer(library)
    return {"files": [record(composer, library, f) for f in composer.files()]}


def index_bytes(doc):
    lines = ",\n".join(json.dumps(r, sort_keys=True, separators=(",", ":")) for r in doc["files"])
    return ('{"files":[\n' + lines + "\n]}\n").encode()


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args(argv)
    doc = index()
    data, count = index_bytes(doc), len(doc["files"])
    if args.check:
        if not INDEX.exists() or INDEX.read_bytes() != data:
            print(f"{INDEX.relative_to(ROOT)} is not the index the rule gives: make -C dataset index", file=sys.stderr)
            return 1
        print(f"{INDEX.relative_to(ROOT)}: {count} files, as the rule gives them")
        return 0
    INDEX.write_bytes(data)
    print(f"wrote {INDEX.relative_to(ROOT)}: {count} files")
    return 0


if __name__ == "__main__":
    sys.exit(main())
