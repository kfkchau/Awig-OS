# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: experiment · a separate small program project on the constitution's math atoms, ordered by the owner on 13 Nov 2026. NON-GOAL: no offensive capability. Full declaration: SCOPE-STATEMENT.md. · SPDX-License-Identifier: GPL-3.0-or-later · Copyright (C) Kelvin Chau · see LICENSE and LICENSING.md
"""atoms.py - imports the words module from the package tools.constitution BY NAME (read only, no copy) and offers its atoms to the game.

The package rule of the main project: a caller outside the package imports a deciding file from tools.constitution by name; a script run by its path first puts the repository root on the path (done below). No deciding file is opened by a file path.

The module is run in no mode of its own: loading it only walks its own syntax tree. No bytecode file is written next to it.
REF is the one reference every reading uses: the origin 0 and the direction toward 1, the measure 1 (a step is one laying).
"""
import hashlib
import inspect
import os
import sys

sys.dont_write_bytecode = True

HERE = os.path.dirname(os.path.abspath(__file__))
EXPERIMENT = os.path.dirname(HERE)
REPO = os.path.dirname(EXPERIMENT)
if REPO not in sys.path:
    sys.path.insert(0, REPO)             # a script run by its path puts the repository root on the path first

from tools.constitution import words as _W

# the sha256 of the source text the loaded module was read from (taken from the module, not from a file path)
WORDS_SHA256 = hashlib.sha256(inspect.getsource(_W).encode("utf-8")).hexdigest()

distinction = _W.distinction
dot = _W.dot
tag = _W.tag
direction = _W.direction
bound = _W.bound
line = _W.line
unit = _W.unit
distance = _W.distance
nested = _W.nested
dimension = _W.dimension
time = _W.time
entity = _W.entity
world = _W.world
region = _W.region
Ref = _W.Ref

# every atom of the module: id -> function name (the words W.. and the constructions C..)
ATOM_IDS = {fn.word_id: fn.__name__ for fn in list(_W.WORDS) + list(_W.CONSTRUCTIONS)}
ATOM_NAMES = {name: wid for wid, name in ATOM_IDS.items()}
ATOM_LINES = {}
import inspect as _inspect
for _fn in list(_W.WORDS) + list(_W.CONSTRUCTIONS):
    ATOM_LINES[_fn.word_id] = _inspect.getsourcelines(_fn)[1]

REF = Ref(0, 1, lambda x: 1 if x == 0 else 0, measure=1, ticks=(0,), universe=(0, 1))

# ADDED 2026-11-13 (urban module, PLAN-URBAN-1; additions only): two more atoms offered by name, and the Ref of a plan's own ticks.
change = _W.change
crossing = _W.crossing
mece_breakdown = _W.mece_breakdown
