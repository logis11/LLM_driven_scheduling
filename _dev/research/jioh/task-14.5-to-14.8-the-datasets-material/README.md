# 14.5 to 14.8 — the dataset's material

Research for sub-tasks 14.5 to 14.8 of 인지오's Phase 14 (`_dev/docs/spec/jioh/task-14.5-to-14.8-the-datasets-material.md`). This file holds sub-task 14.5, the desktop record: Ubuntu 24.04 installed from Canonical's arm64 desktop image in a virtual machine, and the whole machine's process tree recorded with nothing opened and with each start carried out (spec decisions 3 to 9 and 21), recorded 2026-12-20. Sub-task 14.6, the lists (spec decisions 10 to 14), is the last section: the jobs' subtrees compared, Tracker's index recorded again, and the starts' references read, 2026-12-20.

## Files

- `records/` — the desktop record, below.
- `scripts/desktop-record/` — the recorder and the readings of the records.
- `scripts/threads-own-values/` — the scripts behind the spec's decision 19 and 20 figures.
- `sources/` (local only, not in git):
  - `casper-1.498/`, `gdm3/` — the spec's decision 6 sources.
  - `manifests/` — `ubuntu-24.04.5-desktop-arm64.manifest` from `https://cdimage.ubuntu.com/ubuntu/releases/24.04/release/` and `ubuntu-24.04.5.1-desktop-amd64.manifest` from `https://releases.ubuntu.com/24.04/`, read 2026-12-20.
  - `meas-jobs/` — one repeat of each job's campaign (14.6), from the releases `dataset/meas-releases.yaml` maps: `meas-build-r4.zip` (`meas-ci:build:2026-09-18`); `meas-background-7z-r1-full.zip` (`2026-09-19`), `…-upgrade-r1-full-36847549673` (`2026-10-01`), `…-dkms-r1-full-36984969195` (`2026-10-02`), `…-tracker-r1-full-37077892756` (`2026-10-02b`), `…-mnist-r1-full-37091275421` (`2026-10-03`), `…-handbrake-r1-full-37109133562` (`2026-10-03b`), `…-kdenlive-r1-full-37124818629` (`2026-10-03c`), `…-dejadup-r1-full-37177612398` (`2026-10-04`), each `meas-ci:background:`; downloaded 2026-12-20 with `gh release download`.
  - `start-docs/` — the primary texts the lists' starts rest on (14.6): `make.1.gz`, `7z.1.gz`, `HandBrakeCLI.1.gz`, `kdenlive.1.gz` and Tracker's `tracker-miner-fs-3.service` copied from the installed system, `README.rst` from its linux-6.6 tree, `HandBrakeCLI-1.7.2-help.txt` the installed binary's `--help`; `kdenlive-renderwidget_ui.ui` and `kdenlive-renderwidget.cpp` from invent.kde.org at commit `f027dc70` (tag `v23.08.5`); `kdenlive-docs-render.html` from `https://docs.kdenlive.org/en/exporting/render.html`; read 2026-12-20.
  - `meas-ci-probes-2026-10-07b/` — the fourteen assets of the GitHub release `meas-ci-probes-2026-10-07b`, the 9.11 class census (`_dev/research/jioh/task-9.11-scheduler-constants/classes/audit.md`, part two), downloaded 2026-12-20 with `gh release download`.

## The installed system

**The image.** `ubuntu-24.04.5-desktop-arm64.iso`, 3 967 463 424 bytes, SHA-256 `2be09ca883921bff6d8e6b0bfbafd13e32436553b7086f33bce3a4c5bad8bd14`, the value of Canonical's `SHA256SUMS` beside it.

**The virtual machine.** QEMU 11.2.0 (Homebrew) on the home machine (Apple M1 Pro), `-machine virt -accel hvf -cpu host`, 4 vCPUs, 6 GiB, UEFI from QEMU's `edk2-aarch64-code.fd`, a 64 GB virtio disk, `virtio-gpu-pci`, a USB keyboard and tablet, user-mode networking. No SPICE channel and no guest agent. The screen is read and the keyboard and pointer driven through QMP (`~/vms/ubuntu-2404-desktop-arm64/vmctl.py`, outside the repository).

**The installation.** The installer's every default, with these entries:

| Screen | Taken |
|---|---|
| Language, accessibility, keyboard | English, none, English (US) — the defaults |
| Internet | wired — the default |
| "An update is available for the installer" | Skip, so the installer is the image's |
| Install or try | Install — the default |
| Type of installation | Interactive — the default |
| Applications | **Default selection** — the default |
| Proprietary software | both unticked — the default |
| Disk | erase disk — the default; no encryption |
| Account | name `Desktop User`, user `desktop-user`, computer `desktop-user-QEMU-Virtual-Machine` (filled in by the installer), password required — the default |
| Time zone | Asia/Seoul — the default the installer found |

Installed with the network up, the installer brought the kernel from the image's `7.0.0-31` to `7.0.0-44`. At the first login the welcome tour was answered Ubuntu Pro: skip (the default), "Help improve Ubuntu": No (the default is Yes).

**The session.** The one the login screen starts: **Wayland** (`loginctl show-session`: `Type=wayland`, `Service=gdm-password`). systemd 255.4-1ubuntu8.18.

