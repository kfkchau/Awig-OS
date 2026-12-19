#!/usr/bin/env python3
# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: experiment · a part of the small shell over a kept copy: the word GRANT of five words: the grant line, whose three answers are the put back of an ended grant, a second birth refused at the write, and the gate's own answer on a pair with no grant; it writes no file.
# NON-GOAL: no offensive capability. · SPDX-License-Identifier: GPL-3.0-or-later · Copyright (C) Kelvin Chau · see LICENSE and LICENSING.md
"""shell_grant.py - THE SHELL's GRANT LINE (design/83 [L37] (2), [L40], [L47] (3) to (5); P6E). The file declares its words last: PART (its class), ORDER, WORDS (each named word: the word, its count of words, the method that answers it, its usage text, an order number).
'GRANT ACTOR OPERATION OBJECT TARGET': each of the four typed parts is checked at the next position by rec.is_thing on its axis BEFORE any ask; a part that is no thing reads the unread line (kind (a)) and P6A's near line for that part (near_line), the gate not asked.
The rule's name is the record's one rule of names, GRANT/<operation without op:>/<class without CAT.>. THE THREE ANSWERS, tested in this order:
(a) the name is born and the rule is not in force at the next position: THE PUT BACK. The owner's GRANT on the rule is asked of the decider at the next position; where it allows, the one writer makes ONE decision row (writer.py decision_row), which compares the four typed parts with the rule's own four scope rows of its last stretch in force; a part that differs is refused at the write, named, nothing written;
    after the write the shell's record is refreshed as create_op refreshes it, and the answer ends with the line that names the act that ends what was made.
(b) the name is born and the rule is in force: the gate is asked, then the name table's refusal of a second birth stands: refused at the write, with the line of the standing rule.
(c) the name is not born (a pair with no grant): the gate's own answer stands, the text of the use 'grant-new' follows it, this cut wrote no row. No row of a new rule is made, not even for the gate.
The same line ending in '?' says what Enter would do (the three answers in their would-form) and writes nothing. Every sentence of this part is read from its text row by texts_of (use 'grant-new'); the other lines are answer lines of the code, a label and its figures."""
import sys

sys.dont_write_bytecode = True

import writer as wr                                  # the one writer module of the shell (the decision row, in RAM; the name table's refusal of a second birth)
from shell_lines import ASK, WOULD_BE_REFUSED, WOULD_NOT_WRITE, WOULD_PASS, WOULD_WRITE, WROTE_NO_ROW

GRANT_NEW_USE = "grant-new"                          # the use whose text follows the gate's answer on a pair with no grant (archi's file, by its use)
CAT_PREFIX = "CAT."                                  # the kind prefix of an actor class's name in the record
ENDS_BY = "  ends by:  %s %s %s"                     # the answer line of a put back: the act that ends what was made (the word, the rule twice)
REFUSED_LINE = "  write:   %s at the write: %s%s"    # an answer line of the code: the word, the writer's words of its refusal, the line of the standing thing
WROTE_LINE = "  wrote:   %d rows at lines %d to %d"
WILL_WRITE_LINE = "  write:   %d rows at lines %d to %d"
STANDING = " (it stands at line %d)"


def grant_name(parts):
    """-> the rule's name made from the four typed parts: the record's one rule of names for a grant."""
    who, operation = parts[0], parts[1]
    cls = who[len(CAT_PREFIX):] if who.startswith(CAT_PREFIX) else who
    op = operation[len(wr.OP_PREFIX):] if operation.startswith(wr.OP_PREFIX) else operation
    return "%s%s/%s" % (wr.GRANT_PREFIX, op, cls)


class ShellGrant(object):
    def grant(self, who, operation, obj, target):
        """GRANT ACTOR OPERATION OBJECT TARGET at Enter."""
        return self.grant_line((who, operation, obj, target), True)

    def grant_near(self, axis, typed):
        """-> P6A's near line for a typed part that is no thing of its axis: near_line reads the typed name from the told act, which is held here for this one call and put back."""
        kept = self.asked
        self.asked = {axis: typed}
        try:
            return self.near_line({"axes": [axis]})
        finally:
            self.asked = kept

    def grant_line(self, parts, enter):
        """the GRANT line at Enter (enter True) or at '?' (False): the four parts checked as things, then the three answers in their order."""
        at = self.rec.next_position()
        for axis, typed in zip(wr.PLACES4, parts):
            if not self.rec.is_thing(axis, typed, at):
                return self.unread() + self.grant_near(axis, typed)
        name = grant_name(parts)
        written = None
        if enter and name in self.rec.table.births and not self.rec.in_force(name, at):      # (a) an ended grant at Enter: the put back is handed to the one writer with the ask: ONE ask, then the check and the row
            written = self.writer.write_put_back(self.told_act(wr.GRANT, name, name), ASK, name, parts)
            v = written.verdict
        else:
            v = self.propose(wr.GRANT, name, name)
        if enter:
            self.last = v["cite"]
            self.last_ask = (self.asked, v)
        self.refused_at_write = False
        allowed = v["verdict"] == "ALLOW"
        body = self.answer(v)[1:] + self.after_lines(v)
        if name not in self.rec.table.births:                                                 # (c) a pair with no grant: the gate's answer as it is, the text, no row
            out = ([("ALLOWED" if allowed else "REFUSED") if enter else (WOULD_PASS if allowed else WOULD_BE_REFUSED)]) + body + self.texts_of(GRANT_NEW_USE)
            return out + ([WROTE_NO_ROW if enter else WOULD_NOT_WRITE] if allowed else [])
        if not allowed:
            return [("REFUSED" if enter else WOULD_BE_REFUSED)] + body
        if self.rec.in_force(name, at):                                                       # (b) a grant in force: a second birth, refused at the write
            _words, standing = self.writer.second_birth(name)
            self.refused_at_write = enter
            return [("REFUSED" if enter else WOULD_BE_REFUSED)] + body + [REFUSED_LINE % ("refused" if enter else "would be refused", wr.ALREADY_BORN, STANDING % standing)]
        if written is not None:                                                               # (a) at Enter: what the one writer gave back
            if written.refusal is not None:
                return ["REFUSED"] + body + [REFUSED_LINE % ("refused", written.refusal.words, "")]
            if written.store_refused is not None:
                return ["REFUSED"] + body + [written.stored_line()]
            self.rec = self.writer.rec
            self._rlines, self._rtable, self._reader = None, None, None        # the reader's record is built again, over the copy and the sitting's rows, when a view is read
            made, at = written.made, written.at
            return ["ALLOWED"] + body + [WROTE_LINE % (len(made), at, at + len(made) - 1)] + ["  %s" % self.row_text(at + i) for i in range(len(made))] + ([written.stored_line()] if written.stored else []) + [ENDS_BY % (wr.REVOKE, name, name)]
        try:                                                                                  # (a) an ended grant at '?': the check of the put back, nothing written
            _row, at = self.writer.check_one(name, False, parts)
        except wr.WriteRefused as e:
            return [("REFUSED" if enter else WOULD_BE_REFUSED)] + body + [REFUSED_LINE % ("refused" if enter else "would be refused", e.words, "")]
        return [WOULD_PASS] + body + [WILL_WRITE_LINE % (1, at, at), WOULD_WRITE]


PART = ShellGrant
ORDER = 270
WORDS = [{"word": "GRANT", "count": 5, "method": "grant", "usage": "GRANT ACTOR OPERATION OBJECT TARGET", "order": 270}]
