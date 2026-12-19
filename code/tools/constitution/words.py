#!/usr/bin/env python3
# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: build-tooling · OS-architecture vocabulary (a standard-library module with one function per foundation word and per construction in the order of design/79 section 3, re-tied to v0.35 and the ledger v0.20: no import row, the connectives and the region, segments of two or more dots, nesting by links and by the box rule, existence observed only; a self-check at import that walks the module's own syntax tree and refuses a call to any word below, and a tie that prints every difference between what each function calls and what the derivation ledger says each word is built from; a checker, never the law). NON-GOAL: no offensive capability. Validate by reading and by running its module. Full declaration: SCOPE-STATEMENT.md. · SPDX-License-Identifier: GPL-3.0-or-later · Copyright (C) Kelvin Chau · see LICENSE and LICENSING.md
"""words.py - THE 24 WORDS AND THE CONSTRUCTIONS C06 TO C11 AS FUNCTIONS (AWIG-CC2K, the re-tie of AWIG-CC2B to CC2G to design/79 v0.35 and the derivation ledger v0.20).

    python3 tools/foundation/words.py --tie [--tsv PATH]     print every difference between the functions and the ledger TSV (default: the pinned copy); exit 1 when there is one
    python3 tools/foundation/words.py --live-tie             print ONE line, 'live tie: n differences', against the live design/79 and the newest live ledger; never fails
    python3 tools/foundation/words.py --calls                print, per word and construction, the words its function calls
    python3 tools/foundation/words.py --digest               print the sha256 of this file

THE FORM (design/79 section 2). Every word is a function: named inputs, one output, computable in Python. A word calls only words above it.
Python resolves a name only when a function RUNS, so a forward call does not fail an import by itself. This module therefore walks its own
syntax tree at import (check_source) and raises ForwardCallError when a word-function refers to any word at or below its own place, or to a
construction; a construction refers only to words. A reference through globals(), eval(), exec() or getattr() is refused the same way.

THE TIE. For each word and each construction C06 to C11 the set of words its function calls is compared with the ledger's built_from column,
its formula constant with the formula column and its name with the term column. Every difference is printed. None is repaired. The pinned
copy of the ledger is hashed against a constant BEFORE it is read. C01 to C05 are the kinds of W10 (built inside dimension) and C12 to C19 are the constructions the ledger v0.20 holds past C11, which this module does
not write (NOT_BUILT, one reason per row in NOT_BUILT_WHY): the tie does not count them.

WHAT IT IS NOT. It is the checker and never the law: no src file, no gate and no check that decides an act imports it, it writes no row, it
edits neither the ledger nor design/79, and it decides no WHAT a formula leaves open. Where a row and its English differ the rows decide.

THE GIVEN. The given distinction d returns 0 (same) or 1 (different). Observation reads a supplied report: a device's report at a boundary.
NO IMPORT ROW. A line position is a NAME the rule gives (the origin 0, the next of p is p + 1); counting is the slots of W08; sum and
difference are laid on the line; a figure is a mark at a measure (W07). Python arithmetic is the checker's own and no word names an import.
LINES ARE FINITE WINDOWS. No function loops over an unbounded line; a ray is an open end (None) kept as given.

THE MODEL, FOR A READER. ref = Ref(x1, x2, q, measure, ticks, universe): the tagged pair of dots, the measure of the time line, the time positions shared by a set, the ids. An
entity is a dict made by entity(); every value is partial (None = no value, listed, never 0). Standard library only.
"""
import ast
import collections
import csv
import fractions
import gzip
import hashlib
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
PINNED = os.path.join(HERE, "pinned")
PINNED_LEDGER = os.path.join(PINNED, "ledger-v0.20-0dc68c14.tsv")
PINNED_LEDGER_SHA = "0dc68c1400d7acb681f6dc8eede522123cf9f0ef89042bcbb3c6637ccdc7a10a"
PINNED_DESIGN79 = os.path.join(PINNED, "design-79-v0.35-98871a1f.md.gz")      # stored compressed: the rename word gate reads tracked TEXT and the definitive's first line carries a retired working word
PINNED_DESIGN79_GZ_SHA = "4553c4c1fed9c458468b92526bbc70b25c03fc7ec5b74bacbef391f3034824de"     # the copy file's own bytes
PINNED_DESIGN79_SHA = "98871a1fd076a0fcbd9ef4da284970f3a6ceaf581a3f23ea29e25c3c35fbe085"        # the definitive's bytes, which the copy decompresses to
LIVE_DESIGN79 = os.path.join(REPO, "design", "79-THE-FOUNDATION-AS-FORMULAS.md")
LIVE_LEDGER_DIR = os.path.join(REPO, "planning", "method")
LEDGER_NAME = re.compile(r"AWIG-DERIVATION-LEDGER-v(\d+)\.(\d+)-.*\.tsv$")

NAMES = ("existence", "time", "position", "quality")      # the four NAMES for the role a dimension plays in defining an entity (W12 owns them)
HIDING = ("globals", "locals", "vars", "eval", "exec", "getattr", "__import__", "compile")
HIDING_ATTR = ("__dict__", "__globals__", "__getattribute__")
NOT_BUILT = ("C01", "C02", "C03", "C04", "C05", "C12", "C13", "C14", "C15", "C16", "C17", "C18", "C19")   # C01 to C05: the kinds of W10 (built inside dimension); C12 to C19: constructions past C11, none written here
NOT_BUILT_WHY = {"C%02d" % i: "a kind of W10, built inside dimension()" for i in range(1, 6)}
NOT_BUILT_WHY.update({"C%02d" % i: "a construction of the ledger v0.20 past C11; this module writes C06 to C11 and no function is written for it here (AWIG-CC2E, AWIG-CC2G, AWIG-CC2K)" for i in range(12, 20)})
KINDS = {"two choices": (), "line of numbers": ("origin", "measure"), "order": ("sequence",),
         "classes": ("range", "measure", "classes"), "injective values": ("line",)}     # an OPEN list: dimension(kinds=...) declares one by a row
OFF, ON = 0, 1
_NO = object()                                 # a sentinel that is no value: "not given" (for Ref: no measure declared; for the time word: take it from the reference)

class Ref(collections.namedtuple("Ref", "x1 x2 q measure ticks universe")):
    """The reference: the tagged pair of dots (x1, x2, q), the measure of the shared time line, the time positions the set shares, the ids.
    The measure is declared ONCE, by whoever builds the reference, and has no default: a reference built without one is refused by name."""
    __slots__ = ()

    def __new__(cls, x1, x2, q, measure=_NO, ticks=(), universe=()):
        if measure is _NO or measure is None:
            raise ValueError("Ref: no measure declared for the shared time line")
        return super().__new__(cls, x1, x2, q, measure, ticks, universe)

WORDS = []          # the word-functions, in the order they are defined
CONSTRUCTIONS = []  # the construction-functions, in the order they are defined


class ForwardCallError(RuntimeError):
    """A word-function refers to a word at or below its own place, or hides a reference from the walk."""


def word(wid, term, formula):
    """Register the function below it as word `wid`, named `term`, with its formula text (the ledger's) as a constant."""
    def deco(fn):
        fn.word_id = wid
        fn.term = term
        fn.formula = formula
        WORDS.append(fn)
        return fn
    return deco


def construction(cid, term, formula):
    """Register the function below it as construction `cid` (C06 to C11): it may call any word and no later construction."""
    def deco(fn):
        fn.word_id = cid
        fn.term = term
        fn.formula = formula
        CONSTRUCTIONS.append(fn)
        return fn
    return deco


def _d0(a, b):
    """The default given distinction: 0 when equal, else 1."""
    return 0 if a == b else 1


def _is_int(x):
    return isinstance(x, int) and not isinstance(x, bool)


def _cmp(x, y):
    """cmp(x, y) = + (1) when x is before y, 0 the same, - (-1) after; on whole-number line positions."""
    return (y > x) - (y < x)


# THE 13-ROW TABLE of design/79 word 9, a fast reading of the procedure (s2s, s2f, f2s, f2f) -> word; the procedure decides.
TABLE = {(1, 1, 1, 1): "UR", (1, 1, 0, 1): "AD", (1, 1, -1, 1): "IN", (1, 1, -1, 0): "NSi", (1, 1, -1, -1): "EMi",
         (0, 1, -1, 1): "NS", (0, 1, -1, 0): "ONE", (0, 1, -1, -1): "NSi", (-1, 1, -1, 1): "EM", (-1, 1, -1, 0): "NS",
         (-1, 1, -1, -1): "IN", (-1, 0, -1, -1): "AD", (-1, -1, -1, -1): "UR"}


def table_word(s2s, s2f, f2s, f2f):
    """The word the 13-row table gives for the four end comparisons; None when the four signs fit no row."""
    return TABLE.get((s2s, s2f, f2s, f2f))


def _read(e, name, t):
    """The value of entity e on the dimension `name` at time position t, or None when none was given."""
    if name == "existence":
        return e["E"](t)
    if name == "position":
        return e["P"](t)
    if name == "quality":
        return e["Q"](t)
    if name in e["dim"]:
        return e["dim"][name](t)
    return None


def _reads(m):
    """What an entity record reads, on every dimension at every time position of its own reference: the values it holds, never the closures that read them.
    Two records of one id are one thing when they read the same (AWIG-CC2H)."""
    return (tuple(sorted(m["D"])),
            tuple((t, m["E_reported"](t), m["P"](t), m["Q"](t), repr(m["extent"](t)), tuple((k, rd(t)) for k, rd in sorted(m["dim"].items())))
                  for t in m["ref"].ticks))


def _box_side(a, b):
    """One position dimension of the box rule, read from two (lo, hi) pairs by the procedure of word 9 on dot sets. A one-dot side is REFUSED, as
    word 9 refuses it (its rows c1 and c2 are NOTs of the one-dot segment on A and on B, ledger v0.18): the same one dot on both sides too (AWIG-CC2F)."""
    (a1, a2), (b1, b2) = a, b
    if (a1 is not None and a1 == a2) or (b1 is not None and b1 == b2):
        return "REFUSED"
    if (a1, a2) == (b1, b2):
        return "SAME"
    return None


# ---------------------------------------------------------------------------------------------------------------------
# 3.1 THE ROOT AND THE LINE
# ---------------------------------------------------------------------------------------------------------------------

@word("W01", "distinction", "the given distinction d(a,b) in {0,1}, three properties as three child rows (C07): d(a,a)=0; d(a,b)=d(b,a); d(a,b)=0 with d(b,c)=0 gives d(a,c)=0; a thing is whatever a distinction is applied to; a set X is the things one distinction is applied to and a thing is in X by a declaration row that d was applied to it; same(a,b)=[d(a,b)=0], the bracket [P] the distinction 'holds or not' applied to a statement, 'holds' the distinction's own reading; the classes X/~ are the sets of things pairwise the same; two things told apart by another distinction may be the same under this one; how many classes is read at W08; two real examples: the drivers in this OS; the oranges in the bowl [v0.34 (design/79): the given distinction is given APPLIED, one pair told apart, so W03's two different dots have their witness]")
def distinction(a=_NO, b=_NO, d=None, X=None, P=_NO):
    """d(a, b) in {0, 1} under the given distinction d (0 the same). With X: the classes X/~, a frozenset of frozensets, after the three
    properties are checked on X. With P: the bracket [P], 1 when the statement holds and 0 when it does not."""
    d = d or _d0
    if P is not _NO:
        return 1 if P else 0
    if X is not None:
        items = list(X)
        if d is not _d0:                         # the given d is checked on X for its three properties; the default (equal) has them by construction
            for x in items:
                if d(x, x) != 0:
                    raise ValueError("distinction: d(a, a) = 0 fails for %r" % (x,))
                for y in items:
                    if d(x, y) != d(y, x):
                        raise ValueError("distinction: d(a, b) = d(b, a) fails for %r, %r" % (x, y))
                    for z in items:
                        if d(x, y) == 0 and d(y, z) == 0 and d(x, z) != 0:
                            raise ValueError("distinction: d(a, b) = 0 with d(b, c) = 0 gives d(a, c) = 0 fails for %r, %r, %r" % (x, y, z))
        classes = []
        for x in items:
            for c in classes:
                if distinction(x, c[0], d) == 0:
                    c.append(x)
                    break
            else:
                classes.append([x])
        return frozenset(frozenset(c) for c in classes)
    if d(a, a) != 0 or d(a, b) != d(b, a):
        raise ValueError("distinction: d is not a distinction (d(a, a) = 0 and d(a, b) = d(b, a) are two of its three child rows)")
    return 1 if d(a, b) else 0


@word("W02", "dot", 'a dot is one class of X/~; a thing names its dot; d of two dots is d of any member of each, well defined by the third property; two dots x,y are different iff d(x,y)=1; two things with d=0 are one dot; a dot is the first distinguished existence, what one distinction tells apart and nothing more yet')
def dot(x, X, d=None, other=None):
    """The dot (the class of X/~) that holds x, or the empty set when x is the same as no member. With `other`: d of the two dots, which is d of
    any member of each (two dots are different if and only if d = 1)."""
    items = list(X)
    if d is not None:
        distinction(None, None, d, items)        # the three properties on X
    mine = frozenset(y for y in items if distinction(x, y, d) == 0)
    if other is None:
        return mine
    theirs = dot(other, X, d)
    if not mine or not theirs:
        raise ValueError("dot: a thing of no class of X names no dot")
    return distinction(next(iter(mine)), next(iter(theirs)), d)


@word("W03", "tag", "inputs two different dots and the distinction 'chosen or not' applied to them with one reporting 1; tag(x)=1 for the chosen, 0 for the other; the tag is itself a dot, the dot of that distinction, so a tagged pair is three dots; a tagged pair is an ordered pair, the chosen written first; a tuple is a tagged pair whose second member is a dot or a tagged pair, tagged pairs nested by the tag, any length, a dot may appear twice; nothing imported; a unit is such a tag on the interval chosen as the unit (W07), and NOT's tag (C08) the same mark in a scope [v0.34 (design/79): a tuple is a sequence (C04) of slots (C10), slot i holding one dot, a dot may fill two slots, (a,a) two slots holding one dot; the nested-pair construction withdrawn]")
def tag(x1, x2, q, d=None):
    """tag(x) = 1 for the chosen dot and 0 for the other, q the distinction 'chosen or not' with one dot reporting 1. Returns the ORDERED PAIR
    (chosen, other), the chosen written first. A tuple is a tagged pair whose second member is a dot or a tagged pair: tag(a, tag(b, a, q2), q)."""
    pair = (x1, x2)
    if not (dot(x1, pair, d) and dot(x2, pair, d)):
        raise ValueError("tag: the dots are not of the pair")
    if distinction(x1, x2, d) == 0:
        raise ValueError("tag: one dot is not a pair")
    v1, v2 = q(x1), q(x2)
    if v1 not in (0, 1) or v2 not in (0, 1):
        raise ValueError("tag: q gives a value outside {0, 1}")
    if distinction(v1, v2) == 0:
        raise ValueError("tag: q does not split the pair")
    return (x1, x2) if v1 == 1 else (x2, x1)


