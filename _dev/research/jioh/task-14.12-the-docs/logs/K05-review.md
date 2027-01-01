# K05 — review

2027-01-01. `docs/workload/archetype-plan.md`, `docs/workload/grounding-sources.md`, `docs/workload/measurement-overview.md`. Counted with read-only scripts of my own; no build, no test, no tool under `dataset/tools/meas/` run.

## Wrong against the code or a source — to mend

1. **`archetype-plan.md:47`, the cap of 8.** The passage on the machine, "a Dell XPS15 laptop with a quad-core Intel Skylake CPU (8 SMT threads)", is not in the entry of `ocallahan-atc17` (`docs/references.md`, line 82 on), and the entry says it "Grounds only that a parallel `make` build forks and execs many processes, mostly short-lived". So the document claims more of the source than its entry bears. Both quotations are in the paper, §4.1 (`_dev/research/jioh/2026-09-13-verification/sources/ocallahan-atc17/atc17-ocallahan.txt:657–658`, `:676–677`; the PDF's SHA-256 is the log's `589ec379…`). The log names the gap, for the references chunk; it is still open in the tree. Either the entry takes the passage and the use, or the sentence leaves.
2. **`archetype-plan.md:45`, "five open tabs, the median `glam` publishes for Firefox on Linux".** The entry of `glam` gives the median of each client's peak of concurrent tabs, 4.67, "so five tabs". Five is this project's rounding, and the figure is of a peak, not of open tabs. `grounding-sources.md:41` has the peak right.
3. **`archetype-plan.md:58`, "What decides is whether one stream of events can stand for the program."** `office-writer` replays its threads and the audit judged its merge faithful, one thread holding 99.97 % of each keystroke window's CPU (`_dev/docs/audit/jioh/2026-11-29-the-foreground-model-audit.md:24`). It moved to replay for the two defects of the per-input window rule (`_dev/docs/spec/jioh/task-13.3-the-correction-and-the-bless.md`, decision 7, which entries move to replay). The rule as stated does not give the inventory below it.
4. **`archetype-plan.md:155`, the tests "compile every entry from its tables, the 18 that a file replays included".** The fidelity tests compile sets of components (`dataset/tools/tests/test_measured_fidelity.py`, `_component_sets`). 13 entries have one, 9 of the 18 among them. No build and no batch job has one, and the two players and the call are only read for their CPU share. And no file replays 18: see 5.
5. **`measurement-overview.md:81`, "For 18 entries the recording itself is carried, thread by thread, and a file replays it".** 17 are replayed in files. `compositor-shell` is bound by nothing in `dataset/lists.yaml` or `dataset/shapes.yaml`, and the draws of `dataset/build.manifest.json` over the 5,618 files name 17 entries without it. `archetype-plan.md:118` says so itself.
6. **`measurement-overview.md:175`, "No other program was measured on two kernels."** Two more were. VS Code 1.138.0 was measured on `6.17.0-1022-azure` (`code-editor`) and on `7.0.0-1020-azure` (`code-editor-build-output`), and DKMS's build of NVIDIA's module on the same two (`module-build-orchestrator` and its typed counterpart), by the entries' scopes. What is true is narrower: no other was measured on two kernels in one state to compare them.
7. **`grounding-sources.md:106–107`, the three forms of citation.** "Here: … and those of §3" puts all of §3's sources among the scholarly. By the sections of `docs/references.md`, `pcmark10`, `mahoney-10gb`, `hippocamp`, `big-buck-bunny` and `steam-download-stats` are deployed-system, footnotes. The second form's "every source of a start, and `glam`" leaves them out.
8. **`grounding-sources.md:11` and `:16`, the letter B.** The document says `docs/references.md` uses its letters, and defines B as the form a behaviour is written in, grounded by an earlier tool. The entries `ocallahan-atc17` and `coetzee-arxiv12` are Role B for what a build was observed to do, many short-lived processes, and not for a form. The one of them `archetype-plan.md` cites has no role under the table as written.

