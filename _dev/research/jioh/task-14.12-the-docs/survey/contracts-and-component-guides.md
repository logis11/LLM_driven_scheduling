# Survey — the data contracts, the simulator's guide, the daemon's guide

For sub-task 14.12's work list (`_dev/docs/spec/jioh/task-14.12-the-docs.md`, decision 21; its decisions 13, 15, 17 and 18 bear on these files). Surveyed 2027-01-01 at `be619052`. Read whole: `docs/data-contracts.md` (759 lines), `docs/simulator/simulator-guide.md` (339), `docs/daemon/daemon-guide.md` (197), the four memos to 인경민 since 2026-12-19, `daemon/README.md`, `docs/daemon/llm-conditions.md`, `docs/daemon/combined-rule.md`, `docs/harness/metrics.md`, `docs/simulator/interpretation-contract.md`.

Held against: `dataset/schema/workload.schema.json`, `dataset/tools/wlc/`, `dataset/archetypes.yaml`, `dataset/build.manifest.json`, `dataset/build.index.json`; `daemon/daemon.py`, `daemon/tools/conditions/`; `harness/tools/harness/`, the mock simulator `harness/tools/tests/mocks/simulator.py`. Of the 28 files standing in `dataset/build/shapes-single/`, 13 were streamed whole and their ops and channels counted; the other 15, the two largest among them, were not. Nothing was run: no daemon, no simulator, no build.

`DC:N` is a line of `docs/data-contracts.md`, `SG:N` of the simulator's guide, `DG:N` of the daemon's guide. `M12-19`, `M12-20`, `M12-29`, `M12-31` are the four memos, `docs/memos/2026-12-19-the-pivots-contracts.md`, `2026-12-20-the-process-table-filled.md`, `2026-12-29-the-line-for-an-ended-process.md`, `2026-12-31-the-files-end.md`.

---

# Part A — `docs/data-contracts.md`

## A1. The sections

| § | Title | Lines | What it fixes | Writes → reads | Direction |
|---|---|---|---|---|---|
| — | Title and preamble | 1–10 | who the document is for; what "frozen" means; which sections are on the new direction | — | mixed; stale (A2) |
| 1 | How everything connects | 12–72 | the pipeline, the information boundary, the index of ten contracts | — | **earlier**, but for six status cells of the table |
| 2 | Archetype | 74–153 | an entry of the behaviour library | written by hand and by `dataset/tools/meas/` → `dataset/tools/wlc/library.py`, `compiler.py`, `threads.py` | format stands; two examples describe a compile the compiler no longer does |
| 3 | Timeline | 155–198 | one file's tasks, input, focus, operations | `dataset/tools/wlc/compose.py` → `dataset/tools/wlc/timeline.py` | **new** (2026-12-27); nothing wrong found |
| 4 | Workload (canonical), and its two views | 200–347 | the workload file, the process table, the run file, the daemon's view | `dataset/tools/wlc/compiler.py`, `process_table.py` → `daemon/tools/conditions/table.py`, `harness/tools/harness/reader.py`, the simulator | **mixed**: process table, run file and file's end new; the visible projection earlier; the examples of a removed set |
| 5 | The process list | 349–381 | the snapshot, the query points, when a process has ended | `daemon/tools/conditions/table.py` → `rules.py`, `catalogue.py`, `llm.py` (inside the daemon) | **new** |
| 6 | Proposal | 383–411 | the recognizer's answer | nothing → nothing | **earlier**, whole |
| 7 | The schedule | 415–479 | the schedule, and what the simulator does with it | `daemon/daemon.py`, `daemon/tools/conditions/values.py` → the simulator; `harness/tools/harness/reader.py` `schedule_key` hashes it | **new** |
| 8 | The daemon's record | 483–526 | what happened at each query point | `daemon/daemon.py` → `harness/tools/harness/reading.py`, `runner.py` | **new** (2026-12-29) |
| 9 | Trace | 530–594 | the trace's header and nine event types; which measure reads what | the simulator → `harness/tools/harness/reader.py`, `primitives.py`; the daemon reads `process_end` alone (`daemon/daemon.py:151`) | **mixed**: the events, the measures' table and `process_end` new; the examples and the last paragraph earlier |
| 10 | Driver table | 597–626 | the table from a mode to a configuration | nothing → nothing | **earlier**, whole |
| 11 | Invocation | 630–676 | the two command lines, the loop, the store of answers, the mechanics | `harness/tools/harness/runner.py` → `daemon/daemon.py`, the simulator | **new** (2026-12-29) |
| 12 | Terms used in this document | 680–704 | glossary, 21 rows | — | **mixed** |
| 13 | The freeze rule | 706–708 | who may change a contract | — | **earlier** rule, with two sentences of the new practice (A4) |
| 14 | Changelog | 712–758 | the dated changes | — | record |

## A2. The stale passages

The three checks asked for by name come first, then every section in order.

**§9's second rule (DC:593) — stale, confirmed.** It says in its own first sentence that its definitions of a periodic job and of starvation are no measure since 2026-12-31. What it then points at is gone: "`harness/metrics.md` … §6.2 there" and "§6.1 there" are sections of the document before 14.11; `docs/harness/metrics.md` §6 is now "The runs of a file". No module of `harness/tools/harness/` computes starvation or reads a `deadline` line's fields beyond holding them to the format (`reader.py:33`). The passage also names the game chain (`game.chain.1`), removed from the library on 2026-12-20, and "the reference simulator … since its stage Y". Its first half, the closed event set and the `x_` prefix, stands (`reader.py:110–114`).

**§4's visible projection (DC:322–341) — stale, confirmed.** It gives `tasks` with `name`, `declared_class`, pinned times, per-task `focus` and folded `children`. Nothing builds or reads that: `daemon/tools/conditions/table.py:42–75` takes `meta.id`, `meta.duration_us`, the process table whole and the `focus` intervals. The schema refuses `declared_class` (`dataset/schema/workload.schema.json`, `additionalProperties: false`; `dataset/tools/tests/test_canonical.py:54`). The true view is stated 20 lines on, at DC:345, in the same section.

**§1, §6, §10, §12** — below, in order.

### Preamble