@word("W04", "direction", "dir(x1,x2)=+1 when tag(x1)=1 (from the chosen dot toward the other), -1 when tag(x1)=0; dir(x2,x1) is the other of the two; +1 and -1 are the tag's two dots read as a direction, names not numbers")
def direction(x1, x2, q, d=None):
    """dir(x1, x2) from the chosen dot toward the other: (sign, frm, to), sign +1 when x1 is chosen, else -1; dir(x2, x1) is the other."""
    marked = tag(x1, x2, q, d)[0]
    first_is_marked = dot(marked, (x1,), d)
    sign = 1 if first_is_marked else -1
    to = x2 if first_is_marked else x1
    return (sign, marked, to)


@word("W05", "bound", 'b(x)=start when tag(x)=1 (the dot the direction leaves); b(x)=stop when tag(x)=0 (the dot it reaches); swap the choice: start and stop swap; within one segment (W06) its own start and stop are these bounds')
def bound(x, ref):
    """b(x) = start for the dot the direction leaves, stop for the dot it reaches; choose the other dot and they swap."""
    marked = tag(ref.x1, ref.x2, ref.q)[0]
    sign, frm, to = direction(ref.x1, ref.x2, ref.q)
    if frm != marked:
        raise RuntimeError("bound: the direction and the tag disagree")
    if x == frm:
        return "start"
    if x == to:
        return "stop"
    raise ValueError("bound: the dot is not an end of the pair")


@word("W06", "line", "inputs an origin x_0 and a direction; a line is a RULE OF CONSTRUCTION, the union of two reciprocal rays from the origin: in each direction a next dot can always be made, a new thing distinguished by a new distinction from every dot made so far, tagged after the last dot made in that direction; each dot carries a NAME given by the rule, its line position: the origin 0, the next of p in the direction p+1, the next of p against it p-1, the two rays made separately so every name is one dot; these names are the whole numbers both ways, no counting used (count is W08), nothing imported; 'the last dot made' is the dot of a ray with no next yet, the order of making the line's order not time; a line is the rule and the dots made so far, never a finished infinite set, its set growing as the rule is laid; order: a before b when b is made from a by laying the rule one or more times in the direction, after when the reverse, same when one dot; cmp(a,b) that three-way reading on any two dots; cases, all lines: unbounded (no stop declared); ray (a stop with no start, or a start with no stop); segment S(j,k) from position j to k, j before or same as k, j=k the one-dot segment whose start and stop are its one dot, a finite set; two segments are consecutive when the stop of one is the dot before the start of the other; a set of dots of one line that is not one segment is the set of its runs, its maximal consecutive segments [v0.34 (design/79): a step to a name already made returns that dot, never a second dot under one name]")
def line(ref, start=None, stop=None, laid=None, dots=None, after=None):
    """A line is the rule of construction from an origin and a direction. A line position is a NAME the rule gives: 0, the next of p is p + 1,
    the next against is p - 1. line(ref, start, stop): a segment S(start, stop) (one bound a ray, none the line; j = k the one-dot segment);
    laid=n: the position of the dot made n times (n < 0 against the direction); dots=(..): the set read as its RUNS, its maximal consecutive
    segments; after=(j, k): whether S(start, stop) and S(j, k) are consecutive (no dot lies between)."""
    if distinction(ref.x1, ref.x2) == 0:
        raise ValueError("line: an origin and a direction are two different dots")
    if not (dot(ref.x1, (ref.x1, ref.x2)) and dot(ref.x2, (ref.x1, ref.x2))):
        raise ValueError("line: the dots are not of the pair")
    marked = tag(ref.x1, ref.x2, ref.q)[0]
    sign, frm, to = direction(ref.x1, ref.x2, ref.q)
    if frm != marked or bound(frm, ref) != "start" or bound(to, ref) != "stop":
        raise RuntimeError("line: the ends of the pair do not read start and stop")
    if laid is not None:
        if not _is_int(laid):
            raise ValueError("line: a rule is laid a whole number of times")
        p = 0
        for _ in range(abs(laid)):
            p = p + 1 if laid > 0 else p - 1
        return {"kind": "laid", "position": p, "made": abs(laid), "frm": frm, "to": to}
    if dots is not None:
        ordered = sorted(set(dots))
        runs = []
        for x in ordered:
            if not _is_int(x):
                raise ValueError("line: a position is a whole number")
            if runs and runs[-1][1] + 1 == x:
                runs[-1][1] = x
            else:
                runs.append([x, x])
        return {"kind": "runs", "runs": tuple((j, k) for j, k in runs), "frm": frm, "to": to}
    for v in (start, stop):
        if v is not None and not _is_int(v):
            raise ValueError("line: a position is a whole number")
    if start is not None and stop is not None and start > stop:
        raise ValueError("line: a segment runs from its start to its stop")
    kind = "line" if start is None and stop is None else ("segment" if start is not None and stop is not None else "ray")
    out = {"kind": kind, "start": start, "stop": stop, "frm": frm, "to": to}
    if after is not None:
        j, k = after
        out["consecutive"] = bool(start is not None and stop is not None and (stop + 1 == j or k + 1 == start))
    return out


@word("W07", "unit", "u = the step from x_k to the next dot x_(k+1), one laying of the rule; x_k+u written for the next dot; every step is one laying, so equal steps is what a laying is; the measure a unit stands for is named at the dimension (W10), the owner's supplied metric: the unit is W03's tag on the interval chosen as the unit, a dot, and 'kg' or 'one day' is that tag's NAME, a quality (W12), one sense of 'tag'; a figure is a mark, and a mark that names no dot at the measure has no dot [v0.16: the unit's name is given at W12 and the no-dot mark at W10; both pointers here]")
def unit(ref, k=0, figure=None, measure=None, name=None):
    """u = one laying of the rule: the step from x_k to the next dot. Returns the segment S(0, 1), the length of a step, the dots after and
    before x_k. A figure is a MARK at a measure: with figure and measure, 'dot' is the dot the mark names (figure over measure, a whole
    number) or None when the mark names no dot at that measure. THE UNIT IS W03's TAG on the interval chosen as the unit (the segment
    S(0, 1)), marked 1 as the chosen dot is; `name` is the tag's NAME, a quality ('kg', 'one day'), not a dot of the line, and it changes no
    length: out['tag'] = {'on': the interval, 'mark': 1, 'name': name, 'pair': W03's tagged pair}. AWIG-CC2E: the pair is made by W03's tag
    from two different dots, the interval chosen as the unit and the interval laid after it, the chosen written first."""
    if name is not None and not (isinstance(name, str) and name):
        raise ValueError("unit: the name of a unit is a quality, a word such as 'kg' or 'one day'")
    seg = line(ref, 0, 1)
    step = line(ref, laid=1)["position"]
    chosen, other = (0, 1), (1, 2)                                   # the interval chosen as the unit and the interval laid after it: two different dots
    pair = tag(chosen, other, lambda x: 1 if x == chosen else 0)      # W03: the unit is this tag, the chosen dot written first
    out = {"segment": seg, "length": step, "next": k + step, "prev": k - step,
           "tag": {"on": seg, "mark": 1 if pair[0] == chosen else 0, "name": name, "pair": pair}}
    if figure is not None:
        if measure is None:
            raise ValueError("unit: a figure is a mark at a declared measure")
        scaled = fractions.Fraction(str(figure)) / fractions.Fraction(str(measure))
        out["dot"] = int(scaled) if scaled.denominator == 1 else None
    return out


@word("W08", "distance, count, sum, difference", "dist(x_j,x_k) = the line position of x_k when the same dots are renamed from x_j as origin, without its sign; COUNT by slots (the owner's construction): a counting line's dots are slots made as needed, each with a two-choice quality 'filled', 0 when made; each member of the set is placed in the next empty slot, a placement being the tagged pair (slot, member) (W03), and 'filled' goes 0 to 1; each member placed once, so the count does not depend on the order; the line position of the last filled slot is |A|, the first filled slot position 1; the number of classes of W01 is such a count; SUM: lay S(0,a) then b steps from x_a in the direction of b's sign, the far end x_(a+b); DIFFERENCE: b-a is x_b renamed with x_a as origin, a line position with its sign [v0.34 (design/79): the distance of segments laid end to end is the sum of their distances only when laid in one direction, else the far end is the signed sum; the count of no member is the origin 0; S(0,a) for negative a is the segment between the origin and a in line order, laid in a's direction; a product is the sum repeated, a view]")
def distance(ref, a, b=None, op="distance"):
    """op='distance': dist(x_a, x_b), the line position of x_b renamed from x_a as origin, without its sign. 'difference': b - a with its
    sign (3 - 2 is +1: a = 2, b = 3). 'sum': lay S(0, a) then b steps from x_a in the direction of b's sign; the far end. 'count': a is the
    set of members; each is placed in the next empty slot (the tagged pair (slot, member)) and the line position of the last filled slot is
    the count, the first slot position 1. 'slots': the placements themselves. 'direction' (AWIG-CC2E): the direction of b's sign, W04's dir
    between the unit's two end dots 0 and 1 with 0 the chosen one: (+1, 0, 1) for b above zero, (-1, 0, 1) below, None at zero; SUM lays its
    steps by it."""
    step = unit(ref)["next"]
    if step != 1:
        raise RuntimeError("distance: a step is one laying")
    if op == "distance":
        return abs(line(ref, laid=b - a)["position"])
    if op == "difference":
        return line(ref, laid=b - a)["position"]
    if op in ("sum", "direction"):
        zero = lambda x: 1 if x == 0 else 0                                # the origin is the chosen one of the unit's two end dots (W03)
        way = direction(0, 1, zero) if b >= 0 else direction(1, 0, zero)   # W04: the direction of b's sign: +1 toward the next dot, -1 against it
        if op == "direction":
            return way if b != 0 else None
        line(ref, min(0, a), max(0, a))
        p = a
        for _ in range(abs(b)):
            p = unit(ref, p)["next"] if way[0] == 1 else unit(ref, p)["prev"]
        return p
    if op in ("count", "slots"):
        placed = []
        slots = []
        for m in a:
            if any(m == x for x in placed):
                continue
            placed.append(m)
            slot = ("slot", line(ref, laid=len(slots) + 1)["position"])
            slots.append({"slot": slot[1], "pair": tag(slot, ("member", m), lambda x: 1 if x[0] == "slot" else 0), "filled": 1})
        if op == "slots":
            return tuple(slots)
        return line(ref, laid=len(slots))["position"]
    raise ValueError("distance: an op is distance, difference, sum, direction, count or slots")


@word("W09", "nested", 'inputs two segments of two or more dots, or rays, A,B on one line; never a dot or a one-dot segment, which are read by membership (W10); a set of dots that is not one segment is read as its runs (W06), each against the other side, a one-dot run by membership, one answer, the table never read on the first and last dots of such a set; procedure: (0) the same dots: one segment, no word; (1) A inside B (every dot of A a dot of B): NS when an end of A is an end of B, else EM; B inside A: NSi or EMi; (2) no common dot: UR; (3) exactly one common dot and it is an end of each: AD; (4) else IN; UR AD IN symmetric; NS EM directional; the 13-row table (the twelve directed cases and the identity) from cmp on the four end pairs s2s s2f f2s f2f is in design/79 §3 word 9; BETWEEN segments the four end comparisons, WITHIN a segment its own bounds (W05); a ray and a segment never have the same dots; touching is sharing exactly the end dot, lawful between extents; consecutive segments share no dot and are UR; every rule, view, world, breakdown and class is a region read by these words per axis (C11, design/80)')
def nested(ref, A, B, detail=False):
    """The five venn2 words of two segments A = (a1, a2), B = (b1, b2) of two or more dots (an open end None is a ray), read for A against B by
    the PROCEDURE on the dots: (0) the same dots: one segment, 'ONE', no word; (1) A inside B (every dot of A a dot of B): NS if an end of A
    is an end of B, else EM; B inside A: NSi or EMi; (2) no common dot: UR; (3) exactly one common dot and it is an end of each: AD; (4) else
    IN. Inside is asked before contact. A one-dot side is REFUSED (it is read by membership, word 10). detail=True adds the four end
    comparisons (s2s, s2f, f2s, f2f), the table's inputs."""
    sa, sb = line(ref, A[0], A[1]), line(ref, B[0], B[1])
    inf = float("inf")
    a1, a2 = (-inf if sa["start"] is None else sa["start"]), (inf if sa["stop"] is None else sa["stop"])
    b1, b2 = (-inf if sb["start"] is None else sb["start"]), (inf if sb["stop"] is None else sb["stop"])
    for s in (sa, sb):
        if s["start"] is not None and s["stop"] is not None and distance(ref, s["start"], s["stop"]) < 1:
            raise ValueError("nested: a segment of two or more dots only; a dot or a one-dot segment is read by membership (10)")
    cmps = (_cmp(a1, b1), _cmp(a1, b2), _cmp(a2, b1), _cmp(a2, b2)) if inf not in (abs(a1), abs(a2), abs(b1), abs(b2)) else ()
    if distinction((a1, a2), (b1, b2)) == 0:
        return ("ONE", cmps) if detail else "ONE"
    lo, hi = max(a1, b1), min(a2, b2)
    if b1 <= a1 and a2 <= b2:
        w = "NS" if (a1 == b1 or a2 == b2) else "EM"
    elif a1 <= b1 and b2 <= a2:
        w = "NSi" if (a1 == b1 or a2 == b2) else "EMi"
    elif hi < lo:
        w = "UR"
    elif hi == lo and dot(lo, (a1, a2)) and dot(lo, (b1, b2)):
        w = "AD"
    else:
        w = "IN"
    return (w, cmps) if detail else w


# ---------------------------------------------------------------------------------------------------------------------
# 3.2 UNITS, DISTANCE, COUNTING, NESTING, DIMENSIONS
# ---------------------------------------------------------------------------------------------------------------------

