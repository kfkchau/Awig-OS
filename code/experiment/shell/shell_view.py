#!/usr/bin/env python3
# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: experiment · a part of the small shell over a kept copy: the word view: the owner's VIEW-SERVICE act asked of the one decider, and the rows of the view shown by the one reader over the copy and its blobs; it writes nothing.
# NON-GOAL: no offensive capability. · SPDX-License-Identifier: GPL-3.0-or-later · Copyright (C) Kelvin Chau · see LICENSE and LICENSING.md
"""shell_view.py - THE SHELL's WORD view NAME (design/83, P2W1). The file declares its words last: PART (its class), ORDER, WORDS (each named word: the word, its count of words, the method that answers it, its usage text, an order number)."""
import os
import sys

sys.dont_write_bytecode = True

from tools.constitution import reader as rd          # run only: the one reader of a view (show, ViewRefused)
from tools.constitution import declared_in_record as dr   # run only: read_copy (the copy's lines, names and the reader's names table) and make_record (the reader's Record over the copy and its blobs)
from shell_screens import on_error_stream            # the one writer of the wait line (the error stream, after a flush)
from shell_lines import CANNOT_SHOW, DECLARATION_REFUSED, DR_SAYS, MAX_LISTED, NOT_NAMED, READER_SAYS, VIEW_PREFIX, VIEW_SERVICE, WROTE_NO_ROW


