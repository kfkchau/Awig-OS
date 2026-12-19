#!/usr/bin/env python3
# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: experiment · a part of the small shell over a kept copy: the written operation: the one operation that the one writer makes, and the test of its shape; it writes nothing.
# NON-GOAL: no offensive capability. · SPDX-License-Identifier: GPL-3.0-or-later · Copyright (C) Kelvin Chau · see LICENSE and LICENSING.md
"""shell_act.py - THE SHELL's ACT THAT WRITES (CREATE-OP NAME NAME, in RAM) (design/83, P2W1). The file declares its words last: PART (its class), ORDER, WORDS (each named word: the word, its count of words, the method that answers it, its usage text, an order number)."""
import sys

sys.dont_write_bytecode = True

import writer as wr                                  # the one writer module of the shell (CREATE-OP, in RAM)
from shell_lines import ASK, WOULD_BE_REFUSED, WOULD_PASS, WOULD_WRITE, WOULD_NOT_WRITE

ENDS_OP_USE = "ends-op"                              # the use whose text follows the answer of a CREATE-OP write made at Enter (archi's file, by its use); a refused write shows none
VALUED_NOT_WRITTEN = "this cut wrote no row: no row of CREATE-OP holds a value"          # AWIG-SW6E PART 5N: the last line of an allowed CREATE-OP that carries typed values (an answer line of the code)
GRANT_LAID = "  grant:   %s  lines %d to %d"          # AWIG-SW6E, the created operation opens: one line for each grant that the write of a created operation lays (the rule, the lines of its rows): an answer line of the code, a label and figures


class ShellAct(object):
    def is_written(self, words):
        """True for the one operation that the one writer makes, in its three-word shape: CREATE-OP NAME NAME (the act's target is the object itself)."""
        return len(words) == 3 and words[0] == wr.CREATE_OP and words[1] == words[2]

    def create_op_valued(self, name, enter, values):
        """AWIG-SW6E PART 5N: CREATE-OP NAME NAME with typed values: the values are handed through the ONE function (propose, as every ask hands them) and the decider answers on the act's details. The record's CREATE-OP declares no input that a written row could carry for a value of the person's (A0 (iii)), so an allowed act is NOT written: it is answered, and the answer says so. A bare CREATE-OP never comes here."""
        try:
            v = self.propose(wr.CREATE_OP, name, name, rows=wr.rows_of(name, None, self.writer.rec.root), values=values)
        except wr.WriteRefused as e:
            return self.values_refused(e)
        if enter:
            self.last = v["cite"]
            self.last_ask = (self.asked, v)
        self.refused_at_write = False
        body = self.answer(v)[1:] + self.after_lines(v)
        if v["verdict"] != "ALLOW":
            return [("REFUSED" if enter else WOULD_BE_REFUSED)] + body
        return [("ALLOWED" if enter else WOULD_PASS)] + body + [VALUED_NOT_WRITTEN if enter else WOULD_NOT_WRITE]

    def create_op(self, name, enter, values=None):
        """CREATE-OP NAME NAME at '?' (enter False): the gate is asked with the rows of the write at the next position; when it allows, the writer's checks run (the form check, then the name table's refusal of a second birth); nothing is written.
        At Enter (True) the one writer is handed the ask and the told act: it asks ONCE, and where the gate allows it checks and makes the rows in RAM (and, with a store, keeps them as one file and reads them back)."""
        if values:
            return self.create_op_valued(name, enter, values)
        refusal, made, written = None, None, None
        if enter:
            written = self.writer.write_create(self.told_act(wr.CREATE_OP, name, name, rows=wr.rows_of(name, None, self.writer.rec.root)), ASK)
            v, refusal, made, at = written.verdict, written.refusal, written.made, written.at
            self.last = v["cite"]
            self.last_ask = (self.asked, v)
        else:
            v = self.propose(wr.CREATE_OP, name, name, rows=wr.rows_of(name, None, self.writer.rec.root))
        self.refused_at_write = False
        allowed = v["verdict"] == "ALLOW"
        grants = []
        if allowed and not enter:
            try:
                rows, at, _births, lay = self.writer.plan(name)
                grants = [(p.rule, first, last) for p, first, last in (lay.grants if lay is not None else ())]
            except wr.WriteRefused as e:
                refusal = e
        if written is not None and written.store_refused is None and made is not None:
            self.rec = self.writer.rec
            self._rlines, self._rtable, self._reader = None, None, None        # the reader's record is built again, over the copy and the sitting's rows, when a view is read
        body = self.answer(v)[1:] + self.after_lines(v)
        if written is not None and written.store_refused is not None:
            return ["REFUSED"] + body + [written.stored_line()]
        if refusal is not None:
            self.refused_at_write = enter
            standing = " (it stands at line %d)" % refusal.line if refusal.line is not None else ""
            return [("REFUSED" if enter else WOULD_BE_REFUSED)] + body + ["  write:   %s at the write: %s%s" % ("refused" if enter else "would be refused", refusal.words, standing)]
        if not allowed:
            return [("REFUSED" if enter else WOULD_BE_REFUSED)] + body
        if not enter:
            return [WOULD_PASS] + body + ["  write:   %d rows at lines %d to %d" % (len(rows), at, at + len(rows) - 1)] + [GRANT_LAID % g for g in grants] + [WOULD_WRITE]
        birth = (written.grants[0][1] - at) if written.grants else len(made)          # the rows of the birth, then the grants' rows, which are named by one line each and not shown row by row
        return ["ALLOWED"] + body + ["  wrote:   %d rows at lines %d to %d" % (len(made), at, at + len(made) - 1)] + ["  %s" % self.row_text(at + i) for i in range(birth)] + [GRANT_LAID % g for g in written.grants] + ([written.stored_line()] if written.stored else []) + self.texts_of(ENDS_OP_USE)


PART = ShellAct
ORDER = 20
WORDS = []
