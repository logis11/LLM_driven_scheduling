# Daemon Guide — what to build, what's fixed, what's yours
> Status: normative · Created 2026-08-28 · Updated 2026-12-06

The second half of the daemon builder's onboarding (read `../background-guide.md` first — this one assumes it, and only it). It's a spec, but a deliberately breathing one: the **contract surface** (inputs, outputs, the information rules, determinism) is fixed and stated here in full; the **inside of the machine** (language details, prompt engineering, code layout, model hosting choices) is yours. Fixed things say "must." Everything else is a suggestion you may overrule in your own tree.

One thing to know before anything else: the daemon is built by two people. The recognition machinery — everything from reading the input to validating a recognizer's answer — is 박이안's. One piece in the middle of the pipeline, the **driver table** (explained in §5), is 인지오's to build: its input side is the ratified vocabulary and its value space is the frozen config schema — both in `../recognition-vocabulary.md`. This guide marks the boundary clearly as it goes.

---

## 1. The machine at a glance

```text
   visible projection                      ground_truth
   (names, counts, classes, pinned times,  (oracle recognizer ONLY)
    focus intervals)
            │                                    │
            ▼                                    │
   ┌─────────────────────────────────────┐       │
   │  telemetry builder                  │       │
   │  walk pinned events → snapshots     │       │
   └───────────────┬─────────────────────┘       │
                   ▼   one snapshot per set change (query point)     ─┐
   ┌─────────────────────────────────────┐       │                    │
   │  recognizer  (pluggable — one per   │◀──────┘                    │
   │  condition: fixed / random /        │                            │  박이안
   │  name tables / llm_* / oracle)      │──▶ proposal (LLM ones)     │
   └───────────────┬─────────────────────┘                            │
                   ▼                                                  │
   ┌─────────────────────────────────────┐                            │
   │  validator                          │                            │
   │  check the answer, record verdict   │                           ─┘
   └───────────────┬─────────────────────┘
                   ▼                                                 ─┐
   ┌─────────────────────────────────────┐                            │  인지오 builds the
   │  driver table → config mapper       │                            │  table; the mapper
   │  + latency stamping                 │                            │  is in
   └───────┬───────────────────┬─────────┘                           ─┘  daemon/daemon.py
           ▼                   ▼
   config schedule      recognition log
   (→ simulator)        (→ harness/grader)
```

The daemon is an **offline batch program**. For one workload and one experimental condition, it reads that workload's visible projection, replays the moments where the process set changes, consults its recognizer at each one, and writes files. It never talks to the simulator while anything runs — the config schedule is the only thing that crosses that boundary, and it crosses as a file, produced before the simulator ever starts. Run the daemon over every workload × every condition and telemetry shape, and the entire recognition side of the experiment is finished before a single simulation begins.

The deep design idea to hold onto: **every experimental condition is just a different recognizer plugged into this same machine.** The oracle, the random draw, the two name tables, and the LLM all flow through the same telemetry builder, the same validator, the same mapper, and the same two output files. That is what makes comparing them fair — nothing differs between conditions except the box in the middle. It also means the whole machine can be built and fully tested before any LLM is involved at all.

## 2. The non-negotiables

Everything in this section is contract, not preference.

