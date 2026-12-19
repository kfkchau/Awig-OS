# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: experiment · a separate small program project on the constitution's math atoms, ordered by the owner on 13 Nov 2026 and widened by him on 21 Nov 2026. NON-GOAL: no offensive capability. Full declaration: SCOPE-STATEMENT.md. · SPDX-License-Identifier: GPL-3.0-or-later · Copyright (C) Kelvin Chau · see LICENSE and LICENSING.md
"""layers.py - THE GAME OF LAYERS AS ROWS (R-STORE, R-ID, R-VIEW). It holds only what is this game; the typed-line body is experiment/kit/typed_line.py.

Every datum is a row on the one list (base/store.py). The kept view (base/view.py) is fed each row as it is written; the game reads its
state from that view only. Every reading of a place, a count, an order or a sameness is a call of layers/readings.py (R-ATOMS).
This file holds no comparison and no arithmetic operator (checked by experiment/kit/check_program.py).
"""
import os
import sys

sys.dont_write_bytecode = True

from base import atoms
from base import local_readings as L
from base import store as S
from base.view import View
from layers import readings

NAME = "layers"
DEVICE = "keys"          # the device thing whose cell on FIELD holds each line as typed
FIELD = "line"
FORM = "layers-form-1"
KIND_NAMES = ("game", "piece", "block", "device", "field")
FIELD_NAMES = ("line", "reason", "shape", "across", "down", "ended-as")
HERE = os.path.dirname(os.path.abspath(__file__))
TABLE = S.read_table(os.path.join(HERE, "MEANINGS.tsv"))
WORDS = TABLE["WORDS"]
PIECES = TABLE["PIECES"]
ORDER = TABLE["ORDER"][0][1:]
SIZE = {row[0]: row[1] for row in TABLE["FIELD"]}


class Refusal(ValueError):
    """A line that is refused: it writes its line report and one cell of the reason, and no row of the act."""


def _steps(text):
    """The two steps of a table field 'across,down' as numbers (a text split: bookkeeping)."""
    across, down = text.split(",")
    return readings.number(across), readings.number(down)


def _counting(n):
    """The places 1 to n as a list: each the one step after the one before (the field's width and height as lists)."""
    places = []
    place = 0
    while not readings.same(place, n):
        place = readings.next_number(place)
        places.append(place)
    return places


