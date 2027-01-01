# LLM-driven scheduling

A desktop runs an application the user is using and, behind it, heavy jobs: some the user is waiting for, some that can be put off. Linux cannot tell which is which and divides the CPU among them alike. This project asks whether a language model can tell — shown the desktop's process tree, its command lines and the window in use — and whether Linux, given nice values for its processes from that reading, then divides the CPU better than the rules shipped today.

The claim, what counts against it and the five questions the experiment answers are in [`docs/research-claims.md`](docs/research-claims.md); the whole account is [`docs/research-proposal.md`](docs/research-proposal.md).

## How the experiment is put together

```
dataset ──► a workload file: a desktop's processes, threads and focus, every time a concrete number
                │
                ├──► daemon: at each change of the process list or the focus, a nice value or a policy
                │            per process, by one of seven conditions ──► a schedule
                │
                └──► simulator: one CPU under Linux's EEVDF, the file played out under the schedule ──► a trace
                                                                                                        │
harness: runs every file under every condition, measures each work from its trace, reports ◄────────────┘
```

The seven conditions: the Linux default; a rule that raises the application holding the focus; the catalogue of per-program priorities CachyOS ships; a rule written with the ground truth's criteria known; the labels themselves; and the language model twice — giving nice values, and naming only the processes that can give way.

## The trees

| Tree | What is there | Whose |
|---|---|---|
| [`dataset/`](dataset/) | the workload dataset: the lists of applications and jobs, the rule that composes 2,809 situations into 5,618 files, the library of measured programs, the compiler, and the manifest the files are held to ([README](dataset/README.md)) | 인지오 |
| [`daemon/`](daemon/) | the seven conditions, from a workload file to a schedule ([README](daemon/README.md)) | 인지오 |
| [`harness/`](harness/) | the runs, the measures and the report ([README](harness/README.md)) | 인지오 |
| `simulator/` | the simulator | 인경민 |
| [`docs/`](docs/) | the prose: the claims, the proposal, the formats the trees pass to one another, the measures, the rules ([index](docs/README.md)) | |
| `_dev/` | the team's tracker, specs and working records | |

## Making a file of the dataset

No built file is kept: the set is 1.86 TB, so the build hashes each file into `dataset/build.manifest.json` and drops it. A file is written when it is wanted and held to its hash:

```sh
pip install -r dataset/tools/requirements.txt    # Python 3.12
python3 dataset/tools/fetch_streams.py           # the recorded threads the compiler replays, 2.6 GB, each verified against its hash
make -C dataset files ONLY=chrome--export--train-terminal--open
```

What each file holds is in `dataset/build.index.json`. The rest is in [`dataset/README.md`](dataset/README.md).

## Licence

The code is under MIT ([`LICENSE`](LICENSE)); the dataset's data and its release assets under CC-BY-NC-SA-4.0 ([`dataset/LICENSE`](dataset/LICENSE)).

New here: [`docs/README.md`](docs/README.md) has the reading order.
