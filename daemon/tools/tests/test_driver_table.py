"""Driver table lint — structure, legality, and the byte-identical pair check."""

import json

import pytest

import yaml

from conftest import REPO, clone, make_table, row, schema_default_params
from drivertable.config_schema import ALGORITHMS, MODES
from drivertable.lint import lint_table

SCHEMA = REPO / "daemon" / "driver-table" / "schema" / "driver-table.schema.json"


def errors_of(table_file, table):
    return lint_table(table_file(table), SCHEMA)


def test_valid_prior_table_is_clean(table_file, prior):
    assert errors_of(table_file, prior) == []


def test_valid_calibrated_table_is_clean(table_file, calibrated):
    assert errors_of(table_file, calibrated) == []


def test_sixteen_modes_two_attributes_is_thirty_two_rows(prior):
    assert len(MODES) == 16 and len(prior["rows"]) == 32


@pytest.mark.parametrize("expect,mutate", [
    ("row (gaming, background_wanted=false) missing",
     lambda t: t["rows"].remove(row(t, "gaming", False))),
    ("duplicate row (gaming, background_wanted=true)",
     lambda t: t["rows"].append(clone(row(t, "gaming", True)))),
    ("mode 'interactive' not one of",
     lambda t: row(t, "office", True).update(mode="interactive")),
    ("default 'EDF' has no entry",
     lambda t: row(t, "office", True).update(default="EDF")),
    ("entries/MLFQ/params: missing 'boost_interval_us'",
     lambda t: row(t, "office", True)["entries"]["MLFQ"]["params"].pop("boost_interval_us")),
    ("entries/MLFQ/params: unexpected 'batch_share'",
     lambda t: row(t, "office", True)["entries"]["MLFQ"]["params"].update(batch_share=0.1)),
    ("entries/MLFQ/params/num_queues: num_queues 9 outside [2, 8]",
     lambda t: row(t, "office", True)["entries"]["MLFQ"]["params"].update(num_queues=9)),
    ("timeslice_us must be an integer",
     lambda t: row(t, "office", True)["entries"]["MLFQ"]["params"].update(timeslice_us=2000.5)),
    ("batch_bandwidth_cap 0.96 outside [0.05, 0.95]",
     lambda t: row(t, "office", True).update(batch_bandwidth_cap=0.96)),
    ("entries: unexpected 'CFS'",
     lambda t: row(t, "office", True)["entries"].update(CFS={"params": {}, "basis": "theory", "justification": "x"})),
    ("basis 'guess' not one of",
     lambda t: row(t, "office", True)["entries"]["MLFQ"].update(basis="guess")),
    ("row (office, background_wanted=true): missing 'justification'",
     lambda t: row(t, "office", True).pop("justification")),
    ("entry MLFQ: justification required unless basis is schema-default",
     lambda t: row(t, "office", True)["entries"]["MLFQ"].pop("justification")),
    ("role 'v0' not one of",
     lambda t: t.update(role="v0")),
])
def test_prior_table_rules(table_file, prior, expect, mutate):
    mutate(prior)
    errors = errors_of(table_file, prior)
    assert any(expect in e for e in errors), errors


def test_schema_default_entry_needs_no_justification(table_file, prior):
    r = row(prior, "office", True)
    r["entries"]["EDF"] = {"params": schema_default_params("EDF"), "basis": "schema-default"}
    r["default"] = "EDF"
    prior["role"] = "calibrated"  # prior allows one entry only; use calibrated shape…
    for alg in ("LOTTERY", "FIFO"):
        r["entries"][alg] = {"params": schema_default_params(alg), "basis": "schema-default"}
    # …but every other row must then be full too; so check only this row's messages
    errors = [e for e in errors_of(table_file, prior) if "(office, background_wanted=true)" in e]
    assert errors == []


def test_prior_table_has_exactly_one_entry_per_row(table_file, prior):
    r = row(prior, "office", True)
    r["entries"]["EDF"] = {"params": schema_default_params("EDF"), "basis": "theory",
                           "justification": "x"}
    errors = errors_of(table_file, prior)
    assert any("prior table: row (office, background_wanted=true) must carry exactly one entry" in e
               for e in errors), errors


