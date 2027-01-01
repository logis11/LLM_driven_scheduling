# Survey for sub-task 14.12 — everything outside `docs/`, `_dev/` and `simulator/`

Made 2027-01-01 on `main` at `be619052`, for decisions 20 and 21 of `_dev/docs/spec/jioh/task-14.12-the-docs.md`. Scope: the 501 files git tracks outside `docs/`, `_dev/` and `simulator/` — `.claude/`, `.github/`, `bench/`, `daemon/`, `dataset/`, `harness/` and the root's `README.md`, `CLAUDE.md`, `LICENSE`, `.gitignore`. `runs/` is on disk, empty, and ignored by git.

How it was read. Every comment and docstring of `daemon/`, `harness/`, `dataset/tools/wlc/` and the top of `dataset/tools/` was read through. `dataset/tools/meas/`, its tests and `dataset/archetypes.yaml` were read by a search for the earlier direction's terms and the hits read in place, so a passage worded in none of those terms is not here. No build and no test was run. "Weak" marks a passage that can be read as standing.

## Findings to read first

1. `harness/tools/tests/fixtures/fix-object/generate.py` cannot rebuild its second fixture: line 56 reads `mc["declared_class"]`, a key no library entry has, and passes `_tree_job` eight arguments where `dataset/tools/wlc/compiler.py:704` takes seven. `harness/tools/tests/fixtures/README.md:5` and both `worked.md` say it rebuilds both. Read from the code, not run.
2. Of the 12 files of `harness/boot-defaults/`, the simulator's tree opens `ostep.json` alone (`simulator/tests/test_spawn_children.py:32`, `simulator/tools/replay_fixtures.py:109`). `cfs.json` is opened by `bench/perf_eval.py:64` and by `make -C harness lint`; the ten `ostep-slice-*us.json` by that lint alone. Three texts say the simulator's tests read the folder: `harness/boot-defaults/README.md:3`, `harness/README.md:35`, `harness/tools/lint.py:8`.
3. Four passages of the earlier direction in `dataset/archetypes.yaml` are written by `dataset/tools/meas/campaign/fold_in.py` (lines 135, 251, 257-266, 272), and `dataset/tools/tests/test_meas.py` holds the library to that output byte for byte. The library is pinned and the tool is not: a change of the tool's text alone fails the test.
4. `bench/perf_eval.py` does not start: `--help` ends in `AttributeError: module 'daemon' has no attribute 'DEFAULT_MODEL'`.
5. `dataset/tools/meas/README.md` names `dataset/replay/` and `replay_fold_in.py`, both removed in sub-task 14.7, and leaves out `thread_fold_in.py`, `corrected.py` and the folder `threads/`.
6. `dataset/README.md:174` cites `docs/harness/metrics.md` §11 for the first TIMER. Since 14.11 that section is "What fixing means", and no section of the document holds the rule.
7. Sections of the measures document that no longer exist are cited in the compiler: `dataset/tools/wlc/threads.py:27`, `:33` and `:574` (§6.12, §6.13, §6.2). The file is pinned. `harness/tools/harness/reader.py:394` cites "(§6.13)" as well, and is not pinned.
8. The repository's name on GitHub is `logis11/LLM_driven_scheduling`. The tree writes `LLM_driven_shceduling` in `README.md:18`, on 26 lines of `dataset/meas-releases.yaml` and as the default of `dataset/tools/fetch_streams.py:139`. Whether GitHub redirects the old name was not tried.

## 1. What the dataset's manifest pins

The rule, in two lines:

- `dataset/tools/compile.py`, `input_files` (lines 64-77), lists the files the build reads; `pinned_inputs` hashes each one's whole bytes with SHA-256 into `inputs` of `dataset/build.manifest.json`, so an edit to a comment in one changes the manifest, and `make -C dataset check` fails until `make dataset` is run.
- An edit to `dataset/archetypes.yaml` changes more: each file's `meta` carries the library's git blob hash (`dataset/tools/wlc/library.py`, `git_blob_hex`), so every one of the 5,618 `artifacts` hashes moves, the `bodies` hashes staying.

The globs: `dataset/shapes.yaml`, `dataset/lists.yaml`, `dataset/archetypes.yaml`, `dataset/schema/workload.schema.json`, `dataset/tools/compile.py`, `dataset/desktop.yaml`, `dataset/thread-streams.yaml`, `dataset/tools/wlc/*.py`, `dataset/stimulus/*.jsonl`, `dataset/launch/*.json.gz`. The 31 files:

- `dataset/archetypes.yaml`
- `dataset/desktop.yaml`
- `dataset/launch/launch-audio-player.json.gz`
- `dataset/launch/launch-chat-client.json.gz`
- `dataset/launch/launch-mail-client.json.gz`
- `dataset/launch/launch-office-writer.json.gz`
- `dataset/launch/launch-renderer-hidden.json.gz`
- `dataset/launch/launch-video-call.json.gz`
- `dataset/launch/launch-video-editor.json.gz`
- `dataset/launch/launch-video-player.json.gz`
- `dataset/launch/launch-web-browser.json.gz`
- `dataset/lists.yaml`
- `dataset/schema/workload.schema.json`
- `dataset/shapes.yaml`
- `dataset/stimulus/swell-ie-c1.jsonl`
- `dataset/stimulus/swell-outlook-c23.jsonl`
- `dataset/stimulus/swell-word-c1.jsonl`
- `dataset/thread-streams.yaml`
- `dataset/tools/compile.py`
- `dataset/tools/wlc/__init__.py`
- `dataset/tools/wlc/compiler.py`
- `dataset/tools/wlc/compose.py`
- `dataset/tools/wlc/library.py`
- `dataset/tools/wlc/linter.py`
- `dataset/tools/wlc/packed.py`
- `dataset/tools/wlc/process_table.py`
- `dataset/tools/wlc/program.py`
- `dataset/tools/wlc/sampling.py`
- `dataset/tools/wlc/threads.py`
- `dataset/tools/wlc/timeline.py`
- `dataset/tools/wlc/units.py`

Pinned at one remove:

- `dataset/desktop-map.yaml` is no input. `dataset/desktop.yaml` is folded from it, so a change of its data moves a pinned file; a change of its comments does not.
- The per-thread streams of `dataset/threads/`, which git does not track, are pinned by the SHA-256s inside `dataset/thread-streams.yaml`.

Not pinned: `dataset/sources.yaml`, `dataset/meas-releases.yaml`, `dataset/desktop-map.yaml`, `dataset/stimulus/streams.json`, `dataset/build.index.json`, `dataset/Makefile`, `dataset/README.md`, `dataset/LICENSE`, every tool of `dataset/tools/` but `compile.py` and `wlc/`, `dataset/tools/meas/`, `dataset/tools/tests/`, `dataset/meas/`, and all of `daemon/`, `harness/`, `bench/` and `.github/`.

Two other hashes a comment moves, neither in the manifest:

- `daemon/Makefile:6-7`: the daemon's version string is the hash of `daemon.py`, `tools/conditions/*.py` and `rules/names.yaml`, comments included.
- `harness/tools/harness/runner.py:43-44`, `harness_version`: the hash of `index.py`, `primitives.py`, `reader.py`, `reading.py` and `runner.py`. Kept values of a file are made again when either version differs.

## 2. Passages of the earlier direction in comments, docstrings and schema descriptions

