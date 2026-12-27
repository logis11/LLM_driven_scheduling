# Rates of four heavy operations in real use

Search of 2026-12-27 for task 14.9 (the eleven shapes). Operations: a web page load in a browser, an e-mail send from a mail client, an image filter in an image editor, a preview render in a video editor. Statistic sought: operations per hour while the application is in active use.

Conventions. "Prior record" is the task 9.10 search of 2026-10-01 (`_dev/research/jioh/task-9.10-scenarios-timelines/search/`); its S1-NN and S3-NN numbers name source folders under `../../task-9.10-scenarios-timelines/sources/`. **[own]** marks this reader's arithmetic; everything else is the source's own figure. Kinds: *real use*, *lab*, *recorded job* (a professional working a set brief while being recorded), *benchmark design*, *industry statistic*. "Active hour" is not one thing across sources; each entry says which denominator it has. The new source files were read from a session scratch folder and are not kept in the repository; URL and SHA-256 are given for re-fetching.

## Search log

All rows 2026-12-27.

| query or URL | outcome |
|---|---|
| grep "T10" over the prior record; its entries S1-03, S1-04, S1-33, S1-34, S1-39 to S1-43, S3-01, S3-40, S3-44, S3-46, S2-29 | re-read; the PDFs of S1-03, S1-04, S1-33, S1-34, S1-41, S1-43 searched again for rates |
| SWELL-KW raw logs on disk (S3-01) | re-counted per hour of browser and Outlook focus |
| WebSearch: ingimp usage logs, filter, unsharp mask | no per-filter count; the project's pages located |
| Internet Archive index of ingimp.org; StatsJam pages "Command Counts in Sessions", "Describing Sessions", "Defining Idle Time"; `/stats/command_stats`, `/logs/` | pages open, query results were loaded by script and are not archived; no log archive found |
| hci.uwaterloo.ca/faculty/mterry/publications/ingimp_chi08.pdf (Archive, 2011-07-17) | opened (Terry et al., CHI 2008); describes the instrument, no usage rates |
| Lafreniere PhD thesis, uwspace 10012/8488 (Archive) | opened; chapter 3 repeats the ingimp analysis, no filter count |
| WebSearch: Photoshop command logs, filter frequency, Adobe Research | Liu et al., CHI 2020, with supplement; opened |
| cs.ubc.ca/labs/imager/tr/2020/logseg supplemental zip | opened; the session figures carry no command names |
| WebSearch: Photoshop/Lightroom/Pixlr/Photopea usage data; expert editing trajectories | no filter rate; led to the Contra Labs datasets |
| Hugging Face, contralabs: photoshop, premiere, descript, Canva trajectory datasets | parquet files downloaded and counted |
| WebSearch: video-editing session logs, NLE telemetry, professional editors (four phrasings) | no study reporting render events; Tran et al. 2026 (arXiv 2610.40653) opened; Laurier et al. 2008 (qualitative) seen in results, not opened |
| WebSearch: how often editors render previews, survey or telemetry | nothing; a Movavi press item on creativecow.net opened |
| docs.kdenlive.org timeline preview page and sequence menu page; KDE/kdenlive master source | opened |
| WebSearch: e-mails sent per day/hour, client logging (three phrasings) | Karagiannis & Vojnovic 2009 and Elsweiler et al. 2011 opened; Alrashed et al. (lifetime of e-mail) and the deferral study (arXiv 1901.04375) searched, no send rate |
| Dabbish & Kraut 2006 | not opened; unverified, no figure taken |
| WebSearch: page loads per hour, client-side logging | nothing with an hourly rate; the BAK12 workshop paper (15 users) searched, no hourly rate |
| Crichton, Christin & Cranor, "How Do Home Computer Users Browse the Web?" (TWEB 2022, 257 participants) | **not opened**: dl.acm.org 403, author copy unreachable; unverified, no figure taken. The best unread lead for page loads |
| PCMark 10 guide, SYSmark 30 whitepaper, Procyon pages (copies in `../../2026-09-13-verification/sources/`) | read for cadence |

## 1. Web page load

### 1a. SWELL-KW, re-counted per hour of browser focus — lab