@word("W10", "dimension", "D=(name, kind, line, setup), a tuple; a value is a dot of its line, its index its line position; KINDS, AN OPEN LIST, each declared with its setup, a new kind by a row: two choices (the dots 0 and 1; nothing); a line of numbers (an origin and a unit with its measure); an order (a declared sequence; before and after read, distance not); classes (dots, segments or runs named as one class over a declared range G at a measure); injective values (one dot per thing; the line); a definition is the declaration of a dimension with its kind and setup; A DIMENSION NOT SET UP TO ITS KIND'S BASIC LEVEL IS NOT ATTACHED: it holds no value and no thing or world gains it, the setup per kind so 'no measure' refuses only kinds that need one; the conflict check when a classes definition is declared: a class with a dot outside G refused by name; then for every dot of G count the classes holding it by MEMBERSHIP (the dot itself, or from a run's start to stop by order), not by W09; 2 or more a dot in two classes, 0 a hole read at the measure, either refused by name; ownership of a split dot is a way of writing by either side, the stored runs separate and consecutive; the value check: membership, refused by name in none or in two; a class is a region on one axis (C11) [v0.16: a mark that names no dot at the measure has no dot, moved here from W07; an unattached dimension holds no value; that no thing or world gains it is said at W12 and W13]")
def dimension(ref, name, kind, setup=None, kinds=None):
    """D = (name, kind, line, setup). A value is a dot of its line; its index is its line position. KINDS are an OPEN list (KINDS plus `kinds`,
    a kind declared by a row: its name and the setup it needs). A dimension whose setup lacks what its kind needs is NOT ATTACHED: attached
    is False and value() refuses. classes: setup = {range: (mark, mark), measure, classes: {name: mark | (mark, mark) | [..runs..]},
    owned: {mark: 'first' | 'second'}}; the conflict check counts, for every dot of the range, the classes holding it by MEMBERSHIP: a class
    with a dot outside the range, a dot in two classes, a hole dot are each refused by name. The value check is membership too."""
    setup = dict(setup or {})
    table = dict(KINDS)
    table.update(kinds or {})
    if kind not in table:
        raise ValueError("dimension: %r is not a declared kind (a new kind is declared by a row naming its setup)" % (kind,))
    missing = tuple(k for k in table[kind] if setup.get(k) is None)
    D = {"name": name, "kind": kind, "setup": setup, "attached": not missing, "missing": missing, "outcomes": (), "line": None}
    if missing:
        def refuse(x):
            raise ValueError("dimension: %r is not attached (its setup lacks %s), so it holds no value" % (name, list(missing)))
        D["value"] = refuse
        return D
    if kind == "two choices":
        D["line"] = line(ref, 0, 1)
        D["chosen"] = tag(1, 0, lambda x: 1 if x == 1 else 0)[0]
        D["outcomes"] = (0, 1)

        def value(x):
            if not (_is_int(x) and dot(x, (0, 1))):
                raise ValueError("dimension: a value %r is refused (two choices hold the dots 0 and 1)" % (x,))
            return x
    elif kind == "order":
        seq = tuple(setup["sequence"])
        if not seq or len(distinction(None, None, None, seq)) != len(seq):
            raise ValueError("dimension: an order is a declared sequence of different dots")
        D["outcomes"] = seq
        D["line"] = line(ref, 0, len(seq) - 1)

        def value(x):
            for i, s in enumerate(seq):
                if distinction(x, s) == 0:
                    return i
            raise ValueError("dimension: %r is not a dot of the order" % (x,))

        def no_distance(a, b):
            raise ValueError("dimension: an order has no distance; before and after are read")
        D["before"] = lambda a, b: value(a) < value(b)
        D["distance"] = no_distance
    elif kind == "line of numbers":
        measure = fractions.Fraction(str(setup["measure"]))
        if measure <= 0:
            raise ValueError("dimension: a measure is above zero")
        D["line"] = line(ref)

        def value(mark):
            u = unit(ref, figure=fractions.Fraction(str(mark)) - fractions.Fraction(str(setup["origin"])), measure=setup["measure"])
            if u["dot"] is None:
                raise ValueError("dimension: the mark %r names no dot at the measure %r" % (mark, setup["measure"]))
            return u["dot"]
    elif kind == "injective values":
        things = tuple(setup["line"])
        if len(distinction(None, None, None, things)) != len(things):
            raise ValueError("dimension: injective values hold one dot per thing")
        D["outcomes"] = things
        D["line"] = line(ref, 0, len(things) - 1) if things else line(ref)

        def value(x):
            for i, s in enumerate(things):
                if distinction(x, s) == 0:
                    return i
            raise ValueError("dimension: %r is not a thing of the line" % (x,))
    elif kind == "classes":
        measure = setup["measure"]

        def pos(mark):
            u = unit(ref, figure=mark, measure=measure)
            if u["dot"] is None:
                raise ValueError("dimension: the mark %r names no dot at the measure %r" % (mark, measure))
            return u["dot"]

        def mark_of(p):
            return str(float(fractions.Fraction(p) * fractions.Fraction(str(measure))))
        g1, g2 = pos(setup["range"][0]), pos(setup["range"][1])
        line(ref, g1, g2)
        classes = {}
        for cname, spec in setup["classes"].items():
            runs = []
            for part in (spec if isinstance(spec, list) else [spec]):
                runs.append([pos(part[0]), pos(part[1])] if isinstance(part, tuple) else [pos(part), pos(part)])
            classes[cname] = runs
        moves = []
        for p, who in {pos(m): w for m, w in (setup.get("owned") or {}).items()}.items():
            # ownership is a way of WRITING a split dot (word 10): two runs hold p as written, the lower ending at it and the upper starting at it. Each is found on
            # the runs as WRITTEN, never as already moved by another entry, so the entries in any order give the stored runs; a one-dot class is a lower or an upper too.
            every = [r for runs in classes.values() for r in runs]
            ends = sorted((r for r in every if r[1] == p), key=lambda r: r[0])
            starts = sorted((r for r in every if r[0] == p), key=lambda r: -r[1])
            if not (ends and starts) or ends[0] is starts[0]:
                raise ValueError("dimension: no two classes share the dot %s" % mark_of(p))
            moves.append((ends[0], 1, p - 1) if who == "second" else (starts[0], 0, p + 1))
        for r, side, to in moves:
            r[side] = to
        problems = []
        for cname, runs in classes.items():
            for lo, hi in runs:
                if lo < g1 or hi > g2 or lo > hi:
                    problems.append("class %s has a dot outside the range" % cname)
        twice, holes = [], []                                   # the count runs over the range whatever the first finding was: a class outside it is named AND the dots are counted
        for x in range(g1, g2 + 1):
            holders = [c for c, runs in classes.items() if any(lo <= x <= hi for lo, hi in runs)]
            n = distance(ref, holders, op="count")
            if n >= 2:
                twice.append("%s (%s)" % (mark_of(x), ", ".join(holders)))
            elif n == 0:
                holes.append(mark_of(x))
        if twice:
            problems.append("the dots %s are each in two classes" % "; ".join(twice))
        if holes:
            problems.append("the hole dots %s are in no class" % ", ".join(holes))
        if problems:
            raise ValueError("dimension: " + "; ".join(problems))
        D["classes"] = {c: tuple(tuple(r) for r in runs) for c, runs in classes.items()}
        D["range"] = (g1, g2)
        D["outcomes"] = tuple(classes)
        D["line"] = line(ref, g1, g2)

        def value(mark):
            x = pos(mark)
            holders = [c for c, runs in classes.items() if any(lo <= x <= hi for lo, hi in runs)]
            if distance(ref, holders, op="count") != 1:
                raise ValueError("dimension: the value %r is in %d classes, refused by name" % (mark, len(holders)))
            return holders[0]
    else:                                                     # a kind declared by a row: its dots are setup['dots'] when it names them
        dots_ = tuple(setup.get("dots", ()))
        D["outcomes"] = dots_

        def value(x):
            if dots_ and not dot(x, dots_):
                raise ValueError("dimension: %r is not a dot of the kind %r" % (x, kind))
            return x
    D["value"] = value
    return D


@word("W11", "time", "a dimension of the line-of-numbers kind named time with a measure, shared by every thing of one set (the set an input); time position (a line position on this line), time segment, time distance; time is the INDEX at which values are read, never a compared dimension (W15); a time value held by a thing is a value and every filter and view reads it (§9); three such dimensions are used by the rows of §8, which names them; the words of layer 1 read values at a time position on the ONE time line a world's things share, the index; only a formula that reads a ROW's time values (§8 item 7, L09, L17, K05) names which of the three [v0.16: the things that share the line are a set (W01); every entity's time as this index is said at W12]")
def time(ref, ticks, j, k, measure=_NO):
    """T = (t_i): a dimension of the line-of-numbers kind named time with a measure, shared by every thing of one set. Time is the INDEX at which
    values are read, never a dimension compared for change (W15). Returns T, the time segment (j, k), the time distance k - j and the unit."""
    if measure is _NO:                                       # not given: the measure the reference declares for the shared line
        measure = ref.measure
    T = dimension(ref, "time", "line of numbers", {"origin": 0, "measure": measure})
    if not T["attached"]:
        raise ValueError("time: a time with no measure is not attached")
    u = unit(ref)
    ts = tuple(ticks)
    if not (0 <= j <= k < len(ts)):
        raise ValueError("time: a time segment lies in the line, start first")
    for t in ts:
        T["value"](t)
    pos = tuple(T["value"](t) for t in ts)
    return {"T": T, "segment": (j, k), "distance": k - j, "unit": u, "positions": pos,
            "time_segment": line(ref, min(pos[j], pos[k]), max(pos[j], pos[k])),        # W06: the time segment, a segment of the one time line
            "time_distance": distance(ref, pos[j], pos[k])}                            # W08: the time distance, a distance between two time positions


@word("W12", "entity", "Dims(e) with the identity dimension (injective values, valued at W24); e(t)=(v_D(e,t): D in Dims(e), v given); an entity is a thing (W01) with dimensions; EVERY VALUE IS PARTIAL: a value exists only at the time positions where one was given (by W18, W20), elsewhere no value, listed, never 0; roles as names: existence E(e,t) in {0,1} OBSERVED ONLY (1 where observed there, 0 where observed not there, no value elsewhere; the first 1 is the creation, W15, never a value before it; E is the TOTAL observed existence: 0 only where every observed dimension of the thing reads absent, a 0 on some dimensions with others present a modification, not a removal); time the index; the position role Pos(e) with pos(e,t); quality Q(e) with q(e,t); the identity dimension is one quality dimension, never in a uniqueness scope (L25); names and aliases other quality dimensions; kind under a given d_K on quality tuples, a kind declared by a row naming d_K, the row a uniqueness scope attaches to; AMOUNT: a distance (W08) on a dimension (W10) whose unit (W07) is the tag on the interval chosen as the unit, named kg, m3, m/s or one day, so 5 tonnes is a value of the thing's quality dimension with the unit tonne; the COUNT of things under a scope (C11) is the amount on the counting line, unit 'one thing', a VIEW computed from the rows, counted by identity dots, never a dimension of the things counted [v0.16: E is a two-choice dimension whose values are given, W12's own input, 1 or 0 at the positions given and no value elsewhere; E total reads 0 only where every dimension with a given value reads absent; 'observed' points at W18 and W20; a kind is d_K on the quality tuples, an input, its declaring row §4 step 3; 'never in a uniqueness scope' lives at L25; the count of things under a scope is a view, §9 and R05, a pointer; Dims(e) holds attached dimensions only]; a CLASS is itself a thing, an entity whose members are nested in it by links (13), edited as an object by the OS (§5.0, §6; CC2D close :9005 (3)) [v0.34 (design/79): a dimension reads absent at t when its observation at t reports no dot (W20's negative report); a quality value is presence, never absence]")
def entity(ref, ident, dims, values, dK=None):
    """e(t) = (v_D(e, t) : D in Dims(e), v given). dims = {name: outcomes | a dimension}: 'position' the position role, 'quality' and any other
    name quality dimensions (an outcomes tuple is an order); existence and id (an injective-values dimension, a quality dimension) are added.
    values = {'E': {t: v}, 'P': ..., 'Q': ..., 'X': {t: (lo, hi) | {dim: (lo, hi)}}, name: {t: v}}: EVERY VALUE IS PARTIAL, a reader gives None
    where none was given (listed, never 0), E is 1 where observed there and 0 where observed not there, ONE value per dimension at a time.
    amount(others, scope, t) is a VIEW: the count of the things whose values lie in the scope, counted by identity dots. dK is the given
    distinction on quality that makes two entities of one kind. E IS THE TOTAL OBSERVED EXISTENCE: it reads 0 only where every observed
    dimension of the thing reads absent; a 0 reported with another dimension still present reads 1 (a modification, not a removal), and
    E_reported keeps what the observer reported. AMOUNT: amount_on(name, t) is a DISTANCE (W08) on a line-of-numbers dimension (W10) whose
    unit (W07) is the tag on the interval chosen as the unit, named by the dimension's setup ('unit': 'tonne'); the count of things under a
    scope is the amount on the counting line, whose unit is named 'one thing' (count_unit)."""
    if not dot(ident, tuple(ref.universe)):
        raise ValueError("entity: the id is not a dot of the universe")
    T = time(ref, ref.ticks, 0, len(ref.ticks) - 1)["T"]
    D = {"existence": dimension(ref, "existence", "two choices"),
         "id": dimension(ref, "id", "injective values", {"line": tuple(ref.universe)})}
    for name, spec in dims.items():
        if name in ("existence", "time", "id"):
            raise ValueError("entity: %r is a name this word already holds" % (name,))
        D[name] = spec if isinstance(spec, dict) else dimension(ref, name, "order", {"sequence": tuple(spec)})
        if not D[name]["attached"]:
            raise ValueError("entity: the dimension %r is not attached, so the entity does not gain it" % (name,))

    def reader(vals, name):
        def read(t):
            T["value"](t)
            if t not in vals:
                return None
            v = vals[t]
            if isinstance(v, (list, set, frozenset, dict)):
                raise ValueError("entity: one value per dimension at a time (%r)" % (name,))
            D[name]["value"](v)
            return v
        return read
    none = (lambda t: None)
    E_reported = reader(values.get("E", {}), "existence")
    P = reader(values.get("P", {}), "position") if "position" in D else none
    Q = reader(values.get("Q", {}), "quality") if "quality" in D else none
    more = {name: reader(values.get(name, {}), name) for name in D if name not in ("existence", "position", "quality", "id")}
    others = [k for k, n in (("P", "position"), ("Q", "quality")) if n in D] + list(more)

    def E(t):
        """The TOTAL observed existence: 0 only where every observed dimension of the thing reads absent; a 0 with another dimension present is a modification."""
        g = E_reported(t)
        if g == 0 and any(values.get(k, {}).get(t) is not None for k in others):
            return 1
        return g
    for t in ref.ticks:
        for rd in [E_reported, P, Q] + list(more.values()):
            rd(t)
    X = values.get("X", {})

    def extent(t):
        if t in X:
            return dict(X[t]) if isinstance(X[t], dict) else {"position": tuple(X[t])}
        if P(t) is not None:
            return {"position": (P(t), P(t))}
        return None
    by_dim = dict(more)
    by_dim.update({"existence": E, "position": P, "quality": Q})
    rec = {"id": ident, "T": T, "D": D, "E": E, "E_reported": E_reported, "P": P, "Q": Q, "extent": extent, "ref": ref, "names": NAMES, "dim": more, "by_dim": by_dim,
           "id_position": D["id"]["value"](ident),
           "by_name": {"existence": E, "time": lambda t: line(ref, laid=T["value"](t))["position"], "position": P, "quality": Q},
           "spec": {"ident": ident, "dims": dims, "values": values, "dK": dK},
           "listed": lambda t: tuple(sorted(n for n, rd in by_dim.items() if rd(t) is None))}

    def amount(others, scope, t):
        """The count (word 8) of the identity dots of the things whose values lie in the scope {dimension name: allowed values}."""
        counted = []
        for o in [rec] + list(others):
            if o["E"](t) == 1 and all(o["by_dim"][n](t) in allowed for n, allowed in scope.items()):
                counted.append(o["id"])
        return distance(ref, distinction(None, None, None, counted), op="count")

    def same_kind(other, t):
        return distinction(Q(t), other["Q"](t), dK) == 0

    def amount_on(name, t):
        """AMOUNT: a distance (word 8) on a line-of-numbers dimension (word 10) whose unit (word 7) is the tag on the interval chosen as the
        unit, named by the dimension's setup; 5 tonnes is the value 5 of a quality dimension whose unit is the tonne, a distance of 5 units.
        None where no value was given (listed, never 0)."""
        d = D[name]
        if d["kind"] != "line of numbers":
            raise ValueError("entity: an amount is a distance on a line of numbers; %r is a dimension of kind %r" % (name, d["kind"]))
        v = by_dim[name](t)
        if v is None:
            return None
        u = unit(ref, name=d["setup"].get("unit"))
        return {"units": distance(ref, 0, d["value"](v)), "unit": u["tag"], "measure": d["setup"]["measure"]}

    def given_at(name):
        """The time positions (line positions, W06) at which a value of the dimension `name` was given: a value exists only there."""
        return tuple(line(ref, laid=T["value"](t))["position"] for t in ref.ticks if by_dim[name](t) is not None)
    rec["amount"] = amount
    rec["amount_on"] = amount_on
    rec["given_at"] = given_at
    rec["count_unit"] = unit(ref, name="one thing")["tag"]
    rec["same_kind"] = same_kind
    return rec


