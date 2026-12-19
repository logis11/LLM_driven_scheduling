# HCI evidence on waiting for a computer operation — source-by-source record

Access date for every source: 2026-12-19. All copies fetched with `curl -sL -A "curl"`; text extracted with `pdftotext -layout` or a tag-stripping script. Scripts: `sources/hci-lit-scripts/` (`fetch.sh`, `html2txt.py`, `pageof.py`).

Quoting conventions: quotes are copied from the extracted text of the fetched copy. Line-wrap hyphenation is rejoined. Where the copy is a scan with an OCR text layer (Miller 1968, Card et al. 1991, Myers 1985), obvious OCR artefacts are normalised and anything doubtful is flagged in square brackets. "PDF p." is the page index of the fetched file; "printed p." is the page number printed in the document. Nothing below comes from memory; what was not read is listed in section F.

---

## A. Taxonomies with time boundaries

### A1. Miller 1968 (probably already held)
- Citation as printed: Robert B. Miller, "Response time in man-computer conversational transactions", International Business Machines Corporation, Poughkeepsie, New York. Running head "Fall Joint Computer Conference, 1968", printed pp. 267–277.
- URL: `https://web.archive.org/web/20240216182814id_/https://www.iamue.com/wp-content/uploads/2017/08/50720267.pdf` (Wayback capture of a Computer History Museum scan; the live host did not answer)
- SHA-256: `470bc40b3200c6e289d5e4fc276d6d3c416d5574079ef752da27aa366d6da990`
- Local: `sources/hci-lit/miller1968-iamue/miller1968.pdf`
- Read: full text (scan with text layer, 12 PDF pages). Only the passages on long delays are reported.
- How established: the author's assertion. Printed p. 271, "Basis of response-time estimates": "The estimates of delay times offered in the following pages are the best calculated guesses by the author, a behavioral scientist, who has specialized in task behavior, including thinking and problem solving. These estimates are based on rationales, some of which are cited above and others in context. They should, indeed, be verified"
- Topic 3 (printed p. 272): "The loading of the programs and data called for by the user should be within 15 seconds, although delays of up to one minute should be tolerable. The user will spend his time during this delay in arranging whatever notes he has, and in organizing his thoughts preparatory to work."
- Topic 11, Response to "Now run my problem." (printed p. 274): "If the result is returned to him within 15 seconds, he may remain at the terminal "in the problem-solving frame of mind." If the delays are longer, he will, to a corresponding degree, tend not to think of the terminal and system as in-line with his thinking, and attempt to fill in the wait times with secondary activities-probably an unsatisfactory arrangement to him, but less so than staring at a blank screen, or waiting hours for a response from the Computation Center."
- Topic 16 (printed p. 276): "During creative effort, idle time beyond a couple of seconds by the designer, while he waits to see the consequence of a unitary action, will be inhibiting and intolerable. But, after the designer has completed working out an idea-a chunk made up of a number of individual actions-he will be inclined to wait a minute or two, while the system "catches up to him.""
- Topic 17, Response to "Execute this command into the operational system." (printed p. 276): "Although the user should be informed by the system within four seconds that it has understood and can interpret the command, its execution and final confirmation to the user that the command has been executed may have long and variable delays of minutes. The user has terminated one level of activity when he enters the command."
- Postscript 1, "Discontinuity of waiting time at 15 seconds" (printed p. 277): "Assume an inquiry of any kind has been made. The user-and his attention-is captive to the terminal until he receives a response. If he is a busy man, captivity of more than 15 seconds, even for information essential to him, may be more than an annoyance and disruption." … "If, therefore, response delays of more than 15 seconds will occur, the system had better be designed to free the user from physical and mental captivity, so that he can turn to other activities and get his displayed answer when it is convenient to him to do so." … "In any event, response delays of approximately 15 seconds, and certainly any delays longer than this, rule out conversational interaction between human and information systems."
- Postscript 2 (printed p. 277), recovery after a failure: ""As quickly as possible" means "while he is still in dialogue (or work session) with the system"-and that means within 15 seconds, or failing that, within less than five minutes."

### A2. Card, Robertson and Mackinlay 1991 (lead confirmed)
- Citation as printed: Stuart K. Card, George G. Robertson, Jock D. Mackinlay, "The Information Visualizer, an Information Workspace", Xerox Palo Alto Research Center. (CHI '91, pp. 181–188 per the citation in Nielsen's reference list, A3.)
- URL: `https://courses.ischool.berkeley.edu/i213/s99/Readings/p181-card.pdf`
- SHA-256: `ad16af6b2ceb757736566c186331a250c12334f58a33c98100345aa1f82a0909`
- Local: `sources/hci-lit/card1991/card1991.pdf`
- Read: full text (8 pages, OCR text layer).
- Category and numbers (printed p. 185, "TABLE 3. HUMAN TIME CONSTANTS FOR TUNING COGNITIVE CO-PROCESSOR"): "Perceptual processing .1 s [5]"; "Immediate response 1 s [21]"; "Unit task 10 s [5,21]".
- How established: a citation of others, no data of its own. Reference [5] is Card, Moran and Newell, The Psychology of Human-Computer Interaction; reference [21] is Newell, Unified Theories of Cognition (neither read).
- Quotes (printed p. 185): "A person can make an unprepared response to some stimulus within about a second [21]." … "Immediate response animations (e.g., swinging the branches of a 3D tree into view) are designed to take about a second." … "If they were much longer, then the user would get bored waiting for the response." And: "Finally, we seek to make it possible for the user to complete some elementary task act within 10 sec (say, 5-30 sec) [5,21], about the pacing of a point and click editor. [the OCR reads "10 sw (say, 5-30 SW)"] Information agents may require considerable time to complete some complicated request, but the user, in this paradigm, always stays active. He or she can begin the next request as soon as sufficient information has developed from the last or even in parallel with it."
- The paper has no category above 10 s and nothing in minutes or hours.

