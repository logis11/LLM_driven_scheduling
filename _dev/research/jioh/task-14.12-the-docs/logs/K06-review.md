# Review of chunk K06 — `dataset/README.md`, `dataset/tools/meas/README.md`

2027-01-01. Line numbers are the working tree's. Nothing was built and no file of the chunk was changed. Run, all read-only: `index.py --check`, `lint.py --freeze`, `desktop_fold_in.py --check`, which pass; a count of ops, channels and last ops in the 28 files kept in `dataset/build/shapes-single/` (25 parsed whole, the three largest by text); the training run's program and the focus of the example from the compiler's own functions.

## Wrong against the code or a source — to mend

1. **`dataset/README.md:97`, `WAIT_UNTIL` is "a replayed thread's wake from outside, at its recorded time".** Most of these waits stand for a wake by another thread of the same application, not from outside. `dataset/tools/wlc/threads.py`, docstring: a run off a keystroke's chain, "woken from outside, by another thread of the tree (D10), …", waits until its recorded time; in `unroll` every run that no mark names goes to `me.program.until(ft)`, whoever woke it. In `threads-code-editor-r01`, the driven phase, 422,293 of 486,623 runs have another thread as their waker. Line 114 ("A `WAKE` inside a program hands a wake from one thread to another") does not say that, in an application, only the hops of an input's chain are such hand-offs. A reader takes an application's threads to wake one another under the schedule; they wake at recorded times. `docs/workload/building-plan.md` §6.1, on how an application is replayed, has it right.

2. **`dataset/README.md:104`, the 18 entries that compile to recorded threads, and "the rest", "the training run" among them.** The training run's entry is one of the 18: `train-terminal` and `train-editor` bind `cpu-batch` (`dataset/lists.yaml`), which carries `params.threads` with `program: kdenlive_render`; `replay_spec` in `dataset/tools/wlc/compiler.py` replays that program alone and leaves `python3` on tables. So not all that the 18 compile is replayed, and the training run is not of the other 14. The list also accounts for 17 of the 18: the one not named is `code-editor-build-output`, VS Code while a build prints in its terminal.

3. **`dataset/README.md:116`, "Tracker's miner (`index`), which then starts with the job, and `snapd` (`snap-refresh`)".** `snapd` starts with its job too. `process_table.py`, `build`: for either, `first.t_arrive = task["arrive"]`. In `none--snap-refresh--train-terminal--alone` `snapd` has `t_arrive` 60,000,000; in `none--backup-now--snap-refresh--open`, 164,795,290. As written, `snapd` is read as there from 0 s.

4. **`dataset/README.md:143`, Python 3.12 is "the version every CI run and every blessed build uses".** True of CI (`.github/workflows/dataset.yml`), not of the builds. The first line of `dataset/build/build.log`, the build of 2026-12-31 whose manifest is committed in `c533669a`, is `…/.venv/bin/python3 tools/compile.py --jobs 5`, and that environment is Python 3.13.0 (`.venv/pyvenv.cfg`, made 2026-12-08). The sentence is the earlier README's, kept; the log does not list it as checked.

## Against the brief

None. No status header, as the row asks. No story of the change of direction; the codes of decisions are gone from `dataset/README.md`, and `dataset/tools/meas/README.md` says what its numbers are. Every path named exists, none leaves in 14.12, and the source ids are in `docs/references.md`. The freeze rule is in decision 18's words.

## Smaller — not required before the commit

- `dataset/README.md:110`: the `app:` row names "a pointer event or a driver's request". It carries keys the driver sends as well: `threads.py` D17, "`xdotool`'s keys, clicks and drags"; the send in Thunderbird is triggered by Ctrl+Enter (`dataset/tools/meas/probe/ops_driver.py`, `op_thunderbird_send`), and two such events are marked in `thunderbird--alone`.
- `dataset/README.md:124`: "The rule gives every situation there is". It leaves pairs out (`compose.py`, `together`, `situations`), which line 137 then says.

## Checked and right

- **Counts.** 32 entries, all `meas`; 18 with threads; 103 session processes; the table by shape, 2,809 and 5,618; eight applications in front, 668 files each; 1.858 TB; streams of 2.64 GB; the packed copy; five entries naming a stream of `stimulus/`; nine files of `launch/`; the two `demand_class` values.
- **The ops and the ends.** No `TIMER` and no `LOOP` in the 28 files. In the 25 parsed whole, 3,314 programs with a depart end on `event:<own id>` and 40 on `timer:`, the log's numbers, and every other ends with `EXIT`. The five channels of `wake`, and `job:` and `children:`, are as the tables have them.
- **The example.** The seed, the length, the `pid`s 2468, 2469, 2484 and 2485, the 14 other processes, `code.t000`, and `RUN 12`, `SLEEP 136`.
- **The manifest's inputs, the Makefile's targets, the CI's steps and its ignored paths, the tools map, the licence section.**
- **`dataset/tools/meas/README.md`.** Every tool named is in the tree and every tracked file of the folder is named. The workflows' branches and triggers, the 16 entries of `batch_fold_in.py` and its write on any call without `--check`, `proc_sampler.py` run by no workflow, the two workflows gone, the rows of `corrected.py`, `thread_fold_in.py`, `threads/`, `loop/` and `probe/`: each as the code has it. Nothing to mend.

## The row, the decisions and the log

What the row asks is there. The chunk's diff is its two files; the other changed files in the tree are other chunks'. The log's decisions are sound, and the stale words it lists in `dataset/Makefile`, `meas-releases.yaml` and `compiler.py` are there; the others it lists were not checked one by one. Its "none" under mismatches holds for code against decision.

Not yet: 4 findings to be mended before the chunk is committed.
