# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: experiment · a separate small program project on the constitution's math atoms, ordered by the owner on 13 Nov 2026 and widened by him on 21 Nov 2026. NON-GOAL: no offensive capability. Full declaration: SCOPE-STATEMENT.md. · SPDX-License-Identifier: GPL-3.0-or-later · Copyright (C) Kelvin Chau · see LICENSE and LICENSING.md
"""notes.py - THE NOTES PROGRAM AS ROWS (R-STORE, R-ID, R-VIEW). It holds only what is a notes program; the typed-line body is experiment/kit/typed_line.py.

Every datum is a row on the one list (base/store.py). The kept view (base/view.py) is fed each row as it is written; the program reads its
state from that view only. Every reading of a sameness, a count, a dot or a next number is a call of notes/readings.py (R-ATOMS).
This file holds no comparison and no arithmetic operator (checked by experiment/kit/check_program.py).
"""
import os
import sys

sys.dont_write_bytecode = True

from base import atoms
from base import local_readings as L
from base import store as S
from base.view import View
from notes import local_readings as LN
from notes import readings

NAME = "notes"
DEVICE = "keys"          # the device thing whose cell on FIELD holds each line as typed
FIELD = "line"
FORM = "notes-form-1"
KIND_NAMES = ("text", "name", "device", "field")
FIELD_NAMES = ("line", "reason", "hash", "words", "label", "of")     # no field shares a name with a kind (the view keeps the first thing of a name)
HERE = os.path.dirname(os.path.abspath(__file__))
TABLE = S.read_table(os.path.join(HERE, "MEANINGS.tsv"))
WORDS = TABLE["WORDS"]


class Refusal(ValueError):
    """A line that is refused: it writes its line report and one cell of the reason, and no other row."""


