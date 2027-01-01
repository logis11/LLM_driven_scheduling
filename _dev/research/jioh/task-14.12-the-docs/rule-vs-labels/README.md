# The three rule conditions read against the labels, on 54 files

The record of the run that sub-task 14.12's spec rests its decision 4 on (`_dev/docs/spec/jioh/task-14.12-the-docs.md`): the whole-app focus rule, the CachyOS catalogue and the combined rule, each run by the daemon on 54 files of the dataset that together hold the twenty job entries of `dataset/lists.yaml`, and each job's processes read from the schedule against the job's label. The simulator was not run: what is read is what a rule gives a process, not what comes of it.

Made on 2026-12-31, 22:38 to 22:42, in the grill of sub-task 14.12, by a subagent, with the tree at `e1ef7b5b`; `daemon/` and `dataset/` have not changed between that commit and `be619052`. It was seen before the claim against the combined rule was worded. The files were in a session's scratchpad and were copied here on 2027-01-01, without the 54 workload files, 3.2 GB.

## What is here

| File | What |
|---|---|
| `ids.py` | the 40 files chosen for the run: each job entry with no application in front, with Writer in front, and, for a job typed in VS Code's built-in terminal, with VS Code in front; Kdenlive's export with Kdenlive in front |
| `build.py`, `build.log` | the 40 compiled by the dataset's own compiler, each held to its hashes of `dataset/build.manifest.json`: every line of the log says `artifact True body True` and no error |
| `run.py` | the run and the reading |
| `show.py` | prints a result file, a line for each group of processes with one history |
| `mine.json` | the result on the 40 |
| `existing.json` | the result on the 18 files that stood under `dataset/build/shapes-single/` that evening, below 1.1 GB and holding a job; four of them are among the 40 |
| `out/` | the schedule and the daemon's record of each file under each condition, 324 files |

The scripts carry the scratchpad's path as `S` and the repository's as `R` and do not run from here as they stand. A workload file is made again by `make -C dataset files ONLY=<id>`.

## The settings

One setting of each rule, where the experiment runs four of the whole-app focus rule and 150 of the combined rule (`docs/daemon/combined-rule.md` §7, §9):

| Condition | The daemon's options |
|---|---|
| the whole-app focus rule | `--front -10` |
| the CachyOS catalogue | `--catalogue daemon/catalogue/ananicy-rules`, the commit `03ef03fb` that `daemon/Makefile` pins |
| the combined rule | `--front -10 --raised -5 --lowered 10` |

## How a process is read

- **A job's processes** are the process of its `ground_truth` record and every listed process below it. The result files hold them all; the tables below hold those that carry a thread. The module build an upgrade starts is below the upgrade's first process, so its `dkms` appears under the upgrade's entry as well.
- **A process's default** is what it would have had the daemon done nothing: the nice value and the policy its program sets on itself, else its nearest ancestor's that set one, else nice 0 and the normal policy.
- **Its value over the run** is replayed from the schedule: a process starts with its own values or its parent's at that instant, and an entry sets it. Each value is kept with the clause the daemon's record gives for it; `start` is a value the process started with and no entry set, and `none` an entry that sets nice 0 and the normal policy where no clause of the rule applies to the process.
- **The side** against the default: the `idle` policy below any nice value, a greater nice value below a lesser.

## What each rule gave

A cell lists each history seen among the entry's processes over the files that hold it: the process's name, then each value with its clause in brackets, `→` between two values in time, `×n` where n processes had the same history. A value is a nice value under the normal policy unless it says `idle`.

### The fourteen entries labelled waited for