1. **Input is the visible projection only.** Names, counts, each task's declared scheduling class, pinned lifetime times and pinned focus intervals — never the run file, never task programs or burst durations, never `ground_truth`. Why so strict: the entire experiment measures whether *names alone* carry enough meaning to schedule better. If behavioral information leaks into the recognizer through any side door, a positive result becomes unpublishable, because a reviewer can no longer tell whether the model read the names or peeked at the behavior. The single exception is the **oracle recognizer**, whose entire job is to read the answer key — isolate it structurally (a separate module that other recognizers cannot even import is better than a shared code path with a flag).
2. **Query points are pinned events only.** The set the recognizer reads — the live process names with their counts, and the name of the process holding the window focus — changes at arrivals, at user-close times and at the edges of the focus intervals, all pinned in the projection. Those changes — and only those — trigger recognizer consultations (`../data-contracts.md` §5, the six telemetry rules): a focus change is a set change (rule 6), while the focus moving between two instances of one name changes nothing. The daemon shows the set in one of two **telemetry shapes**, chosen by its required flag `--telemetry focus|names` and named in the recognition log's top-level `telemetry` field: `focus`, the holder shown, or `names`, the holder hidden — with the same query points under both, since they are defined on the full set. Two consequences, accepted deliberately as scope decisions: a background job that *finishes on its own* never disappears from telemetry (the recognizer reacts to launches and to the user closing things, not to work completing), and spawned children appear together with their parent. Between query points, no recognizer is consulted: an unchanged process set means an unchanged answer, and re-asking would produce identical responses for nothing.
3. **Two outputs, same format from every condition.** A **config schedule** for the simulator and a **recognition log** for the grader — both shapes, with examples, live in `../data-contracts.md` and are summarized in §6. A condition that cannot fill the recognition log honestly ("what was I shown, what did I answer, how long did I take") is not done, no matter how good its schedule looks.
4. **Every schedule starts with a default entry at t = 0.** At the moment a machine boots, no recognition has happened yet, so the first configuration is always the agreed default (plain MLFQ with default parameters). This entry is not optional and not implicit — it is written into every schedule, so a schedule is always a complete, self-contained answer to "what settings were in force at every moment."
5. **Closed vocabulary, enforced in code.** The set of legal modes and attributes is fixed by `../recognition-vocabulary.md` — 16 modes plus the boolean `background_wanted`, nothing else — and so are the legal config fields: the same doc's frozen config schema defines the four algorithms, their exact `params`, the ranges, and the complete validation rule list. If a recognizer's answer contains anything outside the menu — an invented mode, a misspelled attribute, an extra field — the validator rejects the whole answer, and the previous configuration simply stays in force. The model is never "helped" by patching its output into shape, because every patch would be our judgment silently substituting for the model's, which is exactly what the experiment must not do.
6. **Recognition speed is part of the answer.** An LLM takes real time to answer — hundreds of milliseconds — and during that time the *old* configuration is still what's running. So each schedule entry takes effect at *query-point time + how long that recognition actually took*. The oracle stamps zero delay (perfect recognition is defined as instant); the LLM conditions stamp their true measured inference time, with the reasoning text's tokens included, since we require the model to produce reasoning and must pay honestly for it. Faking a small latency here would directly fake one of the paper's headline results (§9.2 explains which), so latency handling deserves the same care as correctness.
7. **Deterministic reruns.** Given the same inputs, the daemon must reproduce its outputs bit-for-bit: the `random` condition draws from a seeded random-number generator whose seed is recorded in its log, and the LLM conditions replay recorded model answers from a cache (§7) rather than re-querying live. "The model felt different today" must never be able to change a committed result.

## 3. The input, explained field by field

The visible projection: the slice of a canonical workload file a recognizer is entitled to see. The dataset ships only the raw `*.workload.json` files — extracting the projection is **your loader's job**, and everything else in the file (task programs, `ground_truth`) must be discarded at that parse boundary so nothing downstream could ever touch it. What survives extraction, from `c1-compile` (a code editor plus a parallel software build):

```jsonc
{ "workload_id": "c1-compile",
  "tasks": [
    { "name": "code", "declared_class": "normal", "t_arrive": 0, "t_depart": 1717000000 },
    { "name": "code", "declared_class": "normal", "t_arrive": 0, "t_depart": 1717000000,
      "focus": [ { "t_start": 0, "t_end": 1717000000 } ] },
    /* 13 more `code` entries as the first: VS Code's processes, 15 in this file */
    { "name": "make", "declared_class": "normal", "t_arrive": 2000000,
      "children": [ { "name": "as",     "declared_class": "normal", "count": 2908 },
                    { "name": "cc1",    "declared_class": "normal", "count": 2908 },
                    { "name": "fixdep", "declared_class": "normal", "count": 2908 },
                    { "name": "gcc",    "declared_class": "normal", "count": 2908 },
                    { "name": "rm",     "declared_class": "normal", "count": 2908 },
                    { "name": "sh",     "declared_class": "normal", "count": 2908 } ] }
  ] }
```

