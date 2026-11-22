# experiments

A per-experiment spec is the pre-registration of one experiment as data the harness executes: which conditions, how many seeds, which boot defaults, which files judge and which only report, which guard failures are exempt and why, which reporting lines the report carries, which bytes of the scoring spec, guard spec, driver table, and dataset it was written against, and the criterion that turns scores into a verdict. The runner reads the generic part as its run matrix; the RQ0 gate evaluator reads the whole file. Every judgement the evaluator applies is in the spec, never a constant in code.

`rq0-gate.yaml` is the RQ0 gate spec, committed 2026-09-12. `rq0-second-gate.yaml` is the second RQ0 gate spec, the gate asked again on the calibrated driver table, committed 2026-11-21 at its first pin, before any tuning run (sub-task 12.3; `../CHANGELOG.md`, 2026-11-21): it carries the first gate's judging files and criterion, pins the driver table by its path alone until its final pin, and states what each pin may hold. `rq0-config-search.yaml` is the configuration search's search spec, the search the RQ0 gate spec's statement `failure-procedure` names, committed 2026-11-21 before any search run (`79608bff`); its schema is `schema/search-spec.schema.json`, and `tools/search.py` runs it. `calibrated-table-tuning.yaml` is the tuning procedure, the calibrated driver table tuned per row on the driver table tuning set (`dataset/build.tuning-set.manifest.json`), committed before any tuning run (sub-task 12.4; `../CHANGELOG.md`); its schema is `schema/tuning-procedure.schema.json`, its record's `schema/tuning-record.schema.json`, and `tools/tune.py` runs it. Only pre-registered experiments live here; the smoke run generates its spec in a temporary directory and discards it.

`rq0-gate/` holds the RQ0 run's report (2026-11-18; `docs/rq0-run-record.md`): `report.json.gz`, the report gzipped; `report.md`, its rendering; `runs.sha256.csv`, every run's trace hash and records hash. `rq0-gate/post-hoc/` holds the run's post hoc reading, not its verdict: the run's aggregates re-scored with the oracle's improvement read with its sign and the report rendered again, `report.json.gz` and `report.md` (sub-task 11.1; `../CHANGELOG.md`, 2026-11-18). `rq0-config-search/` holds the search's report (2026-11-21; `docs/rq0-run-record.md`, "The failure procedure"): `report.json` and `report.md`, its schema `schema/search-report.schema.json`; `points.csv`, every term of every point, the file the report is read from again; `runs.sha256.csv`, every run's trace hash and records hash.

## Anatomy of a spec

```yaml
experiment: rq0-gate
conditions: [fixed, random, oracle]
telemetry: [focus]                              # the shapes shown to the recognizer: every condition under each; the criterion judged on the first (9.17)
seed_count: 100                                 # seeds 1..N for every condition that draws
boot_defaults: {primary: ostep, alternatives: [ostep-slice-500us, …]}
files: {judging: [...], reporting: [...],
        select: [{manifest: return-grid, where: {split: measurement}}]}   # files chosen from a generated set's manifest by its axes (9.21); added to reporting
layer1_exclusions: [...]                        # derived from pre_committed_miss over the expanded list; the lint checks it
guard_exemptions: [{guard, workload, conditions, reason}]
reporting_lines: [{type: sensitivity, …}, {type: floor_band, …}, {type: g_band, …}, …]
shed_order: [chain_scale, segment_length, …]    # optional: the axes the cost response may shed, first shed first (12.3)
statements: [{id, text}]                        # pre-registered text, echoed verbatim into the report
pins: {scoring_spec, guard_spec, driver_table, dataset,    # path + sha256; the driver table by path alone at a first pin
       driver_table_alternatives: {floor-0.2: {path, sha256}, …},   # the cap band's tables (10.1)
       generated: {return-grid: {path, sha256}},          # one pin per generated set's manifest a selection or a line reads (9.21)
       simulator: {version}, daemon: {version}}             # the version strings the integration gate passed on (10.2); optional
criterion: {type: k_of_n_gap, k: 13, g: 0.5, reference: oracle, compared: random, seed_statistic: mean}
```