**The package list of the installed system** (`records/installed-system-dpkg.tsv`, `records/installed-system-snaps.txt`, read after `openssh-server` and before any program of the lists was installed): 1 496 packages. Of the live image manifest's packages (snaps aside), 319 are not installed: the image's kernel `7.0.0-31` (replaced by `7.0.0-44`), LibreOffice, Thunderbird, Rhythmbox, Totem, Shotwell, Transmission, Remmina, Déjà Dup and `duplicity`, `zfs-zed`, every language pack but English, among them. Installed and not in the manifest: `grub-efi-arm64`, `grub-common`, `shim-signed`, `efibootmgr`, `os-prober`, `mokutil`, the `7.0.0-44` kernel, and `openssh-server` with its two dependencies.

**What was changed for the recording.**

- `openssh-server` installed; every record is read over SSH. The SSH daemon and every process under it are the recorder's and are left out of the table (`tree.py` marks them `[recorder]`). An SSH login starts the user's service manager when no other session has, so every session was logged in at the login screen before the first SSH connection.
- The screen blank and the lock turned off (`org.gnome.desktop.session idle-delay 0`, `org.gnome.desktop.screensaver lock-enabled false`), after `idle-02-nothing-opened` was taken.
- The dock's favourites set to the eight applications and the Terminal, after `idle-02`.
- From `idle-03-focus` on: the extension `scripts/desktop-record/focus-recorder@llmsched`, which runs inside `gnome-shell` and writes the focused window's pid, WM class and application id to `/run/user/1000/focus-recorder` on every change of focus; `org.gnome.shell development-tools` set true (it did not open Introspect's `GetWindows`, which answers "GetWindows is not allowed").

## The recorder

- `snapshot.py` — one snapshot of `/proc`, run in the guest as root: each process's pid, parent, name, command line uncut (`argv`), uid, cgroup, nice, policy, real-time priority, start time, and each thread's tid, name, nice, policy and CPU ticks; the focus line when the extension writes it.
- `record.sh LABEL` — `snapshot.py` over SSH into `records/LABEL.json`, the sessions into `records/LABEL.session.txt`.
- `stop-app-scopes.sh baseline|stop FILE` — stops the scopes a start added, the session's own autostart scopes left.
- `run-typed.sh JOB WHERE` — a typed job typed in a terminal opened from the dock (`terminal`) or in VS Code's built-in terminal opened with Ctrl+\` (`editor`); records at 15 s and 60 s later.
- `poll-unit.sh UNIT LABEL INTERVAL` — starts a system unit and snapshots every INTERVAL seconds while it runs, in the guest.
- `run-as-harness.sh NAME` — a program started as the measurement harness started it, its command line from the class census typed in a terminal (spec decision 7).
- `census.sh` — the census of mechanisms (spec decision 21).
- Readings: `tree.py` (the tree), `chain.py` (a process's ancestors), `terminal-cpu.py` (spec decision 9), `compare.py` (spec decision 4), `names-check.py` (14.4's fourth check).
- 14.6: `poll-index.sh LABEL INTERVAL` — Tracker's index after `tracker3 reset --filesystem`, the miner started by its user unit, snapshotted every INTERVAL seconds until Tracker reports its index complete, in the guest as the desktop user; `meas-procs.py` — a measurement run's processes from its taskstats record; `compare-jobs.py` — spec decision 4 for the jobs; `../start-docs-check.py` — every quotation of the lists' starts checked against its copy.
- 14.8: `poll-process.sh NAME LABEL INTERVAL` — snapshots from the moment a process of that name exists until none has for five seconds; `poll-snap-refresh.sh LABEL INTERVAL` — snapshots while a refresh snapd started by itself runs. Each of 14.8's records was taken from the disk as 14.7 left it, `apt`'s two timers stopped, the typed upgrades and the button in a session logged in at the login screen.

## The records

