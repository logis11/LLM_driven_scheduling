# Check — `docs/research-proposal.md` against its grounds

2027-01-01. The document as it stands in the working tree, not committed, 169 lines. Read against it: `docs/research-claims.md`, `docs/harness/metrics.md`, `docs/related-work.md`, `docs/daemon/catalogue-and-ground-truth-conditions.md`, `docs/daemon/llm-conditions.md`, `docs/daemon/combined-rule.md`, `docs/workload/building-plan.md` and `docs/workload/ground-truth-criteria.md` whole; `docs/data-contracts.md` §5, §7, §9, §11 and §13; parts of the simulator's two documents; the entries of `docs/references.md` it names and those with a warning; the probe's README and plan; the three LLM tests' READMEs, in part; `dataset/lists.yaml` and `dataset/build.index.json`; the search's log and candidates; the Phase 14 spec; `_dev/TODO.md`, 14.13 and 14.14. No build, test or measuring tool was run. Line numbers are of `docs/research-proposal.md`.

## Wrong, or says more than its ground bears

1. **Lines 13, 62 and 64 — the situations are not recorded.** Line 13 has "2,809 recorded situations", line 62 "The experiment replays recorded desktops", line 64 "The threads of an application and of a job are recordings of the real program". The situations are composed by a rule, and one desktop was recorded (line 149 says so itself). `docs/workload/building-plan.md` §6.2 and §6.3: eight of the twenty job entries replay a recording; "The other twelve entries, and Chrome's hidden tabs, are drawn from tables of the measured distributions."
2. **Line 64 — "A situation is an application in front, or none, and one or two jobs behind".** A situation can have no job: `building-plan.md` §3, "and no start, one start, or two starts in order". Eight of the 2,809 are an application alone, one of the eleven shapes.
3. **Line 19 — "the same program is run both ways", shown by the package upgrade.** In the dataset the two upgrades are two programs, `apt` typed and `unattended-upgrade` from the timer (`dataset/lists.yaml:219`, `:245`, `:328`), which a rule by name can tell apart. `docs/related-work.md` §5 says "the same kind of work". The programs the dataset does run both ways are `dkms` and `deja-dup`.
4. **Line 34 — "Few programs declare."** The ground is a count that its entry calls "a floor on declaration, not its total" (`debian-sid-indexes`), of systemd units alone. A floor does not show that few declare. The entry also has the count "stated with its date", 2026-10-08, and the line gives none.
5. **Line 34 — "A declaration is made once … for every run of the program."** The sentence before it holds the counter-example. Déjà Dup's monitor starts the scheduled backup under `chrt --idle 0`, and the backup from its button runs "without the monitor's `chrt` and `ionice`" (`deja-dup`). One program declares for one kind of run and not for the other. No ground is named.
6. **Line 31 — how a game is recognised "is not documented", said of macOS and Windows together.** The Windows entry bears it, over five pages (`gamemode-docs`). The Apple entry bears only that one support page "does not state how the system knows an app is a game" (`apple-gamemode`).
7. **Line 48 — "A language model has read what `make` is, what `unattended-upgrade` is … and what it means that one process is another's child."** A statement of fact about the model with no ground. It is close to what the experiment asks. `docs/daemon/llm-conditions.md` §3 keeps the one-line reading to tell "a model that did not know a program from one that knew it and concluded wrongly".
8. **Line 56 — "in the one timing on record".** There are others. The same §8 of `llm-conditions.md` has a second table, "timed once", where the answers of the moved processes took 2.3 to 8.8 s and those of every process 13.2 to 20.7 s. `_dev/research/jioh/llm-priority-speed/README.md:51` has 3 to 7 s, and `_dev/research/jioh/decision-model-tests/README.md:82` has medians of 2.0, 2.5 and 5.6 s. The range 1.9 to 9.1 s is right for the two rounds on the wording.
9. **Line 80 — "It plays a file on one simulated CPU under EEVDF as Linux v7.0 has it".** Which of v7.0's EEVDF mechanisms are modelled is open and 인경민's to state (`data-contracts.md` §7, **The kernel**; `research-claims.md` §6; `simulator-guide.md` §8). The present tense is also ahead of the repository: `simulator/src/sim.cpp` on `main` has no EEVDF, and `_dev/TODO.md:33` says 14.13 and 14.14 "wait on 인경민's EEVDF".
10. **Line 90 — one CPU is "where a reading of who is waited for shows most plainly if it shows at all".** A judgement given as a fact; the archive it points to gives it as reasoning, with no reference. The project's own probe goes the other way in one of its two situations. For the build waited for beside a transcode, the default made it 29 % longer on one CPU (38.9 to 50.3 s) and 107 % longer on four (14.9 to 30.9 s), and `SCHED_IDLE` on the transcode took nearly all of it away in both (39.7 s and 15.9 s).
11. **Line 92 — "Running these files on more cores would remove the contention and show nothing of that."** No ground is named, and the probe shows contention on four CPUs with `make -j8`, the dataset's own build job: 13.7 % of the keys over 100 ms against 0.0 % alone, the verdict "clear" in 5 of 5. The sentence before it, on holding each core's demand fixed, has no pointer either. The nearest ground found is the archive's option (ii), "framed as the same contention regime as N cores carrying 3N worth of work"; the work list's row on it points to guidebook volumes that are removed.
12. **Line 108 — the catalogue "is applied as ananicy-cpp applies it".** `catalogue-and-ground-truth-conditions.md` §3 lists where it is not: a rule applied at once, and once; the file begun as if the daemon had just started; the first word of a joined line; a child started mid-run not looked up; the latency nice not written. Line 149 itself says the condition is not ananicy-cpp on a machine it has run on since the start.
13. **Line 114 — "a flat effect beside a right reading is a statement about Linux, and a flat effect beside a wrong reading is a statement about the model".** It does not follow. Two sentences earlier a wrong reading can "lose nothing, because nothing competed", which makes the flat effect one of the situation. A flat effect beside a right reading can also come from the delay of the answer, from values too close together, or from a job already in `SCHED_IDLE` — 363 of the 1,321 situations (`research-claims.md` §6).
14. **Line 122 — "a failed guard is most often a fault of a tool".** A statement of how often, with no ground. `metrics.md` §9 does not say it, and the main experiment has not been run.
15. **Lines 140 and 142 — "what was not found is a measurement", and the first thing added, "the reading and the effect measured apart".** The first is said without its object; `related-work.md` §7 has "a measurement of what a language model's priorities do to the work a user waits for". The second runs into the warning of `asa-arxiv25`: that system reports its classifier's accuracy "**apart from the performance**, … so that no earlier work measures how well a workload is recognized is not to be written". Measuring the two apart is listed as added, and that precedent is not named.
16. **Lines 140 to 143 — "The work adds", of the first two things.** The repository does not hold them yet: no condition has been run through the simulator on the dataset (line 126), and the main experiment is among what remains (line 157). Nothing in the section says that these two are to come. The third and fourth are held.
17. **Line 160 — the game placed "Outside the paper".** The pointer, `building-plan.md` §9.2, says "work for real Linux" and not that it is outside the paper. `_dev/TODO.md:49` has "the game and Steam" under sub-task 14.14, which line 156 lists as a step that remains.

