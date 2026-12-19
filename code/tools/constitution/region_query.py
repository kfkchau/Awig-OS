#!/usr/bin/env python3
# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: build-tooling · OS-architecture vocabulary (a standard-library query over the region store of tools/foundation/region_store.py that reads two terms' regions
# on one axis as the five words of venn2 and answers, for a term, which terms it holds, which hold it, which share exactly one member with it, which overlap it and which are separate, each answer checked against a plain scan written apart
# over the raw link rows; it opens no file of the record, builds no chain, signs nothing, edits no table and stores nothing).
# NON-GOAL: no offensive capability.
# Validate by reading and by running its module. Full declaration: SCOPE-STATEMENT.md. · SPDX-License-Identifier: GPL-3.0-or-later · Copyright (C) Kelvin Chau · see LICENSE and LICENSING.md
"""region_query.py - THE QUERY TOOL, FIRST OVER THE VOCABULARY WORLD (AWIG-VE2; re-pinned by AWIG-CC2G and AWIG-CC2K to the ledger v0.20 and the nesting table v0.5): which regions hold, meet or are held by a term, equal to a plain scan written apart.

    python3 tools/foundation/region_query.py [--ledger PATH] [--nesting PATH] [--figures PATH] [--write-answers PATH]     the checks, printed (and ANSWERS.tsv written when a path is given)
    python3 tools/foundation/region_query.py --plants [same paths]                                                       the five plants, each made on the query's reading of one word and each red
    python3 tools/foundation/region_query.py --plant NAME [same paths]                                                   one plant (holds, held_by, one common member, overlap, default)
    python3 tools/foundation/region_query.py --ask TERM:AXIS [same paths]                                                one term's answers on one axis, from the store
    python3 tools/foundation/region_query.py --change TERM:AXIS [same paths]                                             the terms a change of one word reaches: its region on the axis, the dependency check

THE REGIONS. The store (tools/foundation/region_store.py, run here and never edited) holds, for each term some link of an axis names, the region of the term on that axis: the term and every term nested in it by the links of the
axis, as rows read back by id. A term no link of the axis names has NO region on it (no rows, no region, design/80 B1).

THE WORDS ON TWO REGIONS (design/79 word 9 and C12, read over the discrete regions of this world). On sets the five words of venn2 reduce to FOUR (ONE, EM with its inverse EMi, UR, IN): a set has no end dot, so AD, the word for a contact at an end, has nothing to read.
The case of EXACTLY ONE member in common is therefore a LISTED READING OF ITS OWN, named 'one common member' in the one RULES table below (archi :9229 (3)); the answer is the same as before, only its name moved. For terms X and Y and an axis, with the member sets of their two regions:
    ONE     the two sets are equal (the mutual groups of layer 2: their laws cite one another in any order);                         answer  same
    EMi     the set of Y is a proper subset of the set of X, so X HOLDS Y (Y stands in X's region);                                       answer  holds
    EM      the set of X is a proper subset of the set of Y, so X is HELD BY Y;                                                           answer  held_by
    UR      neither inside the other and no member in common;                                                                              answer  separate
    (own)   neither inside the other and EXACTLY ONE member in common (a shared location; regions closed downward, so it is an end of each);       answer  one common member
    IN      neither inside the other and two or more members in common (two parents' regions that meet over more than one term);      answer  overlap
Inside is asked before the shared members are counted, as the module of the words asks it. NS and NSi of venn2 are not read: on member sets inside is a proper subset, an edge shared or not. The nesting table v0.5 holds ONE NS row (an edge child, W05 bound in W06 line); to this query it is a link like any other, the child is a member of the parent's region by it, and the word of a link is not read here (a link of either word of C18, EM or NS, puts the child in the parent's region). A region of one term (a leaf) is a one-dot side and, as
C12 says, is read by membership alone: the shared set has at most that one term, so it reads held_by, holds, same or separate and never one common member or overlap. SEPARATE BY DEFAULT (C13): where X or Y has no region on the axis no
row holds, and the answer is separate; the answers list those apart as `default`. The two axes STANDS-ON and TIER are never merged: every answer is per axis and the box rule is not called.

THE PLAIN SCAN. Written apart, between the two marker lines below: it reads the ledger file and the nesting table file itself (the raw link rows: a stands-on link for each id in a term's built_from, a tier link for each
row of the table whose axis is TIER) and finds the same six answers a second way, by walking the links, not by comparing stored member sets. It uses no name of the store and none of the query, and a check reads its own source
for that (check iv). A term holds another when the other is reachable below it and it is not reachable below the other; the two reachable from each other are the same; neither reachable, they share one common member and
overlap over more.

THE CHECKS (each can fail; the plants prove it):
  (i)   EQUAL TO THE SCAN: for every term and each axis, the query's answers to same, holds, held_by, one common member, overlap, separate and default equal the scan's, and every other term is in exactly one of the first six;
  (ii)  THE DEPENDENCY CHECK: the change list of W10 (dimension) on STANDS-ON, its region, lists every term that stands on it, equal to the scan's walk upward from each term (and, when a figures file is given, the nine named words);
  (iii) THE PLANTS (--plants): five, one per reading (holds, held_by, one common member, overlap, separate read as the default where no row holds); each is the query reading that one word wrongly and each is red by check (i), naming the question;
  (iv)  INDEPENDENCE: the plain scan's own source names neither the store nor the query;
  (v)   two runs byte-equal: the answers text twice from one process (the command line compares two processes).
Exit 0 when every check holds; 1 when one fails (listed, never fixed here); 2 when it cannot run; 3 on bad arguments.
"""
import sys

sys.dont_write_bytecode = True

import os

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
METHOD = os.path.join(REPO, "planning", "method")
DEFAULT_NESTING = os.path.join(METHOD, "AWIG-TERM-NESTING-v0.5-2026-11-06.tsv")
DEFAULT_LEDGER = os.path.join(METHOD, "AWIG-DERIVATION-LEDGER-v0.20-2026-11-06.tsv")

if not __package__:                    # run by its path: the repository root on the path, the package named and imported
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
    __package__ = "tools.constitution"
    __import__(__package__)
