# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: experiment · a separate small program project on the constitution's math atoms, ordered by the owner on 13 Nov 2026 and widened by him on 21 Nov 2026. NON-GOAL: no offensive capability. Full declaration: SCOPE-STATEMENT.md. · SPDX-License-Identifier: GPL-3.0-or-later · Copyright (C) Kelvin Chau · see LICENSE and LICENSING.md
"""tower.py - THE TOWER PUZZLE AS ROWS (R-STORE, R-ID, R-VIEW). It holds only what is a tower puzzle; the typed-line body is experiment/kit/typed_line.py.

Every datum is a row on the one list (base/store.py). The kept view (base/view.py) is fed each row as it is written; the program reads its
state from that view only. Every reading of a number, a count, an order or a place is a call of tower/readings.py (R-ATOMS).
This file holds no comparison and no arithmetic operator (checked by experiment/kit/check_program.py).
"""
import os
import sys

sys.dont_write_bytecode = True

from base import atoms
from base import local_readings as L
from base import store as S
from base.view import View
from tower import local_readings as LT
from tower import readings

NAME = "tower"
DEVICE = "keys"          # the device thing whose cell on FIELD holds each line as typed
FIELD = "line"
FORM = "tower-form-1"
KIND_NAMES = ("puzzle", "peg", "disk", "device", "field")
FIELD_NAMES = ("line", "reason", "size", "stands-on")
PEG_NAMES = ("a", "b", "c")
HERE = os.path.dirname(os.path.abspath(__file__))
TABLE = S.read_table(os.path.join(HERE, "MEANINGS.tsv"))
WORDS = TABLE["WORDS"]


class Refusal(ValueError):
    """A line that is refused: it writes its line report and one cell of the reason, and no row of a move."""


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
        """The beginning, at line 0: the kinds, the fields, the three pegs, the device keys. No disk."""
        self._put("SEAL", FORM, atoms.WORDS_SHA256, NAME)
        self.root = self._put("BORN", None, "tower")
        self.k = {}
        for kind_name in KIND_NAMES:
            kind_id = self._put("BORN", None, kind_name)
            self._put("IN", kind_id, self.root, "EM")
            self.k[kind_name] = kind_id
        self.f = {}
        for field_name in FIELD_NAMES:
            self.f[field_name] = self._thing(self.k["field"], self.root, field_name)
        self.pegs = [(name, self._thing(self.k["peg"], self.root, name)) for name in PEG_NAMES]
        self.keys = self._thing(self.k["device"], self.root, DEVICE)

    # ---- what the view says ----
    def over(self):
        return L.is_ended(self.view.ended, self.root)

    def _of_kind(self, kind_name):
        return [t for t in self.view.living() if readings.is_kind(self.view.kind_of(t), self.k[kind_name])]

    def _puzzle(self):
        return readings.last(self._of_kind("puzzle"))

    def _on(self, peg_id):
        """The disks standing on a peg, as pairs (disk, size), from the lowest to the top."""
        v = self.view
        disks = self._of_kind("disk")
        on = readings.on_peg([(d, v.cell(d, self.f["stands-on"])) for d in disks], str(peg_id))
        return readings.stack([(d, readings.number(v.cell(d, self.f["size"]))) for d in on])

    def _pegs_text(self):
        parts = []
        for name, peg in self.pegs:
            sizes = "".join(f" {size}" for _disk, size in self._on(peg))
            parts.append(f"{name}:{sizes}")
        return " | ".join(parts)

    def _is_solved(self):
        if self._puzzle() is None:
            return False
        last_peg = readings.last(self.pegs)[1]
        return readings.solved([d for d, _size in self._on(last_peg)], self._of_kind("disk"))

    def _moves(self):
        puzzle = self._puzzle()
        if puzzle is None:
            return readings.tally([])
        rows = S.read_rows(self.store.path)
        return readings.tally(readings.moved(rows, str(self.f["stands-on"]), self.view.born[puzzle]["tick"]))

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
        text = LT.mark(token)
        if text is None:
            raise Refusal(f"{token} is not a number")
        got = readings.number(text)
        if got is None:
            raise Refusal(f"the mark {token} names no dot at the measure 1")
        return got

    def _need_puzzle(self):
        if self._puzzle() is None:
            raise Refusal("no puzzle stands")

    def _peg(self, word):
        row = readings.same_word(word, self.pegs)
        if row is None:
            raise Refusal(f"no peg is named {word}")
        return row

    # ---- the words a person types (the handler is named by the third column of the table of words) ----
    def _do_new(self, head, row, args):
        try:
            (token,) = args
        except ValueError:
            raise Refusal("new takes one number")
        n = self._mark(token)
        if self._puzzle() is not None:
            raise Refusal("a puzzle stands already")
        if not readings.above_zero(n):
            raise Refusal("a puzzle has one disk or more")
        puzzle = self._thing(self.k["puzzle"], self.root)
        first_peg = self.pegs[0][1]
        size = 0
        while not readings.same(size, n):
            size = readings.next_number(size)
            disk = self._thing(self.k["disk"], puzzle)
            self._cell(disk, self.f["size"], size)
            self._cell(disk, self.f["stands-on"], first_peg)
        return [f"new {token} = {self._pegs_text()}"]

    def _do_move(self, head, row, args):
        self._need_puzzle()
        try:
            x, y = args
        except ValueError:
            raise Refusal("move takes two pegs")
        peg_x = self._peg(x)
        peg_y = self._peg(y)
        if readings.same(peg_x[1], peg_y[1]):
            raise Refusal("a move goes from one peg to another peg")
        mover = readings.top(self._on(peg_x[1]))
        if mover is None:
            raise Refusal(f"peg {x} holds no disk")
        under = readings.top(self._on(peg_y[1]))
        if under is not None and readings.larger(mover[1], under[1]):
            raise Refusal(f"disk {mover[1]} is larger than disk {under[1]} on peg {y}")
        self._cell(mover[0], self.f["stands-on"], peg_y[1])
        answers = [f"move {x} {y} = disk {mover[1]} | {self._pegs_text()}"]
        if self._is_solved():
            answers.append(f"SOLVED in {self._moves()} moves")
        return answers

    def _do_show(self, head, row, args):
        self._need_puzzle()
        try:
            () = args
        except ValueError:
            raise Refusal("show takes nothing")
        return [f"show = {self._pegs_text()}"]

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
        solved = "yes" if self._is_solved() else "no"
        return f"lines {self.tick} moves {self._moves()} refused {readings.tally(refused)} solved {solved}"


def make(store):
    return Program(store)
