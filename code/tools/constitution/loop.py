#!/usr/bin/env python3
# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: build-tooling · OS-architecture vocabulary (a standard-library decision loop that reads a proposed act's form first,
# then each rule in force at the act's line position by the rule's region in a store of rows, and writes one of two outputs, ALLOW citing the rule or REFUSE by name; it opens no
# file of the record, writes no row, signs nothing and edits no table).
# NON-GOAL: no offensive capability.
# Validate by reading and by running its module. Full declaration: SCOPE-STATEMENT.md. · SPDX-License-Identifier: GPL-3.0-or-later · Copyright (C) Kelvin Chau · see LICENSE and LICENSING.md
"""loop.py - THE GATE AS ONE LOOP (AWIG-GL1; design/79 v0.35 section 5.0 'the gate's reading'): gate(a, t) = [the point of the proposed act a lies in some allowed region in force at t].

    decide(act, record) -> {verdict: ALLOW | REFUSE, cite, by, at, axes, read, detail}

THE ACT is a dict with a value on each of the four axes of the interaction space (actor, operation, object, target; the situation axes follow with the rows that read them) and, optionally, `at`, its line position
(default: the next position after the last row of the record).

THE READING, in this order, the one path for every rule:
  1. FORM FIRST (L4's refusals by form: not a denial). A coordinate that is missing, a coordinate that is no thing of its axis (word 10, the value check of an injective-values dimension), an axis with no
     thing declared (word 10, a dimension not attached holds no value), a coordinate named outside the four axes: each REFUSE by name, and NO region is read (the count of asks stays where it was).
  2. THEN, for each rule IN FORCE at the act's line position (L3, L10: read from the rule's LATEST row, from its decision row to its retirement row, the segment of word 6 that the rows lay), the act's point
     is asked of the rule's region on each axis the point carries (C11: a point is in a region when its value is a member of the class on every dimension; the membership is read by the one predicate of
     tools/foundation/region_query.py, holds(), which is the answer `same` or `holds`, never a reading written here). A rule that names no class on an axis the point carries holds no point on it (an axis left out never reads 'any').
  3. ALLOW citing the first rule in force whose region holds the point (two allowed regions that overlap are two allowances, never a conflict, design/80 section 6); else REFUSE citing L4 and the axes read.
     The loop has no third output.
THE RECORD is a list of text lines in the written form of tools/refound/line_form.py, with its table, in which the region store (tools/foundation/region_store.py) writes a region (a `region` row with its
`holds` rows) and which also holds, per rule, `scope` rows (the class the rule names on an axis) and `approve-rule` rows (the rule's lifecycle: a decision row, and its end, a decision row with the detail existence 0). A line's position is its place in the list, from 1 (L10).
Only the words module and the region store and query are called, run and not edited. A presence test and a loop over axes are Python, not words.
"""
import sys

sys.dont_write_bytecode = True

import bisect
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))


if not __package__:                    # run by its path: the repository root on the path, the package named and imported
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
    __package__ = "tools.constitution"
    __import__(__package__)
from . import words
from . import region_query as rq
from . import births as BR          # NOTE[SW6E-M1B] the births of a record, their place and their order, are the one module's (design/88 [L2], [L4])
rs = rq.rs
line_form = rs.line_form

ALLOW, REFUSE = "ALLOW", "REFUSE"
ACT_AXES = ("actor", "operation", "object", "target")
LAW_DEFAULT = "L4"                      # the default is no: a point inside no allowed region in force is refused
SITUATION = "sit."                      # the prefix of a situation axis: a coordinate the act may carry beside the four, and an axis a rule may name
DRAFT, REGION_ROWS = "draft-rule", ("outcome", "cite", "narrows")      # NOTE[GL1] mtr :9724 (1): a draft-rule row marks a rule that is a draft; the rows beside a scope row that make up a rule's run of region rows (row_check.region_inforce_first reads the same four)
EXISTENCE = rq.EXISTENCE_NAME           # NOTE[RT1-S3] ruling 6 (mtr :9790 (6), archi :9775): the end of a rule is ONE form, the decision row with the detail EXISTENCE 0, read by region_query.life_kind; there is no retirement word
SCOPE, DECIDE, RETIRE = "scope", rq.DECIDE_NAMES[0], EXISTENCE     # the acts the loop's record adds to the store's `region` and `holds`: scope and the decision row (approve-rule, RG1's form, mtr :9593 (5)); RETIRE is the LABEL of the life kind 'ended' (a decision row with existence 0), never a row word
MISSING, NOT_A_THING, UNATTACHED, UNKNOWN_COORDINATE = "missing-coordinate", "not-a-thing-of-the-axis", "unattached-dimension", "unknown-coordinate"
NOT_OPEN = "not-open"          # NOTE[SV1P1] archi :10370: an act of an actor of the kind program at a line where it is not open is refused by form, citing no rule
PROGRAM_CLASS = "CAT.program"          # the class of the actor axis whose members are the actors of the kind program
UNDECLARED_INPUT, WRONG_FIELD, VALUE_OUTSIDE, STAMPED_SUPPLIED, REQUIRED_MISSING = "undeclared-input", "input-on-wrong-field", "input-value-outside-parameter", "stamped-field-supplied", "required-input-missing"
MADE_TOLD = "made-input-told"          # NOTE[SW6E-LF1] design/87 ADDENDUM 5: a detail that a caller hands under a name that the operation's declaration says is MADE (the code that makes the act computes it) is refused by form          # NOTE[SW6E-IN2] design/87 [L6] (a) to (e): the five refusals by form of the details of the asked act
NAME_STANDS = "name-stands"          # NOTE[SW6E-BN1] archi :12341 [A1], :12361: an act whose OWN birth row bears a name that EXISTS at the act's line (born below it, not ended below it) is refused by form: a thing is born once (words 15 and 24; the old gate's ROOT-NEG-6)
CHECK_UNREAD = "check-unread"          # NOTE[SW6E-B5C] archi ADDENDUM 36 (2) (d): an act whose operation bears a check that no reading values is refused by form, the check named (the closed side that the default gives); a failing check refuses by CHECK_BY and the cite of the check's own law
CHECK_BY = "check"
FORM_NAMES = (MISSING, NOT_A_THING, UNATTACHED, UNKNOWN_COORDINATE, NOT_OPEN, UNDECLARED_INPUT, WRONG_FIELD, VALUE_OUTSIDE, STAMPED_SUPPLIED, REQUIRED_MISSING, NAME_STANDS, MADE_TOLD, CHECK_UNREAD)
# NOTE[SW6E-IN2] the words of the rows that state an operation's inputs (design/87 [L5]; the chain's own T4 form, tools/refound/table_gen.py): a declare-input row is a relationship row, object the operation, target the input's name with the landing WORD as its one detail;
# an optional input has one row (the detail <optional>-<yes>), a default one second row of the operation's definition row (target field-default), a field the gate stamps one attribute row (stamp_actor); a parameter's definition rows are field-kind, field-shape, field-range and the choices nested in it
INPUT_LANDINGS = ("object", "target", "occurrence-time", "content", "payload", "detail", "kind", "made")          # the landing words that a declare-input row writes (the chain's T4 form, tools/refound/table_gen.py LAND_*, with the hyphen of lift.LANDING_UNDERSCORE): where an input stands in the act; the first two are fields of the act
FIELD_KIND, FIELD_SHAPE, FIELD_RANGE, FIELD_DEFAULT = "field-kind", "field-shape", "field-range", "field-default"
OPTIONAL_WORD, YES_WORD, STAMP_WORD = "optional", "yes", "stamp_actor"
SHAPE_ONE_DOT, SHAPE_TUPLE, NOT_STATED, LINE_OF_NUMBERS, TWO_CHOICES = "one dot", "tuple", "not stated", "line of numbers", "two choices"          # the shapes, the written value of an unstated range and the kinds of word 10 that a detail's reading names (the row checker's check 4 reads the same words)
NUMBER_RE = re.compile(r"^-?[0-9]+(\.[0-9]+)?$")
ID_RE = re.compile(line_form.ID_PATTERN)          # an id token, the written form's own pattern
DETAIL_RE = re.compile("(%s)-(.+)" % line_form.ID_PATTERN)          # the detail of a row on a field: <the input's id>-<the typed value>
ID_PAIR_RE = re.compile("(%s)-(%s)" % (line_form.ID_PATTERN, line_form.ID_PATTERN))          # the detail of an attribute row: <the attribute's id>-<the value's id>
# NOTE[SW6E-PVIII] (archi :11961, :12048 (2); mtr's [S2]): THE WORDS OF A CLASS THAT FOLLOWS THE SUCCESSION ACTS. A class of the law table with the word chain-end lists the HOLDER of the chain's end; one with chain-next lists the ACCEPTED SUCCESSOR that stands (nothing when none stands). The record carries the class's
# cell as five small classes named <class>.<word>.<role> (the start, then four operations by their part in the fold): the names of the operations and the actor are in those rows, and in no line of this module. The fold is read from the act rows below the line, as the old gate's fold is read from its record.
CHAIN_WORDS = ("chain-end", "chain-next")
CHAIN_ROLES = ("start", "designate", "accept", "clear", "move")
# NOTE[SW6E-CL-1] (archi :12178 (4), :12214; mtr's two conditions :12180 (2)) THE FORM 'A CLASS LESS A CLASS'. A class of the law table with the cell less:<first>:<left-out> is written as two small classes <class>.less.first and <class>.less.out, each listing the NAME of one class and no more; the class lists no member of its own.
# THE ONE MEMBER READING holds a value in it when the value is a member of the first class at the act's line and a member of the left-out class at none: both sides are read by that same reading, at the same line, so a left-out class that follows the succession acts (a chain class) is read at the act's line (condition 1) and is itself a class, never a list (condition 2).
LESS_PARTS = ("first", "out")
# NOTE[SW6E-RL-1B] (archi :12344, :12360 [A1]) THE FORM 'A CLASS INSIDE A CEILING': a class of the law table with the cell inside:<axis>:<ceiling class>[;...][|...] lists no member; its cell is written as small classes <class>.inside.<box>.<k>, each ON THE NAMED AXIS and listing the name of its ceiling class.
# THE ONE MEMBER READING holds a rule or a draft in it when, on EVERY axis of ONE box, the rule's own scope class on the axis (read at the act's line from the rule's own rows, the act's own write among them) is the same as or lies inside the ceiling class: region_query.holds over the two member sets.
INSIDE_AUX = re.compile(r"^(.+)\.inside\.(\d+)\.(\d+)$")
# NOTE[SW6E-P4A] (archi :13381, :13394 [A1]; part 4, sitting 1) THE FORM 'A CLASS THAT IS THE MEET OF TWO CLASSES': a class of the law table is written as two small classes <class>.meet.first and <class>.meet.second, each listing the NAME of one class and no more; the class lists no member of its own.
# THE ONE MEMBER READING holds a value in it when the value is a member of the first class at the act's line AND a member of the second at the same line: both sides are read by that same reading (the twin of 'a class less a class', which reads the left-out class at none).
MEET_PARTS = ("first", "second")
MEET_AUX = re.compile(r"^(.+)\.meet\.(first|second)$")
# NOTE[SW6E-P4A] (archi :13394 [A1]) THE SECOND COMPUTED FORM, GENERAL AND CUT ONCE: 'THE THINGS OF AN AXIS WHOSE OWN ROWS STATE A NAMED FACT'. A class is written as small classes <class>.fact.word (listing the NAME of the word of a link row) and, when the fact has a value, <class>.fact.value (listing the NAME of the value).
# THE ONE MEMBER READING holds a value in it when a link row of the record, below the act's line, has the value as its object, the word as its word and (where the class names a value) the value as its target: a row of the thing's own, read from the record; no list.
FACT_PARTS = ("word", "value")
FACT_AUX = re.compile(r"^(.+)\.fact\.(word|value)$")
REL_NAMES = ("CREATE-RELATIONSHIP", "op:CREATE-RELATIONSHIP")          # NOTE[BLOCK1] the act word of a relationship row: a placement and a kind link are relationship rows
NEST_IN, NEST_OUT = ("NS", "EM"), ("NSi", "EMi")          # NOTE[BLOCK1] word 9 (design/79 lines 109-110): NS "nested at the edge" and EM "nested in the core" both read A INSIDE B; NSi and EMi are their converses (A contains B). No other geometry word (AD, IN) is nesting
BIRTH_PREFIX = "CREATE-"          # NOTE[BLOCK1] the births of a write: CREATE-INFO, CREATE-OP, CREATE-ACTOR, CREATE-VIEW (a relationship row is a link, not a birth)
MARK = "class:kind"               # the creator's one class that lists the kind classes (the ruling of 14 Nov, part 1; the word of :10033): a kind link is told by its TARGET, a kind class this class lists, never by its written word
PLACEMENT, KIND_LINK = "placement", "kind link"          # the two links of a creating row's write that the decider reads (AWIG-MB1 part C, design point 1)
VALUE, MEMBERS_TOLD_BY = "value", "members-told-by"          # AWIG-FR1 part 1C (archi :10386, :10460, :10468): the third link of a birth write, a set's ONE value on the founder's dimension: a link row from the set to its choice, the dimension's word its detail; the choice is born before the set
LATER, UNBORN, OTHER_WORD = "later", "unborn", "other-word"          # why a link of the thing is left out of its write: its other end is born at or after the act's line, or nowhere; another word into no kind class
CREATE_RULE, GRANT, CREATE_INFO, CREATE_REL, GRANT_FAMILY = "CREATE-RULE", "GRANT", "CREATE-INFO", "CREATE-RELATIONSHIP", "GRANT/"          # AWIG-RH2 v2 part 1: the operations an act of a write is told by (read from the record's table by their spelling there) and the name family of the openness grant's rules
RULE_ROWS = (DRAFT, SCOPE, DECIDE) + REGION_ROWS          # the act words of a rule's own rows
FORM_ACT, FORM_RULE, FORM_BIRTH, FORM_LINK, FORM_OWN, FORM_LISTED, FORM_NO_BIRTH, FORM_UNTOLD = "act", "rule", "birth write", "link of a birth write", "act of its own", "listed", "no birth", "untold"          # the forms a row's write is told by
PLACE_WORD = "lies_in"          # NOTE[SW6E-PIV-D] archi :12047 (b), mtr :12094: the attribute word of the place row of a definition (PART IV-B) and the word of the ONE detail on the object of a founding row (PART IV-C lays it): <this word's id>-<the place's id>; named here as the founding words are, never an input's name
CREATE_OP_WORD, MINT_WORDS, FOUNDED_AXES, ROOT = "CREATE-OP", ("mints", "mints_from"), ("object", "target"), "root"          # NOTE[SW6E-PIV] archi :11805 (1), :11814 (1), :11830: the row that defines an operation (its object carries the detail <founding word id>-<value id>, the founding words of PART IV-A), the two founding words, the axes whose line a founded thing is a dot of (the object line, and the target line by R14), and the root a founded thing lies in (the thing the record's placements nest into)
BIRTH_LINES = {"CREATE-OP": "operation", "CREATE-ACTOR": "actor", "CREATE-ACCOUNT": "actor"}          # NOTE[SW6E-PVII-A] archi :11905 (2), :11911 (c): the act word of a birth write -> the axis whose line the thing that the birth row bears is a dot of (a new operation is a dot of the operation line, a new actor of the actor line); the ONE list, read by the decider and by the comparison tool
CLASSIFY_WORD = "classifies"          # NOTE[SW6E-PVII-A] archi :12045 [C1]: the attribute word of an operation's definition row (the detail <this word's id>-<a value's id> on the object of its CREATE-OP row) that marks the operation as one that classifies: the operation that classifies is named by a row, never by the code
SOURCE_WORD = "field-range"          # NOTE[SW6E-PV-G] the word of a class's definition row that names the WORLD it lists (its nesting source); the other value of the word, 'not stated', names no world (a thing that no link places in anything is no world)
# NOTE[SW6E-B4A1] (archi :13054 (a), :13065; mtr's cuts :13078, :13087 and the world step of 7 Dec) THE EVALUATOR: a class that the decider COMPUTES at the act's line reads no list. (1) a class told by a WORLD (its definition row names the world: SOURCE_WORD) holds a thing when the recorded nesting chain of the thing reaches the world (the scratch world lays one place link into the root for each thing it births, scenarios.py SP-1); (2) a NESTING class (DEPTH.<..> on the stamp-depth axis) holds a thing when the class is in its recorded chain.
# KEPT ON THEIR LISTING, NAMED: (a) the classes of packs that a world tells and the DRAFTS delegation classes (a class told by a world AND an operation is no class of a world alone) (WORLD_LISTED), until part 4b (archi :13065, mtr :13108); (b) the KIND SETS (OBJ.<k>, TGT.<k>) keep the listing of their own kind class and of the few things that keep theirs (an actor, a K-z thing, a name a record already tells), named at PART KD-1: every other thing of a kind carries ONE kind link stated at its birth and is a member by the one reading (its own kind step, then nesting steps, a kind of a kind among them); (c) every class that no world and no nesting step tells (ACTIVITIES, ACTIVITIES@system, PACKS.hand, VIEW.system and its like). (e) a coordinate whose recorded chain reaches no world (no place that a class's definition row names), the founding's kind classes and the scenario's mirrored case fixtures among them, keeps the listing of a class told by a world until a row places it (mtr :13116, :13129); a placed coordinate is answered by the chain alone.
WORLD_LISTED = ("PACKS.", "DRAFTS.")          # NOTE[SW6E-B4A1] the classes told by a world that keep their listing until part 4b (the name prefixes of the classes of packs and of the delegation classes of drafts)
NESTING_CLASS_PREFIX, NESTING_AXIS = "DEPTH.", "sit.stamp-depth"          # NOTE[SW6E-B4A1] the nesting classes of the stamp depth: the prefix of their names and their axis
KIND_CLASS_PREFIX, KIND_AXIS_PREFIX = "class:", {"object": "OBJ.", "target": "TGT."}          # NOTE[SW6E-KD1] the spelling of the kind class of a kind (the same word as the generator's KIND_CLASS_PREFIX and the comparison's kind_class_of) and the name prefix of a kind set on each axis
UP_TO_END = float("inf")          # NOTE[SW6E-M1B] the line that no birth reaches: asked "born below it", it reads "born anywhere in the record" (a birth below no line at all)
ROOT_KIND = "space:"          # NOTE[SW6E-PLT-D] the kind prefix under which the record's root is born where it holds more than one birth spelled 'root' (the governed space, R16's root; the pack's own thing 'root' and the field 'root' of a rule operation are other births): root_birth below is the ONE rule, read by the decider and by the chain's resolve of the side file's 'root'


def root_birth(names):
    """-> the canonical name of the record's root among `names` (the canonical names of its births), or None. NOTE[SW6E-PLT-D] ONE rule for the root's birth, the decider's and the chain's: the name ROOT under the root kind (ROOT_KIND + ROOT) where the record holds one; else ROOT bare. A record that holds
    no other birth spelled ROOT (a scratch record) reads as before. Computed from the names, never a list of births; nothing is stored."""
    held = names if isinstance(names, dict) else BR.first_births(names)          # NOTE[SW6E-PD-1] a dictionary of births is asked as it stands: the answer is the same, with no copy of every name for each ask; NOTE[SW6E-M1B] any other collection of names is the births module's map
    return ROOT_KIND + ROOT if BR.born_before(held, ROOT_KIND + ROOT, UP_TO_END) else (ROOT if BR.born_before(held, ROOT, UP_TO_END) else None)


REF = words.Ref("a", "b", lambda d: 1 if d == "a" else 0, measure=1)       # the reference words 6 and 10 are read under: two different dots, one tagged, a measure


class AxisQuery(rq.Query):
    """The region query over the axes of the interaction space. NOTE[GL1] rq.Query builds its sets over the two vocabulary axes of the module; this reads the same answers over the axes given (same words, same rules table).
    lines[axis][term] = (the region's members in row order, the line position of each one's holds row): what the member set of a term is read from at a line (the ruling of 13 Nov on membership, M2)."""

    def __init__(self, store, ids, axes):
        self.ids = list(ids)
        self.rules = dict(rq.RELATION_WORD)
        self.default_word = rq.DEFAULT_WORD
        self.sets, self.lines = {}, {}
        for ax in axes:
            self.sets[ax], self.lines[ax] = {}, {}
            for t in self.ids:
                a = store.ask_term(t, ax)
                if a["found"]:
                    self.sets[ax][t] = frozenset(a["members"])
                    rec = store.regions[a["id"]]
                    self.lines[ax][t] = (tuple(rec["members"]), tuple(rec["member_lines"]))

    def grown(self, store, ids, axes, touched):
        """NOTE[SW6E-PD-1] the same sets and lines over the store a growth made, read again ONLY for the pairs (term, axis) whose region a new row touched; the order of every dictionary is the order a whole read gives (the terms in the order of `ids`). The query this one grew from is not changed."""
        new = object.__new__(AxisQuery)
        new.ids, new.rules, new.default_word = list(ids), dict(rq.RELATION_WORD), rq.DEFAULT_WORD
        by_axis = {}
        for t, ax in touched:
            by_axis.setdefault(ax, set()).add(t)
        new.sets, new.lines = {}, {}
        for ax in axes:
            if ax not in by_axis and ax in self.sets:
                new.sets[ax], new.lines[ax] = self.sets[ax], self.lines[ax]
                continue
            old_s, old_l, again = self.sets.get(ax, {}), self.lines.get(ax, {}), by_axis.get(ax, ())
            new.sets[ax], new.lines[ax] = {}, {}
            for t in new.ids:
                if t in again:
                    a = store.ask_term(t, ax)
                    if a["found"]:
                        new.sets[ax][t] = frozenset(a["members"])
                        rec = store.regions[a["id"]]
                        new.lines[ax][t] = (tuple(rec["members"]), tuple(rec["member_lines"]))
                elif t in old_s:
                    new.sets[ax][t], new.lines[ax][t] = old_s[t], old_l[t]
        return new