class Program:
    def __init__(self, store):
        self.store = store
        self.view = View()
        self.tick = 0
        self._genesis()

    # ---- the one way to write: a row on the list, then the kept view ----
    def _put(self, kind, a=None, b=None, c=None):
        row = self.store.append(self.tick, kind, a, b, c)
        self.view.apply(row)
        return row[0]

    def _thing(self, kind_id, holder_id, name=None):
        thing = self._put("BORN", kind_id, name)
        self._put("IN", thing, kind_id, "EM")
        self._put("IN", thing, holder_id, "EM")
        return thing

    def _cell(self, thing, field, value):
        return self._put("CELL", thing, field, str(value))

    def _genesis(self):
        """The beginning, at line 0: the kinds, the fields, the device keys. No text and no name."""
        self._put("SEAL", FORM, atoms.WORDS_SHA256, NAME)
        self.root = self._put("BORN", None, "notes")
        self.k = {}
        for kind_name in KIND_NAMES:
            kind_id = self._put("BORN", None, kind_name)
            self._put("IN", kind_id, self.root, "EM")
            self.k[kind_name] = kind_id
        self.f = {}
        for field_name in FIELD_NAMES:
            self.f[field_name] = self._thing(self.k["field"], self.root, field_name)
        self.keys = self._thing(self.k["device"], self.root, DEVICE)

    # ---- what the view says ----
    def over(self):
        return L.is_ended(self.view.ended, self.root)

    def _of_kind(self, kind_name):
        return [t for t in self.view.living() if readings.is_kind(self.view.kind_of(t), self.k[kind_name])]

    def _cellof(self, thing, field_name):
        return self.view.cell(thing, self.f[field_name])

    def _names(self):
        """The living names as rows (word, name thing), in the order of their birth."""
        return [(self._cellof(t, "label"), t) for t in self._of_kind("name")]

    def _text_of(self, name_thing):
        return int(self._cellof(name_thing, "of"))

    def _hash_of(self, name_thing):
        return self._cellof(self._text_of(name_thing), "hash")

    def _pairs(self):
        """The living names as pairs (name thing, hash of its text), in the order of their birth."""
        return [(t, self._hash_of(t)) for t in self._of_kind("name")]

    def _held(self, digest):
        """The text thing that holds the hash, or None."""
        for thing in self._of_kind("text"):
            if readings.same_text(self._cellof(thing, "hash"), digest):
                return thing
        return None

    def _living(self, word):
        """The row (word, name thing) of the living name that the typed word is, or None."""
        return readings.same_word(word, self._names())

    def _need(self, word):
        row = self._living(word)
        if row is None:
            raise Refusal(f"no living name is {word}")
        return row

    # ---- one typed line ----
    def line(self, text):
        """One typed line, one act. The line is written as a device report BEFORE the step uses it. Returns the answer lines."""
        typed = " ".join(text.split())
        if self.over() or not typed:
            return []
        self.tick = readings.next_number(self.tick)
        report = self._cell(self.keys, self.f["line"], typed)
        try:
            return self._act(typed)
        except ValueError as refusal:
            reason = " ".join(str(refusal).split())
            self._cell(report, self.f["reason"], reason)
            return [f"REFUSED: {reason}"]

    def _act(self, typed):
        head, *args = typed.split()
        row = readings.same_word(head, WORDS)
        if row is None:
            raise Refusal(f"no line is named {head}")
        return getattr(self, f"_do_{row[2]}")(head, row, args)

    def _bear_name(self, word, text_thing):
        thing = self._thing(self.k["name"], self.root)
        self._cell(thing, self.f["label"], word)
        self._cell(thing, self.f["of"], text_thing)
        return thing

    # ---- the words a person types (the handler is named by the third column of the table of words) ----
    def _do_note(self, head, row, args):
        try:
            word, first, *rest = args
        except ValueError:
            raise Refusal("note takes a name and a text")
        if self._living(word) is not None:
            raise Refusal(f"the name {word} is taken")
        text = " ".join([first, *rest])
        digest = LN.sha256_hex(text)
        thing = self._held(digest)
        if thing is None:
            thing = self._thing(self.k["text"], self.root)
            self._cell(thing, self.f["hash"], digest)
            self._cell(thing, self.f["words"], text)
            how = "a new text"
        else:
            how = "the text is held already"
        self._bear_name(word, thing)
        return [f"noted {word} {digest[:8]} ({how})"]

    def _do_read(self, head, row, args):
        try:
            (word,) = args
        except ValueError:
            raise Refusal("read takes a name")
        found = self._need(word)
        return [f"{word}: {self._cellof(self._text_of(found[1]), 'words')}"]

    def _do_name(self, head, row, args):
        try:
            new, old = args
        except ValueError:
            raise Refusal("name takes a new name and a living name")
        if self._living(new) is not None:
            raise Refusal(f"the name {new} is taken")
        found = self._need(old)
        self._bear_name(new, self._text_of(found[1]))
        return [f"named {new} {self._hash_of(found[1])[:8]}"]

    def _do_end(self, head, row, args):
        try:
            (word,) = args
        except ValueError:
            raise Refusal("end takes a name")
        found = self._need(word)
        self._put("END", found[1])
        return [f"ended {word}"]

    def _do_same(self, head, row, args):
        try:
            a, b = args
        except ValueError:
            raise Refusal("same takes two names")
        found_a = self._need(a)
        found_b = self._need(b)
        pairs = self._pairs()
        one = readings.one_text(pairs, readings.same_word(found_a[1], pairs), readings.same_word(found_b[1], pairs))
        return [f"same {a} {b} = {'yes' if one else 'no'}"]

    def _do_who(self, head, row, args):
        try:
            (word,) = args
        except ValueError:
            raise Refusal("who takes a name")
        found = self._need(word)
        pairs = self._pairs()
        members = readings.names_of_one_text(pairs, readings.same_word(found[1], pairs))
        labels = [self._cellof(m[0], "label") for m in members]
        return [f"who {word} = {', '.join(labels)}"]

    def _do_names(self, head, row, args):
        try:
            () = args
        except ValueError:
            raise Refusal("names takes nothing")
        return [f"{label} {self._hash_of(thing)[:8]}" for label, thing in self._names()]

    def _do_q(self, head, row, args):
        try:
            () = args
        except ValueError:
            raise Refusal("q takes nothing")
        self._put("END", self.root)
        return []

    # ---- the end and the result ----
    def finish(self):
        """The end of the input: the list ends when no q ended it."""
        if not self.over():
            self._put("END", self.root)

    def result(self):
        v = self.view
        born_names = [t for t in v.order if readings.is_kind(v.kind_of(t), self.k["name"])]
        born_texts = [t for t in v.order if readings.is_kind(v.kind_of(t), self.k["text"])]
        ended_names = [t for t in v.ended if readings.is_kind(v.kind_of(t), self.k["name"])]
        refused = readings.refusals(list(v.cells), self.f["reason"])
        return (f"lines {self.tick} names {readings.tally(born_names)} texts {readings.tally(born_texts)} "
                f"ended {readings.tally(ended_names)} refused {readings.tally(refused)} living {readings.tally(self._of_kind('name'))}")


def make(store):
    return Program(store)
