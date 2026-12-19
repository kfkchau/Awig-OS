# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: experiment · a separate small program project on the constitution's math atoms, ordered by the owner on 13 Nov 2026 and widened by him on 21 Nov 2026. NON-GOAL: no offensive capability. Full declaration: SCOPE-STATEMENT.md. · SPDX-License-Identifier: GPL-3.0-or-later · Copyright (C) Kelvin Chau · see LICENSE and LICENSING.md
"""readings.py - EVERY READING THE COUNTER MAKES (R-ATOMS).

Each reading is one function; each returns what an atom returned. None holds a comparison or an arithmetic operator (checked by
experiment/kit/check_program.py). The atoms are called as A.<atom>(...). A reading calls atoms only, never another reading.
"""
import sys

sys.dont_write_bytecode = True

from base import atoms as A


def number(text):
    """NUMBER (W07): the whole number a mark stands for at the measure 1, the dot the unit reads for it; None when the mark names no dot."""
    return A.unit(A.REF, figure=text, measure=1)["dot"]


def unit_name(word):
    """UNIT-NAME (W07): the name of a unit, a quality the atom takes from a word; the atom refuses a name that is no text or an empty text."""
    return A.unit(A.REF, name=word)["tag"]["name"]


def more(amount, n):
    """MORE (W08 op sum): the amount and n steps more."""
    return A.distance(A.REF, amount, n, op="sum")


def less(amount, n):
    """LESS (W08 op difference): the amount less n. The atom's difference is its second number less its first, so n is given first."""
    return A.distance(A.REF, n, amount, op="difference")


def left(amount, limit):
    """LEFT (W08 op difference): the limit less the amount."""
    return A.distance(A.REF, amount, limit, op="difference")


def above_zero(n):
    """ABOVE-ZERO (W08 op direction, W01): true when n is above zero; the direction is None at zero and (-1, 0, 1) below."""
    way = A.distance(A.REF, 0, n, op="direction")
    return way is not None and not A.distinction(way[0], 1)


def below_zero(n):
    """OVER (W08 op direction, W01): true when n is below zero (a difference that runs against the direction): the direction's first member is the same as -1."""
    way = A.distance(A.REF, 0, n, op="direction")
    return way is not None and not A.distinction(way[0], A.distance(A.REF, 1, 0, op="difference"))


def full(amount, limit):
    """FULL (W01): true when the amount is the limit (distinction 0)."""
    return not A.distinction(amount, limit)


def same(a, b):
    """SAME (W01): true when a and b are the same (distinction 0)."""
    return not A.distinction(a, b)


def same_word(typed, rows):
    """SAME-WORD (W01): the row of the table whose first field is the same word as the typed one (distinction 0); None when no row is."""
    for row in rows:
        if not A.distinction(row[0], typed):
            return row
    return None


def is_kind(kind_of, kind):
    """KIND-IS (W01): a thing is of a kind when its kind is that kind."""
    return not A.distinction(kind_of, kind)


def tally(things):
    """TALLY (W08, op count): the count of a list of things that are each named once (counters, refused lines); the count of no thing is the origin."""
    return A.distance(A.REF, things, op="count")


def next_number(n):
    """NEXT-NUMBER (W08): the number and one step (the number of the next typed line)."""
    return A.distance(A.REF, n, 1, op="sum")


def refusals(cell_keys, reason_field):
    """REFUSALS (W01): the things (line reports) that hold a cell on the reason field."""
    return [key[0] for key in cell_keys if not A.distinction(key[1], reason_field)]


def changed(rows, amount_field, births):
    """CHANGED (W01): the ids of the CELL rows of the list on the amount field written at another line than the birth of their counter (births: counter id as text -> its tick)."""
    return [r[0] for r in rows if not A.distinction(r[2], "CELL") and not A.distinction(r[4], amount_field) and A.distinction(r[1], births.get(r[3]))]
