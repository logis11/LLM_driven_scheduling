# 14.5 to 14.8 — The dataset's material

Sub-tasks 14.5 to 14.8 of 인지오's Phase 14 (`_dev/docs/spec/jioh/phase-14-the-pivot.md`, decisions 4 and 7), decided on 2026-12-20: the dataset's material — the record of the depicted desktop, the lists of applications and jobs, the compiler that writes the process table, and the jobs measured anew. It was one sub-task, 14.5, when it was picked up; decision 1 divides it. It moves the Phase 14 spec's decisions 1, 7 and 11 (decision 22 hands the amendments on).

Sources read for these decisions, on 2026-12-19 and 2026-12-20:

- tracker-miners 3.7.1, the manual page `tracker3-reset(1)` and `src/tracker/tracker-reset.c` (the copy under `_dev/research/jioh/task-9.10-scenarios-timelines/sources/S2-04/`).
- system76-scheduler at tag `2.0.2` (commit `c403d014`), `daemon/src/service.rs:352` and `:485`.
- casper 1.498, the only version published for Ubuntu 24.04, its `scripts/casper-bottom/`.
- Canonical's release directories, `cdimage.ubuntu.com/releases/24.04/release/` and `releases.ubuntu.com/24.04/`.
- The Linux kernel's `Documentation/admin-guide/sysctl/kernel.rst`, `pid_max`, in a local copy at v7.3-rc2.
- The audit of recorded scheduling classes, `_dev/research/jioh/task-9.11-scheduler-constants/classes/audit.md`, and the 51 compiled core files, read by script.

The copies of casper and gdm3 and the scripts are under `_dev/research/jioh/task-14.5-to-14.8-the-datasets-material/`.

## Scope

- The division into four sub-tasks and where the material ends (decisions 1 and 2).
- Sub-task 14.5, the desktop record: where the ancestors, the command lines and the session's processes come from, and where the record is made (decisions 3 to 9). The four checks sub-task 14.4, the combined rule, handed on are made on this record.
- Sub-task 14.6, the lists: what an entry is, and what is not in the lists (decisions 10 to 14).
- Sub-task 14.7, the compiler: which existing files stay, what is removed, the label, the `pid`, the nice value and the policy (decisions 15 to 20).
- Sub-task 14.8, the new measurements: how the jobs to measure are chosen (decision 21).
- What these sub-tasks hand on (decision 22).

Out of scope: which shape a file falls in, how the shapes are filled and the labels of the files (sub-task 14.9, the eleven shapes); the daemon (sub-task 14.10); the measures and the report (sub-task 14.11, the harness); the rewriting of the documents beyond the sections named here (sub-task 14.12, the docs).

## Locked decisions

### 1. Four sub-tasks, and the numbers after them move

The old sub-task 14.5 becomes four, each closed and merged to `main` as it ends. The sub-tasks after it are renumbered.

| New | Sub-task | Old | Waits on |
|---|---|---|---|
| 14.5 | the desktop record | part of 14.5 | nothing |
| 14.6 | the lists | part of 14.5 | 14.5 |
| 14.7 | the compiler | part of 14.5 | 14.6 |
| 14.8 | the new measurements | part of 14.5 | 14.5's census; not 14.7 |
| 14.9 | the eleven shapes | 14.6 | 14.5 to 14.8 |
| 14.10 | the daemon | 14.7 | |
| 14.11 | the harness | 14.8 | |
| 14.12 | the docs | 14.9 | |
| 14.13 | the end check | 14.10 | |
| 14.14 | the simulator compared with real Linux | 14.11 | |

Every place that names an old number is rewritten to the new one in one commit. The commit messages before 2026-12-20 keep the old numbers, so the table above is entered once in `_dev/TODO.md` and in the Phase 14 spec.

### 2. The material ends in compiled files

The material ends when the workload files compile with the process table `docs/data-contracts.md` §4 froze. The schema is changed at once: a file carries the new form alone, and `declared_class` and today's `processes` entries are not kept beside it. The harness tests that read compiled files are marked as awaiting sub-task 14.11, the harness, as sub-task 14.1 marked its own.

### 3. The ancestors come from a record of the depicted desktop

The measurement runs recorded the chain of the measurement harness: a program's parents there are the harness's scripts and the CI runner's agent, the session campaign alone showing processes under the user's service manager. The chain of a real desktop is recorded anew: the depicted desktop is brought up, each start is carried out on it, and the whole machine's process tree is recorded — each process's id, parent, name, command line, nice value and policy.