### A3. Nielsen 1993, read only as the author's web excerpt (probably already held), and Nielsen 2009
- Citation as printed on the page: Jakob Nielsen, "Response Times: The 3 Important Limits", dated January 1, 1993; "Excerpt from Chapter 5 in my book Usability Engineering, from 1993".
- URL: `https://www.nngroup.com/articles/response-times-3-important-limits/`
- SHA-256: `b5d6479bf758b5c86975822fd2a1685043a6a1bf25045de65ba0c662b88c35dd`
- Local: `sources/hci-lit/nielsen-response-times/response-times.html`
- Read: the web excerpt in full; the book itself was not read.
- How established: a citation of others. "The basic advice regarding response times has been about the same for thirty years [Miller 1968; Card et al. 1991]:"
- Quotes: "10 seconds is about the limit for keeping the user's attention focused on the dialogue. For longer delays, users will want to perform other tasks while waiting for the computer to finish, so they should be given feedback indicating when the computer expects to be done."
- "As a rule of thumb, percent-done progress indicators should be used for operations taking more than about 10 seconds. Progress indicators have three main advantages: They reassure the user that the system has not crashed but is working on his or her problem; they indicate approximately how long the user can be expected to wait, thus allowing the user to do other activities during long waits; and they finally provide something for the user to look at, thus making the wait less painful."
- "For reasonably fast operations, taking between 2 and 10 seconds, a true percent-done indicator may be overkill".
- "Update added 2014" on the same page: "10 seconds: Limit for users keeping their attention on the task. Anything slower than 10 seconds needs a percent-done indicator as well as a clearly signposted way for the user to interrupt the operation. Assume that users will need to reorient themselves when they return to the UI after a delay of more than 10 seconds. Delays of longer than 10 seconds are only acceptable during natural breaks in the user's work, for example when switching tasks."

- Second page. Citation as printed: Jakob Nielsen, "Powers of 10: Time Scales in User Experience", October 4, 2009.
- URL: `https://www.nngroup.com/articles/powers-of-10-time-scales-in-ux/`
- SHA-256: `1030f09f90abda12a296ea09f9f8627f6fd444e793c3a034f1597d1e1a0d3e95`
- Local: `sources/hci-lit/nielsen2009-powers10/powers10.html`
- Read: full page. How established: the author's assertion, with his own usability studies mentioned without data.
- The scale runs "0.1 Second", "1 Second", "10 Seconds", "1 Minute", "10 Minutes", "1 Hour" and longer. Only the first three concern waiting for the computer: "After 1 second, users get impatient and notice that they're waiting for a slow computer to respond. The longer the wait, the more this impatience grows; after about 10 seconds, the average attention span is maxed out. At that point, the user's mind starts wandering and doesn't retain enough information in short-term memory to easily resume the interaction once the computer finally loads the next screen." The entries from 1 minute up describe task and visit lengths ("Users should be able to complete simple tasks in about 1 minute."; "10 minutes would be a long visit to a website."), not operations left running.

### A4. Seow 2008 (lead partly confirmed: the responsiveness classes are read from the author's article, not from the book's Chapter 4)
- Citation as printed: Steven C. Seow, "UI Responsiveness: Instantaneous, Immediate, Continuous, Captive", InformIT, Dec 8, 2008; "From the author of Designing and Engineering Time: The Psychology of Time Perception in Software". Five web pages.
- URLs: `https://web.archive.org/web/2015id_/http://www.informit.com/articles/article.aspx?p=1272554` and the same with `&seqNum=2` … `&seqNum=5` (the live site redirects the article to its listing page)
- SHA-256: page 1 `b5c2e71414d41a6ee932e7b0e693c3685ab9a3504352c048449328dacb42297c`; page 2 `9b7b8d080ac51779b908bbbcd4fe88dd10add0f8982945158e79a71037a9eabf`; page 3 `10229bd3730400eeff7428b49faf889011582b948aec8400eadb2edcc0119140`; page 4 `b3f75993fa36b5f412eb75c515d8158ea639029d2b947d40a797f34c550c37d0`; page 5 `292c7b8013657ba1f3a4d227c0edb8911b5345d0d247d05c712649732d2cc25f`
- Local: `sources/hci-lit/seow2008-wayback/seow-ch4.html` and `seow-ch4-p2.html` … `seow-ch4-p5.html` in the same directory
- Read: the article in full. How established: the author's assertion, pointing to unnamed "research" and "industry standards"; no source is named on these pages.
- Instantaneous (page 1): "Research in human-computer interaction points to around 100 ms as the maximum acceptable response time to simulate instantaneous behavior".
- Immediate (page 2): "research points to between 500 ms and 1 second as the maximum acceptable response time for immediate system responses".
- Continuous (page 3): "Research and industry standards point to 2–5 seconds as the range of maximum acceptable response time for maintaining a continuous user flow." And: "Short waits above 2 seconds must begin to show progress feedback (progress bars), allowing users to eyeball the amount of progress. Waits above 5 seconds must begin to show more details such as time remaining or percent completed."
- Captive (page 4): "Rule: Don't hold users captive to waits longer than 10 seconds. If a process needs to make users wait beyond 10 seconds, allow users to cancel or task out of the wait. Ensure that users get useful and consumable information within 7–10 seconds". And: "Numerous lines of research show that most users have an attention span of 7–10 seconds."
- Summary (page 5): "For processes that will take longer than 10 seconds, provide an "escape hatch" so that users don't feel captive to the process."

- The book itself, sample pages only. Citation: Steven C. Seow, Designing and Engineering Time, publisher's sample PDF (front matter, Chapter 7 "Expressing Time", index).
- URL: `https://ptgmedia.pearsoncmg.com/images/9780321509185/samplepages/0321509188_Sample.pdf`
- SHA-256: `86f25380135605def8a6cedc42098276ee1c340ed312ccbf66cec18f5826592f`
- Local: `sources/hci-lit/seow2008-sample/seow-sample.pdf`
- Read: Chapter 7 only. Chapter 4 "Responsiveness" (index: "captive responsiveness, 58-60") was not obtained.
- Printed p. 99: "REPORT TIME PROSPECTIVELY WHEN ■ Users need to decide if they can "afford" to start the process. ■ Users would likely want to attend to other tasks. ■ The process is very long or captive." And the definition: "the process is very time-consuming or captive—that is, when the process will commandeer some level of the application, operating system, or the entire computer system such that users have to wait out the process before proceeding."
- Printed p. 111: "As a relevant footnote, beyond ten seconds (captive class, see Chapter 4, "Responsiveness"), an "escape hatch," such as a Cancel or Retry button, is highly recommended."

### A5. Shneiderman 1984 (probably already held)
- Citation as printed: Ben Shneiderman, "Response Time and Display Rate in Human Performance with Computers", Computing Surveys, Vol. 16, No. 3, September 1984.
- URL: `https://www.cs.umd.edu/users/ben/papers/Shneiderman1984Response.pdf`
- SHA-256: `7ea65246d42600afcd94835ca8e42444ad49f376c38af26a12e1d6731851bd90`
- Local: `sources/hci-lit/shneiderman1984/shneiderman1984.pdf`
- Read: searched for the long-delay passages; not read end to end. How established: a review of other people's experiments; the passages below are the reviewer's summary.
- PDF p. 8: "Briefly, if delays are long, users will seek alternate strategies that reduce the number of interactions, whenever possible. They will fill in the long delays with other tasks, daydreaming, or planning ahead in their work. These long delays may or may not increase error rates in the range of 3-15 seconds, but they will probably increase error rates above 15 seconds if people must remain at the keyboard waiting for a response. Even if diversions are available, dissatisfaction grows with longer response times."
- Printed p. 283, Practitioner's Summary: "When technical feasibility or costs prevent response times of less than 1 second, each class of commands can be assigned to a response time category: for example, 2-4 seconds, 4-8 seconds, 8-12 seconds, and above 12 seconds."
- Printed p. 283: "Certainly, a serious effort should be made to avoid extremely slow responses, or, if they must occur, the user should be given information to indicate progress toward the goal."

