# 14.4 — the primary texts read for the combined rule and their reference entries

Read on 2026-12-19. Every copy is under `sources/` (not committed). Fetched with `curl` or `git clone`, nothing that identifies the reader sent. The quotations of `docs/daemon/combined-rule.md` and of the entries `system76-scheduler`, `uresourced`, `win-qos`, `man-bash` and `baloo` in `docs/references.md`, and of the supplement to `ananicy`, were checked by `sources/direct-scripts/check_quotes.py`: 83 checks, 0 failed. A quotation passes when it is a substring of the copy after whitespace is normalised; `bash.1` has its roff markup removed first, and the Microsoft page its HTML tags. The search that found system76-scheduler, uresourced and Ananicy's `cmdlines`, with its own check of 124 quotations, is `shipped-rules.md`.

## system76-scheduler

Tag `2.0.2`, commit `c403d0144eba88b952f663c52e2fcdb1a6c2f35f`, from `raw.githubusercontent.com/pop-os/system76-scheduler/<commit>/<path>`.

| Copy | SHA-256 |
|---|---|
| `data/config.kdl` | `54570f83e5901a7f337f5720af6d094057eb5628245f52a5f8f2d12c031a3801` |
| `data/pop_os.kdl` | `708bf5fe8bb9b40f351ad0b92aba5b6cb7af84cb0a7f12aaf26867c80baef097` |
| `daemon/src/service.rs` | `3b167b19b35d5c7906a412dbfb3c6f9b23109f426547320d0be84a94baa71f3b` |
| `daemon/src/process.rs` | `38a130c986e1285ac87bf79f180baaa92fd86360f632bb686c0d9e947cd77da3` |
| `daemon/src/main.rs` | `d7a0ffe75051f6e1decde9fca9c57139954264b0b7fd7b68a07cd001ca106709` |
| `debian/postinst` | `da111017a5d0c5e914cbd37170a6b2b4f5da265113aace6d3bc4102b405e1641` |
| pop-os/desktop, branch `master_noble`, commit `4e553003e856cfbfe0c32cadfd666e232c8c2ee9`, `debian/control` | `ca28bf80ef6a29fae7ca820533bd54598fcee9f7f07cfbbdf3f12e915f7efa07` |

- `data/config.kdl` and `data/pop_os.kdl` read whole. The profiles at `config.kdl:29-70`, the exceptions at `:73-90`: six conditions on an ancestor's name and ten names.
- `data/pop_os.kdl`: `recording` 10 names and one wildcard, `games` 8 names and four conditions on an ancestor, `desktop-environment` 8 names, `session-services` two conditions on a parent, `package-manager` 6 names and two wildcards, `batch` 30 names and one wildcard.
- `daemon/src/service.rs` read at lines 48–78 and 540–570: an exception, then the executable's path, then its name (`:51-71`); the process reported as holding the focus and those descended from it given `foreground`, the other processes no rule assigns given `background` (`:550-564`).
- `daemon/src/process.rs` read at lines 150–180: the name matched is the target of `/proc/<pid>/exe` and its basename.
- `daemon/src/main.rs` read at lines 345–372: a new process is scheduled `Duration::from_secs(2)` ahead; the comment says 1 second.
- pop-os/desktop's `debian/control`: `system76-scheduler` at line 259, under the `Recommends:` of line 254, package `pop-desktop` (line 221).
- Not read again by hand: the rest of the daemon's source, Pop Shell, COSMIC's compositor — `shipped-rules.md` A4 to A8.

### Where Pop!_OS installs it