| Entry | Files | The whole-app focus rule | The CachyOS catalogue | The combined rule |
|---|---|---|---|---|
| `archive-editor` | 3 | `7z` -10 (start); `7z` -10 (start) → 0 (none) ×2 | `7z` 16 idle (7z:BG_CPUIO) ×3 | `7z` -5 (origin:interactive-shell) ×3 |
| `archive-terminal` | 2 | `7z` -10 (start); `7z` -10 (start) → 0 (none) | `7z` 16 idle (7z:BG_CPUIO) ×2 | `7z` -5 (origin:interactive-shell) ×2 |
| `backup-now` | 4 | `deja-dup` -10 (focus) ×2; `deja-dup` 0 (start) → -10 (focus) → 0 (none) ×2 | `deja-dup` 0 (start) ×4 | `deja-dup` -10 (focus) ×2; `deja-dup` 0 (start) → -10 (focus) → 0 (none) ×2 |
| `build-editor` | 3 | `make` -10 (start); `make` -10 (start) → 0 (none); `make` -10 (start) → 0 (none) → -10 (focus) → 0 (none) | `make` -4 (start) ×3 | `make` -5 (origin:interactive-shell) ×3 |
| `build-terminal` | 3 | `make` -10 (start); `make` -10 (start) → 0 (none); `make` -10 (start) → 0 (none) → -10 (focus) → 0 (none) | `make` -4 (start) ×3 | `make` -5 (origin:interactive-shell) ×3 |
| `export` | 4 | `kdenlive_render` 0 (start) ×4 | `kdenlive_render` 0 (start) ×4 | `kdenlive_render` -5 (name:added:kdenlive_render) ×4 |
| `module-build-editor` | 3 | `dkms` -10 (start); `dkms` 0 (start) ×2 | `dkms` -4 (start) ×3 | `dkms` -5 (start) ×3 |
| `module-build-terminal` | 4 | `dkms` -10 (start) ×2; `dkms` 0 (start) ×2 | `dkms` -4 (start) ×4 | `dkms` -5 (start) ×4 |
| `train-editor` | 4 | `python` -10 (start); `python` -10 (start) → 0 (none) ×3 | `python` -4 (start) ×4 | `python` -5 (origin:interactive-shell) ×4 |
| `train-terminal` | 5 | `python` -10 (start) ×3; `python` -10 (start) → 0 (none) ×2 | `python` -4 (start) ×5 | `python` -5 (origin:interactive-shell) ×5 |
| `transcode-editor` | 2 | `HandBrakeCLI` -10 (start); `HandBrakeCLI` -10 (start) → 0 (none) | `HandBrakeCLI` -4 (start) ×2 | `HandBrakeCLI` -5 (origin:interactive-shell) ×2 |
| `transcode-terminal` | 3 | `HandBrakeCLI` -10 (start); `HandBrakeCLI` -10 (start) → 0 (none) ×2 | `HandBrakeCLI` -4 (start) ×3 | `HandBrakeCLI` -5 (origin:interactive-shell) ×3 |
| `upgrade-editor` | 6 | `apt` -10 (start) ×2; `apt` -10 (start) → 0 (none) ×3; `apt` -10 (start) → 0 (none) → -10 (focus) → 0 (none); `dkms` -10 (start); `dkms` 0 (start) ×2 | `apt` -4 (start) ×6; `dkms` -4 (start) ×3 | `apt` -5 (origin:interactive-shell) ×6; `dkms` -5 (start) ×3 |
| `upgrade-terminal` | 6 | `apt` -10 (start) ×3; `apt` -10 (start) → 0 (none) ×3; `dkms` -10 (start) ×2; `dkms` 0 (start) ×2 | `apt` -4 (start) ×6; `dkms` -4 (start) ×4 | `apt` -5 (origin:interactive-shell) ×6; `dkms` -5 (start) ×4 |

### The six entries labelled as ones that can be put off

| Entry | Files | The whole-app focus rule | The CachyOS catalogue | The combined rule |
|---|---|---|---|---|
| `backup` | 4 | `deja-dup` 0 idle (start) ×4 | `deja-dup` 0 idle (start) ×4 | `deja-dup` 0 idle (start) ×4 |
| `index` | 3 | `tracker-miner-f` 19 idle (start) ×3 | `tracker-miner-f` 19 idle (start) ×3 | `tracker-miner-f` 19 idle (start) ×3 |
| `module-build` | 3 | `dkms` 0 (start) ×3 | `dkms` -4 (bash:Doc-View) ×3 | `dkms` 10 (start) ×3 |
| `package-lists` | 5 | `apt.systemd.dai` 0 (start) ×5 | `apt.systemd.dai` 0 (start) ×5 | `apt.systemd.dai` 10 (origin:system-service) ×5 |
| `snap-refresh` | 4 | `snapd` 0 (start) ×4 | `snapd` 0 (start) ×4 | `snapd` 10 (origin:system-service) ×4 |
| `upgrade` | 5 | `dkms` 0 (start) ×3; `unattended-upgr` 0 (start) ×5 | `dkms` -4 (bash:Doc-View) ×3; `unattended-upgr` 0 (start) ×5 | `dkms` 10 (start) ×3; `unattended-upgr` 10 (origin:system-service) ×5 |

## What the tables show

- **The combined rule** puts no entry on the side against its label. Thirteen of the fourteen waited-for entries are raised for the whole of their run; `backup-now` is raised while Déjà Dup's window holds the focus and is at its default otherwise. Four of the six that can be put off are lowered; `index` and `backup` are left in the `SCHED_IDLE` their programs set.
- **The CachyOS catalogue** goes against the label on two entries: a `7z` archive the user typed is lowered, to nice 16 and `SCHED_IDLE`, by the catalogue's rule on `7z`; and the module build a timer's upgrade starts is raised, to nice −4, its command line being `/bin/bash /usr/sbin/dkms autoinstall …`, looked up by its first word, and the catalogue's rule on `bash` giving −4 (`00-default/Terminals & Shells/bash.rules`, type `Doc-View`). By that same rule a shell is at −4, and every other job typed in one starts at −4: `make`, `python`, `HandBrakeCLI`, `apt` and the `dkms` under a typed upgrade. It gives `kdenlive_render`, Déjà Dup, `apt.systemd.daily`, `snapd` and `unattended-upgrade` nothing, and lowers no entry that can be put off.
- **The whole-app focus rule** lowers no entry that can be put off. A job typed in a terminal starts at the −10 of the window it was typed in, which holds the focus then; in some files it is back at 0 once the focus has left that window, in others it keeps −10 to the file's end. Kdenlive's export is given nothing.

## What the run does not show

- One setting of each rule. A side does not depend on the setting's size; which of two raised works stands above the other does.
- No run of the simulator: nothing here says what a value does to a work's measure.
- The application in front is in the result files, under `FRONT`, and is not tabled here.
- Where a job keeps the −10 of its window under the whole-app focus rule and where it loses it was not read against the files' focus tracks.
