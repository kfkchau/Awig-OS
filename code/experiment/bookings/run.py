# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: experiment · a separate small program project on the constitution's math atoms, ordered by the owner on 13 Nov 2026 and widened by him on 21 Nov 2026. NON-GOAL: no offensive capability. Full declaration: SCOPE-STATEMENT.md. · SPDX-License-Identifier: GPL-3.0-or-later · Copyright (C) Kelvin Chau · see LICENSE and LICENSING.md
"""run.py - hands the calendar of bookings to the kit. Run: python3 experiment/bookings/run.py [--script FILE | --replay LIST] --out DIR  (no mode: lines from the keyboard)"""
import os
import sys

sys.dont_write_bytecode = True

EXPERIMENT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, EXPERIMENT)
sys.path.insert(0, os.path.join(EXPERIMENT, "kit"))

import typed_line
from bookings import bookings

sys.exit(typed_line.main(bookings))