GrowRefused = rs.GrowRefused          # NOTE[SW6E-PD-1] a record that cannot take rows laid at its end: .name says why; the caller builds the record whole from the lines


class _Cow(dict):
    """NOTE[SW6E-PD-1] a dictionary of lists (or of dictionaries) made from one the record it grew from still holds: a value is copied the first time it is asked for with setdefault, so that a row read into it never changes the record this one grew from; `own` = the keys written (copied or born) here."""

    def __init__(self, base):
        dict.__init__(self, base)
        self.own = set()

    def setdefault(self, key, default=None):
        if key in self:
            if key not in self.own:
                v = dict.__getitem__(self, key)
                dict.__setitem__(self, key, list(v) if isinstance(v, list) else (_Cow(v) if isinstance(v, dict) else v))
                self.own.add(key)
            return dict.__getitem__(self, key)
        dict.__setitem__(self, key, default)
        self.own.add(key)
        return default


class Record(object):
    """The record read back from its lines: the store's regions, each rule's scope (axis -> class) and lifecycle rows [(line position, approve-rule | existence)] in line order (the label `existence` is a decision row with the detail existence 0)."""

    def __init__(self, lines, table, axis_ids=False):
        self.lines = list(lines)
        self.table = table
        self.axis_ids = axis_ids           # NOTE[GL1] --copy: the master record's rows write an axis as an id (the detail of a region, holds and scope row); the loop names an axis by the table's name for that id. False = the scratch record, which writes the name
        self.store = rs.Store(self.lines, table)
        self._table_read = self.table_reading(table)          # NOTE[SW6E-PD-1] every name the Record reads from its table, read ONCE here, by the one function a growth asks again
        self.existence, self.cut, self.root, self._place_id, self._classify_id, self._mint_ids, self.mark = self._table_read          # NOTE[RT1-S2] the existence parameter, when the record births one (the copy births none: every decision reads IF_DECIDE, case E4); NOTE[RT1-S3] the cut: the oath row that ends installation (the creator's last act), a scratch record births none; NOTE[SW6E-PLT-D] the root of the copy is the ONE birth the chain resolves the side file's 'root' to (root_birth), a scratch record holds the one bare 'root'; NOTE[SW6E-PIV-D] the place word, [C1] the classify word, the founding words; no mark in the record: no kind class and no kind step
        self.scope = {}                    # rule -> {axis: class} as the scope rows stand at the END of the record (kept for readers of a whole record)
        self.scope_log = {}                # NOTE[RT1-S3] rule -> [(line position, axis, class)]: the scope rows in line order; the scope in force is the fold of those at or before the rule's in-force row
        self.rows = {}                     # NOTE[RT1-S3] rule -> [(line position, kind)] in the kinds region_query.in_force reads (IF_REGION, IF_DRAFT, IF_DECIDE, IF_RETIRE): the ONE in-force reading is asked of these
        self.versions = {}                 # rule -> [(line position of a decision row, {axis: class} in effect at it)]: a scope row takes effect at the rule's next decision row (a narrowing is a later scope row and a later decision row); kept for the stamper
        self.life = {}
        self.edges = []                    # NOTE[BLOCK1] [(child, parent)] the nesting links of the record (NS and EM rows, and the converses read the other way): A inside B, word 9
        self.edge_lines = []               # the line position of each link of edges, in the same order: a link counts for an act at a line below it (the ruling of 13 Nov, M2)
        self.runs = {}                     # NOTE[SV1P1] program -> [(line position, act word)] the rows of the three act words of a program's run (region_query.RUN_KINDS), keyed by their object: region_query.open_at is asked of these
        self.links = []                    # EVERY link row of the record with a word, [(from, to, word)]: a nesting word read child to parent as edges reads it, any other word (tier, IN, AD, made-by, ...) from the object to the target's thing
        self.link_lines = []               # the line position of each link of links, in the same order (a kind link is told by its target, so a link of every word is kept: the ruling of 14 Nov, part 4; the word of :10033)
        self._ifr, self._scopes, self._marks = {}, {}, {}
        self.founding = set()              # NOTE[SW6E-PIV] the operations whose definition row in the record carries a founding word (mints or mints_from): read from the rows, never listed here
        self.founded, self._found, self._found_lines, self._found_sig = {}, [], [], [0]          # thing -> the line of the founding row that bore it; the same as (line, thing) in line order, the lines, and a running signature of the things born by line (the key of a reading that counts them)
        self.founded_in = {}               # NOTE[SW6E-PIV-D] thing -> the place that its birth row's object detail names (only for a founded thing whose birth row names one): read from the row, never from an act's input; a thing with no entry lies in the root
        self.born_on, self._born_lines, self._born_sig = [], [], [0]          # NOTE[SW6E-PVII-A] [(line, axis, thing)] the things whose birth row is a row of an operation-making or actor-making act (BIRTH_LINES), in line order, the lines, and a running signature of them: read from the rows, never stored in the record
        self.classifying = set()          # NOTE[SW6E-PVII-A] [C1] the operations whose definition row carries the classify word (CLASSIFY_WORD): read from the rows
        self._classified, self._class_lines = {}, []          # thing -> [(line, the band that the row names)] the rows of a classifying operation that name a thing and a band (the object, and the target where it is another thing), in line order; the lines of all of them
        self._succ_classes, self._chain_ops, self._chain_rows, self._chain_lines, self._chain_memo = self.read_chain_classes()          # NOTE[SW6E-PVIII] the classes of the record that follow the succession acts, read from the regions that carry their cells
        self._less = self.read_less_classes()          # NOTE[SW6E-CL-1] the classes of the record that are a class less a class, read from the regions that carry their two names
        self._inside = self.read_inside_classes()          # NOTE[SW6E-RL-1B] the classes of the record that are a class inside ceilings, read from the regions that carry their boxes
        self._meet = self.read_meet_classes()          # NOTE[SW6E-P4A] the classes of the record that are the meet of two classes, read from the regions that carry their two names
        self._fact = self.read_fact_classes()          # NOTE[SW6E-P4A] the classes of the record that are the things whose own rows state a named fact, read from the regions that carry the word (and the value)
        self._fact_words = frozenset(w for w, _v in self._fact.values()) | frozenset((VIEW_OF_WORD, "made-by"))          # NOTE[SW6E-P4A] the words that a fact class names: a row whose act word is one of them is kept in _worded as it is read (the other rows are not); NOTE[SW6E-P4B] and the two words that the reader of a draft's scope reads: the view of an actor class, the maker of a thing
        self._worded = {}          # NOTE[SW6E-P4A] act word -> [(line, object, target)] the rows of the words of _fact_words, in line order
        self._fact_index = None          # NOTE[SW6E-P4A] (the count of rows it was made from, {word: {object: [(line, target)]}}): made at the first fact class asked, made again when a growth added rows
        self.input_rows, self.param_rows = {}, {}          # NOTE[SW6E-IN2] operation -> [(line, kind, name, extra)] the rows that state its inputs (declare, optional, default, stamp); parameter -> [(line, kind, value)] the rows of a parameter's definition (field-kind, field-shape, field-range, choice): read from the rows, kept in line order
        self._pend, self._outcomes = {}, set()          # NOTE[SW6E-PD-1] the scope rows no decision row has taken up, and the rules with an outcome row: read while the rows are read, kept so that rows laid at the end read on
        for pos, ln in enumerate(self.lines, 1):
            self.read_row(pos, line_form.decode_line(ln, table)[0])
        self.read_rules()
        self.terms = list(dict.fromkeys(rec["term"] for rec in self.store.regions.values()))          # NOTE[SW6E-PD-1] the terms in the order of their first region, the one pass (the list test it replaces was a pass for each region)
        self.axes = sorted(set(self.axis_name(rec["axis"]) for rec in self.store.regions.values()))
        self.query = AxisQuery(self.store, self.terms, self.axes)
        self.asked = 0                                                 # the count of membership asks: form refusals leave it where it was
        self._dim = {}
        self._spans = {}
        self._thing_sets = {}
        self._things, self._sets_at, self._region_lines = {}, {}, {}
        for rec in self.store.regions.values():          # axis -> the line position of each region row of the axis, in row order (M4: a thing of the axis at a line is a term whose region row stands below the line)
            self._region_lines.setdefault(self.axis_name(rec["axis"]), []).append(rec["line"])
        self._in_order = dict((ax, ls == sorted(ls)) for ax, ls in self._region_lines.items())
        # THE CHAIN's ROWS (the ruling of 14 Nov, part 4), each kept with its line: the mark, found ONCE by its name in the names table and then read by rows; the member lines into it; every link of a thing; and for each axis, from a
        # member to the sets that list it (built from the store's lists, whose shape is unchanged)
        self._kind_rows = [(p, a) for (a, b, w), p in zip(self.links, self.link_lines) if self.mark is not None and b == self.mark and a != self.mark and (w in NEST_IN or w in NEST_OUT)]
        self._kind_lines = [p for p, _ in self._kind_rows]
        self._ups = {}                     # thing -> [(line position, the link's other end, the word is a nesting word)] in line order
        for (a, b, w), p in zip(self.links, self.link_lines):
            self._ups.setdefault(a, []).append((p, b, w in NEST_IN or w in NEST_OUT))
        self._lists = {}                   # axis -> {member: [(line position of its holds row, the term whose region lists it)]} in line order
        for rec in self.store.regions.values():
            for m, p in zip(rec["members"], rec["member_lines"]):
                self._lists.setdefault(self.axis_name(rec["axis"]), {}).setdefault(m, []).append((p, rec["term"]))
        for by in self._lists.values():
            for v in by.values():
                v.sort()
        self._holds_lines = dict((ax, sorted(p for v in by.values() for p, _ in v)) for ax, by in self._lists.items())
        self._kinds, self._chains, self._own_chains = {}, {}, {}
        self.laid_from = None              # NOTE[SW6E-PV-G] the line from which the rows are a world's own laid acts (found_from; the comparison's lay): a thing born from there on, that no row places, lies in the root; None: the record's own founding places what it places
        self._worlds = set(b for (a_, b, w_) in self.links if w_ in NEST_IN) | set(a_ for (a_, b, w_) in self.links if w_ in NEST_OUT)          # NOTE[SW6E-PV-G] the things that other things lie in (the ends of the nesting links)
        self._source_links = [(a_, b_, p_) for (a_, b_, w_), p_ in zip(self.links, self.link_lines) if w_ == SOURCE_WORD and a_ != b_]          # NOTE[SW6E-PV-G] the links of the word SOURCE_WORD, kept with their lines
        self._sources = self.read_sources()          # NOTE[SW6E-PV-G] class -> [(line, world)] its nesting sources, read from the definition rows of the record (a link of the word SOURCE_WORD to a thing that other things lie in)
        self._own_regions = None           # term -> [(line of its region row, axis, region, [lines of the term's own holds rows into it])], built at the first call of write_of (the write's region part, returned apart)

    @staticmethod
    def table_reading(table):
        """NOTE[SW6E-PD-1] every name the Record reads from its names table (never from a row): (the existence parameter's id, the cut = the position of the recording office's birth, the root's canonical name, the place word's id, the classify word's id, the founding words' ids, the mark). The ONE function: a build reads it once, and a growth asks it again of the table the new rows come with, and refuses by name when it changed."""
        births = table.births
        return (table.id_of("existence") if "existence" in births else None, births.get("recording-office"), root_birth(births),
                table.id_of(PLACE_WORD) if PLACE_WORD in births else None, table.id_of(CLASSIFY_WORD) if CLASSIFY_WORD in births else None,
                frozenset(table.id_of(w) for w in MINT_WORDS if w in births), MARK if MARK in births else None)

    def read_sources(self):
        """NOTE[SW6E-PV-G] class -> [(line, world)] from the kept links of the word SOURCE_WORD whose far end is a thing that other things lie in"""
        out = {}
        for a_, b_, p_ in self._source_links:
            if b_ in self._worlds:
                out.setdefault(a_, []).append((p_, b_))
        return out

    def read_row(self, pos, row):
        """NOTE[SW6E-PD-1] THE ONE READING OF A ROW into the Record's readings (the body of the pass the build makes over its lines, and of the pass a growth makes over the rows laid at the end): nothing here reads a later row."""
        act = row["action"]
        self.read_founding(pos, row)
        self.read_inputs_row(pos, row)
        if self._fact_words and isinstance(act, str) and act in self._fact_words and row.get("object") is not None:
            self._worded.setdefault(act, []).append((pos, row["object"], row.get("target")))          # NOTE[SW6E-P4A] a row of a word that a fact class names (an act word such as made-by): the thing's own row that states the fact
        if isinstance(act, line_form.Detailed) and act.value == SCOPE:
            self.scope.setdefault(row["object"], {})[self.axis_name(act.extra)] = row["target"]
            self.scope_log.setdefault(row["object"], []).append((pos, self.axis_name(act.extra), row["target"]))
            self.rows.setdefault(row["object"], []).append((pos, rq.IF_REGION))
            self._pend.setdefault(row["object"], {})[self.axis_name(act.extra)] = row["target"]
        elif act in REGION_ROWS and row.get("object") is not None:
            self.rows.setdefault(row["object"], []).append((pos, rq.IF_REGION))
            if act == "outcome":
                self._outcomes.add(row["object"])
        elif act in REL_NAMES:
            edge = self.nest_edge(row.get("object"), row.get("target"))          # NOTE[BLOCK1] a relationship row whose target carries NS or EM (or a converse) is a nesting link
            if edge is not None:
                self.edges.append(edge)
                self.edge_lines.append(pos)
            link = self.any_link(row.get("object"), row.get("target"))
            if link is not None:
                self.links.append(link)
                self.link_lines.append(pos)
        elif act in rq.RUN_KINDS and row.get("object") is not None:
            self.runs.setdefault(row["object"], []).append((pos, act))
        elif act in (DRAFT, DECIDE):
            if act == DRAFT:
                self.rows.setdefault(row["object"], []).append((pos, rq.IF_DRAFT))          # PLANT-6-SITE
            else:
                obj, kind = row["object"], act
                if isinstance(obj, line_form.Detailed):           # NOTE[RT1-S2] a decision row carries its detail on its object piece (name:detail): the rule is the name, the detail is read by the one life reading
                    obj, kind = obj.value, rq.life_kind(act, [row["object"].extra], self.existence)
                    kind = DECIDE if kind == rq.IF_DECIDE else (RETIRE if kind == rq.IF_RETIRE else act)
                self.life.setdefault(obj, []).append((pos, kind))
                self.rows.setdefault(obj, []).append((pos, rq.IF_DECIDE if kind == DECIDE else rq.IF_RETIRE))
                if kind == DECIDE:
                    cur = dict(self.versions[obj][-1][1]) if obj in self.versions else {}
                    cur.update(self._pend.pop(obj, {}))
                    self.versions.setdefault(obj, []).append((pos, cur))

    def id_name(self, text):
        """NOTE[SW6E-IN2] the name that an id text names in the record's names table, or None (a text that is no id, or an id the table does not hold)"""
        try:
            return self.table.names[line_form.parse_id(text)]
        except (KeyError, IndexError, ValueError, TypeError, line_form.LineFormRefused):
            return None

    def read_inputs_row(self, pos, row):
        """NOTE[SW6E-IN2] (design/87 [L5]) THE ROWS THAT STATE AN OPERATION'S INPUTS, kept in line order beside the others and read by nothing before an act's details are asked: a declare-input row (the landing word is the one detail of the target), an optional row, a default row, a stamp row;
        a parameter's definition rows (kind, shape, range, the choices nested in it). Nothing here reads a later row."""
        act, obj, tgt = row["action"], row.get("object"), row.get("target")
        if act in REL_NAMES:
            if not (isinstance(obj, str) and isinstance(tgt, line_form.Detailed) and isinstance(tgt.value, str) and isinstance(tgt.extra, str)):
                return
            extra = tgt.extra
            if extra in INPUT_LANDINGS:
                self.input_rows.setdefault(obj, []).append((pos, "declare", tgt.value.split("#")[0], extra))
                return
            word = self.id_name(extra) or extra          # the master record writes a word as an id, the scratch record as its text
            if word in (FIELD_KIND, FIELD_SHAPE, FIELD_RANGE):
                self.param_rows.setdefault(obj, []).append((pos, word, tgt.value))
            elif word in NEST_IN and obj != tgt.value and tgt.value in self.param_rows:          # a choice: a thing nested in a parameter that has definition rows already (the row checker's collection)
                self.param_rows.setdefault(tgt.value, []).append((pos, "choice", obj))
            else:
                pair = ID_PAIR_RE.fullmatch(extra)
                if pair and self.id_name(pair.group(1)) == OPTIONAL_WORD and self.id_name(pair.group(2)) == YES_WORD:
                    self.input_rows.setdefault(obj, []).append((pos, "optional", tgt.value.split("#")[0], None))
        elif act == CREATE_OP_WORD and isinstance(obj, line_form.Detailed) and isinstance(obj.value, str) and isinstance(obj.extra, str):
            pair = ID_PAIR_RE.fullmatch(obj.extra)
            if not pair:
                return
            attr, value = self.id_name(pair.group(1)), self.id_name(pair.group(2))
            if tgt == FIELD_DEFAULT and attr is not None:
                self.input_rows.setdefault(obj.value, []).append((pos, "default", attr.split("#")[0], None))
            elif attr == STAMP_WORD and value is not None:
                self.input_rows.setdefault(obj.value, []).append((pos, "stamp", value.split("#")[0], None))

    def inputs_at(self, op, at):
        """NOTE[SW6E-IN2] ({input: {landings, optional, default}}, {stamped fields}) of the operation as its rows stand BELOW the line `at` (design/87 [L5]: the declare-input rows in force at the act's line). An operation with no such row holds none."""
        rows = self.input_rows.get(op)
        if not rows:
            return {}, frozenset()
        n = bisect.bisect_left(rows, (at,))
        cache = self.__dict__.setdefault("_inputs_cache", {})
        key = (op, n)
        if key not in cache:
            inputs, stamped = {}, set()
            for _pos, kind, name, extra in rows[:n]:
                if kind == "stamp":
                    stamped.add(name)
                elif kind == "declare":
                    inputs.setdefault(name, {"landings": [], "optional": False, "default": False})["landings"].append(extra)
            for _pos, kind, name, _extra in rows[:n]:
                if kind in ("optional", "default") and name in inputs:
                    inputs[name][kind] = True
            cache[key] = (inputs, frozenset(stamped))
        return cache[key]

    def definition_of(self, param, at):
        """NOTE[SW6E-IN2] {kind, shape, range, choices} of a parameter's definition rows below the line (the row checker's own collection: a kind row starts the choices again, a choice counts only once a definition row stands), or None when it has none"""
        rows = self.param_rows.get(param)
        if not rows:
            return None
        n = bisect.bisect_left(rows, (at,))
        d = None
        for _pos, kind, value in rows[:n]:
            if d is None:
                d = {"kind": None, "shape": None, "range": None, "choices": []}
            if kind == FIELD_KIND:
                d["kind"], d["choices"] = value, []
            elif kind == FIELD_SHAPE:
                d["shape"] = value
            elif kind == FIELD_RANGE:
                d["range"] = value
            elif kind == "choice":
                d["choices"].append(value)
        return d

    def value_reason(self, param, text, at):
        """NOTE[SW6E-IN2] design/87 [L6] (c): None when the value `text` of a detail lies inside the parameter's definition, else the reason. THE READING IS WORD 10's: the dimension that the definition rows build (words.dimension) and its value() decide; this method only gathers the rows into the call, as the row checker's check 4 does,
        and states no second reading of a value. A parameter with no definition rows, a shape this check does not read, a kind that holds no setup yet and an unstated range that refuses nothing outside the choices are not read (the same listed cases as check 4)."""
        d = self.definition_of(param, at)
        if d is None:
            return None
        parts = text.split("-")
        dots = len(parts) if all(ID_RE.fullmatch(x) for x in parts) else 1
        v = (self.id_name(text) or text) if ID_RE.fullmatch(text) else text
        kind, shape, rng, choices = d["kind"], d["shape"], d["range"], d["choices"]
        if shape == SHAPE_ONE_DOT:
            if dots != 1:
                return "%s: the shape is one dot and the value holds %d dots" % (param, dots)
        elif shape is not None:
            return None
        if kind is None or kind not in words.KINDS or kind == LINE_OF_NUMBERS:
            return None
        if rng == NOT_STATED and kind != TWO_CHOICES and v not in choices:
            return None
        names = tuple(dict.fromkeys(choices))
        if kind == TWO_CHOICES:
            setup = None
        elif kind == "injective values":
            setup = {"line": names} if names else None
        elif kind == "order":
            setup = {"sequence": names} if names else None
        else:
            setup = {"range": (1, len(names)), "measure": 1, "classes": dict((c, i) for i, c in enumerate(names, 1))} if names else None
        cache = self.__dict__.setdefault("_inputs_cache", {})
        key = ("dim", param, kind, names)
        if key not in cache:
            try:
                cache[key] = words.dimension(REF, param, kind, setup)
            except ValueError as e:
                cache[key] = "%s: %s" % (param, e)
        D = cache[key]
        if isinstance(D, str):
            return D
        try:
            if kind == "classes":
                D["value"](names.index(v) + 1 if v in names else len(names) + 1)
            else:
                D["value"](int(v) if (kind == TWO_CHOICES and NUMBER_RE.match(v)) else v)
        except ValueError as e:
            return "%s: %s" % (param, e)
        return None

    def read_rules(self):
        """NOTE[SW6E-PD-1] the rules of the record from the rows read so far (the end of the build's pass, and of a growth's): the second half of the build, read again over the same rows, never kept apart from them."""
        # NOTE[RT1-S3] items 1 to 3 (mtr :9790): ONE 'in force' reading, region_query.in_force, asked of each rule's rows. A decided rule is in force from the line after a decision row that stands after a region row of its own; an ASSERTED rule (region rows, an outcome row, no
        # decision row and no draft-rule row) from its last region row before the cut to its end row (a ray with none); a draft never without a decision; a decision row with no region row of its own (class A) puts nothing in force. The loop writes no reading of its own.
        decided, outcomes = set(r for r, ls in self.life.items() if any(k == DECIDE for _, k in ls)), self._outcomes
        self.asserted = {}
        for r in self.scope:
            first = rq.in_force(self.rows.get(r, []), None, self.cut)
            if r not in decided and r in outcomes and first is not None:          # a draft never reads in force (region_query.in_force): first is None for it
                self.asserted[r] = first                    # rule -> its in-force row (the last region row before the cut)
        base = list(self.life) + list(self.asserted)          # decided rules in the order of each rule's first decision or end row, then the asserted ones in the order of their first scope row
        firsts = dict((r, rq.in_force(self.rows.get(r, []), None, self.cut)) for r in base)
        self.rules = sorted(base, key=lambda r: (firsts[r] is None, firsts[r] or 0))          # NOTE[RT1-S3] ruling 4 (mtr :9790 (4)): when several rules in force allow an act, the one whose in-force row comes FIRST on the line is cited; a rule in force at no line comes last
        self.unplaced = dict((r, dict(a)) for r, a in self._pend.items() if a and r not in self.asserted)      # NOTE[GL1] rule -> {axis: class}: scope rows no later decision row takes up (a scope row takes effect at the rule's next decision row, L3, L10); listed, never applied

    def axis_name(self, extra):
        """The axis a detail names: the text itself (the scratch record), or with axis_ids the name the table gives the id (the master record's rows)."""
        return self.table.names[line_form.parse_id(extra)] if self.axis_ids else extra

    def read_founding(self, pos, row):
        """NOTE[SW6E-PIV] (archi :11805 (1), :11814 (1), :11830 (1), (3)): THE FOUNDING-WORD READING OF A BIRTH, ADDED to every reading of a birth that stands (the CREATE- spelling, a rule's draft row). A row whose action is the CREATE-OP word and whose object carries the detail <mints or mints_from id>-<value id> DEFINES a founding operation
        (the operation is the object's name). A row whose action is a founding operation and whose object is a name that THIS ROW births (the names table's birth of the name is this line: no row before it bore the name) is the birth row of that thing: the thing is a dot of the object line and of the target line, by this row alone, and lies in the root.
        A row on a name already born founds nothing (a mints_from row on a path name already born founds a second thing under a used name: not built). Nothing is stored in the record."""
        act, obj = row.get("action"), row.get("object")
        if not isinstance(act, str):
            return
        if self._chain_ops:
            self.read_chain_row(pos, row)
        self.read_lines_and_classes(pos, row)
        if act == CREATE_OP_WORD:
            if isinstance(obj, line_form.Detailed) and obj.extra.partition(line_form.JOIN)[0] in self._mint_ids:
                self.founding.add(obj.value)
            return
        if act in self.founding:
            o = obj.value if isinstance(obj, line_form.Detailed) else obj
            if isinstance(o, str) and self.table.births.get(o) == BR.position(pos - 1) and o not in self.founded:
                self.founded[o] = pos
                place = self.place_named(obj)          # NOTE[SW6E-PIV-D] the place is read from the birth row's object detail, in the same step as the birth
                if place is not None:
                    self.founded_in[o] = place
                self._found.append((pos, o))
                self._found_lines.append(pos)
                self._found_sig.append(hash((self._found_sig[-1], o, pos, place)))

    def read_chain_classes(self):
        """NOTE[SW6E-PVIII] THE CLASSES THAT FOLLOW THE SUCCESSION ACTS, from the regions of the record: a class C is one when five small classes <C>.<word>.<role> stand (the start lists ONE actor, each of the four roles lists operations), all of one word. -> (classes {C: (word, start actor)}, {operation name: [(C, role)]},
        {C: []} the rows read below, {C: []} their lines, {} the folds kept). The names of the operations and the actor are read from the rows, never written here."""
        found = {}
        for rec in self.store.regions.values():
            parts = rec["term"].rsplit(".", 2) if isinstance(rec["term"], str) else ()
            listed = tuple(m for m in rec["members"] if m != rec["term"])          # a class holds itself by its own holds row: no member
            if len(parts) == 3 and parts[1] in CHAIN_WORDS and parts[2] in CHAIN_ROLES and listed:
                found.setdefault((parts[0], parts[1]), {})[parts[2]] = listed
        chains, ops = {}, {}
        for (cls, word), roles in found.items():
            if len(roles) != len(CHAIN_ROLES) or len(roles["start"]) != 1 or cls in chains:
                continue
            chains[cls] = (word, roles["start"][0])
            for role in CHAIN_ROLES[1:]:
                for name in roles[role]:
                    ops.setdefault(self.plain_name(name), []).append((cls, role))
        return chains, ops, dict((c, []) for c in chains), dict((c, []) for c in chains), {}

    def read_less_classes(self):
        """NOTE[SW6E-CL-1] THE CLASSES THAT ARE A CLASS LESS A CLASS, from the regions of the record: a class C is one when two small classes C.less.first and C.less.out stand, each listing ONE name. -> {C: (the first class's name, the left-out class's name)}. The names are read from the rows, never written here; the class itself lists nothing."""
        found = {}
        for rec in self.store.regions.values():
            parts = rec["term"].rsplit(".", 2) if isinstance(rec["term"], str) else ()
            listed = tuple(m for m in rec["members"] if m != rec["term"])          # a class holds itself by its own holds row: no member
            if len(parts) == 3 and parts[1] == "less" and parts[2] in LESS_PARTS and len(listed) == 1:
                found.setdefault(parts[0], {})[parts[2]] = listed[0]
        return dict((cls, (parts_["first"], parts_["out"])) for cls, parts_ in found.items() if len(parts_) == len(LESS_PARTS))

    def read_meet_classes(self):
        """NOTE[SW6E-P4A] THE CLASSES THAT ARE THE MEET OF TWO CLASSES, from the regions of the record: a class C is one when two small classes C.meet.first and C.meet.second stand, each listing ONE name. -> {C: (the first class's name, the second class's name)}. The names are read from the rows, never written here; the class itself lists nothing."""
        found = {}
        for rec in self.store.regions.values():
            hit = MEET_AUX.match(rec["term"]) if isinstance(rec["term"], str) else None
            listed = tuple(m for m in rec["members"] if m != rec["term"])          # a class holds itself by its own holds row: no member
            if hit and len(listed) == 1:
                found.setdefault(hit.group(1), {})[hit.group(2)] = listed[0]
        return dict((cls, (parts_["first"], parts_["second"])) for cls, parts_ in found.items() if len(parts_) == len(MEET_PARTS))

    def read_fact_classes(self):
        """NOTE[SW6E-P4A] THE CLASSES OF THE THINGS WHOSE OWN ROWS STATE A NAMED FACT, from the regions of the record: a class C is one when C.fact.word stands listing ONE name (the word of a link row) and C.fact.value lists none or ONE (the value the row names). -> {C: (the word, the value or None)}. Read from the rows, never written here; the class itself lists nothing."""
        found = {}
        for rec in self.store.regions.values():
            hit = FACT_AUX.match(rec["term"]) if isinstance(rec["term"], str) else None
            listed = tuple(m for m in rec["members"] if m != rec["term"])
            if hit and len(listed) == 1:
                found.setdefault(hit.group(1), {})[hit.group(2)] = listed[0]
        return dict((cls, (parts_["word"], parts_.get("value"))) for cls, parts_ in found.items() if "word" in parts_)

    def states_fact(self, told, thing, at=None):
        """NOTE[SW6E-P4A] the thing's own rows state the fact (word, value or None) at the line: a row of the record whose object is the thing, whose word is the word (the detail word of a link row, or the act word of a row of the word) and whose target is the value (any target when the fact names none),
        standing below the line (no line: any). The one index of those rows by word, made once and again when a growth added rows."""
        n = len(self.links) + sum(len(v) for v in self._worded.values())
        if self._fact_index is None or self._fact_index[0] != n:
            index = {}
            for (a, b, w), p in zip(self.links, self.link_lines):
                if w in self._fact_words:
                    index.setdefault(w, {}).setdefault(a, []).append((p, b))
            for w, rows_ in self._worded.items():
                for p, a, b in rows_:
                    index.setdefault(w, {}).setdefault(a, []).append((p, b))
            self._fact_index = (n, index)
        word, value = told
        if word == SCOPE:          # NOTE[SW6E-P4B] (archi :13421 gap (b), mtr :13441 (2)) the fact 'the thing's own rows state a scope on the axis A' (word scope, value A): the thing's own scope rows below the line (the rows of a rule's draft), read from the record; no row is laid for it
            return any((value is None or a == value) and (at is None or p < at) for p, a, _c in self.scope_log.get(thing, ()))
        for p, b in self._fact_index[1].get(word, {}).get(thing, ()):
            if (at is None or p < at) and (value is None or b == value):
                return True
        return False

    def read_inside_classes(self):
        """NOTE[SW6E-RL-1B] THE CLASSES THAT ARE A CLASS INSIDE CEILINGS, from the regions of the record: a class C is one when small classes C.inside.<box>.<k> stand, each on its named axis and listing ONE name (its ceiling). -> {C: ((box 0: ((axis, ceiling), ...)), (box 1: ...))}; a class whose boxes or axes are not numbered without a gap is no such class. The names and the axes are read from the rows, never written here; the class itself lists nothing."""
        found = {}
        for rec in self.store.regions.values():
            hit = INSIDE_AUX.match(rec["term"]) if isinstance(rec["term"], str) else None
            listed = tuple(m for m in rec["members"] if m != rec["term"])          # a class holds itself by its own holds row: no member
            if hit and len(listed) == 1:
                found.setdefault(hit.group(1), {}).setdefault(int(hit.group(2)), {})[int(hit.group(3))] = (self.axis_name(rec["axis"]), listed[0])
        out = {}
        for cls, boxes in found.items():
            if sorted(boxes) == list(range(len(boxes))) and all(sorted(b) == list(range(len(b))) for b in boxes.values()):
                out[cls] = tuple(tuple(boxes[i][k] for k in range(len(boxes[i]))) for i in range(len(boxes)))
        return out

    def plain_name(self, name):
        """a name without the kind prefix of the old naming (op:, view: and the rest), as a row may spell it."""
        if isinstance(name, line_form.Detailed):
            name = name.value
        if isinstance(name, str):
            for p in line_form.KIND_PREFIXES:
                if name.startswith(p):
                    return name[len(p):]
        return name

    def read_chain_row(self, pos, row):
        """NOTE[SW6E-PVIII] a row whose action is an operation that a chain class names: kept with its line, its part, its actor and its object (the fold reads these and no other row)."""
        for cls, role in self._chain_ops.get(self.plain_name(row.get("action")), ()):
            self._chain_rows[cls].append((pos, role, self.plain_name(row.get("actor")), self.plain_name(row.get("object"))))
            self._chain_lines[cls].append(pos)

    def chain_set(self, cls, at=None):
        """NOTE[SW6E-PVIII] THE FOLD (the old gate's, read from rows): over the succession rows below the line, in line order. A designate row names the successor as its object and clears an acceptance; an accept row whose actor is that successor completes it; a clear row
        clears both; a move row, when an accepted successor stands, makes him the holder, and the fold clears; a move row with none changes nothing. -> the frozenset a class of the word lists at the line: chain-end the holder (the start until the first move), chain-next the accepted successor, or nothing."""
        word, holder = self._succ_classes[cls]
        n = len(self._chain_rows[cls]) if at is None else bisect.bisect_left(self._chain_lines[cls], at)
        key = (cls, n)
        if key not in self._chain_memo:
            named, accepted = None, False
            for _pos, role, actor, obj in self._chain_rows[cls][:n]:
                if role == "designate":
                    named, accepted = obj, False
                elif role == "accept":
                    accepted = accepted or (named is not None and actor == named)
                elif role == "clear":
                    named, accepted = None, False
                elif role == "move" and accepted and named is not None:
                    holder, named, accepted = named, None, False
            self._chain_memo[key] = frozenset((holder,)) if word == "chain-end" else (frozenset((named,)) if accepted else frozenset())
        return self._chain_memo[key]

    def chain_stands(self, cls, at=None):
        """NOTE[SW6E-PVIII] [S2] a class that follows the succession acts, read as a situation: it passes at the line when the fold's list is not empty there (the situation of a rule whose class is a chain-next class: an accepted successor stands)."""
        return cls in self._succ_classes and bool(self.chain_set(cls, at))

    def in_words(self, words_, word):
        """True when `word` (an act word, with or without a kind prefix) is one of `words_`."""
        return isinstance(word, str) and (word in words_ or any(p + word in words_ for p in line_form.KIND_PREFIXES))

    def read_lines_and_classes(self, pos, row):
        """NOTE[SW6E-PVII-A] (archi :11905 (2), :11911 (c), :12045 [C1]; mtr's text of PART VII-A): TWO MORE READINGS OF A ROW, each ONE computed step over the rows, nothing stored.
        (1) THE BIRTH ON A LINE: a row whose action is the word of an operation-making or actor-making act (BIRTH_LINES) and whose object is a name that THIS ROW births bears a thing that is a dot of the line that the word names (the operation line, the actor line), by that birth row alone.
        (2) THE CLASSIFY ROW: a row whose action is an operation that a definition row of the record marks as classifying (the CREATE-OP row's object carries the detail <classify word's id>-<a value's id>), whose object is a thing and whose target is another thing, names the band that the target is, for the object, from this line on."""
        act, obj = row.get("action"), row.get("object")
        o = obj.value if isinstance(obj, line_form.Detailed) else obj
        if not isinstance(o, str):
            return
        axis = next((a for w, a in BIRTH_LINES.items() if self.in_words((w,), act)), None)
        if axis is not None and self.table.births.get(o) == BR.position(pos - 1):
            self.born_on.append((pos, axis, o))
            self._born_lines.append(pos)
            self._born_sig.append(hash((self._born_sig[-1], axis, o, pos)))
        if self.in_words((CREATE_OP_WORD,), act) and isinstance(obj, line_form.Detailed) and self._classify_id is not None and obj.extra.partition(line_form.JOIN)[0] == self._classify_id:
            self.classifying.add(o)
        elif self.classifying and self.in_words(self.classifying, act):
            t = row.get("target")
            t = t.value if isinstance(t, line_form.Detailed) else t
            if isinstance(t, str) and t != o:
                self._classified.setdefault(o, []).append((pos, t))
                self._class_lines.append(pos)

    def band_of(self, y, at=None):
        """NOTE[SW6E-PVII-A] [C1] the band that the LATEST classify row on `y` below the line names (None: no classify row below the line): one computed reading of the rows below the line, nothing stored."""
        got = self._classified.get(y)
        if not got:
            return None
        below = [t for p, t in got if at is None or p < at]
        return below[-1] if below else None

    def place_named(self, obj):
        """NOTE[SW6E-PIV-D] (archi :12047 (b); mtr :12094 (1)): the place that the object of a founding row names: the object carries the ONE detail <the place word's id>-<the place's id> (PART IV-C), read as the table's name for that id; the name form <place word>-<name> is read as well, for a row not yet encoded.
        None where the object carries no such detail (the thing lies in the root). Nothing is stored in the record; the dictionary founded_in is read from the birth rows at the one pass that reads them, as founded is."""
        if not isinstance(obj, line_form.Detailed):
            return None
        word, sep, ref = obj.extra.partition(line_form.JOIN)
        if not sep:
            return None
        if self._place_id is not None and word == self._place_id:
            try:
                return self.table.names[line_form.parse_id(ref)]
            except (KeyError, ValueError, IndexError, TypeError, line_form.LineFormRefused):
                return None
        return ref if word == PLACE_WORD and ref else None

    def bears(self, row):
        """NOTE[SW6E-PIV-D] the name that a row of the act's own write bears: its object; for a founding row, the object's value where the object carries the place detail"""
        o = row.get("object")
        return o.value if isinstance(o, line_form.Detailed) and self.is_founding_word(row.get("action")) else o

    def is_founding_word(self, word):
        """True when `word` (an act word, with or without a kind prefix) is an operation whose definition in the record holds a founding word."""
        return isinstance(word, str) and (word in self.founding or any(p + word in self.founding for p in line_form.KIND_PREFIXES))

    def found_from(self, first):
        """NOTE[SW6E-PIV] the founding reading of the lines from the position `first` on (the rows a world laid after a record's own: scenarios.Copy.lay): the structures are copied before they grow, so no other world sees the new things."""
        self.founding, self.founded, self.founded_in = set(self.founding), dict(self.founded), dict(self.founded_in)
        self.laid_from = first if self.laid_from is None else min(self.laid_from, first)          # NOTE[SW6E-PV-G]
        self.born_on, self._born_lines, self._born_sig = list(self.born_on), list(self._born_lines), list(self._born_sig)          # NOTE[SW6E-PVII-A] the lines and classes read from the lines laid after, copied before they grow
        self.classifying, self._class_lines = set(self.classifying), list(self._class_lines)
        self._chain_rows, self._chain_lines, self._chain_memo = dict((k, list(v)) for k, v in self._chain_rows.items()), dict((k, list(v)) for k, v in self._chain_lines.items()), {}          # NOTE[SW6E-PVIII] the succession rows laid after are read into copies, and no fold of another world is kept
        self._classified = dict((k, list(v)) for k, v in self._classified.items())
        self._found, self._found_lines, self._found_sig = list(self._found), list(self._found_lines), list(self._found_sig)
        for pos in range(first, len(self.lines) + 1):
            self.read_founding(pos, line_form.decode_line(self.lines[pos - 1], self.table)[0])

    def grown(self, new_lines, table, laid=False):
        """NOTE[SW6E-PD-1] (design/86 F1 and F5: the record only grows, and what the Record keeps is a view of the lines) THE RECORD GROWN BY THE ROWS LAID AT ITS END: -> the Record that a whole build of `self.lines + new_lines` over `table` gives, with every reading it keeps equal to that build's; THIS Record is not changed (a world that shares it stays as it was).
        `table` = the names table of the longer lines (this one's table with the names the new rows birth; the names this Record reads from its table must read the same there, else the growth is REFUSED BY NAME and the caller builds again). Every row kind is taken (a region, a holds row, a link, a scope row, a decision row, a run word, a founding word, a detailed object and target): the rows are read by the ONE reading of a row (read_row), the rules and the
        lists of the post-pass again, and the readings that a new row can change are made again for what it touched only; the readings the Record makes of itself later (its lazy ones) are dropped where a new row changes them and kept where the keys they are kept by count only the rows below a line. `laid` = the rows are a world's own laid acts: the Record reads laid_from as found_from does."""
        new_lines = list(new_lines)
        if self.table_reading(table) != self._table_read:
            raise GrowRefused("table-name-read", "a name that the Record reads from its names table (the existence parameter, the recording office, the root, the place word, the classify word, a founding word or the mark) is born by the rows laid, or reads another way in the table they come with: a whole build reads it from the first row")
        first = len(self.lines) + 1
        g = object.__new__(Record)
        g.__dict__.update(self.__dict__)
        g.lines, g.table, g.asked = self.lines + new_lines, table, 0
        g.store, events = self.store.grown(new_lines, table, first)
        if events:
            chains, ops = g.read_chain_classes()[:2]
            if chains != self._succ_classes or ops != self._chain_ops:
                raise GrowRefused("succession-classes", "the rows laid change which classes follow the succession acts: a whole build reads the rows before them by those classes")
            if g.read_less_classes() != self._less:
                raise GrowRefused("less-classes", "the rows laid change which classes are a class less a class, or the two names of one: a whole build reads the rows before them by those classes")
            if g.read_inside_classes() != self._inside:
                raise GrowRefused("inside-classes", "the rows laid change which classes are a class inside ceilings, or a box of one: a whole build reads the rows before them by those classes")
            if g.read_meet_classes() != self._meet:
                raise GrowRefused("meet-classes", "the rows laid change which classes are the meet of two classes, or the two names of one: a whole build reads the rows before them by those classes")
            if g.read_fact_classes() != self._fact:
                raise GrowRefused("fact-classes", "the rows laid change which classes are the things whose own rows state a named fact, or the word or value of one: a whole build reads the rows before them by those classes")
        g.own_readings()
        for name in ("scope", "scope_log", "rows", "runs", "life", "versions", "input_rows", "param_rows"):
            setattr(g, name, _Cow(getattr(self, name)))
        g.edges, g.edge_lines, g.links, g.link_lines = list(self.edges), list(self.edge_lines), list(self.links), list(self.link_lines)
        g._worded = dict((k, list(v)) for k, v in self._worded.items())          # NOTE[SW6E-P4A] the rows of the words that a fact class names: copied, the rows laid at the end are read into the copy
        g._pend, g._outcomes = dict((k, dict(v)) for k, v in self._pend.items()), set(self._outcomes)
        n_links = len(self.links)
        rows = [line_form.decode_line(ln, table)[0] for ln in new_lines]
        for k, row in enumerate(rows):
            g.read_row(first + k, row)
        g.read_rules()
        g.terms = list(dict.fromkeys(rec["term"] for rec in g.store.regions.values()))
        g.axes = sorted(set(g.axis_name(rec["axis"]) for rec in g.store.regions.values()))
        if events:
            g.query = self.query.grown(g.store, g.terms, g.axes, set((g.store.regions[rid]["term"], g.axis_name(g.store.regions[rid]["axis"])) for _k, rid, _m, _p in events))
        region_lines, in_order = _Cow(self._region_lines), dict(self._in_order)
        lists, holds_lines = _Cow(self._lists), _Cow(self._holds_lines)
        for kind, rid, member, pos in events:
            rec = g.store.regions[rid]
            ax = g.axis_name(rec["axis"])
            if kind == "region":
                ls = region_lines.setdefault(ax, [])
                in_order[ax] = in_order.get(ax, True) and (not ls or ls[-1] < pos)
                ls.append(pos)
            else:
                lists.setdefault(ax, {}).setdefault(member, []).append((pos, rec["term"]))
                holds_lines.setdefault(ax, []).append(pos)
        g._region_lines, g._in_order, g._lists, g._holds_lines = region_lines, in_order, lists, holds_lines
        g._kind_rows, g._kind_lines, g._ups = list(self._kind_rows), list(self._kind_lines), _Cow(self._ups)
        for (a, b, w), p in zip(g.links[n_links:], g.link_lines[n_links:]):
            if g.mark is not None and b == g.mark and a != g.mark and (w in NEST_IN or w in NEST_OUT):
                g._kind_rows.append((p, a))
                g._kind_lines.append(p)
            g._ups.setdefault(a, []).append((p, b, w in NEST_IN or w in NEST_OUT))
        new_links = list(zip(g.links[n_links:], g.link_lines[n_links:]))
        g._worlds = set(self._worlds) | set(b for (a, b, w), _p in new_links if w in NEST_IN) | set(a for (a, b, w), _p in new_links if w in NEST_OUT)
        g._source_links = self._source_links + [(a, b, p) for (a, b, w), p in new_links if w == SOURCE_WORD and a != b]
        g._sources = g.read_sources()
        for name in ("_values", "_sides", "_term_set", "_rule_writes", "_detailed_rows", "_creating_cache", "_inputs_cache"):          # the readings the Record makes of itself later: made again at the next ask
            g.__dict__.pop(name, None)
        g._own_regions = None
        idx = self.__dict__.get("_acts_index")
        if idx is not None:          # the index of the acts is read in full by the first ask that needs it: where it stands, it is grown by the rows laid and never read again from the first line
            idx = g.__dict__["_acts_index"] = {"link": dict(idx["link"]), "region": dict(idx["region"]), "holds": dict(idx["holds"]), "creates": _Cow(idx["creates"]), "values": _Cow(idx["values"])}
            idx["link"].update(zip(g.link_lines[n_links:], g.links[n_links:]))
            for kind, rid, member, pos in events:
                if kind == "region":
                    idx["region"][pos] = g.store.regions[rid]["term"]
                else:
                    idx["holds"][pos] = (member, g.store.regions[rid]["term"])
            for k, row in enumerate(rows):
                g.index_act_row(idx, first + k, row)
        touched = set(g.rows.own) | set(g.scope_log.own) | set(g.life.own)          # the rules a new row names: what is kept by rule is read again for them
        g._marks = dict((k, v) for k, v in self._marks.items() if k not in touched)
        g._ifr = dict((k, v) for k, v in self._ifr.items() if k[0] not in touched)
        g._scopes = dict((k, v) for k, v in self._scopes.items() if k[0] not in touched)
        g._spans = dict((k, v) for k, v in self._spans.items() if k not in touched)
        g._dim = dict((k, v) for k, v in self._dim.items() if not isinstance(k, str))          # kept by the axis alone when asked with no line: the whole record's, which grew
        g._thing_sets = dict((k, v) for k, v in self._thing_sets.items() if not isinstance(k, str))
        g._chains = dict((k, v) for k, v in self._chains.items() if k[2] is not None)          # a chain asked with no line reads every row of the record
        g._own_chains = {}
        g._things, g._sets_at, g._kinds = dict(self._things), dict(self._sets_at), dict(self._kinds)          # kept by what they count below a line: the rows laid are at and after every line the Record was asked at
        if laid:
            g.laid_from = first if self.laid_from is None else min(first, self.laid_from)          # NOTE[SW6E-PV-G]
        return g

    def own_readings(self):
        """NOTE[SW6E-PD-1] copies of the readings of the founding rows, the lines and classes, and the succession rows (as found_from copies them): the rows read after are read into copies, and no fold of another world is kept"""
        self.founding, self.founded, self.founded_in = set(self.founding), dict(self.founded), dict(self.founded_in)
        self.born_on, self._born_lines, self._born_sig = list(self.born_on), list(self._born_lines), list(self._born_sig)
        self.classifying, self._class_lines = set(self.classifying), list(self._class_lines)
        self._chain_rows, self._chain_lines, self._chain_memo = dict((k, list(v)) for k, v in self._chain_rows.items()), dict((k, list(v)) for k, v in self._chain_lines.items()), {}
        self._classified = dict((k, list(v)) for k, v in self._classified.items())
        self._found, self._found_lines, self._found_sig = list(self._found), list(self._found_lines), list(self._found_sig)

    def found_count(self, at):
        """how many founded things are born below the line `at` (all of them with no line): the index into the founding lists."""
        return len(self._found) if at is None else bisect.bisect_left(self._found_lines, at)

    def born_count(self, at):
        """NOTE[SW6E-PVII-A] how many births on a line stand below the line `at` (all of them with no line): the index into born_on."""
        return len(self.born_on) if at is None else bisect.bisect_left(self._born_lines, at)

    def own_founded(self, rows):
        """NOTE[SW6E-PIV] the things the act's OWN rows found: a row whose action is a founding operation and whose object is a name the record has not born (the act's own row is its birth row, laid with it; never kept)."""
        return tuple(self.bears(r) for r in (rows or ()) if isinstance(self.bears(r), str) and self.is_founding_word(r.get("action")) and not BR.born_before(self.table.births, self.bears(r), UP_TO_END))

    def detail_word(self, extra):
        """The word a detail names: the text itself (the scratch record), or with axis_ids the name the table gives the id (the master record writes NS and EM as ids); text that is no id of the table stays as written."""
        try:
            return self.axis_name(extra)
        except (KeyError, ValueError, TypeError, IndexError, AttributeError):
            return extra

    def nest_edge(self, obj, target):
        """(child, parent) when the relationship row (object, target) is a nesting link, else None: NS and EM read the object INSIDE the target's thing, NSi and EMi the target inside the object (word 9). Any other word (AD, IN, field-kind, ...) is no nesting."""
        if not isinstance(obj, str) or not isinstance(target, line_form.Detailed):
            return None
        word = self.detail_word(target.extra)
        if word in NEST_IN:
            return (obj, target.value)
        if word in NEST_OUT:
            return (target.value, obj)
        return None

    def any_link(self, obj, target):
        """(from, to, word) when the relationship row (object, target) is a link with a word: a nesting word read child to parent as nest_edge reads it (NSi and EMi the other way), any other word from the object to the target's thing. None when the
        row carries no word."""
        if not isinstance(obj, str) or not isinstance(target, line_form.Detailed):
            return None
        edge = self.nest_edge(obj, target)
        return (edge[0], edge[1], self.detail_word(target.extra)) if edge is not None else (obj, target.value, self.detail_word(target.extra))

    def kind_classes(self, at=None):
        """THE KIND CLASSES at the line (the ruling of 14 Nov, part 1; the word of :10033): the things that have a link of a nesting word INTO the mark below the line, the mark itself excepted (it holds itself by its own holds row, as every class does;
        no holds row of the mark is read). No mark in the record: none. With no line: every such link of the record. Kept by the count of those links below the line."""
        n = len(self._kind_rows) if at is None else bisect.bisect_left(self._kind_lines, at)
        if n not in self._kinds:
            self._kinds[n] = frozenset(a for _, a in self._kind_rows[:n])
        return self._kinds[n]

    def steps(self, y, axis, ups, at, kinds):
        """([kind steps], [nesting steps]): ONE step of a chain from y at the line (the ruling of 14 Nov, part 4). A row of the step is a link of y below the line (of any word) or of the act's own write (`ups`), or a holds row ON THE AXIS ASKED, below the
        line, of a set that lists y. Its target a kind class: a KIND STEP (a kind link is told by its target, the word of :10033; a holds row into a kind class is a kind link by its target). Else a link of a nesting word, or a holds row of a set: a NESTING
        STEP (word 13: a placement, a member of a declared set, a set in a set). A link of any other word into a thing that is no kind class is no step. With no axis, the links alone."""
        kind, nest = [], []
        band = self.band_of(y, at) if axis == "actor" and self._classified else None          # NOTE[SW6E-PVII-A] [C1] an actor's class is the band of its latest classify row below the line, else the class that its making act's own link names
        classes = self.query.sets.get("actor", {}) if band is not None else {}
        roots = frozenset(t for _p, t, _n in self._ups.get(self.mark, ())) if y in kinds and self.mark is not None else ()          # NOTE[SW6E-KD1] the kind class of classes: the one class that the mark's own link enters
        for p, t, nesting in self._ups.get(y, ()):
            if at is not None and p >= at:
                break
            if t in classes and t != y:
                continue          # a link into a class of the actor line is read only while no classify row stands below the line
            if t in kinds:
                if nesting and y in kinds and t not in roots:
                    nest.append(t)          # NOTE[SW6E-KD1] (archi :13170 (e), marked line [A3]) a KIND OF A KIND: a kind class whose link of a nesting word enters another kind class (the kind class of classes excepted) is a kind of it, a NESTING step: a thing of the kind grant is held by every class that lists the kind record
                else:
                    kind.append(t)
            elif nesting:
                nest.append(t)
        if band is not None:
            nest.append(band)
        for t in ups.get(y, ()):
            (kind if t in kinds else nest).append(t)
        place = self.founded_in.get(y, self.root)          # NOTE[SW6E-PIV-D] [F4]: the place that its birth row's object detail names; the root where the row names none
        if place is not None and y in self.founded and (axis is None or axis in FOUNDED_AXES) and (at is None or self.founded[y] < at):
            nest.append(place)          # NOTE[SW6E-PIV] [M2]: a founded thing lies in its place: ONE computed nesting step, read from its founding row; nothing stored
        if axis is not None:
            for p, t in self._lists.get(axis, {}).get(y, ()):
                if at is not None and p >= at:
                    break
                (kind if t in kinds else nest).append(t)
        if not nest and self.laid_from is not None and place is not None and y != place and (axis is None or axis in FOUNDED_AXES):          # NOTE[SW6E-PV-G] (archi :12174 (B), mtr [M1]): a thing that a laid act births and that no row places lies in the root: ONE computed step, nothing stored
            born = self.table.births.get(y)
            if born is not None and born >= self.laid_from and (at is None or born < at):
                nest.append(place)
        return kind, nest

    def walk(self, starts, axis, ups, at, kinds):
        """The things reached from `starts` by NESTING STEPS ONLY (transitive, word 13; a cycle does not loop), `starts` included: never a kind link after a step of the chain.
        NOTE[SW6E-M3] the walk is the ONE walk (region_store.chain_reach, the view of word 13's Nested, design/88 [L2], [L4]); this method says only what ONE step is: the nesting steps of Record.steps."""
        return rs.chain_reach(starts, lambda y: self.steps(y, axis, ups, at, kinds)[1])          # the nesting steps only

    def chain(self, value, axis, own=(), at=None):
        """THE CHAIN OF MEMBERSHIP (the ruling of 14 Nov, part 4): the things a chain reaches from the value on the axis at the line, the value included. The value's OWN kind step first, into a kind class; then, from the value and from that class,
        nesting steps only. Never a kind link after a nesting step; never two kind links in one chain. Every row of the chain stands below the line or in the act's own write (`own` = [(child, parent)], for that act only, never kept). With no line: every
        row of the record (a live act's reading, M7). Kept by what it counts: the value, the axis, the links and the holds rows of the axis below the line (never with own rows)."""
        kinds = self.kind_classes(at)
        key = (value, axis, None) if at is None else (value, axis, bisect.bisect_left(self.link_lines, at), bisect.bisect_left(self._holds_lines.get(axis, ()), at))
        if self.laid_from is not None:
            key += (self.laid_from,)          # NOTE[SW6E-PV-G] a world that laid acts reads the root as the place of a laid thing that no row places
        if self._found:
            key += (self._found_sig[self.found_count(at)],)          # NOTE[SW6E-PIV] a world that founded things reads its own chains
        if self._class_lines:
            key += (len(self._class_lines) if at is None else bisect.bisect_left(self._class_lines, at),)          # NOTE[SW6E-PVII-A] [C1] the classify rows below the line change the class of an actor
        okey = (key, tuple(own)) if own else None          # R3: one decision reads the same chain once per rule in force (a rule's write gives many own rows): kept by the act's own rows too, for a few acts at a time, never across a record's change (the record is read only)
        if not own and key in self._chains:
            return self._chains[key]
        if own and okey in self._own_chains:
            return self._own_chains[okey]
        ups = {}
        for child, parent in own:
            ups.setdefault(child, []).append(parent)
        starts = set((value,)) | set(self.steps(value, axis, ups, at, kinds)[0])          # the first step, the value's own kind step only
        out = frozenset(self.walk(starts, axis, ups, at, kinds))
        if not own:
            self._chains[key] = out
        else:
            if len(self._own_chains) > 64:
                self._own_chains.clear()
            self._own_chains[okey] = out
        return out

    def placed_in(self, value, own=(), at=None):
        """The things the value lies INSIDE by nesting LINKS (word 9, transitive: nesting is transitive, W13), the value itself left out: the links of a nesting word below the line and of the act's own write (`own`, for that act only), NEVER a kind
        link (a link into a kind class is the thing's kind, not containment: the ruling of 14 Nov, part 0). With no line: every link of the record."""
        ups = {}
        for child, parent in own:
            ups.setdefault(child, []).append(parent)
        reach = self.walk(set((value,)), None, ups, at, self.kind_classes(at))
        reach.discard(value)
        return frozenset(reach)

    def own_links(self, rows, at=None):
        """[(child, parent)] the links among an act's OWN WRITE rows (the birth row of the thing, its placement, its kind link), each row a dict {action, object, target} in the name form; the detail of a link is the word (EM) or its id.
        A placement or kind link must name a thing the write itself births or the record already holds; a row of any other shape is refused by name, never skipped. At the act's line (the ruling of 13 Nov, M2 and M4): the record holds
        a thing for the act only when its birth stands at a line BELOW the act's line; an end born at or after it is refused by the same name. A link of a nesting word is read child to parent; a link of ANOTHER word only where its
        target is a kind class at the act's line, from the object to that class (a kind step by its target, the ruling of 14 Nov, part 4): every other row raises (AWIG-MB1 part C, design point 2)."""
        rows = list(rows or ())
        born = set(self.own_births(rows))          # R3: a rule's draft row is its birth; NOTE[SW6E-PIV] so is a founding operation's row; NOTE[SW6E-M1B] the names the write's own rows birth are own_births' one reading, not a second map
        kinds = self.kind_classes(at)
        out = []
        for r in rows:
            act = r.get("action")
            if isinstance(act, str) and (act.startswith(BIRTH_PREFIX) or act == DRAFT or self.is_founding_word(act)) and act not in REL_NAMES:
                if self.is_founding_word(act) and self.bears(r) in self.own_founded([r]):
                    place = self.place_named(r.get("object"))          # NOTE[SW6E-PIV-D] [F4]: the place that the row's object detail names; the root where it names none
                    if place is not None and place not in born and not BR.born_before(self.table.births, place, UP_TO_END if at is None else at):
                        raise ValueError("an own row names %r, which neither the write's birth rows nor the record give" % (place,))
                    if place is None:
                        place = self.root
                    if place is not None:
                        out.append((self.bears(r), place))          # NOTE[SW6E-PIV] [M2]: the thing a founding row bears lies in its place (the root where the row names none): ONE nesting step, the same step steps() reads for a thing the record holds
                continue
            if act == rs.REGION:          # R3: a rule's region rows carry no edge
                continue
            if act == rs.HOLDS:          # R3: a rule's own holds row (the rule into its own region) is no edge; its holds row into another set (by condition: rule_write took no other) is the rule's edge into that set
                if r.get("target") != r.get("object"):
                    for end in (r.get("object"), r.get("target")):
                        if end not in born and not BR.born_before(self.table.births, end, UP_TO_END if at is None else at):
                            raise ValueError("an own row names %r, which neither the write's birth rows nor the record give" % (end,))
                    out.append((r["object"], r["target"]))
                continue
            link = self.any_link(r.get("object"), r.get("target")) if act in REL_NAMES else None
            value = link is not None and link[2] == MEMBERS_TOLD_BY          # R1: a value link is taken as a VALUE, never as an edge of a chain
            edge = None if link is None or not (link[2] in NEST_IN or link[2] in NEST_OUT or link[1] in kinds or value) else link[:2]
            if edge is None:
                raise ValueError("an own row of the act that the decider does not read: %r (a birth row, a relationship row naming NS, EM, NSi or EMi, a link of another word into a kind class, or a value link on %s)" % (r, MEMBERS_TOLD_BY))
            for end in edge:
                if end not in born and not BR.born_before(self.table.births, end, UP_TO_END if at is None else at):
                    raise ValueError("an own row names %r, which neither the write's birth rows nor the record give" % (end,))
            if not value:
                out.append(edge)
        placed = set(c for c, par in out if par not in kinds)
        for t in self.own_born(rows, at):          # NOTE[SW6E-PV-G] (B): a thing that the act's own rows birth and that no own row places (a kind link places nothing) lies in the root, as a founded thing does
            if t not in placed and self.root is not None and t != self.root:
                out.append((t, self.root))
        return out

    def own_birth_things(self, rows):
        """NOTE[SW6E-P5C] the name that each row of the act's own rows births, or None for a row that births none (a CREATE- row, a rule's draft row, a founding operation's row; a relationship row is none), one for each row, in the rows' order: the one reading that own_births and own_birth_lines both project."""
        things = []
        for r in rows or ():
            act, o = r.get("action"), self.bears(r)
            birth_row = isinstance(act, str) and isinstance(o, str) and act not in REL_NAMES and (act.startswith(BIRTH_PREFIX) or act == DRAFT or self.is_founding_word(act))
            things.append(o if birth_row else None)
        return things

    def own_births(self, rows):
        """NOTE[SW6E-BN1] THE ONE READING OF THE BIRTHS OF AN ACT'S OWN ROWS: the names that a birth row of the rows bears (a CREATE- row, a rule's draft row, a founding operation's row; a relationship row is none), each once, in the rows' order. own_born and own_stands read it; no other map of births."""
        return list(BR.first_births(self.own_birth_things(rows)))

    def own_birth_lines(self, rows, at):
        """NOTE[SW6E-P5C] {line: name} of the things that the act's own rows birth: the row i of the rows stands at the line at + i (the rows follow the record's last line), and the name of its birth is the first birth of that name. The act's own details name such a thing by its id (a label that R22 births before its first use)."""
        out = {}
        for i, o in enumerate(self.own_birth_things(rows)):
            if o is not None and o not in out.values():
                out[at + i] = o
        return out          # NOTE[SW6E-M1B] each name once, in the rows' order: the births module's first births

    def born_below(self, name, at=None):
        """the name is born below the line (born anywhere in the record when no line is given)."""
        return BR.born_before(self.table.births, name, UP_TO_END if at is None else at)          # NOTE[SW6E-M1B] the births module's reading: a birth row that stands below the line

    def own_born(self, rows, at=None):
        """NOTE[SW6E-PV-G] the names that the act's OWN rows birth at this line (a CREATE- row, a rule's draft row, a founding operation's row) and that the record does not hold below the line: the things the act brings, read for this act only, never kept."""
        return tuple(o for o in self.own_births(rows) if not BR.born_before(self.table.births, o, UP_TO_END if at is None else at))          # NOTE[SW6E-M1B] the names the act's own rows birth that no birth row of the record stands below the line for: the births module's reading

    def own_stands(self, rows, at=None):
        """NOTE[SW6E-BN1] the names that the act's OWN birth rows bear and that EXIST at the line (archi :12341 [A1] (i)): born below it and not ended below it. A name that ended below the line (its last decision row below the line carries the existence detail 0) is a RE-CREATION (words 15 and 24), never listed here. Read by the same births as own_born; never kept."""
        out = []
        for o in self.own_births(rows):
            if not self.born_below(o, at):
                continue
            lives = [(p, k) for p, k in self.life.get(o, ()) if at is None or p < at]
            if lives and max(lives)[1] == RETIRE:
                continue
            out.append(o)
        return tuple(out)

    def name_stands(self, rows, at):
        """NOTE[SW6E-BN1] THE ARM: the names that an act ASKED PAST THE RECORD'S LAST LINE brings by its own birth rows although they stand (own_stands). An act asked at a line INSIDE the record is the record's own write read again (the row checker's repeat row of one write and link rows of a birth write, the write-acts tool's write at the last line): its birth row is the record's, not a second birth, so nothing is listed (archi :12361 way (A): the narrowing to an act asked past the last line, proven by the A0 census of this part)."""
        if at is None or at <= len(self.lines):
            return ()
        return self.own_stands(rows, at)

    def source_world(self, cls, at=None):
        """NOTE[SW6E-PV-G] the world that the class lists at the line (its nesting source: the definition row of the class names it), None for a class that lists no world."""
        got = [w for p, w in self._sources.get(cls, ()) if at is None or p < at]
        return got[-1] if got else None

    def set_value(self, term, at=None):
        """THE ONE READING OF A SET'S VALUE at a line (AWIG-FR1 part 1C; archi :10460 (2)): from the set's VALUE LINK ALONE (a link row of the word members-told-by from the set to its choice), a row below the line whose choice is born BEFORE the set; -> the choice's name, or None
        (no value link, or the choice born at or after the set: the set reads no value). Reads no definition: the definition's place moves no answer."""
        vals = self.__dict__.get("_values")
        if vals is None:
            vals = self.__dict__["_values"] = {}
            for (a, b, w), p in zip(self.links, self.link_lines):
                if w == MEMBERS_TOLD_BY:
                    vals.setdefault(a, []).append((p, b))
        births = self.table.births
        for p, choice in vals.get(term, ()):
            if (at is None or p < at) and choice in births and term in births and births[choice] < births[term]:
                return choice
        return None

    def value_side(self, term, at=None):
        """A set's value as its side: the position of its choice among the choices nested in the dimension members-told-by, the first 0 and the second 1 (words 'two choices'; 0 and 1 are names of the two sides only, archi :10460 (1)); None when the set has no value or the choices are not nested here."""
        choice = self.set_value(term, at)
        sides = self.__dict__.get("_sides")
        if sides is None:
            sides = self.__dict__["_sides"] = [c for c, parent in self.edges if parent == MEMBERS_TOLD_BY]
        return sides.index(choice) if choice in sides else None

    def is_set(self, term):
        """True when the term has a region of its own on some axis (a set whose members a holds row lists)."""
        ts = self.__dict__.get("_term_set")
        if ts is None:
            ts = self.__dict__["_term_set"] = frozenset(self.terms)
        return term in ts

    def write_of(self, at):
        """THE WRITE OF A ROW (AWIG-MB1 part C; the architect's file on the rows after the cut, part 4 and its addenda: a thing's placement, kind link, own region rows and holds row belong to its BIRTH write; :9893 (1) and (2)): the ONE function for
        the write of a row, called by the row checker and later by the re-cite (:9942 (2)), never copied. A CREATING ROW is a row of a birth act (its act word begins CREATE- and is no relationship) WHOSE LINE IS THE BIRTH LINE OF ITS OBJECT t (a
        view's declaration row shares an object already born: no birth, no write). For any other row: None. For a creating row at the line `at`, t's birth write in two parts:
          THE LINKS the decider reads: t's placement links (a link of a nesting word in which t is the inside end by the word's direction, its other end no kind class at the line) and t's kind link (a link of t of any word whose other end is a
          kind class at the line), each WHEREVER it stands in the record (a row of the act's own write counts at the act's line: the ruling of 13 Nov on membership, M2 item 2), each only where its other end is born BELOW the line; a link of t
          whose other end is born at or after the line belongs to that later birth's write and is LEFT OUT (later), as is a link to an end born nowhere (unborn) and a link of another word into no kind class (other-word), each listed.
          APART, never given to the decider: t's own region rows and its holds rows into its own regions, for the re-cite.
        -> {thing, line, rows: the birth row and the links in the name form decide takes as the act's own rows, links: [(line, word, other end, placement | kind link)], left: [(line, word, other end, later | unborn | other-word)],
            regions: [(line, axis, region)], holds: [(line, region, axis)]}"""
        if not line_form.FIRST_POSITION <= at <= len(self.lines):
            return None
        row = line_form.decode_line(self.lines[at - 1], self.table)[0]
        act, obj = row.get("action"), row.get("object")
        t = obj.value if isinstance(obj, line_form.Detailed) else obj
        births = self.table.births
        if act == DRAFT and isinstance(t, str) and t in self.rows:          # R3: the first row of a rule is its draft row, and its write is the rule's (rule_write)
            w = self.rule_write(t)
            return w if w is not None and w["line"] == at else None
        if not (isinstance(act, str) and act.startswith(BIRTH_PREFIX) and act not in REL_NAMES and isinstance(t, str) and births.get(t) == at):
            return None
        kinds = self.kind_classes(at)
        rows, links, left = [{"action": act, "object": t}], [], []
        for p, other, nesting in self._ups.get(t, ()):          # every link of t, t the inside end of a nesting word or the object of another word, in line order
            link = line_form.decode_line(self.lines[p - 1], self.table)[0]
            word = self.detail_word(link["target"].extra)
            what = KIND_LINK if other in kinds else (PLACEMENT if nesting else (VALUE if word == MEMBERS_TOLD_BY else None))          # R1: a value link is a row of the set's birth write
            why = OTHER_WORD if what is None else (UNBORN if other not in births else (LATER if births[other] >= at else None))
            if why is not None:
                left.append((p, word, other, why))
                continue
            links.append((p, word, other, what))
            rows.append({"action": link["action"], "object": link["object"], "target": link["target"]})
        self.own_regions_index()
        regions = [(p, ax, name) for p, ax, name, _ in self._own_regions.get(t, ())]
        holds = sorted((h, name, ax) for _, ax, name, own in self._own_regions.get(t, ()) for h in own)
        return {"thing": t, "line": at, "rows": rows, "links": links, "left": left, "regions": regions, "holds": holds}

    def own_regions_index(self):
        """term -> [(line of its region row, axis, region name, [lines of the term's own holds rows into it])], built once (the write's region part, returned apart by write_of; the rule's write reads the same index)."""
        if self._own_regions is None:
            self._own_regions = {}
            for rec in self.store.regions.values():
                own = [p for m, p in zip(rec["members"], rec["member_lines"]) if m == rec["term"]]
                self._own_regions.setdefault(rec["term"], []).append((rec["line"], self.axis_name(rec["axis"]), rec["name"], own))
        return self._own_regions

    def rule_write(self, rule):
        """THE WRITE OF A RULE (AWIG-FR1 part 1C; archi :10334 (1), :10474 T6: one act, one write, one decision): the ONE function that gives the write of a rule, beside write_of, called by write_of at the rule's draft row, by act_of_write and by the row checker, never copied. The rule's FIRST ROW is its
        draft-rule row; a rule with no draft row (an asserted rule) has no write here. The write SELECTS THE RULE's ROWS BY THING from the interleaved span: every row of the rule's own lifecycle (draft, scope, outcome, cite, narrows, decision rows), its own region rows and its own holds rows, its own links (placement, kind link) whose other end is born before the first row (a later end is left out, as write_of leaves it), and every holds row whose MEMBER IS THE RULE
        into a set whose value reads set-by-condition (value_side 0) with the set born before the rule's first row; never a row whose thing is another, never a member row into a set by listing (an act of its own), a set with no value, a set born at or after the first row (LATER) or born nowhere (UNBORN).
        -> {thing, line (the first row), rows (name form, the first row first, then in line order: what decide takes as the act's own rows), lines (every line of the write, in order), members (the lines of the member rows), left [(line, set, why)]} or None"""
        cache = self.__dict__.get("_rule_writes")
        if cache is None:
            cache = self.__dict__["_rule_writes"] = {}
        if rule not in cache:
            cache[rule] = self._rule_write(rule)
        return cache[rule]

    def _rule_write(self, rule):
        detailed = self.__dict__.get("_detailed_rows")
        if detailed is None:          # a draft row may carry a detail on its object (rule:detail): the rule is the name, and the Record keeps the row under the detailed object
            detailed = self.__dict__["_detailed_rows"] = {}
            for k, v in self.rows.items():
                if isinstance(k, line_form.Detailed):
                    detailed.setdefault(k.value, []).extend(v)
        life = sorted(list(self.rows.get(rule, ())) + detailed.get(rule, []))
        drafts = [p for p, k in life if k == rq.IF_DRAFT]
        if not drafts:
            return None
        first, births = min(drafts), self.table.births
        plain = lambda v: v.value if isinstance(v, line_form.Detailed) else v
        by_line, members, left = {}, [], []

        def named(p, target=None):
            row = line_form.decode_line(self.lines[p - 1], self.table)[0]
            out = {"action": plain(row.get("action")), "object": plain(row.get("object"))}
            t = plain(row.get("target")) if target is None else target
            if t is not None:
                out["target"] = t
            return out

        for p, _k in life:
            if p >= first:
                by_line[p] = named(p)
        for rline, _ax, _name, own in self.own_regions_index().get(rule, ()):
            if rline >= first:
                by_line[rline] = named(rline)
            for h in own:
                if h >= first:
                    by_line[h] = named(h, rule)
        kinds = self.kind_classes(first)
        for p, other, nesting in self._ups.get(rule, ()):          # the rule's own links (its placement, its kind link), as write_of takes a thing's: each only where its other end is born below the first row
            if p < first:
                continue
            link = line_form.decode_line(self.lines[p - 1], self.table)[0]
            what = KIND_LINK if other in kinds else (PLACEMENT if nesting else None)
            why = OTHER_WORD if what is None else (UNBORN if other not in births else (LATER if births[other] >= first else None))
            if why is not None:
                left.append((p, other, why))
                continue
            by_line[p] = {"action": link["action"], "object": link["object"], "target": link["target"]}
        for by in self._lists.values():
            for p, home in by.get(rule, ()):
                if home == rule or p < first:
                    continue
                if self.value_side(home, p) != 0:
                    left.append((p, home, OTHER_WORD))
                elif home not in births:
                    left.append((p, home, UNBORN))
                elif births[home] >= first:
                    left.append((p, home, LATER))
                else:
                    by_line[p] = named(p, home)
                    members.append(p)
        who, valued = line_form.decode_line(self.lines[first - 1], self.table)[0].get("actor"), set()
        for p in self._acts()["values"].get(rule, ()):          # T10 (archi :10570, L3): a value row of the rule, by the same hand, is a row of its write: in its lines, never in its rows (own_links reads no value row)
            if p >= first and line_form.decode_line(self.lines[p - 1], self.table)[0].get("actor") == who:
                by_line[p] = named(p)
                valued.add(p)
        order = sorted(by_line)
        reads = [by_line[p] for p in order if p != first and p not in valued and by_line[p]["action"] not in RULE_ROWS]          # the decider reads the first row (a birth), the region rows, the holds rows and the links; a scope, outcome, cite, narrows or decision row is told by the write and read by no one
        rows = [{"action": DRAFT, "object": rule}] + reads
        return {"thing": rule, "line": first, "rows": rows, "lines": order, "members": sorted(members), "left": sorted(left)}

    def write_told_of(self, at):
        """THE WRITE A CREATING ROW IS TOLD AS (AWIG-WD2: one act, one write, one decision): the ONE function that tells it, beside write_of, called by act_of_write and by the row checker's region half, never copied.
        A birth row: write_of(at). A REPEAT creating row (its act word begins CREATE- and is no relationship, its thing born at an earlier line b) is told as the write of b, with that write's rows, ONLY IF (a) its actor and its act word equal the birth row's,
        AND (b) it stands BEFORE the thing's kind link among write_of(b)'s links (the row the repeat row lacks: from that link on the record itself places the thing). Any other row: None (an act of its own, or no creating row).
        -> write_of(b)'s dictionary (its `line` the birth line), or None"""
        w = self.write_of(at)
        if w is not None:
            return w
        if not line_form.FIRST_POSITION <= at <= len(self.lines):
            return None
        row = line_form.decode_line(self.lines[at - 1], self.table)[0]
        act, obj = row.get("action"), row.get("object")
        t = obj.value if isinstance(obj, line_form.Detailed) else obj
        b = self.table.births.get(t) if isinstance(t, str) else None
        if not (isinstance(act, str) and act.startswith(BIRTH_PREFIX) and act not in REL_NAMES and b is not None and b < at):
            return None
        w = self.write_of(b)          # the birth write of the row's thing (PLANT-OTHER-THING-SITE)
        if w is None:
            return None
        brow = line_form.decode_line(self.lines[b - 1], self.table)[0]
        if row.get("actor") != brow.get("actor") or act != brow.get("action"):          # PLANT-SAME-HAND-SITE
            return None
        kinds = [p for p, _, _, what in w["links"] if what == KIND_LINK]
        if not kinds or at > min(kinds):          # PLANT-SPAN-SITE
            return None
        return w

    def _acts(self):
        """The index of the rows an act is told by: the link rows, the region rows (line -> term) and the holds rows (line -> (member, home)), built once."""
        idx = self.__dict__.get("_acts_index")
        if idx is None:
            idx = self.__dict__["_acts_index"] = {"link": dict(zip(self.link_lines, self.links)), "region": {}, "holds": {}, "creates": {}, "values": {}}
            for rec in self.store.regions.values():
                idx["region"][rec["line"]] = rec["term"]
                for m, p in zip(rec["members"], rec["member_lines"]):
                    idx["holds"][p] = (m, rec["term"])
            for pos, ln in enumerate(self.lines, 1):          # T10 (archi :10570): creates = thing -> [(line, actor, act word)] of its creating acts; values = thing -> [line] of the relation rows that are no link (an object with a detail, or a plain target): the rows that state a value of their object
                self.index_act_row(idx, pos, line_form.decode_line(ln, self.table)[0])
        return idx

    def index_act_row(self, idx, pos, row):
        """NOTE[SW6E-PD-1] the one reading of a row into the index of the acts (`creates` and `values`), for the build of the index and for the rows a growth lays"""
        word, obj = row.get("action"), row.get("object")
        obj = obj.value if isinstance(obj, line_form.Detailed) else obj
        if not isinstance(word, str) or not isinstance(obj, str):
            return
        if word in REL_NAMES:
            if pos not in idx["link"]:
                idx["values"].setdefault(obj, []).append(pos)
        elif word.startswith(BIRTH_PREFIX):
            idx["creates"].setdefault(obj, []).append((pos, row.get("actor"), word))

    def creating_write_at(self, t, at):
        """THE OWNER'S CREATING WRITE (T10 (ii), archi :10570; AWIG-FR1 part 1E): the write of the thing t after the cut that the row at the line `at` is a row of, or None. A write of t born before the cut is one run of the creating acts (a non-relationship CREATE- row) that stand after the cut on t, by one hand with one
        operation; the rows of t that are no act rows and stand after the cut, by the same hand, are its lines wherever they stand (a link whose other end is born below the row, a member row into a set by condition born below the write's first line, a value row). Its ROWS (what decide takes) are the act row and the links of t in the forms write_of
        gives (placement, kind link, value link) whose other end is born below the write's first line; never an other-word link, a member row or a value row. A scratch record with no cut has none.
        -> {thing, line (the first act row), actor, op, target, rows, lines, members, left} or None"""
        if not isinstance(t, str):
            return None
        cache = self.__dict__.get("_creating_cache")
        if cache is None:
            cache = self.__dict__["_creating_cache"] = {}
        if t not in cache:
            cache[t] = self._creating_writes(t)
        for w in cache[t]:
            if at in w["lines"]:
                return w
        return None

    def _creating_writes(self, t):
        cut, births = self.cut, self.table.births
        idx = self._acts()
        acts = [a for a in idx["creates"].get(t, ()) if cut is not None and a[0] > cut and t in births and births[t] < cut]
        if not acts:
            return []
        runs = []
        for line, actor, word in acts:
            if runs and runs[-1]["actor"] == actor and runs[-1]["op"] == word:
                runs[-1]["acts"].append(line)
            else:
                runs.append({"actor": actor, "op": word, "acts": [line], "links": [], "values": [], "members": []})
        decode = lambda p: line_form.decode_line(self.lines[p - 1], self.table)[0]

        def run_of(p, actor):
            mine = [r for r in runs if r["actor"] == actor]          # T10 PLANT-ACTOR-SITE: a row belongs to the write of its own hand only
            if not mine:
                return None
            before = [r for r in mine if r["acts"][0] <= p]
            return before[-1] if before else mine[0]
        for p, other, nesting in self._ups.get(t, ()):
            if p > cut and other in births and births[other] < p:          # the telling's one born-test: the other end is born below the row (archi :10581)
                r = run_of(p, decode(p).get("actor"))
                if r is not None:
                    r["links"].append((p, other, nesting))
        for p in idx["values"].get(t, ()):
            if p > cut:
                r = run_of(p, decode(p).get("actor"))
                if r is not None:
                    r["values"].append(p)
        cands = [(p, home) for by in self._lists.values() for p, home in by.get(t, ()) if p > cut and home != t]
        out = []
        for r in runs:
            first = min(r["acts"] + [p for p, _, _ in r["links"]] + r["values"])
            r["first"] = first
            for p, home in sorted(cands):
                if p >= first and run_of(p, decode(p).get("actor")) is r and self.value_side(home, p) == 0 and home in births and births[home] < first:
                    r["members"].append(p)
        for r in runs:
            first, kinds = r["first"], self.kind_classes(r["first"])
            mine = set(p for p, _, _ in r["links"])
            rows, left = [{"action": r["op"], "object": t}], []          # T10 PLANT-VALUE-ROWS-SITE: the act row first; a value row is no row of the write
            for p, other, nesting in self._ups.get(t, ()):          # the links of t in the forms write_of gives, wherever they stand, this run's own after the cut
                if p > cut and p not in mine:
                    continue
                link = decode(p)
                word = self.detail_word(link["target"].extra)
                what = KIND_LINK if other in kinds else (PLACEMENT if nesting else None)
                what = VALUE if what is None and word == MEMBERS_TOLD_BY else what
                why = OTHER_WORD if what is None else (UNBORN if other not in births else (LATER if births[other] >= first else None))
                if why is not None:
                    left.append((p, word, other, why))
                    continue
                rows.append({"action": link["action"], "object": link["object"], "target": link["target"]})
            row = decode(r["acts"][0])
            tgt = row.get("target")
            out.append({"thing": t, "line": r["acts"][0], "actor": r["actor"], "op": r["op"], "target": (tgt.value if isinstance(tgt, line_form.Detailed) else tgt) or t, "rows": rows,
                        "lines": sorted(set(r["acts"]) | mine | set(r["values"]) | set(r["members"])), "members": sorted(r["members"]), "left": left})
        return out

    def write_of_a_member_row(self, member, home, at, actor):
        """A THING's MEMBER ROW INTO A SET BY CONDITION (T10 L2, archi :10570): the write the member row at `at` is a row of, or None (the row is an act of its own). The set reads value_side 0 at the row (a set by listing: no write), is born below the write's first line, and the member's write is
        its birth write (the row stands after the birth, by the birth row's hand) or its creating write (creating_write_at). -> {op, target, line, rows, actor} or None"""
        if self.value_side(home, at) != 0:          # T10 PLANT-LISTED-SITE
            return None
        births = self.table.births
        b = births.get(member)
        if b is not None and b < at and (self.cut is None or b > self.cut):          # a thing born before the cut is the founder's (write (i)): its rows are told by the creating write below or not at all
            w = self.write_of(b)
            if w is not None:
                brow = line_form.decode_line(self.lines[b - 1], self.table)[0]
                if brow.get("actor") == actor and home in births and births[home] < b:
                    tgt = brow.get("target")
                    return {"op": brow.get("action"), "target": (tgt.value if isinstance(tgt, line_form.Detailed) else tgt) or member, "line": b, "rows": w["rows"], "actor": actor}
        cw = self.creating_write_at(member, at)
        if cw is not None and at in cw["members"]:
            return cw
        return None

    def value_write(self, at, thing, actor):
        """A VALUE ROW FOLLOWS ITS OBJECT (T10 L3, archi :10570): True when the row at `at` is a value row of a rule that the rule's write holds (told by the rule below); a dict {op, target, line, rows, actor} when it is a value row of a thing whose birth write (the row stands after the birth, by the birth row's hand)
        or creating write holds it; else None. The write's rows never hold it (own_links reads no value row)."""
        if at not in self._acts()["values"].get(thing, ()):
            return None
        if thing in self.rows:
            rw = self.rule_write(thing)
            return True if rw is not None and at in rw["lines"] else None
        b = self.table.births.get(thing)
        if b is not None and b < at and (self.cut is None or b > self.cut):          # a thing born before the cut is the founder's (write (i)): its rows are told by the creating write below or not at all
            w = self.write_of(b)
            brow = line_form.decode_line(self.lines[b - 1], self.table)[0] if w is not None else None
            if w is not None and brow.get("actor") == actor:
                tgt = brow.get("target")
                return {"op": brow.get("action"), "target": (tgt.value if isinstance(tgt, line_form.Detailed) else tgt) or thing, "line": b, "rows": w["rows"], "actor": actor}
        return self.creating_write_at(thing, at)

    def lists_a_member_at(self, at):
        """True when the row at the line is a MEMBER ROW: a holds row whose member is not the set it lists the member into (a thing's own holds row is no member row). AWIG-FR1 part 1C: only a member row is read by the member-row refusal (read_value); a link row into a thing is not."""
        m, home = self._acts()["holds"].get(at, (None, None))
        return m is not None and m != home

    def act_of_write(self, at, store_words=(), listed_words=()):
        """THE ACT OF THE WRITE A ROW BELONGS TO (AWIG-RH2 version 2 part 1; the architect's file on the rows after the cut, part 4 and its addenda): the ONE place that tells, for the row at the line `at`, the act of its write and the form it was told
        by; the reader of the rows after the cut and, later, the checker and the cite writer call it, none keeps a table of its own. `store_words` = the act words the checker reads as not gate acts (ACT_KINDS), `listed_words` = the listed ones
        (ACT_LISTED), both given by the caller: this module compares no act word with a literal of its own. A row is told by its fields, never by its place:
          a LISTED word: listed, not asked. A row of a rule (its draft, scope, outcome, cite, narrows, decision or end row; its own region row, own holds row and its links): CREATE-RULE on the rule, or GRANT for a rule of the openness grant.
          A thing's own region row (told by its TARGET) and own holds row (told by its OBJECT), and a link row its object's birth write lists: THE BIRTH WRITE of the thing (its act read from its birth row, with write_of's rows).
          A member's holds row into another thing's region, a link no birth write lists and a row of a relation word the record keeps in no link list: AN ACT OF ITS OWN (CREATE-RELATIONSHIP of the ends). Any other row: ITS OWN ACT, with its write_of rows.
        The operation's name is the one the record's table spells (None when it spells none: no operation).
        -> {line, form, actor, operation, object, target, write: the line of the birth row the write is told by | None, rows: write_of's rows | None, thing}, or None for a line outside the record"""
        if not line_form.FIRST_POSITION <= at <= len(self.lines):
            return None
        plain = lambda v: v.value if isinstance(v, line_form.Detailed) else v
        row = line_form.decode_line(self.lines[at - 1], self.table)[0]
        actor, act, obj, tgt = row.get("actor"), row.get("action"), plain(row.get("object")), plain(row.get("target"))
        word, births = plain(act), self.table.births

        def spell(name):
            for k in tuple(p + name for p in line_form.KIND_PREFIXES) + (name,):
                if k in births:
                    return k
            return None

        def told(form, op, o, t, write=None, rows=None, thing=None, who=actor):
            return {"line": at, "form": FORM_NO_BIRTH if op is None and form not in (FORM_LISTED, FORM_UNTOLD) else form, "actor": who, "operation": op, "object": o, "target": t, "write": write, "rows": rows, "thing": thing}

        idx = self._acts()
        if word in listed_words:
            return told(FORM_LISTED, word, obj, tgt or obj)
        thing, is_link = None, False
        if obj in self.rows and word in RULE_ROWS:          # a row of a rule's own lifecycle (a draft row may carry a detail on its object: the rule is the name)
            thing = obj
        elif isinstance(act, line_form.Detailed) and act.value == rs.REGION:
            thing = tgt          # a region row's thing is its TARGET
        elif isinstance(act, line_form.Detailed) and act.value == rs.HOLDS:
            member, home = idx["holds"].get(at, (None, None))
            if member is None:
                return told(FORM_UNTOLD, None, obj, tgt)
            if member != home:
                rw = self.rule_write(member) if member in self.rows else None
                if rw is None or at not in rw["members"]:
                    mw = self.write_of_a_member_row(member, home, at, actor)          # T10 L2: a thing's member row into a set by condition is a row of its member's write
                    if mw is None:
                        return told(FORM_OWN, spell(CREATE_REL), member, home)          # a member's holds row into the region of another thing (a rule's own into a set by condition is a row of the rule's write: R3)
                    return told(FORM_LINK, plain(mw["op"]), member, mw["target"], write=mw["line"], rows=mw["rows"], thing=member, who=mw["actor"])
            thing = member          # an own holds row's thing is its OBJECT
        elif at in idx["link"]:
            thing, is_link = idx["link"][at][0], True
        elif word in store_words and obj is not None and tgt is not None:
            return told(FORM_OWN, spell(CREATE_REL), obj, tgt)          # a relation word (made-by): the record keeps it in no link list
        else:
            vw = self.value_write(at, obj, actor) if word in REL_NAMES else None          # T10 L3: a value row follows its object
            if vw is None:
                w = self.write_told_of(at)
                if w is None:
                    w = self.creating_write_at(obj, at) if word not in REL_NAMES else None          # T10 (ii): the creating write of a thing born before the cut, tried after the repeat path
                return told(FORM_ACT, word, obj, tgt or obj, write=w["line"] if w is not None else None, rows=w["rows"] if w is not None else None, thing=obj)
            if vw is not True:
                return told(FORM_LINK, plain(vw["op"]), obj, vw["target"], write=vw["line"], rows=vw["rows"], thing=obj, who=vw["actor"])
            thing = obj          # a value row of a rule that the rule's write holds: told by the rule's write below
        if thing in self.rows:          # a rule is born by its draft row, not by a CREATE- act: its rows are told by the rule, ALL AS ONE WRITE told at its first row (R3: rule_write; a rule with no draft row has none)
            rw = self.rule_write(thing)
            inside = rw is not None and at in rw["lines"]
            return told(FORM_RULE, spell(GRANT if thing.startswith(GRANT_FAMILY) else CREATE_RULE), thing, thing, write=rw["line"] if inside else None, rows=rw["rows"] if inside else None, thing=thing)
        b = births.get(thing)
        if b is None:
            return told(FORM_NO_BIRTH, None, thing, thing, thing=thing)
        w = self.write_of(b)
        if is_link and (w is None or not any(p == at for p, _, _, _ in w["links"])):
            cw = self.creating_write_at(thing, at)          # T10 (ii), (4): a link of a thing whose creating write holds it
            if cw is None:
                return told(FORM_OWN, spell(CREATE_REL), obj, tgt)          # a link that no birth write lists (its other end born at or after, or in no kind class)
            return told(FORM_LINK, plain(cw["op"]), thing, cw["target"], write=cw["line"], rows=cw["rows"], thing=thing, who=cw["actor"])
        if w is None:
            return told(FORM_OWN, spell(CREATE_INFO), thing, thing, thing=thing)          # a thing whose birth row is no creating row: the creation of the thing, of its own
        brow = line_form.decode_line(self.lines[b - 1], self.table)[0]
        return told(FORM_LINK if is_link else FORM_BIRTH, plain(brow.get("action")), thing, plain(brow.get("target")) or thing, write=b, rows=w["rows"], thing=thing, who=brow.get("actor"))

    def next_position(self):
        return len(self.lines) + 1

    def things_key(self, axis, at):
        """The key of a reading of the axis's things at a line (H3: keyed by what the reading counts): (axis, the count of the axis's region rows below the line), which names the things below it while the region rows stand in row order;
        where they do not, the tuple of those things itself."""
        lines = self._region_lines.get(axis, ())
        sig = (self._found_sig[self.found_count(at)],) if self._found and axis in FOUNDED_AXES else ()          # NOTE[SW6E-PIV] the things a world founded below the line are dots of this axis: the key counts them
        if self.born_on and axis in BIRTH_LINES.values():
            sig += (self._born_sig[self.born_count(at)],)          # NOTE[SW6E-PVII-A] the things born on this line by a birth row below the line: the key counts them
        if self._in_order.get(axis, True):
            return (axis, bisect.bisect_left(lines, at)) + sig
        return (axis, tuple(rec["term"] for rec in self.store.regions.values() if rec["line"] < at and self.axis_name(rec["axis"]) == axis)) + sig

    def things(self, axis, at=None):
        """The things with a region on the axis: the dots of the axis (a decided term, a law, is one). At a line (the ruling of 13 Nov, M4): the terms whose region row stands BELOW the line; with no line, every region of the record."""
        key = None if at is None else self.things_key(axis, at)
        if key in self._things:
            return self._things[key]
        ts = tuple(rec["term"] for rec in self.store.regions.values() if at is None or rec["line"] < at if self.axis_name(rec["axis"]) == axis)           # NOTE[GL1] mtr :9724 (3): a decided term (a law) is also a dot of an axis; the axes range over things (design/79 section 5.0), so no term is left out for having a decision row
        if self._found and axis in FOUNDED_AXES:
            ts = ts + tuple(n for n in (t for _, t in self._found[:self.found_count(at)]) if n not in ts)          # NOTE[SW6E-PIV] a thing that a founding row bears is a dot of the object line and of the target line, by that birth row alone
        if self.born_on and axis in BIRTH_LINES.values():
            ts = ts + tuple(n for n in dict.fromkeys(t for _, a, t in self.born_on[:self.born_count(at)] if a == axis) if n not in ts)          # NOTE[SW6E-PVII-A] a thing that an operation-making or actor-making birth row bears is a dot of the operation line or the actor line, by that birth row alone
        if key is not None:
            self._things[key] = ts
        return ts

    def dimension(self, axis, at=None):
        """Word 10, an injective-values dimension of the axis's things; not attached (it holds no value) when the axis has none. At a line: of the things at the line, never of the whole record's (H1), kept by the key of those things (H3)."""
        key = axis if at is None else self.things_key(axis, at)
        if key not in self._dim:
            ts = self.things(axis, at)
            self._dim[key] = words.dimension(REF, axis, "injective values", {"line": ts} if ts else None)
        return self._dim[key]

    def in_force_row(self, rule, at):
        """The line position of the row the rule is in force FROM at the line position, or None: region_query.in_force over the rule's rows (L3, L10). NOTE[RT1-S3] the loop's own second in-force reading is deleted (rule 11)."""
        marks = self._marks.get(rule)
        if marks is None:
            rows = self.rows.get(rule, ())
            marks = self._marks[rule] = sorted(set([1] + [p for p, _ in rows] + [p + 1 for p, _ in rows]))          # NOTE[BLOCK1] region_query.in_force changes its answer only at these positions (a segment begins at a row's line + 1 and ends at a row's line), so one reading serves every position between two marks: the same marks spans() lays
        key = (rule, bisect.bisect_right(marks, at))
        if key not in self._ifr:
            self._ifr[key] = rq.in_force(self.rows.get(rule, ()), at, self.cut)  # PLANT-3-SITE
        return self._ifr[key]

    def scope_of(self, rule, row):
        """The rule's scope as the scope rows stand at the in-force row: the latest scope row of each axis at or before it (a scope row takes effect at the rule's next decision row; an asserted rule's last region row is its in-force row)."""
        key = (rule, row)
        if key not in self._scopes:
            out = {}
            for pos, axis, cls in self.scope_log.get(rule, ()):
                if pos <= row:
                    out[axis] = cls
            self._scopes[key] = out
        return self._scopes[key]

    def spans(self, rule):
        """[(segment, scope)]: the segments of line positions over which the rule is in force, each with the scope it has there (word 6): the runs of line positions at which region_query.in_force names the same in-force row, read at every position a row of the rule or the line after it stands on; the last is a ray while the rule is not ended."""
        if rule in self._spans:
            return self._spans[rule]
        rows = self.rows.get(rule, ())
        marks = sorted(set([1] + [p for p, _ in rows] + [p + 1 for p, _ in rows]))
        runs, cur = [], None          # [row, first, last or None]
        for m in marks:
            r = self.in_force_row(rule, m)
            if cur is not None and r != cur[0]:
                cur[2] = m - 1
                runs.append(cur)
                cur = None
            if r is not None and cur is None:
                cur = [r, m, None]
        if cur is not None:
            runs.append(cur)
        self._spans[rule] = [(words.line(REF, first, last) if last is not None else words.line(REF, start=first), self.scope_of(rule, row)) for row, first, last in runs]
        return self._spans[rule]

    def scope_at(self, rule, at):
        """The rule's scope in force at the line position, or None when the rule is not in force there (L3, L10: read from the latest row)."""
        row = self.in_force_row(rule, at)
        return None if row is None else self.scope_of(rule, row)

    def in_force(self, rule, at):
        # NOTE[RT1-S3] in force = region_query.in_force names a row for the rule at the position (the segment from the line after the decision row to the next decision or end row, end row included; L3, L10: the latest row, never a pointwise E)
        return self.in_force_row(rule, at) is not None

    def term_set(self, axis, term, at=None):
        """The member set of the term's region on the axis, or None when it has none. With no line: the whole record's set (a live act's reading, M7). At a line (the ruling of 13 Nov, M2): the members whose holds row stands BELOW the line,
        kept by (axis, term, their count) (H3); a region with no member below the line is NO SET there: region_query.holds reads an empty set as held by every set with a member, so an empty set read as a set would put its term in every class."""
        if at is None:
            return self.query.sets.get(axis, {}).get(term)
        got = self.query.lines.get(axis, {}).get(term)
        if got is None:
            return None
        j = bisect.bisect_left(got[1], at)          # the holds rows of a region stand in line order: those below the line are the first j
        if not j:
            return None
        key = (axis, term, j)
        if key not in self._sets_at:
            self._sets_at[key] = frozenset(got[0][:j])
        return self._sets_at[key]

    def class_holds(self, cls, term, axis, at=None):
        """The region of the class holds the region of the term on the axis, or they are the same: region_query.holds over the two member sets (a term with no region on the axis holds nothing and is held by nothing). NOTE[RT1-S2] the one definition; no reading here (AGREE.tsv: 20.9 million inputs, 0 different).
        At a line both member sets are the sets at that line (the ruling of 13 Nov, M2)."""
        sets = self.query.sets[axis] if at is None else {cls: self.term_set(axis, cls, at), term: self.term_set(axis, term, at)}
        return rq.holds(sets.get(cls), sets.get(term))

    def member(self, cls, coord, axis, own=(), at=None, new=()):
        """THE ONE READING (the ruling of 14 Nov, part 4; at the act's line, the ruling of 13 Nov, M1 to M3): the act's value x is a member of the class S on the axis when S LISTS a thing the chain reaches from x: (1) S lists x, read from S's list
        at the line, never by the containment of x's own set, for a thing with a region of its own and for one with none; (2) x's own kind step reaches a kind class K, and S lists K or K is a member of S by (3); (3) x reaches by nesting steps only a
        thing S lists. A listing is region_query.holds of S's set and the one thing (`same` or `holds`). The sentence 'a value that has a region is read by that region alone' ENDS: what a thing holds says nothing about what holds it."""
        self.asked += 1
        if cls in self._less:          # NOTE[SW6E-CL-1] a class less a class: a member of the first class at the line and of the left-out class at none, both by this one reading, at this line, with the act's own links
            first, out = self._less[cls]
            return self.member(first, coord, axis, own, at, new) and not self.member(out, coord, axis, own, at, new)
        if cls in self._meet:          # NOTE[SW6E-P4A] the meet of two classes: a member of the first class at the line and of the second at the same line, both by this one reading, with the act's own links
            first, second = self._meet[cls]
            return self.member(first, coord, axis, own, at, new) and self.member(second, coord, axis, own, at, new)
        if cls in self._fact:          # NOTE[SW6E-P4A] the things whose own rows state a named fact: a link row of the thing, below the line, of the word (and the value); no list
            return self.states_fact(self._fact[cls], coord, at)
        if cls in self._inside:          # NOTE[SW6E-RL-1B] a class inside ceilings: the rule or draft is a member when its OWN scope lies inside the ceilings of one box, read at this line from its own rows
            return self.draft_in_a_box(self._inside[cls], coord, at)
        if self.computed:          # NOTE[SW6E-B4A1] the evaluator: a class that the decider computes reads no list
            told = self.computed_by(cls, axis, at)
            if told is not None:          # NOTE[SW6E-B4A3] kept (e) LEFT (AWIG-SW6E BUILD 4A-3 (b), archi :13145): a class told by a world is answered by the recorded chain alone; every listed member is placed, and the classes list no member row
                return self.computed_member(told, coord, axis, own, at)
        listed = self.chain_set(cls, at) if cls in self._succ_classes else self.term_set(axis, cls, at)          # S's list at the line; None when S has no member below it; NOTE[SW6E-PVIII] a class that follows the succession acts lists what the fold says at the line
        # NOTE[SW6E-PV-G] (archi :12174 (A), the old gate's own law of a founding, gate.py:448-460) THE SAME READING, the world listed: a class that LISTS A WORLD (its definition row names the world: its nesting source) holds a thing that its list could not hold when the thing's chain reaches the world: the place that the act names, the root where it names none, is the world or lies in it.
        # A thing the list could not hold: one that the asked act's own rows birth (`new`, this act only), or one that a laid act birthed (born from `laid_from` on). A thing the record's own founding holds, and the list does not, stays out. One computed step; nothing is stored.
        world = self.source_world(cls, at)
        if world is not None and world != coord and (coord in new or (self.laid_from is not None and self.table.births.get(coord, -1) >= self.laid_from)) and world in self.chain(coord, axis, own, at):
            return True
        if not listed:
            return False
        return any(rq.holds(listed, frozenset((y,))) for y in self.chain(coord, axis, own, at))

    computed = True          # NOTE[SW6E-B4A1] False: the Record reads every class from its list (today's reading, kept for the proof by decisions: the evaluator's answer against the list's)

    def computed_by(self, cls, axis, at):
        """NOTE[SW6E-B4A1] THE EVALUATOR's CHOICE: ("world", the world) for a class told by a world (PACKS.* excepted), ("nest", the class) for a nesting class of the stamp depth, None for every class that keeps its list (named at NOTE[SW6E-B4A1] above). Read from the record: the class's definition row (its world) and its name on its axis; nothing is stored."""
        world = self.source_world(cls, at)
        if world is not None:
            return None if cls.startswith(WORLD_LISTED) else ("world", world)
        if axis == NESTING_AXIS and cls.startswith(NESTING_CLASS_PREFIX):
            return ("nest", cls)
        return None

    def kind_set_of(self, cls, axis, at=None):
        """NOTE[SW6E-KD1] (archi :13170; PART KD-1) THE KIND SET: the class OBJ.<k> on the object axis, TGT.<k> on the target axis, that LISTS the kind class class:<k> (a kind class of the record at the line). -> that kind class, else None. Its member rows are the kind's own class and the things that keep a listing (named at PART KD-1 A0): a thing of the kind is a member by its kind link (the one reading, member), read from the record's rows and never from a list."""
        prefix = KIND_AXIS_PREFIX.get(axis)
        if prefix is None or not isinstance(cls, str) or not cls.startswith(prefix):
            return None
        kind_class = KIND_CLASS_PREFIX + cls[len(prefix):]
        listed = self.term_set(axis, cls, at)
        return kind_class if listed and kind_class in listed and kind_class in self.kind_classes(at) else None

    def kind_members(self, cls, axis, at=None):
        """NOTE[SW6E-KD1] THE WHOLE SET of a kind set (the whole-set readers' reading, as the world classes' is): what the class lists, and the things of the axis whose chain (their own kind step, then nesting steps) reaches a listed thing: the one reading of member, over every thing at once. None for a class that is no kind set."""
        if self.kind_set_of(cls, axis, at) is None:
            return None
        listed = self.term_set(axis, cls, at)
        return frozenset(listed) | frozenset(x for x in self.things(axis, at) if not self.chain(x, axis, (), at).isdisjoint(listed))

    def computed_member(self, told, coord, axis, own, at):
        """NOTE[SW6E-B4A1] THE EVALUATOR's ANSWER: the recorded chain of the thing (chain()) reaches the world (world), or the class is a recorded nesting step of the chain (nest); no list read."""
        return told[1] in self.chain(coord, axis, own, at)

    def whole_set(self, cls, axis, at):
        """NOTE[SW6E-P4B] THE WHOLE SET of a class at the act's line: the things of the axis that the one member reading holds in it (a class the decider computes lists no member: a meet, a class less a class, a fact class, a class inside ceilings, a class told by a world or a kind set); the members its own listing gives for a class that lists them; the thing itself for a name that is no class (a thing is a region of itself alone). Kept by (the count of lines, the class, the axis, the line)."""
        cache = self.__dict__.setdefault("_wholes", {})
        key = (len(self.lines), cls, axis, at)
        if key not in cache:
            told = cls in self._less or cls in self._meet or cls in self._fact or cls in self._inside or cls in self._succ_classes or self.computed_by(cls, axis, at) is not None or self.kind_set_of(cls, axis, at) is not None
            if told:
                cache[key] = frozenset(x for x in self.things(axis, at) if x != cls and self.member(cls, x, axis, at=at)) or frozenset((cls,))
            else:
                cache[key] = self.ceiling_sets(axis, cls, at) or frozenset((cls,))
        return cache[key]

    def class_axis(self, cls, prefer, at):
        """NOTE[SW6E-P4B] the axis a class stands on: the preferred axis when the class has a region there, else the first axis that holds one (a class is read on its own axis: the human class of the actor axis, asked of the things of the object axis that name actors)."""
        if cls in self._less or cls in self._meet or cls in self._fact or cls in self._inside or self.term_set(prefer, cls, at) is not None or self.kind_set_of(cls, prefer, at) is not None or self.computed_by(cls, prefer, at) is not None:
            return prefer
        return next((a for a in ("actor", "object", "target", "operation") + tuple(self.axes) if self.term_set(a, cls, at) is not None), prefer)

    def lies_in_class(self, scope_cls, scope_axis, ceiling, at):
        """NOTE[SW6E-P4B] a class of the draft's own scope lies within a class (archi's predicate WITHIN): equal to it, or every member of the scope class at the line a member of the other class at the line, by the one member reading; the other class is read on its own axis."""
        if scope_cls == ceiling:
            return True
        axis = self.class_axis(ceiling, scope_axis, at)
        return all(x == ceiling or self.member(ceiling, x, axis, at=at) for x in self.whole_set(scope_cls, scope_axis, at))

    def view_of_class(self, actor_class, at):
        """NOTE[SW6E-P4B] the view that the record gives the class of an actor axis (a row of the word view-of: the class, the view), or, for one actor, the view of the class that holds it (its category). None when no row gives one."""
        rows = {}
        for (a, b, w), p in zip(self.links, self.link_lines):
            if w == VIEW_OF_WORD and p < at:
                rows.setdefault(a, b)
        for p, a, b in self._worded.get(VIEW_OF_WORD, ()):
            if p < at:
                rows.setdefault(a, b)
        if actor_class in rows:
            return rows[actor_class]
        for c, v in rows.items():
            if self.member(c, actor_class, "actor", at=at) and not c.startswith(("OWNERS", "RULE-MAKERS", "EXTERNAL", "A01")):
                return v
        return None

    def makers_of(self, thing, at):
        """NOTE[SW6E-P4B] the makers of a thing as the record states them: the actor of the thing's birth row (the old gate's creator from the minting record) and each maker that a row of the word made-by names (the case fixtures' made-by rows)."""
        out = set()
        p = self.table.births.get(thing)
        if isinstance(p, int) and 0 < p <= len(self.lines) and p < at:
            actor = line_form.decode_line(self.lines[p - 1], self.table)[0].get("actor")
            if isinstance(actor, str):
                out.add(actor)
        for p, a, b in self._worded.get("made-by", ()):
            if a == thing and p < at and isinstance(b, str):
                out.add(b)
        return out

    def draft_scope(self, rule, at):
        """NOTE[SW6E-RL-1B] THE RULE'S OWN SCOPE AT THE ACT'S LINE: {axis: class} the latest scope row of each axis among the rule's own rows that stand below the line, and the rows of the rule's own write up to its first decision row when the line is one of the write's (an act that births the draft reads the scope rows its own write carries, one act, one write). {} for a rule with no scope row."""
        log = self.scope_log.get(rule)
        if not log:
            return {}
        w = self.rule_write(rule)
        own = frozenset()
        if w is not None and w["line"] <= (len(self.lines) + 1 if at is None else at) <= w["lines"][-1]:
            decided = [p for p, k in self.rows.get(rule, ()) if k == rq.IF_DECIDE]
            cut = min(decided) if decided else w["lines"][-1]          # the rows the act writes before the rule is in force: a scope row laid after its first decision row is a later version, read below its own line only
            own = frozenset(p for p in w["lines"] if p <= cut)
        out = {}
        for pos, axis, cls in log:
            if at is None or pos < at or pos in own:
                out[axis] = cls
        return out

    def ceiling_sets(self, axis, term, at):
        """NOTE[SW6E-RL-1B] the member set of a class or a thing on an axis at the line, the class's own name left out (a class holds itself by its own holds row); a thing is a region of itself alone; None when the term has no region on the axis."""
        got = self.term_set(axis, term, at)
        return None if got is None else (got - frozenset((term,)) or frozenset((term,)))

    def draft_in_a_box(self, boxes, rule, at):
        """NOTE[SW6E-RL-1B] the rule is held when, in ONE box, on EVERY axis the box names, the rule's own scope class on the axis exists and lies inside the ceiling or is the same as it: region_query.holds of the ceiling's set and the scope class's set, the one relation of two sets. A rule with no scope on an axis of the box is not inside it."""
        scope = self.draft_scope(rule, at)
        for box in boxes:
            held = True
            for axis, ceiling in box:
                have = scope.get(axis)
                if have is None or not rq.holds(self.ceiling_sets(axis, ceiling, at), self.ceiling_sets(axis, have, at)):
                    held = False
                    break
            if held:
                return True
        return False

    def open_at(self, program, at):
        """NOTE[SV1P1] the program is open at the line: region_query.open_at over the rows of its run (a load row below the line, no end row and no shed row of it between)."""
        return rq.open_at(self.runs.get(program, ()), at)

    def is_thing(self, axis, value, at=None):
        """The value is a thing of the axis (word 10's value check, read as membership): region_query.holds over the axis's things. NOTE[RT1-S2] the form check and the map's integrity check both ask it. At a line: the things at the line (M4)."""
        key = axis if at is None else self.things_key(axis, at)
        if key not in self._thing_sets:
            self._thing_sets[key] = frozenset(self.things(axis, at))
        return rq.holds(self._thing_sets[key], frozenset((value,)))

    def is_placed(self, axis, value, own=(), at=None):
        """NOTE[BLOCK1] the form check's question: a thing of the axis, or a value from which THE SAME CHAIN as the member reading reaches a thing of the axis (its own kind step first, then nesting steps only, with the act's own write rows; the
        ruling of 14 Nov, part 4). At a line: both read at the line (M4)."""
        if self.is_thing(axis, value, at):
            return True
        things = self._thing_sets[axis if at is None else self.things_key(axis, at)]
        return any(rq.holds(things, frozenset((c,))) for c in self.chain(value, axis, own, at) if c != value)          # the value itself is is_thing's question, asked above


