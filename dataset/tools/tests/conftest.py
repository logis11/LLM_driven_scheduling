import pathlib
import sys

import pytest

TOOLS = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(TOOLS))

from wlc import Library  # noqa: E402
from wlc.linter import load_schema  # noqa: E402

REPO = TOOLS.parents[1]
FIXTURES = pathlib.Path(__file__).parent / "fixtures"


@pytest.fixture(scope="session")
def repo_root():
    return REPO


@pytest.fixture(scope="session")
def library():
    return Library(REPO / "dataset" / "archetypes.yaml")


def without_threads(data):
    """13.3: the library with every replayed entry's `threads` param taken out — the table-compiled path, which the
    tests of the pooled tables exercise (the tables stay beside the param as stated statistics, decision 16)."""
    for entry in data["archetypes"].values():
        (entry.get("params") or {}).pop("threads", None)
    return data


@pytest.fixture(scope="session")
def tables_library(tmp_path_factory):
    import yaml
    path = tmp_path_factory.mktemp("tables") / "archetypes.yaml"
    for d in ("stimulus", "launch", "replay"):   # the streams the library resolves beside itself
        (path.parent / d).symlink_to(REPO / "dataset" / d)
    path.write_text(yaml.safe_dump(without_threads(yaml.safe_load((REPO / "dataset" / "archetypes.yaml").read_text()))))
    return Library(path)


@pytest.fixture(scope="session")
def schema():
    return load_schema(REPO / "dataset" / "schema" / "workload.schema.json")


@pytest.fixture
def fixture_path():
    return lambda name: FIXTURES / name
