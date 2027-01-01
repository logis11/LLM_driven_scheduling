# Review of chunk K11 — `docs/guidebook/dataset/02-the-archetype-library.md`

2027-01-01. Line numbers are the working tree's. The volume and its diff against `docs-before-14.12` were read through. Nothing was built and no file of the chunk was changed. Counted again by read-only scripts of the scratchpad: the library's entries, parts and table means; the 28 files kept in `dataset/build/shapes-single/`, each hash equal to the manifest's; the wakers of the input-serving thread in one repeat of each of the six applications. Every English quotation of four words or so was searched for in the repository. The status header is not a finding, as the task says.

## Wrong against the code or a source — to mend

1. **Line 104, two quotations of `docs/simulator/interpretation-contract.md` §3 that it no longer holds.** "relative sleeps drift under delay, silently lowering demand exactly under bad configs" now ends "exactly where the CPU is contended". "Periodic tasks use TIMER, never SLEEP loops" is gone: §3 has "Periodic work is never a loop of SLEEPs", and then that a recorded application waits on `cycle:` and only an entry compiled from its tables uses `TIMER`. Chunk K03 changed them; its log lists both. The other quotations of the contract (lines 108, 122, 126, 369) stand.

2. **Lines 137 and 719, which wakes go to an `app:` channel.** Line 137: the input-serving thread woken by "key 아닌 바깥 사건" waits on `app:`. Line 719: "그 밖의 바깥 사건" of the six applications comes on `app:`. Only an event the measurement's own input caused — a pointer event, a key or a request of the driver's — and the serving thread's timer-started runs do (`dataset/tools/wlc/threads.py`, `_event_marks` and the docstring, D17 and D19; `docs/harness/metrics.md` §4.2; `dataset/README.md`, the table of `wake`). Any other outside wake is a `WAIT_UNTIL`. In the driven phases of Writer, VS Code, Chrome and Thunderbird the streams read hold no such event at all. The volume's own example shows it: `writer.t033` is the serving thread and has 8,025 `WAIT_UNTIL`, and its report has `events_marked` 0, so all 7,637 `app:` waits are timers. Line 496 has it right.

3. **Lines 1398–1402 and the row at 1426, what a replayed application does not keep.** "남는 한계는 셋입니다", and the second is of wakes from outside the application alone. A wake one thread of the application gives another, off the path of an input, keeps its recorded time as well, whoever made it (`threads.py`, docstring: "woken from outside, by another thread of the tree (D10)"; `docs/workload/measurement-overview.md` §5; `dataset/README.md`, "one thread's wake of another included"). In `threads-code-editor-r01`, driven, 39,387 runs of the serving thread have another thread of VS Code as their waker. A reader takes the threads of an application to wake one another as the schedule lets them; they do so only on an input's chain. Line 359 rightly gives the other rule for a job.

4. **Lines 17 and 184, the 18 entries and `cpu-batch`.** Line 17: 18 entries are not compiled from their tables, and such an entry's table "compile되지 않습니다". Line 184: with `threads`, the other params and the `pattern` are not compiled. `cpu-batch` is one of the 18, and `replay_spec` in `dataset/tools/wlc/compiler.py` replays its `kdenlive_render` alone: `python3` compiles from the pattern and its `python3_run` and `python3_block` (the entry's `modeling_notes` say so). The table at 4.2, line 359 and section 6.3 have it right; the head contradicts them.

5. **Line 1201, the session's 103 processes "모든 파일의 process table에 적히지만 thread가 없습니다".** Two of them have threads where they are a job's first process: Tracker's miner with `index`, `snapd` with `snap-refresh` (`docs/data-contracts.md` §4, "but one that is a job's first process"; `dataset/README.md`, `processes`). In `none--index--alone` the table is exactly the 103, and the task `index` belongs to pid 2200, `tracker-miner-f`; in `none--snap-refresh--train-terminal--alone` 112 threads belong to `snapd`. The volume's own section 7.4 is of the first.

6. **Line 1404, what in the files compiles from tables.** "파일에 들어가는 것 가운데 여기에 드는 것은" names `renderer-hidden`, `python3`, `package-upgrade`, `file-indexer` and the builds. `package-upgrade-typed` (`upgrade-terminal`, `upgrade-editor`) and `package-lists-update` (`package-lists`) are in files, carry no `threads` and are batch loops. The sentence is not limited to the 25 entries, as line 359 is.

7. **Line 678, where the files the decisions name can be read.** They are said to be at the tag `dataset-before-14.9`. `c1-compile` and `c3-creation` are. Of the other files the volume names, `c6-dual` (line 767), `c1-gaming` (1286) and `c2-p2a` (1337) are not in that tag's `dataset/timelines/`; they left in 14.7 and are at `dataset-before-14.7`. `dataset/README.md` names both tags.

8. **Line 660, the wake rate's ratio of the untraced control, "0.97–1.08".** `docs/workload/measurement-overview.md` §8 now has 0.97–1.04. In the library the largest resolved ratio of a wake rate is 1.037, `web-browser`'s `Chrome_IOThread`; none reaches 1.08. The run means' 0.72–0.98 stands.

