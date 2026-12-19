# Shipped Linux desktop tools that set a process's CPU priority from the focused window, from how the process was started, or from its name and command line

Access date for every source: 2026-12-19. Every quote below (lines starting with `>`) was copied from the locally fetched copy named in the line before it, at the file lines named there, and machine-checked against those lines (whitespace-normalised substring match; see "Verification" at the end). Code is quoted with its whitespace collapsed onto one line. Nothing here is from memory. Where a source does not state something, that is said.

Layout of each record: metadata (project, pinned tag or commit, URL, SHA-256, local copy, what was read); then "Matches on", "Values set", "Two rules matching one process", "Where it ships". Local copies are relative to `_dev/research/jioh/task-14.4-the-combined-rule/`. Files fetched with curl are listed with HTTP status and SHA-256 in `sources/fetch-log.tsv`; repositories fetched with `git clone` are named with the commit checked out, and the SHA-256 given is of the file in that checkout.

---

## A. system76-scheduler (pop-os/system76-scheduler)

### A1. The release read, and the files
- **pop-os/system76-scheduler, tag 2.0.2** — System76. The GitHub releases API names 2.0.2 the latest release, published 2024-08-22; the tag points at commit `c403d0144eba88b952f663c52e2fcdb1a6c2f35f` (committed 2024-08-22). The default branch `master` is 10 commits ahead of the tag (see "Not read"). Accessed 2026-12-19 (HTTP 200 for every file).
- URL form: `https://raw.githubusercontent.com/pop-os/system76-scheduler/c403d0144eba88b952f663c52e2fcdb1a6c2f35f/<path>`
- Local copies: `sources/system76-scheduler/<path>`. Primary text? Yes: the project's own repository at the release commit. Read in whole: every file in the table.

| path | SHA-256 |
|---|---|
| README.md | `70a3b9283d0470228b04cb2be8ca4d19718fb173e79c2a552dbdfb5c5ddb10f7` |
| data/config.kdl | `54570f83e5901a7f337f5720af6d094057eb5628245f52a5f8f2d12c031a3801` |
| data/pop_os.kdl | `708bf5fe8bb9b40f351ad0b92aba5b6cb7af84cb0a7f12aaf26867c80baef097` |
| data/com.system76.Scheduler.service | `e97648c114dbe4ff9cc433a7908675ab45b400c6ce34e282f822e1c0394fb88d` |
| debian/control | `b8b24136c841bb102864397c03c0ef4c8b96b303555e6211dc1a93c948ddccef` |
| debian/postinst | `da111017a5d0c5e914cbd37170a6b2b4f5da265113aace6d3bc4102b405e1641` |
| debian/rules | `501c7c6dabd78d4701b9b882eea3dca331c6be5bb055ba3fd83eb0f1d2e2eedd` |
| debian/changelog | `c697161b724042f34c9e8ad9d9442cf4afccd5ce1ddc0439b02f6a0e6222b655` |
| justfile | `dd23bfbaece20b445267e1e425cf24e1e711a127d0c71c6d4e94b1046a140a73` |
| rust-toolchain.toml | `4d9021a437cbf3407c41252f8b66905bdc304d913d582e0404cae9aa1d8f2b00` |
| config/src/lib.rs | `ad1862c5e0d6b2146cbad242f3aefe88330291e0377bc40446c5892b4c16f84c` |
| config/src/parser/mod.rs | `5e78069c9fbafa3e75b26903b99323022118fa02cad49d08eda85ffb959e7294` |
| config/src/parser/scheduler.rs | `36cea359506498c65fd724ef86657ccf295d167e4dc9676de00166a8be20e51c` |
| config/src/scheduler/assignments.rs | `d443b65cabe69b55378fc41e49a623b0c048e5eea7f2e20309548ee172de000b` |
| config/src/scheduler/mod.rs | `665e8e6861d09cd46fd25852069123d30118c547ba207be5a9b04c21a2128329` |
| config/src/scheduler/profile.rs | `e982a793c23c2208b45e3b98ea39387b8df8f1e0f3d14ecdb0c826724496c664` |
| daemon/src/main.rs | `d7a0ffe75051f6e1decde9fca9c57139954264b0b7fd7b68a07cd001ca106709` |
| daemon/src/service.rs | `3b167b19b35d5c7906a412dbfb3c6f9b23109f426547320d0be84a94baa71f3b` |
| daemon/src/process.rs | `38a130c986e1285ac87bf79f180baaa92fd86360f632bb686c0d9e947cd77da3` |
| daemon/src/priority.rs | `8fb708bb1d843159fd2cded2baf3bd3ebba7be7d604e528a80ac09500a29790d` |
| daemon/src/dbus.rs | `503ec209dbee711b2801f57ec0deac1d6e9ba4c9ab45f6ee5aad28a0df654dd1` |
| execsnoop/src/lib.rs | `1b1994bdea705c6fa5462d1f02b161b4fe169e6d0c769de5280cb4e5c96c1f74` |

Also fetched and read, not quoted: `data/com.system76.Scheduler.conf`, `config/src/kdl.rs`, `config/src/parser/cfs.rs`, `daemon/src/pw.rs`, `daemon/src/utils.rs`, `daemon/src/cfs/mod.rs` (hashes in the fetch log).