def test_calibrated_table_must_be_full(table_file, calibrated):
    row(calibrated, "office", True)["entries"].pop("FIFO")
    errors = errors_of(table_file, calibrated)
    assert any("calibrated table: row (office, background_wanted=true) missing entry for FIFO" in e
               for e in errors), errors


def test_lottery_batch_share_must_not_exceed_cap(table_file, calibrated):
    r = row(calibrated, "office", False)          # cap 0.05
    r["entries"]["LOTTERY"]["params"]["batch_share"] = 0.10
    errors = errors_of(table_file, calibrated)
    assert any("LOTTERY batch_share 0.1 exceeds batch_bandwidth_cap 0.05" in e for e in errors), errors


def test_null_cap_lifts_the_batch_share_bound(table_file, calibrated):
    r = row(calibrated, "office", False)
    r["batch_bandwidth_cap"] = None
    r["entries"]["LOTTERY"]["params"]["batch_share"] = 0.90
    assert errors_of(table_file, calibrated) == []


def test_byte_identical_wanted_pair_fails(table_file, prior):
    row(prior, "gaming", False)["batch_bandwidth_cap"] = row(prior, "gaming", True)["batch_bandwidth_cap"]
    errors = errors_of(table_file, prior)
    assert any("gaming: wanted=true and wanted=false default configurations are byte-identical" in e
               for e in errors), errors


def test_json_schema_matches_config_schema_data():
    """Drift guard: the hand-written JSON schema and the importable field data agree."""
    schema = json.loads(SCHEMA.read_text())
    entries = schema["$defs"]["row"]["properties"]["entries"]["properties"]
    assert set(entries) == set(ALGORITHMS)
    for alg, fields in ALGORITHMS.items():
        params = entries[alg]["properties"]["params"]
        assert set(params.get("properties", {})) == set(fields)
        assert set(params.get("required", [])) == set(fields)
        assert params.get("additionalProperties") is False
        for name, spec in fields.items():
            p = params["properties"][name]
            assert p["type"] == spec.json_type
            assert p["minimum"] == spec.lo and p["maximum"] == spec.hi
    assert set(schema["$defs"]["row"]["properties"]["mode"]["enum"]) == set(MODES)


# ------------------------------------------------------------------ sources
# Every judgement in the prior table rests on a docs/references.md id
# (Phase 6 spec, decision 2 as amended 2026-09-09).

PRIOR_TABLE = REPO / "daemon" / "driver-table" / "prior.yaml"


def test_unknown_source_id_is_an_error(table_file, prior):
    row(prior, "office", True)["sources"] = ["ostep", "nope-xx99"]
    errs = errors_of(table_file, prior)
    assert any("nope-xx99" in e and "references.md" in e for e in errs)
    row(prior, "office", True)["sources"] = ["ostep"]
    row(prior, "office", True)["entries"]["MLFQ"]["sources"] = ["liu-jacm73", "nope-xx99"]
    errs = errors_of(table_file, prior)
    assert any("entry MLFQ" in e and "nope-xx99" in e for e in errs)


def test_prior_rows_and_theory_entries_require_sources(table_file, prior, calibrated):
    row(prior, "office", True).pop("sources")
    errs = errors_of(table_file, prior)
    assert any("(office, background_wanted=true)" in e and "sources" in e for e in errs)
    prior = make_table("prior")
    row(prior, "office", True)["entries"]["MLFQ"].pop("sources")
    errs = errors_of(table_file, prior)
    assert any("entry MLFQ" in e and "sources" in e and "theory" in e for e in errs)
    # a tuned entry on the calibrated table needs no source; its row still does not either
    r = row(calibrated, "office", True)
    r.pop("sources")
    for alg in ("EDF", "LOTTERY", "FIFO"):
        r["entries"][alg].pop("sources", None)
    assert errors_of(table_file, calibrated) == []


def test_empty_sources_list_is_a_schema_error(table_file, prior):
    row(prior, "office", True)["sources"] = []
    errs = errors_of(table_file, prior)
    assert any("sources" in e for e in errs)


