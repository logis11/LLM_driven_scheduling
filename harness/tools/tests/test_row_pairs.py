"""The row-pair reader command (sub-task 13.6, decision 6): an RQ0 gate spec's own reader of a judging file's two
rows, on the pinned table's path or another table's bytes — the evaluator's reader, no run and no score."""

import pathlib
import sys

import pytest
import yaml

from conftest import REPO

sys.path.insert(0, str(REPO / "harness" / "tools"))
import row_pairs  # noqa: E402
from harness import evaluator  # noqa: E402

THIRD = REPO / "harness" / "experiments" / "rq0-third-gate.yaml"
TABLE = REPO / "daemon" / "driver-table" / "calibrated.yaml"
BUILT = (REPO / "dataset" / "build" / "coreset-single" / "c1-compile.workload.json").exists()


@pytest.mark.skipif(not BUILT, reason="compiled coreset absent")
def test_the_third_gate_specs_reader_on_its_pinned_path_and_on_another_table(tmp_path):
    doc = row_pairs.read(THIRD, REPO)
    assert doc["judging"] == 19 and doc["pairs"] == evaluator.flipped_row_pairs(evaluator.load_spec(THIRD), REPO)
    for p in doc["pairs"]:
        own, flipped = p["rows"]
        assert own["mode"] == flipped["mode"] and own["background_wanted"] != flipped["background_wanted"]
    # another table: every row of the compile mode made the same as its `true` row — both compile files then identical
    table = yaml.safe_load(TABLE.read_text())
    rows = {(r["mode"], r["background_wanted"]): r for r in table["rows"]}
    rows[("ml-train", False)].update({k: v for k, v in rows[("ml-train", True)].items() if k != "background_wanted"})
    other = tmp_path / "calibrated.yaml"
    other.write_text(yaml.safe_dump(table, sort_keys=False, allow_unicode=True))
    moved = row_pairs.read(THIRD, REPO, table=other)
    by = {p["workload_id"]: p["identical"] for p in moved["pairs"]}
    assert by["c1-ml-train"] and by["c7-ml-train"] and by["c2-p1a"]
    assert moved["differing"] == doc["differing"] - sum(
        1 for p in doc["pairs"] if p["workload_id"] in ("c1-ml-train", "c7-ml-train", "c2-p1a") and not p["identical"])
    assert "judging files' two rows differ" in row_pairs.render(moved)


def test_a_spec_naming_neither_row_pair_nor_label_pairs_is_refused(tmp_path):
    spec = yaml.safe_load(THIRD.read_text())
    del spec["criterion"]["row_pair"]
    path = tmp_path / "spec.yaml"
    path.write_text(yaml.safe_dump(spec, sort_keys=False, allow_unicode=True))
    with pytest.raises(evaluator.GateError, match="neither row_pair nor label_pairs"):
        row_pairs.read(path, REPO)