pop-os/iso, commit `8a441114a3332f0409d39bc940f4b149fb896870` (2026-11-11, the head of `master` on 2026-12-19 by GitHub's commit list), from `raw.githubusercontent.com/pop-os/iso/<commit>/<path>`, copies under `sources/direct/pop-iso/`.

| Copy | SHA-256 |
|---|---|
| `config/pop-os/24.04.mk` | `1ddd7924dbd108859a7dda2252f6883fa30215ab6e3425fc144d8dc7bc3ecd18` |
| `config/pop-os/22.04.mk` | `b7d6a7b89411f0a85dea8f8a1a61268249271592887277286830cdf0e8786e71` |
| `mk/chroot.mk` | `2005278612745f568a6e474e19dfea9b1de96187fbb56cb4773238fbb37a69e5` |
| `scripts/chroot.sh` | `e687574bcbe46778f49f93a389dfaf096c5b4dc7155759129b05c45a265257ca` |

- `config/pop-os/24.04.mk:37-41`: `DISTRO_PKGS` is `systemd`, `cosmic-term`, `linux-system76`, `pop-desktop`.
- `mk/chroot.mk:94-105` hands `DISTRO_PKGS` to the chroot script as `INSTALL`; `scripts/chroot.sh:92-96` runs `apt-get install -y ${INSTALL}`. The option `--no-install-recommends` is used in two other places only: for `gnupg software-properties-common` (`mk/chroot.mk:49`) and for the language packages (`scripts/chroot.sh:108`).
- `config/pop-os/24.04.mk:92-100` and `:183-184`: `RM_PKGS`, "Packages to remove from installed system (usually installed as Recommends)". The word `scheduler` occurs in neither `24.04.mk` nor `22.04.mk`.
- `data/apt-preferences` holds pin priorities only.
- pop-os/desktop `debian/control`: branch `master_noble` (commit `4e553003e856cfbfe0c32cadfd666e232c8c2ee9`), `system76-scheduler` at line 259 under the `Recommends:` of line 254, `Pre-Depends: pop-de-cosmic` at line 225; branch `master_jammy`, `system76-scheduler` at line 258 under `Recommends:`, `Pre-Depends: pop-de-gnome`.
- pop-os/shell, branch `master_jammy`, commit `67ef96c36bba6ab7185ecf7ee4984b95f34c2b8a`, `src/scheduler.ts:27-36`: `setForeground` calls `SchedProxy.SetForegroundProcessRemote(pid, …)`.
- Not done: a built image was not opened. Whether `pop-de-gnome` installs Pop Shell was not read.

## uresourced

Tag `v0.5.6`, commit `9ff8be39ed5f27b973990313ba63a1208ccab922`, by `git clone --branch v0.5.6 https://gitlab.freedesktop.org/benzea/uresourced.git`.

| Copy | SHA-256 |
|---|---|
| `data/uresourced.conf.in` | `a0130e45fc8bab6a8bd47eb9b41a3380fb3ad40416e74d35c7b42222b990b7ce` |
| `src/r-app-policy.c` | `1d5f32e7c45fd796fa82ea89af3273b25d8f550bebd382afe98f697246226deb` |
| `meson_options.txt` | `3b433c2b6fa94874e9b7a6e1f96061376f3ab7b25db6d3e85b8daacaaa69b62f` |

- `data/uresourced.conf.in` read at lines 26–47; `src/r-app-policy.c` at 100–111; `meson_options.txt` at 1–4.
- Where Fedora installs it. `uresourced.spec` at rpms/uresourced `rawhide`, commit `78ca1d588167daec1b93c635b9c3b6d1d14e89a2` (SHA-256 `6069c73bcd0805f335992cd4eaac163dedbebda4d0a42a41e1f4ead151db1773`), line 28: `%meson -Dappmanagement=true`. `comps-f44.xml.in` and `fedora-release`'s `90-default.preset` (branch `f44`, commit `818360081645fb80f235036073a01f080cd7eb9d`; SHA-256 `1d41ebae4a396e3c0579aba9db5516e1e412172bacae31ec9ed43b4ddb1ae25f`) in the copies of `../task-9.10-scenarios-timelines/sources/S2-06/`: the group `workstation-product` opens at line 5386 and lists `uresourced` as a default package at 5494; the environment `workstation-product-environment`, "Fedora Workstation", lists the group at lines 5974–5994; the preset enables `uresourced.service` at lines 421–423. The copy of the comps file this task's search fetched from pagure.io is not the file and was not used. Not read: the spec of the `f44` branch; an installed system.
- Not read again by hand: the monitors that find the focus, the audio and the game — `shipped-rules.md` C3 to C6. The reference entry states of them only what the three files above show.

## Microsoft, "Quality of Service"

| Copy | Where | SHA-256 |
|---|---|---|
| the page as 14.3's search fetched it, `../task-14.3-ground-truth-criteria/sources/vendor/ms-qos/page.html` | `learn.microsoft.com/en-us/windows/win32/procthread/quality-of-service` | `530d7153e8c760498dceb4d80cf532c6049152acf5bdbc28c3864f35fcf40ae8` |

- "Last updated on 2025-12-09". The sentence on descendants of window owning processes occurs once.

## bash(1)

| Copy | Where | SHA-256 |
|---|---|---|
| `doc/bash.1`, tag `bash-5.2` | `git.savannah.gnu.org/cgit/bash.git/plain/doc/bash.1?h=bash-5.2` | `601420bfc3b4c2e9eb7fe5f3235ae3574d3cb986cc0687ee7197380c78d49042` |

- "Last Change: Mon Sep 19 11:13:21 EDT 2022". The definition of an interactive shell at lines 280–290, under INVOCATION.
- Ubuntu 24.04 publishes bash 5.2.21-2ubuntu4 (Launchpad's `getPublishedSources` for `noble`, status Published, read 2026-12-19). The man page in that package was not read.

## Baloo

Tag `v5.115.0`, commit `20a64e3402499cb6acfdc1fe608fb0791c5b47cd` (GitLab's tag list for `frameworks/baloo`), from `invent.kde.org/frameworks/baloo/-/raw/v5.115.0/<path>`.

| Copy | SHA-256 |
|---|---|
| `src/file/kde-baloo.service.in` | `4232a5fe6c7c61622513f606f6da4c1f115a2af759c3c31d4aa784b2484c5749` |
| `src/file/baloo_file.desktop.in` | `61850c2ec10da882bc57c33098d8866287cdf76c6a120246acc885c1217f1127` |
| `src/file/main.cpp` | `2032ac1ae875ccc3787167529bc016e51b8f129e1f899c75b62b8d50577326bc` |
| `src/file/priority.cpp` | `cc6ce752ed38c34d2f46c0fd4a06b5b2ddf6ef97112c3ce41c38efb5d2e1c12d` |

- The service file and the autostart entry read whole; `main.cpp` at lines 20–30; `priority.cpp` at 55–100.
- Ubuntu 24.04 publishes `baloo-kf5` 5.115.0-0ubuntu5 (Launchpad's `getPublishedSources` for `noble`, status Published, read 2026-12-19). The package's files and its patches were not read.

## Upstream Ananicy

Commit `1e2cc9a62ba3b6793e59da66aa0039f89e1ad49f`, by `git clone https://github.com/Nefelim4ag/Ananicy.git`.

| Copy | SHA-256 |
|---|---|
| `ananicy.py` | `ffc9975adea5a0eaede09119bcb69cf0579465d93df1b1e1402447a1b0f43882` |

- Read at lines 175–186, 628–636 and 700–730.

## The CachyOS catalogue beside system76-scheduler's list

Read from `../task-9.12-related-work-prose/sources/S3-19/ananicy-rules`, commit `03ef03fbf7e834385377432ccecaedd32e3414bb`, by a script that parses every `.rules` line as JSON: 15 811 names. Of system76-scheduler's 65 names, 20 are in the catalogue. Two carry the opposite direction: `steam`, `games` nice -5 against the catalogue's `Launcher` nice 16, and `heroic`, `games` nice -5 against `Service` nice 10. The catalogue gives `code`, `chrome`, `firefox`, `soffice.bin`, `bash` and `gnome-terminal-server` its type `Doc-View`, nice -4; `melt` and `node` `BG_CPUIO`, nice 16; `ffmpeg` and `blender` `Heavy_CPU`, nice 9. It has no entry for `kdenlive_render`, `HandBrakeCLI`, `python3`, `duplicity`, `cc1`, `zstd`, `dockerd`, `unattended-upgrade` or `gnome-software`. The script was not kept.

## The names in the compiled core workload files

The 129 files of `dataset/build/coreset-single/c*.workload.json`, read on 2026-12-19: among the names of their `arrive` events and `processes` are `unattended-upgr`, `dkms`, `make`, `7z`, `tracker-miner-f`, `kdenlive_render`, `melt-7`, `baloo_file`, `duplicity`, `deja-dup`, `deja-dup-monito`, `python`, `HandBrakeCLI` and `steamcmd`. The script was not kept.