In sentences: fifteen processes named `code` (the editor's, one entry per process) exist from time 0 to the 1,717-second mark, its main process holding the window focus throughout — its closing time and its focus intervals are pinned, because "the user closes the app" and "the user turns to a window" are scripted user behavior, so the projection is allowed to know them. A process named `make` appears at the 2-second mark with **no known end**: it's a job that ends whenever it finishes, and *when* it finishes depends on how the scheduler treats it — that's a result of the experiment, not an input — so the projection cannot contain it; treat the task as present through the end. The `children` list handles a subtlety: `make` will launch compiler worker processes as it runs. *Which* workers — 2,908 object jobs of six processes each, named `sh`, `gcc`, `cc1`, `as`, `fixdep` and `rm` — is fixed in the workload ahead of time, so they are visible here, grouped by name and class with their counts and attached to their parent's lifetime; *when* each individual worker starts and stops is emergent, so no times are given. Every task, and every child group, carries its `declared_class`: the scheduling class the program declares for itself, `normal` or `idle` (a program that sets SCHED_IDLE on itself), as public on a real machine as the process name. Counts are real signal, not noise — `chrome × 5` reads as a browser with tabs open, thousands of `sh`, `gcc`, `cc1` and `as` beside `make` as a parallel build, `Troy.exe × 7` as a game's threads — and duplicated names are the normal state of this data, exactly as a real process list shows a dozen identical `chrome` entries.

The **telemetry builder** walks those pinned times in order and maintains the set of live names with counts, together with the name of the process holding the window focus (`null` when no window holds it). Every time the set changes, it emits one **snapshot** — and each snapshot is one **query point**, a moment the recognizer must answer. For `c1-compile` there are three:

```jsonc
{ "t_us": 0,          "processes": [ { "name": "code",   "count": 15 } ], "focus": "code" }
{ "t_us": 2000000,    "processes": [ { "name": "as",     "count": 2908 },
                                     { "name": "cc1",    "count": 2908 },
                                     { "name": "code",   "count": 15 },
                                     { "name": "fixdep", "count": 2908 },
                                     { "name": "gcc",    "count": 2908 },
                                     { "name": "make",   "count": 1 },
                                     { "name": "rm",     "count": 2908 },
                                     { "name": "sh",     "count": 2908 } ], "focus": "code" }
{ "t_us": 1717000000, "processes": [ /* the same, without code */ ], "focus": null }
```

The third is the terminal snapshot at the file's end: the editor departs and the focus with it, while the finite build, whose end the projection cannot know, is still present (`../data-contracts.md` §5, rule 4). Under the `names` shape the same three snapshots carry no `focus` field.

What a snapshot deliberately never contains — because the projection doesn't: process IDs (real PIDs get recycled between unrelated processes, and we forbid per-instance rules anyway), CPU or timing statistics (that is the hidden behavioral ground truth the experiment tests *against*), command lines or file paths (the dataset froze a names-only decision), and of course labels (that is the answer). One warning from experience with experiments like this: when results come out ambiguous, there will be a genuine temptation to "just give the model a little more context." The frozen projection is the guardrail — adding a field to it is a visible protocol change all three of us sign off on, never a quiet tweak. The focus intervals entered it, and the focus holder the telemetry, on 2026-10-11 as a recorded change (`../data-contracts.md` §4, §5 rule 6, §14), decided by 인지오 and carried to 인경민 and 박이안 in Phase 9's final memo.

## 4. The recognizer seat — 박이안's core

Like the simulator's scheduler, the recognizer sits behind a narrow interface, because *swapping it is the experiment*. One implementation per experimental condition:

| Condition | What its recognizer does at a query point | Needs |
|---|---|---|
| `fixed` | nothing — the schedule keeps its default entry forever | — |
| `random` | draws a uniformly random `(mode, attributes)` answer | a seeded PRNG |
| `shipped_catalogue` | matches snapshot names against the CachyOS catalogue at commit `03ef03fb` as CachyOS installs and enables it with ananicy-cpp, which keys a rule on the basename of a process's `argv[0]`, untruncated (`ananicy-rules`, `ananicy`, `cachyos-settings` in `../references.md`) — the shipping-systems baseline, the comparison RQ2 asks for (does reading the situation beat what shipping systems do?) | the catalogue's mapping from its rule types to the vocabulary; each name mapped to its process's `argv[0]` basename |
| `strongest_name_table` | matches snapshot names against a rule list in the catalogue's design covering the software the dataset presents as known — no rule for unregistered software (the proposal's Family 3) or for the invented names of familiarity tiers 4–5. It carries the paper's claim: expected to score perfectly on the C1 files, it fails structurally where world knowledge is needed | your rule list |
| `llm_vocab` (A) | asks the model, but **only its situation reading is used** — the driver table picks the actual settings | prompt + model |
| `llm_algo` (B) | as A, plus the model's choice of *algorithm* is honored; parameters still come from the table | prompt + model |
| `llm_full` (C) | the model's entire suggested configuration is used, after validation | prompt + model |
| `oracle` | reads the true `(mode, attributes)` for this instant straight from the answer key | `ground_truth` |

