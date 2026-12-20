# 14.4 — The combined rule

Sub-task 14.4 of 인지오's Phase 14 (`_dev/docs/spec/jioh/phase-14-the-pivot.md`, decision 10), decided on 2026-12-19: the combined rule, the hand-written condition the LLM is compared with, written and fixed before the dataset is built. It moves the Phase 14 spec's decision 10 (decision 22 hands the amendment on).

Sources read for these decisions, on 2026-12-19: system76-scheduler at tag `2.0.2` (commit `c403d014`), its shipped `data/config.kdl` and `data/pop_os.kdl` and its daemon's source; uresourced at `v0.5.6`; KDE Plasma's `kwin`, `plasma-workspace`, `plasma-desktop` and `powerdevil` at `v6.8.4`; upstream Ananicy at commit `1e2cc9a6`. The record is `_dev/research/jioh/task-14.4-the-combined-rule/search/shipped-rules.md`, its quotations checked by script against the copies read. Read again by hand against the copies: system76-scheduler's `daemon/src/service.rs:550-564`, `daemon/src/main.rs:345-368`, `data/config.kdl` and `data/pop_os.kdl`. Also read: the CachyOS catalogue at commit `03ef03fb` beside system76-scheduler's list; the program names of the compiled core workload files; `docs/references.md`, the entries `deja-dup` and `kdenlive`.

## Scope

- What the rule may hold and what it reads (decisions 1 to 3).
- The clauses and their order (decisions 4 to 12).
- The values: the knobs, the settings, how the most favourable setting is chosen, when an answer takes effect (decisions 13 to 16).
- Where the rule and the ground-truth criteria part (decision 17).
- The whole-app focus rule, what fixing means, the document, the conditions (decisions 18 to 21).
- What 14.4 hands on (decision 22).

Out of scope: the lists of applications and jobs (sub-task 14.6); the daemon's implementation of the conditions (sub-task 14.10); the measures and the report (sub-task 14.11); the wording of the limits in the paper's documents (sub-task 14.12).

## Locked decisions

### 1. The strongest rule a person can write, each clause stating what it rests on

The combined rule may be written with the ground-truth criteria known, and reads whatever the snapshot shows. Each clause states what it rests on: a shipped tool where one does it, design where none does.

### 2. A process's value is decided from its own line, its ancestors and the focus

The rule decides a process's value from that process's line — its name, its command line, the nice value and policy its program sets on itself — from the ancestors above it in the chain of parents, and from which process holds the focus. No clause reads whether another, unrelated process is present. The four shipped tools read stay within this: system76-scheduler, ananicy-cpp, upstream Ananicy and uresourced.

### 3. The rule answers every listed process from one snapshot

At each query point the rule takes one snapshot and gives a value to every listed process. What it answered at earlier query points is not used. A name entry applies to the process of that name alone; a clause reaches a process's descendants only where it is stated to read ancestors. system76-scheduler works so: it writes a profile to every process no rule of its own matched (`daemon/src/service.rs:550-564`).

### 4. The order of the clauses

For each process, the first clause that applies decides:

1. the exception (decision 5);
2. the origin clause (decisions 6 and 7);
3. the name clause, an entry with command-line words before an entry of the name alone (decisions 8 to 11);
4. the focus clause (decision 12);
5. the default.

The name clause before the focus clause is system76-scheduler's order. The origin clause before the name clause is design: it rests on the ground-truth criteria, "A label belongs to one run of a job, not to the program" (`docs/workload/ground-truth-criteria.md` §1).

### 5. The exception: a process that set its own values is not touched

A process whose line carries a nice value or a policy, and every descendant of it, is given nothing by the rule. It rests on system76-scheduler's shipped exceptions, the processes started under `nice`, `chrt`, `ionice`, `taskset`, `schedtool` and `gamemoderun` (`data/config.kdl:73-79`). Reading the exception from the values a line shows, where system76-scheduler reads the ancestor's name, is design.

### 6. The origin clause raises a process with an interactive shell among its ancestors

"Started from a terminal" is read as: an interactive shell is among the process's ancestors. An interactive shell is a process whose name is a shell's and whose command line carries no `-c` and no script. Where a chain holds both a system service and an interactive shell, the interactive shell decides. No shipped tool read raises a job started from a terminal; the clause is design, resting on the criteria's "a command typed".

*Amended 2026-12-19: `bash(1)` at 5.2 was read — "An interactive shell is one started without non-option arguments (unless -s is specified) and without the -c option, whose standard input and error are both connected to terminals (as determined by isatty(3)), or one started with the -i option." A shell whose command line carries `-i` is also read as interactive. Whether its input is connected to a terminal is not in the snapshot.*

### 7. The origin clause lowers a process under the system's service manager

A process is lowered when its chain reaches the root without passing an interactive shell and without passing the user's service manager. A process under the user's service manager is not touched by the origin clause and is left to the name clause. It rests on system76-scheduler's profile for `/system.slice/*`; reading it from the chain of parents, where system76-scheduler reads the cgroup path, is design.