def end_detail(rows):
    """NOTE[RT1-S3] ruling 6: the DETAIL TEXT of the decision row that ENDS a rule, the one form (archi :9775): `<id of the existence parameter>-0`, written on the rule's object piece (the caller wraps it in ITS OWN Detailed class: the tools load the form module
    more than once). rows = the name-form rows as they will be encoded (the creator's rows, in order); the existence parameter is born at the position of the first row whose object it is, and the id text is read from that position by the form's own id_text.
    A caller that has the names table writes the same text from table.births."""
    pos = next(i for i, r in enumerate(rows, line_form.FIRST_POSITION) if r.get("object") == EXISTENCE)
    return "%s-0" % line_form.id_text(pos)


class Placed(object):
    """NOTE[BLOCK1] the record as ONE act reads it: the record itself, unchanged, and the nesting links of the act's own write rows beside it (never kept, never written into the record). Every other attribute is the record's."""

    def __init__(self, record, own, born=(), new=(), lines=None):
        self.record, self.own, self.born, self.new = record, tuple(own), tuple(born), tuple(new)          # NOTE[SW6E-PV-G] new: the things the act's own rows birth, of any birth row          # NOTE[SW6E-PIV] born: the things the act's own row founds, dots of the object and target line for this act only
        self.birth_lines = dict(lines or {})          # NOTE[SW6E-P5C] {line: name} of the things the act's own rows birth (Record.own_birth_lines): an id of the act's own details names one of them

    def __getattr__(self, name):
        return getattr(self.record, name)

    def id_name(self, text):
        """NOTE[SW6E-P5C] the name that an id text names: the record's table, then the things that the act's own rows birth (the label of an input's word, R22), never kept"""
        got = self.record.id_name(text)
        if got is None and self.birth_lines:
            try:
                got = self.birth_lines.get(line_form.parse_id(text))
            except (ValueError, TypeError, line_form.LineFormRefused):
                got = None
        return got

    def value_reason(self, param, text, at):
        return Record.value_reason(self, param, text, at)          # NOTE[SW6E-P5C] the value's reading names an id through THIS view (the act's own births included)

    def is_placed(self, axis, value, at=None):
        return (axis in FOUNDED_AXES and value in self.born) or self.record.is_placed(axis, value, self.own, at)

    member = lambda self, cls, coord, axis, at=None: self.record.member(cls, coord, axis, self.own, at, self.new)          # the record's one membership reading, given the act's own links and the act's line (a delegating call, no second definition)