One known gap, deferred past RQ0: a ground-truth segment can carry a label the recognizer menu does not allow (`c6-dual` is `mode: ambiguous` with `dual_active` and no `background_wanted` — see `../recognition-vocabulary.md` §1), and what the oracle emits at a query point inside such a segment is **undefined** — under the rules as written its answer is rejected and the file runs on `fallback`, so the oracle is not "perfect recognition" there. The file is already excluded from scoring; the oracle's behaviour on it is a decision still to be made, not something to improvise while building. What is *not* deferred: **the oracle must terminate normally and emit a valid config schedule and recognition log for every coreset file.** Its semantics on unusable ground truth are undefined; failure is not permitted — a lookup that raises on an off-menu mode or a missing attribute would kill a run over the core set at its last stage. This is the same principle the driver table applies to unreachable rows: fill them so the validator raises an event rather than crashing.

The three LLM variants exist to answer one of the project's central questions: *how much authority does the model deserve?* `llm_vocab` trusts it only to read the situation; `llm_algo` also lets it name the algorithm class; `llm_full` trusts it to tune scheduler constants for a machine it has never observed. The main question is `llm_vocab` against the strongest name table and the oracle — beating that table is the paper's claim; beating the shipped catalogue answers RQ2. The delegation question is scored knowing that the calibrated table's default is, by construction, the best algorithm for its row — so `llm_algo` is graded on how often it names that algorithm and on what delegating costs, not on beating `llm_vocab` (research-proposal §4.6); `llm_full` runs as a subset diagnostic. Situation-reading alone being enough is the architecture we hope for, because it keeps every future consumer of the signal thin.

For the LLM conditions, the model's raw answer is called a **proposal** — a JSON object with four parts (full example in `../data-contracts.md` §6): `reasoning`, free prose where the model must explain its reading *before* concluding; `situation`, a one-line human summary; `system`, the machine-readable claim — one mode plus attributes, in the closed vocabulary; and `subsystems`, optional per-consumer suggestions (only `cpu_scheduler` matters here, and only variants B/C ever read it). The reasoning-first structure is a requirement, not a style preference, for two reasons: models measurably decide better when made to articulate their reading first, and when a run goes wrong the reasoning is what tells us *which* of two very different things failed — the model didn't know what the software was (a limit of the whole approach), or it knew and drew the wrong conclusion (a fixable prompt or mapping problem). Without the reasoning, those two failures look identical in the data.

