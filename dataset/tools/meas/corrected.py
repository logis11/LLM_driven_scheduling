"""What the library states of each entry 13.3 corrected (the 13.3 spec, decisions 9, 16 and 26): the 13.2 audit's
verdict the correction answers, what the compiler reads in its place, and the 13.3 changelog's numbers
(`_dev/research/jioh/task-13.3-the-correction/changelog.md`). The fold-ins write the measured entries' text from it
(campaign/fold_in.py, desktop/fold_in.py, session/fold_in.py); the entries no fold-in writes carry it as written in
dataset/archetypes.yaml; tests/test_meas.py checks that every corrected entry's scope and notes carry it.

  notes(aid)   the statement that opens the entry's notes: the verdict, what the compiler reads, the numbers, the
               pooled tables marked as not compiled (decision 16), what the entry's replay states beside them and, for
               an interactive entry, the limit on a reply from outside the tree (decision 9); the notes that follow it
               state the pooled model
  scope(aid)   the sentence that closes the entry's scope: the numbers and the verdict
"""

AUDIT = "13.2's audit (`_dev/docs/audit/jioh/2026-11-29-the-foreground-model-audit.md`)"

WINDOW_RULE = ("the window rule's two defects, each keystroke's run drawn independently of the gap after it (W1) and a "
               "window's bursts of the input-serving thread joined into one run (W2)")

# entry -> (the verdict as the scope names it, the verdict with its basis, what the compiler reads, changelog numbers)
CORRECTED = {
    "code-editor": (
        "defect, with the window rule's defects W1 and W2",
        "defect — of the 84–93 ms of tree CPU charged per keystroke, the renderer's main thread, the input-serving "
        f"thread, does about 20 ms — with {WINDOW_RULE}",
        "one task per recorded thread, each its own stream from a seed-drawn pooled repeat, the recordings joined at "
        "quiescent points; a keystroke's chain from the X server's wake of the main process's main thread to the "
        "renderer's main thread's service on `input:` channels, a hop the record does not show placed on the recorded "
        "path, every other wake at its recorded time",
        "D1–D4, D8–D10, D12, D14, D17, D19, D41"),
    "office-writer": (
        "faithful in its merge, with the window rule's defects W1 and W2",
        f"faithful in its merge — one thread holds 99.97 % of each keystroke window's CPU — with {WINDOW_RULE}",
        "one task per recorded thread, each its own stream from a seed-drawn pooled repeat, the recordings joined at "
        "quiescent points, a task arriving mid-file first replaying a pooled launch; the main thread's keystrokes on "
        "`input:` channels, every other wake at its recorded time",
        "D1–D4, D8–D10, D12–D14, D16, D17, D19, D21, D24, D41"),
    "mail-client": (
        "defect, small",
        "defect, small — about half of each keystroke window's CPU is the rendering threads', which the main thread "
        "does not wait for",
        "one task per recorded thread, each its own stream from a seed-drawn pooled repeat, the recordings joined at "
        "quiescent points, a task arriving mid-file first replaying a pooled launch, a send one recorded send; the main "
        "thread's keystrokes on `input:` channels and the send's injected events on `app:` channels, every other wake "
        "at its recorded time",
        "D1–D4, D8–D10, D12–D19, D24, D41"),
    "web-browser": (
        "defect, small",
        "defect, small — the GPU process's compositing is 28–31 % of each keystroke window and is not waited for, and "
        "the renderer's main thread does 1.5 ms of the 4.3–4.6 ms charged",
        "one task per recorded thread, each its own stream from a seed-drawn pooled repeat, the recordings joined at "
        "quiescent points, a task arriving mid-file first replaying a pooled launch, a page load one recorded page "
        "load; a keystroke's chain from the browser's main thread to the typed-into page's renderer main thread on "
        "`input:` channels, every other wake at its recorded time",
        "D1–D4, D8–D10, D12–D19, D24, D41"),
    "image-editor": (
        "faithful for the input-serving thread, defect in the plug-in's rows",
        "faithful for the input-serving thread, which does 99.96 % of the filter's CPU, and defect in the plug-in's "
        "rows — the merge made `script-fu`'s wakes, about 28 an operation, rows of `app_latency`, each queued behind "
        "the filter",
        "one task per recorded thread, each its own stream from a seed-drawn pooled repeat, the recordings joined at "
        "quiescent points, an unsharp mask one recorded filter; the measurement's injected events and the main "
        "thread's timer-started runs on `app:` channels, every other wake at its recorded time",
        "D1–D3, D9, D10, D12, D14–D19, D21, D41"),
    "video-editor": (
        "defect in the preview render",
        "defect in the preview render — the separate `kdenlive_render` process holds 94.7 % of the operation's CPU, "
        "and the merge made the render's and the X reader's wakes rows of the editor's term",
        "one task per recorded thread, each its own stream from a seed-drawn pooled repeat, the recordings joined at "
        "quiescent points, a task arriving mid-file first replaying a pooled launch, a preview render one recorded "
        "render with `kdenlive_render` its own process; the injected events' chains from Qt's X-event reader to the "
        "GUI's main thread on `app:` channels, every other wake at its recorded time",
        "D1–D3, D9, D10, D12–D21, D24, D35, D36, D41"),
    "video-call": (
        "defect",
        "defect — the merged periodic job carried the whole tree's CPU, 97 % of it other threads', where the real "
        "audio thread stays on its 10 ms grid",
        "one task per recorded thread, each its own stream from a seed-drawn pooled repeat, a task arriving mid-file "
        "first replaying a pooled launch, the call opened in the running browser; the job one cycle of the audio "
        "service's `AudioWorkerThre`, each cycle start a wait on `cycle:` ended at its recorded time, every other wake "
        "at its recorded time",
        "D1, D2, D9, D12–D14, D16, D22, D24, D26, D41"),
    "video-player": (
        "defect",
        "defect — the merged job ran each cycle's CPU in one block at the tick, where the real tree works in 8–10 "
        "stretches over the 33 ms cycle",
        "one task per recorded thread, each its own stream from a seed-drawn pooled repeat, a task arriving mid-file "
        "first replaying a pooled launch; the job one cycle of the video output thread `vo`, from each frame's timer "
        "wake, a wait on `cycle:` ended at its recorded time, every other wake at its recorded time",
        "D1, D2, D9, D12–D14, D16, D21–D24, D41"),
    "audio-player": (
        "defect in demand at once only",
        "defect in demand at once only — two or more threads runnable in 43–45 % of its runnable time",
        "one task per recorded thread, each its own stream from a seed-drawn pooled repeat, a task arriving mid-file "
        "first replaying a pooled launch; the job one cycle of the audio output thread `ao`, each cycle start a wait "
        "on `cycle:` ended at its recorded time, every other wake at its recorded time",
        "D1, D2, D9, D12–D14, D16, D21, D22, D24, D41"),
    "chat-client": (
        "defect",
        "defect — two or more threads runnable in 40–41 % of its runnable time, its busy stretches chains of threads "
        "waking each other",
        "one task per recorded thread, each its own stream from a seed-drawn pooled repeat, its idle phase over its "
        "lifetime, a task arriving mid-file first replaying a pooled launch, every wake at its recorded time",
        "D1, D2, D9, D12–D14, D16, D24, D27, D41"),
    "game-client": (
        "defect in demand at once only",
        "defect in demand at once only — two or more threads runnable in 15 % of its steady phase",
        "one task per recorded thread, each its own stream from a seed-drawn pooled repeat, its shown phase over its "
        "lifetime, a task arriving mid-file first replaying a pooled launch, every wake at its recorded time; the "
        "focus names the `steam` client process",
        "D1, D2, D9, D12–D14, D16, D24, D27, D28, D41"),
    "compositor-shell": (
        "defect, tiny in CPU",
        "defect, tiny in CPU — the main thread's wakes of its four JS helper threads were not carried",
        "one task per recorded thread — the main thread, `gmain` and the four `JS Helper` threads — each its own "
        "stream from a seed-drawn pooled repeat, its steady phase over its lifetime, every wake at its recorded time, "
        "the main thread's wakes of its helpers among them",
        "D1, D2, D9, D12, D14, D16, D27, D41"),
}

