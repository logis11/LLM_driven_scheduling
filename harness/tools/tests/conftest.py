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


# The tests that read what the merge of branch exp/cfs-weights removed (sub-task 14.1): the driver table's files under
# daemon/driver-table/ and the daemon's module that read them. They exercise the table's tuning, the configuration
# search, the re-runs, the RQ0 gates' readings, the mock daemon and the pipeline the mock daemon drives; sub-task 14.11
# removes or rewrites each with the apparatus it tests. `test_tuning.py` skips whole, at its import of that module.
REMOVED_DRIVER_TABLE = "reads the driver table the merge of exp/cfs-weights removed (14.1); removed or rewritten in 14.11"
AWAITING_14_11 = {
    "test_grader.py": {
        "test_a_prior_table_is_refused_for_algorithm_choice",
        "test_harness_composition_agrees_with_the_daemon_on_the_prior_table",
    },
    "test_mock_daemon.py": {
        "test_cli_writes_both_outputs_deterministically_and_stays_silent",
        "test_fixed_is_the_boot_entry_alone_and_an_empty_log",
        "test_oracle_falls_back_on_ambiguous_and_terminal_points",
        "test_oracle_reads_the_segment_and_composes_the_rows_default",
        "test_other_conditions_and_wrong_seed_pairings_are_refused",
        "test_random_draws_uniformly_over_the_sorted_rows_from_the_seed",
        "test_the_flipped_oracle_holds_the_mode_and_negates_the_attribute",
        "test_the_log_names_the_shape_shown",
        "test_validation_sequence_mirrors_provenance_minus_boot",
    },
    "test_reruns.py": {
        "test_a_cell_point_not_its_rows_is_refused",
        "test_a_missing_cell_is_refused",
        "test_a_moved_pin_is_refused",
        "test_the_committed_spec_lints_clean",
        "test_the_plan_is_the_boot_point_everywhere_and_the_row_point_where_the_row_moved",
    },
    "test_row_pairs.py": {
        "test_the_third_gate_specs_reader_on_its_pinned_path_and_on_another_table",
    },
    "test_runner.py": {
        "test_a_cap_band_run_goes_through_to_the_report_with_its_label_in_every_row",
        "test_a_failed_run_stops_the_pipeline_before_scoring",
        "test_a_run_met_again_is_served_from_the_results_cache_until_the_harness_changes",
        "test_a_trace_header_that_names_another_simulator_is_a_failure",
        "test_run_cli",
        "test_runs_spread_over_processes_write_the_same_files_as_runs_one_at_a_time",
        "test_smoke_cli_generates_runs_and_discards_the_spec",
        "test_the_pipeline_runs_a_handful_of_files_through_to_the_report",
        "test_the_smoke_spec_takes_named_files",
    },
    "test_search.py": {
        "test_every_points_table_composes_to_the_point",
        "test_the_committed_spec_lints_clean_but_for_the_pins_the_third_bless_moved_and_holds_the_points_it_names",
        "test_the_lint_refuses_a_count_the_blocks_do_not_give_and_a_missing_boot_default",
    },
    "test_second_gate.py": {
        "test_on_the_prior_table_the_line_reads_the_first_gates_statement",
        "test_the_committed_second_spec_lints_clean_at_its_final_pin_but_for_the_pins_the_third_bless_moved",
        "test_the_second_specs_label_pairs_on_the_prior_table_compose_no_one_configuration",
    },
}


# The tests that read the compiled workload files, whose form sub-task 14.7 changed — the process table, a `pid` on every
# thread, the labels by job, no segments and no `declared_class` — or the sets it removed (the sensitivity variants, the
# generated layer, the tuning set): the scoring spec's and the guard spec's lints over the compiled core set, the
# mock daemon's reading of a file, the manifests' reading. Sub-task 14.11 rewrites or removes each with the reader it
# tests (14.5 to 14.8 spec, decisions 2 and 16).
CHANGED_WORKLOAD = ("reads the compiled workload files whose form 14.7 changed, or the sets it removed; rewritten or "
                    "removed in 14.11")
AWAITING_14_11_WORKLOAD = {
    "test_guards.py": {
        "test_committed_spec_lints_clean",
        "test_lint_cli_is_clean_on_the_committed_spec",
        "test_the_idle_download_variant_is_not_a_pair",
    },
    "test_manifests.py": {
        "test_the_committed_manifests_carry_the_record_and_split_as_the_specs_will_read_them",
    },
    "test_mock_daemon.py": {
        "test_c1_compile_opens_with_the_editor_then_the_whole_build",
        "test_oracle_over_the_coreset_reproduces_the_measured_graded_set",
    },
    "test_mock_simulator.py": {
        "test_every_coreset_file_flows_through_records_with_no_message",
    },
    "test_scoring.py": {
        "test_a_latency_term_whose_entity_has_no_wake_of_its_kind_is_an_error",
        "test_channel_filters_a_wake_term_only",
        "test_cli_exit_codes",
        "test_committed_spec_lints_clean",
        "test_declared_base_must_match_the_variant_recipe_and_terms_must_equal",
        "test_direction_must_match_the_aggregate",
        "test_every_coreset_file_but_idle_has_terms",
        "test_flipped_counterpart_may_drop_only_batch_terms",
        "test_illegal_metric_aggregate_pair_is_an_error",
        "test_ready_wait_needs_a_cause_and_others_must_not_carry_one",
        "test_reserved_entity_is_accepted_by_the_entity_check",
        "test_schema_rejects_unknown_fields",
        "test_unknown_entity_is_an_error",
        "test_variant_without_a_base_must_differ_from_its_base",
        "test_weight_must_be_positive",
        "test_window_must_lie_inside_the_file",
        "test_window_must_lie_on_segment_boundaries",
    },
}

# The tests that read the daemon replaced in sub-task 14.10 (its spec, decision 17): the config schema under
# daemon/tools/schedconfig/, gone with the conditions and the options that wrote a configuration.
REPLACED_DAEMON = "reads the daemon's config schema, removed with the daemon 14.10 replaced; removed or rewritten in 14.11"
AWAITING_14_11_DAEMON = {
    "test_boot_defaults.py": {
        "test_ostep_is_the_composition_of_the_daemons_schema_defaults",
    },
}


def pytest_collection_modifyitems(config, items):
    for item in items:
        if item.originalname in AWAITING_14_11.get(item.path.name, ()):
            item.add_marker(pytest.mark.skip(reason=REMOVED_DRIVER_TABLE))
        elif item.originalname in AWAITING_14_11_WORKLOAD.get(item.path.name, ()):
            item.add_marker(pytest.mark.skip(reason=CHANGED_WORKLOAD))
        elif item.originalname in AWAITING_14_11_DAEMON.get(item.path.name, ()):
            item.add_marker(pytest.mark.skip(reason=REPLACED_DAEMON))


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