87 passages in 32 files: 36 in 8 pinned files, 51 in 24 files that are not pinned. A tree's pinned files come first. `worked.md` and the READMEs are in part 5; strings a user reads in part 3.

### dataset/ — 71 passages in 23 files

**`dataset/archetypes.yaml`** — 14, pinned

| Line | The text, in short | What is stale |
|---|---|---|
| 25 | `binding_params`: knobs "the timeline/scenario binding must supply" | scenarios are gone; a file is composed by `dataset/shapes.yaml` from the lists |
| 28-29 | `scalable`: fields "the lane-scaling compile pass may transform" | the pass (the native mode) left in 9.13; every entry's list is empty. Older than the change of direction |
| 120 | `office-writer` scope: "Read over 1,429 s, the span `c3-workday` holds it" | `c3-workday` is a removed core file. Written by `campaign/fold_in.py:251` |
| 254 | `code-editor` scope: "the span `c6-dual` held it focused before its focus alternated with the game every 688 s" | a removed core file, and the game. Written by `campaign/fold_in.py:272` |
| 1100 | `image-editor` notes: "`script-fu`, a process of the tree and a telemetry entry" | "telemetry" is the recognizer's input; the process list took its place. Written by `campaign/fold_in.py:135` |
| 1214 | `video-editor` scope: the spans `c3-creation`, `c1-transcode` and `c7-transcode` hold it | three removed core files. Written by `campaign/fold_in.py:257-266` |
| 1547-1548 | `cpu-batch` notes: the task "cannot show a main thread demoted while its workers keep their level" | demotion and levels are MLFQ's; EEVDF alone is modelled |
| 1625-1626 | `compiler-child` notes: its `turnaround` row "is reported unweighted, no scored term reads it", "accrues no `ready_wait`" | rows and terms of the removed scoring spec |
| 1626-1628 | `compiler-child` notes: "The recognizer's view is unchanged — the visible projection carries spawn-table names and counts" | the recognizer, the projection and its counts are gone; a child started mid-run is not shown |
| 2640 | `snap-refresh` notes: blocks end at their recorded time "as SteamCMD's, 13.3 D37" | the entry compared with, `game-download`, is no longer in the library |
| 2688 | `compositor-shell` notes: "bound by identity to the timelines' `gnome-shell` task" | no composed file binds it; the session's processes are listed with no thread |
| 2722 | `audio-server` notes: the same of the `pipewire` task | the same |
| 2751 | `service-manager` notes: the same of the `systemd` task | the same |
| 2780 | `message-bus` notes: the same of the `dbus-daemon` task | the same |

**`dataset/lists.yaml`** — 1, pinned

| Line | The text, in short | What is stale |
|---|---|---|
| 34-37 | "The core files that stay are those whose every program is in the lists (decision 15)"; `c5-t4`, `c5-t5`, `c6-alias` "do not stay" | no core file stays (14.9); the three ids name removed files |

**`dataset/schema/workload.schema.json`** — 1, pinned

| Line | The text, in short | What is stale |
|---|---|---|
| 203 | `name`: "the recognizer-facing process names and may collide by design (C6 name-collision files)" | no recognizer; no group C6; the field named is now the thread's name |

**`dataset/tools/wlc/compiler.py`** — 4, pinned

| Line | The text, in short | What is stale |
|---|---|---|
| 268-269 | `spawned_names`: "`cc1` the bound child's name in both" | the use — a shown name other than the real one — was the familiarity ladder's. Weak |
| 284-287 | `named_processes`: "a task otherwise than its record (9.20 decision 8, the familiarity tiers) … one real name, one shown name" | the familiarity ladder, a generated grid, was removed; no composed file renames a task |
| 581 | heading: "the one-table-set batch loops: file-archiver, game-download, …" | `game-download` is not in the library |
| 587-588 | `file-archiver`, `game-download` need no `program` binding | the same |

**`dataset/tools/wlc/process_table.py`** — 1, pinned

| Line | The text, in short | What is stale |
|---|---|---|
| 10-12 | "A session entry's task (`compositor-shell`, …) is the session process whose wakes it carries" | no composed file holds a session entry's task. Weak: the code path stands |

**`dataset/tools/wlc/sampling.py`** — 2, pinned

| Line | The text, in short | What is stale |
|---|---|---|
| 4-5 | "an edit to one task can never shift another task's draws, and C2 byte-identity holds by construction" | group C2, the minimal pairs of the core set |
| 31-32 | "(game-task-chain modeling_notes)" | the entry `game-task-chain` is not in the library |

**`dataset/tools/wlc/threads.py`** — 10, pinned

| Line | The text, in short | What is stale |
|---|---|---|
| 27 | "(metrics doc §6.12)" | `docs/harness/metrics.md` has no §6.12 since 14.11; the keystroke response is its §4.1 |
| 33 | "(metrics doc §6.13)" | no §6.13; the outside events are §4.2 |
| 44-47 | "A corner set of the sensitivity variants (decision 18) gives the entry's `threads` a `scale` list" | the variants are removed; no entry carries `scale` |
| 298 | "a corner set's run scaling (decision 18)" | the same |
| 306-307 | "of a run a corner set scales by `factor`" | the same |
| 507-510 | `scale_factors`: "the threads a corner set names" | the same |
| 574 | "(metrics doc §6.2)" | no §6.2; a cycle is §4.3 |
| 592-594 | "A thread whose gaps a corner set scales" | the variants |
| 669-671 | "decision 18 (13.3 Q50): a thread whose shorter gaps need more of the record" | the variants |
| 763 | "counted under it by the projection" | the visible projection of names and counts is gone |

**`dataset/tools/wlc/timeline.py`** — 3, pinned

| Line | The text, in short | What is stale |
|---|---|---|
| 117-119 | "(a familiarity-ladder file's, 9.20 decisions 5–7)" | the ladder is removed |
| 185-186 | "the projection shows the holder by name" | the projection is gone; the focus names a `pid` |
| 233-234 | "tests/test_coreset.py holds the core set to the rule" | no such test and no core set |

**`dataset/meas-releases.yaml`** — 1, not pinned

| Line | The text, in short | What is stale |
|---|---|---|
| 3-5 | tags "the timelines, their variant recipes or the grid definition (grids.yaml) carry" | variants and `grids.yaml` are removed; the lint reads the library, the lists and the rule |

**`dataset/sources.yaml`** — 15, not pinned