def refusal_by_form(name, axis, why, at):
    return {"verdict": REFUSE, "cite": "form:" + name, "by": "form", "at": at, "axes": [axis], "read": [], "detail": why}


def read_form(act, record, at):
    """The act's form: None when sound, else the REFUSE by name. Reads no region."""
    for key in act:
        if key not in ACT_AXES and key not in ("at", "details") and not key.startswith(SITUATION):
            return refusal_by_form(UNKNOWN_COORDINATE, key, "the act carries %r, which is no axis of the interaction space" % (key,), at)
    for axis in ACT_AXES + tuple(k for k in act if k.startswith(SITUATION)):
        v = act.get(axis)  # NOTE[GL1] no word of the words module reads a missing coordinate (C11 region indexes point[name]); presence is tested here, W10 reads the rest
        if v is None or v == "":
            return refusal_by_form(MISSING, axis, "the act has no value on the axis %s" % axis, at)
        d = record.dimension(axis, at)          # the dimension of the things at the act's line (H1; the ruling of 13 Nov, M4)
        if not d["attached"]:
            return refusal_by_form(UNATTACHED, axis, "the dimension %s is not attached: it holds no value" % axis, at)
        if not record.is_placed(axis, v, at=at):        # NOTE[RT1-S2] membership is region_query.holds; the refusal's text is word 10's own, read from its value check
            try:
                d["value"](v)
            except ValueError as e:
                return refusal_by_form(NOT_A_THING, axis, str(e), at)
            raise AssertionError("region_query.holds and word 10's value check disagree on %r on the axis %s" % (v, axis))
    return read_details(act, record, at)