### A6. ITU-T Recommendation G.1010 (found beyond the leads)
- Citation as printed: International Telecommunication Union, ITU-T G.1010 (11/2001), "End-user multimedia QoS categories".
- URL: `https://www.itu.int/rec/dologin_pub.asp?lang=e&id=T-REC-G.1010-200111-I!!PDF-E&type=items`
- SHA-256: `be6a7c4252200f9b92eb580f59410defaca274daf12331cdd0a5f49aa166d40b`
- Local: `sources/hci-lit/itu-g1010/g1010.pdf`
- Read: clauses 5.3–5.4, clause 6 figures, Appendix I. How established: a standards body's assertion; Appendix I says "Based on information in the Bibliography (Appendix II)", which lists among others Shneiderman 1984 and Gallaway 1981. No experiment is reported.
- Four delay categories (Figure 2/G.1010, PDF p. 12): "Interactive (delay <<1 s)", "Responsive (delay ~2 s)", "Timely (delay ~10 s)", "Non-critical (delay >>10 s)". The error-intolerant row places "Command/control (e.g. Telnet, interactive games)" under Interactive, "Transactions (e.g. E-commerce, WWW browsing, Email access)" under Responsive, "Messaging, Downloads (e.g. FTP, still image)" under Timely, and "Background (e.g. Usenet)" under Non-critical. Text (PDF p. 12): "there are eight distinct groupings which encompass the range of applications identified. Within these eight groupings there is a primary segregation between applications that can tolerate some information loss and those that can not tolerate any information loss at all, and four general areas of delay tolerance."
- Clause 5.3.1 (PDF p. 10): "Delays of several seconds are acceptable, but not more than about 10 seconds."
- Clause 5.3.2 Bulk data (PDF p. 10): "This category includes file transfers, and is clearly influenced by the size of the file. As long as there is an indication that the file transfer is proceeding, it is reasonable to assume somewhat longer tolerance to delay than for a single Web-page."
- Clause 5.4 Background applications (PDF p. 11): "In principle, the only requirement for applications in this category is that information should be delivered to the user essentially error free. However, there is still a delay constraint, since data is effectively useless if it is received too late for any practical purpose."
- Table I.2 (PDF p. 15): "Bulk data transfer/retrieval … 10 KB-10 MB … Preferred < 15 s Acceptable < 60 s"; "Web-browsing – HTML … Preferred < 2 s /page Acceptable < 4 s /page"; "E-mail (server to server transfer) … Can be several minutes".

### A7. Tolia, Andersen and Satyanarayanan 2006 (found beyond the leads)
- Citation as printed: Niraj Tolia, David G. Andersen, and M. Satyanarayanan, "Quantifying Interactive User Experience on Thin Clients" (cover feature; IEEE Computer vol. 39 no. 3, March 2006 per the search result, not printed on the page read).
- URL: `https://www.pdl.cmu.edu/ftp/associated/tolia06-ieee.pdf`
- SHA-256: `342a37875135ccb78881e0c4a2d41f1e7db0f8284a6d1e7d6e98867d4cfe16f5`
- Local: `sources/hci-lit/tolia2006/tolia2006.pdf`
- Read: the passage that defines the bins. How established: the authors' assertion — "Based upon our HCI research, we place response times into one of several bins" — with no study described at that point.
- Quote (PDF p. 3): "Crisp: < 150 ms; Noticeable to annoying: 150 ms to one second; Annoying: one to two seconds; Unacceptable: two to five seconds; and Unusable: > five seconds."
- These bins cover interactive response only; the top bin ends at five seconds.

### A8. Hurter, Girouard, Riche and Plaisant 2011; Hurter, Cowan, Girouard and Riche 2012 (lead found by search; the most direct evidence on what users do at each wait length)
- Citation as printed (2011): Christophe Hurter, Audrey Girouard, Nathalie Riche, Catherine Plaisant, "Active Progress Bars: Facilitating the Switch to Temporary Activities", CHI 2011, May 7–12, 2011, Vancouver, BC, Canada (extended abstract).
- URL: `https://www.microsoft.com/en-us/research/wp-content/uploads/2016/12/activeprogressbars_chi2011.pdf`
- SHA-256: `9e61b73c689591e779d885cef74262b17a52ceb2ae4e6a4ca02354976387df0a`
- Local: `sources/hci-lit/hurter2011-chi/hurter2011.pdf`
- Citation as printed (2012): Christophe Hurter, Benjamin Cowan, Audrey Girouard, Nathalie Riche, "Active progress bars : aiding the switch to temporary activities", HCI 2012, 26th BCS Conference on Human Computer Interaction, Sep 2012, Birmingham, United Kingdom, hal-01022318.
- URL: `https://hal-enac.archives-ouvertes.fr/hal-01022318/document`
- SHA-256: `3c80f1a97ed9d1c88c6b0ef44c84621cc7adca2434c64641c90e66c3af2e3e73`
- Local: `sources/hci-lit/hurter2012-hal/hurter2012.pdf`
- Read: 2011 in full; 2012 for the taxonomy and survey sections.
- Duration taxonomy, the authors' assertion ("To simplify"). 2011, PDF p. 3: "The duration of waiting period can vary significantly. To simplify, we distinguish four ranges: the waiting can be instant - less than 1 second of wait, short - less than 5 seconds, medium – between 5 and 15 seconds, or long - more than 15 seconds to wait." The 2012 version (PDF p. 3) prints different upper ranges: "instant - less than 1 second, short - less than 5 seconds, medium – between 5 and 20 seconds, or long - more than 20 seconds. An example of an instant wait is saving a small file. An example of a short wait can be loading a modest webpage or the automatic save of a very large document. Launching a program like Adobe Photoshop might be a medium wait, while installing new software is a long wait."
- Self-report survey, 96 respondents ("We surveyed 96 participants (47 females)", 2011 PDF p. 4; 2012 adds "all regular computer users in US, Canada and France"). 2011, PDF p. 5: "47% of the participants mentioned staying idle for short waiting period (<5s), while 37% of the participants reported switching to a temporary activity. However, 65% answered that they switch to other activities for longer wait (> 15 s). Surprisingly only 50% preferred to do something else when the waiting period was more than 1 minute." 2012, PDF p. 7, adds: "While 20% of respondents said that they didn't wait in front of their computers for more than 5 seconds, others (80%) confirmed that they did."
- Same survey, the wait length at which a switching aid is worth using; the two versions print different numbers. 2011, PDF p. 5: "65% of our participants indicated a willingness to use an active progress bar to help them switch to a temporary activity. They estimated that it was worth using the tool when the wait was over 60 seconds." 2012: "They estimated that it was worth using the tool when the wait was over 36 seconds on average."
- Same survey, activity by wait length (2011, PDF p. 5): "In work settings, 60% of our participants answered that they would prefer to stay in context and perform a work related activity or manage their to-do list and calendar during a wait of more than 1m. During a medium waiting period of 15s, 40% of the participants would rather perform a passive activity such as getting information about the program waiting or about the weather or traffic. Only 15% of our participants mentioned that they would perform similar passive activities for short waiting periods."
- Participatory design sessions, 22 users in five sessions (2011, PDF pp. 3–4): "The most common waiting situations reported by participants were loading software, installing/updating a program, loading webpage, downloading pictures from a camera, and booting a computer". And: "these waiting periods could serve as breaks since they already used them as such when they knew the wait would be long. They explained that they could use their machine's booting up time to get coffee and greet colleagues, or a large software's loading time to browse the internet."