from . import region_store as rs
vw = rs.vw

# NOTE[RT1-S0] the proven calculus, run here and never edited: word 9 (nested) is the one reading of "A holds B" that holds() below is built on (and, from RT1-S3, words.region for a point)
from . import words as calculus

AXES = rs.AXES
ROOT = rs.ROOT
NINE = rs.NINE
DEPENDENCY_TERM = "W10"

# the six answers, in the order they are printed; the first six partition the other terms, `default` is the part of `separate` that no row holds
SAME, HOLDS, HELD_BY, ONE_COMMON, OVERLAP, SEPARATE, DEFAULT = "same", "holds", "held_by", "one common member", "overlap", "separate", "default"
QUESTIONS = (SAME, HOLDS, HELD_BY, ONE_COMMON, OVERLAP, SEPARATE, DEFAULT)
PARTITION = QUESTIONS[:6]
LISTED = (SAME, HOLDS, HELD_BY, ONE_COMMON, OVERLAP)       # the answers ANSWERS.tsv lists member by member; the other two it counts

# THE RULES TABLE: the one place where the reading of a relation of two sets becomes a word of venn2 (design/79 word 9: on sets, four of its words), or the listed reading of its own, and a word or reading becomes an answer.
RELATION_WORD = {"equal": "ONE", "contains": "EMi", "inside": "EM", "none": "UR", "one": ONE_COMMON, "many": "IN"}
WORD_ANSWER = {"ONE": SAME, "EMi": HOLDS, "EM": HELD_BY, "UR": SEPARATE, ONE_COMMON: ONE_COMMON, "IN": OVERLAP}
DEFAULT_WORD = "UR"           # C13: no row holds, so separate


class QueryRefused(ValueError):
    """A refusal; .name is the name; .listing holds what it reports."""

    def __init__(self, name, reason, listing=None):
        ValueError.__init__(self, "REFUSED %s: %s" % (name, reason))
        self.name = name
        self.reason = reason
        self.listing = list(listing or [])


# ---------------------------------------------------------------------------------------------------------------------------------- the query

def relation(sx, sy):
    """How the member set of X stands to the member set of Y: equal, contains (Y inside X), inside (X inside Y), none, one or many shared members. Inside before contact."""
    if sx == sy:
        return "equal"
    if sy < sx:
        return "contains"
    if sx < sy:
        return "inside"
    n = len(sx & sy)
    return "none" if n == 0 else ("one" if n == 1 else "many")


def relation_answer(sx, sy):
    """The answer word (same, holds, held_by, separate, one common member, overlap) of the relation of two sets: relation() read through the rules table, the one reading of two sets (design/88 S10; the reader's per-axis answer calls this)."""
    return WORD_ANSWER[RELATION_WORD[relation(sx, sy)]]


class Query(object):
    """The query over a store read back from its rows. rules: relation -> word (default RELATION_WORD); default_word: the word read where X or Y has no region (default UR, C13). A caller that changes either makes a plant."""

    def __init__(self, store, ids, rules=None, default_word=DEFAULT_WORD):
        self.ids = list(ids)
        self.rules = dict(RELATION_WORD if rules is None else rules)
        self.default_word = default_word
        self.sets = {}
        for ax in AXES:
            self.sets[ax] = {}
            for t in self.ids:
                a = store.ask_term(t, ax)
                if a["found"]:
                    self.sets[ax][t] = frozenset(a["members"])

    def word(self, x, y, axis):
        """The word of venn2 for X read against Y on an axis: ONE, EMi (X holds Y), EM (X held by Y), UR or IN, or the reading 'one common member'; the default word where X or Y has no region."""
        sx, sy = self.sets[axis].get(x), self.sets[axis].get(y)
        if sx is None or sy is None:
            return self.default_word
        return self.rules[relation(sx, sy)]

    def ask(self, term, axis):
        """{term, axis, region (bool), size, same, holds, held_by, one common member, overlap, separate, default}: the other terms in the ledger's order, each in the list its word names."""
        sx = self.sets[axis].get(term)
        out = {"term": term, "axis": axis, "region": sx is not None, "size": 0 if sx is None else len(sx)}
        for q in QUESTIONS:
            out[q] = []
        for y in self.ids:
            if y == term:
                continue
            out[WORD_ANSWER[self.word(term, y, axis)]].append(y)
            if sx is None or y not in self.sets[axis]:
                if WORD_ANSWER[self.default_word] == SEPARATE:
                    out[DEFAULT].append(y)
        return out

    def change_list(self, term, axis):
        """The terms a change of one word reaches: its region on the axis, the term first then the rest in the ledger's order; empty where the term has no region."""
        sx = self.sets[axis].get(term)
        return [] if sx is None else [t for t in self.ids if t in sx]

    def answers(self):
        """{axis: {term: ask}} for every term and axis."""
        return dict((ax, dict((t, self.ask(t, ax)) for t in self.ids)) for ax in AXES)


# ---------------------------------------------------------------------------------------------------------------------------------- the one predicate: membership and containment

# NOTE[RT1-S0] word 9 read for A against B, the three words that say A is B or B lies in A: ONE (the same), EMi (B in A's core), NSi (B on A's edge). NS and EM are the converse (A in B) and are not holding.
HOLDING = ("ONE", "EMi", "NSi")
LINE_REF = calculus.Ref("a", "b", lambda d: 1 if d == "a" else 0, measure=1)       # the reference of one line of whole-number positions, the same one the tools lay their segments on


