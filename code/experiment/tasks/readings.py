# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: experiment · a separate small program project on the constitution's math atoms, ordered by the owner on 13 Nov 2026 and widened by him on 21 Nov 2026. NON-GOAL: no offensive capability. Full declaration: SCOPE-STATEMENT.md. · SPDX-License-Identifier: GPL-3.0-or-later · Copyright (C) Kelvin Chau · see LICENSE and LICENSING.md
"""readings.py - EVERY READING THE TASK LIST MAKES (R-ATOMS).

Each reading is one function; each returns what an atom returned. None holds a comparison or an arithmetic operator (checked by
experiment/kit/check_program.py). The atoms are called as A.<atom>(...). A reading calls atoms only, never another reading.
"""
import sys

sys.dont_write_bytecode = True

from base import atoms as A


def number(text):
    """NUMBER (W07): the whole number a mark stands for at the measure 1, the dot the unit reads for it; None when the mark names no dot."""
    return A.unit(A.REF, figure=text, measure=1)["dot"]


def period(first, last):
    """PERIOD (W06): the segment of days from the first day to the last day; the atom refuses (ValueError) a period that runs backward. One day is a one-dot segment."""
    return A.line(A.REF, first, last)


def before(a, b):
    """BEFORE (W08 ops difference and direction, W01): true when a is before b. The atom's difference is its second number less its first; its direction is read by W01 against 1."""
    gap = A.distance(A.REF, a, b, op="difference")
    way = A.distance(A.REF, 0, gap, op="direction")
    return way is not None and not A.distinction(way[0], 1)


def in_period(day, first, last):
    """IN-PERIOD (W08, W01): a day is in a period when it is not before the first day and the last day is not before it (each by the difference and the direction; early: the day before the first, late: the last before the day)."""
    early = A.distance(A.REF, day, first, op="difference")
    early_way = A.distance(A.REF, 0, early, op="direction")
    is_early = early_way is not None and not A.distinction(early_way[0], 1)
    late = A.distance(A.REF, last, day, op="difference")
    late_way = A.distance(A.REF, 0, late, op="direction")
    is_late = late_way is not None and not A.distinction(late_way[0], 1)
    return not is_early and not is_late


def above_zero(n):
    """ABOVE-ZERO (W08 op direction, W01): true when n is above zero; the direction is None at zero and (-1, 0, 1) below."""
    way = A.distance(A.REF, 0, n, op="direction")
    return way is not None and not A.distinction(way[0], 1)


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


def holding(cell_keys, field):
    """HOLDING (W01): the things that hold a cell on the field (the line reports of refusals, the tasks that were done)."""
    return [key[0] for key in cell_keys if not A.distinction(key[1], field)]


def tally(things):
    """TALLY (W08, op count): the count of a list of things that are each named once (tasks, dones, ended tasks, refused lines)."""
    return A.distance(A.REF, things, op="count")


def next_number(n):
    """NEXT-NUMBER (W08): the number and one step (the number of the next typed line)."""
    return A.distance(A.REF, n, 1, op="sum")