def read_details(act, record, at):
    """NOTE[SW6E-IN2] design/87 [L6] (a) to (e), [L7], I3: THE DETAILS OF THE ASKED ACT, read by form BEFORE ANY RULE, each fault refused by its own name. `act["details"]` = the act's rows' details, [(field, detail text)], each the one detail of one of the act's rows as the written form holds it:
    the input's name as an id, a hyphen, the typed value. THE KEY'S PRESENCE IS THE ASK: an act that carries no `details` key is asked no input (its answer is what it was, byte for byte); an act that carries the key, empty or not, is an act whose rows are asked, and the inputs of its operation are read.
    Per detail, in order: (d) a field that the gate stamps, supplied; (a) a name that the operation's definition does not declare at the line (the declare-input rows below it); (b) a detail on another field than its landing; (c) a value outside its parameter's definition (Record.value_reason: word 10's own dimension, called).
    Then (e): a declared input that is required (no optional row, no default row), that lands in a content, a payload or a detail (a qualifying input; a coordinate input stands in its field and is never read here, K1), and that no detail names. NO RULE READS AN INPUT ([L7]): the point stays the four fields. None when sound."""
    details = act.get("details")
    if details is None:
        return None
    QUALIFYING = ("content", "payload", "detail")          # NOTE[SW6E-AR1] design/87 ADDENDUM 3 K2 and [A3]: the landings of a qualifying input; the act-field landings are coordinates (K1)
    op = act.get("operation")
    inputs, stamped = record.inputs_at(op, at)
    carried = set()
    for field, text in details:
        m = DETAIL_RE.fullmatch(text) if isinstance(text, str) else None
        name = record.id_name(m.group(1)) if m else None
        if name is None:
            return refusal_by_form(UNDECLARED_INPUT, field, "the detail %r of the act names no input that the record holds" % (text,), at)
        name = name.split("#")[0]
        if name in stamped:
            return refusal_by_form(STAMPED_SUPPLIED, field, "the act supplies %s, a field that the gate itself stamps: the caller may not supply it" % name, at)
        if name not in inputs:
            return refusal_by_form(UNDECLARED_INPUT, field, "%s does not declare the input %s at line %d" % (op, name, at), at)
        if "made" in inputs[name]["landings"]:          # NOTE[SW6E-LF1] design/87 ADDENDUM 5: a MADE name's declaration row says 'made' in the place of a landing; a told value under it is refused, whatever its field and value
            return refusal_by_form(MADE_TOLD, field, "%s declares %s as MADE (the code that makes the act computes it): a value handed in under it is refused" % (op, name), at)
        landings = inputs[name]["landings"]
        if any(w in ACT_AXES for w in landings):          # NOTE[SW6E-AR1] design/87 ADDENDUM 3 K1, ruled [A1]: a COORDINATE input stands in its field and is no detail; a detail that names one is refused under arm (b)'s name
            return refusal_by_form(WRONG_FIELD, field, "the input %s of %s is a coordinate: it stands in its field (%s) and is no detail" % (name, op, ", ".join(w for w in landings if w in ACT_AXES)), at)
        qualifying = [w for w in landings if w in QUALIFYING]
        if not qualifying:          # NOTE[SW6E-AR1] [A3]: the landings occurrence-time and kind are no details: no arm reads one
            continue
        if field not in qualifying:
            return refusal_by_form(WRONG_FIELD, field, "the input %s of %s lands in %s and the detail stands on %s" % (name, op, ", ".join(qualifying), field), at)
        why = record.value_reason(name, m.group(2), at)
        if why is not None:
            return refusal_by_form(VALUE_OUTSIDE, field, why, at)
        carried.add(name)
    missing = sorted(n for n, i in inputs.items() if not i["optional"] and not i["default"] and n not in carried and not any(w in ACT_AXES for w in i["landings"]) and any(w in QUALIFYING for w in i["landings"]))          # NOTE[SW6E-AR1] [A5]: a required QUALIFYING input that no detail names
    if missing:
        first = next(w for w in inputs[missing[0]]["landings"] if w in QUALIFYING)
        return refusal_by_form(REQUIRED_MISSING, first, "%s requires the input(s) %s and the act carries none of them" % (op, ", ".join(missing)), at)
    return None