def holds(a, b):
    """THE ONE PREDICATE (AWIG-RT1 segment 0): does region A hold region B, or is A the same as B? Membership of a point in a region and containment of a box in a box are this one question. True when B is A or lies in A.
    Built on word 9 (nested, the five words of venn2, tools/foundation/words.py) on each axis and on the box rule of C11 and W13 (a box is inside a box when it is inside on every axis); it writes no reading of its own.
        discrete regions   two sets of terms (the store's regions): word 9 over sets is `relation` and the RULES table above; the answer is `same` or `holds` (RELATION_WORD ONE or EMi).
        numeric regions    two segments (lo, hi) of whole-number positions, an open end None (a ray, the line): words.nested. A POINT is a whole number p or the one-dot segment (p, p) and word 9 refuses a one-dot side
                           (C12: read by membership). NOTE[RT1-S3] a point is read BY words.region's point branch (C11, WD1), the one definition of the point reading: by the line's order (word 10), never by a two-dot segment around it
                           (venn2 cannot go down to dot level); a one-dot A holds the point when the two are the same dot (W01), a segment or ray A when it lies from A's start to A's stop, an open end bounding nothing, the line from none.
        boxes              two dicts {axis: region}: A holds B when, on every axis A names, B names it and A holds B there. An empty box holds nothing (the box rule reads none of an empty side). The axes the box rule of W13
                           reads are the axes both boxes name; here the axes of A, so a B that lacks an axis of A is not inside A (C11: a point is in a region when its value is a member of the class on EVERY dimension).
        None               a region that does not exist (no row gives it one, C13) holds nothing and is held by nothing: False.
    Two regions of different kinds are refused by name. A position that is not a whole number is refused by words.line (ValueError), never smoothed."""
    if a is None or b is None:
        return False
    if isinstance(a, dict) or isinstance(b, dict):
        if not (isinstance(a, dict) and isinstance(b, dict)):
            raise QueryRefused("holds-kinds", "a box is held only by a box: %r, %r" % (type(a).__name__, type(b).__name__))
        return bool(a) and all(ax in b and holds(a[ax], b[ax]) for ax in a)
    if isinstance(a, (set, frozenset)) or isinstance(b, (set, frozenset)):
        if not (isinstance(a, (set, frozenset)) and isinstance(b, (set, frozenset))):
            raise QueryRefused("holds-kinds", "a set of terms is held only by a set of terms: %r, %r" % (type(a).__name__, type(b).__name__))
        return RELATION_WORD[relation(frozenset(a), frozenset(b))] in HOLDING
    sa = calculus.line(LINE_REF, *((a, a) if not isinstance(a, tuple) else a))
    sb = calculus.line(LINE_REF, *((b, b) if not isinstance(b, tuple) else b))
    dot_a = sa["start"] is not None and sa["start"] == sa["stop"]
    dot_b = sb["start"] is not None and sb["start"] == sb["stop"]
    if dot_b:
        # NOTE[RT1-S3] item 7 (board :9793; WD1 closed at :9801): the point reading has ONE definition, words.region's point branch (C11: a point is in a region when its value is a member of the class on every dimension, read by the line's
        # order, W01 for a one-dot A, a segment or ray from its start to its stop, an open end bounding nothing). It was written here by the module's own comparison (RT1-S2) because words.region could not yet read a ray.
        return calculus.region(LINE_REF, {"x": {"seg": (sa["start"], sa["stop"])}}, point={"x": sb["start"]})["holds"]
    if dot_a:
        return False
    return calculus.nested(LINE_REF, (sa["start"], sa["stop"]), (sb["start"], sb["stop"])) in HOLDING


# ---------------------------------------------------------------------------------------------------------------------------------- the one 'open at a line' reading of a program

# NOTE[SV1P1] archi :10370: a program's run is a segment from its load row to its end row or its shed row. The three act words of the body's record (INCARNATION-LOAD, INCARNATION-END, the body\'s operations the record holds, and function-shed, the body\'s kind word until the shed is defined as an operation) are the kinds this reading takes; no other word is read here.
RUN_LOAD, RUN_END, RUN_SHED = "INCARNATION-LOAD", "INCARNATION-END", "FUNCTION-SHED"
RUN_KINDS = (RUN_LOAD, RUN_END, RUN_SHED)


def segments_open(rows):
    """THE RUNS OF ONE PROGRAM (the same shape as segments_in_force). rows [(line position, act word)] of ONE program, the caller's own rows, the word one of RUN_KINDS (any other word is refused by name).
    -> [(load row, (first line, last line or None))], in line order, one entry for each run: the first line is the line after the load row, the last line is the line of the end or shed row that closes the run, that row included, or None for a run that
    is still open (a ray). A later load row closes the open run at its own line and opens the next one; an end or shed row with no run open begins none."""
    rows = sorted(rows)
    for p, k in rows:
        if k not in RUN_KINDS:
            raise QueryRefused("run-kind", "a row of the act word %r is no row the reading takes: %r" % (k, RUN_KINDS))
    runs, begun = [], None
    for p, k in rows:
        if begun is not None:
            runs.append((begun, (begun + 1, p)))
            begun = None
        if k == RUN_LOAD:
            begun = p
    if begun is not None:
        runs.append((begun, (begun + 1, None)))
    return runs


def open_at(rows, at):
    """A PROGRAM IS OPEN AT A LINE (archi :10370): its load row stands below the line with no end row and no shed row of it between. rows as segments_open takes them; at a line position (a whole number). The question is asked of each run by holds."""
    return any(holds(seg, at) for _, seg in segments_open(rows))


# ---------------------------------------------------------------------------------------------------------------------------------- the one 'in force' reading

# NOTE[RT1-S2] the kinds of row of ONE rule that the reading takes: a region row (a scope, outcome, cite or narrows row), a draft-rule row, a decision row, a retirement row. The caller maps its own words to these four; no other word is read here.
IF_REGION, IF_DRAFT, IF_DECIDE, IF_RETIRE = "region", "draft", "decide", "retire"
IF_KINDS = (IF_REGION, IF_DRAFT, IF_DECIDE, IF_RETIRE)
# NOTE[RT1-S2] mtr :9772, then archi :9775 and mtr's addendum 1 (:9779): the ONE definition of the life words. The word of a decision row is DECIDE_NAMES (the master record's form, mtr :9593 (5)). AN END IS ONE FORM, THE DECISION ROW WITH THE
# DETAIL EXISTENCE 0: there is no retirement word (RETIRE_NAMES is retired, archi :9775). life_kind reads a row to IF_DECIDE, IF_RETIRE or none; the checker (row_check.py), the loop (loop.py) and the reader (VE4's third resume) read kinds here.
DECIDE_NAMES = ("approve-rule",)
EXISTENCE_NAME = "existence"       # the name of the parameter the genesis rows birth (design/79 E, owed, not here); the copy births none, so on the copy every decision reads IF_DECIDE


