# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: experiment · a separate small program project on the constitution's math atoms, ordered by the owner on 13 Nov 2026 and widened by him on 21 Nov 2026. NON-GOAL: no offensive capability. Full declaration: SCOPE-STATEMENT.md. · SPDX-License-Identifier: GPL-3.0-or-later · Copyright (C) Kelvin Chau · see LICENSE and LICENSING.md
"""calc.py - THE CALCULATOR AS ROWS (R-STORE, R-ID, R-VIEW). It holds only what is a calculator; the typed-line body is experiment/kit/typed_line.py.

Every datum is a row on the one list (base/store.py). The kept view (base/view.py) is fed each row as it is written; the program reads its
state from that view only. Every reading of a number, a count, an order or a place on the tape is a call of calc/readings.py (R-ATOMS).
This file holds no comparison and no arithmetic operator (checked by experiment/kit/check_program.py).
"""
import os
import sys

sys.dont_write_bytecode = True

from base import atoms
from base import local_readings as L
from base import store as S
from base.view import View
from calc import local_readings as LC
from calc import readings

NAME = "calc"
DEVICE = "keys"          # the device thing whose cell on FIELD holds each line as typed
FIELD = "line"
FORM = "calc-form-1"
KIND_NAMES = ("tape", "calculation", "device", "field")
FIELD_NAMES = ("line", "word", "args", "took", "result", "place", "reason")
HERE = os.path.dirname(os.path.abspath(__file__))
TABLE = S.read_table(os.path.join(HERE, "MEANINGS.tsv"))
MEANING = {row[0]: row for row in TABLE["MEANINGS"]}
WORDS = TABLE["WORDS"]


class Refusal(ValueError):
    """A line that is refused: it writes its line report and one cell of the reason, and no calculation."""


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
        """The beginning, at line 0: the kinds, the fields, the tape, the device keys."""
        self._put("SEAL", FORM, atoms.WORDS_SHA256, NAME)
        self.root = self._put("BORN", None, "calc")
        self.k = {}
        for kind_name in KIND_NAMES:
            kind_id = self._put("BORN", None, kind_name)
            self._put("IN", kind_id, self.root, "EM")
            self.k[kind_name] = kind_id
        self.tape = self._thing(self.k["tape"], self.root)
        self.f = {}
        for field_name in FIELD_NAMES:
            self.f[field_name] = self._thing(self.k["field"], self.root, field_name)
        self.keys = self._thing(self.k["device"], self.tape, DEVICE)

    # ---- what the view says ----
    def over(self):
        return L.is_ended(self.view.ended, self.tape)

    def _calcs(self):
        return [t for t in self.view.living() if readings.calculation(self.view.kind_of(t), self.k["calculation"])]

    def _say(self, thing):
        v = self.view
        f = self.f
        return f"{v.cell(thing, f['place'])}: {v.cell(thing, f['word'])} {v.cell(thing, f['args'])} = {v.cell(thing, f['result'])}"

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

    def _reading(self, row):
        return getattr(readings, L.lookup(MEANING, row[1])[2])

    def _number(self, token):
        """A number of a line: a mark read by W07, or rN, the result of calculation N of the tape. Every refusal comes before any row of the act."""
        digits = LC.reference(token)
        if digits is not None:
            thing = readings.nth(self._calcs(), readings.number(digits))
            if thing is None:
                raise Refusal(f"the tape holds no calculation {digits}")
            return readings.number(self.view.cell(thing, self.f["result"]))
        return self._mark(token)

    def _mark(self, token):
        text = LC.mark(token)
        if text is None:
            raise Refusal(f"{token} is not a number")
        got = readings.number(text)
        if got is None:
            raise Refusal(f"the mark {token} names no dot at the measure 1")
        return got

    def _born(self, head, args, numbers, result):
        thing = self._thing(self.k["calculation"], self.tape)
        f = self.f
        self._cell(thing, f["word"], head)
        self._cell(thing, f["args"], " ".join(args))
        self._cell(thing, f["took"], " ".join(str(n) for n in numbers))
        self._cell(thing, f["result"], result)
        self._cell(thing, f["place"], readings.tally(self._calcs()))
        return [self._say(thing)]

    # ---- the words a person types (the handler is named by the third column of the table of words) ----
    def _pair(self, head, row, args):
        try:
            a, b = args
        except ValueError:
            raise Refusal(f"{head} takes two numbers")
        numbers = [self._number(a), self._number(b)]
        return self._born(head, args, numbers, self._reading(row)(*numbers))

    def _do_sum(self, head, row, args):
        return self._pair(head, row, args)

    def _do_difference(self, head, row, args):
        return self._pair(head, row, args)

    def _do_distance(self, head, row, args):
        return self._pair(head, row, args)

    def _do_count(self, head, row, args):
        try:
            first, *rest = args
        except ValueError:
            raise Refusal(f"{head} takes one or more numbers")
        numbers = [self._number(t) for t in args]
        return self._born(head, args, numbers, self._reading(row)(numbers))

    def _do_tape(self, head, row, args):
        try:
            () = args
        except ValueError:
            raise Refusal(f"{head} takes nothing")
        return [self._say(t) for t in self._calcs()]

    def _do_why(self, head, row, args):
        try:
            (token,) = args
        except ValueError:
            raise Refusal(f"{head} takes one number")
        place = self._mark(token)
        thing = readings.nth(self._calcs(), place)
        if thing is None:
            raise Refusal(f"the tape holds no calculation {token}")
        used = readings.same_word(self.view.cell(thing, self.f["word"]), WORDS)
        atom_ids = L.lookup(MEANING, used[1])[1]
        return [f"{self._say(thing)} | atom {atom_ids} {used[2]} | {self.view.cell(thing, self.f['took'])}"]

    def _do_q(self, head, row, args):
        try:
            () = args
        except ValueError:
            raise Refusal(f"{head} takes nothing")
        self._put("END", self.tape)
        return []

    # ---- the end and the result ----
    def finish(self):
        """The end of the input: the tape ends when no q ended it."""
        if not self.over():
            self._put("END", self.tape)

    def result(self):
        v = self.view
        calcs = self._calcs()
        end = readings.last(calcs)
        last = "none" if end is None else v.cell(end, self.f["result"])
        refused = readings.refusals(list(v.cells), self.f["reason"])
        return f"lines {self.tick} calculations {readings.tally(calcs)} refused {readings.tally(refused)} last {last}"


def make(store):
    return Program(store)