### A2. What the README says
`sources/system76-scheduler/README.md` line 3:
> When combined with [pop-shell](https://github.com/pop-os/shell/), foreground processes and their sub-processes will be given higher process priority.

`sources/system76-scheduler/README.md` line 30:
> The `SetForegroundProcess(u32)` method can be called to change the active foreground process.

`sources/system76-scheduler/README.md` line 41:
> Note that if the `background` and `foreground` assignment profiles are defined, then foreground process management will be enabled. Likewise, if a `pipewire` profile is defined, then pipewire process monitoring will be enabled.

`sources/system76-scheduler/README.md` line 60:
> If the name matches a previous assignment, it will inherit the values from that assignment, plus any additional profile properties assigned.

`sources/system76-scheduler/README.md` lines 94-100:
> - A node name starting with a `/` is a match by command line path
> - A node name otherwise is a match by process name
> - `*` matches all processes, used with additional `condition-properties`

`sources/system76-scheduler/README.md` lines 97-100:
> - properties may start with `!` to exclude results matching the condition
> - `cgroup="cgroup-path"` matches processes by a cgroup
> - `parent="name"` matches processes by the process name of the parent

The README documents a `*` node with condition properties; the parser at this tag reads `include` and `exclude` nodes instead (A4), and the shipped files use `include`/`exclude` (A3). The README does not mention `descends` or `name=`, which the parser accepts (A4).

### A3. The shipped default configuration and assignment file
`sources/system76-scheduler/data/config.kdl` lines 7-8:
> `// Autogrouping nullifies nice priorities autogroup-enabled false`

`sources/system76-scheduler/data/config.kdl` lines 20-25:
> `process-scheduler enable=true { // How often to reload process assignments. 0 to disable refresh-rate 60 // Enable realtime process priority adjustment with execsnoop execsnoop true`

Profiles and their values, `sources/system76-scheduler/data/config.kdl` lines 29-34:
> `// Prevent crackling and distortion from the sound server sound-server nice=-15 io=(realtime)0 { "/usr/bin/pipewire" "/usr/bin/pipewire-pulse" "/usr/bin/jackd" }`

`sources/system76-scheduler/data/config.kdl` lines 36-52:
> `// Applications with realtime audio processing needs recording nice=-9 io=(best-effort)0 // Enables pipewire process monitoring and assignments pipewire nice=-6 io=(best-effort)0 // Video games games nice=-5 io=(best-effort)0 // Desktop environments desktop-environment nice=-3 io=(best-effort)0 // Foreground process profile foreground nice=0 io=(best-effort)0 // Background process profile background nice=6 io="idle"`

`sources/system76-scheduler/data/config.kdl` lines 54-70:
> `// Session services belonging to the user session-services nice=9 io="idle" { include cgroup="/user.slice/*.service" parent="systemd" include cgroup="/user.slice/*/session.slice/*" parent="systemd" exclude cgroup="/user.slice/*app-dbus*" } // System services belonging to root system-services nice=12 io="idle" { include cgroup="/system.slice/*" } // Package management processes package-manager nice=15 sched="batch" io="idle" // CPU-intense background tasks batch nice=19 sched="idle" io="idle"`

Exceptions (processes left untouched), `sources/system76-scheduler/data/config.kdl` lines 73-89:
> `exceptions { include descends="chrt" include descends="gamemoderun" include descends="ionice" include descends="nice" include descends="taskset" include descends="schedtool" chrt dbus dbus-broker gamemoderun ionice nice rtkit-daemon systemd taskset schedtool`

The shipped assignment file names the processes of each profile. `sources/system76-scheduler/data/pop_os.kdl` lines 2-14:
> `recording { amsynth easyeffects jamesdsp jitsi mumble obs teams wireplumber zoom bitwig-studio include name="Bitwig*" }`

`sources/system76-scheduler/data/pop_os.kdl` lines 16-29:
> `games { lutris steam heroic itch vrcompositor vrdashboard vrmonitor vrserver include descends="steam" include descends="lutris" include descends="heroic" include descends="itch" }`

`sources/system76-scheduler/data/pop_os.kdl` lines 31-45:
> `desktop-environment { cosmic-comp gnome-shell i3wm kwin sway Hyprland gamescope Xorg } session-services { include parent="gnome-session-binary" include parent="gvfsd" }`

`sources/system76-scheduler/data/pop_os.kdl` lines 47-56:
> `package-manager { include name="apt-*" include name="dpkg-*" apt dpkg flatpak fwupd packagekitd update-initramfs }`

`sources/system76-scheduler/data/pop_os.kdl` lines 58-90:
> `batch { include name="sbuild-*" "7z" "7za" "7zr" ar boinc c++ cargo clang cmake cpp FAHClient FAHCoreWrapper fossilize-replay g++ gcc gradle javac ld lld make mold mvn ninja rust-analyzer rustc sbuild tar tracker-miner-fs-3 unrar zip }`

### A4. Matches on (source)
What the "name", "cmdline" and "cgroup" of a process are. The "cmdline" is the target of the `/proc/<pid>/exe` link cut at the first whitespace, not the command-line arguments; the "name" is its last path component. `sources/system76-scheduler/daemon/src/process.rs` lines 155-165:
> `let path = strcat!(&mut buffer.path, "/proc/" buffer.itoa.format(pid) "/exe"); let Ok(exe) = std::fs::read_link(path) else { return None; }; Some( exe.as_os_str() .to_string_lossy() .split_whitespace() .next()`

`sources/system76-scheduler/daemon/src/process.rs` lines 177-179:
> `pub fn name(cmdline: &str) -> &str { cmdline.rsplit('/').next().unwrap_or(cmdline) }`

The cgroup is the text after the first `:` plus one character of `/proc/<pid>/cgroup`, without the trailing newline. `sources/system76-scheduler/daemon/src/process.rs` line 143:
> `let path = strcat!(&mut buffer.path, "/proc/" buffer.itoa.format(pid) "/cgroup");`

`sources/system76-scheduler/daemon/src/process.rs` line 149:
> `memchr::memchr(b':', buffer.as_bytes()).map(|pos| &buffer[pos + 2..buffer.len() - 1])`

For processes reported by execsnoop at exec time, the cmdline is the fifth whitespace-separated field of an execsnoop-bpfcc output line (after the name, PID and parent-PID fields, one field is skipped). `sources/system76-scheduler/execsnoop/src/lib.rs` lines 46-51:
> `let mut fields = BStr::new(line).fields(); if let (Some(name), Some(pid), Some(parent_pid)) = (fields.next(), fields.next(), fields.next()) { let cmd = fields.nth(1).unwrap_or_default();`

What that field holds is defined by execsnoop-bpfcc (bpfcc-tools), which was not read.

How a rule node is read. A node named `include` or `exclude` is a condition; any other node is a match by cmdline if it starts with `/`, otherwise by name. `sources/system76-scheduler/config/src/parser/scheduler.rs` lines 90-94:
> `let parse_condition = match name { "include" => ParseCondition::Include, "exclude" => ParseCondition::Exclude, _ => ParseCondition::Name, };`

`sources/system76-scheduler/config/src/parser/scheduler.rs` lines 143-150:
> `ParseCondition::Name => { let profile = profile.clone().parse(pattern); if name.starts_with('/') { self.assign_by_cmdline(name, profile); } else { self.assign_by_name(name, profile); } }`

The four condition properties. `sources/system76-scheduler/config/src/parser/scheduler.rs` lines 105-121:
> `"cgroup" => { condition.cgroup = entry.value().as_string().map(MatchCondition::new); } "descends" => { condition.descends = entry.value().as_string().map(MatchCondition::new); } "name" => { condition.name = entry.value().as_string().map(MatchCondition::new); } "parent" => { if let Some(parent) = entry.value().as_string() { condition.parent.push(MatchCondition::new(parent)); } }`

A condition value is a wildcard pattern (crate `wildmatch`), negated by a leading `!`. `sources/system76-scheduler/config/src/scheduler/assignments.rs` lines 37-41:
> `if let Some(input) = input.strip_prefix('!') { Self::IsNot(WildMatch::new(input)) } else { Self::Is(WildMatch::new(input)) }`

Name and cmdline matches are exact map lookups, not patterns. `sources/system76-scheduler/config/src/scheduler/assignments.rs` lines 88-90:
> `pub fn get_by_name<'a>(&'a self, process: &str) -> Option<&'a Profile> { self.profile_by_name.get(process) }`

`sources/system76-scheduler/config/src/scheduler/assignments.rs` lines 94-96:
> `pub fn get_by_cmdline<'a>(&'a self, process: &str) -> Option<&'a Profile> { self.profile_by_cmdline.get(process) }`

How each condition is tested against a process: every property given must hold (a logical AND); `parent` compares the direct parent's name; `descends` holds if any ancestor's name matches. `sources/system76-scheduler/daemon/src/service.rs` lines 79-90:
> `let condition_met = |condition: &Condition| { if let Some(ref cgroup) = condition.cgroup { if !cgroup.matches(&process.cgroup) { return false; } } if let Some(ref name) = condition.name { if !name.matches(&process.name) { return false; } }`

`sources/system76-scheduler/daemon/src/service.rs` lines 95-101:
> `if let Some(parent) = process.parent() { let parent = parent.ro(&self.owner); has_parent = condition .parent .iter() .any(|condition| condition.matches(&parent.name)); }`

`sources/system76-scheduler/daemon/src/service.rs` lines 108-112:
> `if let Some(ref descends_condition) = condition.descends { let is_ancestor = process.ancestors(&self.owner).any(|parent| { let parent = parent.ro(&self.owner); descends_condition.matches(&parent.name)`

Exceptions with `descends` or `parent` also compare the name a process had before its last exec (`forked_name`). `sources/system76-scheduler/daemon/src/service.rs` lines 420-424:
> `if let Some(condition) = &condition.descends { if !condition.matches(&process.forked_name) { let ancestry_match = process.ancestors(&self.owner).any(|parent| { let parent = parent.ro(&self.owner); condition.matches(&parent.name) || condition.matches(&parent.forked_name)`

The focused window. The daemon exposes a D-Bus method taking a PID; it does not itself watch windows. `sources/system76-scheduler/daemon/src/dbus.rs` lines 95-98:
> `/// This process will have its process group prioritized over background processes async fn set_foreground_process(&mut self, pid: u32) { let _res = self.tx.send(Event::SetForegroundProcess(pid)).await; }`

On that call, the PID and every process descended from it get the `foreground` profile and every other process the `background` profile, but only processes that no assignment, exception or PipeWire profile already claims ("Assignable"). `sources/system76-scheduler/daemon/src/service.rs` lines 550-564:
> `if let Priority::Assignable = self.process_assignment(process.id) { let profile = if process.id == pid || self.process_descended_from(process, pid) { self.foreground_processes.push(process.id); if self.process_is_pipewire_assigned(process) { continue; } &assignments.foreground } else if self.process_is_pipewire_assigned(process) { continue; } else { &assignments.background };`

Foreground management is on only when both profiles exist. `sources/system76-scheduler/config/src/parser/mod.rs` lines 29-34:
> `if let (Some(background), Some(foreground)) = (background, foreground) { config.process_scheduler.foreground = Some(ForegroundAssignments { background, foreground, }); }`

The caller that reports focus is Pop Shell (A6).

When rules are applied. New processes are taken from execsnoop with a delay; the comment says 1 second, the code waits 2. `sources/system76-scheduler/daemon/src/main.rs` lines 353-354:
> `// Listen for spawned process, scheduling them to be handled with a delay of 1 second after creation. // The delay is to ensure that a process has been added to a cgroup`

`sources/system76-scheduler/daemon/src/main.rs` line 368:
> `Instant::now() + Duration::from_secs(2),`

The periodic re-scan of `/proc` is sent once and not repeated at this tag: the task sends one event and sleeps, with no loop. `sources/system76-scheduler/daemon/src/main.rs` lines 191-194:
> `async move { let _res = tx.send(Event::RefreshProcessMap).await; tokio::time::sleep(refresh_rate).await; }`

(The GitHub compare of 2.0.2 with `master` lists a later commit `b0b7e98b`, 2026-01-15, titled "fix: add missing loop in process scheduler refresh task"; only its title and diff header were seen, see "Not read".)

### A5. Values set
A profile sets a nice value (optional), a scheduling policy and an I/O priority. Defaults of a profile: no nice value, I/O best-effort at the lowest level, policy SCHED_OTHER. `sources/system76-scheduler/config/src/scheduler/profile.rs` lines 26-34:
> `pub const fn new(name: Arc<str>) -> Self { Self { name, nice: None, io: ioprio::Class::BestEffort(ioprio::BePriorityLevel::lowest()), sched_policy: SchedPolicy::Other, sched_priority: SchedPriority(1), } }`

Nice is clamped to -20..19 and the realtime priority to 1..99. `sources/system76-scheduler/config/src/scheduler/mod.rs` lines 127-131:
> `impl From<i8> for Niceness { fn from(level: i8) -> Self { Self(level.min(19).max(-20)) } }`

`sources/system76-scheduler/config/src/scheduler/mod.rs` lines 170-176:
> `"batch" => Self::Batch, "fifo" => Self::Fifo, "idle" => Self::Idle, "other" => Self::Other, "rr" => Self::Rr,`

Application: for every thread in `/proc/<pid>/task`, `setpriority`, then `sched_setscheduler`, then the I/O priority. `sources/system76-scheduler/daemon/src/priority.rs` lines 25-42:
> `for task in tasks.filter_map(Result::ok) { let Some(process) = atoi::atoi::<u32>(task.file_name().as_bytes()) else { return; }; if let Some(nice) = profile.nice { unsafe { libc::setpriority(libc::PRIO_PROCESS, process, libc::c_int::from(nice.get())); } } set_policy(process, profile.sched_policy, profile.sched_priority);`

Kernel autogrouping is switched off as the config says (A3, `autogroup-enabled false`). `sources/system76-scheduler/daemon/src/main.rs` lines 341-343:
> `fn autogroup_set(enable: bool) { const PATH: &str = "/proc/sys/kernel/sched_autogroup_enabled"; let _res = std::fs::write(PATH, if enable { b"1" } else { b"0" });`

Shipped values (A3): sound-server nice -15; recording -9; pipewire -6; games -5; desktop-environment -3; foreground 0; background 6; session-services 9; system-services 12; package-manager 15 with SCHED_BATCH; batch 19 with SCHED_IDLE.

### A6. Two rules matching one process
Order of decision for one process: exception, then exact cmdline, then exact name, then conditions; a process with an empty cgroup string gets no condition match; a process nothing claims is "Assignable" and gets PipeWire, foreground or background. `sources/system76-scheduler/daemon/src/service.rs` lines 52-76:
> `if self.process_is_exception(process) { return OwnedPriority::Exception; } if let Some(profile) = self .config .process_scheduler .assignments .get_by_cmdline(&process.cmdline) { return OwnedPriority::Config(profile.clone()); } if let Some(profile) = self .config .process_scheduler .assignments .get_by_name(&process.name) { return OwnedPriority::Config(profile.clone()); } if process.cgroup.is_empty() { return OwnedPriority::NotAssignable; }`

Among conditions: the conditions of one profile are all tried; an `exclude` that holds discards that profile, an `include` that holds selects it; the first profile so selected wins. `sources/system76-scheduler/daemon/src/service.rs` lines 122-146:
> `'outer: for (profile, conditions) in self .config .process_scheduler .assignments .conditions .values() { let mut assigned_profile = None; for (condition, include) in conditions { match (condition_met(condition), *include) { // Condition met for an include rule (true, true) => assigned_profile = Some(profile), // Condition met for an exclude rule (true, false) => continue 'outer, _ => (), } } if let Some(profile) = assigned_profile.take() { return OwnedPriority::Config(profile.clone()); } } OwnedPriority::Assignable`

The profiles are iterated from a `std::collections::HashMap`. `sources/system76-scheduler/config/src/scheduler/assignments.rs` line 59:
> `pub conditions: HashMap<Box<str>, (Profile, Vec<(Condition, bool)>)>,`

Which profile is "first" when two profiles' conditions both hold is therefore the HashMap's iteration order; the Rust standard library documentation (A9) states that order is arbitrary and the default hasher randomly seeded. The repository gives no ordering between profiles. In the shipped files, a process that both descends from `steam` (games, nice -5) and lies in `/system.slice/*` (system-services, nice 12) is an example where this applies; nothing in the source decides it.

Between name or cmdline entries: a second entry for the same name replaces the first (`BTreeMap::insert`). `sources/system76-scheduler/config/src/scheduler/assignments.rs` lines 122-124:
> `pub fn assign_by_name(&mut self, name: &str, profile: Profile) { self.profile_by_name.insert(name.into(), profile); }`

Files are read distribution directory first, then system directory; within a directory in `read_dir` order. `sources/system76-scheduler/config/src/parser/mod.rs` lines 104-107:
> `const PATHS: [&str; 2] = [ concatcp!(DISTRIBUTION_PATH, "process-scheduler/"), concatcp!(SYSTEM_CONF_PATH, "process-scheduler/"), ];`

The main `config.kdl` is read from one place only: `/etc/system76-scheduler/config.kdl` if it exists, else the distribution copy. `sources/system76-scheduler/config/src/parser/mod.rs` lines 51-57:
> `let path = if Path::new(SYSTEM_CONF).exists() { SYSTEM_CONF } else if Path::new(DIST_CONF).exists() { DIST_CONF } else { return config; };`

Order of `read_dir` entries is not stated in the repository.

A profile name defined again inherits the earlier values. `sources/system76-scheduler/config/src/parser/scheduler.rs` lines 72-75:
> `let (exists, profile) = self.profile(&profile_name).map_or_else( || (false, Profile::new(profile_name.clone())), |p| (true, p.clone()), );`

Foreground versus a configured profile: a configured profile wins; foreground/background touch only processes no rule claims (A4, `service.rs` lines 550-564). After a re-scan the foreground is set again. `sources/system76-scheduler/daemon/src/service.rs` lines 527-530:
> `// Reassign foreground processes in case they were overriden. if let Some(process) = self.foreground.take() { self.set_foreground_process(buffer, process); }`

### A7. Pop Shell: the caller that reports the focused window
- **pop-os/shell, branch master_jammy, commit `67ef96c36bba6ab7185ecf7ee4984b95f34c2b8a`** — System76. Accessed 2026-12-19 (HTTP 200). Primary text? Yes. Read: `src/scheduler.ts` in whole; `src/extension.ts` lines 863-866 and the import at line 28; `debian/control` in whole.
- URLs: `https://raw.githubusercontent.com/pop-os/shell/67ef96c36bba6ab7185ecf7ee4984b95f34c2b8a/src/scheduler.ts`, `.../src/extension.ts`, `.../debian/control`
- SHA-256: scheduler.ts `90d849661e6d69e5232393b3314f97714d3ea3a6619fdadb47059a8935e7c7bc`; extension.ts `c92e1eb2efd9b0b6e6235acaab0f356e7a2d215d584cffec7b417ce377b9aba5`; debian/control `158443fc989abb38af9148d8c2f1a14e5fb6e9e7f01120df4c18a2fca2113853`
- Local copies: `sources/pop-shell/master_jammy/...`

On focus, Pop Shell sends the PID of the focused window's process. `sources/pop-shell/master_jammy/src/extension.ts` lines 863-866:
> `/** Triggered when a window has been focused */ on_focused(win: Window.ShellWindow) { this.workspace_active.set(this.active_workspace(), win.entity) scheduler.setForeground(win.meta)`

`sources/pop-shell/master_jammy/src/scheduler.ts` lines 27-36:
> `export function setForeground(win: Meta.Window) { if (failed) return const pid = win.get_pid() if (pid) { if (foreground === pid) return foreground = pid try { SchedProxy.SetForegroundProcessRemote(pid, (_result: any, error: any, _fds: any) => {`

`sources/pop-shell/master_jammy/debian/control` line 17:
> Recommends: pop-shell-plugin-system76-power, system76-scheduler

COSMIC: a shallow clone of `github.com/pop-os/cosmic-comp` at commit `c907151978994d241b975a232fd6f76dd94acd79` (default branch, committed 2026-12-18) was searched (`grep -rniE "SetForegroundProcess|set_foreground_process|com\.system76\.Scheduler|system76_scheduler|setpriority|sched_setscheduler"`) with no match. A GitHub code search of the pop-os organisation for `com.system76.Scheduler` found it only in system76-scheduler itself and in Pop Shell `src/scheduler.ts`. GitHub code search covers default branches only. No COSMIC component that calls `SetForegroundProcess` was found.

### A8. Where it ships
The Debian packaging installs the shipped files under `/usr/share` and enables the service on install. `sources/system76-scheduler/debian/rules` line 28:
> `just rootdir=$(DESTDIR) sysconfdir="/usr/share" install`

`sources/system76-scheduler/justfile` lines 57-58:
> `install -Dm0644 data/config.kdl {{confdir}}/system76-scheduler/config.kdl install -Dm0644 data/pop_os.kdl {{confdir}}/system76-scheduler/process-scheduler/pop_os.kdl`

`sources/system76-scheduler/debian/postinst` lines 4-5:
> `systemctl enable com.system76.Scheduler systemctl restart com.system76.Scheduler`

`sources/system76-scheduler/data/com.system76.Scheduler.service` lines 5-11:
> `ExecStart=/usr/bin/system76-scheduler daemon ExecReload=/usr/bin/system76-scheduler daemon reload Type=dbus BusName=com.system76.Scheduler [Install] WantedBy=multi-user.target`

`sources/system76-scheduler/debian/control` lines 20-21:
> `Recommends: bpfcc-tools Description: Oneshot service to tweak the CFS scheduler on boot`

The `pop-desktop` metapackage (pop-os/desktop, `debian/control`) lists system76-scheduler under Recommends on three branches:
- **pop-os/desktop, branch master_jammy, commit `4746943d800519e3c37942b58c46b191f97732e4`**; SHA-256 `87ebaf3f4ecd47678e877422c51855149e610b5fe07ac7aeb8f800c43f662647`; local `sources/pop-os-desktop/master_jammy/debian/control`.
- **branch master_noble, commit `4e553003e856cfbfe0c32cadfd666e232c8c2ee9`**; SHA-256 `ca28bf80ef6a29fae7ca820533bd54598fcee9f7f07cfbbdf3f12e915f7efa07`; local `sources/pop-os-desktop/master_noble/debian/control`.
- **branch master_resolute, commit `2c8c27e552b3e31b67727cf85fa5560c04aa6280`**; SHA-256 `939d27b38e87d7c13708f42c8b02db34b272c78c1b8e9ea1a02f8c6a08393b8a`; local `sources/pop-os-desktop/master_resolute/debian/control`.
- **branch master_focal, commit `37077a6b8da9136575f745f6aa4bf52276c0e4c2`**; SHA-256 `ee3a4fd18c94e131643a7e77e9e29eb435d8df8aca82cbf9f1dbccf0ec9c8e39`: no line containing `scheduler`.
- URL form: `https://raw.githubusercontent.com/pop-os/desktop/<commit>/debian/control`. Accessed 2026-12-19 (HTTP 200). Primary text? Yes: Pop!_OS's own packaging. Read: the `pop-desktop` stanza of each.

`sources/pop-os-desktop/master_jammy/debian/control` lines 221-224:
> `Package: pop-desktop Architecture: linux-any Protected: yes Description: Pop!_OS metapackage for desktop OS installations.`

`sources/pop-os-desktop/master_jammy/debian/control` line 225:
> `Pre-Depends: pop-de-gnome`

`sources/pop-os-desktop/master_jammy/debian/control` lines 255-258:
> `Recommends: pop-wallpapers | pop-hp-wallpapers, # Desktop system76-scheduler,`

`sources/pop-os-desktop/master_noble/debian/control` line 225:
> `Pre-Depends: pop-de-cosmic`

`sources/pop-os-desktop/master_noble/debian/control` lines 254-259:
> `Recommends: # Desktop game-devices-udev, network-manager-gnome, system76-power, system76-scheduler,`

`sources/pop-os-desktop/master_resolute/debian/control` lines 251-256:
> `Recommends: # Desktop game-devices-udev, nm-connection-editor, system76-power, system76-scheduler,`

The branch names are Ubuntu codenames; the files read do not name a Pop!_OS release number. The files show system76-scheduler as a Recommends (not a Depends) of `pop-desktop` on the jammy, noble and resolute branches, and absent on focal. Whether a default Pop!_OS install pulls in Recommends, and which installed image carries the package, is not stated in the files read. On the noble and resolute branches the desktop is `pop-de-cosmic`, and no COSMIC caller of `SetForegroundProcess` was found (A7), so on those branches the files read establish name, cmdline and condition rules but not focus-driven foreground/background.

### A9. Rust standard library: HashMap iteration order
- **std::collections::HashMap, Rust 1.80.0 documentation** — The Rust Project. Accessed 2026-12-19 (HTTP 200). The system76-scheduler `rust-toolchain.toml` names only `channel = "stable"`, so the release used to build 2.0.2 is not stated; 1.80.0 was read as one stable release.
- URL: https://doc.rust-lang.org/1.80.0/std/collections/struct.HashMap.html
- SHA-256: `1d66e2d3b037a127638046347396fde698fd40477769705e9161368e1f56cd41`
- Local copy: `sources/rust-std-hashmap/struct.HashMap.html`
- Primary text? Yes: the language project's own documentation. Read: the type description and the `values` method.

`sources/rust-std-hashmap/struct.HashMap.html` lines 2-3:
> The algorithm is randomly seeded

`sources/rust-std-hashmap/struct.HashMap.html` lines 249-250:
> An iterator visiting all values in arbitrary order.

---

## B. KDE Plasma

### B1. Repositories searched
Shallow clones (`git clone --depth 1 --branch v6.8.4`) from `https://invent.kde.org/plasma/<repo>.git`; v6.8.4 is the highest `v6.x.y` tag listed by `git ls-remote` for kwin and plasma-workspace on 2026-12-19. Commits checked out: kwin `0fc378024a1bc85c6105a347cba626e2e9051bb6`; plasma-workspace `11d97cc50dbfdbaead5b41d2145e26e1e4735d6f`; plasma-desktop `01c1dbab35ac4c89d0235ef0420924f2c8b0f6ad`; powerdevil `a6d85e064d7351bd89dbc19b23a49645942cee60`. Local copies: `sources/kde/<repo>/`. Primary text? Yes: KDE's own repositories.

Searches run over the four trees:
- `grep -rnE "setpriority|sched_setscheduler|sched_setattr|SCHED_(RR|FIFO|IDLE|BATCH)|ioprio_set|\bnice\(|renice|CPUWeight|cpu\.weight|SetUnitProperties|CPUQuota|cpu_weight"` over `*.cpp *.h *.c *.txt *.in *.service *.json` (excluding test directories) in kwin, plasma-workspace, powerdevil: the only hits are in `kwin/src/utils/realtime.cpp` (B2).
- `grep -rnE "CPUWeight|Nice=|IOWeight|CPUSchedulingPolicy|IOSchedulingClass|background\.slice|session\.slice|app\.slice"` over all files of the same three: `Slice=` lines in service files (B3) and one `app.slice` comparison in `kwin/src/wayland/clientconnection.cpp` used to detect Flatpak sandboxes; no `CPUWeight`, `Nice=`, `IOWeight`, `CPUSchedulingPolicy` or `IOSchedulingClass`.
- `grep -rnE "setpriority|sched_setscheduler|sched_setattr|SCHED_(RR|FIFO|IDLE|BATCH)|ioprio_set|renice|CPUWeight|Nice="` over plasma-desktop: no match.
- `grep -rniE "rtkit|RealtimeKit"` over the four: no match.

Result: nothing in these four repositories at v6.8.4 sets the CPU priority, nice value, scheduling policy or cgroup CPU weight of another process, or reacts to the focused window by doing so. No focus-driven priority mechanism was found in KDE's repositories read.

### B2. KWin raises its own threads only
- `sources/kde/kwin/src/utils/realtime.cpp`, SHA-256 `0a1bcf4a74aedb699f5713059fb2e3c2dc86be4ae594f4d6f7e646cfa8e51a3b`. Read in whole.

`sources/kde/kwin/src/utils/realtime.cpp` lines 20-23:
> `const int minPriority = sched_get_priority_min(SCHED_RR); sched_param sp; sp.sched_priority = minPriority; const int error = pthread_setschedparam(pthread_self(), SCHED_RR | SCHED_RESET_ON_FORK, &sp);`

It acts on `pthread_self()`. Callers: `kwin/src/main_wayland.cpp` line 297 (SHA-256 `6ffff5638ca97a3a6b76e62575a94927ca5fbb1fb07c300a835fb65b7167c8f4`), `kwin/src/backends/drm/drm_commit_thread.cpp` line 35 (SHA-256 `48e09f37896842963c06e9a4aed9833f0b9bd73a49f86aec74673786ccc62d3e`, inside the commit thread's function), `kwin/src/backends/libinput/connection.cpp` line 156 (SHA-256 `cba19cec18e6572368bbf27c56e8a2b52d5ed622fbba9cb46ffd07454e85a8be`).

`sources/kde/kwin/src/main_wayland.cpp` line 297:
> `KWin::gainRealTime();`

### B3. Plasma's own services are placed by how they are started (systemd slices)
Plasma's user units put its own components into `session.slice` or `background.slice`; this is placement by the service file, not a priority set by Plasma, and no weight is set in the files.

`sources/kde/plasma-workspace/shell/plasma-plasmashell.service.in` line 13 (SHA-256 `dfe1fbbe4f17dcc353ce6c5a9653206afdc5bcbe26e1e86bb619513c0090e203`):
> Slice=session.slice

`sources/kde/plasma-workspace/krunner/plasma-krunner.service.in` line 10 (SHA-256 `196b725d7207e3e63d06a989a82da7e2bd9109975979f4389b99d5584afe3ed7`):
> Slice=background.slice

Other `Slice=` lines found (not quoted): `kwin/plasma-kwin_wayland.service.in:8` session.slice; `plasma-workspace/ksmserver/plasma-ksmserver.service.in:9` and `plasma-restoresession.service.in:9` session.slice; `plasma-workspace/startkde/startup-sound/plasma-startupsound.service.in:8` session.slice; `plasma-workspace/xembed-sni-proxy/plasma-xembedsniproxy.service.in:10`, `ksplash/ksplashqml/plasma-ksplash.service.in:9`, `gmenu-dbusmenu-proxy/plasma-gmenudbusmenuproxy.service.in:10`, `runners/baloo/plasma-baloorunner.service.in:10`, `powerdevil/daemon/plasma-powerdevil.service.in:15` background.slice.

---

## C. uresourced (gitlab.freedesktop.org/benzea/uresourced)

### C1. The release read
- **benzea/uresourced, tag v0.5.6, commit `9ff8be39ed5f27b973990313ba63a1208ccab922`** (committed 2026-11-29; also the repository's HEAD on 2026-12-19). Fetched with `git clone --branch v0.5.6 https://gitlab.freedesktop.org/benzea/uresourced.git`. Accessed 2026-12-19. Local copy: `sources/uresourced/`. Primary text? Yes: the project's repository. Read: README, NEWS.md (versions 0.4.1-0.5.6), meson_options.txt, data/meson.build, data/uresourced.conf.in, data/user/meson.build, data/user/*.service and *.slice, src/main.c, src/r-app-policy.c, src/r-app-monitor.c, src/r-app-monitor.h, src/r-pw-monitor.c lines 80-145, src/r-game-monitor.c lines 36-90 and 139-141, src/utils.c lines 39-79; src/r-manager.c only searched (grep for CPUWeight and active user).

| path | SHA-256 |
|---|---|
| README | `6445efab6adc5c6f3a56bd2d56a8736d2116adb506c68437ef17fd1856a7aec2` |
| NEWS.md | `76e71ce2b94ab6e8986b8517fa56919e98742279a524e7a24a5efb106e9efb4a` |
| meson_options.txt | `3b433c2b6fa94874e9b7a6e1f96061376f3ab7b25db6d3e85b8daacaaa69b62f` |
| data/meson.build | `ebb87482587c0cc58e81cdf8edb6ae54fd66282b164c00590529475fbf9d003d` |
| data/uresourced.conf.in | `a0130e45fc8bab6a8bd47eb9b41a3380fb3ad40416e74d35c7b42222b990b7ce` |
| data/user/meson.build | `8b7662b967876138b026f50e0ebd23c7d631864b06ee81df4e1f05ced19977fa` |
| data/user/move-into-app-slice.service | `a5d457a00f8b2e5e7d160f6d74a6af2301032c5f23c46c476e3484543669c2f4` |
| src/main.c | `1fc0121eefc91b50b1511e7ab16540f90b5baf9270685d0c3670486de65f87a6` |
| src/r-app-policy.c | `1d5f32e7c45fd796fa82ea89af3273b25d8f550bebd382afe98f697246226deb` |
| src/r-app-monitor.c | `992013e00ad19f7243458cdcae66e0edbdeee42a52bb54c15db2671fd532df56` |
| src/r-app-monitor.h | `6b8dd496a0242527b74a8a77d1cd3800d0bf5d74936877e49a996cca89d9ec95` |
| src/r-pw-monitor.c | `0fc55e7d44effdb9eb8ec4268880e0e771b0f2201c70bc75616905444035313b` |
| src/r-game-monitor.c | `b763a1d440636d658405db660af61b15e9938cdd9ca5c5011a87b1768ab21e0e` |
| src/utils.c | `bcd514affa8ee15c332059aa29a48d7b6bf2f9dd82ac8656034d87812a933a4b` |
| src/r-manager.c | `c1b638bee6cbed3a8cf3b9a3073a8032ed7cd1a41c20d5061ac860259e0123ab` |

### C2. Beyond the active user: a per-application, per-focus part exists
The README describes only the per-user part. `sources/uresourced/README` lines 9-14:
> This daemon will give resource allocations to active graphical users. Which is done by adjusting some user-X.slice and user@X.service resource allocation systemd properties on the fly. One thing this does is giving the active user an overall higher priority in comparison with other users (inactive or remote ssh sessions).

The source and shipped config also contain an application part ("app management"), added in 0.5.0. `sources/uresourced/NEWS.md` lines 48-52:
> Version 0.5.0 ------------- Changes: * Add support to dynamically boost application

`sources/uresourced/data/uresourced.conf.in` lines 28-46:
> `[AppBoost]@appboost_comment@ # The following values are used for resource management of user applications. # The range for all weights are [1,10000] # Default weights apply to an application when it is not active, # I.e. the window is not focused. Default value for CPU is 100, IO is 100 #DefaultCPUWeight=100 #DefaultIOWeight=100 # Active weights apply when the window is focused, this is when # user is actively interacting with the application/window.`

`sources/uresourced/data/uresourced.conf.in` lines 39-46:
> `ActiveCPUWeight=300 ActiveIOWeight=300 # Boost weights act like increments to the active or default weights # mentioned previously, these apply to special use-cases like when # an application is playing audio or for a game(detected through GameMode). # If these are not set they default to 0 for CPU and 0 for IO (No Boost). BoostCPUWeightInc=200 BoostIOWeightInc=200`

The active-user part, for comparison. `sources/uresourced/data/uresourced.conf.in` lines 9-14:
> `[ActiveUser] # This creates a memory allocation for the active user. MemoryMin=250M #MemoryLow=0M IOWeight=500 CPUWeight=500`

### C3. Matches on
The unit of an "application" is a systemd user unit cgroup under the user's `app.slice`; anything outside it is ignored. `sources/uresourced/src/r-app-monitor.c` lines 465-468:
> `self->app_slice_path = g_strdup_printf ("/sys/fs/cgroup/user.slice" "/user-%1$i.slice/" "user@%1$i.service/app.slice", self->uid);`

`sources/uresourced/src/r-app-monitor.c` lines 232-236:
> `if (!g_str_has_prefix (app_path, app_monitor->app_slice_path)) { g_debug ("Can't get app info. app cgroup not under app.slice, outside managed area."); return NULL; }`

Focus is read from an extended attribute `xdg.inactive-since` on that cgroup directory, watched with inotify. `sources/uresourced/src/r-app-monitor.c` lines 269-271:
> `file = g_file_new_for_path (app_path); file_info = g_file_query_info (file, "xattr::xdg.inactive-since", G_FILE_QUERY_INFO_NONE, NULL, &error);`

`sources/uresourced/src/r-app-monitor.c` line 282:
> `app->timestamp = g_ascii_strtoll (g_strstrip (contents), NULL, 0);`

A timestamp of -1 means focused. `sources/uresourced/src/r-app-policy.c` lines 100-102:
> Timestamp is used for determining if an application's window is focused.

`sources/uresourced/src/r-app-policy.c` lines 101-102:
> `boosted` is used by other sources like audio or games, to give an additional

`sources/uresourced/src/r-app-policy.c` lines 104-105:
> `app->cpu_weight = (app->timestamp == -1) ? policy->active_cpu_weight : policy->default_cpu_weight;`

Two further signals add a boost to the application's unit regardless of focus: an audio stream in state `running` from a `pipewire-pulse` client, and a GameMode `GameRegistered` signal. Both map a PID to its user unit's cgroup. `sources/uresourced/src/r-pw-monitor.c` lines 111-120:
> `client_api = spa_dict_lookup (info->props, "client.api"); if (!client_api || strcmp (client_api, "pipewire-pulse")) return; app_pid_str = spa_dict_lookup (info->props, "application.process.id");`

`sources/uresourced/src/r-pw-monitor.c` lines 130-132:
> `if (strcmp (app_state, "running") == 0) { app->boosted |= BOOST_AUDIO;`

`sources/uresourced/src/r-game-monitor.c` lines 70-71:
> `if (g_strcmp0 (signal_name, "GameRegistered") == 0) is_registered = TRUE;`

`sources/uresourced/src/r-game-monitor.c` lines 139-141:
> `NULL, "com.feralinteractive.GameMode", "/com/feralinteractive/GameMode", "com.feralinteractive.GameMode", NULL,`

`sources/uresourced/src/utils.c` lines 42-45:
> `This function returns the systemd (user) unit cgroup path for the * given PID. Note that the application might manage a subhierarchy of * cgroups if Delegate= is set. As of now, such a sub-hierarchy is * ignored and will not be returned.`

uresourced does not match on process name, command line, parent or ancestor; its unit of decision is the systemd user unit. The only names it carries are unit names in the shipped drop-ins that move units into `app.slice` or `session.slice` (how they were started) and enable separate cgroups for some browsers. `sources/uresourced/data/user/meson.build` lines 26-39:
> `# Move important services into session slice ['at-spi-dbus-bus.service', 'move-into-session-slice.service'], ['dbus-broker.service', 'move-into-session-slice.service'], ['gnome-shell-.service', 'move-into-session-slice.service'], ['gsd-.service', 'move-into-session-slice.service'], ['gvfs-.service', 'move-into-session-slice.service'], ['pipewire.service', 'move-into-session-slice.service'], ['pulseaudio.service', 'move-into-session-slice.service'],`

`sources/uresourced/data/user/meson.build` lines 38-39:
> `# Move things into app.slice ['gnome-launched-.scope', 'move-into-app-slice.scope'],`

`sources/uresourced/data/user/meson.build` lines 96-102:
> `cgroupify_appids = [ 'chromium%x2dbrowser', 'firefox', 'org.mozilla.firefox', 'org.gnome.Epiphany', 'google%x2dchrome', ]`

### C4. Who writes the focus attribute: mutter
- **GNOME/mutter, tag 51.2, commit `4613adac57f34b58e1c9b7637b81767d86940ad0`** — shallow clone from `https://gitlab.gnome.org/GNOME/mutter.git`; 51.2 was the highest `N.M` tag of gnome-shell listed by `git ls-remote` on 2026-12-19, and the mutter tag of the same name was used. Accessed 2026-12-19. Local copy: `sources/gnome/mutter/`. Primary text? Yes. Read: `src/core/display.c` lines 1266-1335; `src/core/window.c` lines 7238-7285; `NEWS` line 1954. SHA-256: display.c `8c6a6faa70efa9413a328202eecc743f1dff0f2e2a9ac0f6d35edc9aed93c642`; window.c `539dae21210277f31718eac5eadfa237f6089d3430088f87c51472608b600485`; NEWS `a3f2709a063445ab0cb1915f4892a2d9aaa14861e8e66d5cea62a006b404aa07`.
- GNOME Shell 51.2 (commit `c3d48039cc35374cd00f05bdb3b36a17809d59a8`, local `sources/gnome/gnome-shell/`) was searched for `inactive-since|inactive_since` with no match.

`sources/gnome/mutter/NEWS` line 1954:
> * Expose 'inactive-since' timestamp to uresourced [Nishal; !1960]

`sources/gnome/mutter/src/core/display.c` lines 1325-1332:
> `if (!previous || !display->focus_window || !meta_window_unit_cgroup_equal (previous, display->focus_window)) { if (previous) meta_window_set_inactive_since (previous, g_get_monotonic_time ()); if (display->focus_window) meta_window_set_inactive_since (display->focus_window, -1); }`

`sources/gnome/mutter/src/core/display.c` lines 1276-1282:
> `file = meta_window_get_unit_cgroup (window); if (!file) return; file_info = g_file_info_new (); g_file_info_set_attribute_string (file_info, "xattr::xdg.inactive-since", timestamp);`

The cgroup written is the focused window's process's systemd user unit. `sources/gnome/mutter/src/core/window.c` lines 7259-7280:
> `pid = meta_window_get_pid (window); if (pid < 1) return NULL; if (sd_pid_get_cgroup (pid, &contents) < 0)`

### C5. Values set
uresourced sets the systemd properties `CPUWeight` and `IOWeight` on the application's user unit through the user systemd manager's `SetUnitProperties` (runtime, `TRUE`). It sets no nice value and no scheduling policy. `sources/uresourced/src/r-app-policy.c` lines 70-76:
> `g_variant_builder_add (&builder, "s", app->name); g_variant_builder_add (&builder, "b", TRUE); g_variant_builder_open (&builder, G_VARIANT_TYPE ("a(sv)")); g_variant_builder_add (&builder, "(sv)", "CPUWeight", g_variant_new_uint64 (app->cpu_weight)); g_variant_builder_add (&builder, "(sv)", "IOWeight", g_variant_new_uint64 (app->io_weight));`

`sources/uresourced/src/r-app-policy.c` lines 85-87:
> `g_dbus_proxy_call (self->proxy, "SetUnitProperties", g_variant_builder_end (&builder), G_DBUS_CALL_FLAGS_NONE, 1000, NULL, set_application_resources_cb, self);`

Code defaults when the config file lacks a key: every weight 100, boosts 0; values clamped to 1..10000. `sources/uresourced/src/r-app-policy.c` lines 144-149:
> `self->default_cpu_weight = 100; self->default_io_weight = 100; self->active_cpu_weight = 100; self->active_io_weight = 100; self->boost_cpu_weight_inc = 0; self->boost_io_weight_inc = 0;`

With the shipped config (C2): unfocused unit CPUWeight 100, focused 300, plus 200 if playing audio or registered with GameMode (so 300 unfocused-and-boosted, 500 focused-and-boosted).

### C6. Two signals on one application
Focus and boosts combine additively, not by precedence: focus picks the base weight, any boost flag (audio or game; the two are bits of one flag word and do not stack) adds the increment once. `sources/uresourced/src/r-app-policy.c` lines 106-110:
> `if (app->boosted != 0) { app->cpu_weight += policy->boost_cpu_weight_inc; app->io_weight += policy->boost_io_weight_inc; }`

`sources/uresourced/src/r-app-monitor.h` lines 12-14:
> `BOOST_NONE = 0, BOOST_AUDIO = (1 << 0), BOOST_GAME = (1 << 1)`

There are no rules that can conflict; one weight pair is computed per unit.

### C7. Where it ships, and whether the application part is built
The application part is compiled only with the meson option `appmanagement`, off by default upstream; without it the shipped config's `[AppBoost]` section is commented as likely unused. `sources/uresourced/meson_options.txt` line 4:
> option('appmanagement', type: 'boolean', value: 'false', description: 'Enable resource management on desktop applications.')

`sources/uresourced/data/meson.build` lines 13-17:
> `if get_option('appmanagement') conf_conf.set('appboost_comment', '') else conf_conf.set('appboost_comment', '\n# NOTE: App management support was disabled.\n# This configuration section is likely unused\n#') endif`

It runs in the per-user instance (`--user`). `sources/uresourced/src/main.c` lines 131-136:
> `#ifdef HAVE_APP_MANAGEMENT app_monitor = r_app_monitor_get_default (); r_app_monitor_start (app_monitor); app_policy = r_app_policy_new (); r_app_policy_start (app_policy, app_monitor);`

Fedora's package builds it with app management on.
- **Fedora package uresourced, branch rawhide, commit `78ca1d588167daec1b93c635b9c3b6d1d14e89a2`** — Fedora Project, `uresourced.spec`. Accessed 2026-12-19 (HTTP 200). Branch heads read from the src.fedoraproject.org API the same day: rawhide `78ca1d58`, f44 `56b48264`, f43 `16eaf31a` (only rawhide was fetched).
- URL: https://src.fedoraproject.org/rpms/uresourced/raw/78ca1d588167daec1b93c635b9c3b6d1d14e89a2/f/uresourced.spec
- SHA-256: `6069c73bcd0805f335992cd4eaac163dedbebda4d0a42a41e1f4ead151db1773` (identical to the copy fetched from the rawhide branch name)
- Local copy: `sources/fedora-uresourced/uresourced-78ca1d58.spec`
- Primary text? Yes: the distribution's own package source. Read in whole.

`sources/fedora-uresourced/uresourced-78ca1d58.spec` lines 1-2:
> `Name: uresourced Version: 0.5.6`

`sources/fedora-uresourced/uresourced-78ca1d58.spec` line 28:
> `%meson -Dappmanagement=true`

`sources/fedora-uresourced/uresourced-78ca1d58.spec` lines 49-50:
> `%systemd_post uresourced.service %systemd_user_post uresourced.service`

Whether Fedora Workstation installs uresourced by default is not established: the Fedora comps file was not reached (`https://pagure.io/fedora-comps/raw/main/f/comps-f44.xml.in` returned HTTP 404; f42, f43, f45 names also 404; see "Not read"). Whether the systemd preset enables the user unit is not stated in the spec.

---

## D. Upstream Ananicy: the `cmdlines` field

### D1. The commit read
- **Nefelim4ag/Ananicy, commit `1e2cc9a62ba3b6793e59da66aa0039f89e1ad49f`** (committed 2023-03-21; the `master` head on 2026-12-19). Fetched with `git clone https://github.com/Nefelim4ag/Ananicy.git`. Accessed 2026-12-19. Local copy: `sources/ananicy/`. Primary text? Yes. Read: `ananicy.py` lines 70-200, 395, 600-760; `README.md` lines 1-25; the two rule files below; `ananicy.d/00-types.types` lines 76-84. Already in `docs/references.md` as `ananicy` and `ananicy-rules`.

| path | SHA-256 |
|---|---|
| ananicy.py | `ffc9975adea5a0eaede09119bcb69cf0579465d93df1b1e1402447a1b0f43882` |
| README.md | `7879441e10863035f42421925356910a9bbcc3040fc76346abb349e3bdc6b8d2` |
| ananicy.d/00-default/services/freenet.rules | `d42b01030f71e853f5ed5b990a3659ea4148f3e571db540f856ac36637ec2565` |
| ananicy.d/00-default/services/yacy.rules | `0db9b356280a4d92694bf629381fc738fbcaac0ce07ed0627ba7ef00d258d341` |
| ananicy.d/00-types.types | `e91e860dc1686b5ad2174d793a25bbd20b0e427a179eec6aa72eae58eff40b37` |

### D2. Matches on
`sources/ananicy/README.md` lines 13-17:
> Support for cmdline in rules added. This is particularly useful for applications that share the same name (looking at you Java).

`sources/ananicy/README.md` line 17:
> This translates to: apply the rule to any process named `java`, that received `freenet.node.NodeStarter` as a command line argument. You can add more than one "cmdlines" in case you want to fine tune your rules.

A rule's key is its name together with the set of its `cmdlines` strings. `sources/ananicy/ananicy.py` lines 630-634:
> `cmdlines = line.get("cmdlines") if cmdlines: cmdlines = frozenset(cmdlines) key = (name, cmdlines)`

The process's command line is its `/proc/<pid>/task/<tid>/cmdline` split at NUL bytes into a tuple of arguments. `sources/ananicy/ananicy.py` lines 177-185:
> `with open(self.prefix + '/cmdline', mode='rb') as cmdline_file: _cmdline = cmdline_file.read() # remove null character from end if len(_cmdline) > 0 and _cmdline[-1] == 0: _cmdline = _cmdline[:-1] # split on null characters _cmdline = _cmdline.split(b'\x00') # convert arguments from bytes to strings return tuple(arg.decode() for arg in _cmdline)`

The name compared is first the last component of the resolved `/proc/<pid>/exe`, then the `Name:` field of `/proc/<pid>/task/<tid>/status`. `sources/ananicy/ananicy.py` lines 100-104:
> `def cmd(self): if not self.__cmd: _exe = self.exe.split('/') self.__cmd = _exe[-1] return self.__cmd`

`sources/ananicy/ananicy.py` line 79:
> `self.exe = os.path.realpath("/proc/{}/exe".format(pid))`

The match: name equal, and every listed `cmdlines` string must be `in` the argument tuple. `sources/ananicy/ananicy.py` lines 713-726:
> `def get_tpid_rule(self, tpid: TPID): rule_cmdlines = tpid.cmdline for rule_name in [tpid.cmd, tpid.stat_name]: for key in self.rules: name,cmdlines = key if name == rule_name: if cmdlines: for cl in cmdlines: if cl not in rule_cmdlines: break else: return self.rules[key] else: return self.rules[key]`

`in` on a tuple is element equality (D5): each `cmdlines` string must equal one whole argument; a substring of an argument does not match. No parent, ancestor, cgroup, session or focus field exists in the rule (the attributes copied from a type are listed at lines 614-615: `"nice", "ioclass", "ionice", "sched", "rtprio", "oom_score_adj", "cgroup"`, where `cgroup` names an Ananicy-defined CPU-quota group to put the process in, not a cgroup to match).

`sources/ananicy/ananicy.py` lines 614-615:
> `for attr in ("nice", "ioclass", "ionice", "sched", "rtprio", "oom_score_adj", "cgroup"):`

### D3. Shipped rules that use `cmdlines`
`grep -rn "cmdlines" ananicy.d disabled-rules` finds 2 lines, both in `ananicy.d/00-default/services/`. The `.rules` files under `ananicy.d/00-default` number 376 and contain 861 lines beginning with `{` (counted with `find ananicy.d/00-default -name "*.rules" | xargs grep -h '^ *{' | wc -l`); `ananicy.d/rules.broken` is a single text file, not a directory, and holds no `.rules` file.

`sources/ananicy/ananicy.d/00-default/services/freenet.rules` lines 3-5:
> {"name":"java", "cmdlines":["freenet.node.NodeStarter"], "type":"service,CPU_U,IO_L"}
> # NOTE: freenet is not supposed to be reniced

`sources/ananicy/ananicy.d/00-default/services/yacy.rules` lines 2-3:
> {"name":"yacy", "type":"service"} {"name":"java", "cmdlines":["net.yacy.yacy"], "type":"service"}

The types these use. `sources/ananicy/ananicy.d/00-types.types` lines 80-81:
> {"type":"service", "nice":1, "ionice":5} {"type":"service,CPU_U,IO_L", "ionice":7}

So the freenet rule sets only `ionice` 7 and the yacy rule nice 1 and `ionice` 5. No shipped rule names `java` without `cmdlines` (`grep -rn '"name": *"java"'` over `ananicy.d` and `disabled-rules` returns only these two lines).

### D4. Two rules matching one process
The first key in the rules dictionary's order that matches wins, trying the exe name against all rules before the status name. A rule's own values override its type's. `sources/ananicy/ananicy.py` lines 616-620:
> `tmp = _type.get(attr) if not tmp: continue if not line.get(attr): line[attr] = tmp`

Files load in sorted path order, lines in file order. `sources/ananicy/ananicy.py` line 675:
> `entries = sorted(os.listdir(path))`

A later rule with the same name and the same `cmdlines` set replaces the earlier one (comment and assignment). `sources/ananicy/ananicy.py` lines 626-636:
> `# might be best not to do this so that rules can be overwritten by the user #if name in self.rules: # raise Failure(f'Duplicate name "{name}": ')`

`sources/ananicy/ananicy.py` line 636:
> `self.rules[key] = {`

Python dictionaries keep insertion order and a replaced key keeps its place (D5). So a rule `{"name":"java"}` without `cmdlines`, if loaded before a `java` rule with `cmdlines`, would match every `java` process first and shadow it; the upstream set has none (D3). A rule is applied once per new thread: `proc_map_update` returns only threads not seen before (lines 695-711) and the loop sleeps `check_freq`, default 5 seconds. `sources/ananicy/ananicy.py` line 395:
> `self.check_freq = 5`

### D5. Python standard library: dict order and `in` on a sequence
- **Built-in Types, Python 3.12 documentation** — Python Software Foundation. Accessed 2026-12-19 (HTTP 200). The Ananicy repository does not state a Python version; 3.12 was read.
- URL: https://docs.python.org/3.12/library/stdtypes.html
- SHA-256: `e0c8755e36467d8784cda7795f94259ee5b0fe47886a9e55eb2dd42e4737b585`
- Local copy: `sources/python-stdtypes/stdtypes.html`
- Primary text? Yes. Read: the common sequence operations table rows for `in`/`not in`, and the dict paragraph on ordering.

`sources/python-stdtypes/stdtypes.html` lines 1109-1110:
> if an item of s is equal to x

`sources/python-stdtypes/stdtypes.html` lines 4927-4928:
> Dictionaries preserve insertion order. Note that updating a key does not affect the order.

---

## E. Summary per tool

| tool | (a) focused window | (b) how started | (c) name / command line | values set | two rules on one process | ships by default |
|---|---|---|---|---|---|---|
| system76-scheduler 2.0.2 | PID received over D-Bus `SetForegroundProcess`; the PID and its descendants get profile `foreground` (nice 0), all other unclaimed processes `background` (nice 6) (A4) | `parent=` (direct parent's name), `descends=` (any ancestor's name), `cgroup=` (wildcard on the cgroup path), combined with AND, negated by `!`; `include`/`exclude` per profile (A4) | exact executable basename ("name"), exact executable path ("cmdline", from `/proc/<pid>/exe`, not argv), and `name=` wildcard (A4) | nice -20..19, SCHED_OTHER/BATCH/IDLE/FIFO/RR, I/O class; per thread (A5) | exception > exact cmdline > exact name > conditions (first profile in HashMap order whose include holds and no exclude holds) > PipeWire > foreground/background; same name: later file wins (A6) | Debian package enables the service on install; `pop-desktop` Recommends it on jammy, noble, resolute branches; focus caller is Pop Shell (GNOME); no COSMIC caller found (A7, A8) |
| KDE Plasma 6.8.4 | none found | own units placed in `session.slice`/`background.slice` by service files; no weight set (B3) | none | KWin raises only its own threads to SCHED_RR (B2) | — | — |
| uresourced 0.5.6 | `xdg.inactive-since` xattr on the app's user-unit cgroup, written by mutter; -1 = focused (C3, C4) | unit must be under the user's `app.slice`; shipped drop-ins move named units into `app.slice`/`session.slice` (C3) | none | systemd `CPUWeight`/`IOWeight` of the user unit: 100 unfocused, 300 focused, +200 for audio or GameMode (C5) | additive, one weight pair per unit; no rules to conflict (C6) | app part off by default upstream; Fedora rawhide builds it on (C7) |
| Ananicy `1e2cc9a6` | none | none | exe basename or status name, exact; `cmdlines`: every listed string must equal one whole argv element (D2) | per rule/type: nice, ionice/ioclass, sched, rtprio, oom_score_adj, Ananicy cgroup (D2) | first match in load order (sorted files, line order), exe name before status name; same key replaced in place (D4) | not established here (packaging not read); 2 of 861 shipped rule lines use `cmdlines` (D3) |

---

## F. Not read

Listed so that nothing below is taken as checked:
- system76-scheduler: the 10 commits on `master` after tag 2.0.2 (seen only as titles and the diff headers of `daemon/src/main.rs`, `daemon/src/service.rs`, `data/config.kdl` in the GitHub compare API: among them "fix: add missing loop in process scheduler refresh task", "config: update rules for COSMIC apps", "feat: watch processes directly from the kernel", "config: add fifo priorities for sound servers"); `daemon/src/pw.rs` was fetched but its PipeWire matching not analysed; the `wildmatch` crate's pattern syntax; execsnoop-bpfcc's output format (bpfcc-tools); Pop!_OS release notes, ISO manifests and seed files; how apt treats Recommends.
- Pop Shell branch master_noble and other branches; COSMIC repositories other than cosmic-comp (cosmic-session, cosmic-settings-daemon, cosmic-workspaces-epoch: a code search was started and hit GitHub's rate limit before returning results for the last two).
- KDE: frameworks (kded, KIO, Baloo), plasma-systemmonitor, libksysguard, kde-cli-tools, kwin scripts and effects outside the repositories cloned; KDE documentation.
- uresourced: `src/r-manager.c` beyond the grep; `cgroupify/cgroupify.c` beyond its header; the system unit and D-Bus policy files; GNOME Shell code paths that start apps in `app-gnome-*.scope` units.
- Fedora: comps (`comps-f4x.xml.in` not reached at pagure.io; the comps repository's current location not found), the systemd preset files, the f43 and f44 branches of the spec.
- Ananicy: packaging in any distribution; `ananicy.py` outside the lines named in D1; the 374 other `.rules` files beyond the counts; `disabled-rules` beyond the grep.
- Not searched at all: GNOME (beyond mutter's xattr), Xfce, Cinnamon, MATE, Budgie, Hyprland/sway plugins; ananicy-cpp and CachyOS rules (in `docs/references.md` as `ananicy-rules`/`cachyos-settings` already); Feral GameMode (already `feral-gamemode`/`gamemode-docs`); auto-cpufreq, TuneD, irqbalance, nohang, systemd-oomd, rtkit.

---

## Verification

Each quote block (a run of `>` lines) was checked by `sources/scripts/check_quotes.py` against the cited lines of the local copy named in the line before it: one wrapping pair of backticks removed per quote line, lines joined, whitespace runs collapsed; the cited file lines joined with the same collapse (HTML: tags replaced by spaces and entities unescaped); PASS = the quote is a substring of the cited lines. Result of the final run (`python3 -I sources/scripts/check_quotes.py .` from the task directory): 124/124 quote blocks PASS; an earlier run failed 8 blocks (two quotes joining non-adjacent lines, three line ranges one line short, two misread `debian/control` lines), which were corrected against the copies before the final run. Every SHA-256 written in this record was also matched against a `shasum -a 256` of the local copies (61 distinct values, all found). The tables of shipped values in A5, C5 and E, the counts in D3, and the search results in A7 and B1 are not quote lines; they were read from the same copies and from the commands named, not machine-checked by that script.