| Line | The text, in short | What is stale |
|---|---|---|
| 82-105 | `lavd-ossna24`: figures taken while playing games; "lives in archetypes.yaml modeling_notes" | grounded the game's entry, which is gone; no data file cites the id |
| 127-145 | heading "scenario taxonomy (Role A)"; `cpsmark-tbench23`: "scenarios (S1, S2, S4, S6, S8, S16)" | the scenarios are gone; no data file cites the id |
| 147-154 | `pcmark10`: the scenario groups | the same; no data file cites the id |
| 156-163 | `sysmark30`: four scenarios | the same; no data file cites the id |
| 165-172 | `steam-downloads`: "(S10; 9.10 D7)" | scenario S10 and Steam; no data file cites the id |
| 174-181 | `steamos-refresh`: "the display-paced modeling is ours (archetypes.yaml modeling_notes)" | the game's entry; no data file cites the id |
| 183-197 | heading "segment structure & user behavior (Role C)"; `gonzalez-chi04` | the segments are gone; no data file cites the id |
| 207-208 | `pytorch-examples`: "the training-run tasks (`c1-ml-train`, `c7-ml-train`, `c2-p1a`)" | removed core files; the id itself is in use (`dataset/lists.yaml`) |
| 218-219 | `kdenlive`: "the export tasks (`c1-render`, `c7-render`, `c2-p3a`)" | the same |
| 352-355 | heading "ground of the generated layer's name limit"; `linux-sched-h` "Grounds `comm_limit` in dataset/grids.yaml" | the generated layer and `grids.yaml` are removed; what it grounds now is `COMM_LIMIT` of `dataset/tools/wlc/linter.py:27` |
| 357 | heading "grounds of the flap-stress set's intervals (9.19 decision 7; the hold-time plan's step 3)" | the set and the hold-time plan are gone |
| 359-367 | `feral-gamemode`: "Grounds the flap-stress set's 5 s interval (`grids.yaml`)" | the same; no data file cites the id |
| 369-377 | `tuned`: the 10 s interval | the same; no data file cites the id |
| 379-387 | `systemd-oomd`: the 30 s interval | the same; no data file cites the id |
| 389-400 | heading "ground of the driver table tuning set's draw count"; `kalibera-ismm13` "Grounds `draws.count` in dataset/tuning-set.yaml" | the tuning set is removed; the id is named by `stability.py` and two `pool.py` |

**`dataset/tools/meas/build/shapes.py`** — 3, not pinned

| Line | The text, in short | What is stale |
|---|---|---|
| 18 | "MLFQ timeslice_us 10 000 at boot (docs/recognition-vocabulary.md §2; ostep §8.2)" | MLFQ and the boot default; the document is to be removed |
| 19 | "(batch-class rule B1)" | the batch class is gone |
| 39-40 | "what the batch-class rule B1 (docs/memos/2026-09-09-batch-class-rule-for-the-simulator.md) and MLFQ demotion act on" | the same; the memo is not in the tree |

**`dataset/tools/meas/campaign/fold_in.py`** — 1, not pinned

| Line | The text, in short | What is stale |
|---|---|---|
| 248-249 | "an entry a core-set file holds past its observed phase" | the core set is gone |

**`dataset/tools/meas/llm/prompt.json`** — 1, not pinned

| Line | The text, in short | What is stale |
|---|---|---|
| 2 | `_note`: "Stand-in recognizer request", the menu of `docs/recognition-vocabulary.md` §1, `coreset-single/c2-p2a.workload.json` | the recognizer, the vocabulary, a removed file; the record of what a finished campaign sent |

**`dataset/tools/meas/llm/request.py`** — 3, not pinned

| Line | The text, in short | What is stale |
|---|---|---|
| 2 | "Time recognizer-shaped requests" | the recognizer; the same record |
| 7-8 | "`reasoning` and `situation` before it, the proposal's order" | the proposal |
| 10-11 | "whether it parses and the mode it names" | the modes |

**`dataset/tools/meas/llm/run.sh`** — 1, not pinned

| Line | The text, in short | What is stale |
|---|---|---|
| 5-6 | "request.py's recognizer-shaped requests (… the full proposal schema alternated)" | the recognizer and the proposal |

**`dataset/tools/meas/thread_fold_in.py`** — 2, not pinned

| Line | The text, in short | What is stale |
|---|---|---|
| 14 | "it is a telemetry entry, decision 8" | the telemetry |
| 32 | "the scored row's start, D3" | the rows of the removed records. Weak |

**`dataset/tools/meas/verify_names.py`** — 1, not pinned

| Line | The text, in short | What is stale |
|---|---|---|
| 2 | "(task-2.6 spec §6; scenario-catalog Note 4)" | the scenario catalogue |

**`dataset/tools/tests/fixtures/fx-oversub.timeline.yaml`** — 1, not pinned

| Line | The text, in short | What is stale |
|---|---|---|
| 1-2 | "a default-class (oversubscribed) file inside the demand window" | the demand window was retired in 9.14. Older than the change of direction |

**`dataset/tools/tests/test_invariants.py`** — 1, not pinned

| Line | The text, in short | What is stale |
|---|---|---|
| 59 | "C2 discipline: a one-field edit changes exactly that task's event" | group C2 |

**`dataset/tools/tests/test_meas_threads.py`** — 1, not pinned

| Line | The text, in short | What is stale |
|---|---|---|
| 237-238 | "is not a telemetry entry" | the telemetry |

**`dataset/tools/tests/test_measured_fidelity.py`** — 1, not pinned

| Line | The text, in short | What is stale |
|---|---|---|
| 278-279 | "a span as short as a C1 timeline (60 s)" | group C1 |

**`dataset/tools/tests/test_splice.py`** — 1, not pinned

| Line | The text, in short | What is stale |
|---|---|---|
| 1-2 | "`game-download` carries a YAML anchor so `game-download-idle` can merge it" | neither entry is in the library; the test's text is its own |

**`dataset/tools/tests/test_thread_replay.py`** — 2, not pinned

| Line | The text, in short | What is stale |
|---|---|---|
| 388 | heading "a corner set's scaling of named threads (13.3 spec, decision 18; Q50)" | the variants |
| 711-713 | "one real name, one shown name (9.20 decisions 5–7)" | the familiarity ladder |

### harness/ — 5 passages in 4 files

**`harness/boot-defaults/schema/boot-default.schema.json`** — 2, not pinned

| Line | The text, in short | What is stale |
|---|---|---|
| 5 | "the `cpu_scheduler` config shape of recognition-vocabulary.md section 2 … which the daemon copies verbatim into the schedule's first entry and retreats to on fallback" | the daemon reads none of these files; the vocabulary is to be removed |
| 13 | "the weight of each task, keyed by the name a recognizer sees, on the cgroup v2 cpu.weight scale" | weights by name and the recognizer |

**`harness/tools/harness/reader.py`** — 1, not pinned

| Line | The text, in short | What is stale |
|---|---|---|
| 394 | "one family (§6.13)", of the measures document | no §6.13 since 14.11; the outside events are §4.2 |

**`harness/tools/lint.py`** — 1, not pinned

| Line | The text, in short | What is stale |
|---|---|---|
| 8 | "every boot-default file …, which the simulator's tests read" | only `ostep.json` is read there (part 5, `harness/boot-defaults/README.md`) |

**`harness/tools/tests/fixtures/fix-object/generate.py`** — 1, not pinned

| Line | The text, in short | What is stale |
|---|---|---|
| 2-6 | "as the runner calls it … the boot entry alone … provenance fallback, as the daemon writes the fixed condition" | the `fixed` condition, provenance and boot entry are gone; and the program no longer runs (see the findings) |

### daemon/ — 2 passages in 2 files

**`daemon/Makefile`** — 1, not pinned

| Line | The text, in short | What is stale |
|---|---|---|
| 9 | "(no network: the LLM condition runs from a stub)" | there are two LLM conditions |

**`daemon/rules/names.yaml`** — 1, not pinned

| Line | The text, in short | What is stale |
|---|---|---|
| 3-4 | "held to that document's two tables by daemon/tools/tests/test_rules.py" | not of the earlier direction, but wrong: no such file; the test is in `daemon/tools/tests/test_daemon.py:193` |

### bench/ — 7 passages in 1 files

**`bench/perf_eval.py`** — 7, not pinned

