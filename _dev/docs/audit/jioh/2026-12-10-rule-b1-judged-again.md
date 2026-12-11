# Rule B1 judged again on the corrected dataset (sub-task 13.4)

> Status: record · Created 2026-12-10 · Updated 2026-12-11

Sub-task 13.4 of 인지오's Phase 13 (`_dev/docs/spec/jioh/task-13.4-rule-b1-judged-again.md`): the executor's two class rules — rule B1, the batch class, and rule B2, the periodic class (`docs/memos/2026-09-09-batch-class-rule-for-the-simulator.md` §3) — judged on the dataset as sub-task 13.3 corrected and blessed it. The working analyses, their scripts and outputs are in `_dev/research/jioh/task-13.4-rule-b1-judged-again/`; this record is the consolidation. No score on the corrected model was read: every quantity below is a class quantity.

## The verdict

**First reading: a problem remains, for rule B1 and for rule B2.** Rule B1 held a serving thread working through a backlog in the batch class, the counter never reset at a WAIT whose wake was already pending: the cap parked Kdenlive's serving thread on nearly every scored wake of the transcode files, and LOTTERY's share and the caps reached VS Code's, Kdenlive's and Thunderbird's serving threads in the compile, ml-train, render, video-edit and mail files. Rule B2 left the call's and the two players' cycle threads out of the periodic class, the harness scoring their jobs: 31 of 289 files, and under EDF the call's job waited behind the upgrade.

**The change** (decisions 8 and 9, as amended 2026-12-09): 인지오 changed the simulator — stage AI, rule B1's counter reset at every WAIT a task completes, a wake already pending included; stage AJ, rule B2's periodic class seeded by a WAIT on the task's own `cycle:` channel, each cycle's job due at the next cycle start (`simulator@1507d5c64b93`, commit `1654f159`). 인경민 is told what changed and why by the memo `docs/memos/2026-12-10-simulator-changes-by-jioh.md`.

**Second reading: done** (decision 9). The instances the change was made for are gone: the cap parks a serving thread in one run, 5 times inside one request, against 1,190,087 and 2,132,260 scored wakes parked in the core and tuning sets' first reading; no scored job is on a thread outside the periodic class. Every instance left is traced to a cause and recorded as a stated limit, handed to sub-task 13.5 (인지오, 2026-12-10): a serving thread's single request longer than the running slice, rule B1's own case; the batch class's other threads of a scored application, off its path (decision 1); and, outside the two rules (decision 10), LOTTERY leaving a non-batch serving thread undrawn until its recorded departure.

## The test (decisions 1 to 4)

- **Rule B1.** The purpose the batch class memo's §5 gives the rule: it "only makes sure the cap protects what the scoring measures … and lands on what the row means it for (work that never gives the CPU back)", what the scoring measures being today's terms, `input_latency` and `app_latency`, the queue behind a task's own work counted (`docs/harness/metrics.md` §6.12, §6.13). A problem remains where a scored wake meets a batch-class thread on its path, so that a `batch_bandwidth_cap` or LOTTERY's `batch_share` stands between the wake and its service. A cap or share reaching a thread other than the background job's is a problem where that thread's batch-class time is on a scored path, a stated limit elsewhere.
- **One instance suffices**; every nonzero count is traced to its cause: the real thread's own long run, queueing behind the background job, or a cause outside the two rules.
- **Rule B2.** The memo's §3: the periodic class "is exactly the set EDF treats as its deadline class, and exactly what the harness calls a chain". A problem remains where the harness scores a job on a thread the simulator does not hold periodic, or the simulator holds a thread periodic on no scored chain or job.

## The evidence (decisions 5 to 7)

- **The static reading** (`static_reading.py`, output `static/`): each scored application's threads walked as the compiled file places them, nothing else on the machine, every scored wake followed hop by hop and read at each of the tuning grid's eight slices (0.5 to 100 ms) — a lower bound of what a run meets. Over the 129 core files and the 160 tuning files, 4,790,026 scored wakes per slice.
- **The whole-file runs** (`experiment.yaml`, `runs.py`): every core file — the 51 base files and the 78 sensitivity variants — under `fixed` and `oracle` with the current calibrated table; every tuning file under the boot default's point and the 80 of the moved rows under the row's point. 498 runs, pinned to the bless and to `simulator@1a750f1a7585` and the daemon, the spec committed before the runs.
- **The diagnostics** (`diagnose.py`, output `diagnostics/`), committed before the runs: each task's CPU and batch-class CPU, and per scored term the wakes that met a batch-class thread on their path, by cause — `own`, a thread holding the wake itself in the batch class; `behind`, a thread holding it runnable while another batch-class task held the lane, by that task's instance; `parked`, the cap parking a thread holding it (`x_cap_park`), a part of `own`. No latency value, miss count, record or score.
- **Rule B2 against the harness** (`periodic_class.py`, output `periodic/`).
- Under the boot default, and under any configuration with no cap and an algorithm other than LOTTERY, nothing acts on the class: those runs carry counts and no instance. **The runs where a class acts** are 93 core runs and 80 tuning runs.

