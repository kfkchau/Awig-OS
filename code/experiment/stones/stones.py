# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: experiment · a separate small program project on the constitution's math atoms, ordered by the owner on 13 Nov 2026 and widened by him on 21 Nov 2026. NON-GOAL: no offensive capability. Full declaration: SCOPE-STATEMENT.md. · SPDX-License-Identifier: GPL-3.0-or-later · Copyright (C) Kelvin Chau · see LICENSE and LICENSING.md
"""stones.py - THE STONES PUZZLE AS ROWS (R-STORE, R-ID, R-VIEW). It holds only what is a stones puzzle; the typed-line body is experiment/kit/typed_line.py.

Every datum is a row on the one list (base/store.py). The kept view (base/view.py) is fed each row as it is written; the program reads its
state from that view only. Every reading of a number, a count, an order or a place is a call of stones/readings.py (R-ATOMS).
The two counts of a hint are written in no row: they are computed at each ask from the stones' rows.
This file holds no comparison and no arithmetic operator (checked by experiment/kit/check_program.py).
"""
import os
import sys

sys.dont_write_bytecode = True

from base import atoms
from base import local_readings as L
from base import store as S
from base.view import View
from stones import local_readings as LT
from stones import readings

NAME = "stones"
DEVICE = "keys"          # the device thing whose cell on FIELD holds each line as typed
FIELD = "line"
FORM = "stones-form-1"
KIND_NAMES = ("ground", "stone", "probe", "mark", "device", "field")
FIELD_NAMES = ("line", "reason", "x", "y", "wide", "high")
HERE = os.path.dirname(os.path.abspath(__file__))
TABLE = S.read_table(os.path.join(HERE, "MEANINGS.tsv"))
WORDS = TABLE["WORDS"]


class Refusal(ValueError):
    """A line that is refused: it writes its line report and one cell of the reason, and no row of an act."""


