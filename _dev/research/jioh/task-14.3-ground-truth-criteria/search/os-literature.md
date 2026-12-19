# Operating-systems, scheduling and mobile-systems literature on "which task matters to the user now, and which can wait" — what each paper says, and how each established its ground truth

Access date for every source: 2026-12-19. Every block quotation below was checked by script against the text extracted from the copy fetched that day (script: `sources/os-lit-scripts/check_report.py`; 155 quotations checked, 0 not found). The check compares letters and digits in order, so every word and number is as in the source; quote-mark glyphs, ligatures and whitespace are normalised. `pdftotext` drops a hyphen that falls on a line break; where a word was plainly split that way (for example "latencysensitive") the hyphen is restored here, otherwise the wording is as extracted. "PDF p. N" is the page of the fetched file (some USENIX files carry a cover page, so it can differ from the printed page number). The two plain-text sources (Evans 1993, Endo 1996) have no pages; the section is given.

Nothing here is from memory. For each paper the extent actually read is stated; anything not read is listed in Part E.

Source keys (for example `zheng-2010-rsio-cu`) refer to the manifest in Part F, which holds URL, SHA-256 and local path.

---

## Part A — Desktop and workstation operating systems

### A1. Etsion, Tsafrir, Feitelson — "Desktop Scheduling: How Can We Know What the User Wants?" (2004)

- Citation as printed: Yoav Etsion, Dan Tsafrir, Dror G. Feitelson, School of Computer Science and Engineering, The Hebrew University. "Desktop Scheduling: How Can We Know What the User Wants?" NOSSDAV'04, June 16–18, 2004, Cork, Ireland. Copyright 2004 ACM 1-58113-801-6/04/0006.
- Source key: `etsion-2004-nossdav`. Read: full text (6 pages).

**Work that matters to the user now.** Processes with which the user exchanges input or visible output, named "Human Centered" (HuC):

> "We start by recognizing the fact that some I/O devices can supply us with a fairly good approximation of the user's interests and wishes. We can assume with a reasonable degree of certainty that when the user types on the keyboard, he wants the target application to receive this input and respond to it in a timely manner. Similarly, if some application continuously produces output that spans a significant portion of the screen, it wouldn't be too far fetched to conjecture that the user is interested in this output. By getting such data from the relevant I/O devices, it is possible for the system to identify applications that are of immediate interest to the user, and prioritize them accordingly."
— §1 Introduction, PDF p. 2

> "Importantly, this approach handles both traditional interactive applications (such as text editors) and modern multimedia applications: both types can be identified by tracking user I/O. We collectively denote such applications as being Human Centered, or HuC for short."
— §1, PDF p. 2

**Work that can wait.** Everything not identified as HuC; in the experiments, "stressors" and a kernel build, called batch and background:

> "Classic batch applications: Artificial CPU-bound processes (stressors) and a complete compilation of the Linux kernel."
— §2 Methodology, PDF p. 2

**Observable facts that decide it.** Keyboard and mouse input events (recency, not count), and the visible rate of screen change per client:

> "For the purpose of this research we've decided to only monitor the "bare necessities", namely the keyboard, mouse, and screen."
— §4.1 HuC Devices, PDF p. 3

> "Input events can be perceived as an immediate and explicit expression of the user's wishes. The number of events is typically not so important: dragging with the mouse, which generates multiple events per second, conveys the same amount of user interest as a single mouse button click or the typing of a single character. But given that users are slow, the effect is retained for several seconds. The most important issue regarding input is recency: the most recent user input should get the highest priority."
— §4.2 Quantifying User Input, PDF p. 3

> "By quantifying the rate of changes produced by each client we get a reasonable idea about which process has the user's attention. We further assume that the user does not like to be distracted and will eliminate any source of interference (e.g. iconify an irrelevant window)."
— §4.3 Quantifying Output to the User, PDF p. 4

> "Additionally, we've hooked to the X clipping mechanism in order to find out how much of the change is indeed visible to the user."
— §4.3, PDF p. 4

**How the evaluation labelled tasks.** By the authors, by application class chosen in advance: named applications stand for each class, and the workloads are built from one HuC application plus stressors. No user labelled anything; one result is reported as the authors' subjective impression.

> "As there are numerous different applications in contemporary desktop workloads, we have identified several dominant application classes and chose to focus on a representative or two from each"
— §2 Methodology, PDF p. 2 (the sentence ends "class"; the figure interrupts it in the extracted text)

> "The workloads typically included at least one HuC process, and different numbers of stressor processes that compete for the CPU."
— §5 Experimental Results, PDF p. 4

> "identifying the window-manager as HuC allowed smooth window movement which (subjectively) felt as if no background load was present."
— §5, PDF p. 5

The paper leaves the weighting of signals open:

> "should output be quantified differently for images, text, and sound? Should input from the keyboard count the same as a mouse click/drag? Such questions beg for interdisciplinary research involving not only computer scientists but also human-interface experts and cognitive psychologists."
— §6 Conclusions and Discussion, PDF p. 5

### A2. Etsion, Tsafrir, Feitelson — "Process Prioritization Using Output Production: Scheduling for Multimedia" (journal version)

- Citation as printed on the fetched copy: Yoav Etsion, Dan Tsafrir and Dror G. Feitelson, The Hebrew University. "Process Prioritization Using Output Production: Scheduling for Multimedia". The fetched copy is an author version whose footer reads "ACM Journal Name, Vol. V, No. N, Month 20YY"; journal, volume and year are not printed on it. The RSIO paper (A3) cites it in its reference [3] as ACM Transactions on Multimedia Computing, Communications and Applications, 2(4), Nov. 2006.
- Source key: `etsion-2006-tomccap`. Read: abstract; parts of §1; §2; §3.3; §4.1; §5; §6 up to §6.1.2; part of §8.2; start of §9; parts of §9.4–9.5; §10; Table III. Not read: §6.2, §7, most of §8 and §9.

**Matters now.**

> "A possible alternative is to directly track the activities of the user, and compute the closure of processes that participate in user interactions. These processes, which we call human-centered, are then prioritized relative to other processes in the system."
— §10 Discussion and Conclusions, PDF p. 26

**Can wait.**

> "Another is to enable the use of leftover processing resources for background processes, be they noninteractive jobs belonging to the machine's owner (e.g. a large compilation or download), or imported work as part of a load sharing environment."
— §2 Related Work, PDF p. 3

> "HuC processes get as much of the allocation as they need to meet the target output level. OTHER processes get whatever is left over."
— §8.2 Class Allocations and Class Mobility, PDF p. 21

**Observable facts.** Input as a binary "received input recently" state; output as visible pixel change normalised by window size; inheritance on fork; window focus deliberately not used as a separate signal.

> "The most important metric is recency: the process receiving the most recent user input should get the highest priority."
— §5.1 Quantifying User Input, PDF p. 8

> "Reflecting these considerations, we implement input ratings as a binary state variable: either the process has received input recently, or it has not. "Recently" means within a certain predefined number of seconds, which is a tunable parameter (see below)."
— §5.1, PDF p. 8

> "time to retain I/O status or count (8 sec)"
— Table III (configurable parameters), PDF p. 26

> "X assigns input to the focus application, so input events imply focus. Thus, we do not need a separate mechanism for prioritizing the focus application, as is done in Windows. It can also be argued that our approach is even better, as it uses real input (a direct measure) rather than the focus property (an indirect measure)."
— §5.1, PDF p. 9

> "Thus, quantifying the rate of change produced by each application will lead to a reasonable guess about which process has the user's attention."
— §5.2 Quantifying Output to the User, PDF p. 9

> "As our motivation for using rate of change as a metric is based on how change is perceived by the user, changes that can't be seen by the user shouldn't be included in the application's ratings."
— §6.1.2 Instrumenting the X Server, PDF p. 11

> "Finally, newly forked processes inherit the HuC counts of their parent."
— §6, PDF p. 10

**How the evaluation labelled tasks.** By the authors, by application class, as in A1.

> "Classic batch applications: Artificial CPU-bound processes (stressors) and a complete compilation of the Linux kernel. These serve as two variants of background jobs, that can absorb any number of available CPU cycles, and compete with HuC processes."
— §3.3 The Workload, PDF p. 6

> "The workloads typically included one or more HuC process, and different numbers of stressor processes that compete for the CPU."
— §9 Experimental Results, PDF p. 21

Limits the authors state:

> "The bottom line is that using output production for prioritization is complex, and probably cannot be used as the sole metric."
— §1 Introduction, PDF p. 3