# the batch entries (the 13.3 spec, decision 9; changelog D29–D31), whose text no fold-in writes: dataset/archetypes.yaml
# carries it as notes() and scope() give it
BATCH_READS = ("one task per recorded thread of one seed-drawn pooled repeat of the job, a recorded wake between two "
               "threads of the job a `WAKE`, every other block a sleep of its recorded length, zero where the recorded "
               "wake falls before the recorded switch-out, each thread exiting after its last run; `total_work` whole "
               "replays the repeat whole, a fraction of whole or a duration cuts it in the record's order; the job's "
               "terms its instance's")
STEAMCMD_READS = ("SteamCMD's untraced install as its recording holds it: one task per recorded thread of one "
                  "seed-drawn pooled repeat of the job, a recorded wake between two threads of the job a `WAKE`, every "
                  "other block ending at its recorded time from the job's arrival, each thread exiting after its last "
                  "run; `total_work` whole replays the repeat whole, a fraction of whole or a duration cuts it in the "
                  "record's order; the job's terms its instance's")
STEAMCMD_VERDICT = ("defect — two or more threads runnable in 93–94 % of busy time (mean 2.65), where the merged task "
                    "asked for one")
CORRECTED.update({
    "cpu-batch": (
        "defect in the `kdenlive_render` binding, faithful in the `python3` binding",
        "defect in the `kdenlive_render` binding — two or more threads runnable for 48 % of the span, about 30 % of "
        "its CPU in threads blocking every 2–5 ms, which the one stream joined into runs of seconds — and faithful in "
        "the `python3` binding",
        "for a task binding `kdenlive_render`, " + BATCH_READS,
        "D9, D29–D31, D33, D34"),
    "video-transcoder": (
        "defect",
        "defect — two or more threads runnable for 94 % of the span (mean 2.6), 25 % of the CPU past a 100 ms slice per "
        "thread against at least 99.7 % in the stream",
        BATCH_READS,
        "D9, D29–D31, D33, D34"),
    "file-archiver": (
        "defect",
        "defect — four or more threads runnable for 97 % of the span (mean 5.3), where the compiled task was one 6 s "
        "RUN",
        BATCH_READS,
        "D9, D29–D31, D33"),
    "incremental-backup": (
        "defect",
        "defect — two or more threads runnable in 89–90 % of busy time, the real threads running 47.6–48.0 % of their "
        "CPU past the 10 ms slice against the compiled task's 98.1–98.5 %",
        BATCH_READS,
        "D9, D29–D31, D33, D34"),
    "game-download": ("defect", STEAMCMD_VERDICT, STEAMCMD_READS, "D9, D29–D33, D37"),
    "game-download-idle": ("defect", STEAMCMD_VERDICT, STEAMCMD_READS, "D9, D29–D33, D37"),
})