## Differs from the claims or the measures

18. **Line 82 — "for a video or a call, the share of late cycles".** `metrics.md` §3 and §4.5: the unit is "a count", and a run's number is "the count of late cycles". No share of cycles is defined there.
19. **Line 143 — "each rule at its best".** This is of a rule with settings alone (`metrics.md` §7.2; `research-claims.md` §6). The catalogue has no setting and is run once. For the video call it may stand below what the shipped pair gives: against one of the two inferences the condition "favours the audio service 8 steps less" (`catalogue-and-ground-truth-conditions.md` §3). The heading of section 5.8, line 130, says the same of "the rules".
20. **Line 134 — "no rule and no label written outside the work is compared".** The CachyOS catalogue is a rule written outside the work, and the claim is against it (line 74). `research-claims.md` §6, "One person makes and measures", has the same sentence, so the fault is in both documents.

## Smaller

- **Line 13, "by default the weights are equal"**: no ground. It is true of the simulated machine. `man-sched` has autogrouping on by default, which divides by session first.
- **Line 17, the lead**: "a lowered job harms it less" is general. In the same probe, with `make -j1` on one CPU, the verdict was mixed (3 clear, 2 small).
- **Line 17, "leaving its compiler at the default was the better"**: the other work, a transcode, and that it was the one lowered, are not said. With both at the default the build took 50.3 s, and with both at nice 19 it took 49.3 s. `research-claims.md` §5 words it the same way.
- **Lines 13 and 48, "what a person looking at the machine would see"**: a person would also see CPU usage and a button pressed. Neither is shown (`data-contracts.md` §5, rule 4; `llm-conditions.md` §8, "What the tree does not show").
- **Line 50, "an upgrade descends from the system's service manager"**: true of the one a timer starts; a typed one descends from a shell.
- **Line 52, "a child takes its parent's"**: at its start, or throughout for a child started mid-run. A listed child already running does not follow an entry on its parent (`data-contracts.md` §7).
- **Line 58, "write a scheduler or tune a parameter"**: narrower than `related-work.md` §3, where a model also selects or switches policies, and in one paper makes the decisions of an HPC queue.
- **Line 42**: the sentence on system76-scheduler's list stands under a pointer to the catalogue document, which does not hold it; its ground is the entry `system76-scheduler`.
- **Lines 38 and 73, the focus in system76-scheduler**: that it was seen to move values on Pop!_OS 22.04 and not on 24.04 (`related-work.md` §2) is not said where "two desktops ship" the rule.
- **Line 64, "those of one installed desktop"**: the video call's command lines are the measurement's, and for VS Code, Thunderbird, GIMP and Kdenlive the file carries the measured processes (`building-plan.md` §5). `research-claims.md` §6 has the same short form.
- **Line 106, "Every condition is shown the same"**: the ground-truth condition reads the labels, as line 110 says.
- **Line 114, "with no simulator in it"**: the comparison needs none, but the answers counted are those "in the runs at the time taken" (`metrics.md` §8), and which snapshots are asked comes from the simulator's trace.
- **Line 128, what had been seen**: the two rounds on the wording, and that the way of counting was chosen after the second (`research-claims.md` §5), are not among the things named.
- **Line 142, "whole process tree"**: children started mid-run, `make`'s compilers among them, are in no snapshot (`data-contracts.md` §5, rule 4).
- **Line 145, "What was measured on the way and did not go the model's way"**: the two failed gates of `research-claims.md` §5 are not in the list, which reads as complete.
- **Line 157, "every file under every condition"**: line 155 leaves open whether all can be run, and `_dev/TODO.md:48` has a part drawn by seed if not.
- **Register**: EEVDF (line 56) and "decision model" (line 145) are used with no word of what they are; "Phase 14" (line 5) likewise.
- **`docs/README.md:27` and `:92`** describe the proposal as "the system design, research questions, experimental design, milestones" and "the system design, the experiment", which is the earlier document.