## Against the brief

None found. The headers, the register and the sentence on the tag are there, no story of the change of direction is told, no pointer leads to a path that leaves, every id exists in `docs/references.md` and every path named exists. Nothing is said of 박이안, and no measure or contract is changed.

## Smaller

- `measurement-overview.md:32` and `:43`, "tables, recordings, or both": no entry has recordings alone. All 18 carry their pooled tables as well.
- `measurement-overview.md:141`: "which wake 9 to 71 times a phase" reads as of `utility/libuv-worker` too, which wakes 5.4 times a second. The range is the five event parts'.
- `measurement-overview.md:246`: the census of 2026-10-07 gives the command line where there is no counterpart, but the parent of every recorded process of a program, not only of those (`dataset/desktop-map.yaml`, the header's `parent`).
- `measurement-overview.md:293`: the huge-page mode of `code-editor-build-output` is rightly left unknown. The record narrows it: `dataset/tools/meas/campaign/run.sh` neither sets nor records the mode, and the runner's own on 2026-12-27 was `madvise` (`_dev/research/jioh/task-14.5-to-14.8-the-datasets-material/campaign/method.md` §2, the venue). Not said in the document or the log.
- `archetype-plan.md:58`: the shares 3.4 %, 3.8 to 4.1 %, 8.0 to 8.9 % and 77 to 78 % were read off two repeats a job (the same `method.md` §8). Not said.
- `archetype-plan.md:101`: the reason given for blocks that end at their recorded time is the snap refresh's. For the backup it is two of twelve repeats ending 60 s late behind a helper thread's wait (the entry's `modeling_notes`; `building-plan.md` §6.2 has it).
- `grounding-sources.md:24`, "Three files cite sources": `dataset/thread-streams.yaml` carries `meas-ci` tags in `source` too.

## The row, the decisions and the log

- The row of K05 is met: two documents written again whole, the library's 32 entries with 18 compiled from recorded threads, the third passed through, `image-editor`'s three values, the audio player's empty window. What the tree holds changed outside the three files belongs to other chunks running at once; no change outside K05's files could be laid to it.
- The log is sound but for one line: `dataset/thread-streams.yaml` gives `code-editor-build-output` both its campaigns as a list. Only the library's `threads` has the later alone.
- Its mismatches are real: the ledger tool leaves out the typed-into campaign, whose pooled record flags none of the 38 failing values, and `conftest.py` links a `replay` that is not there.

## Counted again and right

- The library: 32 entries, 12, 10, 6 and 4 by kind; 16, 13 and 3 by lifetime; 18 with `threads`; 515 quantile tables and 5 constants; every `scalable` empty; 1,557 jobs in each module build; each entry's campaigns and its id in the lists.
- The sources: 35 registered, 20 cited by the three files, the 12 cited by nothing as the log lists them; the table of starts against `references` in `dataset/lists.yaml`.
- The recordings: 18 releases, 554 files, 2.64 GB, the repeats by phase in all 18 rows.
- The releases: 27 campaigns, 26 releases, each in the table and each used.
- The ledger, from the pooled records: 640 values, 544 met, 9 by the floor, 41, 36, 10, 6 and 3; 78, 40 and 38 for the second editor campaign; every half-width in §7.
- December 2026: the draws 18.9, 19.4 and 23.4 %; the comparisons on one runner; the two kernel checks; the lone replays; the `provjobd` counts; the training run's 1,413.8 s.
- The files: 74 s to 22,840 s, 2,809 at the level `open`, each with the audio player.

## For other files

- `docs/data-contracts.md:338` cites `workload/measurement-overview.md` for Tracker's threads running `SCHED_IDLE` at nice 19. The document no longer says it. `dataset/lists.yaml`, the entry `index`, `own_values`, does.
- `docs/README.md:72` and `:118` still say a 29-entry inventory.

Not yet: 8 findings to mend before the chunk is committed.
