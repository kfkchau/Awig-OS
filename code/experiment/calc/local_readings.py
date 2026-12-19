# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: experiment · a separate small program project on the constitution's math atoms, ordered by the owner on 13 Nov 2026 and widened by him on 21 Nov 2026. NON-GOAL: no offensive capability. Full declaration: SCOPE-STATEMENT.md. · SPDX-License-Identifier: GPL-3.0-or-later · Copyright (C) Kelvin Chau · see LICENSE and LICENSING.md
"""local_readings.py (calculator) - THE READINGS NO ATOM ANSWERS. Each is marked GAP and listed in experiment/calc/runs/GAPS.md.

Each is the smallest local function that lets the calculator run. None bends an atom.
"""
import re
import sys

sys.dont_write_bytecode = True


def mark(text):
    """GAP-C1: the text itself when it has the shape of a typed mark (digits, with a minus mark before them or none, and a dot and digits after); None when not.
    The shape of a typed mark is a question about letters, and W07 unit reads a mark through Fraction, which also accepts a plus sign, an underscore, an exponent and a slash."""
    return text if re.fullmatch(r"-?[0-9]+(\.[0-9]+)?", text) else None


def reference(text):
    """GAP-C2: the digits after the letter r when the text has the shape r then digits (the result of a calculation of the tape); None when not."""
    got = re.fullmatch(r"r([0-9]+)", text)
    return got.group(1) if got else None
