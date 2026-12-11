import copy
import hashlib
import pathlib
import sys

import pytest
import yaml

TOOLS = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(TOOLS))

REPO = TOOLS.parents[1]
FIXTURES = pathlib.Path(__file__).parent / "fixtures"
MOCKS = ("mock-office", "mock-media", "mock-p1a", "mock-chain", "mock-switch", "mock-wakes")


def pytest_configure(config):
    config.addinivalue_line(
        "markers",
        "coreset_wide: reads all 51 compiled coreset files and builds every record row of each; "
        "needs more memory than a 16 GB runner holds (c6-dual), so `make test` leaves these out and "
        "`make test-full` runs them (9.21 D13)")
    config.addinivalue_line(
        "markers",
        "slow: takes more than about two seconds — the pipeline end to end, the scoring lint over the compiled "
        "coreset; `make test-quick` leaves these out, `make test` and `make test-full` run them")


@pytest.fixture(scope="session")
def repo_root():
    return REPO


@pytest.fixture
def fixture_dir():
    return lambda mock: FIXTURES / mock


def moved_pins(errors):
    """The pins an executed spec's lint names moved, every error being one: the experiment lint reads them as notes,
    the pins naming the tree its run read (the harness changelog, 2026-11-20)."""
    assert all(e.startswith("pins/") for e in errors), errors
    return {e.split(":")[0] for e in errors}


def at_tree(spec, root=REPO):
    """A copy of an executed spec whose content pins name the working tree's bytes, so that its structure expands on
    the tree as it stands, and a versioned file's version the tree's; a pin at a commit keeps its bytes."""
    spec = copy.deepcopy(spec)

    def walk(node):
        if isinstance(node, dict):
            if {"path", "sha256"} <= node.keys() and "commit" not in node and (root / node["path"]).is_file():
                node["sha256"] = hashlib.sha256((root / node["path"]).read_bytes()).hexdigest()
                if "version" in node:          # a versioned file (the guard spec) names the tree's version too
                    node["version"] = str((yaml.safe_load((root / node["path"]).read_text()) or {}).get("version"))
            for v in node.values():
                walk(v)
    walk(spec["pins"])
    return spec