## The first reading

### The static reading

| slice | 0.5 ms | 1 ms | 2 ms | 5 ms | 10 ms | 20 ms | 50 ms | 100 ms |
|---|---|---|---|---|---|---|---|---|
| scored wakes meeting batch-class time, first reading | 176,330 | 162,886 | 141,409 | 113,399 | 103,446 | 7,424 | 5,135 | 247 |
| second reading | 151,890 | 138,119 | 127,684 | 109,807 | 2,508 | 10 | 6 | 6 |

The first reading's instances at 10 ms and above are Kdenlive's serving thread, on its `video-editor` and `editor` terms (103,367 at 10 ms, 7,418 at 20 ms, 5,129 at 50 ms, 241 at 100 ms), VS Code's (73 at 10 ms) and GIMP's filter thread (6 at every slice) and, at 0.5 to 2 ms, `mpv`'s `vo` thread on the player's job (23,606 at 0.5 and 1 ms, 10,702 at 2 ms), outside the periodic class.

### The runs

| where a class acts | runs | scored wakes | `own` | `parked` | `behind` |
|---|---|---|---|---|---|
| core set, first reading | 93 | 1,886,700 | 1,220,689 | 1,190,087 | 1,250,601 |
| core set, second reading | 93 | 1,886,700 | 114,042 | 2 | 1,274,023 |
| tuning set, first reading | 80 | 2,455,049 | 2,155,515 | 2,132,260 | 2,088,188 |
| tuning set, second reading | 80 | 2,455,049 | 74,850 | 0 | 2,164,052 |

The first reading's `own` by file (`diagnostics/terms.*.csv`), every one on the term's serving thread but for 1 to 166 on a hop of VS Code's chain (its compositor threads):

| application, term | files and configuration | `own` (`parked`), first reading | second reading |
|---|---|---|---|
| Kdenlive, `app_latency` | `c1-transcode` and its venue variants, cap 0.275 | 201,776–306,194 of 306,435 (197,700–306,098) | 0–58,195 (2 in `c1-transcode`) |
| | `c7-transcode` and its venue variants, cap 0.5 | 116,249–199,971 of 201,013 (116,249–199,619) | 0–34,078 (0) |
| | `tune-c1-transcode-1` to `-5`, cap 0.275; `tune-c7-transcode-1` to `-5`, cap 0.5 | 269,517–314,220; 125,826–172,781 (nearly all) | 0–32,854; 0–27,639 (0) |
| | `c1-render`, `c2-p3a`, `c7-video-edit` and variants, `tune-c1-render`, `tune-c7-video-edit`, LOTTERY | 244–3,305 | 0 |
| | `c7-render` and variants, `tune-c7-render`, LOTTERY and cap 0.95 | 237–441 (0–242) | 0 |
| VS Code, `input_latency` | `c1-compile`, `c4-compile`, `c7-compile` and variants, `tune-c1-compile`, `tune-c7-compile`, LOTTERY | 58–3,561 | 0–98 |
| | `c1-ml-train` and variants, cap 0.275; `c7-ml-train` and variants, cap 0.725; their tuning files | 1–1,009 (0–561) | 0–26 (0) |
| | `c2-p1a` and variants, cap 0.275; `c7-dev` and variants, `tune-c7-dev`, LOTTERY | 1–3 | 0 |
| Thunderbird, `app_latency` | `c7-mail`, `tune-c7-mail`, LOTTERY | 69–296 | 2–230 |
| GIMP, `app_latency` | `c7-photo` and its variant, `tune-c7-photo-3`, `-5`, LOTTERY | 1–4 | 1–4 |

`behind`, by the instance holding the lane, where a class acts: the background job of each file — the transcode job, the build, the hog, the bulk job, the upgrade — for all but `same-app`, another thread of the scored application in the batch class: Kdenlive's 286,179 and 260,870 in the core and tuning sets, VS Code's 20,633 and 23,432, the call's 106 and 1,150. Under EDF, the call's job (`voice/job`, `c7-meeting` and variants, `tune-c7-meeting`) behind a batch-class task in 9,987 and 12,838 of its cycles, the upgrade in 9,955 and 12,820 (a wake behind both is counted under each).

### The causes