---

## B. Experiments and field studies: how long users wait, and when they switch

### B1. Nah 2004 (lead confirmed)
- Citation as printed on the copy: "Nah, F. (2004), A study on tolerable waiting time: how long are Web users willing to wait? Behaviour & Information Technology, forthcoming". Author's manuscript, own page numbering.
- URL: `https://web.archive.org/web/2012id_/http://sighci.org/uploads/published_papers/bit04/BIT_Nah.pdf` (the journal copy and three repository copies refused the request)
- SHA-256: `487809fe5eab116a46128cde11f106deff9fc24b68478b5f29a3adba7eaa2e88`
- Local: `sources/hci-lit/nah2004-wayback/BIT_Nah.pdf`
- Read: full text of the manuscript.
- Definition (PDF p. 4): "tolerable waiting time (TWT for short) is defined as the amount of time users are willing to wait before giving up on the download of a Web page."
- How established: a laboratory experiment. PDF p. 9: "Seventy subjects participated in the experiment. The subjects were undergraduate students enrolled in introductory MIS classes." … "One group of subjects (34 subjects) was provided with a feedback bar on their browser while the other group (36 subjects) was not." … "The fourth, seventh, and ninth hyperlinks triggered an infinite waiting time. For these 3 non-working hyperlinks, the subjects would have to click the "STOP" icon to terminate the wait."
- Results, Table 3 (PDF p. 26), waiting time before abandoning, first/second/third non-working link: "Control (no FB) (36 subjects) Mean = 13 sec. … Mean = 4 sec. … Mean = 3.3 sec."; "Median = 9 sec. … Median = 3.6 sec. … Median = 2.5 sec."; "Treatment (with FB) (34 subjects) Mean = 37.6 sec. … Mean = 17 sec. … Mean = 6.7 sec."; "Median = 22.6 sec. … Median = 8.4 sec … Median = 4.3 sec".
- PDF p. 12: "Overall, the results suggest that Web users' TWT peaks at approximately 2 seconds." PDF p. 13: "none of the users in the control setting (i.e. no feedback bar) waited more than 15 seconds" on the second and third non-working links. PDF p. 14: "the upper bound for Web users' TWT is 15 seconds when the system does not provide any indication or feedback concerning the download".
- Nah's review tables, citations of others that I did not read (PDF p. 25, Table 2): "Ramsey, Barbesi and Preece (1998) • Delay of 41 seconds is suggested as the cut-off for long delays based on users' perceptions"; "Selvidge (1999) • Delay of 30 seconds is suggested as the cut-off based on users' performance and frustration levels"; "Nielsen (1993, 1995, 1996) • Delay of 15 seconds is tolerable in the Web context"; "Hoxmeier and DiCesare (2000) • Delay of 12 seconds causes satisfaction to decrease"; "Galletta, Henry, McCoy and Polak (2002) • Delay of 4 seconds causes performance and behavioural intentions to stabilize whereas attitudes remain unchanged after delay exceeds 8 seconds".

### B2. Bouch, Kuchinsky and Bhatti 2000 (found beyond the leads)
- Citation as printed: Anna Bouch, Allan Kuchinsky, Nina Bhatti, "Quality is in the Eye of the Beholder: Meeting Users' Requirements for Internet Quality of Service", HP Laboratories Palo Alto, HPL-2000-4, January, 2000 (technical-report version of the CHI 2000 paper).
- URL: `https://web.archive.org/web/2010id_/http://www.hpl.hp.com/techreports/2000/HPL-2000-4.pdf`
- SHA-256: `7be53aa05b34e3c24b346e6e459d45feb00a7d17a248dce6b0f94f3e98f6a9ca`
- Local: `sources/hci-lit/bouch2000-hpl/HPL-2000-4.pdf`
- Read: method and latency findings.
- How established: an experiment. PDF pp. 3–4: "There were 30 male participants, aged between 18 and 68"; "users were presented with Web pages that had predetermined delays ranging from 2 to 73 seconds."
- Result, Table 2 "Classification of latency" (PDF p. 5): rating "High" for "0 – 5 sec" when the page appears all at once and "0 – 39 sec" when it loads incrementally; "Average" for "> 5 sec" and "> 39 sec"; "Low" for "> 11 sec" and "> 56 sec". "Verbal protocols indicated that participants used the 'Low' button when they found the QoS was unacceptable".
- Condition 2, where a button brings the page up at once (PDF p. 5): "Although the average tolerance was 8.57 seconds in this condition, the standard deviation was 5.85 seconds."

### B3. Galletta, Henry, McCoy and Polak 2004
- Citation as printed: Galletta et al., "Web Site Delays", Journal of the Association for Information Systems Vol. 5 No. 1, pp. 1-28/January 2004.
- URL: `https://gwern.net/doc/economics/advertising/2004-galletta.pdf`
- SHA-256: `0c4a527f6cd700a01ddbb3dbbad4828ee35e2b310cf532d98e995caef2c99e36`
- Local: `sources/hci-lit/galletta2004/galletta2004.pdf`
- Read: abstract and method only. How established: an experiment.
- Quote (abstract, PDF pp. 1–2): "This study examined delay times of 0, 2, 4, 6, 8, 10, and 12 seconds using 196 undergraduate students in an experiment." … "A sensitivity analysis implies that decreases in performance and behavioral intentions begin to flatten when the delays extend to 4 seconds or longer, and attitudes flatten when the delays extend to 8 seconds or longer."
- The longest delay tested is 12 seconds.