| Lines | States | What is so |
|---|---|---|
| 4 | "Everything the three of us build"; real examples in §2–§4 | the owners are 인지오 and 인경민 (14.12 spec, decision 13); §4's examples are of a set removed on 2026-12-27 (DC:202 says so) |
| 6 | the `cpu_scheduler` config schema of `recognition-vocabulary.md` is frozen; the proposal and the driver table froze; "every contract is now frozen" | no program of `daemon/` reads that schema, and of the harness only the lint of `harness/boot-defaults/`; `daemon/driver-table/` does not exist |
| 6 | a change "takes everyone's sign-off plus a changelog entry" | against practice since 2026-12-19 and decision 18 |
| 8 | the process table, §5 and §7 are on the new direction, §8 and §11 rewritten 2026-12-29, and "every other section describes the project before the change" | not so already of §2, §3, the run file and the file's end in §4, and §9's `process_end` and measures. The whole paragraph is a notice whose reason ends with 14.12 |

### §1 (DC:12–72) — whole, decision 17

| Lines | States | What is so |
|---|---|---|
| 14 | the daemon does all its work before any simulation; the simulator gets "a finished schedule of configurations" | under the two LLM conditions the daemon and the simulator take turns (`runner.py:290–314`, `daemon.py:170`); under the other five it holds. "Never talk at run time" holds: neither starts the other (§11) |
| 16–45 | the diagram: visible projection, telemetry → recognizer → proposal → validator → mapper, config schedule, recognition log; `ground_truth` to the daemon and the harness | the daemon's parts are `table.py`, `rules.py`, `catalogue.py`, `llm.py`, `values.py`. Missing: the trace's way back to the daemon, the store of answers, the dataset's index, the solo views |
| 49 | timelines say "what each moment truly means" | no timeline carries a label or a segment (`timeline.py:62`); the label is the compiler's (`process_table.py:264`) |
| 50 | the run file is "the events"; the projection is names, counts, classes | as §4, DC:313–319 and 345 |
| 51 | the recognizers: two name tables, random, the oracle; validated, clamped, mapped; a recognition log | the seven conditions (`daemon.py:62–64`) |
| 52–53 | the simulator takes a config schedule; the harness compares recognition logs with `ground_truth` | §7, §8; the harness sets the LLM's answers against the labels from the store of answers (`reading.py:9–11`) |
| 55 | "`ground_truth` reaches only the oracle recognizer and the grader" | the ground-truth condition (`daemon.py:111–114`) and the harness |
| 59–70 | the index of contracts | row 1 (archetype) stands. Row 3 names "oracle, grader". Row 4's shape is replaced. **Row 5** (proposal) and **row 9** (driver table, three paths that do not exist) have no subject. **Row 7** still says "Recognition log … the `proposal` slot", replaced 2026-12-29 by the daemon's record. **Row 10** says "frozen (2026-09-11)", written again 2026-12-29. Row 8's status names none of the trace's changes |

Two facts for whoever rewrites the index:

- **The contract numbers are not used consistently.** The index has archetype 1, timeline 2, workload 3, run file 3a, schedule 6, trace 8. The changelog uses "Contract 2 (archetype)", "Contract 3 (timeline)", "Contract 4 (workload)" in the entries of 2026-12-20, 12-27, 12-30 and those of Phase 13 — the section numbers — and "3a", "6", "8" in the entry of 2026-12-31, which then says "contract 4 (process table)". `simulator/src/sim.cpp:1589` and two of the simulator's tests cite "contract 10".
- **Two formats that cross between programs have no section and no row.** `dataset/build.index.json`, written by `dataset/tools/index.py` and read by `harness/tools/harness/index.py`, is described in DC:713, `dataset/README.md:24` and `docs/harness/metrics.md` §2. The store of answers, written by the daemon and read by the harness (`reading.py:31–45`, its fields `key`, `answer`, `prompt`), is described in §11 by its key alone; its line's fields are in `daemon/tools/conditions/llm.py:178–180` and nowhere in a document.

### §2 (DC:74–153)

| Lines | States | What is so |
|---|---|---|
| 82 | 32 entries; the list; every entry measured | true: 32, `category_source: meas` on each |
| 80 | the `threads` binding; such an entry's pattern and other params are not compiled | true; 18 entries carry `threads`, `code-editor` and `cpu-batch`'s `kdenlive_render` among them |
| 111–151 | Example B, `code-editor`: one merged event stream per task, a fresh draw per wake, "a compiled editor program is thousands of concrete numbers" | **contradicts DC:80.** The entry replays its recorded threads: `code--alone` compiles to 104 threads, 256,014 `WAIT_UNTIL`, and waits on `input:`, `app:` and `event:`; no `timer:` channel, no component drawn |
| 151 | "`code` in the core set, `text-editor` in the familiarity ladder's tier-4 files … several experiments are built on" | the core set left on 2026-12-27, the familiarity ladder on 2026-12-20 |
| 103–104, 109 | Example A shows `kdenlive_render`'s tables as what is drawn from | the table pair is a stated statistic; that binding replays (DC:80). `python3`, the example's subject, is compiled from its tables: true |
| 109 | `scalable`, "the lane-scaling compile pass" | the field is there and empty in all 32 entries; wlc requires it (`linter.py:25`) and reads it nowhere, so there is no such pass |

### §3 (DC:155–198)

Nothing stale found. The example's seed is right (the first four bytes of the SHA-256 of `code--train-editor` give 316230152), and its length, 1,797 s, is the manifest's. `process_names` (DC:196) is still accepted by `timeline.py:120`, and no file carries it, as the line says.

### §4 (DC:200–347)

