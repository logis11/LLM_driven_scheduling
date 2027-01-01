# The combined rule
> Status: normative · Created 2026-12-19 · Updated 2027-01-01

The combined rule (종합 규칙) is the hand-written condition the LLM is compared with: the rules a person can write, joined. It sees the snapshot the LLM sees (`data-contracts.md` §5) and gives each process a nice value or a policy. This document also fixes the whole-app focus rule (§9). Both were fixed on 2026-12-19, before the dataset they are run on is built; §10 states what fixing means.

## 1. What the rule is

- The rule is the strongest a person can write. It is written with the ground-truth criteria (`workload/ground-truth-criteria.md`) known, and reads whatever the snapshot shows.
- Each clause states what it rests on: a shipped tool where one does it, design where none does.
- A process's value is decided from three things: its own line — `name`, `cmdline`, and the `nice` and `policy` its program sets on itself; its ancestors, the processes above it in the chain of `ppid`; and which process holds the focus. No clause reads whether another, unrelated process is present.
- At each query point the rule takes one snapshot and decides every listed process. What it decided at earlier query points is not used.
- A value takes effect at the instant of the query point, with no delay.

## 2. The clauses and their order

For each listed process, the first clause that applies decides.

| Order | Clause | What the process gets |
|---|---|---|
| 1 | the exception (§3) | nothing: it is not touched |
| 2 | the origin clause (§4) | R, or L |
| 3 | the name clause (§5) | F, R or L by its entry, or nothing where the entry is an exception |
| 4 | the focus clause (§6) | F |
| 5 | none | the default, nice 0 and the normal policy |

F, R and L are the rule's three knobs (§7). A process that is not touched keeps the values it started with (`data-contracts.md` §7, **Start**).

What the order rests on: the name clause before the focus clause is system76-scheduler's order (`references.md`, `system76-scheduler`). The origin clause before the name clause is design. It rests on the ground-truth criteria: "A label belongs to one run of a job, not to the program and not to the application that holds it" (`workload/ground-truth-criteria.md` §1).

## 3. The exception

**The fact read.** The process's program set a nice value or a policy on itself, or the process descends from one whose program did.

**How it is read.** The process's line, or the line of any of its ancestors, carries `nice` or `policy`.

**What it rests on.** system76-scheduler's shipped configuration lists processes it does not touch, those started under `nice`, `chrt`, `ionice`, `taskset`, `schedtool` and `gamemoderun` among them (`system76-scheduler`). Reading the exception from the values a line shows, where system76-scheduler reads an ancestor's name, is design.

The rule never returns a process that put itself in `SCHED_IDLE` to the normal policy.

## 4. The origin clause

### Raised: a job started from an interactive shell

**The fact read.** An interactive shell is among the process's ancestors.

**How it is read.** An ancestor's line is an interactive shell's when both hold:

- its `name` is `bash`, `sh`, `dash`, `zsh`, `fish`, `ksh`, `tcsh` or `csh`;
- its `cmdline`, after the first word, has no `-c` and no word that is not an option or an option's argument; or has `-i`.

An option's argument is the word after `--init-file` or `--rcfile`, and the word after `-o`, `+o`, `-O` or `+O` when that word does not begin with `-` or `+` (`references.md`, `man-bash`) (corrected 2026-12-20, §12).

The second is `bash(1)`'s definition, as far as a command line shows it: "An interactive shell is one started without non-option arguments (unless -s is specified) and without the -c option, whose standard input and error are both connected to terminals (as determined by isatty(3)), or one started with the -i option." (`references.md`, `man-bash`). Whether a shell's input is connected to a terminal is not in the snapshot. Applying bash's definition to the other shells is design.

**The value.** R.

**What it rests on.** Design. No shipped tool read raises a job for being started from a terminal. The clause rests on the ground-truth criteria: a run is waited for when the user's action, "a command typed", asks for that work (`workload/ground-truth-criteria.md` §3).

### Lowered: a process under the system's service manager

**The fact read.** The process runs under the system's service manager: its chain of parents reaches the root without passing an interactive shell and without passing the user's service manager.