def test_committed_prior_table_is_clean():
    assert PRIOR_TABLE.exists(), "daemon/driver-table/prior.yaml is Phase 6's artifact"
    assert lint_table(PRIOR_TABLE, SCHEMA) == []
    table = yaml.safe_load(PRIOR_TABLE.read_text())
    assert table["role"] == "prior"
    for r in table["rows"]:
        assert r["batch_bandwidth_cap"] is not None            # Q1: never null
        assert r["default"] != "FIFO"                          # Q2: FIFO nowhere
        entry = r["entries"][r["default"]]
        assert entry["basis"] == "theory"
        if r["default"] == "LOTTERY":                          # Q4: share equals the cap
            assert entry["params"]["batch_share"] == r["batch_bandwidth_cap"]
        if not r["background_wanted"]:
            assert r["batch_bandwidth_cap"] == 0.05


def test_a_variant_of_table_skips_the_pair_check_and_needs_its_base_beside_it(table_file, prior):
    """10.1: a table derived for a reporting line — the cap band's — declares its base; the byte-identical pair it
    composes is what the line measures, and the base must sit beside it."""
    row(prior, "gaming", False)["batch_bandwidth_cap"] = row(prior, "gaming", True)["batch_bandwidth_cap"]
    table_file(prior, name="prior.yaml")
    variant = clone(prior)
    variant["variant_of"] = "prior.yaml"
    assert errors_of(table_file, variant) == []
    variant["variant_of"] = "missing.yaml"
    assert any("variant_of 'missing.yaml' is not a file beside it" in e for e in errors_of(table_file, variant))


# ------------------------------------------------------------------ the identical-pair statement
# 12.4 decisions 18 and 19: a calibrated table's byte-identical pair passes only when both rows carry the
# statement with the same case; the statement on a prior table, or on a row whose pair is not identical, fails.

def _identical(table, mode):
    row(table, mode, False)["batch_bandwidth_cap"] = row(table, mode, True)["batch_bandwidth_cap"]
    for alg, entry in row(table, mode, True)["entries"].items():
        row(table, mode, False)["entries"][alg] = clone(entry)


def test_a_calibrated_identical_pair_passes_with_the_same_case_on_both_rows(table_file, calibrated):
    _identical(calibrated, "idle")
    row(calibrated, "idle", True)["identical_pair"] = "no-scored-term"
    row(calibrated, "idle", False)["identical_pair"] = "no-scored-term"
    assert errors_of(table_file, calibrated) == []


def test_a_calibrated_identical_pair_fails_without_the_statement_or_with_two_cases(table_file, calibrated):
    _identical(calibrated, "photo")
    errors = errors_of(table_file, calibrated)
    assert any("photo: wanted=true and wanted=false default configurations are byte-identical" in e
               for e in errors), errors
    row(calibrated, "photo", True)["identical_pair"] = "no-gain-past-the-floor"
    errors = errors_of(table_file, calibrated)
    assert any("photo:" in e and "identical_pair differ ('no-gain-past-the-floor', None)" in e
               for e in errors), errors
    row(calibrated, "photo", False)["identical_pair"] = "the-same-tuned-point"
    errors = errors_of(table_file, calibrated)
    assert any("identical_pair differ ('no-gain-past-the-floor', 'the-same-tuned-point')" in e
               for e in errors), errors


def test_the_statement_fails_on_a_row_whose_pair_is_not_identical(table_file, calibrated):
    row(calibrated, "mail", True)["identical_pair"] = "no-gain-past-the-floor"
    errors = errors_of(table_file, calibrated)
    assert any("row (mail, background_wanted=true): identical_pair, but its pair's default configurations are "
               "not byte-identical" in e for e in errors), errors


def test_the_statement_is_allowed_on_a_calibrated_table_only(table_file, prior):
    _identical(prior, "idle")
    row(prior, "idle", True)["identical_pair"] = "no-scored-term"
    row(prior, "idle", False)["identical_pair"] = "no-scored-term"
    errors = errors_of(table_file, prior)
    assert any("row (idle, background_wanted=true): identical_pair is allowed on a calibrated table only" in e
               for e in errors), errors
    assert any("idle: wanted=true and wanted=false default configurations are byte-identical" in e
               for e in errors), errors


def test_the_statement_names_one_of_the_three_cases(table_file, calibrated):
    _identical(calibrated, "idle")
    row(calibrated, "idle", True)["identical_pair"] = "no-effect"
    errors = errors_of(table_file, calibrated)
    assert any("identical_pair 'no-effect' not one of" in e for e in errors), errors
