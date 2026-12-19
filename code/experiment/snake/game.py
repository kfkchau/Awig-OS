# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: experiment · a separate small program project on the constitution's math atoms, ordered by the owner on 13 Nov 2026. NON-GOAL: no offensive capability. Full declaration: SCOPE-STATEMENT.md. · SPDX-License-Identifier: GPL-3.0-or-later · Copyright (C) Kelvin Chau · see LICENSE and LICENSING.md
"""game.py - THE SNAKE GAME AS ROWS (R-STORE, R-ID, R-VIEW).

Every datum is a row on the one list (base/store.py). The kept view (base/view.py) is fed each row as it is written; the game reads its state
from that view only. Every reading of a place, a count, an order, a direction or a membership is a call of snake/readings.py (R-ATOMS).
This file holds no comparison and no arithmetic operator (checked by experiment/tests/check_atoms.py).
"""
import sys

sys.dont_write_bytecode = True

from base import atoms
from base import local_readings as L
from base.view import View
from snake import readings

FORM = "snake-form-1"
KIND_NAMES = ("board", "field", "snake", "part", "apple", "device")
FIELD_NAMES = ("x", "y", "dimkind", "lo", "hi", "measure", "direction", "reason", "words", "key", "seed")
DEVICE_NAMES = ("keys", "chance")