# ---------------------------------------------------------------------------------------------------------------------
# 3.3 WORLDS, SITUATIONS, CHANGE
# ---------------------------------------------------------------------------------------------------------------------

@word("W13", "world", "W(e,t)=(Dims(e),Nested(e,t)), a distinction regime; nested has two sources: declared (x in Nested_decl(e,t) when a nesting link, a relationship thing (W24, family 'r') naming x as member and e as container, has E=1 at t; several links may name one x, so a thing may be in several worlds, and no dimension holds several values; no link names the root as member) and computed (box(x) inside box(e) by the box rule over the position dimensions both declare: a dimension with the same dots reads inside both ways and at the edge; UR if UR on any; else AD if AD on any; else inside if in one direction inside or same on every dimension, NS if NS or same on any else EM, the direction from the dimensions not same; else IN; all same: one box; no shared dimension: listed); NESTING IS TRANSITIVE; the union and its closure; the boundary of a box is its end dots, an entity with no extent has no boundary of its own; THE ROOT is the governed space, the OS's world; the OS's body (the holder of the writer's office) and the record R are two entities nested in it, a tunnel a world nested in it; a world is a region (C11); THE STOP: a row is in R by its line position on R's line (L10), membership by construction and never by a link; a nesting link is placed by its own container quality, in the world it names, and needs no link of its own; the body's and the record's links in the root are the creator's assertions (§4 step 5) [v0.34 (design/79): a comparison on a named axis set binds those axes only; a nesting link whose transitive closure would place a thing inside itself (a self-link, a cycle) is REFUSED BY NAME at the write; 'every world is a region' reads by its member rows, a box only on declared position dimensions]")
def world(ref, e, members, t, links=(), root=None, rows=None):
    """W(e, t) = (Dims(e), Nested(e, t)), every entity a world. Nested has TWO sources, transitive: DECLARED by nesting links (entities whose
    quality dimensions 'member' and 'container' hold two ids and whose name is 'in', E = 1 at t; several links may name one member; no link
    names `root` as member; a link is placed by its own container quality, no link of its own) and COMPUTED by the box rule over the position
    dimensions both boxes declare (the returned 'box' reads two extents). rows: the rows of the record in line order, each in it by
    construction. Returns the entity, Dims, Nested (ids), the box rule and the edges."""
    e2 = entity(e["ref"], **e["spec"])
    rebuilt = {k: dimension(ref, k, d["kind"], d["setup"]) for k, d in e2["D"].items()}
    if not all(d["attached"] for d in rebuilt.values()):
        raise RuntimeError("world: a dimension it declares is not attached")
    dims = tuple(sorted(rebuilt)) + ("time",)
    at = time(ref, ref.ticks, 0, len(ref.ticks) - 1)["T"]["value"](t)        # W11: the world is read at a time position of the one time line

    def box(A, B):
        """The box rule: word 9 on each position dimension both boxes declare (the same dots both ways); a one-dot side on any shared dimension makes the
        answer REFUSED, whatever the other dimensions read (word 9 refuses a one-dot side, AWIG-CC2F), and a refused pair is in no nesting."""
        if not A or not B:
            return None
        shared = [name for name in A if name in B]
        if not shared:
            return None
        reads = []
        for name in shared:
            r = _box_side(A[name], B[name])
            reads.append(r if r is not None else nested(ref, A[name], B[name]))
        if "REFUSED" in reads:
            return "REFUSED"
        if "UR" in reads:
            return "UR"
        if "AD" in reads:
            return "AD"
        if all(r == "SAME" for r in reads):
            return "ONE"
        if all(r in ("SAME", "NS", "EM") for r in reads):
            return "NS" if any(r in ("NS", "SAME") for r in reads) else "EM"
        if all(r in ("SAME", "NSi", "EMi") for r in reads):
            return "NSi" if any(r in ("NSi", "SAME") for r in reads) else "EMi"
        return "IN"
    nodes = {}
    for m in members:                                                      # C07: a member given twice is read once; two members of one id that read differently are two things under one id
        if m["id"] == e2["id"]:                                            # NOTE[CC2J] (mtr :9475, option A): a member with the world's own id; the world itself in a member list is read once as the world (never its own member, no refusal, no replacement); another thing under the id is two things under one id
            if _reads(m) != _reads(e2):
                raise ValueError("world: a member of the world's own id %r holds different values from the world; two different things are never one id" % (m["id"],))
            continue
        if m["id"] in nodes and nodes[m["id"]] is not m and _reads(nodes[m["id"]]) != _reads(m):
            raise ValueError("world: two members of the one id %r hold different values; two different things are never one id" % (m["id"],))
        nodes[m["id"]] = m
    nodes[e2["id"]] = e2
    edges = set()
    inward = {}                                                            # NOTE[CC2J] (archi U-W13-1 :9376): member -> [(container, link id)] of the links in force, for the walk that refuses a closure nesting a thing in itself
    for lk in links:
        if lk["E"](t) == 1 and lk["dim"]["name"](t) == "in":
            member, container = lk["dim"]["member"](t), lk["dim"]["container"](t)
            if root is not None and member == root:
                raise ValueError("world: no link names the root as member")
            if member == container:                                        # NOTE[CC2J] (design/79 v0.34, at the write): W03 reads two different dots; a LINK naming one thing as both member and container, the world as its own member included, places it inside itself
                raise ValueError("world: the nesting link %r places %r inside itself" % (lk["id"], member))
            inward.setdefault(member, []).append((container, lk["id"]))
            for a_, b_ in ((member, container), (lk["id"], container)):
                if a_ != b_:                                               # W03: a link names two different dots, the member chosen first
                    edges.add(tag(a_, b_, lambda x, chosen=a_: 1 if x == chosen else 0))
    for first in sorted(inward):                                           # a closure that returns to its start is a cycle: walked over the link ids, refused with the thing and the links
        stack, seen = [(first, ())], set()
        for _ in range(sum(len(v) for v in inward.values()) + 2):          # NOTE[CC2J]: each container is pushed once, so a walk over N links pops at most N + 1 times: bounded, no while
            if not stack:
                break
            at_, trail = stack.pop()
            for container, lid in sorted(inward.get(at_, ())):
                if container == first:
                    ring = trail + ((at_, container, lid),)
                    raise ValueError("world: the nesting links %s place %r inside itself (%s)" % (", ".join(sorted(x[2] for x in ring)), first,
                                                                                              "; ".join("%s in %s by %s" % x for x in ring)))
                if container not in seen:
                    seen.add(container)
                    stack.append((container, trail + ((at_, container, lid),)))
    for a in nodes:
        for b in nodes:
            if a != b and nodes[a]["E"](t) == 1 and nodes[b]["E"](t) == 1 and box(nodes[a]["extent"](t), nodes[b]["extent"](t)) in ("NS", "EM"):
                edges.add((a, b))
    row_positions = {}
    for rid in (rows or ()):
        row_positions[rid] = line(ref, laid=len(row_positions) + 1)["position"]     # W06: a row is in R by its line position on R's line, the first position 1
        edges.add((rid, e2["id"]))
    inside = {a for (a, b) in edges if b == e2["id"]}
    for _ in range(len(edges) + 1):
        grow = {a for (a, b) in edges if b in inside}
        if grow <= inside:
            break
        inside |= grow
    inside.discard(e2["id"])
    return {"entity": e2, "Dims": dims, "Nested": tuple(sorted(inside)), "t": t, "at": at, "box": box, "edges": frozenset(edges), "row_positions": row_positions}


@word("W14", "situation", "Sit(Es,Ds,t)={(e,D,v_D(e,t)): e in Es, D in Ds and in Dims(e), v given}, a scope read on the values; lawful with one entity's existence value; the situation of a world: its nested things on every dimension; a situation is a point in the space of Ds and a class of situations a region there (C11, §5.0); the observed situation is defined at W20, not called here [v0.34 (design/79): the point's axes are the cells' (thing, dimension) pairs (C19)]")
def situation(ref, Es, Ds, t, W=None, members=(), links=()):
    """Sit(Es, Ds, t) = {(e, D, v_D(e, t)) : e in Es, D in Ds and in Dims(e), v given}. Lawful when it holds at least one entity's existence
    value. With W: the situation of a world, Es = Nested(W, t) and W. Returns a frozenset of (id, dimension, value)."""
    time(ref, ref.ticks, 0, len(ref.ticks) - 1)["T"]["value"](t)
    if W is not None:
        w = world(ref, W, members, t, links)
        by_id = {m["id"]: m for m in members}
        Es = [by_id[i] for i in w["Nested"] if i in by_id] + [w["entity"]]
    triples = set()
    for e in Es:
        e2 = entity(e["ref"], **e["spec"])
        for name in Ds:
            if name in e2["D"] and name != "time":
                dimension(ref, name, e2["D"][name]["kind"], e2["D"][name]["setup"])
                v = _read(e2, name, t)
                if v is not None:
                    triples.add((e2["id"], name, v))
    if not any(x[1] == "existence" for x in triples):
        raise ValueError("situation: lawful with at least one entity's existence value")
    return frozenset(triples)


@word("W15", "change", "Delta(e,D,t1,t2)=[v_D(e,t1)!=v_D(e,t2)] for D other than time, the inequality d=1 on the dimension's dots, defined when both values exist; an absent value makes the change undefined and listed, never 0; over a segment: changed(e,D,S)=[Delta=1 for some two time positions of S with values], so a thing that moves and returns changed; creation = the first value 1 of E (no value before it), de-existence = a 0 after a 1, observed only when every observed dimension of the thing reads absent (W12); a thing removed and the exact same thing re-created keeps its identity (W24) and E records 1 to 0 to 1, a change and never a second birth; movement (D in Pos), modification (D in Q); stationary = changed 0 on every position dimension over the segment; static = changed 0 on every dimension but time; SCOT's resource is a static thing [v0.16: E 1 to 0 to 1 is a change of the same thing (W01), never a second birth; the id's keeping is W24's] [v0.34 (design/79): the creation, the first observed value, is its own clause (W16), never a changed pair]")
def change(ref, e, D, t1, t2):
    """Delta(e, D, t1, t2) = [v_D(e, t1) != v_D(e, t2)] for D other than time (the inequality d = 1 on the dimension's dots), defined when both
    values exist: an absent value makes it undefined (delta None, the absent listed), never 0. CREATION is the first value 1 of E, with no
    value before it; DE-EXISTENCE a 0 after a 1, observed only when every observed dimension of the thing reads absent (word 12); a thing
    removed and the exact same thing re-created is a RE-CREATION, E 1 to 0 to 1, never a second birth; movement is a change of position,
    modification of any other dimension. 'changed' reads the
    segment S(t1, t2): 1 when two time positions of it with values differ, or the creation lies in it. 'stationary' and 'static' follow."""
    e2 = entity(e["ref"], **e["spec"])
    Tm = time(ref, ref.ticks, 0, len(ref.ticks) - 1)["T"]
    if D == "time":
        raise ValueError("change: time is the index at which values are read, never a dimension compared")
    if D not in e2["D"]:
        raise ValueError("change: %r is not a dimension of the entity" % (D,))
    Dd = dimension(ref, D, e2["D"][D]["kind"], e2["D"][D]["setup"])
    if not Tm["value"](t1) < Tm["value"](t2):
        raise ValueError("change: two times, the first earlier")

    def differs(a, b):
        return distinction(Dd["value"](a), Dd["value"](b)) == 1
    v1, v2 = _read(e2, D, t1), _read(e2, D, t2)
    S = line(ref, Tm["value"](t1), Tm["value"](t2))                       # W06: the segment S(t1, t2) of the time line
    seg = [t for t in ref.ticks if S["start"] <= Tm["value"](t) <= S["stop"]]
    vals = [_read(e2, D, t) for t in seg if _read(e2, D, t) is not None]
    changed = 1 if any(differs(a, b) for a in vals for b in vals) else (0 if len(vals) >= 2 else None)
    out = {"kind": D, "from": v1, "to": v2, "delta": None, "case": None, "listed": tuple(n for n, v in (("t1", v1), ("t2", v2)) if v is None),
           "changed": changed, "segment": (S["start"], S["stop"])}
    if D == "existence":
        ones = [t for t in ref.ticks if e2["E"](t) == 1]
        first = min(ones, key=lambda t: Tm["value"](t)) if ones else None
        if first is not None and Tm["value"](t1) < Tm["value"](first) <= Tm["value"](t2):
            out.update(delta=1, case="creation", changed=1)
        elif v1 is not None and v2 is not None:
            out["delta"] = 1 if differs(v1, v2) else 0
            if (v1, v2) == (1, 0):
                out["case"] = "de-existence"          # E is the total observed existence (W12): this 0 is every observed dimension absent
            elif (v1, v2) == (0, 1):
                out["case"] = "re-creation"           # the exact same thing back on its one id: E 1 to 0 to 1, a change and never a second birth (W24)
            elif (e2["E_reported"](t1), e2["E_reported"](t2)) == (1, 0):
                out["case"] = "modification"          # a 0 reported with other dimensions present is a modification, not a removal (W12)
    elif v1 is not None and v2 is not None:
        out["delta"] = 1 if differs(v1, v2) else 0
        out["case"] = ("movement" if out["delta"] else "stationary") if D == "position" else ("modification" if out["delta"] else None)
    return out


