# 14.9 — the eleven shapes

What sub-task 14.9 read, recorded and measured to compose the dataset's files (`_dev/docs/spec/jioh/task-14.9-the-eleven-shapes.md`). The rule itself is `dataset/shapes.yaml` with `dataset/lists.yaml`, read by `dataset/tools/wlc/compose.py`; what the set holds is in `dataset/README.md`.

## Files

| Path | What |
|---|---|
| `search/operation-rates.md` | how often four operations occur in real use (decision 16) |
| `records/job-two-typed-*.json` | the desktop's processes while two typed jobs run at once, in the terminal application and in VS Code (decision 17) |
| `scripts/run-two-typed.sh` | types the two jobs into the depicted desktop and records them |
| `campaign/editor-typed-build/` | VS Code typed into while a build prints in its built-in terminal (decision 12): the method and the pooled record |

## Two typed jobs at once (decision 17)

Recorded on 2026-12-27 on the depicted desktop, the virtual machine of `../task-14.5-to-14.8-the-datasets-material/README.md`, 15 s after the second job was typed: `make -j8`, then `HandBrakeCLI`.

- **The terminal application.** One `gnome-terminal-server` with two `bash`, one a window, each the parent of the job typed in it.
- **VS Code's built-in terminal.** One terminal host, a `code` process of type `node.mojom.NodeService`, with two `bash`, one a terminal, each the parent of its job.
- Every one of these processes has nice 0 and the policy `normal`.

The compiler lists them so: one terminal process or one host for the file, a shell for each job typed there.

## The pairs left out (decision 8)

Read in the sources of the versions the jobs were measured with (`docs/references.md`, `apt`, `unattended-upgrades`, `deja-dup`); the lines are in `dataset/shapes.yaml`.

**The jobs that run apt.** The spec expected all five to be kept apart. The sources bear out all but one order:

| First | Second | |
|---|---|---|
| the typed upgrade | the unattended upgrade | the typed upgrade holds dpkg's frontend lock to its end; the script finds it taken and ends |
| the typed upgrade | the package lists' refresh | the script's `apt-get check` fails on the same lock, and it ends before it does anything |
| the unattended upgrade | the typed upgrade | the typed upgrade waits for the lock without limit |
| the unattended upgrade | the package lists' refresh | both are runs of `apt.systemd.daily`, which holds one lock for both of its stages and waits for it |
| the package lists' refresh | the unattended upgrade | the same |
| the package lists' refresh | the typed upgrade | **not kept apart**: `apt-get update` takes the lists' lock alone, and about half of the measured run's 8.6 s of CPU is in that stage |

The last is in the dataset: 34 situations. In them the refresh's second half, unattended-upgrade's download stage, runs on beside the typed upgrade; on a real machine it would find the lock taken and end. The recording was made with nothing else running, so this is a limit.

**Déjà Dup's two backups.** The application is one process a session and makes one operation at a time: the second start ends or shows the first. Left out in both orders.

## How long a file is (decision 9)

A file ends at a whole second by which its last job has ended under every policy that leaves no runnable thread waiting beside an idle lane:

- the lead-in, or the latest time a job waits for where that is later;
- the CPU of the jobs and of everything the applications release in the file;
- the most the jobs' own sleeps can add;
- the lane time of the context switches, 2 µs each (`docs/data-contracts.md` §7).

**The sleeps.** From a job's last instant back, one thread at a time holds the end up, and where it was waiting for another, the one that woke it. While that thread is runnable the lane is busy, so the lane idles only while it sleeps. The sleeps count along one such path, not summed over the threads: for the archive, whose 34 threads sleep side by side, 4,876 s in place of 10,041 s in one repeat; for the scheduled backup, 164 s in place of 295 s.

**The switches.** The lane goes to another thread when one blocks, when one wakes, or when one has used its slice, so there are at most twice the starts and blocks of a file and its CPU over the base slice of 700 µs.

The compiler works the bound out again from each compiled file's own programs and fails one it does not hold for. Six small files run on the simulator as it stands (CFS, FIFO and MLFQ; its reading of the new process table is 인경민's to come, so the tables were left out) ended every job inside the file, the closest 0.1 s before the end before the switches were counted.

A file with no job lasts 600 s, the length of a recorded driven phase. It is design.

## The build (2026-12-28)

| | |
|---|---|
| Files | 5,618, of 2,809 situations; no build error |
| Together | 1.86 TB; the median file 167 MB, the largest 3.33 GB (`chrome-call--transcode-terminal--archive-terminal--open`) |
| Length | 74 s (`none--package-lists--alone`) to 22,840 s (`kdenlive--transcode-terminal--archive-editor--open`), the median 2,237 s; 6,882 h of simulated time in all |
| Time to build | 1 h 41 min, 5 worker processes on an M1 Pro |
| Compiled again | 40 files drawn by the inputs' hash, each to the hash the manifest holds |

## Facts the documents rest on

- **Music behind has a window.** The audio player was measured with `--no-video --force-window=yes` (`dataset/tools/meas/probe/appdefs.sh`), so a window was open with nothing drawn in it. The library's scope left the second option out and is corrected. The spec's decision 2 keeps it behind; the ground is that it has no measure, not that it has no window.
- **GIMP out of use.** Its five idle records of 120 s hold no wake at all: it is open behind with its processes listed and no thread.
- **Element's processes** were in the desktop record and not in the compiler's table; one of its seven, the audio service, was not running on the desktop and carries the measurement record's command line.