1. **A WAIT met at once left rule B1's counter** (`simulator/src/sim.cpp` before stage AI): a serving thread whose next request was already in its mailbox took it without blocking, the counter running on across requests, so a thread working through a backlog stayed in the batch class. This is nearly all of the first reading's `own` and every scored wake the cap parked. On the boot-default runs, the scored applications' batch-class share was 66.0 % of their CPU under today's counter and 8.9 % with a reset at every WAIT met at once; the other instances', the background jobs among them, 76.3 % and 74.3 % (`reset_at_wait.py`, output `reset/`, over the 289 boot-default runs).
2. **The cycle threads outside rule B2's class.** Since the 13.3 correction the call and the players replay their recorded cycle starts as WAITs on a `cycle:` channel, not a `TIMER` (13.3 changelog, D22), and rule B2 seeded only from a `TIMER`: 31 of 289 files (11 core, 20 tuning) scored a job on a thread the simulator did not hold periodic — `AudioWorkerThre` (the call) in 15, `ao` in 16, `vo` in 16. Under EDF those threads were the residual class, the call's job behind the upgrade. No file held a thread periodic on no scored chain or job.
3. **Rule B1's own case**: a serving thread's single request longer than the slice — GIMP's filter, Thunderbird's send, VS Code's and Kdenlive's longest requests (below, the second reading).
4. **Queueing behind the background job** — what each row's cap or share means to land on.
5. **Outside the two rules** (decision 10), put to 인지오 and handed to sub-task 13.5 on 2026-12-09: serving threads reaching their recorded departure with scored deliveries never served; `c3-workday`'s mailer term reading no row; `c2-p1a@seg1-120s`'s scored segment holding 4 keystrokes (`_dev/TODO.md`, 13.5).

## The change

- **Stage AI — rule B1.** The counter resets at every WAIT a task completes, a wake already pending on the channel or in the mailbox included, a timer-held wake and a children WAIT with none live included. The batch class becomes a single request run past a slice. Ground: Banga, Druschel and Mogul's resource containers (`banga-osdi99` in `docs/references.md`): CPU charged to the activity a thread serves, a thread multiplexed between connections changing "its resource binding as it switches from handling one connection to another, to ensure correct accounting of resource consumption" (§4.2). Its stated limit, §4.3: with a feedback-based scheduler, "using only the current container's resource usage … may not accurately reflect its recent usage", the paper scheduling such a thread on the combined usage of all the containers it handles — a thread serving many short requests back to back is never batch class under stage AI.
- **Stage AJ — rule B2.** A WAIT on the task's own `cycle:` channel seeds the periodic class as a `TIMER` does, and the closure through WAKE targets is the `TIMER`'s; the k-th cycle start opens a job due at the (k+1)-th, the run file's next wake on that channel, the last start opening none — the job the harness scores (metrics §6.2; 13.3 changelog D22), each request due before the next (`liu-jacm73`). The loader refuses a `cycle:` WAIT outside its own task and in a spawn-table entry.
- **Checked.** Test (e) of `simulator/tests/test_batch_class.py` (a server of 6 ms requests woken every 2 ms, 199 WAITs met at once, parked 0 times; its control parked 206 times) and `simulator/tests/test_cycle_class.py` (four cases), each failing on `simulator@1a750f1a7585`; five mutants, all 18 of `tests/mutants.py` failing their tests as they must; `make -C simulator/src check`, ten test files, passing. Against the first reading's 498 traces: the 289 boot-default runs and the 36 row runs where nothing acts on a class identical but for the header's `sim`; 127 of the 173 runs where a class acts differing.
- **The re-pin and the scripts.** `experiment.yaml` re-pins the simulator (`repins`, 2026-12-10), and the diagnostics, `paths.py` and the static reading apply the class rules as the re-pinned simulator does, each change recorded under `script_changes` with what had been read before it, committed before the second runs (`ddaf2788`).

## The second reading (`second/`)

- **The runs**: the 498 runs again, 0 failed. On all 289 boot-default runs, every one of the 664 application instances' CPU and batch-class CPU equals the reset measurement's (`reset/instances.csv.gz`).
- **Rule B2**: no file scores a job on a thread outside the periodic class; no periodic thread is on no scored chain or job; 70 files hold periodic threads, 40 before. Under EDF the call's job meets no batch-class thread (`behind` 0, against 9,987 and 12,838).
- **Rule B1**: the static reading's instances at 10 ms fall from 103,446 to 2,508, at 20 ms and above to 22; in the runs where a class acts, `own` from 1,220,689 to 114,042 (core) and from 2,155,515 to 74,850 (tuning), `parked` to 2 and 0. The scored applications' batch-class CPU there: Kdenlive under cap 0.275 4,104 s to 12 s, under cap 0.5 2,516 s to 11 s; VS Code under LOTTERY 838 s to 51 s (core set).

### What remains, traced (`stretches.py`, output `second/stretches.csv`; written after the second reading's diagnostics were read)