The two program pins carry a version string alone, `simulator@<12 hex>` and `daemon@<12 hex>` (`make -C simulator/src version`, `make -C daemon version`): the runner refuses to run before any invocation when its machine configuration names another. The mocks' specs and the generated smoke spec carry none.

**A first pin** (since 2026-11-21, sub-task 12.3): a spec may pin its driver table by its path alone, `driver_table: {path: …}`, before the table exists. The lint accepts it and says the spec is at its first pin; the runner and the evaluator refuse it. The final pin adds the table's SHA-256, and `tools/pin_diff.py` compares the spec against the commit that added it, every difference classified as one of the four things the final pin may touch — the table's SHA-256, a program's version string, a guard exemption appended with its reason, a reporting line shed for cost — or outside them.

**The cost response's shed order** (12.3): `shed_order` names the axes whose lines may be shed — a variant line's `axis`, `trace_replay`, `boot_default` for the sweep — and a shed line carries `not_run: {cost_evidence}`. Its runs are removed whole, its variant files from `files.variants` or the sweep's points from `boot_defaults.alternatives`; an axis is shed with every line on it and only after every axis before it, which the lint checks. The evaluator prints a shed line as not run, with its cost evidence.

The RQ0 gate spec's `statements` carry the reason behind every number in it: the judging rule and the re-entry condition for two files, the executor assumptions pending confirmation, the groundings of g, K, and N, the link of the claims chain each reading tests, the prior table's duplicate structure, the cap band's tables, the design of the boot-default sweep, the failure procedure, and the held-out-rows pre-registration. Read them before reading the numbers. The second RQ0 gate spec's statements carry those it takes from the first, each carried, narrowed, redefined or dropped as its statement `carried-dropped-redefined` lists, and its own: the second asking, the programs and the three corrections, what decides a pass, the two pins, the deviations, the cost response, the C2 pair guard's conditional exemption, what a fail and what an `invalid` verdict lead to.

## The criterion and the lines

`k_of_n_gap` is RQ0's criterion: at least K judging files show a gap of at least g, the gap being one minus the compared condition's seed-mean score over the reference's. A failed non-exempt guard on a run the criterion reads makes the verdict `invalid` instead of pass or fail.

Reporting lines are typed and each has a function in the evaluator: `sensitivity` recomputes the verdict count under each alternative boot default and prints the reason per point; `floor_band` and `g_band` recompute it under a band of latency floors and of gap thresholds at scoring time; `seed_standard_error` prints the precision the seed count bought, per file; `exclusion_accuracy` and `layer1_headline` read the grades file; `random_beats_oracle` flags files where the compared mean exceeded the reference; `note` binds a pre-registered sentence to one workload.

Five more since 2026-10-09 (sub-task 9.14, decisions 10 and 12) read **variant files** — rebuilt judging files listed under `files.variants`, run under the primary boot default alone and never judged, pinned through `pins.variants` by their manifests: `variant_set` recomputes the verdict count with each named judging file's gap taken from its variant (the venue factor, the chain scale, a segment length, the carried half-widths at a bound); `trace_replay` compares each named file's gap with its rebuild on a measured wake sequence and reports agreement under a tolerance; `bounding_pair` reports two files that differ in one task's declared class alone; `input_wake_count` prints, per judging file and interaction-latency term, the number of observations its P99 rests on (an `input_latency` term's keystrokes); `longest_wait` prints each run's longest `ready_wait` against the starvation floor and flags any past the reopen point.