| Line | The text, in short | What is stale |
|---|---|---|
| 2 | "A standalone check on branch exp/cfs-weights" | the branch is merged and its weights by name are gone |
| 5 | `--conditions fixed,focus,random,mlfq` | none of the four is a condition |
| 9-12 | "none of RQ0's judging: no scoring spec, no oracle normalisation … The coreset files … `fixed` (CFS, every task at weight 100)" | RQ0, the oracle, the core set, CFS |
| 16-17 | "the workload's focus track, which the recognizer also sees" | the recognizer |
| 19-23 | what a CFS weight changes and does not | CFS; a weight by name |
| 32 | "(a game's frame chain)" | the game is not in the lists |
| 40-42 | the conditions: "`mlfq` is `main`'s scheduler (the OSTEP boot default, MLFQ)" | `main` models neither for the experiment |

### .github/ — 2 passages in 2 files

**`.github/workflows/meas-costs.yml`** — 1, not pinned

| Line | The text, in short | What is stale |
|---|---|---|
| 6-7 | "the end-to-end latency of a recognizer-shaped structured answer" | the recognizer |

**`.github/workflows/meas-names.yml`** — 1, not pinned

| Line | The text, in short | What is stale |
|---|---|---|
| 3 | "(task-2.6 spec §6; scenario-catalog Note 4)" | the scenario catalogue |


No passage of the earlier direction was found in `daemon/daemon.py`, `daemon/tools/`, `harness/tools/harness/` but for `reader.py:394`, `harness/tools/run.py`, `harness/tools/report.py`, the harness's tests and mocks, `dataset/shapes.yaml`, `dataset/desktop.yaml`, `dataset/thread-streams.yaml`, `dataset/desktop-map.yaml`, `dataset/tools/compile.py`, `compose.py`, `linter.py`, `library.py`, `packed.py`, `program.py`, `units.py`, `index.py`, `check_build.py`, `end_bound.py`, `beyond_hash.py`, `lint.py`, `desktop_fold_in.py` or `fetch_streams.py`.

Two comments rest on documents of `docs/workload/` that 14.12 writes again, and hold as long as the section numbers do: `dataset/archetypes.yaml:4-6`, `:13`, `:20`, `:27` and `:34` (`archetype-plan.md` §2, §3, §5, OQ-5; `building-plan.md` §1 and §2) and `dataset/tools/wlc/linter.py:1` (`building-plan.md` §6).

### Apart: comments that name a sub-task or a decision of Phases 1 to 13 as the ground of code that runs

Not stale for that alone. Counted are the lines that hold a pattern of that kind — a number like `9.10 D78`, a bare `D78`, `13.3 spec`, `changelog D3`, `task-9.12`, `timer wakes by origin` — strings as well as comments: 2357 lines in 178 files. A pattern's count, not a reading.

