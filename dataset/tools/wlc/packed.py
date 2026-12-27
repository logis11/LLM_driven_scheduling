"""The recorded phases in a form that is read in place (14.9).

A per-thread stream (dataset/thread-streams.yaml) is one JSON document of every phase of a repeat; the compile reads
parts of one phase of it at a time, thousands of times over the dataset. The first read of a stream writes each of its
phases beside the streams, in dataset/threads/packed/: `<stream>.<phase>.runs`, the runs as arrays, which every later
read maps into memory, and `<stream>.<phase>`, everything else of the phase. The packed files name the stream's
SHA-256 they were made from and the form they are written in, and are made again where either differs. They hold what
the stream holds and are never the record.
"""

import array
import bisect
import gzip
import hashlib
import json
import marshal
import mmap
import operator
import os
import pathlib
import sys

FORM = (3, sys.version_info[:2], sys.byteorder)


class Sends:
    """The wakes a thread's runs make, `[offset, thread, run]` each, held as arrays in the runs' order."""
    __slots__ = ("run", "off", "rt", "rr")

    def __init__(self, run, off, rt, rr):
        self.run, self.off, self.rt, self.rr = run, off, rt, rr

    @classmethod
    def of(cls, runs):
        flat = [(j, *send) for j, r in enumerate(runs) for send in r[4]]
        return cls(*(array.array("q", (f[k] for f in flat)) for k in range(4)))

    def get(self, j):
        k = bisect.bisect_left(self.run, j)
        out = []
        while k < len(self.run) and self.run[k] == j:
            out.append([self.off[k], self.rt[k], self.rr[k]])
            k += 1
        return out

    def __iter__(self):
        """Every one, as (run, offset, thread, run)."""
        return zip(self.run, self.off, self.rt, self.rr)


class Runs:
    """A thread's runs, `[ready, t_in, cpu, from, sends(, block)]` each, held as arrays."""
    __slots__ = ("ready", "t_in", "cpu", "frm", "kinds", "sends", "block")

    def __init__(self, ready, t_in, cpu, frm, kinds, sends, block):
        self.ready, self.t_in, self.cpu, self.frm = ready, t_in, cpu, frm
        self.kinds, self.sends, self.block = kinds, sends, block

    @classmethod
    def of(cls, runs, kinds):
        q = lambda k: array.array("q", (r[k] for r in runs))
        code = array.array("q")
        for r in runs:
            if isinstance(r[3], int):
                code.append(r[3])
            else:
                if r[3] not in kinds:
                    kinds.append(r[3])
                code.append(-1 - kinds.index(r[3]))
        return cls(q(0), q(1), q(2), code, kinds, Sends.of(runs), q(5) if runs and len(runs[0]) > 5 else None)

    def __len__(self):
        return len(self.ready)

    def waker(self, j):
        f = self.frm[j]
        return f if f >= 0 else self.kinds[-1 - f]

    def __getitem__(self, j):
        if isinstance(j, slice):
            return [self[k] for k in range(*j.indices(len(self)))]
        run = [self.ready[j], self.t_in[j], self.cpu[j], self.waker(j), self.sends.get(j if j >= 0 else j + len(self))]
        return run if self.block is None else run + [self.block[j]]

    def __iter__(self):
        return (self[j] for j in range(len(self)))


def as_runs(runs):
    return runs if isinstance(runs, Runs) else Runs.of(runs, [])


def in_order(ready):
    return all(map(operator.le, ready, ready[1:]))


class Busy:
    """A phase's busy stretches, `[from, to]` each, held as arrays."""
    __slots__ = ("starts", "ends")

    def __init__(self, starts, ends):
        self.starts, self.ends = starts, ends

    def __len__(self):
        return len(self.starts)

    def __getitem__(self, i):
        return self.starts[i], self.ends[i]


class Stream:
    """A stream's document, its phases read as they are asked for: `Stream(path, sha256)["phases"][name]`."""
    phases = {}   # (path, phase) -> the phase

    def __init__(self, path, sha256):
        self.path, self.sha256 = path, sha256

    def __getitem__(self, key):
        if key != "phases":
            raise KeyError(key)
        return _Phases(self)