> "In our work, we need to infer what the user wants from input and output events."
— §10, PDF p. 26

### A3. Zheng, Nieh — "RSIO: Automatic User Interaction Detection and Scheduling" (2010)

- Citation as printed: Haoqiang Zheng (VMware Inc), Jason Nieh (Department of Computer Science, Columbia University). "RSIO: Automatic User Interaction Detection and Scheduling". SIGMETRICS'10, June 14–18, 2010, New York, New York, USA. Copyright 2010 ACM 978-1-4503-0038-4/10/06.
- Source key: `zheng-2010-rsio-cu`. Read: full text (12 pages).

**Matters now.** Not a kind of process but an activity: the handling of a user interaction, for as long as that interaction lasts.

> "Finally, the notion of a "latency-sensitive" process is actually misleading because a process may switch between executing latency-sensitive activities and non-latency-sensitive activities dynamically during its life cycle. For example, MATLAB users first create programs interactively during which they expect good system responsiveness, and then execute those programs to process large amounts of numerical data during which they typically expect to wait a while for the programs to complete."
— §1 Introduction, PDF p. 1

> "RSIO is based on the observation that latency-sensitive activities typically need to respond quickly to I/O involving user interactions, such as user input or certain kinds of output."
— §1, PDF p. 2

> "Unlike other approaches, RSIO does not specify processes themselves as latency-sensitive, recognizing that processes may execute latency-sensitive and non-latency-sensitive activities at different times."
— §1, PDF p. 2

**Can wait.** Whatever is not currently handling a monitored interaction: batch jobs, and the long-running phase of the same program.

> "The latency-sensitive activities correspond to users executing short and simple commands. The non-latency-sensitive ones correspond to users running batch jobs that require longer computations."
— §9.5 Multi-User Benchmark, PDF p. 11

**Observable facts.** A read or write on an input/output channel that an administrator configured as carrying user interaction (terminal read, mouse read, audio write, named network connections); the marking lapses by a confidence count and a timeout; processes that communicate with the marked process around that time are marked too.

> "After performing a specified I/O channel operation, a process remains marked as latency-sensitive until RSIO determines that the relevant user interaction has completed."
— §3.1 RSIO Channel Configuration, PDF p. 3

> "Only terminal device reads are flagged as latency-sensitive, not writes. A write to a terminal device usually corresponds to application output to the display, but not all display output is the result of interactive activities. For example, a kernel compile generates lots of display output, but is not latency-sensitive."
— §3.1, PDF p. 4

> "Our insight is that latency-sensitive applications that display output but do not require much user input usually also generate audio output."
— §3.1, PDF p. 4

> "For example, playback of a silent movie will not be treated as latency-sensitive due to the absence of audio output. Conversely, a music player generating audio output will be treated as latency-sensitive even if no one is listening."
— §3.1, PDF p. 4

> "The inactive time filter is designed based on the observation that users often need to pause to think between interactions."
— §3.2 RSIO Access Filtering, PDF p. 4

> "If the confidence of a handler is decremented to zero, the handler will be deactivated and no longer considered latency-sensitive. Since a word is typically assumed to be five to six characters on average [1], this default value of max_conf deactivates a process by the time a user has typed one word worth of user interactions into another process."
— §5 RSIO I/O Channel Activation, PDF p. 6

> "sys_expire is configurable and is 2 seconds by default. This default was selected based on previous research indicating a 2 second response time limit for simple commands [14, 11]."
— §5, PDF p. 6 (its references [14] and [11] are Shneiderman 1984 and Nielsen 2000, per its reference list; neither was read)

What the paper says against two other signals:

> "Using input focus can work well, but may also unintentionally raise the priority of non-interactive applications, for example, if the user leaves the mouse focus on a window running a compute-intensive batch application."
— §2 Related Work, PDF p. 2

> "A fundamental problem with this approach is that it results in undesirable behavior for mixes of interactive and non-interactive applications if the latter generate lots of display output. For example, a non-interactive kernel compilation generating lots of text will be mistakenly prioritized over other interactive applications."
— §2, PDF p. 2 (said of the output-production scheduler of A2)

> "These results would not be achievable by simply using input focus since it is not uncommon for a user to watch a movie while input focus may be somewhere else."
— §9.4 Media Player Benchmark, PDF p. 11

**How the evaluation labelled tasks.** By the authors, per benchmark scenario: each scenario states in prose which activity "should be" treated as latency-sensitive and which should not; the measure is the response time (or frame rate) of the activity so designated. No user study.

> "For the user to receive good response time, the console window that the user is actively using, along with its associated commands being executed, should be detected as performing latency-sensitive activities. Other batch jobs should be treated as non-latency-sensitive activities."
— §9.1 Active Console Benchmark, PDF p. 9

> "The first set of commands represent a user interacting with the application to set up a computation to run and should be considered as latency-sensitive."
— §9.2 Octave Benchmark, PDF p. 9

> "The second set of commands represent the long running computation and should not be considered as latency-sensitive."
— §9.2, PDF p. 9

> "Because a JavaScript program controls the web page reloading, there is no actual user input when running this benchmark. However, users typically still expect good responsiveness for such web page viewing activities, as scripted web page downloads are not uncommon in practice."
— §9.3 Web Browsing Benchmark, PDF p. 10

> "Although media players often receive no user input while playing a movie, users clearly expect good system responsiveness to deliver all video frames and audio samples on time at the desired playback rate."
— §9.4, PDF p. 11

> "This is five times longer than the 100 ms response time threshold [11] for having users feel that the system is reacting instantaneously."
— §9.1, PDF p. 9

### A4. Yang, Liu, Berger, Kaplan, Moss — "Redline: First Class Support for Interactivity in Commodity Operating Systems"

- Citation as printed: Ting Yang, Tongping Liu, Emery D. Berger, Scott F. Kaplan, J. Eliot B. Moss (Dept. of Computer Science, University of Massachusetts Amherst; one author at a Dept. of Mathematics and Computer Science with an amherst.edu address). "Redline: First Class Support for Interactivity in Commodity Operating Systems". Page footer: "8th USENIX Symposium on Operating Systems Design and Implementation", USENIX Association. The year is not printed in the parts read; the file is served from the USENIX "osdi08" path.
- Source key: `yang-2008-redline`. Read: parts of §1; §2 Redline Overview; §3 Redline Specifications; part of §7 Discussion; the setup of §8. Not read: §4–§6, results of §8, §9.

**Matters now / can wait.** Two declared classes:

> "This paper focuses on Redline's support for interactive and best-effort tasks: 1. Interactive (Iact): response-time sensitive tasks that provide services in response to external requests or events. These include not only tasks that interact with users, but also tasks that serve requests from other tasks, such as kernel daemons; 2. Best-effort (BE): tasks whose performance is not critical, such as virus scanners."
— §2 Redline Overview, PDF p. 2

**Observable facts.** None observed at run time for the class itself: the class is declared per executable path in a specification file, inherited from the parent where flagged, and absent a specification the task is best-effort. Under overload a task is demoted by CPU use.

> "At the top, the specification management allows a system administrator to provide specifications for a set of important applications. Redline loads each specification from a file whenever the corresponding application is launched. Redline treats any application without a specification as a best-effort task."
— §2, PDF p. 2

> "If that specification is marked as inheritable, then it is applied to the new task. Under all other circumstances, the new task is classified as best-effort."
— §3 Redline Specifications, PDF p. 4

> "This victim is the task that acts least like an interactive task (i.e., it is the most CPU-intensive)."
— §2, PDF p. 3

**How the evaluation labelled tasks.** By the authors, by hand, per application; the paper expects developers to do it in deployment.

> "Under Redline, each interactive application (e.g., a text editor, a movie player, or a web browser) must have a specification to ensure its responsiveness."
— §3, PDF p. 3

> "Finally, specifications for a range of administrative tools (e.g., bash, top, ls, and kill) make it possible to manage the system even under extreme load."
— §3, PDF p. 3

> "It took one graduate student a single work day to manually generate a set of specifications for about 100 applications in a Linux system using the K Desktop Environment (KDE)."
— §3, PDF p. 3

> "In an actual deployment, we expect these specifications to be provided by application developers."
— §1 Introduction, PDF p. 2

> "It includes the init process, kjournald, the X11 server Xorg, KDE's desktop/window manager, the bash shell, and several typical interactive applications."
— §8 Experimental Evaluation, PDF p. 9 (said of Table 1, the specifications used in the experiments)

