import json
import pathlib
import sys

import pytest

TOOLS = pathlib.Path(__file__).resolve().parents[1]
REPO = TOOLS.parents[1]
MOCKS = pathlib.Path(__file__).resolve().parent / "mocks"
BUILD = REPO / "dataset" / "build" / "shapes-single"
sys.path.insert(0, str(TOOLS))

from harness import index as idx  # noqa: E402
from harness import runner  # noqa: E402

# The files of the dataset the suite runs to the end (14.11 spec, decision 24): an application typed into, one
# driven by the pointer with a waited-for job started in another application, one that plays, and a file with no
# application in front that holds a job that can be put off and one start of two entries. Each is written by
# `make -C dataset files ONLY=<id>`; a test on one that is not built is skipped.
TYPED = "writer--alone"
POINTER = "gimp--export--alone"
PLAYS = "mpv-video--alone"
JOBS = "none--package-lists--upgrade-terminal+module-build-terminal--alone"


def pytest_configure(config):
    config.addinivalue_line("markers", "slow: runs files of the dataset to the end on the mock simulator; "
                                       "`make test-quick` leaves these out")


def built(file_id) -> pathlib.Path:
    path = BUILD / f"{file_id}.workload.json"
    if not path.exists():
        pytest.skip(f"{file_id} is not built: make -C dataset files ONLY='{file_id}'")
    return path


def canonical(doc) -> str:
    """A workload document as the compiler writes it: one line, keys sorted."""
    return json.dumps(doc, sort_keys=True, separators=(",", ":"))


@pytest.fixture(scope="session")
def index():
    return idx.load()


@pytest.fixture
def machine(tmp_path):
    """The daemon and the mock simulator, the runs under the test's own directory, every program started once."""
    return runner.Machine(daemon=runner.Program([sys.executable, str(REPO / "daemon" / "daemon.py")], "daemon@test"),
                          simulator=runner.Program([sys.executable, str(MOCKS / "mock_simulator.py")], "mock-simulator@5"),
                          dataset_dir=REPO / "dataset", runs_dir=tmp_path / "runs",
                          catalogue_dir=REPO / "daemon" / "catalogue" / "ananicy-rules", build_command=None, repeat=False)


def record_of(front=None, jobs=(), behind=(), file_id="hand--alone"):
    """A file's record as the index would hold it, written by hand."""
    labels = sorted(("waited" if j["label"] == idx.WAITED else "put off") for j in jobs)[::-1]
    return idx._record({"id": file_id, "situation": file_id.rsplit("--", 1)[0], "level": file_id.rsplit("--", 1)[1],
                        "shape": {"jobs": " + ".join(labels) or "none", "front": front is not None},
                        "front": front, "behind": list(behind),
                        "jobs": [{"start": j["start"], "label": j["label"], "window": None, "host": None,
                                  "tasks": j["start"]} for j in jobs]})


def front(application, driven, archetypes=("x",), tasks=None, needs=None):
    return {"application": application, "tasks": list(tasks or [application]), "archetypes": list(archetypes),
            "use": "plays" if driven == "plays" else "input", "driven": driven, "needs": needs}