In the process table the ancestors above a program's first process come from this record. The program's own processes and their threads stay from the measurement run.

### 4. Each program's subtree is compared with its measurement record

The desktop record holds each program's own processes too. For every program that can be started on the desktop, its subtree in the desktop record is compared with its subtree in the measurement record: the processes' names, the tree's form, the nice values and the policies.

- Where they agree, the program is recorded as confirmed.
- Where they differ, the program is recorded as differing, and which of the two the table carries is decided with 인지오 at that point.
- A program that cannot be started on the desktop is recorded as not compared, and stated as a limit.

### 5. The command lines come from the desktop record

A process carries the command line of its counterpart in the desktop record, uncut. A process with no counterpart carries the measurement record's, and is marked so. The measurement records' command lines carry the harness's flags and paths and are cut at 200 characters.

### 6. The record is made on an installed arm64 system

The record is made on Ubuntu 24.04 installed from Canonical's arm64 desktop image, `ubuntu-24.04.5-desktop-arm64.iso`, in a virtual machine on the home machine, and read from a session logged in on the installed system.

- The installation takes the installer's default selection.
- The session is the one the login screen starts by default; whether it is Wayland or Xorg is recorded, not chosen.
- The programs of the lists are installed on it as a user installs them.

The live session is not used: casper's scripts for it remove GNOME Software's autostart entry, replace `apt-check` and `anacron` with `/bin/true`, comment the security origin out of the unattended upgrade's configuration, hold snap refreshes for 60 days, and uncomment `WaylandEnable=false` in GDM's configuration.

### 7. What differs by architecture is looked for in three places

The measurements are of x86-64 and the record is of arm64. The threads' CPU records, the wake times and the jobs' lengths stay the measured x86-64 values; the names, the command lines, the chains and the programs' own nice values and policies come from the arm64 record.

- **The session's processes.** The package lists Canonical publishes beside the two images, `ubuntu-24.04.5-desktop-arm64.manifest` and `ubuntu-24.04.5.1-desktop-amd64.manifest`, are compared. Every package one image alone holds that ships a service is listed. A process the record holds only because the machine is virtual is listed with them and left out of the table.
- **A program's subtree.** Where decision 4's comparison differs, the program is started again in the same virtual machine the way the measurement harness started it. If that subtree equals the measurement record's, the architecture is not the cause.
- **The command lines.** A directory named for the architecture is not edited. The lines that carry one are counted and stated as a limit.

No tree of an x86-64 desktop is observed here. That is handed to sub-task 14.14 (decision 22).

### 8. The session's processes are listed

The process table carries every user-space process of the session with nothing opened, as the desktop record holds it, each a listed process present from the file's start. Of these, the ones the session campaign measured — `gnome-shell`, `pipewire`, `systemd`, `dbus-daemon` — have threads; the rest do no work.

A process with no command line is not listed. system76-scheduler's daemon does the same: "Processes without a command line path are kernel threads".

The frozen contract's definition of a listed process, "an application's processes, a job's first process, and every ancestor of either up to the root" (`docs/data-contracts.md` §4), is amended to hold them, and 인경민 is told. The seven rules that make a snapshot (§5) stand.

### 9. The terminal and the shell do no work

The terminal application and the shell of a typed job are listed processes with no thread. The terminal may hold the focus.

The CPU the terminal uses to draw a job's output is not modelled, and is stated as a limit. As the desktop record is made, the terminal's CPU time while each typed job runs is read, and the limit is stated with that figure. The figure is of the virtual machine and is no value of the dataset. If it is large, measuring the terminal as an application is raised again.

### 10. A job's entry is a program and a start

An entry of the list of jobs is a program together with how its run starts. An entry holds four things, and a job that lacks one is not in the list:

1. the measurement record of that run;
2. the start — the user's action, or the mechanism that starts the run;
3. the reference that establishes the start, as `docs/workload/ground-truth-criteria.md` §4 requires: the documentation of the command or the button, or the mechanism's unit file or documentation;
4. the desktop record of that start carried out (decisions 3 and 5).

The label follows from the start by the ground-truth criteria. No entry states a label of its own.

An entry of the list of applications holds the application's measurement record and the desktop record of its start from the dock.

A training run, a render or a transcode started by a schedule is no entry: no mechanism that starts one was found, and the criteria use no program as a job that can be put off without one.

### 11. A typed job has two starts

A job the user types has two starts, each an entry of its own: typed in a terminal application, and typed in an editor's built-in terminal. Every typed job is a candidate for both. Which combinations become files is sub-task 14.9's.

