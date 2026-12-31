"""What a file holds, read from the dataset's index (`dataset/build.index.json`, `dataset/tools/index.py`).

A workload file says nothing of its shape, of which application is in front or of which tasks are one
work; the rule that composes the files does, and writes it to the index. The harness reads it there and
nowhere else (metrics doc §2).

A **work** is what a measure is taken of: the application in front, or a job — one start, its entries
one after the other. A work is named by its application or its entries, never by a `pid`, so the same
work has the same key in the two files of a situation.
"""

import json
import pathlib
from dataclasses import dataclass, field
from typing import Dict, List, Optional

REPO = pathlib.Path(__file__).resolve().parents[3]
INDEX = REPO / "dataset" / "build.index.json"

# the kind of measure a work has (metrics doc §3): what is observed, and its unit
KEYSTROKE = "keystroke response"            # µs, an application typed into
POINTER = "pointer application response"    # µs, an application driven by the pointer
VIDEO = "late video frames"                 # a count, a video playing
AUDIO = "late audio cycles"                 # a count, a call
JOB = "job time"                            # µs, a job
KINDS = (KEYSTROKE, POINTER, VIDEO, AUDIO, JOB)

_PLAYS = {"video-player": VIDEO, "video-call": AUDIO}   # by the library entry that carries the cycle
WAITED, PUT_OFF = "waited for", "can be put off"


class IndexError_(ValueError):
    """The index cannot be read, or names no such file."""


@dataclass(frozen=True)
class Work:
    key: str                    # `app:<application>` or `job:<entry>[+<entry>]`
    what: str                   # `application` or `job`
    kind: str                   # one of KINDS
    tasks: tuple                # the timeline's task ids whose threads are the work's
    label: Optional[str] = None       # a job's label
    entries: tuple = ()               # a job's entries, the first its start
    scored: bool = True               # the application in front and a waited-for job; a job that can be put off is not

    def holds(self, thread_id) -> bool:
        """Whether a thread of the compiled file is this work's: its id is a task's, or a task's and a
        suffix after a point (`code.t057`, `chrome-tabs.2`, `build-terminal.j1.cc1`)."""
        return any(thread_id == t or thread_id.startswith(t + ".") for t in self.tasks)


@dataclass(frozen=True)
class FileRecord:
    id: str
    situation: str
    level: str
    shape_jobs: str
    shape_front: bool
    front: Optional[dict]
    behind: tuple
    jobs: tuple
    works: tuple = field(default=())

    @property
    def shape(self) -> str:
        return f"{self.shape_jobs}, {'an application in front' if self.shape_front else 'none in front'}"

    @property
    def alone_id(self) -> str:
        """The file of the same situation with nothing else open, whose solo runs both levels share."""
        return f"{self.situation}--alone"

    def scored(self) -> List[Work]:
        return [w for w in self.works if w.scored]

    def work(self, key) -> Work:
        for w in self.works:
            if w.key == key:
                return w
        raise IndexError_(f"{self.id}: no work {key!r}")


def _works(rec) -> tuple:
    out = []
    front = rec["front"]
    if front is not None:
        if front["driven"] == "keys":
            kind = KEYSTROKE
        elif front["driven"] == "pointer":
            kind = POINTER
        else:
            kinds = [_PLAYS[a] for a in front["archetypes"] if a in _PLAYS]
            if len(kinds) != 1:
                raise IndexError_(f"{rec['id']}: the application in front plays, and its entries {front['archetypes']} "
                                  "name no one cycle")
            kind = kinds[0]
        tasks = list(front["tasks"])
        if front.get("needs"):                      # the application it runs in is the same application (decision 2)
            needed = [a for a in rec["behind"] if a["application"] == front["needs"]]
            if len(needed) != 1:
                raise IndexError_(f"{rec['id']}: {front['application']} needs {front['needs']}, which is not open")
            tasks += needed[0]["tasks"]
        out.append(Work(key=f"app:{front['application']}", what="application", kind=kind, tasks=tuple(tasks)))
    for job in rec["jobs"]:
        out.append(Work(key="job:" + "+".join(job["start"]), what="job", kind=JOB, tasks=tuple(job["tasks"]),
                        label=job["label"], entries=tuple(job["start"]), scored=job["label"] == WAITED))
    return tuple(out)


def _record(rec) -> FileRecord:
    return FileRecord(id=rec["id"], situation=rec["situation"], level=rec["level"],
                      shape_jobs=rec["shape"]["jobs"], shape_front=rec["shape"]["front"], front=rec["front"],
                      behind=tuple(a["application"] for a in rec["behind"]), jobs=tuple(tuple(j["start"]) for j in rec["jobs"]),
                      works=_works(rec))


def load(path=INDEX) -> Dict[str, FileRecord]:
    try:
        doc = json.loads(pathlib.Path(path).read_text())
        return {rec["id"]: _record(rec) for rec in doc["files"]}
    except (OSError, KeyError, TypeError, json.JSONDecodeError) as exc:
        raise IndexError_(f"{path}: not the dataset's index ({exc})") from exc
