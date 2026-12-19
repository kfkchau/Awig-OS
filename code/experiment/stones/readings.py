# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: experiment · a separate small program project on the constitution's math atoms, ordered by the owner on 13 Nov 2026 and widened by him on 21 Nov 2026. NON-GOAL: no offensive capability. Full declaration: SCOPE-STATEMENT.md. · SPDX-License-Identifier: GPL-3.0-or-later · Copyright (C) Kelvin Chau · see LICENSE and LICENSING.md
"""readings.py - EVERY READING THE STONES PUZZLE MAKES (R-ATOMS).

Each reading is one function; each returns what an atom returned. None holds a comparison or an arithmetic operator (checked by
experiment/kit/check_program.py). The atoms are called as A.<atom>(...). A reading calls atoms only, never another reading.
A thing that is counted is a triple (id, across, down) so that each is named once.
"""
import sys

sys.dont_write_bytecode = True

from base import atoms as A


def number(text):
    """NUMBER (W07): the whole number a mark stands for at the measure 1; None when the mark names no dot."""
    return A.unit(A.REF, figure=text, measure=1)["dot"]


def in_range(n, low, high):
    """IN-RANGE (W08 op difference and direction, W01): true when n is not below low and not above high. The difference is the second number less the first;
    its direction is None at zero, +1 above zero, -1 below, read against 1 by W01."""
    up = A.distance(A.REF, low, n, op="difference")
    way_up = A.distance(A.REF, 0, up, op="direction")
    down = A.distance(A.REF, n, high, op="difference")
    way_down = A.distance(A.REF, 0, down, op="direction")
    return (way_up is None or not A.distinction(way_up[0], 1)) and (way_down is None or not A.distinction(way_down[0], 1))


def at_least(n, low):
    """AT-LEAST (W08, W01): true when n is not below low."""
    up = A.distance(A.REF, low, n, op="difference")
    way = A.distance(A.REF, 0, up, op="direction")
    return way is None or not A.distinction(way[0], 1)


def places(width, height):
    """PLACES (W08 op sum, W01): the width laid as many times as the height; the times are counted by the same op."""
    total = 0
    times = 0
    while A.distinction(times, height):
        total = A.distance(A.REF, total, width, op="sum")
        times = A.distance(A.REF, times, 1, op="sum")
    return total


def less_one(n):
    """LESS-ONE (W08): the number less one: the op difference of 1 and the number."""
    return A.distance(A.REF, 1, n, op="difference")


def next_number(n):
    """NEXT-NUMBER (W08): the number and one step."""
    return A.distance(A.REF, n, 1, op="sum")


def next_place(across, down, width, height):
    """NEXT-PLACE (W01, W08): the place after (across, down) in the places counted in rows: across by one; at the end of a row, down by one and across at 1;
    after the last place, the first. The end of a row and of the field are read by W01."""
    if not A.distinction(across, width):
        new_across = 1
        if not A.distinction(down, height):
            new_down = 1
        else:
            new_down = A.distance(A.REF, down, 1, op="sum")
    else:
        new_across = A.distance(A.REF, across, 1, op="sum")
        new_down = down
    return (new_across, new_down)


def at_place(items, across, down):
    """SAME-PLACE (W01): the triples (id, across, down) of the list whose across and whose down are the same as the given ones (distinction 0 on each)."""
    return [t for t in items if not A.distinction(t[1], across) and not A.distinction(t[2], down)]


def on_line(items, index, value):
    """ON-THE-LINE (W01): the triples of the list whose member at the index (1 across, 2 down) is the same as the value."""
    return [t for t in items if not A.distinction(t[index], value)]


def tally(things):
    """TALLY (W08, op count): the count of a list of things that are each named once."""
    return A.distance(A.REF, things, op="count")


def all_probed(probes, stones, place_count):
    """ALL-PROBED (W08, W01): true when the count of the probes is the count of the places less the count of the stones."""
    free = A.distance(A.REF, A.distance(A.REF, stones, op="count"), place_count, op="difference")
    return not A.distinction(A.distance(A.REF, probes, op="count"), free)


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