| Lines | States | What is so |
|---|---|---|
| 202, 206–269 | Examples A, B and C of `c2-p1a` and `c1-compile` | files of the set removed on 2026-12-27; DC:202 states it. `derived_from` is now `dataset/build/shapes-single/<id>.timeline.yaml@…` |
| 220 | "Tracker's index … in `c2-p1b`" | the same |
| 225–236, 261 | (1) the editor is one task, its program WAITs on `timer:editor` and draws | the editor of every file of the rule is one task a recorded thread, as §2 above. "In the core set 95 of the 103 measured tasks" is of the removed set |
| 222–269 | the ops and channels shown are RUN, WAIT, WAKE, FORK, EXIT; `timer:`, `event:`, `input:`, `children:`, `job:` | **the section never states `WAIT_UNTIL`, `SLEEP`, or the `app:` and `cycle:` channels**, the most frequent of what a file holds: `WAIT_UNTIL` is 256,014 of `code--alone`'s 575,000 ops, `cycle:` 60,000 of the call's wakes. They are in §14 (2026-11-30) and in the interpretation contract §3 |
| 261 | "a trailing TIMER … or an unbounded LOOP" | wlc emits no LOOP; TIMER comes only from `compiler.py:431–454`, for a periodic entry with no replay, and all three periodic entries replay. None of the 13 files read holds either |
| 271 | "Across the core set a file holds from none (seven files) to 1,370,845 (`c6-dual`)" | stale twice: `c6-dual` left on 2026-12-20, the set on 2026-12-27 |
| 304 | the session's 103 processes are each there "from the file's start" | **not so where the process is a job's first.** Tracker's miner (pid 2200) in a file with `index`, and `snapd` (pid 644) in one with `snap-refresh`, start with the job (`process_table.py:201–203`; `none--index--alone`: `t_arrive` 60000000) |
| 304 | a session entry's task carries the session process's wakes | true of the compiler; the rule's files hold no such task (`dataset/shapes.yaml` lists none; `dataset/README.md:116`) |
| 306 | a job's first process, and a typed start's processes | silent on two cases the compiler has: a job started from its own program's window has its process from the file's start (`process_table.py:246–247`; stated only in DC:719), and the processes between an upgrade and the module build it starts begin with the second part and carry no close (`:232–245`; only in DC:713) |
| 322–341 | the visible projection | above |
| 343, last three sentences | what the end was "until this date" | true history; the two figures, 1,454 s and 60 s, are right |

A consequence of DC:306's second gap, for 인지오 and not a document's fault: under `backup-now` the job's first process starts at 0 s and its work at 60 s or later (`none--backup-now--snap-refresh--open`: process 2517 at 0, its first thread at 60,000,000 µs). "A job's time to finish", `process_end` less `t_arrive` (DC:588, metrics §4.4, `primitives.py:242`), so counts the stretch before the button is pressed. The stretch is the same under every run, so the harm is not moved; the time itself, and the Linux default's and the solo run's numbers, are larger by it. No process starts at the press, so it makes no query point either.

### §5 (DC:349–381)

