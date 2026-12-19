# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: experiment · a separate small program project on the constitution's math atoms, ordered by the owner on 13 Nov 2026. NON-GOAL: no offensive capability. Full declaration: SCOPE-STATEMENT.md. · SPDX-License-Identifier: GPL-3.0-or-later · Copyright (C) Kelvin Chau · see LICENSE and LICENSING.md
"""local_readings.py - THE READINGS NO ATOM ANSWERS. Each is marked GAP and listed in experiment/runs/GAPS.md (the architect's findings).

Each is the smallest local function that lets the game run. None bends an atom. Each stands here, in one place, so that a count of the
local readings is a count of lines of this file.
"""
import sys

sys.dont_write_bytecode = True


def lookup(table, key):
    """GAP-1: the value a key holds in a table (the latest value of a thing on a field; the axis and sign a key name stands for)."""
    return table.get(key)


def is_ended(ended, thing):
    """GAP-2: whether a thing has an END row among the ended things."""
    return thing in ended