**How it is read.** The root is the process whose `ppid` is `null`. The user's service manager is a process whose `name` is `systemd` and whose `cmdline` carries `--user`. The root and the user's service manager are not themselves under the clause.

**The value.** L.

**What it rests on.** system76-scheduler's shipped profile for the system's services, every process whose cgroup is under `/system.slice` (`system76-scheduler`). Reading it from the chain of parents, where system76-scheduler reads the cgroup path, is design.

Where a chain holds both a system service and an interactive shell — a shell opened over `ssh` — the interactive shell decides, and the process is raised.

A process under the user's service manager with no interactive shell among its ancestors is not decided by the origin clause.

## 5. The name clause

### The base

The base is the list system76-scheduler ships at tag `2.0.2`: `data/config.kdl` (SHA-256 `54570f83e5901a7f337f5720af6d094057eb5628245f52a5f8f2d12c031a3801`) and `data/pop_os.kdl` (SHA-256 `708bf5fe8bb9b40f351ad0b92aba5b6cb7af84cb0a7f12aaf26867c80baef097`) (`references.md`, `system76-scheduler`). It is taken whole. The numbers each profile carries there are not used; a profile gives its direction alone.

| Profile | Shipped as | Entries | Here |
|---|---|---|---|
| `sound-server` | nice -15 | `pipewire`, `pipewire-pulse`, `jackd`, each shipped as a path under `/usr/bin` and matched here by its basename | F |
| `recording` | nice -9 | `amsynth`, `easyeffects`, `jamesdsp`, `jitsi`, `mumble`, `obs`, `teams`, `wireplumber`, `zoom`, `bitwig-studio`; names matching `Bitwig*` | F |
| `games` | nice -5 | `lutris`, `steam`, `heroic`, `itch`, `vrcompositor`, `vrdashboard`, `vrmonitor`, `vrserver`; a process with an ancestor named `steam`, `lutris`, `heroic` or `itch` | F |
| `desktop-environment` | nice -3 | `cosmic-comp`, `gnome-shell`, `i3wm`, `kwin`, `sway`, `Hyprland`, `gamescope`, `Xorg` | F |
| `session-services` | nice 9 | a process whose parent is named `gnome-session-binary` or `gvfsd` | L |
| `package-manager` | nice 15, `SCHED_BATCH` | `apt`, `dpkg`, `flatpak`, `fwupd`, `packagekitd`, `update-initramfs`; names matching `apt-*` or `dpkg-*` | L |
| `batch` | nice 19, `SCHED_IDLE` | `7z`, `7za`, `7zr`, `ar`, `boinc`, `c++`, `cargo`, `clang`, `cmake`, `cpp`, `FAHClient`, `FAHCoreWrapper`, `fossilize-replay`, `g++`, `gcc`, `gradle`, `javac`, `ld`, `lld`, `make`, `mold`, `mvn`, `ninja`, `rust-analyzer`, `rustc`, `sbuild`, `tar`, `tracker-miner-fs-3`, `unrar`, `zip`; names matching `sbuild-*` | L |
| exceptions | not touched | `chrt`, `dbus`, `dbus-broker`, `gamemoderun`, `ionice`, `nice`, `rtkit-daemon`, `systemd`, `taskset`, `schedtool`; a process with an ancestor named `chrt`, `gamemoderun`, `ionice`, `nice`, `taskset` or `schedtool` | not touched |

Left out of the base, the snapshot not carrying what they read:

- the conditions on a cgroup path: `session-services`' two, and `system-services`, nice 12, whole. The system's services are read by §4.
- the `pipewire` profile, nice -6, given to the processes attached to PipeWire as the daemon finds them at run time.
- the `foreground` and `background` profiles, nice 0 and nice 6. The focus is read by §6.

### The changes

A name is added only where all three hold:

1. the program is known when the rule is fixed: it is in the existing core workload files;
2. its runs carry one label however a run starts;
3. a reference states that.

The direction follows the label: R for waited for, L for one that can be put off. No name of the base is removed. Each change is design.

