#!/usr/bin/env python3
# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: build-tooling · OS-architecture vocabulary (a standard-library module that reads the births of one record's rows: for each row its era and its rank in the era, for each thing its birth row, its family and its rank
# among the family's births; the chain's tools call it for every birth they read; its check mode asks the foundation word for identity (tools/constitution/words.py, read only) the same questions and compares the answers; it opens no file of the record, writes no row, changes no byte of any copy,
# signs nothing and decides no act). NON-GOAL: no offensive capability. Validate by reading and by running its module. Full declaration: SCOPE-STATEMENT.md. · SPDX-License-Identifier: GPL-3.0-or-later · Copyright (C) Kelvin Chau · see LICENSE and LICENSING.md
"""births.py - THE BIRTHS OF A RECORD ARE ONE MODULE, TIED TO WORD 24 (SW6E PART M1A; design/88 [L2], [L3], [L4], [L6], B3, I1, I3; archi's [A1] at board :12359).

    python3 -I tools/constitution/births.py --check [--random N] [--seed S] [--copy DIR] [--windows W] [--size K]

THE ONE DEFINITION is words.identity (word 24): id(e) = (family, rank among the family's births); a row is a thing of its era, 'z' before the oath row and 'y' from it on, and its rank is its count among its era's rows. THIS MODULE IS A VIEW of that
formula (design/88 [L2] (ii)): it stands in ONE module, every chain tool calls it, it can be dropped (the formula gives the same answers, only slower: about a fifth of a second for each row of the record, a call of words.identity builds them all), and it is
TIED: --check asks the formula the same questions and one difference stops the run by name (BirthsTieStop). A check that asked no question is red (design/88 I3).

WHAT THE MODULE READS. A record is a list of rows; a row is told here by two things: the THING it is about (its object, the detail off, or None when the row is about nothing) and the ACT NAME (or None). Nothing else of a row is read.
  birth row of a thing   the FIRST row whose object is the thing (design/79 word 24: birth(e) = the first representation in V standing for (e, E, ., 1)). A second row about the thing is never a second birth.
  era of a row           'z' before the oath row (index `oath`), 'y' from it on; no oath row (None): every row is 'z'.
  rank of a row          its count among the rows of its era, up to and including itself, the first rank 1 (never its line position).
  family of a thing      told by the KIND OF ITS BIRTH ROW (archi's [A1]): 'r' (a relationship) when the birth row's act is a relationship act (REL_ACTS, the record's own act word), else 'i' (an item). THERE ARE TWO FAMILIES OF THINGS, 'i' AND 'r', AND
                         THE MODULE RETURNS NO OTHER: the written 't.' of the test things is a family of the WRITTEN FORM only (the owner's 1 Nov law, board :8649: the other letters are aliases); a thing written t. is an item or a relationship
                         by its birth row like any other, and a thing with no birth row has no family (None).
  rank of a thing        its count among the births of its family, up to and including its own, the first rank 1.
  position of a row      its place in the record's one order, counted from 1 (the written alias of a thing is the position of its birth row, today's written form: never a second identity, L6). Where a row is inserted at an index, the rows from that index on
                         move by one.

WHAT IT DOES NOT DO. It computes nothing of the written form's letters or digits (tools/refound/line_form.py keeps them, and `alias_position` reads an alias back through it, in this one place), it chooses no birth for any name and it moves no byte of any copy.
"""
import sys

sys.dont_write_bytecode = True

import os
import random

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
if not __package__:                    # run by its path: the repository root on the path, the package named and imported (as tools/constitution/born_in_candidate.py does)
    sys.path.insert(0, REPO)
    __package__ = "tools.constitution"
    __import__(__package__)

ERA_Z, ERA_Y = "z", "y"
ITEM, RELATIONSHIP = "i", "r"
FAMILIES = (ITEM, RELATIONSHIP)          # word 24's families of THINGS; the eras of ROWS are ERA_Z and ERA_Y. No fifth family (archi's [A1]).
REL_ACTS = ("CREATE-RELATIONSHIP", "op:CREATE-RELATIONSHIP")          # the record's own act word of a relationship (tools/constitution/loop.py REL_NAMES)
NONE_PIECE = "_"


class BirthsTieStop(RuntimeError):
    """The module and words.identity gave two answers to one question: the run stops, the case is the message."""