If the desktop record shows that the built-in terminal's shell is not a descendant of the editor, both entries stay, and what differs between them is written as the record shows.

### 12. The game is not in the lists

The game is not an application of the lists. Its library entry, `game-task-chain`, is the one entry of 29 that is not measured: it takes three reported values and the thread names from Min's 2024 talk (`docs/references.md`, `lavd-ossna24`), "the games and the machine unnamed", and its frame period and the form of its chain are design. No record holds the game's process tree or command lines, and the desktop record cannot hold them: the virtual machine has no GPU.

The paper states the game as work for real Linux.

### 13. Steam is not in the lists

Neither the Steam client nor the download is in the lists. The download's start is the desktop client's button and its measurement is SteamCMD's; Valve's repository holds the Steam client for i386 and amd64 alone, and Ubuntu's `steamcmd` package is published for i386 alone, so neither can be recorded on the installed system. Steam goes with the game, as work for real Linux.

### 14. Tracker's reindex after a reset can be put off

The reindex that follows `tracker3 reset --filesystem` is a job that can be put off. The command's manual page at 3.7.1 states its function: "Removes data stored by tracker-miner-fs(1). The miner will automatically recreate its cache from the filesystem when it restarts." The command kills the miner and empties its database, and does not start it again.

Tracker has one entry: the index the miner runs when its user unit starts it.

### 15. The lists decide which existing files stay

A core file stays only if every program in it is in the lists. Sub-task 14.7 compiles those files. Which shape a file falls in and what label it carries stay sub-task 14.9's.

The dataset's composition comes anew from the lists and the shapes. What is kept from before is the measured library. The number of core files is no longer set beforehand.

*Amended 2026-12-27 (sub-task 14.9, `_dev/docs/spec/jioh/task-14.9-the-eleven-shapes.md`, decision 4): no existing core file stays. The 39 files this decision kept are replaced by the files one rule of composition gives for all eleven shapes.*

### 16. The sets outside the core are removed

The 78 sensitivity variants, the five generated grids' 1,560 files and the tuning set's 160 files are removed with the schema change: their definitions, their tools, their manifests, their `make` targets and their tests. The commit before the removal is tagged, so that the dataset the RQ0 runs name can be built again from the tag.

The harness's readers of these sets are removed in sub-task 14.11. The sections of the documents that describe these sets are taken out here; the rest of the rewriting is sub-task 14.12's.

### 17. A file carries each job's label, written by the compiler

A timeline names, for each job, the list entry it is. The compiler derives the label from the entry's start and writes it into the workload file per job. No timeline carries a label written by hand.

The segments of `mode` and attributes are removed from the timelines and the workload files. The application in front is read from the `focus` track, as today.

The contract's description of `ground_truth` (`docs/data-contracts.md` §4) is rewritten by sub-task 14.7. The simulator does not read `ground_truth`.

### 18. The rule that gives a `pid`

The session's processes keep the `pid` the desktop record shows. Every process that starts after them is given a number greater than the session's greatest, in the order of start within the file, a parent before its child.

The kernel gives a later process a greater number until the numbers wrap: "When the kernel's next PID value reaches this value, it wraps back to a minimum PID value."

### 19. One nice value and one policy per process

The contract's value per process stands (`_dev/docs/spec/jioh/task-14.2-the-contracts.md`, decision 18).

- A process's value is its main thread's recorded value.
- `nice` and `policy` are written only where the value differs from the parent's. A value equal to the parent's is inherited and not written.
- The values are the desktop record's. Where decision 4's comparison shows the measurement record differs, decision 4 applies.
- The contract's policy is normal or `idle`. A process whose main thread runs under another policy is carried as normal and stated as a limit.

The threads whose recorded value differs from their process's are given no value of their own, and are listed as a limit with their share:

| Thread | Recorded | Share of its process's CPU in the compiled files |
|---|---|---|
| Mesa's disk-cache thread in `mpv`, `kdenlive` and `gnome-shell` | `SCHED_BATCH`, nice 19 | 0.015 % at most; `gnome-shell`'s is in no compiled file |
| `kdenlive`'s `SDLHotplugALSA` | nice 19 | 0.27 % at most |
| `gnome-shell`'s `KMS thread`; `pw-data-loop` of `pipewire`, `pipewire-pulse` and `wireplumber` | `SCHED_RR`, priority 20 | in no compiled file |

### 20. 14.2's three open items are closed

