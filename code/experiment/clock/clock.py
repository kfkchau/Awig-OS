# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: experiment · a separate small program project on the constitution's math atoms, ordered by the owner on 13 Nov 2026 and widened by him on 21 Nov 2026. NON-GOAL: no offensive capability. Full declaration: SCOPE-STATEMENT.md. · SPDX-License-Identifier: GPL-3.0-or-later · Copyright (C) Kelvin Chau · see LICENSE and LICENSING.md
"""clock.py - A CLOCK WITH PLACES AS ROWS (R-STORE, R-ID, R-VIEW). It holds only what is a clock with places; the typed-line body is experiment/kit/typed_line.py.

Every datum is a row on the one list (base/store.py). The kept view (base/view.py) is fed each row as it is written; the program reads its
state from that view only. Every reading of a number, a count, an order, a place or a sameness is a call of clock/readings.py (R-ATOMS).
A place's time is computed at the ask and written nowhere. This file holds no comparison and no arithmetic operator (checked by experiment/kit/check_program.py).
"""
import os
import sys

sys.dont_write_bytecode = True

from base import atoms
from base import local_readings as L
from base import store as S
from base.view import View
from clock import local_readings as LC
from clock import readings

NAME = "clock"
DEVICE = "keys"          # the device thing whose cell on FIELD holds each line as typed
FIELD = "line"
FORM = "clock-form-1"
KIND_NAMES = ("clock", "place", "device", "field")
FIELD_NAMES = ("line", "reason", "name", "side", "offset", "time")
HERE = os.path.dirname(os.path.abspath(__file__))
TABLE = S.read_table(os.path.join(HERE, "MEANINGS.tsv"))
WORDS = TABLE["WORDS"]
SIDES = TABLE["SIDES"]
DAYS = TABLE["DAYS"]
DAY = readings.hours_as_minutes(24)      # the day's length in minutes: twenty-four hour marks read at the minute step
LAST_HOUR = 23
LAST_MINUTE = 59


