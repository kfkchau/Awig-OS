# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: experiment · a separate small program project on the constitution's math atoms, ordered by the owner on 13 Nov 2026 and widened by him on 21 Nov 2026. NON-GOAL: no offensive capability. Full declaration: SCOPE-STATEMENT.md. · SPDX-License-Identifier: GPL-3.0-or-later · Copyright (C) Kelvin Chau · see LICENSE and LICENSING.md
"""local_readings.py (notes) - THE READINGS NO ATOM ANSWERS. Each is marked GAP and listed in experiment/notes/runs/GAPS.md.

Each is the smallest local function that lets the notes program run. None bends an atom.
"""
import hashlib
import sys

sys.dont_write_bytecode = True


def sha256_hex(text):
    """GAP-N1: the sha256 of the text's UTF-8 bytes, in lowercase hex letters. No atom of the words module computes a hash of a text."""
    return hashlib.sha256(text.encode("utf-8")).hexdigest()