## Checked and found right

- **The probe**: 99.3 %, 4.1 %, 2.8 % and 5 of 5.
- **The levers and the daemons**: 1,438, 56, 3.9 %, 40 and 16; 15,813 rules; the other rows of the table of levers; the six names at nice 19 in `SCHED_IDLE`; the typed `7z` lowered by the catalogue; the two jobs in `SCHED_IDLE` of their own.
- **What is shown and when it is asked**; the base slice, 0.70 ms; the two delays; an inference as a delay; nothing drawn at run time.
- **The counts, from `dataset/build.index.json`**: 5,618 files, 2,809 situations, eleven shapes, 1,321 in the claim's four.
- **The labels' rule and its date**; each of the twenty job entries has its references in `dataset/lists.yaml`.
- **The seven conditions**, and which two the claim is against; the combined rule a reference.
- **The claim, what counts against it and the five questions**: as in `research-claims.md`.
- **The harm, the amount removed, the share as computed, no share at zero harm, the guard outside every number, the reading of the rule conditions as exploratory.**
- **The dates of fixing and what was seen before**, but for the item above on line 128.
- **Section 6's first paragraph** keeps the warnings of `brainkernel` and `smartos-apsys21`; nothing breaks those of `savarimalai-jcce26` and `evans-usenix93`.
- **The remaining steps of 14.13 and 14.14**, the choice of model open, several cores at the paper's completion; the freeze rule.
- **The header; every path and every reference id named exists; the tag exists; nothing of 박이안; no pointer to a removed document.**