9. **Line 1081, "the encode declares no class".** The library no longer says it. `video-transcoder`'s `modeling_notes`: "Every thread runs at the default policy and nice 0: the encode sets no value on itself." The old words left in `1cb1f015`, sub-task 14.7. It is also a remnant of `declared_class`.

10. **Line 670, "precision on one configuration, not representativeness", as the words of `_dev/archive/2026-09-20-dataset-validity-review.md`.** The review does not hold them. Its line 19: "What it establishes is precision on one configuration. It does not establish representativeness across the dimensions the campaign holds fixed". The meaning is right; the quotation is made. The chunk cut the sentence before it and kept this one.

11. **Line 1428, the row "compile당 CPU 약 10 % 많음" for `module-build-orchestrator`.** The figure is in `build-orchestrator`'s scope alone, read by a `-j1` phase of the kernel build (9.6 D4, D9). `module-build-orchestrator`'s scope says only that the build ran at `-j8` on one CPU; no `-j1` of it was measured. The row gives it a number it does not have. It is the earlier volume's row, kept.

## Against the brief

None. No story of the change of direction; `declared_class` stands only as what the lint refuses and as dated history. Every source id is in `docs/references.md`. Nothing is said of 박이안.

## Smaller — not required before the commit

- Line 282 sends the reader to §3's `WAIT` row for how an early wake is held. The row now says "by the channel's kind (below)"; the rule is in §3, "The channels".
- Line 1424: for `cpu-batch`'s `python3` the ground given is `modeling_notes`, which say nothing of a stage order. The code bears the row out; the record named does not.
- Line 641: the sentence quoted with "91–93 %" is `office-writer`'s alone. The others' scopes have 94 % (`mail-client`), 94–95 % (`image-editor`, put in by the chunk) and 92 % (`audio-player`).
- Line 424: `interactive` is given as 9.5's alone; the library's tags hold `interactive:2026-12-27` and `2026-12-27b` too, of `code-editor-build-output`.
- Quotations of changelogs that are near their source and not word for word, all older than the chunk: lines 230 (9.5 D71), 280 (9.5 D16), 311 (9.5 D13), 422 (9.5 D27), 608 (9.5 D34), 1214 (9.9 D3), 1222 (9.9 D29).

## Checked and right

- **The head.** 32 entries, 25 described, the seven names; the roster's order and its marks; 2,781 lines, 76 before `archetypes:`; v0.3; all 32 `meas`, all `scalable: []`; three spawn pairs; two constructors; the knobs' table.
- **What compiles from what.** The table of 4.2 and the line in each entry's section against `replay_spec`, the 18 `threads` params and `dataset/thread-streams.yaml`; the delivering and serving threads named in 5.2 to 5.7; the three cycle threads; `compositor-shell` as its notes have it. Section 6.3 says that one program of `cpu-batch` is replayed. No kept file holds a `TIMER` or a `LOOP`.
- **The table of parts** (2.4): every count of components, timer and event; nine `launch`; four operations; one heavy event.
- **The worked example.** `writer--alone`: the hash, the seed, repeat 4 from 1.80 s, three tasks, 975, 7,637, 8,025 and 16,637, 5,485,102 µs, the program's head, the first wakes, the pids 2468 and 2469.
- **Other files opened.** `upgrade`'s first ops; `build-editor`'s 17,448 entries, cap 48, 20,358 ops, `RUN 638` and `695`, job 1's `sh` and `gcc`; `dkms` with 9,980 and 48; 14 threads of `export`; 17,993 cycles on nine threads; 60,000 on 82.
- **Values changed or added.** `image-editor`'s ±4.98 %, ±5.40, ±5.38 and ±15.95 %, and that they are the only ones outside every class; `video-editor`'s 2,872.4 s and 4,832 s readings; `audio-player`'s command; VS Code's 84–93 ms and about 20 ms, the call's 97 % (the audit of 13.2); 35 sources (9, 23, 1, 2); 27 campaigns; the operations' rates.
- **nice and policy** against `docs/data-contracts.md` §4, §5 and §7 and the kept files' process tables.
- **The quotations of `measurement-overview.md`** (§3, §6, §7, §11; 15.7–83 %; 1.26–1.44) and of `dataset/README.md`, as they stand now.
- **The limits table.** The other rows, against the entry's scope or notes or the decision named in the row.
- **The history.** The rows of 2026-12-08, 2026-12-20 and 2026-12-27 against the commits and the specs' decisions.
- **Pointers.** None to volumes 1, 3, 4, 7 or 8, in Korean or English; volume 6 alone is pointed to. None to a document that leaves. The anchors of the contents match the headings.

## The row, the decisions and the log

D-6 is kept: the head has its line, no section is written for any of the seven entries, and none teaches the replay; section 2.9's third step and lines 242 and 359 say it in the length the older steps had. The chunk's diff is its one file; the other changed files in the tree are other chunks'.

The log's mismatch on VS Code's assistant is real: `code-editor`'s scope says the build "ships no assistant runtime", and `code--alone` lists `@github/copilot-linux-x64/index.js`, with one thread of it a task. Its note for K03 is overtaken: the contract has been edited since, and finding 1 is the comparison it asks for.

Not yet: 11 findings to be mended before the chunk is committed.
