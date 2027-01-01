# The RQ0 run

> Status: record · Created 2026-11-18 · Updated 2026-12-11

The record of the RQ0 run: the full matrix of the RQ0 gate spec (`harness/experiments/rq0-gate.yaml`) on the gated simulator and the real daemon, run once, cold, and its verdict read after the blind reading (sub-task 10.5, `_dev/docs/spec/jioh/task-10.5-the-rq0-run.md`). A rerun is appended below, and the second RQ0 gate run, on the calibrated table, in its own dated section at the end, with a finding after its opening, the route change after it, the gate asked a third time, where the audit placed the cause, the correction, rule B1 judged again, and the third RQ0 gate spec's first pin.

## The outcome

- **Verdict: fail, provisional.** At the primary, 6 of the 19 judging files met the criterion — a gap of at least g = 0.5 between the `random` seeds' mean and the `oracle` reference — against K = 10. The runner's exit code was 2.
- **A range over g.** The count moves inside the g band: 10 of 19 at g = 0.25 (pass), 8 at 0.33, 6 at 0.5 and 4 at 0.67 (fail). The verdict is reported as a range over g (the RQ0 gate spec's statement `g-grounding`).
- **The re-measurement contingency fired.** The carried-half-width line at the lower bound moves `c7-ml-train` across g (gap 2.512 at the primary, 0.000 at the bound), 5 of 19 met; at the upper bound 6. The verdict over that axis is the range 5 to 6, fail. The entry whose value moved it is re-measured at the count the statement `re-measurement-contingency` fixes, by a harness changelog entry and a second bless, in a later phase; the corner line moves every carried value the file holds at once, and which entry moved it is not yet identified. The result is not final until that re-measurement.
- **Link 2 stands.** Under the primary, 17 of the 19 judging files have headroom; the headroom-count line falsifies link 2 at 0.

## The run

| | |
|---|---|
| machine | the home M1 Pro, 16 GB; `workers` 4, `heavy_workers` 1, `heavy_mb` 50 (the smoke's) |
| commit | `6086e7e1` |
| RQ0 gate spec | SHA-256 `9cfad697e75b…`; the pins as the report lists them |
| programs | `simulator@0d323c84470a`, `daemon@62c71f0d2de0` — the integration gate's (2026-11-14) |
| N | 100 seeds per drawing condition |
| runs | 19,425; 37,863 program invocations executed, 987 from the execution cache, cold |
| started | 2026-11-16T08:57:02+0900 |
| the last run | 2026-11-18T03:10:48+0900 — 152,010 s of runs |
| the end stages | aggregates and scores 3,657 s, guards 2,491 s, grades 3,310 s, report 2,076 s |
| finished | 2026-11-18T06:23:03+0900 — **45 h 26 min** of wall time, against the projection's upper 50.33 h and the phase's budget of 80 h |
| disk | 325.9 GB free at the start, 71.5 GB at the finish (254.4 GB fewer), against the projection's mean 243.7 GB and upper 273.5 GB; `runs/rq0-gate` and `runs/.cache` 229 GB; `aggregates.csv` 73.37 GB against 73.19 GB projected |
| the blind reading | 06:23 to 06:58, clear |
| opened | 2026-11-18T11:14:21+0900 |

The projection is the 10.4 record's (`_dev/research/jioh/task-10.4-cold-smoke-and-cost-response/README.md`).

**N and the changelog entries behind the run.** N = 100 by the statement `n-grounding` — the worst-case sampling error of the seed mean, 0.05, one tenth of g; a single-row configuration undrawn in N seeds below 5 % from N = 95. The harness changelog's entries of 2026-11-15: the end stages reading the aggregates a run at a time; the cost response — the cost carried at N = 100, the C2 pair guard exempt on the C2 pairs' `oracle` runs under the cap band's tables, the longest-wait line's reopen condition leaving `ostep-slice-100000us` out, the starvation guard's two causes stated; before the RQ0 run — the wait check's rule in the statement `sensitivity-lines` and the `random` reading and N confirmed by 박이안 (statement `random-reading`).

**Starts and stops.** One start and one stop, the finish; no failed run, no run flagged slow, no interruption.

**Beside the run.** VS Code with the conversation the run was started from, and Spotify, throughout; a second VS Code window from about 22:11 on 2026-11-17, the swap in use rising from none at the start to 2.58 GB, 38 % of memory free, at 22:18 (1.86 GB and 66 % at 03:59 on 2026-11-18); AhnLab V3's `v3svc` at about a third of one core; a `docker-sandbox daemon` from about 12:00 on 2026-11-17, not started by 인지오, near zero CPU. At the start 78 % of memory was free and no swap in use.

## The blind reading

Read before the report, the verdict line and the exit code (`_dev/research/jioh/task-10.5-the-rq0-run/blind_reading.py`).

- **The guard table on the 1,938 runs the criterion reads** — each judging file's `fixed` run under the primary, its `oracle` run and its 100 `random` seeds: no non-exempt failure.
- **The longest-wait line's reopen condition**: no judging file's run past 15 s under a boot default it reads.
- **`simulator/tools/wait_check.py` on every trace** (2,110 s): on the criterion's runs no unread wait past 15 s.

Outside the criterion's runs, recorded with their runs: 110 `starvation_floor` failures — 4 on judging files' `fixed` runs under `ostep-slice-100000us` (`c1-ml-train`, `c1-transcode`, `c7-ml-train`, `c7-transcode`), 105 on the chain-scaled variants of `c2-p2a` and `c2-p2b` and on `c3-evening` (the `oracle` run and 20 `random` seeds each), 1 on `c3-creation` under `ostep-slice-100000us`; 101 `tick_count` failures on `c4-compile` (44 seeds) and `c6-dual` (57); the 9 exempt rows, 8 `c2_pair` and 1 `provenance_share`; 225 unread waits past 15 s — 98 after a preemption on `c6-dual` (16.0–22.7 s), 104 open at the end on the chain-scaled variants of `c2-p2a`, `c2-p2b` and `c7-gaming` (26.4 s), 21 on `c3-evening` (240.0 s), and two on `fixed` runs under `ostep-slice-100000us` (`c2-p1a` 38.7 s, `c7-ml-train` 205.0 s).

## The verdict's files

Under the primary; the reference is the `oracle` file score, the mean the `random` seeds', the gap one minus the mean over the reference.

| judging file | reference | `random` mean | gap | meets g | headroom |
|---|---|---|---|---|---|
| `c2-p1a` | 1.500 | 0.935 | 0.377 | no | yes |
| `c2-p2a` | 1.500 | 0.700 | 0.533 | yes | yes |
| `c2-p2b` | 1.000 | 0.200 | 0.800 | yes | yes |
| `c2-p3a` | 1.500 | 2.890 | −0.927 | no | yes |
| `c1-compile` | 2.000 | 2.272 | −0.136 | no | yes |
| `c1-ml-train` | 1.500 | 0.585 | 0.610 | yes | yes |
| `c1-render` | 1.500 | 1.724 | −0.149 | no | yes |
| `c1-transcode` | 1.500 | 4.616 | −2.078 | no | yes |
| `c7-browsing` | 1.000 | −0.121 | 1.121 | yes | yes |
| `c7-office` | 1.000 | −0.176 | 1.176 | yes | yes |
| `c7-dev` | 1.000 | 0.746 | 0.254 | no | yes |
| `c7-photo` | 1.000 | 1.000 | 0.000 | no | no term |
| `c7-meeting` | 1.000 | 0.721 | 0.279 | no | yes |
| `c7-gaming` | 1.000 | 0.573 | 0.427 | no | yes |
| `c7-video-edit` | 1.000 | 0.905 | 0.095 | no | yes |
| `c7-compile` | 1.000 | 0.931 | 0.069 | no | yes |
| `c7-ml-train` | 1.000 | −1.512 | 2.512 | yes | yes |
| `c7-render` | 1.000 | 1.000 | 0.000 | no | no term |
| `c7-transcode` | 1.000 | 0.877 | 0.123 | no | yes |

`random_beats_oracle` flags the four files whose gap is negative: `c2-p3a`, `c1-compile`, `c1-render`, `c1-transcode`.

## The reporting lines

The verdict count beside the primary's 6 of 19:

| line | values | count of 19 | verdict |
|---|---|---|---|
| boot-default sweep | the top slice at 0.5, 0.7, 1.2, 2, 5, 7, 12, 20, 30 ms | 4, 5, 5, 6, 3, 4, 9, 3, 6 | fail at every point |
| | 100 ms | — | not read: failed guards on the runs it reads |
| g band | 0.25, 0.33, 0.5, 0.67 | 10, 8, 6, 4 | pass at 0.25, fail above |
| floor band | 500, 1,000, 2,000, 5,000 µs | 6, 6, 6, 4 | fail |
| cap band | the unwanted rows' cap at 0.05, 0.2, 0.333, 0.5 | 6, 6, 7, 7 | fail |
| venue factor | ×0.8, ×1.25 | 7, 5 | fail |
| chain scale | ×1.2, ×1.4 | — | not read: `starvation_floor` failing on `c2-p2a@chain-x1.2`'s and `c2-p2a@chain-x1.4`'s `oracle` runs |
| first segment's length | 30 s, 120 s | 6, 7 | fail |
| carried half-widths | the lower bound, the upper bound | 5, 6 | fail; the re-measurement contingency fired |

- **Headroom count**: 17 of 19; `c7-photo` and `c7-render` have no headroom on their one term.
- **Seed standard error**, as a share of the reference: 0 to 0.337; above 0.05 on `c7-ml-train` 0.337, `c1-transcode` 0.219, `c7-browsing` 0.195, `c7-office` 0.141, `c2-p3a` 0.071, `c1-ml-train` 0.052.
- **Trace replay**: agreement false, tolerance 0.17 — `c2-p1a` 0.377 against 0.367 and `c7-meeting` 0.279 against 0.261 agree; `c7-browsing` 1.121 against 0.475 crosses g, `c7-dev` 0.254 against 0.000 differs past the tolerance. Stated beside the verdict as the compiled streams' ordering threat (the statement `sensitivity-lines`).
- **Bounding pair**: `c2-p2a` 0.533, meets g; `c2-p2a-idle` 0.000, no headroom on every term; the difference −0.533.
- **Longest wait**: 320.3 s, `c1-ml-train`'s `fixed` run under `ostep-slice-100000us`; no judging file's run past the reopen point under the boot defaults the condition reads.
- **Layer 1** (the grades file): `oracle` balanced accuracy 1.000 on the attribute, 177 graded queries over 114 files; `random` 0.508 on the attribute, 0.163 configuration correct, 0.066 mode accuracy, pre-committed misses excluded.
- **Input wake count**: the observations an interaction-latency P99 rests on, 49 (`c7-dev`) to 1,014,792 (`c1-transcode`).

## The files

- The report: `harness/experiments/rq0-gate/report.json.gz` (its uncompressed bytes' SHA-256 `309a13b4158454fbf2d0b64c5634176e964acfa19681bafaef05f76b01070206`) and `report.md` (`4a7ba21b736bd5de51b5c911ae9e571f61f0f1db28c7a0b7a7ce564b802b59ee`).
- The hash manifest: `harness/experiments/rq0-gate/runs.sha256.csv` — every run's trace hash and records hash, 19,425 lines.
- The run's operational record: `_dev/research/jioh/task-10.5-the-rq0-run/` — the launcher, the blind reading and the hash manifest's scripts; under `run/`, the start and the stop, the log, the run and stage times, the verdict line and the exit code, the blind reading's output, the opening.
- The run's outputs stay on disk, `runs/rq0-gate` and `runs/.cache`, through Phase 10's close.

## Reruns

None.

## Corrections

### 2026-11-18 — the scorer's sign (sub-task 11.1)

The run was scored with the oracle's improvement over `fixed` taken without its sign: a term was no headroom only when that improvement was under the aggregate's floor in size, so a term whose oracle was worse than `fixed` by the floor or more formed a share of inverted sign, and a condition better than `fixed` there scored below zero (`harness/CHANGELOG.md`, 2026-11-18). 58,140 of the run's 182,784 term rows are such terms; at the primary, a term of nine judging files. On `c7-ml-train` the editor's input-latency P99 is 7.194 s under `fixed` and 8.021 s under `oracle`; the `random` seeds' mean of −1.512 and the gap of 2.512 that met g are the inversion, `random` beating `oracle` there. On `c1-ml-train` the hog's turnaround is 2.958 s longer under `oracle` than under `fixed`.

The verdict above stands as run: fail, 6 of 19, provisional (`_dev/docs/spec/jioh/phase-11-rq0-failure-procedure-diagnosis.md`, decision 2). The re-measurement contingency fired under the scorer as run, and the entry that moved `c7-ml-train` is found under that rule (the same spec, decision 6).

**The post hoc reading**, not a verdict: `harness/experiments/rq0-gate/post-hoc/` — `report.json.gz` (its uncompressed bytes' SHA-256 `b4bc62393cd06e1497bd3d31d41fdf2503292e7496fb6e8ae945d6e933737753`) and `report.md` (`85469416ae6e0d4b5e5200668d8483cb2f495d5980280cd5bb3d197a07eb6a16`). The run's aggregates are re-scored under the fixed rule — a term whose oracle is worse than `fixed` by the floor or more is no headroom, at share 1, marked *oracle worse than fixed* — and the whole report rendered again with the run's own guards and grades.

- **4 of 19** judging files meet g at the primary: `c2-p2a`, `c2-p2b`, `c7-browsing`, `c7-office`. `c7-ml-train` has no headroom, gap 0.000; `c1-ml-train`'s gap is 0.468, its hog term at share 1.
- **12 of 19** have headroom. `c7-dev`, `c7-video-edit`, `c7-compile` and `c7-ml-train` have their one term oracle worse than fixed, and `c1-render` one of its two, the other under the floor; with `c7-photo` and `c7-render`, seven files have no headroom on any term.
- `c2-p3a`, `c1-compile`, `c1-transcode` and `c1-ml-train` have one term oracle worse than fixed beside one with headroom. `random` still beats `oracle` on the first three — gaps −0.613, −0.071, −2.011; `c1-render` is no longer flagged.

| line | the run | post hoc |
|---|---|---|
| g band, 0.25, 0.33, 0.5, 0.67 | 10, 8, 6, 4 | 8, 7, 4, 3 — fail at every point |
| boot-default sweep, 0.5, 0.7, 1.2, 2, 5, 7, 12, 20, 30 ms | 4, 5, 5, 6, 3, 4, 9, 3, 6 | 4, 5, 5, 5, 3, 3, 7, 3, 3; 100 ms not read, as in the run |
| floor band, 500, 1,000, 2,000, 5,000 µs | 6, 6, 6, 4 | 4, 4, 4, 2 |
| cap band, 0.05, 0.2, 0.333, 0.5 | 6, 6, 7, 7 | 4, 4, 4, 5 |
| venue factor, ×0.8, ×1.25 | 7, 5 | 5, 4 |
| chain scale, ×1.2, ×1.4 | not read | not read, the same failed guards |
| first segment's length, 30 s, 120 s | 6, 7 | 4, 5 |
| carried half-widths, the lower bound, the upper bound | 5, 6 | 4, 4 — neither bound moves the count |
| headroom count | 17 of 19 | 12 of 19 |
| `random` beats `oracle` | `c2-p3a`, `c1-compile`, `c1-render`, `c1-transcode` | `c2-p3a`, `c1-compile`, `c1-transcode` |
| trace replay | agreement false; `c7-dev` 0.254 against 0.000 | agreement false; `c7-dev` 0.000 against 0.000; `c7-browsing` 1.121 against 0.475, crossing g, as in the run |
| seed standard error above 0.05, as a share of the reference | `c7-ml-train` 0.337, `c1-transcode` 0.219, `c7-browsing` 0.195, `c7-office` 0.141, `c2-p3a` 0.071, `c1-ml-train` 0.052 | `c1-transcode` 0.214, `c7-browsing` 0.195, `c7-office` 0.141, `c2-p3a` 0.072 |

Unchanged: the guards, the longest wait, Layer 1, the exclusion accuracy and the input wake count, which read no score; the bounding pair (0.533, 0.000, −0.533), whose two files have no term oracle worse than fixed. The script and its summary: `_dev/research/jioh/task-11.1-the-scorers-sign-rule/`.

### 2026-11-20 — the fork-slot wait (sub-task 11.2)

The run's simulator, `simulator@0d323c84470a`, kept rule B1's counter across a fork-slot wait — B1 puts a task in the batch class from one full slice of CPU since its last voluntary block to its next one. A FORK that found `fork_cap` reached blocked its task without resetting that count, where a WAIT on its children resets it (`docs/memos/2026-09-09-batch-class-rule-for-the-simulator.md`, its 2026-11-19 correction). An orchestrator stayed in the batch class across those waits — `make` in `c1-compile` and `c7-compile`, 17,004 and 5,639 of them in the two files' `oracle` runs. Fixed as the simulator's stage AF, `simulator@841dc81131cb` (`docs/memos/2026-11-19-simulator-changes-by-jioh.md`). None of 11.2's fifteen cases — a judging file's term on which `oracle` is worse than `fixed` by the floor or more — is a defect; each is a property of the configuration (`_dev/research/jioh/task-11.2-the-degraded-oracle/cases.md`).

The verdict above stands as run.

**The criterion's 1,938 runs on the fixed simulator**, not a rerun of this run: a throwaway copy of the RQ0 gate spec pinning `simulator@841dc81131cb`, the criterion's runs with `c2-p1b` and `c2-p3b` beside them, which the C2 pair guard on `c2-p1a` and `c2-p3a` reads, scored under the fixed sign rule.

- `c1-compile` and `c7-compile` change, 101 of each file's 102 runs — the `oracle` run and the 100 `random` seeds. Their `fixed` runs and the other 17 files' runs are identical to this run's: the traces with the header line left out, the records with `sim` and `source_sha256` left out.
- At the primary the same nine terms have `oracle` worse than `fixed`; none new, none vanished. `c1-compile`'s editor input-latency P99 under `oracle` is 363.144 s against 361.025 s.
- 4 of 19 meet g, the post hoc reading's four. Every gap is the post hoc reading's but `c1-compile`'s, −0.069 against −0.071.

The comparison: `_dev/research/jioh/task-11.2-the-degraded-oracle/rerun-compare.json`.

### 2026-11-21 — the re-measurement (sub-task 11.3)

The re-measurement the statement `re-measurement-contingency` names (`_dev/docs/spec/jioh/task-11.3-the-re-measurement.md`): the entry whose carried value moved `c7-ml-train` across g found, re-measured at a count fixed before its campaign, and folded in by a harness changelog entry and a second bless (`harness/CHANGELOG.md`, 2026-11-21).

**The finding**, on the run's programs — `simulator@0d323c84470a` and the harness of commit `6086e7e1`, the scorer as run. `c7-ml-train` was built with each of the four carried values it holds at the lower bound of its interval, one at a time, and given the criterion's 102 runs; the editor's input-latency P99 at the primary:

| build | `fixed` P99 (µs) | `oracle` P99 (µs) | gap |
|---|---|---|---|
| nothing moved — the run's `c7-ml-train` | 7,194,480.40 | 8,020,875.92 | 2.512 |
| `code-editor`'s `utility/libuv-worker` gap table at −5.63 % | 7,194,480.40 | 8,020,866.04 | 2.496 |
| `code-editor`'s `utility/libuv-worker` run table at −2.36 % | 7,194,480.40 | 8,020,875.92 | 2.509 |
| `cpu-batch`'s `python3` runs between voluntary blocks at −27.3 % | 8,020,850.48 | 8,020,875.92 | 0.000 |
| `cpu-batch`'s `python3` block per run at −10.8 % | 7,194,480.40 | 8,020,875.92 | 2.506 |
| all four moved — the run's `c7-ml-train@corner-low` | 8,020,840.08 | 8,020,865.52 | 0.000 |

The two controls reproduce the run's score rows and gap rows in every field. The training run's runs between voluntary blocks moves the file across g alone: `fixed` comes within 25.44 µs of `oracle`, under the 1,000 µs floor, and the term has no headroom. The entry found is `cpu-batch`'s `python3`.

**The campaign**, `meas-ci:background:2026-11-20`: 107 fresh repeats of the 9.10 campaign's job, PyTorch's basic MNIST example, on the AMD EPYC 7763 — the count the stability rule projected at the pool as carried. The runners had moved to kernel `7.0.0-1017-azure`, transparent huge pages `madvise` by default, and the runner's agent `provjobd` ends thousands of the training run's waits a job; the job writes `always` before the run, and each wait the agent ends is folded into the run it interrupts (`_dev/research/jioh/task-11.3-the-re-measurement/campaign/method.md`, §5). The raw records are the release `meas-ci-background-2026-11-20`.

| value | the 9.10 campaign, 6 repeats | 11.3, 107 repeats |
|---|---|---|
| run between voluntary blocks | 69.49 s ±27.3 % | 55.27 s ±5.89 % |
| block per run | 311.5 µs ±10.8 % | 403.96 µs ±2.15 % |

Both values keep their exception class. The CPU total, held to the rule and carried as the 9.10 campaign measured it, read 1,413.843 s ±0.34 %, inside its interval. The second bless rebuilt the core set, the 78 sensitivity variants and the five generated sets; beyond the library's hash only files holding `python3` changed, and no demand moved.

**The closing.** The three judging files that hold `python3` — `c2-p1a`, `c1-ml-train`, `c7-ml-train` — rebuilt on the re-measured library, each with the criterion's 102 runs on the run's programs under the scorer as run, through a throwaway copy of the RQ0 gate spec holding them and `c2-p1b`; every guard passes, and no wait reaches 30 s. The other 16 judging files' rows are the run's: their artifacts changed in nothing but the library's hash.

| file | gap, the run | gap, re-measured |
|---|---|---|
| `c2-p1a` | 0.377 | 0.417 |
| `c1-ml-train` | 0.610 | 0.527 |
| `c7-ml-train` | 2.512 | 0.000 — `fixed` 8,020,850.48 µs against `oracle` 8,020,875.92, no headroom |

**The verdict, final in place of provisional: fail — 5 of 19 judging files meet g, against K = 10**: `c2-p2a`, `c2-p2b`, `c1-ml-train`, `c7-browsing`, `c7-office`.

**The post hoc reading at the re-measured value**, not a verdict: the same three files on the fixed programs — `simulator@841dc81131cb` and the scorer with its sign rule — beside the other 16 files' rows from the criterion's runs on those programs (the 2026-11-20 correction). 4 of 19 meet g, the post hoc reading's four: `c2-p2a`, `c2-p2b`, `c7-browsing`, `c7-office`. `c2-p1a` 0.377 → 0.417, `c1-ml-train` 0.468 → 0.390, `c7-ml-train` 0.000 → 0.000.

The record: `_dev/research/jioh/task-11.3-the-re-measurement/` — the finding (`finding.json`), the campaign (`campaign/`), the bless's report (`bless-report.json`) and the closing (`closing.json`).

## The failure procedure

### 2026-11-21 — the configuration search (sub-task 11.4)

The configuration search the statement `failure-procedure` names, after the fail (`_dev/docs/spec/jioh/task-11.4-the-configuration-search.md`): the search spec `harness/experiments/rq0-config-search.yaml`, committed before any search run (`79608bff`), run by the search tool `harness/tools/search.py` (`harness/CHANGELOG.md`, 2026-11-21). A point is one configuration applied where the oracle applies its row, the labels ignored: 470 configurations — MLFQ 288, LOTTERY 110, EDF 66, FIFO 6 — on ten files, 4,700 runs. The files: the three picks by the statement's rule on the corrected runs — `c7-transcode`, `c7-gaming`, `c1-transcode` — and the seven judging files with no headroom on every term, the statement's additional trigger for the table check.

**Route: the table is rewritten.** 8 of the 10 files are at finding 3, spread the prior table missed. The route is the same at every g of the band, 0.25 to 0.67, and under each of the ten alternative boot defaults.

| | |
|---|---|
| machine | the home M1 Pro; `workers` 4, `heavy_workers` 3, `heavy_mb` 50; an execution cache of its own |
| commit | `79608bff` |
| search spec | SHA-256 `a849e4dc453b…`; the pins as the report lists them — the second bless's dataset manifest, the prior table, the scoring spec, guard spec 1.4 |
| programs | `simulator@841dc81131cb`, `daemon@62c71f0d2de0` |
| runs | 4,700, every one built; no failed run |
| started | 2026-11-21T10:20:08+0900 |
| the checks | the twenty, reproduced by 10:22 |
| finished | 2026-11-21T15:41:35+0900 — 5 h 21 min of wall time; 71,112 s of runs summed |
| disk | `runs/rq0-config-search` 31 GB, its execution cache 9.8 GB |

**The checks.** Before the grid was read, on each file, the boot default's point reproduced the file's corrected `fixed` run and the row's point its corrected `oracle` run — 20 of 20. The row's point's trace is the `oracle` run's byte for byte. The boot default's point's trace is the `fixed` run's line for line with the configuration's own lines set aside (`meta`, `config_applied`, `x_config_pending`), and on `c1-transcode` and `c1-render`, whose oracle applies its row again at 2 s, the `x_mlfq_boost` line at that instant: a same-algorithm MLFQ entry restarts the boost timer (`docs/harness/metrics.md` §11 item 9). The scored terms equal the corrected scores' to six places.

**A point's quantity**: per scored term, its improvement over `fixed` divided by `fixed`'s value, signed, zero under the term's floor (1,000 µs for latency-type aggregates, 0.01 for fraction-type), weighted over the file's terms by the scoring spec's weights. **The findings**: 1, no two read points differ on a scored term by the floor or more; 3, the row's quantity is at most (1 − g) of the best point's, g = 0.5, and the best point is better than the row on a term by the floor or more; 2, neither.

| file | kind | finding | under the g band | under the boot defaults | row's quantity | best point | best's quantity | points out of the reading |
|---|---|---|---|---|---|---|---|---|
| `c7-transcode` | pick | 2 | 2 | 2–3 | 0.865 | `fifo-c0.2` | 0.988 | 20 |
| `c7-gaming` | pick | 2 | 2 | 2 | 1.000 | the row, `edf-s10000-c0.05` | 1.000 | 0 |
| `c1-transcode` | pick | 3 | 3 | 3 | 0.005 | `mlfq-s20000-b10000-q3-x2-c0.5` | 0.562 | 16 |
| `c7-dev` | the row worse | 3 | 3 | 3 | −2.200 | `mlfq-s10000-b10000-q3-x2-c0.95` | 0.684 | 0 |
| `c7-video-edit` | the row worse | 3 | 3 | 3 | −0.703 | `mlfq-s10000-b10000-q3-x2-c0.333` | 0.809 | 0 |
| `c7-compile` | the row worse | 3 | 3 | 3 | −0.495 | `mlfq-s100000-b100000-q3-x2-cnone` | 0.974 | 32 |
| `c1-render` | the row worse | 3 | 3 | 2–3 | −0.011 | `mlfq-s30000-b10000-q3-x2-c0.95` | 0.053 | 0 |
| `c7-photo` | the row changing nothing | 3 | 3 | 2–3 | 0.000 | `fifo-c0.333` | 0.356 | 0 |
| `c7-ml-train` | the row changing nothing | 3 | 3 | 3 | 0.000 | `fifo-c0.95` | 0.898 | 7 |
| `c7-render` | the row changing nothing | 3 | 3 | 3 | 0.000 | `mlfq-s10000-b10000-q3-x2-c0.05` | 0.944 | 0 |

A point's name gives its configuration: `mlfq-s<top slice, µs>-b<boost interval, µs>-q<queue count>-x<slice growth>-c<cap>`, `edf-s<residual slice>-c<cap>`, `lottery-s<slice>-w<batch share>-c<cap>`, `fifo-c<cap>`; `cnone` no cap.

- **The two files at finding 2.** On `c7-gaming` the row reaches a frame miss rate of 0 against `fixed`'s 1; all 66 EDF points reach it and no point of another algorithm. 3 of the prior table's 8 distinct configurations have a quantity at least the row's. On `c7-transcode` 23 of the 450 read points are above the row, the best 0.988; of the prior table's 8, the row alone.
- **Under the boot defaults**, a finding changes on three files: `c7-transcode` at finding 3 under the 30 ms top slice; `c1-render` at finding 2 under 100 ms; `c7-photo` at finding 2 under 0.5, 0.7, 1.2, 2, 5, 7 and 20 ms. Under 100 ms, `c7-transcode`, `c1-transcode` and `c7-ml-train` have no reading: the boot default's point there is out of the reading, as those files' `fixed` runs under `ostep-slice-100000us` failed `starvation_floor` in the RQ0 run.
- **Out of the reading**, 75 points on four files, each listed in the report with what it failed: on `c7-transcode` and `c1-transcode`, 7 each failing `starvation_floor` and the wait check and 13 and 9 the wait check alone — the video editor waiting 119 to 168 s, all MLFQ with the 10 ms boost interval or the 100 ms top slice, and FIFO; on `c7-compile`, 32 the wait check alone, a build job waiting 31.6 to 152.2 s under a cap; on `c7-ml-train`, 7 failing `starvation_floor` and the wait check, the editor waiting 288.0 s under no cap.
- **LOTTERY's draw.** With the LOTTERY points removed, the row's own kept, no file's finding changes.
- **The limits.** MLFQ's queue count and slice growth were moved one at a time, at the boot slice and boost interval under each cap, not crossed. The search ran at the primary boot default alone; no variant file was searched. The search is read-only: nothing it found is written into a table.

The report and the files beside it: `harness/experiments/rq0-config-search/` — `report.json` and `report.md`, `points.csv` (every term of every point, the file the report is read from again), `runs.sha256.csv` (every run's trace hash and records hash, 4,700 lines). The run's operational record and the scripts that read the results: `_dev/research/jioh/task-11.4-the-configuration-search/`.

### 2026-11-21 — the route change (sub-task 12.2)

The form of the route the configuration search named is changed (`_dev/docs/spec/jioh/phase-12-the-calibrated-table-and-the-second-rq0-gate.md`, decisions 2 and 3; `_dev/docs/spec/jioh/task-12.2-the-route-change.md`).

**The first verdict stands as run, final**: fail, 5 of 19 judging files against K = 10 (the 2026-11-21 re-measurement above).

**The route.** The table is rewritten as the calibrated table (`docs/data-contracts.md` §10), tuned once, per row, on a new generated tuning set that covers all 32 driver-table cells and is disjoint from the core set and its variants, by a tuning procedure committed before any tuning run. The RQ0 gate is re-asked on it. The second RQ0 gate spec is a file of its own beside `harness/experiments/rq0-gate.yaml`, pinned before any tuning run, and carries the first gate's 19 judging files and its criterion: K = 10 of 19, g = 0.5, N = 100 seeds, and `random` as one uniform draw over the 32 driver-table rows.

**What it is changed against.**
- The first RQ0 gate spec's statement `failure-procedure`, its clause (3): "spread the prior table missed means the table is rewritten". The clause is followed; the table is rewritten. The form of the rewrite, a table tuned on a tuning set, is one the statement does not name.
- Phase 12's first spec, committed in `308922a7` and removed on 2026-11-21: the prior table rewritten from reasons, with the nine judging files the configuration search did not run held out. That form is replaced by the calibrated table on a disjoint tuning set. Its sub-task, 12.1, is superseded; its driver table format change, the data contracts' §14 entry of 2026-11-21, is withdrawn, never in force (`fad870ba`); its two cases on the cap are kept as exploratory mechanism evidence in its working folder (`_dev/research/jioh/task-12.1-the-table-rewrite/cap-cases.md`).
- `docs/data-contracts.md` §10, where the prior table "runs the RQ0 gate and serves as the baseline of RQ5's fragility check": the second RQ0 gate's oracle runs on the calibrated table.

**The ground.** Phase 12's first spec stated (`308922a7`, decision 3) that all 19 judging files' results under the prior table were seen before the rewrite; the tuning set is disjoint from the core set and its variants, and the tuning procedure is committed before any tuning run.

**The configuration search read as RQ5's check of the prior table.** The configuration search's entry above stands as written. Beside it, the search is read as the third of the three checks `docs/research-proposal.md`'s RQ5 names — "how far each row sits from the best configuration a search can find for that situation" — on the prior table, for the rows the search's ten files exercise, under the limits that entry states: the primary boot default alone, no variant file searched, MLFQ's queue count and slice growth moved one at a time. Its reading is that entry's table, the row's quantity beside the best point's. It is not the first two of RQ5's checks — whether different rows of the table yield different configurations, and whether those configurations yield different metrics — and it is not a check of the calibrated table. RQ5's measured checks are outside Phase 12.

## 2026-11-29 — the second RQ0 gate run (sub-task 12.7)

The full matrix of the second RQ0 gate spec (`harness/experiments/rq0-second-gate.yaml`, at its final pin) on the calibrated table (`daemon/driver-table/calibrated.yaml`), run once, cold, its verdict read after the blind reading (`_dev/docs/spec/jioh/task-12.7-the-second-rq0-gate-run.md`).

### The outcome

- **Verdict: fail, final.** At the primary, 9 of the 19 judging files met the criterion — a gap of at least g = 0.5 between the `random` seeds' mean and the `oracle` reference — against K = 10. The runner's exit code was 2. `c7-compile`'s gap is 0.754, past g; its two rows compose one default configuration on the pinned table, so it counts as not meeting g (the criterion's `label_pairs`, statement `judging-set`).
- **A range over g.** 14 of 19 at g = 0.25 and 12 at 0.33 (pass), 9 at 0.5 and 8 at 0.67 (fail).
- **The re-measurement contingency did not fire.** The carried-half-width lines give 9 at the lower bound and 9 at the upper.
- **Link 2 stands.** Under the primary, 16 of the 19 judging files have headroom.
- **What the fail leads to** (statement `failure-procedure`): the fail is final for this gate; link 1 of `docs/research-claims.md`'s chain is reported as not shown on this dataset; the actual experiment does not open; what comes after is the team's decision. The read-only configuration search the statement names is owed, as a sub-task of the phase that follows.

### The run

| | |
|---|---|
| machine | the home M1 Pro, 16 GB; `workers` 4, `heavy_workers` 1, `heavy_mb` 50 (the 12.6 smoke's) |
| commit | `ef61cc67` |
| second RQ0 gate spec | SHA-256 `4e68ba0f3fab…`, the final pin, the bytes the 12.6 smoke ran; the pins as the report lists them — the calibrated table `c99e1f674c01…` |
| machine configuration | `_dev/research/jioh/task-12.7-the-second-rq0-gate-run/machine.yaml`, SHA-256 `8ffff5083959…` |
| programs | `simulator@841dc81131cb`, `daemon@62c71f0d2de0` |
| N | 100 seeds per drawing condition |
| runs | 13,668; 27,336 program invocations executed, none from the execution cache, no run's records from the results cache, cold |
| started | 2026-11-27T18:45:53+0900, detached from the tunnel, the machine held awake by the launcher |
| the runs | 121,320 s |
| the end stages | aggregates and scores 2,521 s, guards 1,573 s, grades 1,563 s, report 1,414 s |
| finished | 2026-11-29T06:26:00+0900 — **35 h 40 min** of wall time, against the projection's mean 28.36 h and upper 36.7 h |
| disk | 247.3 GB free at the start, 60.8 GB at the finish (186.5 GB fewer), against the projection's mean 173.8 GB and upper 200.0 GB; `runs/rq0-second-gate` 121 GiB and its cache 42 GiB (`du`); `aggregates.csv` 53.53 GB |
| the blind reading | 06:26 to 07:16, answered |
| opened | 2026-11-29T09:05:29+0900 |

The projection is the 12.6 record's (`_dev/research/jioh/task-12.6-the-pre-run-smoke-and-the-cost-response/projection.json`).

**Before the start.** The 12.6 smoke's outputs and cache deleted, on 인지오's word. The kill and the resume exercised on the short run through the run's launcher, the outputs identical byte for byte to an uninterrupted pass's; the blind reading run once on the smoke's outputs, answered (`_dev/research/jioh/task-12.7-the-second-rq0-gate-run/README.md`).

**The harness since the smoke.** A harness change is read as a change to what a run executes: the package `harness/tools/harness/`, as `harness_version()` hashes it, the entry script `harness/tools/run.py`, and the specs a run reads. From the smoke's commit `8bd24bd2` to the start's, the `harness` tree differs by the second RQ0 gate spec's final pin (the bytes the smoke ran), `harness/CHANGELOG.md`, and one file a run does not execute, `harness/tools/tests/test_second_gate.py`. The smoke was not rerun.

**Starts and stops.** One start and one stop, the finish; no failed run, no run flagged slow. The slowest run against its file's slowest in the smoke: 3.9 times (`c1-compile@venue-x0.8`), under the flag's 6. `c6-dual`'s 112 runs, one at a time in the heavy pool, 26.1 h, 546 to 1,560 s a run; peak memory 10,003 MB.

**Beside the run.** VS Code with its tunnel and the watching conversation, in which only prose under `docs/` and `_dev/` was edited; three Claude sessions of other projects (`a2ui-spectra`, `a2uiverse`, `heron`), left open on 인지오's word, what they ran not recorded; Spotify; AhnLab V3's `v3svc`. At the start 66 % of memory was free and 4.8 GB of swap in use; 47 % and 6.2 GB at 08:00 on 2026-11-28, 60 % and 7.0 GB at 20:17.

### The blind reading

Read before the report, the verdict line and the exit code (`_dev/research/jioh/task-12.7-the-second-rq0-gate-run/blind_reading.py`): guards and every wait at or over 15 s of `simulator/tools/wait_check.py`'s four kinds, 3,032 s with 6 workers.

- **On the 1,938 runs the criterion reads**: no non-exempt failed guard; no wait over 30 s and none of 15 s to 30 s of a kind other than `ready_done`.
- **Answered**: 25 `ready_done` waits of 15 s to 30 s, all on `c1-compile` — `build.j2770.rm` 15.6 s and `build.j2777.cc1` 15.5 s on the `oracle` run and 11 `random` seeds under `lottery-s100000-w0.9-cnone`, `build.j2445.as` 16.9 s on `random-99` under `lottery-s50000-w0.9-cnone`. Settled by 인경민's answer of 2026-11-27, no net (`docs/memos/2026-11-27-the-compile-wait-and-the-starvation-net.md`). The longest-wait line's reopen condition reads the same 13 runs.

Outside the criterion's runs, recorded with their runs: 73 `starvation_floor` failures — on judging files the `fixed` run under `ostep-slice-100000us` (`c1-ml-train`, `c1-transcode`, `c7-ml-train`, `c7-transcode`), and on `c3-creation`, `c3-evening`, `c6-dual` and the chain-scaled variants of `c2-p2a` and `c2-p2b`; 65 `tick_count` failures on `c4-compile` and `c6-dual`; the exempt `provenance_share` row on `c6-dual`'s `oracle` run; 4,619 waits at or over 15 s, 4,103 of them on `c6-dual`; those on a judging file all on its `fixed` run under `ostep-slice-100000us`.

### The verdict's files

Under the primary; the reference is the `oracle` file score, the mean the `random` seeds', the gap one minus the mean over the reference.

| judging file | reference | `random` mean | gap | meets g | headroom |
|---|---|---|---|---|---|
| `c2-p1a` | 1.500 | 0.862 | 0.426 | no | yes |
| `c2-p2a` | 1.500 | 1.500 | 0.000 | no | no term |
| `c2-p2b` | 1.000 | 0.090 | 0.910 | yes | yes |
| `c2-p3a` | 1.500 | 1.107 | 0.262 | no | yes |
| `c1-compile` | 2.000 | 1.173 | 0.414 | no — one configuration | yes |
| `c1-ml-train` | 1.500 | 0.807 | 0.462 | no | yes |
| `c1-render` | 1.500 | 1.083 | 0.278 | no | yes |
| `c1-transcode` | 1.500 | −1.081 | 1.721 | yes | yes |
| `c7-browsing` | 1.000 | −93.572 | 94.572 | yes | yes |
| `c7-office` | 1.000 | 1.000 | 0.000 | no | no term |
| `c7-dev` | 1.000 | −0.221 | 1.221 | yes | yes |
| `c7-photo` | 1.000 | 1.000 | 0.000 | no | no term |
| `c7-meeting` | 1.000 | −1.080 | 2.080 | yes | yes |
| `c7-gaming` | 1.000 | 0.133 | 0.867 | yes | yes |
| `c7-video-edit` | 1.000 | 0.033 | 0.967 | yes | yes |
| `c7-compile` | 1.000 | 0.246 | 0.754 | no — one configuration | yes |
| `c7-ml-train` | 1.000 | 0.295 | 0.705 | yes | yes |
| `c7-render` | 1.000 | 0.658 | 0.342 | no | yes |
| `c7-transcode` | 1.000 | 0.394 | 0.606 | yes | yes |

`random_beats_oracle` flags no file.

### The reporting lines

The verdict count beside the primary's 9 of 19:

| line | values | count of 19 | verdict |
|---|---|---|---|
| boot-default sweep | the top slice at 0.5, 0.7, 1.2, 2, 5, 7, 12, 20, 30 ms | 11, 11, 10, 11, 9, 9, 11, 11, 9 | pass at 0.5, 0.7, 1.2, 2, 12 and 20 ms; fail at 5, 7 and 30 ms |
| | 100 ms | — | not read: failed guards on the runs it reads |
| g band | 0.25, 0.33, 0.5, 0.67 | 14, 12, 9, 8 | pass at 0.25 and 0.33, fail above |
| floor band | 500, 1,000, 2,000, 5,000 µs | 9, 9, 9, 8 | fail |
| venue factor | ×0.8, ×1.25 | 12, 11 | pass |
| chain scale | ×1.2, ×1.4 | — | not read: `starvation_floor` failing on `random` seeds of `c2-p2a@chain-x1.2`, `c2-p2a@chain-x1.4`, `c2-p2b@chain-x1.2` and `c2-p2b@chain-x1.4` |
| first segment's length | 30 s, 120 s | 10, 9 | pass at 30 s, fail at 120 s |
| carried half-widths | the lower bound, the upper bound | 9, 9 | fail; the contingency does not fire |

- **Headroom count**: 16 of 19; `c2-p2a`, `c7-office` and `c7-photo` have no headroom on any term. A term whose oracle is worse than `fixed` past the floor, on seven judging files: `c2-p3a`, `c1-compile`, `c1-ml-train`, `c1-render`, `c1-transcode`, `c7-office`, `c7-photo`.
- **Table structure**: 13 distinct default configurations over the 32 rows.
- **Seed standard error**, as a share of the reference: above 0.05 on `c7-browsing` 16.073 (its seeds' scores from −399.85 to 1.000, the median 0.000), `c1-transcode` 0.297, `c7-meeting` 0.207, `c7-dev` 0.113, `c7-render` 0.068, `c7-video-edit` 0.063, `c7-ml-train` 0.055.
- **Trace replay**: agreement false, tolerance 0.17 — `c2-p1a` 0.426 against 0.423 agrees; `c7-dev` 1.221 against 0.463 crosses g; `c7-browsing` 94.572 against 285.984 and `c7-meeting` 2.080 against 8.092 on the same side of g, past the tolerance. Stated beside the verdict as the compiled streams' ordering threat (statement `sensitivity-lines`).
- **Bounding pair**: `c2-p2a` 0.000 and `c2-p2a-idle` 0.000, both with no headroom on every term; the difference 0.000.
- **Longest wait**: 288.1 s, `c1-ml-train`'s `fixed` run under `ostep-slice-100000us`, the editor; the reopen condition read on `c1-compile`'s 13 runs above.
- **Layer 1** (the grades file): `oracle` balanced accuracy 1.000 on the attribute, 177 graded queries over 114 files; `random` 0.508 (0.503 to 0.513).

### The files

- The report: `harness/experiments/rq0-second-gate/report.json.gz` (its uncompressed bytes' SHA-256 `0adebb8326362a685524f5fce87604a3dbfbe7ab1145c890dad99ace51e7fcd4`, the run's `report.json`'s) and `report.md` (`5ba6d3f86f9274b7c33cc35077cdfdf3ff7412633cd2a85e12e0adb212cf4326`).
- The hash manifest: `harness/experiments/rq0-second-gate/runs.sha256.csv` — every run's trace hash and records hash, 13,668 lines.
- The run's operational record: `_dev/research/jioh/task-12.7-the-second-rq0-gate-run/` — the launcher, the blind reading, the resume exercise; under `run/`, the start and the stop, the log, the run and stage times, the verdict line and the exit code, the blind reading's output, the opening.
- The run's outputs stay on disk, `runs/rq0-second-gate` and `runs/rq0-second-gate.cache`; their removal is a later decision.

### 2026-11-29 — the merged foregrounds (a finding after the opening)

A finding on what the second gate measured on 13 of its 19 judging files, read after the opening on the tuning run's points file and the run's traces (`_dev/research/jioh/task-12.7-the-second-rq0-gate-run/findings-8-14/`). The verdict stands as run: the statement `invalid-verdict` reads a non-exempt guard failure on a run the criterion reads, and this is none.

**The files.** On 13 judging files the weight-1.0 term is an application the dataset carries as one task, every process of its tree and all its threads merged into one event stream (the 9.5 interactive-typing slice's decision D14): VS Code's `input_latency` on `c1-compile`, `c7-compile`, `c1-ml-train`, `c7-ml-train`, `c2-p1a` and `c7-dev` (`code-editor`: the main, renderer, GPU and five utility processes); Kdenlive's `app_latency` on `c1-render`, `c1-transcode`, `c2-p3a`, `c7-render`, `c7-transcode` and `c7-video-edit` (`video-editor`); GIMP's on `c7-photo` (`image-editor`). Five of the nine files that met g are among them: `c7-dev`, `c7-ml-train`, `c1-transcode`, `c7-transcode`, `c7-video-edit`.

**What the merge carries.**
- VS Code's keystroke run is the tree's CPU from one keystroke to the next, less the idle rate (D13, the window rule), measured with a TypeScript project open and the language server re-checking the file after each keystroke, median 77.1 ms (D25); the archetype's program serves the next keystroke after that run ends. VS Code's documentation places extensions in the extension host, isolated from the renderer process the user interacts with (`vscode-extension-host`, `vscode-process-sandbox`), and language servers in separate processes (`vscode-language-server-guide`, `tsserver`); it does not state whether a keystroke's echo waits for the language server.
- Kdenlive's preview-render operation: `kdenlive_render` holds 94.7 % of the operation's CPU, in a tree of 28 processes (`_dev/research/jioh/task-9.5-interactive-typing/campaign/results-windows.md`, `results-same-machine.md`).
- GIMP's unsharp-mask operation: one `gimp` thread does the filter's work, the thread that serves the pointer events in the driven phase (the same campaign files), with the tree pinned to one CPU (D21). The manual states that "Not all features" use multi-threading (`gimp-manual-preferences`) and that plug-ins are separate programs (`gimp-manual-plugins`); the merge adds the `script-fu` plug-in, near no CPU.

**What it does in the runs.**
- The foreground is batch class for 76 % to 99 % of its CPU on `c1-compile`, `c7-compile`, `c7-mail`, `c7-photo`, `c7-video-edit` and `c7-render`, under the boot default and under the rows' configurations: behind on its own wakes, it runs for seconds without a voluntary block (rule B1).
- A share of its scored latency is spent behind its own work, which no configuration reorders: under `oracle` 43 % on `c7-compile`, 80 % on `c7-dev`, 47 % on `c7-ml-train`, 62 % on `c2-p1a`, 88 % on `c7-video-edit`, 49 % on `c7-render`, 45 % on `c7-photo`, 37 % on `c7-transcode`.
- The calibrated table's pair review, findings 8 and 14 (`docs/daemon/calibrated-table-pair-review.md`), read the batch class as the background job and a LOTTERY share as the background's; on these files a share of 0.9 with a 100 ms tenure runs toward the batch-class foreground. `compile`'s two rows, one configuration, rest on that.
- Rule B1's memo (`docs/memos/2026-09-09-batch-class-rule-for-the-simulator.md` §4) holds the editor's wake protected because the editor blocks after each burst and the scored wait is `ready_wait` with cause `wake`; on these files the editor does not block between its wakes, and since 2026-10-30 the term is `input_latency`, which counts the queue (`docs/harness/metrics.md` §6.12).

### 2026-11-29 — the route change (sub-task 13.1)

The RQ0 gate is asked a third time (`_dev/docs/spec/jioh/phase-13-the-merged-foregrounds-and-the-rq0-gate-asked-again.md`, decisions 4 and 6; `_dev/docs/spec/jioh/task-13.1-the-ground-for-asking-again.md`).

**The second verdict stands as run, final**: fail, 9 of 19 judging files against K = 10 (this section's outcome above).

**The route.** The dataset's model of the foreground is audited — every archetype's merge of its tree and the per-input run's window rule, rule B1 read against the current scored terms, and the trace diagnostics on every core and tuning file — and corrected, a task split out of a merged one visible as the measured process would be on a real machine; the corrected library is blessed once over every set, the core set and its 78 variants, the tuning set and the five generated sets. Rule B1 is judged again on the corrected dataset, a change asked of 인경민 only if a problem remains. The calibrated table is tuned again on the rebuilt tuning set and frozen. A third RQ0 gate spec is pinned, its first pin after the rebuild and before the tuning run produces a score, reading link 1 of `docs/research-claims.md`'s chain at the attribute level — the mode held, the attribute flipped — and the third gate is run, read and recorded.

**What it is changed against.** The second RQ0 gate spec's statement `failure-procedure`, part by part:
- "no further gate on these 19 files" — crossed: the third gate is asked.
- "no re-tuning" — crossed: the calibrated table is tuned again, by the committed tuning procedure (sub-task 12.4, as 12.6 widened its out-of-pick rule), the tuning set's definition kept and its files rebuilt from the corrected library.
- The read-only configuration search — superseded (below).
- Kept: the fail is final for this gate, the second verdict standing as run; link 1 is reported as not shown on this dataset, the model as the second gate ran it; the actual experiment does not open; the team's decision is the one the second gate's result memo records in its closing section of 2026-11-29 (`docs/memos/2026-11-29-the-second-rq0-gate-result.md`): the experiment not started, the gate asked again on the corrected foreground model.

**The configuration search superseded.** The read-only configuration search the statement names on a fail — every failing judging file classified on the calibrated table by the first search's findings — is not run, and no search spec for it is written. Its ground is the route's: the trace evidence of the finding after the opening places the cause upstream of the table, in the dataset's model of the foreground. This section's outcome bullet, stating the search as owed, stands as written.

**The ground.** On the judging files the finding after the opening names, the second gate measured something other than link 1, in either direction: the scored foreground carries a model the finding measured as defective, and on those files the verdict does not read whether the correct configuration differs by situation. No direction of the defect's effect on the count is claimed; 5 of the 9 files that met g are among them (`c7-dev`, `c7-ml-train`, `c1-transcode`, `c7-transcode`, `c7-video-edit`).
- 12 files carry a dependency the merge adds. VS Code's (`code-editor`; `c1-compile`, `c7-compile`, `c1-ml-train`, `c7-ml-train`, `c2-p1a`, `c7-dev`): the next keystroke is served after the whole tree's run from the last, the language server's re-check included, where VS Code's documentation places extensions and language servers in processes apart from the renderer; it does not state whether a keystroke's echo waits for the language server. Kdenlive's (`video-editor`; `c1-render`, `c1-transcode`, `c2-p3a`, `c7-render`, `c7-transcode`, `c7-video-edit`): the editor task carries the separate `kdenlive_render` process's 94.7 % of the preview render's CPU.
- `c7-photo` (`image-editor`, GIMP) carries the batch-class share alone: in the measurement one `gimp` thread served the pointer events and ran the filter, and the merge adds the `script-fu` plug-in, near no CPU.
- In the runs: the foreground batch class for 76 % to 99 % of its CPU on the files that finding lists, and 37 % to 88 % of its scored latency under `oracle` spent behind its own work, which no configuration reorders.

The ground is the finding as measured; the audit (sub-task 13.2) is still to come. If the audit places the cause outside the dataset, the phase is re-scoped (Phase 13 spec, decision 1) and a later entry records it.

**The results already seen.** All 19 judging files' results under the calibrated table were seen, and the defect was found after the opening, reading the run's traces and the tuning run's points file. What the third asking rests on beside that:
- The correction makes a task split out of a merged one visible as the measured process would be on a real machine (Phase 13 spec, decision 9): it rests on the measurement of the real programs, not on any score.
- No score on the corrected model is read before the third RQ0 gate spec's first pin (the phase's invariant; decision 6).
- The tuning procedure is the committed one; a change to it is made only on evidence that reads no judging-file score, as a recorded deviation (decision 5).

### 2026-11-29 — where the audit placed the cause (sub-task 13.2)

The audit the route change names as to come (`_dev/docs/spec/jioh/task-13.2-the-audit.md`; its record `_dev/docs/audit/jioh/2026-11-29-the-foreground-model-audit.md`), run on the merged model as the second gate ran it; no score on a corrected model read.

**The cause is in the dataset, and in rule B1's grounds read against the current scored terms; nothing lies outside both, so the phase is not re-scoped** (Phase 13 spec, decision 1).
- **The merge** (the 9.5 interactive-typing slice's decision D14) is a defect for 16 of the library's entries, measured on the campaigns' released per-thread records. Of the finding's three applications: VS Code's renderer, the input-serving thread, does about 20 ms of the 84–93 ms charged per keystroke and does not wait for the language server's work; Kdenlive's GUI does not wait for `kdenlive_render`'s; GIMP is faithful for its one thread, which does the filter and serves the pointer events, and a defect in the `script-fu` plug-in's rows, queued behind the filter. Beyond them, the call (`video-call`): its merged periodic job carries the renderer's thread pool, and it misses 5.67 % of its jobs alone on `c1-meeting` and 5.72 % on the judging file `c7-meeting` under `oracle`.
- **The per-input window rule** (the same slice's decision D13) carries two defects beside the merge: each keystroke's run is drawn independently of the replayed gap after it, so a run exceeds its gap for 29.8 % of VS Code's keystrokes, where measured it cannot; and a window's several bursts of the input-serving thread compile to one run.
- **Rule B1's grounds**: the scored wait is no longer `ready_wait` with cause `wake`, and a burst's tail is on the scored path wherever a wake queues behind it — both fail on `input_latency` and `app_latency` whatever the dataset; the editor blocking after its burst holds for the real input-serving threads and fails for the merged tasks; GIMP's filter, Thunderbird's send and Chrome's page load run long without a voluntary block on the real programs, rule B1's own case. Handed to sub-task 13.4.
- **The calibrated table's pair review** read the batch class as the background job's, which the merged foregrounds' batch-class share contradicts; the tuning procedure's structure does not rely on the merge.

Every judging file rests on a merge defect, a window-rule defect or an unsettled verdict — `game-task-chain`, beneath `c2-p2a`, `c2-p2b` and `c7-gaming`, is valued from the literature and has no record to audit. The trace diagnostics on the 129 core files and the 160 tuning files trace every foreground's latency behind its own work and its CPU in the batch class to these causes; the tuning set's 240 runs, re-run with their traces kept, each reproduced the trace the tuning run recorded (`harness/CHANGELOG.md`, 2026-11-29).

### 2026-12-07 — the correction and the third bless (sub-task 13.3)

The correction the audit's verdicts ask for (`_dev/docs/spec/jioh/task-13.3-the-correction-and-the-bless.md`; the sub-task's changelog, `_dev/research/jioh/task-13.3-the-correction/changelog.md`, D1–D46), built and blessed; no score on a corrected model read.

**The correction.** The 18 library entries that replay their recorded threads — the interactive, playback and desktop applications, GNOME Shell, and the batch jobs of HandBrake, 7-Zip, Déjà Dup, SteamCMD and the Kdenlive export — compile to one task per recorded thread of a seed-drawn repeat, its waits and wakes as recorded, in place of the merged tables (the archetype library v0.3; `docs/data-contracts.md` §14, 2026-11-29 to 2026-12-07). The game chain, with no measured tree, gains its fan and its join, no value changed. Twelve core files change length. The scoring spec's windows on pair P3's editor end at 791 s, and a generated placement none of whose threads runs derives no term (`harness/CHANGELOG.md`, 2026-12-07).

**The third bless** rebuilt every set on the library v0.3; every artifact moves beyond the library's hash (`_dev/research/jioh/task-13.3-the-correction/bless/bless-report.json`).

| set | files | moved beyond the library's hash | segment utilizations that move |
|---|---|---|---|
| core set | 51 | 51 | 50 |
| sensitivity variants | 78 | 78 | — (the manifest records none) |
| tuning set | 160 | 160 | 154 |
| transition grid | 480 | 480 | 478 |
| return grid | 720 | 720 | 715 |
| flap-stress set | 24 | 24 | 24 |
| distractor grid | 272 | 272 | 269 |
| familiarity ladder | 64, its two tier-3 files retired | 64 | 62 |

**The checks** (decision 21). Each of the 520 published per-thread streams of the 17 replayed bindings is what the fold-in gives from its raw release, and each release asset is the bytes its GitHub digest names. Each of the 560,120 thread tasks of the 1,849 compiled files is its record's: its CPU is the CPU of the recorded runs it replays, each timed wait ends at one of their placed readies, and on every channel it waits on it is sent as many wakes as it has waits there, less the last wait on its own `event:` channel, which nothing ends; a sensitivity variant, whose corner values scale its runs and gaps, is read for its wakes alone. Each replayed application ran alone on the lane at the step that corrected it. The largest core file, `c2-p2a` (586 MB), ran once on the simulator: exit 0, 19.06 s, its trace deleted unread.

### 2026-12-10 — rule B1 judged again (sub-task 13.4)

The executor's two class rules, rule B1 (the batch class) and rule B2 (the periodic class), judged on the corrected dataset (`_dev/docs/spec/jioh/task-13.4-rule-b1-judged-again.md`; its record `_dev/docs/audit/jioh/2026-12-10-rule-b1-judged-again.md`); no score on the corrected model read.

**A problem remained for both rules, and the simulator is changed.** Rule B1 held a serving thread working through a backlog in the batch class, its counter not reset at a WAIT whose wake was already pending: where a cap or LOTTERY acts, the cap parked the scored wake's own serving thread 1,190,087 times on the core set and 2,132,260 times on the tuning set, nearly all Kdenlive's in the transcode files. Rule B2 left the call's and the two players' cycle threads outside the periodic class, which the 13.3 correction moved from a `TIMER` to a `cycle:` channel: 31 of the 289 core and tuning files scored a job on a thread EDF did not hold to a deadline. 인지오 changed the simulator (stages AI and AJ, `simulator@1507d5c64b93`; `docs/memos/2026-12-10-simulator-changes-by-jioh.md`): the counter resets at every WAIT a task completes, CPU charged to the request a thread serves (`banga-osdi99`), and a WAIT on the task's own `cycle:` channel seeds the periodic class, each cycle's job due at the next cycle start, the harness's job. The same experiment spec and diagnostics, re-pinned as recorded, read the change: the cap parks a serving thread in one run, 5 times inside one request; no scored job is on a thread outside the periodic class.

**Stated limits, handed to sub-task 13.5** (the 13.4 spec's decisions 9 and 10; 인지오, 2026-12-10): a serving thread's single request run past the slice is in the batch class, rule B1's own case — VS Code's of 100–181 ms, Thunderbird's send, GIMP's filter, Kdenlive's of 50–75 ms; the batch class's other threads of a scored application, off its path — `kdenlive_render`'s, VS Code's workers; LOTTERY leaving a non-batch serving thread undrawn until its recorded departure, a cause outside the two rules — 7 to 382 scored wakes unserved per run in the render, video-edit and compile files under the LOTTERY rows.

**The results already seen, added to.** The class quantity the 13.4 spec's decision 7 names — scored wakes that met a batch-class thread on their path — was read on the corrected model over the 498 runs of the core and tuning files, twice: 2,746,978 of the core set's 5,381,382 scored wakes and 4,424,528 of the tuning set's 5,261,404 on `simulator@1a750f1a7585`, 2,684,665 and 4,388,515 on `simulator@1507d5c64b93`; of them, in the runs where a cap, LOTTERY or EDF acts, 1,273,483 and 2,199,030, then 1,274,062 and 2,164,443. Each run's CPU and batch-class CPU per task was read with them. No latency value, miss count, record or score was computed.

### 2026-12-11 — the third RQ0 gate spec's first pin (sub-task 13.5)

The third RQ0 gate spec (`harness/experiments/rq0-third-gate.yaml`; `_dev/docs/spec/jioh/task-13.5-the-third-rq0-gate-spec.md`), at its first pin: the commit on main that adds it and this entry, SHA-256 `6c867626e70b3c506d0ed68c22e1e0cc9bbb7a6eb3bd51098415890f8b59f421` (`harness/CHANGELOG.md`, 2026-12-11). After the rebuild and before the tuning run (sub-task 13.6) produces a score; its driver table pinned by its path alone, `daemon/driver-table/calibrated.yaml`. No score on the corrected model read.

**What differs from the second RQ0 gate spec.**
- **The compared arm.** Link 1 is read at the attribute level, the mode held and the attribute flipped: `oracle_attribute_flipped`, the ground truth's mode with `background_wanted` negated at every telemetry set change, one run per file, against `oracle`. A judging file's two rows are its scored segment's row and the same mode's row with the attribute flipped, read off the pinned table; `c2-p1a` and `c2-p3a` are read against their own mode's `false` row, not the row across their pair. The 19 judging files, K = 10, g = 0.5, the gap's formula and the no-headroom rule are carried.
- **`random`** is a reporting line, read by the second gate's criterion word for word on the 19 judging files at N = 100; the verdict never reads it.
- **The programs and specs pinned**: `simulator@1507d5c64b93` (stages AI and AJ, sub-task 13.4); `daemon@5db07b22fe7e`, with the new condition, byte-identical to the mock on the 51 core files (816 runs); the scoring spec with `c3-workday`'s mailer term reading `app_latency`; the guard spec 1.5; the third bless's manifests.
- **The run matrix**: 2,797 runs — the 51 core files under `fixed`, `oracle` and `oracle_attribute_flipped` (153), `random` on the judging files (1,900), the 78 variants under the three conditions (234), the sweep's `fixed` reruns (510).
- **New statements**: the third asking — the two earlier verdicts standing, what was seen before the spec, what is the same and what differs, the compared arm changed after the second verdict was seen with no direction of its effect claimed; the five limits handed from sub-task 13.4, their counts on `simulator@1507d5c64b93` (`_dev/docs/audit/jioh/2026-12-10-rule-b1-judged-again.md`); what a pass and what a fail lead to — a fail final for this gate, the second spec's same clause crossed once and disclosed, no reopen clause.