### B4. Selvidge 1999
- Citation as printed: Paula Selvidge, "How Long is Too Long to Wait for a Website to Load?", Usability News 1.2, 1999 (Software Usability Research Laboratory, Wichita State University).
- URL: `https://web.archive.org/web/2005id_/http://psychology.wichita.edu/surl/usabilitynews/1s/time_delay.htm`
- SHA-256: `d4e686120bd4393e4c0438d4096840d8679fd12a276cc6cacd308714236098c4`
- Local: `sources/hci-lit/selvidge1999/time_delay.html`
- Read: full page. How established: two experiments; the number of participants was not found in the text read.
- Quotes: first experiment, delays of "(1, 10, and 20 seconds)": "delays did not affect lostness, frustration or task difficulty ratings." Second experiment, "delay lengths were increased to 1, 30, and 60 seconds": "longer delays produced greater frustration, with significant differences between 1 and 30 seconds and 1 and 60 seconds." … "more users quit the task in the 60 second delay condition than 1 or 30 second delays". … "Users were frustrated by the 30 and 60 second delays in page loading time, but would tolerate the 20 second delays."

### B5. Gould, Cox, Brumby and Wickersham 2016 (found from the lead on switching triggered by a wait)
- Citation as printed: Sandy J. J. Gould, Anna L. Cox, Duncan P. Brumby, Alice Wickersham, "Now Check Your Input: Brief Task Lockouts Encourage Checking, Longer Lockouts Encourage Task Switching", UCL Interaction Centre (accepted version; CHI 2016 pp. 3311–3323 per the repository listing in the search result).
- URL: `https://discovery.ucl.ac.uk/id/eprint/1474993/1/gould-et-al-lockouts.preprint.pdf`
- SHA-256: `4684025efca9f8abfa377be57dd8fb422a6738af3c81f678c7e8b5b46044c040`
- Local: `sources/hci-lit/gould2016/gould2016.pdf`
- Read: full text.
- How established: two experiments in which a data-entry task is locked for a set time. Experiment 1, laboratory (PDF p. 3): "Thirty-three participants", lockouts of 0, 3 and 6 seconds. Experiment 2, online (PDF pp. 6–7): "A total of 202 participants (100 female)" recruited on Amazon Mechanical Turk; "We tested lockouts from 0-s to 10-s"; switching measured by window focus events.
- Experiment 1 (PDF p. 5): "There were five switches in total during the experimental trials, each switch being made by a different participant. Switches ranged from 2.5–7.6-s (M=5.2-s, SD=2.0-s). None of the switches were initiated during lockout periods."
- Experiment 2 (PDF p. 8): "Of the 195 participants in the sample, 91 made no measurable switches during the experimental trials." … "The 91 participants that did initiate switches during lockouts made a total of 880 switches during lockout periods. For those who switched during lockouts, the median number of switches was three, with a mean of ten (SD=14)." … "Our model showed that longer lockouts predict increasing in-lockout switching (R2=.22, b=2.7×10-4, t(193)=19.79, p<.001). When participants were locked-out for longer periods they switched to other tasks more often."
- Table 3, "How long can a lockout be without inducing switches?" (PDF p. 8), "target switch counts against maximum lockout duration as predicted by the regression model": "<1 512-ms"; "<2 3081-ms"; "<3 4585-ms"; "<5 6478-ms"; "< 10 9048-ms". "Due to the shape of the distribution, lockouts have to be very short to avoid inducing switching behavior."
- Rationale, the authors' reasoning (PDF p. 2): "When lockouts are very short, the costs of switching are proportionally higher: more of a lockout period is lost on switching costs."
- Citation of another study, not read (PDF p. 2): "O'Hara and Payne [39] tested whether preventing participants from starting a task for a short period improved performance on a problem-solving activity. They found that being locked-out for 7-s rather than 3-s meant that participants planned their actions more carefully."

### B6. Katidioti and Taatgen 2014 (found from the same lead)
- Citation as printed: Ioanna Katidioti and Niels A. Taatgen, "Choice in Multitasking: How Delays in the Primary Task Turn a Rational Into an Irrational Multitasker", Human Factors (2014), printed pp. 728–736.
- URL: `https://www.ai.rug.nl/~niels/publications/Human%20Factors_%20The%20Journal%20of%20the%20Human%20Factors%20and%20Ergonomics%20Society-2014-Katidioti-728-36.pdf`
- SHA-256: `4451636d6da8cc7fffa211640303563c77008ffbe62db012b8125706a3cd30f9`
- Local: `sources/hci-lit/katidioti2014/katidioti2014.pdf`
- Read: abstract, method, results.
- How established: an experiment. "Twenty-one participants (12 women)" (printed p. 731); an e-mail task with a browser look-up, interrupted by chat messages; manipulation "the presence or absence of a 3-s delay after clicking the first two browser links".
- Result (printed p. 733): "During the browser delay that occurs in the delay conditions (events "Link Request 1" and "Link Request 2"), participants were tempted to switch to the chat task, even though it is a moment of high workload." … "The percentage of switches on high workload points was higher in the delay conditions (27.2 %, SE = 5%) than in the no delay conditions (9.5 %, SE = 3.2%)." … "t(20) = 4.43, p < .001, d = 1.12." … "In the delay condition participants spent on average 24.2 s on each mail (SE = 0.87), whereas in the no delay condition they needed only 21.9 s".
- Abstract: "Choosing to switch to the secondary task instead of waiting makes them slower. It also makes them forget the information in the e-mail task half of the time, which slows them down even more."
- Only one delay length, 3 seconds, was tested.

