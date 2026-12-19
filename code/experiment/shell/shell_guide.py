#!/usr/bin/env python3
# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: experiment · a part of the small shell over a kept copy: the word guide, which shows the guide and what the gate decides from their text rows, and the answer to the typed word of B17 from its text rows; it writes nothing.
# NON-GOAL: no offensive capability. · SPDX-License-Identifier: GPL-3.0-or-later · Copyright (C) Kelvin Chau · see LICENSE and LICENSING.md
"""shell_guide.py - THE SHELL's WORD guide AND THE ANSWER TO THE WORD OF B17 (design/83 [L43], B17, P4-1). The file declares its words last: PART (its class), ORDER, WORDS.
Every sentence is read from its text row by texts_of (use 'guide', 'gate', 'word'); this part holds no sentence and no typed word. The typed word of B17 is read from the record by typed_word() at the ask, in shell.py's handle, which calls word_law.
The word guide is asked of no gate and writes no row."""
import sys

sys.dont_write_bytecode = True

STEP_2_ENDS_AT = 3                                   # the guide's third text is step 2's: the texts of use 'gate' stand after it


class ShellGuide(object):
    def guide(self):
        """'guide': the texts of use 'guide' in their order, the texts of use 'gate' after step 2's text."""
        steps = self.texts_of("guide")
        return steps[:STEP_2_ENDS_AT] + self.texts_of("gate") + steps[STEP_2_ENDS_AT:]

    def word_law(self):
        """the answer to the typed word of B17: the texts of use 'word', in their order, and nothing else (no verdict line, no gate, no row)."""
        return self.texts_of("word")


PART = ShellGuide
ORDER = 80
WORDS = [{"word": "guide", "count": 1, "method": "guide", "usage": "guide", "order": 70}]
