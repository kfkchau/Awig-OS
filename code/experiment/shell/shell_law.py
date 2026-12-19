#!/usr/bin/env python3
# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: experiment · a part of the small shell over a kept copy: the word law: every rule in force at the next position, each by its four parts, by the decider's own readings; it writes nothing.
# NON-GOAL: no offensive capability. · SPDX-License-Identifier: GPL-3.0-or-later · Copyright (C) Kelvin Chau · see LICENSE and LICENSING.md
"""shell_law.py - THE SHELL's WORD law (design/83 [L47] (10), P6H). The file declares its words last: PART (its class), ORDER, WORDS (each named word: the word, its count of words, the method that answers it, its usage text, an order number).
'law' lists every rule in force at the next position, with no cap: the count, then a line for each rule in the decider's own order, then the text of the use law-unused, then the count again.
Every reading is the decider's, called: rec.rules, rec.in_force and rec.scope_at. The word is asked of no gate and writes no row."""
import sys

sys.dont_write_bytecode = True

LAW_COUNT = "  rules in force:  %d"                       # an answer line of the code: a label and a figure
LAW_RULE = "  %s:  who %s  may %s  on %s  toward %s"      # an answer line of the code: a rule and its four parts, in the order of the typed act
LAW_PLACES = ("actor", "operation", "object", "target")  # the four axes of an act, as the decider's scope names them
LAW_NOT_NAMED = "-"                                      # a place that the scope does not name
LAW_USE = "law-unused"                                   # the use whose text stands just before the last line (archi's file, by its use)


class ShellLaw(object):
    def law(self):
        at = self.rec.next_position()
        in_force = [r for r in self.rec.rules if self.rec.in_force(r, at)]
        count = LAW_COUNT % len(in_force)
        out = [count]
        for rule in in_force:
            scope = self.rec.scope_at(rule, at)
            out.append(LAW_RULE % ((rule,) + tuple(scope.get(axis, LAW_NOT_NAMED) for axis in LAW_PLACES)))
        return out + self.texts_of(LAW_USE) + [count]


PART = ShellLaw
ORDER = 250
WORDS = [{"word": "law", "count": 1, "method": "law", "usage": "law", "order": 250}]