def read_value(act, record, at):
    """THE MEMBER-ROW REFUSAL (AWIG-FR1 part 1C; archi :10460, :10468): an act told FORM_OWN whose operation is CREATE-RELATIONSHIP into a set that reads no value at its line is refused BY FORM, citing form:unattached-dimension, the text naming members-told-by and the set (the first member row of a class
    with no value). None when sound."""
    if act.get("operation") not in REL_NAMES:
        return None
    t = act.get("target")
    if not record.is_set(t) or record.set_value(t, at) is not None:
        return None
    return refusal_by_form(UNATTACHED, MEMBERS_TOLD_BY, "the set %s carries no value on %s at line %d: a member row into it is refused (the value is a link row of the set's own birth write, its choice born before it)" % (t, MEMBERS_TOLD_BY, at), at)


# ---------------------------------------------------------------------------------------------------------------------------------- THE FORM READS THE OPERATION'S OWN CHECKS (AWIG-SW6E BUILD 5C; archi ADDENDUM 36 (2), ADDENDUM 37 (1), [A7])
# NOTE[SW6E-B5C] A CHECK IS THE OPERATION'S CONDITION, NEVER A RULE's AXIS: for every check that the operation's own rows hold (the derivations' reader lists them, tools/constitution/derivation_reader.py definitions), the form asks the ONE READER OF EACH KIND OF CONDITION for its value at the act's line:
# the derivations' reader for every kind it reads, the state-of-a-key reading (key_state_reader.py, the one reader of that kind of condition: archi ADDENDUM 37 (1)) for binding and kind. It holds: the next check. It fails: REFUSE by CHECK_BY, citing the law that the check's own rows cite (their rule-cited column), the check named.
# No reading values it: REFUSE BY FORM, CHECK_UNREAD, the check named. TWO OUTPUTS ONLY. The first check in the operation's own order that does not hold decides; the answer lists EVERY unread check of the operation in `unread` (the ask's list). The reader is not handed the acting actor (as before): a check that needs it stays unread.
CHECK_PASSES, CHECK_FAILS = "passes", "fails"
# NOTE[SW6E-P4B] (archi :13421 draft 2, the plan list's ADDENDUM 38 (3) (a); mtr :13441, :13485) THE THIRD READER, THE READER OF A DRAFT'S SCOPE: the form reads the two kinds of the bounds that bind every rule, each cited by the law of its own CHECK row of DECIDE-DRAFT, over the draft's OWN scope rows at the act's line (draft_scope, the reading that draft_in_a_box reads).
# WITHIN: a class of the draft's own scope lies within a class (equal to it, or every member of the scope class at the line a member of the other class at that line, the one member reading). HOLDS NO MAKER: no thing that the draft's object class holds has a maker that the draft's actor class holds. The rules RD1 to RD8 of archi's file: a check whose applies_to does not hold of the draft HOLDS (RD2); a delegation (operation DECIDE-DRAFT) is bound by none of the four bounds (RD5);
# a bound draft with scope rows and no class on the axis FAILS (RD3); a draft with no scope row at all leaves the check UNREAD (RD4); a scope class that is a class inside ceilings lies within a view (RD6); applies_when_result narrows only where the act carries its result as a row, and it is content: every decision is bound (RD7); the fifth clause reads the decider's own whole answer asked for the acting actor over each draft the delegation's object class holds, a chain that returns to a draft already asked is no member and ends (RD8).
DRAFT_WITHIN, DRAFT_NO_MAKER = "draft_within", "draft_holds_no_maker"
DRAFT_KINDS = (DRAFT_WITHIN, DRAFT_NO_MAKER)
THE_ACTS_OBJECT, EVERY_DRAFT, DRAFT_OP_PREFIX, CLASS_PREFIX = "the-acts-object", "every-draft", "draft-operation:", "class:"
VIEW_OF_DRAFTS_ACTOR, ACTING_MAY_DECIDE, TOLD_BY_A_WORLD = "the-view-of-the-drafts-actor-class", "what-the-acting-actor-may-itself-decide", "told-by-a-world"
VIEW_OF_WORD = "view-of"          # the word of the row that gives the view of an actor class: the class, the view (laid by the generator)
DECIDE_DRAFT_OP = "DECIDE-DRAFT"
_RD8_ASKED = set()          # the (actor, draft) pairs that the fifth clause is asking now: a chain of delegations that returns to one is no member and ends
CHECK_AXIS_SHAPE = re.compile(r"^sit\.[A-Za-z0-9-]+\.\d+-[a-z-]+$")          # the shape the generator gave a check's axis, sit.<operation>.<n>-<kind> (derivation_reader.axis_name): a pair that a hand map states on such an axis states a check by coordinate


