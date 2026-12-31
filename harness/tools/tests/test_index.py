"""What a file holds, read from the dataset's index — and every built file held to it (14.11 spec, decision 8)."""

import pytest

from conftest import BUILD, front, record_of
from harness import index as idx
from harness import primitives, reader


def test_the_works_of_a_file():
    record = record_of(front("chrome-call", "plays", archetypes=("video-call",), needs="chrome"),
                       [{"start": ["upgrade-terminal", "module-build-terminal"], "label": idx.WAITED},
                        {"start": ["index"], "label": idx.PUT_OFF}],
                       behind=[{"application": "chrome", "tasks": ["chrome", "chrome-tabs"], "archetypes": []}],
                       file_id="chrome-call--upgrade-terminal+module-build-terminal--index--alone")
    call, upgrade, index_job = record.works
    assert (call.key, call.kind, call.tasks) == ("app:chrome-call", idx.AUDIO, ("chrome-call", "chrome", "chrome-tabs"))
    assert (upgrade.key, upgrade.kind, upgrade.scored) == ("job:upgrade-terminal+module-build-terminal", idx.JOB, True)
    assert (index_job.label, index_job.scored) == (idx.PUT_OFF, False)
    assert record.scored() == [call, upgrade] and record.alone_id == record.id
    assert record.shape == "waited + put off, an application in front"


def test_a_thread_is_a_work_s_by_its_task_s_name():
    work = idx.Work(key="app:chrome", what="application", kind=idx.KEYSTROKE, tasks=("chrome", "chrome-tabs"))
    assert all(work.holds(t) for t in ("chrome", "chrome.t012", "chrome-tabs.3"))
    assert not any(work.holds(t) for t in ("chrome-call.t120", "chromex", "code.t001"))


def test_the_kind_of_measure_of_the_application_in_front():
    assert record_of(front("writer", "keys")).works[0].kind == idx.KEYSTROKE
    assert record_of(front("gimp", "pointer")).works[0].kind == idx.POINTER
    assert record_of(front("mpv-video", "plays", archetypes=("video-player",))).works[0].kind == idx.VIDEO
    with pytest.raises(idx.IndexError_, match="name no one cycle"):
        record_of(front("x", "plays", archetypes=("unknown",)))


def test_the_index_holds_every_file_and_every_work_a_kind(index):
    assert len(index) == 5618
    assert {w.kind for r in index.values() for w in r.works} == set(idx.KINDS)
    assert all(r.alone_id in index for r in index.values())
    assert sum(1 for r in index.values() if not r.scored()) == 2 * (6 + 19)   # only jobs that can be put off, none in front


BUILT = sorted(p.name[:-len(".workload.json")] for p in BUILD.glob("*.workload.json") if p.stat().st_size < 3e8)


@pytest.mark.parametrize("file_id", BUILT or [pytest.param("", marks=pytest.mark.skip(reason="no file is built"))])
def test_a_built_file_is_what_the_index_says_it_is(index, file_id):
    """Its jobs are the index's, entry for entry and label for label, each start one tree of processes; every thread
    is a work's or an application's open behind; the application in front holds the focus, and with none in front
    no application does."""
    record = index[file_id]
    info = reader.prepare(BUILD / f"{file_id}.workload.json", record)
    assert info.id == file_id
    assert sorted(g["entry"] for g in info.ground_truth) == sorted(e for job in record.jobs for e in job)
    labels = {g["entry"]: g["label"] for g in info.ground_truth}
    for work in record.works:
        if work.what == "job":
            assert {labels[e] for e in work.entries} == {work.label}
            primitives.job_pid(info, work)                      # the first entry's process is above the others'
    focused = {int(f["pid"]) for f in info.focus}
    behind = [idx.Work(key=a, what="application", kind="", tasks=tuple(t)) for a, t in _behind(file_id)]
    threads = [obj["id"] for what, obj, _text in reader.stream(BUILD / f"{file_id}.workload.json")
               if what == "event" and obj["op"] == "arrive"]
    assert all(any(w.holds(t) for w in (*record.works, *behind)) for t in threads)
    if record.front:
        key = f"app:{record.front['application']}"
        assert focused & set(info.app_pids[key])
        longest = max(info.focus, key=lambda f: f["t_end"] - f["t_start"])
        assert int(longest["pid"]) in info.app_pids[key]
    else:
        assert not any(focused & set(pids) for pids in info.app_pids.values())


def _behind(file_id):
    import json
    for rec in json.loads(idx.INDEX.read_text())["files"]:
        if rec["id"] == file_id:
            return [(a["application"], a["tasks"]) for a in rec["behind"]]
    return []