| File | Lines | Pinned |
|---|---|---|
| `.github/campaign-background.json` | 1 |  |
| `.github/campaign-build.json` | 1 |  |
| `.github/campaign-desktop.json` | 1 |  |
| `.github/campaign-long-probe.json` | 1 |  |
| `.github/campaign-session.json` | 1 |  |
| `.github/campaign.json` | 1 |  |
| `.github/workflows/meas-background.yml` | 6 |  |
| `.github/workflows/meas-build.yml` | 6 |  |
| `.github/workflows/meas-costs.yml` | 3 |  |
| `.github/workflows/meas-desktop.yml` | 9 |  |
| `.github/workflows/meas-interactive.yml` | 5 |  |
| `.github/workflows/meas-long-probe.yml` | 6 |  |
| `.github/workflows/meas-names.yml` | 1 |  |
| `.github/workflows/meas-playback.yml` | 4 |  |
| `.github/workflows/meas-probe.yml` | 1 |  |
| `.github/workflows/meas-sched.yml` | 1 |  |
| `.github/workflows/meas-session.yml` | 4 |  |
| `daemon/Makefile` | 1 |  |
| `dataset/archetypes.yaml` | 347 | yes |
| `dataset/lists.yaml` | 1 | yes |
| `dataset/schema/workload.schema.json` | 3 | yes |
| `dataset/shapes.yaml` | 2 | yes |
| `dataset/sources.yaml` | 13 |  |
| `dataset/thread-streams.yaml` | 2 | yes |
| `dataset/tools/check_build.py` | 2 |  |
| `dataset/tools/compile.py` | 6 | yes |
| `dataset/tools/end_bound.py` | 9 |  |
| `dataset/tools/fetch_streams.py` | 6 |  |
| `dataset/tools/lint.py` | 1 |  |
| `dataset/tools/meas/analyze.py` | 1 |  |
| `dataset/tools/meas/background/analyze.py` | 36 |  |
| `dataset/tools/meas/background/appinfo.py` | 2 |  |
| `dataset/tools/meas/background/dejadup_first.py` | 2 |  |
| `dataset/tools/meas/background/dejadup_run.py` | 1 |  |
| `dataset/tools/meas/background/dejadup-session.sh` | 6 |  |
| `dataset/tools/meas/background/fileset.py` | 6 |  |
| `dataset/tools/meas/background/hippocamp.py` | 1 |  |
| `dataset/tools/meas/background/inputs.json` | 1 |  |
| `dataset/tools/meas/background/kdenlive_export.py` | 1 |  |
| `dataset/tools/meas/background/mechanisms.sh` | 1 |  |
| `dataset/tools/meas/background/modbuild.py` | 9 |  |
| `dataset/tools/meas/background/nettrace.py` | 3 |  |
| `dataset/tools/meas/background/pool.py` | 65 |  |
| `dataset/tools/meas/background/run.sh` | 101 |  |
| `dataset/tools/meas/background/started-jobs.sh` | 2 |  |
| `dataset/tools/meas/background/tracker-session.sh` | 3 |  |
| `dataset/tools/meas/batch_fold_in.py` | 20 |  |
| `dataset/tools/meas/build/analyze.py` | 8 |  |
| `dataset/tools/meas/build/clamav_db.sh` | 1 |  |
| `dataset/tools/meas/build/pool.py` | 35 |  |
| `dataset/tools/meas/build/run.sh` | 10 |  |
| `dataset/tools/meas/build/shapes.py` | 11 |  |
| `dataset/tools/meas/build/taskstats_listen.c` | 1 |  |
| `dataset/tools/meas/build/train.py` | 2 |  |
| `dataset/tools/meas/burstiness.py` | 8 |  |
| `dataset/tools/meas/campaign/analyze.py` | 32 |  |
| `dataset/tools/meas/campaign/build_windows.py` | 2 |  |
| `dataset/tools/meas/campaign/control_passes.py` | 1 |  |
| `dataset/tools/meas/campaign/control.py` | 3 |  |
| `dataset/tools/meas/campaign/fold_in.py` | 151 |  |
| `dataset/tools/meas/campaign/pool.py` | 69 |  |
| `dataset/tools/meas/campaign/render_results.py` | 7 |  |
| `dataset/tools/meas/campaign/run.sh` | 30 |  |
| `dataset/tools/meas/campaign/slices.py` | 3 |  |
| `dataset/tools/meas/campaign/span_probe.py` | 9 |  |
| `dataset/tools/meas/campaign/splice.py` | 2 |  |
| `dataset/tools/meas/campaign/wake_check.py` | 4 |  |
| `dataset/tools/meas/control_report.py` | 28 |  |
| `dataset/tools/meas/control.py` | 3 |  |
| `dataset/tools/meas/corrected.py` | 29 |  |
| `dataset/tools/meas/costs/analyze.py` | 1 |  |
| `dataset/tools/meas/costs/graph_durations.py` | 1 |  |
| `dataset/tools/meas/costs/pingpong.c` | 1 |  |
| `dataset/tools/meas/costs/pool.py` | 2 |  |
| `dataset/tools/meas/costs/run.sh` | 2 |  |
| `dataset/tools/meas/desktop/analyze.py` | 9 |  |
| `dataset/tools/meas/desktop/close_window.py` | 1 |  |
| `dataset/tools/meas/desktop/control.py` | 1 |  |
| `dataset/tools/meas/desktop/fold_in.py` | 85 |  |
| `dataset/tools/meas/desktop/launch_fold_in.py` | 4 |  |
| `dataset/tools/meas/desktop/launch.py` | 12 |  |
| `dataset/tools/meas/desktop/launch.sh` | 20 |  |
| `dataset/tools/meas/desktop/pool.py` | 43 |  |
| `dataset/tools/meas/desktop/probe_windows.py` | 1 |  |
| `dataset/tools/meas/desktop/run.sh` | 36 |  |
| `dataset/tools/meas/desktop/tabs.py` | 7 |  |
| `dataset/tools/meas/desktop/traffic.py` | 1 |  |
| `dataset/tools/meas/desktop/wake_alignment.py` | 1 |  |
| `dataset/tools/meas/desktop/window_spread.py` | 1 |  |
| `dataset/tools/meas/desktop/within_run.py` | 4 |  |
| `dataset/tools/meas/distribution.py` | 1 |  |
| `dataset/tools/meas/llm/prompt.json` | 1 |  |
| `dataset/tools/meas/llm/request.py` | 1 |  |
| `dataset/tools/meas/llm/run.sh` | 2 |  |
| `dataset/tools/meas/loop/common.py` | 6 |  |
| `dataset/tools/meas/loop/cut_windows.sh` | 2 |  |
| `dataset/tools/meas/loop/pool_runs.py` | 46 |  |
| `dataset/tools/meas/loop/status.py` | 1 |  |
| `dataset/tools/meas/loop/watch.py` | 1 |  |
| `dataset/tools/meas/machine_gate.sh` | 3 |  |
| `dataset/tools/meas/pin.sh` | 1 |  |
| `dataset/tools/meas/probe/aalto_streams.py` | 3 |  |
| `dataset/tools/meas/probe/appdefs.sh` | 26 |  |
| `dataset/tools/meas/probe/feed.html` | 1 |  |
| `dataset/tools/meas/probe/kdenlive_project.py` | 1 |  |
| `dataset/tools/meas/probe/ops_driver.py` | 4 |  |
| `dataset/tools/meas/probe/replay_stream.py` | 2 |  |
| `dataset/tools/meas/probe/smtp_peer.py` | 1 |  |
| `dataset/tools/meas/probe/snapshot.py` | 2 |  |
| `dataset/tools/meas/probe/swell_streams.py` | 1 |  |
| `dataset/tools/meas/probe/writer_doc.py` | 1 |  |
| `dataset/tools/meas/probe/xkeylog.py` | 1 |  |
| `dataset/tools/meas/proc_sampler.py` | 2 |  |
| `dataset/tools/meas/runner_spec.py` | 1 |  |
| `dataset/tools/meas/sched/classes.py` | 1 |  |
| `dataset/tools/meas/sched/tunables.sh` | 1 |  |
| `dataset/tools/meas/session/analyze.py` | 22 |  |
| `dataset/tools/meas/session/causes.py` | 5 |  |
| `dataset/tools/meas/session/census.py` | 11 |  |
| `dataset/tools/meas/session/control.py` | 2 |  |
| `dataset/tools/meas/session/dm_stub.py` | 3 |  |
| `dataset/tools/meas/session/fold_in.py` | 72 |  |
| `dataset/tools/meas/session/pool.py` | 34 |  |
| `dataset/tools/meas/session/run.sh` | 54 |  |
| `dataset/tools/meas/session/size_steady.py` | 5 |  |
| `dataset/tools/meas/session/upgrade_probe.py` | 2 |  |
| `dataset/tools/meas/session/within_run.py` | 6 |  |
| `dataset/tools/meas/stability_ledger.py` | 2 |  |
| `dataset/tools/meas/stability.py` | 6 |  |
| `dataset/tools/meas/stopping.py` | 3 |  |
| `dataset/tools/meas/thread_fold_in.py` | 55 |  |
| `dataset/tools/meas/threads/chains.py` | 9 |  |
| `dataset/tools/meas/threads/match.py` | 3 |  |
| `dataset/tools/meas/threads/pairs.py` | 4 |  |
| `dataset/tools/meas/threads/quiet.py` | 1 |  |
| `dataset/tools/meas/threads/read.py` | 19 |  |
| `dataset/tools/meas/verify_names.py` | 2 |  |
| `dataset/tools/meas/windows.py` | 8 |  |
| `dataset/tools/stimulus/build_streams.py` | 3 |  |
| `dataset/tools/tests/test_canonical.py` | 18 |  |
| `dataset/tools/tests/test_check_build.py` | 1 |  |
| `dataset/tools/tests/test_end_bound.py` | 4 |  |
| `dataset/tools/tests/test_fetch_streams.py` | 2 |  |
| `dataset/tools/tests/test_invariants.py` | 4 |  |
| `dataset/tools/tests/test_launch_compile.py` | 6 |  |
| `dataset/tools/tests/test_lint.py` | 9 |  |
| `dataset/tools/tests/test_manifest.py` | 4 |  |
| `dataset/tools/tests/test_meas_background.py` | 20 |  |
| `dataset/tools/tests/test_meas_build.py` | 6 |  |
| `dataset/tools/tests/test_meas_burstiness.py` | 3 |  |
| `dataset/tools/tests/test_meas_control_passes.py` | 1 |  |
| `dataset/tools/tests/test_meas_control.py` | 17 |  |
| `dataset/tools/tests/test_meas_desktop.py` | 47 |  |
| `dataset/tools/tests/test_meas_launch.py` | 7 |  |
| `dataset/tools/tests/test_meas_probe_windows.py` | 1 |  |
| `dataset/tools/tests/test_meas_send.py` | 1 |  |
| `dataset/tools/tests/test_meas_session_upgrade.py` | 1 |  |
| `dataset/tools/tests/test_meas_session.py` | 53 |  |
| `dataset/tools/tests/test_meas_span_probe.py` | 3 |  |
| `dataset/tools/tests/test_meas_stopping.py` | 7 |  |
| `dataset/tools/tests/test_meas_threads.py` | 14 |  |
| `dataset/tools/tests/test_meas_windows.py` | 2 |  |
| `dataset/tools/tests/test_meas.py` | 88 |  |
| `dataset/tools/tests/test_measured_fidelity.py` | 6 |  |
| `dataset/tools/tests/test_measured.py` | 12 |  |
| `dataset/tools/tests/test_splice.py` | 1 |  |
| `dataset/tools/tests/test_thread_replay.py` | 32 |  |
| `dataset/tools/wlc/__init__.py` | 1 | yes |
| `dataset/tools/wlc/compiler.py` | 54 | yes |
| `dataset/tools/wlc/library.py` | 4 | yes |
| `dataset/tools/wlc/linter.py` | 18 | yes |
| `dataset/tools/wlc/program.py` | 2 | yes |
| `dataset/tools/wlc/sampling.py` | 5 | yes |
| `dataset/tools/wlc/threads.py` | 59 | yes |
| `dataset/tools/wlc/timeline.py` | 8 | yes |
| `harness/tools/tests/fixtures/fix-object/generate.py` | 1 |  |
| `harness/tools/tests/fixtures/fix-object/worked.md` | 2 |  |
| `harness/tools/tests/fixtures/fix-tree/worked.md` | 1 |  |

