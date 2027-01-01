# Survey for 14.12 — `docs/references.md`, the related work on file, and decision 9's records

Made 2027-01-01 on `main` at `be619052`, read-only, nothing fetched. It feeds the work list of the 14.12 spec's decision 21 and bears on its decisions 8, 9 and 16. Line numbers are of the files at that commit.

**Read whole:** `docs/references.md`, `docs/related-work.md`, `docs/harness/metrics.md`, the 14.12 spec, the Phase 14 spec, 14.4's `primary-reads.md`, 14.3's `primary-reads.md`, 9.12's `scope-card.md`, `docs/memos/2026-12-15-cfs-weights-branch.md`, `_dev/research/jioh/decision-model-tests/README.md`.
**Read in part:** 9.12's `search/S1-literature.md` (search log, the LLM-agent and ASA records, "Not found"), `search/A-audit.md` (A4), `search/candidates.md` ("Not found"), its `changelog.md` by headings; 14.3's `os-literature.md` (most of it; B1–B5, B7, B8, A6, A7 by heading), `vendor-docs.md` and `hci-literature.md` (headings, indexes, "not found"); 14.4's `shipped-rules.md` (A4 in part, B, E, F); `docs/research-proposal.md` by a term search; `docs/rq0-run-record.md` (the two outcomes, the headings, the corrections by search).

**How citations were counted.** A script looked up each of the 239 entries' ids in the tracked files of `docs/`, `dataset/`, `daemon/`, `harness/`, `simulator/`, `.github/` and the root `README.md`. Four large files under `dataset/` (over 1.5 MB) were skipped. An id that is also a program's name (`gcc`, `gimp`, `firefox`, `thunderbird`, `dash`, `mpv`, `borg`, `dkms`) can be counted where only the program is meant; where that changes an answer it is said.

