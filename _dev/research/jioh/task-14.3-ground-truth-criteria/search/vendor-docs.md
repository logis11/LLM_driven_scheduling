# Vendor and project primary sources: criteria separating work whose delay hurts the user from deferrable or low-priority work

Access date for every source: 2026-12-19. Every quote below (lines starting with `>`) was copied from the locally fetched copy named in that source's record and machine-checked against it (whitespace-normalised substring match; see "Verification" at the end). Nothing here is from memory. Category definitions are quoted, not paraphrased; where a source gives only names or only a mechanism and no criterion, that is said.

Layout of each record: metadata; "Deciding facts" (which property of the work decides its category, each with quote and location); "Categories"; "Numbers"; "Primary text?".

---

## A. Microsoft Windows

### A1. Quality of Service (Win32)
- **Quality of Service** — Microsoft Learn (Win32 apps, Processes and Threads). Date printed: "Last updated on 2025-12-09". Accessed 2026-12-19 (HTTP 200).
- URL: https://learn.microsoft.com/en-us/windows/win32/procthread/quality-of-service
- SHA-256 of fetched copy: `530d7153e8c760498dceb4d80cf532c6049152acf5bdbc28c3864f35fcf40ae8`
- Local copy: `sources/vendor/ms-qos/page.html`
- Primary text? Yes: the vendor's own documentation page.

Deciding facts:
- Window focus and visibility of the owning process, and audibility. Section "Quality of Service classification", table row "Visible":
> Processes which directly own a window (or are descendants of window owning processes) are assigned a QoS level according to their visibility and focus state:

  The nested table in that row maps window state to level: "In Focus" -> "High"; "Visible" -> "Medium"; "Minimized, or Fully Occluded" -> "Low".
- Audibility. Same table, row "Audible":
> Processes which are determined to be playing audio are HighQoS.

- Explicit tagging by the developer (row "API"), and a heuristic fallback (row "Heuristic"):
> Threads which are not classified by the above sources are automatically assigned a QoS level by the system. These heuristics include (but are not limited to) thread priority, where threads running with reduced thread priority can imply a lower QoS level.

- User inactivity. Section "How to Disable User Inactivity Feature":
> By default, Windows may lower the QoS policy of a foreground application to Medium QoS after a period of user inactivity where no input is detected.

Categories (section "Quality of Service levels", table; the "Description" cell of each row, verbatim):
- High:
> Windowed applications that are in the foreground and in focus, or audible, and explicitly tag processes with SetProcessInformation or threads with SetThreadInformation

- Medium:
> Windowed applications that may be visible to the end user but are not in focus. Also includes lowering the QoS of the foreground application after a period of user inactivity (on battery only).

- Low:
> Windowed applications that are not visible or audible to the end user.

- Utility:
> Background services

- Eco:
> Applications that explicitly tag processes with SetProcessInformation or threads with SetThreadInformation.

- Media:
> Threads explicitly tagged by the Multimedia Class Scheduler Service to denote multimedia batch buffering.

- Deadline:
> Threads explicitly tagged by Multimedia Class Scheduler Service to denote that audio threads require performance to meet deadlines.

Numbers: none. The page gives no duration for "a period of user inactivity".

### A2. Introducing EcoQoS (blog)
- **Introducing EcoQoS** — Microsoft, Windows Performance and Diagnostics DevBlog (author printed: Raymond Li). Date printed: April 21st, 2021. Accessed 2026-12-19 (HTTP 200).
- URL: https://devblogs.microsoft.com/performance-diagnostics/introducing-ecoqos/
- SHA-256 of fetched copy: `f866dbd2738d4e036c3f119407123b5d56c8f9613b6c167174cff2f34cf7e537`
- Local copy: `sources/vendor/ms-ecoqos-blog/page.html`
- Primary text? Yes: vendor blog post announcing the feature.

Deciding facts: whether the work has a performance or latency requirement. Section "Introduction"/"Motivation" paragraph:
> This new QoS level is valuable for workloads that do not have a significant performance or latency requirement, to enable them to always run in an energy efficient manner.

> The usage of EcoQoS is ideal for background services, updaters, sync engines, indexing services, and more, where energy efficiency is the focus.

Categories: EcoQoS versus the other QoS levels (defined in A1). Numbers: none that state a criterion.

### A3. Introducing Power Throttling (blog)
- **Introducing Power Throttling** — Microsoft, Windows Insider Blog (author printed: Bill Karagounis). Date printed: April 18, 2017. Accessed 2026-12-19 (HTTP 200).
- URL: https://blogs.windows.com/windows-insider/2017/04/18/introducing-power-throttling/
- SHA-256 of fetched copy: `b9095b80a114428151f4be200c550801537204f7e3e08dc3fec413d0ede123c9`
- Local copy: `sources/vendor/ms-power-throttling-blog/page.html`
- Primary text? Yes: vendor blog post announcing the feature.

Deciding facts: foreground status, audio playback, and inferred user interaction. Paragraph beginning "How does it work?":
> The OS identifies work that is important to you (apps in the foreground, apps playing music, as well as other categories of important work we infer from the demands of running apps and the apps the user interacts with).

Categories: "background work" versus "work that is important to you"; first paragraph (the sentence opens with the words With “Power Throttling”, after which the fetched copy carries a stray control character, so the quote starts just after it):
> when background work is running, Windows places the CPU in its most energy efficient operating modes – work gets done, but the minimal possible battery is spent on that work.

Numbers: none that state a criterion.

### A4. Reduce Process Interference with Task Manager Efficiency Mode (blog)
- **Reduce Process Interference with Task Manager Efficiency Mode** — Microsoft, Windows Performance and Diagnostics DevBlog (author printed: Claton Hendricks). Date printed: February 16th, 2022. Accessed 2026-12-19 (HTTP 200).
- URL: https://devblogs.microsoft.com/performance-diagnostics/reduce-process-interference-with-task-manager-efficiency-mode/
- SHA-256 of fetched copy: `6981a2c292cc479d7a08bd4ec347f231e644b637da630a734feb0742f7f79f7d`
- Local copy: `sources/vendor/ms-efficiency-mode-blog/page.html`
- Primary text? Yes: vendor blog post.

Deciding facts: whether the user is actively using the process. Paragraph under the mechanism description:
> When Efficiency mode is enabled on a process, it a) reduces process base priority to low, and b) sets QoS mode to EcoQoS. Low priority ensures that this process does not interfere with higher priority processes that the user is actively using.