def _times(n):
    """1, 2, ... n, each by one step (W08); nothing for 0."""
    counter = 0
    while not readings.same(counter, n):
        counter = readings.next_number(counter)
        yield counter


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
        """The beginning, at line 0: the kinds, the fields, the device keys. No field of play, no stone."""
        self._put("SEAL", FORM, atoms.WORDS_SHA256, NAME)
        self.root = self._put("BORN", None, "stones")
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

    def _of_kind(self, kind_name):
        return [t for t in self.view.living() if readings.is_kind(self.view.kind_of(t), self.k[kind_name])]

    def _ground(self):
        return readings.last(self._of_kind("ground"))

    def _size(self, ground):
        v = self.view
        return readings.number(v.cell(ground, self.f["wide"])), readings.number(v.cell(ground, self.f["high"]))

    def _triples(self, kind_name):
        """The things of a kind as triples (id, across, down), from their cells."""
        v = self.view
        return [(t, readings.number(v.cell(t, self.f["x"])), readings.number(v.cell(t, self.f["y"]))) for t in self._of_kind(kind_name)]

    def _place_count(self):
        ground = self._ground()
        if ground is None:
            return None
        width, height = self._size(ground)
        return readings.places(width, height)

    def _hint(self, across, down, stones):
        a = readings.tally(readings.on_line(stones, 2, down))
        d = readings.tally(readings.on_line(stones, 1, across))
        return a, d

    def _lost(self, stones):
        for probe in self._triples("probe"):
            if readings.at_place(stones, probe[1], probe[2]):
                return probe
        return None

    def _clear(self):
        stones = self._triples("stone")
        if self._ground() is None or not stones or self._lost(stones) is not None:
            return False
        return readings.all_probed(self._triples("probe"), stones, self._place_count())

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

    def _two(self, head, args):
        try:
            first, second = args
        except ValueError:
            raise Refusal(f"{head} takes two numbers")
        return self._mark(first), self._mark(second)

    def _need_ground(self):
        ground = self._ground()
        if ground is None:
            raise Refusal("no field stands")
        return ground

    def _need_stones(self):
        stones = self._triples("stone")
        if not stones:
            raise Refusal("no stone is hidden yet")
        return stones

    def _inside(self, ground, x, y):
        width, height = self._size(ground)
        if not (readings.in_range(x, 1, width) and readings.in_range(y, 1, height)):
            raise Refusal(f"{x} {y} is outside the field")

    # ---- the words a person types (the handler is named by the third column of the table of words) ----
    def _do_field(self, head, row, args):
        width, height = self._two(head, args)
        if self._ground() is not None:
            raise Refusal("a field stands already")
        if not (readings.in_range(width, 2, 9) and readings.in_range(height, 2, 9)):
            raise Refusal("a side runs from 2 to 9")
        ground = self._thing(self.k["ground"], self.root)
        self._cell(ground, self.f["wide"], width)
        self._cell(ground, self.f["high"], height)
        return [f"field {width} {height} = {readings.places(width, height)} places"]

    def _do_scatter(self, head, row, args):
        n, steps = self._two(head, args)
        ground = self._need_ground()
        if self._triples("stone"):
            raise Refusal("the stones are hidden already")
        width, height = self._size(ground)
        most = readings.less_one(readings.places(width, height))
        if not readings.in_range(n, 1, most):
            raise Refusal(f"the stones run from 1 to {most}")
        if not readings.at_least(steps, 1):
            raise Refusal("a step is 1 or more")
        across, down = width, height            # the walk starts before the first place: the place after the last is the first
        for _stone in _times(n):
            for _step in _times(steps):
                across, down = readings.next_place(across, down, width, height)
            while readings.at_place(self._triples("stone"), across, down):
                across, down = readings.next_place(across, down, width, height)
            stone = self._thing(self.k["stone"], ground)
            self._cell(stone, self.f["x"], across)
            self._cell(stone, self.f["y"], down)
        return [f"scatter {n} {steps} = {n} stones hidden"]

    def _do_probe(self, head, row, args):
        x, y = self._two(head, args)
        ground = self._need_ground()
        stones = self._need_stones()
        self._inside(ground, x, y)
        if readings.at_place(self._triples("probe"), x, y):
            raise Refusal(f"{x} {y} is probed already")
        if readings.at_place(self._triples("mark"), x, y):
            raise Refusal(f"{x} {y} is marked")
        probe = self._thing(self.k["probe"], ground)
        self._cell(probe, self.f["x"], x)
        self._cell(probe, self.f["y"], y)
        if readings.at_place(stones, x, y):
            self._put("END", self.root)
            return [f"probe {x} {y} = STONE", f"LOST: a stone stands at {x} {y}"]
        across, down = self._hint(x, y, stones)
        answers = [f"probe {x} {y} = across {across}, down {down}"]
        if self._clear():
            self._put("END", self.root)
            answers.append("CLEAR: every free place is probed")
        return answers

    def _do_mark(self, head, row, args):
        x, y = self._two(head, args)
        ground = self._need_ground()
        self._need_stones()
        self._inside(ground, x, y)
        if readings.at_place(self._triples("probe"), x, y):
            raise Refusal(f"{x} {y} is probed already")
        if readings.at_place(self._triples("mark"), x, y):
            raise Refusal(f"{x} {y} is marked already")
        mark = self._thing(self.k["mark"], ground)
        self._cell(mark, self.f["x"], x)
        self._cell(mark, self.f["y"], y)
        return [f"mark {x} {y} = marked"]

    def _do_show(self, head, row, args):
        try:
            () = args
        except ValueError:
            raise Refusal("show takes nothing")
        ground = self._need_ground()
        width, height = self._size(ground)
        stones = self._triples("stone")
        probes = self._triples("probe")
        marks = self._triples("mark")
        out = []
        for down in _times(height):
            cells = []
            for across in _times(width):
                if readings.at_place(probes, across, down):
                    a, d = self._hint(across, down, stones)
                    cells.append(f"{a}{d}")
                elif readings.at_place(marks, across, down):
                    cells.append("#")
                else:
                    cells.append(".")
            out.append(" ".join(cells))
        return out

    def _do_q(self, head, row, args):
        try:
            () = args
        except ValueError:
            raise Refusal("q takes nothing")
        self._put("END", self.root)
        return []

    # ---- the end and the result ----
    def finish(self):
        """The end of the input: the list ends when no line ended it."""
        if not self.over():
            self._put("END", self.root)

    def _end(self):
        if self._lost(self._triples("stone")) is not None:
            return "lost"
        return "clear" if self._clear() else "open"

    def result(self):
        refused = readings.refusals(list(self.view.cells), self.f["reason"])
        return (f"lines {self.tick} probes {readings.tally(self._triples('probe'))} marks {readings.tally(self._triples('mark'))} "
                f"refused {readings.tally(refused)} end {self._end()}")


def make(store):
    return Program(store)
