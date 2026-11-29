# Rule B1's grounds, read against the current scored terms (13.2 spec, decision 4)

Rule B1 is the executor's batch class rule (`docs/memos/2026-09-09-batch-class-rule-for-the-simulator.md` §3): a task enters the batch class once it has consumed one full time slice of CPU since its last voluntary block, and leaves it at its next voluntary block — a WAIT that has to wait, a SLEEP, a TIMER not yet due, and since 2026-11-19 a FORK that waits for a slot; preemption never resets it. The batch class is what `batch_bandwidth_cap` bounds and what LOTTERY's `batch_share` is the ticket share of (§3). Read here: each premise the memo rests its protection of the foreground on, against the scored terms as `docs/harness/metrics.md` defines them today and against what the real programs do. Each is recorded as holding, failing, or depending on the dataset's correction (sub-task 13.3). No verdict on a change; that is sub-task 13.4's (Phase 13 spec, decision 3).

## The scored terms today

- **`input_latency`** (`docs/harness/metrics.md` §6.12, added 2026-10-30): per keystroke, from the keystroke's wake time to the start of the service that serves it. A keystroke that arrives while its task is still running an earlier keystroke's work queues, and that queueing is counted; `ready_wait` showed it as a zero wait.
- **`app_latency`** (§6.13, added 2026-10-30 as `timer_latency`, extended 2026-10-31): the same rule for an application's own `timer:` and `event:` wakes — the interaction latency of a task with no keystroke stream (Kdenlive's, GIMP's, Thunderbird's operations).

**The simulator's WAIT** (`simulator/src/sim.cpp:1081-1087`): a WAIT whose wake is already pending — the channel's pending count or the task's mailbox — is met at once with a zero-wait `ready` line and does not reset B1's counter; only a WAIT that blocks resets it (line 1087). So a task whose next keystroke arrives before its current run ends never makes a voluntary block between them, and stays in the batch class across them.

## The premises

### 1. "An editor is non-batch at the instant a keystroke wakes it" (§4, "An editor")

The memo: the editor runs a burst per keystroke, "then hundreds of ms waiting for the next key", so under B1 it is non-batch at each keystroke's wake and the cap bites on the hog.

- **Holds only where the editor blocks between keystrokes**: where its per-keystroke run ends before the next keystroke arrives, so its WAIT blocks. Where the next keystroke is already pending, the WAIT is met without a block (above), the counter is not reset, and the editor is batch class at the wake.
- **The finding's files** (`docs/rq0-run-record.md`, "the merged foregrounds"; `_dev/research/jioh/task-12.7-the-second-rq0-gate-run/findings-8-14/README.md`): the foreground is batch class for 76 % to 99 % of its CPU on `c1-compile`, `c7-compile`, `c7-mail`, `c7-photo`, `c7-video-edit` and `c7-render`; on `c7-compile` it runs up to 5.2 s without a voluntary block under `oracle`.
- **Status: depends on the correction.** The run between keystrokes is the per-input window rule's (9.5 D13): the whole tree's CPU from one keystroke to the next, less the idle rate — VS Code's median 77.1 ms with the language server's re-check in it (9.5 D25), against SWELL-KW Word typing gaps of median 156 ms (9.5 D18). Whether the real input-serving thread's own run is short enough to block between keystrokes is the model strand's question (decision 1; `model/foreground.md`). Where the real thread itself does not block — GIMP's one thread doing the unsharp-mask filter and serving the pointer events, if the model strand confirms it — the premise fails on the rule's own case: a real foreground that runs long without a voluntary block.

### 2. "The number the harness scores for editors is exactly this wait, `ready_wait` with cause `wake`" (§4; restated in §5: "the cap protects what the scoring measures (the wake-to-run wait, the frames)")

- **Fails, on the scored terms, independent of the dataset.** Since 2026-10-30 a typing task's term is `input_latency` and an operation's is `app_latency`, each from the wake to the start of its service, the queue counted (§6.12, §6.13). `ready_wait` with cause `wake` is no longer what values these files.
- **The correction of 2026-10-17** (the memo's own) re-read §4 on the rebuilt files and kept "the wake-to-run wait is protected as §4 says", resting on Kdenlive having no keystroke stream. That reading predates `app_latency`: since 2026-10-31 Kdenlive's operations are valued by `app_latency` on its own wakes, by the same rule as a keystroke's.

### 3. "Later in the same burst the editor is batch too … That slows burst completion slightly; it does not touch the wake-to-run wait" (§4)

- **Fails on the scored terms wherever a wake queues behind the burst.** Under `input_latency` and `app_latency` a wake that arrives during the burst is served only after the burst ends, so the burst's completion is on the scored path: the cap on the batch class, or LOTTERY's share toward it, acts on the term through the burst tail. The finding's share of the foreground's scored latency spent behind its own work, under `oracle` 37 % to 88 % on eight judging files (the finding's table), is this case.
- **How often a wake queues behind a burst depends on the correction** (premise 1's run lengths); that the burst tail is on the scored path when it does is the term's definition.

### 4. The editors' burst sizes (§4, "a median of 80–90 ms of CPU per keystroke"; the 2026-10-17 correction, "a keystroke costs VS Code about 80 ms and LibreOffice Writer about 3 ms")

- **Status: depends on the correction.** VS Code's 77.1 ms is the merged tree's CPU per keystroke window (9.5 D13, D14, D25), its language server's re-check included. What a burst of the input-serving thread is on the real program is the model strand's finding.

### 5. "It cannot tell an editor's long burst from a hog's within the burst. Nothing behavioural can; that is the whole reason the recognizer exists" (§5)

- **Holds as a statement of the rule's limit.** On the finding's files it reaches past the burst: a foreground that does not block between its wakes is, to B1, a hog for as long as it does not block — the batch class then holds the foreground and the background job together (the findings-8-14 README: the upgrade 77 % to 92 % batch class, the render's `bulk` 85 % to 96 %, beside the foreground's 76 % to 99 %). The recognizer's row then sets a cap or share over a class holding both. Whether that case remains once the dataset is corrected is the question 13.4 judges.

### 6. "B1 is MLFQ's own evidence" (§6; OSTEP ch. 8 rules 4a and 4b, `ostep`)

- **Holds as the rule's source.** OSTEP's rules 4a and 4b decide a job's priority by whether it uses up its slice; the memo takes the same evidence for the class. Not a premise the scored terms or the dataset change.

## What this hands on

- **To sub-task 13.4**: premise 2 fails on the scored terms whatever the dataset; premise 3 fails on them wherever a wake queues behind a burst; premises 1 and 4 are read again on the corrected dataset; any foreground the model strand finds really not blocking between its wakes is rule B1's own case under premise 1.
- **To the trace diagnostics' tracing** (13.2 spec, decision 8): a foreground's CPU in the batch class traces to premise 1 failing — by the merge where the model strand finds a defect, by the real program where it finds the merge faithful; its scored latency behind its own work traces to premise 3.