## 3. Strings a user reads

14 strings in 6 files, 3 of them in pinned files.

### bench/ — 3 passages in 1 files

**`bench/perf_eval.py`** — 3, not pinned

| Line | The text, in short | What is stale |
|---|---|---|
| 251-254 | report heading "Reweighting against fixed (CFS, every task at 100)" and its legend | conditions and weights of the branch |
| 281 | report heading "Files improved against fixed" | the same |
| 291 | help: "`all` (every core file under --max-mb)" | the core set |

### dataset/ — 11 passages in 5 files

**`dataset/tools/wlc/threads.py`** — 1, pinned

| Line | The text, in short | What is stale |
|---|---|---|
| 516 | error: "no recorded thread … to scale" | reached by the variants' `scale` alone |

**`dataset/tools/wlc/timeline.py`** — 2, pinned

| Line | The text, in short | What is stale |
|---|---|---|
| 123 | error: "process_names must map recorded names to shown names" | reached by the familiarity ladder's key alone |
| 125 | error: "process_names gives two recorded names one shown name" | the same |

**`dataset/tools/meas/build/pool.py`** — 3, not pinned

| Line | The text, in short | What is stale |
|---|---|---|
| 152 | criterion name "share past the boot slice" | the MLFQ boot slice |
| 294 | results page: "share past the boot slice" | the same |
| 334 | results page: "share of CPU past the boot slice" | the same |

**`dataset/tools/meas/campaign/fold_in.py`** — 4, not pinned

| Line | The text, in short | What is stale |
|---|---|---|
| 135 | text written to the library: "a telemetry entry" | the telemetry |
| 251 | text written to the library: the span `c3-workday` | a removed core file |
| 257-266 | text written to the library: `c3-creation`, `c1-transcode`, `c7-transcode` | the same |
| 272 | text written to the library: `c6-dual` and the game | the same |

**`dataset/tools/meas/llm/prompt.json`** — 1, not pinned

| Line | The text, in short | What is stale |
|---|---|---|
| 3 | the system prompt: the sixteen modes and `background_wanted` | the vocabulary; what the finished campaign sent |


Help texts and errors of `daemon/daemon.py`, `harness/tools/run.py`, `report.py`, `mock_simulator.py` and of the dataset's command-line tools hold none. `dataset/tools/wlc/compiler.py:61` ("mode must be one of") speaks of the compile mode, `single`, and `dataset/tools/wlc/linter.py:56` refuses a `declared_class`: both stand.

## 4. Identifiers, file names and test names

Lines that hold the identifier, 89 in 16 files.

| File | What | Count |
|---|---|---|
| `bench/perf_eval.py` | names `CFS_BOOT`, `MLFQ_BOOT`; the path `coreset-single` | 5 |
| `dataset/tools/meas/build/analyze.py` | `share_past_slice`, key `share_past_boot_slice` | 2 |
| `dataset/tools/meas/build/pool.py` | the same | 7 |
| `dataset/tools/meas/build/shapes.py` | `BOOT_SLICE_MS`, `share_past_slice` | 3 |
| `dataset/tools/meas/control_report.py` | key `game-client` | 1 |
| `dataset/tools/meas/desktop/fold_in.py` | keys `steam`, `game-client` | 11 |
| `dataset/tools/meas/desktop/launch_fold_in.py` | the same | 1 |
| `dataset/tools/meas/thread_fold_in.py` | keys `game-client`, `game-download` | 2 |
| `dataset/tools/tests/test_meas_build.py` | `test_share_past_slice` and its uses | 8 |
| `dataset/tools/tests/test_splice.py` | its text: `game-download`, `game-download-idle`, `declared_class` | 12 |
| `dataset/tools/tests/test_thread_replay.py` | `test_a_corner_set_scales_…`, `test_a_scale_naming_…`, `test_a_renamed_task_shows_…`, `scale_factors` | 5 |
| `dataset/tools/wlc/compiler.py` | `named_processes`, `spawned_names`, `process_names` | 8 |
| `dataset/tools/wlc/threads.py` | `scale_factors`, `self.scaled`, key `scale` | 7 |
| `dataset/tools/wlc/timeline.py` | `process_names` | 7 |
| `harness/tools/lint.py` | the `boot-defaults` check | 5 |
| `harness/tools/tests/fixtures/fix-object/generate.py` | `BOOT`, `declared_class`, `"fixed"`, `"provenance"` | 5 |

- File names: the 12 files of `harness/boot-defaults/` (`cfs.json`, `ostep.json`, ten `ostep-slice-*us.json`) with the folder's own name and its schema's.
- Code only the earlier direction reached: the variants' `scale` in `dataset/tools/wlc/threads.py` (no entry of the library carries the key) and the familiarity ladder's `process_names` in `timeline.py` and `compiler.py` (`compose.py:169` passes an empty map, no composed file sets one). Both files are pinned; `test_thread_replay.py` tests both.
- Names that hold a word of the earlier direction and mean something else: `segments` (a stretch of a thread on the CPU, or of a task's lifetime), `MODE` and `modes` (a campaign's dry, probe or full run; the compile mode), `control` (the untraced control), `weights` in `sampling.py`, `NICE_WEIGHT` in the mock simulator. `test_schema_requires_process_and_refuses_declared_class` and `test_repo_lint_refuses_declared_class` test refusals that stand.

## 5. The READMEs

Eleven, and the two `worked.md` beside the fixtures.

| README | Lines | Last changed | By |
|---|---|---|---|
| `README.md` | 27 | 2026-11-21, `5e429e25` | off-phase, after 11.3's second bless |
| `daemon/README.md` | 64 | 2026-12-31, `c1ff45d6` | 14.10 |
| `dataset/README.md` | 194 | 2026-12-31, `4a279fc4` | 14.11 (the index); 14.9 before it |
| `dataset/tools/meas/README.md` | 48 | 2026-12-27, `4421575f` | 14.8 |
| `harness/README.md` | 57 | 2026-12-31, `2be2a471` | 14.11 |
| `harness/boot-defaults/README.md` | 19 | 2026-12-31, `e4cf88a4` | 14.11 |
| `harness/tools/README.md` | 19 | 2026-12-31, `e4cf88a4` | 14.11 |
| `harness/tools/harness/README.md` | 16 | 2026-12-31, `e4cf88a4` | 14.11 |
| `harness/tools/tests/README.md` | 21 | 2026-12-31, `e4cf88a4` | 14.11 |
| `harness/tools/tests/fixtures/README.md` | 7 | 2026-12-31, `e4cf88a4` | 14.11 |
| `harness/tools/tests/mocks/README.md` | 34 | 2026-12-31, `e4cf88a4` | 14.11 |

### `README.md` — no section stands