# ---------------------------------------------------------------- the pure readings
def object_of(piece):
    """The thing a written object piece is about: the piece before its detail (a colon) and before a tab; None for the empty piece (an underscore). A piece that is None is no thing."""
    if piece is None:
        return None
    o = piece.partition(":")[0].partition("\t")[0]
    return None if o == NONE_PIECE else o


def first_births(things, start=0, extra=(), extra_at=-1):
    """-> {thing: index of the FIRST row about it}. things: one entry per row (the thing or None; an entry that is None births nothing). start: the index of the first row (0, or 1 where a position is the count). extra: names that the caller says are born elsewhere,
    placed at extra_at unless the rows already birth them (a labelled what-if). The dict is the caller's own to extend."""
    born = {}
    for k, t in enumerate(things, start):
        if t is not None and t not in born:
            born[t] = k
    for t in extra:
        born.setdefault(t, extra_at)
    return born


def first_acts(things, acts, skip=()):
    """-> {thing: the act of the first row about it whose act is not in skip}. A row whose act is None or in skip is not read."""
    out = {}
    for t, a in zip(things, acts):
        if t is not None and a is not None and a not in skip:
            out.setdefault(t, a)
    return out


def era(k, oath=None):
    """The era of row k: 'z' before the oath row, 'y' from it on; no oath row: 'z'."""
    return ERA_Z if (oath is None or k < oath) else ERA_Y


def row_rank(k, oath=None):
    """The rank of row k among its era's rows (the first rank 1): the rows of the era from its first row up to and including k."""
    return k + 1 if era(k, oath) == ERA_Z else k - oath + 1


def era_rows(n, oath, which):
    """The indices of the rows of an era among n rows: the rows before the oath row ('z') or from it on ('y'). No oath row: every row is 'z'."""
    cut = n if oath is None else min(max(oath, 0), n)
    return range(0, cut) if which == ERA_Z else range(cut, n)


def row_identity(k, oath=None):
    """(era, rank) of row k, as word 24 gives a row."""
    return era(k, oath), row_rank(k, oath)


def before(b, k):
    """True when a birth row at index b exists and stands strictly before row k."""
    return b is not None and b < k


def born_before(born, thing, k):
    """True when the thing has a birth row and it stands strictly before row k."""
    return before(born.get(thing), k)


def family_of_act(act):
    """The family of a thing whose birth row's act is `act`: 'r' for a relationship act, else 'i' (the kind of the birth row, archi's [A1])."""
    return RELATIONSHIP if act in REL_ACTS else ITEM


def position(k, inserted_at=None):
    """The place of the row at index k in the record's one order, counted from 1. With a row inserted at index `inserted_at`, a row from that index on is one place later."""
    return k + 1 + (1 if (inserted_at is not None and k >= inserted_at) else 0)


def alias_position(ident):
    """The place of the birth row that a written alias names (today's written form: z. and base62 marks), read through the written form's module (tools/refound/line_form.py, which the package holds once as vocab_world.line_form). The alias is a name, never a second identity."""
    from . import vocab_world as vw
    return vw.line_form.parse_id(ident)