### B7. Cai, Ren and Miller 2017 (found beyond the leads)
- Citation as printed: C. Cai et al., "WaitSuite: Productive Use of Diverse Waiting Moments", ACM Transactions on Computer-Human Interaction, author copy with placeholder volume and date; pages numbered A:1 onwards.
- URL: `https://up.csail.mit.edu/other-pubs/tochi16-waitsuite.pdf`
- SHA-256: `c7b67ef6ad4c057e03c241be60e673e217fe63292cb9d4a3cea204cb0eb8c0bf`
- Local: `sources/hci-lit/cai2017-waitsuite/waitsuite.pdf`
- Read: sections 3.1, 6 (Table II and its discussion), 8.1.
- How established: a two-week field deployment with 25 people of five applications that offer a vocabulary exercise during a wait; wait times and response times are logged.
- Design space, the authors' assertion (printed pp. A:6–A:7): "Wait times can range from a few seconds to several hours. To make the benefits of wait-learning offset the switch costs, wait time should be at minimum several seconds long to give the user enough time to switch into a learning activity." … "We do not explore hour-long waits, as these tend to be waits that are activities in and of themselves (e.g. eating lunch)."
- Measured, Table II (printed p. A:23), wait time in seconds, time to respond to the exercise in seconds, share of exercises engaged (median, standard deviation in parentheses for the times; mean for engagement): "ElevatorLearner (12) med=52.9 (21.3) med=10.0 (11.3) 46.7 (21.3)"; "PullLearner (8) med=2.3 (1.9) med=1.6 (0.2) 62.5 (12.1)"; "WifiLearner (19) med=6.8 (3.1) med=7.3 (3.3) 17.5 (14.2)"; "EmailLearner (23) med=0.7 (0.5) med=2.7 (1.6) 39.8 (31)"; "WaitChatter (16) med=10.2 (13.1) med=2.9 (2.7) 13.4 (11)".
- Interpretation (printed p. A:23): "We define this relationship between ease of access and wait time to be the access-to-wait ratio. If the access-to-wait ratio is low, there is sufficient time for the user to switch to the learning task and back, so the value gained in learning and the emotional fulfillment gained in occupying wait time justify the switch cost. However, if the access-to-wait ratio is high, the time taken to switch exceeds the waiting period, so the motivation to fill the waiting period no longer exists."
- Section 8.1 (printed p. A:31): "wait time alone did not account for fluctuations in engagement, and that ease of access and competing demands were also instrumental because they affected switch cost."
- Citation of Jin and Dabbish 2009, not read (printed p. A:8): "a user waiting for an instant message reply might switch browser tabs to Facebook, and become so absorbed in Facebook activities that the chat conversation is abandoned or delayed. This behavior occurs not only in cases when a user has overestimated wait time [Jin and Dabbish 2009], but also when monitoring the primary task is made difficult because it is no longer in view."

### B8. Myers 1985 (lead confirmed)
- Citation as printed: Brad A. Myers, "The Importance of Percent-Done Progress Indicators for Computer-Human Interfaces", CHI '85 Proceedings, April 1985, printed pp. 11–17.
- URL: `https://www.cs.cmu.edu/~bam/papers/percentdoneCHI85.pdf`
- SHA-256: `6b1e1efa91e11472bbfa442e75229179ff08ba339f5ee422c5e1fbb6a6b56a4e`
- Local: `sources/hci-lit/myers1985/myers1985.pdf`
- Read: full text.
- How established: an experiment. "Forty-eight subjects were tested, most of whom were computer science graduate students, but about one fifth were computer novices." (printed p. 15). Each query was followed by a delay "that was either a constant 10 seconds, or randomly varied with a uniform distribution from 1 to 17 seconds with an empirical mean of 8.601 seconds" (printed p. 13).
- Result (printed p. 15): "the difference for progress indicators versus no progress indicators is highly significant (pr = 0.0006). Also, results from the comparison questionnaire show that 86.1% percent of the subjects liked progress indicators".
- Observation of attention during the wait (printed p. 16): "By observing the subjects perform the experiment, it was clear that when the progress indicator is present, the subjects tended to watch it on the screen since they had no other task to do. Without a progress indicator, however, the subjects apparently got bored with the screen and looked around the room or at the questions or instruction sheet."
- The author's interpretation, not measured (printed p. 16): "When people do not know how long the wait will be, it is impossible for them to schedule a different task of the appropriate duration, or even to relax effectively." … "If there is an indication of progress, however, or if the user knows a priori how long the task will take, then the time can be used in some productive manner." And: "Experts will be more likely to run multiple tasks in parallel since their time is valuable, but most people find it difficult to keep track of what is happening when multi-processing."
- The introduction names the slow operations, without a duration (printed p. 11): "Examples of slow processes include compilers, text formatters, file loading from floppy diskettes or other slow devices, file transfers to remote machines or printers, and data base processing."
- The paper gives no duration threshold. The 10-second rule for percent-done indicators is Nielsen's (A3), citing this paper.

### B9. Harrison, Amento, Kuznetsov and Bell 2007 (marginal)
- Citation as printed: Chris Harrison, Brian Amento, Stacey Kuznetsov, Robert Bell, "Rethinking the Progress Bar", Copyright 2007 ACM.
- URL: `https://www.chrisharrison.net/projects/progressbars/ProgBarHarrison.pdf`
- SHA-256: `2967eba85a8306b73b403a2ddd96ade16518285ddb6fcd7f3e57a8985bcb30e6`
- Local: `sources/hci-lit/harrison2007/harrison2007.pdf`
- Read: method only. An experiment on the perceived duration of progress bars: "We recruited 22 participants"; "each progress bar was kept at a constant 5.5 seconds". It tests no longer durations and nothing about switching away.

---

## C. Software developers waiting on builds

### C1. Hilton, Nelson, Tunnell, Marinov and Dig 2017 (lead confirmed)
- Citation as printed: Michael Hilton, Nicholas Nelson, Timothy Tunnell, Darko Marinov, Danny Dig, "Trade-Offs in Continuous Integration: Assurance, Security, and Flexibility", ESEC/FSE'17, September 4–8, 2017, Paderborn, Germany.
- URL: `https://dliu04.github.io/epiclab.github.io/publications/esecfse17-hilton.pdf`
- SHA-256: `4660b9da18130d41d348b47f06d2f1c2e4114a7e69bf5cde37d1a70bb5cbf776`
- Local: `sources/hci-lit/hilton2017/hilton2017.pdf`
- Read: introduction, method summary, the barrier "Overly long build times".
- How established: interviews and two surveys. "semi-structured interviews with 16 developers, then triangulate these findings with a Focused Survey of 51 developers at Pivotal and a Broad Survey of 523 developers".
- Quotes (PDF p. 4): "This is a blocking step for developers, because they do not want to accept the changeset until they can be certain that it will not break the build. If this blocking step becomes too long, it reduces developers' productivity."
- Survey result with a citation: "Fowler [14] suggests most projects should try to follow the XP guideline of a 10-minute build. When we asked our Broad Survey participants what is the maximum acceptable time for a CI build to take, the most common answer was also 10 minutes, as shown in Figure 1." Table 2: "B2 Overly long build times 38% 50%" (Broad, Focused).
- One interviewee's own three-level scheme (S9, PDF p. 4): "My favorite way of thinking about build time is basically, you have tea time, lunch time, or bedtime. Your builds should run in like, 5-ish minutes, however long it takes to go get a cup of coffee, or in 40 minutes to 1.5 hours, however long it takes to go get lunch, or in 8-ish hours, however long it takes to go and come back the next day."