The **validator** sits after every recognizer, LLM or not, and gives each answer a verdict. Its checks are mechanical, and the complete rule list is frozen in `../recognition-vocabulary.md` (the config schema's "Validation rules"): is the mode on the menu? every attribute? if a configuration was proposed, is the algorithm one of the four, does `params` contain exactly that algorithm's fields, and is every value inside its legal range? Its verdict is recorded on everything downstream, and there are exactly four (the project calls this stamp **provenance** — the origin story of an applied setting):

- **unmodified** — the answer passed every check and was used exactly as given;
- **clamped** — the answer was usable but one or more numeric values fell outside legal bounds and were pulled to the nearest legal value (e.g. a proposed time slice of 0 becomes the minimum);
- **held** — the answer was rejected outright (unknown vocabulary, malformed output), so the previously active configuration simply stays in force;
- **fallback** — nothing usable has ever arrived, or failures have repeated enough that the daemon has retreated to the boot default for good.

Why this bookkeeping is non-negotiable: imagine a condition that scores wonderfully while 70% of its configurations were `held` or `fallback`. It didn't demonstrate good recognition — it demonstrated that the default scheduler is fine and the recognizer was mostly ignored. Every performance number in the paper is therefore reported next to the provenance breakdown of the schedule that produced it, and the breakdown is only computable because every entry carries its stamp.

Everything about *how* you get schema-valid JSON out of a model — JSON mode, constrained decoding, retry policies — is yours. Whatever tricks you use, the validator still checks everything; belt and suspenders.

## 5. The driver table — 인지오's piece

After validation, an accepted situation reading has to become actual scheduler settings. That translation goes through the **driver table** (`../data-contracts.md` §10, format frozen 2026-09-07): 32 rows keyed by `(mode, background_wanted)`, each carrying a `batch_bandwidth_cap`, a `default` algorithm, and one entry per algorithm — that algorithm's `params` with a note of where they came from. The table is deliberately *not* smart: it is a frozen artifact, identical across all conditions, so that the only thing differing between conditions is how well the recognizer lands on the right row. For `llm_vocab` and every non-LLM condition the row's default entry is the entire policy.

The **config mapper** is therefore more than a lookup, and its steps are part of the contract rather than yours to improvise:

1. **Apply the condition's read scope** to the proposal *before* validating anything: `system` only for `llm_vocab`, `random`, `shipped_catalogue`, `strongest_name_table`, `oracle`; `system` plus `subsystems.cpu_scheduler.algorithm` for `llm_algo`; the whole block for `llm_full`.
2. **Look up the row** by `(mode, background_wanted)`.
3. **Pick the entry**: the row's `default` for `system`-only conditions; the entry for the named algorithm for `llm_algo`. If the row has no entry for that algorithm, compose one from the config schema's defaults for it with the row's cap, bounding as you compose (LOTTERY's `batch_share` becomes `min(default, cap)`); the result counts as `unmodified`. This path is never taken on the calibrated table, which is required to be full.
4. **Compose the configuration** `{algorithm, params, batch_bandwidth_cap}` — for `llm_full`, from the block itself.
5. **Validate the composed configuration** with the five rules in `../recognition-vocabulary.md` §2, stamp its provenance, and stamp its time as the query point plus the measured recognition latency.

The per-algorithm field lists, ranges, and defaults exist in importable form at `daemon/tools/drivertable/config_schema.py`; the validator should import them rather than re-type them, so it and the table lint can never disagree.

**The table's content is 인지오's to write, not yours** — its input side *is* the shared vocabulary and its value space is the frozen config schema, and filling it is effectively writing the executor's behaviour specification. The format, schema, and lint sit in `daemon/driver-table/` and `daemon/tools/`, and the prior table's rows are in place (`daemon/driver-table/prior.yaml`, written in Phase 6 and judged pair by pair in `prior-table-pair-review.md`); the calibrated table follows its tuning (`../data-contracts.md` §10). The mapper is built against the schema and the steps above: `daemon/daemon.py` runs `oracle` and `random` through the validator and the mapper and writes the config schedules of all three model-free conditions, `fixed`'s the boot default alone, and the runner has run it since the integration gate passed on 2026-11-14 (`daemon@62c71f0d2de0`); the five conditions that need a recognizer exit non-zero.