def existence_value(action, details=(), existence=None):
    """THE ONE READING OF A DECISION ROW'S EXISTENCE (word 12's E, the value a row observes; the copy of it that life_kind carried is chopped, design/88 [L4]): 0 when the decision row's detail '<existence>-0' is present, 1 for any other decision row (an
    absent detail, or another value), None for a row that is no decision row. A record that births no existence parameter has no 0: every decision reads 1."""
    if action not in DECIDE_NAMES:
        return None
    if existence is not None and "%s-0" % existence in [d for d in details if d]:
        return 0
    return 1


def life_kind(action, details=(), existence=None):
    """THE ONE LIFE READING (mtr's addendum 1 to the VE4 resume 3 pre-flight, B.1; archi :9775): a row -> IF_DECIDE, IF_RETIRE or None.
        action     the row's action NAME; a name that is not a DECIDE_NAMES word is no life row: None.
        details    the details the row carries, each the text of one piece's detail (a piece written name:detail); None entries are skipped.
        existence  the id (or name) of the existence parameter in the record's names, or None when the record births none.
    A decision row is IF_RETIRE when its detail '<existence>-0' is present (the thing ends: existence 0), IF_DECIDE when the existence detail is absent or reads another value (existence 1 puts it back). The reading is by the LATEST row
    (in_force walks the rows in order), never the first. A record that births no existence parameter has no end row: every decision reads IF_DECIDE. The detail is read once, by existence_value."""
    v = existence_value(action, details, existence)
    return None if v is None else (IF_DECIDE if v else IF_RETIRE)


# ---------------------------------------------------------------------------------------------------------------------------------- the one view of existence at a line (AWIG-SW6E PART M4; design/88 [L2], [L3], [L4], B2)
# NOTE[SW6E-PM4] EXISTENCE AT A LINE IS A VIEW of word 15 (change: creation, de-existence, re-creation) over word 12's existence dimension (E: 1 where observed there, 0 where observed not there, no value before the creation). It stands HERE, in this one module,
# and every tool calls it (the reader's exists_at); no second code of it stands anywhere. The rows it reads are the thing's first row and the decision rows over it in the kinds life_kind gives (IF_DECIDE puts E to 1 from the line after it, IF_RETIRE puts it to 0
# from the line after it, the end row itself included in the life). IN CHECK MODE (AWIG_TIE_CHECK=1, or tie_on()) every question asked of the view is asked of words.change too (the creation case from no value to the first 1, the value at the line, and the case
# of each step between the lines the rows lie at: de-existence, re-creation), and the two answers are compared; ONE difference stops the run by name (ExistenceTieBroken). A check mode that asked no question is red (the count is printed).
EXISTENCE_TIE_ENV = "AWIG_TIE_CHECK"
CHECK = None          # the check mode's counts, or None when it is off: {"asked": questions put to the view, "formula": questions asked of words.change, "broken": differences}


class ExistenceTieBroken(AssertionError):
    """NOTE[SW6E-PM4] the view's answer and word 15's differ: .name is the word (W15), .listing the lines and the two answers."""

    def __init__(self, name, reason, listing=None):
        AssertionError.__init__(self, "TIE BROKEN %s: %s" % (name, reason))
        self.name, self.reason, self.listing = name, reason, listing


def tie_on():
    """The check mode on, its counts at zero; -> the counts."""
    global CHECK
    CHECK = {"asked": 0, "formula": 0, "broken": 0}
    return CHECK


def tie_off():
    """The check mode off; -> the counts it kept (None when it was off)."""
    global CHECK
    got, CHECK = CHECK, None
    return got


def _exists_reading(first, rows, at):
    """THE VIEW'S READING: the thing exists at the line `at` when its first row lies at or before it and the last decision row over it BEFORE the line is no end (a decision row puts the thing back from the line after it; an end row is itself still in the life)."""
    if first is None or at < first:
        return False
    last = None
    for p, k in sorted(rows):
        if first < p < at and k in (IF_DECIDE, IF_RETIRE):
            last = k
    return last != IF_RETIRE


def existence_at(first, rows, at):
    """THE ONE VIEW (word 15 over word 12): does the thing exist at the line `at`. first = the line of its first row (None: no row, no thing); rows = [(line, kind)] its decision rows, kind IF_DECIDE or IF_RETIRE (any other kind is no row of the life).
    Tied to words.change in check mode."""
    ans = _exists_reading(first, rows, at)
    if CHECK is not None:
        _tie_existence(first, rows, at, ans)
    return ans


def _tie_existence(first, rows, at, ans):
    """The questions put to words.change for one asked line; one difference stops by name."""
    life = sorted((p, k) for p, k in rows if first is not None and p > first and k in (IF_DECIDE, IF_RETIRE))
    lines = [] if first is None or at < first else sorted(set([first, at] + [q for p, _ in life for q in (p, p + 1) if q <= at]))
    ticks = (0,) + tuple(q + 1 for q in lines) + (() if (first is not None and at >= first) else (at + 1,))

    def observed(q):          # the observation at the line q: the value after every decision row before it (a forward walk of the rows, apart from the view's reading)
        e = 1
        for p, k in life:
            if p < q:
                e = 1 if k == IF_DECIDE else 0
        return e
    vals = dict((q + 1, observed(q)) for q in lines)
    REF = calculus.Ref("a", "b", lambda d: 1 if d == "a" else 0, measure=1, ticks=ticks, universe=("e",))
    ent = calculus.entity(REF, "e", {}, {"E": vals})
    CHECK["asked"] += 1

    def ask(t1, t2):
        CHECK["formula"] += 1
        return calculus.change(REF, ent, "existence", t1, t2)
    out = ask(0, at + 1)
    ok = (out["to"] == 1) == ans and (out["case"] == "creation") == (first is not None and first <= at)
    if not ok:
        CHECK["broken"] += 1
        raise ExistenceTieBroken("W15", "the view says %r at the line %r and words.change says to=%r case=%r (first row %r, decision rows %r)" % (ans, at, out["to"], out["case"], first, life), [first, life, at, ans, out])
    for a, b in zip(ticks[1:], ticks[2:]):
        if b > at + 1 or a < 1:
            continue
        va, vb = _exists_reading(first, rows, a - 1), _exists_reading(first, rows, b - 1)
        want = "de-existence" if (va, vb) == (True, False) else ("re-creation" if (va, vb) == (False, True) else None)
        got = ask(a, b)
        if got["case"] != want:
            CHECK["broken"] += 1
            raise ExistenceTieBroken("W15", "between the lines %r and %r the view reads %r and words.change reads the case %r (first row %r, decision rows %r)" % (a - 1, b - 1, want, got["case"], first, life), [first, life, a, b, want, got])


