# Review of chunk K02 — `docs/data-contracts.md`

2027-01-01. Read: the document, its diff against the tag `docs-before-14.12`, the editing agent's log; `dataset/tools/wlc/process_table.py`, `threads.py` and `compiler.py` whole, `lint_canonical` in `linter.py`; `dataset/tools/desktop_fold_in.py`, the schema to the spawn table's entry; `daemon/daemon.py` and the conditions' `table.py`, `values.py`, `rules.py`, `catalogue.py`, part of `llm.py`; parts of the harness's `reader.py` and `reading.py` and of the mock simulator. 26 of the 28 workload files kept in `dataset/build/shapes-single/` were read by script for ops, channels, the process table and the threads of the session; the two over 1 GB were not. The hashes of four files were compared with the manifest. No build and no test was run.

Line numbers are of `docs/data-contracts.md` as it stood at the review.

## Wrong against the code, the data or a source

**To be mended before the commit**

1. **Line 352, §4, the limit on versions: two programs are missing.** It names VS Code and Thunderbird alone. The desktop record has Google Chrome 159.0.8154.112 and Element Desktop 1.12.38 (`_dev/research/jioh/task-14.5-to-14.8-the-datasets-material/README.md:89`). The library measured Chrome 152.0.7977.82 and 153.0.8010.52 (`web-browser`, `video-call`), 154.0.8037.57 (`renderer-hidden`), and Element 1.12.28 (`chat-client`) — `dataset/archetypes.yaml`, each entry's `scope`.
2. **Line 354, §4, the limit on another boot's numbers: Thunderbird is missing.** Its `RDD Process` and `WebExtensions` carry `-parentPid 8752 -crashHelperPid 8824` (`dataset/desktop.yaml:883`, `:890`), and its `crashhelper` has 8752 as an argument; all three are in `thunderbird--alone`. The sentence lists VS Code, Chrome and Kdenlive's render as the cases.
3. **Line 714, §14, the entry of 2027-01-01: a date is wrong.** It says the visible projection, "the process table with the `focus` intervals and the file's length", is "in force since 2026-12-19". The entry of 2026-12-19 gives the daemon's view as the table with the `focus` intervals, no length. The daemon reads `duration_us` since `c1ff45d6`, committed 2026-12-31. The entry of 2026-12-31 puts the field in the run file (contract 3a) and names no change of the projection (3b). Line 60, the table of §1, likewise dates 3b's change 2026-12-19 alone.
4. **Line 719, §14, the entry for sub-task 14.8: the decision cited does not cover one of the seven entries.** Decision 21 and the closing of its open item name five jobs: the typed upgrade, the one that brings a kernel, "Back Up Now", `apt-daily`, snapd's refresh. `code-editor-build-output` is in neither. Its decision is recorded in `_dev/research/jioh/task-14.5-to-14.8-the-datasets-material/README.md:176` ("decided with 인지오, 2026-12-20").
5. **Line 50, §1, step 5: what the harness reads is incomplete.** It names the trace, the schedule, the daemon's record and the store of answers. The harness also reads the workload file — its length, process table, labels, wakes and WAITs — and the index (`docs/harness/metrics.md` §2, what is read; `harness/tools/harness/reader.py`, `index.py`). The document's own §9 computes the responses and a job's time from the workload file. The diagram draws `ground_truth` alone from the workload file to the harness.
6. **Line 681, §12, "binding": a timeline does not give a process its name.** `process_table.py` takes a listed process's name from the desktop record, or from the measurement where there is no counterpart; the timeline's `name` names the thread of a task compiled from tables. §2 (Example B) says so itself: the names are the process table's.

## Against the brief

None that holds the commit. The header, the register, the ids (each one cited in §1 to §13 that was checked is in `docs/references.md`) and the silence on 박이안 in the live text hold.

## Smaller

- Line 148, §2: the entries "with no `threads`" are said to draw `per-iteration`, the builds among them. `compiler-child` and `module-compiler-child` are `per-instance` in every table, and `cpu-batch` has `threads`, for its other program.
- Line 300, §4: the row of `app:<thread>` does not say that the last hop of a chain arrives on it, as the row of `input:` does. `kdenlive--alone` holds 1,459 such WAKEs (`threads.py`, `_event_marks`).
- Line 473, §7: "what the LLM consumes is not measured". The store keeps each answer's token counts (`usage`, `daemon/tools/conditions/llm.py`, `ask`). True of the CPU, which is what the work list's N-1 is about; it can be read as more.