1. **A serving thread's single request longer than the running slice** — rule B1's own case. In the 37 rows where a class acts and a path's own thread was in the batch class, the serving thread's 201 batch-class stretches are each one recorded request whose CPU exceeds the slice: VS Code's of 100–181 ms at a 100 ms slice (LOTTERY, caps 0.275 and 0.725), Thunderbird's of about 110 ms and its send of 1.1 s (LOTTERY), GIMP's filter of 1.1–3.1 s (LOTTERY), Kdenlive's of 50–75 ms at a 50 ms slice (caps 0.275 and 0.5). The cap parked a serving thread in one run, `c1-transcode` under `oracle`, 5 times inside one 60 ms request. In the static reading, at the grid's slices of 0.5 to 5 ms, Kdenlive's serving thread holds 97,726–131,912 of its 3,863,985 scored `video-editor` wakes and 11,854–17,665 of its 658,255 `editor` wakes, and VS Code's chain 221–2,302 of 162,912 (its serving thread and its compositor and worker hops); at 10 ms, 2,429 and 73. Kdenlive's `own` counts of 3,805–58,195 come with its serving thread 180–1,114 s behind its recorded timeline when the request began: every scored wake queued in its mailbox is counted once while the request runs, the backlog the departure limit (cause 5) states. By behaviour a request a user waits on and a background job's run past a slice are the same; the executor sees no name (the batch class memo's §1).
2. **The batch class's other threads of a scored application**, off its path (decision 1): `kdenlive_render`'s threads (the preview render) and VS Code's `ThreadPoolForeg` and `V8Worker`, in the batch class where a class acts — 219,543 and 200,041 of Kdenlive's scored wakes waiting behind one (core, tuning), 3,072 and 3,568 of VS Code's. The 13.2 audit measured the serving threads not waiting for that work (`_dev/docs/audit/jioh/2026-11-29-the-foreground-model-audit.md`).
3. **LOTTERY leaving a non-batch serving thread undrawn until its recorded departure** — outside the two rules (decision 10). While the serving thread waits before its departure no runnable task is in the batch class: LOTTERY draws uniformly among 18–21 runnable non-batch tasks, `kdenlive_render`'s threads in the render and video-edit files and VS Code's own in the compile files, each draw's tenure up to 100 ms and a wake never preempting, and the serving thread, 10–13 s behind its recorded timeline, waits 0.4–1.3 s undrawn until it departs. Scored wakes never served: `c7-render` under `oracle` 292, `c7-render@venue-x1.25` 374, `tune-c7-render-1`, `-3`, `-4`, `-5` 238, 228, 293, 382, `tune-c7-compile-1`, `-2`, `-3` 12, 54, 7, `c7-video-edit@venue-x1.25` 12 (the first reading's 0–24 and 0–5). LOTTERY's own property: a client with win probability p waits 1/p lotteries on average before its first win, with no bound (`waldspurger-osdi94` §2.2). The first reading's few such wakes were read as rule B1's on 2026-12-09; traced, the serving thread is not in the batch class while it waits.
4. **Queueing behind the background job**, the rows' meaning: `behind` 1,274,023 and 2,164,052 where a class acts, all but cause 2's by the files' background jobs.
5. **The departure limit**, as handed on 2026-12-09: under the row's cap the transcode files' unserved deliveries are 51,159 (`c7-transcode`), 81,884 (`@venue-x1.25`), 52,254 (`c1-transcode@venue-x1.25`) and 32,852–52,029 (`tune-c7-transcode`), the cap parking no serving thread in those runs; `c7-transcode@venue-x0.8`'s 403, the cap parking the serving thread until it departed, are 0.

**Handed to sub-task 13.5 as stated limits** (decision 9; 인지오, 2026-12-10): causes 1, 2 and 3.

## Beside the verdict

- **The verdict holds at the points run** (decision 6): the boot default, the calibrated table's rows on the core files, the boot default's and each row's point on the tuning files. Queueing at the tuning grid's other points is not run — handed to sub-task 13.7 as an open item for the frozen table's points; the static reading reads every slice.
- **The disclosures.** The diagnostics change of 2026-12-09 was checked on 34 core runs' class counts, read after it was written; `paths.py`'s change of the same day was found by reading the diagnostics' output; the changes of 2026-12-10 were made after the first reading and the reset measurement had been read (`experiment.yaml`, `script_changes`). The class counts of both readings are added to the results-seen disclosure of `docs/rq0-run-record.md` (decision 7).
- **What is kept on disk.** The first reading's traces, `runs/task-13.4-class-runs/`, and the second's, `runs/task-13.4-second/`, with their caches, each deletion on 인지오's word.
- **2026-12-11.** The two readings' traces and caches, `runs/task-13.4-class-runs/` and `runs/task-13.4-second/` with their caches, were deleted on 인지오's word on 2026-12-10, after this sub-task closed (sub-task 13.6, decision 15). The analyses' outputs under `_dev/research/jioh/task-13.4-rule-b1-judged-again/` stay; the scripts that read the traces cannot be run again on them.
