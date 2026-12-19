#!/usr/bin/env python3
# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: experiment · a part of the small shell over a kept copy: the word history: the rows of one actor, in record order; it writes nothing.
# NON-GOAL: no offensive capability. · SPDX-License-Identifier: GPL-3.0-or-later · Copyright (C) Kelvin Chau · see LICENSE and LICENSING.md
"""shell_history.py - THE SHELL's WORD history ACTOR (design/83, P2W1). The file declares its words last: PART (its class), ORDER, WORDS (each named word: the word, its count of words, the method that answers it, its usage text, an order number)."""
import sys

sys.dont_write_bytecode = True

from tools.refound import line_form                  # run only: decode_line
from shell_lines import plain


class ShellHistory(object):
    def history(self, actor):
        out = []
        for pos, ln in enumerate(self.rec.lines, 1):
            row = line_form.decode_line(ln, self.rec.table)[0]
            if plain(row.get("actor")) == actor:
                out.append("  " + self.row_text(pos))
        return ["history of %s: %d rows" % (actor, len(out))] + out


PART = ShellHistory
ORDER = 60
WORDS = [{"word": "history", "count": 2, "method": "history", "usage": "history ACTOR", "order": 30}]