Not yet: 20 findings must be mended before it is committed (1 to 20).

---

# Second reading — the document written again

2027-01-01. The working tree's `docs/research-proposal.md`, 184 lines, with the mended sentence of `docs/research-claims.md` §6. `docs/related-work.md` and the `brainkernel` entry had changed since the first reading and were read again where the proposal rests on them. Line numbers are of the document as it now stands.

## The twenty

All twenty are mended. One mend, of a smaller finding, brought a new error (1 below). Finding 20 is mended in both documents, and the two now say the same: of the rules the model is set beside, the catalogue alone is written outside the work.

## Must be mended

1. **Line 170 — the part run "drawn by seed" is said of the files and of the combined rule's 150 settings together.** Only the files are drawn. The settings, if they cannot all be run, "are cut to these 27, all among the 150" (`docs/daemon/combined-rule.md` §7; `_dev/TODO.md:48`; `metrics.md` §6), named beforehand and not drawn.
2. **Line 45 — "uresourced, by the focus alone".** The sentence was there at the first reading, and I missed it. The entry `uresourced` has a second input: the shipped configuration adds `BoostCPUWeightInc=200` "for an application playing audio or registered as a game", found uncommented on Fedora's image as well.

## The new sentences, checked

- **Section 1 and section 5.1 against the probe's README**: 99.3, 4.1 and 2.8 %; 38.9, 50.3, 49.3 and 39.7 s; on four CPUs 13.7 % against 0.0 %, and 30.9, 14.9 and 15.9 s. All right, medians of five.
- **Line 24**: `deja-dup` and `dkms` each have entries of both kinds of start in `dataset/lists.yaml`.
- **The two Game Mode rows**: each says what its entry bears; the deprecation is in `gamemode-docs`.
- **Déjà Dup, line 40**: the monitor's run under `chrt --idle 0`, the button's without it, as `deja-dup` has it.
- **Line 48, the condition on the cgroup**: nice 12 for a system service's process, against 0, 6 or 9 for one of the session that no name assigns (`system76-scheduler`).
- **Line 62**: 1.9 to 9.1 s is the range over both rounds, read from the 216 stored answers (1.92 to 9.09 s).
- **Line 70**: what is replayed and what is drawn from tables, as `building-plan.md` §6 has it.
- **Lines 122 and 124**: the paragraph on a flat effect no longer draws the conclusion that did not follow; the sentence on LAPS keeps the warning of `asa-arxiv25`.
- **Section 5.8**: as `metrics.md` §7.2 and the claims have it.
- **Section 6**: the division is true of the repository, and the object of what was not found is named as in `related-work.md` §7. What is said of BrainKernel's prompt is in its entry and in `main.py:468`.
- **Section 8, the other rows**: as `_dev/TODO.md` has 14.13 and 14.14, and as the Phase 14 spec's decision 3 has the follow-up research.

## Smaller

- **Line 64**: "for a workload that is given" is now said of tuning and of choosing as well. `related-work.md` §3 has it of writing a scheduler or a policy, and has one work, on an HPC queue, in which the model makes the decisions.
- **Line 122**: "is read from the other runs and from the shape" does not fit every cause listed. Values too near one another are seen in the answers, and a job that gives way of its own in the report by job, not in the shape.
- **Line 22, "The same build"**: both are `make -j8` on Linux 6.6, but the first builds the whole target and the second `init/ mm/` alone (the probe's plan).
- **Section 1**: the probe's limits are not said: virtual machines, two situations, five repeats. Its plan has it for choosing the direction and not as a result of the paper.
- **Line 46**: the 15,813 rules carry no commit or date; the entry says the catalogue changes weekly, and `related-work.md` gives both.
- **`docs/README.md:27` and `:92`** still describe the earlier proposal.

Not yet: 2 findings must be mended before it is committed (1 and 2 of this section).