### A5. Evans, Clarke, Singleton, Smaalders — "Optimizing Unix Resource Scheduling for User Interaction" (1993)

- Citation as printed: Steve Evans, Kevin Clarke, Dave Singleton, Bart Smaalders, SunSoft Inc. "Optimizing Unix Resource Scheduling for User Interaction". Proceedings of the USENIX Summer 1993 Technical Conference, Cincinnati, Ohio, June 21-25, 1993. (A search result reported that the USENIX landing page lists a different author set; that page was not read. The list here is the one printed in the paper text.)
- Source key: `evans-1993-solaris-ia` (plain text). Read: the abstract and the paragraphs of §2–§5 that matched a keyword filter (most of §3 and §4, parts of §2 and §5), plus §5.4–§5.5 in full. Not read: the remaining paragraphs, §6–§9.

**Matters now.** The set of processes "involved with interacting with the user at any given moment":

> "a model is presented in which dynamic input from the human user is combined with data from user interaction software to supply a centralized manager with the information necessary to determine what processes are involved with interacting with the user at any given moment."
— Abstract

**Can wait.** Non-interactive (time-sharing) processes, which must still complete:

> "Care must be taken that CPU intensive interactive processes do not prevent eventual completion of other important background tasks such as receiving mail, spooling print jobs, etc."
— §3.5 Resource Scheduling, item 3 "Starvation Handling"

**Observable facts.** Keyboard and pointer focus of windows; the process identifiers attached to the focused window; the terminal's controlling (foreground) process group; fixed membership for the window server and window manager; window visibility events; user presence.

> "Focus - This information is collected from the user as human interactions take place with the system. The information communicates what the user is most likely focusing upon. Input device focus, e.g., keyboard and pointer focuses, if different, are the most important pieces of data."
— §3.2 User Behavior and History, item 1

> "Overall user activity monitoring can be used to detect if the user is even in front of the display."
— §3.2, item 1

> "In addition to dynamically identified processes, the X server and window manager are always identified as interactive processes."
— §4.1 User Focus Input

> "The window server generates EnterNotify and LeaveNotify events for tracking the pointer, FocusIn and FocusOut events for tracking keyboard focus, PropertyNotify events for tracking changes to interactive process identification properties and VisibilityNotify events for tracking visibility of windows."
— §4.2 Identifying Interactive Processes

> "Secondly, the prototype kernel transfers the interactive status of a session leader (typically a shell) when another process group becomes the controlling process group for the attached terminal. In this way, as various processes are started or stopped, placed in the background, etc., interactive status is always conferred on those processes that would be reacting to user input. This allows users to place jobs such as make, etc. in the background to reduce their impact on the rest of the system, or leave them in the foreground and maintain their high priority as long as the keyboard focus remains in that window."
— §4.2

> "Other than the foreground process management, the interactive state of a process is not inherited by children."
— §4.2

**How the evaluation labelled tasks.** By the authors: the interactive activity is chosen in advance (typing, scrolling, a scripted sequence of tool use) and its latency measured against a background load; plus unstructured reports from people who ran the prototype.

> "In order to measure interactive responsiveness, one has to pick meaningful interactive activities. The processes active in providing interactive response in X Window environments are the X server, window manager and client process, along with any subprocesses."
— §5.2 Characterizing Interactive Activity

> "Character echoing should happen within 50 milliseconds to maintain the illusion of "instantaneous" action."
— §5.2, item 1

> "User of the system were generally pleased with the prototype and reported that their perception of the system was that it was faster all around; windows come up faster and things in general seem snappier."
— §5.5 Subjective Evaluation

### A6. Endo, Wang, Chen, Seltzer — "Using Latency to Evaluate Interactive System Performance" (1996)