## 6. The outputs

Both are specified with full examples in `../data-contracts.md` (§7 and §8); in brief, per run — one workload × one condition × one telemetry shape, × one seed where the condition draws (`../data-contracts.md` §11):

- **Config schedule** — `{workload_id, condition, schedule: [{t_us, config, provenance}, …]}`: the finished list of "at virtual time T, the scheduler's settings become C," starting with the mandatory default entry at t = 0. This is the only thing the simulator ever sees of the daemon's work, so it must stand entirely alone. *`daemon/daemon.py` emits these for `fixed` (the boot default alone), `oracle` and `random` (through the config mapper, §5).*
- **Recognition log** — `{workload_id, condition, seed, telemetry, queries: [{t_set_change, telemetry, proposal, validation, latency_us}, …]}`: the top-level `seed` is `random`'s (`null` otherwise) and the top-level `telemetry` names the shape shown, `focus` or `names`; one entry per query point, recording exactly what the recognizer was shown, everything it answered, the validator's verdict, and how long it took. This is where all recognition-quality grading happens — mode accuracy, the confusion matrix (which situations get mistaken for which), per-attribute accuracy, answer consistency across repeated runs, accuracy split by how famous the software is — all computed by comparing log entries against the answer key, with no simulator involved. It's also where `reasoning` is preserved for human failure analysis. Non-LLM conditions fill it with their thinner equivalents — each of the two name tables logs which rule matched, the oracle logs which answer-key row it read, `random` logs its draw and seed — so every condition's decisions are auditable in one uniform place. *`daemon/daemon.py` writes it for `fixed`, `oracle` and `random`; on the RQ0 gate spec's 19,425 runs both its outputs are byte-identical to the mock daemon's (the integration gate, 2026-11-14).*

## 7. Record and replay — how the LLM stays affordable and reproducible

Running the full experiment matrix live against a model would be slow, expensive, and — worse — non-reproducible, since models answer slightly differently across calls. So the LLM path runs in two modes. In **record** mode, the daemon actually queries the model, once per *distinct* telemetry snapshot, and stores each raw response together with its measured latency in a cache. In **replay** mode, it serves every answer from that cache with no model in the loop — fast, free, and bit-identical every time. The cache key is `(workload_id, snapshot hash, prompt version)`: one recorded pass serves every variant and every rerun, and bumping the prompt version deliberately invalidates the cache, so a prompt change can never silently mix old and new answers in one result.

Plan for two model hosting setups behind one client interface: a hosted API for fast day-to-day prompt iteration, and a locally hosted quantized model for the recorded runs that go into the paper — partly because a deployment story where the machine's process list is shipped to a remote server isn't credible, and partly because a local model on short structured outputs is fast enough to make the latency numbers meaningful.

## 8. Action plan and milestone

**박이안's scope:** telemetry builder → recognizer interface with the trivial recognizers → validator, plus the local LLM inference setup (hosting, client interface, record/replay skeleton) in parallel. Concretely, the first milestone — no LLM and no driver table anywhere in it:

1. Load one C1 workload's `*.workload.json`, extract the visible projection at the parse boundary, and produce its telemetry sequence — snapshot count and contents checkable by hand against the timeline.
2. Run the `fixed`, `random` (seeded), and `oracle` recognizers through the machine as far as it exists — through the validator — and emit complete, valid **recognition logs** for every core file (51) under both telemetry shapes. The projection carries each task's `declared_class` (since 2026-10-09) and its focus intervals (since 2026-10-11); the ground-truth annotations — `pre_committed_miss`, `spoof` and the others of `../recognition-vocabulary.md` §1 — are the grader's, and the validator reads none of them.
3. Rerun everything and diff: outputs bit-identical.

