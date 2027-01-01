# K15 — review: the READMEs of `daemon/` and `harness/`

2027-01-01. Read: the eight READMEs whole and their diff; `daemon/daemon.py`, its rules, values and LLM condition; `harness/`'s two Makefiles' targets, commands, runner, scorer, reading, report, index, mock simulator, answerer, `conftest.py` and `test_runner.py`; the simulator's and `bench/`'s readers of `harness/boot-defaults/`. No test, build or command of the harness or the daemon was run.

## Wrong against the code or a source

None.

## Against the brief

None that must be mended.

## Smaller

1. `harness/README.md:47-48`, what `make test` runs. The comment counts six files run to the end. The suite runs eight: the mock simulator's own tests also run `none--train-terminal--alone` and `none--package-lists--alone` (`harness/tools/tests/test_mock_simulator.py:531-537`), which `harness/Makefile`'s `FILES` holds for them. What is said of the six is right, and `harness/tools/tests/README.md` names the other four runs.
2. `harness/boot-defaults/README.md:12-16`, "Who reads them". `harness/tools/tests/fixtures/fix-object/generate.py:22` also names `ostep.json`, and does not get as far as reading it. The list gives `bench/perf_eval.py`, which is in the same position, and not this one.
3. `harness/tools/tests/mocks/README.md:34`, the third asking and its faults. No test makes a third asking: the suite's plans run one or two (`harness/tools/tests/test_runner.py:90`, `:113`, `:203`); the `askings=3` of `:37` only counts runs. The next sentence, that the suite fills a store with the answerer, lets a reader think the faults are exercised. The value out of range is also given to a `pid` the answer has already named (`scripted_daemon.py`, `way[0]`), so the daemon records it as named twice as well.
4. `harness/tools/tests/fixtures/README.md:8`, "sub-task 14.11" with no word of what it is. The line is not of this chunk's change.
5. The log, mismatches. The unqualified sentence that two runs of the same entries are one run of the simulator is also in the docstring of `harness/tools/harness/runner.py:14-15`, and the log names the measures document alone.
6. The log, stale passages. `harness/tools/harness/reader.py:394` cites a §6.13 of the measures document that does not exist. The survey has it (`survey/outside-docs.md`, finding 7); the log's list does not.
7. The work list has no row K15. These files are in the row of K07, whose log leaves them undone.

## Checked and found right

- **Commands.** Every target, script, flag and path a README gives exists, from the directory it is given for. The five conditions of the example are `runner.ONE_STEP`; with no `--conditions` all seven run, and an LLM condition is refused without `--model`, `--effort` and `--store` (`runner.py:151-154`). `runs_dir` resolves against the repository root (`runner.py:91-102`) and `--runs` against the working directory (`report.py`), so `../runs/trial` is where the example's run is written. `gimp--export--alone` is in the index; the old pattern named 38 files.
- **The suite.** Four files under all seven conditions, `code--alone` and `code--open` under the Linux default; the nine tests marked `slow` are all in `test_runner.py`; the skips where a file is not built or the catalogue not fetched.
- **The runner.** The order of the steps, the solo runs and what the two levels share, what is kept and what is deleted, `repeat`, 27 of 150 settings, one asking by default.
- **`boot-defaults/`.** Twelve configuration files, their values, the ten slices. `ostep.json` is read by `test_spawn_children.py:32` and `replay_fixtures.py:109`, all twelve by `lint.py:55-63`; nothing in `daemon/`, `dataset/` or the runner reads one. `bench/perf_eval.py` takes `dm.DEFAULT_MODEL`, which `daemon.py` does not have. The OSTEP values agree with the entry `ostep` of `docs/references.md`. The gate's specification, with a reason for each slice, is at `harness-before-14.11`, and `recognition-vocabulary.md` at `docs-before-14.12`. No file name was changed.
- **The fixtures.** `generate.py:56` reads `mc["declared_class"]`, which no entry of `dataset/archetypes.yaml` has, before the loop that writes either file. The committed fixtures are unchanged and are the ones the simulator's check and replay tool read; no test of the harness reads them.
- **The daemon.** At most one entry a step; which answer is applied; the check on an answer, the later of a `pid` named twice standing; an option not taken refused; the focus rule as `docs/daemon/combined-rule.md` §9 has it.
- **Names and pointers.** The conditions, the measures and the terms agree with `docs/data-contracts.md` §11, `docs/harness/metrics.md`, `docs/research-claims.md` and `docs/terminology.md`. Every document pointed to exists; none of the five removed ones is pointed to at its old path.
- **The two mismatches of the log are real.** The reading is taken of LLM runs alone (`runner.py:310`; `report.py`, `_reading_rows`), where `docs/harness/metrics.md` §8 adds it for the three rule conditions. Runs of the same entries are joined in `one_step` (`runner.py:280-283`) and not in `loop`, where §6 makes no such difference.
- **Files touched.** The eight READMEs and the log.

Pass: 0 findings must be mended before the commit.