def tie_report():
    """The one report line of the check mode: the questions put to the view, the questions asked of words.change, the differences; None when the check mode is off. A caller prints it at the end of its run (zero questions is red, design/88 I3)."""
    if CHECK is None:
        return None
    return "TIE W15 (region_query.existence_at, words.change): %d questions put to the view, %d asked of the formula, %d differences" % (CHECK["asked"], CHECK["formula"], CHECK["broken"])


if os.environ.get(EXISTENCE_TIE_ENV):
    tie_on()          # the environment word turns the check mode on at import; the caller prints tie_report() when it ends


def segments_in_force(rows, cut=None):
    """THE SEGMENTS OF ONE RULE IN FORCE (the list in_force builds, now given out; archi :9867). Same rows and same cut as in_force.
    -> [(in-force row, (first line, last line or None))], in line order, one entry for each stretch the rule is in force: the in-force row is the row the stretch is in force FROM, the first line is the line after it (an asserted rule's first
    line is its own row), the last line is the line of the decision or end row that closes the stretch, that row included, or None for a stretch that is still open (a ray). A later decision row on the same rule closes the open stretch and begins the next
    one; an end row closes it and begins none. A rule with an undecided draft is in force at no line: None. A kind that is no row of the reading is refused by name."""
    rows = sorted(rows)
    for p, k in rows:
        if k not in IF_KINDS:
            raise QueryRefused("in-force-kind", "a row of the kind %r is no row the reading takes: %r" % (k, IF_KINDS))
    region = [p for p, k in rows if k == IF_REGION]
    life = [(p, k) for p, k in rows if k in (IF_DECIDE, IF_RETIRE)]
    segments = []                       # [(in-force row, (first position, last position or None))]
    if not any(k == IF_DECIDE for _, k in life):
        if any(k == IF_DRAFT for _, k in rows):
            return None
        before = [p for p in region if cut is None or p < cut]
        if before:
            ends = [p for p, _ in life if p > before[-1]]          # NOTE[RT1-S3] ruling 5 (mtr :9790 (5)): an ASSERTED rule is in force from its last region row before the cut to its END row, the end row included (a decision row with the existence detail 0, archi :9775); with no end row, a ray
            segments.append((before[-1], (before[-1], ends[0] if ends else None)))
    else:
        begun = None
        for p, k in life:
            if begun is not None:
                segments.append((begun, (begun + 1, p)))
                begun = None
            if k == IF_DECIDE and any(r < p for r in region):
                begun = p
        if begun is not None:
            segments.append((begun, (begun + 1, None)))
    return segments


def in_force(rows, at=None, cut=None):
    """THE ONE 'IN FORCE' READING (AWIG-RT1 segment 2; design/79 section 4 step 4, L3 and L10; mtr :9728 (3), :9733 (2)): is a rule in force at a line position, and from WHICH ROW. The checker (tools/foundation/row_check.py) and the loop
    (tools/gate_loop/loop.py) both call this; neither writes a reading of its own.
        rows   [(line position, kind)] of ONE rule, kind one of IF_REGION (a scope, outcome, cite or narrows row), IF_DRAFT (a draft-rule row), IF_DECIDE (a decision row), IF_RETIRE (a retirement row); any other kind is refused by name.
        at     a line position (a whole number), or None.
        cut    the line position of the cut (the oath row that ends installation, the creator's last act), or None when the record has none.
    -> the line position of the row the rule is in force FROM at `at` (its IN-FORCE ROW), or None when it is not in force there. With at None: the rule's first in-force row, None when it never is.
        DECIDED   a decision row that stands after at least one region row of its own: the rule is in force from the line after the decision row to the next decision row or the retirement row, that end row included (the segment of
                  word 6 the rows lay; the point is asked of it by holds); the in-force row is the decision row. A re-decision after a narrowing begins a new segment at its own row; a retirement row ends the segment; a later decision row begins another.
                  A DECISION ROW BEFORE ALL OF THE RULE'S REGION ROWS puts nothing in force (L3, L10: in force is what a decision row covers).
        ASSERTED  no decision row (an end row is allowed: a decision row with the existence detail 0), no draft-rule row, and region rows standing before the cut: in force from its own LAST region row before the cut, that row included, to its
                  END row, that row included, or on as a ray when it has none; the in-force row is the last region row. It is the creator's assertion (section 4 step 4), never a decision. A region row after the cut, with no decision row, is no assertion
                  (RT1 segment 3, mtr :9790 (3) and (5): a cite row after the cut is an act's link to the rule and moves nothing)
        DRAFT     a rule with a draft-rule row is in force ONLY by a decision row: an undecided draft, with or without region rows, is NEVER in force.
    A line position that is not a whole number is refused by words.line (ValueError), never smoothed."""
    for row, seg in segments_in_force(rows, cut) or ():
        if at is None or holds(seg, at):
            return row
    return None


# ===== THE PLAIN SCAN: BEGIN =====
# Written apart: it reads the two files itself and finds the six answers by walking the links. Nothing in this block is borrowed from the rest of the module, and check (iv) reads these lines.

SCAN_AXES = ("STANDS-ON", "TIER")
SCAN_LISTS = ("same", "holds", "held_by", "one common member", "overlap", "separate", "default")