On `daemon@62c71f0d2de0`, the version the RQ0 run used, items 2 and 3 hold on every core file: `fixed`, `oracle` and `random` (seed 1) under both telemetry shapes, 306 runs, each schedule and log byte-identical to the harness's mock daemon's and to its own rerun (2026-11-21; `../../_dev/research/jioh/task-11.5-docs-sweep/daemon-milestone-check.json`).

**인지오's scope, alongside:** the driver table on the ratified vocabulary (`../recognition-vocabulary.md`), whose prior rows are in place (`daemon/driver-table/prior.yaml`). With them, the config mapper + latency stamping closed the loop and the daemon emits **config schedules** — `fixed`/`random`/`oracle` are the exact three conditions of the **RQ0 gate**, the project's first real experiment (is the gap between random and perfect recognition even big enough to measure?). Your milestone plus the simulator's milestone 0 *was* that experiment's machinery: the integration gate passed on `daemon/daemon.py` and the simulator on 2026-11-14, and the RQ0 run ran on them from 2026-11-16 to 2026-11-18 — its verdict fail, final on 2026-11-21, 5 of the 19 judging files meeting the criterion against K = 10 (`../rq0-run-record.md`). The two name-table conditions come next — no model; `shipped_catalogue` needs the shipped catalogue's mapping from its rule types to the vocabulary and each bound name mapped to its process's `argv[0]` basename, `strongest_name_table` its own rule list, both lists yours to build — and the LLM conditions after that, once record/replay keeps them cheap.

While building, expect two standing conversations: the **config schedule format with 경민** (it's the seam between your output and his input — 인지오 owns the contract, but you two are the ones who feel its friction) and the **recognition log format with 인지오** (it's the seam between your output and the grader).

## 9. Open questions, explained properly

These are the real unsettled decisions this guide cannot settle for you. Each entry says what the question actually is, why it matters, and where it stands.

### 9.1 The driver table's contents

Settled in ownership (§5: 인지오 builds it) and in value space (the frozen config schema), but open in content: which situations map to which configurations is effectively the executor's behavior specification, and a badly filled table can make perfect recognition look worthless — if two different situations map to nearly identical settings, reading the difference between them buys nothing measurable. Filling it well, and *verifying* the filled table produces genuinely distinct behavior before running the full matrix, is its own piece of work. Where it stands: the prior table is filled, judged pair by pair (`prior-table-pair-review.md`), and ran the RQ0 gate — fail, final on 2026-11-21, 5 of the 19 judging files meeting the criterion against K = 10. The configuration search after the fail (2026-11-21) found spread the prior table missed on 8 of its 10 files. The calibrated table (`../data-contracts.md` §10), tuned per row on the driver table tuning set and frozen on 2026-11-26, ran the second RQ0 gate under its own gate spec — fail, final on 2026-11-29, 9 of the 19 judging files against K = 10 (`../rq0-run-record.md`). After that run's opening, 13 of the 19 judging files were found to score an application the dataset carries as one merged task; the dataset's model of the foreground is corrected and the gate asked again in Phase 13.

### 9.2 Which latency number goes into the schedule

We record the true per-query latency at record time (that part is settled — it's in the recognition log). The open question is what to *stamp into config schedules on replay*: the raw measured latency of each original query (most realistic, but noisy — two recordings of the same run would produce slightly different schedules), one fixed constant per model (cleanest for the paper's headline claim, which has the shape "semantic scheduling pays off only when a situation persists at least N times the model's round-trip latency"), or draws from the measured distribution (realistic *and* smooth, but reintroduces randomness that must then be seeded). This is a small decision with a direct line to how quotable the RQ4 result is.

### 9.3 Hold time and hysteresis — do we need flap protection?