| Lines | What it says | What is so |
|---|---|---|
| 1, the title | "LLM-driven scheduling" | stands |
| 3, the opening | "A semantic recognition layer for operating systems"; the LLM "reads the names of the processes", works out what the machine is used for, "and that reading — never the LLM itself — configures an ordinary scheduler"; against "behavior-watching heuristics and hardcoded app lists" | the earlier direction whole: the LLM gives each process a nice value, is shown the process tree, the command lines and the focus, and is set against the whole-app focus rule and the CachyOS catalogue |
| 9, `dataset/` | "authored timelines", "compiled coresets" | the rule `dataset/shapes.yaml` composes every timeline; the files are `shapes-single`, 5,618 of them, none kept |
| 10, `simulator/` | "under swappable scheduling policies" | EEVDF is the one scheduler to be modelled; the code in the tree still holds MLFQ, EDF, CFS and FIFO (`simulator/tests/blackbox.py`) |
| 11, `daemon/` | "telemetry → recognizer (LLM and baselines) → validated config schedules" | the process list → one of seven conditions → a schedule of nice values and policies |
| 12, `harness/` | "condition matrix, metrics from traces, plots" | no plot is made: the report is CSV tables (`harness/tools/harness/report.py`) |
| 13, `docs/` | "proposal, contracts, onboarding guides" | stands |
| 14, `_dev/` | task tracker and working docs | stands |
| — | `bench/` and `.github/` | neither is in the table |
| 18, the section "Using the dataset without building it" | `dataset/generated/` is not committed; "`make dataset variants generated` writes them" | no `dataset/generated/`; `dataset/Makefile` has no target `variants` or `generated`, and `make dataset` keeps no file |
| 18 | the release `dataset-build-2026-11-21` "holds both, built at `2e3fade3`", for that commit "or a later one whose manifests are unchanged" | the release exists and holds the earlier sets; the manifest has changed since |
| 20-23 | unpack the archive, then `make -C dataset check` | `check_kept` reports a file the manifest does not pin as an error, so the commands fail on the present tree |
| 25 | "`check` confirms every unpacked file against the hashes the committed manifests pin" | one manifest; `check` verifies what is kept, the inputs, `desktop.yaml` and the index |
| 27 | "per-role reading paths; builders start with `docs/background-guide.md`" | both files exist; decision 13 makes the guide the onboarding of any reader |

### `dataset/README.md` — by section