- **Whether any program's threads carry different values.** They do, and decision 19 answers it. With Steam out of the lists (decision 13), no such thread holds more than 0.27 % of its process's CPU; SteamCMD's nice-10 threads held 74.40 % of the download's.
- **Whether any file has a process that ends while children it started mid-run still run.** None: the five top-level tasks with a spawn table, `make` in four files and `dkms` in one, each wait for their children before they end.
- **Whether any child started mid-run sets a value on itself.** None in the compiled files. In the measured package upgrade `dpkg` and `apt-check` run at nice 19, 2.67 % of the upgrade's CPU; the upgrade is compiled as one task pooled over its processes, and that share is not told apart.

### 21. A census of the desktop's mechanisms comes first

The jobs to measure anew are chosen from a census, not from the list `_dev/TODO.md`'s Backlog holds.

- **Jobs that can be put off.** On the installed system of decision 6, every mechanism the desktop ships that starts a run is recorded — timers, user units, autostart entries, cron jobs — each with the values its unit sets. The candidates are those that run a non-interactive task at the default nice value and policy. Each candidate is run once on the CI runner and its CPU total read.
- **Waited-for jobs.** The candidates are the jobs already measured as ones that can be put off that have a documented way for the user to start the same work. A package upgrade the user types is the first.

Which candidates are measured in full is decided with 인지오 when the census and the single runs are in. No weight a job must have is fixed here.

The choice does not read the combined rule's name list. Each chosen job is recorded as in the list or not. A job that rests on a package the user installed states that as its entry's premise.

### 22. What these sub-tasks hand on

- To sub-task 14.9, the eleven shapes: a file that passes through more than one shape as time goes on; where the focus is while a typed job runs in a shape with no application in front, on the terminal or on nothing; which combinations of a typed job and its two starts become files; the label of the file that marks the index after the user's reset as wanted.
- To sub-task 14.11, the harness: how a late frame is read from the video player's and the video call's records, the game being out; whether a label on a job, with no segment, is enough for the measures; a process is named by its entry, not its `pid`, when files are compared; the tests that read compiled files.
- To sub-task 14.12, the docs: the limits — the architecture of the record differs from the measurements'; a program in the table joins two records; the session's processes that do no work; the terminal's CPU; the threads given no value of their own.
- To sub-task 14.14, the simulator compared with real Linux: a process tree recorded once on x86-64 hardware and set against the arm64 record; the game and Steam.
- To the Phase 14 spec: decision 1's "The existing files' mode labels stay as descriptive tags" and decision 7's "The existing 51 core files stay" amended; the game taken out of decision 11's measures.
- To 인경민: the amended definition of a listed process (decision 8).

## Open items

- A program whose subtree differs between the two records (decision 4) is decided with 인지오 when the comparison shows it. *Closed 2026-12-20 (`_dev/research/jioh/task-14.5-to-14.8-the-datasets-material/README.md`): VS Code, Thunderbird, GIMP and Kdenlive differ; the table carries the measurement record's subtree for each, the processes the desktop record alone holds stated as limits.*
- If a check of the combined rule shows a reading does not see its fact, whether a correction is entered in `docs/daemon/combined-rule.md` §12 is decided with 인지오 then. *Closed 2026-12-20 (`docs/daemon/combined-rule.md` §12): the focus clause's reading corrected — a focus naming a process the `desktop-environment` profile matches names no application.*
- Which census candidates are measured in full (decision 21) is decided with 인지오 when the numbers are in. *Closed 2026-12-27 (`_dev/research/jioh/task-14.5-to-14.8-the-datasets-material/README.md`): the upgrade the user types, the one that brings a kernel, "Back Up Now", `apt-daily` and snapd's refresh of one snap.*
- Whether a library entry no list entry uses is removed from the library is decided as the lists are written. *Closed 2026-12-20 (`dataset/lists.yaml`; `_dev/research/jioh/task-14.5-to-14.8-the-datasets-material/README.md`): `game-task-chain`, `game-client`, `game-download`, `game-download-idle` and `cpu-batch`'s `chrome` spoof binding are removed in sub-task 14.7, with the schema change.*
- The kernel's `pid_max` sentence was read in a local copy at v7.3-rc2. It is read at v7.0 before it enters `docs/references.md`.
- The two package lists are of the images' live filesystems. What the installer's default selection leaves out is read on the installed system.
- Thunderbird is a snap on Ubuntu 24.04. How the measurement run installed it is not checked; decision 4's comparison may show it.
- casper, Canonical's release directories, the kernel's `pid_max` documentation and `tracker3-reset(1)` are not yet in `docs/references.md`. Each is verified against the primary text and entered by the sub-task that writes the document citing it.
