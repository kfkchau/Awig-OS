# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: experiment · a separate small program project on the constitution's math atoms, ordered by the owner on 13 Nov 2026 and widened by him on 21 Nov 2026. NON-GOAL: no offensive capability. Full declaration: SCOPE-STATEMENT.md. · SPDX-License-Identifier: GPL-3.0-or-later · Copyright (C) Kelvin Chau · see LICENSE and LICENSING.md
"""readings.py - EVERY READING THE CLOCK WITH PLACES MAKES (R-ATOMS).

Each reading is one function; each returns what an atom returned. None holds a comparison or an arithmetic operator (checked by
experiment/kit/check_program.py). The atoms are called as A.<atom>(...). A reading calls atoms only, never another reading.
A sum is laid as two differences (a + b is the difference from the opposite of b to a): the atom's op sum lays one step at a time, and the
atom's op difference does not (finding in runs/NOTES.md).
"""
import sys

sys.dont_write_bytecode = True

from base import atoms as A

HOUR_STEP = "1/60"          # the measure at which an hour mark reads as minutes: the minute is one sixtieth of the hour


def number(text):
    """NUMBER (W07): the whole number a mark stands for at the measure 1, the dot the unit reads for it; None when the mark names no dot."""
    return A.unit(A.REF, figure=text, measure=1)["dot"]


def hours_as_minutes(hours):
    """HOURS-AS-MINUTES (W07): the dot an hour mark names when the line's step is one minute (the mark read at the measure of one sixtieth)."""
    return A.unit(A.REF, figure=hours, measure=HOUR_STEP)["dot"]


def to_minutes(hours, minutes):
    """TO-MINUTES (W07, W08): the minutes of a time of hours and minutes: the hours read at the minute step, then the minutes laid on them (two differences)."""
    whole = A.unit(A.REF, figure=hours, measure=HOUR_STEP)["dot"]
    opposite = A.distance(A.REF, minutes, 0, op="difference")
    return A.distance(A.REF, opposite, whole, op="difference")


def later(a, b):
    """LATER (W08): a and b laid on it: the difference from the opposite of b to a."""
    opposite = A.distance(A.REF, b, 0, op="difference")
    return A.distance(A.REF, opposite, a, op="difference")


def earlier(a, b):
    """EARLIER (W08): a less b: the atom's difference is its second number less its first, so b is given first."""
    return A.distance(A.REF, b, a, op="difference")


def day_turn(minutes, day):
    """DAY-TURN (W01, W08): the pair (which day, the minutes of that day). Which day is next when the difference from the day's length is not below zero,
    before when the minutes are below zero, else same. The direction of a difference is None at zero and (+1, 0, 1) above, (-1, 0, 1) below; its first member is read by W01 against 1."""
    past = A.distance(A.REF, day, minutes, op="difference")
    way = A.distance(A.REF, 0, past, op="direction")
    if way is None or not A.distinction(way[0], 1):
        return ("next", past)
    low = A.distance(A.REF, 0, minutes, op="direction")
    if low is not None and A.distinction(low[0], 1):
        opposite = A.distance(A.REF, day, 0, op="difference")
        return ("before", A.distance(A.REF, opposite, minutes, op="difference"))
    return ("same", minutes)


def in_range(n, top):
    """IN-RANGE (W01, W08): true when n is not below zero and not above top: the direction of n from zero, and of the difference n less top, each read against 1."""
    low = A.distance(A.REF, 0, n, op="direction")
    if low is not None and A.distinction(low[0], 1):
        return False
    over = A.distance(A.REF, 0, A.distance(A.REF, top, n, op="difference"), op="direction")
    return not (over is not None and not A.distinction(over[0], 1))


def hours_and_minutes(minutes):
    """HOURS-AND-MINUTES (W01, W07, W08): the pair (whole hours, minutes left) of a count of minutes: the hour count goes up while the next hour mark, read at the minute step, is not above the minutes."""
    hours = 0
    while True:
        following = A.distance(A.REF, hours, 1, op="sum")
        mark = A.unit(A.REF, figure=following, measure=HOUR_STEP)["dot"]
        way = A.distance(A.REF, 0, A.distance(A.REF, mark, minutes, op="difference"), op="direction")
        if way is not None and A.distinction(way[0], 1):
            break
        hours = following
    whole = A.unit(A.REF, figure=hours, measure=HOUR_STEP)["dot"]
    return (hours, A.distance(A.REF, whole, minutes, op="difference"))


def time_distance(a, b):
    """TIME-DISTANCE (W11): the distance, without a sign, of two time dots on the line of the measure 1 (the minute)."""
    return A.time(A.REF, (a, b), 0, 1, 1)["time_distance"]


def tally(things):
    """TALLY (W08, op count): the count of a list of things that are each named once (places, ended places, sets, refused lines)."""
    return A.distance(A.REF, things, op="count")


def next_number(n):
    """NEXT-NUMBER (W08): the number and one step (the number of the next typed line, the next hour)."""
    return A.distance(A.REF, n, 1, op="sum")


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


def refusals(cell_keys, reason_field):
    """REFUSALS (W01): the things (line reports) that hold a cell on the reason field."""
    return [key[0] for key in cell_keys if not A.distinction(key[1], reason_field)]


def on_field(rows, thing, field):
    """ON-FIELD (W01): the ids of the CELL rows of the list that are cells of the thing on the field (the sets of the base clock)."""
    return [r[0] for r in rows if not A.distinction(r[2], "CELL") and not A.distinction(r[3], thing) and not A.distinction(r[4], field)]
