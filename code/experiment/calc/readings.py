# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: experiment · a separate small program project on the constitution's math atoms, ordered by the owner on 13 Nov 2026 and widened by him on 21 Nov 2026. NON-GOAL: no offensive capability. Full declaration: SCOPE-STATEMENT.md. · SPDX-License-Identifier: GPL-3.0-or-later · Copyright (C) Kelvin Chau · see LICENSE and LICENSING.md
"""readings.py - EVERY READING THE CALCULATOR MAKES (R-ATOMS).

Each reading is one function; each returns what an atom returned. None holds a comparison or an arithmetic operator (checked by
experiment/kit/check_program.py). The atoms are called as A.<atom>(...). A reading calls atoms only, never another reading.
"""
import sys

sys.dont_write_bytecode = True

from base import atoms as A


def number(text):
    """NUMBER (W07): the whole number a mark stands for at the measure 1, the dot the unit reads for it; None when the mark names no dot."""
    return A.unit(A.REF, figure=text, measure=1)["dot"]


def plus(a, b):
    """PLUS (W08, op sum): lay a, then b steps from a in the direction of b's sign; the far end."""
    return A.distance(A.REF, a, b, op="sum")


def minus(a, b):
    """MINUS (W08, op difference): a less b. The atom's difference is its second number less its first, so b comes first."""
    return A.distance(A.REF, b, a, op="difference")


def separation(a, b):
    """DISTANCE (W08, op distance): the distance from a to b, without its sign."""
    return A.distance(A.REF, a, b, op="distance")


def how_many(numbers):
    """COUNT (W08, op count): the members of the set of numbers, each placed once."""
    return A.distance(A.REF, numbers, op="count")


def tally(things):
    """TALLY (W08, op count): the count of a list of things that are each named once (calculations, refusals)."""
    return A.distance(A.REF, things, op="count")


def next_tick(tick):
    """NEXT-TICK (W08): the line number and one step."""
    return A.distance(A.REF, tick, 1, op="sum")


def calculation(kind_of, calculation_kind):
    """CALCULATION (W01): a thing is a calculation when its kind is the kind calculation."""
    return not A.distinction(kind_of, calculation_kind)


def nth(things, n):
    """THE-NTH (W01, W08): the thing in the slot n of the counting line over the things, the first in slot 1; None when no slot n is filled."""
    for slot in A.distance(A.REF, things, op="slots"):
        if not A.distinction(slot["slot"], n):
            return slot["pair"][1][1]
    return None


def last(things):
    """LAST (W08): the thing in the last filled slot, or None when no slot is filled."""
    for slot in reversed(A.distance(A.REF, things, op="slots")):
        return slot["pair"][1][1]
    return None


def same_word(typed, words):
    """SAME-WORD (W01): the row of the table of words whose first field is the same word as the typed one (distinction 0); None when no row is."""
    for row in words:
        if not A.distinction(row[0], typed):
            return row
    return None


def refusals(cell_keys, reason_field):
    """REFUSALS (W01): the things (line reports) that hold a cell on the reason field."""
    return [key[0] for key in cell_keys if not A.distinction(key[1], reason_field)]