class ShellView(object):
    def rows_line(self, positions):
        """-> the line that names rows by their line in the record."""
        found = sorted(set(positions))
        if not found:
            return "  rows:    none named"
        more = len(found) - MAX_LISTED
        return "  rows:    " + ", ".join("line %d" % p for p in found[:MAX_LISTED]) + (", and %d more" % more if more > 0 else "")

    def thing_rows(self, things):
        """-> the line of the birth row of each of the things that the reader's table holds (the thing's own row)."""
        births = self.reader_table().births
        return [births[t] for t in things if t in births]

    def declaration_rows(self, key):
        """-> the lines of the rows that declare the view key, found by one scan of the copy's lines (a declaration is several rows; an alias row is no part of one)."""
        table = self.reader_table()
        out = []
        for pos, ln in enumerate(self._rlines, 1):
            d = dr.decl_of(dr.decode(ln, table), table)
            if d and d[0] == key and d[1] != rd.ALIAS:
                out.append(pos)
        return out

    def cannot_show(self, key, e):
        """-> the lines of the fifth kind of no (design/83 B16): the gate allowed the read and the reader cannot show the view. e is the reader's ViewRefused (or the record builder's Refused), or the words of the no-blobs read. What is missing, the rows it concerns, the reader's reason."""
        try:
            name, listing = getattr(e, "name", None), list(getattr(e, "listing", []))
            reason = getattr(e, "reason", str(e))
            rows, missing = [], None
            if name == rd.NO_SUCH_VIEW and listing:
                rows = self.declaration_rows(key)
                if rows:
                    missing = "its union names %s, which no row declares" % listing[0]
                else:
                    missing, rows = "no row declares this view", self.thing_rows([key])
            elif name == rd.NO_ALIAS and listing:
                viewer = self._reader.raw[key]["viewer"] if self._reader is not None and key in self._reader.raw else None
                if listing[0] in self.reader_table().births and listing[0] not in (self._reader.aliases.get(viewer, {}) if self._reader is not None else {}):
                    missing, rows = "%s has no plain name yet" % listing[0], self.thing_rows(listing)
                else:
                    missing, rows = "an alias names no thing", self.declaration_rows(key)
            elif name == rd.OS_ONLY and not listing:
                missing = "the record holds no oath row"
            elif name in DECLARATION_REFUSED:
                missing, rows = "its declaration is refused", self.declaration_rows(key)
            elif name in READER_SAYS:
                missing, rows = READER_SAYS[name], self.thing_rows(listing)
            elif name in DR_SAYS:
                missing = DR_SAYS[name]
            elif name is None:
                missing = "the copy's blobs are not present"
            if missing is None:
                return ["  kind:    %s: %s" % (NOT_NAMED, name)]
            return ["  kind:    %s" % CANNOT_SHOW, "  missing: %s" % missing, self.rows_line(rows), "  reason:  %s" % reason]
        except dr.Refused as again:                                   # the reader's table cannot be read from here: the fifth line says so, with no rows
            return ["  kind:    %s" % CANNOT_SHOW, "  missing: %s" % DR_SAYS.get(again.name, DR_SAYS[dr.NO_COPY]), self.rows_line([]), "  reason:  %s" % again.reason]

    def reader_table(self):
        """-> the reader's names table of the copy (it keeps the kind prefix 'view:' of a view's name), read once per start by declared_in_record's read_copy."""
        if self._rtable is None:
            if self._rbase is None:
                lines, _names, table = dr.read_copy(self.dir)
                self._rbase = (lines, table)
            _none, self._rlines, self._rtable = self.writer.build(self._rbase, record=False)          # the copy's reader inputs and the sitting's rows, the new names in the table
        return self._rtable

    def reader_record(self):
        """-> the reader's Record over the copy and its blobs, built once per start by declared_in_record's make_record."""
        if self._reader is None:
            self.reader_table()
            self._reader = dr.make_record(self._rlines, self._rtable, os.path.join(self.dir, "blobs"))
        return self._reader

    def view(self, name, row=None):
        """'view NAME': the owner's VIEW-SERVICE with the view as its object and its target IN THE DECIDER's SPELLING; ALLOWED, the lines of the reader's show for the view IN THE READER's SPELLING.
        'view NAME at N' (row N, from shell_view_at.py): the gate is asked as today, at the next position; an in-force or ended view is shown as the one reader's own show at the line after row N (its reader's line names N), then the text of use 'view-at-members'; every other kind is not shown, and the text of use 'view-at-none' says so."""
        bare = name[len(VIEW_PREFIX):] if name.startswith(VIEW_PREFIX) else name
        key = VIEW_PREFIX + bare                                      # the reader's spelling: its table keeps the kind prefix
        try:
            births = self.reader_table().births
        except dr.Refused:
            births = {}                                               # the copy cannot be read for the reader: the gate is asked in the bare spelling, the read says why it cannot be shown
        if key not in births and name in births:
            key = name                                                # a view whose declared name carries no kind prefix (a system view of the copy) is asked by the name that the reader's table holds
        decider = self.rec.table.names.get(births[key], bare) if key in births else bare          # the decider's spelling of the same position
        v = self.propose(VIEW_SERVICE, decider, decider)
        self.last = v["cite"]
        self.last_ask = (self.asked, v)
        out = self.answer(v)
        if v["verdict"] != "ALLOW":
            return out + self.after_lines(v)
        if not os.path.isdir(os.path.join(self.dir, "blobs")):
            return out + ["  reader: the copy holds no blobs/ folder: the declarations cannot be read"] + self.after_lines(v) + self.cannot_show(key, ValueError("the copy holds no blobs/ folder: the declarations cannot be read")) + [WROTE_NO_ROW]
        if row is not None:
            try:
                kind = self.reader_record().declaration(key).kind          # the kind is the declaration's own, read by the reader (an undeclared view is refused by name here, and answered as 'view NAME' answers it)
            except (rd.ViewRefused, dr.Refused) as e:
                return out + ["  reader: %s" % e] + self.after_lines(v) + self.cannot_show(key, e) + [WROTE_NO_ROW]
            if kind not in (rd.IN_FORCE, rd.ENDED):
                return out + self.after_lines(v) + ["  kind:    %s" % CANNOT_SHOW] + self.texts_of("view-at-none") + [self.rows_line(self.declaration_rows(key))] + [WROTE_NO_ROW]
        on_error_stream("reading the view %s: the reader has started" % key)          # names the view, promises no time: the time line after the answer gives the measured time
        try:
            lines = rd.show(self.reader_record(), key) if row is None else rd.show(self.reader_record(), key, row + 1)          # the view over the rows 1 to N is read at N+1: the reader's time is a line position, the line after the last row it reads
        except rd.ViewRefused as e:
            return out + ["  reader: %s" % e] + self.after_lines(v) + self.cannot_show(key, e) + [WROTE_NO_ROW]
        except dr.Refused as e:
            return out + ["  reader: %s" % e] + self.after_lines(v) + self.cannot_show(key, e) + [WROTE_NO_ROW]
        if row is None:
            return out + ["  reader: the rows of %s at the line after the last row (%d)" % (key, len(lines))] + ["  " + ln for ln in lines] + self.after_lines(v) + [WROTE_NO_ROW]
        return out + ["  reader: the rows of %s over the rows 1 to %d (%d)" % (key, row, len(lines))] + ["  " + ln for ln in lines] + self.texts_of("view-at-members") + self.after_lines(v) + [WROTE_NO_ROW]


PART = ShellView
ORDER = 40
WORDS = [{"word": "view", "count": 2, "method": "view", "usage": "view NAME", "order": 10}]