class Program:
    def __init__(self, store):
        self.store = store
        self.view = View()
        self.tick = 0
        self.width = readings.number(SIZE["across"])
        self.height = readings.number(SIZE["down"])
        self.cols = _counting(self.width)
        self.rows = _counting(self.height)
        self.enter = _steps(SIZE["enter"])
        self.one = readings.number("1")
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
        """The beginning, at line 0: the kinds, the fields, the field thing, the device keys, and the first piece."""
        self._put("SEAL", FORM, atoms.WORDS_SHA256, NAME)
        self.root = self._put("BORN", None, "layers")
        self.k = {}
        for kind_name in KIND_NAMES:
            kind_id = self._put("BORN", None, kind_name)
            self._put("IN", kind_id, self.root, "EM")
            self.k[kind_name] = kind_id
        self.f = {}
        for field_name in FIELD_NAMES:
            self.f[field_name] = self._thing(self.k["field"], self.root, field_name)
        self.keys = self._thing(self.k["device"], self.root, DEVICE)
        self._enter_piece(ORDER[0])

    # ---- what the view says ----
    def over(self):
        return L.is_ended(self.view.ended, self.root)

    def _of_kind(self, kind_name):
        return [t for t in self.view.living() if readings.is_kind(self.view.kind_of(t), self.k[kind_name])]

    def _piece(self):
        return readings.last(self._of_kind("piece"))

    def _blocks(self):
        """The living blocks as triples (thing, across, down)."""
        v = self.view
        return [(b, readings.number(v.cell(b, self.f["across"])), readings.number(v.cell(b, self.f["down"]))) for b in self._of_kind("block")]

    def _place(self, piece):
        v = self.view
        return v.cell(piece, self.f["shape"]), readings.number(v.cell(piece, self.f["across"])), readings.number(v.cell(piece, self.f["down"]))

    def _cells(self, shape, x, y):
        """The cells of a piece of that shape whose place is (x, y): each the place and its steps laid on it (W08 sum)."""
        row = readings.same_word(shape, PIECES)
        out = []
        for text in row[1:]:
            dx, dy = _steps(text)
            out.append((readings.shift(x, dx), readings.shift(y, dy)))
        return out

    def _meets(self, cells):
        """None when every cell is in the field and holds no block; else why the piece cannot stand there."""
        for x, y in cells:
            if not readings.within(x, self.one, self.width) or not readings.within(y, self.one, self.height):
                return "the piece meets the wall"
        blocks = self._blocks()
        for x, y in cells:
            if not readings.free(blocks, x, y):
                return "the piece meets a block"
        return None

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
        if args:
            raise Refusal("a line of this game is one word")
        return getattr(self, f"_do_{row[2]}")(head)

    # ---- the words a person types ----
    def _step(self, head):
        """The place the piece would take for the word head (left, right or down): (piece, shape, x, y) at the new place."""
        piece = self._piece()
        shape, x, y = self._place(piece)
        if readings.same(head, "left"):
            return piece, shape, readings.across(x, True), y
        if readings.same(head, "right"):
            return piece, shape, readings.across(x, False), y
        return piece, shape, x, readings.down(y)

    def _move(self, head):
        """The piece goes one place. Returns the answer lines, or None when it cannot (the way is blocked)."""
        piece, shape, x, y = self._step(head)
        why = self._meets(self._cells(shape, x, y))
        if why is not None:
            return piece, why
        axis = "down" if readings.same(head, "down") else "across"
        value = y if readings.same(head, "down") else x
        self._cell(piece, self.f[axis], value)
        return piece, None

    def _do_left(self, head):
        piece, why = self._move(head)
        if why is not None:
            raise Refusal(why)
        shape, x, y = self._place(piece)
        return [f"{head} = {shape} at {x} {y}"]

    def _do_right(self, head):
        return self._do_left(head)

    def _do_down(self, head):
        piece, why = self._move(head)
        if why is not None:
            return self._land(piece)
        shape, x, y = self._place(piece)
        return [f"{head} = {shape} at {x} {y}"]

    def _do_drop(self, head):
        while True:
            piece, why = self._move("down")
            if why is not None:
                return self._land(piece)

    def _do_show(self, head):
        piece = self._piece()
        shape, px, py = self._place(piece)
        falling = self._cells(shape, px, py)
        blocks = self._blocks()
        out = []
        for y in self.rows:
            marks = []
            for x in self.cols:
                mark = "."
                if not readings.free(blocks, x, y):
                    mark = "o"
                for fx, fy in falling:
                    if readings.same_place(fx, fy, x, y):
                        mark = "x"
                marks.append(mark)
            out.append(" ".join(marks))
        return out

    def _do_q(self, head):
        self._put("END", self.root)
        return []

    # ---- a landing ----
    def _enter_piece(self, name):
        x, y = self.enter
        piece = self._thing(self.k["piece"], self.root)
        self._cell(piece, self.f["shape"], name)
        self._cell(piece, self.f["across"], x)
        self._cell(piece, self.f["down"], y)
        return piece

    def _land(self, piece):
        shape, x, y = self._place(piece)
        answers = [f"landed {shape} at {x} {y}"]
        for cx, cy in self._cells(shape, x, y):
            block = self._thing(self.k["block"], self.root)
            self._cell(block, self.f["across"], cx)
            self._cell(block, self.f["down"], cy)
        self._put("END", piece)
        blocks = self._blocks()
        ended_rows = []
        for row in self.rows:
            if readings.full_row(readings.on_row(blocks, row), self.cols):
                ended_rows.append(row)
        for row in ended_rows:
            for block in readings.on_row(blocks, row):
                self._put("END", block)
            answers.append(f"row {row} ends")
        for block, bx, by in self._blocks():
            count = readings.rows_under(by, ended_rows)
            if not readings.same(count, 0):
                self._cell(block, self.f["down"], readings.shift(by, count))
        name = readings.next_piece(ORDER, shape)
        ex, ey = self.enter
        if self._meets(self._cells(name, ex, ey)) is not None:
            self._cell(self.root, self.f["ended-as"], "full")
            self._put("END", self.root)
            answers.append(f"FULL: the {name} cannot enter")
            return answers
        self._enter_piece(name)
        answers.append(f"next {name} at {ex} {ey}")
        return answers

    # ---- the end and the result ----
    def finish(self):
        """The end of the input: the list ends when no q ended it."""
        if not self.over():
            self._put("END", self.root)

    def _ended_of_kind(self, kind_name):
        return [t for t in self.view.order if L.is_ended(self.view.ended, t) and readings.is_kind(self.view.kind_of(t), self.k[kind_name])]

    def _rows_ended(self):
        """One pair (the line at which a block ended, its row) for each row that ended: equal pairs are one row."""
        return [(self.view.ended[b], self.view.cell(b, self.f["down"])) for b in self._ended_of_kind("block")]

    def result(self):
        refused = readings.refusals(list(self.view.cells), self.f["reason"])
        how = self.view.cell(self.root, self.f["ended-as"])
        end = how if how is not None else "open"
        return (f"lines {self.tick} pieces {readings.tally(self._ended_of_kind('piece'))} rows {readings.tally(self._rows_ended())} "
                f"refused {readings.tally(refused)} end {end}")


def make(store):
    return Program(store)