def scan_rows(path):
    """(head, rows) of a tab-separated file; blank lines and lines that start with the hash mark are skipped; the first other line is the head."""
    head, rows = None, []
    with open(path, encoding="utf-8") as fh:
        for line in fh.read().split("\n"):
            if not line.strip() or line.startswith("#"):
                continue
            cells = line.split("\t")
            if head is None:
                head = cells
            else:
                rows.append(cells)
    return head, rows


def scan_links(ledger_path, nesting_path):
    """(ids, words, edges): the term ids and words in the ledger's order; edges[axis] the list of (child, parent) link rows. A stands-on link is each id in a term's built_from other than the word 'given'
    (a repeated id once); a tier link is each row of the table whose axis cell starts with TIER."""
    head, rows = scan_rows(ledger_path)
    ci, cw, cb = head.index("id"), head.index("term"), head.index("built_from")
    ids = [r[ci] for r in rows]
    words = dict((r[ci], r[cw]) for r in rows)
    stands = []
    for r in rows:
        for p in dict.fromkeys(r[cb].split()):
            if p != "given":
                stands.append((r[ci], p))
    nh, nrows = scan_rows(nesting_path)
    kc, kp, ka = nh.index("child"), nh.index("parent"), nh.index("axis")
    tier = [(r[kc], r[kp]) for r in nrows if r[ka].startswith("TIER")]
    known = set(ids)
    for c, p in stands + tier:
        if c not in known or p not in known:
            raise ValueError("a link row names an id no row of the ledger holds: %s > %s" % (c, p))
    return ids, words, {"STANDS-ON": stands, "TIER": tier}


def scan_below(edges):
    """{term: set of the terms reachable below it, itself included}, for each term a link of the axis names: by a walk from the term down through the links (a child of a parent)."""
    kids, named = {}, set()
    for c, p in edges:
        kids.setdefault(p, []).append(c)
        named.add(c)
        named.add(p)
    below = {}
    for t in named:
        seen = {t}
        todo = [t]
        while todo:
            x = todo.pop()
            for y in kids.get(x, ()):
                if y not in seen:
                    seen.add(y)
                    todo.append(y)
        below[t] = seen
    return below


def scan_answers(ids, edges):
    """{axis: {term: answers}} in the shape the checks compare: a term holds another when the other is below it and it is not below the other; each below the other is the same; neither below the other, the
    count of terms below both is none (separate), one (one common member) or more (overlap); a term or other with no link on the axis is separate, and is listed as default."""
    out = {}
    for ax in SCAN_AXES:
        below = scan_below(edges[ax])
        out[ax] = {}
        for x in ids:
            rec = {"term": x, "axis": ax, "region": x in below, "size": len(below[x]) if x in below else 0}
            for q in SCAN_LISTS:
                rec[q] = []
            for y in ids:
                if y == x:
                    continue
                if x not in below or y not in below:
                    rec["separate"].append(y)
                    rec["default"].append(y)
                    continue
                y_in_x, x_in_y = y in below[x], x in below[y]
                if y_in_x and x_in_y:
                    rec["same"].append(y)
                elif y_in_x:
                    rec["holds"].append(y)
                elif x_in_y:
                    rec["held_by"].append(y)
                else:
                    shared = sum(1 for z in below[x] if z in below[y])
                    rec["separate" if shared == 0 else ("one common member" if shared == 1 else "overlap")].append(y)
            out[ax][x] = rec
    return out


def scan_standing_on(ids, edges, target):
    """The terms that stand on target by the links of one axis: each term from which target is reached by walking up through its parents; target itself is not one."""
    parents = {}
    for c, p in edges:
        parents.setdefault(c, []).append(p)
    out = []
    for t in ids:
        if t == target:
            continue
        seen = {t}
        todo = [t]
        while todo:
            x = todo.pop()
            for y in parents.get(x, ()):
                if y not in seen:
                    seen.add(y)
                    todo.append(y)
        if target in seen:
            out.append(t)
    return out

# ===== THE PLAIN SCAN: END =====

SCAN_BEGIN = "# ===== THE PLAIN SCAN: BEGIN ====="
SCAN_END = "# ===== THE PLAIN SCAN: END ====="
SCAN_FORBIDDEN = ("rs", "vw", "import", "importlib", "store", "query", "queryrefused", "region_store", "line_form", "relation", "relation_word", "word_answer", "ask_term", "ask", "questions", "partition", "axes")


# ---------------------------------------------------------------------------------------------------------------------------------- the checks

def scan_block(source):
    """The lines of the plain scan between its two marker lines, from the source text of this module."""
    lines = source.split("\n")
    a = [k for k, ln in enumerate(lines) if ln.strip() == SCAN_BEGIN]
    b = [k for k, ln in enumerate(lines) if ln.strip() == SCAN_END]
    if len(a) != 1 or len(b) != 1 or b[0] <= a[0]:
        raise QueryRefused("scan-markers", "the plain scan is not between exactly one begin line and one end line", [len(a), len(b)])
    return lines[a[0] + 1:b[0]]


def independence(source):
    """[(line number within the block, forbidden name, line)]: every line of the plain scan with a word, in any case, that is a name of the other parts of this module or of its inputs. Empty is independent."""
    out = []
    for k, ln in enumerate(scan_block(source), 1):
        flat = "".join(ch if (ch.isalnum() or ch == "_") else " " for ch in ln.lower())
        for tok in flat.split():
            if tok in SCAN_FORBIDDEN:
                out.append((k, tok, ln.strip()))
    return out


def _sample(items, n=6):
    items = list(items)
    return ", ".join(str(x) for x in items[:n]) + (" ... (%d in all)" % len(items) if len(items) > n else "")


def differences(query, scan, ids):
    """[(axis, term, question, only in the query, only in the scan)] every question where the two answers differ; plus partition faults [(axis, term, text)] where the query's six lists do not hold every other term once."""
    diffs, faults = [], []
    for ax in AXES:
        for t in ids:
            q, s = query[ax][t], scan[ax][t]
            if q["region"] != s["region"] or q["size"] != s["size"]:
                diffs.append((ax, t, "region", [q["region"], q["size"]], [s["region"], s["size"]]))
            for name in QUESTIONS:
                if q[name] != s[name]:
                    diffs.append((ax, t, name, [x for x in q[name] if x not in s[name]], [x for x in s[name] if x not in q[name]]))
            flat = [x for name in PARTITION for x in q[name]]
            if sorted(flat) != sorted(x for x in ids if x != t):
                faults.append((ax, t, "%d listed for %d other terms" % (len(flat), len(ids) - 1)))
    return diffs, faults


