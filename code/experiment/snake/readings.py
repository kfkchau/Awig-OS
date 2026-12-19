# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: experiment · a separate small program project on the constitution's math atoms, ordered by the owner on 13 Nov 2026. NON-GOAL: no offensive capability. Full declaration: SCOPE-STATEMENT.md. · SPDX-License-Identifier: GPL-3.0-or-later · Copyright (C) Kelvin Chau · see LICENSE and LICENSING.md
"""readings.py - EVERY READING THE SNAKE GAME MAKES (R-ATOMS).

Each reading is one function; each returns what an atom returned. None holds a comparison or an arithmetic operator (tools of the
check: experiment/tests/check_atoms.py). The atoms are called as A.<atom>(...). A reading calls atoms only, never another reading.
A reading that an atom cannot answer is listed in experiment/runs/GAPS.md and written in experiment/base/local_readings.py.
"""
import sys

sys.dont_write_bytecode = True

from base import atoms as A


def board(spec_x, spec_y):
    """BOARD (W10): the two place fields as dimensions, built here once and kept by the game. spec = (kind, setup)."""
    return (A.dimension(A.REF, "x", spec_x[0], spec_x[1]), A.dimension(A.REF, "y", spec_y[0], spec_y[1]))


def place(dims, mark_x, mark_y):
    """PLACE (W10): the pair of marks, each read through its built field, with what each field gave. A field refuses a mark outside what it declares."""
    return ((mark_x, mark_y), (dims[0]["value"](mark_x), dims[1]["value"](mark_y)))


def part(kind_of, part_kind, holder_of, snake):
    """PART (W01): of the kind part, and held by the snake."""
    return (not A.distinction(kind_of, part_kind)) and (not A.distinction(holder_of, snake))


def snake_order(parts):
    """SNAKE-ORDER (W08): the parts in the order of their slots, the first born in slot 1."""
    slots = A.distance(A.REF, parts, op="slots")
    return [slot["pair"][1][1] for slot in slots]


def head(parts):
    """HEAD (W08): the part in the last filled slot, or None when no slot is filled."""
    slots = A.distance(A.REF, parts, op="slots")
    for slot in reversed(slots):
        return slot["pair"][1][1]
    return None


def tail(parts):
    """TAIL (W08): the part in the first slot, or None when no slot is filled."""
    slots = A.distance(A.REF, parts, op="slots")
    for slot in slots:
        return slot["pair"][1][1]
    return None


def apple(kind_of, apple_kind):
    """APPLE (W01): of the kind apple."""
    return not A.distinction(kind_of, apple_kind)


def direction(axis, sign):
    """DIRECTION (W08): the axis and the direction of the sign, +1 toward the next dot and -1 against it, as the atom gives it."""
    way = A.distance(A.REF, 0, sign, op="direction")
    return (axis, way[0])


def reverse(way_a, way_b):
    """REVERSE (W01, W08): the same axis and signs that sum to the origin."""
    same_axis = not A.distinction(way_a[0], way_b[0])
    opposite = not A.distance(A.REF, way_a[1], way_b[1], op="sum")
    return same_axis and opposite


def next_place(at, way):
    """NEXT-PLACE (W01, W08): one step on the axis of the direction; the other mark stays."""
    axis, sign = way
    on_x = not A.distinction(axis, "x")
    on_y = not A.distinction(axis, "y")
    step_x = sign if on_x else 0
    step_y = sign if on_y else 0
    return (A.distance(A.REF, at[0], step_x, op="sum"), A.distance(A.REF, at[1], step_y, op="sum"))


def on_the_board(dims, at):
    """ON-THE-BOARD (W10): (True, what the fields gave) when both built fields take the marks; (False, the field's own words) when one refuses."""
    try:
        given = (dims[0]["value"](at[0]), dims[1]["value"](at[1]))
    except ValueError as refusal:
        return (False, str(refusal))
    return (True, given)


def same_place(place_a, place_b):
    """SAME-PLACE (W01): the distinction between the two places is 0."""
    return not A.distinction(place_a, place_b)


def eat(at, apple_place):
    """EAT (W01): the next place and the apple are the same place."""
    return not A.distinction(at, apple_place)


def bite(at, living_places):
    """BITE (W02): the dot of the next place among the living parts' places; empty when none holds it."""
    return A.dot(at, living_places)


def length(parts):
    """LENGTH (W08): the count of the living parts."""
    return A.distance(A.REF, parts, op="count")


def score(eaten):
    """SCORE (W08): the count of the apples that ended."""
    return A.distance(A.REF, eaten, op="count")


def next_tick(tick):
    """NEXT-TICK (W08): the tick and one step."""
    return A.distance(A.REF, tick, 1, op="sum")


def span(lo, hi):
    """SPAN (W06, W01, W08): the marks of the segment from lo to hi, each the next of the one before; the segment refuses a start after its stop."""
    A.line(A.REF, lo, hi)
    marks = [lo]
    at = lo
    while A.distinction(at, hi):
        at = A.distance(A.REF, at, 1, op="sum")
        marks.append(at)
    return marks


def number(text):
    """NUMBER (W07): the whole number a mark stands for at the measure 1, the dot the unit reads for it; None when the mark names no dot."""
    return A.unit(A.REF, figure=text, measure=1)["dot"]