Paths shortened below: **9.12/** is `_dev/research/jioh/task-9.12-related-work-prose/`, **14.3/** is `_dev/research/jioh/task-14.3-ground-truth-criteria/`, **14.4/** is `_dev/research/jioh/task-14.4-the-combined-rule/`. The copies under each task's `sources/` are ignored by git (`.gitignore:21`): they are on this machine only.

---

## Part A — `docs/references.md`

239 entry headings, 238 different ids: **`baloo` is two entries**, line 825 (5.115.0, added 2026-12-19 by 14.4, `94b0bf6e`) and line 875 (commit `cfa50f5b`, KF 6.31.0, added 2026-10-17 by 9.15, `6f508a59`). `docs/daemon/combined-rule.md:109` cites the first's facts; `docs/research-proposal.md:158` was written on the second. The rule (line 8) gives an id to one citable artifact.

### A1. Entries whose stated use names the earlier direction

"New-direction citations" are those in `docs/harness/metrics.md`, `docs/daemon/combined-rule.md`, `docs/daemon/llm-conditions.md`, `docs/workload/ground-truth-criteria.md`, `docs/data-contracts.md` §4, §5, §7–§9 and §11, the memos from 2026-12-19, and the data and code under `dataset/`, `daemon/` and `harness/tools/`.

**a. The Layer-1 grader and the sixteen-mode axis**

| Line | Id | Cited there for | New-direction citations |
|---|---|---|---|
| 104 | `brodersen-icpr10` | the Layer-1 attribute headline, balanced accuracy; "never cite it for the sixteen-mode axis" | none, and no other file |
| 109 | `chicco-bmcg20` | the coefficient the grader reports beside it | none, and no other file |
| 114 | `field-jrssb07` | resampling workload files for a Layer-1 interval | none, and no other file |
| 119 | `dietterich-neco98` | Layer-1 condition comparisons paired on one test set | none, and no other file |

**b. `T_interaction`, the constant removed in 14.11**

| Line | Id | Cited there for | New-direction citations |
|---|---|---|---|
| 1209 | `miller-fjcc68` | the grounding of `T_interaction` = 0.1 s | none (`docs/research-proposal.md:111`, `docs/harness/harness-and-records-guide.md:1194`) |
| 1214 | `nielsen-ue93` | a restatement of Miller beside `T_interaction` | none, and no other file |
| 1219 | `shneiderman-csur84` | the range beside the threshold; the proposal's sentence on variability | none (`docs/research-proposal.md:694`) |
| 1224 | `deber-chi15` | the measured cross-check of `T_interaction` | none (the same two files as Miller) |

**c. The RQ0 gate spec, its boot-default sweep, its guards**

| Line | Id | Cited there for | New-direction citations |
|---|---|---|---|
| 397 | `linux-sched-fair` | one point of the RQ0 gate spec's boot-default sweep; a debounce precedent of the daemon guide's §9.3. The same line also carries the new uses: the `idle` policy's preemption and `base_slice_us` 700 | `docs/data-contracts.md` §7 (lines 440, 442, 471) |
| 412 | `linux-sched-ext` | one point of the same sweep; the `starvation_floor` guard's 30 s (`harness/guards/guard-spec.yaml`, gone) | none; only `docs/recognition-vocabulary.md` |
| 482 | `illumos-ts` | one point of the same sweep; formerly bounded the boot default | none; only `docs/recognition-vocabulary.md` |
| 487 | `minix3-sched` | the boot-default memo's correction note | none, and no other file |
| 1178 | `arpacidusseau-uw00` | the boot-default memo's §3 | none, and no other file |
| 266 | `scx` | among its uses, three watchdog timeouts "beside the `starvation_floor` guard's 30 s"; line 267, the "deployment path for this project's policies" | none (`docs/related-work.md`, `docs/research-proposal.md:243`, `docs/workload/grounding-sources.md:30`, `docs/workload/source-vetting.md:166`) |
| 391 | `schedext-docs` | among its uses, the path by which "a policy could run on a real kernel", and that no algorithm of this project has a sched_ext implementation | none (`docs/related-work.md:8`, `docs/research-proposal.md:152`) |

**d. The vocabulary, the driver table, the scheduling-algorithm configuration**

| Line | Id | Cited there for | New-direction citations |
|---|---|---|---|
| 129 | `kalibera-ismm13` | last third of the line: the driver table tuning set's five files per cell (`dataset/tuning-set.yaml`, gone). The rest is the campaigns' stability rule | `dataset/sources.yaml:391` (whose comment still says the tuning set), `dataset/tools/meas/stability.py:49`, `…/build/pool.py:88`, `…/campaign/pool.py` |
| 402 | `linux-sched-bwc` | the ceiling half of `batch_bandwidth_cap`, recognition-vocabulary §2 | none (`simulator/steps/README.md:126`) |
| 407 | `linux-cgroup-v2` | the work-conserving half of the same | none (the same file) |
| 417 | `linux-sched-core` | first half: a reading of an MLFQ slice "proposed to the three owners". Second half is new: the weight table | `docs/data-contracts.md` §7 (458, 471) |
| 1173 | `ostep` | chapter 8 as the single source of the boot default's four MLFQ values, recognition-vocabulary §2; chapter 7 for the proposal's §1.1 | none. `docs/data-contracts.md:611`, `:617` are in §10, the driver table |
| 1188 | `waldspurger-osdi94` | the LOTTERY algorithm; names no batch-class ticket ratio, recognition-vocabulary §2, `batch_share`; the proposal's §4.5 | none (`docs/research-proposal.md:421`, `:428`, `:822`; the simulator) |
| 1194 | `liu-jacm73` | the prior driver table's EDF rows (`daemon/driver-table/prior.yaml`, gone); the vocabulary's same-granularity rule | `dataset/archetypes.yaml:1244`, `:1274`, `:1304` and `dataset/tools/meas/campaign/fold_in.py:750` (the implicit deadline of a periodic task) |
| 94 | `banga-osdi99` | rule B1's counter reset, the behavioural batch class | none (`simulator/src/sim.cpp:34`, `simulator/src/notes.md:110`) |

**e. Conditions that no longer exist**

| Line | Id | Cited there for | New-direction citations |
|---|---|---|---|
| 284 | `ananicy-rules` | the design point of "the two whitelist conditions", `shipped_catalogue` and `strongest_name_table`; 289, the proposal's Family 3; 290, the enumeration-cost argument | `daemon/Makefile:15`, `daemon/tools/conditions/catalogue.py:4`. `docs/daemon/combined-rule.md` and `docs/daemon/llm-conditions.md` cite `ananicy`, not this id |
| 320 | `gamemode-docs` | that it is *not* the design point those two conditions reproduce | none (`docs/related-work.md`, `docs/research-proposal.md:34`, `:149`, two workload documents) |

**f. Hold time and hysteresis: the flap-stress set, the daemon guide's §9.3**

| Line | Id | New-direction citations |
|---|---|---|
| 752 | `feral-gamemode` | `dataset/sources.yaml:359` only, whose comment names the flap-stress set |
| 757 | `tuned` | `dataset/sources.yaml:369`, the same |
| 762 | `systemd-oomd` | `dataset/sources.yaml:379`, the same |
| 204, 792, 797, 832, 837, 842 | `villamizar-rfc98`, `linux-cpufreq`, `android-cpufreq-interactive`, `kubernetes-hpa`, `kubernetes-cluster-autoscaler`, `ec2-autoscaling-cooldowns` | none. **`docs/daemon/daemon-guide.md:192` is the only file that cites them, and decision 13 removes it** |

**g. The familiarity ladder and the generated grids** (`dataset/grids.yaml`, gone)

- The ladder is one use among several, in one clause of the line: 552 `kdenlive`, 562 `deja-dup`, 567 `duplicity`, 732 `chromium`. The first two are cited by `docs/daemon/combined-rule.md:108`, `:110`, `docs/workload/ground-truth-criteria.md:76` and `dataset/lists.yaml`; `duplicity` by `docs/daemon/llm-conditions.md:134`; `chromium` by `dataset/tools/meas/thread_fold_in.py:12`.
- The ladder is the only use: 987 `gnupg`, 992 `coreutils`, 997 `dash`, 1002 `steam-runtime-tools`, 1007 `steamrt`, 1012 `firefox`, 1017 `thunderbird`, 1022 `libreoffice`, 1027 `gimp`, 1032 `gcc`, 1037 `binutils`, 1042 `linux-kbuild`. No new-direction document cites one; `dash`, `firefox`, `thunderbird`, `gimp` and `gcc` occur there as program names.
- 477 `linux-sched-h`: `comm_limit` in `dataset/grids.yaml` and the `c5-t4` names. Cited by `dataset/sources.yaml:353` and the changelog of `docs/data-contracts.md` (746, 747).

**h. The recognizer, and what is said to set this project apart from other work**

| Line | Id | The words | New-direction citations |
|---|---|---|---|
| 1085 | `meas-local` | "the runner campaign's recognizer request" | none (`docs/research-proposal.md:267`, `:734`) |
| 1080 | `meas-ci` | among the campaigns named, "a structured answer's latency", a recognizer request; the gate named at 1081 is the machine gate, not an RQ0 gate | many, in `dataset/`; `docs/data-contracts.md` §4, §7 |
| 1123 | `asa-arxiv25` | "our difference is the identity/world-knowledge channel"; the dated statement that no prior work measures an LLM "recognizing a desktop situation from process identity against ground-truth labels" | none |
| 1128 | `akts-arxiv26` | one of "the three nearest" measurements of recognition | none |
| 1133 | `schedcp-mlsys25` | "our differences: signal-not-policy contract, desktop setting, recognition measured directly" | none |
| 1138, 1143, 1148 | `tuxbot-arxiv26`, `lumos-mlsys25`, `vulcan-arxiv25` | each ends "It measures no recognition" | none |
| 1118 | `park-neurips19` | "the citation for why this project does not take a learning-based approach" — not tied to the vocabulary | none |

`RQ5` at line 1134 is SchedCP's own question, not this project's.

**i. Not the recognizer, but dataset material that has left**

| Line | Id | Names |
|---|---|---|
| 34 | `cpsmark-tbench23` | the order of `c3-workday` |
| 44 | `gonzalez-chi04` | `dataset/timelines/coreset/c6-dual.timeline.yaml` (gone) |
| 300 | `sysmark30` | `c3-creation` |
| 376 | `steam-for-linux-8821` | `dataset/timelines/coreset/c2-p2a.timeline.yaml` (gone), `initiated: user` |
| 381 | `steamos-refresh` | `game-task-chain.frame_period`; the archetype is no longer in `dataset/archetypes.yaml` |
| 1049 | `lavd-ossna24` | `game-task-chain` and the gaming timelines |
| 69, 74 | `swell-icmi14`, `behacom-dib20` | a candidate for the naturalistic generator, which decision 19 keeps in the Backlog. `swell-icmi14` is also cited for two values of `dataset/shapes.yaml` |

**Repository paths the entries name that are not there:** `daemon/driver-table/prior.yaml` (1194); `dataset/grids.yaml` (477, 552, 562, 567, 732, 752, 757, 762, and the twelve of **g**); `dataset/tuning-set.yaml` (129); `dataset/timelines/coreset/c2-p2a.timeline.yaml` (376) and `c6-dual.timeline.yaml` (44); `harness/guards/guard-spec.yaml` (412).

**Documents decisions 10 and 13 remove that entries name:** `docs/recognition-vocabulary.md` at 402, 407, 1173, 1188, 1194; the daemon guide's §9.3 at 204, 397, 792, 797, 832, 837, 842.

### A2. Sections of the measures document as it was before 14.11

`docs/harness/metrics.md` before 14.11 is at the tag `harness-before-14.11`. Its §8 was "Aggregates" and its §10 "Constants". Today §8 is "The reading", §10 "The report", §11 "What fixing means", §12 "What the measures rest on in the trace", and no §6.1–§6.14 exists (§6 is "The runs of a file").

| Where | Says | The document now |
|---|---|---|
| `docs/references.md` 104, 109, 114, 119 | §8, the grader's headline, coefficient, interval, pairing | §8 is the reading; none of the four is in the document |
| `docs/references.md` 1209, 1219, 1224 | §10, `T_interaction` | §10 is the report; §4.6 says no such time is set; the name is left only in the changelog, line 266 |
| `docs/references.md` 1214 | `T_interaction`, no section number | the same |
| `docs/research-proposal.md` 709 | §8, the evaluator's `flip_cost` reporting line | no such line; §8 is the reading. **The only section reference in the proposal** |

Passages of the proposal that rest on the earlier measures without naming a section: 111 (the 100 ms of Miller and Deber), 565–583 (Layer 1 and Layer 2), 694 (percentiles), 698–703 (§6.2, Recognition), 705–712 (§6.3, System health: configuration age, provenance, the `provenance_share` guard).

`docs/references.md` names sections of other documents that decisions 12, 15 and 16 have rewritten: the proposal's §1.1 (1173) and §4.5 (1188) and its glossary (737, 742, 1188); the simulator guide's §4 (246, 727, 732) and §5 (1173); guidebook volume 2's chapters (241, 245, 1103, 1134).

The same outdated section numbers are in files outside this survey's two: `docs/simulator/simulator-guide.md` 117, 255, 288, 303 (§11) and 295 (§6.13); `docs/daemon/daemon-guide.md` 190 (§8); `docs/harness/harness-and-records-guide.md` 1351; `dataset/README.md` 174 (§11); `dataset/tools/wlc/threads.py` 27, 33, 574 (§6.12, §6.13, §6.2); the changelog of `docs/data-contracts.md` 727–757.

### A3. Entries cited by no file outside this document, the guidebook and the earlier direction's documents

36 by id, in the files named under "How citations were counted".

- **Cited by no file at all (24):** `killourhy-dsn09` 62, `mesnier-fast07` 87, `brodersen-icpr10` 102, `chicco-bmcg20` 107, `field-jrssb07` 112, `dietterich-neco98` 117, `miller-arxiv24` 192, `dinneen-asist21` 207, `schbench` 249, `hackbench` 254, `stress-ng` 259, `minix3-sched` 485, `ubuntu-desktop-bootstrap` 500, `dci-dcss` 540, `linux-sched-ttwu` 580, `gnupg` 985, `coreutils` 990, `steam-runtime-tools` 1000, `steamrt` 1005, `libreoffice` 1020, `binutils` 1035, `linux-kbuild` 1040, `arpacidusseau-uw00` 1176, `nielsen-ue93` 1212.
- **Cited by no file, but named by another route (2):** `sysstat-debian` 694 (a comment, `dataset/tools/meas/session/causes.py:75`); `ghost-userspace` 1101 (its entry says guidebook volume 2 quotes it, by repository and not by id).
- **Cited only by the guidebook or an earlier document (10):** `linux-sched-ext` 410 and `illumos-ts` 480 (`docs/recognition-vocabulary.md`); `gh-hosted-runners` 460 and `gh-actions-limits` 465 (`docs/guidebook/dataset/`); `vscode-extension-host` 955, `vscode-process-sandbox` 960, `vscode-language-server-guide` 965, `tsserver` 970, `gimp-manual-preferences` 975, `gimp-manual-plugins` 980 (`docs/rq0-run-record.md`).

Notes on the first list:

- `schbench`, `hackbench` and `stress-ng` are named as tools, without the id, in `docs/workload/grounding-sources.md:28`, `:29`, `:31` and `docs/workload/source-vetting.md`.
- `dash`, `firefox`, `thunderbird`, `gimp` and `gcc` belong with it in substance: outside this document they occur as program names only.
- `dinneen-asist21` is pointed to by the entry `fm-results-tables`, which is cited.
- `miller-arxiv24` is new (14.11). The 14.11 spec's decision 12 rests on it; `docs/harness/metrics.md` does not cite it.
- Many entries' stated users are records under `_dev/research/`, which were not searched.

**Entries that join the list if a document named in the spec goes or is rewritten without them:** the six of A1 **f** (only the daemon guide); 35 cited by `docs/research-proposal.md` alone — `apple-energy-guide`, `xnu-sched`, `win-sched-priorities`, `linux-sched-deadline`, `man-sched-setattr`, `ubuntu-hwe-config`, `debian-sid-indexes`, `debian-code-search`, `plocate-ubuntu`, `plocate-debian`, `findutils-debian`, `locate-ubuntu`, `clamav`, `restic`, `obs-studio`, `obs-kb-encoding`, `cargo-book`, `pipewire-conf`, `jackd-man`, `ardour-manual`, `steamdeck-store`, `llamacpp`, `vllm-docs`, `ollama-docs`, `localscore`, `artificialanalysis`, `meas-local`, `shneiderman-csur84`, `li-expcs07`, `becker-arxiv18`, `tam-emnlp24`, `sprague-iclr25`, `cooper-arxiv26`, `wowah-mmsys11`, `chambers-imc05`; 11 by `docs/related-work.md` alone — `decima-sigcomm19`, `firm-osdi20`, `park-neurips19`, `asa-arxiv25`, `schedcp-mlsys25`, `tuxbot-arxiv26`, `lumos-mlsys25`, `vulcan-arxiv25`, `kgent-ebpf24`, `tuneagent-kdd26`, `jadhav-arxiv25`.

### A4. `cameron-jhr15` and `cameron-jbes11`

| | `cameron-jhr15` (177–180) | `cameron-jbes11` (182–185) |
|---|---|---|
| Copy read | the authors' manuscript, February 2015 | Working Paper 09-9 (2009-05-01), and the version of 2009-05-15 |
| The article | "the published article not opened" | "the published article not opened" |
| Coordinates | confirmed at Crossref | confirmed at Crossref |
| What the entry holds open | "re-pin to the published page before submission"; page numbers are the manuscript's | "No figure is cited to the 2011 article before the article is read"; the 12.6 % is cited to the working paper, as the later version leaves that simulation out |
| Cited by | `docs/harness/metrics.md:232` alone | `docs/harness/metrics.md:232` alone, as "its working paper of 2009" |

What 14.11 handed on:

- `_dev/TODO.md:47`, under 14.12: "`cameron-jhr15` re-pinned to the published page and `cameron-jbes11` read in the article before submission".
- The 14.11 spec does not list it among its own hand-ons to 14.12 (line 193). It records the state at line 102 (the correction of decision 11) and line 205 ("`cameron-jbes11` is read in two versions of 2009 and not in the article").
- Records: `_dev/research/jioh/task-14.11-the-harness/search/statistics.md:140–158`; `_dev/research/jioh/task-14.11-the-harness/primary-reads.tsv:26–32` and following.
- No record of either being done since was found. Both are due "before submission".

### A5. Entries marked unverified or to be checked

The legend (line 26) has `verified`, `to-pin` and `provisional`. **No entry's status is `provisional`, and none is `to-pin` as a whole.**

| Line | Id | What is open |
|---|---|---|
| 1215 | `nielsen-ue93` | "book pages to-pin"; only the author's web excerpt read |
| 180, 185 | the two Cameron entries | A4 above |
| 1144 | `lumos-mlsys25` | the copy read is a draft; "pin the published one before submission" |
| 1149 | `vulcan-arxiv25` | the printed DOI did not resolve on 2026-10-09; it enters the cite line once it does |
| 1124 | `asa-arxiv25` | "Still v1, still no venue — re-check before submission". **Out of date: see B3** |
| 1134 | `schedcp-mlsys25` | the successor check, "Re-check before every submission" |
| 291 | `ananicy-rules` | "Re-count and re-pin the commit at submission" |
| 301, 306 | `sysmark30`, `sysmark25` | a retrieval caveat to resolve before submission (bapco.com refused the request) |
| 120 | `dietterich-neco98` | the preprint read; re-pin if a page locator is needed |
| 1174 | `ostep` | "Pin Version 1.10 at submission" |
| 155, 160, 170, 175 | `snavely-asplos00`, `mutlu-micro07`, `hoefler-sc15`, `franz-arxiv07` | the authors' copies read, the publishers' not opened; `franz-arxiv07`: Fieller's own paper not opened |
| 210, 235, 1245 | `dinneen-asist21`, `lafreniere-uwtr09`, `sprague-iclr25` | the published version not read |
| 242, 247, 268, 275 | `interbench`, `rt-app`, `scx`, `ananicy` | `verified-in-vetting`, a status the legend does not define; each pinned or re-read since |
| 1082, 1087, 1092 | `meas-ci`, `meas-local`, `meas-pending` | "in use", "sentinel": not sources read |

---

## Part B — the related work on file

### B1. `docs/related-work.md`, line by line

Status `draft`, updated 2026-11-21. Its frame (line 4) is two axes: what recognition reads, behaviour or meaning, and what it produces, a generated policy or a selected signal.

| Lines | Line of work | What it places | Against which claim |
|---|---|---|---|
| 6–12 | mechanisms: ghOSt, sched_ext, the scx schedulers and who runs them | the actuator | "our recognition layer produces the situational signal"; how the machine knows which policy fits |
| 14–20 | inference inside the scheduler: MLFQ, CFS, EEVDF, scx_lavd; beside them declared classes, window-state boosts, a name table | behaviour as the channel | behaviour cannot show intent. Line 18 rests on the pair `c2-p1a`/`c2-p1b` and RQ0, both gone |
| 22–28 | learned schedulers: Decima, FIRM, Park; ASA | learned from observed state; ASA the nearest in shape | the channel is the difference: names and world knowledge against metrics. Line 26 names Family 5 |
| 30–36 | LLM agents: Kgent, SchedCP, Vulcan, TuneAgent, Jadhav et al., TuxBot, LumOS, AKTS | line 34, three differences: a signal in place of a policy; a desktop in place of a workload; recognition measured by itself | a fixed vocabulary read "from process identity alone", graded against labels; the baseline `strongest_name_table`; Layer 1 |
| 38–44 | shipped name tables: ananicy-cpp with the CachyOS catalogue; Game Mode as another category | the "true baseline", in two conditions | the LLM generalises the table: "same inputs (names)". system76-scheduler, uresourced and the combined rule are not in the document |
| 46–50 | the positioning, with the dated priority statement (searched through 2026-10-08) | the cell that reads identity and produces a signal | the recognition claim |
| 54–82 | the table of keys to ids | — | 82's row "declared and window-system signals" is the last |

Against the new claim: every comparison in lines 10, 18, 26, 34, 42 and 48 is made for a signal, a vocabulary or a table of configurations. Nothing in the document speaks of a nice value set per process by a model, of command lines or the process tree as input, of the whole-app focus rule, or of a rule that reads how a process was started.

### B2. The LLM-agent line 9.12 gathered

Search topic T5; the lines of work were settled by the decisions of 9.12's `changelog.md`: the mechanisms D7, D8, D17; behaviour D10, D18, D80; learned schedulers D19, D20, D81; ASA and the priority statement D12, D21; the LLM line D22 (Kgent), D23 (SchedCP), D24 (TuneAgent, Jadhav), D42, D72 and D111 (TuxBot, Vulcan, LumOS), D82 (who keeps the LLM out of the per-decision path), D116 (ASA and AKTS placed as reading behaviour and producing a signal).

All records are in `9.12/search/`; the copies are in `9.12/sources/<record>/`.

| Id | What it is | What was read | Record |
|---|---|---|---|
| `kgent-ebpf24` | an LLM writes eBPF programs from an English prompt (workshop paper, 2024) | the paper, open-access copy | S1-33, earlier S1-13; A4-07 |
| `schedcp-mlsys25` | agents analyse a workload, then configure, choose or write sched_ext schedulers (workshop paper, 2025) | v1 to v4 in full | S1-12 (line 264), S1-34; A4-01 |
| `vulcan-arxiv25` | an offline LLM search writes small policy functions (EuroSys 2027, by the authors' comment) | v3 in full, v1 searched | S1-18; A2-15, A4-03 |
| `tuneagent-kdd26` | an LLM tuned by reinforcement learning chooses the kernel's build configuration | v1, v2 in full | S1-14, S1-35; A4-06 |
| `tuxbot-arxiv26` | an LLM tunes up to 41 Linux parameters of a live host | v2 in full | S1-17; A2-16, A4-02 |
| `lumos-mlsys25` | an LLM loop tunes two CFS parameters for one server workload | the full paper, a draft copy | S1-20; A2-17 |
| `akts-arxiv26` | a slow agent is to switch among verified kernel policies; small models route telemetry at chance | v1, v2 in full | S1-19, S1-32; A4-04 |
| `jadhav-arxiv25` | an LLM orders a supercomputer's job queue | v2 in full | S1-15, S1-35; A4-05 |
| no id | Sharma & Kunkel, arXiv:2511.11612: 21 LLMs map tasks to nodes from one text description | v1 | S1-16; not entered |

Beside it, the learned line: `asa-arxiv25` S1-11 (v1 in full), `decima-sigcomm19` S1-06, `firm-osdi20` S1-07, `park-neurips19` S1-08, all with A4-08.

Groups as `docs/related-work.md` has them: synthesis (Kgent, SchedCP, Vulcan); tuning (TuneAgent, TuxBot, LumOS); the LLM as the scheduler (Jadhav et al.); recognise and switch (ASA, AKTS).

### B3. The shipped rules 14.3 and 14.4 read

**14.4**: `14.4/search/shipped-rules.md` (the search, 124 quotations checked) and `14.4/search/primary-reads.md` (the second reading, 102 checks). Its summary table is `shipped-rules.md` §E, line 569.

| Source, id | What was read | Name or command line | Focus | How it was started |
|---|---|---|---|---|
| system76-scheduler 2.0.2, `system76-scheduler` | its configuration whole, its source in part; two Pop!_OS releases booted | yes: the executable's name or path, not the arguments. `make`, `gcc`, `cargo`, `rustc`, `tar` and `7z` to nice 19 and `SCHED_IDLE`, whoever started them | yes: the focused process and its descendants nice 0, the other unassigned ones nice 6. Seen on 22.04, not on 24.04 | yes: by parent, ancestor and cgroup. No shipped entry raises a process started from a terminal |
| uresourced 0.5.6, `uresourced` | three files at the tag; Fedora 44 booted | no | yes: CPU weight 300 against 100. **Not a nice value** | no; the unit must be an application's |
| upstream Ananicy, `ananicy` | `ananicy.py` in part | yes: a name, narrowed by whole arguments (`cmdlines`); 2 of 861 shipped lines use it | no | no |
| ananicy-cpp 1.2.0, `ananicy`; its catalogue, `ananicy-rules` | read by 9.12 and 14.10 (`_dev/research/jioh/task-14.10-the-daemon/primary-reads.tsv`) | yes: the first argument's basename only | no | no |
| KDE Plasma 6.8.4, no id | four repositories searched | no | **none found** | its own services placed in slices |
| Microsoft "Quality of Service", `win-qos` | the page | no | yes: a window's owner and its descendants | no |
| bash(1) `man-bash`; Baloo `baloo` | passages | supports for two clauses, not rules | — | — |

**14.3**, four files in `14.3/search/`:

- `primary-reads.md` — entered in `docs/references.md`: `systemd-special`, `systemd-desktop-environments`, `systemd-timer`, `apple-qos-h`, `apple-qos` (re-read), `android-jobinfo-builder`, `packagekit`, `gnome-software`, `deja-dup` (supplemented). What bears on the new claim: shipped systems divide work by who asked for it and declare it — systemd's slices, Apple's classes, Android's `setUserInitiated`, PackageKit's `background` hint. None infers it.
- `vendor-docs.md` — 61 records of vendor and project sources with the fact each divides by; the index is §G, line 1457. Most are not in `docs/references.md`.
- `os-literature.md` — 26 documents fetched, one of them (a thesis) not opened, **none in `docs/references.md` except ASA and SchedCP**. The ones near the claim are in B4.
- `hci-literature.md` — how long users wait for an operation. Nothing on scheduling.

**ASA has a second version.** `14.3/search/os-literature.md:691` fetched arXiv:2511.11628**v2**, dated 2026-10-22, titled "Beyond the Monolithic Scheduler: Lightweight Adaptive Policy Switcher for Process Scheduling Optimization", with the page header of *IEEE Transactions on Computer-Aided Design of Integrated Circuits and Systems*. It was searched by keyword, not read. `docs/references.md:1122–1124` and `docs/related-work.md:67` still say v1, the old title and no venue. No other tracked document names v2.

### B4. The sources nearest the new claim

**No source on file has a language model set nice values or priorities of processes.** Nor does any have one read a desktop's process tree and command lines to decide who is waited for. The nearest with a model:

| Source | What it is on file as doing | Why it is not the same |
|---|---|---|
| `schedcp-mlsys25` | its Observation Agent starts "with high-level summaries from process name and commands then requesting deeper profiling" (v4, p. 4; S1-12, line 294), and the result is a scheduler chosen or written | the output is a scheduler for one given workload, not a value per process. It reads names and commands, which `docs/related-work.md` does not say |
| `akts-arxiv26` | Qwen2.5 at 0.5B to 3B, given telemetry, "all emit a constant one … (20/40 correct, i.e. chance)" (§4.2; S1-32) | reads load, chooses one of two policies, on a server |
| `tuxbot-arxiv26` | tunes values "e.g., the CPU scheduler time slice" on a live host (p. 1; S1-17) | system-wide parameters of servers |
| `lumos-mlsys25` | tunes CFS's `latency_ns` and `min_granularity_ns` (A2-17) | the same |
| `jadhav-arxiv25` | the LLM makes the job-queue decisions itself | a supercomputer's batch queue |

A learned policy:

| Source | What it is on file as doing |
|---|---|
| **SmartOS** (Goodarzy et al., APSys 2021), **not in `docs/references.md`**; `os-literature.md` C1, line 647, read in part | an OS that "automatically learns what tasks the user deems to be most important at that time and seamlessly adjusts allocation of CPU, memory, I/O, and network bandwidth" (abstract). It is given resource use, foreground or background, and whether an application is video or audio; its user feedback is a script. **The nearest learned policy on file** |
| `asa-arxiv25` | a classifier over system metrics, the focused process's CPU and memory among them, switches whole schedulers; "no process identity anywhere in the feature set" |
| `decima-sigcomm19`, `firm-osdi20` | cluster stages; limits of microservices. Neither sets a desktop's priorities |

A rule or a mechanism for a desktop's processes:

| Source | What it is on file as doing | In `docs/references.md` |
|---|---|---|
| `system76-scheduler` | sets nice values by name, by start and by focus: the nearest shipped rule | yes |
| `ananicy` with `ananicy-rules` | sets a nice value by name | yes |
| `uresourced`, `win-priority-boosts` | raise the focused application | yes |
| Evans et al., USENIX Summer 1993 (A5, line 231) | raises the processes of the focused window and, through the terminal, its foreground job: `make` in the background is lowered, "or leave them in the foreground and maintain their high priority" | no |
| Etsion et al., 2004 and 2006 (A1, A2, lines 13, 61) | raise the processes that receive input or change what is seen | no |
| RSIO, Zheng & Nieh, 2010 (A3, line 118) | raises a process while it handles a user's interaction; says of the focus that it "may also unintentionally raise the priority of non-interactive applications" | no |
| Redline, Yang et al., OSDI 2008 (A4, line 193) | a hand-written specification per executable: "a single work day to manually generate a set of specifications for about 100 applications" | no |

Where the file holds nothing: a language model setting a nice value, a weight or a priority of a process, outside this project's own tests; a language model that reads a process tree or the focus; a learned policy that reads command lines; a labelled set of processes a user waits for and ones that can be put off; a successor to SchedCP by its authors.

This project's own tests are on file and are not prior work: `_dev/research/jioh/llm-priority-tests/`, `llm-priority-speed/`, `decision-model-tests/`, and the branch memo of 2026-12-15 (Part C).

### B5. What the earlier searches looked for and did not find

- **9.12, to 2026-10-09** (`9.12/search/S1-literature.md:540`, `9.12/search/candidates.md:84`): an LLM's accuracy at recognising workloads from a process list; a successor to SchedCP by its authors; a paper by LAVD's authors describing it; any document on how Windows recognises a game; a survey of how often applications declare a class beyond the Debian count.
- **9.12's literature queries** (the log of `S1-literature.md`, lines 13–72) ask about recognition, tuning, `sched_ext`, "process list", "process names" and "kernel scheduler". **None of them has "nice", "priority" or "renice".** Its statement of priority is about recognition alone and does not cover the new claim.
- **14.3, 2026-12-19** (`os-literature.md:726`): two searches for LLM-driven scheduling or priority with labels of user importance, "No paper was found"; one for supervised learning that separates interactive from background processes from labels, none found.
- **14.3**, `vendor-docs.md:1475`: no GNOME or KDE document on raising the focused application. `hci-literature.md:310`: no study of how long a user watches an export or an install before leaving it.
- **14.4, 2026-12-19** (`shipped-rules.md` B1, F): no focus mechanism in KDE's four repositories. Not searched: GNOME beyond mutter, Xfce, Cinnamon, MATE, Budgie, Hyprland, sway.

Titles seen and not followed, for the narrow search of decision 16:

| Title | Where |
|---|---|
| "SchedAgent: Dynamic CPU Scheduler Selection via Reward-Driven Behavioral Cloning" (2026) | `S1-literature.md:543` |
| "Rethinking Provenance Completeness with a Learning-Based Linux Scheduler", arXiv:2510.08479 | the same |
| KernelOracle, arXiv:2505.15213 (an LSTM) | `S1-literature.md:50` |
| BYOS, arXiv:2503.09663 (kernel configuration) | `S1-literature.md:47` |
| "AgentOS", arXiv:2603.08938; "Semantic Scheduling for LLM Inference", arXiv:2506.12204 | `os-literature.md:728` |
| the survey arXiv:2407.14567 (fetched, searched by keyword only) | `os-literature.md` C2 |

---

## Part C — decision 9's records

| Item | Where the record is today | The result as it states it |
|---|---|---|
| The first RQ0 verdict | `docs/rq0-run-record.md` "The outcome" (line 7), corrected at "2026-11-21 — the re-measurement" (158; the final line is 192). Memo: `docs/memos/2026-11-18-rq0-run-result.md`. Report: `harness/experiments/rq0-gate/` at the tag `harness-before-14.11`, not on `main`. Run: `_dev/research/jioh/task-10.5-the-rq0-run/` | as run, "fail, provisional", 6 of 19 judging files against K = 10; then "final in place of provisional: fail — 5 of 19 judging files meet g, against K = 10" |
| The second RQ0 verdict | `docs/rq0-run-record.md` "2026-11-29 — the second RQ0 gate run", "The outcome" (266; the verdict is 268). Memo: `docs/memos/2026-11-29-the-second-rq0-gate-result.md`. Report: `harness/experiments/rq0-second-gate/` at the same tag. Run: `_dev/research/jioh/task-12.7-the-second-rq0-gate-run/` | "fail, final. At the primary, 9 of the 19 judging files met the criterion … against K = 10" |
| The check of 2026-12-15 on `exp/cfs-weights`, 44 core files | `docs/memos/2026-12-15-cfs-weights-branch.md`, "The standalone performance check" and its "All 44 files". Data and script on `main`: `bench/results/2026-12-15/core-44/summary.md` and `core-44/runs.csv`, `bench/results/2026-12-15/llm-responses.jsonl`, `bench/perf_eval.py`. The branch (`4cb908bb`) is merged into `main` | files whose foreground delay improved against `fixed`: the LLM (Haiku 5.5) 24 better, 2 worse; `focus` 22 and 3; `random` 14 and 13 |
| The decision-model tests of 2026-12-17 | `_dev/research/jioh/decision-model-tests/README.md`, "Summary" and "Result" | "The open decision models tested did not solve the task"; of nine situations Typical 0, Laya 0 or 1, Claude Opus 5.5 and Sonnet 5.5 8, Haiku 5.5 6 |
| The two rounds on nine situations, 2026-12-29 | `docs/daemon/llm-conditions.md` §8, "The two rounds" (93) and "How the second wording was taken" (112). Answers: `_dev/research/jioh/task-14.10-the-daemon/wording/` | both conditions, first → second of 36: Haiku 5.5 24 → 24, Sonnet 5.6 32 → 34, Opus 5.6 31 → 31; the second wording taken |
| The three rule conditions on 54 files | **No record in the repository.** Only the 14.12 spec states it: line 9 ("The scripts and schedules are outside the repository") and decision 4, line 52 | as the spec has it: the combined rule puts no job entry on the side against its label; the CachyOS catalogue goes against it on a typed `7z` archive and a module build a timer starts; the whole-app focus rule lowers no job that can be put off |

To weigh when the section is written:

- **Three earlier tests are not in decision 9's list, and each was seen before the measures, the rules and the claim were fixed.** Two compare the LLM with rules the claim is against.
  - `_dev/research/jioh/llm-priority-speed/README.md`, 2026-12-17, real Linux on one CPU, three situations. The share of the harm removed: in situation A the LLM 75 %, the whole-app focus rule -11 %, the CachyOS catalogue 0 %; in C 78 %, -1 % and 56 %, a rule on how a job was started 101 %; in B no verdict.
  - `_dev/research/jioh/llm-priority-tests/README.md`, 2026-12-16. On nine process trees Opus 5.5 got 8 right in all five tries, Sonnet 5.5 6, Haiku 5.5 4, two simple rules 4 each. Its nine situations are the ones the wording was tried on.
  - `_dev/research/jioh/linux-headroom-probe/README.md`, 2026-12-15, real Linux, no LLM: lowering a `make -j8` beside VS Code helped clearly in 5 of 5 jobs.
- **A date differs.** `docs/daemon/llm-conditions.md:89`, `:104`, `:125` and `:134` date the tests behind the nine situations 2026-12-17; their README says 2026-12-16. The decision-model tests that reused them are of 2026-12-17.
- Decision 10 moves `docs/rq0-run-record.md` and the memos before 2026-12-19 to `_dev/archive/`, so four of the paths above change. The run record's own links to `harness/experiments/` already point to files that are only at the tag.
- A third RQ0 gate was specified and never run: `_dev/TODO-done.md:225`, "Closed 2026-12-17, not done: the research pivots". Two verdicts is the full count.