class _Phases:
    def __init__(self, stream):
        self.stream = stream

    def __getitem__(self, name):
        s = self.stream
        key = (str(s.path), name)
        if key not in Stream.phases:
            packed = s.path.parent / "packed" / f"{s.path.name.removesuffix('.json.gz')}.{name}"
            phase = _read(packed, s.sha256)
            if phase is None:
                _write_all(s, packed.parent)
                phase = _read(packed, s.sha256)
            if phase is None:
                raise KeyError(name)
            Stream.phases[key] = phase
        return Stream.phases[key]


def _mapped(path):
    """The file's 64-bit integers, read in place."""
    with open(path, "rb") as f:
        size = os.fstat(f.fileno()).st_size
        return memoryview(mmap.mmap(f.fileno(), 0, access=mmap.ACCESS_READ)).cast("q") if size else array.array("q")


def _read(path, sha256):
    try:
        form, sha, kinds, phase, busy, layout = marshal.loads(path.read_bytes())
        if form != FORM or sha != sha256:
            return None
        values = _mapped(f"{path}.runs")
    except (OSError, ValueError, EOFError, TypeError):
        return None
    if len(values) != layout["values"]:
        return None
    at = 0

    def take(n):
        nonlocal at
        at += n
        return values[at - n:at]
    phase["busy"] = Busy(take(busy), take(busy))
    threads = []
    for t, (n, sends, blocks, _ordered) in zip(phase["threads"], layout["threads"]):
        ready, t_in, cpu, frm = (take(n) for _ in range(4))
        block = take(n) if blocks else None
        threads.append({**t, "runs": Runs(ready, t_in, cpu, frm, kinds, Sends(*(take(sends) for _ in range(4))), block)})
    phase["threads"] = threads
    phase["_ready"] = [t["runs"].ready if ordered else None for t, (_n, _s, _b, ordered) in zip(threads, layout["threads"])]
    phase["_packed"] = str(path)
    return phase


def _replace(path, data):
    path.parent.mkdir(exist_ok=True)
    tmp = path.with_name(f"{path.name}.{os.getpid()}")
    tmp.write_bytes(data)
    os.replace(tmp, path)


def _write_all(stream, folder):
    data = stream.path.read_bytes()
    if hashlib.sha256(data).hexdigest() != stream.sha256:
        raise ValueError(f"stream {stream.path.name} differs from its SHA-256 in dataset/thread-streams.yaml")
    for name, phase in json.loads(gzip.decompress(data))["phases"].items():
        kinds, layout = [], []
        busy = phase["busy"]
        values = array.array("q", [a for a, _b in busy]) + array.array("q", [b for _a, b in busy])
        for t in phase["threads"]:
            r = Runs.of(t["runs"], kinds)
            layout.append((len(r), len(r.sends.run), r.block is not None, in_order(r.ready)))
            for a in (r.ready, r.t_in, r.cpu, r.frm, r.block, r.sends.run, r.sends.off, r.sends.rt, r.sends.rr):
                if a is not None:
                    values += a
        packed = folder / f"{stream.path.name.removesuffix('.json.gz')}.{name}"
        _replace(packed.with_name(f"{packed.name}.runs"), values.tobytes())
        rest = {**{k: v for k, v in phase.items() if k != "busy"},
                "threads": [{k: v for k, v in t.items() if k != "runs"} for t in phase["threads"]]}
        _replace(packed, marshal.dumps((FORM, stream.sha256, kinds, rest, len(busy),
                                        {"values": len(values), "threads": layout})))


def kept(phase, name, make):
    """`make()`, integers read off the whole phase, kept beside its packed file under `name`."""
    base = phase.get("_packed")
    if base is None:
        return array.array("q", make())
    path = pathlib.Path(f"{base}.{name}")
    if not path.exists() or path.stat().st_mtime < os.stat(base).st_mtime:
        _replace(path, array.array("q", make()).tobytes())
    return _mapped(path)