@word("W16", "happening", "H(W,t1,t2)={(e,D): e in Nested(W,t) or e=W for some t in S(t1,t2), changed(e,D,S(t1,t2))=1}; membership at any time of the segment, so a thing born and gone inside it is in H; a creation inside W is (e,E) in H; carries S(t1,t2) [v0.34 (design/79): (e,E) is in H when e's first observed value lies inside the segment, whether or not two unequal values exist; H is a projection of the rows between the ends, which stay in the record]")
def happening(ref, W, members, t1, t2, links=()):
    """H(W, t1, t2) = {(e, D) : e in Nested(W, t) or e = W for some t in S(t1, t2), changed(e, D, S(t1, t2)) = 1}. Membership is read at ANY
    time of the segment, so a thing born and gone inside it is in H; a creation inside W is (e, E) in H."""
    Tm = time(ref, ref.ticks, 0, len(ref.ticks) - 1)["T"]
    seg = line(ref, Tm["value"](t1), Tm["value"](t2))
    pts = [t for t in ref.ticks if seg["start"] <= Tm["value"](t) <= seg["stop"]]
    by_id = {m["id"]: m for m in members}
    by_id[W["id"]] = W
    cand = {W["id"]}
    for t in pts:
        cand |= set(world(ref, W, members, t, links)["Nested"])
    H = set()
    for eid in sorted(cand):
        e = by_id.get(eid)
        if e is None:
            continue
        for name in e["D"]:
            if name not in ("time", "id") and change(ref, e, name, t1, t2)["changed"] == 1:
                H.add((eid, name))
    return frozenset(H)


@word("W17", "crossing", 'in(e,W,t)=[e in Nested(W,t)]; input to W: 0 to 1 with E(e,t-u)=1; output of W: 1 to 0 with E(e,t)=1; nesting transitive, one movement is a crossing of every world whose nesting of e changed, read per world; sources = the worlds e left at t, targets = the worlds it entered, sets; outputs(e,t1,t2)={(x,t): in(x,e,t-u)=1, in(x,e,t)=0, E(x,t)=1, t1 before t, t before or same as t2} [v0.34 (design/79): the root (R16) stands in every target set when no other world does; an undefined E leaves the crossing undefined and listed]')
def crossing(ref, W, e, t, members=(), links=(), span=None, worlds=(), root=None):
    """in(e, W, t) = [e in Nested(W, t)]. An INPUT to W at t: in goes 0 to 1 with E(e, t - u) = 1 (a creation is not an input); an OUTPUT of W:
    in goes 1 to 0 with E(e, t) = 1. Nesting is transitive, so one movement is a crossing of every world whose nesting of e changed: 'left'
    and 'entered' list those worlds (W and `worlds`). span=(t1, t2): outputs(W, t1, t2) = {(x, t) : in(x, W, t - u) = 1, in(x, W, t) = 0,
    E(x, t) = 1, t1 before t, t before or the same as t2}, x over `members`.
    AWIG-CC2L (design/79 v0.34): `root` is a plain input, the id of the root (R16), as world() takes its own. When the thing crosses and enters no other world, the root
    stands in 'entered'; when it leaves no other world, the root stands in 'left'; so neither set of a crossing is empty. An existence that is undefined at either time
    position (and is no creation) leaves the crossing 'undefined', with the positions listed under 'listed': never read as a 1 or a 0, never a silent None."""
    Tm = time(ref, ref.ticks, 0, len(ref.ticks) - 1)["T"]
    e2 = entity(e["ref"], **e["spec"])
    Tm["value"](t)
    back = t + line(ref, laid=-1)["position"]
    pool = {m["id"]: m for m in members}
    pool[e2["id"]] = e2

    def inn(Wx, x, tt):
        return 1 if x["id"] in world(ref, Wx, list(pool.values()), tt, links)["Nested"] else 0
    before, now = inn(W, e2, back), inn(W, e2, t)
    created = change(ref, e2, "existence", back, t)["case"] == "creation"
    listed = tuple(("existence", p) for p, v in ((back, e2["E"](back)), (t, e2["E"](t))) if v is None)      # NOTE[CC2L]: the positions where E is undefined
    kind = None
    if listed and not created:
        kind = "undefined"                                                 # NOTE[CC2L]: an undefined E leaves the crossing undefined and listed; a creation is its own clause (W15, W16)
    elif (before, now) == (0, 1) and e2["E"](back) == 1 and not created:
        kind = "input"
    elif (before, now) == (1, 0) and e2["E"](t) == 1:
        kind = "output"
    left, entered = [], []
    for w in [W] + list(worlds):
        pair = (inn(w, e2, back), inn(w, e2, t))
        if pair == (1, 0):
            left.append(w["id"])
        elif pair == (0, 1):
            entered.append(w["id"])
    if root is not None and kind != "undefined" and (left or entered):      # NOTE[CC2L] (archi U-W17-1): the root stands in a source or target set no other world fills
        if not entered:
            entered.append(root)
        if not left:
            left.append(root)
    outputs = None
    if span is not None:
        out = set()
        for x in members:
            for tt in ref.ticks:
                if span[0] < tt <= span[1]:
                    xb = tt + line(ref, laid=-1)["position"]
                    if inn(W, x, xb) == 1 and inn(W, x, tt) == 0 and x["E"](tt) == 1:
                        out.add((x["id"], tt))
        outputs = frozenset(out)
    return {"in": (before, now), "crossing": kind, "left": tuple(left), "entered": tuple(entered), "outputs": outputs, "listed": listed}


# ---------------------------------------------------------------------------------------------------------------------
# 3.4 REPRESENTATION, INTERACTION, OBSERVATION, ACTOR
# ---------------------------------------------------------------------------------------------------------------------

@word("W18", "representation", "r=(e,D,t,v), an entity whose four quality dimensions (injective values over things, dimensions, time positions, values) hold the thing it stands for, the dimension, the time and the value AS ITS HOLDER READ IT; created at or after t; held by o = nested in o, a thing never holding itself; whether v is e's value at t is never known, only read: two holders may hold different values for one (e,D,t); e may change later and r does not; two equal on (e,D,t,v) are two things under the distinction (W01), two ranks in a record (W24); e need not exist in any record before r [v0.34 (design/79): content(r) = (e,D,t,v), r an entity whose four cells hold them; two equal contents are two things (L12)]")
def representation(ref, e, D, t, v, holder, r_extent, tc=None, ident=None):
    """r = (e, D, t, v): an entity whose quality dimensions hold the thing it stands for, the dimension, the time position and the value AS ITS
    HOLDER READ IT. It is created at tc (at or after t; no value of existence before it) and HELD by `holder`, that is nested in it by the box
    rule, a thing never holding itself. Whether v is e's value at t is never known, only read. Two equal on (e, D, t, v) are two things, told apart by the IDENTITY
    their caller gives (`ident`): AWIG-CC2L, a representation given none is refused by name and nothing is minted from its content."""
    if ident is None or ident == "":                                      # NOTE[CC2L] (archi :9311 (3), way A as for observation): no content-keyed default; the identity is the caller's
        raise ValueError("representation: a representation needs its identity")
    e2 = entity(e["ref"], **e["spec"])
    if D == "time" or D not in e2["D"]:
        raise ValueError("representation: %r is not a dimension of the thing" % (D,))
    e2["D"][D]["value"](v)
    tv = e2["T"]["value"]
    tc = t if tc is None else tc
    if tv(tc) < tv(t):
        raise ValueError("representation: it is created at or after t")
    rid = ident
    if distinction(rid, holder["id"]) == 0:
        raise ValueError("representation: a thing never holds itself")
    rx = tuple(r_extent)
    wide = tuple(ref.universe) + (() if rid in ref.universe else (rid,))
    carrier = entity(ref._replace(universe=wide), rid,
                     {"position": holder["D"]["position"]["outcomes"], "quality": (v,), "stands_for": (e2["id"],), "dimension": (D,),
                      "time_position": tuple(ref.ticks)},
                     {"E": {x: 1 for x in ref.ticks if tv(x) >= tv(tc)}, "P": {x: rx[0] for x in ref.ticks if tv(x) >= tv(tc)},
                      "Q": {x: v for x in ref.ticks if tv(x) >= tv(tc)}, "X": {x: {"position": rx} for x in ref.ticks if tv(x) >= tv(tc)},
                      "stands_for": {tc: e2["id"]}, "dimension": {tc: D}, "time_position": {tc: t}})
    if carrier["id"] not in world(ref, holder, [carrier], tc)["Nested"]:
        raise ValueError("representation: it is not nested in its holder")
    created, earlier = None, [x for x in ref.ticks if tv(x) < tv(tc)]
    if earlier:                                                          # W15: its creation is the first value 1 of E, with no value before it
        created = change(ref, carrier, "existence", max(earlier, key=tv), tc)["case"]
        if created != "creation":
            raise RuntimeError("representation: a representation is a creation at tc, with no value of existence before it")
    return {"id": rid, "e": e2["id"], "of": e2, "D": D, "t": t, "v": v, "holder": holder["id"], "created": tc, "extent": rx, "entity": carrier,
            "creation": created}


@word("W19", "interaction", "read in a declared world W: Part_0 = the entities that changed in H, the representations created inside W during the segment taken out and for each its holder and the thing it stands for put in; Part(H) = Part_0 and every entity that crossed into or out of a member of Part_0 during the segment; interaction(H)=[|Part(H)|>=2]; a persistent coupling is the owner's open case [v0.34 (design/79): an observation of a thing OTHER THAN THE OBSERVER is an interaction; self-observation is one participant and no interaction; interaction(H) reads co-participation in the declared world W]")
def interaction(ref, W, members, t1, t2, reps=(), links=()):
    """interaction(H) = [|Part(H)| >= 2] for the happening H(W, t1, t2) read in the declared world W. Part_0 = the entities that changed in H,
    the representations created inside W during the segment TAKEN OUT and, for each, its holder and the thing it stands for PUT IN; Part(H)
    adds every entity that crossed into or out of a member of Part_0. reps = representation arguments (e, D, t, v, holder, extent[, tc])."""
    H = happening(ref, W, members, t1, t2, links)
    tv = W["T"]["value"]
    pool = {m["id"]: m for m in members}
    pool[W["id"]] = W
    part0 = {eid for (eid, _d) in H}
    made = []
    for spec in reps:
        r = representation(ref, *spec)
        made.append(r)
        pool.setdefault(spec[0]["id"], spec[0])
        pool.setdefault(spec[4]["id"], spec[4])
        if tv(t1) <= tv(r["created"]) <= tv(t2) and crossing(ref, W, r["entity"], r["created"], list(pool.values()) + [r["entity"]], links)["in"][1] == 1:
            part0.discard(r["entity"]["id"])
            part0 |= {r["holder"], r["e"]}
    part = set(part0)
    for x in sorted(pool):
        if x in part0:
            continue
        for y in sorted(part0):
            for tt in ref.ticks:
                if tv(t1) < tv(tt) <= tv(t2) and y in pool and crossing(ref, pool[y], pool[x], tt, list(pool.values()), links)["crossing"] in ("input", "output"):
                    part.add(x)
    n = distance(ref, sorted(part), op="count")
    return {"interaction": n >= 2, "participants": tuple(sorted(part)), "part0": tuple(sorted(part0)), "H": H, "reps": tuple(made)}


@word("W20", "observation", "obs(o,d_obs,t)={r_D=(e,D,t,v_D) created by o inside o at or after t: D in d_obs}, all standing for one thing e, the thing the observation is of, not known before; lawful when d_obs holds E: existence alone is lawful, E=0 is lawful and a row (L11), 'not observed' is neither; one e, never a view of many; the set is an entity, the observed situation Sit({e},d_obs,t) as o holds it; e may be static or a representation; a device observes at the boundary and creates its report after the occurrence (L16); an interaction (W19); an act when o is an actor (W23) [v0.34/v0.35 (design/79): the set is read as one thing by the act that created it (W23); each observation's representations take their identity from the caller (W24), none given refused by name; two members of one id in a world refused where their values differ, equal content under one identity one thing (C07)]")
def observation(ref, W, members, o, d_obs, e, t, r_extent, t1=None, tc=None, report=None, links=(), ident=None):
    """obs(o, d_obs, t) = {r_D : D in d_obs}: the representations created by the observer o inside o, at or after t, all standing for ONE thing
    e. Lawful when d_obs holds existence: existence alone is lawful, E = 0 is lawful and a row, 'not observed' is neither. `report` is the
    supplied device report {dimension: value}, kept as reported, true or not. The set is itself an entity: the observed situation Sit({e},
    d_obs, t) as o holds it. An observation is an interaction (word 19); e may be static. AWIG-CC2H: the identity of the observation is GIVEN BY ITS
    CALLER (`ident`, as representation() takes its own), never made from its content: two observations given two identities are two things, an
    observation given none is refused by name, and nothing is minted. Each representation of it takes the identity '<ident>:<dimension>'."""
    if ident is None or ident == "":
        raise ValueError("observation: an observation needs its identity")
    if "existence" not in d_obs:
        raise ValueError("observation: lawful when d_obs holds E")
    e2 = entity(e["ref"], **e["spec"])
    tc = t if tc is None else tc
    t1 = t if t1 is None else t1
    specs, held_values = [], {}
    for name in d_obs:
        v = (report or {}).get(name, _read(e2, name, t))
        if v is None:
            raise ValueError("observation: nothing observed on %r at t, which is neither 1 nor 0" % (name,))
        specs.append((e2, name, t, v, o, r_extent, tc, "%s:%s" % (ident, name)))
        key = {"existence": "E", "position": "P", "quality": "Q"}.get(name, name)
        held_values[key] = {**e2["spec"]["values"].get(key, {}), t: v}
    reps = [representation(ref, *s) for s in specs]
    if distinction(len({r["e"] for r in reps}), 1) != 0:
        raise ValueError("observation: one thing, never a view of many")
    held = entity(e["ref"], e2["id"], e2["spec"]["dims"], {**e2["spec"]["values"], **held_values}, e2["spec"]["dK"])
    sit = situation(ref, [held], d_obs, t)
    I = interaction(ref, W, members, t1, tc, specs, links)
    sid = ident
    wide = tuple(ref.universe) + (() if sid in ref.universe else (sid,))
    tv = e2["T"]["value"]
    qual = tuple(sorted(sit, key=repr))                    # the situation as ONE quality value of the set entity
    sset = entity(ref._replace(universe=wide), sid, {"position": o["D"]["position"]["outcomes"], "quality": (qual,)},
                  {"E": {x: 1 for x in ref.ticks if tv(x) >= tv(tc)}, "P": {x: r_extent[0] for x in ref.ticks if tv(x) >= tv(tc)},
                   "Q": {x: qual for x in ref.ticks if tv(x) >= tv(tc)}, "X": {x: {"position": tuple(r_extent)} for x in ref.ticks if tv(x) >= tv(tc)}})
    return {"id": sid, "reps": tuple(reps), "situation": sit, "entity": sset, "interaction": I, "static": e2["id"] not in {x for (x, _d) in I["H"]},
            "specs": tuple(specs)}


