#!/usr/bin/env python3
# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: build-tooling · OS-architecture vocabulary (a standard-library reader of a candidate copy: its lines with the payload after the tab left off, and the names table of its births with the spelling
# each column writes; it opens the two files of the folder it is given, writes no row and edits no table).
# NON-GOAL: no offensive capability.
# Validate by reading and by running its module. Full declaration: SCOPE-STATEMENT.md. · SPDX-License-Identifier: GPL-3.0-or-later · Copyright (C) Kelvin Chau · see LICENSE and LICENSING.md
"""copy_reader.py - THE READER OF A CANDIDATE COPY (AWIG-SW6E PART 6, sitting 1: read_copy and copy_table moved, unchanged, from tools/constitution/scenarios.py, the scenario run, a tool of proof).

    read_copy(d)             -> (lines, names): the lines of the folder d (candidate-founding.lines) with the payload after the tab left off, and [(id, name)] of candidate-names.tsv; the copy is read, never written
    copy_table(names, lines) -> the names table of the copy, with the spelling each column writes

the product's one entry (the ask over a copy) and the shell's makers read a copy through this module, so the product loads no proof tool; scenarios.py imports both names back for its own callers.
"""
import sys

sys.dont_write_bytecode = True

import os

if not __package__:                    # run by its path: the repository root on the path, the package named and imported
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
    __package__ = "tools.constitution"
    __import__(__package__)
from . import loop

rs = loop.rs
line_form = loop.line_form


def read_copy(d):
    """-> (lines, names): the lines of a candidate folder (candidate-founding.lines) with the payload after the tab left off (it is a reference to a blob that no region reads; tools/views/reader.py does the same), and
    [(id, name)] of candidate-names.tsv. The copy is read, never written."""
    with open(os.path.join(d, "candidate-founding.lines"), encoding="utf-8", newline="") as fh:
        lines = [ln.partition("\t")[0] + "\n" for ln in fh.read().split("\n") if ln]
    names = []
    with open(os.path.join(d, "candidate-names.tsv"), encoding="utf-8", newline="") as fh:
        for ln in fh.read().split("\n"):
            if ln:
                i, _, n = ln.partition("\t")
                names.append((i, n))
    return lines, names


def copy_table(names, lines=()):
    """The names table of a candidate copy. NOTE[GL1] the names file holds the births only, not the spelling each column writes: a thing born with a kind prefix (op:MEM-GRANT) is written without it by the columns, so its name here is the
    name without the prefix (line_form.KIND_PREFIXES) when no other birth holds that name, else it keeps the prefix; a name born twice keeps its first birth and the second is written name#id (tools/views/reader.py candidate_table does the second).
    Where a name kept its prefix and a region row of the lines still shows the text the columns wrote (the region's object is named from the written text of its target: RGN.operation.key-bind for op:key-bind), the table spells that thing
    so in the object and target columns: the spelling is read from the rows, never guessed."""
    held = set(n for _, n in names)
    births, families = {}, {}
    for i, n in names:
        key = n
        for p in line_form.KIND_PREFIXES:
            if n.startswith(p):
                if n[len(p):] not in held:
                    key = n[len(p):]
                break
        if key in births:
            key = "%s#%s" % (key, i)
        family, births[key] = line_form.parse_family(i)
        if family != line_form.ID_FAMILY:
            families[key] = family
    table = line_form.NameTable(births, {}, [], [], families)
    spellings = {}
    for ln in lines:
        row = line_form.decode_line(ln, table)[0]
        act = row["action"]
        if isinstance(act, line_form.Detailed) and act.value == rs.REGION:
            ax = table.names[line_form.parse_id(act.extra)]
            head = "%s.%s." % (rs.NAME_FAMILY, ax)
            if row["object"] != rs.region_name(ax, row["target"]) and row["object"].startswith(head) and row["target"] in table.births:
                for col in ("object", "target"):
                    spellings[(col, table.births[row["target"]])] = row["object"][len(head):]
    return line_form.NameTable(births, spellings, [], [], families) if spellings else table


if __name__ == "__main__":
    print(__doc__)