- Citation as printed: Yasuhiro Endo, Zheng Wang, J. Bradley Chen, and Margo Seltzer, Harvard University. "Using Latency to Evaluate Interactive System Performance". Proceedings of the USENIX 2nd Symposium on Operating Systems Design and Implementation (OSDI '96), Seattle, Washington, October 28-31, 1996.
- Source key: `endo-1996-latency` (plain text). Read: abstract, part of §1, most of §2, part of §3.1, part of §5.4, §6, §7, captions of Figures 2 and 3. Not read: §4, most of §5.

This paper is about measurement, not scheduling; it defines the time the user is waiting and says how far that can be detected.

**The user is waiting / is not.**

> "Think time is the time during which the user is neither making requests of the system nor waiting for the system to do something. Wait time is the time during which the system is responding to a request for which the user is waiting. Not all wait time is equivalent with respect to the user; wait time intervals shorter than a user's perception are irrelevant."
— §2 Methodology

> "Second, in the case of background processing, the user may not be waiting even though the CPU is busy."
— §2.3 Idle Loop Instrumentation

**Observable facts.** Processor busy or idle, input-event message queue empty or not, synchronous input/output outstanding or not; asynchronous input/output assumed to be background.

> "When the user generates key strokes and mouse clicks, they are queued in a message queue to await processing. Therefore, when there are events queued, we can assume that the user is waiting. By combining CPU status (busy or idle), message queue status (empty or non-empty), and status for outstanding synchronous I/O (busy or idle), we can speculate during which time intervals the user is waiting."
— §2.3

> "We assume that asynchronous I/O is always background activity (and is not shown) and that synchronous I/O causes long-latency events for which users wait."
— caption of Figure 2 (System State Transition Diagram)

**How the evaluation labelled.** By an assumption stated by the authors, with its limit stated:

> "The diagram omits asynchronous I/O, which we assume is background activity, and assumes that users always wait for the completion of an event. In reality, we can never precisely distinguish think time from wait time, because we cannot know what the user is doing and whether the user is actually waiting for an event to complete or is thinking while an event is being processed."
— §2.3

> "Even in the presence of rich APIs, the task of distinguishing between wait time and think time is not always possible. There is no automatic way to detect exactly what a user is doing. Without user input, we can never tell whether a user is genuinely waiting while the system paints a complicated graphic on the screen or is busy thinking."
— §6 Discussion

> "For example, users probably expect keystroke event latency to be imperceptible while they may expect that a print command will impose some delay."
— §3.1 Evaluating Response Time

> "Distinguishing background activity from foreground activity in Word is challenging."
— §5.4 Microsoft Word

### A7. Flautner, Mudge — "Vertigo: Automatic Performance-Setting for Linux" (2002)

- Citation as printed: Krisztián Flautner (ARM Limited), Trevor Mudge. "Vertigo: Automatic Performance-Setting for Linux". Proceedings of the 5th Symposium on Operating Systems Design and Implementation, Boston, Massachusetts, USA, December 9–11, 2002. USENIX Association.
- Source key: `flautner-2002-vertigo`. Read: §2.3 Interactive applications and one paragraph of §4.2 only. The rest was not read. The paper says its technique rests on earlier descriptions in its references [4] and [5], which were not read.

**Matters now.** "Interactive episodes": the execution triggered by a user interface event, in every task it reaches, until those tasks stop running.

> "Our strategy for ensuring good interactive performance relies on finding the periods of execution that directly impact the user experience and ensuring that these episodes complete without undue delay."
— §2.3 Interactive applications, PDF p. 6

**Observable facts.**

> "The beginning of an interactive episode is initiated by the user and is signified by a GUI event, such as pressing a mouse button or a key on the keyboard."
— §2.3, PDF p. 6

> "When the episode starts, both the GUI controller and the task that is the receiver of the message are marked as being in an interactive episode. If tasks of an interactive episode communicate with unmarked tasks, then the as yet unmarked tasks are also marked. During this process, Vertigo keeps track of how many of the marked tasks have been preempted. The end of the episode is reached when that number is zero."
— §2.3, PDF p. 6

> "The perception threshold describes a cut-off point, under which events appear to happen instantaneously for the user."
— §2.3, PDF p. 6

> "While the exact value of the perception threshold is dependent on the user and the type of task being accomplished, a value of 50ms is commonly used [2][4][14]."
— §2.3, PDF p. 6

**How the evaluation labelled.** By the same rule: the detector that drives the policy also selects the periods that are measured.

> "As part of the interactive performance-setting algorithm in Vertigo, it includes a technique for finding durations of execution that have a direct impact on the user. This technique gives valid readings regardless of which algorithm is in control and is used to focus our measurements."
— §4.2 Interactive workloads, PDF p. 11

### A8. Roberson — "ULE: A Modern Scheduler For FreeBSD" (2003)

- Citation as printed: Jeff Roberson, The FreeBSD Project. "ULE: A Modern Scheduler For FreeBSD". Proceedings of BSDCon '03, San Mateo, CA, USA, September 8–12, 2003. USENIX Association.
- Source key: `roberson-2003-ule`. Read: §1, §2, §3 up to §3.2. Not read: the rest, including the evaluation.

**Matters now / observable facts.** A thread is "interactive" by the ratio of voluntary sleep time to run time, against a threshold:

> "In ULE the interactivity of a thread is determined using its voluntary sleep time and run time. Interactive threads typically have high sleep times as they wait for user input. These sleeps are followed by short bursts of CPU activity as they process the user's request."
— §3.2 Interactivity Scoring, PDF p. 4

**Can wait (by the threshold's intent).**

> "If the threshold is set too low, expensive interactive applications such as graphical editors, web browsers, and office suites would not be marked as interactive. If it is set too high, compilers, scientific applications, periodic tasks etc. would be marked interactive."
— §3.2, PDF p. 5

**How the evaluation labelled.** Not read.

### A9. Gupta, Lin, Dinda — "Measuring and Understanding User Comfort With Resource Borrowing" (2004)

- Citation as printed on the fetched copy: Ashish Gupta, Bin Lin, Peter A. Dinda, Department of Computer Science, Northwestern University. "Measuring and Understanding User Comfort With Resource Borrowing". No venue is printed on the copy; it is served from the HPDC 2004 conference site (`hpdc.sci.utah.edu/2004/papers/39.pdf`).
- Source key: `gupta-2004-user-comfort`. Read: abstract, §1, §2.3, §2.4, start of §3.1, part of §3.3.1. Not read: §2.1–2.2, most of §3, §4 onward.

This is the one source found in which the ground truth comes from users directly. It does not classify tasks; it measures how much resource can be taken from the user's interactive work before the user objects.

**Matters now / can wait (as framed).**

> "external processes borrow resources that would otherwise be delivered to the interactive processes of end-users"
— Abstract, PDF p. 1

> "How does the level depend on the user's context (the foreground task)?"
— §1 Introduction, question 3, PDF p. 1

**How the ground truth was established.** Each participant, while doing a given foreground task, pressed a key when the machine became uncomfortable to use.

> "A high priority GUI thread watches for clicks or hot-key strokes. If this occurs, the exercisers are immediately stopped and their resources released. The testcase run is over when user expresses discomfort feedback or the exercise functions are exhausted without any feedback."
— §2.3 Testcase execution and system monitoring, PDF p. 4

> "Here, the user can only request discomfort, either by clicking on the tray icon or pressing a hot-key (F11)."
— §2.4 Client interface, PDF p. 4

> "The 33 users in our study consisted primarily of graduate students and undergraduates from the Northwestern engineering departments."
— §3.1 Perspective of the user, PDF p. 4

> "There is also some probability that a user will feel discomforted even when no resource borrowing (blank testcase) is occurring. We refer to this as the noise floor"
— §3.3.1, PDF p. 6

### A10. Nikseresht, Somayaji, Maheshwari — "Customer Appeasement Scheduling" (technical report, 2010)

- Citation as printed: Mohammad R Nikseresht, Anil Somayaji, Anil Maheshwari. "Customer Appeasement Scheduling". arXiv:1012.3452v1 [cs.OS] 15 Dec 2010. Footnote: Technical Report TR-10-18, School of Computer Science, Carleton University. No peer-reviewed venue is printed.
- Source key: `customer-appeasement-2010`. Read: abstract, part of §1, part of §5. Not read: §2–§4 (the model), §6–§8.

**Matters now.**

> "What is important is to run what the user wants at the current moment. A user can be a human, sitting in front of a desktop machine, or it can be another machine sending a request to a server through a network connection."
— §1.1, PDF p. 2

**Observable facts (in the implementation).**

> "Assume that each process receives the incoming requests through a non-zero socket read."
— §5, PDF p. 13

> "But, as we can't detect the exact time when it sends a response back to the customer, scheduler decays the elevated priority in time."
— §5, PDF p. 13

**How the evaluation labelled.** Not read beyond the abstract.

---

## Part B — Mobile systems

### B1. Balasubramanian, Balasubramanian, Venkataramani — "Energy Consumption in Mobile Phones: A Measurement Study and Implications for Network Applications" (TailEnder, 2009)

- Citation as printed: Niranjan Balasubramanian, Aruna Balasubramanian, Arun Venkataramani, Department of Computer Science, University of Massachusetts Amherst. "Energy Consumption in Mobile Phones: A Measurement Study and Implications for Network Applications". IMC'09, November 4–6, 2009, Chicago, Illinois, USA. Copyright 2009 ACM 978-1-60558-770-7/09/11.
- Source key: `balasubramanian-2009-tailender` (a university course-page copy; the authors' own copies could not be fetched). Read: abstract, start of §1, §4 opening and §4.1, parts of §5.2, part of §6. Not read: §2, §3, §4.2, most of §5, appendix.

**Can wait.** Named by application kind, with a deadline supplied from outside:

> "Many of these applications can be classified under two categories: 1) applications that can tolerate delays, and 2) applications that can benefit from prefetching. E-mail, news-feeds and software updates can be classified as applications that can tolerate a small user-specified delay. For example, a user may be willing to wait for a short time before e-mail and news-feeds are received, if it results in substantial energy savings."
— §4 (TailEnder protocol), PDF p. 7

**Observable facts.** None inferred; each request carries a declared deadline.

> "Consider n equal-sized requests, where each request ri has an arrival time ai and a deadline di by which it needs to begin transmission."
— §4.1, PDF p. 8

> "Applications only need to provide a delay-tolerance limit for each item sent. Today, commodity phones such as the iPhone already request the user to specify a delay-tolerance limit for certain applications in order to improve battery life."
— §6 Limitations and Future Work, PDF p. 12

**How the evaluation labelled.** By the authors: the deadline is a number they set for the experiment.

> "We set the deadline for sending the news feeds update to 10 minutes; i.e., a newsfeed content needs to be sent to the user with a maximum delay of 10 minutes since the content was updated."
— §5.2, PDF p. 10

> "for incoming and outgoing emails for a set deadline of 10 minutes."
— §5.2, PDF p. 10

### B2. Ravindranath et al. — "AppInsight: Mobile App Performance Monitoring in the Wild" (2012)

- Citation as printed: Lenin Ravindranath, Jitendra Padhye, Sharad Agarwal, Ratul Mahajan, Ian Obermiller, Shahin Shayandeh, Microsoft Research. "AppInsight: Mobile App Performance Monitoring in the Wild". 10th USENIX Symposium on Operating Systems Design and Implementation (OSDI '12), USENIX Association.
- Source key: `ravindranath-2012-appinsight`. Read: the definitions in §3 Goals and one paragraph of §6 on periodic timers. The rest was not read.

**What the user waits on.**

> "User transaction: A user transaction begins with a user manipulation of the UI, and ends with completion of all synchronous and asynchronous tasks (threads) in the app that were triggered by the manipulation."
— §3 Goals, PDF p. 3

> "Critical path: The critical path is the bottleneck path in a user transaction, such that changing the length of any part of the critical path will change the user-perceived latency. Informally, the critical path starts with a user manipulation event, and ends with a UI update event."
— §3, PDF p. 3

**What the user does not wait on.**

> "A user transaction need not always end with a UI update. For example, a background task may continue processing past the UI update, without impacting user-perceived latency."
— §3, PDF p. 3

> "We detect this pattern, and then assume each timer firing to be the start of a separate transaction. We call these transactions timer transactions, to distinguish them from user transactions."
— §6 Analysis Methodology (paragraph "Periodic timers"), PDF p. 8

**Observable facts.** The user-interface manipulation event that starts the work, the causal chain of threads it triggers, and the user-interface update that ends the critical path. **Labelling:** by this rule, applied automatically to traces.

### B3. Ravindranath, Agarwal, Padhye, Riederer — "Procrastinator: Pacing Mobile Apps' Usage of the Network" (2014)

- Citation as printed: Lenin Ravindranath (M.I.T.), Sharad Agarwal (Microsoft Research), Jitendra Padhye (Microsoft Research), Chris Riederer. "Procrastinator: Pacing Mobile Apps' Usage of the Network". MobiSys'14, June 16–19, 2014, Bretton Woods, New Hampshire, USA. Copyright 2014 ACM 978-1-4503-2793-0/14/06.
- Source key: `ravindranath-2014-procrastinator`. Read: part of §1, parts of §3.2, §4.1, §4.2, caption of Table 5, one paragraph of §6. Not read: §2, §3.1, §4.3, most of §5, §7.

**Matters now / can wait.** A network transfer matters now if the user-interface element it feeds is visible; otherwise it is a prefetch and is delayed.

> "Our system automatically identifies for each network transfer which part of the app UI it affects. For those parts of the UI that are not visible, it delays network transfers until they become visible."
— §1 Introduction, PDF p. 2

> "Apps tend to intermingle urgent network requests with non-urgent prefetches. Procrastinator automatically identifies which network requests are prefetches."
— §6 Deployment Implications, PDF p. 12

**Observable facts.**

> "Otherwise, only transfers that affect currently visible UI will go through."
— §3.2, PDF p. 6

> "We use the size of the UI element, position in the UI tree, the size of the UI page, the resolution of the screen, and current view coordinates to check if it is visible to the user."
— §3.2, PDF p. 6

**How the evaluation labelled.** By the authors, by hand, object by object, against what was shown on the screen; undecidable objects were counted as needed.

> "We manually inspected the Fiddler traces and compared the content that was fetched to what was displayed on the screen. Apart from verifying what appeared on the screen, we also carefully looked through the app's binary code to determine whether the object was needed to render the page that the user saw. We then classified each web object that was fetched by the original app into one of three buckets. A web object is considered "necessary" if the contents were used to show something to the user on the main screen of the app or any of the subsequent screens when performing the action listed in Table 2."
— §4.1, PDF p. 6

> "typically when we cannot decipher the web object and the relevant MSIL code, we conservatively assume them to be "necessary"."
— §4.1, PDF p. 7

> "We manually classify the left 17 items as "necessary" objects, and the right 14 items as "prefetched" objects."
— caption of Table 5, PDF p. 9

For the user trial the label is by measurement of what was eventually displayed, from a log of each session:

> "we deployed the procrastinated versions of these 6 apps to 9 colleagues for 2 months"
— §4.2 User trial, PDF p. 7

> "We calculate how many bytes Procrastinator did not fetch, and the app did not display to the user - these are "skipped" bytes, and represent our savings."
— §4.2, PDF p. 7

### B4. Martins, Cappos, Fonseca — "Selectively Taming Background Android Apps to Improve Battery Lifetime" (Tamer, 2015)

- Citation as printed on the fetched copy: Marcelo Martins (Brown University), Justin Cappos (New York University), Rodrigo Fonseca. "Selectively Taming Background Android Apps to Improve Battery Lifetime". No venue is printed on this camera-ready copy; a search result gave the USENIX Annual Technical Conference 2015, pages 563–575, which was not verified against a USENIX page.
- Source key: `martins-2015-tamer`. Read: abstract, part of §1, §3.2, §4.1, parts of §5.1 and §5.3, part of §7.1. Not read: §2, §3.1, §4.2, most of §5, §6.

**Can wait.** "Background" is Android's own category (work done when the app is not on screen, through services, broadcast receivers, alarms, wakelocks); which of it may be slowed is left to a policy written per event.

> "They can range from useful but sometimes overly aggressive tasks, such as polling for messages or updates from sensors and online services, to outright bugs that cause resources to be held unnecessarily."
— Abstract, PDF p. 1

> "To conserve energy, apps are frozen and stop working once sent to the background, either due to the opening of another application or a screen timeout."
— §3.2, PDF p. 4

> "Services are application components that run asynchronously on background threads or processes and do not directly interact with the user."
— §3.2, PDF p. 4

**Observable facts.** The event type and identifier, the app, whether the app is in the foreground, and the event's frequency.

> "We establish a policy mechanism that lets users define how often the running system should permit a given background event to proceed."
— §4.1 Design, PDF p. 4

> "This contract specifies the event type as well as its identifier; an optional list of affected apps, in case we want to restrict such enforcement to a subset of event dispatchers or receivers; whether the policy enforcement also takes place when the event owner (app) is in the foreground; and the rate at which they are allowed to execute."
— §4.1, PDF p. 4

**How the evaluation labelled.** By the authors, by judgement, per event:

> "We use event frequency as an heuristic to guide policy configuration."
— §5.1, PDF p. 6

> "Deciding on an appropriate rate is a subjective matter. Our setup tries to reach a balance between informing subordinate apps of location updates and adding extra hours of battery life."
— §5.1, PDF p. 6

> "Our experience defining policies arose from intuition, reading source code (when available) and, in some cases, multiple attempts."
— §7.1, PDF p. 10

> "Blocking alarm events recklessly could, for instance, totally defeat the purpose of a calendar app."
— §7.1, PDF p. 10

### B5. Chen, Jindal, Ding, Hu, Gupta, Vannithamby — "Smartphone Background Activities in the Wild: Origin, Energy Drain, and Optimization" (HUSH, 2015)

- Citation as printed: Xiaomeng Chen, Abhilash Jindal, Ning Ding, Y. Charlie Hu, Maruti Gupta, Rath Vannithamby (Purdue University; Mobile Enerlytics; Intel Corporation). "Smartphone Background Activities in the Wild: Origin, Energy Drain, and Optimization". MobiCom'15, September 07–11, 2015, Paris, France.
- Source key: `chen-2015-hush`. Read: parts of §1, part of §5, §6.1, parts of §6.2–§6.4, the limitations paragraph of §7. Not read: §2–§4, most of §7.
- Note on the lead: a search for "Tamer" first returned this paper; the two are different papers (B4 and B5).

**Matters / can wait.** A background activity during a screen-off interval is useful only if the user then uses that app in the next screen-on interval; otherwise it can be suppressed.

> "Our exploration is motivated by two hypotheses: (1) background activities of apps are meant to improve user app experience but they are only useful if the user interacts with those apps in foreground sometime during the next screen-on interval; (2) the usefulness of background activities of an app is likely to be user-dependent and thus their occurrences should be personalized."
— §1 Introduction, PDF p. 2

**Observable facts.** Screen on or off; whether the app ran in the background during the screen-off interval; whether the app ran in the foreground in the following screen-on interval.

> "Formally, for a given app k, let Bk denote a given sequence of all screen-off intervals in time order during which app k was active. For each interval b in Bk, we define binary function Xk(b) = 1, if app k ran in foreground during the screen-on interval following b, and Xk(b) = 0, otherwise."
— §6.1, PDF p. 6 (the metric, Background-Foreground Correlation, is the mean of Xk over Bk)

Cases the paper says its rule misses:

> "The BFC metric does not capture well the usefulness of the class of apps that primarily run in the background, such as file-syncing apps or health monitoring apps."
— §6.1, PDF p. 6

> "In this case, the BFC metric will be low yet the background upload activities are considered useful to the user. For such apps, HUSH provides a feature that allows users to whitelist them to bypass the suppressing procedure."
— §6.1, PDF p. 6

> "(3) to support non-touch based user interactions such as in audio apps Pandora and Spotify which periodically download files to play songs, or apps used for location tracking or navigation which allow a user to listen to directions without screen interactions."
— §1, PDF p. 1 (one of the listed reasons apps wake in the background)

> "In contrast, the information fetched by Google Now in background, e.g., recommended news and weather forecast, seldom are time-sensitive or generate notifications, and rarely prompt the user to use the app."
— §6 (online algorithm), PDF p. 8

**How the evaluation labelled.** By the rule itself, applied to usage traces (a suppressed activity counts as a misprediction when the next screen-on interval had foreground use of the app), scored as "staleness"; no user was asked.

> "To quantify such mispredictions, we define the staleness for each app foreground activity as the elapsed time since the last background activity, or the last foreground activity of the app, whichever is closer in time."
— §6, PDF p. 9

> "A related limitation is that we have not performed any human subject study, i.e., to measure whether running HUSH on a user's phone affects the user experience."
— §7, PDF p. 12

### B6. Hahn, Lee, Yee, Ryu, Kim — "FastTrack: Foreground App-Aware I/O Management for Improving User Experience of Android Smartphones" (2018)

- Citation as printed: Sangwook Shane Hahn (Seoul National University), Sungjin Lee (DGIST), Inhyuk Yee (AIBrain Asia), Donguk Ryu (Samsung Electronics), Jihong Kim (Seoul National University). "FastTrack: Foreground App-Aware I/O Management for Improving User Experience of Android Smartphones". Proceedings of the 2018 USENIX Annual Technical Conference (USENIX ATC '18), July 11–13, 2018, Boston, MA, USA.
- Source key: `hahn-2018-fasttrack` (a university lab copy; the USENIX file returned 403). Read: part of §1, §2.2, §2.3, §4.1, part of §5.1. Not read: §3, §4.2–§4.5, most of §5, §6.

**Matters now.** The foreground app, defined as the app of the top activity:

> "In order to identify an FG app among all the apps available in the system, the app status detector inquires of the Android activity manager holding all of the activities initiated by a user."
— §4.1 App Status Detector, PDF p. 8

> "Since the top activity on the stack points to the current interactive app with a user (i.e., an FG app), the FG app information in the system can be easily retrieved."
— §4.1, PDF p. 8

**Can wait.** Every other app; in the experiments, an app update and a cloud backup:

> "Update downloads and installs multiple apps from the Android market (e.g., as in an auto app update), and Backup uploads a large number of files to cloud storage services (e.g., as in Dropbox)."
— §2.2 Response Time Analysis, PDF p. 4

**How the evaluation labelled.** By the authors: three scenarios chosen as ones the user waits on, measured from the input to the display.

> "of three usage cases where prompt reaction to user inputs are important - when (i) a new app is launched by a user, (ii) one app is switched to another, and (iii) a launched app is loading required contents."
— §2.2, PDF p. 4

> "While the Camera app is recording a video for 10 minutes, we measure the time interval from when the home button is pressed to when the home screen is displayed for the next user interaction."
— §2.2, PDF p. 4

> "For example, if most BG I/Os occurred while a smartphone was not actively used by a user, their actual impact on user experience would be negligible, thus making our work useless."
— §2.3, PDF p. 5

### B7. Liang et al. — "Acclaim: Adaptive Memory Reclaim to Improve User Experience in Android Systems" (2020)

- Citation as printed on the fetched copy: Yu Liang, Jinheng Li, Rachata Ausavarungnirun, Riwei Pan, Liang Shi, Tei-Wei Kuo, Chun Jason Xue. "Acclaim: Adaptive Memory Reclaim to Improve User Experience in Android Systems". No venue was found printed in the parts read of this author copy; a search result gave USENIX ATC 2020, pages 897–910 (not verified against a USENIX page).
- Source key: `liang-2020-acclaim`. Read: Observation 3 in §4 and §5.1.1–§5.1.2 only. The rest was not read.

**Matters now.**

> "For mobile devices or other highly-interactive systems, foreground applications have significant impact on user experience."
— §4, Observation 3, PDF p. 6

**Observable facts.** The one foreground application, notified at each switch; everything else is background, with exceptions listed by hand.

> "There is only one foreground application at a moment but there could be several background applications. This list of all background applications can be obtained by subtracting the foreground application from an application list."
— §5.1.1, PDF p. 7

> "To identify the current foreground application. FAE notifies the UID of the foreground application to the kernel when users switch applications."
— §5.1.1, PDF p. 7

> "To accommodate a small number of applications that keep serving the users in the background, e.g. music or video players, Acclaim can treat them as exceptions without degrading their priorities by excluding them in the application list."
— §5.1.1, PDF p. 7

> "Second, we found that background applications are still active even after they are in the background for thirty minutes."
— §4, Observation 3, PDF p. 6

**How the evaluation labelled.** Not read.

### B8. Feng, Zhu — "PES: Proactive Event Scheduling for Responsive and Energy-Efficient Mobile Web Computing" (2019)

- Citation as printed: Yu Feng and Yuhao Zhu. 2019. "PES: Proactive Event Scheduling for Responsive and Energy-Efficient Mobile Web Computing". ISCA '19, June 22–26, 2019, Phoenix, AZ, USA. Fetched as arXiv:1911.07787v1.
- Source key: `feng-2019-pes`. Read: abstract and one paragraph of §3 only.

A deadline per kind of user interaction, taken from its reference [74] (not read):

> "We focus on the three fundamental user interactions: load, tap, and move, and use 3 s, 300 ms, and 33 ms as the QoS target for their corresponding events, respectively [74]."
— §3, PDF p. 3

---

## Part C — Machine-learning and language-model driven work

### C1. Goodarzy, Nazari, Han, Keller, Rozner — "SmartOS: Towards Automated Learning and User-Adaptive Resource Allocation in Operating Systems" (2021)

- Citation as printed: Sepideh Goodarzy, Maziyar Nazari, Richard Han, Eric Keller, and Eric Rozner. 2021. "SmartOS: Towards Automated Learning and User-Adaptive Resource Allocation in Operating Systems". In ACM SIGOPS Asia-Pacific Workshop on Systems (APSys '21), August 24–25, 2021, Hong Kong, China. ACM, 8 pages. https://doi.org/10.1145/3476886.3477519
- Source key: `goodarzy-2021-smartos`. Read: abstract, part of §1, part of §2, §3, parts of §4, §5. Not read: part of §4.3–4.5 detail, §6.

This is the one learning-based paper found that needed a signal of what the user finds important.

**Matters now.**

> "The goal of this paper is to explore a learning-based approach to resource management in modern operating systems in which the OS automatically learns what tasks the user deems to be most important at that time and seamlessly adjusts allocation of CPU, memory, I/O, and network bandwidth to prioritize user preferences on demand."
— Abstract, PDF p. 1

**Observable facts given to the learner.**

> "We limited the environment state to the applications' resource usage profiles, whether the applications are foreground or background, and whether the application is a video/audio application."
— §3 Prototype, PDF p. 3

> "As noted in the Acclaim work, whether a process is in the foreground or background state is a key indicator of what the user views as being important at that moment, though as we shall see statically prioritizing the foreground is not the whole story."
— §3, PDF p. 3

> "An example for this scenario would be when a user is working inside a document editing application, but is also monitoring a stock widget on their laptop screen, or listening to music. The stock widget or music is not a foreground application, but its performance is important to the user."
— §4.2, PDF p. 5

**How the evaluation labelled.** By the authors' script, not by users: the "user feedback" is synthetic, and importance is assigned per scenario by the authors (in one experiment, at random). A user study is named as future work.

> "As for the reward, to test the space of a wide variety of user behavior, we created a script that generates user feedback synthetically."
— §3, PDF p. 4

> "The script only gives +1 as a reward for the best action, and 0 otherwise. The best action is the resource allocation policy that results in highest performance in the applications that are important to the user in a given scenario."
— §3, PDF p. 4

> "These important applications are also stored in a hash map defined by asking the user in the beginning."
— §4 Evaluation, PDF p. 4 (said of the "Multi-dimensions" static baseline)

> "We next constructed an experiment with random assignments of the importance of various applications and their resource needs."
— §4.4, PDF p. 6

> "We plan to conduct a user study to show how it will impact the user experience interacting with the OS and applications. Besides, we are planning to collect implicit feedback like pressing keyboard keys abnormally from real users in the human study"
— §5 Discussion & Future Work, PDF p. 7

### C2. Recent scheduler work using learned or language-model components — scanned, found not to label user importance

These three were fetched and searched by keyword (label, ground truth, user, interactive, foreground, priority); only the passages quoted were read.

- Xinbo Wang, Shian Jia, Ziyang Huang, Jing Cao, Mingli Song. "Beyond the Monolithic Scheduler: Lightweight Adaptive Policy Switcher for Process Scheduling Optimization". arXiv:2511.11628v2 [cs.DC] 22 Oct 2026; page header "IEEE Transactions on Computer-Aided Design of Integrated Circuits and Systems". Source key `mos-2025-mixture-of-schedulers` (a search result gave this arXiv number the title "Mixture-of-Schedulers: An Adaptive Scheduling Agent as a Learned Router for Expert Policies"; the version fetched carries the title above). Its labels are of which scheduler scores best on a workload, by benchmark metrics, not of what matters to a user:
  > "accurate labeling requires a unified scoring strategy to compare multi-metric performance on edge devices"
  — §IV Offline Preparation, PDF p. 6
- Yusheng Zheng, Yanpeng Hu, Wei Zhang, Andi Quinn. "Towards Agentic OS: An LLM Agent Framework for Linux Schedulers". arXiv:2509.01245v4 [cs.AI] 30 Sep 2025 (marked "Preprint"). Source key `schedcp-2025`. A language-model agent infers an optimisation goal per workload; the evaluation is benchmark performance (kernel build, schbench, batch jobs); no labels of user importance appear in the parts read:
  > "a goal-inference stage that uncovers optimization goals and constraints from workloads, and a policy-synthesis stage that compiles them into eBPF scheduler policies."
  — Introduction, PDF p. 1
  > "Our evaluation shows sched-agent achieves up to 1.79x performance on kernel compilation, 2.11x P99 latency improvement and 1.60x throughput gain on schbench, 20% latency reduction for batch workloads, and 13x cost reduction."
  — Introduction, PDF p. 2
- Xinkui Zhao, Yifan Zhang, Ziying Li, Guanjie Cheng, Jianwei Yin, Zhiquan Liu, Lufei Zhang, Zuoning Chen. "Integrating Artificial Intelligence into Operating Systems: A Survey on Techniques, Applications, and Future Directions". arXiv:2407.14567v3 [cs.OS] 11 Nov 2025 (91 pages). Source key `survey-2024-ai-os`. Keyword search over the whole text for user importance, user preference, foreground and interactive tasks found one relevant sentence, pointing to C1:
  > "Similarly, Goodarzy et al. [72] introduced SmartOS, which leverages reinforcement learning to allocate CPU, memory, I/O, and network bandwidth based on user preferences."
  — §5.1.1 Applications (Process Scheduling), PDF p. 36

---

## Part D — Leads read and found not to define user importance

- **SWAP** — Haoqiang Zheng and Jason Nieh, Columbia University. "SWAP: A Scheduler With Automatic Process Dependency Detection". Proceedings of the First Symposium on Networked Systems Design and Implementation, San Francisco, CA, USA, March 29–31, 2004 (USENIX). Source key `zheng-2004-swap`. Read: abstract and start of §1 only. It takes priorities as given and tracks which process a high-priority process depends on:
  > "SWAP uses system call history to determine possible resource dependencies among processes in an automatic and fully transparent fashion."
  — Abstract, PDF p. 2
  > "given a set of processes with assigned priorities, run the process with the highest priority."
  — §1, PDF p. 2
  The later paper by the same authors (A3) says of it:
  > "SWAP assumes priorities are already known and has no idea how to identify interactive activities."
  — RSIO §2 Related Work, PDF p. 3
- **Drowsy** — Matthew Lentz, James Litton, Bobby Bhattacharjee, University of Maryland. "Drowsy Power Management". SOSP'15, October 4–7, 2015, Monterey, CA. Source key `lentz-2015-drowsy`. Read: keyword scan and the definition below only. It concerns which tasks and devices must be awake to handle a wakeup, by dependency, not which tasks matter to the user:
  > "We define wake set to be the set of all tasks and devices that are awake. A minimal wake set exists for each wakeup cycle, and is comprised of only the tasks and devices required to handle the actions performed within the cycle."
  — §3, PDF p. 3
- **SWAM** — Geunsik Lim, Donghyun Kang, MyungJoo Ham, Young Ik Eom. 2023. "SWAM: Revisiting Swap and OOMK for Improving Application Responsiveness on Mobile Devices". In The 29th Annual International Conference on Mobile Computing and Networking; fetched as arXiv:2306.08345v1. Source key `lim-2023-swam`. Read: keyword scan only. It uses foreground and background as given categories; the one characterisation found:
  > "the background applications, which run without any interaction with users, are allocated about 31% of the total memory space"
  — PDF p. 4

---

## Part E — Searches that found nothing, papers not obtained, and what was not read

**Searches that found no matching paper**

- Two web searches for language-model-driven operating-system scheduling or priority work that uses labels of user importance, user intent, or foreground/background on a personal device (one with the years 2025 and 2026). Results: the two preprints in C2, "Semantic Scheduling for LLM Inference" (arXiv 2506.12204; by the search-result summary, about ordering requests to a model server; not fetched), and "AgentOS" (arXiv 2603.08938; not fetched). No paper was found that builds or uses a labelled set of user-important versus deferrable processes for a language-model scheduler.
- One web search for supervised learning that classifies interactive versus background processes on a desktop from a labelled data set. No such paper was found. The results pointed to a 2011 master's dissertation in Portuguese (Vriesman, PUCPR; not fetched), a paper on Linux scheduler interactivity (fetch failed, see below) and the papers in Part A.
- No survey devoted to identifying user-important or interactive tasks was found. The one survey fetched (C2, third item) covers artificial intelligence in operating systems generally.

**Papers located but not obtained (not read)**

- Etsion, Tsafrir, Feitelson, "Human-Centered Scheduling of Interactive and Multimedia Applications on a Loaded Desktop", Technical Report 2003-3, Hebrew University (so cited in A1's reference [7]). The only copy found (a University of British Columbia wiki) returned HTTP 403; a guessed Hebrew University address returned 404.
- Flautner, Uhlig, Reinhardt, Mudge, "Thread-level parallelism and interactive performance of desktop applications" (ASPLOS 2000, as cited in A1's reference [8]). No open copy found; Flautner's doctoral dissertation was located but not fetched.
- Zhu, Halpern, Reddi, "Event-Based Scheduling for Energy-Efficient QoS (eQoS) in Mobile Web Applications" (HPCA 2015 per search result). One address tried returned an error page; not obtained.
- Li et al., "Ice: Collaborating Memory and Process Management for User Experience on Resource-limited Mobile Devices" (EuroSys 2023 per search result). No open copy found.
- A paper on interactivity in Linux schedulers at `pages.cs.wisc.edu/~ltorrey/papers/torrey_spe06.pdf` (address from a search result; returned 404). Authors, title and venue not confirmed.

**Fetched but not read**

- Yoav Etsion's M.Sc. thesis (78 pages), source key `etsion-msc-thesis`. Fetched; not opened.

**Fetch failures replaced by another copy**

- RSIO: core.ac.uk returned 403; the Columbia University copy was used.
- TailEnder: the University of Massachusetts copy did not connect and the Stony Brook copy returned 500; a University at Buffalo course copy was used.
- FastTrack: usenix.org returned 403; a POSTECH lab copy was used (its first page carries the USENIX ATC '18 notice).
- Acclaim: a guessed usenix.org address returned 404; an author copy was used.

**Cited inside the papers read, relevant by their description there, not read by me**

- Yan, Zhong, Jha, "Towards a Responsive, Yet Power-efficient, Operating System: A Holistic Approach" (RSIO reference [16]; RSIO cites it for input focus used to schedule other resources and for the weakness of sleep-based detection).
- Packard, "Efficiently Scheduling X Clients" (RSIO reference [12]); Russinovich and Solomon, Windows Internals (RSIO reference [13]); Solomon and Russinovich, Inside Windows 2000 (A1's reference [18], cited in A1's appendix for the longer quantum given to threads of the focus window); Nieh and Lam, SMART (RSIO reference [10]); Shneiderman 1984 and Nielsen 2000 (the sources of RSIO's 2-second and 100-millisecond figures).
- Vertigo's references [2], [4], [5], [14] (sources of its 50 ms perception threshold and of the interactive-episode technique); PES's reference [74] (source of its 3 s / 300 ms / 33 ms targets).

**Parts of fetched papers not read** are listed under each paper above. In particular the evaluation sections of ULE (A8), Acclaim (B7), Customer Appeasement (A10) and PES (B8) were not read, so nothing is reported on how those four labelled tasks.

---

## Part F — Index of observables (pointer only) and source manifest

Where each observable is used as the deciding fact, by section number above:

| Observable | Papers |
|---|---|
| User input event reaching a process (keyboard, mouse, touch) | A1, A2, A3, A6, A7, B2, B8 |
| Window or input focus / foreground app | A5, B6, B7, C1; A2 and A3 comment on its limits (quoted above) |
| Visible output to the screen | A1, A2 (pixel change, clipped to what is visible), B3 (element visible); A3 rejects display output |
| Audio output | A3 |
| Who launched it / inheritance from parent / controlling terminal group | A4 (specification inherited), A2 (fork inherits counts), A5 (foreground process group) |
| Communication between processes (dependency on a process already marked) | A2 (that section not read), A3, A7; A10 (socket reads) |
| Declared class or deadline (by administrator, developer, user or app) | A4, B1, B4 |
| Sleep versus run time | A8 |
| Screen on/off and later foreground use | B5 |
| Synchronous versus asynchronous input/output; pending input queue | A6 |
| A person's explicit signal | A9 (hot-key on discomfort); C1 proposes it, uses a script |

How each evaluation established its ground truth:

| Ground truth by | Papers |
|---|---|
| Authors' assignment by application class or scenario | A1, A2, A3, A5, B6, C1 (scripted) |
| Authors' hand-written declaration per application or event | A4, B4, B1 (deadline value) |
| Authors' manual inspection item by item | B3 |
| A rule applied to traces (the same rule the system uses) | A7, B5; B2 (its definition, applied to traces) |
| An assumption stated as unverifiable | A6 |
| Participants' own responses | A9 (33 users, key press); A5 (informal reports) |
| Not read | A8, A10, B7, B8 |

Source manifest (access date 2026-12-19 for all):

| Key | URL fetched | SHA-256 of fetched copy | Bytes | Local path |
|---|---|---|---|---|
| `etsion-2004-nossdav` | https://www.cs.huji.ac.il/~feit/papers/HuCpri04NOSSDAV.pdf | `a37055d775b8f99c0343280e8aba6177e29dacadb8e86fa53dd7879dd99349dd` | 137252 | `sources/os-lit/etsion-2004-nossdav/paper.pdf` |
| `etsion-2006-tomccap` | https://www.cs.huji.ac.il/~feit/papers/HuCsched06TOMCCAP.pdf | `26fa1bddf63ca37557e2f6f59a52b3f6a1dd08f1821d9745f3021db697562e01` | 358178 | `sources/os-lit/etsion-2006-tomccap/paper.pdf` |
| `zheng-2010-rsio-cu` | https://www.cs.columbia.edu/~nieh/pubs/sigmetrics2010_rsio.pdf | `f3bb7d73584d64da50900e5beefd5d8169921273b933d2c74168c10cfd80a39f` | 480907 | `sources/os-lit/zheng-2010-rsio-cu/paper.pdf` |
| `yang-2008-redline` | https://static.usenix.org/events/osdi08/tech/full_papers/yang/yang.pdf | `f1abb8705461d50ba2db2833d9a4fff61fa4a122c16b45ac00e4c8c077b47f0a` | 288835 | `sources/os-lit/yang-2008-redline/paper.pdf` |
| `zheng-2004-swap` | https://static.usenix.org/events/nsdi04/tech/full_papers/zheng/zheng.pdf | `235a631442ca66cde20d1b806b592cb11e22a5f4059d8395f9ce99d2ecaf1d4b` | 213478 | `sources/os-lit/zheng-2004-swap/paper.pdf` |
| `evans-1993-solaris-ia` | https://www.usenix.org/legacy/publications/library/proceedings/cinci93/full_papers/evans.txt | `a7e7434fa47fc8a4e07c3187ac33859d7442c09694260fb02610b6331683bd27` | 49740 | `sources/os-lit/evans-1993-solaris-ia/paper.txt` |
| `endo-1996-latency` | https://static.usenix.org/publications/library/proceedings/osdi96/full_papers/endo/endo.txt | `cfe8263de8adac0647ec24ac9726f705c2efce0a5e452e9e14137ad3bd3f6c35` | 62329 | `sources/os-lit/endo-1996-latency/paper.txt` |
| `flautner-2002-vertigo` | https://static.usenix.org/event/osdi02/tech/full_papers/flautner/flautner.pdf | `9bdf8c1c901b15ac04d831c51448e743e36bca3f002161e906bdc8bb1da3c61d` | 134793 | `sources/os-lit/flautner-2002-vertigo/paper.pdf` |
| `roberson-2003-ule` | https://www.usenix.org/legacy/event/bsdcon03/tech/full_papers/roberson/roberson.pdf | `ee19767acbe3bfaed83c4d7ce5d1d9f832a50b3109ca4e6b5740e82b22f063ed` | 77381 | `sources/os-lit/roberson-2003-ule/paper.pdf` |
| `gupta-2004-user-comfort` | https://hpdc.sci.utah.edu/2004/papers/39.pdf | `f420327feaf8e1d02a78cc10ee9490e679f5382660ca2688c4fefafa875af2d4` | 165405 | `sources/os-lit/gupta-2004-user-comfort/paper.pdf` |
| `customer-appeasement-2010` | https://arxiv.org/pdf/1012.3452 | `508ed1576f8ca1b083a344332af8cf056f4f1c0f372322facf9b5eff54f7c95b` | 518707 | `sources/os-lit/customer-appeasement-2010/paper.pdf` |
| `balasubramanian-2009-tailender` | https://www.cse.buffalo.edu/faculty/tkosar/cse710_spring17/papers/balasubramainan_2009.pdf | `24f18003eea3c77ace2279285026990e3b5fd55683be6c2b8cc3bf86344326a8` | 661675 | `sources/os-lit/balasubramanian-2009-tailender/paper.pdf` |
| `ravindranath-2012-appinsight` | https://www.usenix.org/system/files/conference/osdi12/osdi12-final-91.pdf | `b78d27f8951341fe38a584f3477c838b844e482d2847fd32ed767be1aa13b6f5` | 903029 | `sources/os-lit/ravindranath-2012-appinsight/paper.pdf` |
| `ravindranath-2014-procrastinator` | https://people.csail.mit.edu/lenin/papers/Procrastinator-Paper-MobiSys14.pdf | `7a9b100c0cfb9e7cc5287d8de4378fb82b63988f30bde5e5179b14fbec1877c0` | 899351 | `sources/os-lit/ravindranath-2014-procrastinator/paper.pdf` |
| `martins-2015-tamer` | https://ssl.engineering.nyu.edu/papers/martins-atc15-camera.pdf | `049263afa1b5f746479b33207a398ff6fbec921580c4e5dbfcdcad70736e8a4d` | 645031 | `sources/os-lit/martins-2015-tamer/paper.pdf` |
| `chen-2015-hush` | https://www.sigmobile.org/mobicom/2015/papers/p40-chenA.pdf | `957cc13d5844462d58372af68ae52973445aff923c3bae8f15a6ac60dc8c3089` | 1913650 | `sources/os-lit/chen-2015-hush/paper.pdf` |
| `lentz-2015-drowsy` | https://www.cs.umd.edu/projects/drowsy/drowsy_sosp2015.pdf | `e93ef480e661c3ff97dac6bb2ddacb6018f5720225bd96939f4be4752f677a78` | 505531 | `sources/os-lit/lentz-2015-drowsy/paper.pdf` |
| `hahn-2018-fasttrack` | https://www.caos.postech.ac.kr/_files/ugd/ceab3b_9e9d42f3e35a484da5a2d46d4683f0a3.pdf | `4eb361530f8397598dbe921feafe4fb4997e5c46e93e694c8e7e811885a5f84e` | 659836 | `sources/os-lit/hahn-2018-fasttrack/paper.pdf` |
| `feng-2019-pes` | https://arxiv.org/pdf/1911.07787 | `6ef387987922294b01890e32d6aa83efbdaf959b6d523ec6506b853fd411d57d` | 1088247 | `sources/os-lit/feng-2019-pes/paper.pdf` |
| `liang-2020-acclaim` | https://rausavar.github.io/pubs/liang_atc20.pdf | `3d3396a5a6cb74c2f436bac300af38f66e8e8cdf0cdd32063e064ccc3caee8b4` | 4701286 | `sources/os-lit/liang-2020-acclaim/paper.pdf` |
| `goodarzy-2021-smartos` | https://par.nsf.gov/servlets/purl/10326926 | `185e8857be6db595a28376c53a8200dc511d357d334d9a6ec03c2ffd0c57fa05` | 874379 | `sources/os-lit/goodarzy-2021-smartos/paper.pdf` |
| `lim-2023-swam` | https://arxiv.org/pdf/2306.08345 | `c6b8a416dac5733db913b32321f841d1fa47b45d33bfa3c08206785b186fac6f` | 1216559 | `sources/os-lit/lim-2023-swam/paper.pdf` |
| `survey-2024-ai-os` | https://arxiv.org/pdf/2407.14567 | `7514aa4524e406f95594ba83d9bb58840717300e80aa6a319635554006a1ab79` | 1375241 | `sources/os-lit/survey-2024-ai-os/paper.pdf` |
| `schedcp-2025` | https://arxiv.org/pdf/2509.01245 | `cce49d3c0ff5466cafc3b921373f6d43df2adcb97e38b40c9d45e3b21206e97c` | 430348 | `sources/os-lit/schedcp-2025/paper.pdf` |
| `mos-2025-mixture-of-schedulers` | https://arxiv.org/pdf/2511.11628 | `1b19268be5cf73f2f121b25ecc4667f851ae74804bb883b9f50272fa7bea8a72` | 1658555 | `sources/os-lit/mos-2025-mixture-of-schedulers/paper.pdf` |
| `etsion-msc-thesis` | https://www.cse.huji.ac.il/labs/parallel/stud/Etsion-MSc.pdf | `1ef1adae50ae34b084e1fc70b6868f387fb3289c6456a55c9bae4ef546ccb34d` | 1285217 | `sources/os-lit/etsion-msc-thesis/paper.pdf` |