## The frozen contracts: does a changed sentence change what a program must do

| Section | What changed | Substance |
|---|---|---|
| §4, the process table | the session's two processes that start with their job; a job started from its own window; the processes between an upgrade and its module build; the limits | none: each is what `process_table.py` does, and what the files read show |
| §4, the ops and channels | two tables and the rule for a held wake | none: it agrees with `compiler.py`, `threads.py`, the mock simulator and `docs/simulator/interpretation-contract.md` §3, the event grammar |
| §4, the run file | `processes` shown in the example | none: in the text before |
| §4, the visible projection | the old form by task replaced; `duration_us` in it | none for a program: the daemon reads it so. The date given is finding 3 |
| §5 | the pointer for the wording; rule 4's three facts a line does not carry; the remark on §1 gone | none |
| §7 | the paragraph on what an inference costs; the sentence on the strict band gone | none |
| §8 | the clause names; the catalogue's `setting`; the harness's use of `key`; `pid` 635 in the example | none: `rules.py`, `catalogue.py`, `daemon.py`, `reading.py`. 262 is `systemd-journal` at nice -1, which the combined rule does not touch; 635 is `dbus-daemon`, and a record under `rule-vs-labels/out/` has it under `origin:system-service` |
| §9 | the header, the examples, why `ready` is an event, the two closing rules | none. That a skipped tick has a line with `met` false is in the entry of 2026-10-30 and in the mock simulator (`simulator.py:621`). The rule for a chain of tasks is gone with the chain |
| §11 | nothing | — |

## Decisions 17 and 18

- The fourteen section headings are as at the tag. §6 and §10 have one line each.
- §1 and §12 are written again in place; findings 5 and 6 are in them.
- §13 has decision 18's sentence. No live passage holds the old rule; the entry of 2027-01-01 names it as the earlier one.

## The examples

Checked against the files and right: Example A whole, with both blob hashes; Example B (1), its 23 pairs before the first keystroke, 8,173 further `WAIT_UNTIL`s, 672 keystrokes, the chain `t018` to `t045` to `t057`, 104 threads; Example B (2), 2,908 dispatch runs, 17,448 children, `fork_cap` 48, every run shown; Example C, 883,764 µs, 672 and 28,245 wakes; §9's 499,904 µs and 60,500,512; `chrome-tabs.1` and its channel; the header's two schedule entries, which is what the combined rule wrote for that file. §2's example agrees with the library in `input_run`, `stimulus` and the first component. The four files hash as the manifest has them.

## The limits

§7's N-1 (an inference is a delay and takes no CPU) agrees with the simulator's guide at the tag, §11, on whether an inference should occupy the lane. §4's L-20, L-21, X-10, L-22, L-24, X-06, L-27 and L-28 agree with their sources; X-09 (versions) and L-26 (another boot's `pid`) are findings 1 and 2. L-24's two shares are decision 19's of the 14.5-to-14.8 spec, and dated.

## The changelog

- The entries of 2026-12-31 and 2026-09-06 are moved with their text unchanged. Every other older entry is unchanged but that of 2026-12-30, which has a note marked with its date; the note is right (`9634a793`, 2026-12-31; the 14.10 spec is silent).
- The library had 25 entries before sub-task 14.8 and has 32.

## The log

- "No memo tells him" of the `sudo` change is too strong. The memo of 2026-12-29 on the line for an ended process, as it stands, lists both `sudo` of a typed upgrade starting at 64.3 s (lines 57 and 58). It does not say that this changed.
- The mismatch on decision 8 of the 14.5-to-14.8 spec is real: it gives threads to the four measured session processes, and no file read has one.
- Nothing outside the chunk's files was seen to be K02's in `git status --short`; the other changed files are other chunks' or `_dev/TODO.md`, changed before the chunks began.

Not yet: six findings to be mended before the chunk is committed.