### 8. The name list's base is system76-scheduler's shipped list

The base is system76-scheduler's list at tag `2.0.2`, `data/pop_os.kdl` and `data/config.kdl`, taken whole. The CachyOS catalogue is not joined to it and stays a condition of its own. What the snapshot does not carry is left out of the base: the conditions on a cgroup path, the system's services being read by decision 7, and the profile for the processes attached to PipeWire.

*Amended 2026-12-19: the base's exceptions, the processes system76-scheduler does not touch (`data/config.kdl:73-90`: ten names, `systemd`, `dbus` and `rtkit-daemon` among them, and the processes descended from `chrt`, `gamemoderun`, `ionice`, `nice`, `taskset` and `schedtool`), are part of the base taken whole. They stand in the name clause, and a process one of them names is not touched. Its `foreground` and `background` profiles are also left out, the focus being read by decision 12.*

### 9. The base is changed by additions under three conditions, and nothing is removed

A name is added only where all three hold: the program is known when the rule is fixed, being in the existing core files; its runs carry one label however a run starts; a reference states that. The direction follows the label: raised for waited for, lowered for one that can be put off. Each change is written with its reason and marked design. No name of the base is removed.

Candidates, each entering only when the third condition is verified: `kdenlive_render` and `melt-7`, raised (`docs/references.md`, `kdenlive`); `baloo_file`, lowered.

*Amended 2026-12-19: `kdenlive_render` enters, raised. `baloo_file` enters, lowered: Baloo at 5.115.0 ships a user service that places it in `background.slice` with `CPUWeight=1`, and the program lowers its own priority as it starts (`docs/references.md`, `baloo`). `melt-7` does not enter: the `kdenlive` entry states that the render dialog starts `kdenlive_render`, and no reference read states that every run of `melt-7` is such a render.*

### 10. The command-line clause is pairs of a name and words

An entry is a name and a set of words; it applies to a process of that name each of whose words equals one element of its command line exactly. This is upstream Ananicy's `cmdlines` (`ananicy.py:177-185`, `630-634`). An entry enters under decision 9's three conditions. One candidate: `deja-dup` with `--backup` and `--auto`, lowered (`docs/references.md`, `deja-dup`).

### 11. A name is matched against the command line's first word, then against the process name

An entry is compared whole with the basename of the first word of the command line; failing that, its first 15 characters are compared with the process name, which the kernel cuts at 15. The base's wildcards apply to both. This is ananicy-cpp's order without the step the snapshot does not carry, the executable's path. system76-scheduler matches the executable's path; the difference is design.

### 12. The focus clause raises the process holding the focus and all its descendants

"The application holding the focus" is the process holding the focus and every listed process below it in the chain of parents. It rests on Microsoft's Quality of Service page — "Processes which directly own a window (or are descendants of window owning processes) are assigned a QoS level according to their visibility and focus state" — and on system76-scheduler (`daemon/src/service.rs:550-564`).

### 13. Three knobs: front, raised, lowered

| Knob | Given to |
|---|---|
| front, F | the focus clause's processes; the base's raising profiles — sound server, recording, games, desktop environment |
| raised, R | the processes the origin clause raises; the added names labelled waited for |
| lowered, L | the processes the origin clause lowers; the base's lowering profiles; the added entries labelled as ones that can be put off |

The default is nice 0. The base's own numbers per profile are not used; only each profile's direction is taken. Placing the base's raising profiles under F is design.

### 14. The settings

F and R each take 0, -5, -10, -15 and -20; L takes 0, 5, 10, 15, 19 and `SCHED_IDLE`: 150 settings. The range is Linux's (`docs/references.md`, `man-getpriority`) and one step of nice is a factor of about 1.25 in weight (`man-sched`); the grid itself is design.

If the 150 cannot be run, the settings are cut to 27, all among the 150: F and R each 0, -10 and -20; L 10, 19 and `SCHED_IDLE`.

### 15. The most favourable setting is chosen per situation

In each situation the LLM is compared with the setting at which the rule does best in that situation.

### 16. A rule's answer takes effect at the query point

The combined rule's values take effect at the instant of the query point, with no delay.

### 17. Where the rule and the ground-truth criteria part

| Case | What the rule does |
|---|---|
| a user's request a daemon carries out (PackageKit) | the daemon is under the system's service manager and is always lowered; the run the user asked for is not told apart |
| a task an application runs on its own | untouched where it set its own values; lowered where the list holds its name or its pair; otherwise it follows the focus as a descendant of the application |
| a job the user starts inside an application | the list's value where the list holds its name; otherwise it follows the focus |

### 18. The whole-app focus rule uses the same definition and values

The whole-app focus rule condition gives F to the process holding the focus and all its descendants (decision 12) and leaves the rest at the default. It takes F at -5, -10, -15 and -20, the most favourable chosen per situation (decision 15), and uses the exception (decision 5) and the answer's time (decision 16). It is written as a section of the combined rule's document.

### 19. What fixing means

Fixed: the fact each clause reads, the order of the clauses, the name list and the conditions for adding to it, the knobs and the settings, the unit by which the most favourable setting is chosen.