| Record | What |
|---|---|
| `idle-01-updater-shown` | the session 5 min after login, Software Updater's window open on its own |
| `idle-02-nothing-opened` | the same session 2 min after "Remind Me Later": **the session with nothing opened** |
| `idle-03-focus` | nothing opened, with the focus line |
| `app-NAME-dock-first` | each application's first start from the dock, 30 s after the click |
| `app-NAME-dock-second` | the second start, after the first start's dialogs were answered |
| `app-NAME-dock-focus` | a third start, with the focus line; `app-image-editor-dock-focus-clicked` after a click in GIMP's window; `app-terminal-dock-focus` the Terminal |
| `app-{code,thunderbird,gimp,kdenlive}-as-harness` | spec decision 7's runs |
| `job-JOB-WHERE-{a,b}` | the typed jobs, JOB `build` (`make -j8` in linux-6.6 after `make defconfig`), `mnist` (`python main.py --save-model` in `pytorch/examples` `mnist` at `acc295d`, its venv activated), `archive` (`7z a … linux-6.6 -mmt8`), `transcode` (`HandBrakeCLI -i input.mp4 -o …`, a 60 s 1080p30 file); WHERE `terminal` or `editor` |
| `job-index-unit-{a,b}` | Tracker's index after `tracker3 reset --filesystem`, the miner started by its user unit |
| `job-backup-monitor-{a,b}` | Déjà Dup's weekly backup started by its monitor after login, the last backup set 8 days back |
| `job-upgrade-timer-unit/N` | `apt-daily-upgrade.service` started, its stamps aged, `wget` held one security update behind; snapshots every 0.3 s |
| `job-module-build-timer-unit/N` | the same unit installing the security kernel `7.0.0-44` with `nvidia-dkms-595-open` installed; snapshots every 2 s |
| `job-index-unit-poll/N` | Tracker's index again (14.6), snapshots every 0.5 s until the index is complete, 50 in all |
| `job-typed-upgrade-{terminal,editor}/N` | `sudo apt upgrade` typed in the Terminal and in VS Code's built-in terminal, answered `y` (14.8): 92 packages upgraded and 7 installed, the kernel `7.0.0-56` among them, the NVIDIA module built for it; snapshots every 2 s from `apt`'s start to its end |
| `job-backup-now-button/N` | "Back Up Now" pressed in Déjà Dup's window, opened from the activities search (14.8); snapshots every 0.5 s while a `duplicity` runs |
| `job-apt-daily-unit/N` | `apt-daily.service` started, the lists seven days old (14.8): the lists and 22 packages fetched; snapshots every 0.5 s |
| `job-snap-refresh-poll/N` | the refresh snapd started by itself five minutes after boot (14.8), snapshots every second from its change's start to its end; `tasks.txt`, its tasks beside those of a refresh asked for, and snapd's journal |
| `census.txt` | the census of mechanisms |
| `single-runs.kv` | the single runs of the candidates on the CI runner (sub-task 14.8) |
| `compare/` | `compare.py`'s and `names-check.py`'s outputs; 14.6's `jobs.txt` (`compare-jobs.py`) and `start-docs-check.txt` |