### C2. Ghaleb, da Costa and Zou 2019
- Citation as printed: Taher Ahmed Ghaleb et al., "An Empirical Study of the Long Duration of Continuous Integration Builds", Empirical Software Engineering, February 2019, DOI 10.1007/s10664-019-09695-9 (author copy).
- URL: `https://danielcalencar.github.io/papers/EMSE2019-Taher.pdf`
- SHA-256: `28e641710a17d2f9b1f7561eb3490d76f32cf9646af3c5c76102a10cd4191e3b`
- Local: `sources/hci-lit/ghaleb2019/ghaleb2019.pdf`
- Read: introduction and the first research question.
- How established: mining of build records; the 10-minute figure is a citation of others. PDF p. 3: "Recent user studies suggest that the most acceptable build duration is 10 minutes [11, 28]." Reference 11 is Brooks, "Team pace keeping build times down", AGILE Conference 2008 (not read); reference 28 is Hilton et al. 2017 (C1).
- Measured (PDF pp. 3 and 14): "our exploration of 104, 442 CI builds of 67 projects reveals that 84% of CI builds last more than the acceptable 10 minutes duration"; "over 40% of the builds in our dataset took over 30 minutes to run. We also observe that only 16% of the builds in our dataset have durations under 10 minutes."
- The cost, stated without measurement (PDF p. 3): "long build durations generate a negative overhead to the software development process, since developers would need to wait for a long time before engaging in other development activities".

### C3. Meyer, Fritz, Murphy and Zimmermann 2014
- Citation as printed: André N. Meyer, Thomas Fritz, Gail C. Murphy, Thomas Zimmermann, "Software Developers' Perceptions of Productivity" (FSE 2014 per the file name; venue not printed on the pages read).
- URL: `https://www.microsoft.com/en-us/research/wp-content/uploads/2016/02/meyer-fse-2014.pdf`
- SHA-256: `949c0f8986495585b1a4b72c423c9479897540dd1b07b8adfbb0b30ab6e5fce3`
- Local: `sources/hci-lit/meyer2014/meyer2014.pdf`
- Read: abstract and the passages on waiting.
- How established: "a survey with 379 professional software developers" and "an observational study with 11 professional software developers".
- Quotes (PDF pp. 7–9): "The participants also mentioned that task switches occurred when they were blocked themselves or waiting, such as waiting for a build to finish. In these cases, the participants mentioned that switching to email, code reviews, or other small tasks can help increase their productivity." … "Developers also adapt to waiting times, such as waiting for builds to complete, by performing low cost switches to tasks on which they could make progress." … "Participants in our observational study clearly stated that quick context switches to perform such a task, as reading email while waiting for a build, did not impact productivity but switches that require a change in thinking are most costly and do impact productivity."
- No build duration or threshold is given.

### C4. Chattopadhyay, Nelson, Ramirez Gonzalez, Leon and others 2019
- Citation as printed: Souti Chattopadhyay, Nicholas Nelson, Yenifer Ramirez Gonzalez, Annel Amelia Leon, et al., "Latent Patterns in Activities: A Field Study of How Developers Manage Context", 2019 IEEE/ACM 41st International Conference on Software Engineering (ICSE).
- URL: `https://epiclab.github.io/publications/icse19-chattopadhyay.pdf`
- SHA-256: `5f51b87a0709b79fa294a343c16c0283f8c7c628d3e48ad7ab4719eb98e93044`
- Local: `sources/hci-lit/chattopadhyay2019/chattopadhyay2019.pdf`
- Read: the passages on waiting only. How established: field observation of developers at one startup; the number of participants was not confirmed in the text read.
- Quotes (PDF pp. 6–7): "Concurrent Pattern: Developers occasionally work concurrently towards one subgoal, while waiting on a process relating to a different subgoal (e.g. builds, tests, code reviews)." … "While waiting for the build to finish, he began searching and reading documentation about a specific query API (Subgoal 2). When the build finished with an error notification, he switched back to the build configuration and made additional changes and triggered a new build (Subgoal 1). Instead of waiting for the build, P5 again returned to reading documentation". … "As P6 said: "[I will use the Concurrent pattern] if one of my tasks involves a lot of waiting or downtime.""
- No durations are given.

### C5. Jaspan and Green 2023 — full text NOT read
- Citation from the publisher page: Ciera Jaspan and Collin Green, "Developer Productivity for Humans, Part 4: Build Latency, Predictability, and Developer Productivity", IEEE Software 40 (2023), pp. 25–29. The article is behind the IEEE paywall.
- Abstract, from the Google Research page: "In this article, we explore how developers react to build latency, both in terms of the absolute speed and in terms of the predictability of their builds."
  - URL: `https://research.google/pubs/developer-productivity-for-humans-part-4-build-latency-predictability-and-developer-productivity/`
  - SHA-256: `82923db032756133df8dd9b3dad17120e26901f1725d87ee7c7c152b1293ac09`
  - Local: `sources/hci-lit/jaspan2023/pubpage.html`
- A secondary account, a vendor newsletter summarising the article (the sentences in quotation marks inside it are presented by the newsletter as quotes from the article; I could not check them):
  - URL: `https://newsletter.getdx.com/p/build-times-and-developer-productivity`
  - SHA-256: `f441776d81f97411319e0f2d709ff41fa71a377c105fab0e7f8b4a1e4e8c4cf3`
  - Local: `sources/hci-lit/jaspan2023-getdx/newsletter.html`
  - The newsletter's words: "The authors initially thought that they would find a "magic number," such as "if the build takes less than 𝑥 seconds, developers are more likely to stay on task." However, they did not discover a specific magic number."
  - The newsletter's words: "This study revealed that developers decide whether to go off task and what to work on based on how much time they think the build will take, not how much time they actually have. For example, if a developer thinks a build will take 60 minutes, they might go get lunch. If they think it will take a few minutes, they might go do a short code review."
  - Presented by the newsletter as a quote from the article: "Every change to build latency can increase the likelihood of developers staying on task, although if there are longer build latencies, one would need a proportionally larger change to see an impact."
- This is the one source found that reportedly measures when developers leave a running build. It needs the primary text before anything rests on it.

---

## D. Response time and productivity

### D1. Doherty and Thadani 1982 (lead confirmed; it concerns interactive response time, not long-running operations)
- Citation as printed on the page: "The Economic Value of Rapid Response Time. This paper was published in November, 1982 and was written by: Walter J. Doherty … Ahrvind J. Thadani" (IBM web republication; the body also spells the second author "Arvind J. Thadhani").
- URL: `https://web.archive.org/web/2008id_/http://www.vm.ibm.com/devpages/jelliott/evrrt.html` (the live URL returns 404)
- SHA-256: `887d366b24fbb841de5f4ce4021f652211bc3ef202724beb2fd19d155cab55f6`
- Local: `sources/hci-lit/doherty1982-wayback/evrrt-2008.html`
- Read: the first half of the page; the figures were not fetched. How established: a vendor brief reporting IBM's own measurements and case studies.
- Quotes: "In fact, at one time it was thought that a relatively slow response, up to two seconds, was acceptable because the person was thinking about the next task. Research on rapid response time now indicates that this earlier theory is not borne out by the facts: productivity increases in more than direct proportion to a decrease in response time."
- "with system response of three seconds, Thadhani found that a programmer executes about 180 transactions per hour. But, bring system response time down to 0.3 seconds and the number of transactions the programmer can execute in an hour jumps to 371, an increase of 106 percent. Put another way, a reduction of 2.7 seconds in system response saves 10.3 seconds of the user's time".
- Quoting Doherty and Kelisky 1979: "...each second of system response degradation leads to a similar degradation added to the user's time for the following [command]. This phenomenon seems to be related to an individual's attention span."
- National Institutes of Health case: "With 390 users, the computer response time had deteriorated to an average of 4 seconds and the time to complete an average task had increased 50%, from 32 minutes to 48 minutes".

