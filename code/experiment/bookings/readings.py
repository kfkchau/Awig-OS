# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: experiment · a separate small program project on the constitution's math atoms, ordered by the owner on 13 Nov 2026 and widened by him on 21 Nov 2026. NON-GOAL: no offensive capability. Full declaration: SCOPE-STATEMENT.md. · SPDX-License-Identifier: GPL-3.0-or-later · Copyright (C) Kelvin Chau · see LICENSE and LICENSING.md
"""readings.py - EVERY READING THE CALENDAR OF BOOKINGS MAKES (R-ATOMS).

Each reading is one function; each returns what an atom returned. None holds a comparison or an arithmetic operator (checked by
experiment/kit/check_program.py). The atoms are called as A.<atom>(...). A reading calls atoms only, never another reading.
"""
import sys

sys.dont_write_bytecode = True

from base import atoms as A


def number(text):
    """NUMBER (W07): the whole number a mark stands for at the measure 1, the dot the unit reads for it; None when the mark names no dot."""
    return A.unit(A.REF, figure=text, measure=1)["dot"]


def segment(start, stop):
    """SEGMENT (W06): the segment from start to stop on the line; the atom refuses (ValueError) a segment that runs backward."""
    return A.line(A.REF, start, stop)


def venn(asked, other):
    """VENN (W09): the word of the segment asked against the other segment: ONE, NS, EM, NSi, EMi, UR, AD or IN. The atom refuses a side of one dot (ValueError)."""
    return A.nested(A.REF, asked, other)


def in_segment(place, start, stop):
    """IN-SEGMENT (W08, W01): the dot is in the segment when the distance from the start to it, laid by sum before the distance from it to the stop, gives the segment's own distance."""
    first = A.distance(A.REF, start, place, op="distance")
    second = A.distance(A.REF, place, stop, op="distance")
    whole = A.distance(A.REF, start, stop, op="distance")
    laid = A.distance(A.REF, first, second, op="sum")
    return not A.distinction(laid, whole)


def same(a, b):
    """SAME (W01): two things are the same when their distinction is 0."""
    return not A.distinction(a, b)


def same_word(typed, words):
    """SAME-WORD (W01): the row of the table whose first field is the same word as the typed one (distinction 0); None when no row is."""
    for row in words:
        if not A.distinction(row[0], typed):
            return row
    return None


def booking(kind_of, booking_kind):
    """BOOKING (W01): a thing is a booking when its kind is the kind booking."""
    return not A.distinction(kind_of, booking_kind)


def tally(things):
    """TALLY (W08, op count): the count of a list of things that are each named once (bookings, refusals)."""
    return A.distance(A.REF, things, op="count")


def next_tick(tick):
    """NEXT-TICK (W08): the line number and one step."""
    return A.distance(A.REF, tick, 1, op="sum")


def refusals(cell_keys, reason_field):
    """REFUSALS (W01): the things (line reports) that hold a cell on the reason field."""
    return [key[0] for key in cell_keys if not A.distinction(key[1], reason_field)]
