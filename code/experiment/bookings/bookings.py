# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: experiment · a separate small program project on the constitution's math atoms, ordered by the owner on 13 Nov 2026 and widened by him on 21 Nov 2026. NON-GOAL: no offensive capability. Full declaration: SCOPE-STATEMENT.md. · SPDX-License-Identifier: GPL-3.0-or-later · Copyright (C) Kelvin Chau · see LICENSE and LICENSING.md
"""bookings.py - THE CALENDAR OF BOOKINGS AS ROWS (R-STORE, R-ID, R-VIEW). It holds only what is a calendar; the typed-line body is experiment/kit/typed_line.py.

Every datum is a row on the one list (base/store.py). The kept view (base/view.py) is fed each row as it is written; the program reads its
state from that view only. Every reading of a number, a place, a count or how two segments stand is a call of bookings/readings.py (R-ATOMS).
This file holds no comparison and no arithmetic operator (checked by experiment/kit/check_program.py).
"""
import os
import sys

sys.dont_write_bytecode = True

from base import atoms
from base import local_readings as L
from base import store as S
from base.view import View
from bookings import local_readings as LB
from bookings import readings

NAME = "bookings"
DEVICE = "keys"          # the device thing whose cell on FIELD holds each line as typed
FIELD = "line"
FORM = "bookings-form-1"
KIND_NAMES = ("day", "booking", "device", "field")
FIELD_NAMES = ("line", "name", "start", "stop", "reason")
DAY_START = 0
DAY_STOP = 24
HERE = os.path.dirname(os.path.abspath(__file__))
TABLE = S.read_table(os.path.join(HERE, "MEANINGS.tsv"))
WORDS = TABLE["WORDS"]
STANDS = TABLE["STANDS"]


class Refusal(ValueError):
    """A line that is refused: it writes its line report and one cell of the reason, and no booking."""