# ---------------------------------------------------------------- the births of one record
class Births:
    """The births of one record. things: one entry per row (the thing the row is about, or None). acts: one act name per row (or None), read only for the family. oath: the index of the oath row, or None."""

    def __init__(self, things, acts=None, oath=None):
        self.things = list(things)
        self.acts = list(acts) if acts is not None else [None] * len(self.things)
        if len(self.acts) != len(self.things):
            raise ValueError("births: %d rows hold %d things and %d acts" % (len(self.things), len(self.things), len(self.acts)))
        self.oath = oath
        self.born = first_births(self.things)
        self.of_row = dict((k, t) for t, k in self.born.items())          # birth row index -> the thing it births
        order = sorted(self.born.items(), key=lambda kv: kv[1])
        self.family_of, self.rank_of, count = {}, {}, {}
        for t, k in order:
            f = family_of_act(self.acts[k])
            count[f] = count.get(f, 0) + 1
            self.family_of[t], self.rank_of[t] = f, count[f]

    @classmethod
    def of_lines(cls, lines, names=None, oath=None):
        """The births of a copy's row lines (each: pieces separated by one space, the object the third, a tab where a payload follows). names: {id: name} to tell the act's name (an act piece the table does not hold has no name, None); with no table the act piece itself is the act."""
        things, acts = [], []
        for ln in lines:
            p = ln.split("\t", 1)[0].split(" ")
            things.append(object_of(p[2]) if len(p) > 2 else None)
            a = p[1].partition(":")[0] if len(p) > 1 else None
            acts.append(names.get(a) if names is not None else a)
        return cls(things, acts, oath)

    def birth_row(self, thing):
        return self.born.get(thing)

    def row_index(self, ident):
        """The index of the row that births the thing, as the rows read it; a thing no row births is read by its written alias (the old reading of a candidate, tools/refound/line_form.py)."""
        b = self.born.get(ident)
        return b if b is not None else alias_position(ident) - 1

    def position_of(self, ident):
        """The place of the thing's birth row, counted from 1."""
        return position(self.row_index(ident))

    def is_birth(self, k):
        """True when row k is the birth row of its object."""
        return k in self.of_row

    def era(self, k):
        return era(k, self.oath)

    def row_rank(self, k):
        return row_rank(k, self.oath)

    def row_identity(self, k):
        return row_identity(k, self.oath)

    def family(self, thing):
        """'i' or 'r' by the kind of the thing's birth row; None when no row births it."""
        return self.family_of.get(thing)

    def rank(self, thing):
        return self.rank_of.get(thing)

    def identity(self, thing):
        """(family, rank) as word 24 gives a thing; None when no row births it."""
        return (self.family_of[thing], self.rank_of[thing]) if thing in self.born else None

    def thing_era(self, thing):
        """The era of the thing's birth row; None when no row births it."""
        b = self.born.get(thing)
        return None if b is None else self.era(b)


# ---------------------------------------------------------------- the tie: the check mode
def words_module():
    """The foundation words, read only (the package's own module)."""
    from . import words
    return words


def _entities(words, REF, ids_things, family_of):
    """One entity for each thing of the record, the way tests/test_awigos_foundation_words.py builds them: an item holds a position and a quality, a relationship holds two identity values and a declared name (word 24)."""
    ticks = REF.ticks
    pos, qual = tuple(range(0, 41)), (20, 40, 60, "red", "green")
    out = {}
    for t in ids_things:
        if family_of.get(t) == RELATIONSHIP:
            vals = {"E": {k: 1 for k in ticks}, "member": {k: "o" for k in ticks}, "container": {k: "V" for k in ticks}, "name": {k: "in" for k in ticks}}
            out[t] = words.entity(REF, t, {"member": REF.universe, "container": REF.universe, "name": ("in", "of")}, vals)
        else:
            vals = {"E": {k: 1 for k in ticks}, "P": {k: 0 for k in ticks}, "Q": {k: 20 for k in ticks}}
            out[t] = words.entity(REF, t, {"position": pos, "quality": qual}, vals)
    return out


