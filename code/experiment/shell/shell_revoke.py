#!/usr/bin/env python3
# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: experiment · a part of the small shell over a kept copy: the word REVOKE: the owner's act that ends a grant, asked of the one decider, and where it allows, the one end row that the one writer makes in RAM; it writes no file.
# NON-GOAL: no offensive capability. · SPDX-License-Identifier: GPL-3.0-or-later · Copyright (C) Kelvin Chau · see LICENSE and LICENSING.md
"""shell_revoke.py - THE SHELL's WORD REVOKE (design/83 [L28], [L47] (4), (5), B22; P6E). The file declares its words last: PART (its class), ORDER, WORDS (each named word: the word, its count of words, the method that answers it, its usage text, an order number).
'REVOKE GRANT GRANT' (the act's target is the object itself, as the record's own act holds it) is the owner's act REVOKE, asked of the one decider at the next position by propose. Where the decider allows it, the one writer makes ONE row, the end row of the grant (writer.py end_row: a decision row with the end detail),
and the shell's record is refreshed as create_op refreshes it, so the gate asks over the new record and a view shows the new row; the answer, the lines that follow it and the made row by its line are shown. Where the decider refuses it, nothing is written and the answer is the act path's.
A line whose two names differ is no write (the writer's shape is the grant named twice): the gate's answer stands and this cut wrote no row. The same line ending in '?' says what Enter would do and writes nothing (shell_ask.py would calls revoke_line with enter False).
This part holds no sentence: the lines that it builds are the act path's answer lines (a label and a figure)."""
import sys

sys.dont_write_bytecode = True

import writer as wr                                  # the one writer module of the shell (the end row, in RAM)
from shell_lines import ASK, WOULD_BE_REFUSED, WOULD_NOT_WRITE, WOULD_PASS, WOULD_WRITE, WROTE_NO_ROW

REFUSED_LINE = "  write:   %s at the write: %s"       # an answer line of the code: the word and the writer's words of its refusal
WROTE_LINE = "  wrote:   %d rows at lines %d to %d"   # an answer line of the code: a label and the figures (the line of create_op's own)
WILL_WRITE_LINE = "  write:   %d rows at lines %d to %d"


class ShellRevoke(object):
    def revoke(self, grant, again):
        """REVOKE GRANT GRANT at Enter."""
        return self.revoke_line(grant, again, True)

    def revoke_line(self, grant, again, enter):
        """REVOKE at '?' (enter False): the gate is asked at the next position; when it allows a line that names one grant twice, the writer's check runs and nothing is written.
        At Enter (True) a line that names one grant twice is handed to the one writer with the ask: it asks ONCE and, where the gate allows, checks and makes the end row in RAM (and keeps it in the store, when there is one), then the shell's record is refreshed; any other line is asked by propose and writes no row.
        At Enter the cite and the act are kept as the act path keeps them."""
        written = None
        if enter and grant == again:
            written = self.writer.write_end(self.told_act(wr.REVOKE, grant, again), ASK, grant)
            v = written.verdict
        else:
            v = self.propose(wr.REVOKE, grant, again)
        if enter:
            self.last = v["cite"]
            self.last_ask = (self.asked, v)
        self.refused_at_write = False
        body = self.answer(v)[1:] + self.after_lines(v)
        if v["verdict"] != "ALLOW":
            return [("REFUSED" if enter else WOULD_BE_REFUSED)] + body
        if grant != again:
            return (["ALLOWED"] + body + [WROTE_NO_ROW]) if enter else ([WOULD_PASS] + body + [WOULD_NOT_WRITE])
        if written is not None:
            if written.refusal is not None:
                return ["REFUSED"] + body + [REFUSED_LINE % ("refused", written.refusal.words)]
            if written.store_refused is not None:
                return ["REFUSED"] + body + [written.stored_line()]
            self.rec = self.writer.rec
            self._rlines, self._rtable, self._reader = None, None, None        # the reader's record is built again, over the copy and the sitting's rows, when a view is read
            made, at = written.made, written.at
            return ["ALLOWED"] + body + [WROTE_LINE % (len(made), at, at + len(made) - 1)] + ["  %s" % self.row_text(at + i) for i in range(len(made))] + ([written.stored_line()] if written.stored else [])
        try:
            _row, at = self.writer.check_one(grant, True)
        except wr.WriteRefused as e:
            return [("REFUSED" if enter else WOULD_BE_REFUSED)] + body + [REFUSED_LINE % ("refused" if enter else "would be refused", e.words)]
        return [WOULD_PASS] + body + [WILL_WRITE_LINE % (1, at, at), WOULD_WRITE]


PART = ShellRevoke
ORDER = 280
WORDS = [{"word": "REVOKE", "count": 3, "method": "revoke", "usage": "REVOKE NAME NAME", "order": 280}]