Categories: none defined beyond "foreground" versus "background" work used as terms. Numbers: none that state a criterion (the page's "14% ~ 76%" figures are measured results, not thresholds).

### A5. Scheduling Priorities (Win32)
- **Scheduling Priorities** — Microsoft Learn (Win32 apps, Processes and Threads). Date printed: "Last updated on 2025-07-14". Accessed 2026-12-19 (HTTP 200).
- URL: https://learn.microsoft.com/en-us/windows/win32/procthread/scheduling-priorities
- SHA-256 of fetched copy: `b037154ee148a746b0634b74346da9914c197465c7fc0916804d4c5f123d2f8c`
- Local copy: `sources/vendor/ms-scheduling-priorities/page.html`
- Primary text? Yes.

Deciding facts: whether the thread handles user input, and whether the work is a processor-intensive background thread. Section "Priority Level":
> A typical strategy is to use THREAD_PRIORITY_ABOVE_NORMAL or THREAD_PRIORITY_HIGHEST for the process's input thread, to ensure that the application is responsive to the user. Background threads, particularly those that are processor intensive, can be set to THREAD_PRIORITY_BELOW_NORMAL or THREAD_PRIORITY_LOWEST, to ensure that they can be preempted when necessary.

- Section "Priority Class":
> Processes that monitor the system, such as screen savers or applications that periodically update a display, should use IDLE_PRIORITY_CLASS.

> The high-priority class should be reserved for threads that must respond to time-critical events.

Categories: six process priority classes (IDLE, BELOW_NORMAL, NORMAL, ABOVE_NORMAL, HIGH, REALTIME) and seven thread priority levels; the page does not define "background thread". Numbers: priority levels "range from zero (lowest priority) to 31 (highest priority)" (scheduler scale, not a user-delay threshold).

### A6. Priority Boosts (Win32)
- **Priority Boosts** — Microsoft Learn (Win32 apps, Processes and Threads). Date printed: "Last updated on 2025-07-14". Accessed 2026-12-19 (HTTP 200).
- URL: https://learn.microsoft.com/en-us/windows/win32/procthread/priority-boosts
- SHA-256 of fetched copy: `d8a425e39293c61b08b0b7c3bef9defbefc4231397b7e6e1535f602e73935349`
- Local copy: `sources/vendor/ms-priority-boosts/page.html`
- Primary text? Yes.

Deciding facts: which process owns the foreground window; whether a window just received input. Bulleted list after "The system boosts the dynamic priority of a thread to enhance its responsiveness as follows.":
> When a process that uses NORMAL_PRIORITY_CLASS is brought to the foreground, the scheduler boosts the priority class of the process associated with the foreground window, so that it is greater than or equal to the priority class of any background processes.

> When a window receives input, such as timer messages, mouse messages, or keyboard input, the scheduler boosts the priority of the thread that owns the window.

Categories: "foreground" process versus "background processes" (used, not defined beyond owning the foreground window). Numbers: none about user delay.

### A7. SetThreadPriority function — background processing mode
- **SetThreadPriority function (processthreadsapi.h)** — Microsoft Learn (Win32 API reference). Date printed: "Last updated on 2022-09-23". Accessed 2026-12-19 (HTTP 200).
- URL: https://learn.microsoft.com/en-us/windows/win32/api/processthreadsapi/nf-processthreadsapi-setthreadpriority
- SHA-256 of fetched copy: `83d7d77ed5efc995df5a8306c485f4394258aa01ed6fffb408ad7b88c4aa244a`
- Local copy: `sources/vendor/ms-setthreadpriority/page.html`
- Primary text? Yes.

Deciding facts: whether the thread interacts with the user. Section "Remarks":
> Threads that perform background work should use the THREAD_MODE_BACKGROUND_BEGIN and THREAD_MODE_BACKGROUND_END values to adjust their resource scheduling priorities; threads that interact with the user should not use THREAD_MODE_BACKGROUND_BEGIN.

> For threads that perform background work such as file I/O, network I/O, or data processing, it is not sufficient to adjust the CPU scheduling priority; even an idle CPU priority thread can easily interfere with system responsiveness when it uses the disk and memory.

- Parameter table, THREAD_MODE_BACKGROUND_BEGIN:
> Begin background processing mode. The system lowers the resource scheduling priorities of the thread so that it can perform background work without significantly affecting activity in the foreground.

Categories: "background work" versus threads "that interact with the user". Numbers: none.

### A8. Automatic maintenance (Task Scheduler)
- **Automatic maintenance** — Microsoft Learn (Win32 apps, Task Scheduler). Date printed: "Last updated on 2020-09-19". Accessed 2026-12-19 (HTTP 200).
- URL: https://learn.microsoft.com/en-us/windows/win32/taskschd/task-maintenence
- SHA-256 of fetched copy: `4817890d302cd2c540a11bc7309b5e029ddd57b0946660cb9e5c6f507d126e0d`
- Local copy: `sources/vendor/ms-task-maintenance/page.html`
- Primary text? Yes.

Deciding facts:
- Absence of an exact time requirement. First paragraph:
> Specifically, WAM allows you to add activities that require regular scheduling, but that don't have exact time requirements.

> The system chooses those times based on minimal impact to the user, PC performance, and energy efficiency.

- Whether the user is using the machine (idle) and the power source. Section "How scheduled maintenance works":
> Task Scheduler maintenance tasks are opportunistic tasks that run when the machine is idle and on AC power.

> Make sure that your scenario will still provide value to the user, even if it is delayed. If the user is actively using the machine, then the system defers maintenance until a later time. The system also suspends any executing maintenance task if the user returns to using the PC.

- A "critical" mark and a deadline. Same section:
> The system restarts a suspended maintenance task during the next idle period; however, the system won't suspend any task marked as critical. Instead, the system allows a critical task to complete, regardless of user action.

> A deadline is defined as a recurring timeframe in which the system must successfully perform the task at least once.

Categories: "maintenance activity" (first sentence):
> Maintenance activity refers to an application or process that helps maintain the health and performance of a Windows PC.

Numbers (exact wording):
> perhaps there are too many scheduled events to fit into the 1-hour maintenance window

> A period must be at least one day, meaning that you can't schedule a task to occur multiple times in a day.

> On Windows 7, a maintenance task runs exclusively during maintenance hour, defaulting to 3 AM, and configurable via Group Policy.

### A9. Task idle conditions (Task Scheduler)
- **Task idle conditions** — Microsoft Learn (Win32 apps, Task Scheduler). Date printed: "Last updated on 2020-09-19". Accessed 2026-12-19 (HTTP 200).
- URL: https://learn.microsoft.com/en-us/windows/win32/taskschd/task-idle-conditions
- SHA-256 of fetched copy: `66ff7fcaf8fc395eba99bc9afd2a8847c0a067b7cc18fed9361ab35e097b238c`
- Local copy: `sources/vendor/ms-task-idle-conditions/page.html`
- Primary text? Yes.

Deciding facts: user absence (no input) and low resource consumption define "idle", the state in which idle-triggered work may run. Section "Detecting the idle state":
> Task Scheduler checks for an idle state using two criteria: user absence, and a lack of resource consumption. The user is considered absent if there is no keyboard or mouse input during this period of time. The computer is considered idle if all the processors and all the disks were idle for more than 90% of the last detection interval.

> In Windows 7, Task Scheduler considers a processor as idle even when low priority threads (thread priority < normal) execute.

Numbers (exact wording, same section):
> In Windows 7, the Task Scheduler verifies that the computer is in an idle state every 15 minutes.

> By default, the user is considered absent after four minutes of no keyboard or mouse input. The resource consumption verification time is shortened to 10 minute intervals when the user is present. When the user is away, the verification time is shortened to 30 second intervals.

> In Windows 8, the CPU and IO thresholds are set to 80%.

> To mark the end of the idle state, Task Scheduler revises the resource consumption once in 90 minutes.

Categories: idle versus not idle (machine state, not a category of work).

### A10. UWP background tasks: guidelines, and "Support your app with background tasks"
- **Guidelines for background tasks** — Microsoft Learn (UWP). Date printed: "Last updated on 2022-10-20". Accessed 2026-12-19 (HTTP 200).
- URL: https://learn.microsoft.com/en-us/windows/uwp/launch-resume/guidelines-for-background-tasks
- SHA-256 of fetched copy: `9db58b5eacc2ecbb3cf941fea83f89547913ce98d885d6ce0c7320e277599727`
- Local copy: `sources/vendor/ms-uwp-bgtask-guidelines/page.html`
- Primary text? Yes.
- **Support your app with background tasks** — Microsoft Learn (UWP). Date printed: "Last updated on 2026-11-05". Accessed 2026-12-19 (HTTP 200).
- URL: https://learn.microsoft.com/en-us/windows/uwp/launch-resume/support-your-app-with-background-tasks
- SHA-256 of fetched copy: `966df8ed2c7211c7f58075774dbd302e8c8271ee5f750c1eff84c3363a9a9187`
- Local copy: `sources/vendor/ms-uwp-support-bgtasks/page.html`
- Primary text? Yes.

Deciding facts: the trigger type of the task, and whether the app is the foreground app. Guidelines page, "CPU quotas" item:
> Background tasks are limited by the amount of wall-clock usage time they get based on trigger type. Most triggers are limited to 30 seconds of wall-clock usage, while some have the ability to run up to 10 minutes in order to complete intensive tasks. Background tasks should be lightweight to save battery life and provide a better user experience for foreground apps.

- Guidelines page, "Things to avoid":
> Do not rely on user interaction in background tasks.

(The next quotes are from the second page, ms-uwp-support-bgtasks.)
- Section "Background task resource constraints":
> Background tasks are lightweight. Keeping background execution to a minimum ensures the best user experience with foreground apps and battery life. This is enforced by applying resource constraints to background tasks.

> Background tasks are limited to 30 seconds of wall-clock usage.

- Section "Background task resource guarantees for real-time communication" (tasks using ControlChannelTrigger and PushNotificationTrigger):
> The system always treats these as critical background tasks.

- Section "Maintenance trigger":
> Maintenance tasks only run when the device is plugged in to AC power.

Numbers (exact wording): "30 seconds of wall-clock usage"; "up to 10 minutes"; and, in the timer-trigger table row of the second page:
> Background tasks can run as frequently as every 15 minutes, and they can be set to run at a certain time by using the TimeTrigger.

### A11. BG_JOB_PRIORITY (Background Intelligent Transfer Service)
- **BG_JOB_PRIORITY enumeration (bits.h)** — Microsoft Learn (Win32 API reference). Date printed: "Last updated on 2024-02-22". Accessed 2026-12-19 (HTTP 200).
- URL: https://learn.microsoft.com/en-us/windows/win32/api/bits/ne-bits-bg_job_priority
- SHA-256 of fetched copy: `e577700e121661f516eef5045677d5dc9652c23e9d20ff5bcd876d2e15d23500`
- Local copy: `sources/vendor/ms-bits-job-priority/page.html`
- Primary text? Yes.

Deciding facts: the page states the effect of each level, not which work belongs in it. Section "Constants":
> Transfers the job in the foreground. Foreground transfers compete for network bandwidth with other applications, which can impede the user's network experience. This is the highest priority level.

> Transfers the job in the background with a normal priority. Background transfers use idle network bandwidth of the client to transfer files. This is the default priority level.

Categories: BG_JOB_PRIORITY_FOREGROUND, _HIGH, _NORMAL, _LOW. Numbers: none.

### A12. Multimedia Class Scheduler Service
- **Multimedia Class Scheduler Service** — Microsoft Learn (Win32 apps, Processes and Threads). Date printed: "Last updated on 2025-07-14". Accessed 2026-12-19 (HTTP 200).
- URL: https://learn.microsoft.com/en-us/windows/win32/procthread/multimedia-class-scheduler-service
- SHA-256 of fetched copy: `19ab8acbe37996f6310ccaea0fdc2c9689e628a873547f47862ba677da69b044`
- Local copy: `sources/vendor/ms-mmcss/page.html`
- Primary text? Yes.

Deciding facts: time-sensitivity of multimedia processing; whether a task has a user interface. First paragraph and the task-registry table ("Background Only" row):
> The Multimedia Class Scheduler service (MMCSS) enables multimedia applications to ensure that their time-sensitive processing receives prioritized access to CPU resources.

> Indicates whether this is a background task (no user interface). The threads of a background task do not change because of a change in window focus.

Numbers (exact wording, "SystemResponsiveness" paragraph):
> For example, if this value is 20, then 20% of CPU resources are reserved for low-priority tasks.

### A13. Planning for performance (UWP) — interaction classes
- **Planning for performance** — Microsoft Learn (UWP). Date printed: "Last updated on 2025-07-14". Accessed 2026-12-19 (HTTP 200).
- URL: https://learn.microsoft.com/en-us/windows/uwp/debug-test-perf/planning-and-measuring-performance
- SHA-256 of fetched copy: `39deb0168be623f3b08fcb654f24f46d4731b509c66b2374721f1408b75997ac`
- Local copy: `sources/vendor/ms-uwp-planning-performance/page.html`
- Primary text? Yes.

Deciding facts: this page does not classify work as deferrable; it states elapsed-time ranges per kind of user interaction. Section "Specifying goals":
> Think of the acceptable ranges of elapsed time (interaction classes) it takes for users to complete their tasks in your app. For each interaction class assign a label, a perceived user sentiment, and ideal and maximum durations. Here are some suggestions.

> A user might consider an app launch time of less than one second to be excellent, less than 5 seconds to be good, and greater than 5 seconds to be poor.

Categories and numbers (the page's table, cells verbatim):

| Interaction class label | User perception | Ideal | Maximum | Examples |
|---|---|---|---|---|
| Fast | Minimally noticeable delay | 100 milliseconds | 200 milliseconds | Bring up the app bar; press a button (first response) |
| Typical | Quick, but not fast | 300 milliseconds | 500 milliseconds | Resize; semantic zoom |
| Responsive | Not quick, but feels responsive | 500 milliseconds | 1 second | Navigate to a different page; resume the app from a suspended state |
| Launch | Competitive experience | 1 second | 3 seconds | Launch the app for the first time or after it has been previously terminated |
| Continuous | No longer feels responsive | 500 milliseconds | 5 seconds | Download a file from the Internet |
| Captive | Long; user could switch away | 500 milliseconds | 10 seconds | Install multiple apps from the Store |

### A14. PROCESS_POWER_THROTTLING_STATE — read, no criterion
- **PROCESS_POWER_THROTTLING_STATE structure (processthreadsapi.h)** — Microsoft Learn (Win32 API reference). Date printed: "Last updated on 2022-11-01". Accessed 2026-12-19 (HTTP 200).
- URL: https://learn.microsoft.com/en-us/windows/win32/api/processthreadsapi/ns-processthreadsapi-process_power_throttling_state
- SHA-256 of fetched copy: `f21b2de0ecb1ca60cdccaf3cac8fd6211baee71dffa2206949833781fc98c567`
- Local copy: `sources/vendor/ms-power-throttling-state/page.html`
- Primary text? Yes.

The page defines the structure's members only ("Manages the execution speed of the process.") and states no criterion for which work should be throttled. Discarded as a source of a criterion.

---

## B. Android (Google)

### B1. Processes and app lifecycle
- **Processes and app lifecycle** — Google, Android Developers. Date printed: "Last updated 2026-11-19 UTC.". Accessed 2026-12-19 (HTTP 200).
- URL: https://developer.android.com/guide/components/activities/process-lifecycle
- SHA-256 of fetched copy: `3b6ae19bf325b9af0513b315867ec89753439d6e14fb4b1fa9a4dc042164ed3d`
- Local copy: `sources/vendor/android-process-lifecycle/page.html`
- Primary text? Yes.

Deciding facts: which app components are running in the process and their state (activity on top and being interacted with; visible activity; foreground service; started service), and how long a service has run. The hierarchy is stated as the order for killing processes under memory pressure:
> To determine which processes to kill when low on memory, Android places each process into an importance hierarchy based on the components running in them and the state of those components.

> When deciding how to classify a process, the system bases its decision on the most important level found among all the components currently active in the process.

- Dependencies raise importance (last paragraph):
> then process B's classification is always at least as important as process A's.

Categories (numbered list, in the page's order):
- Foreground process:
> A foreground process is one that is required for what the user is currently doing.

> It is running an Activity at the top of the screen that the user is interacting with (its onResume() method has been called).

- Visible process:
> A visible process is doing work that the user is currently aware of, so killing it has a noticeable negative impact on the user experience.

> It has a Service that is running as a foreground service, through Service.startForeground() (which asks the system to treat the service as something the user is aware of, or essentially as if it were visible).

- Service process:
> A service process is one holding a Service that has been started with the startService() method. Though these processes are not directly visible to the user, they are generally doing things that the user cares about (such as background network data upload or download), so the system always keeps such processes running unless there is not enough memory to retain all foreground and visible processes.

- Cached process:
> A cached process is one that is not currently needed, so the system is free to kill it as needed when resources like memory are needed elsewhere.

> Starting in Android 13, an app process may receive limited or no execution time until it enters one of the above active lifecycle states.

Numbers (exact wording):
> Services that have been running for a long time (such as 30 minutes or more) might be demoted in importance to let their process drop to the cached list.

### B2. ActivityManager.RunningAppProcessInfo — IMPORTANCE_* constants
- **ActivityManager.RunningAppProcessInfo (API reference)** — Google, Android Developers. Date printed: "Last updated 2026-12-17 UTC". Accessed 2026-12-19 (HTTP 200).
- URL: https://developer.android.com/reference/android/app/ActivityManager.RunningAppProcessInfo
- SHA-256 of fetched copy: `3008aecc29d6dad168684176309c50184a6efdc8b2d19902aee6573aaf346974`
- Local copy: `sources/vendor/android-runningappprocessinfo/page.html`
- Primary text? Yes.

Deciding facts: whether the process runs the UI the user is interacting with, is visible, is perceptible, or runs a foreground service. Section "Constants" (each constant's description):
> Constant for importance: This process is running the foreground UI; that is, it is the thing currently at the top of the screen that the user is interacting with.

> Constant for importance: This process is running a foreground service, for example to perform music playback even while the user is not immediately in the app. This generally indicates that the process is doing something the user actively cares about.

> Constant for importance: This process is running something that is actively visible to the user, though not in the immediate foreground.

> Constant for importance: This process is not something the user is directly aware of, but is otherwise perceptible to them to some degree.

> Constant for importance: This process contains services that should remain running. These are background services apps have started, not something the user is aware of, so they may be killed by the system relatively freely (though it is generally desired that they stay running as long as they want to).

> Constant for importance: This process is running the foreground UI, but the device is asleep so it is not visible to the user.

> Constant for importance: This process contains cached code that is expendable, not actively running any app components we care about.

Categories and their constant values as printed: IMPORTANCE_FOREGROUND 100; IMPORTANCE_FOREGROUND_SERVICE 125; IMPORTANCE_VISIBLE 200; IMPORTANCE_PERCEPTIBLE 230; IMPORTANCE_SERVICE 300; IMPORTANCE_TOP_SLEEPING 325; IMPORTANCE_CANT_SAVE_STATE 350; IMPORTANCE_CACHED 400; IMPORTANCE_GONE 1000. Numbers: no time thresholds.

### B3. JobInfo — PRIORITY_* constants (JobScheduler)
- **JobInfo (API reference)** — Google, Android Developers. Date printed: "Last updated 2026-12-17 UTC". Accessed 2026-12-19 (HTTP 200).
- URL: https://developer.android.com/reference/android/app/job/JobInfo
- SHA-256 of fetched copy: `293a6183f3fd680ce723b620511db30fdf98695e80993f9593f4576ba8ebcbf1`
- Local copy: `sources/vendor/android-jobinfo/page.html`
- Primary text? Yes.

Deciding facts: the user's expectation or knowledge of the task, whether the user requested it, and whether the user would think something is wrong if it did not run. Section "Constants":
- PRIORITY_MAX (500):
> This task is critical to user experience or functionality and should be run ahead of all other tasks. Only expedited jobs and user-initiated jobs can have this priority.

> Downloading or uploading some content the user requested to transfer immediately

- PRIORITY_HIGH (400):
> This task should be ordered ahead of most other tasks. It may be deferred a little, but if it doesn't run at some point, the user may think something is wrong.

- PRIORITY_DEFAULT (300):
> Default value for all regular jobs. As noted in JobScheduler, these jobs have a general execution time of 10 minutes. Receives the standard job management policy.

- PRIORITY_LOW (200):
> Low priority. The task provides some benefit to users, but is not critical and is more of a nice-to-have.

> A sample task of low priority: prefetching data the user hasn't requested

- PRIORITY_MIN (100):
> Job has minimal value to the user. The user has absolutely no expectation or knowledge of this task and it has no bearing on the user's perception of the app whatsoever.

> A sample task of min priority: uploading analytics

Numbers (exact wording): "a general execution time of 10 minutes" (PRIORITY_DEFAULT); and for PRIORITY_HIGH:
> Assuming all constraints remain satisfied (including ideal system load conditions), these jobs can have an execution time of at least 4 minutes.

### B4. JobInfo.Builder — setExpedited, setUserInitiated, setPrefetch, setRequiresDeviceIdle
- **JobInfo.Builder (API reference)** — Google, Android Developers. Date printed: "Last updated 2026-12-17 UTC". Accessed 2026-12-19 (HTTP 200).
- URL: https://developer.android.com/reference/android/app/job/JobInfo.Builder
- SHA-256 of fetched copy: `5afc03005dbd18da58ec07837193202d0327785e89eaaf3bed9f5b5a10fd3f32`
- Local copy: `sources/vendor/android-jobinfo-builder/page.html`
- Primary text? Yes.

Deciding facts:
- An explicit user request (setUserInitiated):
> Indicates that this job is being scheduled to fulfill an explicit user request. As such, user-initiated jobs can only be scheduled when the app is in the foreground or in a state where launching an activity is allowed, as defined here.

> This should NOT be used for automatic features.

- Importance and urgency declared by the app (setExpedited):
> Setting this to true indicates that this job is important and needs to run as soon as possible with stronger guarantees than regular jobs.

- Whether the device is in interactive use (setRequiresDeviceIdle):
> When set true, ensure that this job will not run if the device is in active use.

> In general, it means that the device is not currently being used interactively, and has not been in use for some time. As such, it is a good time to perform resource heavy jobs.

- Prefetch (setPrefetch):
> Setting this to true indicates that this job is designed to prefetch content that will make a material improvement to the experience of the specific user of this device.

Numbers (exact wording, setExpedited):
> Assuming all constraints remain satisfied (including ideal system load conditions), expedited jobs can have an execution time of at least 1 minute.

### B5. android.os.Process — THREAD_PRIORITY_* constants
- **Process (API reference)** — Google, Android Developers. Date printed: "Last updated 2026-12-17 UTC". Accessed 2026-12-19 (HTTP 200).
- URL: https://developer.android.com/reference/android/os/Process
- SHA-256 of fetched copy: `2b11e72c6a721e9645e8703f31ee3c399baef25e601f558bc139e17316cdcd7d`
- Local copy: `sources/vendor/android-os-process/page.html`
- Primary text? Yes.

Deciding facts: whether the thread runs a user interface the user is interacting with, updates the display, or is background. Section "Constants":
> Standard priority of threads that are currently running a user interface that the user is interacting with. Applications do not normally change to this priority; the system will automatically adjust your application threads as the user moves through the UI.

> Standard priority background threads. This gives your thread a significantly lower than normal priority, so that it will have less chance of impacting the responsiveness of the user interface.

> Standard priority of system display threads, involved in updating the user interface.

> Standard priority of the most important display threads, for compositing the screen and retrieving input events.

> Lowest available thread priority. Only for those who really, really don't want to run if anything else is happening.

Categories with constant values as printed: THREAD_PRIORITY_URGENT_AUDIO -19; THREAD_PRIORITY_AUDIO -16; THREAD_PRIORITY_VIDEO -10; THREAD_PRIORITY_URGENT_DISPLAY -8; THREAD_PRIORITY_DISPLAY -4; THREAD_PRIORITY_FOREGROUND -2; THREAD_PRIORITY_DEFAULT 0; THREAD_PRIORITY_BACKGROUND 10; THREAD_PRIORITY_LOWEST 19. Numbers: no time thresholds.

### B6. Better performance through threading
- **Better performance through threading** — Google, Android Developers. Date printed: "Last updated 2026-10-23 UTC.". Accessed 2026-12-19 (HTTP 200).
- URL: https://developer.android.com/topic/performance/threads
- SHA-256 of fetched copy: `33973f4a57ce2b04565a89f03b41da4c1bb79caf590c847cf07edc1fdd9acfdf`
- Local copy: `sources/vendor/android-threads/page.html`
- Primary text? Yes.

Deciding facts: urgency of the thread's work; app lifecycle state. Section "Thread priority":
> Your app should set the thread's priority to THREAD_PRIORITY_BACKGROUND for threads that are executing less-urgent work.

Numbers (exact wording):
> Generally, threads in the foreground group get about 95% of the total execution time from the device, while the background group gets roughly 5%.

### B7. App Standby Buckets
- **App Standby Buckets** — Google, Android Developers. Date printed: "Last updated 2026-12-16 UTC.". Accessed 2026-12-19 (HTTP 200).
- URL: https://developer.android.com/topic/performance/appstandby
- SHA-256 of fetched copy: `b9eda95e90fef7f3821f8391df6310e6997e5985f4336d6f1910b19e1924ef60`
- Local copy: `sources/vendor/android-appstandby/page.html`
- Primary text? Yes.

Deciding facts: how recently and how frequently the user uses the app (a property of the app, not of a piece of work):
> App Standby Buckets help the system prioritize apps' requests for resources based on how recently and how frequently the apps are used.

> On Android 9 (API level 28) and higher, when the user interacts with your app in certain ways, the system temporarily places your app into the active bucket.

Categories (section "Priority buckets", list):
> Active: app is being used or was used very recently.

> Working set: app is in regular use.

> Frequent: app is often used but not daily.

> Rare: app isn't frequently used.

> Restricted: app consumes a lot of system resources or might exhibit undesirable behavior.

Numbers (exact wording, section "Restricted"):
> On Android 12 (API level 31) and 12L (API level 32), the number of days is 45. Android 13 reduces the number of days to 8.

> You can run jobs once per day in a 10-minute batched session.

### B8. Power management resource limits
- **Power management resource limits** — Google, Android Developers. Date printed: "Last updated 2026-05-19 UTC.". Accessed 2026-12-19 (HTTP 200).
- URL: https://developer.android.com/topic/performance/power/power-details
- SHA-256 of fetched copy: `9939306f3a55178707d5c627ef873379afad6f6203da11df6ec40cf4dd316b8a`
- Local copy: `sources/vendor/android-power-buckets/page.html`
- Primary text? Yes.

Deciding facts: device state (charging, screen on, doze), app process state (visible/foreground, running a foreground service), and standby bucket:
> The system prioritizes apps' requests for resources based on the device state, app state and the app's standby bucket.

> Whether or not the system enforces the app standby bucket's resource limits depends on the app process importance.

Numbers (table "Resource limits based on app standby bucket"; cells verbatim, columns Regular jobs / Expedited jobs):
- Active:
> Up to 20 minutes in a rolling 60 minute period***

> Up to 30 mins in a rolling 24h period***

- Working set:
> Up to 10 minutes in a rolling 4 hour period

> Up to 15 minutes in a rolling 24h period

- Frequent:
> Up to 10 minutes in a rolling 12 hour period

- Rare:
> Up to 10 minutes in a rolling 24 hour period

- Restricted:
> Once per day for up to 10 minutes

> Up to 5 minutes in a rolling 24h window

- Table "Resource limits based on app state", row "App process is visible or in foreground state", Jobs cell:
> No execution limits

- The page's own caveat on these values:
> Note: The values in this table are not a guarantee of execution durations, as other device conditions or bucket changes can affect resource constraints. The values are also subject to change in future Android releases.

### B9. Optimize for Doze and App Standby
- **Optimize for Doze and App Standby** — Google, Android Developers. Date printed: "Last updated 2026-10-22 UTC.". Accessed 2026-12-19 (HTTP 200).
- URL: https://developer.android.com/training/monitoring-device-state/doze-standby
- SHA-256 of fetched copy: `a101b14688e288a92cd5b844683f4fc4e72fd0de20a215042d83a7685685a5d7`
- Local copy: `sources/vendor/android-doze-standby/page.html`
- Primary text? Yes.

Deciding facts: whether the device is in use (unplugged, stationary, screen off) and whether the app had recent user activity:
> Doze reduces battery consumption by deferring background CPU and network activity for apps when the device is unused for long periods of time. App Standby defers background network activity for apps with no recent user activity.

> If a user leaves a device unplugged and stationary for a period of time, with the screen off, the device enters Doze mode.

Categories: none of work. Numbers: none in the part read (first ~3,500 characters of the article: introduction, "Understand Doze", "Doze restrictions", start of "Doze checklist"); the rest of the page was fetched but not read.

### B10. Foreground services overview
- **Foreground services overview** — Google, Android Developers. Date printed: "Last updated 2026-12-16 UTC.". Accessed 2026-12-19 (HTTP 200).
- URL: https://developer.android.com/develop/background-work/services/fgs
- SHA-256 of fetched copy: `e5fe57440169b24a0f21c6306139fc838dd57283eb20bfe1afea3549c243eb89`
- Local copy: `sources/vendor/android-fgs/page.html`
- Primary text? Yes.

Deciding facts: whether the operation is noticeable to the user:
> Foreground services let you asynchronously perform operations that are noticeable to the user.

> Only use a foreground service when your app needs to perform a task that is noticeable by the user, even when they're not directly interacting with the app.

Numbers: none in the part read (the overview's first ~2,500 characters).

### B11. ANRs, and "Keep your app responsive"
- **ANRs** — Google, Android Developers (URL redirected to /topic/performance/issues/anr). Date printed: "Last updated 2026-12-14 UTC.". Accessed 2026-12-19 (HTTP 200).
- URL: https://developer.android.com/topic/performance/vitals/anr (served from https://developer.android.com/topic/performance/issues/anr)
- SHA-256 of fetched copy: `44df005b45ea3a3d8a1a60999c1080433f40f09d34adb82bc74ac1639e09867a`
- Local copy: `sources/vendor/android-anr/page.html`
- Primary text? Yes.
- **Keep your app responsive** — Google, Android Developers (URL redirected to /topic/performance/anrs/keep-your-app-responsive). Date printed: "Last updated 2026-10-23 UTC". Accessed 2026-12-19 (HTTP 200).
- URL: https://developer.android.com/training/articles/perf-anr (served from https://developer.android.com/topic/performance/anrs/keep-your-app-responsive)
- SHA-256 of fetched copy: `7cd373ef0967aaa04ac50c0ee1b1384565b301eaf1915b9e3a07c314725cb2cf`
- Local copy: `sources/vendor/android-keep-app-responsive/page.html`
- Primary text? Yes.

These pages state time thresholds for user-facing response, not a category of deferrable work.

Numbers (exact wording, "ANRs" page, list after "An ANR is triggered for your app when one of the following conditions occur:"):
> Input dispatching timed out: If your app has not responded to an input event (such as a key press or screen touch) within 5 seconds.

> Broadcast of intent: If a BroadcastReceiver hasn't finished executing within a set amount of time. If the app has any activity in the foreground, this timeout is 10 seconds.

Numbers (exact wording, "Keep your app responsive" page, section "Avoid ANRs"):
> Generally, 100 to 200ms is the threshold beyond which users perceive slowness in an app.

### B12. Android Open Source Project: ProcessList.java (process adjustment levels)
- **services/core/java/com/android/server/am/ProcessList.java (branch refs/heads/main)** — Android Open Source Project, platform/frameworks/base. Date printed: no date in file; fetched copy is base64 as served by android.googlesource.com with ?format=TEXT. Accessed 2026-12-19 (HTTP 200).
- URL: https://android.googlesource.com/platform/frameworks/base/+/refs/heads/main/services/core/java/com/android/server/am/ProcessList.java?format=TEXT
- SHA-256 of fetched copy: `1157ef4a1b2789e86739be00e29f43cb9a99af8ff245ba111c6048744e79eaff`
- Local copy: `sources/vendor/aosp-processlist-java/ProcessList.java.b64`
- Primary text? Yes: project source code; the decoded text was read.

Deciding facts: visibility and perceptibility of the process's components to the user. The levels order processes for killing under memory pressure ("OOM adjustments for processes in various states"), and the file also names CPU scheduling groups. Comments above each constant:
> This is the process running the current foreground app. We'd really rather not kill it!

> This is a process only hosting activities that are visible to the user, so we'd prefer they don't disappear.

> This is a process only hosting components that are perceptible to the user, and we really want to avoid killing them, but they are not immediately visible. An example is background music playback.

> This is a process holding an application service -- killing it will not have much of an impact as far as the user is concerned.

> This is a process only hosting activities that are not visible, so it can be killed without any disruption.

Categories with values as printed: FOREGROUND_APP_ADJ = 0; PERCEPTIBLE_RECENT_FOREGROUND_APP_ADJ = 50; VISIBLE_APP_ADJ = 100; PERCEPTIBLE_APP_ADJ = 200; PERCEPTIBLE_MEDIUM_APP_ADJ = 225; PERCEPTIBLE_LOW_APP_ADJ = 250; BACKUP_APP_ADJ = 300; HEAVY_WEIGHT_APP_ADJ = 400; SERVICE_ADJ = 500; HOME_APP_ADJ = 600; PREVIOUS_APP_ADJ = 700; SERVICE_B_ADJ = 800; CACHED_APP_MIN_ADJ = 900; CACHED_APP_MAX_ADJ = 999. Scheduling groups named (no definitions beyond the name): SCHED_GROUP_BACKGROUND = 0, SCHED_GROUP_RESTRICTED = 1, SCHED_GROUP_DEFAULT = 2, SCHED_GROUP_TOP_APP = 3, SCHED_GROUP_TOP_APP_BOUND = 4, SCHED_GROUP_FOREGROUND_WINDOW = 5, the last with the comment:
> The priority is like between default and top-app.

Numbers: no time thresholds in the part read (lines 189-310 and 381-389 of the decoded file; the rest of the file was not read).

### B13. Android Open Source Project: sched_policy.h — names only
- **libprocessgroup/include/processgroup/sched_policy.h (branch refs/heads/main)** — Android Open Source Project, platform/system/core. Date printed: no date in file; base64 copy as served. Accessed 2026-12-19 (HTTP 200).
- URL: https://android.googlesource.com/platform/system/core/+/refs/heads/main/libprocessgroup/include/processgroup/sched_policy.h?format=TEXT
- SHA-256 of fetched copy: `cb7236decaed34b63f24b9b31c9e91e77a915f66e763dace51575d204b60b881`
- Local copy: `sources/vendor/aosp-sched-policy-h/sched_policy.h.b64`
- Primary text? Yes: project source code.

The SchedPolicy enum gives names only (SP_BACKGROUND = 0, SP_FOREGROUND = 1, SP_SYSTEM = 2, SP_AUDIO_APP = 3, SP_AUDIO_SYS = 4, SP_TOP_APP = 5, SP_RT_APP = 6, SP_RESTRICTED = 7, SP_FOREGROUND_WINDOW = 8) and no criterion for membership in the part read (the enum).

---

## C. Apple (beyond the pages already read)

### C1. libpthread sys/qos.h — the header comments defining qos_class_t
- **include/sys/qos.h (libpthread, branch main; latest commit touching the file 5290e63f, 2021-10-06)** — Apple Inc., apple-oss-distributions/libpthread on GitHub. Date printed: file header prints "Copyright (c) 2013-2014 Apple Inc.". Accessed 2026-12-19 (HTTP 200).
- URL: https://raw.githubusercontent.com/apple-oss-distributions/libpthread/main/include/sys/qos.h
- SHA-256 of fetched copy: `3f1e1e9a2b707f22407df44ee8a8b270348d3b4b53313ec52d06a6198716e273`
- Local copy: `sources/vendor/apple-libpthread-sys-qos-h/qos.h`
- Primary text? Yes: Apple's published source header. The whole comment block for qos_class_t was read.

Deciding facts: who initiated the work, whether the user is waiting for the result, whether the user is aware of the result, and duration. Comment block "@typedef qos_class_t" and the "@constant" entries:
- QOS_CLASS_USER_INTERACTIVE:
> A QOS class which indicates work performed by this thread is interactive with the user.

> The use of this QOS class should be limited to critical interaction with the user such as handling events on the main event loop, view drawing, animation, etc.

- QOS_CLASS_USER_INITIATED:
> A QOS class which indicates work performed by this thread was initiated by the user and that the user is likely waiting for the results.

> Its use should be limited to operations of short enough duration that the user is unlikely to switch tasks while waiting for the results. Typical user-initiated work will have progress indicated by the display of placeholder content or modal user interface.

- QOS_CLASS_DEFAULT:
> This QOS class value is not intended to be used as a work classification, it should only be set when propagating or restoring QOS class values provided by the system.

- QOS_CLASS_UTILITY:
> A QOS class which indicates work performed by this thread may or may not be initiated by the user and that the user is unlikely to be immediately waiting for the results.

> The progress of utility work may or may not be indicated to the user, but the effect of such work is user-visible.

- QOS_CLASS_BACKGROUND:
> A QOS class which indicates work performed by this thread was not initiated by the user and that the user may be unaware of the results.

- General statement (typedef discussion):
> That said, QOS classes representing user-initiated work attempt to achieve peak throughput while QOS classes for other work attempt to achieve peak energy and thermal efficiency, even in the absence of contention.

Numbers: no time threshold; duration is stated only as "short enough duration that the user is unlikely to switch tasks while waiting for the results".

### C2. DispatchQoS.QoSClass and its five case pages
- **DispatchQoS.QoSClass** — Apple Developer Documentation (Dispatch). Date printed: no date printed. Accessed 2026-12-19 (HTTP 200).
- URL: https://developer.apple.com/tutorials/data/documentation/dispatch/dispatchqos/qosclass-swift.enum.json
- SHA-256 of fetched copy: `9fecf7ac2c0502f709b259ef669b616f7f58e9cd3877ce4dc42c980b74d8dde2`
- Local copy: `sources/vendor/apple-dispatchqos-qosclass/page.json`
- Primary text? Yes: the JSON data file that the documentation page renders from.
- **DispatchQoS.QoSClass.userInteractive** — Apple Developer Documentation (Dispatch). Date printed: no date printed. Accessed 2026-12-19 (HTTP 200).
- URL: https://developer.apple.com/tutorials/data/documentation/dispatch/dispatchqos/qosclass-swift.enum/userinteractive.json
- SHA-256 of fetched copy: `cc086898ef857033f2a03acb96bdc55f4322d6d7cf6254ca9ed3bb1c3073d19a`
- Local copy: `sources/vendor/apple-dispatchqos-qosclass-userinteractive/page.json`
- Primary text? Yes (JSON data file).
- **DispatchQoS.QoSClass.userInitiated** — Apple Developer Documentation (Dispatch). Date printed: no date printed. Accessed 2026-12-19 (HTTP 200).
- URL: https://developer.apple.com/tutorials/data/documentation/dispatch/dispatchqos/qosclass-swift.enum/userinitiated.json
- SHA-256 of fetched copy: `fba770268711b561744dfac0e62094696738f61c8d0af01cffff3469584856a3`
- Local copy: `sources/vendor/apple-dispatchqos-qosclass-userinitiated/page.json`
- Primary text? Yes (JSON data file).
- **DispatchQoS.QoSClass.default** — Apple Developer Documentation (Dispatch). Date printed: no date printed. Accessed 2026-12-19 (HTTP 200).
- URL: https://developer.apple.com/tutorials/data/documentation/dispatch/dispatchqos/qosclass-swift.enum/default.json
- SHA-256 of fetched copy: `ea2ce2ebbc72409cd9462ba49a1a99400f8f2f98363425877ba91d9fd62b9ee7`
- Local copy: `sources/vendor/apple-dispatchqos-qosclass-default/page.json`
- Primary text? Yes (JSON data file).
- **DispatchQoS.QoSClass.utility** — Apple Developer Documentation (Dispatch). Date printed: no date printed. Accessed 2026-12-19 (HTTP 200).
- URL: https://developer.apple.com/tutorials/data/documentation/dispatch/dispatchqos/qosclass-swift.enum/utility.json
- SHA-256 of fetched copy: `e7c33cb1b470d286746cdc31bd10c23fb0df43d0c5c3e27e04a6e802f8755bd2`
- Local copy: `sources/vendor/apple-dispatchqos-qosclass-utility/page.json`
- Primary text? Yes (JSON data file).
- **DispatchQoS.QoSClass.background** — Apple Developer Documentation (Dispatch). Date printed: no date printed. Accessed 2026-12-19 (HTTP 200).
- URL: https://developer.apple.com/tutorials/data/documentation/dispatch/dispatchqos/qosclass-swift.enum/background.json
- SHA-256 of fetched copy: `07ce9d563eed780d70eab85b5d98e8d6bcde1b1b1b58a7c9fcb50c1d163e7a15`
- Local copy: `sources/vendor/apple-dispatchqos-qosclass-background/page.json`
- Primary text? Yes (JSON data file).

Deciding facts: whether the task interacts with the user or updates the interface; whether it prevents the user from using the app; whether the user tracks its progress; whether the app is in the background.
- userInteractive (abstract and "Discussion"):
> The quality-of-service class for user-interactive tasks, such as animations, event handling, or updating your app’s user interface.

> Use this class for tasks or queues that interact with the user or actively update your app’s user interface.

- userInitiated:
> The quality-of-service class for tasks that prevent the user from actively using your app.

> Assign this class to tasks that provide immediate results for something the user is doing, or that would prevent the user from using your app.

- default:
> Assign this class to tasks or queues that your app initiates or uses to perform active work on the user’s behalf.

- utility:
> The quality-of-service class for tasks that the user does not track actively.

> Assign this quality-of-service class to tasks that do not prevent the user from continuing to use your app. For example, you might assign this class to long-running tasks whose progress the user does not follow actively.

- background:
> The quality-of-service class for maintenance or cleanup tasks that you create.

> Assign this class to tasks or dispatch queues that you use to perform work while your app is running in the background.

Numbers: none.

### C3. Energy Efficiency Guide for iOS Apps — Prioritize Work with Quality of Service Classes
- **Energy Efficiency Guide for iOS Apps: Prioritize Work with Quality of Service Classes** — Apple Developer, Documentation Archive. Date printed: "Updated: 2016-09-13". Accessed 2026-12-19 (HTTP 200).
- URL: https://developer.apple.com/library/archive/documentation/Performance/Conceptual/EnergyGuide-iOS/PrioritizeWorkWithQoS.html
- SHA-256 of fetched copy: `14ef57b3508997a5385ab672d52b3e32971750344f362b8aa3dca57c10d25980`
- Local copy: `sources/vendor/apple-ios-energy-qos/page.html`
- Primary text? Yes (archived Apple guide). Read: the introduction, "About Quality of Service Classes", "Choosing a Quality of Service Class" with Table 4-1; the later sections were not read.

Deciding facts: whether the work interacts with the user, was initiated by the user and needs an immediate result, is visible to the user, and how long it takes. Table 4-1 "Primary QoS classes (shown in order of priority)", columns "Type of work and focus of QoS" and "Duration of work to be performed":
- User-interactive:
> Work that is interacting with the user, such as operating on the main thread, refreshing the user interface, or performing animations. If the work doesn’t happen quickly, the user interface may appear frozen. Focuses on responsiveness and performance.

> Work is virtually instantaneous.

- User-initiated:
> Work that the user has initiated and requires immediate results, such as opening a saved document or performing an action when the user clicks something in the user interface. The work is required in order to continue user interaction. Focuses on responsiveness and performance.

> Work is nearly instantaneous, such as a few seconds or less.

- Utility:
> Work that may take some time to complete and doesn’t require an immediate result, such as downloading or importing data. Utility tasks typically have a progress bar that is visible to the user. Focuses on providing a balance between responsiveness, performance, and energy efficiency.

> Work takes a few seconds to a few minutes.

- Background:
> Work that operates in the background and isn’t visible to the user, such as indexing, synchronizing, and backups. Focuses on energy efficiency.

> Work takes significant time, such as minutes or hours.

- Introduction and "About Quality of Service Classes":
> Work that directly impacts the user, such as UI updates, is extremely important and takes precedence over other work that may be occurring in the background.

> For example, the system performs work initiated by a user sooner than background work that can be deferred until a more optimal time.

Numbers (exact wording): the four duration cells above, and:
> Optimally, run your app at a QoS level of utility or lower at least 90% of the time when user activity is not occurring.

### C4. Energy Efficiency Guide for Mac Apps — Extend App Nap
- **Energy Efficiency Guide for Mac Apps: Extend App Nap** — Apple Developer, Documentation Archive. Date printed: "Updated: 2016-09-13". Accessed 2026-12-19 (HTTP 200).
- URL: https://developer.apple.com/library/archive/documentation/Performance/Conceptual/power_efficiency_guidelines_osx/AppNap.html
- SHA-256 of fetched copy: `34b6bae418d972691e2a40f76699ee0ab376f575f48631e51274a15bd607e17a`
- Local copy: `sources/vendor/apple-mac-appnap/page.html`
- Primary text? Yes (archived Apple guide). Whole page read.

Deciding facts: foreground or background state of the app, recent drawing to a visible window, audibility, power assertions, and whether the work is user-initiated. Section "How App Nap Works" ("Generally, an app is a candidate for App Nap if:"):
> It isn’t the foreground app

> It hasn’t recently updated content in the visible portion of a window

> It isn’t audible

> It hasn’t taken any IOKit power management or NSProcessInfo assertions

> It isn’t using OpenGL

- Opening section and "Enhancing App Nap":
> If an app isn’t performing user-initiated work such as updating content on screen, playing music, or downloading a file, the system may put the app in App Nap.

> By default, your app becomes eligible for App Nap if it’s not actively engaged with the user and hasn’t updated a visible window for some length of time.

> When your app tells the system the user has initiated a long-running operation that the user expects to complete “now,” the system does not put your app in App Nap.

Categories: "important user-initiated activities" versus "discretionary or asynchronous activities" (terms used in "Enhancing App Nap"). Numbers: none ("for some length of time" is not quantified).

### C5. Energy Efficiency Guide for Mac Apps — Prioritize Work at the App Level
- **Energy Efficiency Guide for Mac Apps: Prioritize Work at the App Level** — Apple Developer, Documentation Archive. Date printed: "Updated: 2016-09-13". Accessed 2026-12-19 (HTTP 200).
- URL: https://developer.apple.com/library/archive/documentation/Performance/Conceptual/power_efficiency_guidelines_osx/PrioritizeWorkAtTheAppLevel.html
- SHA-256 of fetched copy: `0fcb4816acdde563beb8239dac7d80b7efb0c33151565f2292bc2cd9ab23fdfb`
- Local copy: `sources/vendor/apple-mac-app-level/page.html`
- Primary text? Yes (archived Apple guide). Read to the end of "Inform the System About Lengthy User-Initiated Activities".

Deciding facts: whether the app started the work on its own or the user initiated it:
> You can distinguish discretionary work that your app initiates on its own from lengthy user-initiated activities, such as exporting files or recording audio.

> Denoting user-initiated work prevents the system from deferring the operations or putting your app in App Nap. If your app is performing discretionary or maintenance work, pass the NSActivityBackground constant.

Numbers (exact wording, "Note" box):
> Lengthy activities last five or ten seconds, or even minutes, not milliseconds.

### C6. ProcessInfo.ActivityOptions
- **ProcessInfo.ActivityOptions** — Apple Developer Documentation (Foundation). Date printed: no date printed. Accessed 2026-12-19 (HTTP 200).
- URL: https://developer.apple.com/tutorials/data/documentation/foundation/processinfo/activityoptions.json
- SHA-256 of fetched copy: `fb2c83c310277335a1a0ba5613c2ce8028a6c63105fbdfdcfb76a1796a09e58b`
- Local copy: `sources/vendor/apple-activityoptions/page.json`
- Primary text? Yes (JSON data file). Only the option abstracts on this page were read, not each option's own page.

Deciding facts: whether the action was requested by the user. Topic list "Constants", abstracts:
- userInitiated:
> A flag to indicate the app is performing a user-requested action.

- userInteractive:
> A flag to indicate the app is responding to user interaction.

- background:
> A flag to indicate the app has initiated some kind of work, but not as the direct result of user request.

- latencyCritical:
> A flag to indicate the activity requires the highest amount of timer and I/O precision available.

Numbers: none.

### C7. NSBackgroundActivityScheduler
- **NSBackgroundActivityScheduler** — Apple Developer Documentation (Foundation). Date printed: no date printed. Accessed 2026-12-19 (HTTP 200).
- URL: https://developer.apple.com/tutorials/data/documentation/foundation/nsbackgroundactivityscheduler.json
- SHA-256 of fetched copy: `0d0f9d8d87ae114b57967453094f38b0e03257458f2f3e931492520ac7d208a2`
- Local copy: `sources/vendor/apple-nsbackgroundactivityscheduler/page.json`
- Primary text? Yes (JSON data file). Overview section read.

Deciding facts: deferrability of the task, and its repeat interval. Abstract and "Overview":
> A task scheduler suitable for low priority operations that can run in the background.

> However, NSBackgroundActivityScheduler gives the system flexibility to determine the most efficient time to execute based on energy usage, thermal conditions, and CPU use.

- The list of what to schedule with it includes (list items verbatim):
> Automatic saves

> Backups

> Data maintenance

> Periodic content fetches

> Installation of updates

> Any other deferrable task

Numbers (exact wording, same list):
> Activities occurring in intervals of 10 minutes or more

### C8. BackgroundTasks framework: BGTaskScheduler, BGAppRefreshTask, BGProcessingTask, BGContinuedProcessingTask, "Choosing Background Strategies for Your App"
- **BGTaskScheduler** — Apple Developer Documentation (BackgroundTasks). Date printed: no date printed. Accessed 2026-12-19 (HTTP 200).
- URL: https://developer.apple.com/tutorials/data/documentation/backgroundtasks/bgtaskscheduler.json
- SHA-256 of fetched copy: `6e6801467c20e82ee33dc5a0e68ce57a77a55bb75451a34174c150f0ec4f7ec0`
- Local copy: `sources/vendor/apple-bgtaskscheduler/page.json`
- Primary text? Yes (JSON data file).
- **BGAppRefreshTask** — Apple Developer Documentation (BackgroundTasks). Date printed: no date printed. Accessed 2026-12-19 (HTTP 200).
- URL: https://developer.apple.com/tutorials/data/documentation/backgroundtasks/bgapprefreshtask.json
- SHA-256 of fetched copy: `5b6656eb1dc62870543b153c05292ca9ac0bbd7830dcad0b1c57cf38d83e763f`
- Local copy: `sources/vendor/apple-bgapprefreshtask/page.json`
- Primary text? Yes (JSON data file).
- **BGProcessingTask** — Apple Developer Documentation (BackgroundTasks). Date printed: no date printed. Accessed 2026-12-19 (HTTP 200).
- URL: https://developer.apple.com/tutorials/data/documentation/backgroundtasks/bgprocessingtask.json
- SHA-256 of fetched copy: `96b2f945bfce945f5b1df135e6177250a31f320722f1491673778a439d4ebf15`
- Local copy: `sources/vendor/apple-bgprocessingtask/page.json`
- Primary text? Yes (JSON data file).
- **BGContinuedProcessingTask** — Apple Developer Documentation (BackgroundTasks). Date printed: no date printed. Accessed 2026-12-19 (HTTP 200).
- URL: https://developer.apple.com/tutorials/data/documentation/backgroundtasks/bgcontinuedprocessingtask.json
- SHA-256 of fetched copy: `9d62c542bb51e65d659631bd0d425d0f345d90d4827f28ba20c31b086f84d483`
- Local copy: `sources/vendor/apple-bgcontinuedprocessingtask/page.json`
- Primary text? Yes (JSON data file).
- **Choosing Background Strategies for Your App** — Apple Developer Documentation (BackgroundTasks). Date printed: no date printed. Accessed 2026-12-19 (HTTP 200).
- URL: https://developer.apple.com/tutorials/data/documentation/backgroundtasks/choosing-background-strategies-for-your-app.json
- SHA-256 of fetched copy: `870b454da9340d00d337598c014f6609a2140d27b636b1bd1a6473dc1745f942`
- Local copy: `sources/vendor/apple-choosing-background-strategies/page.json`
- Primary text? Yes (JSON data file). Read through "Request Background Time and Notify the User".

Deciding facts: whether the app is in the foreground; whether the device is idle or in use; how long the work takes; whether the work started in the foreground.
- BGProcessingTask (abstract and "Overview"):
> A time-consuming processing task that runs while the app is in the background.

> Use processing tasks for long data updates, processing data, and app maintenance.

> Processing tasks run only when the device is idle. The system terminates any background processing tasks running when the user starts using the device. Background refresh tasks aren’t affected.

- BGAppRefreshTask:
> An object representing a short task typically used to refresh content that’s run while the app is in the background.

- BGContinuedProcessingTask:
> A task that starts in the foreground and can continue running in the background as needed.

> The system displays the progress of this task in a Live Activity and a person can cancel it through the interface if they wish.

- "Choosing Background Strategies for Your App", sections "Continue Foreground Work in the Background" and "Defer Intensive Work":
> If your app performs critical work that must continue while it runs in the background, use beginBackgroundTask(withName:expirationHandler:) to alert the system. Consider this approach if your app needs to finish sending a message or complete saving a file.

> To preserve battery life and performance, you can schedule backgrounds tasks for periods of low activity, such as overnight when the device charges. Use this approach when your app manages heavy workloads, such as training machine learning models or performing database maintenance.

Numbers (exact wording, same article):
> The system decides the best time to launch your background task, and provides your app up to 30 seconds of background runtime.

> Once the system delivers the remote notification with application(_:didReceiveRemoteNotification:fetchCompletionHandler:), your app has up to 30 seconds to complete its work.

> If you send background pushes more frequently than three times per hour, the system imposes rate limitations.

The BGTaskScheduler class page itself (overview read) states no criterion beyond its abstract:
> A class for scheduling tasks that add background support to your app’s most critical work.

### C9. getiopolicy_np(3) / setiopolicy_np(3) — disk I/O policies
- **bsd/man/man3/getiopolicy_np.3 (xnu, branch main; latest commit touching the file 5c2921b0, 2022-11-04)** — Apple Inc., apple-oss-distributions/xnu on GitHub. Date printed: no date read in the file. Accessed 2026-12-19 (HTTP 200).
- URL: https://raw.githubusercontent.com/apple-oss-distributions/xnu/main/bsd/man/man3/getiopolicy_np.3
- SHA-256 of fetched copy: `2ffde535dd7f738db5555ab8d3f4cae5b9e5d3dc6c946f86d53619f0d4c5283e`
- Local copy: `sources/vendor/apple-xnu-getiopolicy-np-3/getiopolicy_np.3`
- Primary text? Yes: Apple's manual page source (roff). The IOPOL_TYPE_DISK part of DESCRIPTION was read.

Deciding facts: whether the I/O is critical to system responsiveness, whether the user requested the work, whether it is the user's current focus, and whether background work is short- or long-running. Section DESCRIPTION, IOPOL_TYPE_DISK values:
- IOPOL_IMPORTANT:
> I/Os with the IMPORTANT policy are unrestricted. This policy should only be used for I/Os that are critical to system responsiveness. This is the default I/O policy for new threads.

- IOPOL_STANDARD:
> The STANDARD policy is for work requested by the user, but that is not the user's current focus. I/Os with this policy may be delayed slightly to allow IMPORTANT I/Os to complete quickly.

- IOPOL_UTILITY:
> The UTILITY policy is for short-running background work. I/Os with this policy are throttled to prevent a significant impact on the latency of IMPORTANT and STANDARD I/Os.

- IOPOL_THROTTLE:
> The THROTTLE policy is for long-running I/O intensive background work, such as backups, search indexing, or file synchronization. I/Os with this policy will be throttled to avoid impacting performance of higher priority I/Os.

Numbers: none; the throttling window is described only as "a small time window" and the sleep as "a short period".

### C10. launchd.plist(5) — ProcessType
- **man/launchd.plist.5 (launchd, branch main; repository tags name launchd-842.92.1; latest commit touching the file d448a1c8, 2021-10-06)** — Apple Inc., apple-oss-distributions/launchd on GitHub. Date printed: file prints ".Dd 1 May, 2009". Accessed 2026-12-19 (HTTP 200).
- URL: https://raw.githubusercontent.com/apple-oss-distributions/launchd/main/man/launchd.plist.5
- SHA-256 of fetched copy: `9d524845e3d92d8c31ffacb65ed565025e4c26a7636ec161fc5683b19dd282c7`
- Local copy: `sources/vendor/apple-launchd-plist-5/launchd.plist.5`
- Primary text? Yes: Apple's manual page source (roff) from the last open-source launchd; it may differ from the manual page shipped with current macOS, which was not read.

Deciding facts: whether the work was directly requested by the user; whether responsiveness depends on the job. Key "ProcessType":
> This optional key describes, at a high level, the intended purpose of the job. The system will apply resource limits based on what kind of job it is. If left unspecified, the system will apply light resource limits to the job, throttling its CPU usage and I/O bandwidth.

Categories:
- Background:
> Background jobs are generally processes that do work that was not directly requested by the user. The resource limits applied to Background jobs are intended to prevent them from disrupting the user experience.

- Standard:
> Standard jobs are equivalent to no ProcessType being set.

- Adaptive:
> Adaptive jobs move between the Background and Interactive classifications based on activity over XPC connections.

- Interactive:
> Interactive jobs run with the same resource limitations as apps, that is to say, none. Interactive jobs are critical to maintaining a responsive user experience, and this key should only be used if an app's ability to be responsive depends on it, and cannot be made Adaptive.

Numbers: none.

### C11. libdispatch dispatch/queue.h — DISPATCH_QUEUE_PRIORITY_BACKGROUND
- **dispatch/queue.h (libdispatch, branch main; latest commit touching the file 30fe6a7d, 2024-03-26)** — Apple Inc., apple-oss-distributions/libdispatch on GitHub. Date printed: no date read in the file. Accessed 2026-12-19 (HTTP 200).
- URL: https://raw.githubusercontent.com/apple-oss-distributions/libdispatch/main/dispatch/queue.h
- SHA-256 of fetched copy: `7ecc56dc552199bd0275e35312597fc5fe7877cf7f026c66544bae905af7a0cd`
- Local copy: `sources/vendor/apple-libdispatch-queue-h/queue.h`
- Primary text? Yes: Apple's published source header. Only the dispatch_queue_priority_t comment was read.

States the effect of the background queue priority, not which work belongs in it:
> Items dispatched to the queue will run at background priority, i.e. the queue will be scheduled for execution after all higher priority queues have been scheduled and the system will run items on this queue on a thread with background status as per setpriority(2) (i.e. disk I/O is throttled and the thread's scheduling priority is set to lowest value).

### C12. Understanding hangs in your app
- **Understanding hangs in your app** — Apple Developer Documentation (Xcode). Date printed: no date printed. Accessed 2026-12-19 (HTTP 200).
- URL: https://developer.apple.com/tutorials/data/documentation/xcode/understanding-hangs-in-your-app.json
- SHA-256 of fetched copy: `79b48472c5a090f73d2f6d5d924cc4cc3570645ae20a867c9422dfc5e75fa2f2`
- Local copy: `sources/vendor/apple-understanding-hangs/page.json`
- Primary text? Yes (JSON data file). Overview read; the remaining sections were searched only for stated times.

States time thresholds for user-facing response, not a category of deferrable work.

Numbers (exact wording):
> A delay of less than 100 ms in a discrete user interaction is rarely noticeable, but even a few hundred milliseconds can make people feel that an app is unresponsive.

> Most of Apple’s developer tools start reporting issues when the period of unresponsiveness for the main run loop exceeds 250 ms.

Definition:
> When the delay in handling a discrete user interaction becomes noticeable, that period of unresponsiveness is known as a hang.

---

## D. Linux kernel, util-linux, systemd, desktop projects

### D1. sched(7)
- **sched(7) — overview of CPU scheduling** — Linux man-pages project (HTML rendering at man7.org). Date printed: "Linux man-pages 6.20 2026-02-08"; "HTML rendering created 2026-12-13". Accessed 2026-12-19 (HTTP 200).
- URL: https://man7.org/linux/man-pages/man7/sched.7.html
- SHA-256 of fetched copy: `3d2f464a5cc67a134e107b6300772b09a8b7fe83fc23b5472edda70dffe4a054`
- Local copy: `sources/vendor/linux-man-sched7/page.html`
- Primary text? Yes: the project's manual page as rendered by its maintainer's site. Read: "The nice value", "SCHED_BATCH", "SCHED_IDLE", "The autogroup feature".

Deciding facts: whether the workload is interactive; whether the job should run at extremely low priority. The page describes policies and does not say which user-facing work belongs where.
- "SCHED_BATCH: Scheduling batch processes":
> The difference is that this policy will cause the scheduler to always assume that the thread is CPU-intensive.

> This policy is useful for workloads that are noninteractive, but do not want to lower their nice value, and for workloads that want a deterministic scheduling policy without interactivity causing extra preemptions (between the workload's tasks).

- "SCHED_IDLE: Scheduling very low priority jobs":
> This policy is intended for running jobs at extremely low priority (lower even than a +19 nice value with the SCHED_OTHER or SCHED_BATCH policies).

- "The autogroup feature":
> Since Linux 2.6.38, the kernel provides a feature known as autogrouping to improve interactive desktop performance in the face of multiprocess CPU-intensive workloads such as building the Linux kernel with large numbers of parallel build processes (i.e., the make(1) -j flag).

Categories: SCHED_OTHER, SCHED_BATCH, SCHED_IDLE (and the real-time policies, not read).

Numbers (exact wording):
> On modern Linux, the range is -20 (high priority) to +19 (low priority).

> In the current implementation, each unit of difference in the nice values of two processes results in a factor of 1.25 in the degree to which the scheduler favors the higher priority process.

> the video player will receive 50% of the CPU cycles, rather than just 9% of the cycles, which would likely lead to degraded video playback.

### D2. Linux kernel Documentation/scheduler/sched-design-CFS.rst
- **Documentation/scheduler/sched-design-CFS.rst (torvalds/linux, branch master; latest commit touching the file 1cc973b7, 2026-04-09)** — Linux kernel. Date printed: no date in file. Accessed 2026-12-19 (HTTP 200).
- URL: https://raw.githubusercontent.com/torvalds/linux/master/Documentation/scheduler/sched-design-CFS.rst
- SHA-256 of fetched copy: `25a5fa2bf66e2a076aaac1492f306bd6c92d1c5b399976831e637c30072e76b7`
- Local copy: `sources/vendor/linux-kernel-sched-design-cfs/sched-design-CFS.rst`
- Primary text? Yes: kernel tree source of the document. Read: the lines mentioning SCHED_BATCH, SCHED_IDLE and interactivity (section 5 "Scheduling policies" and nearby).

Deciding facts: batch versus interactive nature of the task. Section "5. Scheduling policies":
> SCHED_BATCH: Does not preempt nearly as often as regular tasks would, thereby allowing tasks to run longer and make better use of caches but at the cost of interactivity. This is well suited for batch jobs.

> SCHED_IDLE: This is even weaker than nice 19, but its not a true idle timer scheduler in order to avoid to get into priority inversion problems which would deadlock the machine.

Numbers: none about user delay.

### D3. Linux kernel Documentation/scheduler/sched-util-clamp.rst
- **Documentation/scheduler/sched-util-clamp.rst (torvalds/linux, branch master; latest commit touching the file acbee592, 2023-01-05)** — Linux kernel. Date printed: no date in file. Accessed 2026-12-19 (HTTP 200).
- URL: https://raw.githubusercontent.com/torvalds/linux/master/Documentation/scheduler/sched-util-clamp.rst
- SHA-256 of fetched copy: `d8342019833892f5eeaad1cb4fb20bbf9a3452c803ba0ba56c0fad201f70aa89`
- Local copy: `sources/vendor/linux-kernel-sched-util-clamp/sched-util-clamp.rst`
- Primary text? Yes: kernel tree source of the document. Read: lines 40-77 (introduction examples) and 540-575 (sections 4.1 to 4.3).

Deciding facts: whether the task belongs to the app the user is interacting with; whether a GUI task has a time window to meet. Introduction:
> Another example is in Android where tasks are classified as background, foreground, top-app, etc. Util clamp can be used to constrain how much resources background tasks are consuming by capping the performance point they can run at. This constraint helps reserve resources for important tasks, like the ones belonging to the currently active app (top-app group).

> tasks are the tasks the user is currently interacting with, hence the most important tasks in the system.

- Section "4.1. Boost important and DVFS-latency-sensitive tasks":
> A GUI task might not be busy to warrant driving the frequency high when it wakes up. However, it requires to finish its work within a specific time window to deliver the desired user experience.

- Section "4.2. Cap background tasks":
> Any app can lower UCLAMP_MAX for some background tasks that don't care about performance but could end up being busy and consume unnecessary system resources on the system.

Numbers: none about user delay.

### D4. ionice(1) and ioprio_set(2)
- **ionice(1)** — util-linux (HTML rendering at man7.org). Date printed: "util-linux 2.43.devel-1493-b... 2026-05-24". Accessed 2026-12-19 (HTTP 200).
- URL: https://man7.org/linux/man-pages/man1/ionice.1.html
- SHA-256 of fetched copy: `2192b2ccde108791248a0a80180381bae017c0e93eac18f2f5a1f0c5d4202f03`
- Local copy: `sources/vendor/linux-man-ionice1/page.html`
- Primary text? Yes. DESCRIPTION read.
- **ioprio_set(2)** — Linux man-pages project (HTML rendering at man7.org). Date printed: "Linux man-pages 6.20 2026-02-08". Accessed 2026-12-19 (HTTP 200).
- URL: https://man7.org/linux/man-pages/man2/ioprio_set.2.html
- SHA-256 of fetched copy: `9ebdb7d4657b16769526d8cdbf3d747ef873a3a5787f8b25650bc661137c2ffd`
- Local copy: `sources/vendor/linux-man-ioprio_set2/page.html`
- Primary text? Yes. The three class descriptions read.

Neither page says which work belongs in a class; they state each class's effect. ionice(1), DESCRIPTION, "Idle":
> A program running with idle I/O priority will only get disk time when no other program has asked for disk I/O for a defined grace period. The impact of an idle I/O process on normal system activity should be zero.

ioprio_set(2), IOPRIO_CLASS_IDLE (3):
> This is the idle scheduling class. Processes running at this level get I/O time only when no one else needs the disk.

Categories: Realtime, Best-effort, Idle. Numbers: best-effort priority levels "from 0-7" (ionice) / "range from 0 (highest) to 7 (lowest)" (ioprio_set); the "defined grace period" is not quantified.

### D5. systemd.special(7) — session.slice, app.slice, background.slice
- **systemd.special(7)** — systemd project (freedesktop.org, "latest" manual). Date printed: "systemd 263"; the three slices are marked "Added in version 247.". Accessed 2026-12-19 (HTTP 200).
- URL: https://www.freedesktop.org/software/systemd/man/latest/systemd.special.html
- SHA-256 of fetched copy: `309e9bf1cccd42223ca3c9031e0ed85fd95dfa8c01c2fe767f3a209a1c64a69c`
- Local copy: `sources/vendor/systemd-special/page.html`
- Primary text? Yes. Section on the user-manager slices read.

Deciding facts: whether the unit is essential to the session or affects interactivity through latency; whether it was launched interactively; whether latency matters for it. Section listing the slices of the user manager:
- session.slice:
> All essential services and applications required for the session should use this slice. These are services that either cannot be restarted easily or where latency issues may affect the interactivity of the system and applications. This includes the display server, screen readers and other services such as DBus or XDG portals.

- app.slice:
> All interactively launched applications like web browsers and text editors as well as non-critical services should be placed into this slice.

- background.slice:
> All services running low-priority background tasks should use this slice. This permits resources to be preferentially assigned to the other slices. Examples include non-interactive tasks like file indexing or backup operations where latency is not important.

Numbers: none.

### D6. systemd "Desktop Environments" document
- **Desktop Environments** — systemd project (systemd.io). Date printed: no date printed; page says "NOTE: This document is a work-in-progress.". Accessed 2026-12-19 (HTTP 200).
- URL: https://systemd.io/DESKTOP_ENVIRONMENTS/
- SHA-256 of fetched copy: `1d5399dd01d267e1829fd9090099c16cd5ff1b59fb1eab7feef3f9c0613cdc89`
- Local copy: `sources/vendor/systemd-desktop-environments/page.html`
- Primary text? Yes. Read: "Pre-defined systemd units".

Deciding facts: purpose of the unit within the graphical session. Section "Pre-defined systemd units":
> session.slice: Contains only processes essential to run the user’s graphical session

> app.slice: Contains all normal applications that the user is running

> background.slice: Useful for low-priority background tasks

> The purpose of this grouping is to assign different priorities to the applications. This could e.g. mean reserving memory to session processes, preferentially killing background tasks in out-of-memory situations or assigning different memory/CPU/IO priorities to ensure that the session runs smoothly under load.

Numbers: none.

### D7. systemd.resource-control(5) — CPUWeight=idle
- **systemd.resource-control(5)** — systemd project (freedesktop.org, "latest" manual). Date printed: "systemd 263". Accessed 2026-12-19 (HTTP 200).
- URL: https://www.freedesktop.org/software/systemd/man/latest/systemd.resource-control.html
- SHA-256 of fetched copy: `56e175c00a257281e00ad3ab5496aa732c7feef5a8832e18f74e13cec86d3eae`
- Local copy: `sources/vendor/systemd-resource-control/page.html`
- Primary text? Yes. Only the CPUWeight= paragraph on "idle" was read.

Mechanism only, no criterion for which work to mark:
> If set to the special string "idle", mark the cgroup for "idle scheduling", which means that it will get CPU resources only when there are no processes not marked in this way to execute in this cgroup or its siblings.

### D8. PackageKit Transaction interface — "background" hint
- **org.freedesktop.packagekit1.Transaction D-Bus Interface** — PackageKit project (freedesktop.org). Date printed: "API Version: 1.0", "Library Version: 1.99.0", "Generated by gi-docgen 2026.1". Accessed 2026-12-19 (HTTP 200).
- URL: https://www.freedesktop.org/software/PackageKit/doc/dbus-org.freedesktop.packagekit1.Transaction.html
- SHA-256 of fetched copy: `09a0e79a4b2c8cdec6e8402e83273721aee66491b9eb7093631a27e17065be21`
- Local copy: `sources/vendor/packagekit-transaction-doc/page.html`
- Primary text? Yes: the project's generated interface documentation. Read: the SetHints hint list and the RefreshCache description.

Deciding facts: the caller declares the transaction as background; no rule is given for when to do so. SetHints, "The following hints are understood:":
> background: If the method should be executed as a background task. Background tasks are normally treated with a lower priority than regular tasks, and normally only use idle CPU and network. [b]

- RefreshCache:
> This operation should be only scheduled when the computer is idle as the network connection will be very active, and will the computer will have have non-trivial levels of hard disk and processor activity. For these reasons, it should not be done automatically when on battery power.

Numbers: none.

### D9. uresourced README
- **README (uresourced, branch master)** — Benjamin Berg's uresourced repository on gitlab.freedesktop.org (a daemon shipped by Fedora Workstation; the README says it is "designed for obsoletion"). Date printed: no date in file. Accessed 2026-12-19 (HTTP 200).
- URL: https://gitlab.freedesktop.org/benzea/uresourced/-/raw/master/README
- SHA-256 of fetched copy: `6445efab6adc5c6f3a56bd2d56a8736d2116adb506c68437ef17fd1856a7aec2`
- Local copy: `sources/vendor/uresourced-readme/README`
- Primary text? Yes: the project's README. First 1,458 bytes (the whole file as fetched) read.

Deciding facts: whether the user is the active graphical user:
> This daemon will give resource allocations to active graphical users.

> One thing this does is giving the active user an overall higher priority in comparison with other users (inactive or remote ssh sessions).

Numbers: none.

### D10. Read, no criterion stated
- **nice(1)** — GNU coreutils (HTML rendering at man7.org). Date printed: "GNU coreutils 9.12 September 2026". Accessed 2026-12-19 (HTTP 200).
- URL: https://man7.org/linux/man-pages/man1/nice.1.html
- SHA-256 of fetched copy: `42d9552e3a1bdb4769c96163193c5e79244443b8dddefae0ebf4ffb0135a82a3`
- Local copy: `sources/vendor/linux-man-nice1/page.html`
- Primary text? Yes.
States only the mechanism and range:
> Niceness values range from -20 (most favorable to the process) to 19 (least favorable to the process).

- **chrt(1)** — util-linux (HTML rendering at man7.org). Date printed: "util-linux 2.43.devel-1493-b... 2026-08-03". Accessed 2026-12-19 (HTTP 200).
- URL: https://man7.org/linux/man-pages/man1/chrt.1.html
- SHA-256 of fetched copy: `cb440f964dc5a5c62eff91339873cabb72f40d739b8108fe72efaf529a7df610`
- Local copy: `sources/vendor/linux-man-chrt1/page.html`
- Primary text? Yes.
Names the policies only ("Set scheduling policy to SCHED_BATCH (scheduling batch processes)", "Set scheduling policy to SCHED_IDLE (scheduling very low priority jobs)"); no criterion.

- **systemd.exec(5)** — systemd project (freedesktop.org, "latest" manual). Date printed: "systemd 263". Accessed 2026-12-19 (HTTP 200).
- URL: https://www.freedesktop.org/software/systemd/man/latest/systemd.exec.html
- SHA-256 of fetched copy: `e9a758bbb00ad1341ee80e9939ad79bc3efc0aa4e4ef447dba32c6331184d9e4`
- Local copy: `sources/vendor/systemd-exec/page.html`
- Primary text? Yes. Only Nice=, CPUSchedulingPolicy= and IOSchedulingClass= were read.
Mechanism only, for example:
> Sets the CPU scheduling policy for executed processes. Takes one of other, batch, idle, fifo, rr or ext.

- **systemd.timer(5)** — systemd project (freedesktop.org, "latest" manual). Date printed: "systemd 263". Accessed 2026-12-19 (HTTP 200).
- URL: https://www.freedesktop.org/software/systemd/man/latest/systemd.timer.html
- SHA-256 of fetched copy: `196b3f53bc8e8e910857bf7666cf504ed5a77c1f21e1bb48f6b16c3294bbf8aa`
- Local copy: `sources/vendor/systemd-timer/page.html`
- Primary text? Yes. Searched for "idle" and "background" only: no match stating a criterion (matches were AccuracySec= and RandomizedDelaySec=).

- **Documentation/scheduler/sched-ext.rst (torvalds/linux, branch master)** — Linux kernel. Date printed: no date in file. Accessed 2026-12-19 (HTTP 200).
- URL: https://raw.githubusercontent.com/torvalds/linux/master/Documentation/scheduler/sched-ext.rst
- SHA-256 of fetched copy: `265df75bab6347b40e469d80efe471b5d2a0292844226367045d572bc65fc5b5`
- Local copy: `sources/vendor/linux-kernel-sched-ext/sched-ext.rst`
- Primary text? Yes. Searched for "interactiv", "background", "latency": no match.

- **src/file/priority.cpp (KDE/baloo, branch master; latest commit touching the file 3c6c4ab9, 2026-02-12)** — KDE. Date printed: no date in file. Accessed 2026-12-19 (HTTP 200).
- URL: https://raw.githubusercontent.com/KDE/baloo/master/src/file/priority.cpp
- SHA-256 of fetched copy: `b6df2a1172131df3fec91fbf5fb254909dd6abe282b339b35f8b90739109d7d5`
- Local copy: `sources/vendor/kde-baloo-priority-cpp/priority.cpp`
- Primary text? Yes: project source code.
- **src/file/main.cpp (KDE/baloo, branch master)** — KDE. Date printed: no date in file. Accessed 2026-12-19 (HTTP 200).
- URL: https://raw.githubusercontent.com/KDE/baloo/master/src/file/main.cpp
- SHA-256 of fetched copy: `8eef78475cd3dad766137ef9efd2e73624b7f3de216463e459e9fed0dd788bab`
- Local copy: `sources/vendor/kde-baloo-main-cpp/main.cpp`
- Primary text? Yes: project source code.
Code only, no prose criterion. The file indexer's main.cpp calls lowerIOPriority(), lowerSchedulingPriority() and lowerPriority() at start-up; priority.cpp implements them with IOPRIO_CLASS_IDLE (falling back to IOPRIO_CLASS_BE level 7), SCHED_BATCH, and setpriority(PRIO_PROCESS, 0, 19). This shows what the project does to its own indexer; it states no rule.

- **data/org.freedesktop.Tracker.Miner.Files.gschema.xml (GNOME/localsearch, formerly tracker-miners, branch main)** — GNOME. Date printed: no date in file. Accessed 2026-12-19 (HTTP 200).
- URL: https://raw.githubusercontent.com/GNOME/localsearch/main/data/org.freedesktop.Tracker.Miner.Files.gschema.xml
- SHA-256 of fetched copy: `b56e3c6f933aef10f69440a88512bee49546a8b9f403561ff33e7936af7aeb86`
- Local copy: `sources/vendor/gnome-localsearch-gschema/gschema.xml`
- Primary text? Yes: project source file.
No scheduling criterion. The keys that might have carried one ("throttle", "index-on-battery", "index-on-battery-first-time") each carry the description:
> This setting is deprecated

---

## E. Chromium, ChromeOS, Firefox

### E1. Chromium base/task/task_traits.h — TaskPriority
- **base/task/task_traits.h (chromium/chromium, branch main; latest commit touching the file 21bdf65d, 2026-06-09)** — The Chromium Authors. Date printed: file header prints "Copyright 2016 The Chromium Authors". Accessed 2026-12-19 (HTTP 200).
- URL: https://raw.githubusercontent.com/chromium/chromium/main/base/task/task_traits.h
- SHA-256 of fetched copy: `37754f74d27889497be703cd75bfd71aada50fa14902903617c4e27463fab04f`
- Local copy: `sources/vendor/chromium-task-traits-h/task_traits.h`
- Primary text? Yes: project source code. The TaskPriority enum and its comments were read.

Deciding facts: whether the result is visible to the user, and whether it is an immediate response to a user interaction. Comments in "enum class TaskPriority":
- BEST_EFFORT (= LOWEST):
> Best effort tasks will only start running when machine resources are available. The application may preempt best effort tasks if it expects that resources will soon be needed by work of higher priority.

  Examples given (verbatim items):
> Reporting metrics.

> Persisting data to disk.

> Loading data that is required for a potential future user interaction

- USER_VISIBLE:
> The result of user visible tasks is visible to the user (in the UI or as a side-effect on the system) but it is not an immediate response to a user interaction.

  Examples given:
> Updating the UI to reflect progress on a long task.

> Downloading a file requested by the user.

> Loading an image that is displayed in the UI but is non-critical.

- USER_BLOCKING (= HIGHEST):
> User blocking tasks affects UI immediately after a user interaction.

  Examples given:
> Loading and rendering a web page after the user clicks a link.

> Sorting suggestions after the user types a character in the omnibox.

> This is the default TaskPriority in order for tasks to run in order by default and avoid unintended consequences.

Numbers: none.

### E2. Chromium base/process/process.h — Process::Priority
- **base/process/process.h (chromium/chromium, branch main; latest commit touching the file 4c453980, 2026-12-07)** — The Chromium Authors. Date printed: file header prints "Copyright 2011 The Chromium Authors". Accessed 2026-12-19 (HTTP 200).
- URL: https://raw.githubusercontent.com/chromium/chromium/main/base/process/process.h
- SHA-256 of fetched copy: `2be82071e479e318fef56bfcf098149dc27008ba0bd48bd3eccf1625194535b1`
- Local copy: `sources/vendor/chromium-process-h/process.h`
- Primary text? Yes: project source code. The Priority enum and its comments were read.

Deciding facts: whether the process contributes to content important or visible to the user, audible content, or the main frame; whether the work has a performance or latency requirement:
- kBestEffort:
> The process does not contribute to content that is currently important to the user. Lowest priority.

- kUserVisible:
> The process contributes to content that is visible to the user, but the work don't have significant performance or latency requirement, so it can run in energy efficient manner. Moderate priority.

- kUserBlocking:
> The process contributes to content that is of the utmost importance to the user, like producing audible content, or visible content in the main frame. High priority.

Numbers: none.

### E3. ChromiumOS developer library — Kernel scheduler reference
- **Kernel scheduler (ChromiumOS developer library, reference/kernel)** — The ChromiumOS project (chromium.org). Date printed: no date found in the fetched copy. Accessed 2026-12-19 (HTTP 200).
- URL: https://www.chromium.org/chromium-os/developer-library/reference/kernel/kernel-scheduler/
- SHA-256 of fetched copy: `76163e3773bb2c09a0383716dbe882aec3162a269de108ea571bf0aea630e10b`
- Local copy: `sources/vendor/chromiumos-kernel-scheduler/page.html`
- Primary text? Yes: project documentation. Read: "How does Chrome browser classify threads?", "Cpuset", "Thread priority", start of "CGroup CPU controller".

Deciding facts: the thread's role (display, compositing, low-latency audio versus background/utility), and whether the renderer's tab is visible:
> Chrome classifies threads as normal, urgent and non-urgent. Currently, display, compositing and low-latency real time audio threads in Chrome are marked urgent. Background, utility and resource efficient threads are marked as non-urgent. All other threads are classified as normal.

> Along with this, renderers are categorized into foreground and background groups. When tabs are switched, the Chrome browser processes moves the entire renderer process back and forth between foreground and background groups.

> Depending on whether a chrome renderer is visible, it is place in either a foreground or background CPU control cgroup. CPU shares are assigned to these groups to weight the foreground group more.

Numbers (exact wording, "Util clamp" section; only this phrase of the sentence was read):
> For Urgent Chrome threads, uclamp.min is set to a default of 20%

### E4. Read, no criterion beyond E1/E2, or names only
- **docs/threading_and_tasks.md (chromium/chromium, branch main)** — The Chromium Authors. Date printed: no date in file. Accessed 2026-12-19 (HTTP 200).
- URL: https://raw.githubusercontent.com/chromium/chromium/main/docs/threading_and_tasks.md
- SHA-256 of fetched copy: `9509b1038e0c5dc1091347599dd99e6a90987888078e65adbd9610e2a7c87999`
- Local copy: `sources/vendor/chromium-threading-and-tasks-md/threading_and_tasks.md`
- Primary text? Yes. Searched for the three priority names: usage examples only, no definitions beyond those in task_traits.h.
- **base/threading/platform_thread.h (chromium/chromium, branch main)** — The Chromium Authors. Date printed: no date in file. Accessed 2026-12-19 (HTTP 200).
- URL: https://raw.githubusercontent.com/chromium/chromium/main/base/threading/platform_thread.h
- SHA-256 of fetched copy: `a44f74545e0488389d5fd97b7b88904811cbf117f7d65a81bfe11fc5f5800aa4`
- Local copy: `sources/vendor/chromium-platform-thread-h/platform_thread.h`
- Primary text? Yes. Fetched while looking for the ThreadType enum; the enum is not defined in this file.
- **Chromium OS Cgroups (design document)** — The ChromiumOS project (chromium.org). Date printed: no date found in the fetched copy. Accessed 2026-12-19 (HTTP 200).
- URL: https://www.chromium.org/chromium-os/chromiumos-design-docs/chromium-os-cgroups/
- SHA-256 of fetched copy: `a30573064b1b9aab6839d1cae6736025feb690190c5f7f6baa618ad67bf219ba`
- Local copy: `sources/vendor/chromiumos-cgroups-design/page.html`
- Primary text? Yes. Searched for foreground/background/visible/interactive only; one match (a cpuset "for background tasks called cpuset/chrome/non-urgent/"); not read in full.
- **hal/HalTypes.h (mozilla-firefox/firefox, branch main; latest commit touching the file 6fe3323b, 2026-03-17)** — Mozilla. Date printed: no date in file. Accessed 2026-12-19 (HTTP 200).
- URL: https://raw.githubusercontent.com/mozilla-firefox/firefox/main/hal/HalTypes.h
- SHA-256 of fetched copy: `928f40c3575dfba0d605c70e7a7d98632f17a1a146b8016126856cf6c6aace91`
- Local copy: `sources/vendor/firefox-haltypes-h/HalTypes.h`
- Primary text? Yes: project source code.
- **xpcom/threads/EventQueue.h (mozilla-firefox/firefox, branch main)** — Mozilla. Date printed: no date in file. Accessed 2026-12-19 (HTTP 200).
- URL: https://raw.githubusercontent.com/mozilla-firefox/firefox/main/xpcom/threads/EventQueue.h
- SHA-256 of fetched copy: `ee55e3dc6cb908322fb5dc0bc0d9301d438d5a0d951c6afabb4902f07d1335fa`
- Local copy: `sources/vendor/firefox-eventqueue-h/EventQueue.h`
- Primary text? Yes: project source code.
Firefox: names only. HalTypes.h lists process priorities PROCESS_PRIORITY_BACKGROUND, PROCESS_PRIORITY_BACKGROUND_PERCEIVABLE, PROCESS_PRIORITY_FOREGROUND_KEYBOARD, PROCESS_PRIORITY_PREALLOC, PROCESS_PRIORITY_FOREGROUND, PROCESS_PRIORITY_FOREGROUND_HIGH, PROCESS_PRIORITY_PARENT_PROCESS; EventQueue.h lists event priorities Idle, DeferredTimers, Low, InputLow, Normal, MediumHigh, InputHigh, Vsync, InputHighest, RenderBlocking, Control. Neither file states a criterion for membership; the only descriptive comment read is:
> The special class for the preallocated process, high memory priority but low CPU priority.

---

## F. Web platform specifications and Google web guidance

### F1. Prioritized Task Scheduling (scheduler.postTask)
- **Prioritized Task Scheduling** — WICG (Web Incubator Community Group). Date printed: "Draft Community Group Report, 30 May 2025". Accessed 2026-12-19 (HTTP 200).
- URL: https://wicg.github.io/scheduling-apis/
- SHA-256 of fetched copy: `be7e46913e5b11ebe1b71504e6901b95e5fb468db23660c2e404700a0e99f948`
- Local copy: `sources/vendor/wicg-scheduling-apis/page.html`
- Primary text? Yes: the specification draft itself. Section 2.1 read.

Deciding facts: whether running the task at lower priority would degrade user experience; whether it responds to user input or updates in-viewport UI; whether its side effects are observable to the user and how immediately; whether it is time-critical. Section "2.1. Task and Continuation Priorities" (spelling as in the source):
- user-blocking:
> user-blocking is the highest priority, and it is meant for tasks that should run as soon as possible, such that running them at a lower priority would degrade user experience. This could be (chunked) work that is directly in response to user input, or updating the in-viewport UI state, for example.

- user-visible:
> user-visible is the second highest priority, and it is meant for tasks that will have useful side effects that are observable to the user, but either which are not immediately observable or which are not essential to user experience. Tasks with this prioriy are less important or less urgent than "user-blocking" tasks. This is the default priority.

- background:
> background is the lowest priority, and it is meant to be used for tasks that are not time-critical, such as background log or metrics processing or initializing certain third party libraries.

Numbers: none.

### F2. requestIdleCallback()
- **requestIdleCallback() — Cooperative Scheduling of Background Tasks** — W3C Web Performance Working Group (editor's draft at w3c.github.io). Date printed: no date located in the fetched copy. Accessed 2026-12-19 (HTTP 200).
- URL: https://w3c.github.io/requestidlecallback/
- SHA-256 of fetched copy: `8bc801d201fc4819a28a9d3cc300b42265c6e21aa7a4d96e57f67da5c2f099df`
- Local copy: `sources/vendor/w3c-requestidlecallback/page.html`
- Primary text? Yes: the specification draft itself. Abstract and "Idle Periods" read.

Deciding facts: the spec does not define which tasks are "background"; it defines when they may run (idle periods) so that they do not delay input, animation and compositing:
> This document defines an API that web page authors can use to cooperatively schedule background tasks such that they do not introduce delays to other high priority tasks that share the same event loop, such as input processing, animations and frame compositing.

> The user agent is in a better position to determine when background tasks can be run without introducing user-perceptible delays or jank in animations and input response, based on its knowledge of currently scheduled tasks, vsync deadlines, user-interaction and so on.

Numbers (exact wording, "Idle Periods"):
> In order to avoid causing user-perceptible delays in unpredictable tasks, such as processing of user input, the length of these idle periods should be capped to a maximum value of 50ms.

### F3. Long Tasks API
- **Long Tasks API** — W3C (TR page). Date printed: "W3C Discontinued Draft, 20 October 2026". Accessed 2026-12-19 (HTTP 200).
- URL: https://www.w3.org/TR/longtasks-1/
- SHA-256 of fetched copy: `bbdbf436968812136c767ff56288b2725d0ce9778cf119a93352068627818148`
- Local copy: `sources/vendor/w3c-longtasks/page.html`
- Primary text? Yes: the W3C-published text; note its status as printed, Discontinued Draft. Abstract, introduction and the "long task" definition read.

States a duration threshold for tasks that block user input, not a category of deferrable work.
> This document defines an API that web page authors can use to detect presence of "long tasks" that monopolize the UI thread for extended periods of time and block other critical tasks from being executed - e.g. reacting to user input.

Numbers (exact wording):
> Long task refers to any of the following occurrences whose duration exceeds 50ms:

> The RAIL performance model suggests that applications should respond to user input in less than 100ms (for touch move and scrolling, the threshold is 16ms). The goal of this API is to surface notifications about tasks that may prevent the application from hitting these targets. This API surfaces tasks that take 50ms or more.

### F4. Page Lifecycle
- **Page Lifecycle** — WICG. Date printed: "Draft Community Group Report, 9 June 2022". Accessed 2026-12-19 (HTTP 200).
- URL: https://wicg.github.io/page-lifecycle/
- SHA-256 of fetched copy: `6a87380eed1805cf27d4c1d566d7520d58ab242042a3af8b41c3fb00472b7882`
- Local copy: `sources/vendor/wicg-page-lifecycle/page.html`
- Primary text? Yes: the specification draft itself. Read: the lifecycle-state definitions and the notes in sections 5.4.2 and 5.4.3.

Deciding facts: whether the page is hidden or in the background, a grace period, resource pressure, and whether the page is doing work on behalf of the user such as playing audio:
> Frozen: lifecycle state for CPU suspension. This means that the freeze steps algorithm was called on the Document's browsing context. Normally HIDDEN pages will be frozen to conserve resources.

> For instance, if a top level browsing context is in the background or hidden, and a grace period has elapsed the UA could execute change the frozenness of a top-level document with true to conserve resources and maintain the quality of the (foreground) user experience.

> NOTE: background tabs that are actively doing work on behalf of the user (eg. playing audio) are generally not frozen or discarded.

> In desktop Chrome, background tabs that are not important to the user (not used in some time) may be discarded, to conserve memory

Numbers (exact wording):
> In mobile Chrome, tabs that have been in background for (at least) 5 minutes, may be frozen, to conserve battery and data.

### F5. Heavy throttling of chained JS timers beginning in Chrome 88 (blog)
- **Heavy throttling of chained JS timers beginning in Chrome 88** — Google, Chrome for Developers blog. Date printed: "Last updated 2021-01-18 UTC.". Accessed 2026-12-19 (HTTP 200).
- URL: https://developer.chrome.com/blog/timer-throttling-in-chrome-88
- SHA-256 of fetched copy: `685fd58c7984cfd56b0af6a8969ee73be1d07e09863894ada73791265a68a3e4`
- Local copy: `sources/vendor/chrome-timer-throttling-88/page.html`
- Primary text? Yes: vendor blog post. Read: "Hidden pages" and "How the throttling works".

Deciding facts: page visibility, time hidden, recent sound, timer chain count, WebRTC use:
> Generally, hidden means a different tab is active, or the window has been minimized, but browsers may consider a page hidden whenever its content is totally not-visible.

Categories and numbers (exact wording; conditions under each stage):
- "Minimal throttling" ("when any of the following is true"):
> The page is visible.

> The page has made noises in the past 30 seconds. This can be from any of the sound-making APIs, but a silent audio track doesn't count.

- "Throttling" ("when minimal throttling doesn't apply, and any of the following is true"):
> The chain count is less than 5.

> The page has been hidden for less than 5 minutes.

> The browser will check timers in this group once per second.

- "Intensive throttling" ("all of the following conditions are true"):
> The page has been hidden for more than 5 minutes.

> The chain count is 5 or greater.

> The page has been silent for at least 30 seconds.

> WebRTC is not in use.

> In this case, the browser will check timers in this group once per minute.

### F6. Background tabs in Chrome 57 (blog)
- **Background tabs in Chrome 57** — Google, Chrome for Developers blog. Date printed: "Last updated 2017-03-09 UTC.". Accessed 2026-12-19 (HTTP 200).
- URL: https://developer.chrome.com/blog/background_tabs
- SHA-256 of fetched copy: `e7f5130215af1ccf06fa9d8e8a855602a4c37d14cd29bbd44ea06dfa5f4b2e0d`
- Local copy: `sources/vendor/chrome-background-tabs/page.html`
- Primary text? Yes: vendor blog post. Read: "Background timer alignment" and "Budget-based background timer throttling".

Deciding facts: whether the tab is in the background, and whether it plays audible audio or holds a real-time connection:
> Pages playing audible audio are considered user-visible and exempted from background timer throttling.

> Applications playing audio are considered foreground and aren’t throttled.

Numbers (exact wording):
> each independent timer is run no more than once per second.

> A page is subjected to time budget limitations after 10 seconds in the background.

> The budget continuously regenerates with time (currently set to a rate of 0.01 seconds per second).

### F7. Measure performance with the RAIL model
- **Measure performance with the RAIL model** — Google, web.dev. Date printed: "Last updated 2020-06-10 UTC.". Accessed 2026-12-19 (HTTP 200).
- URL: https://web.dev/articles/rail
- SHA-256 of fetched copy: `4aab6dc56eb620548afed16ba0ef9f84a440b9e41675c7f1c162dc94b2e49f17`
- Local copy: `sources/vendor/webdev-rail/page.html`
- Primary text? Yes: vendor guidance article. The page itself notes that Core Web Vitals "is the recommended approach for defining performance goals over RAIL, and has different thresholds than those detailed here." Read: "Focus on the user" table, "Response", "Idle".

States time thresholds for user-perceived delay and a rule for deferred ("idle") work; it does not define which work is deferrable beyond "deferred work".
- Section "Idle: Maximize idle time":
> Use idle time to complete deferred work.

> If a user interacts with a page during idle time work, the user interaction should always take the highest priority and interrupt the idle time work.

Numbers (exact wording). Table "User perception of performance delays":
> Respond to user actions within this time window and users feel like the result is immediate. Any longer, and the connection between action and reaction is broken.

  (row "0 to 100 ms")
> Within this window, things feel part of a natural and continuous progression of tasks. For most users on the web, loading pages or changing views represents a task.

  (row "100 to 1000 ms")
> Beyond 1000 milliseconds (1 second), users lose focus on the task they are performing.

  (row "1000 ms or more")
> Beyond 10000 milliseconds (10 seconds), users are frustrated and are likely to abandon tasks. They may or may not come back later.

  (row "10000 ms or more")
- Sections "Response" and "Idle":
> To ensure a visible response within 100 ms, process user input events within 50 ms.

> Perform work during idle time in 50 ms or less. Any longer, and you risk interfering with the app's ability to respond to user input within 50 ms.

### F8. Interaction to Next Paint (INP)
- **Interaction to Next Paint (INP)** — Google, web.dev. Date printed: "Last updated 2025-09-02 UTC.". Accessed 2026-12-19 (HTTP 200).
- URL: https://web.dev/articles/inp
- SHA-256 of fetched copy: `6c3afccde45ea370fb243a2eb3154380af30925ef1c7c550ad359f50ea3e3969`
- Local copy: `sources/vendor/webdev-inp/page.html`
- Primary text? Yes: vendor guidance article. Only the threshold statements were read.

Numbers (exact wording):
> An INP below or at 200 milliseconds means a page has good responsiveness.

> An INP above 200 milliseconds and below or at 500 milliseconds means a page's responsiveness needs improvement.

> An INP above 500 milliseconds means a page has poor responsiveness.

---

## G. Lookup index: which sources state which deciding fact

This is an index into the records above, not a ranking or a recommendation.

- Who requested the work (user versus the app or system itself): B3, B4, C1, C3, C5, C6, C9, C10, E1.
- Whether the user is waiting for, tracking, or aware of the result: B1, B2, B3, B10, C1, C2, C3, E1, F1.
- Window focus, visibility, foreground status of the app, tab or process: A1, A3, A6, B1, B2, B5, B8, B12, C4, C8, D3, E2, E3, F4, F5, F6.
- Audibility: A1, A3, B2 (music playback example), B12, C4, E2, F4, F5, F6.
- Duration of the work: B1 (30 minutes), C1, C3, C5, C8, C9 (short- versus long-running background work).
- A deadline or exact time requirement (or its absence): A1 (Deadline level), A8, D3 (time window of a GUI task).
- Latency or performance requirement of the work: A2, D5, E2, F1 ("not time-critical").
- User presence or device idleness (state of the machine, not of the work): A1 (inactivity), A8, A9, B4 (setRequiresDeviceIdle), B9, C8, D8.
- How recently or often the user uses the app: B7, B8, F4.
- Explicit declaration by the developer or caller: A1 (API tagging), A7, B4, C6, D7, D8.
- Stated time thresholds for user-perceived delay (not categories of work): A13, B11, C12, F2, F3, F7, F8.

---

## H. Searches that found nothing, leads discarded, and leads not obtained

Fetches that failed, with what replaced them:
- `https://learn.microsoft.com/en-us/windows/win32/taskschd/automatic-maintenance` returned HTTP 404; the page is at `.../taskschd/task-maintenence` (A8).
- `https://developer.apple.com/tutorials/data/documentation/dispatch/dispatchqos/qosclass.json` and the six `.../qosclass/<case>.json` paths returned HTTP 404; the pages are at `.../dispatchqos/qosclass-swift.enum.json` and `.../qosclass-swift.enum/<case>.json` (C2).
- `https://raw.githubusercontent.com/apple-oss-distributions/xnu/main/bsd/sys/qos.h` returned HTTP 404; the header is in libpthread at `include/sys/qos.h` (C1).
- `https://raw.githubusercontent.com/chromium/chromium/main/base/threading/thread_type.h` returned HTTP 404; `base/threading/platform_thread.h` was fetched but does not define the ThreadType enum. Chromium's ThreadType definitions were NOT obtained.
- `https://raw.githubusercontent.com/PackageKit/PackageKit/main/src/org.freedesktop.PackageKit.Transaction.xml` returned HTTP 404; the file is now `org.freedesktop.packagekit1.Transaction.xml`, which was fetched (local directory `packagekit-transaction-xml`) but contains no occurrence of "SetHints" or "hint" (0 matches); the hint text was taken from the generated documentation page instead (D8).
- `https://w3c.github.io/longtasks/` is a redirect stub to `https://wicg.github.io/longtasks/`; the W3C TR copy was read instead (F3). The WICG copy was not fetched.
- The failed copies are kept under `sources/vendor/_failed/`.

Leads read and found to state no criterion (mechanism or names only): Windows PROCESS_POWER_THROTTLING_STATE (A14); nice(1), chrt(1), systemd.exec(5), systemd.timer(5), sched-ext.rst (D10); KDE Baloo (source only, D10); GNOME localsearch / tracker-miners settings schema (D10); Chromium docs/threading_and_tasks.md, ChromiumOS cgroups design document, Firefox HalTypes.h and EventQueue.h (E4); Android sched_policy.h (B13); BITS BG_JOB_PRIORITY and libdispatch queue.h and ionice/ioprio_set state effects of a level, not membership (A11, C11, D4).

Web searches that did not surface a vendor or project primary source:
- GNOME or KDE raising the priority of the focused application (query: GNOME OR KDE Plasma "foreground" application "higher priority" OR "CPU weight" focused window background apps cgroup official blog): results were a KDE developer's personal blog, LWN conference coverage, Linux Plumbers Conference slides, a Fedora Workstation issue, and System76's scheduler. None is GNOME or KDE documentation; none was fetched or read.
- PackageKit hints (query on SetHints "background=true"): results were an old API reference mirrored at sources.debian.org and mailing-list posts; not fetched. The current project documentation page was fetched directly instead (D8).
- ChromeOS (query on ChromiumOS scheduler foreground/background renderer cgroups): surfaced the kernel-scheduler reference (E3) and cgroups design page (E4); the scheduler-dev mailing-list threads and code-review pages in the results were not fetched.

---

## I. Not read

Listed so that nothing below is taken as checked. None of these was fetched or read in this search:
- Apple: WWDC session videos or transcripts on QoS, App Nap or background tasks; taskpolicy(8); the manual pages shipped with current macOS (only open-source repository copies were read); "Performing long-running tasks on iOS and iPadOS"; "Using background tasks to update your app"; "Improving app responsiveness"; the individual pages for each ProcessInfo.ActivityOptions flag; BGHealthResearchTask; the DispatchQoS.QoSClass.unspecified case page (not fetched at its correct path); the DispatchQoS structure page and libpthread `include/pthread/qos.h` were fetched (local directories `apple-dispatchqos`, `apple-libpthread-pthread-qos-h`) but only glanced at and are not used above; the Human Interface Guidelines.
- Microsoft: the UWP pages "Optimize background activity", "Run in the background indefinitely", "Use a maintenance trigger"; the Win32PrioritySeparation registry setting; Windows I/O priority documentation; Microsoft Edge sleeping tabs or efficiency mode; "Processor power management options"; Windows Server-specific material.
- Android: source.android.com pages on cgroups and task profiles; OomAdjuster.java; ActivityManager PROCESS_STATE_* constants; the pages already read by the requester (Background tasks overview, Persistent work, User-initiated data transfer) were not re-read; foreground service types and timeouts; Android vitals rendering thresholds; the unread remainder of the Doze page.
- Linux and desktops: sched-eevdf.rst, sched-deadline.rst, the cgroup v2 documentation (cpu.weight, cpu.idle), Documentation/block/ioprio.rst, sched_setattr(2), setpriority(2); KDE Baloo or Plasma documentation; GNOME localsearch source code and documentation; GNOME Shell or Mutter; Fedora Workstation working-group documents; systemd-oomd; rtkit.
- Browsers: Chromium's Blink scheduler documents, ThreadType, the Chrome heuristics document that Page Lifecycle links to; Firefox process priority manager source or documentation beyond the two headers; WebKit and Safari; the HTML Standard; MDN (secondary); the WICG copy of Long Tasks; the Fetch Priority API; the Page Visibility text in HTML.
- ChromeOS: resourced; ARCVM; scheduler-dev mailing-list threads.
- Academic papers and textbooks: out of scope for this search and not searched.

For every page in sections A to F, only the sections named in its record (or the passages quoted) were read; where a record does not say "whole page read", the rest of the fetched copy was not read.

---

## Verification

Each quote line was checked by `sources/vendor-scripts/build_report.py` against the fetched copy of its source (HTML reduced to text, Apple JSON flattened to text, base64 decoded, comment leaders `*` and `//` removed, whitespace runs collapsed; no other change). The table in A13 and the constant values in B2, B5 and B12 are not quote lines; they were checked against the same copies by a separate one-off script run. The name lists in B13 and E4 are transcribed by hand from the same copies and were not machine-checked. The fetch log with HTTP status, size, SHA-256 and URL of every request is `sources/vendor-scripts/fetch-log.tsv`.