Program versions as installed (`apt`/`snap`, 2026-12-20): LibreOffice 24.2.7, VS Code 1.151.1 (Microsoft's arm64 `.deb`), Thunderbird 161.0 (snap), Google Chrome 159.0.8154.112 (Google's arm64 `.deb`), GIMP 2.10.36, Kdenlive 23.08.5, mpv 0.37.0, Element Desktop 1.12.38 (Element's repository), 7-Zip 23.01, HandBrakeCLI 1.7.2, Déjà Dup 45.2, torch from the PyTorch CPU index, `nvidia-dkms-595-open` 595.112.07.

**The DKMS start.** No kernel newer than the running `7.0.0-44` was published, so the system was taken back: `7.0.0-34`'s signed image and its three meta packages from Launchpad's librarian (`https://launchpad.net/ubuntu/+archive/primary/+files/`, the sources `linux-signed-hwe-7.0` and `linux-meta-hwe-7.0` at `7.0.0-34.34~24.04.1`, superseded in noble-security), its modules and headers from the ports pool; booted into `7.0.0-34`; `7.0.0-44`'s packages purged; then `nvidia-dkms-595-open` installed, which built the module for `7.0.0-34`. The ports snapshot archive answers 401 (`https://snapshot.ubuntu.com/ubuntu-ports/…`).

**Records not kept.** A snapshot at the login screen, taken over SSH before any login: the SSH login had started the user's service manager. The first round of dock starts in the first session, after the scope stopper had stopped the session's autostart scopes with the application's. The first 7z runs, whose input ended before the first snapshot. The first upgrade runs, whose stamps were fresh or whose snapshots missed it.

## Findings

### The session with nothing opened (spec decision 8)

`idle-02-nothing-opened`: 109 processes with a command line, 6 of them the recorder's, **103** left. The values a unit or a program sets, the rest nice 0 and normal:

| Process | Process value | Threads whose value differs |
|---|---|---|
| `systemd-journald` | nice -1 | |
| `rtkit-daemon` | nice 1 | one thread `SCHED_RR` 99, one nice 0 |
| `pipewire`, `wireplumber`, `pipewire-pulse` | nice -11 (`pipewire -c filter-chain.conf`: 0) | `pw-data-loop` `SCHED_RR` 20; `module-rt` and others nice 0 |
| `gnome-shell` | 0 | `KMS thread` `SCHED_RR` 20; `gnome-s:disk$0` `SCHED_BATCH` nice 19 |
| `tracker-miner-fs-3` | nice 19, `SCHED_IDLE` | |

No process is there only because the machine is virtual. `spice-vdagent`, in the default selection, is started by its autostart entry at login and exits at once: "vdagent virtio channel /dev/virtio-ports/com.redhat.spice.0 does not exist, exiting". With nothing opened, `anacron`, `unattended-upgrade-shutdown`, `update-notifier` and `snapd-desktop-integration` run.

### The architectures (spec decision 7)

**The session's processes.** The two live images' manifests differ by 11 packages arm64 alone holds and 42 amd64 alone holds. Of these, three ship a unit (the package's file lists at `packages.ubuntu.com/noble`): `grub-common` (`grub-common.service`, `grub-initrd-fallback.service`), `thermald` (`thermald.service`) and `usb-creator-common` (a D-Bus system service), all amd64's. The installed arm64 system holds `grub-common` as well, so the live manifests do not tell the installed systems apart; `thermald` is Intel's thermal daemon and `usb-creator-common` D-Bus-activated.

**A program's subtree.** One difference is of the architecture: the linux-6.6 `defconfig` build on arm64 compiles device trees (`dtc`), which x86-64's does not, and DKMS's compiler runs as `aarch64-linux-gnu-gcc-13`.

**The command lines.** Lines that carry the architecture's directory: `/usr/lib/aarch64-linux-gnu/…`, `/usr/libexec/gcc/aarch64-linux-gnu/13/cc1`, `aarch64-linux-gnu-gcc-13`.

### The applications from the dock

Every application's first process is a child of `gnome-shell`: `systemd` → `systemd --user` → `gnome-shell` → the application, its cgroup `app-gnome-<desktop id>-<pid>.scope` (Chrome's, VS Code's and Element's moved to `app-<app id>-<pid>.scope`; Thunderbird's `snap.thunderbird.thunderbird-<uuid>.scope`). The Terminal is the exception: the dock's click reaches `gnome-terminal-server` over D-Bus, and its parent is `systemd --user`.

An X11 client (LibreOffice, GIMP, Kdenlive) starts `Xwayland` and `mutter-x11-frames` under `gnome-shell` on demand. Chrome's `chrome_crashpad_handler` and Thunderbird's `crashhelper` are children of `systemd --user`, outside the application's subtree. Element's window did not show in the virtual machine; its processes run.

First starts differ from the second only by their dialogs: LibreOffice's "Tip of the Day", Thunderbird's account set-up (shown at every start while no account is set), Chrome's "Additional Terms of Service", "Welcome to Google Chrome" (usage statistics unticked) and sign-in (stayed signed out).

### Each program's subtree against its measurement record (spec decision 4)

The measurement side is the 9.11 class census's dry job of the same program (`classes.tsv`: pid, ppid, name, every thread's nice and policy, the command line cut at 200); the desktop side `app-NAME-dock-second`. `compare/NAME.txt` holds each comparison.

| Program | Result | What differs |
|---|---|---|
| LibreOffice Writer | confirmed | |
| Chrome | confirmed but a thread | `chrome:disk$0` `SCHED_BATCH` nice 19 on the desktop |
| mpv | confirmed but a thread | `mpv:disk$0` `SCHED_BATCH` nice 19 on the desktop |
| Element | confirmed but a thread | `element:disk$0` `SCHED_BATCH` nice 19 on the desktop |
| VS Code | differs | measurement: `git`, `gsettings`, `exe`; desktop: `copilot-runtime`, `dconf`, `code:disk$0` `SCHED_BATCH` nice 19 |
| Thunderbird | differs | measurement: `crashreporter`, `Chroot Helper`; desktop: `Isolated Web Content` ×2, the thread `AudioIP~allback` `SCHED_RR` |
| GIMP | differs | the name: `gimp` against `gimp-2.10`; measurement: `file-png` |
| Kdenlive | differs | measurement: `kdenlive_render` ×4; threads: measurement `SDLHotplugALSA` nice 19, desktop `PulseHotplug` nice 19 and `SDLAudioP2` nice -15 |

The `disk$0` threads are Mesa's shader-cache thread, which the desktop's GL context starts and the measurement venue (Xvfb, `--disable-gpu`) did not.

Started again as the harness started them (spec decision 7, `compare/NAME-as-harness.txt`):

- GIMP: the name is `gimp` and the tree `gimp` → `script-fu` as measured; `file-png`, the plug-in that loads the image and exits, is missing. The architecture is not the cause; the name follows the start (the dock's `Exec=gimp-2.10`).
- VS Code: still differs as above. The desktop's is 1.151.1, the measured 1.138.0.
- Thunderbird: only `thunderbird-bin` and `crashhelper`; the measured `RDD Process` and `WebExtensions` are missing. The desktop's is 161.0, the measured 156.0.1.
- Kdenlive: started with `kdenlive /tmp/project.kdenlive`, a 20 s 1080p30 clip on its timeline, and rendered from the Render dialog at its default, MP4-H264/AAC. The measured `kdenlive_render` ×4 are `kdenlive_render preview-chunks …`, the timeline's preview renders, children of `kdenlive`; the render here is `kdenlive_render delivery /usr/bin/melt-7 <playlist> --pid <kdenlive's pid>`, started detached: `systemd --user` → `kdenlive_render` → `melt-7`, not a descendant of `kdenlive`. The architecture is not the cause; the difference is which render runs. The thread values differ by the venue's sound: the runner had no sound server.

The four were typed one after another in one Terminal window, the dock's click raising the open window; each comparison reads its own program's subtree.

**What the table carries** (decided with 인지오, 2026-12-20). For VS Code, Thunderbird, GIMP and Kdenlive the table carries the measurement record's subtree, its processes and threads; a process with a counterpart in the desktop record carries that counterpart's command line (spec decision 5), GIMP's root `/usr/bin/gimp-2.10` with it. Stated as limits: the processes the desktop record alone holds — VS Code's `copilot-runtime` and `dconf`, Thunderbird's two `Isolated Web Content` — and the versions, VS Code 1.151.1 against 1.138.0 and Thunderbird 161.0 against 156.0.1. The threads whose values differ from their process's — the `disk$0` threads, Thunderbird's `AudioIP~allback`, Kdenlive's `PulseHotplug` and `SDLAudioP2` — take spec decision 19.

The session's processes against the session campaign (`meas-session-session-r96`): `pipewire`, `wireplumber` and `pipewire-pulse` agree but one thread; `gnome-shell`'s, `systemd --user`'s and `dbus-daemon`'s children differ by what the campaign's job ran over its logins (a headless shell, the first-login tour, Nautilus, `Xwayland`).

### The typed jobs (spec decisions 9 and 11)

| Start | Chain above the job |
|---|---|
| a terminal application | `systemd` → `systemd --user` → `gnome-terminal-server` → `bash` → the job; cgroup `app-org.gnome.Terminal.slice/vte-spawn-<uuid>.scope` |
| an editor's built-in terminal | `systemd` → `systemd --user` → `gnome-shell` → `code` → `code --type=utility --utility-sub-type=node.mojom.NodeService …` → `/usr/bin/bash --init-file /usr/share/code/resources/app/out/vs/workbench/contrib/terminal/common/scripts/shellIntegration-bash.sh` → the job; cgroup VS Code's scope |

The job's own processes at nice 0 and normal in both. The built-in terminal's shell is a descendant of the editor.

The terminal's CPU over 60 s while the job runs (`terminal-cpu.py`, threads alive in both snapshots; the editor's figure is every VS Code process but the job's subtree, its own idle work included):

| Job | `gnome-terminal-server` | VS Code |
|---|---|---|
| `make -j8` | 0.77 s, 1.27 % of one CPU | 6.27 s, 10.37 % |
| `python main.py --save-model` | 0.15 s, 0.25 % | 2.19 s, 3.62 % |
| `7z a … -mmt8` | 0.11 s, 0.18 % | 1.49 s, 2.46 % |
| `HandBrakeCLI` | 0.19 s, 0.31 % | 2.10 s, 3.47 % |
| no job, the terminal open (`job-none-WHERE`) | 0.00 s, 0.00 % | 1.65 s, 2.73 % |

Less its idle, VS Code's CPU while it draws a job's output is about 7.6 % of one CPU under `make -j8`, about 0.9 % under the training, 0.7 % under the transcode and none under 7z. The terminal application's CPU is stated as a limit. VS Code is measured with `make -j8` typed in its built-in terminal in sub-task 14.8 (decided with 인지오, 2026-12-20).

### The jobs a mechanism starts

| Job | Chain | Values |
|---|---|---|
| Tracker's index | `systemd --user` → `tracker-miner-fs-3`, cgroup `background.slice/tracker-miner-fs-3.service` | nice 19, `SCHED_IDLE`, set by the program: the unit sets `Nice=0`, `CPUSchedulingPolicy=0` |
| Déjà Dup's weekly backup | `systemd --user` → `deja-dup --backup --auto` → `duplicity … incremental …` → `gpg … --symmetric`, cgroup the monitor's scope `app-gnome-org.gnome.DejaDup.Monitor-<pid>.scope`; the monitor (`/usr/libexec/deja-dup/deja-dup-monitor`) a child of `gnome-session-binary`, started 120 s after login (`X-GNOME-Autostart-Delay=120`) | `deja-dup` `SCHED_IDLE`, set by the monitor, which runs `chrt --idle 0 ionice -c3 deja-dup --backup --auto` (`docs/references.md`, `deja-dup`); inherited |
| The unattended upgrade | `systemd` → `apt.systemd.daily install` → `apt.systemd.daily lock_is_held install` → `unattended-upgrade` → `unattended-upgrade` → `dpkg --configure --pending`; `… unattended-upgrade` → `sh` → `update-motd-updates-available` → `apt-check`; cgroup `apt-daily-upgrade.service` | `apt-check` nice 19; the first `unattended-upgrade`'s main thread nice 19 in snapshots 2 to 7 and 0 from 8 on |
| DKMS after the kernel | `… dpkg --configure --pending` → `linux-headers-7.0.0-44-generic.postinst configure` → `run-parts … /etc/kernel/header_postinst.d` → `dkms_autoinstaller start 7.0.0-44-generic` → `dkms autoinstall --kernelver 7.0.0-44-generic` → `dkms` ×3 → `make -j4 …` → … → `aarch64-linux-gnu-gcc-13` → `cc1` | nice 0, normal |

`apt.systemd.daily install` runs a stage only when its stamp under `/var/lib/apt/periodic/` is older than its period; the runs here aged the stamps by three days.

### The census of mechanisms (spec decision 21)

`census.txt`, read after the programs of the lists were installed; a unit or entry is the desktop's when its package is in `installed-system-dpkg.tsv` or a snap's own. Added by the programs: `deja-dup`'s monitor entry, three KDE user services with Kdenlive (`plasma-kactivitymanagerd`, `plasma-kded`, `plasma-kglobalaccel`), `/etc/cron.daily/google-chrome` with Chrome.

The desktop's system timers and the values their services set:

| Timer → service | Nice | I/O class | Calendar |
|---|---|---|---|
| `anacron` | 0 | best effort | hourly 07–23:30 |
| `apport-autoreport` | 0 | best effort | |
| `apt-daily` | 0 | best effort | 06:00, 18:00 |
| `apt-daily-upgrade` | 0 | best effort | 06:00 |
| `dpkg-db-backup` | 0 | best effort | daily |
| `e2scrub_all` | 0 | best effort | Sunday 03:10 |
| `fstrim` | 0 | best effort | Monday |
| `fwupd-refresh` | 0 | best effort | hourly |
| `logrotate` | **19** | best effort | daily |
| `man-db` | **19** | **idle** | daily |
| `motd-news` | 0 | best effort | 00:00, 12:00 |
| `snapd.snap-repair` | 0 | best effort | 05, 11, 17, 23:00 |
| `sysstat-collect`, `sysstat-summary` | 0 | best effort | every 10 min; 00:07 |
| `systemd-tmpfiles-clean` | 0 | **idle** | |
| `ua-timer` | 0 | best effort | |
| `update-notifier-download`, `update-notifier-motd` | 0 | best effort | ; Sunday 06:00 |

No unit sets a CPU policy. The user timer: `launchpadlib-cache-clean`, nice 0. Cron: `/etc/crontab` runs `/etc/cron.{daily,weekly,monthly}` through anacron (`cron.daily`: `0anacron apport apt-compat dpkg logrotate man-db sysstat`), `/etc/cron.d/` `anacron`, `e2scrub_all`, `sysstat`, each a no-op under systemd. 38 autostart entries in `/etc/xdg/autostart`. The single runs on the CI runner are in sub-task 14.8's section.

### 14.4's four checks (`docs/daemon/combined-rule.md` §10)

1. **The shell of an editor's built-in terminal.** A descendant of the editor (above). Its line, `/usr/bin/bash --init-file <path>`, is an interactive shell's by §4's reading when `--init-file`'s argument is read as an option's argument; read as a word that is not an option, it is not. Corrected 2026-12-20: §4 states the options that take an argument, `--init-file` among them (`docs/daemon/combined-rule.md` §12).
2. **The chain of an application started from the dock.** It passes through no system service: every application's chain reaches the root through `systemd --user`.
3. **Whether a process holding the focus is not the root of its application.**
   - LibreOffice: the focused process is `soffice.bin`; the application's first process, `oosplash`, is its parent, not its descendant.
   - With nothing opened, the desktop's icons window (DING, `gjs … ding.js`) holds the focus and Mutter reports `gnome-shell`'s pid for it. Every application started from the dock is a descendant of `gnome-shell`. Corrected 2026-12-20: a focus naming the compositor names no application (`docs/daemon/combined-rule.md` §12).
   - The Terminal: the focused process is `gnome-terminal-server`, every shell and typed job its descendant. VS Code: `code`, its built-in terminal's shells and jobs its descendants.
   - VS Code, Thunderbird, Chrome, Kdenlive, mpv: the focused process is the application's first process. GIMP: after a click in its window. Element: its window did not show.
4. **Whether the names of the rule's list match the lines** (`compare/names-check.txt`). Matched by the command line's first word: `pipewire`, `pipewire-pulse`, `wireplumber`, `gnome-shell`, `dpkg`, `dpkg-deb`, `fwupd`, `packagekitd`, `7z`, `make`, `gcc`, `tracker-miner-fs-3`, `deja-dup`, `gnome-session-binary`, `gvfsd`, `rtkit-daemon`, `systemd`. Matched only by the kernel's name: `apt-check` (first word `python3`), `dpkg-preconfigure` (`perl`), `update-initramfs` (`sh`), `systemd` as pid 1 (`/sbin/init`). Matched by neither: DKMS's compiler, `aarch64-linux-gnu-gcc-13` (kernel name `aarch64-linux-g`), against `gcc`. Chrome's, VS Code's and Element's child processes write their command line as one string with spaces in `/proc/<pid>/cmdline`, its first word read by splitting at spaces.

## Sub-task 14.6, the lists

The lists are `dataset/lists.yaml`: ten applications and thirteen jobs.

### The jobs' subtrees against their measurement records (spec decision 4)

14.5 compared the applications; the jobs are compared here (decided with 인지오, 2026-12-20). The measurement side is one repeat's taskstats record, a row per task at its exit with its tid, parent, process, comm, nice and policy (`sources/meas-jobs/`); the desktop side the union of the job's snapshots under the same root name. A snapshot holds only the processes alive at its instant, so a short-lived process the measurement holds can be missing from it; a name the desktop holds and the measurement does not is a difference. `records/compare/jobs.txt` holds each comparison.

| Job | Result | Names the desktop alone holds, and other differences |
|---|---|---|
| the build | confirmed | `dtc`, arm64's device-tree compiler (above) |
| the training | confirmed | none; one `python` process, 7 threads on the 4-vCPU machine against 1 measured under the one-CPU pin |
| `7z`, `HandBrakeCLI` | confirmed | none |
| the export | confirmed | none; `kdenlive_render` → `melt-7`, its parent the reaper in both (pid 1 on the runner, `systemd --user` on the desktop) |
| Tracker's index | confirmed | none; the miner → `tracker-extract-3 --socket-fd 3`, both nice 19 and `SCHED_IDLE`; `gst-plugin-scanner` in the measurement alone |
| Déjà Dup's backup | confirmed | none; `deja-dup` → `duplicity` → `gpg`, `SCHED_IDLE`; Mesa's `deja-du:disk$0` and `disk$1` threads, nice 19 and no CPU, in the measurement alone |
| the unattended upgrade | confirmed | `http`, apt's download method: the measurement's install stage had the packages fetched |
| DKMS | confirmed | the compiler, `aarch64-linux-gnu-gcc-13` against `x86_64-linux-gnu-gcc-13` |

The values agree throughout: every process nice 0 and normal but those a program or unit sets, `apt-check` at nice 19 in both.

**Tracker's index recorded again.** `job-index-unit-a` and `-b` held the miner alone. `poll-index.sh job-index-unit-poll 0.5` emptied the index and started the user unit; the 34th snapshot holds `tracker-extract-3` as the miner's child, nice 19 and `SCHED_IDLE`; the index was complete after 30 s.

### The starts and their references

Every quotation checked by `scripts/start-docs-check.py` against its copy in `sources/start-docs/` (`records/compare/start-docs-check.txt`: 17 found, none missing). Entered in `docs/references.md`: `gnu-make`, `linux-admin-readme`, `7zip` and `kdenlive-manual`; `pytorch-examples`, `handbrake`, `kdenlive`, `deja-dup`, `apt`, `unattended-upgrades`, `dkms` and `tracker-miners` extended to the starts; each the lists cite registered in `dataset/sources.yaml`.

- The manual page Ubuntu 24.04 ships for HandBrakeCLI is of 0.9.8 ("October 2012"). The help of the installed 1.7.2 binary is cited.
- 7-Zip 23.01's manual page names 22.01 in its header.
- The Kdenlive manual online is of 26.12. The button at 23.08.5, "Render to File", and what its click starts are read in the source at the tag.
- Tracker's user unit is installed `WantedBy=gnome-session.target`: the session's start starts it.

### Decided with 인지오 (2026-12-20)

- The library entries no list entry uses — `game-task-chain`, `game-client`, `game-download`, `game-download-idle` and `cpu-batch`'s `chrome` spoof binding — are removed from the library in sub-task 14.7, with the schema change; the commit before the removal is tagged (spec decision 16). The four session entries stay for the session's processes (spec decision 8).
- The jobs' subtrees are compared in 14.6 (above).
- The three core files that bind mpv under another name — `c5-t4` (`video-playback-`, `audio-stream-he`), `c5-t5` (`qzvd`, `xkrr`), `c6-alias` (`baloo_file`, `tracker-miner-f`) — do not stay: no desktop record holds a start of mpv under those names.

### The core files that stay (spec decision 15)

39 of the 51 (written 38 at first; corrected in 14.7). Out: the eight with the game or Steam (`c1-gaming`, `c2-p2a`, `c2-p2a-idle`, `c2-p2b`, `c3-evening`, `c4-gaming`, `c6-dual`, `c7-gaming`), `c6-spoof`, and the three above. `c1-idle` holds the session's processes alone: no application and no job.

## Sub-task 14.8, the new measurements

### The single runs (spec decision 21)

Each candidate run once on the CI runner, its unit's `ExecStart` as `records/census.txt` holds it, by `dataset/tools/meas/background/mechanisms.sh` (run 52046308990, 2026-12-27); the record is `records/single-runs.kv`. The runner drew an Intel Xeon Platinum 8573C, not the campaigns' EPYC 7763: the machine gate stopped the three jobs before it (run 52046127848), and this one ran with no gate. The totals are for size alone and are no value of the library. The packages' candidates ran in the default layer's chroot, installed at 2026-07-27T00:00Z with the archive at 2026-07-28T00:00Z, `package-upgrade`'s day.

| Candidate | CPU total | Elapsed |
|---|---|---|
| snapd's refresh of one snap, Firefox from its ESR channel to the latest | 18.84 s (`snapd.service` 18.29 s, the `snap` command 0.55 s) | 49.5 s |
| `apt-daily`, the lists and four packages fetched | 11.06 s | 44.8 s |
| `fwupd-refresh` | 1.16 s (`fwupd.service` 1.07 s) | 1.5 s |
| `update-notifier-motd` | 0.33 s | 1.0 s |
| `ua-timer` | 0.12 s | 0.1 s |
| `apport-autoreport` | 0.10 s | 0.1 s |
| `session-migration` | 0.09 s | 0.1 s |
| `update-notifier-download` | 0.07 s | 0.1 s |
| `sysstat-summary`, `fstrim`, `dpkg-db-backup`, `anacron`, `e2scrub_all`, `snapd.snap-repair`, `systemd-tmpfiles-clean`, `sysstat-collect`, `xdg-desktop-portal-rewrite-launchers`, `launchpadlib-cache-clean`, `xdg-user-dirs-update`, `motd-news` | under 0.04 s each | under 1 s |
| the user's `apt update`, after `apt-daily` fetched the lists | 1.65 s | 3.2 s |
| the user's `apt upgrade`, the same four packages as `package-upgrade` | 20.77 s | 21.4 s |

- snapd's refresh is not in `records/census.txt`: snapd starts it by itself, with no timer, unit or cron job of its own. snapd runs at nice 0 and the normal policy (`records/idle-02-nothing-opened.json`; its unit has `Nice=-5` commented out). The run here was the user's command `snap refresh`, which hands the work to the daemon; a refresh snapd starts itself was not run.
- `apt-daily` ran on a layer with no package lists, so it read every list; a desktop that updated the day before fetches fewer.
- Not run: `ubuntu-report`, which posts a report to Canonical; Chrome's `cron.daily` script; `gsd-housekeeping` and `update-notifier`, which stay in the session.

### The waited-for counterparts

- The upgrade: the user's `apt upgrade`, above.
- The backup: the "Back Up Now" button (`data/ui/OverviewPage.ui:34`, action `app.backup`) calls `backup_full(false)` in the running `deja-dup` process (`app/main.vala:375-403`, tag 45.2); the automatic backup calls the same function with `true`. The button's run does not pass `chrt --idle 0 ionice -c3`, which `run_deja_dup` alone adds (`libdeja/CommonUtils.vala:107-137`). The automatic run's CPU total is 165.668 s (`incremental-backup`).
- The module build: the hook runs it whenever a kernel's headers are configured, so an `apt upgrade` the user types that brings a kernel starts it.
- Tracker's index: none; `tracker3 reset` does not start the miner again (spec decision 14).

### The campaign

The five jobs measured in full, chosen with 인지오 on 2026-12-27: the upgrade the user types, the upgrade the user types that brings a kernel, "Back Up Now", `apt-daily` and snapd's refresh. The method is `campaign/method.md`.

| Job | Library entry | Repeats | CPU total |
|---|---|---|---|
| `apt upgrade` the user types | `package-upgrade-typed` | 11 | 24.110 s ±1.86 % |
| the module build after it | `module-build-orchestrator-typed`, `module-compiler-child-typed` | 21 | 223.497 s ±1.51 % |
| "Back Up Now" | `incremental-backup-button` | 12 | 214.400 s ±0.80 % |
| `apt-daily` | `package-lists-update` | 24 | 8.617 s ±3.79 % |
| snapd's refresh | `snap-refresh` | 9 | 8.645 s ±1.32 % |

"Back Up Now" and snapd's refresh replay their recorded threads; the others are compiled from their tables. The raw records are the release `meas-ci-background-2026-12-27`, the threads `threads-incremental-backup-button-2026-12-27` and `threads-snap-refresh-2026-12-27`.

### VS Code while a build prints

The method is `campaign/editor-terminal/method.md`; the entry `code-editor-build-output`, which replays its recorded threads, written by `campaign/editor-terminal/library_entry.py`. 30 repeats: 6.73 % of one CPU over the build, ±1.5 %, against 0.5 % with the terminal open and nothing running.

- About 44 % of it draws nothing: while the terminal prints, VS Code reads its processes' CPU at most once every 5 s (`src/vs/platform/terminal/node/childProcessMonitor.ts`, tag 1.138.0) with `ps` and `cpuUsage.sh`, which runs `cat` once per process. These processes are joined into one thread of the terminal's host.
- The desktop record's 7.6 % is another machine's, its build on several CPUs, and leaves `cpuUsage.sh` out.
- Not measured: typing while a build prints.
- `campaign/lone-replay/editor_build.py` compiles the entry with the build typed in its terminal: the editor's CPU is the record's over the same slice, and the build stands under the terminal's host.

The raw records are the release `meas-ci-interactive-2026-12-27`, the threads `threads-code-editor-build-output-2026-12-27`.

### The starts on the desktop

| Job | Chain | Values |
|---|---|---|
| The typed upgrade, in a terminal | `systemd --user` → `gnome-terminal-server` → `bash` → `sudo` → `sudo` → `apt upgrade` → `dpkg` → … | nice 0, normal, every process |
| The typed upgrade, in an editor | `systemd --user` → `gnome-shell` → `code` → `code` → `bash` → `sudo` → `sudo` → `apt upgrade` → `dpkg` → … | nice 0, normal, every process |
| The module build after it | `… apt upgrade` → `dpkg` → `linux-headers-7.0.0-56-generic.postinst` → `run-parts` → `dkms_autoinstaller` → `dkms` ×4 → `make` → … → `cc1` | nice 0, normal |
| "Back Up Now" | `systemd --user` → `deja-dup --gapplication-service` → `duplicity` → `gpg`, cgroup `session.slice/dbus.service` | nice 0, normal |
| `apt-daily` | `systemd` → `apt.systemd.daily update` → `apt.systemd.daily lock_is_held update` → `apt-get` → `http`, `https`, `gpgv`, `store`; `… lock_is_held update` → `unattended-upgrade --download-only` → `http` | nice 0, normal; `apt-check` nice 19, and `unattended-upgrade` nice 19 in some snapshots, as it raises its own while it calculates |
| snapd's refresh | `systemd` → `snapd` → `apparmor_parser`, `systemctl`; the download and most of the work in `snapd` itself | nice 0, normal |

- The module build is the same chain from `dpkg` on whether the user typed the upgrade or `apt-daily-upgrade.timer` started it; what differs is above `apt`.
- Déjà Dup's window is started by the session bus, so its command line is `deja-dup --gapplication-service`; the measurement starts it as `deja-dup`.
- `apt-get upgrade` keeps a new kernel back, as it installs no new package; `apt upgrade` installs it (apt(8)).
- snapd refreshed the App Center alone, where `snap refresh --list` offered four more snaps 40 s later: the store may answer a scheduled request with the revision installed (`campaign/method.md` §8).
