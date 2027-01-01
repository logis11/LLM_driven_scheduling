# K07 — review

2027-01-01. Read: `docs/daemon/catalogue-and-ground-truth-conditions.md` whole ("the new document" below), the diffs of `docs/daemon/llm-conditions.md` and `docs/daemon/combined-rule.md` against `docs-before-14.12` line by line, the log. Checked against `daemon/daemon.py`, `daemon/tools/conditions/`, the catalogue at `03ef03fb`, `dataset/build.index.json`, `dataset/desktop.yaml`, 26 of the 28 built files (the two above 400 MB left out), the desktop records' `argv`, and ananicy-cpp at `v1.2.0`, fetched again. The daemon was run in memory; nothing was written but this file. The simulator was not run.

## To mend before the commit

All four are in the new document.

1. **Line 83, "It puts every shell at -4."** Wrong against the catalogue and the files. The rule is on `bash` and a name is compared whole; the catalogue has no rule for `sh`. `/bin/sh /usr/lib/apt/apt.systemd.daily`, the package lists' own program, stays at 0 in the built files, as do the `/bin/sh` scripts under the unattended upgrade. Line 80 of the same document says the package lists get nothing.

2. **Line 85, "two entries' worth of work".** Three of the twenty entries: the typed `7z` archive is two, `archive-terminal` and `archive-editor` (`dataset/lists.yaml`), and the timer's module build is the third. The situation counts beside it are right. The count of two is also in `rule-vs-labels/README.md`, "What the tables show".

3. **Line 93, the applications with no rule of their own.** It names Thunderbird, GIMP and Kdenlive and leaves out Chrome's video call, which the document's own table (line 68) gives no rule. The call's first process, pid 2468 `/usr/bin/google-chrome` in `chrome-call--alone`, is a child of `gnome-shell` (pid 1706) like the three. By the paragraph's own inference it would start at -12, and with line 98 the audio service below it would be at -12 on such a machine, where the condition gives it -4. As the two paragraphs stand, a reader takes the call's processes to be at 0 there. The situations the inference touches are then 1,336, and 628 in the claim's shapes, not the log's 1,002 and 471.

4. **Lines 95 and 98, what ananicy-cpp would do with the joined lines, stated as fact.** "ananicy-cpp would find no rule for them" and "In the video call they do not" are inferences and are not marked, where line 93 marks its own. Two grounds are missing:
   - No call was opened on the recorded desktop (`dataset/lists.yaml`, `chrome-call`, `compared`). That the call's children write one string is carried over from the record of a Chrome tab. The log says so; the document does not.
   - The records show the line after the program has rewritten it. ananicy-cpp reads it when it hears of the process's start (`src/platform/linux/process.cpp:60`, `:154`; the event is the `exec`, `libananicycpp_bpf/src/ananicy_cpp.bpf.c:76`), when the arguments may still be apart. The conclusion probably stands for Chrome: its source, read on the main branch and not at the recorded version, starts a child as `/proc/self/exe` (`content/browser/child_process_host_impl.cc:75–79`), and the catalogue has no rule on `exe`. Neither the document nor `docs/references.md` holds this.

## Smaller

- **Lines 65–70, the table of applications.** Two helper processes are matched and not shown: Thunderbird's `crashhelper` and Chrome's `chrome_crashpad_handler`, both nice 16 and `SCHED_IDLE` (`BG_CPUIO`). The first has no thread in the files, the second one.
- **Line 95, the list of programs that write one string.** `avahi-daemon`, in the recorded session, is another. No rule matches it either way, so no value differs.
- **`llm-conditions.md` line 173, "weakest in the fifth and the sixth situation".** True by the ratios of the README of 2026-12-17. By right answers the sixth has 0 of 6, and the fifth ties the ninth at 5 of 6 (`answers-claude-nice.jsonl`). The sentence is the earlier text's; the correction now confirms it without saying by which count.

## What was checked and stands

**The two fixed documents.** Nothing fixed was changed.
- `combined-rule.md`: the header's date and one paragraph in §5. The rule, clauses, list, settings and §10 are as they were. The paragraph is true: one entry of `daemon/rules/names.yaml` has words, and the scheduled backup carries `policy: idle`, so the exception comes first.
- `llm-conditions.md`: the wording, the form, the rounds, the counts and the tables are as they were; `daemon/` has no change. The additions to §2, §3, §5, §6 and §7 agree with `llm.py`, `daemon.py` and `harness/metrics.md` §6 and §10.
- The dates: the situations and the key are of 2026-12-16 (README; `e1be91ff`, 19:21 that day); the reading by 4 steps is of 2026-12-17; the criteria were fixed on 2026-12-19, three days after the key. The nine trees hold 15, 14, 10, 17, 13, 12, 10, 12 and 12 processes. §9 enters the correction and §8 marks each place.

**The catalogue.** The commit and tag; the type values; one name with differing rules, `spectacle`; 59 of the session's 103 processes matched, 44 of them `Service` at nice 10; PipeWire from -11 to -12; each row of the jobs' table against `rule-vs-labels/`; no rule for `google-chrome`, `thunderbird-bin`, `gimp-2.10` or `kdenlive`; rules for `gimp` and `thunderbird`; `gpg` and `gpg-agent` the only names of children started mid-run with a rule.

**The fields.** Types resolved, the rules carry nice, `sched`, I/O class, I/O priority and, on three, an out-of-memory score. None carries `latency_nice` or `cgroup`.

**The time to apply a rule.** The document agrees with `docs/references.md`, `ananicy`: not established, and half a second is the longest wait on an empty queue (`src/worker.cpp:78`; `synchronized_queue.hpp:76–92`).

**The three differences from ananicy-cpp.**

| Difference | The condition | ananicy-cpp | Counts |
|---|---|---|---|
| the call's audio service | true: -4, the first process untouched | an inference, not marked (4 above) | 334 and 157, right |
| applications opened from the dock | true: 0, `gnome-shell` at -12 | an inference, marked; one application left out (3 above) | 1,002 and 471, right for the three named |
| the recorded names | true | nothing is claimed of CachyOS's names, and the document says they were not read | — |

600 and 224 of 2,809 situations are right.

**The ground truth and the Linux default.** As `daemon.py` has them. The index alone and the scheduled backup alone give a schedule with no entry. Tests hold all six other conditions off the labels; the two LLM conditions' is in `test_llm.py:194`, where the document names `test_daemon.py` alone.

**The log.** Its decision on L-51, the half second, is sound.

## For the main session

- **`docs/references.md`, `ananicy`**, does not hold the passages the new document cites at `src/worker.cpp:108–118` and `src/platform/linux/process.cpp:31`, `:265`. Read again at `v1.2.0`, they say what the document says. The log hands them to the references chunk.
- **`docs/research-claims.md` line 128** is a real mismatch, as the log says: "up to about half a second" is more than the source states, and no rule of the catalogue carries a latency nice or a cgroup.
- **The rest of K07's row** in the work list is not in this chunk's files and the log does not say who has it: the removal of `docs/daemon/daemon-guide.md`, and `harness/README.md` lines 35 and 45, which the survey found wrong against the code.
- Other files are changed in the tree by other chunks. Nothing shows that K07 touched any of them.

Not yet: 4 findings to mend before the chunk is committed.
