# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: experiment · a separate small program project on the constitution's math atoms, ordered by the owner on 13 Nov 2026 and widened by him on 21 Nov 2026. NON-GOAL: no offensive capability. Full declaration: SCOPE-STATEMENT.md. · SPDX-License-Identifier: GPL-3.0-or-later · Copyright (C) Kelvin Chau · see LICENSE and LICENSING.md
"""readings.py - EVERY READING THE GAME OF LAYERS MAKES (R-ATOMS).

Each reading is one function; each returns what an atom returned. None holds a comparison or an arithmetic operator (checked by
experiment/kit/check_program.py). The atoms are called as A.<atom>(...). A reading calls atoms only, never another reading.
A step back is never written as a negative number: it is what the atom's difference of 1 and 0 returned.
"""
import sys

sys.dont_write_bytecode = True

from base import atoms as A


def number(text):
    """NUMBER (W07): the whole number a mark stands for at the measure 1, the dot the unit reads for it; None when the mark names no dot."""
    return A.unit(A.REF, figure=text, measure=1)["dot"]


def shift(n, by):
    """SHIFT (W08 op sum): the place n and by steps laid on it."""
    return A.distance(A.REF, n, by, op="sum")


def across(n, back):
    """ONE-ACROSS (W08): the place one step to the right; one step to the left when back is true (the step is the atom's difference of 1 and 0)."""
    if back:
        return A.distance(A.REF, n, A.distance(A.REF, 1, 0, op="difference"), op="sum")
    return A.distance(A.REF, n, 1, op="sum")


def down(n):
    """ONE-DOWN (W08 op sum): the row one step down."""
    return A.distance(A.REF, n, 1, op="sum")


def next_number(n):
    """NEXT-NUMBER (W08): the number and one step."""
    return A.distance(A.REF, n, 1, op="sum")


def within(n, low, high):
    """IN-FIELD (W08 ops difference and direction, W01): true when n is not before low and not after high. A way that is below zero (the atom's difference of 1 and 0, read by W01) puts n outside."""
    below = A.distance(A.REF, 1, 0, op="difference")
    for first, second in ((low, n), (n, high)):
        gap = A.distance(A.REF, first, second, op="difference")
        way = A.distance(A.REF, 0, gap, op="direction")
        if way is not None and not A.distinction(way[0], below):
            return False
    return True


def same_place(x1, y1, x2, y2):
    """SAME-PLACE (W01): true when the across and the down are each the same (distinction 0)."""
    return not A.distinction(x1, x2) and not A.distinction(y1, y2)


def free(blocks, x, y):
    """FREE (W01): true when no block of the list (a triple of thing, across, down) holds the place (x, y)."""
    for block in blocks:
        if not A.distinction(block[1], x) and not A.distinction(block[2], y):
            return False
    return True


def above(y, other):
    """ABOVE (W08 ops difference and direction, W01): true when row y is above row other: the difference of y to other has the direction of 1."""
    gap = A.distance(A.REF, y, other, op="difference")
    way = A.distance(A.REF, 0, gap, op="direction")
    return way is not None and not A.distinction(way[0], 1)


def rows_under(y, rows):
    """ROWS-UNDER (W08 op count, with the difference and the direction, W01): the count of the rows of the list that row y is above."""
    under = []
    for other in rows:
        gap = A.distance(A.REF, y, other, op="difference")
        way = A.distance(A.REF, 0, gap, op="direction")
        if way is not None and not A.distinction(way[0], 1):
            under.append(other)
    return A.distance(A.REF, under, op="count")


def on_row(blocks, y):
    """ON-ROW (W01): the things of the triples (thing, across, down) whose down is the same as y."""
    return [b[0] for b in blocks if not A.distinction(b[2], y)]


def full_row(on_the_row, places):
    """FULL-ROW (W08 op count, W01): true when the count of the blocks of the row is the count of the places across the field (the field's width)."""
    return not A.distinction(A.distance(A.REF, on_the_row, op="count"), A.distance(A.REF, places, op="count"))


def next_piece(order, name):
    """NEXT-PIECE (W08 op slots and op sum, W01): the name in the slot after the one that holds name; the first name after the last."""
    slots = A.distance(A.REF, order, op="slots")
    for slot in slots:
        if not A.distinction(slot["pair"][1][1], name):
            after = A.distance(A.REF, slot["slot"], 1, op="sum")
            for other in slots:
                if not A.distinction(other["slot"], after):
                    return other["pair"][1][1]
    for slot in slots:
        return slot["pair"][1][1]
    return None


def same_word(typed, rows):
    """SAME-WORD (W01): the row of the table whose first field is the same word as the typed one (distinction 0); None when no row is."""
    for row in rows:
        if not A.distinction(row[0], typed):
            return row
    return None


def same(a, b):
    """SAME (W01): true when a and b are the same (distinction 0)."""
    return not A.distinction(a, b)


def is_kind(kind_of, kind):
    """KIND-IS (W01): a thing is of a kind when its kind is that kind."""
    return not A.distinction(kind_of, kind)


def last(things):
    """LAST (W08): the thing in the last filled slot, or None when no slot is filled."""
    for slot in reversed(A.distance(A.REF, things, op="slots")):
        return slot["pair"][1][1]
    return None


def tally(things):
    """TALLY (W08, op count): the count of a list of things that are each named once."""
    return A.distance(A.REF, things, op="count")


def refusals(cell_keys, reason_field):
    """REFUSALS (W01): the things (line reports) that hold a cell on the reason field."""
    return [key[0] for key in cell_keys if not A.distinction(key[1], reason_field)]
