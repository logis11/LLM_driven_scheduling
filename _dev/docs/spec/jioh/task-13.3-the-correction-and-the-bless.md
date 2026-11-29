# 13.3 — The correction and the bless

Sub-task 13.3 of 인지오's Phase 13 (`_dev/docs/spec/jioh/phase-13-the-merged-foregrounds-and-the-rq0-gate-asked-again.md`, decisions 9 and 10), decided on 2026-11-29: the dataset's model corrected on every defect the audit recorded (`_dev/docs/audit/jioh/2026-11-29-the-foreground-model-audit.md`), and the corrected library blessed once over every set.

## Scope

- Which verdicts of the audit are corrected, and the game chain (decisions 1, 2).
- The corrected model: its venue, its scheduling unit, what the daemon sees of it, and how a thread's stream is valued (decisions 3 to 9, 15, 16).
- The repeats a file draws from, and the tuning set held apart (decisions 10 to 13).
- The scored terms on the corrected model (decisions 14, 15).
- The sensitivity variants and the audit's open measurements (decisions 18, 19).
- The frozen contract's change and the sign-off (decision 20).
- What is run and read before the bless (decision 21).
- What moves with the bless (decisions 22 to 24).
- How the sub-task is held and where its result is recorded (decisions 25, 26).
- What is handed on (decision 27).

Out of scope: rule B1's verdict and any change asked of 인경민 for it (13.4); the third RQ0 gate spec (13.5); the tuning run (13.6); any score on the corrected model.

## Locked decisions

### 1. Every defect verdict is corrected