def tie(things, acts=None, oath=None, words=None):
    """THE TIE (design/88 [L3]). The module's answers over one record are asked of words.identity and compared: the identity of every thing a row births and the identity of every row. -> the count of questions asked. One difference raises BirthsTieStop
    with the case. A row about nothing is read as a row about a private thing of its own that no answer of the module reports (it births nothing the module names; the formula counts its birth in a family of its own, so no family's rank moves)."""
    words = words or words_module()
    B = Births(things, acts, oath)
    n = len(B.things)
    held = ["_nothing_%d" % k if t is None else t for k, t in enumerate(B.things)]
    names = []
    for t in held:
        if t not in names:
            names.append(t)
    ids = tuple(["o", "V"] + names + ["rep%d" % k for k in range(n)])
    REF = words.Ref("a", "b", lambda d: 1 if d == "a" else 0, measure=1, ticks=(0, 1, 2, 3), universe=ids)
    pos, qual = tuple(range(0, 41)), (20, 40, 60, "red", "green")
    holder = words.entity(REF, "o", {"position": pos, "quality": qual}, {"E": {k: 1 for k in REF.ticks}, "P": {k: 0 for k in REF.ticks}, "Q": {k: 20 for k in REF.ticks}, "X": {k: (0, 40) for k in REF.ticks}})
    V = words.entity(REF, "V", {"position": pos, "quality": qual}, {"E": {k: 1 for k in REF.ticks}, "P": {k: 0 for k in REF.ticks}, "Q": {k: 20 for k in REF.ticks}, "X": {k: (2, 38) for k in REF.ticks}})
    fam = dict((t, B.family_of.get(t, "n")) for t in names)          # a row about nothing: a family of its own, 'n' (never reported)
    ents = _entities(words, REF, names, fam)
    specs = []
    for k, t in enumerate(held):
        tm = 1 + (k // 2) % 3
        specs.append(("rep%d" % k, (ents[t], "existence", tm, 1, holder, (3, 5), tm, "rr%d" % k), (6, 8), tm))
    asked = 0
    for t in B.born:
        got, want = B.identity(t), words.identity(REF, V, specs, ents[t], fam)
        asked += 1
        if got != want:
            raise BirthsTieStop("identity of the thing %r: the module says %r, word 24 says %r (rows %d, oath %r)" % (t, got, want, n, oath))
    for k in range(n):
        got, want = B.row_identity(k), words.identity(REF, V, specs, None, None, oath=oath, row=k)
        asked += 1
        if got != want:
            raise BirthsTieStop("identity of the row %d: the module says %r, word 24 says %r (rows %d, oath %r)" % (k, got, want, n, oath))
    return asked


def random_record(rng, rows):
    """A small random record: rows about a few things (some about nothing), a relationship act now and then, an oath row at a random index or none. -> (things, acts, oath)"""
    pool = ["t%d" % i for i in range(max(2, rows - 1))]
    things = [None if rng.random() < 0.15 else rng.choice(pool) for _ in range(rows)]
    acts = [rng.choice(["CREATE-INFO", "CREATE-INFO", "op:CREATE-RELATIONSHIP", "CREATE-RELATIONSHIP", "CREATE-ACTOR", "holds"]) for _ in range(rows)]
    oath = None if rng.random() < 0.3 else rng.randrange(0, rows + 1)
    return things, acts, oath


def window_of_copy(directory, rng, size):
    """A window of a copy's rows (candidate-founding.lines and candidate-names.tsv of DIRECTORY): `size` rows from a random place, read as the module reads any record. -> (things, acts, oath, first line)"""
    with open(os.path.join(directory, "candidate-founding.lines"), encoding="utf-8") as fh:
        lines = fh.read().split("\n")
    if lines and lines[-1] == "":
        lines.pop()
    names = {}
    with open(os.path.join(directory, "candidate-names.tsv"), encoding="utf-8") as fh:
        for ln in fh.read().split("\n"):
            if ln:
                i, _, nm = ln.partition("\t")
                names[i] = nm
    at = rng.randrange(0, max(1, len(lines) - size))
    sub = lines[at:at + size]
    B = Births.of_lines(sub, names)
    oath = None if rng.random() < 0.3 else rng.randrange(0, len(sub) + 1)
    return B.things, B.acts, oath, at + 1


def main(argv):
    import argparse
    ap = argparse.ArgumentParser(description="the check mode: the births module against words.identity")
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--random", type=int, default=0, help="the number of random small records")
    ap.add_argument("--rows", type=int, default=4, help="rows of a random record")
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--copy", default=None, help="a copy's folder: candidate-founding.lines and candidate-names.tsv")
    ap.add_argument("--windows", type=int, default=0, help="the number of windows of the copy")
    ap.add_argument("--size", type=int, default=6, help="rows of a window")
    a = ap.parse_args(argv)
    if not a.check:
        ap.print_usage()
        return 3
    rng = random.Random(a.seed)
    words = words_module()
    asked, records = 0, 0
    try:
        for _ in range(a.random):
            things, acts, oath = random_record(rng, a.rows)
            asked += tie(things, acts, oath, words)
            records += 1
        if a.copy:
            for _ in range(a.windows):
                things, acts, oath, first = window_of_copy(a.copy, rng, a.size)
                asked += tie(things, acts, oath, words)
                records += 1
    except BirthsTieStop as e:
        print("RED  the tie stopped: %s" % e)
        return 1
    print("births tie: %d records, %d questions asked of words.identity, every answer equal" % (records, asked))
    if asked == 0:
        print("RED  no question was asked (design/88 I3)")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
