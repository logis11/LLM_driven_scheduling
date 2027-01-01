#!/usr/bin/env python3
"""The draw of the end check's files (`_dev/docs/spec/jioh/task-14.13-the-end-check-on-the-mock-simulator.md`,
decisions 3 to 7): three situations of each of the eleven shapes, both files of each, 66 files, drawn
once for sub-tasks 14.13 and 14.14 before any condition is run on them.

    draw.py            # draw from the committed index and write draw.json and files.txt beside this script
    draw.py --check    # draw again and hold the two files to what is drawn

The rule.

- The seed is made from the SHA-256 of `dataset/build.index.json` as committed, the words "end check"
  and the number of the attempt, 0 the first.
- In an attempt, each situation of a shape is given the number
  SHA-256("<the index's SHA-256>\\nend check\\n<attempt>\\n<shape>\\n<situation>"), and the three
  situations with the least numbers are the shape's: a draw of three without replacement, every three
  of a shape as likely as any other. The platform's random generator has no part in it.
- The attempts are made in order. The first in which each application in front and each job entry of
  the index appears at least once is the draw (each-choice-used, `ammann-compass94`; each-used,
  `grindal-stvr05`, in `docs/references.md`). It is a minimum — every value at least once — and says
  nothing of combinations of an application and a job.

The draw is not a simple random sample: it leans to variety.
"""

import argparse
import hashlib
import json
import pathlib
import subprocess
import sys

HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE.parents[4]
INDEX = "dataset/build.index.json"
WORDS = "end check"
PER_SHAPE = 3
MAX_ATTEMPTS = 100_000


def committed_index() -> bytes:
    """The index as committed; the working tree's copy is held equal to it."""
    committed = subprocess.run(["git", "show", f"HEAD:{INDEX}"], cwd=REPO, check=True, capture_output=True).stdout
    if (REPO / INDEX).read_bytes() != committed:
        sys.exit(f"draw: {INDEX} in the working tree is not the committed one")
    return committed


def shape_of(rec) -> str:
    return f"{rec['shape']['jobs']}, {'an application in front' if rec['shape']['front'] else 'none in front'}"


def situations(files) -> dict:
    """{shape: {situation: its file with nothing else open}}."""
    out = {}
    for rec in files:
        if rec["level"] == "alone":
            out.setdefault(shape_of(rec), {})[rec["situation"]] = rec
    return out


def values(recs) -> tuple:
    """(the applications in front, the job entries) a list of files holds."""
    apps = {rec["front"]["application"] for rec in recs if rec["front"] is not None}
    entries = {entry for rec in recs for job in rec["jobs"] for entry in job["start"]}
    return apps, entries


def attempt(index_sha, by_shape, n) -> dict:
    """{shape: its three situations} of attempt `n`."""
    def number(shape, situation):
        return hashlib.sha256(f"{index_sha}\n{WORDS}\n{n}\n{shape}\n{situation}".encode()).hexdigest()

    return {shape: sorted(sorted(by_shape[shape], key=lambda s: number(shape, s))[:PER_SHAPE])
            for shape in sorted(by_shape)}


def draw(index_bytes) -> dict:
    index_sha = hashlib.sha256(index_bytes).hexdigest()
    files = json.loads(index_bytes)["files"]
    ids = {rec["id"] for rec in files}
    by_shape = situations(files)
    all_apps, all_entries = values(files)
    refused = []
    for n in range(MAX_ATTEMPTS):
        drawn = attempt(index_sha, by_shape, n)
        apps, entries = values([by_shape[shape][s] for shape, chosen in drawn.items() for s in chosen])
        missing = sorted(all_apps - apps) + sorted(all_entries - entries)
        if not missing:
            break
        refused.append({"attempt": n, "not_in_it": missing})
    else:
        sys.exit(f"draw: no attempt of {MAX_ATTEMPTS} holds every application and every job entry")
    chosen = [f"{s}--{level}" for shape in drawn for s in drawn[shape] for level in ("alone", "open")]
    if any(f not in ids for f in chosen):
        sys.exit("draw: a drawn situation has not both its files in the index")
    return {"index": INDEX, "index_sha256": index_sha, "words": WORDS, "per_shape": PER_SHAPE,
            "shapes": len(by_shape), "situations_in_the_index": sum(len(v) for v in by_shape.values()),
            "applications_in_front": sorted(all_apps), "job_entries": sorted(all_entries),
            "attempt": n, "attempts_refused": refused, "situations": drawn, "files": chosen}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--check", action="store_true", help="hold draw.json and files.txt to what is drawn")
    args = ap.parse_args(argv)
    kept = HERE / "draw.json"
    if args.check and json.loads(kept.read_text())["index_sha256"] != hashlib.sha256((REPO / INDEX).read_bytes()).hexdigest():
        # the dataset was corrected after the draw: the list is not drawn again (decision 20)
        print("draw: the index has changed since the draw; the list stands as drawn, and is not drawn again")
        return 0
    done = draw(committed_index())
    as_json = json.dumps(done, indent=1) + "\n"
    as_list = "".join(f + "\n" for f in done["files"])
    if args.check:
        if kept.read_text() != as_json or (HERE / "files.txt").read_text() != as_list:
            sys.exit("draw: draw.json or files.txt is not what the rule draws from the committed index")
        print(f"draw: attempt {done['attempt']}, {len(done['files'])} files, as kept")
        return 0
    kept.write_text(as_json)
    (HERE / "files.txt").write_text(as_list)
    print(f"draw: attempt {done['attempt']} of the index {done['index_sha256'][:12]}: "
          f"{sum(len(v) for v in done['situations'].values())} situations, {len(done['files'])} files")
    return 0


if __name__ == "__main__":
    sys.exit(main())