class Program:
    def __init__(self, store):
        self.store = store
        self.view = View()
        self.tick = 0
        self._genesis()

    # ---- the one way to write: a row on the list, then the kept view ----
    def _put(self, kind, a=None, b=None, c=None):
        row = self.store.append(self.tick, kind, a, b, c)
        self.view.apply(row)
        return row[0]

    def _thing(self, kind_id, holder_id, name=None):
        thing = self._put("BORN", kind_id, name)
        self._put("IN", thing, kind_id, "EM")
        self._put("IN", thing, holder_id, "EM")
        return thing

    def _cell(self, thing, field, value):
        return self._put("CELL", thing, field, str(value))

    def _genesis(self):
        """The beginning, at line 0: the kinds, the fields, the day with its two cells, the device keys."""
        self._put("SEAL", FORM, atoms.WORDS_SHA256, NAME)
        self.root = self._put("BORN", None, "bookings")
        self.k = {}
        for kind_name in KIND_NAMES:
            kind_id = self._put("BORN", None, kind_name)
            self._put("IN", kind_id, self.root, "EM")
            self.k[kind_name] = kind_id
        self.day = self._thing(self.k["day"], self.root)
        self.f = {}
        for field_name in FIELD_NAMES:
            self.f[field_name] = self._thing(self.k["field"], self.root, field_name)
        self._cell(self.day, self.f["start"], DAY_START)
        self._cell(self.day, self.f["stop"], DAY_STOP)
        self.keys = self._thing(self.k["device"], self.day, DEVICE)

    # ---- what the view says ----
    def over(self):
        return L.is_ended(self.view.ended, self.day)

    def _all(self):
        """Every booking ever born, in the order of birth."""
        return [t for t in self.view.order if readings.booking(self.view.kind_of(t), self.k["booking"])]

    def _living(self):
        return [t for t in self.view.living() if readings.booking(self.view.kind_of(t), self.k["booking"])]

    def _hours(self, thing):
        """The start and the stop of a thing (a booking or the day), each read from its cell as a whole number."""
        return (readings.number(self.view.cell(thing, self.f["start"])), readings.number(self.view.cell(thing, self.f["stop"])))

    def _say(self, thing):
        v = self.view
        return f"{v.cell(thing, self.f['name'])} {v.cell(thing, self.f['start'])} {v.cell(thing, self.f['stop'])}"

    def _stand(self, word):
        """The row of the eight answers of W09 for a word."""
        return readings.same_word(word, STANDS)

    # ---- one typed line ----
    def line(self, text):
        """One typed line, one act. The line is written as a device report BEFORE the step uses it. Returns the answer lines."""
        typed = " ".join(text.split())
        if self.over() or not typed:
            return []
        self.tick = readings.next_tick(self.tick)
        report = self._cell(self.keys, self.f["line"], typed)
        try:
            return self._act(typed)
        except ValueError as refusal:
            reason = " ".join(str(refusal).split())
            self._cell(report, self.f["reason"], reason)
            return [f"REFUSED: {reason}"]

    def _act(self, typed):
        head, *args = typed.split()
        row = readings.same_word(head, WORDS)
        if row is None:
            raise Refusal(f"no line is named {head}")
        return getattr(self, f"_do_{row[2]}")(head, row, args)

    # ---- the checks a line of hours passes ----
    def _marks(self, tokens):
        """Each typed mark read by W07: its shape first (all marks), then its dot (all marks). Every refusal comes before any row of the act."""
        texts = []
        for token in tokens:
            text = LB.mark(token)
            if text is None:
                raise Refusal(f"{token} is not a number")
            texts.append(text)
        numbers = []
        for token, text in zip(tokens, texts):
            got = readings.number(text)
            if got is None:
                raise Refusal(f"the mark {token} names no dot at the measure 1")
            numbers.append(got)
        return numbers

    def _hours_ok(self, start, stop):
        """The hours asked must run forward (W06), hold two or more dots and stand inside the day (W09). Returns nothing; refuses otherwise."""
        try:
            readings.segment(start, stop)
        except ValueError:
            raise Refusal(f"{start} {stop} does not run from its start to its stop")
        try:
            word = readings.venn((start, stop), self._hours(self.day))
        except ValueError:
            raise Refusal(f"{start} {stop} is one dot; a booking holds two or more dots")
        row = self._stand(word)
        if not readings.same(row[3], "yes"):
            raise Refusal(f"{start} {stop} is not inside the day: {row[1]} the day {self._say_hours(self.day)}")

    def _say_hours(self, thing):
        return f"{self.view.cell(thing, self.f['start'])} {self.view.cell(thing, self.f['stop'])}"

    def _against(self, start, stop):
        """For every living booking, in the order of birth: (the booking, the row of its plain words, whether the hours are free against it)."""
        out = []
        for thing in self._living():
            row = self._stand(readings.venn((start, stop), self._hours(thing)))
            out.append((thing, row, readings.same(row[2], "yes")))
        return out

    def _plain(self, thing, row):
        return f"{row[1]} {self._say(thing)}"

    # ---- the words a person types (the handler is named by the third column of the table of words) ----
    def _do_book(self, head, row, args):
        try:
            name, a, b = args
        except ValueError:
            raise Refusal("book takes a name and two numbers")
        start, stop = self._marks([a, b])
        self._hours_ok(start, stop)
        for thing in self._living():
            if readings.same(self.view.cell(thing, self.f["name"]), name):
                raise Refusal(f"the name {name} is taken")
        blocked = [self._plain(t, r) for t, r, free in self._against(start, stop) if not free]
        if blocked:
            raise Refusal(" ".join([f"{name} {start} {stop}", "; ".join(blocked)]))
        thing = self._thing(self.k["booking"], self.day)
        self._cell(thing, self.f["name"], name)
        self._cell(thing, self.f["start"], start)
        self._cell(thing, self.f["stop"], stop)
        return [f"booked {name} {start} {stop}"]

    def _do_end(self, head, row, args):
        try:
            (name,) = args
        except ValueError:
            raise Refusal("end takes a name")
        for thing in self._living():
            if readings.same(self.view.cell(thing, self.f["name"]), name):
                self._put("END", thing)
                return [f"ended {name}"]
        raise Refusal(f"no living booking is named {name}")

    def _do_free(self, head, row, args):
        try:
            a, b = args
        except ValueError:
            raise Refusal("free takes two numbers")
        start, stop = self._marks([a, b])
        self._hours_ok(start, stop)
        got = self._against(start, stop)
        every = [free for _t, _r, free in got]
        verdict = "yes" if all(every) else "no"
        return [" | ".join([f"free {start} {stop} = {verdict}", *[self._plain(t, r) for t, r, _f in got]])]

    def _do_at(self, head, row, args):
        try:
            (token,) = args
        except ValueError:
            raise Refusal("at takes one number")
        (place,) = self._marks([token])
        held = [self._say(t) for t in self._living() if readings.in_segment(place, *self._hours(t))]
        return [f"at {place} = {', '.join(held) if held else 'nothing'}"]

    def _do_list(self, head, row, args):
        try:
            () = args
        except ValueError:
            raise Refusal("list takes nothing")
        return [self._say(t) for t in self._living()]

    def _do_q(self, head, row, args):
        try:
            () = args
        except ValueError:
            raise Refusal("q takes nothing")
        self._put("END", self.day)
        return []

    # ---- the end and the result ----
    def finish(self):
        """The end of the input: the list ends when no q ended it."""
        if not self.over():
            self._put("END", self.day)

    def result(self):
        v = self.view
        every = self._all()
        ended = [t for t in every if L.is_ended(v.ended, t)]
        refused = readings.refusals(list(v.cells), self.f["reason"])
        return (f"lines {self.tick} booked {readings.tally(every)} ended {readings.tally(ended)} "
                f"refused {readings.tally(refused)} living {readings.tally(self._living())}")


def make(store):
    return Program(store)
