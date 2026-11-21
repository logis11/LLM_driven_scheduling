# The first table's rules, carried or restated

Each rule of `daemon/driver-table/prior.yaml`'s header read by the 12.1 spec's decision 3: a rule resting on a reference that no case contradicts is carried; a value a degraded-oracle case contradicts is restated, the case its contradiction and its mechanism reading, not its confirmation; a value resting on a stated assumption or a design choice is treated as a contradicted one. A case is a row of `_dev/research/jioh/task-11.2-the-degraded-oracle/cases.md`; only cases on allowed files are named (decision 2), and the five on held-out files — 1 `c1-compile`, 2 `c1-ml-train`, 5 and 12 `c2-p3a`, 11 `c2-p1a` — are in `held-out-seen.md`.

## The rules

| # | the header's rule | what it rests on | cases on allowed files | reading |
|---|---|---|---|---|
| 1 | The mode picks the algorithm family, the attribute picks the cap. | `docs/research-proposal.md` §4.5, a design choice | — | restated: a restated rule is written over a property of the programs (decision 4) |
| 2 | EDF for the periodic-consumer modes (gaming, media, meeting): a TIMER task's deadline is its next period boundary; the frame chain's woken stages are in the deadline class. | `liu-jacm73`, Theorem 7, under utilisation at most one; the deadline class, `docs/recognition-vocabulary.md` §2 (2026-10-06), an executor rule | none | carried |
| 3 | LOTTERY for wanted batch work (compile, ml-train, render, transcode, indexing, backup with `background_wanted: true`). | `waldspurger-osdi94` | 10 `c1-transcode`: the row's algorithm moved to MLFQ at the boot params, the cap kept, moves the video editor's app latency P99 down 116,040.30 µs; LOTTERY's uniform draw inside the batch class gives the video editor half the lane through its long burst | restated |
| 4 | MLFQ for the interactive-only modes, idle, and unwanted batch work: interactive first, CPU-bound work sunk by observed behaviour. | `ostep` ch. 8 | none moves the algorithm; 6, 7, 8, 9, 13 and 14 bear on its rows' cap and params (rows 9 and 13 below) | carried |
| 5 | FIFO nowhere: its throughput through fewer switches and cache locality the simulator does not charge; non-preemption only hurts the foreground term. | the switch memo (`docs/memos/2026-09-08-algorithm-switch-semantics-for-the-simulator.md` §3) for the first half; the second half rests on no reference | none ran FIFO | restated: the second half is a stated judgement with nothing behind it |
| 6 | `batch_bandwidth_cap` is never null. | a design choice | — | restated |
| 7 | A wanted row's cap is the batch term's share of the file's scoring weight, w_batch / (w_fg + w_batch). | a design choice; decision 5 does not assume proportionality between a weight and a cap | 3 `c1-render`: share and cap 0.333 end the render 694,903 µs later than fixed while the editor's term reads no headroom; 4 `c1-transcode`: the transcode ends 240,241,029 µs later | restated |
| 8 | A wanted row whose files carry no batch term gets 0.5 (the interactive-only rows, the periodic wanted rows). | a stated assumption | — | restated |
| 9 | An unwanted row sits at the schema floor, 0.05. | a design choice | 7 `c7-dev` and 9 `c7-video-edit`: the floor parks the foreground's own burst tail, which rule B1 puts in the batch class, while the upgrade's short sleeps keep it out; 6 `c7-compile`: the floor parks the editor with the compile jobs and costs it its top-queue turn per boost. 15 `c7-transcode` reads 0.333 worse than 0.05 | restated |
| 10 | The cap is work-conserving, a ceiling on the batch class only while a non-batch task is runnable; the executor has no starvation net, the harness's `starvation_floor` guard bounds every wait at 30 s. | the batch-class memo (2026-09-09); the guard spec; 9.11 D7, D19 — executor and harness rules | — | carried |
| 11 | A LOTTERY row's `batch_share` equals its cap. | a design choice | — | restated |
| 12 | A task whose declared class is idle runs only when no other-class task is runnable; the cap reaches a task only while it is in the behavioural batch class. | 9.11 D5, D16; 9.13; the RQ0 gate spec's conformance item (e) — executor rules | — | carried |
| 13 | Params are the boot values: three queues, the 10 ms slice, doubling, the 100 ms boost; the 10 ms EDF residual slice and LOTTERY quantum. | `docs/recognition-vocabulary.md` §2's provenance table (`ostep`); "no held reference names a different value for a situation" | 8 `c7-ml-train`: the boost at 20 ms moves the editor's input latency P99 down 5,771,580.24 µs; 13 `c7-photo`: the slice at 30 ms moves the photo editor's app latency P99 down 10,000 µs; 14 `c7-render`: the slice at 7 ms moves the editor's app latency P99 down 2,427,418.73 µs; 10 `c1-transcode`: the LOTTERY quantum at 7 ms moves the video editor's P99 up, against its prediction | restated: a param moves only by a derivation (decision 1) |
| 14 | The editors: MLFQ counts an allotment across bursts until a demotion or the boost; a keystroke costs the office writer and the mail client about 5 ms of CPU, the browser about 4 ms, VS Code about 78 ms; Kdenlive and GIMP carry no keystroke stream. | `ostep` §8.4, Rule 4; the measured editors (9.5) in the dataset library | — | carried as facts; the demotion fractions it quotes on `c7-office` and `c7-browsing` are measurements on held-out files and leave the table (decision 2) |
| 15 | `sources` lists the `docs/references.md` ids each sentence rests on. | the format | — | carried |

Carried: 2, 4, 10, 12, 14 and 15. Restated: 1, 3, 5, 6, 7, 8, 9, 11 and 13.

## The rows and their allowed files

From `allowed-files.json` (`allowed.py`): a row's allowed core-set files, and how many allowed variant files beside them.

| mode | `true` | `false` |
|---|---|---|
| browsing | `c1-browsing`, `c3-evening`, `c3-workday`, `c6-fold`, `c6-spoof` | `c6-spoof` |
| office | `c1-office`, `c3-workday`, `c4-office` | none |
| mail | `c1-mail`, `c3-workday` | `c7-mail` |
| dev | `c1-dev`, `c2-p1b` | `c7-dev` + 5 variants |
| photo | `c1-photo`, `c3-creation` | `c7-photo` + 2 |
| meeting | `c1-meeting`, `c6-fold` | none |
| gaming | `c1-gaming`, `c3-evening`, `c4-gaming` | `c7-gaming` + 6 |
| media | `c1-media`, `c3-evening`, `c5-t4`, `c5-t5`, `c6-alias` | `c7-media` |
| video-edit | `c1-video-edit`, `c2-p3b`, `c3-creation` | `c7-video-edit` + 2 |
| compile | `c3-workday`, `c4-compile` | `c7-compile` + 4 |
| ml-train | none | `c7-ml-train` + 4 |
| render | `c1-render` + 2 | `c7-render` + 2 |
| transcode | `c1-transcode`, `c3-creation` + 2 | `c7-transcode` + 2 |
| indexing | `c1-indexing` | `c2-p1b`, `c7-indexing` |
| backup | `c1-backup`, `c2-p3b` | `c7-backup` |
| idle | `c1-idle` | `c7-idle` |

The three rows with no allowed file — `ml-train` / `true`, `office` / `false`, `meeting` / `false` — stand on their rules alone (decision 10).
