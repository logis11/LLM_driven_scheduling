# What each source may justify

> Status: normative · Created 2026-08-25 · Updated 2027-01-01

Which kind of source may justify which kind of claim about the dataset, and what each source the dataset cites gives it. It was written again whole on 2027-01-01; the earlier document is at the tag `docs-before-14.12`.

The citation of every source, with its type and its status, is in `../references.md`; an id in code type is an entry there. The sources the dataset derives a value or a structure from are registered in `dataset/sources.yaml`. How the values were measured is in `measurement-overview.md`, and how an entry of the library is specified in `archetype-plan.md`.

## 1. The rule

A source is cited for what it observed or documents, and for nothing beside it. Four kinds of claim are made of the dataset, and each has one kind of source. The letters A, B and C are those of `../references.md`, in the role of each entry; the fourth kind is there the type measurement, and has the letter D here.

| Role | The claim | What may justify it | What may not |
|---|---|---|---|
| A | that something exists: a program, a command, a mechanism that starts a run, a kind of use | the program's or the distribution's own documentation, unit file or source, at a stated version; our record of the installed system, for what it shows; a shipped benchmark that holds the kind of use | none of these says how common it is |
| B | the structure of a program's work, and the form in which it is written down | a published observation of that work, as that a parallel build starts many short-lived processes (`ocallahan-atc17`); an earlier tool that uses the form (`rt-app`) | a value: no number of the dataset comes from another's build or another tool's model |
| C | how people use a computer: how they type, where their focus stays, how often they do a thing | a study that observed people, or a figure a vendor publishes of its users, stated as that source's | a product's documentation, a benchmark, our own measurement: no person is in it |
| D | how a program behaves: its runs, its waits, its wakes, its CPU | our own measurement of that program, `meas-ci` | literature, another tool's model, an estimate |

What no source states is labelled for what it is. In the values a file binds, the linter admits three labels: `design`, `convention` and `arithmetic`. In the rule, `dataset/shapes.yaml`, a comment beside the value says it is design. A value computed from two sources is neither source's own, and is stated as what it is, an estimate.

## 2. What the dataset cites

Three files cite sources: the library, `dataset/archetypes.yaml`; the lists of applications and jobs, `dataset/lists.yaml`; and the rule the files are composed by, `dataset/shapes.yaml`. Between them they cite twenty. The registry of the recordings, `dataset/thread-streams.yaml`, names our own campaigns alone.

### How a program behaves

| Source | What it gives | Where it is cited |
|---|---|---|
| `meas-ci`, our measurement campaigns | every behavioural value of the 32 entries; the whole of each job, its CPU total or its recording; the number of object jobs of the kernel build; the one renderer a tab, observed in Chrome | the library; `bind_source` in the lists; `count_source` in the rule |

A tag names its campaign: `meas-ci:build:2026-09-18`. What such a value claims, and every limit it has, is in `measurement-overview.md` §11.

### How people use a computer

| Source | What it observed | What it gives | Its bound |
|---|---|---|---|
| `swell-icmi14`, SWELL-KW | 25 students and interns at office tasks in a laboratory, on Windows, in 2012, each key with its time and its application | the times of the keys the typed applications were measured under; the 9.1 s the focus stays on a window a job is started in, the median of one stay; the rate of Chrome's page loads, 163.2 an hour of use, a median over sessions | what the keys were is not used, nor where the pointer was. The stay and the rate are this project's computations over the logs |
| `karagiannis-www09` and `mark-chi16` | the mails sent a day by over 100,000 employees of one company; the time a day on e-mail of 40 information workers | the rate of Thunderbird's sends, 5.3 an hour of use: the first's median of about 8 a day over the second's hour and a half | an estimate that joins two studies; neither gives a rate |
| `lafreniere-uwtr09` | the command logs of 211 users of GIMP | the rate of GIMP's unsharp mask, 3.7 an hour of use | an upper bound taken as the value: the filter is not among the twenty commands listed, and the twentieth gives the bound |
| `glam`, Mozilla's published telemetry | the most tabs a Firefox client on Linux had open at once | five tabs, four of them hidden: the median client's 4.67, rounded by this project | Firefox's figure read for Chrome, and the median of a peak, which is high for an instant chosen at random |

What these values bound in the results is stated with the rule, in `building-plan.md`.

### That a run starts as the lists say

A job's label follows from how its run starts, so each start is established by a reference (`ground-truth-criteria.md` §4, what the situation states and what is referenced). Each is cited for existence: the command, the button or the mechanism is there and does what the entry says.

| Start | Sources |
|---|---|
| `make -j8` in the kernel's tree, typed | `gnu-make`, `linux-admin-readme` |
| the training run, typed | `pytorch-examples`, which also names the program measured |
| `7z a`, typed | `7zip` |
| `HandBrakeCLI`, typed | `handbrake` |
| `apt upgrade`, typed, and the module build that follows a new kernel | `apt`, `dkms` |
| Render to File in Kdenlive | `kdenlive`, which also names the program measured, and `kdenlive-manual` |
| Back Up Now in Déjà Dup, and its own weekly backup | `deja-dup` |
| Tracker's index, by its user unit | `tracker-miners` |
| the unattended upgrade and the refresh of the package lists, by their timers | `apt`, `unattended-upgrades` |
| snapd's refresh, on its own schedule | `snapd`, `snap-docs` |