def is_check_axis(axis):
    """True for a name of the shape of a check's axis: no rule names one and no act carries one (the form reads the checks); a hand map that still states one is listed apart by its reader (scenarios.py)."""
    return isinstance(axis, str) and CHECK_AXIS_SHAPE.match(axis) is not None
_READERS, _CITE_INDEX = [], {}          # the two readers, loaded on first use (each imports this module); {id(links): (links, n, {(operation, kind): [(detail word, line)]})}


def _readers():
    if not _READERS:
        from . import derivation_reader, key_state_reader
        _READERS.extend((derivation_reader, key_state_reader))
    return _READERS


def unlinked_kinds(record, op):
    """-> [kind] in the order of their first row: the check kinds that the operation's own definition rows state and that no `uses` link of the derivations holds (archi's CHECK row of DECIDE-DRAFT, draft_consistency: 'no wiring row now'; mtr :13409 (D)). A kind is told by the rows, never by a list: a link row from the operation whose word is a detail pair (a parameter and its value) and whose target is NO input of the operation
    and no kind of the derivations. Kept per record's link list. Such a check has no reading: the form's closed side refuses it by check-unread."""
    dr, _par = _readers()
    links = record.links
    ent = _CITE_INDEX.get(("unlinked", id(links)))
    if ent is None or ent[0] is not links or ent[1] != len(links):
        kinds = set(dr.band(record)["kinds"])
        inputs = dict((o, set(dr.base(n) for _p, _k, n, _e in rows)) for o, rows in record.input_rows.items())
        idx = {}
        for a, b, w in links:
            if isinstance(a, str) and isinstance(b, str) and isinstance(w, str) and "-" in w and not a.startswith(dr.SLOT_THING) and dr.base(b) not in kinds and dr.base(b) not in DRAFT_KINDS and dr.base(b) not in inputs.get(a, ()) and a in inputs:
                if dr._pair(record, w) is not None and b not in idx.setdefault(a, []):
                    idx[a].append(b)
        ent = _CITE_INDEX[("unlinked", id(links))] = (links, len(links), idx)
    return [dr.base(b) for b in ent[2].get(op, ())]


def _pair_any(record, w):
    """(parameter, value) of the detail word of a check row: the pair of ids that the copy writes (the derivations' reader's _pair), or the plain text that the scratch record writes; None for no pair."""
    dr, _par = _readers()
    got = dr._pair(record, w)
    if got is not None:
        return got
    head, sep, tail = w.partition("-") if isinstance(w, str) else ("", "", "")
    return (head, tail) if sep and head and tail else None


def draft_instances(record, op):
    """-> [{'kind', 'params', 'cite'}] in the operation's own order: the instances of the two kinds of the reader of a draft's scope that the operation's own rows hold (a link row from the operation to the kind, its detail the pair <parameter>-<value>); an instance ends where a parameter that it holds stands again. Kept per record's link list."""
    links = record.links
    ent = _CITE_INDEX.get(("draft", id(links)))
    if ent is None or ent[0] is not links or ent[1] != len(links):
        idx = {}
        for (a, b, w), p in zip(links, record.link_lines):
            if not (isinstance(a, str) and isinstance(b, str) and isinstance(w, str)):
                continue
            kind = b.split("#", 1)[0]
            kind = kind[len("check:"):] if kind.startswith("check:") else kind
            if kind not in DRAFT_KINDS:
                continue
            pair = _pair_any(record, w)
            if pair is None:
                continue
            seq = idx.setdefault(a, [])
            if not seq or seq[-1]["kind"] != kind or pair[0] in seq[-1]["params"]:
                cited = line_form.decode_line(record.lines[p - 1], record.table)[0].get("rule_cited")
                seq.append({"kind": kind, "params": {}, "cite": cited if isinstance(cited, str) and cited else LAW_DEFAULT})
            seq[-1]["params"][pair[0]] = pair[1]
        ent = _CITE_INDEX[("draft", id(links))] = (links, len(links), idx)
    return ent[2].get(op, [])


