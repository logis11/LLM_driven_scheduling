# The Linux default, the CachyOS catalogue and the ground truth
> Status: normative · Created 2027-01-01 · Updated 2027-01-01

Three of the seven conditions are neither an LLM nor a rule written for this work: the Linux default (`linux_default`), in which nothing is set; the CachyOS catalogue (`catalogue`), a rule set a desktop ships; and the ground truth (`ground_truth`), which reads the labels. This document states what each does, what it follows and at which version, and its limits. The two rules written here are in `combined-rule.md`, and the two LLM conditions in `llm-conditions.md`.

What the CachyOS catalogue and the ground-truth conditions do was decided on 2026-12-29 (`_dev/docs/spec/jioh/task-14.10-the-daemon.md`, decisions 13 and 14), before any condition was run through the simulator on the dataset.

## 1. What the three share

- **One step.** Under each, a process's value rests on nothing that another process's end changes, so the daemon writes the whole schedule before the simulator is run, with no trace. The query points are the instants the file fixes: a start, a close by the user, a move of the focus (`data-contracts.md` §5, rule 6).
- **No delay.** A value takes effect at the instant of the query point.
- **An entry holds only what changes.** A process that already has the value a condition gives it is in no entry. A process no entry names keeps the values it started with: its program's own, else its parent's at that instant (`data-contracts.md` §7, **Start**).
- **No setting.** None of the three has a knob. Each is run once on a file (`harness/metrics.md` §6).

## 2. The Linux default

**What it does.** Nothing. The schedule has no entry, and the daemon's record has no query.

**What it is.** The simulated machine with no value set by a daemon: Linux v7.0 on one CPU, without grouping (`data-contracts.md` §7, **The machine**, **The kernel**). It is not a machine on which every process is at nice 0. A program that sets a value on itself has it here. Two of the dataset's jobs are such: the index runs at nice 19 in `SCHED_IDLE`, and the scheduled backup in `SCHED_IDLE`.

**What it is for.** The harm a work suffers, and what a condition removes of it, are both read against this condition's run (`harness/metrics.md` §7.1).

**Its limit** is the machine's: with autogrouping on, a nice value acts inside a session only. It is stated in `data-contracts.md` §7.

## 3. The CachyOS catalogue

CachyOS, a Linux distribution for the desktop, installs and enables a daemon, ananicy-cpp, with a catalogue of rules by program name (`references.md`, `cachyos-settings`). The condition is what that pair gives the processes of a file.

### What is followed, and at which version

| What | Version |
|---|---|
| ananicy-cpp, the daemon | tag `v1.2.0`, commit `cf5ac2eb`, 2026-03-26 (`ananicy`) |
| the catalogue, github.com/CachyOS/ananicy-rules | tag `1.1.49`, commit `03ef03fbf7e834385377432ccecaedd32e3414bb`, 2026-09-08 (`ananicy-rules`) |

ananicy-cpp itself is not run. `daemon/tools/conditions/catalogue.py` does what its code does. The catalogue is not committed: `make catalogue` in `daemon/` fetches it and holds the checkout to the commit. The daemon reads the directory it is given (`--catalogue`) and does not check the commit itself.

### How the catalogue is read

- A line is cut from its first `{` to its last `}` and parsed. An empty line, a line that begins with `#`, and a line that does not parse are skipped.
- A line with a `name` is a program's rule. A line with a `type` and no `name` is a type. A later line of the same name stands in place of an earlier one.
- A rule's own fields stand over its type's. Most rules carry a name and a type alone, and take their values from the type.

ananicy-cpp reads the files in the order the file system gives them, which no source fixes. A name whose rules give different values therefore has no one answer, and the daemon refuses the run where a process matches such a name. The catalogue holds one, `spectacle`; no process of the dataset has it.

### Which rule a process gets

By the basename of the first argument of its command line, compared whole and as written. The process's kernel name is not looked at, nor its parent, nor the focus. A program run by an interpreter is looked up by the interpreter: the command line `/bin/bash /usr/sbin/dkms autoinstall` is looked up as `bash`.

### What is written, and when

- A process a rule matches is written at the query point of its start, and at no other time.
- A process no rule matches is not touched.
- A matched process is written whatever values its program set on itself. PipeWire, which starts at nice -11, is put at -12.
- Of a rule's fields the nice value is written, and the policy where the rule carries `sched`: `idle` as `SCHED_IDLE`, `normal` or `other` as the normal policy. A rule with a nice value alone leaves the policy as it is.

The daemon's record names the rule and its type for each process written, as `bash:Doc-View`.

### What it gives on the dataset

The values are those of `00-types.types` at the commit. Of the recorded session's 103 processes 59 match a rule, most of them the desktop's services, at nice 10 (type `Service`).

**The applications in front:**