| Lines | States | What is so |
|---|---|---|
| 351 | the wording and the answer's form "are the daemon's (인지오's sub-task 14.10)" | settled: `docs/daemon/llm-conditions.md` §2 and §3 |
| 351 | "It replaces the telemetry frozen 2026-09-06" | history |
| 381 | "§1's statement that the daemon finishes before any simulation starts no longer holds" | falls with §1's rewriting |

The seven rules agree with `table.py:112–148`, `daemon.py:117–122` and `daemon.py:194–255`.

### §6 (DC:383–411) — whole

No program writes or reads a proposal. The LLM's answer is `{reading, nice}` or `{reading, can_give_way}` (`llm.py:59–79`), and its form is stated in `docs/daemon/llm-conditions.md` §3, not here. DC:385 points to §10; DC:411 to `llm_vocab`, `llm_algo`, `llm_full`, the validator's five rules and `recognition-vocabulary.md`, all gone.

### §7 (DC:415–479)

| Lines | States | What is so |
|---|---|---|
| 442 | the switch's cost is "charged as the simulator charges it today" | "today" is `main`'s CFS of 2026-12-19, where a holder other than the last one pays before its work (`simulator/src/sim.cpp:1323`). The rule is stated in no document |
| 471 | "This replaces the strict band of `declared_class: idle` (§4)" | §4 no longer states that band |
| 440 | Ubuntu's changes are read "when the simulator is compared with real Linux" | stands (sub-task 14.14) |
| 417 | "replaces the config schedule frozen 2026-09-06" | history |

Otherwise in step with `values.py`, `daemon.py` and the mock simulator. The weights' table equals the mock's, all 40 values.

### §8 (DC:483–526)

| Lines | States | What is so |
|---|---|---|
| 526 | what the harness reads from it: questions, times, unread answers, values changed | **one use is missing.** The harness takes `key` from each query and reads the answer in the store for the measure of the reading (`reading.py:9–11`; metrics §8). `reading.py:187–205` also keeps the counts of `why`, the faults by kind and the query times |
| 522 | the clause is `name:<entry>` | the daemon writes the profile, `name:desktop-environment`, with `:parent` or `:ancestor` where that matched, and `name:added:<name> <words>` for an addition (`rules.py:91–106, 155`) |
| 518 | `setting` is the condition's setting | the catalogue's is written as `{}`: its directory is left out (`daemon.py:104`) |
| 485 | "replaces the recognition log" | history |

### §9 (DC:530–594)

| Lines | States | What is so |
|---|---|---|
| 532 | "Frozen 2026-08-28" | changed 2026-10-31, 12-19, 12-29, 12-31 |
| 534 | "same config schedule" | the schedule |
| 539 | header example: `c1-office`, `"condition":"fixed"`, `schedule_entries` 1 | neither exists; the fields are right (`reader.py:44`) |
| 549–553 | `build`, `build.j1.sh`, "(c1-compile, §4 …)" | ids are now `build-terminal.j1.sh`; the form is the same |
| 567–568 | "one line per periodic job", `game.chain.1` | the game is gone. With no TIMER in the files read (§4 above) no `deadline` line can arise from them, and no measure reads one. The type stays in `reader.py:33` and its closed set |
| 560, 565 | `timer_tick`, `blocked_on: timer` | the same: allowed (`reader.py:40, 42`), with no TIMER to cause one |
| 570–572 | the `config_applied` example with `algorithm` and `provenance` | the comment above it gives the new form; the example line is the old. `reader.py:34` needs `t`, `index`, `ignored` |
| 579 | keystroke → "the service of the WAIT it completes" | for a replayed application the keystroke wakes the delivering thread and the service is the input-serving thread's k-th line (DC:585; metrics §4.1). `sleep_end`, `timer_tick`, `fork_slot` "readiness" no longer enters a measure |
| 544, 593 | "nine runtime event types"; "ten event types above, the header with them" | consistent: nine and the header. `reader.py:9`'s docstring says "ten runtime event types" and its table has nine |
| 591 | a process the user closes has its line at `t_depart`; one that lasts to the file's end has none | **both apply to every application of every file**: `compose.py:246` departs each at the file's end. Left open (B3) |
| 593 | the second rule | above |

### §10 (DC:597–626) — whole

`daemon/driver-table/`, `daemon/tools/lint.py` and `daemon/tools/drivertable/config_schema.py` do not exist; CI's `daemon` workflow runs `make -C daemon test`.

### §11 (DC:630–676)

Nothing stale against the code: the flags, their values and refusals are `daemon.py:275–333`, the loop `daemon.py:170–266` and `runner.py:290–314`. Two things it does not say: `--effort` takes one of `low`, `medium`, `high`, `xhigh`, `max` (`daemon.py:65`); and the trace's `sim` must equal the version the machine's configuration names, or the run is refused (`runner.py:266–268`), which is where "Identity" (DC:676) is enforced.

### §12 (DC:680–704)

| Row (line) | State |
|---|---|
| contract (684), schema (687), binding (689), JSONL (700) | stand |
| listed process (693), child started mid-run (694) | stand; 693 omits the session's processes, added to the definition on 2026-12-20 (DC:290) |
| query point (690), snapshot (691), focus holder (692) | the new meaning first, then "Before that" the old |
| pinned / emergent (696) | stands |
| frozen (685) | "ratified decision … a team decision": against decision 18 |
| draft (686), protocol freeze (702) | no contract is in the state; the second says "require all three of us" |
| view (688) | "visible projection" |
| telemetry shape (695) | gone: no flag, no field, no axis |
| closed vocabulary (697) | "modes, attributes" gone; "ops" stands |
| provenance (698) | the schedule's stamp is gone (DC:479); `meta`'s stands |
| condition (699) | nine names, none of them a condition of `daemon.py:62–64` |
| prior table / calibrated table (701) | gone |
| run (703) | now one file × one condition × one setting (DC:659; metrics §1); "telemetry shape" and "seed" gone |
| boot default (704) | gone from the daemon, the harness and the invocation; `harness/boot-defaults/` is read by the simulator's tests alone |

Terms the new sections use with no row: the schedule, entry, element, setting, the daemon's record, the store of answers, step, the file's end, session.

## A3. The citations of the numbered sections

Counted over the files git tracks at `be619052`, this document and the survey files left out. A citation is one place where the document is named and a section number follows it, in one clause or a list; a place that names three sections counts once for each. The lists outside `_dev/` were read by eye and two false matches taken out (`docs/daemon/daemon-guide.md:53` and `docs/research-proposal.md:309`, each followed by a section of its own document). The column of `_dev/` is the script's, its rows for §6 and §10 alone read by eye: take the others as near.

| § | `docs/` | `dataset/` | `daemon/` | `harness/` | `simulator/` | `_dev/` |
|---|---|---|---|---|---|---|
| 1 | 8 | 0 | 0 | 0 | 0 | 12 |
| 2 | 11 | 0 | 0 | 0 | 0 | 36 |
| 3 | 3 | 0 | 0 | 1 | 0 | 13 |
| 4 | 29 | 23 | 4 | 7 | 7 | 89 |
| 5 | 27 | 2 | 2 | 3 | 0 | 50 |
| **6** | **2** | **0** | **0** | **0** | **0** | **15** |
| 7 | 22 | 1 | 4 | 7 | 18 | 92 |
| 8 | 4 | 0 | 1 | 3 | 0 | 20 |
| 9 | 9 | 0 | 1 | 4 | 86 | 29 |
| **10** | **15** | **0** | **0** | **4** | **0** | **29** |
| 11 | 7 | 0 | 2 | 12 | 3 | 38 |
| 12 | 3 | 0 | 0 | 0 | 0 | 9 |
| 13 | 7 | 1 | 0 | 0 | 0 | 12 |
| 14 | 48 | 1 | 0 | 15 | 14 | 127 |

- Of `simulator/`'s 86 places for §9, most are the copies under `simulator/steps/`.
- Not in the table, the document being named once at a file's head: 11 bare `§N` in `daemon/daemon.py`, `table.py` and `values.py` (§4 once, §5 four times, §7 four, §9 twice), and two in `harness/tools/tests/mocks/README.md` (§7, §9).
- 34 places in `docs/` name the document with no section, and seven of them, in `docs/harness/harness-and-records-guide.md`, name a section by words ("config schedule 절", "telemetry 절") or by contract number.
- No link anywhere carries an anchor into the document (`data-contracts.md#…`).
- Inside the document, no live passage outside the changelog points to §6; §6 itself points to §10 (DC:385).

**§6, outside `_dev/`:** `docs/daemon/daemon-guide.md:120`; `docs/research-proposal.md:346`.

**§10, outside `_dev/`:**

- `docs/README.md:112`
- `docs/daemon/calibrated-table-pair-review.md:20`, `:117`, `:215`
- `docs/daemon/daemon-guide.md:135`, `:147`, `:182`
- `docs/memos/2026-11-21-the-route-change.md:11`, `2026-11-21-the-second-rq0-gate-spec.md:66`, `2026-11-22-the-identical-pair-statement.md:53`, `2026-11-26-the-calibrated-table-frozen-again.md:42`
- `docs/research-proposal.md:762`
- `docs/rq0-run-record.md:251`, `:256`
- `docs/terminology.md:163`
- `harness/CHANGELOG.md:144`, `:169`, `:190`, `:357`

Every one is in a document that 14.12 writes again, removes or archives, or is a record. None is in code.

**§1 and §12, whose text changes and whose number stays:** §1 from `docs/guidebook/dataset/01-the-big-picture.md` (`:154`, `:197`, `:764`), `02-the-archetype-library.md:180` (twice), `03-timeline-to-canonical-workload.md` (`:1259`, `:1306`, the second quoting §1's sentence on "the deliberate cheat paths") and M12-19:197; §12 from `docs/README.md:112`, `docs/guidebook/dataset/01-the-big-picture.md:1163` and `docs/memos/2026-12-11-the-third-rq0-gate-spec.md:26`.

**§13, whose rule changes:** `dataset/README.md:167` ("all three owners and a §14 entry"); `docs/guidebook/dataset/01-the-big-picture.md:853` and `:1163`, `03-timeline-to-canonical-workload.md` (`:1212`, `:1361`, `:2216`), `07-build-gate-manifests-ci-tests.md` (`:1326`, `:1334`). Each that gives the rule's content gives the old one.

## A4. The freeze rule and the changelog

**What §13 says (DC:708), against decision 18:**

| §13 | Decision 18 |
|---|---|
| the dataset contracts are enforced by schema and CI; the `cpu_scheduler` config schema and the trace by ratified decision | the config schema has no subject |
| the protocol contracts — the two views, telemetry, the config schedule, the recognition log's envelope — froze 2026-09-06; the proposal and the driver table 2026-09-07 | history; of these the run file alone stands as it was named |
| "**any change to a frozen contract needs all three of us and a changelog entry**" | a change is decided by 인지오, entered in the changelog with its date and its spec, and 인경민 told by a memo |
| the pivot's three contracts were frozen "by 인지오's decision, 인경민 told by" the memo of 2026-12-19; they and the trace amended 2026-12-29 the same way | agrees, but is stated as what happened and not as the rule; the changes of 2026-12-20, 12-27, 12-30 and 12-31 are not named |
| nothing | what the simulator models inside is 인경민's to state (today at DC:440 alone) |

The old rule stands in four more places of the document: DC:6, DC:685, DC:702, and by implication DC:532 ("propose the change").

**The entries since 2026-12-19:**

| Line | Date | Spec named | 인경민's memo named |
|---|---|---|---|
| 713 | 2026-12-31 | yes, `task-14.11-the-harness.md`, decisions 8, 18, 21; 14.2's decision 19 | yes |
| 717 | 2026-12-30 | **no**: "Decided by 인지오", the sub-task number 14.10 alone. `task-14.10-the-daemon.md` does not mention the change (no `sudo` in it) | **no**. M12-29's example shows the two `sudo` starting with the upgrade; no memo says it changed |
| 718 | 2026-12-29 | yes, `task-14.10-the-daemon.md`, decisions 4, 6, 7, 12, 14, 16 | yes |
| 719 | 2026-12-27 | yes, `task-14.9-the-eleven-shapes.md`, no decision number | **no** |
| 720 | 2026-12-20 | yes, `task-14.5-to-14.8-the-datasets-material.md`, decisions listed | yes |
| 721 | 2026-12-19 | yes, `task-14.2-the-contracts.md`, decisions 21–23 | yes |
| 722 | 2026-12-19 | yes, the same, decisions 1–20 | yes |

All seven carry a date. Further:

- **No entry for sub-task 14.8** (commit `253a714a`, 2026-12-27), which took the library from 25 entries to 32. The entry's format did not change; the removals of 2026-12-20 were entered.
- The entry of 2026-12-31 stands above the line that opens the changelog (DC:715, "Every change to a frozen contract lands here").
- DC:722's last sentences list three things "not known when written"; all three were closed on 2026-12-20 (`task-14.2-the-contracts.md`, open items). M12-19 §8 lists the same three, and no memo tells 인경민 they are closed.
- At the foot the order breaks: 2026-09-06, then 09-08, then 09-07 (DC:756–758).

---

# Part B — `docs/simulator/simulator-guide.md`

## B1. The sections

| Heading | Lines | Direction | How much is stale |
|---|---|---|---|
| header and preamble | 1–5 | neutral | status "Updated 2026-12-20"; the split of fixed and yours stands |
| 1. The machine at a glance | 8–37 | earlier | most. The diagram's config schedule, `provenance`, "MLFQ first"; SG:37's oracle and name tables. Stands: a pure function of its two inputs; inference takes no lane time |
| 2. The non-negotiables | 39–49 | mixed | about a third. Item 1 lets the loader keep `events` and `meta.id` alone: it now needs `duration_us` and `processes`. Item 4's lottery. Item 5's "`meta` beyond the id". Items 2, 3, 6, 7 stand |
| 3. The two inputs — opening | 51–53 | earlier wording | "one sequence of scheduler settings" |
| 3. Input 1, the events | 55–89 | mixed | about half. `dataset/build/coreset-single/` is gone; `declared_class` and its strict band; no `process` in the record; the counts of `c1-dev`, `c1-compile`. The two kinds of event and the three lifetimes stand |
| 3. Input 2, the config schedule | 91–117 | earlier | whole: the configuration payload, the boot entry, provenance, an entry **before** a task's event at one instant, the drain |
| 4. The instruction set | 119–162 | semantics stand | about a quarter. Examples of the game and `c1-compile`. Missing: `WAIT_UNTIL`; `WAKE` with a `channel`; a wake to a child not yet born; the channels `app:` and `cycle:`. SG:149 calls the rule for `children:` "proposed", SG:157 says it is in force. TIMER (16 of the lines) and LOOP are in no file read |
| 4½. A complete worked run | 164–198 | mixed | the steps stand as a discrete-event lesson. Records carry `declared_class` and no `process`; no switch is charged; the response is measured as it was before 2026-10-30 |
| 5. The scheduler seat | 200–221 | earlier | whole: four policies, MLFQ's rules, `batch_bandwidth_cap`, the `starvation_floor` guard (`harness/guards/` is gone) |
| 6. The output: a trace | 223–257 | mixed | about half. Eight event types; no `process_end`; the header without the two settings; `config_applied` in its old form; the measures. Determinism, `x_` lines and the zero-length rule of SG:255 stand |
| 7. The first integration gate | 259–270 | earlier | whole: it was passed on 2026-11-14, on files and a policy that are gone |
| 8. Yours to decide | 272–280 | neutral | little: the language is open in the text and C++ in the tree. No `simulator/README.md` exists |
| 9.1 A wake with no waiter | 286–295 | stands | little: names `input:`, `event:` and `timer:`, not `app:` and `cycle:`; two pointers into the old measures document and the removed guard spec |
| 9.2 TIMER's t₀ | 297–299 | stands | little; the canonical lint holds it (`linter.py:371–378`), and no file read has a TIMER |
| 9.3 Simultaneous events | 301–303 | **against the contract** | "config entries first": see B2 |
| 9.4 Depart mid-anything | 305–307 | open | C3's files are gone; the question stands in part (B3) |
| 9.5 Fork-slot wakeups | 309–311 | open | `c1-compile` is gone; the question stands (`fork_cap` 48, 17,448 children in a file with the build) |
| 10. Terms | 313–329 | mixed | three rows of eleven: ready set as MLFQ's queues, config-application event, tie-break rule |
| 11. Should inference occupy the lane | 331–335 | stands | "oracle, name-table, and fixed conditions"; "recognition" |
| foot | 339 | stands | — |

By the count of lines about half of the document is of the earlier direction. Its pointers that lead nowhere: `../recognition-vocabulary.md` (SG:46, 111, 219; removed by decision 10), `../harness/metrics.md` §11 items 2, 3, 5 and 7–9 and §6.13 (SG:117, 255, 288, 295, 303; the assumptions on the trace are now §12 there), `harness/guards/guard-spec.yaml` (SG:221, 295).

**One fact the guide alone states.** That the model's inference takes no lane time and enters as delay alone (SG:37, 331–335), with the reason — every condition must meet the same demand. §7 says the simulator knows nothing of questions or answers (DC:456); neither it nor a memo says the CPU the inference would use is left out.

## B2. What is fixed for the simulator today

### The invocation

| Fact | Source |
|---|---|
| started as `<command> --workload <abs> --schedule <abs> --out-trace <abs>`, one run each | §11, DC:641–643, 659 |
| the trace is gzipped exactly when its path ends in `.gz` | §11, DC:676 |
| exit 0 means the trace was written; any other code is failure and the output is taken as absent | §11, DC:676 |
| it writes the declared output and nothing else; stdout is ignored, stderr kept in a log and never parsed | §11, DC:676 |
| the same argument line over the same inputs gives the same bytes | §9, DC:534; §11, DC:676; M12-19:189 |
| it is run again from the start at each step of an LLM condition, and once under the other five | §5 rule 7, DC:381; §11, DC:672; M12-19:184–189; M12-29:102–103 |
| the trace header's `sim` names the program and its version | §9, DC:540. That it must equal the runner's configured version is in code alone (`runner.py:266`) |

### The workload file it loads

| Fact | Source |
|---|---|
| the canonical file, `dataset/schema/workload.schema.json`; its own loader takes what it may see and drops the rest: `ground_truth` and `focus` | §4, DC:311–319; M12-20:22 |
| it keeps the id, `duration_us`, `processes`, `events` | §4, DC:313–319, 343, 345; M12-31:18–21 |
| all times integer microseconds | §4, DC:220 |
| `processes`: `pid` an integer unique in the file; `ppid` a listed process, `null` on the root alone; `name`, `cmdline`; `nice` and `policy` where they differ from the parent's; `t_arrive`; `t_depart` where the user closes it | §4, DC:292–296; M12-19:51–54; M12-20:18, 27 |
| of each record it reads `pid`, `ppid`, `nice`, `policy` and the times | §4, DC:345 |
| a listed process may have no thread, and is held for its values | §4, DC:298; §7, DC:446; M12-19:107; M12-20:11 |
| every `arrive` names its process by `pid`; a thread of a child started mid-run names its nearest listed ancestor; a spawn-table entry names none | §4, DC:259, 298; M12-20:19, 28 |
| no record carries `declared_class` | §14, DC:720; M12-20:20 |
| every file has the session's 103 processes, and its applications' and jobs' beside them | §4, DC:304; M12-20:30 |
| two events, `arrive` and `wake` | §4, DC:261–269 |
| a task with `depart` is removed at that instant; one without ends at `EXIT`; no program runs out | §4, DC:261 |
| a spawn table is consumed in order, at most `fork_cap` children alive | §4, DC:261 |
| `WAIT children:<id>` ends when every child has ended, at once with a zero-wait `ready` line when none is live | §4, DC:261; §14, DC:739, 745 |
| a wake that finds its task busy is held: with depth on `input:`, `event:`, `app:`, `cycle:`; on `timer:` one, the first, a later one dropped with a `wake_drop` line, its WAIT and RUN passing with no line | §14, DC:729, 730, 738; §9, DC:574–576 |
| a `WAKE` with a `channel` ends the target's WAIT on that channel alone; one without, on any | §14, DC:732 |
| a wake to a child not yet born is held for it | §14, DC:743 |
| `WAIT_UNTIL t` blocks until `t`, or passes at once | §14, DC:731 |
| `TIMER` takes the last passed tick and skips the earlier ones | §14, DC:742 |
| the file ends at `duration_us`; a run covers `[0, duration_us]`; nothing is written after | §4, DC:343; M12-31:26 |

The full statement of the ops is `docs/simulator/interpretation-contract.md` §3 to §5, which is not one of the five sources; §4 of the contracts states only part of it (A2).

### The schedule, and what it does with each entry

| Fact | Source |
|---|---|
| `{workload_id, condition, base_slice_us, context_switch_us, schedule: [{t_us, set: [{pid, nice?, policy?}]}]}` | §7, DC:419–434; M12-19:66–72 |
| the values belong to a process and every thread of it carries them; nice -20 to 19, policy `normal` or `idle` | §7, DC:444; M12-19:93 |
| a process starts with its record's values; a field the record lacks, from its parent as it stands at that instant; the root, nice 0 and `normal`. The schedule carries no starting value | §7, DC:446; M12-19:99–105 |
| a child started mid-run has its nearest listed ancestor's values at its start and at every instant after | §7, DC:448; M12-19:111–127 |
| at `t_us` the fields an element gives become the values given; what is not named stays; setting nice leaves the policy | §7, DC:450; M12-19:157, 161 |
| an element for a process that has ended is ignored, and its `pid` put in `ignored` | §7, DC:450, 477; M12-19:162; M12-29:104 |
| an entry may return a process from `idle` to `normal` | §7, DC:450 |
| entries apply in list order; of two at one time for one process, the later stands | §7, DC:454; M12-19:163 |
| a process that starts at `t_us` has started, with its starting values, when the entry applies | §7, DC:454; M12-29:108–115 |
| an entry at or after `duration_us` is ignored with no line, and no other is | §7, DC:452; M12-31:27 |
| a schedule with no entry is the Linux default's | §7, DC:454; M12-19:81 |
| the whole file is refused on a `pid` not in the table, a process not yet started, a value out of range, a wrong form, or either setting missing | §7, DC:473; M12-19:166–173 |
| causality: the record up to an instant rests on the entries up to it | §7, DC:475; M12-19:180 |
| it knows nothing of questions, answers, conditions | §7, DC:436, 456; M12-19:79 |

### The machine, the kernel, the two settings

| Fact | Source |
|---|---|
| one CPU; no grouping: autogrouping off and no CPU divided by cgroup; every thread competes with its own weight | §7, DC:438; M12-19:87–89 |
| EEVDF, as mainline Linux v7.0 has it | §7, DC:440; M12-19:229–231 |
| a nice value's weight is `sched_prio_to_weight`, as written | §7, DC:458–469; M12-19:131 |
| `idle` has weight 3, stands in the same queue, is preempted when a `normal` thread wakes and preempts none | §7, DC:471; M12-19:140–151 |
| `base_slice_us` 700, `context_switch_us` 2; both required, no default | §7, DC:442; M12-19:203–208 |
| `context_switch_us` is the switch alone, no cache cost, charged as the simulator charged it on 2026-12-19 | §7, DC:442; M12-19:210–212 |

### The trace, line by line

| Line | Fixed | Source |
|---|---|---|
| the file | JSONL, ordered by `t`, ties by the simulator's own deterministic rule; `x_` events free | §9, DC:534, 593 |
| `meta` | first line: `workload_id`, `condition`, `sim`, `schedule_entries`, `base_slice_us`, `context_switch_us` | §9, DC:539–541; §7, DC:477; M12-19:225; M12-31:46, 48 |
| `task_arrive` | `task`, `source` file or spawn, `parent` for a spawn | §9, DC:549–550 |
| `task_end` | `task`, `reason` exit or depart | §9, DC:551 |
| `process_end` | `pid`; one for each listed process that ends; after the `task_end` that brought it; a process before its parent | §9, DC:556, 591; M12-29:28–39 |
| — when | the latest of its last thread, its last child started mid-run and the last listed process below it; or its `t_depart`; a thread-less process there from the start has none before its `t_depart`; one that lasts to the end has none | §5 rule 5, DC:377; §9, DC:591; M12-29:43–49, 97–98 |
| `ready` | `task`, `cause` of five | §9, DC:559–560 |
| `run_start`, `run_end` | `task`; `reason` of four, `blocked_on` of four | §9, DC:563–565 |
| `deadline` | `task`, `due`, `met`, `slack_us`; one per job of a TIMER task, one per skipped tick | §9, DC:568, 593; §14, DC:742 |
| `config_applied` | `t`, `index`, `ignored`; no `algorithm`, no `provenance` | §7, DC:477; M12-19:216–224 |
| `wake_drop` | `task`, `channel`, at the dropped wake's time | §9, DC:574–576 |

What the harness takes as given of the order of `ready` lines is in `docs/harness/metrics.md` §12, six items; M12-31:78–87 points there.

### Where two sources differ

1. **An entry and the events of its instant.** SG:113, 303 and 327: entries first, then arrivals. §7 (DC:454) and M12-29:108–115: the processes that start there have started when the entry applies. The contract is right, and the guide's rule D1 is the simulator's on `main`.
2. **When `nice` and `policy` are written.** M12-19:53: only where the program sets them itself. §4 (DC:295) and M12-20:27: where they differ from the parent's. The later stands.
3. **When a process has ended.** M12-19:243: when it and its children started mid-run have ended. §5 rule 5 and M12-29:44–49 add the listed processes below it. The later stands.
4. **How the daemon learns who ended.** M12-19:185 says it reads the trace; M12-29:10 and §5 rule 7 say by `process_end` alone.
5. **The run file.** SG:43: `events` and `meta.id`. §4: also `duration_us` and `processes`.
6. **A close at the file's end.** §9 gives two sentences that both apply (DC:591); M12-31:57 states it and how the mock reads it.
7. **The files there are.** M12-20:31 says 39. They are 5,618 since 2026-12-27 (DC:202, 719). None of the four memos says so; M12-31:30 speaks of "the new dataset" and M12-31:13 and 65 of 432 files.
8. **When `sudo` starts.** DC:717 states a change of 2026-12-30; M12-29:57–58 shows the new state without saying it is one.
9. **The strict band.** SG:71 states it; §7 (DC:471) and M12-19:140–151 replace it.

## B3. What is left to 인경민

**The asks open in the memos.**

| Memo | Ask |
|---|---|
| M12-19:4, 235 | which mechanisms of v7.0's EEVDF the simulator does not model (`sched_delayed` and `PREEMPT_SHORT` are named as examples) |
| M12-19:155 | `simulator/tests/test_idle_class.py` changed with the `idle` policy — in the text, not in the header |
| M12-20:12 | none; "tell me when the simulator reads this form" |
| M12-29:4, 126–128 | write `process_end`; apply a start before an entry of its instant; say where §3's rule is awkward to judge |
| M12-31:4, 24–28 | take the file's end from `duration_us` |
| M12-31:54 | say where EEVDF reads the contracts otherwise than the mock did, on the six points of its §3 |
| M12-31:41–46 | the state of three contracts already told that `main` does not follow: the process table, the schedule, the trace's new lines |
| M12-31:73 | `harness/boot-defaults/` cleared once the simulator takes the new schedule |

**What the contracts do not decide.** The first is 인경민's by the contract's own words (DC:440). The rest are places where the text is silent or reads two ways; most are listed with the mock's reading, which is not a rule.

1. Which of v7.0's EEVDF mechanisms are modelled; with it, where a thread that arrives, wakes or is forked is placed in virtual time.
2. What a change of weight or policy does to a thread that is running or waiting. §7 says only that the values become those given. The mock treats a holder made `idle`, or a waiting thread made `normal`, as it treats a wake (M12-31:61).
3. How a context switch is charged: to whom, when, and whether it counts in the payer's virtual time. §7 points at "today".
4. The order within one instant beyond what B2 lists: a wake or a run's end against an entry, and the lane given last (M12-31:57).
5. Whether a process whose `t_depart` is `duration_us` has a line (M12-31:56). Every application of every file is one.
6. A thread-less process that starts mid-file with nothing below it (M12-31:59).
7. A thread still running at the end: `run_start` with no `run_end` (M12-31:58; metrics §12, item 6).
8. A schedule of another `workload_id`, and entries out of time order: §7's list of refusals names neither; the mock refuses both (`mocks/simulator.py:270, 283`).
9. The fork slot at one instant: two children ending together, or one ending as the parent reaches its FORK (SG:311).
10. A depart in the middle of a RUN: that the rest is dropped is not written; the line is `run_end` with `reason: depart` (SG:307, DC:565).

**Facts that bear on the inside and stand in no contract:** the largest file is 3,329,591,811 bytes (`dataset/build.manifest.json`), one line of JSON with its keys sorted, so that `events` comes first (`reader.py:150, 159`); the whole set is 1.86 TB. An LLM condition runs its file again from the start at every step.

---

# Part C — `docs/daemon/daemon-guide.md`

"The four" are `daemon/README.md`, `docs/daemon/llm-conditions.md`, `docs/daemon/combined-rule.md` and `docs/data-contracts.md`.

## C1. What is still true and is in none of the four

Facts of the program:

| Lines | What is true | Where it holds |
|---|---|---|
| DG:56 | the time an answer takes includes the writing of its reading, since the model is asked for the reading and its cost is paid. The guide says it of "the reasoning text's tokens" | the whole request is timed (`llm.py:151–161`), and the answer's form requires `reading`, written first (`llm.py:43, 59–79`). The four say the time is measured at the call, not that the reading is in it |
| DG:131 | the form of the answer is asked of the API, and the check still reads everything | `llm.py:155` (`json_schema`) and `read_answer`, `llm.py:191`. `llm-conditions.md` states the form and the check, not that the API is held to the form |
| DG:109 | the catalogue is CachyOS's at commit `03ef03fb`, and a rule is looked up by the basename of the process's first argument, uncut | `daemon/Makefile:19`, `catalogue.py:3–4, 66–72`. The README says "its pinned commit" and gives none; `combined-rule.md:122` gives this as ananicy-cpp's order, for the combined rule's own matching, and not as what the condition does. Both are in `docs/references.md` (`ananicy`, `ananicy-rules`) |
| DG:109 | why the condition is there: it is what a shipping system does, as CachyOS installs and enables it | `docs/references.md`, `cachyos-settings`; in none of the four |
| DG:190, in part | no hold time and no hysteresis: nothing keeps one answer in force for a least time | `daemon.py:198–237`. The four say which answer is applied, which implies it, and do not say it |

Reasons that still hold and are written nowhere in the four:

| Lines | The reason |
|---|---|
| DG:51, 99 | why no CPU usage, run time or other behaviour is shown: with any of it a good result could be the model reading the behaviour. The guide words it for names alone; the command lines are now shown. That these are left out is in §5 rule 4 (DC:375); why is not |
| DG:120 | what the reading kept with an answer tells apart when the answer is wrong: that the model did not know the program, or that it knew and concluded wrongly. `llm-conditions.md:43` says it is read then, and not for what |
| DG:129 | why the count of unread answers stands beside a result: a condition most of whose answers were not applied has shown that the default is fine. The counts are in the record and in the report (DC:526; metrics §10) |
| DG:118 | why there are two LLM conditions: how much authority the model should have. The comparison as it now stands is the 14.12 spec's question of delegation, to be written in `docs/research-claims.md`. The guide's three variants are gone |
| DG:160 | sending a machine's list of processes to a remote server is not a believable deployment. The daemon now sends the tree and every command line to Anthropic's API (`llm.py:139–156`; `daemon/README.md:62`). No document states it as a limit |

**One passage that goes with the guide and is not about the daemon.** DG:192 surveys the hold times of shipped systems — Linux's load balancer and CPU-frequency governors, Android's `interactive`, Kubernetes, EC2, RFC 2439, GameMode, tuned, systemd-oomd — with reference ids. Nothing in `daemon/` uses it, and decision 19 removes the Backlog's two items on it. For five of its ids checked (`kubernetes-hpa`, `android-cpufreq-interactive`, `systemd-oomd`, `ec2-autoscaling-cooldowns`, `villamizar-rfc98`) the other places in `docs/` are `docs/references.md` and volumes 06 and 08 of the dataset guidebook.

**What no document states, the guide included.** `daemon/` has three behaviours of the catalogue condition that are in the code's comments alone: a matched process is written even where its program set its own values (`catalogue.py:13–14`), a name whose rules differ is refused (`:72–75`), and only `nice` and `sched` are carried (`:17`). The combined rule likewise refuses a run where two entries that give different things apply to one process (`rules.py:109–112`). After decision 13 no document describes the catalogue condition beyond the README's one row.

## C2. What the rest is

The rest is the brief for a daemon that no longer exists, built by two people: a recognizer per condition over a multiset of names, a validator with four provenance stamps, the driver table and its mapper, a boot entry, the recognition log, 박이안's milestone and its history, and the open questions of the RQ0 gates. Where it touches what exists — the loader's discard, the query points, one snapshot for every condition, an answer's delay, replay from a store, byte-identical outputs — the four state it, in the present form.

## C3. What points at the guide

`docs/README.md:62`, `:64`, `:135`; `docs/background-guide.md:199`, `:259`. Nothing in `daemon/`, `harness/`, `dataset/` or `simulator/` names it.

---

# Found beside the work, for the lists of decision 20

- `daemon/rules/names.yaml:4` names `daemon/tools/tests/test_rules.py`, which does not exist; the test is `test_daemon.py:192`.
- `harness/tools/harness/reader.py:9`: "the ten runtime event types"; its table and §9 have nine.
- `harness/tools/harness/reader.py:394` cites "§6.13" of the measures document before 14.11; `dataset/tools/wlc/threads.py:33` the same.
- `harness/boot-defaults/schema/boot-default.schema.json:5` and `dataset/tools/meas/build/shapes.py:18` cite `recognition-vocabulary.md`, which decision 10 removes.
- `dataset/README.md:174` cites `docs/harness/metrics.md` §11 for TIMER's t₀; §11 there is now "What fixing means".
- `dataset/tools/wlc/timeline.py:118, 184–186` speaks of the familiarity ladder and the projection; `:233` of `tests/test_coreset.py`.