class Game:
    def __init__(self, store, spec, keys, chance, directions, asks, name="snake"):
        """spec = {'x': (lo, hi), 'y': (lo, hi), 'direction': name, 'parts': [(x, y), ... tail first], 'seed': optional}.
        keys(tick) gives a direction name or None; chance() gives a place (x, y) or None; directions = {name: (axis, sign)}."""
        self.store = store
        self.view = View()
        self.keys = keys
        self.chance = chance
        self.directions = directions
        self.asks = asks
        self.tick = 0
        self._dims = None
        self._genesis(spec, name)

    # ---- the one way to write: a row on the list, then the kept view ----
    def _put(self, kind, a=None, b=None, c=None):
        row = self.store.append(self.tick, kind, a, b, c)
        self.view.apply(row)
        return row[0]

    def _thing(self, kind_id, holder_id, name=None):
        """A thing begins; it is inside its kind and inside what holds it from its birth. Its id is the id of the row that made it."""
        thing = self._put("BORN", kind_id, name)
        self._put("IN", thing, kind_id, "EM")
        self._put("IN", thing, holder_id, "EM")
        return thing

    def _cell(self, thing, field, value):
        row = self._put("CELL", thing, field, str(value))
        if readings.same_place(thing, self.f["x"]) or readings.same_place(thing, self.f["y"]):
            self._dims = None                      # a cell of a field thing changed: the board is built again when next asked
        return row

    def _board(self):
        """The two built fields, kept beside the view; built when first asked and again after a row changed a cell of a field thing."""
        if self._dims is None:
            self._dims = readings.board(self._spec("x"), self._spec("y"))
        return self._dims

    def _genesis(self, spec, name):
        self._put("SEAL", FORM, atoms.WORDS_SHA256, name)
        self.root = self._put("BORN", None, "game")
        self.k = {}
        for kind_name in KIND_NAMES:
            kind_id = self._put("BORN", None, kind_name)
            self._put("IN", kind_id, self.root, "EM")
            self.k[kind_name] = kind_id
        self.board = self._thing(self.k["board"], self.root)
        self.f = {}
        for field_name in FIELD_NAMES:
            self.f[field_name] = self._thing(self.k["field"], self.board, field_name)
        self.dev = {}
        for device_name in DEVICE_NAMES:
            self.dev[device_name] = self._thing(self.k["device"], self.board, device_name)
        for axis in ("x", "y"):
            lo, hi = spec[axis]
            self._cell(self.f[axis], self.f["dimkind"], "classes")
            self._cell(self.f[axis], self.f["lo"], lo)
            self._cell(self.f[axis], self.f["hi"], hi)
            self._cell(self.f[axis], self.f["measure"], 1)
        if spec.get("seed") is not None:
            self._cell(self.dev["chance"], self.f["seed"], spec["seed"])
        self.snake = self._thing(self.k["snake"], self.board)
        self._cell(self.snake, self.f["direction"], spec["direction"])
        for at in spec["parts"]:
            self._new_part(at)
        self._ask_apple()

    # ---- what the view says (no state is kept outside the list) ----
    def _spec(self, axis):
        field = self.f[axis]
        lo = readings.number(self.view.cell(field, self.f["lo"]))
        hi = readings.number(self.view.cell(field, self.f["hi"]))
        measure = readings.number(self.view.cell(field, self.f["measure"]))
        return (self.view.cell(field, self.f["dimkind"]), {"range": (lo, hi), "measure": measure, "classes": {"in": (lo, hi)}})

    def _place_of(self, thing):
        return (readings.number(self.view.cell(thing, self.f["x"])), readings.number(self.view.cell(thing, self.f["y"])))

    def _parts(self):
        return [t for t in self.view.living()
                if readings.part(self.view.kind_of(t), self.k["part"], self.view.holder_of(t), self.snake)]

    def _apples(self):
        return [t for t in self.view.living() if readings.apple(self.view.kind_of(t), self.k["apple"])]

    def _eaten(self):
        return [t for t in self.view.ended if readings.apple(self.view.kind_of(t), self.k["apple"])]

    def _part_places(self):
        return [self._place_of(t) for t in self._parts()]

    def _direction_now(self):
        axis, sign = L.lookup(self.directions, self.view.cell(self.snake, self.f["direction"]))
        return readings.direction(axis, sign)

    def over(self):
        """The reason the game ended, or None: the snake's reason cell."""
        return self.view.cell(self.snake, self.f["reason"])

    def length(self):
        return readings.length(self._parts())

    def score(self):
        return readings.score(self._eaten())

    # ---- births ----
    def _new_part(self, at):
        marks, _given = readings.place(self._board(), at[0], at[1])
        part = self._thing(self.k["part"], self.snake)
        self._cell(part, self.f["x"], marks[0])
        self._cell(part, self.f["y"], marks[1])
        return part

    def _ask_apple(self):
        """Chance is asked for a place; each answer is a device report on the list, written before it is used. Asked again when the place is
        off the board or a living part holds it."""
        for _ in range(self.asks):
            got = self.chance()
            if got is None:
                return None
            self._cell(self.dev["chance"], self.f["x"], got[0])
            self._cell(self.dev["chance"], self.f["y"], got[1])
            on, _given = readings.on_the_board(self._board(), got)
            if not on:
                continue
            if readings.bite(got, self._part_places()):
                continue
            apple = self._thing(self.k["apple"], self.board)
            self._cell(apple, self.f["x"], got[0])
            self._cell(apple, self.f["y"], got[1])
            return apple
        return None

    def _end(self, reason, words):
        self._cell(self.snake, self.f["reason"], reason)
        self._cell(self.snake, self.f["words"], " ".join(str(words).split()) or "none")
        self._put("END", self.snake)

    # ---- one tick ----
    def step(self):
        """One tick, in the order of PLAN-SNAKE 3.5 as ADDENDUM 1 corrects it (read first, then write). Returns the tick, or None when the game is over."""
        if self.over() is not None:
            return None
        self.tick = readings.next_tick(self.tick)
        # 1. the key report is written first; a key that reverses the direction is ignored
        name = self.keys(self.tick)
        if name is not None:
            self._cell(self.dev["keys"], self.f["key"], name)
            axis, sign = L.lookup(self.directions, name)
            if not readings.reverse(self._direction_now(), readings.direction(axis, sign)):
                self._cell(self.snake, self.f["direction"], name)
        # 2. the next place of the head
        parts = self._parts()
        head = readings.head(parts)
        ahead = readings.next_place(self._place_of(head), self._direction_now())
        # 3. on the board?
        on, words = readings.on_the_board(self._board(), ahead)
        if not on:
            self._end("wall", words)
            return self.tick
        # 4. eat?
        eating = False
        eaten = None
        for apple in self._apples():
            if readings.eat(ahead, self._place_of(apple)):
                eating = True
                eaten = apple
        # 5. bite? read BEFORE any row of the move: the last part leaves in this move unless the head eats
        last = readings.tail(parts)
        staying = parts if eating else [t for t in parts if not readings.same_place(t, last)]
        held = readings.bite(ahead, [self._place_of(t) for t in staying])
        if held:
            self._end("bite", f"dot {tuple(held)}")
            return self.tick
        # no reading refused: the rows of the move, in order
        if not eating:
            self._put("END", last)
        self._new_part(ahead)
        if eating:
            self._put("END", eaten)
            self._ask_apple()
        return self.tick
