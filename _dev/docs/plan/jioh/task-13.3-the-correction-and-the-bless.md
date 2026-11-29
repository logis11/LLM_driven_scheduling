# 13.3 — the correction and the bless: implementation plan

**Goal:** Correct the dataset's foreground model on every defect verdict of the audit (`_dev/docs/audit/jioh/2026-11-29-the-foreground-model-audit.md`): each corrected entry is its recorded threads, each thread a task replaying its own stream from a pooled repeat, the daemon seeing one entry per process. Then bless the corrected library once over every set.

**Spec:** `_dev/docs/spec/jioh/task-13.3-the-correction-and-the-bless.md` (decisions 1–27). Phase spec: `_dev/docs/spec/jioh/phase-13-the-merged-foregrounds-and-the-rq0-gate-asked-again.md` (decisions 9, 10).

**Branch:** one worktree off `main`, `jioh/phase-13/3-the-correction-and-the-bless` (13.3 spec, decision 25). Nothing merges before 인경민 and 박이안 sign off (decision 20). `_dev/` edits — this plan, the changelog, the working analyses — stay on `main`.

**Record:** `_dev/research/jioh/task-13.3-the-correction/` — `changelog.md`, numbered D1…, one entry per modelling decision made while building; the working analyses, the alone-on-the-lane comparisons and the bless report beside it (decision 26).

## Global constraints

- No score on the corrected model is read. Before the bless, only the checks of decision 21 run: the static checks, each replayed application alone on the lane against its own record, and the largest core file's exit status and wall time.
- The pinned one-CPU venue (decision 3): a task is a thread the pinned records show.
- The audit's raw archives under `_dev/research/jioh/task-13.2-the-audit/sources/` are kept through 13.3. A deletion waits on 인지오's word.
- A new process name's familiarity tier is 인지오's decision (decision 24). A coverage cell left empty, a generated set's file count changed, an entry with no repeat left for the tuning set (decision 11), or the simulator failing at several hundred tasks comes back to 인지오.
- Publishing the per-thread streams as GitHub release assets (decision 13) is outward-facing. Each upload is confirmed with 인지오 before it is made.

## Steps

Each step ends with `make -C dataset lint test` passing on the branch but for the manifest checks, which fail from the first change to a compile input until the bless rewrites the manifests (step 12), and with its decisions entered in the changelog, the failing manifest checks named there.

### 1. VS Code, end to end

`code-editor` taken through every layer before any other entry, so the format, the tools and the contract text are settled on one application.

1. **The records.** Fetch both assets of `meas-ci-2026-09-25` (the 44 repeats) into the 13.2 sources folder, each SHA-256 against `dataset/meas-releases.yaml`.
2. **The per-thread fold-in.** A fold-in tool beside `dataset/tools/meas/replay_fold_in.py` reads each pooled repeat into one stream per thread with at least one run (decision 8): its runs, its blocks, and each wake by its waker — a wake by a thread of the tree on a keystroke's chain becomes a `WAKE` at the recorded point in the waker's run, every other wake keeps its recorded time (decision 6 as amended, D10), a wake from outside the tree keeps its recorded time (decision 9). It also reads each thread's process, as the records name it, and the repeat's keystrokes with the service the campaign measured for each (decision 6). The phases read are `idle` from 200 s (9.5 D83) and `driven`; `driven-alt` grounds no value. The plan's three open items are settled in the changelog:
   - how a thread is matched across repeats: by its kind, ties broken by CPU (D1);
   - how recordings are joined at a seam: at quiescent points (D2);
   - how the file marks a process, a chain's end and a cycle's start: a channel on each `WAKE`, with the marks riding on it (D3), and a hop the record does not show placed on the entry's recorded path (D4).
3. **Where the streams live** (decision 13). A registry beside `dataset/meas-releases.yaml` lists each stream asset with its SHA-256. A build-time fetch verifies each asset and the manifest pins it by content. The fold-in's `--check` ties each published stream to its raw release.
4. **The compiler path.** A replayed entry compiles to one task per thread, each carrying its process (decisions 4, 5). A window draws one repeat by the file's seed and takes a contiguous slice at a seed-drawn offset, keystrokes and their responses together. A span longer than the repeat continues in another seed-drawn repeat (decision 10). The pooled tables stay, marked as stated statistics (decision 16).
5. **The contract.** In `docs/data-contracts.md`, the workload schema and the visible projection, a process mark on each task and one telemetry entry per process (decision 5). The schema, the linter and the daemon's projection change in the same diff. The changelog entry lands with the contract text (decision 20).
6. **The scored term.** `input_latency` runs from the keystroke to the start of the input-serving thread's service of it, a wait at any hop of the recorded chain inside the row (decision 14). The change goes into `docs/harness/metrics.md` §6.12, the scoring spec's entity and `harness/tools/harness/scoring.py`, with their tests.
7. **The checks.** The static checks against VS Code's records. VS Code run alone on the lane in the simulator and compared with its own pinned record, every difference traced to a cause (decision 21). `c1-dev` compiled and run once: its exit status and wall time read, nothing else.