The problem in plain words: suppose the process set changes three times within a couple of seconds — an app opens, a helper appears, another app launches. The daemon would query three times and might emit three different configurations back-to-back, so the scheduler's settings flip, flip back, and flip again. Every switch is disruptive (tasks get reshuffled, a just-settled policy is thrown away), so a jittery recognizer could genuinely make the system *worse* than no recognition at all. Real systems guard against this with two rules: a **hold time** — "after applying a configuration, keep it for at least N seconds no matter what" — and **hysteresis** — "don't switch away until the new reading has stayed stable for a while," the way a thermostat refuses to toggle the heater over every 0.1° wobble. The open question is whether our experiment needs either rule at all, and it is answered by measurement. First the need is measured with no rule — hold time 0, no hysteresis — after Phase 12's second RQ0 run, on the table and programs that run uses, under `oracle` and `random` only, no LLM: the hold-time plan's no-rule measurement (its step 1). Its material is the flap-stress set — 24 generated files, each a 60 s lead-in on one mode's process set and then eight segments alternating between two modes' sets at one interval, 2, 5, 10 or 30 s — and the C4 files: the distractor grid (272 generated files, two 60 s segments both labelled A, another process set arriving at 60 s and staying), with the three authored C4 files, each an injection at 30 s inside one segment, as existence cases. It reads the harness's `flip_cost` reporting line — per recognizing run `change_count` (the configuration changes applied), `wrong_change_count` (those on a query graded config-incorrect) and `wrong_switch_excess_sum` (the per-switch excess summed over the wrong switches into MLFQ), beside the file's score (`../harness/metrics.md` §8); what a flip costs beyond the per-switch excess is the RQ4 experiment spec's to define on real traces. If the measured cost is below the measurement floor, no rule is adopted and this section records the measurement. If a rule is adopted, its hold time and hysteresis are chosen on the tuning half — the flap-stress set split by seed, the return grid A → B → A (720 generated files) split by pair — frozen in the RQ4 experiment spec (RQ4, the timing question: how long must a situation last before semantic scheduling pays for its own latency?) and reported as a sweep over the values.

The values have precedent. The debounce intervals real systems use fall on three scales. Hardware-state governors act in milliseconds, 0.5–80 ms: Linux's load balancer treats a task that last ran within 0.5 ms as cache-hot (`linux-sched-fair`); the CPU-frequency governors re-evaluate every millisecond or two (`schedutil`'s `rate_limit_us`, 1 ms without a driver latency; `ondemand`'s `sampling_rate`, of the order of 2 ms; `linux-cpufreq`); Android's `interactive` governor stays at a frequency at least 80 ms before ramping down (`android-cpufreq-interactive`). Daemon-level tuning switches act in seconds. Capacity provisioning acts in minutes, 5–15 min: Kubernetes' HorizontalPodAutoscaler stabilizes a scale-down over a 5 min window (`kubernetes-hpa`), Kubernetes' cluster autoscaler removes a node only after it has been unneeded for 10 min (`kubernetes-cluster-autoscaler`), EC2 Auto Scaling, after the group scales, holds back further scaling by its simple scaling policies — which AWS recommends against using — for a default cooldown of 300 s (`ec2-autoscaling-cooldowns`), and RFC 2439's sample route-flap-damping configuration decays a flapping route's penalty with half-lives of 5 min while the route is reachable and 15 min while it is not, and suppresses the route for at most 15 min (`villamizar-rfc98`). The daemon is a daemon-level switch — it observes the process set and changes the scheduler's configuration — so the comparable range is 5–30 s: GameMode's reaper checks every 5 s (`feral-gamemode`), tuned's dynamic tuning updates every 10 s, though it ships disabled (`tuned`, the nearest analogue), and systemd-oomd waits out 30 s of memory pressure before it acts (`systemd-oomd`; reference ids: `../references.md`). The flap-stress set's 5, 10 and 30 s intervals carry those three sources; its 2 s is design.


---

*The binding fine print behind this guide lives in `../data-contracts.md` (all shapes and examples) and, for what the workload files themselves mean, `../simulator/interpretation-contract.md`; this guide restates what the daemon needs, but if a discrepancy ever slips in, those win — and tell 인지오, since a discrepancy is a bug in this guide.*
