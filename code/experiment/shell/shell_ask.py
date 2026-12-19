#!/usr/bin/env python3
# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: experiment · a part of the small shell over a kept copy: the lines of a '?': a list of the things of an axis, what Enter would do, and a line with too many words; it writes nothing.
# NON-GOAL: no offensive capability. · SPDX-License-Identifier: GPL-3.0-or-later · Copyright (C) Kelvin Chau · see LICENSE and LICENSING.md
"""shell_ask.py - THE SHELL's '?' LINES (design/83, P2W1). The file declares its words last: PART (its class), ORDER, WORDS (each named word: the word, its count of words, the method that answers it, its usage text, an order number)."""
import sys

sys.dont_write_bytecode = True

import writer as wr                                  # the one writer module of the shell (the typed words REVOKE and GRANT)
from shell_lines import MAX_LISTED, PLACES, WOULD_BE_REFUSED, WOULD_NOT_WRITE, WOULD_PASS


class ShellAsk(object):
    def listing(self, k):
        """-> the lines of '?' after k words (k = 0, 1, 2): the things the record holds on the axis of place k+1 at its last line, by the record's own things(); sorted, MAX_LISTED shown. No rule narrows the list and no decider is called."""
        axis = PLACES[k]
        names = sorted(self.rec.things(axis, len(self.rec.lines)))
        shown = names[:MAX_LISTED]
        out = ["the axis %s, place %d of 3: %d things with a place of their own on it; a listed thing can still be refused at Enter" % (axis, k + 1, len(names))]
        out += ["  " + n for n in shown]
        if len(shown) < len(names):
            out.append("  and %d more not shown" % (len(names) - len(shown)))
        return out

    def would(self, words, values=None):
        """-> the lines of '?' after a whole line: the one decider's answer as Enter would get it, at the next position; it sets no last answer and writes no row. `values` (AWIG-SW6E PART 5N): the typed values after the three words, handed as Enter hands them."""
        if words[0] == wr.REVOKE:                                    # P6E: the owner's act that ends a grant: what Enter would write (shell_revoke.py)
            return self.revoke_line(words[1], words[2], False)
        if self.is_written(words):
            return self.create_op(words[1], False, values)
        try:
            v = self.propose(*words, **({"values": values} if values else {}))          # a line with no value is asked as it ever was
        except wr.WriteRefused as e:          # a value that the one function cannot write as a detail: the ask is not made
            return self.values_refused(e)
        allowed = v["verdict"] == "ALLOW"
        out = [WOULD_PASS if allowed else WOULD_BE_REFUSED] + self.answer(v)[1:] + self.after_lines(v)
        return out + [WOULD_NOT_WRITE] if allowed else out

    def preview(self, words):
        """a line ending in '?': words = the words before it."""
        if len(words) < len(PLACES):
            return self.listing(len(words))
        if len(words) == len(PLACES):
            return self.would(words)
        if len(words) == len(PLACES) + 2 and words[0] == wr.GRANT:     # P6E: the grant line of five words, its three answers in their would-form (shell_grant.py)
            return self.grant_line(tuple(words[1:]), False)
        values = self.values_of(words)                 # AWIG-SW6E PART 5N: three words and name=value pairs after them, asked as Enter asks them
        if values:
            return self.would(words[:len(PLACES)], values)
        return [self.NOT_AN_ASK] + self.unread()


PART = ShellAsk
ORDER = 30
WORDS = []