def run_checks(ids, words, query, scan, scan_edges, figures=None, source=None, term=DEPENDENCY_TERM):
    """-> (ok, report lines). `query` is the {axis: {term: ask}} of a Query, `scan` the {axis: {term: answers}} of the plain scan."""
    rep = []
    ok = True

    def verdict(label, good, detail):
        nonlocal ok
        rep.append("%s %s: %s" % (label, "yes" if good else "NO", detail))
        if not good:
            ok = False

    diffs, faults = differences(query, scan, ids)
    tot = dict((ax, dict((q, sum(len(query[ax][t][q]) for t in ids)) for q in QUESTIONS)) for ax in AXES)
    detail = "%d terms x %d axes = %d term-and-axis pairs, %d questions each, %d answers equal" % (
        len(ids), len(AXES), len(ids) * len(AXES), len(QUESTIONS), len(ids) * len(AXES) * len(QUESTIONS) - len(diffs))
    if diffs:
        by_q = {}
        for d in diffs:
            by_q.setdefault(d[2], []).append(d)
        detail += "; DIFFER " + " | ".join("%s %d (%s %s: only query %s, only scan %s)" % (
            q, len(v), v[0][0], v[0][1], _sample(v[0][3], 3), _sample(v[0][4], 3)) for q, v in sorted(by_q.items()))
    if faults:
        detail += "; PARTITION " + _sample(["%s %s %s" % f for f in faults], 3)
    verdict("(i) equal to the plain scan: every term, every question, both axes", not diffs and not faults, detail)
    for ax in AXES:
        rep.append("    %s: ordered pairs by answer: %s" % (ax, ", ".join("%s %d" % (q, tot[ax][q]) for q in QUESTIONS)))

    t = term
    stands = scan_standing_on(ids, scan_edges["STANDS-ON"], t) if t in ids else []
    region = query_change(query, ids, t, "STANDS-ON") if t in ids else []
    want = [t] + stands
    same = (sorted(region) == sorted(want)) and bool(region) and region[0] == t
    off = []
    if figures is not None:
        for w in [w for w in NINE if w in set(ids)]:
            n = len(query_change(query, ids, w, "STANDS-ON"))
            if figures.get(w) != n:
                off.append("%s lists %d, the figure %s" % (w, n, figures.get(w)))
    verdict("(ii) the dependency check: a change of %s (%s) lists every term in its region%s" % (t, words.get(t, "?"), ", the nine words equal the figures" if figures is not None else ""),
            same and not off and t in ids, "the change list of %s on STANDS-ON holds %d terms (itself and %d standing on it); the scan's upward walk finds %d standing on it%s" % (
                t, len(region), len(region) - 1 if region else 0, len(stands), ("; " + " | ".join(off)) if off else ""))

    if source is not None:
        bad = independence(source)
        verdict("(iv) independence: the plain scan names neither the store nor the query", not bad,
                "%d lines between the marker lines, %d name one%s" % (len(scan_block(source)), len(bad), (": " + _sample(["line %d %r" % (b[0], b[1]) for b in bad])) if bad else ""))
    return ok, rep


def query_change(query, ids, term, axis):
    """The change list of one term on one axis from answers already taken: the term, then every term it holds and every term that is the same, in the ledger's order."""
    a = query[axis][term]
    if not a["region"]:
        return []
    members = set([term] + a[HOLDS] + a[SAME])
    return [x for x in ids if x in members]


# ---------------------------------------------------------------------------------------------------------------------------------- the plants

PLANTS = (
    ("holds", "the query reads a proper subset (X holds Y) as an overlap", {"rules": {"contains": "IN"}}, HOLDS),
    ("held_by", "the query reads a proper superset (X held by Y) as an overlap", {"rules": {"inside": "IN"}}, HELD_BY),
    (ONE_COMMON, "the query reads exactly one shared term as an overlap", {"rules": {"one": "IN"}}, ONE_COMMON),
    ("overlap", "the query reads two or more shared terms as one common member", {"rules": {"many": ONE_COMMON}}, OVERLAP),
    ("default", "the query reads 'no row holds' as one common member, an implied relation, not as separate (C13)", {"default_word": ONE_COMMON}, DEFAULT),
)


def make_query(store, ids, plant=None):
    """A Query for the store; a plant is one of PLANTS' names, and its change to the reading is the only thing that differs from the real query."""
    if plant is None:
        return Query(store, ids)
    for name, _, change, _ in PLANTS:
        if name == plant:
            rules = dict(RELATION_WORD)
            rules.update(change.get("rules", {}))
            return Query(store, ids, rules=rules, default_word=change.get("default_word", DEFAULT_WORD))
    raise QueryRefused("unknown-plant", "no plant is named %r" % (plant,), [p[0] for p in PLANTS])


def run_plants(ids, words, store, scan, scan_edges, figures=None, source=None, only=None, term=DEPENDENCY_TERM):
    """-> (ok, report lines). The real query is green first; each plant must be red by check (i) with its own question among the questions that differ."""
    rep = []
    green, _ = run_checks(ids, words, make_query(store, ids).answers(), scan, scan_edges, figures, source, term)
    rep.append("REAL QUERY: %s" % ("green" if green else "RED"))
    ok = green
    for name, what, _, question in PLANTS:
        if only is not None and name != only:
            continue
        q = make_query(store, ids, name).answers()
        diffs, faults = differences(q, scan, ids)
        by_q = {}
        for d in diffs:
            by_q.setdefault(d[2], []).append(d)
        named = question in by_q
        rep.append("PLANT %s (%s): %s" % (name, what, "red, by check (i), the question '%s' differs" % question if (diffs and named) else "STAYS GREEN OR WRONG RED"))
        for qn, v in sorted(by_q.items()):
            rep.append("    %s differs on %d term-and-axis pairs, the first %s %s: only query %s, only scan %s" % (qn, len(v), v[0][0], v[0][1], _sample(v[0][3], 3), _sample(v[0][4], 3)))
        ok = ok and bool(diffs) and named
    return ok, rep


