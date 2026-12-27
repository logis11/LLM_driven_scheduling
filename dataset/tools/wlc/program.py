"""A thread's program as its canonical JSON text (14.9).

A replayed thread's program is written as text as it is compiled and held deflated, and no op of it is held as an
object: the largest files hold tens of millions of ops. `Program` keeps beside the text what the canonical lints read
of it, taken as each op is written: how many of each op, the first and the last, the channels it waits on, the wakes
it sends and whether its `WAIT_UNTIL` times stand in order.

The k-th outside wait of a thread ends at the k-th of its outside wake times (13.3 D14), and where a slice's leaving
recording runs on past the next slice's start (D2) the two orders differ. So the text is held open from the first
wait whose time a later slice can still move: `settle(t)` closes everything before it, `t` the next slice's start,
before which no later wake falls.
"""

import bisect
import collections
import json
import zlib


def op_text(op):
    kind, channel = op["op"], op.get("channel")
    if kind == "WAIT":
        return '{"channel":"%s","op":"WAIT"}' % channel
    if kind == "WAKE" and channel is not None:
        return '{"channel":"%s","op":"WAKE","target":"%s"}' % (channel, op["target"])
    if kind == "SLEEP":
        return '{"op":"SLEEP","us":%d}' % op["us"]
    return json.dumps(op, sort_keys=True, separators=(",", ":"))


HELD = 1 << 18    # characters of closed text a program holds before it deflates them
BLOCK = 1 << 16   # runs written at once
_TIMED = '{"op":"WAIT_UNTIL","t":%d},{"op":"RUN","us":%d}'


class Program:
    __slots__ = ("deflated", "chunks", "held", "pieces", "at", "times", "ordered", "counts", "first", "last", "channels", "sent",
                 "until_first", "until_last", "until_in_order", "slept")

    def __init__(self):
        self.deflated = []                    # the text closed so far, deflated, and what of it is not yet
        self.chunks, self.held = [], 0
        self.pieces, self.at, self.times = [], [], []   # the open ops, which of them are WAIT_UNTILs, and their times
        self.ordered = True
        self.counts = collections.Counter()
        self.first = self.last = None
        self.channels, self.sent = set(), set()
        self.until_first = self.until_last = None
        self.until_in_order = True
        self.slept = 0                        # its SLEEPs, summed

    @classmethod
    def of(cls, ops):
        """A program compiled as a list of ops, written as text."""
        self = cls()
        for op in ops:
            if op["op"] == "WAIT_UNTIL":
                self.until(op["t"])
            elif op["op"] == "RUN":
                self.run(op["us"])
            else:
                self.add(op)
        self.settle()
        return self

    # ---- writing

    def add(self, op):
        """Any op but WAIT_UNTIL."""
        kind = op["op"]
        self.counts[kind] += 1
        if kind == "WAIT":
            self.channels.add(op["channel"])
        elif kind == "WAKE":
            self.sent.add((op["target"], op.get("channel")))
        elif kind == "SLEEP":
            self.slept += op["us"]
        self.pieces.append(op_text(op))

    def until(self, t):
        times = self.times
        if times and t < times[-1]:
            self.ordered = False
        self.at.append(len(self.pieces))
        times.append(t)
        self.pieces.append('{"op":"WAIT_UNTIL","t":%d}' % t)
        self.counts["WAIT_UNTIL"] += 1

    def run(self, us):
        self.pieces.append('{"op":"RUN","us":%d}' % us)
        self.counts["RUN"] += 1

    def timed_runs(self, times, cpus):
        """Waits that no later wake can move, each with its run, written at once: `times` in order and none before the
        last wait written; a run of no CPU is its wait alone."""
        self.settle()
        for lo in range(0, len(times), BLOCK):
            t, us = times[lo:lo + BLOCK], cpus[lo:lo + BLOCK]
            both = [0] * (2 * len(t))
            both[0::2], both[1::2] = t, us
            text = ",".join([_TIMED] * len(t)) % tuple(both)
            idle = us.count(0)
            if idle:
                text = text.replace(',{"op":"RUN","us":0}', "")
            self.counts["WAIT_UNTIL"] += len(t)
            self.counts["RUN"] += len(t) - idle
            if self.first is None:
                self.first = {"op": "WAIT_UNTIL", "t": t[0]}
            self.last = text[text.rindex('{"op"'):]
            if self.until_first is None:
                self.until_first = t[0]
            elif t[0] < self.until_last:
                self.until_in_order = False
            self.until_last = t[-1]
            self._close(text)

    def _close(self, text):
        self.chunks.append(text)
        self.held += len(text)
        if self.held >= HELD:
            self.deflated.append(zlib.compress(",".join(self.chunks).encode(), 1))
            self.chunks, self.held = [], 0

    def settle(self, t=None):
        """Close the text before the first wait whose time a wake at or after `t` can still move; all of it with none."""
        if not self.pieces:
            return
        if not self.ordered:
            self.times.sort()
            for i, v in zip(self.at, self.times):
                self.pieces[i] = '{"op":"WAIT_UNTIL","t":%d}' % v
            self.ordered = True
        m = len(self.times) if t is None else bisect.bisect_right(self.times, t)
        cut = len(self.pieces) if m == len(self.times) else self.at[m]
        if cut:
            if self.first is None:
                self.first = json.loads(self.pieces[0])
            self.last = self.pieces[cut - 1]
            self._close(",".join(self.pieces[:cut]))
        if m:
            if self.until_first is None:
                self.until_first = self.times[0]
            elif self.times[0] < self.until_last:
                self.until_in_order = False
            self.until_last = self.times[m - 1]
        self.pieces = self.pieces[cut:]
        self.at = [i - cut for i in self.at[m:]]
        self.times = self.times[m:]

    # ---- reading

    def parts(self):
        """The text of the JSON array as bytes, in pieces."""
        self.settle()
        yield b"["
        for i, c in enumerate(self.deflated):
            if i:
                yield b","
            yield zlib.decompress(c)
        if self.chunks:
            yield (b"," if self.deflated else b"") + ",".join(self.chunks).encode()
        yield b"]"

    def ends_with(self):
        self.settle()
        return json.loads(self.last) if self.last is not None else None

    def ops(self):
        return json.loads(b"".join(self.parts()))

    def sample(self):
        """One op of each kind the program holds, for the schema: every op of a kind is written in one form."""
        self.settle()
        out = []
        if self.counts["WAIT_UNTIL"]:
            out.append({"op": "WAIT_UNTIL", "t": self.until_first})
        if self.counts["RUN"]:
            out.append({"op": "RUN", "us": 1})
        out += [{"op": "WAIT", "channel": c} for c in sorted(self.channels)]
        out += [{"op": "WAKE", "target": t, **({"channel": c} if c is not None else {})}
                for t, c in sorted(self.sent, key=str)]
        if self.counts["SLEEP"]:
            out.append({"op": "SLEEP", "us": 0})
        if self.counts["EXIT"]:
            out.append({"op": "EXIT"})
        return out