Every entry the audit gave a defect verdict is corrected in this sub-task, none deferred: the 16 entries the merge (the 9.5 interactive-typing slice's decision D14) is a defect for — VS Code (`code-editor`), Kdenlive's preview render (`video-editor`), GIMP's plug-in rows (`image-editor`), Thunderbird (`mail-client`), Chrome (`web-browser`), the call (`video-call`), `video-player`, `audio-player`, `chat-client`, `game-client`, `cpu-batch`'s `kdenlive_render` binding, `video-transcoder`, `file-archiver`, `incremental-backup`, `game-download-idle` and its base, `compositor-shell` — and the two defects of the per-input window rule (the same slice's decision D13): each keystroke's run drawn independently of the gap after it, and a window's bursts of the input-serving thread joined into one run.

### 2. The game chain is re-formed on the source already held

`game-task-chain`, which the audit left unsettled, is re-formed with its four task workers fanning into `dxvk-cs`, then `dxvk-submit`, checked against slides 11 and 16 of Min's talk of 2024-04-17 (`lavd-ossna24`) before it is written. No value changes. The held copy of Min's LPC 2025 slides is re-read for which threads are runnable together per frame. No new search is run. What no held source gives stays recorded as unsettled and is carried to the third RQ0 gate spec as a stated limit.

### 3. The pinned one-CPU venue

The corrected model stays on the pinned one-CPU venue. A split task is a thread or process the pinned records show. The audit's open measurement 8, the thread populations with several CPUs, is not run. 7-Zip's eight threads stay as measured.

### 4. The scheduling unit is the thread

A merged application is split into its threads: every carried thread is its own task.

### 5. The daemon sees processes

Telemetry has one entry per measured process, under the process's name as the records carry it. Threads are scheduled and are not entries. The visible projection's rule of one entry per task becomes one entry per process.

### 6. Replay

Each thread task replays its own recorded stream from one pooled repeat. A wake by another thread of the tree on a keystroke's chain is a `WAKE` from that thread's task at the recorded point in its run; every other wake by another thread of the tree keeps its recorded time (amended 2026-11-29, the sub-task's changelog D10). A keystroke keeps the response the campaign measured for that keystroke.

### 7. Which entries move to replay

The 16 entries of decision 1 and LibreOffice Writer (`office-writer`), whose merge is faithful and whose keystrokes carry both window-rule defects. The entries the audit found faithful stay sampled as they are. The `chrome` spoof of `c6-spoof` is unchanged.

### 8. Every thread that runs is a task

Each thread with at least one run in the replayed repeat is a task. No coverage cut, no residual, and no sporadic rule for replayed entries. A process of the tree whose threads never run in the repeat is still a telemetry entry.

### 9. Wakes from outside the tree

In the interactive, desktop and playback entries a wake from outside the tree keeps its recorded time. In the batch entries — HandBrake, 7-Zip, the Kdenlive export, Déjà Dup, SteamCMD — a sleep ended from outside the tree is replayed as a sleep of its recorded length. Each interactive entry's notes state the limit: a reply from outside arrives at its recorded time even where the thread that asked was delayed.

### 10. The repeats carried and how a file draws

The library carries, for a replayed entry, every pooled repeat its tables pool today. A window draws one repeat by the file's seed and takes a contiguous slice of it at a seed-drawn offset, keystrokes and responses together. A span longer than the repeat continues in another seed-drawn repeat. A batch job replays its record from the job's start until its bound work is spent.

### 11. The tuning set is held apart

No tuning file replays a recorded span that a core file or one of its variants replays. The core set and its variants draw first, by seed; the tuning set draws from what is left. Where an entry's remainder holds fewer than five distinct repeats, tuning draws share repeats at different offsets, stated per entry in the manifest. An entry with nothing left comes back to 인지오 as its own question.

### 12. The generated sets draw from the core side

A file of the five generated sets draws from the repeats the core set's draws touched. Each pool has two sides: the tuning set's, and everything else's.

### 13. Where the streams live

The per-thread streams are GitHub release assets, listed with their SHA-256 in a registry beside `dataset/meas-releases.yaml`, fetched and verified at build time, each pinned by content in the manifest. The fold-in tool's check ties each published stream to the raw release it came from. The launch phases, regenerated per thread, follow the same rule.

### 14. A scored latency row runs to the input-serving thread, through the chain

A row of `input_latency` or `app_latency` runs from the outside event — the keystroke, the pointer event, the timer — to the start of the input-serving thread's service of it, a wait at any hop of the recorded chain inside the row. The other threads' own wakes are not rows. The definitions in `docs/harness/metrics.md` and the scoring spec's entities change before any score exists on the corrected model.

### 15. The scored job is the reference thread's own cycle

For the call and the two players the reference thread — `utility/AudioWorkerThre`, `vo`, `ao` — is the entry's one timer task and its term's entity. A job is one cycle of that thread, complete when the thread has done its own work of the cycle; what the record shows it waiting for delays it through the replayed wakes.

### 16. The pooled tables stay as stated statistics

A replayed entry keeps its pooled tables, marked as describing the pooled repeats and no longer compiled. The stability rule, the scope text and the fold-in tests stay. Each replayed entry's notes say what the compiler reads; the per-keystroke run table's note says it is the tree's CPU and not the input-serving thread's.

### 17. GIMP's `script-fu`

GIMP's `script-fu` process is a task and a telemetry entry under decisions 5 and 8. The entry's notes state that it is the measurement's own driver channel.

### 18. The sensitivity variants

The same five transforms and 78 files. A corner value on a replayed entry scales the named thread's runs, or the gaps between its outside wakes, in the replayed stream. The trace-replay set swaps only the entries that still compile from tables.

### 19. No open measurement is run

None of the audit's nine open measurements is run. Measurement 2 (whether GIMP's main thread serves a pointer event arriving mid-filter) and measurement 9 (how often GNOME Shell's main thread wakes its helpers in a session in use) are stated as limits in their entries' notes.

### 20. Build first, sign-off before merge

The whole correction is built on its branch. The finished diff — the contract's text change, the hundreds of tasks a file now holds, the added query points wherever a process starts mid-file, the fixtures regenerated from the library — is put to 인경민 and 박이안, and nothing merges before both sign off. The changelog entry in `docs/data-contracts.md` lands with the contract text.

### 21. What is run and read before the bless

- Static checks: every published stream against its raw release; every compiled thread task's runs, blocks and wakes against the record it replays.
- Each replayed application run alone on the lane in the simulator and compared with its own pinned record, every difference traced to a cause, no numeric threshold.
- The largest core file run once, its exit status and wall time read and nothing else.

No core, tuning or generated file's trace is otherwise read.

### 22. A process that starts partway through a file

A process whose start is a scripted user action is an entry that arrives at that time, with no departure. A process whose start depends on the program's progress is a child with a count under its parent.

### 23. The focus holder

The process the X server delivers input to holds the window focus. An application with no input in its record takes its window's owner: mpv's one process, and for the call Chrome's browser process. The timeline tool's rule that the focus names a task with a count of one is relaxed to name one process of an application.

### 24. The newly visible process names

Each process name the correction makes visible gets a familiarity tier and a tier-4 substitute by the rule of sub-task 9.10's decision D27 — a new string for the same program keeps the old name's tier; a new program's name is placed by the ladder's definitions — by 인지오's decision, once the fold-in lists the names. A segment's tier stays the most opaque name present. The coverage grid is regenerated and any tier that moves is recorded. A coverage cell left empty, or a generated set's file count changed, comes back to 인지오 as its own question.

### 25. One sub-task, one branch

13.3 stays one sub-task on one branch, its work ordered in a plan under `_dev/docs/plan/jioh/`, VS Code taken end to end first. Nothing merges until the end.

### 26. Where the result is recorded

- A numbered decision changelog under `_dev/research/jioh/task-13.3-<name>/` for every modelling decision made while building, with the working analyses, the alone-on-the-lane comparisons and the bless report.
- Each corrected entry's scope and notes cite those numbers and the audit verdict the correction answers.
- One dated entry in `docs/rq0-run-record.md` stating the correction and the new bless.
- `harness/CHANGELOG.md`: the term definitions' change and the re-pins.
- The two Backlog items waiting on the next library change — `cpu-batch`'s scope sentence, and the decision chronicle's section for the second bless — done in the same pass.

The library's version moves from v0.2, with the changelog entry in `docs/data-contracts.md`. The stale pin in the tuning procedure's experiment spec is handled so the experiment lint passes after the bless.

### 27. What is handed on

To 13.4, rule B1 judged again: which threads fall in the periodic class once a reference thread wakes others; the audit's checks of the batch-class share and of a cap or share reaching the background job alone, on the corrected files; GIMP's filter with no pointer events inside it.

To 13.5, the third RQ0 gate spec: the game chain's unsettled remainder; what a job miss can and cannot show, with the audit's open measurements 5 and 6 as its limits; the limit on `c7-photo`'s term from open measurement 2; the changed term definitions, pinned; a variant that recompiles a judging file under a different seed-drawn repeat, as an open item.

## Invariants

- No score on the corrected model is read.
- Nothing merges before 인경민 and 박이안 sign off.
- Each deletion waits on 인지오's word; the audit's raw archives under `_dev/research/jioh/task-13.2-the-audit/sources/` are kept through 13.3.
- The simulator failing at several hundred tasks comes back to 인지오.

## Open items

Left to the plan:

- How recorded phases are joined at a focus change or an operation's start.
- How a thread is matched across repeats.
- How the file marks a process, a chain's end and a cycle's start.
