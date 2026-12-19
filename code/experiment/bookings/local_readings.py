# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: experiment · a separate small program project on the constitution's math atoms, ordered by the owner on 13 Nov 2026 and widened by him on 21 Nov 2026. NON-GOAL: no offensive capability. Full declaration: SCOPE-STATEMENT.md. · SPDX-License-Identifier: GPL-3.0-or-later · Copyright (C) Kelvin Chau · see LICENSE and LICENSING.md
"""local_readings.py (bookings) - THE READINGS NO ATOM ANSWERS. Each is marked GAP and listed in experiment/bookings/runs/GAPS.md.

Each is the smallest local function that lets the calendar run. None bends an atom.
"""
import re
import sys

sys.dont_write_bytecode = True


def mark(text):
    """GAP-B1: the text itself when it has the shape of a typed mark (digits, with a minus mark before them or none, and a dot and digits after); None when not.
    Carried from the calculator's GAP-C1: the shape of a typed mark is a question about letters, and W07 unit reads a mark through Fraction, which also accepts a plus sign, an underscore, an exponent and a slash."""
    return text if re.fullmatch(r"-?[0-9]+(\.[0-9]+)?", text) else None