Open to correction: how a fact is read from a line of the snapshot, and only where a recorded process tree shows the reading does not see the fact. Each correction is written in the document with its date, its reason and the record that showed it. After any condition is first run on the dataset, nothing is corrected.

The document states, per clause, the fact it reads and how the fact is read from a line, apart.

### 20. The rule is written in `docs/daemon/combined-rule.md`

A new document, status normative, entered in `docs/README.md`. It holds, per clause, the fact read, how it is read and what it rests on; the order; the name list whole as a table, with the base's tag and SHA-256 and each change with its reason; the knobs, the settings and the rule for cutting them; the unit of choice; the whole-app focus rule's section; the record of corrections.

`docs/references.md` gains or supplements entries for system76-scheduler, uresourced, Microsoft's Quality of Service page, `bash(1)` and upstream Ananicy's `cmdlines`, each verified against the primary text before it is entered.

### 21. Seven conditions stand

system76-scheduler as shipped is not made a condition. It is the base of the name list and what clauses rest on.

### 22. What 14.4 hands on

- To sub-tasks 14.5 to 14.8, the dataset's material: four checks against the recorded process trees — whether the shell of an editor's built-in terminal shows as a descendant of the editor, and the form of its command line; whether the chain of an application started from the dock passes through a system service; whether any process holding the focus is not the root of its application; whether the list's names match the lines. The jobs are chosen without regard to the name list, and each chosen job is recorded as in the list or not.
- To sub-task 14.10, the daemon: the list file a program reads, and a test that it equals the document's table; the combined rule does not return a process that put itself in `SCHED_IDLE` to the normal policy; the CachyOS catalogue condition, where writing only the matched processes is ananicy-cpp's way, and the time its answers take.
- To sub-task 14.11, the harness: the report compares the LLM with each rule condition, and does not claim the combined rule is the strongest in every situation; what "does best" means where a situation has more than one scored work, fixed before any run.
- To sub-task 14.12, the docs: the limits — the rule reads one process, its ancestors and the focus, and no clause pairs two programs; the controlling terminal, the cgroup and the executable's path are not read; the command-line clause holds one entry; the opponent is the upper bound of 150 rules and answers with no delay; the settings cut to 27, if they are. For the related work: system76-scheduler's shipped list lowers `make`, `gcc`, `cargo`, `rustc` and `tar` by name to nice 19 and `SCHED_IDLE`.
- To sub-task 14.13, the end check: whether the 150 settings can be run.
- To the Phase 14 spec: decision 10's paragraph on the combined rule amended by these decisions.

## Open items

- `bash(1)`'s definition of an interactive shell is not read against the primary text; it is read before the document is written. *Closed 2026-12-19: read at tag `bash-5.2`, entered as `man-bash` (decision 6's amendment).*
- Baloo's documentation is not read; `baloo_file` enters the list only if decision 9's conditions hold. *Closed 2026-12-19: Baloo's source read at tag `v5.115.0`, entered as `baloo` (decision 9's amendment).*
- Whether Pop!_OS's default installation holds system76-scheduler is not established: the `pop-desktop` metapackage recommends it. In COSMIC's compositor at the commit read, no call that reports the focus was found. *Closed 2026-12-19: Pop!_OS's image build installs `pop-desktop` with its recommended packages and does not remove system76-scheduler afterwards (pop-os/iso at `8a441114`), and the package's own script enables the service. Pop!_OS's published 22.04 and 24.04 installer images were opened: in both the package is installed and its service enabled, the installed list equal to the tag's; in the 22.04 image Pop Shell is installed, enabled by default and holds the call that reports the focus; in the 24.04 image no file but the scheduler's own program holds that call's name. The images were booted: on 22.04 the focused application and the processes under it ran at nice 0 and the other applications at nice 6, the values swapping when the focus moved; on 24.04 the focus changed no nice value, while system services ran at nice 12 and a process named `make` under `SCHED_IDLE`. That no call reporting the focus was found in COSMIC's compositor stands (`docs/references.md`, `system76-scheduler`).*
- Whether Fedora Workstation installs uresourced by default is not established. *Closed 2026-12-19: Fedora 44's package group `workstation-product` lists it as a default package, the Fedora Workstation environment holds that group, Fedora's presets enable its service, and Fedora's spec builds the per-application part. Fedora's published 44 Workstation image was opened: the package is installed, its service enabled, the `[AppBoost]` values set, and the installed program holds the per-application part. The image was booted: the application holding the focus had a CPU weight of 300 and the others 100, the two swapping when the focus moved; the installed version is 0.5.4, the source read 0.5.6 (`docs/references.md`, `uresourced`).*
- The quotations of the search record not read again by hand are checked again as each enters `docs/references.md`. *Closed 2026-12-19: the entries `system76-scheduler`, `uresourced`, `win-qos`, `man-bash` and `baloo` and the supplement to `ananicy` state only what was read again; 102 quotations checked by script (`_dev/research/jioh/task-14.4-the-combined-rule/search/primary-reads.md`).*
