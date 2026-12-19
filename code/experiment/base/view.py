# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: experiment · a separate small program project on the constitution's math atoms, ordered by the owner on 13 Nov 2026. NON-GOAL: no offensive capability. Full declaration: SCOPE-STATEMENT.md. · SPDX-License-Identifier: GPL-3.0-or-later · Copyright (C) Kelvin Chau · see LICENSE and LICENSING.md
"""view.py - THE PRESENT STATE AS A VIEW (R-VIEW).

A View is computed from rows alone: the living things in line order, the latest value of each thing on each field, who is inside what.
It may be kept in memory and fed one row at a time (apply); built again from the whole list (from_rows) it must be equal (snapshot).
It reads no meaning of the game: it knows the five kinds of row and nothing else.
"""
import sys

sys.dont_write_bytecode = True

from base import local_readings as L

NONE = "-"


class View:
    def __init__(self):
        self.rows = 0
        self.tick = 0
        self.seal = None
        self.order = []          # ids of the things, in line order of their birth
        self.born = {}           # id -> {'kind': id of its kind or None, 'name': text or None, 'tick': int}
        self.ended = {}          # id -> tick of its END
        self.cells = {}          # (thing, field) -> (value, tick) the latest
        self.inside = {}         # member -> [holders in line order]
        self.names = {}          # name -> id of the first thing born with it

    def apply(self, row):
        row_id, tick, kind, a, b, c = row
        self.rows = row_id
        self.tick = tick
        if kind == "SEAL":
            self.seal = (a, b, c)
        elif kind == "BORN":
            self.order.append(row_id)
            self.born[row_id] = {"kind": None if a == NONE else int(a), "name": None if b == NONE else b, "tick": tick}
            if b != NONE and b not in self.names:
                self.names[b] = row_id
        elif kind == "IN":
            self.inside.setdefault(int(a), []).append((int(b), c))
        elif kind == "CELL":
            self.cells[(int(a), int(b))] = (c, tick)
        elif kind == "END":
            self.ended[int(a)] = tick
        return self

    @classmethod
    def from_rows(cls, rows):
        view = cls()
        for row in rows:
            view.apply(row)
        return view

    # ---- readings of the view (structure only) ----
    def living(self):
        """Ids of the things not ended, in line order."""
        return [t for t in self.order if not L.is_ended(self.ended, t)]

    def kind_of(self, thing):
        return self.born[thing]["kind"]

    def holder_of(self, thing):
        """The holder that is not the thing's own kind (a thing is inside its kind and inside what holds it); None for a root."""
        kind = self.born[thing]["kind"]
        others = [h for h, _ in self.inside.get(thing, []) if h != kind]
        if others:
            return others[0]
        held = [h for h, _ in self.inside.get(thing, [])]
        return held[0] if held else None

    def closure(self, thing):
        """Every holder above a thing: its holder, the holder's holder, and so on."""
        out = []
        seen = set()
        t = self.holder_of(thing) if thing in self.born else None
        while t is not None and t not in seen:
            out.append(t)
            seen.add(t)
            t = self.holder_of(t) if t in self.born else None
        return out

    def cell(self, thing, field):
        got = L.lookup(self.cells, (thing, field))
        return None if got is None else got[0]

    def named(self, name):
        return self.names.get(name)

    def snapshot(self):
        return {"rows": self.rows, "tick": self.tick, "seal": self.seal, "order": tuple(self.order),
                "born": tuple(sorted((k, tuple(sorted(v.items(), key=lambda kv: kv[0]))) for k, v in self.born.items())),
                "ended": tuple(sorted(self.ended.items())),
                "cells": tuple(sorted(self.cells.items())),
                "inside": tuple(sorted((k, tuple(v)) for k, v in self.inside.items())),
                "names": tuple(sorted(self.names.items()))}
