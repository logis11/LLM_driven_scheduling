# Review of chunk K09 — `docs/guidebook/vol-01-systems-and-scheduling.md`

2027-01-01. The diff against `docs-before-14.12` was read whole (270 lines added, 386 removed), and chapters 13 and 14 and the closing checklist as they stand. Lines are of the volume as it stands, 3,664 lines. "Vol." is the volume. Nothing was built or run.

## Must be mended

### Wrong against the code or a source

1. **Vol. 3383, what system76-scheduler does with a process its name list does not hold.** The line says a process not caught by a name is treated as in front where it is on the focus's side and as behind otherwise. By the entry `system76-scheduler` of `docs/references.md` (line 807) the order is an exception, the executable's path, its name, then the conditions — an ancestor, a parent, a cgroup — and only "a process none of these assigns" is given `foreground` or `background`. A system service caught by no name takes `system-services`, nice 12, and neither of the two. The sentence before it in the volume names those conditions, so the two sentences disagree.

2. **Vol. 3313, the table's cell on preferring the window in front: Pop!_OS's system76-scheduler adds it.** No release is named. The same entry observed it on Pop!_OS 22.04 alone. On 24.04 "the editor, the terminal and the file manager ran at nice 0 whichever held the focus", no file but the scheduler's own program holds the name of the method that reports the focus, and "On that desktop the name rules and the rule for system services are what is observed to act." The cell says more than the entry bears. Vol. 1391, 3383, 3480 and 3628 say the daemon reads the focus, which its source does; they are right as statements of the program.

3. **Vol. 679, the LLM changes only the nice value of a process (`nice 값만`).** There are two LLM conditions, and `llm_two_answers` "writes policies and never a nice value" (`docs/daemon/llm-conditions.md` §4, what an answer may change; `docs/research-claims.md` §4, the delegation question). Vol. 631 has the same without the "only". The volume's own line 2735 says the conditions change the nice value and the policy. The second LLM condition is named nowhere in the volume.

### A correction made in one place and not in the others

4. **Vol. 1171, chapter 5's summary: P99 is to be read for the worst case.** The corrected text says the opposite twice: at 1069 that one slow keystroke in a hundred does not show in P99, and at 2932 that P99 does not show the one late frame. This is the survey's row X1, which names the summary as carrying the fault (its line 1167).

5. **Vol. 3332 and 3359: a declaration is fixed by program (`프로그램마다 고정돼`).** Vol. 2112 and 2162 were corrected to "mostly fixed beforehand", because Déjà Dup declares `SCHED_IDLE` for its automatic backup and not for the one started from its window (`dataset/lists.yaml`, `backup` and `backup-now`). The two lines still hold the statement that was corrected.

## Smaller

6. **Vol. 3206, autogrouping "on the desktop … does the same work".** `man-sched` states the feature and its aim; the entry adds that whether a distribution's desktop runs with it on "is not this page's to say", and the `system76-scheduler` entry observed it off on both Pop!_OS releases. The next sentence is conditional ("when it is on"), so a reader is not misled far.
7. **Vol. 1069, the one slow keystroke shows "only in the greatest value".** It moves the mean as well: 99 values of 1 ms and one of 200 ms have a mean of 2.99. Among P50, P99 and the greatest the statement holds.
8. **Vol. 3473, the CachyOS list used "as it is".** The condition takes a rule's nice value and policy alone; the I/O class, the latency nice and the cgroup fields have no part in a run (`docs/research-claims.md` §6).
9. **Vol. 1342 to 1346, the table of the two upgrades** names no source, where the other figures of this research in the volume point to a document. The figures are right (below).

## What was checked and holds

**Linux.** Against `docs/data-contracts.md` §7 and the five entries:

- The nice value: range, default, a share and not an order, about 1.25 a step; weights 1024, 110 and 15.
- `SCHED_IDLE`: weight 3, the same queue, preempted by a waking normal task, preempting none, the nice value without effect.
- `SCHED_BATCH` not preempting on a wake.
- EEVDF: the tasks of lag zero or more, then the earliest virtual deadline; the move from CFS begun with 6.6.
- Autogrouping's effect on a nice value, and the machine without grouping.
- The base slice, 0.7 ms at one CPU under v7.0; the switch, 2 µs charged and 2.41 measured.
- The sign of lag is in none of the five entries' quotations; volume 2 has it from the EEVDF paper (its lines 611 to 613).

