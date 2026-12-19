#!/usr/bin/env python3
# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: experiment · a part of the small shell over a kept copy: the first and the last screen, the hash of the rows 1 to N, the line that a refused answer ends with, and the time lines on the error stream; it writes nothing.
# NON-GOAL: no offensive capability. · SPDX-License-Identifier: GPL-3.0-or-later · Copyright (C) Kelvin Chau · see LICENSE and LICENSING.md
"""shell_screens.py - THE SHELL's TWO SCREENS, THE TIME, THE HASH AND THE REFUSAL LINE (design/83 B20, B21, [L43] (2), (3), (5), [L47] (2); P2s-1b). The file declares its words last: PART (its class), ORDER, WORDS.
Every sentence of a screen is read from its text row by texts_of (use 'first', 'last', 'refusal', 'hash'); this part holds no sentence of them. A line with a computed figure is an answer line of the code, built here.
The time lines and the wait line are written on the error stream only, each after a flush of the ordinary output, by on_error_stream and by nothing else."""
import hashlib
import sys

sys.dont_write_bytecode = True

REFUSED_WORD = "REFUSED"                              # the first line of a refused answer (the verdict line, experiment/shell/shell_lines.py)


def on_error_stream(line):
    """the one writer of a time line and of a wait line: flush the ordinary output (through a pipe it is held in blocks, the error stream is not), write the line and its line end on the error stream, flush it."""
    sys.stdout.flush()
    sys.stderr.write(line + "\n")
    sys.stderr.flush()


class ShellScreens(object):
    def first_screen(self):
        """-> the sentences of the first screen, in their order, read from their text rows; none with no texts folder."""
        return self.texts_of("first")

    def with_refusal(self, out):
        """-> the answer with the text of use 'refusal' after its last line when its first line, the verdict line, is the refused verdict; the answer as it is otherwise."""
        if out and out[0] == REFUSED_WORD:
            return out + self.texts_of("refusal")
        return out

    def rows_hash(self, n=None):
        """'hash' and 'hash N': the hash of the rows 1 to N over the reader's raw lines (the copy's, then the texts', then the sitting's), computed at the ask and never stored; N above the last row says so."""
        self.reader_table()
        lines = self._rlines
        if n is None:
            n = len(lines)
        elif n.isascii() and n.isdigit() and int(n) >= 1:
            n = int(n)
        else:
            return [self.NOT_AN_ASK] + self.unread()
        if n > len(lines):
            return ["there is no row %d; the last row is %d" % (n, len(lines))]
        digest = hashlib.sha256("".join(lines[:n]).encode("utf-8")).hexdigest()          # the rows in their stored form, each line whole with its line end
        return ["the hash of the rows 1 to %d: %s" % (n, digest)] + self.texts_of("hash")

    def end_sitting(self):
        """'end': the last screen, then the hash at the last row; main reads the flag and ends the sitting."""
        self.ended = True
        return self.texts_of("last") + self.rows_hash()


PART = ShellScreens
ORDER = 70
WORDS = [{"word": "hash", "count": 1, "method": "rows_hash", "usage": "hash", "order": 40},
         {"word": "hash", "count": 2, "method": "rows_hash", "usage": "hash N", "order": 50},
         {"word": "end", "count": 1, "method": "end_sitting", "usage": "end", "order": 60}]