---

## E. Self-interruption triggered by a wait — only a secondary account obtained

- Jin and Dabbish, "Self-interruption on the computer: a typology of discretionary task interleaving", CHI 2009: no open copy found; NOT read.
- Described in Adler and Benbunan-Fich 2013. Citation as printed: Rachel F. Adler, Raquel Benbunan-Fich, "Self-interruptions in discretionary multitasking", Computers in Human Behavior 29 (2013) 1441–1449.
  - URL: `https://interruptions.net/literature/Adler-ComputHumBehav13.pdf`
  - SHA-256: `78a39b4761d6b2cb98f2c91979cdba58df109ff62d307cdac5edfa79caf05f10`
  - Local: `sources/hci-lit/adler2013/adler2013.pdf`
  - Read: the passage only. Printed p. 1442, describing situational conditions for a self-interruption in the earlier typology: "Such conditions include an adjustment of the workload, a trigger idea that leads to a different task, an inquiry to retrieve information needed to proceed with the present task, or a wait that induces the person to fill up downtime until a task underway can be continued."
- Also cited in Cai et al. 2017 (B7) for users who overestimate a wait.

---

## F. Not obtained, not read, and searches that found nothing

Probably-held sources not fetched in this run, and therefore not reported: Deber et al. CHI 2015; González and Mark CHI 2004 (seen only as cited in Katidioti and Taatgen 2014: "modern office workers switch between tasks often, on average every 3 min in a study by Gonzalez and Mark (2004)"); Mark et al. CHI 2005; Czerwinski et al. CHI 2004.

Leads not obtained:
- Seow, Designing and Engineering Time, Chapter 4 "Responsiveness": the O'Reilly page returned 403. The class boundaries in A4 come from the author's own article.
- Nah, AMCIS 2003 conference version: 403 at core.ac.uk and at aisel.aisnet.org; the SMU repository answered with a bot check. The journal manuscript (B1) was read instead.
- Jaspan and Green 2023: paywalled (C5).
- Jin and Dabbish 2009: no open copy (E).
- Dabrowski and Munson 2011, "40 years of searching for the best computer system response time", Interacting with Computers 23(5): no open copy found.
- Conn 1995, "Time affordances" (CHI '95): two guessed proceedings URLs returned 404; the search listing gives the title as "Time Affordances: The Time Factor in Diagnostic Usability Heuristics". Not read.
- Krishnan and Sitaraman 2012 (abandonment of video against start-up delay): three hosts failed (two timeouts, one 403). Not read; the figures in my search query were from memory and are unconfirmed.
- Bhatti, Bouch and Kuchinsky, "Integrating user-perceived quality into Web server design": 403.
- Liu and Heer 2014 (interactive latency in visual analysis): guessed URL 404; not pursued.
- Not open, not read, known here only through citing sources: Card, Moran and Newell 1983; Newell 1990 (the sources of Card et al.'s 1 s and 10 s constants); O'Hara and Payne 1999; Ramsay, Barbesi and Preece 1998; Hoxmeier and DiCesare 2000; Brooks 2008; Fowler's 10-minute build guideline; Doherty and Kelisky 1979; Thadhani 1981.

Searches that found nothing:
- A study that measures, in seconds or minutes, how long a user watches a running export, download or install before switching away: none found. The nearest are the Hurter survey (self-report, A8), Gould et al. (lockouts up to 10 seconds, B5) and Katidioti and Taatgen (one 3-second delay, B6).
- A build-latency threshold at which developers go off task: none found; the only account (C5, secondary) says no threshold was found.
- Studies of tab or window switching during page loads with a time threshold: the search surfaced Huang and White 2010 and Dubroy and Balakrishnan 2010 (neither fetched); the search summaries report no threshold.
- An empirically derived taxonomy with boundaries at minutes and hours for operations left running: none found. Boundaries above about one minute appear only as an author's guess (Miller: "a minute or two", "delays of minutes", "less than five minutes"), an interviewee's remark (Hilton's S9: about 5 minutes, 40 minutes to 1.5 hours, about 8 hours), a survey mode (Hilton: 10 minutes), a design-space remark (Cai et al.: hour-long waits are "activities in and of themselves"), and a standard's table (ITU-T G.1010: "Acceptable < 60 s" for bulk data).

Fetched and found off-topic or empty for these questions:
- Dabbish, Mark and González 2011 (`sources/hci-lit/dabbish2011/dabbish2011.pdf`, SHA-256 `cf8dc98ea2705e9351d104fb5a8b7b4bd571a2dd3fe85cd9d667df2adb643050`): the word "wait" does not occur in the extracted text.
- Weber, Haering and Thomaschke, "Improving the Human–Computer Dialogue With Increased Temporal Predictability" (`sources/hci-lit/regensburg29640/regensburg29640.pdf`, SHA-256 `43438c3fb373fd4286fc85eed5231e52221336c53a6fa33c07382fae79324ff1`): about variability of short response times; not analysed.
- arXiv 2401.03751, "How Participants Respond to Computer Delays" (`sources/hci-lit/arxiv-2401.03751/arxiv240103751.pdf`, SHA-256 `0d1229c171931340c1bb8e633f797be4dbc799056532820b3be628a176d64277`): about timing error in reaction-time experiments; off-topic.
- A second Miller 1968 scan (`sources/hci-lit/miller1968/miller1968.pdf`, SHA-256 `ea3e15a6fea34d7e6ae3e19414c0c4df9386271418d82c2acc4ad32aeacb9a10`): 8 pages, no text layer, incomplete; not used.
- The other directories under `sources/hci-lit/` (`nah2003-amcis`, `nah2004-smu`, `nah2004-sighci`, `seow2008-informit`, `seow2008-oreilly`, `doherty1982`, `dabrowski2011-core`, `conn1995`, `liu-heer-2014`, `krishnan2012`, `bhatti2000-www9`, `bouch2000-secondary`, `jaspan2023-getdx/getdx.html`, `gould2016/eprint.html`, `doherty1982-wayback/evrrt.html`) hold error pages, bot-check pages or redirects, not the documents.