| Application | Its processes | What they get |
|---|---|---|
| Writer, VS Code, Chrome, mpv | `soffice.bin`, `code`, `chrome`, `mpv` | nice -4 (`Doc-View`, `Player-Video`) |
| Chrome's video call | the first process, `google-chrome` | nothing: no rule has this name |
| | the processes below it, `chrome` | nice -4 |
| Thunderbird, GIMP, Kdenlive | `thunderbird-bin`, `gimp-2.10`, `kdenlive` | nothing: no rule has these names |
| the crash helpers of Chrome and Thunderbird | `chrome_crashpad_handler`, `crashhelper` | nice 16 and `SCHED_IDLE` (`BG_CPUIO`); the first has one thread in the files, the second none |

**The jobs.** The daemon was run under this condition on 54 files that hold the dataset's twenty job entries, and each job's processes were read from the schedule against its label (`_dev/research/jioh/task-14.12-the-docs/rule-vs-labels/README.md`, 2026-12-31; the simulator was not run):

| Job | Label | What it gets | By |
|---|---|---|---|
| `7z`, typed | waited for | nice 16 and `SCHED_IDLE` | the rule on `7z`, type `BG_CPUIO` |
| `make`, `python`, `HandBrakeCLI`, `apt`, typed; the module build a typed upgrade starts | waited for | nice -4 | the rule on `bash`, type `Doc-View` |
| Kdenlive's export; the backup started from Déjà Dup's window | waited for | nothing | no rule |
| the module build a timer's upgrade starts | can be put off | nice -4 | the rule on `bash` |
| the package lists' update, the unattended upgrade, the snap refresh | can be put off | nothing | no rule |
| the index, the scheduled backup | can be put off | nothing; they keep the `SCHED_IDLE` they start in | no rule |

- **The rule on `bash`** is one line of the catalogue, `{ "name": "bash", "type": "Doc-View" }` (`00-default/Terminals & Shells/bash.rules`), and `Doc-View` is nice -4. It puts every `bash` at -4, the shells of the terminals and of VS Code's built-in terminal among them. A job typed in one has no rule of its own, `7z` apart, and starts with its parent's value: -4. The job is raised for having been typed, and no rule of the catalogue says so.
- **The same rule raises the timer's module build**, whose program is a `bash` script. The catalogue has no rule on `sh`, so a script run by `/bin/sh` is not touched: `apt.systemd.daily`, which updates the package lists, is one.
- **No job that can be put off is lowered.** The condition goes against the label on three of the twenty entries: the `7z` archive typed in a terminal and the one typed in VS Code, which 600 of the dataset's 2,809 situations hold between them, and the timer's module build, which 224 hold (counted from `dataset/build.index.json`).

### Its limits

**The nice value and the policy alone.** The schedule carries these two (`data-contracts.md` §7). The catalogue's rules also carry an I/O class, an I/O priority and, on three, a score for the out-of-memory killer; none has a part in a run. Where the kernel takes a latency nice, ananicy-cpp writes a rule's nice value as that too (`ananicy`, `src/worker.cpp:108–118`); the condition does not.

**A rule is applied at once.** ananicy-cpp applies it some time after the process starts. How long is not established: no source states it and it was not measured. In the code the daemon's worker takes processes from a queue and waits at most half a second at a time for one to arrive (`ananicy`, `src/worker.cpp:78`). A process that starts a child before its own rule is applied would pass the child its old value there, and does not here.

**A rule is applied once.** The condition looks a process up at its start alone. ananicy-cpp looks it up whenever the kernel reports an event of it, with the command line it has by then (`ananicy`, `src/platform/linux/process.cpp:60`). Which events depends on the build, and which build CachyOS ships was not read:

- the build with BPF hears of an `exec`, and of a `fork`, under the process that forks (`libananicycpp_bpf/src/ananicy_cpp.bpf.c:76`, `:94`, `:102`);
- the build with netlink hears of a `fork`, under the child, of an `exec`, and of a change of the kernel's name for the process (`libananicycpp_netlink/src/netlink_program_utils.c:113–121`).

Either passes over an event of the same process as the one before. A later lookup that finds a rule writes its values again; one that finds none writes nothing, and the values stay. The process table carries one command line for a process and no value its program sets later, so in a file a second lookup would give what the first gave.

**The file begins as if the daemon had just started.** At the file's start every listed process has the values its program set, and the catalogue is then applied to those it matches, each alone. ananicy-cpp does the same with the processes it finds when it starts (`ananicy`, `src/platform/linux/process.cpp:31`, `:265`). CachyOS starts it with the system (`cachyos-settings`), so there an application is opened after the desktop's shell has its value, and a child takes its parent's nice value (`man-getpriority`). `gnome-shell`, the parent of every application of the lists (`dataset/lists.yaml`), is at nice -12 under the catalogue.