The pairs of jobs the rule keeps out of one file rest on the same programs' source code, read at the versions measured: `apt`, `unattended-upgrades` and `deja-dup`, with the lines in `dataset/shapes.yaml` under `apart`.

What makes a start one that is waited for or one that can be put off is not a claim of these sources. It is the criteria's, from `systemd-special`.

### What a process is called and where it stands in the tree

A process's name, command line, parent, nice value and policy are read from a record of our own: Ubuntu 24.04 installed from Canonical's image in a virtual machine, with each start carried out on it (`dataset/desktop.yaml`; the record is in `_dev/research/jioh/task-14.5-to-14.8-the-datasets-material/`). It justifies what that installed system shows. It justifies no behaviour: no run, wait or CPU total is taken from it. Where the record has no counterpart of a measured process, the command line is the measurement's. How the two are joined, and the limits of joining them, are in `../data-contracts.md` §4, the process table.

### What is this project's

- **Convention**: the eight jobs a build runs at once, `parallelism_cap` (`archetype-plan.md` §3, counts).
- **Design**: the 60 s before the first job and the 600 s of a file with no job (`dataset/shapes.yaml`), and the rest of the timing and of the composition, which `building-plan.md` states.

## 3. What the measurement was driven with

A second group of sources gives the dataset no value. They fix what a program was given to do while it was measured, and an entry's scope names them.

- **Recorded typing**: `swell-icmi14`, above. `dhakal-chi18`, transcription typing, serves one check of how far the response depends on the recording and grounds nothing else.
- **The kind and the settings of an operation**: `pcmark10` and `cpsmark-tbench23`. That a shipped benchmark and a published one hold the operation is a reason to measure it, not evidence of how often anyone does it.
- **Files, films and links**: `mahoney-10gb`, `vrable-fast09`, `hippocamp`, `big-buck-bunny`, `steam-download-stats` and others. Each identifies an input and describes one collection or one week, never a typical home or a typical link.

They are listed with what each fixed in `measurement-overview.md` §4 and §10, how a job resembles real use and the literature.

## 4. Why the dataset is composed and measured

No public trace was found that gives a desktop's process tree with names over time. The nearest data, and what each lacks:

| Data | What it holds | What is missing |
|---|---|---|
| the cluster traces of Google (2011 and 2019) and Alibaba (2018) | the usage of servers and of task instances by window: CPU, cycles and memory accesses per instruction, cache misses, disk | a desktop; a context switch count or a scheduling latency (their schema documents, read in `_dev/research/jioh/task-9.12-related-work-prose/search/S3-traces-datasets.md`, S3-08, the cluster traces) |
| `darpa-optc` | events of process creation with the path of the program, from Windows 10 machines of an instrumented enterprise exercise | personal desktops; Linux |
| `swell-icmi14`, `behacom-dib20` | the application in the foreground over time: by the key in a laboratory, and by the minute on twelve users' own computers, three of them on Linux and one on both | the other processes: the children, and what runs in the background |

The searches are in `_dev/research/jioh/task-9.10-scenarios-timelines/search/S3-traces-datasets.md` and the file named in the table. So the programs are measured one by one, and the files are composed from them by a rule. What is lost by it is that the dataset says nothing of how often a combination occurs (`building-plan.md`).

## 5. What is not used as ground

- **Studies of phones.** One application at a time is in the foreground there, and their figures on switching do not carry to a desktop. `carat-top1000`, whose samples list several running applications, is noted and not used.
- **A catalogue of priorities by name**, `ananicy-rules`. It is what a shipped tool does, and is run as a condition; it says nothing of whether a run is waited for, and no label or value of the dataset rests on it.

## 6. Three forms of citation

The paper keeps three kinds of source apart, by the citation-tier rule of `../references.md`:

1. **Scholarly** — papers and archived preprints, in the bibliography. They may support a claim on what was observed, within the role the entry states. Here: `swell-icmi14`, `karagiannis-www09`, `mark-chi16`, `lafreniere-uwtr09`; and of §3, what the measurement was driven with, `dhakal-chi18`, `cpsmark-tbench23` and `vrable-fast09`.
2. **Deployed systems** — a product's documentation and code, in a footnote with the version and the date read. They support that a thing exists, what the system documents of itself, and a figure it publishes, stated as its own report. Here: every source of a start, and `glam`; and of §3, `pcmark10`, `mahoney-10gb`, `hippocamp`, `big-buck-bunny` and `steam-download-stats`.
3. **Talks, abstracts and news** — in a footnote, their claims the speaker's. The dataset rests on none.

A sentence on how often, how much or how people behave needs the first kind, or the second's own published figure given as such. A sentence on how a program behaves needs our own measurement.