# where an entry's tables are not all left uncompiled, what its notes and scope say in place of the plain statement
TABLES_STATED = {
    "cpu-batch": ("Its `kdenlive_render_run` and `kdenlive_render_block` tables describe the pooled repeats and are not "
                  "compiled; its `python3` binding compiles from its pattern and its `python3` tables as before (the "
                  "13.3 spec, decision 16)."),
}
SCOPE_STATED = {
    "cpu-batch": ("the `kdenlive_render` binding replays its recorded threads, its values above describing the pooled "
                  "repeats and not compiled (the 13.3 spec, decision 16); the `python3` binding compiles from its "
                  "values as before"),
}

# the game chain, no measured tree: corrected in its wiring, valued from the literature as before (decision 2)
GAME_CHAIN = (f"13.3, the correction answering {AUDIT}, whose verdict on the entry is unsettled — valued from the "
              "literature, not measured, and the compiler running the source's four parallel task workers one after "
              "another: the four workers fan out from wineserver and join at `dxvk-cs`, each waking it on its own "
              "`event:` channel, as slide 16 of `lavd-ossna24` draws (the 13.3 spec, decision 2; 13.3 changelog D38); "
              "no value changed. Unsettled, a stated limit for the third RQ0 gate spec (the 13.3 spec, decision 27; "
              "13.2's audit, open measurement 7): which of the game's threads are runnable together within a frame, the "
              "about 40,400 wakes into `dxvk-cs` from the four workers against its 30,970 out, and what wakes the "
              "workers.")

INTERACTIVE = {"code-editor", "office-writer", "mail-client", "web-browser", "image-editor", "video-editor"}

LIMIT = ("Limit (the 13.3 spec, decision 9): a wake from outside the tree keeps its recorded time, so a reply from "
         "outside arrives at its recorded time even where the thread that asked was delayed.")


# what follows the statement where the notes after it are not the pooled model alone
CLOSING = {
    "cpu-batch": "The tables' model, as the `python3` binding compiles it and as the `kdenlive_render` binding was "
                 "compiled before 13.3:",
}


def notes(aid, extra="", closing=True):
    """The statement that opens a corrected entry's notes; `extra` what the entry's replay states beside it; `closing`
    false where the statement closes the notes instead (`game-download-idle`, whose notes are its own class's)."""
    _short, verdict, reads, numbers = CORRECTED[aid]
    text = (f"13.3, the correction answering {AUDIT}, whose verdict on the entry is {verdict}: the compiler reads the "
            f"entry's recorded threads, the `threads` param — {reads} (13.3 changelog {numbers}). ")
    text += TABLES_STATED.get(aid, "Its pattern and its other params describe the pooled repeats and are not compiled "
                                   "(the 13.3 spec, decision 16).")
    if extra:
        text += " " + extra
    if aid in INTERACTIVE:
        text += " " + LIMIT
    return text + (" " + CLOSING.get(aid, "The pooled model, as compiled before 13.3:") if closing else "")


def scope(aid):
    """The sentence that closes a corrected entry's scope."""
    short, _verdict, _reads, numbers = CORRECTED[aid]
    if aid in SCOPE_STATED:
        return (f"Corrected in 13.3 (13.3 changelog {numbers}): {SCOPE_STATED[aid]}; 13.2's audit gave the merge the "
                f"verdict {short}.")
    return (f"Corrected in 13.3 (13.3 changelog {numbers}): the entry replays its recorded threads; 13.2's audit gave "
            f"its merge the verdict {short}. The values above describe the pooled repeats and are not compiled (the "
            f"13.3 spec, decision 16).")


# the input-serving thread's per-keystroke table (decision 16)
INPUT_RUN = ("      # 13.3: the tree's CPU per keystroke by the window rule (9.5 D13), not the input-serving thread's; not "
             "compiled (the 13.3 spec, decision 16)")
