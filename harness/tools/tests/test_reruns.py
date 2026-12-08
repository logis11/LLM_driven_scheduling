"""The audit's tuning-set reruns (13.2 spec, decision 7): the committed reruns spec lints clean against its pins, a
cell's point that is not its row's is refused, a pin whose bytes moved is refused, and the plan is the boot default's
point on every tuning file plus the row's point on the files of each row that moved, every run one the tuning run
recorded."""

import copy

import pytest
import yaml

from conftest import REPO, at_tree
from harness import reruns

SPEC = REPO / "harness" / "experiments" / "audit-tuning-reruns.yaml"
TUNING_BUILD = REPO / "dataset" / "build" / "tuning-set-single"


def spec():
    return yaml.safe_load(SPEC.read_text())


def test_the_committed_spec_lints_clean():
    assert reruns.lint(spec(), REPO) == []


def test_a_cell_point_not_its_rows_is_refused():
    s = spec()
    s["cells"]["compile/true"] = "mlfq-s10000-b100000-q3-x2-cnone"
    errors = reruns.lint(s, REPO)
    assert any(e.startswith("cells/compile/true:") and "composes lottery-s100000-w0.9-cnone" in e for e in errors)


def test_a_missing_cell_is_refused():
    s = spec()
    del s["cells"]["idle/false"]
    assert "cells: idle/false missing" in reruns.lint(s, REPO)


def test_a_moved_pin_is_refused():
    s = copy.deepcopy(spec())
    s["pins"]["table"]["sha256"] = "0" * 64
    assert reruns.lint(s, REPO) == ["pins/table: daemon/driver-table/calibrated.yaml is not the pinned bytes"]


@pytest.mark.skipif(not TUNING_BUILD.is_dir(), reason="the tuning set is not built (make -C dataset tuning-set)")
def test_the_plan_is_the_boot_point_everywhere_and_the_row_point_where_the_row_moved(monkeypatch):
    # the tuning procedure's pins name the tree its run read, which the third bless moved: it expands at the tree
    load = reruns.tuning.load_procedure
    monkeypatch.setattr(reruns.tuning, "load_procedure", lambda path: at_tree(load(path)))
    plan_, runs = reruns.plan(spec(), REPO)
    moved = {k for k, p in spec()["cells"].items() if p != plan_.boot}
    assert len(moved) == 16
    boot = [r for r in runs if r.role == "boot-default"]
    row = [r for r in runs if r.role == "row"]
    assert len(boot) == 160 and {r.point for r in boot} == {plan_.boot}
    assert len(row) == 80 and {r.cell for r in row} == moved
    assert all(r.point == spec()["cells"][r.cell] for r in row)
