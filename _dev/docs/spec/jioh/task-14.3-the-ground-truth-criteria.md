# 14.3 — The ground-truth criteria

Sub-task 14.3 of 인지오's Phase 14 (`_dev/docs/spec/jioh/phase-14-the-pivot.md`, decision 9), decided on 2026-12-19: the rule that labels a heavy job as waited for or as one that can be put off, fixed before the dataset is built. It moves the Phase 14 spec's decision 9, amended there on 2026-12-19.

Sources read for these decisions, on 2026-12-19: `systemd.special(7)` in systemd's source at tag `v255`, the version Ubuntu 24.04 ships (`docs/references.md`, `systemd-ubuntu`), and at `v263`, the two the same on `background.slice`; Apple's `sys/qos.h` (libpthread, the file's last commit `5290e63f`), Foundation's `QualityOfService` case pages and the *Energy Efficiency Guide for Mac Apps*; Android's `JobInfo.Builder` and `JobInfo` references and its background tasks overview. The search behind them — platform documentation, operating-systems literature, human–computer interaction literature — is recorded in `_dev/research/jioh/task-14.3-ground-truth-criteria/search/`.

## Scope

- What a label states and how many labels there are (decisions 1 and 2).
- The rule: its source, how it is applied, what it is applied to (decisions 3 to 6).
- What establishes a job's label (decisions 7 and 8).
- What follows from the rule (decision 9).
- The sources cited beside the rule, the document, the references and the records (decisions 10 to 13).
- What 14.3 hands on (decision 14).

Out of scope: the lists of applications and jobs (sub-task 14.6); the labels of the existing 51 core files (sub-task 14.9); the combined rule (sub-task 14.4); the related work and the wording of the limits in the paper's documents (sub-task 14.12).

## Locked decisions

### 1. A label states whether delaying the job now harms the user

The ground truth answers one question of a job: whether the user is harmed if the job is delayed now.

### 2. Two labels, waited for and can be put off

A job is waited for (기다리는 작업) or can be put off (미뤄도 되는 작업). The names stay. A job the user started and watches and a job the user started and left running carry the same label, waited for.

### 3. The rule comes from `systemd.special(7)` alone

The rule is taken from one source, the user manager's slices as `systemd.special(7)` states them at systemd `v255`:

- `app.slice`: "By default, all user services and applications managed by systemd are found in this slice. All interactively launched applications like web browsers and text editors as well as non-critical services should be placed into this slice."
- `background.slice`: "All services running low-priority background tasks should use this slice. This permits resources to be preferentially assigned to the other slices. Examples include non-interactive tasks like file indexing or backup operations where latency is not important."

No other source adds to the rule's content.

*Amended 2026-12-19: the division comes from `systemd.special(7)` alone, and that stands. The last sentence no longer holds for one part of the rule: the work a daemon carries out on the user's request (decision 6) rests on PackageKit's interface and scheduler at 1.2.8 and on GNOME Software's use of them at 46.0.*

### 4. The rule is applied by its wording, to how a run was started

The two sentences are applied to how the run was started. The slice a unit runs in on the depicted desktop is not read, and neither is whether the unit belongs to the user manager or to the system. Applying the sentences to a system service is a design reading, labelled design in the paper.

*Amended 2026-12-19: reading the two sentences by how a run was started is the source's own, by their wording and by systemd's document on desktop environments at `v255` — "All units should be placed into one of these slices depending on their purposes". Two parts of the rule are design as general clauses: applying the sentences to a system service, and counting as one that can be put off a task a program runs on its own where no service is involved. Each job under them is established by its own mechanism under decision 7: a job a timer starts by its timer, read with `systemd.timer(5)`, and a program's automatic task by the program's code or documentation. That a run whose start may be delayed may also be slowed once it runs is an inference.*

### 5. A label belongs to a run

The label is given to one run of a job, not to the program and not to the application that holds it. One program carries different labels in different situations: a package upgrade the user typed is waited for, the same upgrade a timer started can be put off.

### 6. The rule

A run is waited for when the user's action — a command typed, a button pressed — asks for that work: the work is the documented function of the command or the button, whichever process carries it out, a child of the action's process or a daemon acting on the request.

A run can be put off when it is a non-interactive task that a service, a timer or a program's automatic feature runs.

### 7. What establishes a label

For a waited-for job, the situation states the user's action, and the documentation of the command or the button is referenced.

For a job that can be put off, the mechanism that starts it is one that is shipped — a service, a timer or an automatic feature a distribution or the program carries — and its unit file or documentation is referenced. A program with no such mechanism is not used as a job that can be put off.

### 8. A job whose start cannot be established is not in the lists

A job is left out of the lists of jobs only when how its run starts cannot be established either way under decision 7.

### 9. What follows from the rule

- How long a job takes has no part in its label. A job the user started is waited for however long it runs.
- A label is fixed from the run's start to its end.
- A recording has no rule of its own: one the user started is waited for.

### 10. Apple and Android are cited as agreeing, not as the rule's source

Apple's quality-of-service classes and Android's job guidance are cited beside the rule, for dividing work by whether the user started it: Apple's `QOS_CLASS_BACKGROUND`, "work performed by this thread was not initiated by the user and that the user may be unaware of the results"; Android's `setUserInitiated`, "to fulfill an explicit user request … This should NOT be used for automatic features". The point where Apple parts from the rule is stated as a limit: work that starts on its own but is shown to the user, Apple places above work that can be put off.

### 11. The criteria are written in `docs/workload/ground-truth-criteria.md`

A new document, status normative, entered in `docs/README.md`.

### 12. The references

`docs/references.md` gains an entry for `systemd.special(7)`, pinned at `v255`, and an entry for Android's guidance; the Apple entries are supplemented, the class definitions not being covered by `apple-qos` today. Each is verified against the primary text before it is entered.

*Amended 2026-12-19: four more entries, for systemd's document on desktop environments, `systemd.timer(5)`, PackageKit and GNOME Software; the `deja-dup` entry is supplemented.*

### 13. The search records are kept

The three search records stay in `_dev/research/jioh/task-14.3-ground-truth-criteria/search/`, committed, with the copies read beside them in `sources/`, not committed. The new reference entries name these records.

### 14. What 14.3 hands on

- To sub-task 14.4, the combined rule: the criteria and the rule's "a job started from a terminal raised and one started by a system service lowered" divide on the same fact, how a run was started. Where the two can part — a user's request a daemon carries out, a task an application runs on its own, a job the user starts inside an application — is weighed as the combined rule is written.
- To sub-tasks 14.5 to 14.8, the dataset's material: each job's start stated and referenced under decision 7. The start of `make`, `python` and `HandBrakeCLI` is not stated in the dataset today. The reindex after `tracker3 reset --filesystem` is judged from that command's documentation.
- To sub-task 14.9, the eleven shapes: the files that label a training run, an export or a transcode as work nobody asked for name no mechanism that starts them, and cannot keep that label.
- To sub-task 14.12, the docs: the limits — the rule rests on two sentences, its use on system services is a design reading (decision 4), Apple parts from it at one point (decision 10) — and the search's findings the criteria do not cite, for the related work.

*Amended 2026-12-19: to sub-tasks 14.5 to 14.8, also — a job whose ground for being put off is the low priority its own program or unit sets is already put off under the Linux default, which runs on those values. To sub-task 14.12, also, among the limits — the part of the rule on a daemon's work rests on one daemon's design, for package management; a task a program runs on its own with no service is a design clause; from a run's start being delayed to the run being slowed is an inference; systemd's document on desktop environments is marked a work in progress.*

## Open items

- Whether the documented function of `tracker3 reset --filesystem` reaches the reindex that follows is not read; it is judged in sub-task 14.6. *Closed 2026-12-20 (`_dev/docs/spec/jioh/task-14.5-to-14.8-the-datasets-material.md`, decision 14): it does not. The manual page at 3.7.1 states the command "Removes data stored by tracker-miner-fs(1). The miner will automatically recreate its cache from the filesystem when it restarts."; the reindex is a job that can be put off.*
- Apple's `sys/qos.h` was read on the `main` branch. The reference entry pins a commit or a tag; whether the file at the latest tag, `libpthread-539.100.4`, is the same is not compared. *Closed 2026-12-19: the file at `libpthread-539.100.4` is byte-identical to `main`; the entry `apple-qos-h` pins that tag.*
- The SHA-256 the `apple-qos` entry records no longer matches the page's data as read on 2026-12-19. *Closed 2026-12-19: the two copies differ only in 42 `beta`, `deprecated` and `unavailable` flags, every text the same; the entry records the second read.*
