# Review of chunk K03 — the simulator's brief and the interpretation contract

2027-01-01. Read: the two documents, their state at `docs-before-14.12`, `docs/data-contracts.md` §1, §4, §5, §7, §9, §11, §13 and its changelog by search, the four memos, `docs/harness/metrics.md` §4, §5 and §12, the schema's descriptions, `compiler.py`, `program.py`, the canonical lint, `threads.py` where it writes programs, the mock simulator whole. A script of the scratchpad read the 26 kept files under 1 GB whole. The two over 1 GB were not read. No build, no test.

Line numbers are of the documents as they stood at this check.

## Wrong against the code or a source

1. **`simulator-guide.md`, "The file's end": "with no application open, nothing is pinned after the last job's start".** Not so. `none--snap-refresh--train-terminal--alone` has no application open; its last job starts at 64,267,303 µs, and 2,035 `WAIT_UNTIL`s of `snap-refresh` stand after it, the latest at 74,365,932. Two library entries replay their blocks at recorded times, `snap-refresh` and `incremental-backup-button` (`blocks: recorded-time` in `dataset/archetypes.yaml`; `threads.py:943-945`). Of the 137 files with no application in front and none behind, 24 hold the first and 22 the second. The interpretation contract §2, of this same chunk, lists the times of `WAIT_UNTIL` among the pinned ones. What holds is the sentence before it: the latest arrival, depart or wake is not the end. The same clause is in `docs/data-contracts.md` §4, **The file's end**, which is not K03's. The memo of 2026-12-31 §1 says it of `none--train-terminal--alone` alone, where it is true.

2. **`simulator-guide.md` §7, the table of what a memo says that a later source replaced, lacks one.** The memo of 2026-12-20, TL;DR, says the session's 103 processes are there from the file's start. Since then a session process that is a job's first process starts with the job (the data contracts §4, **The session**): `tracker-miner-f`, `pid` 2200, arrives at 60,000,000 in `none--index--alone`, and `snapd`, `pid` 644, at 60,000,000 in `none--snap-refresh--train-terminal--alone`. It bears on the simulator: such a process takes its values at its start, and an entry naming it earlier is refused.

3. **`interpretation-contract.md` §3: "Archetype names exist only at compile time and stand in no file."** `snap-refresh` is an archetype's name, and it stands in the files: in the thread ids `snap-refresh.t000` and on, and in `ground_truth`. It is there as the list's entry and the task's id, but the sentence as written is false. The earlier text said that the simulator's core never sees archetype names.

## Against the brief

None that must be mended. Both headers are right, the creation dates kept. Nothing is said of 박이안. The simulator before EEVDF is named only where a contract or a memo points at it.

## Smaller

4. `interpretation-contract.md` §2, the pinned times: "the starts of a video's or a call's cycles" leaves out the audio player. In the files of the level `open` I looked at, the thread woken on `cycle:` is the audio player's, `mpv-audio.t000`. §3's table has it right.
5. `interpretation-contract.md` §3: a task's WAITs on its `timer:` channel "pair one to one" with its timer wakes. Each hidden-tab renderer has one WAIT more than it has wakes, its last (`compiler.py`, `_measured_unroll`, its closing WAIT; 517 WAITs and 513 wakes over four tasks in `chrome--alone`).
6. `simulator-guide.md`: a thread still running at the file's end is in §6 among what the measures take as given (`metrics.md` §12, item 6), and in §8.3 among what is open. The row says so itself; a reader meets it as both.
7. `simulator-guide.md` cites some sections with no word of what they hold: the data contracts §5, rule 7 (how the daemon learns who has ended), and §14 (the changelog).
8. `simulator-guide.md` §6 sends 인경민 to `metrics.md` §12, whose item 3 puts a `WAIT_UNTIL` on the thread's event channel; the interpretation contract §3 gives it a channel nothing else names. The log reports this. It makes no difference in the 26 files: no wake falls on a plain `event:<thread>` channel.

## Checked and found right

**The brief.**
- Every other fact given as fixed was compared with the place it names and is fixed there. The quotations of §7 are exact.
- From the manifest: 5,618 files; 13,161 and 3,329,591,811 bytes and the two files named; median 166,953,012 bytes; 1.858 TB; 74 s to 22,840 s. The kernel build: 17,448 entries, cap 48.
- The fourteen open points: no contract or memo decides any, item 6 above aside. Each reading given is what `harness/tools/tests/mocks/simulator.py` does, and the section says it is a reading and not a rule. The process whose `t_depart` is the file's end is open, in the memo's words.
- The asks of the four memos are all in §8.2, none closed. The four memos have no diff against the tag.

**The interpretation contract.**
- Ops in the 26 files: `RUN`, `SLEEP`, `WAIT`, `WAIT_UNTIL`, `WAKE`, `FORK`, `EXIT`; no `TIMER`, no `LOOP`, no `RUN` of 0, 154 `SLEEP`s of 0. §3 has each.
- Channels waited on: `input:<thread>`, `input:<thread>@<waker>`, `app:<thread>`, `app:<thread>@in`, `app:<thread>@<waker>`, `cycle:`, `timer:`, `event:<thread>`, `event:<thread>@<waker>`, `children:`, `job:`. The table has the eleven and no other. Wake events fall on `input:`, `app:`, `app:…@in`, `cycle:` and `timer:` alone. Every `WAKE` with no channel goes to a spawn-table child.
- Every program's last step, the order of events and of processes, the jobs of 6, 8 and 10 members, the module build's tail after its wait, the two parts of one start, and `deja-dup` at 0 s with its 118 threads at the press are as written.
- The three sentences removed as settled:
  - the strict idle band: the data contracts' changelog, 2026-12-19, "in place of the strict band", and §7, **Weights**;
  - a policy's seeded draws: the Phase 14 spec, decision 5, EEVDF alone;
  - the waker's deadline on a `WAKE`: no op the compiler writes carries one, no file holds a `TIMER`, and the data contracts §9 give the `deadline` line to a `TIMER` task alone. Only the schema's description still has it, as the log says.
- "No WAKE targets the orchestrator", also removed, is false of the module build (`compiler.py`, `_join_parts`).
- The sentences added describe the compiler, the lint or the schema. The three the log names as new — a `TIMER`'s first tick, a `SLEEP` of 0, a `WAKE` with no channel — rest on `linter.py:371-378`, `threads.py:946-949` and the schema's `WAKE` description. None is a new rule.

**The log.** Its counts come out again. Its mismatches in the schema, in `compiler.py:1` and in `metrics.md` §12 are real. Under `docs/simulator/` nothing but the two files changed, and nothing under `simulator/` did.

## For the main session

`docs/data-contracts.md` §4, **The file's end**, holds the clause of finding 1, and its chunk is already committed.

**Not yet: 3 findings to mend before the chunk is committed (1, 2 and 3).**