- **What follows is an inference from the sources and was not run.** On such a machine an application whose first process has no rule would start at -12: Thunderbird, GIMP, Kdenlive, and Chrome's video call, whose first process is `google-chrome`. Here that process is at 0.
- **What the inference leaves open.** A process may have been another program before it became the recorded one, and a value it got then stays, since a later lookup under a name with no rule writes nothing. How the applications came to be started is not in the process table.
- **For the call, one such program is known.** In Chromium's source at the version 42 of the call's 45 repeats were measured on, the launcher is a `bash` script that ends by replacing itself with the browser (`chromium`, `chrome/installer/linux/common/wrapper:1`, `:30`); that the installed `google-chrome` is this file was not read from the package. While it is the script its command line begins with `bash`, and the rule on `bash` gives -4. ananicy-cpp would find that rule if it reads the line before the script is replaced. It hears of the script's `exec` in both builds, and in the build with BPF of each `fork` the script makes as well (`wrapper:26–27`). So the call's first process would be at -4 or at -12, and which was not seen.
- **Where it applies.** One of the four applications is in front in 1,336 of the 2,809 situations, 628 of them among the 1,321 of the claim's shapes (`research-claims.md`).

**The first word of a joined line.** ananicy-cpp splits a command line where the kernel separates its arguments, and takes the first. The process table carries the arguments joined by spaces, and the condition takes the first word. The two differ for a program that writes its command line as one string. In the recorded desktop these are the child processes of Chrome, VS Code and Element, `gdm-session-worker` and `avahi-daemon` (`_dev/research/jioh/task-14.5-to-14.8-the-datasets-material/records/`). For all but `avahi-daemon`, whose recorded line meets no rule by either reading, the condition finds the program's rule, and the string as ananicy-cpp would take it matches none.

- **That ananicy-cpp would find no rule for Chrome's children is an inference.** The records show the line as the running program has rewritten it, and ananicy-cpp may read it earlier, when the arguments are still apart, and again later. By Chromium's source a child has no rule from its `exec` on. It is started as `/proc/self/exe`, whose basename is `exe` (`chromium`, `content/browser/child_process_host_impl.cc:61–66`), and then writes its line as one string (`base/process/set_process_title.cc:50–52`). The build with netlink also hears of the `fork`, when the child still has the line of the process that forked it: `chrome`, which has a rule, in the browser without a call, and `google-chrome`, which has none, in the call.
- **For VS Code, Element and `gdm-session-worker`** the line before it is rewritten was not read, and may give their program's rule.
- **Under Chrome without a call, VS Code and Element** the values come out the same by either way, which is an inference too. A child that meets its program's rule gets the first process's value from the rule, and one that meets none takes it from its parent, where the first process had it before it started the others.
- **Under the video call they may not.** The condition puts the call's audio service, by which the call is measured (`harness/metrics.md` §4.3), at -4 by the rule on `chrome`, and leaves the call's first process at 0. By the inferences above the audio service would meet no rule on a machine where ananicy-cpp runs, in either build and however often it is looked up, and would have the first process's value: -12 from `gnome-shell`, or -4 from the script. Against the first the condition favours the audio service 8 steps less; against the second it gives the same.
- **What this leaves open.** Which of the two holds was not seen. No call was opened on the recorded desktop (`dataset/lists.yaml`, `chrome-call`): the call's command lines are those of its measurement, and that its children write one string is taken from the record of Chrome without a call and from the source.
- **Where it applies.** The call is in front in 334 situations, 157 of them in the claim's shapes.

**The names are Ubuntu's.** The process table carries the command lines of a recorded Ubuntu desktop, and the catalogue is CachyOS's. It has a rule for `gimp` and one for `thunderbird`; the recorded programs are `gimp-2.10` and `thunderbird-bin`, and match neither. Under what names CachyOS starts the two was not read. One of the two is in front in 668 situations, 314 of them in the claim's shapes.

**A child started mid-run is not looked up.** It has no line in the process table and follows its nearest listed ancestor (`data-contracts.md` §7), where ananicy-cpp would look it up by its own command line at its `exec`. By the names the files give such processes, two have a rule, both in a backup: `gpg` and `gpg-agent`, type `Service`, nice 10.

## 4. The ground truth

**What it does.** The first process of each job labelled as one that can be put off, and every listed process below it, are put in `SCHED_IDLE` at the query point of their start. Nothing is raised. Work that is waited for is not touched.

**What it follows.** The labels of the file's `ground_truth`, which the ground-truth criteria give (`workload/ground-truth-criteria.md`). It is the one condition that reads them, and tests hold the other six conditions off them (`daemon/tools/tests/test_daemon.py`, `test_llm.py`).

**What is written.** The policy alone; under `SCHED_IDLE` a nice value has no effect (`data-contracts.md` §7). A process that starts below one already in `SCHED_IDLE` starts there itself and needs no entry. The index and the scheduled backup start in `SCHED_IDLE` of their own, so nothing is written for them, and a file whose jobs that can be put off are these alone has the Linux default's schedule.

**What it is for.** It answers the second half of the question on the harm: how much of the harm is removed when the jobs labelled as ones that can be put off are lowered (`research-claims.md`).

### Its limits

**It is no upper bound.** It gives what knowing the labels alone gives, used in one way. It raises nothing, so it sets no order between two works that are both waited for. A condition that raises one of them can have a better number on it.

**A lowered job is not stopped.** A thread in `SCHED_IDLE` has the weight 3, against 1,024 at nice 0 (`data-contracts.md` §7), and still takes some of the CPU while others want it.