@word("W21", "recording", "rec(r,V)=r', the same (e,D,t,v), created inside the world V by its holder o, a different thing from r; a creation inside V, never a crossing into it; every row of the record is a recording of one observed situation, one value; the record is the one V named R in §5 [v0.16: 'every row of the record' is a pointer to §5; the record enters only as V]")
def recording(ref, r, V, o, new_ident, r_extent, tc, members=(), links=()):
    """rec(r, V) = r': the same (e, D, t, v), created inside the world V by its holder o, a different thing from r. A recording is a CREATION
    inside V, never a crossing into it: nothing moves into V from outside."""
    if new_ident == r["id"]:
        raise ValueError("recording: the copy takes a new id")
    if V["id"] not in world(ref, o, list(members) + [V], tc, links)["Nested"]:
        raise ValueError("recording: V is not a world o holds")
    r2 = representation(ref, r["of"], r["D"], r["t"], r["v"], V, r_extent, tc, new_ident)
    if change(ref, r2["entity"], "existence", tc - 1, tc)["case"] != "creation":
        raise RuntimeError("recording: a recording is a creation inside V, never a crossing")
    if r2["id"] not in world(ref, V, [r2["entity"]], tc, links)["Nested"]:
        raise RuntimeError("recording: the copy is not inside V")
    crossed = crossing(ref, V, r2["entity"], tc, [r2["entity"]], links)["crossing"]         # W17: the copy enters V by no crossing
    if crossed is not None:
        raise RuntimeError("recording: a recording is a creation inside V, never a crossing")
    r2.update(by=o["id"], of_r=r["id"], crossing=crossed)
    return r2


@word("W22", "actor", "actor(e,d_obs,t0,t1)=[info(e) changed over S(t0,t1): a representation created in it or one held modified] and [changed(e,D,S(t0,t1))=0 for every D in d_obs] and [outputs(e,t1,t_end) not empty for some t_end after t1]; info(e,t) the representations nested in e; the owner's test the change of the whole of its information, an opaque store by its hash; the thermostat the owner's open case [v0.34 (design/79): 'one held modified' reads 'a new one held' (W18); the hash comparison is a report-level quick check (L22)]")
def actor(ref, e, W, d_obs, t0, t1, t_end, members=(), obs=(), reps=(), held=(), links=()):
    """actor(e, d_obs, t0, t1) = [info(e) changed over S(t0, t1): a representation created in it, or one held modified] and [changed(e, D,
    S(t0, t1)) = 0 for every D in d_obs] and [outputs(e, t1, t_end) is not empty]. info(e, t) = the representations nested in e at t: those
    made by the observations e makes (obs: dicts e, t, extent, ident (the observation's own identity, none given refused by name), and optionally d_obs, t1, tc, report: the dimensions that observation reads) and the given reps (representation arguments); `held` are things held
    in e whose quality change counts as information modified."""
    tv = e["T"]["value"]
    if not tv(t0) < tv(t1) < tv(t_end):
        raise ValueError("actor: t_0 before t_1 before t_end")
    seg = line(ref, tv(t0), tv(t1))                                       # W06: the segment S(t0, t1) the actor is read over
    pool = list(members) + [e]
    made = [observation(ref, W, pool, e, ob.get("d_obs", ("existence",)), ob["e"], ob["t"], ob["extent"], ob.get("t1"), ob.get("tc"), ob.get("report"), links, ob.get("ident")) for ob in obs]
    carriers = [r["entity"] for m in made for r in m["reps"]] + [representation(ref, *s)["entity"] for s in reps]

    def info(tt):
        return frozenset(world(ref, e, carriers, tt, links)["Nested"]) if carriers else frozenset()
    modified = any(change(ref, h, "quality", t0, t1)["changed"] == 1 for h in held)
    info_changed = info(t0) != info(t1) or modified
    rest = {name: change(ref, e, name, t0, t1)["changed"] for name in d_obs}
    outputs = crossing(ref, e, e, t_end, list(members), links, span=(t1, t_end))["outputs"]
    ok = info_changed and all(v == 0 for v in rest.values()) and bool(outputs)
    return {"actor": ok, "info_changed": info_changed, "info": (info(t0), info(t1)), "rest": rest, "outputs": outputs, "observations": tuple(made),
            "segment": (seg["start"], seg["stop"])}


@word("W23", "act", "act(e,x,t)=[actor(e,d_obs,t0,t1)=1 for some t0 before t1 before t] and [(x,t) in outputs(e,t-u,t) or x created at t inside e, or inside a world e holds, from a representation in info(e,t-u)]: an actor's output or an actor's creation inside itself or a world it holds; an observation by an actor and the writer's recording are acts; action = a class of acts under a given d_f, the operation at layer 3, where the d_obs an actor is read under is declared (§6); SCOT's action is the act of clause one [v0.34 (design/79): an observation by a thing recognised as an actor before t (W22) or asserted one (L21) is an act]")
def act(ref, e, x, t, d_obs, t0, t1, W, members=(), obs=(), reps=(), held=(), links=(), how="output", f=None, kinds=(), d_f=None, record=None):
    """act(e, x, t) = [actor(e, d_obs, t0, t1) = 1 for some t0 before t1 before t] and [(x, t) in outputs(e, t - u, t), or x was created at t
    inside e (how='observation': x is the observation obs[-1] e makes) or inside a world e holds (how='recording': record = (r, V, new_id,
    extent) and x is the copy)]. An output with no actor is no act. `f` is the kind of the act: the action is the class of acts under the given
    distinction d_f, 'same_action' lists those of `kinds`."""
    a = actor(ref, e, W, d_obs, t0, t1, t, members, obs, reps, held, links)
    if not a["actor"]:
        raise ValueError("act: no actor, no act")
    Tm = time(ref, ref.ticks, 0, len(ref.ticks) - 1)["T"]                # W11: the three time positions of the act
    times = (Tm["value"](t0), Tm["value"](t1), Tm["value"](t))
    seg = line(ref, times[0], times[1])                                  # W06: the segment S(t0, t1) before the act
    source = None
    pool = list(members) + [e]
    if how == "output":
        out = crossing(ref, e, x, t, list(members), links, span=(t - 1, t))["outputs"]
        if (x["id"], t) not in out:
            raise ValueError("act: no output of e at t")
        if x["id"] in world(ref, e, pool + [x], t, links)["Nested"]:
            raise ValueError("act: the thing is still inside e")
        made = None
    elif how == "observation":
        made = observation(ref, W, pool, e, obs[-1].get("d_obs", ("existence",)), obs[-1]["e"], obs[-1]["t"], obs[-1]["extent"], obs[-1].get("t1"),
                           obs[-1].get("tc"), obs[-1].get("report"), links, obs[-1].get("ident"))
        if e["id"] not in made["interaction"]["participants"]:
            raise ValueError("act: the observation made no creation inside e")
    elif how == "recording":
        r, V, new_id, ext = record
        held_by = {m["id"]: m for m in pool}
        if r["holder"] not in held_by:
            raise ValueError("act: the representation recorded is held by a thing out of reach")
        source = representation(ref, r["of"], r["D"], r["t"], r["v"], held_by[r["holder"]], r["extent"], r["created"], r["id"])    # W18: the source, as its holder read it
        if source["id"] != r["id"]:
            raise RuntimeError("act: the source representation is not the one W18 makes from its parts")
        made = recording(ref, r, V, e, new_id, ext, t, pool, links)
    else:
        raise ValueError("act: how is output, observation or recording")
    same = tuple(k for k in kinds if distinction(f, k, d_f) == 0)
    case = None
    if made is not None:                                                 # W15: a thing created inside e is a creation, E with no value before it
        tcm = made["created"] if how == "recording" else made["reps"][0]["created"]
        earlier = [x for x in ref.ticks if Tm["value"](x) < Tm["value"](tcm)]
        if earlier:
            case = change(ref, made["entity"], "existence", max(earlier, key=Tm["value"]), tcm)["case"]
    return {"act": True, "how": how, "actor": a, "made": made, "same_action": same, "times": times, "segment": (seg["start"], seg["stop"]),
            "created": case, "source": source["id"] if source else None}


@word("W24", "identity", "in a world V where things are recorded: each family has its own identity dimension (injective values) whose line is the counting line of that family's births in V; birth(e) = the first representation in V standing for (e,E,·,1); the rank n(e) = the count of the family's births up to and including birth(e), the first rank 1; id(e)=(family(e), n(e)); families: a row (a representation recorded in V) in two families by era, 'z' before the oath row and 'y' after; an item 'i', not a row and not a relationship; a relationship 'r', a thing whose qualities are two or more identity values and a declared name (a nesting link is one); a row births a thing of another family and is never that thing; a row is born by its own creation, the recorder's observation of it; a thing is born once: the exact same thing removed and re-created keeps its id, E going 1 to 0 to 1 (W15, L25); injective within a family by rank, across by dimension; never a time; an alias a name in a quality dimension; the family letter a mark of the written form, no work in any rule; R and the root asserted (§4); a thing never recorded has no identity in R and is two from any other by W01 alone, listed [v0.16: 'row' and 'record' are pointers; the era split of the row family (before or after the oath row) is read at L06 and A08; identity here is the rank on the family's counting line in V]")
def identity(ref, V, specs, e, family, oath=None, row=None, written=False, detail=False):
    """id(e) = (family(e), n(e)): in the world V where things are recorded, each family has its own identity dimension whose line is the counting
    line of the family's births; birth(e) = the first representation in V standing for (e, E, ., 1); the rank n(e) = the count of the family's
    births up to and including birth(e), the first rank 1. specs = ((new_id, representation arguments, extent, tc), ..) in line order: each a
    row, the recording of one representation in V. Rows are two families by era, 'z' before the oath row (index `oath`) and 'y' after; row=k
    asks a ROW's identity (its count among its era's rows, never its line position). Items 'i' and relationships 'r' by their births.
    written=True gives the written form such as i/03. AWIG-CC2E: the id is W03's tagged pair (family, rank), the family chosen first; the rank
    is the line position (W06) of the last filled slot of the family's counting line; detail=True returns a dict: the id, the rank's line
    position, the time position (W11) of each birth row, whether the thing was removed and re-created (W15, one id kept) and, for a row, the
    recorder's observation of it (W20)."""
    rows = []
    for new_id, rs, rx, rtc in specs:
        r = representation(ref, *rs)
        rows.append(recording(ref, r, V, rs[4], new_id, rx, rtc))
    if len(distinction(None, None, None, [r["id"] for r in rows])) != len(rows):
        raise ValueError("identity: two rows are one thing")
    Tm = time(ref, ref.ticks, 0, len(ref.ticks) - 1)["T"]
    births = {}
    for r in rows:
        if r["D"] == "existence" and r["v"] == 1 and r["e"] not in births:
            births[r["e"]] = r
    born_at = {b: Tm["value"](r["created"]) for b, r in births.items()}      # W11: the time position of each birth row (a time is never the id)
    recreated, seen = False, None
    if row is not None:
        o_row, rs_row = specs[row][1][4], rows[row]
        before = [x for x in ref.ticks if Tm["value"](x) < Tm["value"](rs_row["created"])]
        if before:                                                               # an observation of a creation reads the change from the tick before it
            seen = observation(ref, V, [rs_row["entity"]], o_row, ("existence",), rs_row["entity"], rs_row["created"], rs_row["extent"],
                               t1=max(before, key=Tm["value"]), report={"existence": 1}, ident="obs:%s" % rows[row]["id"])["id"]      # W20: a row is born by its own creation, the recorder's observation of it, under the identity the row's own given id makes
    if row is not None:
        era = "z" if (oath is None or row < oath) else "y"
        same_era = [i for i in range(len(rows)) if ("z" if (oath is None or i < oath) else "y") == era and i <= row]
        fam, rank = era, distance(ref, same_era, op="count")
        ident = dimension(ref, "id/" + fam, "injective values", {"line": tuple(r["id"] for r in rows)})
        ident["value"](rows[row]["id"])
    else:
        e2 = entity(e["ref"], **e["spec"])
        born = list(births)
        if e2["id"] not in born:
            raise ValueError("identity: the record holds no birth row of this entity")
        fam_of = family if isinstance(family, dict) else {i: family for i in born}
        mates = [b for b in born if fam_of.get(b) == fam_of.get(e2["id"])]
        fam, rank = fam_of[e2["id"]], distance(ref, mates[:mates.index(e2["id"]) + 1], op="count")
        ident = dimension(ref, "id/" + fam, "injective values", {"line": tuple(mates)})
        if ident["value"](e2["id"]) + 1 != rank:
            raise RuntimeError("identity: the rank and the index on the family's line disagree")
        stops = sorted(ref.ticks, key=Tm["value"])
        recreated = any(change(ref, e2, "existence", a_, b_)["case"] == "re-creation" for a_, b_ in zip(stops, stops[1:]))      # W15: 1 to 0 to 1 is a change, one id kept
    rank = line(ref, laid=rank)["position"]                                   # W06: the rank is the line position of the last filled slot, the first 1
    tagged = tag(fam, rank, lambda x: 1 if x == fam else 0)                  # W03: id(e) = (family(e), n(e)), a tagged pair with the family chosen first
    if detail:
        return {"id": tagged, "written": "%s/%02d" % (fam, rank), "rank_position": rank, "born_at": born_at, "recreated": recreated, "observation": seen}
    return "%s/%02d" % (fam, rank) if written else tagged


# ---------------------------------------------------------------------------------------------------------------------
# 3.5 THE CONSTRUCTIONS C06 TO C11 (C01 to C05 are the kinds of word 10)
# ---------------------------------------------------------------------------------------------------------------------