def draft_axes(record, op):
    """-> [(axis, instance)]: each instance of the reader of a draft's scope by the name the generator gives a check's axis, numbered after the operation's other checks (sit.<operation>.<n>-<kind>)."""
    dr, _par = _readers()
    defs = dr.definitions(record).get(op)
    n0 = (len(defs["instances"]) if defs else 0) + len(unlinked_kinds(record, op))
    return [(dr.axis_name(op, n0 + k, i["kind"]), i) for k, i in enumerate(draft_instances(record, op), 1)]


def draft_check_value(record, inst, obj, at, actor):
    """-> (value, cause): 'passes' | 'fails' | None (unread, its cause) | a function that gives the value when asked (the fifth clause: it asks the decider's own whole answer for each draft its object class holds, and the form asks it only when a check is reached). The draft is the act's object; its scope is the scope rows that stand at the act's line (draft_scope, RD1)."""
    p = inst["params"]
    if p.get("draft") != THE_ACTS_OBJECT or not isinstance(obj, str) or not obj:
        return None, "the check reads the draft that the act's object names, and the act names none"
    scope = record.draft_scope(obj, at)
    if not scope:
        return None, "the draft %s has no scope row at the line: its fields are content (RD4)" % obj          # RD4: a draft with no scope row at all leaves the check unread
    applies = p.get("applies_to", EVERY_DRAFT)
    if applies != EVERY_DRAFT:
        want = applies[len(DRAFT_OP_PREFIX):] if applies.startswith(DRAFT_OP_PREFIX) else None
        have = scope.get("operation")
        if want is None or have is None or not (have == want or want in record.whole_set(have, "operation", at)):
            return CHECK_PASSES, None          # RD2: the check does not bind this draft
    acting_may = inst["params"].get("within") == ACTING_MAY_DECIDE
    have_op = scope.get("operation")
    if have_op is not None and not acting_may and (have_op == DECIDE_DRAFT_OP or DECIDE_DRAFT_OP in record.whole_set(have_op, "operation", at)):
        return CHECK_PASSES, None          # RD5: a delegation is bound by the fifth clause alone
    if inst["kind"] == DRAFT_NO_MAKER:
        actor_cls, obj_cls = scope.get(p.get("actor_axis", "actor")), scope.get(p.get("object_axis", "object"))
        if actor_cls is None or obj_cls is None:
            return CHECK_FAILS, None          # RD3
        actors, objs = record.whole_set(actor_cls, "actor", at), record.whole_set(obj_cls, "object", at)
        bad = any(not actors.isdisjoint(record.makers_of(x, at)) for x in objs)
        return (CHECK_FAILS if bad else CHECK_PASSES), None
    axis = p.get("scope_axis", "object")
    cls = scope.get(axis)
    if cls is None:
        return CHECK_FAILS, None          # RD3
    if p.get("class_form") == TOLD_BY_A_WORLD and record.source_world(cls, at) is None:
        return CHECK_FAILS, None
    within = p.get("within", "")
    if within == ACTING_MAY_DECIDE:
        if not isinstance(actor, str) or not actor:
            return None, "the acting actor is not handed to the reader"

        def fifth():
            return _fifth_clause(record, obj, cls, axis, at, actor)
        return fifth, None
    if cls in record._inside:
        return (CHECK_PASSES if within == VIEW_OF_DRAFTS_ACTOR else CHECK_FAILS), None          # RD6: a class inside ceilings lies within a view; it lies within no other class by its ceilings alone
    if within == VIEW_OF_DRAFTS_ACTOR:
        ac = scope.get("actor")
        view = record.view_of_class(ac, at) if ac is not None else None
        if view is None:
            return None, "no row gives the view of the draft's actor class %s" % ac
    elif within.startswith(CLASS_PREFIX):
        view = within[len(CLASS_PREFIX):]
    else:
        return None, "the form of the within parameter %r is read by no one" % within
    return (CHECK_PASSES if record.lies_in_class(cls, axis, view, at) else CHECK_FAILS), None


def _fifth_clause(record, draft, cls, axis, at, actor):
    """RD8: the delegation's object class lies within the drafts that the acting actor may itself decide, by the decider's own whole answer asked for the actor, the operation DECIDE-DRAFT and each draft that the class holds at the line. A draft already asked (a chain that returns to it) is no member and ends."""
    key = (actor, draft)
    if key in _RD8_ASKED:
        return CHECK_FAILS
    _RD8_ASKED.add(key)
    try:
        for d in sorted(record.whole_set(cls, axis, at)):
            if d == cls or (actor, d) in _RD8_ASKED:
                if d != cls:
                    return CHECK_FAILS
                continue
            if decide({"actor": actor, "operation": DECIDE_DRAFT_OP, "object": d, "target": d, "at": at}, record)["verdict"] != ALLOW:
                return CHECK_FAILS
        return CHECK_PASSES
    finally:
        _RD8_ASKED.discard(key)


def check_axes(record, op):
    """-> {axis: kind}: the operation's own checks as the record's definition rows hold them, each by the name the generator gave its axis (sit.<OP>.<n>-<kind>); {} for an operation that bears none. Never a rule's."""
    dr, _par = _readers()
    defs = dr.definitions(record).get(op)
    out = dict((dr.axis_name(op, i["n"], i["check"]), i["check"]) for i in defs["instances"]) if defs else {}
    n0 = len(defs["instances"]) if defs else 0
    for k, kind in enumerate(unlinked_kinds(record, op), 1):
        out[dr.axis_name(op, n0 + k, kind)] = kind
    for axis, inst in draft_axes(record, op):          # NOTE[SW6E-P4B] the instances of the reader of a draft's scope
        out[axis] = inst["kind"]
    return out


def check_values(record, op, obj, tgt, details, at, actor=None, cites=None, names=None):
    """-> [(axis, kind, value, why)] in the operation's own order: value 'passes' | 'fails' | None (no reading values it, `why` its cause) | a function that gives the value (the third reader's fifth clause). NOTE[SW6E-P4B] the instances of the two kinds of the reader of a draft's scope follow the operation's other checks; the derivations' reader is handed the acting actor (NOTE[SW6E-P5A])."""
    dr, par = _readers()
    defs = dr.definitions(record).get(op)
    unlinked = unlinked_kinds(record, op)
    drafts = draft_axes(record, op)
    if not defs and not unlinked and not drafts:
        return []
    defs = defs or {"instances": [], "ambiguous": False}
    why = {}
    got = dr.read_axes(record, op, obj, at, tgt, details, actor, None, why, cites, names) if isinstance(obj, str) and obj else {}          # NOTE[SW6E-P5A] archi :13509 (g): the derivations' reader is handed the acting actor (a default that is the actor's word, a map that names $actor, the-acting-actor); it was handed none before
    states = par.state_readings(record).get(op, {})
    out = []
    for inst in defs["instances"]:
        axis = dr.axis_name(op, inst["n"], inst["check"])
        if inst["check"] in par.STATE_READ:          # NOTE[SW6E-B5C] ADDENDUM 37 (1): the state of a key (binding, kind) is read by its own reader, one walk over the act rows in line order
            rd = states.get(axis)
            value, cause = None, None
            if not isinstance(obj, str) or not obj:
                cause = "the act's object is no name"
            elif rd is None:
                cause = "the record holds no reading of the state of a key for this check"
            elif rd["why"]:
                cause = rd["why"]
            else:
                value = par.state_value(record, rd, obj, tgt, at)
                if value is None:
                    cause = "the key or its class is unread at the line"
            out.append((axis, inst["check"], value, cause))
        else:
            value = got.get(axis)
            out.append((axis, inst["check"], value, None if value is not None else why.get(axis, "the act's object is no name" if not isinstance(obj, str) or not obj else "no reading values it")))
    for k, kind in enumerate(unlinked, 1):          # NOTE[SW6E-B5C] mtr :13409 (D): a declared check whose kind has no link holds no reading: unread, at the form's closed side
        out.append((dr.axis_name(op, len(defs["instances"]) + k, kind), kind, None, "the check kind %s has no link of the derivations in the record: no reading values it" % kind))
    for axis, inst in drafts:          # NOTE[SW6E-P4B] the third reader
        value, cause = draft_check_value(record, inst, obj, at, actor)
        out.append((axis, inst["kind"], value, cause))
    return out


def check_cite(record, op, kind, axis):
    """-> the law that the check's own rows cite: the rule-cited column of the link rows that lay the check instance (archi :8226 (1)); the default law where no row is found."""
    dr, _par = _readers()
    links = record.links
    ent = _CITE_INDEX.get(id(links))
    if ent is None or ent[0] is not links or ent[1] != len(links):
        idx = {}
        for (a, b, w), p in zip(links, record.link_lines):
            if isinstance(a, str) and isinstance(b, str) and isinstance(w, str) and "-" in w:
                idx.setdefault((a, b.split("#", 1)[0]), []).append((w, p))
        ent = _CITE_INDEX[id(links)] = (links, len(links), idx)
    defs = dr.definitions(record).get(op)
    inst = next((i for i in (defs["instances"] if defs else ()) if dr.axis_name(op, i["n"], i["check"]) == axis), None)
    if inst is None:          # an unlinked kind: the rule-cited column of its first row
        for w, p in ent[2].get((op, kind), ()):
            cited = line_form.decode_line(record.lines[p - 1], record.table)[0].get("rule_cited")
            return cited if isinstance(cited, str) and cited else LAW_DEFAULT
        return LAW_DEFAULT
    want = ("message", inst["message"]) if inst["message"] else None
    first = next(iter(inst["rows"].items()), None)
    for w, p in ent[2].get((op, kind), ()):
        pair = dr._pair(record, w)
        if pair is not None and ((want is not None and pair == want) or (want is None and first is not None and pair == (first[0], first[1][0]))):
            cited = line_form.decode_line(record.lines[p - 1], record.table)[0].get("rule_cited")
            return cited if isinstance(cited, str) and cited else LAW_DEFAULT
    return LAW_DEFAULT


def read_checks(act, record, at, details=None, names=None):
    """THE FORM'S READING OF THE OPERATION'S OWN CHECKS (NOTE[SW6E-B5C] above). -> None when every check holds (or the operation bears none), else the one REFUSE. `record` is the record itself, never the act's Placed view: the readers read the rows below the act's line."""
    op = act.get("operation")
    cites = {}          # NOTE[SW6E-P5B] R16 (archi :13540): the law that the reader gives for an axis that failed at a level bearing slot-cite (the check parameter's own value); with none, the check's own cite stands
    vals = check_values(record, op, act.get("object"), act.get("target"), details, at, act.get("actor"), cites, names)
    if not vals:
        return None
    unread = [a for a, _k, v, _w in vals if v is None]
    for axis, kind, value, cause in vals:
        if callable(value):          # NOTE[SW6E-P4B] the fifth clause asks the decider's own whole answer: read when its check is reached
            value = value()
        if value == CHECK_PASSES:
            continue
        if value == CHECK_FAILS:
            cite = next((i["cite"] for ax, i in draft_axes(record, op) if ax == axis), None) if kind in DRAFT_KINDS else (cites.get(axis) or check_cite(record, op, kind, axis))
            return {"verdict": REFUSE, "cite": cite, "by": CHECK_BY, "at": at, "axes": [axis], "read": [], "unread": unread,
                    "detail": "the check %s of %s fails at line %d: its own rows (%s) are not met by the act" % (axis, op, at, kind)}
        return dict(refusal_by_form(CHECK_UNREAD, axis, "the check %s of %s (%s) has no reading that values it: %s" % (axis, op, kind, cause), at), unread=unread)
    return None


# ---------------------------------------------------------------------------------------------------------------------------------- the tied view of C08 (AWIG-SW6E PART M2; design/88 [L2], [L3], [L7], B2)
# NOTE[SW6E-PM2] THE DECIDER's LOOP IS A VIEW of words.not_tag(closed=True, point, regions) (C08, the declared space of rules: what lies in no allowed region is not allowed, L04), with C11's regions: each in-force rule is one region, its class on each axis is the class's members at the act's line
# (the membership reading, Record.member, handed to the formula as the class that lists the asked value, or none), and the point is the act's coordinates. The view stops at the first region that holds (the order the rules are read in); the verdict and its cite are the view's.
# IN CHECK MODE (the environment word below, or tie_on()) every verdict that the loop gives by membership is asked of the formula too, and the two are compared: the verdict, and the region it cites (those read before it refuse, it allows). ONE difference stops the run by name (TieBroken).
# THE TIE COVERS WHAT THE LOOP ADDS TO THE FORMULA: 'some region holds the point on every axis'. The membership that the loop hands the formula (Record.member) is tied by PART M3 and is claimed by no line here.
TIE_ENV = "AWIG_TIE_CHECK"          # set to 1: every decision of the loop is tied to C08 as it is made, and the count of the questions is printed at the end of the run on the error stream
CHECK = None          # the check mode's counts, or None when it is off: {"acts": decisions tied, "questions": questions asked of the formula}


class TieBroken(AssertionError):
    """NOTE[SW6E-PM2] the loop's answer and the formula's differ: .name is the word (C08), .listing the act's point and the two answers."""

    def __init__(self, name, reason, listing=None):
        AssertionError.__init__(self, "TIE BROKEN %s: %s" % (name, reason))
        self.name, self.reason, self.listing = name, reason, listing


def tie_on():
    """The check mode on, its counts at zero; -> the counts."""
    global CHECK
    CHECK = {"acts": 0, "questions": 0, "broken": 0}
    return CHECK


def tie_off():
    """The check mode off; -> the counts it kept (None when it was off)."""
    global CHECK
    got, CHECK = CHECK, None
    return got


def region_holds(answers):
    """THE VIEW (C08 closed, C11): one region holds the point when its class on every axis of its own lists the point's value there; a region of no axis holds every point (words.not_tag: all over nothing)."""
    return all(answers.values())


def tied(verdict, point):
    """The verdict that region_holds gave, tied to words.not_tag in check mode; the verdict itself when the check mode is off. -> the verdict."""
    if CHECK is None:
        return verdict
    pt = dict(point)
    regions = []
    for _rule, answers in verdict["read"]:
        for axis in answers:
            pt.setdefault(axis, axis)          # a situation axis that the rule names and the point does not carry: the axis's own name stands for the value that the loop's reading of it (the fold's list) answers
        regions.append(dict((axis, (pt[axis],) if ok else ()) for axis, ok in answers.items()))
    asked = lambda regs: words.not_tag(REF, None, None, None, closed=True, point=pt, regions=regs)["allowed"]
    want = verdict["verdict"] == ALLOW
    CHECK["acts"] += 1
    CHECK["questions"] += 1
    got = asked(regions)
    if got != want:
        CHECK["broken"] += 1
        raise TieBroken("C08", "the loop answers %s and words.not_tag(closed=True) answers %s for the point %r over %d regions read" % (verdict["verdict"], ALLOW if got else REFUSE, sorted(pt.items()), len(regions)), [verdict, got])
    if want:
        CHECK["questions"] += 2
        if asked(regions[:-1]) or not asked(regions[-1:]):
            CHECK["broken"] += 1
            raise TieBroken("C08", "the loop cites %s, the region the formula does not find first, for the point %r" % (verdict["cite"], sorted(pt.items())), [verdict, got])
    return verdict


if os.environ.get(TIE_ENV):
    import atexit
    tie_on()
    atexit.register(lambda: print("TIE C08 (loop.decide, words.not_tag closed): %d decisions tied, %d questions asked of the formula, %d differences" % (CHECK["acts"], CHECK["questions"], CHECK["broken"]), file=sys.stderr) if CHECK is not None else None)
    atexit.register(lambda: print(rs.tie_report(), file=sys.stderr) if rs.tie_report() is not None else None)          # NOTE[SW6E-M3] the walk's tie (word 13) reports beside it          # NOTE[SW6E-PM2] the one report line of the check mode, on the error stream; the loop writes no file


def decide(act, record, rows=None, form=None, details=None):
    """gate(a, t): ALLOW citing the rule whose region holds the act's point, or REFUSE by name. Two outputs only. `form` = the form the act's write was told by (loop.FORM_OWN for a member row of its own): given, a member row into a set with no value is refused by form; a caller that passes none changes no answer.
    `rows` (NOTE[BLOCK1], mtr :9818 (2)) = the act's OWN write rows (the birth row of a thing, its placement, its kind link), added for this act only and never to the record: a thing the write births is read with the places the write gives it.
    `details` (NOTE[SW6E-B5C]) = the details of the act's rows, [(field, detail text)], handed to the readers of the operation's own checks (a check keyed on an input other than the object reads that input's value from them); none: the act carries no input. The act itself carries no `details` key."""
    told_form = form          # the form the act's write was told by (the parameter), kept before `form` reads the act's own form below
    whole = record          # NOTE[SW6E-B5C] the record itself, kept before the act's own rows are added: the checks' readers read the rows below the line
    at = act["at"] if act.get("at") is not None else record.next_position()
    if rows:
        record = Placed(record, record.own_links(rows, at), record.own_founded(rows), (), whole.own_birth_lines(rows, at))  # PLANT-OWN-SITE
        if isinstance(record, Placed):
            record.new = record.record.own_born(rows, at)          # NOTE[SW6E-PV-G] the things the act's own rows birth, for this act only
    form = read_form(act, record, at)  # PLANT-1-SITE
    if form is None and told_form == FORM_OWN:
        form = read_value(act, record, at)
    if form is None and rows:          # NOTE[SW6E-BN1] a thing is born once: the act's own birth row bears a name that stands, refused by form before any rule (Placed holds the record as `.record`)
        standing = record.record.name_stands(rows, at)
        if standing:
            form = refusal_by_form(NAME_STANDS, "object", "the name %s stands at line %d: a thing is born once, so an act whose own birth row bears it is refused" % (", ".join(standing), at), at)
    if form is not None:
        return form
    if record.member(PROGRAM_CLASS, act["actor"], "actor", at=at) and not record.open_at(act["actor"], at):  # PLANT-SV1-SITE
        return refusal_by_form(NOT_OPEN, "actor", "the actor is not open at this line", at)
    checked = read_checks(act, whole, at, details, record.id_name if isinstance(record, Placed) else None)          # NOTE[SW6E-B5C] the operation's own checks, read at the form and before any region, for every caller alike; NOTE[SW6E-P5C] the readers name an id of the act's own details through the act's view (its own births included)
    if checked is not None:
        return checked
    point = [(a, act[a]) for a in ACT_AXES + tuple(k for k in act if k.startswith(SITUATION)) if act.get(a) not in (None, "")]       # C11: the point is read on the dimensions it carries; whether it carries them all is the form's reading (above)
    read, skipped, axes = [], [], [a for a, _ in point]
    for rule in record.rules:
        if not record.in_force(rule, at):
            skipped.append(rule)
            continue
        scope = record.scope_at(rule, at) or {}  # PLANT-2-SITE
        answers = {}
        for axis, coord in point:
            cls = scope.get(axis)
            if cls is None and axis.startswith(SITUATION):
                continue                # NOTE[GL1] C11: a point is tested on the region's OWN dimensions; a situation coordinate the rule does not name is not read by it (the four act axes stay: an axis left out never reads 'any')
            answers[axis] = cls is not None and (record.chain_stands(cls, at) if axis.startswith(SITUATION) and cls in getattr(record, "_succ_classes", ()) else record.member(cls, coord, axis, at=at))          # the member read at the act's line (the ruling of 13 Nov, M1); NOTE[SW6E-PVIII] [S2] a class that follows the succession acts, on a situation axis, passes when its list is not empty
        for axis in scope:                                      # a situation axis the rule names and the point does not carry holds no point: an axis left out never reads 'any' (the four act axes are complete by the form's reading)
            if axis not in answers and axis.startswith(SITUATION):
                answers[axis] = record.chain_stands(scope[axis], at)          # NOTE[SW6E-PVIII] [S2] the situation of a class that follows the succession acts needs no coordinate of the act: the fold's list at its line is the answer (False for every other class, as before)
        read.append((rule, dict(answers)))
        if region_holds(answers):          # NOTE[SW6E-PM2] the view of C08's closed reading (words.not_tag closed): allowed when SOME region holds the point on EVERY axis of its own, else refused (L4)
            return tied({"verdict": ALLOW, "cite": rule, "by": "membership", "at": at, "axes": list(axes), "read": read, "detail": "not in force at %d: %s" % (at, ", ".join(skipped) or "none")}, point)
    return tied({"verdict": REFUSE, "cite": LAW_DEFAULT, "by": "membership", "at": at, "axes": list(axes), "read": read,
                 "detail": "no allowed region in force holds the point; not in force at %d: %s" % (at, ", ".join(skipped) or "none")}, point)


def verdict_line(v):
    """One stable text line for a verdict (the decision as a row would hold it: the output, the cite, the regions read)."""
    reads = "; ".join("%s[%s]" % (r, " ".join("%s=%s" % (a, "in" if ok else "out") for a, ok in ans.items())) for r, ans in v["read"]) or "none"
    return "%s cite=%s by=%s at=%d axes=%s read=%s" % (v["verdict"], v["cite"], v["by"], v["at"], ",".join(v["axes"]) or "none", reads)


if __name__ == "__main__":
    print(__doc__)