**The example in place of the game and Steam.** In `dataset/archetypes.yaml`:

| Figure | Typed, `package-upgrade-typed` | By the timer, `package-upgrade` |
|---|---|---|
| processes | 799 | 916 |
| mean run | 1.585 ms | 1.798 ms |
| CPU | 24.110 s | 26.385 s |

- Both install glibc 2.39-0ubuntu8.7 to 8.8. Measured again on one runner the typed one takes 8.4 % less CPU, so the table's difference is not the two campaigns'.
- The timer's upgrade does 2.67 % of its CPU at nice 19 (`_dev/research/jioh/task-9.11-scheduler-constants/changelog.md` line 279), which bears "most of it at the normal priority".
- `dpkg` is in both (`dataset/lists.yaml`, the `name_list` of `upgrade-terminal` and `upgrade`).
- The situations exist: Writer with each upgrade, and each with a build beside it; VS Code with the training and with the index (`dataset/build.index.json`).
- The training's 55.27 s, the index's 1.876 ms and five processes hold.
- The drawn tree agrees with `dataset/desktop.yaml`. It leaves out a second `sudo` and `lock_is_held install`, and says it is abridged.

**What this research does.** The claim and the two rules it is against, the combined rule as a reference, the two labels and what gives them, the five measures, the percentiles reported and not scored, the late cycle with mpv's 33 ms and the call's 10 ms, when the LLM is asked, and 1.9 to 9.1 s an answer agree with the documents named, but for finding 3.

**`7z` in the CachyOS catalogue.** `BG_CPUIO`, nice 16 and idle (`daemon/catalogue/ananicy-rules/00-default/Tools/7z.rules` line 2; `rule-vs-labels/README.md`).

**system76-scheduler.** The four names at nice 19 and `SCHED_IDLE`, the facts it reads, and that Pop!_OS installs and enables it hold.

**The arithmetic, computed again.**

| Where | Result |
|---|---|
| 98 of 1 ms and 2 of 200 ms | mean 4.98; the 50th value 1, the 99th 200; 40 times A's 5 |
| ten values | sum 137, mean 13.7, above nine of the ten; the fifth is 4 |
| 99 frames of 8 ms and one of 25 | the 99th value is 8 |
| nice 0 against nice 10 | 1024 / 110 = 9.31 |
| the Round Robin trace | asleep at 1, awake at 51, a slice boundary of 5 ms from 1; the drawing's marks line up |
| the MLFQ trace | wakes at 0, 32, 64, 96; 8 ms and 92 ms by 100; E's 8 ms stays under its allotment of 10, C's 30 ms under 40 |

**Decision 12.** No chapter and no section on EEVDF, weights or autogrouping was written. EEVDF's existing subsection is corrected in place and points to volume 2 and to the contracts; autogrouping has two sentences and a box. The one new subsection, in 14.2, is on system76-scheduler.

**Pointers.** None to volumes 3 to 6 and none to a document that leaves. Every link's target exists, volume 2's section on fair-share theory (2.5) among them, and every anchor of the contents resolves.

**The survey.** Its 101 rows and X1 to X6 are applied, but for the remainder in finding 4.

**The brief.** No story of the change of direction, nothing of 박이안, no id outside `docs/references.md`, no definition of a measure changed.

**Files touched.** `git status` shows other chunks' files changed in the same tree, so it does not tell who touched what; nothing in the diff or the log points outside K09's.

**The log.** What it decided otherwise is sound. Its list of statements with no reference found is real and is left to 인지오.

## For the main session

`docs/background-guide.md` line 43 says Pop!_OS ships a daemon that raises the process holding the focus, with no release named: finding 2 touches it too.

Not yet: 5 findings must be mended before the chunk is committed.