def _mark_text(dot_, measure):
    """The mark a dot of a line at `measure` is written as: a whole figure plain, else the figure with its decimals."""
    m = fractions.Fraction(dot_) * fractions.Fraction(str(measure))
    return str(m.numerator) if m.denominator == 1 else str(float(m))


def _cell_text(names, cell, dimensions):
    """A cell named by its piece on each dimension: one dimension, the marks alone; several, each piece after its dimension's name."""
    parts = []
    for name, piece in zip(names, cell):
        first, last = _mark_text(piece[0], dimensions[name]), _mark_text(piece[1], dimensions[name])
        span = first if piece[0] == piece[1] else "%s to %s" % (first, last)
        parts.append(span if len(names) == 1 else "%s %s" % (name, span))
    return ", ".join(parts)


@construction("C06", "a MECE breakdown", "a declared breakdown of a parent into children along named dimensions, each child a box; by CELLS: cut the parent's range on each named dimension at every child's ends at the measure, a cell the box of one piece per dimension; ME: every cell in at most one child, so the children are pairwise separate, consecutive where they meet, never sharing a cell (a touching pair shares a cell); CE: every cell in exactly one child, no hole and no poking out; a child one cell wide is read by its cells, since W09 refuses a one-dot side, and the box rule is not called on it; two children with the same cells are refused; checked when declared and at every new child; two breakdowns of one parent under two declarations are two; a view is never such a breakdown; tiers (C03) its one-dimensional case")
def mece_breakdown(ref, anchor, parent, children, dimensions, t, links=()):
    """A declared breakdown of a parent into children along named dimensions, each child a box, read BY CELLS. parent = {dimension: (lo, hi)} marks,
    children = [{dimension: (lo, hi)}, ...], dimensions = {dimension: measure}: each dimension is attached (word 10, a line of numbers at its measure)
    and every mark names a dot at that measure. The parent's range is cut on each dimension at every end of the parent and of each child; a cell is
    the box of one piece per dimension; the children holding each cell are counted (word 8). A cell in exactly one child passes. A cell in two or
    more children is ME refused by name (a touching pair shares its end cell); a cell of the parent in no child is a hole, CE refused by name; a
    cell of a child outside the parent is CE refused by name. A child one cell wide on a dimension is read by its cells: word 9 refuses a one-dot
    side and the box rule is not called on it. Where both sides of a pair have two or more dots on every dimension, the box rule of word 13
    (anchor = an entity whose world reads, at t) and word 9 (a child against the parent on each axis) are read too and must agree with the
    cells; a disagreement is a defect of this function, raised as RuntimeError. Returns the pass; a refusal raises ValueError."""
    names = tuple(dimensions)
    if not names or not isinstance(parent, dict) or not isinstance(children, (list, tuple)):
        raise ValueError("mece_breakdown: a breakdown is a parent box, a list of child boxes and the named dimensions with their measures")
    reader = world(ref, anchor, [], t, links)["box"]
    attached = {}
    for name in names:
        attached[name] = dimension(ref, name, "line of numbers", {"origin": 0, "measure": dimensions[name]})
        if not attached[name]["attached"]:
            raise ValueError("mece_breakdown: the dimension %r has no measure, so it is not attached and no cell is cut on it" % (name,))

    def dots_of(name, pair, who):
        if not isinstance(pair, (tuple, list)) or len(pair) != 2 or pair[0] is None or pair[1] is None:
            raise ValueError("mece_breakdown: %s is no box (it holds no range of two marks on %r)" % (who, name))
        lo_dot, hi_dot = attached[name]["value"](pair[0]), attached[name]["value"](pair[1])
        if lo_dot > hi_dot:
            raise ValueError("mece_breakdown: %s is no box (its range on %r runs from high to low)" % (who, name))
        return (lo_dot, hi_dot)
    for name in names:
        if parent.get(name) is None:
            raise ValueError("mece_breakdown: the dimension %r has no range (the parent holds none on it)" % (name,))
    box_parent = {name: dots_of(name, parent[name], "the parent") for name in names}
    boxes = []
    for i, child in enumerate(children):
        who = "child %d" % i
        if not isinstance(child, dict) or set(child) != set(names):
            raise ValueError("mece_breakdown: %s is no box along the named dimensions %s" % (who, list(names)))
        boxes.append({name: dots_of(name, child[name], who) for name in names})
    ends = {name: sorted({box_parent[name][0], box_parent[name][1] + 1} | {b[name][0] for b in boxes} | {b[name][1] + 1 for b in boxes}
                         | {min([box_parent[name][0]] + [b[name][0] for b in boxes]), max([box_parent[name][1]] + [b[name][1] for b in boxes]) + 1}) for name in names}
    pieces = {name: [(ends[name][k], ends[name][k + 1] - 1) for k in range(len(ends[name]) - 1)] for name in names}
    cells = [()]
    for name in names:
        grown = []
        for head in cells:
            for piece in pieces[name]:
                grown.append(head + (piece,))
        cells = grown

    def inside(box, cell):
        return all(box[name][0] <= cell[k][0] and cell[k][1] <= box[name][1] for k, name in enumerate(names))
    problems, sharing = [], set()
    for cell in cells:
        holders = [i for i, b in enumerate(boxes) if inside(b, cell)]
        count = distance(ref, ["child %d" % i for i in holders], op="count")
        text = _cell_text(names, cell, dimensions)
        if count >= 2:
            problems.append("ME at the cell %s: in %d children (%s)" % (text, count, ", ".join(str(i) for i in holders)))
            sharing.update((a, b) for a in holders for b in holders if a < b)
        if count >= 1 and not inside(box_parent, cell):
            problems.append("CE at the cell %s: a cell of child %s outside the parent" % (text, ", ".join(str(i) for i in holders)))
        if count == 0 and inside(box_parent, cell):
            problems.append("CE at the cell %s: in no child, a hole" % (text,))
    wide = [i for i, b in enumerate(boxes) if all(b[name][0] < b[name][1] for name in names)]
    for a in wide:
        for b in wide:
            if a < b:
                reading = reader(boxes[a], boxes[b])
                if (reading != "UR") != ((a, b) in sharing):
                    raise RuntimeError("mece_breakdown: the box rule reads %s for children %d and %d and the cells disagree" % (reading, a, b))
    for i in wide:
        for name in names:
            if box_parent[name][0] < box_parent[name][1]:
                reading = nested(ref, boxes[i][name], box_parent[name])
                if (reading in ("ONE", "NS", "EM")) != (box_parent[name][0] <= boxes[i][name][0] and boxes[i][name][1] <= box_parent[name][1]):
                    raise RuntimeError("mece_breakdown: word 9 reads %s for child %d on %r and the cells disagree" % (reading, i, name))
    if problems:
        raise ValueError("mece_breakdown: refused by name: " + "; ".join(problems))
    return {"holds": True, "children": len(boxes), "cells": len(cells),
            "pieces": {name: tuple((_mark_text(p[0], dimensions[name]), _mark_text(p[1], dimensions[name])) for p in pieces[name]) for name in names},
            "by_cells": tuple(i for i, b in enumerate(boxes) if any(b[name][0] == b[name][1] for name in names))}


@construction("C07", "AND, the parent", "one parent row with the parts as its children; a parent with children reads as all of them; the three properties of W01 are three child rows; no row holds the word 'and'; the union of two sets is the children of one parent [v0.34 (design/79): the children of a union read as members, a member twice read once]")
def and_parent(ref, parent, children, t, links=()):
    """One parent row with the parts as its children: a parent with children reads as all of them (a child holds when its quality value is 1).
    No row holds the word 'and'."""
    if parent["id"] == "and" or any(c["id"] == "and" for c in children):
        raise ValueError("and_parent: no row holds the word 'and'")
    w = world(ref, parent, list(children), t, links)
    kids, once = [], set()
    for c in children:                                                    # NOTE[CC2L] (C07, design/79 v0.34): a child given twice is read once; two different children under one id are refused by world()
        if c["id"] in w["Nested"] and c["id"] not in once:
            once.add(c["id"])
            kids.append(c)
    return {"parent": parent["id"], "children": tuple(c["id"] for c in kids), "holds": bool(kids) and all(c["Q"](t) == 1 for c in kids)}


@construction("C08", "NOT, the tag", "in a scope (C11) a tag on a child so that its observed existence in that scope reads 0; TWO KINDS: in the declared space of rules what lies in no allowed region is not allowed (L04), closed; in the observed space 'not observed' is unknown and NOT b holds only where a 0 of E(b) was observed in the scope (L11), open [v0.16: the closed kind is a property of a declared set (W01, W10): what is not a member is not in it; L04 applies it to rules, a pointer; the scope is C11, placed before C08] [v0.34 (design/79): NOT is of a thing's membership in a scope, never of a proposition]")
def not_tag(ref, b, scope, t, tagged=False, members=(), links=(), closed=False, point=None, regions=()):
    """NOT b in a scope: a tag on the child b so that its observed existence in that scope reads 0. TWO KINDS: closed (the declared space of
    rules): what lies in no allowed region of `regions` is not allowed; open (the observed space): 'not observed' is unknown and NOT b holds
    only where a 0 of E(b) was tagged in the scope, which must hold b."""
    if closed:
        member = lambda v, cls: any(distinction(v, m) == 0 for m in cls)          # W01: a value is a member of a declared class when the distinction tells it from none of the members (AWIG-CC2G, ledger v0.18)
        inside = any(all(member(point[name], cls) for name, cls in reg.items()) for reg in regions)
        return {"allowed": inside, "refused": not inside}
    dimension(ref, "existence", "two choices")
    pair = tag(b["id"], scope["id"], lambda x: 1 if x == b["id"] else 0)
    w = world(ref, scope, list(members) + [b], t, links)
    if w["box"](b["extent"](t), w["entity"]["extent"](t)) not in ("NS", "EM"):
        raise ValueError("not_tag: the child is not in the scope")
    e2 = entity(b["ref"], **b["spec"])
    if tagged and e2["E"](t) == 1:
        raise ValueError("not_tag: E(b) = 1 is observed in the scope, so NOT b cannot hold there")
    return {"pair": pair, "E": 0 if tagged else None, "unknown": not tagged}


@construction("C09", "FOR EVERY and SOME", "a reading over the children of a world; SOME = a count of one or more; EVERY = the count of the children that hold equals the count of the children; no row holds 'every' or 'some' [v0.16: FOR EVERY over a set is the AND of C07 over its members, the parent with all its children, no count; SOME is a member for which the clause holds, a non-empty membership (W01), its count a view (W08) where wanted; so no word below W08 needs the count] [v0.34 (design/79): EVERY over no members holds, SOME over no members does not]")
def every_some(ref, w, children, t, holds, links=()):
    """A reading over the children of a world: SOME is a member for which the clause holds (a non-empty membership, word 1), EVERY the AND over
    the children (each a member of those that hold), no count (AWIG-CC2E); the counts of the children and of those that hold are kept as views (word 8)."""
    kids = [c for c in children if c["id"] in world(ref, w, list(children), t, links)["Nested"]]
    holding = [c["id"] for c in kids if holds(c)]
    member = lambda cid: any(distinction(cid, h) == 0 for h in holding)   # W01: a child is a member of those that hold when the distinction tells it from none of them
    n_all = distance(ref, [c["id"] for c in kids], op="count")           # the counts are views (W08), where they are wanted
    n_hold = distance(ref, holding, op="count")
    return {"some": any(member(c["id"]) for c in kids), "every": all(member(c["id"]) for c in kids), "of": n_all, "holding": n_hold}


@construction("C10", "counting by slots", "the counting line of W08: slots made as needed, each with 'filled' 0; each member placed once in the next empty slot (the tagged pair slot, member), 'filled' 0 to 1; the last filled slot's line position is the count [v0.34 (design/79): the count of no member is the origin, 0, no slot filled]")
def counting_by_slots(ref, members):
    """The counting line of word 8: slots made as needed, each member placed once in the next empty slot as the tagged pair (slot, member),
    'filled' 0 to 1; the last filled slot's line position is the count."""
    slots = distance(ref, members, op="slots")
    for s in slots:
        if tag(("slot", s["slot"]), s["pair"][1], lambda x: 1 if x[0] == "slot" else 0) != s["pair"]:
            raise RuntimeError("counting_by_slots: a placement is not the tagged pair (slot, member)")
    n = distance(ref, members, op="count")
    return {"placements": tuple(s["pair"] for s in slots), "filled": tuple(s["filled"] for s in slots), "count": n,
            "line": line(ref, 1, n) if n else None}


def tuple_slots(ref, entries):
    """AWIG-CC2I (archi :9310 (1), :9311 (2); U-W03-1 :9376). A TUPLE WRITTEN AS A SEQUENCE OF SLOTS: slot i is made for entry i in the declared order of `entries` (the
    sequence C04 orders, read on the SLOTS and never on the dots), each slot holds ONE dot, and a dot may fill two slots, so (a, a) is two slots both holding a. Returns
    {'slots': the slots in order, each {'slot': i, 'dot': the dot}, 'count': the number of slots, 'entry': a function that reads the dot back by its slot, 1 to count}.
    The empty tuple has no slot (count 0). It sits beside counting_by_slots (C10, the slot word) and is no word and no construction of the ledger: it carries no decorator, and it
    calls NO word or construction (the module's guard refuses an undecorated function that refers to one), so W03's tag() and its ordered pair of two different dots are unchanged."""
    # NOTE[CC2I]: no call of a word here on purpose (check_source refuses one from an undecorated function); `ref` is the family's first input, kept for the shape of the slot words.
    if isinstance(entries, (set, frozenset, dict, str, bytes)) or not hasattr(entries, "__iter__"):
        raise ValueError("tuple_slots: a tuple is a sequence of entries in a declared order, never a set or a single name")
    made = tuple({"slot": i, "dot": d} for i, d in enumerate(tuple(entries), 1))

    def entry(i):
        if isinstance(i, bool) or not isinstance(i, int) or not 1 <= i <= len(made):
            raise ValueError("tuple_slots: %r is none of the slots 1 to %d" % (i, len(made)))
        return made[i - 1]["dot"]
    return {"slots": made, "count": len(made), "entry": entry}