Since 2026-10-13 (sub-task 9.21) a spec may **select files from a generated set** instead of listing them: `files.select` names a manifest pinned under `pins.generated` and a condition on the manifest's grid records — `split: measurement` for the return grid's or the flap-stress set's measurement half, `form: focus` for one form of the transition grid, `tier: 5` for one rung of the ladder — and the runner, the lint and the evaluator expand it to ids before anything else runs; the selected files join `reporting` (every generated file is reporting material) and the Layer-1 exclusion lint runs over the expanded list. A selected file's compiled artifact is read from `dataset/build/` through the manifest, and its scoring terms come from the scoring spec's generated-layer rule, not from an entry. The same manifest's record is where a reporting line finds a file's axes, by `workload_id`; the records keep their columns. One more line, `flip_cost`, prints per recognizing run the configuration changes the daemon applied, those on a query graded config-incorrect, the per-switch excess summed over the wrong switches into MLFQ, and the file's score — the hold-time plan's step-1 measurement (`_dev/docs/plan/jioh/hold-time-and-hysteresis.md`). The RQ0 gate spec uses none of these: its lists stay explicit.

Two more since 2026-11-01 (sub-task 10.1): `headroom_count` prints the number of judging files with headroom under the primary — the oracle improving on fixed on at least one term — and whether it is zero, the reading of link 2 of `docs/research-claims.md`'s chain that the RQ0 gate spec's statement `claim-links` names; `cap_band` recomputes the verdict count under **alternative driver tables** pinned under `pins.driver_table_alternatives` — the runner re-runs every condition but fixed on the judging files under each, the daemon reading the alternative's file, their rows labelled `<role>@<stem>` in the `table` column, and the evaluator reads each table's gaps from its own runs — the RQ0 gate spec's three tables moving the unwanted rows' floor to the wanted rows' values (statement `cap-band`).

One more since 2026-11-21 (sub-task 12.3): `table_structure` reads the pinned driver table's bytes and the judging files' compiled ground truth through the pinned dataset manifest, no score: the table's number of distinct default configurations and, per judging file, the row its scored segment maps to — the segment holding every windowed term's window, or the file's one segment — and how many of the table's rows compose the same default configuration as that row. `random_beats_oracle` takes an optional `reason`. The second RQ0 gate spec reads both; it has no `cap_band` line. Its criterion also names `label_pairs`, each judging file mapped to the file across its label-varying pair: a judging file whose two rows — the two files' labels on the first segment where they differ — compose byte-identical default configurations on the pinned table counts as not meeting g, its gap rows marked `rows_identical`.

## The report

`schema/report.schema.json` is the shape of the one machine-readable report per experiment run: header, verdict and its detail, per-file gaps with every per-seed score beside the mean, every scored run, the provenance breakdown, every guard result, the statements, and the lines. `report.md` beside it is rendered from the JSON and never edited by hand; paper tables come from the JSON. A post hoc reading of a run already reported carries `post_hoc`, the reading it is and the changelog entry behind it, and its rendering heads with it in place of a verdict.

## Commands

```
python3 tools/experiment_lint.py [--spec experiments/rq0-gate.yaml]      # schema, files against the build, terms, registries, pins — an executed spec's as notes; a search spec by the search's lint
python3 tools/evaluate.py --spec … --aggregates … --scores … --guards … --grades … --out-report report.json --out-render report.md [--post-hoc TEXT]
python3 tools/run.py --spec experiments/rq0-gate.yaml --machine runner.yaml   # the whole matrix, then evaluate
python3 tools/search.py --spec experiments/rq0-config-search.yaml --machine runner.yaml [--checks-only | --read-only]   # the checks, every point, the reading, the route, the report
python3 tools/pin_diff.py --spec experiments/rq0-second-gate.yaml [--first-pin REV]   # the final pin against the first-pin commit
python3 tools/tune.py --procedure experiments/calibrated-table-tuning.yaml --machine runner.yaml [--smoke | --read-only | --lint]   # the boot-default smoke, the tuning run, the record and the calibrated table
python3 tools/tune.py --procedure experiments/calibrated-table-tuning.yaml --read-only --points-dir experiments/calibrated-table-tuning   # the table re-read from the committed copies, held against its bytes
```

`evaluate` exits 0 on pass, 2 on fail or invalid, and 1 on a refusal: a pin mismatch or an incomplete run set writes nothing. Changing a frozen file means a new pin here and an entry in `../CHANGELOG.md` first.
