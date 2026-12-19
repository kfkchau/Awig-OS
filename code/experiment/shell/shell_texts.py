#!/usr/bin/env python3
# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: experiment · a part of the small shell over a kept copy: the one reading of the shell's texts, which are rows of the second kept folder beside the copy; it names no word and writes nothing.
# NON-GOAL: no offensive capability. · SPDX-License-Identifier: GPL-3.0-or-later · Copyright (C) Kelvin Chau · see LICENSE and LICENSING.md
"""shell_texts.py - THE ONE READING OF THE SHELL'S TEXTS (design/83 [L42], P2s-1a). The file declares its words last: PART (its class), ORDER, WORDS (none).
The texts are rows of the texts folder beside the copy (the copy's shape, after the copy's last line), loaded by Shell.__init__ through the one writer's add_base. This part holds no sentence: the text of uses is the LAST BIRTH ROW of the texts' rows, its content one object, read once a start by the reader's blob_object;
a use's texts are read by the reader's blob_text, by the hash in each text thing's birth row, over the texts folder's blobs/. With no texts folder every use is empty."""
import os
import sys

sys.dont_write_bytecode = True

from tools.constitution import reader as rd          # run only: blob_text and blob_object (the one reader of a text)
from tools.refound import line_form                  # run only: decode_line, parse_id (a birth row's detail holds the hash)

HASH_REF = "sha256:"
CANNOT_SHOW_TEXT = "the shell's text cannot be shown"


def birth_ref(rec, position):
    """-> the hash reference 'sha256:<hex>' that the object of the row at `position` carries as its detail, or None for a row that carries none."""
    obj = line_form.decode_line(rec.lines[position - 1], rec.table)[0].get("object")
    extra = getattr(obj, "extra", None)
    return extra if isinstance(extra, str) and extra.startswith(HASH_REF) else None


class ShellTexts(object):
    def text_uses(self):
        """-> the text of uses: the one object held by the last birth row of the texts' rows ({} with no texts folder). Read once a start."""
        if self._texts_dir is None:
            return {}
        if self._uses is None:
            for pos in range(self._texts_first + self._texts_count - 1, self._texts_first - 1, -1):
                ref = birth_ref(self.rec, pos)
                if ref is not None:
                    self._uses = rd.blob_object(os.path.join(self._texts_dir, "blobs"), ref)
                    break
            else:
                self._uses = {}
        return self._uses

    def texts_of(self, use):
        """-> the texts of a use, in their order, each read by blob_text by the hash in its thing's birth row; a text whose blob fails is the shell's words 'cannot be shown' and the reader's reason. [] for a use that is not named."""
        out = []
        for ident in self.text_uses().get("uses", {}).get(use, []):
            try:
                ref = birth_ref(self.rec, line_form.parse_id(ident))
                out.append(rd.blob_text(os.path.join(self._texts_dir, "blobs"), ref[len(HASH_REF):]))
            except (rd.ViewRefused, line_form.LineFormRefused, AttributeError, TypeError, IndexError) as e:
                out.append("%s: %s" % (CANNOT_SHOW_TEXT, getattr(e, "reason", e)))
        return out

    def typed_word(self):
        """-> the typed word of the use 'word' (design/83 B17), the one place the record holds it; None with no texts folder."""
        return self.text_uses().get("typed_word")


PART = ShellTexts
ORDER = 60
WORDS = []