@construction("C11", "a scope, a region", "a set of named dimensions with one class on each, a box; a point (a thing's values on those dimensions) is in the region when its value is a member of the class on every dimension; a region over one dimension is a class; a world's extent, a breakdown's child, a situation class, a rule's allowed region, a uniqueness scope (every class a whole range) and a view's filter are regions; which regions hold a point or a region, and which touch or overlap it, is read by W09 per dimension and the box rule of W13; design/80 is the engine [v0.34 (design/79): a filter that is not one box is a set of boxes read box by box]")
def region(ref, scope, point=None, other=None, anchor=None, t=None, links=()):
    """A set of named dimensions with one class on each, a box. scope = {dimension: {'seg': (lo, hi)} a segment class | a sequence of dots}. A
    point {dimension: value} is IN the region when its value is a member of the class on every dimension. With `other` (a second scope) and
    `anchor` (an entity whose world reads): the box rule reading of the two, and word 9 on each axis with two or more dots on both sides."""
    if point is not None:
        # NOTE[WD1] AWIG-WD1 (archi :9746 (3), design/79 words 7, 9, 10 and C11): a point is read BY MEMBERSHIP BY THE LINE'S ORDER on each dimension, never through a two-dot segment around it (word 9 takes segments of two or more dots
        # or rays; venn2 cannot go down to dot level). A segment, a ray (one bound, the other None) or the line (both None) holds the point when it lies from the start to the stop by the order of the line (_cmp, the comparison of word 9);
        # a one-dot segment and a declared sequence of dots hold it by W01 (word 10's kind 'order' asks the distinction); a mark is turned into its line position by word 10's kind 'line of numbers' (word 7 inside it).
        # The words called here are W10 and W08 only: C11's built_from (W09 W10 W13 W08) is frozen and tie() compares it exactly.
        reads = {}
        for name, cls in scope.items():
            if isinstance(cls, dict):
                if not isinstance(cls.get("seg"), (tuple, list)) or len(cls["seg"]) != 2:
                    raise ValueError("region: the class on %r is a segment {'seg': (start, stop)} (an open end None) or a sequence of dots" % (name,))
                as_position = dimension(ref, name, "line of numbers", {"origin": 0, "measure": 1})["value"]      # NOTE[WD1] a mark -> its line position (a mark that names no dot is refused by name)
                lo, hi = (None if b is None else as_position(b) for b in cls["seg"])
                if lo is not None and hi is not None and _cmp(lo, hi) < 0:
                    raise ValueError("region: a segment runs from its start to its stop, not from %r to %r on %r" % (lo, hi, name))
                is_one_dot = lo is not None and hi is not None and _cmp(lo, hi) == 0
                reads[name] = ("segment", as_position, lo, hi, dimension(ref, name, "order", {"sequence": (lo,)})["value"] if is_one_dot else None)      # NOTE[WD1] a one-dot segment is its one dot: equality, W01
            else:
                if not hasattr(cls, "__iter__"):
                    raise ValueError("region: the class on %r is a segment, a ray or a sequence of dots; %r is one dot with no line, refused by name" % (name, cls))
                reads[name] = ("dots", dimension(ref, name, "order", {"sequence": tuple(cls)})["value"], None, None, None)
        outside = []
        for name, (kind, value, lo, hi, one_dot) in reads.items():
            if name not in point:
                raise ValueError("region: the point names no value on the dimension %r, so it has no place on its line" % (name,))
            v = point[name]
            if kind == "segment" and v is None:
                raise ValueError("region: the point has no position on the line of %r (its value is None), refused by name" % (name,))
            member = True
            try:
                if kind == "dots":
                    value(v)                                                  # a dot of the declared sequence (W01), or refused
                else:
                    p = value(v)
                    if one_dot is not None:
                        one_dot(p)                                            # the one dot of a one-dot segment (W01), or refused
                    else:
                        member = (lo is None or _cmp(lo, p) >= 0) and (hi is None or _cmp(p, hi) >= 0)      # NOTE[WD1] lo before or at p, p before or at hi; an open end bounds nothing
            except ValueError:
                member = False
            if not member:
                outside.append(name)
        return {"holds": distance(ref, outside, op="count") == 0, "outside": tuple(outside), "axes": distance(ref, list(reads), op="count")}
    axes = {}
    for name, cls in scope.items():
        if isinstance(cls, dict):
            axes[name] = dimension(ref, name, "classes", {"range": cls["seg"], "measure": 1, "classes": {"c": cls["seg"]}})
        else:
            axes[name] = dimension(ref, name, "order", {"sequence": tuple(cls)})
    A = {n: c["seg"] for n, c in scope.items() if isinstance(c, dict)}
    B = {n: c["seg"] for n, c in other.items() if isinstance(c, dict)}
    reading = world(ref, anchor, [], t, links)["box"](A, B)
    per_axis = {n: (nested(ref, A[n], B[n]) if A[n][0] < A[n][1] and B[n][0] < B[n][1] else "membership") for n in A if n in B}
    return {"reading": reading, "per_axis": per_axis}


# ---------------------------------------------------------------------------------------------------------------------
# THE SELF-CHECK, THE CALL SETS AND THE TIE (none of this decides an act)
# ---------------------------------------------------------------------------------------------------------------------

def _defs(tree):
    """[(id, term, FunctionDef, 'word' | 'construction')] for each top-level function decorated by @word(...) or @construction(...), in file order."""
    out = []
    for node in tree.body:
        if isinstance(node, ast.FunctionDef):
            for dec in node.decorator_list:
                if (isinstance(dec, ast.Call) and isinstance(dec.func, ast.Name) and dec.func.id in ("word", "construction")
                        and len(dec.args) >= 2 and isinstance(dec.args[0], ast.Constant) and isinstance(dec.args[1], ast.Constant)):
                    out.append((dec.args[0].value, dec.args[1].value, node, dec.func.id))
    return out


def _word_defs(tree):
    """The words only (the W ids), as [(word_id, term, FunctionDef)]."""
    return [(i, t, n) for i, t, n, k in _defs(tree) if k == "word"]


def call_sets(source):
    """{id: set of ids its function refers to}, for words and constructions, from the syntax tree of `source`. A name that is a word's or a
    construction's function name counts, called or not; the function's own name does not."""
    defs = _defs(ast.parse(source))
    names = {node.name: wid for wid, _t, node, _k in defs}
    out = {}
    for wid, _t, node, _k in defs:
        refs = set()
        for stmt in node.body:
            for n in ast.walk(stmt):
                if isinstance(n, ast.Name) and n.id in names and n.id != node.name:
                    refs.add(names[n.id])
        out[wid] = refs
    return out


def check_source(source):
    """Raise ForwardCallError listing every defect of the order: word ids not W01.. in file order, construction ids not increasing after the
    words, a word that refers to a word at or below its own place or to a construction, a construction that refers to a later construction,
    a reference through a hiding builtin or attribute, an undecorated top-level function or a module-level statement that refers to a word."""
    tree = ast.parse(source)
    defs = _defs(tree)
    problems = []
    wids = [i for i, _t, _n, k in defs if k == "word"]
    cids = [i for i, _t, _n, k in defs if k == "construction"]
    if wids != ["W%02d" % (i + 1) for i in range(len(wids))]:
        problems.append("the word ids are not W01.. in file order: %s" % wids)
    if cids != sorted(set(cids)) or [i for i, _t, _n, k in defs] != wids + cids:
        problems.append("the construction ids are not in order after the words: %s" % cids)
    pos = {wid: i for i, (wid, _t, _n, _k) in enumerate(defs)}
    kind = {wid: k for wid, _t, _n, k in defs}
    term = {wid: t for wid, t, _n, _k in defs}
    names = {node.name: wid for wid, _t, node, _k in defs}
    for wid, _t, node, k in defs:
        for stmt in node.body:
            for n in ast.walk(stmt):
                if isinstance(n, ast.Name) and n.id in names and n.id != node.name:
                    callee = names[n.id]
                    if pos[callee] >= pos[wid] or (k == "word" and kind[callee] == "construction"):
                        problems.append("%s %s calls %s %s, which is not above it (line %d)" % (wid, term[wid], callee, term[callee], n.lineno))
                if isinstance(n, ast.Name) and n.id in HIDING:
                    problems.append("%s %s uses %s, which can hide a call from the walk (line %d)" % (wid, term[wid], n.id, n.lineno))
                if isinstance(n, ast.Attribute) and (n.attr in names or n.attr in HIDING_ATTR):
                    problems.append("%s %s reaches %s by attribute, which hides an edge from the walk (line %d)" % (wid, term[wid], n.attr, n.lineno))
    deco = {id(node) for _w, _t, node, _k in defs}
    for node in tree.body:
        if isinstance(node, ast.FunctionDef) and id(node) not in deco:
            for stmt in node.body:
                for n in ast.walk(stmt):
                    if isinstance(n, ast.Name) and n.id in names:
                        problems.append("the function %s is not a word and refers to %s %s (line %d)" % (node.name, names[n.id], term[names[n.id]], n.lineno))
    for node in tree.body:                                   # a module-level alias or class would hide an edge from the word bodies
        if not isinstance(node, ast.FunctionDef):
            for n in ast.walk(node):
                if isinstance(n, ast.Name) and n.id in names:
                    problems.append("a module-level statement refers to %s %s (line %d)" % (names[n.id], term[names[n.id]], n.lineno))
    if problems:
        raise ForwardCallError("; ".join(problems))
    return True


def _sha_bytes(data):
    return hashlib.sha256(data).hexdigest()


def read_ledger(path=None):
    """{id: row} of the ledger TSV, read as the file prints it (tab separated, no quoting). The pinned copy (the default) is HASHED against its
    constant before it is read; a different hash raises and nothing is parsed."""
    use = path or PINNED_LEDGER
    with open(use, "rb") as fh:
        data = fh.read()
    if path is None and _sha_bytes(data) != PINNED_LEDGER_SHA:
        raise ValueError("read_ledger: the pinned ledger copy is not the pinned bytes (sha256 %s)" % _sha_bytes(data))
    rows = list(csv.DictReader(data.decode("utf-8").splitlines(), delimiter="\t", quoting=csv.QUOTE_NONE))
    return {r["id"]: r for r in rows}


def tie(tsv_path=None, source=None):
    """Every difference between the word and construction functions and the ledger, as printable lines. Nothing is repaired; both sides are
    left as found. The rows C01 to C05 and C12 to C19 are not counted (NOT_BUILT)."""
    if source is None:
        with open(os.path.abspath(__file__), encoding="utf-8") as fh:
            source = fh.read()
    ledger = read_ledger(tsv_path)
    defs = _defs(ast.parse(source))
    calls = call_sets(source)
    formulas = {}
    for wid, _t, node, _k in defs:
        for dec in node.decorator_list:
            if isinstance(dec, ast.Call) and len(dec.args) >= 3 and isinstance(dec.args[2], ast.Constant):
                formulas[wid] = dec.args[2].value
    diffs = []
    for wid in sorted(k for k in ledger if re.fullmatch(r"[WC]\d\d", k) and k not in NOT_BUILT):
        if wid not in calls:
            diffs.append("%s %s | NO FUNCTION for this ledger row" % (wid, ledger[wid]["term"]))
    for wid, t, _n, _k in defs:
        row = ledger.get(wid)
        if row is None:
            diffs.append("%s %s | NO LEDGER ROW for this function" % (wid, t))
            continue
        built = set(re.findall(r"W\d\d", row["built_from"]))
        mine = {c for c in calls[wid] if c.startswith("W")}
        if built != mine:
            diffs.append("%s %s | CALLS %s | BUILT_FROM %s (%s) | only calls: %s | only built_from: %s" % (
                wid, t, sorted(mine), sorted(built), row["built_from"], sorted(mine - built), sorted(built - mine)))
        if formulas.get(wid) != row["formula_or_law"]:
            diffs.append("%s %s | FORMULA TEXT differs | function: %r | ledger: %r" % (wid, t, formulas.get(wid), row["formula_or_law"]))
        if t != row["term"]:
            diffs.append("%s %s | TERM differs | ledger: %r" % (wid, t, row["term"]))
    return diffs


def pinned_design79():
    """The text of the pinned design/79 copy. The copy file's bytes are hashed against their constant BEFORE they are decompressed, and the
    decompressed bytes against the definitive's constant before they are decoded; a different hash raises and nothing is read."""
    with open(PINNED_DESIGN79, "rb") as fh:
        data = fh.read()
    if _sha_bytes(data) != PINNED_DESIGN79_GZ_SHA:
        raise ValueError("pinned_design79: the pinned copy is not the pinned bytes (sha256 %s)" % _sha_bytes(data))
    plain = gzip.decompress(data)
    if _sha_bytes(plain) != PINNED_DESIGN79_SHA:
        raise ValueError("pinned_design79: the copy does not decompress to the definitive (sha256 %s)" % _sha_bytes(plain))
    return plain.decode("utf-8")


def design_order(path=None):
    """Differences between the order of the word terms in this module and the order they appear as **term** in a design/79 text (the pinned
    copy when no path is given)."""
    if path is None:
        text = pinned_design79()
    else:
        with open(path, encoding="utf-8") as fh:
            text = fh.read()
    diffs, last = [], -1
    for fn in WORDS:
        at = text.find("**%s**" % fn.term)
        if at < 0:
            diffs.append("%s %s | NOT FOUND in the design text" % (fn.word_id, fn.term))
        elif at < last:
            diffs.append("%s %s | OUT OF ORDER in the design text" % (fn.word_id, fn.term))
        else:
            last = at
    return diffs


def live_tie():
    """(n, lines): the number of differences against the LIVE design/79 and the newest LIVE ledger in planning/method; never raises."""
    try:
        live = sorted((m for m in (LEDGER_NAME.search(f) for f in os.listdir(LIVE_LEDGER_DIR)) if m), key=lambda m: (int(m.group(1)), int(m.group(2))))
        newest = os.path.join(LIVE_LEDGER_DIR, live[-1].string)
        lines = tie(newest) + design_order(LIVE_DESIGN79)
    except Exception as exc:                                  # a live file moved or went away: that is one difference, never a failure
        lines = ["live files unreadable: %s: %s" % (type(exc).__name__, exc)]
    return len(lines), lines


def digest():
    with open(os.path.abspath(__file__), "rb") as fh:
        return hashlib.sha256(fh.read()).hexdigest()


def _self_check():
    with open(os.path.abspath(__file__), encoding="utf-8") as fh:
        check_source(fh.read())


_self_check()


def main(argv):
    if "--digest" in argv:
        print(digest())
        return 0
    if "--calls" in argv:
        with open(os.path.abspath(__file__), encoding="utf-8") as fh:
            cs = call_sets(fh.read())
        for fn in WORDS + CONSTRUCTIONS:
            print("%s %s calls %s" % (fn.word_id, fn.term, " ".join(sorted(cs[fn.word_id])) or "-"))
        return 0
    if "--live-tie" in argv:
        n, _lines = live_tie()
        print("live tie: %d differences" % n)
        return 0
    if "--tie" in argv:
        tsv = argv[argv.index("--tsv") + 1] if "--tsv" in argv else None
        diffs = tie(tsv)
        for line_ in diffs:
            print(line_)
        print("TIE %s: %d word-functions, %d constructions, %d differences" % ("clean" if not diffs else "NOT clean", len(WORDS), len(CONSTRUCTIONS), len(diffs)))
        return 1 if diffs else 0
    print(__doc__)
    return 3


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