- **Source.** `swell-icmi14` in `docs/references.md`; raw uLog files, S3-01. 25 students and interns, Windows 7, Internet Explorer, Sept–Nov 2012, prescribed report and presentation writing.
- **The denominator of the figure in use.** The recorded 66.7–85.7 an hour is per hour of the whole working block. Internet Explorer had focus for 15.48 of the 44.30 working hours (34.9 %) **[own]**. It is therefore not a rate during active browser use.
- **Per hour of browser focus [own].** `Browser URL changed` events inside the working windows, divided by the time Internet Explorer had focus (the prior record's filtered focus episodes, `out/app_focus_sequence.csv`):

| condition | events | IE focus, h | pooled per focus hour | per-session median (IQR) |
|---|---|---|---|---|
| neutral | 1,375 | 6.47 | 212.5 | 199.9 (136.5–259.7) |
| time pressure | 834 | 3.69 | 226.0 | 212.8 (144.9–307.3) |
| interruptions | 1,574 | 5.32 | 296.1 | 251.3 (207.5–355.9) |
| all | 3,783 | 15.48 | 244.4 | 231.8 (147.5–318.5) |

- **Stricter count [own].** Not every URL change is a page load. Dropping events outside IE focus, `about:` pages, changes only after `#`, and URLs replaced within 1 s leaves 2,690 events: **173.8 per focus hour pooled**, per-session median 163.2 (IQR 112.8–216.1; 73 sessions with at least 60 s of focus); by condition 149.9 / 158.2 / 213.7. The same count per working hour is 60.7.
- **Limits.** Lab, one task type heavy in search (986 of the 3,783 events are www.google.nl). Focus time includes only time in the browser window, so short look-ups in a burst give a high rate. The event does not say whether the network or the cache served the page.

### 1b. Kumar & Tomkins 2010, Yahoo! toolbar — real use

- **Citation.** R. Kumar, A. Tomkins, "A Characterization of Online Browsing Behavior", WWW 2010, pp. 561–570. S1-41, https://archives.iw3c2.org/www2010/proceedings/www/p561.pdf. Random sample of consenting toolbar users, more than 50 million pageviews, 18–24 March 2009; browser and OS not named.
- **Passages** (§4.1, p. 563):
  > "A sequence of pageviews for a particular user is broken into subsequences called sessions between any two consecutive pageviews whose timestamps are more than thirty minutes apart."

  > "The median length is 17 pageviews taking 16 minutes of time."

  > "The median pageview has a gap of only 12 seconds, and fewer than 10% of pageviews have a gap that stretches to more than 90 seconds."
- **Derived [own].** 17 ÷ 16 min × 60 = **64 pageviews per hour of browsing session**. Check from Table 1's per-user medians: 113 ÷ 1.6 h = 71; its 90th percentiles: 1,097 ÷ 15 h = 73. Each divides two separately taken percentiles, so it approximates a rate and is not one.
- **Limits.** Session time counts gaps of up to 30 minutes, during which the user may be elsewhere: the rate is a lower figure than one per focus hour. The median gap of 12 s is not the inverse of the rate, since the gaps are heavy-tailed. 2009.

### 1c. Others, and whether a rate can be derived

- **Weinreich et al. 2008** (S1-33; 25 users, winter 2004/05, real use). "25% of all documents were displayed for less than 4 seconds, and 52% of all visits were shorter than 10 seconds (median: 9.4s). However, nearly 10% of the page visits were longer than two minutes." (§4.4). Table III: visits per active day, mean 89.8 (SD 63.4, range 24.9–283.6), where an active day is one with at least one event. **No hourly rate can be derived**: no browsing hours and no mean stay time are stated, and 3,600 ÷ 9.4 would treat a median as a mean. The stay-time distribution is usable as an interval distribution, with the authors' warning that attention times "were definitely shorter than the stay times we recorded".
- **von der Weth & Hauswirth 2014** (S1-34, DOBBS). Page loads and session length per user appear only as medians in Fig. 4, lengths on a log axis. No rate derivable.
- **Lut et al. 2021** (S1-42; 31 students, Chrome extension). Browsing time per day is stated, URL changes are not separated from clicks and typing. No rate derivable.
- **Firefox GLAM** (S3-40). URIs and active ticks per ping are separate distributions. No rate derivable.
- **Mozilla data blog, 2022-10-27** (industry statistic), https://blog.mozilla.org/data/2022/10/27/this-week-in-glean-page-load-data-three-ways-or-how-expensive-are-events/: "Each Firefox Desktop user, over the course of a month, loads on average 1190 pages". The author notes uncleaned outliers. Per month, no active time.

**Reading.** Two denominators give two levels: about 64 an hour of browsing session (real use, gaps to 30 min included) and about 174 an hour of browser focus (lab). For a window in which the browser holds focus throughout, the second denominator is the matching one.

## 2. E-mail send

### 2a. Karagiannis & Vojnovic 2009 — real use, per day

- **Citation.** T. Karagiannis, M. Vojnovic, "Behavioral Profiles for Advanced Email Features", WWW 2009, pp. 711–720. Read from the Internet Archive's copy of http://www2009.eprints.org/72/1/p711.pdf, SHA-256 `fccddcc07cef51a87c004a2914d6cc2c7af918d3ae572226ea97538c9d1c53d2`.
- **Population and method.** Microsoft Exchange server logs, all employees of one multinational (over 100,000), three months, 315 million e-mails; the client is not observed.
- **Passages** (§2.2, p. 712 and the page after):
  > "We find that the median number of emails sent per user per day is approximately 8 with 10% and 90% quantiles of 0.5 and 24 emails per day respectively."

  > "The mean numbers of received and sent emails per day per user are 107 and 11 respectively."
- **Per hour.** The paper gives no time in the mail client. Dividing by another study's: Mark et al. 2016 (S1-04; 40 information workers, about 12 workdays, Windows, window logging; p. 7 of the PDF): "Our 40 participants averaged almost one and a half hours per day of time on email and checked their email on average 77 times per day." **[own]** 8 ÷ 1.5 h = **5.3**, 11 ÷ 1.5 h = **7.3** sends per hour of mail-client time.
- **Limits.** The quotient joins two populations and a median with a mean; it is an order of magnitude, not an observation. The first paper does not say whether days without mail or weekends are in the per-day average, and server logs include sends from phones and webmail.

### 2b. Iqbal & Horvitz 2007 — real use, around alerts only

- **Citation.** S. T. Iqbal, E. Horvitz, "Disruption and Recovery of Computing Tasks", CHI 2007. S1-03. 27 Microsoft employees, two weeks, client-side logging, Outlook.
- **Passages.** "as the baseline condition we consider 5 minutes of activity prior to the interruption" (p. 5); Table 2, "Actions per minute of email operations during pre-interruption and diversion phases": Mail send 0.35 (SD 0.27) before, 1.69 (SD 2.89) during the diversion.
- **Derived [own].** 0.35 × 60 = 21 an hour; 1.69 × 60 = 101 an hour.
- **Limits.** Rates inside short windows around an alert. 21 an hour through the study's mean session (2 h 17 min) would be about 48 sends **[own]**, against a median of 8 a day in 2a, so it does not extend to general use. The paper does not state how windows without any mail action enter the mean.

### 2c. SWELL-KW, per hour of Outlook focus — lab, prompted

- 59 "Send" clicks in the interruption condition over 1.31 h of Outlook focus: **45.0 per focus hour pooled**, per-session median 48.5 (IQR 41.8–60.3; 21 sessions with at least 60 s of focus) **[own]**. The recorded 3.66 an hour is per working hour. None in the other two conditions.
- **Limits.** Each participant was sent eight e-mails by the experimenters; the count reflects the design.

### 2d. Others

- **Fisher et al. 2006** (S1-40, 600 Outlook users). The paper states received per day (mean 87, median 58) and that "nearly a third (mean = 30%, median = 27%) of the messages in an archive were sent by the participant's themselves" (§3.1). It states no sent rate, and one cannot be derived: archive shares depend on what was deleted, and the seven-day window applies to received mail only.
- **Enron corpus** (S3-46; about 150 users, 1998–2002; reader's own count in the prior record). Mean sends per sending day, median across 129 users 3.21; sends per clock hour that has a send, median 1.42. The second is conditional on a send.
- **Kooti et al. 2015** (S1-39). Sends per day only as a curve. No hourly rate.
- **Elsweiler, Harvey & Hacker 2011**, SIGIR 2011, https://epub.uni-regensburg.de/22696/1/sigir2011_email_logs.pdf (SHA-256 `fc972b6dabdead05e7eb396a6b7cf197a16371f84b86c2044ef34b2debdfed66`): the only study found of **Thunderbird** in real use, a logging extension, 47 participants, 4 months. "The collected log files consisted of 205,742 interactions. The vast majority of interactions (~80%) were message selects, ~14% were folder opened, ~2% were keyword search queries and ~1% were sort operations." (p. 2). Sends are not reported.
- **Thunderbird's public telemetry** (S3-44) has no send count.

## 3. Image filter

### 3a. ingimp, two years of instrumented GIMP — real use, an upper bound

- **Citation.** B. Lafreniere, A. Bunt, J. Whissell, C. Clarke, M. Terry, "Characterizing Large-Scale Use of a Direct Manipulation Application in the Wild", Univ. of Waterloo TR CS-2009-27 (published at Graphics Interface 2010). S1-43. 211 users, 4,198 sessions, May 2007 – May 2009, 73 % Windows, 26 % Linux.
- **Passages.**
  > "applying a filter will only result in one logged command, regardless of how long the user spends adjusting settings before it is finally applied."

  > "Across all sessions, there were a total of 487,308 command invocations of 352 different commands."

  > "Once idle time is removed, Figure 1 shows that most sessions are made up of less than 10 minutes of active usage, with a median of 6 minutes and an average of 16 minutes (SD 26 minutes)."

  Table 1 ranks commands by raw count; the 20th is Airbrush with 4,192. No filter is among the 20. Table 4 lists Unsharp Mask among the 12 commands most frequent, by session, in cluster 1 of 7, on which the text says: "It also includes commands typically used for photo retouching, such as Levels … and Unsharp Mask, a filter used to sharpen images."
- **Upper bound [own].** Unsharp Mask is outside the top 20, so it was applied at most 4,192 times. Active time: 4,198 sessions × 16 min = 1,119 h. 4,192 ÷ 1,119 = **at most 3.7 an hour of active use**. If the 16-minute mean covers only the 2,906 sessions with a command (the text does not say), active time is 775 h and the bound 5.4 an hour. The bound holds for any single filter, not for all filters together.
- **Limits.** The true rate is not given and may be far below the bound. The source's own figures are not fully consistent: 487,308 commands over 1,119 h is 435 an hour, while its mean of 19 s between commands implies 189 an hour; the latter would lengthen the time and lower the bound. Most users ran short, simple tasks at low resolution (median 800 × 691).
- **What it supports.** Unsharp Mask is a command that real GIMP users apply in photo work; it is applied less often than once per several minutes of active use.

### 3b. Contra Labs, Photoshop trajectories — recorded job

- **Citation.** Contra Labs, *photoshop-creative-design-trajectories* (preview), Hugging Face, 2026, revision `5cfd0a9b8bbfb7ae10237f15454c4231cba0a456`, CC BY 4.0; `data/train.parquet` SHA-256 `d73c2591143fdb1cec19bf7172b6f87268c45826a9bd3700357b2f19077eeb22`.
- **Passage** (dataset card): "294 steps across 14 trajectories from 5 recording sessions (9 to 37 steps and 15 to 63 minutes per trajectory), recorded on macOS and Windows."
- **Count [own].** Durations sum to 7.37 h. Filter applications recorded: two, a Gaussian blur and a Camera Raw filter adjustment: **0.27 an hour**. Generative or background-removal operations: ten, 1.4 an hour.
- **Limits.** A floor. The steps are coarse (280 in 7.37 h, 38 an hour, against 650 an hour in 3c), and one trajectory shows a Smart Sharpen in place that no step records applying. Five sessions, advertising layouts and compositing, parts of the time in other applications.

### 3c. Liu, Liu & Munzner 2020, Photoshop — lab

- **Citation.** "Data-driven Multi-level Segmentation of Image Editing Logs", CHI 2020, https://mail.zcliu.cs.umd.edu/logSeg/CHI20-Log-Segmentation.pdf (SHA-256 `eacb0247c72353cf43e777af03bae3273ff43e9543eef61a03dd3c2dab6a99f2`) and supplement (`6a08784cc29e9a9e87b7ba41a88091a11c76ad086cff75389d236a1556f905ee`).
- **Passages.** "There were 5718 events logged in total across all sessions, with an average of 357 per session (min: 29, max: 1064), and each session lasted an average of 33 minutes (min: 8, max: 53)." (PDF p. 4). Supplement §1: "We exported 100 million events which contained 1949 unique commands from the database in May 2018 … Examples of the most frequent commands are Open, Move, and Crop."
- **Derived [own].** 5,718 ÷ (16 × 33 min) = 650 events an hour, all commands. No filter count is given in the paper or its supplement.

**Not found.** A filter rate per active hour, for any filter or for all filters, in GIMP, Photoshop or another editor. The ingimp logs would give it; no surviving copy was found.

## 4. Preview render in a video editor

### 4a. What starts one in Kdenlive — documentation and source

- **Manual**, https://docs.kdenlive.org/en/tips_and_tricks/tips_and_tricks/timeline_preview_rendering.html (Kdenlive 26.12 Manual; SHA-256 `427d8a1fd4b036d0880ec9c1043c98ac9478666434c4b96b50c6dc0be5b7bc2a`):
  > "Select Start Preview Render (Menu ‣ Sequence ‣ Timeline Preview ‣ Start Preview Render). Or press Shift+Return"

  > "as soon as you edit clips or transitions that touch your preview zones, rendering will stop and the affected preview zones turn back to red. Simply restart rendering if needed."

  > "This is especially useful when you work with complex track compositions or use effects that are computationally intensive."

  The sequence menu page adds: "A preview render can only be started if at least one preview zone is defined." Neither page describes an automatic mode.
- **Source** (KDE/kdenlive master, read at `d2c9b4f6c9f70b606b1ed53bb1897a34c5168326`). `src/kdenlivesettings.kcfg:386-389`: entry `autopreview`, label "Automatically regenerate dirty zones of timeline preview.", default `false`. `src/timeline2/view/previewmanager.cpp:117-119`: a single-shot timer of 3,000 ms starts `startPreviewRender`; with `autopreview` on, it is restarted when chunks become dirty (`:586-587`, `:728-729`).
- **Meaning.** By default the user starts each preview render by hand, after defining a zone. With the automatic mode on, a render starts 3 s after the last change to a preview zone, so the rate would follow the rate of edits inside zones.

### 4b. Contra Labs, Premiere Pro trajectories — recorded job, no render event

- **Citation.** Contra Labs, *premiere-video-editing-trajectories* (preview), Hugging Face, 2026, revision `8cdf02c4cfbac847e86b5653f52962ca623f3d6b`, CC BY 4.0; parquet SHA-256 `424a4b5a5801a3f2d564f4443baddb09c48f9ee6b038615d975c457c57a5eaee`.
- **Passage** (dataset card): "234 steps across 4 trajectories from 4 recording sessions (30 to 114 steps and 111 to 245 minutes per trajectory), recorded on macOS."
- **Count [own].** 11.66 h of professional editing, 230 recorded steps: no preview render, one export step.
- **Limits.** Not an observed rate of zero: the card describes project events and does not say that a preview render would be recorded.

### 4c. The nearest observed act: playing the edit back to check it

A playback is not a render. It is the moment at which a user could want one.

- **Tran, Shin, Davis & Leake 2026**, "Micro-Edits: Computational Support for Fine-Scale Edits in Film", UIST '26, arXiv:2610.40653v1 (SHA-256 `cff940a1d76ac12616125200a1ac01ffb71e46287a8b8b4ca424a0e66601c3ba`) — lab. Ten editors, nine logged, a research prototype, one-minute dialogue scenes; Study 2 "logged all interactions with millisecond timestamps". Table 2: manual condition, mean 4.9 timeline operations a minute over a mean of 11.4 min. Figure 8 (PDF p. 9) draws each preview as an icon in the assisted condition: 58 previews, counted from the figure's text layer, over 117.7 min of total session time: **30 an hour**; over the 84.2 min of edit time, 41 an hour **[own]**.
- **Contra Labs, *Canva-Reel-Editing-Trajectory***, revision `d70bdafd835fa87b0ca0898f3c413ef0b174bc47` (parquet SHA-256 `574aea7bf0b1e346bdb015a93eff6182f93aefffb64e92b542e291e70f325f66`) — recorded job, one designer, 130 minutes. "Playback reviews are recorded as steps with a `play_document` or `play_element` tool call." 82 `play_document` steps in 129.65 min: **38 an hour**; with the 24 `play_element` steps, 49 an hour **[own]**.

### 4d. Others

- **Movavi**, reported at https://creativecow.net/average-user-tests-over-200-filters-when-color-grading-a-video-new-data-reveals-behavior-trends-of-70-million-video-editors/ — industry statistic, press item. "Color filters are found in 8% of edited videos … with users applying an average of 16 filters per video." Per project, no time and no render.

**Not found.** Any observation, real use or lab, of how often users render a timeline preview.

## 5. Benchmark design (not usage)

- **PCMark 10 Technical Guide** (`pcmark10`).
  - *Photo Editing* (p. 72): "Apply brightness, contrast, saturation, unsharp mask, Gaussian noise, Gaussian blur, a further unsharp mask, local contrast and wavelet denoise to the source image via sliders in the user interface … Each slider is moved 2-5 times, depending on the operation." The formulas on p. 73 give each of the two unsharp masks four parameters of five steps: 40 unsharp applications to one image **[own]**. The guide states no pause between them.
  - *Web Browsing* (p. 52): "All the pages are run 2 times in both browsers", except the video page, Chromium only. Five page types: 4 × 2 × 2 + 2 = 18 page runs a pass **[own]**.
  - *Modern Office battery test* (p. 103): the benchmark "runs in 10-minute loops"; web browsing takes "10 minutes (4 min 30 sec busy, 5 min 30 sec idle)" on the reference machine. If the loop is one unaltered pass, which the guide does not state, that is 108 page runs an hour of loop **[own]**.
  - *Video Editing* (p. 76): transcode, sharpen and deshake run as batch jobs. No preview render.
- **SYSmark 30 whitepaper** (`sysmark30`). Photo Editing "models editing digital photos (applying filters and creating HDR photos)"; Outlook "is launched and remains open throughout the scenario for ambient load". No cadence stated, and no send described.
- **UL Procyon** (`procyon`). Video Editing exports four videos from Premiere Pro, and its page describes no preview render. Photo Editing applies "multiple edits and layer effects" in Photoshop; the Outlook test "includes tasks such as creating emails, moving emails, searching for text within an email". No cadence stated in the pages read.

No benchmark read states a cadence for a mail send or a preview render.

## Closing table

| operation | best observation | rate per hour of active use | kind | verified |
|---|---|---|---|---|
| web page load | SWELL-KW raw logs, 73–75 sessions, per hour of browser focus | 174 (stricter count; session IQR 113–216); 244 counting every URL change | lab; reader's own count | yes, raw logs |
| web page load, cross-check | Kumar & Tomkins 2010, Yahoo! toolbar, 17 pageviews in 16 min | about 64, per hour of session with gaps up to 30 min | real use; reader's quotient of medians | yes |
| e-mail send | Karagiannis & Vojnovic 2009, median 8 and mean 11 a day, over 100,000 employees | about 5–7, using Mark et al. 2016's 1.5 h a day on e-mail | real use; the hourly figure joins two studies | inputs yes; the quotient is an estimate |
| image filter | ingimp (Lafreniere et al. 2009), Unsharp Mask outside the 20 most used commands | at most 3.7 (5.4 on the shorter reading of active time); no rate | real use; upper bound, reader's own | yes |
| preview render | none; nearest is playback to check an edit, 30–38 an hour (lab, n = 9; recorded job, n = 1) | none | none | the absence rests on the searches logged |
