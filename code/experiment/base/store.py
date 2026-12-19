# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: experiment · a separate small program project on the constitution's math atoms, ordered by the owner on 13 Nov 2026. NON-GOAL: no offensive capability. Full declaration: SCOPE-STATEMENT.md. · SPDX-License-Identifier: GPL-3.0-or-later · Copyright (C) Kelvin Chau · see LICENSE and LICENSING.md
"""store.py - THE ONE LIST (R-STORE, R-ID).

One text file for one game. One row a line, six fields with a tab between: id, tick, kind, a, b, c.
The id of a row is its position on the list, from 1. The file is opened for APPEND ONLY (mode 'a'); no row is read back and rewritten.
A list that already holds a row is never started again: a new game is a new file.
"""
import os
import sys

sys.dont_write_bytecode = True

KINDS = ("SEAL", "BORN", "IN", "CELL", "END")
NONE = "-"
_MEMORY = {}          # a list held in memory, chosen by Store(path, memory=True): its path -> the text of each of its rows; read_rows answers from here for such a path, and forget(path) drops it


class ListError(Exception):
    pass


def _clean(value):
    text = NONE if value is None else str(value)
    if text == "" or "\t" in text or "\n" in text or "\r" in text:
        raise ListError("a field of a row is not empty and holds no tab or line break: %r" % (value,))
    return text


class Store:
    def __init__(self, path, memory=False):
        self.path = path
        if memory:
            if path in _MEMORY and _MEMORY[path]:
                raise ListError("the list %s already holds rows: a new game is a new file" % os.path.basename(path))
            self.count = 0
            self._file = None
            self._rows = _MEMORY[path] = []
            return
        if os.path.exists(path) and os.path.getsize(path):
            raise ListError("the list %s already holds rows: a new game is a new file" % os.path.basename(path))
        self.count = 0
        self._file = open(path, "a", encoding="utf-8", newline="")

    def append(self, tick, kind, a=None, b=None, c=None):
        """Write one row at the end and return its id (its position on the list)."""
        if kind not in KINDS:
            raise ListError("a row kind is one of %s: %r" % (", ".join(KINDS), kind))
        row_id = self.count + 1
        row = (row_id, int(tick), kind, _clean(a), _clean(b), _clean(c))
        if self._file is None:
            self._rows.append("\t".join(str(x) for x in row) + "\n")
        else:
            self._file.write("\t".join(str(x) for x in row) + "\n")
            self._file.flush()
        self.count = row_id
        return row

    def close(self):
        if self._file is not None:
            self._file.close()


def forget(path):
    """Drop a list that was held in memory; a path that is no such list is left as it is."""
    _MEMORY.pop(path, None)


def read_rows(path):
    """All rows of a list as tuples (id, tick, kind, a, b, c); refuses a row whose id is not its position."""
    rows = []
    if path in _MEMORY:
        whole = "".join(_MEMORY[path])
    else:
        with open(path, "r", encoding="utf-8", newline="") as f:
            whole = f.read()
    for position, text in enumerate(whole.split("\n")[:-1], 1):
        parts = text.split("\t")
        if len(parts) != 6:
            raise ListError("row %d holds %d fields, not six" % (position, len(parts)))
        row = (int(parts[0]), int(parts[1]), parts[2], parts[3], parts[4], parts[5])
        if row[0] != position:
            raise ListError("row id %d stands at position %d" % (row[0], position))
        if row[2] not in KINDS:
            raise ListError("row %d has the unknown kind %r" % (position, row[2]))
        rows.append(row)
    return rows


def read_table(path):
    """A tab-separated data file in sections: lines '[NAME]' open a section, lines that begin with '#' and empty lines are skipped.
    Returns {section: [tuple of fields, ...]}."""
    sections = {}
    current = None
    with open(path, "r", encoding="utf-8") as f:
        for text in f.read().split("\n"):
            if not text or text.startswith("#"):
                continue
            if text.startswith("[") and text.endswith("]"):
                current = text[1:-1]
                sections[current] = []
                continue
            sections[current].append(tuple(text.split("\t")))
    return sections
