# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: experiment · a separate small program project on the constitution's math atoms, ordered by the owner on 13 Nov 2026 and widened by him on 21 Nov 2026. NON-GOAL: no offensive capability. Full declaration: SCOPE-STATEMENT.md. · SPDX-License-Identifier: GPL-3.0-or-later · Copyright (C) Kelvin Chau · see LICENSE and LICENSING.md
"""counter.py - THE COUNTER WITH A LIMIT AS ROWS (R-STORE, R-ID, R-VIEW). It holds only what is a counter; the typed-line body is experiment/kit/typed_line.py.

Every datum is a row on the one list (base/store.py). The kept view (base/view.py) is fed each row as it is written; the program reads its
state from that view only. Every reading of a number, a count, an order or a sameness is a call of counter/readings.py (R-ATOMS).
This file holds no comparison and no arithmetic operator (checked by experiment/kit/check_program.py).
"""
import os
import sys

sys.dont_write_bytecode = True

from base import atoms
from base import local_readings as L
from base import store as S
from base.view import View
from counter import local_readings as LC
from counter import readings

NAME = "counter"
DEVICE = "keys"          # the device thing whose cell on FIELD holds each line as typed
FIELD = "line"
FORM = "counter-form-1"
KIND_NAMES = ("counter", "device", "field")
FIELD_NAMES = ("line", "reason", "name", "limit", "unit", "amount")
HERE = os.path.dirname(os.path.abspath(__file__))
TABLE = S.read_table(os.path.join(HERE, "MEANINGS.tsv"))
WORDS = TABLE["WORDS"]


class Refusal(ValueError):
    """A line that is refused: it writes its line report and one cell of the reason, and no row of an act."""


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
        """The beginning, at line 0: the kinds, the fields, the device keys. No counter."""
        self._put("SEAL", FORM, atoms.WORDS_SHA256, NAME)
        self.root = self._put("BORN", None, "book")
        self.k = {}
        for kind_name in KIND_NAMES:
            kind_id = self._put("BORN", None, kind_name)
            self._put("IN", kind_id, self.root, "EM")
            self.k[kind_name] = kind_id
        self.f = {}
        for field_name in FIELD_NAMES:
            self.f[field_name] = self._thing(self.k["field"], self.root, field_name)
        self.keys = self._thing(self.k["device"], self.root, DEVICE)

    # ---- what the view says ----
    def over(self):
        return L.is_ended(self.view.ended, self.root)

    def _ever(self):
        """Every counter ever born, in line order."""
        return [t for t in self.view.order if readings.is_kind(self.view.kind_of(t), self.k["counter"])]

    def _living(self):
        return [t for t in self.view.living() if readings.is_kind(self.view.kind_of(t), self.k["counter"])]

    def _amount(self, thing):
        return readings.number(self.view.cell(thing, self.f["amount"]))

    def _limit(self, thing):
        return readings.number(self.view.cell(thing, self.f["limit"]))

    def _unit(self, thing):
        return self.view.cell(thing, self.f["unit"])

    def _find(self, name):
        for thing in self._living():
            if readings.same(self.view.cell(thing, self.f["name"]), name):
                return thing
        raise Refusal(f"no living counter is named {name}")

    def _changes(self):
        births = {str(t): self.view.born[t]["tick"] for t in self._ever()}
        return readings.tally(readings.changed(S.read_rows(self.store.path), str(self.f["amount"]), births))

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

    def _mark(self, token):
        text = LC.mark(token)
        if text is None:
            raise Refusal(f"{token} is not a number")
        got = readings.number(text)
        if got is None:
            raise Refusal(f"the mark {token} names no dot at the measure 1")
        return got

    # ---- the words a person types (the handler is named by the third column of the table of words) ----
    def _do_new(self, head, row, args):
        try:
            name, token, word = args
        except ValueError:
            raise Refusal("new takes a name, a limit and a unit")
        limit = self._mark(token)
        for thing in self._living():
            if readings.same(self.view.cell(thing, self.f["name"]), name):
                raise Refusal(f"the name {name} is taken")
        if not readings.above_zero(limit):
            raise Refusal("a limit is 1 or more")
        unit = readings.unit_name(word)
        zero = readings.tally([])
        thing = self._thing(self.k["counter"], self.root)
        self._cell(thing, self.f["name"], name)
        self._cell(thing, self.f["limit"], limit)
        self._cell(thing, self.f["unit"], unit)
        self._cell(thing, self.f["amount"], zero)
        return [f"new {name} = {zero} of {limit} {unit}"]

    def _do_add(self, head, row, args):
        try:
            name, token = args
        except ValueError:
            raise Refusal("add takes a name and a number")
        n = self._mark(token)
        thing = self._find(name)
        if not readings.above_zero(n):
            raise Refusal("an amount to add is 1 or more")
        limit, unit = self._limit(thing), self._unit(thing)
        amount = readings.more(self._amount(thing), n)
        if readings.below_zero(readings.left(amount, limit)):
            raise Refusal(f"{name} would hold {amount} {unit}, over its limit {limit}")
        self._cell(thing, self.f["amount"], amount)
        answers = [f"add {name} {n} = {amount} of {limit} {unit}"]
        if readings.full(amount, limit):
            answers.append(f"FULL: {name} holds {limit} {unit}")
        return answers

    def _do_take(self, head, row, args):
        try:
            name, token = args
        except ValueError:
            raise Refusal("take takes a name and a number")
        n = self._mark(token)
        thing = self._find(name)
        if not readings.above_zero(n):
            raise Refusal("an amount to take is 1 or more")
        limit, unit = self._limit(thing), self._unit(thing)
        was = self._amount(thing)
        amount = readings.less(was, n)
        if readings.below_zero(amount):
            raise Refusal(f"{name} holds {was} {unit}, less than {n}")
        self._cell(thing, self.f["amount"], amount)
        return [f"take {name} {n} = {amount} of {limit} {unit}"]

    def _do_show(self, head, row, args):
        try:
            (name,) = args
        except ValueError:
            raise Refusal("show takes a name")
        thing = self._find(name)
        amount, limit = self._amount(thing), self._limit(thing)
        return [f"show {name} = {amount} of {limit} {self._unit(thing)}, {readings.left(amount, limit)} left"]

    def _do_all(self, head, row, args):
        try:
            () = args
        except ValueError:
            raise Refusal("all takes nothing")
        return [f"{self.view.cell(t, self.f['name'])} {self._amount(t)} of {self._limit(t)} {self._unit(t)}" for t in self._living()]

    def _do_end(self, head, row, args):
        try:
            (name,) = args
        except ValueError:
            raise Refusal("end takes a name")
        self._put("END", self._find(name))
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
        refused = readings.refusals(list(self.view.cells), self.f["reason"])
        return (f"lines {self.tick} counters {readings.tally(self._ever())} changes {self._changes()} "
                f"refused {readings.tally(refused)} living {readings.tally(self._living())}")


def make(store):
    return Program(store)
