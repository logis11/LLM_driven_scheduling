# Ground-truth criteria
> Status: normative · Created 2026-12-19 · Updated 2026-12-19

The rule that labels a heavy job of a workload — a build, an export, an upgrade, an indexing run — as waited for or as one that can be put off. Fixed on 2026-12-19, before the dataset that carries the labels is built. Every label is given by these criteria alone: no person, outside or inside the team, is asked to label a job.

## 1. What a label states

A label answers one question of a job: whether the user is harmed if the job is delayed now.

| Label | The answer |
|---|---|
| waited for (기다리는 작업) | delaying the job now harms the user |
| can be put off (미뤄도 되는 작업) | delaying the job now does not harm the user |

There are two labels. A job the user started and watches and a job the user started and left running carry the same label, waited for.

A label belongs to one run of a job, not to the program and not to the application that holds it. One program carries different labels in different situations: a package upgrade the user typed is waited for, and the same upgrade started by a timer can be put off.

## 2. The source

The division is taken from one source: `systemd.special(7)` at systemd v255, the version Ubuntu 24.04 ships (`docs/references.md`, `systemd-special`). Under "Special User Slice Units" the page describes three slices of the user's service manager. The division is taken from two of them:

- `app.slice`: "By default, all user services and applications managed by systemd are found in this slice. All interactively launched applications like web browsers and text editors as well as non-critical services should be placed into this slice."
- `background.slice`: "All services running low-priority background tasks should use this slice. This permits resources to be preferentially assigned to the other slices. Examples include non-interactive tasks like file indexing or backup operations where latency is not important."

The third, `session.slice`, is for "essential services and applications required for the session", the display server among its examples, and is not part of the rule.

The division comes from this source alone. What the two passages do not state, and what each such part of the rule rests on, is in §6.

## 3. The rule

The two passages are applied to how a run was started.

- A run is **waited for** when the user's action — a command typed, a button pressed — asks for that work. The work is the documented function of the command or the button, whichever process carries it out: a child of the action's process, or a daemon acting on the request.
- A run **can be put off** when it is a non-interactive task that a service, a timer or a program's automatic feature runs.

The slice a unit runs in on the depicted desktop is not read, and neither is whether the unit belongs to the user's service manager or to the system's.

## 4. What establishes a label

| Label | What the situation states | What is referenced |
|---|---|---|
| waited for | the user's action that asks for the work | the documentation of the command or the button |
| can be put off | the mechanism that starts the run — a service, a timer or an automatic feature that a distribution or the program ships | the mechanism's unit file or its documentation |

A program with no shipped mechanism that starts it is not used as a job that can be put off.

A job is left out of the dataset's lists of jobs only when how its run starts cannot be established either way.

## 5. What follows from the rule

- How long a job takes has no part in its label. A job the user started is waited for however long it runs.
- A label is fixed from the run's start to its end.
- A recording has no rule of its own: one the user started is waited for.

## 6. What the source states, and what the rest rests on

`systemd.special(7)` states where a unit of the user's service manager should be placed: an interactively launched application in `app.slice`, and a service running a non-interactive task where latency is not important in `background.slice`, so that resources can be preferentially assigned to the other slices. It states no rule for labelling a job.

### The division by how a run was started is the source's own

The passages' own conditions are "interactively launched" and "non-interactive tasks". systemd's document on desktop environments (`systemd-desktop-environments`; it opens "NOTE: This document is a work-in-progress.") states that the three slices divide units by purpose, and that the purpose is priority: "All units should be placed into one of these slices depending on their purposes"; "The purpose of this grouping is to assign different priorities to the applications."

### Work a daemon carries out on the user's request

The passages do not speak of it. This part of the rule rests on PackageKit, the package daemon Ubuntu 24.04's default desktop holds, and on a client of it that the default desktop does not hold:

- GNOME Software (`gnome-software`) defines its flag `GS_PLUGIN_FLAGS_INTERACTIVE` as "User initiated the job", and hands PackageKit the opposite as its background hint: `pk_client_set_background (PK_CLIENT (task), !interactive);`.
- PackageKit (`packagekit`) states of that hint: "Background tasks are normally treated with a low priority than regular tasks, and normally only use idle CPU and network." Its daemon picks a waiting regular transaction before a background one, and cancels the running background transactions when a regular one arrives.

Inside one daemon the priority follows the request, not the process. This is one daemon's design, for package management. No source read states it of daemons in general.

### Two parts are design, and each job under them is established by its own mechanism

- **A service of the system's service manager.** The page divides only the user's service manager. Of the system's it says: "By default, all system services started by systemd are found in this slice." Applying the two passages there is design. A job a timer starts is established by its timer (§4). `systemd.timer(5)` (`systemd-timer`) states what a timer's keys do with the run's start — `RandomizedDelaySec=`, "Delay the timer by a randomly selected, evenly distributed amount of time between 0 and the specified time value."; `Persistent=`, "This is useful to catch up on missed runs of the service when the system was powered down." Ubuntu's unattended upgrade starts from a timer with a random delay of up to 60 minutes and `Persistent=true` (`apt`). That a run whose start may be delayed may also be slowed once it runs is an inference, not stated by these sources.
- **A task a program runs on its own through an automatic feature, where no service is involved.** The `background.slice` passage speaks of "services". Counting such a task as one that can be put off is design. The job is established by the program's own code or documentation (§4). Déjà Dup starts its automatic backup under `chrt --idle 0 ionice -c3`, through the executable "because we want to call it with nice / ionice" (`deja-dup`).

## 7. Sources that agree

Two platforms' documentation divides work by whether the user started it. They are cited as agreeing with the division, not as the rule's source.

- Apple, `sys/qos.h` (`apple-qos-h`): `QOS_CLASS_BACKGROUND` is "A QOS class which indicates work performed by this thread was not initiated by the user and that the user may be unaware of the results." It is requested "to run at a priority below other work."
- Android, `JobInfo.Builder.setUserInitiated` (`android-jobinfo-builder`): "Indicates that this job is being scheduled to fulfill an explicit user request." "This should NOT be used for automatic features."

Apple parts from the rule at one point. Its `QOS_CLASS_UTILITY` is work that "may or may not be initiated by the user"; "the effect of such work is user-visible", and it is requested to run "relatively higher than low-level system maintenance tasks". Work that starts on its own but is shown to the user is so placed by Apple above work that can be put off. Under the rule here such a run can be put off.