| Added | Here | What states the label |
|---|---|---|
| `kdenlive_render` | R | Kdenlive's render dialog starts it: the run is the render the user asked for (`references.md`, `kdenlive`) |
| `baloo_file` | L | KDE's file indexer, started by the session through a shipped service whose unit places it in `background.slice` with `CPUWeight=1`, or through a shipped autostart entry; the program lowers its own priority as it starts (`references.md`, `baloo`) |
| `deja-dup` with the words `--backup` and `--auto` | L | Déjà Dup's monitor starts the backup that is due with these words (`references.md`, `deja-dup`) |

Considered and not added: `melt-7`, the program `kdenlive_render` runs. No reference read states that every run of it is a render the user asked for.

### An entry with words

An entry may carry a name and a set of words. It applies to a process of that name each of whose words equals one element of the process's command line exactly. This is the `cmdlines` field of upstream Ananicy (`references.md`, `ananicy`). An entry with words is looked up before an entry of the name alone; that order is design.

The list holds one such entry, `deja-dup` with `--backup` and `--auto`. No other program of the list is told apart by its words: what a command line says beyond the program's name is otherwise read by §4 alone, of a shell and of the user's service manager. On the dataset the one entry decides no process: the scheduled backup is started in `SCHED_IDLE`, so the exception (§3) comes first.

### How a name is matched

**How it is read.** An entry is compared whole with the basename of the first word of `cmdline`. Failing that, the entry's first 15 characters are compared with `name`, which the kernel cuts at 15. A wildcard applies to both. An ancestor's or a parent's name is matched the same way. The words of an entry with words are compared with the words of `cmdline` after the first.

**What it rests on.** ananicy-cpp's order — the basename of the first argument, untruncated, then the executable's basename, then the kernel's name (`references.md`, `ananicy`) — without the executable, which the snapshot does not carry. system76-scheduler matches the executable's path (`system76-scheduler`); matching the first word of the command line in its place is design.

### Where the name clause decides

The origin clause standing before it, the name clause decides the processes under the user's service manager that no interactive shell started: the applications, their children and the user's services.

## 6. The focus clause

**The fact read.** The process belongs to the application holding the focus.

**How it is read.** The process is the one the snapshot's `focus` names, or a descendant of it. A `focus` naming a process that an entry of the `desktop-environment` profile matches (§5, "How a name is matched") names no application, and no process is under the clause (corrected 2026-12-20, §12).

**The value.** F.

**What it rests on.** Microsoft's Quality of Service page: "Processes which directly own a window (or are descendants of window owning processes) are assigned a QoS level according to their visibility and focus state" (`references.md`, `win-qos`). And system76-scheduler, which gives its `foreground` profile to the process reported as holding the focus and to every process descended from it (`system76-scheduler`).

## 7. The knobs and the settings

| Knob | Given by |
|---|---|
| front, F | the focus clause; the base's `sound-server`, `recording`, `games` and `desktop-environment` |
| raised, R | the origin clause's interactive shell; the added names labelled waited for |
| lowered, L | the origin clause's system services; the base's `session-services`, `package-manager` and `batch`; the added entries labelled as ones that can be put off |

Placing the base's four raising profiles under F, not R, is design.

A setting is one value for each knob.

| Knob | Values |
|---|---|
| F | 0, -5, -10, -15, -20 |
| R | 0, -5, -10, -15, -20 |
| L | 0, 5, 10, 15, 19, `SCHED_IDLE` |

That is 150 settings. A number is a nice value under the normal policy. `SCHED_IDLE` is the `idle` policy of `data-contracts.md` §7. At 0 a knob's clauses still decide their processes, and give them the default.

What the values rest on: the range of a nice value is -20 to 19 (`references.md`, `man-getpriority`), and one step is a factor of about 1.25 in weight (`man-sched`), so five steps are a factor of about 3.05. The shipped tools' own values are of that size: system76-scheduler sets the focused application 6 steps above the rest, and uresourced gives it a CPU weight of 300 against 100 (`system76-scheduler`, `uresourced`). The grid itself is design.

**If the 150 cannot be run.** The settings are cut to these 27, all among the 150: F and R each 0, -10 and -20; L 10, 19 and `SCHED_IDLE`.

