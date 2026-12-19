# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: experiment · a separate small program project on the constitution's math atoms, ordered by the owner on 13 Nov 2026 and widened by him on 21 Nov 2026. NON-GOAL: no offensive capability. Full declaration: SCOPE-STATEMENT.md. · SPDX-License-Identifier: GPL-3.0-or-later · Copyright (C) Kelvin Chau · see LICENSE and LICENSING.md
"""readings.py - EVERY READING THE TOWER PUZZLE MAKES (R-ATOMS).

Each reading is one function; each returns what an atom returned. None holds a comparison or an arithmetic operator (checked by
experiment/kit/check_program.py). The atoms are called as A.<atom>(...). A reading calls atoms only, never another reading.
"""
import sys

sys.dont_write_bytecode = True

from base import atoms as A


def number(text):
    """NUMBER (W07): the whole number a mark stands for at the measure 1, the dot the unit reads for it; None when the mark names no dot."""
    return A.unit(A.REF, figure=text, measure=1)["dot"]


def above_zero(n):
    """ABOVE-ZERO (W08 op direction, W01): true when n is above zero; the direction is None at zero and (-1, 0, 1) below."""
    way = A.distance(A.REF, 0, n, op="direction")
    return way is not None and not A.distinction(way[0], 1)


def larger(a, b):
    """LARGER (W08 ops difference and direction, W01): true when a is larger than b. The atom's difference is its second number less its first, so b is given first."""
    gap = A.distance(A.REF, b, a, op="difference")
    way = A.distance(A.REF, 0, gap, op="direction")
    return way is not None and not A.distinction(way[0], 1)


def top(pairs):
    """TOP (W08, W01): the pair (thing, size) of the list whose size no other pair of the list is smaller than; None for an empty list."""
    for pair in pairs:
        beaten = False
        for other in pairs:
            gap = A.distance(A.REF, other[1], pair[1], op="difference")
            way = A.distance(A.REF, 0, gap, op="direction")
            if way is not None and not A.distinction(way[0], 1):
                beaten = True
        if not beaten:
            return pair
    return None


def stack(pairs):
    """STACK (W08, W01): the pairs (thing, size) from the largest to the smallest: each time the pair that no other remaining pair is larger than."""
    remaining = list(pairs)
    ordered = []
    while remaining:
        chosen = None
        for pair in remaining:
            beaten = False
            for other in remaining:
                gap = A.distance(A.REF, pair[1], other[1], op="difference")
                way = A.distance(A.REF, 0, gap, op="direction")
                if way is not None and not A.distinction(way[0], 1):
                    beaten = True
            if not beaten and chosen is None:
                chosen = pair
        ordered.append(chosen)
        remaining = [p for p in remaining if A.distinction(p[0], chosen[0])]
    return ordered


def on_peg(pairs, peg):
    """ON-PEG (W01): the things of the pairs (thing, peg it stands on) whose peg is the same as the given peg (distinction 0)."""
    return [p[0] for p in pairs if not A.distinction(p[1], peg)]


def tally(things):
    """TALLY (W08, op count): the count of a list of things that are each named once (disks, refused lines, moves)."""
    return A.distance(A.REF, things, op="count")


def next_number(n):
    """NEXT-NUMBER (W08): the number and one step (the number of the next typed line, the size of the next disk)."""
    return A.distance(A.REF, n, 1, op="sum")


def solved(on_last_peg, disks):
    """SOLVED (W08, W01): true when the count of the disks on the last peg is the count of the disks."""
    return not A.distinction(A.distance(A.REF, on_last_peg, op="count"), A.distance(A.REF, disks, op="count"))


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


def last(things):
    """LAST (W08): the thing in the last filled slot, or None when no slot is filled."""
    for slot in reversed(A.distance(A.REF, things, op="slots")):
        return slot["pair"][1][1]
    return None


def refusals(cell_keys, reason_field):
    """REFUSALS (W01): the things (line reports) that hold a cell on the reason field."""
    return [key[0] for key in cell_keys if not A.distinction(key[1], reason_field)]


def moved(rows, peg_field, birth_tick):
    """MOVED (W01): the ids of the CELL rows of the list on the peg field that were written at another line than the birth of the puzzle."""
    return [r[0] for r in rows if not A.distinction(r[2], "CELL") and not A.distinction(r[4], peg_field) and A.distinction(r[1], birth_tick)]