class Refusal(ValueError):
    """A line that is refused: it writes its line report and one cell of the reason, and no other row."""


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
        """The beginning, at line 0: the kinds, the fields, the base clock (no time yet), the device keys. No place."""
        self._put("SEAL", FORM, atoms.WORDS_SHA256, NAME)
        self.root = self._put("BORN", None, "clocks")
        self.k = {}
        for kind_name in KIND_NAMES:
            kind_id = self._put("BORN", None, kind_name)
            self._put("IN", kind_id, self.root, "EM")
            self.k[kind_name] = kind_id
        self.f = {}
        for field_name in FIELD_NAMES:
            self.f[field_name] = self._thing(self.k["field"], self.root, field_name)
        self.base = self._thing(self.k["clock"], self.root, "base")
        self.keys = self._thing(self.k["device"], self.root, DEVICE)

    # ---- what the view says ----
    def over(self):
        return L.is_ended(self.view.ended, self.root)

    def _all(self):
        """Every place ever born, in the order of birth."""
        return [t for t in self.view.order if readings.is_kind(self.view.kind_of(t), self.k["place"])]

    def _living(self):
        return [t for t in self.view.living() if readings.is_kind(self.view.kind_of(t), self.k["place"])]

    def _base_time(self):
        """The minutes the base clock reads (its latest cell), or None when no set line was allowed yet."""
        text = self.view.cell(self.base, self.f["time"])
        return None if text is None else readings.number(text)

    def _named(self, name):
        for thing in self._living():
            if readings.same(self.view.cell(thing, self.f["name"]), name):
                return thing
        return None

    def _offset(self, thing):
        return readings.number(self.view.cell(thing, self.f["offset"]))

    def _is_east(self, thing):
        return readings.same(self.view.cell(thing, self.f["side"]), "east")

    def _raw(self, thing):
        """The minutes of a place's clock before the day turns: the base clock's minutes with the offset laid on (east) or taken off (west)."""
        base = self._base_time()
        offset = self._offset(thing)
        return readings.later(base, offset) if self._is_east(thing) else readings.earlier(base, offset)

    def _signed(self, thing):
        """The offset of a place against the base clock: ahead as it is, behind as its opposite (zero less the offset)."""
        offset = self._offset(thing)
        return offset if self._is_east(thing) else readings.earlier(0, offset)

    def _clock_text(self, minutes):
        hours, rest = readings.hours_and_minutes(minutes)
        return f"{hours:02d}:{rest:02d}"

    def _span_text(self, minutes):
        hours, rest = readings.hours_and_minutes(minutes)
        return f"{hours}:{rest:02d}"

    def _at_text(self, thing):
        """The time of a place and its day, computed now and written nowhere."""
        which, minutes = readings.day_turn(self._raw(thing), DAY)
        phrase = readings.same_word(which, DAYS)[1]
        return f"{self._clock_text(minutes)} {phrase}"

    # ---- one typed line ----
    def line(self, text):
        """One typed line, one act. The line is written as a device report BEFORE the step uses it. Returns the answer lines."""
        typed = " ".join(text.split())
        if self.over() or not typed:
            return []
        self.tick = readings.next_number(self.tick)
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

    # ---- the checks a line of hours and minutes passes ----
    def _marks(self, tokens):
        """Each typed mark read by W07: its shape first (all marks), then its dot (all marks). Every refusal comes before any row of the act."""
        texts = []
        for token in tokens:
            text = LC.mark(token)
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

    def _hours_and_minutes(self, token_h, token_m):
        hours, minutes = self._marks([token_h, token_m])
        if not readings.in_range(hours, LAST_HOUR):
            raise Refusal(f"hours run from 0 to {LAST_HOUR}")
        if not readings.in_range(minutes, LAST_MINUTE):
            raise Refusal(f"minutes run from 0 to {LAST_MINUTE}")
        return hours, minutes

    def _need_time(self):
        if self._base_time() is None:
            raise Refusal("no time is set")

    def _need_place(self, name):
        thing = self._named(name)
        if thing is None:
            raise Refusal(f"no living place is named {name}")
        return thing

    # ---- the words a person types (the handler is named by the third column of the table of words) ----
    def _do_set(self, head, row, args):
        try:
            token_h, token_m = args
        except ValueError:
            raise Refusal("set takes hours and minutes")
        hours, minutes = self._hours_and_minutes(token_h, token_m)
        total = readings.to_minutes(hours, minutes)
        self._cell(self.base, self.f["time"], total)
        return [f"set {hours} {minutes} = {self._clock_text(total)}"]

    def _do_place(self, head, row, args):
        try:
            name, side, token_h, token_m = args
        except ValueError:
            raise Refusal("place takes a name, east or west, hours and minutes")
        if readings.same_word(side, SIDES) is None:
            raise Refusal("a place is east or west of the base")
        hours, minutes = self._hours_and_minutes(token_h, token_m)
        if self._named(name) is not None:
            raise Refusal(f"the name {name} is taken")
        total = readings.to_minutes(hours, minutes)
        thing = self._thing(self.k["place"], self.base)
        self._cell(thing, self.f["name"], name)
        self._cell(thing, self.f["side"], side)
        self._cell(thing, self.f["offset"], total)
        return [f"placed {name} {side} {self._span_text(total)}"]

    def _do_at(self, head, row, args):
        try:
            (name,) = args
        except ValueError:
            raise Refusal("at takes a name")
        self._need_time()
        thing = self._need_place(name)
        return [f"at {name} = {self._at_text(thing)}"]

    def _do_all(self, head, row, args):
        try:
            () = args
        except ValueError:
            raise Refusal("all takes nothing")
        self._need_time()
        return [f"{self.view.cell(t, self.f['name'])} {self._at_text(t)}" for t in self._living()]

    def _do_apart(self, head, row, args):
        try:
            first, second = args
        except ValueError:
            raise Refusal("apart takes two names")
        a = self._need_place(first)
        b = self._need_place(second)
        return [f"apart {first} {second} = {self._span_text(readings.time_distance(self._signed(a), self._signed(b)))}"]

    def _do_end(self, head, row, args):
        try:
            (name,) = args
        except ValueError:
            raise Refusal("end takes a name")
        thing = self._need_place(name)
        self._put("END", thing)
        return [f"ended {name}"]

    def _do_q(self, head, row, args):
        try:
            () = args
        except ValueError:
            raise Refusal("q takes nothing")
        self._put("END", self.root)
        return []

    # ---- the end and the result ----
    def finish(self):
        """The end of the input: the list ends when no q ended it."""
        if not self.over():
            self._put("END", self.root)

    def result(self):
        v = self.view
        every = self._all()
        ended = [t for t in every if L.is_ended(v.ended, t)]
        refused = readings.refusals(list(v.cells), self.f["reason"])
        sets = readings.on_field(S.read_rows(self.store.path), str(self.base), str(self.f["time"]))
        return (f"lines {self.tick} places {readings.tally(every)} sets {readings.tally(sets)} ended {readings.tally(ended)} "
                f"refused {readings.tally(refused)} living {readings.tally(self._living())}")


def make(store):
    return Program(store)
