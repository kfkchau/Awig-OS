#!/usr/bin/env python3
# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: experiment · a part of the small shell over a kept copy: the words about and record: which Awig OS this is, and a report of the record (its rows, the sitting's rows and the hash of the rows 1 to N), each figure computed at the ask; they write nothing.
# NON-GOAL: no offensive capability. · SPDX-License-Identifier: GPL-3.0-or-later · Copyright (C) Kelvin Chau · see LICENSE and LICENSING.md
"""shell_which.py - THE SHELL's WORDS about AND record (design/83 [L43], [L47] (1), P6C). The file declares its words last: PART (its class), ORDER, WORDS (each named word: the word, its count of words, the method that answers it, its usage text, an order number).
Every whole sentence is read from its text row by texts_of (uses 'first', 'about', 'record'); this part holds no sentence. A line with a computed figure is an answer line of the code, built here.
The hash of the rows 1 to N is P2s-1b's, called through rows_hash; this part computes no hash. Neither word is asked of a gate and neither writes a row."""
import re
import sys

sys.dont_write_bytecode = True

HASH_LINE = re.compile(r"^the hash of the rows 1 to (\d+): ([0-9a-f]{64})$")     # the first line of rows_hash's answer (shell_screens.py): N and the digest
ABOUT_HASH = "  hash of rows 1 to N:  %s  (N = %d)"      # an answer line of the code: a label, the figure and its N
ABOUT_STAMP = "  stamp, the commit of the source:  %s"    # an answer line of the code: a label and the commit of the stick's stamp
RECORD_ROWS = "  rows of the record:   %d"               # the shell's record: the copy's rows, the texts' rows and the sitting's
RECORD_SITTING = "  rows of this sitting:  %d"           # the one writer's rows, the sitting's only
RECORD_HASH = "  hash of rows 1 to N:  %s"


class ShellWhich(object):
    def rows_figures(self):
        """-> (N, the digest of the rows 1 to N, the line as it stands when it is no hash line): the figures of P2s-1b's hash, called at the last row."""
        said = self.rows_hash()[0]
        found = HASH_LINE.match(said)
        return (int(found.group(1)), found.group(2), None) if found else (None, None, said)

    def about(self):
        """'about': the first text of the use 'first', the texts of the use 'about', where keys are read the text of the use 'keys', then the hash of the rows 1 to N with its N."""
        n, digest, said = self.rows_figures()
        about = self.texts_of("about")
        if self.stamp is not None:          # on the stick: the second text (no stamp) is left out; where keys are read the third text is the text of the use 'started'
            about = about[:1] + (self.texts_of("started") if self.keys_read else about[2:3]) + about[3:]
        return self.texts_of("first")[:1] + about + ([ABOUT_STAMP % self.stamp] if self.stamp is not None else []) + (self.texts_of("keys") if self.keys_read else []) + [ABOUT_HASH % (digest, n) if said is None else said]

    def record(self):
        """'record': the rows of the record, the rows of the sitting, the hash of the rows 1 to N, then the text of the use 'record'."""
        n, digest, said = self.rows_figures()
        if said is not None:
            return [said] + self.texts_of("record")
        return [RECORD_ROWS % n, RECORD_SITTING % len(self.writer.rows), RECORD_HASH % digest] + self.texts_of("record")


PART = ShellWhich
ORDER = 210
WORDS = [{"word": "about", "count": 1, "method": "about", "usage": "about", "order": 210},
         {"word": "record", "count": 1, "method": "record", "usage": "record", "order": 220}]