### 2. The other typing applications

LibreOffice Writer (`office-writer`, moved to replay for the window rule's two defects, decision 7), Thunderbird (`mail-client`), Chrome (`web-browser`) on step 1's path, their launch phases regenerated per thread (decision 13). Thunderbird's send, Chrome's page load and the scored terms read as step 1 defined them. `c6-spoof`'s `chrome` is unchanged (decision 7).

### 3. The operation applications

Kdenlive's preview render (`video-editor`) and GIMP (`image-editor`): `app_latency` on step 1's chain definition (decision 14), metrics §6.13. GIMP's `script-fu` a task and a telemetry entry, its notes stating that it is the measurement's driver channel (decision 17). GIMP's limit from open measurement 2 stated in its notes (decision 19).

### 4. The periodic entries

The call (`video-call`), `video-player` and `audio-player`: the reference thread (`utility/AudioWorkerThre`, `vo`, `ao`) is the entry's one timer task and its term's entity. A job is one cycle of that thread, delayed only through the replayed wakes (decision 15). The job term's definition and the scoring spec change with it.

### 5. The desktop clients

`chat-client`, `game-client` and `compositor-shell`, their wakes from outside the tree kept at their recorded time (decision 9). GNOME Shell's limit from open measurement 9 stated in its notes (decision 19).

### 6. The batch entries

`cpu-batch`'s `kdenlive_render` binding, `video-transcoder`, `file-archiver`, `incremental-backup`, `game-download-idle` and its base. A sleep ended from outside the tree is replayed as a sleep of its recorded length (decision 9). The job replays from its start until its bound work is spent (decision 10). 7-Zip's eight threads stay as measured (decision 3).

### 7. The game chain

`game-task-chain` re-formed: the four task workers fan into `dxvk-cs`, then `dxvk-submit`, checked against slides 11 and 16 of `lavd-ossna24` before it is written; no value changes. Min's LPC 2025 slides re-read for which threads are runnable together per frame. What no held source gives is recorded as unsettled for the third RQ0 gate spec (decision 2).

### 8. The draws over every set

- The core set and its variants draw first, by seed. The tuning set draws from the rest. Where an entry's remainder holds fewer than five distinct repeats, the share is stated per entry in the tuning-set manifest (decision 11; `dataset/tools/tuning_set.py`).
- The five generated sets draw from the repeats the core set's draws touched (decision 12).

### 9. Processes, the focus and the names

- A process whose start is a scripted user action arrives at that time, with no departure. A process whose start depends on the program's progress is a child with a count under its parent (decision 22).
- The focus names one process of an application: the one the X server delivers input to, or for an application with no input in its record, its window's owner (decision 23). The timeline tool's count-of-one rule is relaxed with it.
- The fold-in lists the newly visible process names. 인지오 places each name's tier and tier-4 substitute by 9.10 D27. The coverage grid is regenerated and any tier that moves is recorded (decision 24).

### 10. The sensitivity variants

The same five transforms and 78 files. A corner value on a replayed entry scales the named thread's runs, or the gaps between its outside wakes (decision 18). The trace-replay set swaps only the entries that still compile from tables.

### 11. The notes and the library's text

- Each corrected entry's scope and notes cite the changelog numbers and the audit verdict the correction answers (decision 26). The interactive entries state the reply-from-outside limit (decision 9). The per-keystroke run table's note says it is the tree's CPU and not the input-serving thread's (decision 16).
- The two Backlog items done in the same pass: `cpu-batch`'s `scope` sentence, and the decision chronicle's section for the second bless.

### 12. The bless

- The checks of decision 21 over every replayed application.
- Every set compiled and blessed once: the core set and its 78 variants, the tuning set, the five generated sets (Phase 13 spec, decision 10). The bless report goes into the record folder.
- The library's version moves from v0.2, with its changelog entry in `docs/data-contracts.md`. `harness/CHANGELOG.md` gets the term definitions' change and the re-pins. The stale pin in the tuning procedure's experiment spec is handled so that the experiment lint passes. One dated entry goes into `docs/rq0-run-record.md` (decision 26).

### 13. Sign-off and merge

The finished diff goes to 인경민 and 박이안. It holds the contract's text, the hundreds of tasks a file now holds, the query points where a process starts mid-file, and the fixtures regenerated from the library. Merge to `main` follows both sign-offs (decision 20). Step 13.4 gets its three items from decision 27, and 13.5 gets its five.
