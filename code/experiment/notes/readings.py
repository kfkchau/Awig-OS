# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: experiment · a separate small program project on the constitution's math atoms, ordered by the owner on 13 Nov 2026 and widened by him on 21 Nov 2026. NON-GOAL: no offensive capability. Full declaration: SCOPE-STATEMENT.md. · SPDX-License-Identifier: GPL-3.0-or-later · Copyright (C) Kelvin Chau · see LICENSE and LICENSING.md
"""readings.py - EVERY READING THE NOTES PROGRAM MAKES (R-ATOMS).

Each reading is one function; each returns what an atom returned. None holds a comparison or an arithmetic operator (checked by
experiment/kit/check_program.py). The atoms are called as A.<atom>(...). A reading calls atoms only, never another reading.
"""
import sys

sys.dont_write_bytecode = True

from base import atoms as A


def same_text(a, b):
    """SAME-TEXT (W01): two hashes are one when their distinction is 0: the two texts are one text."""
    return not A.distinction(a, b)


def same_word(typed, rows):
    """SAME-WORD (W01): the row of the table whose first field is the same as the typed one (distinction 0); None when no row is."""
    for row in rows:
        if not A.distinction(row[0], typed):
            return row
    return None


def names_of_one_text(pairs, anchor):
    """NAMES-OF-ONE-TEXT (W02, W01): the pairs (name thing, hash of its text) that are the dot of the anchor under the distinction 'names another text',
    in the order of the list given. The atom gives the dot; each pair of the list is told from its members by W01."""
    def another(a, b):
        return A.distinction(a[1], b[1])
    held = A.dot(anchor, pairs, another)
    out = []
    for pair in pairs:
        for member in held:
            if not A.distinction(pair, member):
                out.append(pair)
                break
    return out


def one_text(pairs, a, b):
    """SAME-NAMES-TEXT (W02, W01): true when the two pairs are one dot of the pairs under the distinction 'names another text' (the atom's d of the two dots is 0)."""
    def another(x, y):
        return A.distinction(x[1], y[1])
    return not A.dot(a, pairs, another, other=b)


def is_kind(kind_of, kind):
    """KIND-IS (W01): a thing is of a kind when its kind is that kind."""
    return not A.distinction(kind_of, kind)


def tally(things):
    """TALLY (W08, op count): the count of a list of things that are each named once (names, texts, ended, refused, living)."""
    return A.distance(A.REF, things, op="count")


def next_number(n):
    """NEXT-NUMBER (W08): the number and one step (the number of the next typed line)."""
    return A.distance(A.REF, n, 1, op="sum")


def refusals(cell_keys, reason_field):
    """REFUSALS (W01): the things (line reports) that hold a cell on the reason field."""
    return [key[0] for key in cell_keys if not A.distinction(key[1], reason_field)]
