#!/usr/bin/env python3
# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: experiment · a part of the small shell over a kept copy: the word view with four words, 'view NAME at N': a view as the one reader shows it at the line after row N; it writes nothing.
# NON-GOAL: no offensive capability. · SPDX-License-Identifier: GPL-3.0-or-later · Copyright (C) Kelvin Chau · see LICENSE and LICENSING.md
"""shell_view_at.py - THE SHELL's WORD view NAME at N (design/83, P6I). The file declares its words last: PART (its class), ORDER, WORDS (each named word: the word, its count of words, the method that answers it, its usage text, an order number).
The third word must be 'at' and N the decimal digits of a whole number from 1 to the shell's record's last line (the copy's rows, the texts' and the sitting's); the gate is then asked, and the view shown or not shown, by view() in shell_view.py. A line of four words that is anything else reads 'not an ask'; the gate is not asked."""
import sys

sys.dont_write_bytecode = True


class ShellViewAt(object):
    def view_at(self, name, word, n):
        """'view NAME at N': the answer of view() at the row N; a third word that is not 'at', or an N that is no whole number in range, is no ask (kind (a): cannot be read) and asks nothing."""
        if word == "at" and n.isascii() and n.isdigit() and 1 <= int(n) <= len(self.rec.lines):
            return self.view(name, int(n))
        return [self.NOT_AN_ASK] + self.unread()


PART = ShellViewAt
ORDER = 265
WORDS = [{"word": "view", "count": 4, "method": "view_at", "usage": "view NAME at N", "order": 260}]