# ---------------------------------------------------------------------------------------------------------------------------------- the text of the answers

def answers_text(ids, words, query, ledger_path="", nesting_path=""):
    """ANSWERS.tsv: one line per term, axis and question: term, its word, axis, question, count, and (for same, holds, held_by, one common member and overlap) the terms each beside its word. separate and default are counts;
    separate is every other term not in the first five, and default is the part of it where a term has no region on the axis."""
    out = ["# ANSWERS (AWIG-VE2): for each term and axis, which terms it is the same as, holds, is held by, shares one common member with and overlaps, from the query over the region store",
           "# ledger: %s ; nesting table: %s" % (os.path.basename(ledger_path), os.path.basename(nesting_path)),
           "# a term no link of the axis names has no region (n for it is 0 on every listed question) and reads separate from every other term by default (C13)",
           "term\tword\taxis\tquestion\tn\tterms"]
    for t in ids:
        for ax in AXES:
            a = query[ax][t]
            for q in QUESTIONS:
                cell = "; ".join("%s %s" % (x, words[x]) for x in a[q]) if q in LISTED else ""
                out.append("%s\t%s\t%s\t%s\t%d\t%s" % (t, words[t], ax, q, len(a[q]), cell))
    return "\n".join(out) + "\n"


def ask_lines(ids, words, query, arg):
    """The report lines for one TERM:AXIS argument."""
    term, _, axis = arg.partition(":")
    if term not in ids or axis not in AXES:
        raise QueryRefused("bad-ask", "%r is not TERM:AXIS with a term of the ledger and an axis of %s" % (arg, "/".join(AXES)), [arg])
    a = query[axis][term]
    out = ["%s %s on %s: %s" % (term, words[term], axis, ("region of %d term%s" % (a["size"], "" if a["size"] == 1 else "s")) if a["region"] else "no region (no link of the axis names it); every other term reads separate by default")]
    for q in QUESTIONS:
        out.append("  %s: %d" % (q, len(a[q])))
        if q in LISTED:
            out += rs._wrap(["%s %s" % (x, words[x]) for x in a[q]], indent="      ")
    return out


def change_lines(ids, words, query, arg):
    term, _, axis = arg.partition(":")
    if term not in ids or axis not in AXES:
        raise QueryRefused("bad-ask", "%r is not TERM:AXIS with a term of the ledger and an axis of %s" % (arg, "/".join(AXES)), [arg])
    lst = query_change(query, ids, term, axis)
    if not lst:
        return ["a change of %s %s on %s reaches no term: no region (no link of the axis names it)" % (term, words[term], axis)]
    return ["a change of %s %s on %s reaches %d terms (itself and %d in its region)" % (term, words[term], axis, len(lst), len(lst) - 1)] + rs._wrap(["%s %s" % (x, words[x]) for x in lst], indent="    ")


# ---------------------------------------------------------------------------------------------------------------------------------- main

def main(argv):
    args = list(argv)
    paths = {"--nesting": DEFAULT_NESTING, "--ledger": DEFAULT_LEDGER, "--figures": None, "--write-answers": None, "--ask": None, "--change": None, "--plant": None}
    plants = False
    while args:
        a = args.pop(0)
        if a == "--plants":
            plants = True
        elif a in paths and args:
            paths[a] = args.pop(0)
        else:
            sys.stderr.write("usage: region_query.py [--plants] [--plant NAME] [--ledger P] [--nesting P] [--figures P] [--write-answers P] [--ask TERM:AXIS] [--change TERM:AXIS]\n")
            return 3
    try:
        vw.pin_standing(paths["--ledger"], paths["--nesting"])      # AWIG-CC2G: a standing file is hashed (the writer's constants) before one byte of it is parsed; a caller's own file is not pinned
        terms = rs.read_terms(paths["--ledger"])
        nest, _ = vw.read_nesting(paths["--nesting"])
        figures = rs.read_figures(paths["--figures"]) if paths["--figures"] else None
        _, table, lines = rs.build(terms, nest)
        store = rs.Store(lines, table)
        ids = [t[0] for t in terms]
        words = dict((t[0], t[1]) for t in terms)
        sids, swords, sedges = scan_links(paths["--ledger"], paths["--nesting"])
        if sids != ids:
            raise QueryRefused("scan-ids", "the plain scan reads %d ids, the store's world %d, or in another order" % (len(sids), len(ids)), [])
        scan = scan_answers(sids, sedges)
        with open(os.path.abspath(__file__), encoding="utf-8") as fh:
            source = fh.read()
        if paths["--ask"] or paths["--change"]:
            q = make_query(store, ids).answers()
            fn, arg = (ask_lines, paths["--ask"]) if paths["--ask"] else (change_lines, paths["--change"])
            sys.stdout.write("\n".join(fn(ids, words, q, arg)) + "\n")
            return 0
        if plants or paths["--plant"]:
            ok, rep = run_plants(ids, words, store, scan, sedges, figures, source, only=paths["--plant"])
        else:
            q = make_query(store, ids).answers()
            ok, rep = run_checks(ids, words, q, scan, sedges, figures, source)
            text = answers_text(ids, words, q, paths["--ledger"], paths["--nesting"])
            again = answers_text(ids, words, make_query(store, ids).answers(), paths["--ledger"], paths["--nesting"])
            rep.append("(v) two runs byte-equal %s: %d lines, %d bytes (the command line compares two processes)" % ("yes" if text == again else "NO", text.count("\n"), len(text.encode("utf-8"))))
            ok = ok and text == again
            if ok and paths["--write-answers"]:
                with open(paths["--write-answers"], "w", encoding="utf-8", newline="") as fh:
                    fh.write(text)
    except (OSError, vw.VocabRefused, rs.RegionRefused, rs.line_form.LineFormRefused, QueryRefused, KeyError, ValueError) as e:
        sys.stderr.write("cannot run: %s\n" % e)
        return 2
    sys.stdout.write("\n".join(rep) + "\n")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
