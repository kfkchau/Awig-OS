# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: experiment · the snake game as a typed program: a line of up, down, left or right turns and steps one tick, an empty line steps one tick, and the board is written after each; it is the body that play.py's screen is, with a typed line in the place of the clock. NON-GOAL: no offensive capability. Full declaration: SCOPE-STATEMENT.md. · SPDX-License-Identifier: GPL-3.0-or-later · Copyright (C) Kelvin Chau · see LICENSE and LICENSING.md
"""typed.py - THE SNAKE GAME AS A TYPED PROGRAM (AWIG-SH1-K29; the contract of experiment/kit/typed_line.py: NAME, make, line, over, finish, result).

    make(store, spec=None, chance=None) -> the program over the Game of game.py: the one list, the kept view, the same tick. Its board is drawn here from the Game's view (the text of play.py's board_text,
    which stays in play.py with the curses screen; no file of this module's import road imports curses). With no spec it is a board of 10 by 8; with no chance, apples are drawn from a fixed seed.

    line("up" | "down" | "left" | "right")   turn (a turn that reverses the snake is ignored by the game) and step one tick; the answer lines are the board and the score line
    line("")                                 step one tick, no turn
    line("q")                                ends the game: finish() writes its end
    any other line                           REFUSED: one answer line, nothing stepped
"""
import os
import random
import sys

sys.dont_write_bytecode = True

HERE = os.path.dirname(os.path.abspath(__file__))
EXPERIMENT = os.path.dirname(HERE)
if EXPERIMENT not in sys.path:
    sys.path.append(EXPERIMENT)

from base import store as S
from snake import readings
from snake.game import Game

NAME = "snake"
DEVICE = "keys"
FIELD = "key"
MEANINGS = os.path.join(HERE, "MEANINGS.tsv")
SEED = 2011                                                        # the fixed seed of the apples when no chance is given
SPEC = {"x": (0, 9), "y": (0, 7), "direction": "right", "parts": [(1, 4), (2, 4), (3, 4)], "seed": SEED}      # tail first, head last; y grows down


def load_directions():
    table = S.read_table(MEANINGS)
    return {name: (axis, int(sign)) for name, axis, sign in table["DIRECTIONS"]}


def board_text(view):
    """The board at the present tick, computed from a view alone: '.' empty, 'o' a part, '@' the head, '*' the apple; then one line of tick, score and length."""
    field = {name: view.named(name) for name in ("x", "y", "lo", "hi", "part", "apple", "snake")}
    snake = [t for t in view.order if view.kind_of(t) == field["snake"]][0]
    ranges = {}
    for axis in ("x", "y"):
        ranges[axis] = (int(view.cell(field[axis], field["lo"])), int(view.cell(field[axis], field["hi"])))
    parts = [t for t in view.living() if readings.part(view.kind_of(t), field["part"], view.holder_of(t), snake)]
    apples = [t for t in view.living() if readings.apple(view.kind_of(t), field["apple"])]
    eaten = [t for t in view.ended if readings.apple(view.kind_of(t), field["apple"])]

    def at(t):
        return (int(view.cell(t, field["x"])), int(view.cell(t, field["y"])))
    part_places = [at(t) for t in parts]
    head = readings.head(parts)
    head_place = at(head) if head is not None else None
    apple_places = [at(t) for t in apples]
    rows = []
    for y in readings.span(ranges["y"][0], ranges["y"][1]):
        row = []
        for x in readings.span(ranges["x"][0], ranges["x"][1]):
            p = (x, y)
            if head_place is not None and readings.same_place(p, head_place):
                row.append("@")
            elif readings.bite(p, part_places):
                row.append("o")
            elif readings.bite(p, apple_places):
                row.append("*")
            else:
                row.append(".")
        rows.append("".join(row))
    rows.append("tick %d score %d length %d" % (view.tick, readings.score(eaten), readings.length(parts)))
    return "\n".join(rows)


def result_line(view):
    field = {name: view.named(name) for name in ("reason", "part", "apple", "snake")}
    snake = [t for t in view.order if view.kind_of(t) == field["snake"]][0]
    parts = [t for t in view.living() if readings.part(view.kind_of(t), field["part"], view.holder_of(t), snake)]
    eaten = [t for t in view.ended if readings.apple(view.kind_of(t), field["apple"])]
    score, length = readings.score(eaten), readings.length(parts)
    if snake in view.ended:
        return "ended tick %d reason %s score %d length %d" % (view.ended[snake], view.cell(snake, field["reason"]), score, length)
    return "running tick %d score %d length %d" % (view.tick, score, length)


class Typed:
    def __init__(self, store, spec, chance):
        self.directions = load_directions()
        self.turn = []                                              # the one turn typed for the coming tick, taken by the Game's key reader
        self.quit = False
        self.game = Game(store, spec, self._key, chance, self.directions, asks=100)

    def _key(self, tick):
        return self.turn.pop() if self.turn else None

    def line(self, text):
        word = " ".join(text.split())
        if self.over():
            return []
        if word == "q":
            self.quit = True
            return []
        if word and word not in self.directions:
            return ["REFUSED: %s is no move; type up, down, left or right, or nothing to go on, or q" % word]
        if word:
            self.turn.append(word)
        self.game.step()
        return board_text(self.game.view).split("\n")

    def over(self):
        return self.quit or self.game.over() is not None

    def finish(self):
        if self.game.over() is None:
            self.game._end("quit", "q typed")

    def result(self):
        return result_line(self.game.view)


def make(store, spec=None, chance=None):
    if chance is None:
        rng = random.Random(SEED)
        chance = lambda: (rng.randrange(0, 10), rng.randrange(0, 8))
    return Typed(store, dict(spec if spec is not None else SPEC), chance)