Checked against the code and data: 32 entries, all `meas`; 103 session processes; nine launch files; the shape table, 2,809 situations and 5,618 files (`dataset/build.index.json`); 1.86 TB and a largest file of 3.3 GB (the manifest's `demand`); 2.64 GB of streams over 18 entries; the four pinned versions; the `demand_class` rule.

| Lines | Section | Does it stand |
|---|---|---|
| 1-3 | opening | stands |
| 5-31 | Layout | stands. Line 21-22: `build/` holds the build's logs and `progress.jsonl` beside `shapes-single/` |
| 33-48 | Pipeline | stands |
| 50-94 | Canonical format | stands but for line 87: the program is "over the six grammar primitives", and `WAIT_UNTIL`, which every replayed thread uses and the schema holds, is nowhere in the README. The example (`code--train-editor--alone`, lines 56-84) was held against the manifest (length) and `docs/data-contracts.md:164` (seed) alone; its `pid`s were not checked, the file not being built |
| 96-118 | The files | stands. Line 118, "The 39 core files this set replaced are at the tag `dataset-before-14.9`", is history and the tag exists |
| 120-122 | Generalsets | the earlier direction's word and plan: `generalset-single`, and "the full condition matrix" that waits with it. That no such set is built is so; decision 19 keeps the naturalistic set on the Backlog |
| 124-140 | Commands | stands. `make dataset` is "1 h 41 min" here and "some two hours" in `dataset/Makefile:5` |
| 142-163 | Tools map | stands |
| 165-174 | Rules of the tree | two lines do not. Line 167: a frozen contract changes by "all three owners and a §14 entry", against decision 18. Line 174: "`docs/harness/metrics.md` §11" (finding 6) |
| 176-181 | Licence and data availability | stands |
| 183-194 | Where to go deeper | stands; the two documents of `docs/workload/` it names are among those 14.12 writes again |

### `dataset/tools/meas/README.md`

| Line | What it says | What the code says |
|---|---|---|
| 10 | the fold-in writes "the stream files under `dataset/launch/` and `dataset/replay/`" | no `dataset/replay/`; the per-thread streams go to releases and `dataset/thread-streams.yaml` |
| 29 | `batch_fold_in.py` writes the tables of `cpu-batch` … `game-download` … | `game-download` is not in the library and not in the tool; the five jobs of 14.8 the tool also writes are not named |
| 30 | `replay_fold_in.py` | removed in 14.7 (`5c6768b3`) |
| 37 | the campaigns of `campaign/` | 14.8's campaign of VS Code beside a build is not named |
| 43 | "9.12's recognizer-latency campaign" | the recognizer; the campaign itself is a record |
| — | no row | `thread_fold_in.py`, `corrected.py`, `threads/` (`read.py`, `match.py`, `pairs.py`, `chains.py`, `quiet.py`), `loop/common.py`, `probe/replay.py`, `probe/xkeylog.py`, `probe/gaps-probe.txt` |

### The daemon's and the harness's

| File and line | What it says | What is so |
|---|---|---|
| `daemon/README.md` | — | nothing of the earlier direction, nothing wrong found |
| `harness/README.md:35` | `boot-defaults/` is "read by the simulator's tests alone" | finding 2; `make -C harness lint` reads the folder too |
| `harness/README.md:45` | `make test`: "six of them run to the end on the mock simulator under all seven conditions" | four run under all seven (`test_runner.py`, `ran`); `code--alone` and `code--open` under `linux_default` alone |
| `harness/README.md:55-57` | "Before 14.11": the first direction's harness at its tag | history, and the tag exists |
| `harness/boot-defaults/README.md:3` | since 14.11 "the harness and the daemon read none"; the simulator's tests "read them"; what follows describes the use before the change | finding 2. The line marks the rest of the file as history |
| `harness/boot-defaults/README.md:5-19` | the boot default, `fixed`, the fallback, the RQ0 gate spec's sweep, `oracle`, `random`, the driver table, the scorer's re-scoring | the earlier direction whole. Line 11: "branch `exp/cfs-weights`", merged. Line 12: "A test pins it to the daemon's config-schema defaults"; line 13: "A test pins each to `ostep.json`": neither test is in the tree. Line 15: "`make lint` validates every file here" stands |
| `harness/tools/README.md` | — | stands |
| `harness/tools/harness/README.md` | — | stands |
| `harness/tools/tests/README.md` | — | stands; line 16's "six files" is right, as it names no conditions |
| `harness/tools/tests/fixtures/README.md:5` | "`fix-object/generate.py` rebuilds both" | finding 1 |
| `harness/tools/tests/mocks/README.md` | — | stands |
| `harness/tools/tests/fixtures/fix-object/worked.md:3-7` | evidence for "the RQ0 gate spec's conformance item (i) (`harness/experiments/rq0-gate.yaml`)"; "the pair sweeps (`tools/lint.py`, the mock simulator's replay test) skip this directory" | the spec is removed; neither sweep exists |
| the same, 15-18 | the boot entry, provenance `fallback`, "as the daemon writes the `fixed` condition" | the daemon has no such condition |
| the same, 21 | `generate.py` rebuilds both | finding 1 |
| `harness/tools/tests/fixtures/fix-tree/worked.md:3-4`, `:10-11` | conformance item (i); `generate.py`; the boot entry | the same |

## 6. `bench/`, `runs/` and the workflows

### `bench/`

| What | What it holds | Who reads it | Of the earlier direction |
|---|---|---|---|
| `bench/perf_eval.py`, 349 lines | 인경민's check of reweighting under CFS, on the branch `exp/cfs-weights`; last changed 2026-12-15, `80fd9511` | no program. `docs/memos/2026-12-15-cfs-weights-branch.md` and `docs/memos/2026-12-31-the-files-end.md` name it | yes: conditions `fixed`, `focus`, `random`, `mlfq` and `llm`, weights by name, `coreset-single/`. It does not start (finding 4): `run`, `DEFAULT_MODEL`, `ResponseStore`, `call_claude` and `DRAWING` are gone from `daemon/daemon.py` |
| `bench/results/2026-12-15/core-44/` | `runs.csv`, 308 runs of 44 core files; `summary.md` | no program | yes. It is the record of the check of 2026-12-15 that decision 9 names as seen before the fixing |
| `bench/results/2026-12-15/games/` | `runs.csv`, 49 runs of 7 files with a game; `summary.md` | no program | yes: the game is not in the lists |
| `bench/results/2026-12-15/llm-responses.jsonl` | 47 answers, each a reading and weights by name | `perf_eval.py --offline` alone | yes |

The 14.11 spec leaves the program untouched as 인경민's (`_dev/docs/spec/jioh/task-14.11-the-harness.md:171`).

### `runs/`

Empty and ignored by git (`.gitignore`, `/runs/`). It is the runner's output directory, `runs_dir: runs` in `harness/runner.example.yaml:18`. It holds no workflow; the repository's workflows are under `.github/workflows/`.

### `.github/workflows/`

Every script a workflow names exists.

| Workflow | Started by | What it runs | Of the earlier direction |
|---|---|---|---|
| `daemon.yml` | push to `main`, pull request | `make -C daemon test` | no |
| `dataset.yml` | the same, or by hand | `fetch_streams.py`; `make -C dataset` `lint`, `test`, `check`, `check-files` | no |
| `harness.yml` | the same, or by hand | `make -C harness` `files`, `lint`, `test` | no |
| `meas-background.yml` | `campaign-background.json`, on `main` as well | `meas/background/run.sh` | no. Its header names `game-download` and `file-backup`, neither in the library |
| `meas-interactive.yml` | `campaign.json`, on `main` as well | `meas/campaign/run.sh` | no |
| `meas-playback.yml` | `campaign.json`, on `jioh/dataset-rebuild` | `meas/campaign/run.sh` | no |
| `meas-build.yml` | `campaign-build.json`, on that branch | `meas/build/clamav_db.sh`, `run.sh` | no |
| `meas-costs.yml` | `campaign-costs.json`, on that branch | `meas/costs/run.sh`; job `llm`, `meas/llm/run.sh` | the job `llm`: a recognizer-shaped request |
| `meas-desktop.yml` | `campaign-desktop.json`, on that branch | `meas/desktop/run.sh` | the subject `steam` alone |
| `meas-long-probe.yml` | `campaign-long-probe.json`, on that branch | `meas/campaign/run.sh` | no |
| `meas-session.yml` | `campaign-session.json`, on that branch | `meas/session/run.sh` | no |
| `meas-probe.yml` | a change of its own files on that branch, or by hand | `meas/probe/tools.sh`, `timing.sh`, `apps.sh` | no |
| `meas-sched.yml` | a change of its own files on that branch | `meas/sched/tunables.sh` | no |
| `meas-names.yml` | by hand | `meas/runner_spec.py`, `verify_names.py` | the names verified are the scenario catalogue's |

The branch `jioh/dataset-rebuild` is still on `origin`; the eight workflows of "that branch" cannot be started by a push to `main`; `meas-probe.yml` can be by hand. Each of six trigger files' `note` opens by naming its campaign of Phase 9 and is no passage of the earlier direction; `campaign-costs.json` has no `note`.

## 7. `CLAUDE.md` and `harness/CHANGELOG.md`

### `CLAUDE.md`

| Line | What it says | What is so |
|---|---|---|
| 15 | a program's data lives with the program, "simulator tree when it exists" | `simulator/` exists |
| 8 | handoffs go to `_dev/docs/handoff/<slug>/` | `_dev/docs/handoff/` exists |
| 9 | worktree branches carry implementation code only | not a path; `CLAUDE.local.md`, which git does not track, has all work on `main` since 2026-12-29 |
| 17 | four statuses: normative, draft, record, memo | stands |

Every path the file names exists: `_dev/TODO.md`, `_dev/docs/`, `_dev/archive/`, `docs/references.md`, `dataset/sources.yaml`, `docs/README.md`, `docs/memos/`. Nothing in it is of the earlier direction. The plugin's skills and `daily-workflow.md` are outside the repository and were not checked.

### `harness/CHANGELOG.md` (593 lines)

- Line 3 says the entries before 2026-12-31 are of the harness removed in 14.11 and "the files they name are at the tag `harness-before-14.11`". Of 282 distinct file names in backticks, 153 are in the present tree by name, 75 more at that tag, and 54 at neither. Among the 54:
  - the dataset's removed sets — `dataset/tuning-set.yaml`, `dataset/tools/tuning_set.py`, `dataset/variants.yaml`, `dataset/grids.yaml`, `dataset/coverage-grid.json`, `dataset/tools/gen/compose.py`, `dataset/build.tuning-set.manifest.json`, `dataset/build.distractor-grid.manifest.json` (lines 177, 197, 205, 242, 440, 467, 498, 536, 546, 551, 582 and others) — are at the tag `dataset-before-14.7`;
  - the driver table — `daemon/driver-table/calibrated.yaml`, `prior.yaml`, its schema — and `daemon/tools/lint.py` (lines 37, 148, 150, 161, 190, 341, 357, 386, 448, 511) are at none of the four `*-before-14.*` tags: `cf649ca1` of 2026-12-15 removed them. `dataset-build-2026-11-21` holds `prior.yaml`;
  - the rest are files of a run never committed (`scores.csv`, `grades.csv`, `runs/…`) and bare file names.
- Line 269 names `docs/memos/2026-09-12-rq0-pre-registration.md`, which is not in `docs/memos/`.
- Lines of the old entries name documents that decision 10 moves or removes: `docs/daemon/calibrated-table-pair-review.md` (2 mentions), `docs/daemon/prior-table-pair-review.md` (1), `docs/memos/2026-11-22-the-identical-pair-statement.md` (2), `docs/memos/2026-11-27-the-compile-wait-and-the-starvation-net.md` (1), `docs/rq0-run-record.md` (1). Two more name `docs/harness/harness-and-records-guide.md` and `docs/guidebook/vol-04-experiment-design.md` (1 each), whose fate the other surveys decide.
- Every specification the file names under `_dev/docs/` exists.
- In the entry of 14.11 (lines 5-16): "The harness reads neither" of `boot-defaults/` and the two fixtures, where `make lint` validates `boot-defaults/`; and "six files of the dataset run to the end under all seven conditions", where four do. Nothing in that entry is of the earlier direction but what it lists as removed.