## 8. The setting the LLM is compared with

In each situation — one workload file — the LLM is compared with the setting at which the rule does best in that situation. The setting can differ from one situation to the next.

What "does best" means where a situation has more than one scored work is fixed with the measures (`harness/metrics.md`), before any run.

## 9. The whole-app focus rule

The whole-app focus rule is the focus clause alone. A process the exception (§3) covers is not touched. The process holding the focus and its descendants (§6) get F. Every other process gets the default.

F takes -5, -10, -15 and -20, and the LLM is compared with the most favourable per situation (§8). A value takes effect at the query point, with no delay.

## 10. What fixing means

Fixed on 2026-12-19:

- the fact each clause reads;
- the order of the clauses;
- the name list, and the conditions for adding to it;
- the knobs and the settings;
- the unit by which the most favourable setting is chosen.

Open to correction: how a fact is read from a line of the snapshot — each paragraph above headed **How it is read** — and only where a recorded process tree shows that the reading does not see the fact. A correction is entered in §12 with its date, its reason and the record that showed it. After any condition is first run on the dataset, nothing is corrected.

## 11. What the rule does not read

- The controlling terminal of a process, its cgroup and the path of its executable: the snapshot carries none of them. system76-scheduler reads the cgroup and the executable's path.
- Whether another process is present. A clause that pairs two programs — a daemon raised while its client holds the focus — is not written.
- Which run of a daemon the user asked for. PackageKit's daemon runs under the system's service manager whether the user pressed the button or a timer started the run, and is lowered in both.
- How a job started inside an application was started. An export the user pressed and a check the application runs on its own both descend from the application; the name clause decides those it names, and the rest follow the focus.

## 12. Corrections

### 2026-12-20 — the focus clause, a focus on the compositor

**The correction.** §6's reading: a `focus` naming a process the `desktop-environment` profile matches names no application, and no process is under the clause. The whole-app focus rule (§9) reads the focus by §6 and takes the correction with it.

**The reason.** On Ubuntu 24.04's GNOME session, with no window of an application open, the desktop's icons window (the `ding@rastersoft.com` extension's `gjs` process) holds the focus, and Mutter reports `gnome-shell`'s pid as that window's owner. Every application started from the dock is a child of `gnome-shell`. Read as written, the clause took the focus on the desktop for a focus on `gnome-shell` and raised every application and every process under them. The fact the clause reads, the process belonging to the application holding the focus, holds for none of them.

Where a compositor other than `gnome-shell` owns a window that holds the focus, applying the correction to the profile's other entries is design.

**The record that showed it.** The desktop record of sub-task 14.5, `_dev/research/jioh/task-14.5-to-14.8-the-datasets-material/records/idle-03-focus.json` and `app-image-editor-dock-focus.json`: the focus line `1725 gjs com.rastersoft.ding`, pid 1725 the process `/usr/bin/gnome-shell`; each `app-*-dock-*.json`, every application's first process a child of `gnome-shell`.

### 2026-12-20 — the origin clause, an option's argument

**The correction.** §4's reading of an interactive shell states which words are an option's argument: the word after `--init-file` or `--rcfile`, and the word after `-o`, `+o`, `-O` or `+O` when that word does not begin with `-` or `+`.

**The reason.** The shell of VS Code's built-in terminal is `/usr/bin/bash --init-file /usr/share/code/resources/app/out/vs/workbench/contrib/terminal/common/scripts/shellIntegration-bash.sh`. Read with its path as a word that is not an option, it is no interactive shell, and the jobs typed in it are not raised; read with its path as `--init-file`'s argument, it is one. bash(1) states `--init-file file` and `--rcfile file` (`references.md`, `man-bash`). `-O` and `+O` take a shopt option that may be left out, and `-o` and `+o` an option name; taking the next word as their argument only when it is not itself an option is design.

**The record that showed it.** The desktop record of sub-task 14.5, `_dev/research/jioh/task-14.5-to-14.8-the-datasets-material/records/job-*-editor-a.json`: each typed job's parent the shell above.
