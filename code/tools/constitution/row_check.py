#!/usr/bin/env python3
# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: build-tooling · OS-architecture vocabulary (a host-only checker that reads a copy of the candidate and asks, for every row, the seven questions of the per-row check of
# design/79 section 8, the one-thing question of each kind (L25) at every placement and every change of a scope dimension, and the breakdown question, each by a call of the foundation module, and writes no row of the record; its
# output is a report: per row and per check, pass, refused by name, or not checked with the missing rows named). NON-GOAL: no offensive capability. Validate by reading and by running its module. Full declaration: SCOPE-STATEMENT.md. · SPDX-License-Identifier: GPL-3.0-or-later · Copyright (C) Kelvin Chau · see LICENSE and LICENSING.md
"""row_check.py - THE ROW CHECKER OVER THE CANDIDATE (AWIG-DF1 with CC3A folded in, build b2; design/79 v0.35 section 8 and L25; the ledger v0.20).

    python3 -I tools/foundation/row_check.py DIR [--out OUT]       DIR holds candidate-founding.lines, candidate-names.tsv and blobs/ (a copy of the candidate: the driver's DIR, DIR/ledger or DIR/definitions)
                                                                   OUT (default DIR/row-check) gets CHECKS.tsv, REDS.tsv, NOT-CHECKED.tsv, L25-COUNTED.tsv, L25-OPEN.tsv, BREAKDOWNS.tsv, SUMMARY.txt

STANDARD LIBRARY ONLY, AND THE FOUNDATION MODULE FOR EVERY DECISION. words.py (tools/foundation/words.py) is loaded by path and run, never edited. This file reads the rows into plain tables (what a row names, where a thing was born,
which rows place it) and then asks the module the question the check asks; a decision is the module's answer and no word of the module is copied here (plan section 7 (c)):

  check 1  the ACTOR names an entity with a placement whose class row is in force         W02 dot (membership of the placed actors); a placement or class not yet written is 'not checked: no placement yet'
  check 2  the ACTION names an operation (a thing its CREATE-OP row declared)             W02 dot (membership of the declared operations)
  check 3  the OBJECT and the TARGET were created at an earlier line position             W06 line S(birth, row): a segment runs from its start to its stop, so a birth after the row is refused by the module
           (a birth row's own object is exempt, wherever it appears as object or target; v0.34)
  check 4  each DETAIL is a value inside its parameter's definition                       W10 dimension: the definition rows of the parameter build the dimension, its value() decides; a dimension not set up
                                                                                          to its kind's basic level is refused at the attachment; a parameter with no definition rows is 'not checked'. The rows field-shape and field-range are read: the shape one dot refuses
                                                                                          a value of two dots, the shape tuple is not checked (listed); a value outside a STATED range is refused by name, the range 'not stated' is a written value that refuses nothing outside the listed
                                                                                          choices (the cell reads not stated); the kind classes takes the declared choices as dots (T-K-008); a default row (its target the field word field-default) is read as a piece like any other,
                                                                                          unless it reads the act's own value on a field (the axis word actor, or another input's parameter), which is read at the act; the kind line of numbers is not checked (listed)
  check 5  the RULE CITED is a decided rule in force at the row's line position (L3)      CITE HALF: W02 dot over the rules decided before the row, W06 line for the line position; the creator's assertion cites
           and the row's point lies in its allowed region (L4)                            the sealing row's form; the bootstrap class (the founder's own births citing '_') is exempt BY NAME, not by position (mtr :9578 (5a)). A rule with no decision row is read by the ONE in-force
                                                                                          reading (region_query.in_force) at the row's line AFTER the end seal (the oath row): in force passes, in force at no line is refused by name (a statement, a draft never decided); before the seal the exemptions stand
                                                                                          (L3). REGION HALF (mtr :9544 (3)): a gate act is 'not checked'
                                                                                          with the missing rows named (no region rows, or no rule in force at its line position: CC4's order); the WORKED CASES of build (c1)
                                                                                          (CASES.tsv, C15b and C16b among them: L23 and L07) are read by membership through (c1)'s rule book over (c1)'s side file AND over
                                                                                          the region rows of the candidate (RG1's rows), and lined up in REGION-CASES.tsv; no row passes on the per-row half
  check 6  a venn2 word agrees with the ends where the ends are born                      W09 nested on the ends' extents, where both ends carry extent rows; otherwise 'not checked: the ends carry no extent'
  check 7  the three times as reported; the row's line position is the next on the line   W06 line (consecutive positions); the three pieces are well-formed marks (the form of a mark; its ORDER is asked by W18 and W21 below); a birth's id
                                                                                          is its own line position (assigned by the writer, never carried): the id a birth carries is asked of W06 (it lies on the record's line) and of W21 (no other row
                                                                                          already holds it); a birth whose id says another position is refused
  W21, W18 NOTE[SW6E-PM5B] (design/88 B6; the questions are no cell of CHECKS.tsv: a refusal is a row of REDS.tsv under the check name w21, w18 or l12, and the count of the questions is printed)
           every row is a recording (W21) of one representation (W18): r = (e, D, t, v) as the writer read it, created at its submission at or after its occurrence t, held by the writer o, never holding itself; r' = the row, created inside the
           record V at its record time, with a NEW id (the row's own position, never the id of an earlier row); two rows equal in content are two things, the ids told apart by W01 (L12). NOTE[SW6E-SC1] The order of creation and recording is the row's LINE (design/79 L9), never a time:
           the module is asked over the order occurrence, source, recording by the line; the three times are device reports, read as marks and kept as reported (design/79 section 8 item 7), never compared as an order; a record time before its occurrence passes
  W24, W12 NOTE[SW6E-PM5A] (design/88 B6 and [L4]; the questions are no cell of CHECKS.tsv: a refusal is a row of REDS.tsv under the check name w12, and the count of the questions is printed)
           WORD 24 IDENTITY: the birth of every thing, the identity (family, rank) of every thing and the identity (era, rank) of every row are the answers of tools/constitution/births.py (the view of word 24, called here, never copied); a row's id in
           the questions of word 21 is its row identity and a thing's id its identity. Its check mode (AWIG_TIE_CHECK=1) asks words.identity the same questions over windows of the copy and one difference stops the run by name (BirthsTieStop).
           WORD 12 ENTITY: every thing a row is about is built as an entity by words.entity from its rows (a tick is a row of the thing, ordered by the row's LINE alone (NOTE[SW6E-SC2], design/79 L9); the row's occurrence time is carried as a value of the entity at its tick, as reported, never compared as an order (design/79 section 8 item 7); existence 1 from its birth row, 0 at a gone row; the values
           the rows give): the module refuses two values of one dimension at one tick; the checker refuses a value given where the entity's existence does not read 1 (before the birth, or after a removal). The value and the existence that L25
           reads at a row are the entity's answers; the checker keeps no table of values or of existence by hand.
  L25      each KIND's uniqueness scope: a placement, or a change of a scope dimension,    W02 dot / W01 distinction (equal on the scope) and W08 count of the equal living things; a placement with a scope
           that would make two LIVING things equal on the scope is refused with the        dimension unvalued is refused by name; a birth equal to ONE dead thing passes as its re-creation; to TWO OR MORE
           first named; an equality reached with no act is listed OPEN, never ruled         dead things it is refused as ambiguous (v0.35); a scope row on the row kind or the representation kind is refused (L12)
  C06      every declared breakdown by cells                                                C06 mece_breakdown

ENCODINGS THE CHECKER RECOGNISES (the candidate writes none of 'the scope', 'gone', 'breakdown' or 'extent' today; a build that writes them uses these, and the report says 'none' meanwhile). Recognised by the NAME the names
table gives a thing, so a build changes a constant below, never a rule of the check: the relationship operation REL_NAMES; a placement is a REL row (member, container:EM or :NS); a SCOPE row is a REL row whose detail is the thing
named FIELD_SCOPE (object the kind, target a dimension); a VALUE row is a REL row (object the thing, target a dimension of some scope, detail the value); a GONE row is a REL row (object X, target X, detail GONE_NAME: E 0);
a BREAKDOWN row is a REL row with detail FIELD_BREAKDOWN (object the parent) whose payload blob is JSON {dimensions, parent, children}; an EXTENT is the JSON {"extent": {dimension: [lo, hi]}} in the payload blob of a birth row;
a KIND row of a definition is a REL row (parameter, kind thing, FIELD_KIND) and the kind's name is the module's kind name; a choice of an injective-values or order definition is a thing nested in the parameter (EM).

EXIT: 0 when no check refuses a row, 1 when one does (every refusal is named in REDS.tsv: the fault list, never fixed here), 2 when it cannot run, 3 on bad arguments.
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
SIDE_PATH = os.path.join(REPO, "planning", "method", "AWIG-RULES-AS-REGIONS-v0.1-2026-11-06.tsv")      # build (c1)'s side file of regions: its sha256 is taken at the run and printed

# NOTE[DF1] the names this checker recognises; a build that writes the rows changes the constant, not the check (module docstring)
REL_NAMES = ("op:CREATE-RELATIONSHIP", "CREATE-RELATIONSHIP")
OP_BIRTH_NAMES = ("CREATE-OP", "op:CREATE-OP")
SEAL_NAME = "event-store"
NEST_WORDS = ("EM", "NS")
GEOMETRY = ("UR", "AD", "IN", "NS", "EM", "NSi", "EMi", "ONE")
FIELD_KIND, FIELD_SCOPE, FIELD_BREAKDOWN, GONE_NAME = "field-kind", "field-uniqueness-scope", "field-breakdown", "gone"
FIELD_SHAPE, FIELD_RANGE, FIELD_DEFAULT = "field-shape", "field-range", "field-default"          # the definition rows of a parameter beside field-kind (word 10, T-K-001 to T-K-008) and the default row (the target of a default)
TWO_CHOICES = "two choices"          # the kind word of a made dimension of two choices (word 10); AWIG-FR1 part 1C R1 counts its choices at the collection
SHAPE_ONE_DOT, SHAPE_TUPLE, NOT_STATED = "one dot", "tuple", "not stated"          # the shapes of word 3 and the written value of an unstated range
ACT_FIELDS = ("actor", "action", "object", "target")          # the four columns of a row: a default that names one reads the act's own value on that field
# NOTE[DF1] mtr :9544 (1a): check 2 reads a row's KIND first. A decision row (design/79 section 5: a decision is the recorded value of a reading, L18 the refusal a row), a drafted rule and a row of the region store are not acts that
# need an operation. 'any-action' is the old openness grant's '*' written as an action (FORM of the old writing, the boundary map section 3): LISTED. 'append_op' and 'refrain' are LISTED with their row positions for mtr's word.
ACT_KINDS = (("decision row", ("refuse", "permit", "approve-rule", "decide", "retire")), ("drafted rule", ("draft-rule",)),
             ("region-store row", ("region", "holds", "scope", "outcome", "cite", "narrows", "made-by", "INCARNATION-LOAD")))
ACT_LISTED = (("any-action", "FORM of the old writing: the old openness grant's '*' written as an action (never a hole); listed"), ("append_op", "listed with its row position for mtr's word"),
              ("refrain", "listed with its row position for mtr's word"))
# NOTE[DF1] mtr :9578 (5b): the region rows are read BY ACT (never one block from the first region row to the end, so a reordered copy reads as well as the appended one)
_STORE_ACTS = []


def store_row_acts():
    """AWIG-SW6E PART 4 SITTING 2 (mtr :13491): the acts of the region store's rows: the six words of the store and the words of the facts that the generator lays as link rows (its tuple FACT_LINK_WORDS, read at the call and never typed here: the generator is loaded when the checker first asks, as an early import changes what the checker reads)."""
    if not _STORE_ACTS:
        from . import rules_as_regions as _rar
        _STORE_ACTS.extend(("region", "holds", "scope", "outcome", "cite", "narrows") + tuple(_rar.declared_fact_words()) + ("INCARNATION-LOAD",))
    return tuple(_STORE_ACTS)
# NOTE[RT1-S2] LIFECYCLE_ACTS is set after the one definition of the life words is loaded (below)
# NOTE[DF1] mtr :9667 (2), :9667 (3) (a): the bootstrap exemption by the actor NAME (PC_RUNTIME) is RETIRED, not re-keyed. L3: the creator's assertions of section 4 steps 1 to 5 are not acts; they cite the sealing row's written form and nothing else, so a z row
# that cites the sealing row's form passes check 5's cite half and a row that cites nothing is refused, whoever its actor is. The E1 to E6 that remain are the declared exceptions CC4 names (the order of the rows, owner_of below), each declared.
ORDER_WORDS = ("after this line",)          # a refusal whose reason is the ORDER of the rows (a name used before its birth or a rule cited before its decision) is the genesis order's: owned by CC4 (mtr :9544 (1d))
ROW_KINDS = ("row", "representation")          # L12: no scope on rows or representations
CHECKS = ("c1", "c2", "c3", "c4", "c5cite", "c5region", "c6", "c7", "l25", "c06")
CHECK_NAMES = {"c1": "1 the actor has a placement whose class is in force", "c2": "2 the action is an operation with its declaration row", "c3": "3 object and target created at an earlier line position",
               "c4": "4 each detail is a value inside its parameter's definition", "c5cite": "5 the rule cited is decided and in force (cite half)", "c5region": "5 the row's point lies in its allowed region (region half)",
               "c6": "6 a venn2 word agrees with the ends where they are born", "c7": "7 the three times as reported; the line position the next", "l25": "L25 complete equality is one thing (placements and changes of scope dimensions)",
               "c06": "C06 a declared breakdown by cells"}
PASS, REFUSE, NOTCHK, NA = "P", "R", "N", "-"
NUMBER_RE = re.compile(r"^-?[0-9]+(\.[0-9]+)?$")
TIME_RE = re.compile(r"^[0-9A-Za-z]{13}$")


if not __package__:                    # run by its path: the repository root on the path, the package named and imported
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
    __package__ = "tools.constitution"
    __import__(__package__)
from . import words as W
from tools.refound import line_form as LF
ID_RE = re.compile(LF.ID_PATTERN)
from . import births as BI          # NOTE[SW6E-PM5A] the births of the rows: the ONE module (word 24's view, tied by its check mode); the checker keeps no birth table of its own
from . import region_query as RQ          # NOTE[RT1-S2] the one definition of the life names (DECIDE_NAMES, RETIRE_NAMES) and of the reading "in force"
DECIDE_NAMES = RQ.DECIDE_NAMES          # NOTE[RT1-S2] mtr :9772: read from the one definition, not written here; there is no retirement word (archi :9775): an end is a decision row with the detail existence 0, read by RQ.life_kind
LIFECYCLE_ACTS = RQ.DECIDE_NAMES + ("decide", "retire")          # a rule's decision and retirement rows: read only for a rule that has a scope or outcome row of the region store, and only from that row on (the old record's own approve-rule rows come before)
CHOSEN_A = lambda d: 1 if d == "a" else 0
REF = W.Ref("a", "b", CHOSEN_A, measure=1, ticks=(0, 1), universe=("e",))


class Row:
    __slots__ = ("n", "actor", "action", "obj", "obj_det", "tgt", "tgt_det", "act_det", "rule", "times", "slot")

    def __init__(self, n, pieces, slot):
        self.n = n
        self.actor = pieces[0]
        self.action, self.act_det = _split(pieces[1])
        self.obj, self.obj_det = _split(pieces[2])
        self.tgt, self.tgt_det = _split(pieces[3])
        self.rule = pieces[4]
        self.times = tuple(pieces[5:8])
        self.slot = slot


DRAFT_NAME = "draft-rule"          # NOTE[RT1-S3] the word of a draft-rule row (the master record's mark of a rule that is a draft), read to its IF_DRAFT kind for the one in-force reading


def life_of(cand, r, existence):
    """NOTE[RT1-S3] the row's kind of life row, read by the one reading (region_query.life_kind): the row's action name and its three details. The legacy retirement word is gone (ruling 6, mtr :9790 (6)): an end is a decision row with the detail existence 0."""
    return RQ.life_kind(cand.name(r.action), (r.act_det, r.obj_det, r.tgt_det), existence)


def _split(piece):
    v, _, d = piece.partition(":")
    return v, (d or None)


class Candidate:
    """The rows (line positions from 1), the names (id -> name) and the blob folder of one copy of the candidate."""

    def __init__(self, rows, names, blob_dir=None):
        self.rows, self.names = rows, names
        self.raw = []
        self.blob_dirs = [blob_dir] if isinstance(blob_dir, str) else list(blob_dir or [])
        self.by_name = {}
        for i, nm in names.items():
            self.by_name.setdefault(nm, []).append(i)

    def ids_named(self, *nms):
        out = []
        for nm in nms:
            out += self.by_name.get(nm, [])
        return out

    def one(self, *nms):
        got = self.ids_named(*nms)
        return got[0] if got else None

    def name(self, i):
        return self.names.get(i, i)

    def blob(self, slot):
        if not slot or not self.blob_dirs:
            return None
        h = slot.split(":", 1)[1] if slot.startswith("sha256:") else slot
        for d in self.blob_dirs:
            p = os.path.join(d, h)
            if os.path.exists(p):
                return open(p, "rb").read()
        return None


def read_candidate(d):
    lines = open(os.path.join(d, "candidate-founding.lines"), encoding="utf-8").read().split("\n")
    if lines and lines[-1] == "":
        lines.pop()
    raw, rows = [x + "\n" for x in lines], []
    for n, ln in enumerate(lines, 1):
        head, tab, slot = ln.partition("\t")
        p = head.split(" ")
        if len(p) not in (8, 12):
            raise ValueError("line %d holds %d pieces, not 8 or 12" % (n, len(p)))
        rows.append(Row(n, p, slot if tab else None))
    names = {}
    for ln in open(os.path.join(d, "candidate-names.tsv"), encoding="utf-8").read().split("\n"):
        if ln:
            i, _, nm = ln.partition("\t")
            names[i] = nm
    cand = Candidate(rows, names, [os.path.join(d, "blobs"), os.path.join(os.path.dirname(os.path.abspath(d)), "blobs")])
    cand.raw = raw
    return cand          # the copy's own blobs, then the run folder's (a flagged copy adds blobs beside the candidate's)


def ids_in(*pieces):
    out = []
    for p in pieces:
        if p:
            out += ID_RE.findall(p)
    return out


# ---------------------------------------------------------------------------------------------------------------------------------- WORD 21 AND WORD 18, ASKED OF EVERY ROW
# NOTE[SW6E-PM5B] design/88 B6 and [L4]. The reading that "assigned by the writer, never carried" (the id half of check 7: LF.parse_id compared by hand with the line) and "created at or after its time" (never asked: the three times were only marks)
# is replaced by the two formulas. The row is the writer's recording (W21) of a representation (W18); the table of this module gives each formula its arguments and the formula's answer is the check's.
#   W18 representation(e, D, t, v, holder, extent, tc, ident):   t the OCCURRENCE time of the row, tc its SUBMISSION time (the creation of the writer's source r), holder the row's ACTOR (the writer), e the thing the row is about (its object, else its actor)
#   W21 recording(r, V, o, new_ident, extent, tc):                V the record, o the writer, new_ident the id the row CARRIES (the position its birth names; the row's own position when it births nothing), tc the RECORD time
#   r is whoever already holds the id the row carries: the row at that position when it is another row, else the writer's source. A row's own identity is a ROW identity ('row:<position>', L24: a row is never the thing it births), so a row
#   whose actor is the thing it births holds nothing of itself.
#   L12 two rows equal in content are two things: W01 distinction on the ids they carry (equal ids read the two as one: refused).
# NOTE[SW6E-SC1] The order the module is asked over is the row's LINE, the same for every row (LINE_ORDER); the sentences below on the ranks of a row's own times are the base's and no longer the reading (the pieces are marks, kept as reported).
# The module reads a time as a POSITION on the time line (it counts a time distance by laying the rule, step by step, so a position is the rank of a time among the row's times, never its nanoseconds) and an id as an equality only, so a call over
# arguments of the SAME ORDER OF THE THREE TIMES and the SAME EQUALITIES OF THE IDS gives the same answer: the calls are made once for each such pattern over canonical arguments and the answer is kept (a view of the two formulas, tied:
# AWIG_TIE_CHECK=1 asks every row of the formulas over its own ids and the ranks of its own times too, and one difference stops the run by name). The order itself is the time codec's number of each mark; the question 'created at or after' is the module's.
TIE_ENV = "AWIG_TIE_CHECK"          # the name loop.py uses for its check mode: set to 1, every question is asked of the formulas over the row's own arguments as well, and a difference stops the run
ROW_ID = "row:%s/%d"          # the identity of a row (word 24: its era and its rank among its era's rows, from the births view; L24: never the id of the thing it births)
TIE_WINDOW = 4          # NOTE[SW6E-PM5A] rows of a window of the copy that the check mode asks words.identity (a call of the formula builds every row: about a fifth of a second each, for each question)
SRC_ID = "src:%d"          # the writer's source for the row at that position (the representation r the writer was handed)
CODEC = LF.time_codec
LINE_ORDER = (1, 2, 3)          # NOTE[SW6E-SC1] the order of the three moments words 18 and 21 are asked over: the occurrence read at the row's line, the source made at it, the recording after it. It is the LINE (design/79 L9), the same for every row; no time piece is read as an order
NEW_ID_WORDS = "takes a new id"          # the module's own words for the refusal of word 21 when the copy carries the id of r


def order_of(r, n):
    """NOTE[SW6E-SC1] The order words 18 and 21 are asked over for the row at line n: the LINE (design/79 L9), the same three moments for every row. The row's three time pieces are device reports kept as reported and are no argument here."""
    return LINE_ORDER


def carried_position(cand, r, n, births):
    """The position the id the row CARRIES names: the id of the thing it births (its object, when this row is the birth row of it: the births view), else its own position. -> (position or None when the id is no id of the form, the id text).
    NOTE[SW6E-PM5A] the birth is the births module's (births.is_birth), the written alias is read by its one function (births.alias_position)."""
    text = r.obj if (r.obj != "_" and births.is_birth(n - 1)) else LF.id_text(n)
    try:
        return BI.alias_position(text), text
    except Exception:
        return None, text


def content_key(r):
    """The content of a row (L12): its values except its identity and its times."""
    return (r.actor, r.action, r.act_det, r.obj, r.obj_det, r.tgt, r.tgt_det, r.rule, r.slot)


def formulas(ticks, t, sub, rec, src, ident, holder, thing):
    """The two formulas asked over given numbers and ids. -> ('ok', '') or ('W18', message) or ('W21', message). Entities are built from the arguments with the module's own word (entity), the extents a fixed box inside the holder inside nothing else."""
    pos = tuple(range(10))
    ids = tuple(dict.fromkeys((src, ident, holder, thing, "R")))
    ref = W.Ref("a", "b", CHOSEN_A, measure=1, ticks=tuple(sorted(set(ticks))), universe=ids)
    every = lambda v: dict((x, v) for x in ref.ticks)
    try:
        e = W.entity(ref, thing, {"position": pos, "act": ("v",)}, {"E": every(1), "P": every(2), "act": every("v"), "X": every((0, 9))})
        o = W.entity(ref, holder, {"position": pos}, {"E": every(1), "P": every(2), "X": every((0, 9))})
        V = W.entity(ref, "R", {"position": pos}, {"E": every(1), "P": every(2), "X": every((1, 8))})
    except (ValueError, RuntimeError) as ex:
        return "W18", "the module refuses the things of the row: %s" % ex
    try:
        r = W.representation(ref, e, "act", t, "v", o, (2, 3), tc=sub, ident=src)
    except (ValueError, RuntimeError) as ex:
        return "W18", str(ex)
    try:
        W.recording(ref, r, V, o, ident, (2, 3), rec)
    except (ValueError, RuntimeError) as ex:
        return "W21", str(ex)
    return "ok", ""


def pattern_of(nums, ids):
    """The order of the three times and the equalities of the four ids, as the module can read them: (ranks of the times, first-appearance numbers of the ids)."""
    order = sorted(set(nums))
    seen = {}
    return tuple(order.index(x) + 1 for x in nums), tuple(seen.setdefault(i, len(seen)) for i in ids)


class Asks:
    """The questions asked of word 21, word 18 and (for equal rows) word 1, row by row; the answers kept by pattern; the count printed."""

    def __init__(self, n_rows):
        self.rows = n_rows
        self.q = {"W21": 0, "W18": 0, "W06": 0, "W01": 0, "W24": 0, "W12": 0}          # NOTE[SW6E-PM5A] W24 (identity: the births view) and W12 (entity: the Entities class) are asked too
        self.tied24 = 0         # questions the check mode asked of words.identity over windows of the copy (AWIG_TIE_CHECK=1)
        self.windows24 = 0
        self.ents = None        # the Entities of the run (word 12)
        self.calls = 0          # calls of the formulas made over canonical arguments
        self.tied = 0           # rows asked of the formulas over their own arguments (the check mode)
        self.kept = {}
        self.refused = []       # (line, check name w21 | w18 | l12, reason, whether check 7's cell already holds it)
        self.not_asked = 0
        self.marks = {}
        self.first_content = {}
        self.tie = os.environ.get(TIE_ENV) == "1"
        self.every = max(1, int(os.environ.get(TIE_ENV + "_EVERY") or 1))          # AWIG_TIE_CHECK_EVERY=k: tie every k-th row and every row the formulas refuse (default 1: every row)
        self.seen = 0

    def number(self, mark):
        got = self.marks.get(mark)
        if got is None:
            got = self.marks[mark] = CODEC.decode_ns(mark)
        return got

    def answer(self, nums, ids):
        key = pattern_of(nums, ids)
        rank, same = key
        got = self.kept.get(key)
        if got is None:
            t, sub, rec = (10 * k for k in rank)
            got = self.kept[key] = formulas((t, sub, rec), t, sub, rec, "k%d" % same[0], "k%d" % same[1], "k%d" % same[2], "k%d" % same[3])
            self.calls += 1
        self.seen += 1
        if self.tie and (self.seen % self.every == 1 % self.every or got[0] != "ok"):
            own = formulas(rank, rank[0], rank[1], rank[2], ids[0], ids[1], ids[2], ids[3])          # the row's own ids and the dense ranks of its own times (1 to 3); the kept answer was asked over spaced ranks (10, 20, 30)
            self.tied += 1
            if own[0] != got[0] or own[1] != got[1]:
                raise RuntimeError("row_check tie: the answer kept for the pattern %r is %r and the formulas over the row's own numbers and ids say %r" % (key, got, own))
        return got

    def rid(self, births, p):
        """WORD 24, the identity of the row at line position p: (era, rank) from the births view, one question."""
        self.q["W24"] += 1
        return ROW_ID % births.row_identity(p - 1)

    def tid(self, births, x):
        """WORD 24, the identity of a thing: (family, rank) from the births view, one question; a thing no row births has none and is told by its written id."""
        got = births.identity(x)
        if got is None:
            return x
        self.q["W24"] += 1
        return "%s/%d" % got

    def tie_births(self, births):
        """The check mode of the births view (design/88 [L3]): words.identity is asked the questions of a few windows of the copy (the first, the last, the one at the oath row) and one difference stops the run by name (BirthsTieStop)."""
        n = len(births.things)
        size = min(TIE_WINDOW, n)
        if not size:
            return
        want = max(1, int(os.environ.get(TIE_ENV + "_WINDOWS") or 3))
        starts = [0] if want == 1 else [round(i * (n - size) / (want - 1)) for i in range(want)]
        if births.oath is not None:
            starts.append(max(0, min(births.oath - 1, n - size)))
        for s0 in sorted(set(starts)):
            sub = slice(s0, s0 + size)
            oath = None if births.oath is None else (0 if births.oath - s0 <= 0 else (None if births.oath - s0 >= size else births.oath - s0))
            self.tied24 += BI.tie(births.things[sub], births.acts[sub], oath)
            self.windows24 += 1

    def row(self, cand, rep, r, n, births):
        """Every question of one row. Sets check 7's cell to a refusal when the id the row carries is refused (the cell the old reading wrote); every other refusal is a row of the list."""
        N = self.rows
        pos, text = carried_position(cand, r, n, births)
        id_note = None
        if pos is None:
            id_note = "the id %s of the birth of %s is no id of the form: a line position is the next on the line, assigned by the writer, never carried" % (text, cand.name(r.obj))
            pos = n
        else:
            self.q["W06"] += 1
            try:
                W.line(REF, 1, pos)
                W.line(REF, pos, N)
            except ValueError as ex:
                id_note = "the birth of %s carries the id of line %d, which is no line of this record (1 to %d): %s; a line position is the next on the line, assigned by the writer, never carried" % (cand.name(r.obj), pos, N, ex, )
                pos = n
        if id_note is not None:
            self.refused.append((n, "w21", id_note, True))
            rep.set(n, "c7", REFUSE, id_note)
        src = SRC_ID % n if pos == n else self.rid(births, pos)          # who already holds the id the row carries: the id of this row's own position is held by the writer's source (the row is not created yet); every other position's id by the row there (its identity, word 24)
        ident = self.rid(births, pos)
        if births.is_birth(n - 1):          # NOTE[SW6E-PM5A] the family word 24 tells the thing this row births is the kind of the row's act (a relationship act births a relationship, any other an item): a view that tells another is refused by name
            self.q["W24"] += 1
            fam, want = births.family(r.obj), (BI.RELATIONSHIP if cand.name(r.action) in REL_NAMES else BI.ITEM)
            if fam != want:
                self.refused.append((n, "w24", "word 24 (identity) tells the thing %s the family %r, and its birth row's act %s is the act of a family %r (the family of a thing is the kind of its birth row)" % (cand.name(r.obj), fam, cand.name(r.action), want), False))
        holder = self.tid(births, r.actor)          # NOTE[SW6E-PM5A] a thing's id is its identity (word 24) where a row births it
        thing = self.tid(births, r.obj if r.obj != "_" else r.actor)
        try:
            for m in (r.times[2], r.times[1], r.times[0]):          # NOTE[SW6E-SC1] the three pieces are read as marks and kept as reported (design/79 section 8 item 7); they are never compared as an order
                self.number(m)
        except Exception as ex:
            self.q["W18"] += 1
            self.refused.append((n, "w18", "a time piece is no time of the codec: %s" % ex, False))
            return
        verdict = self.answer(order_of(r, n), (src, ident, holder, thing))          # NOTE[SW6E-SC1] the order of creation and recording is the row's LINE (design/79 L9): the source is made at the line, the recording after it
        self.q["W18"] += 1
        if verdict[0] == "W18":
            self.refused.append((n, "w18", "word 18 (representation) refuses the row's source: %s (line %d; the times are kept as reported)" % (verdict[1], n), False))
            self.not_asked += 1
        else:
            self.q["W21"] += 1
            if verdict[0] == "W21":
                if NEW_ID_WORDS in verdict[1]:
                    why = "word 21 (recording) refuses the row: %s: the row carries the id of line %d, which another row already holds: a line position is the next on the line, assigned by the writer, never carried" % (verdict[1], pos)
                    rep.set(n, "c7", REFUSE, why)
                    self.refused.append((n, "w21", why, True))
                else:
                    why = "word 21 (recording) refuses the row: %s (line %d; the times are kept as reported)" % (verdict[1], n)
                    self.refused.append((n, "w21", why, False))
        key = content_key(r)
        first = self.first_content.get(key)
        if first is None:
            self.first_content[key] = (n, ident)
        else:
            self.q["W01"] += 1
            if W.distinction(ident, first[1]) == 0:
                self.refused.append((n, "l12", "two rows equal in content, lines %d and %d, carry one id (%s): read as one thing; equal content is not the same row (L12), word 18: two equal are two things" % (first[0], n, ident), False))

    def lines(self):
        """The count of the questions, as printed."""
        asked = self.q["W21"] + self.q["W18"]
        e = self.ents
        w24 = "ASKED (design/88 B6, PART M5A): word 24 identity %d questions (the births view, tools/constitution/births.py; rows %d); check mode (%s=1) asked words.identity %d questions over %d windows of the copy; word 12 entity %d questions over %d things (formula calls %d); rows not asked (about nothing, or about a thing no row births) %d%s" % (
            self.q["W24"], self.rows, TIE_ENV, self.tied24, self.windows24, self.q["W12"], e.things if e else 0, e.calls if e else 0, e.not_asked if e else 0,
            "; ZERO QUESTIONS ASKED OF WORD 24: RED" if self.rows and not self.q["W24"] else ("; ZERO QUESTIONS ASKED OF WORD 12: RED" if self.rows and not self.q["W12"] else ""))
        return ["ASKED (design/88 B6): word 21 recording %d questions, word 18 representation %d questions, word 6 line (the id's place on the record) %d, word 1 distinction on equal rows %d; formula calls %d for %d rows (kept by the order of the three times and the equalities of the ids); rows asked of the formulas over their own arguments (%s=1) %d; refused %d%s" % (
            self.q["W21"], self.q["W18"], self.q["W06"], self.q["W01"], self.calls, self.rows, TIE_ENV, self.tied, len(self.refused), "; ZERO QUESTIONS ASKED: RED" if self.rows and not asked else ""), w24]


def tick_order(o):
    """NOTE[SW6E-SC2] the order of a thing's ticks: the row's LINE alone (o = (occurrence time number, line, kind, values)); the occurrence time is a value, never the order."""
    return o[1]


class Entities:
    """WORD 12 (entity) ASKED OF EVERY THING THE ROWS ARE ABOUT (NOTE[SW6E-PM5A], design/88 B6). The rows about a thing (its object; the actor where the row has no object) are its observations: a TICK is a row of the thing, ordered by its LINE alone
    (NOTE[SW6E-SC2]: the line is the order, L9; the occurrence time of the row is carried as a value of the entity at its tick, in self.occ, as reported, never compared as an order); existence is reported 1 from the thing's birth row (the births view), 0 at a gone row and 1 again at a placement; a row's values are the dimension and the value of a value row
    (a REL row whose target is a dimension and whose target detail is the value, the reading L25 has) and the 'parameter-value' of the row's object detail. words.entity builds the thing: ONE value per dimension at a tick is the module's refusal; a value given where the
    entity's existence does not read 1 (before the birth row, after a removal) is refused here from the module's own E. The answer is kept by PATTERN (the existence reports and the equalities of the values, in tick order); a thing the module refuses is listed by its row
    and its reason (a stop, never a check loosened). The value and the existence L25 reads at a row are this entity's (value_at, exists_at); the checker keeps no table of them by hand."""

    DIM = re.compile("(" + LF.ID_PATTERN + ")-(.+)")

    def __init__(self, asks):
        self.asks = asks
        self.cache = {}          # pattern -> ('ok', entity) | ('refused', tick, why)
        self.occ = {}            # NOTE[SW6E-SC2] thing -> {line: the occurrence time of the row as a number, as reported}: a value of the entity at its tick, no part of the order
        self.state = {}          # thing -> (entity, {line: tick}, {dimension: dimension name}, {dimension name: [values in order of first reading]})
        self.calls = 0
        self.things = 0
        self.not_asked = 0
        asks.ents = self

    def observe(self, cand, rows, rel, nest, f_scope, gone):
        """-> {thing: [(occurrence time number as reported, line, kind, [(dimension, value)])]} in row order (the line is the order; the number is a value, NOTE[SW6E-SC2]). kind: 'g' a gone row, 'p' a placement (a member joins its kind), 'o' any other row."""
        obs = {}
        for r in rows:
            thing = r.obj if r.obj != "_" else r.actor
            if thing == "_":
                self.not_asked += 1
                continue
            is_rel = r.action in rel
            kind, vals = "o", []
            if is_rel and f_scope and r.tgt_det == f_scope:
                pass
            elif is_rel and gone and r.tgt_det == gone and r.obj == r.tgt:
                kind = "g"
            elif is_rel and r.tgt_det in nest and r.tgt != "_":
                kind = "p"
            elif is_rel and r.tgt != "_" and r.tgt_det is not None and r.obj != "_":
                vals.append((r.tgt, r.tgt_det))
            m = self.DIM.fullmatch(r.obj_det) if (r.obj != "_" and r.obj_det) else None
            if m:
                vals.append((m.group(1), m.group(2)))
            try:
                num = self.asks.number(r.times[2])
            except Exception:
                num = 0
            obs.setdefault(thing, []).append((num, r.n, kind, vals))
        return obs

    def read(self, cand, rows, rel, nest, f_scope, gone, births):
        """Ask the entity of every thing a row is about. Refusals go to the list of the asks (check name w12); the count of the questions is one for each row of a thing the births view knows."""
        asks = self.asks
        for thing, ob in self.observe(cand, rows, rel, nest, f_scope, gone).items():
            b = births.birth_row(thing)
            if b is None:
                self.not_asked += len(ob)
                continue
            ob = sorted(ob, key=tick_order)          # NOTE[SW6E-SC2] the tick is the row's LINE (design/79 L9); the occurrence time is carried below as a value
            self.occ[thing] = dict((o[1], o[0]) for o in ob)
            dims, vals_of, pattern, state = {}, {}, [], None
            for num, line, kind, vals in ob:
                if line == b + 1:
                    state = 1
                if state is not None:
                    state = 0 if kind == "g" else (1 if kind == "p" else state)
                at = {}
                for d, v in vals:
                    di = dims.setdefault(d, len(dims))
                    seen = vals_of.setdefault(d, [])
                    if v not in seen:
                        seen.append(v)
                    at.setdefault(di, set()).add(seen.index(v))
                pattern.append((state, tuple(sorted((di, tuple(sorted(vs))) for di, vs in at.items()))))
            pattern = tuple(pattern)
            self.things += 1
            asks.q["W12"] += len(ob)
            got = self.ask(pattern)
            lines = [o[1] for o in ob]
            if got[0] == "ok":
                self.state[thing] = (got[1], dict((ln, t) for t, ln in enumerate(lines)), dict((d, "d%d" % di) for d, di in dims.items()), dict(("d%d" % di, vals_of[d]) for d, di in dims.items()))
                continue
            t, why = got[1], got[2]
            asks.refused.append((lines[t], "w12", "word 12 (entity) refuses the thing %s at line %d: %s" % (cand.name(thing), lines[t], why), False))

    def ask(self, pattern):
        got = self.cache.get(pattern)
        if got is None:
            got = self.cache[pattern] = self.call(pattern)
        return got

    def call(self, pattern):
        """One call of words.entity over a thing's pattern (symbolic ids: the thing 'x', the dimensions 'd0'.., the values 'v0'..): -> ('ok', entity) or ('refused', tick, reason)."""
        self.calls += 1
        built = self.build(pattern)
        if built[0] == "ok":
            e = built[1]
            for t, (_rep, vals) in enumerate(pattern):
                if vals and e["E"](t) != 1:
                    return ("refused", t, "a value is given at a line where the thing's existence reads %s, not 1 (before its birth row or after its removal)" % (e["E"](t),))
            return built
        for t, one in enumerate(pattern):          # the module refused the whole: the first tick it refuses alone is the row to name (else the last row)
            alone = self.build(((1, one[1]),))
            if alone[0] != "ok":
                return ("refused", t, alone[2])
        return ("refused", len(pattern) - 1, built[2])

    @staticmethod
    def build(pattern):
        ticks = tuple(range(len(pattern)))
        ref = W.Ref("a", "b", CHOSEN_A, measure=1, ticks=ticks, universe=("x",))
        size = {}
        values = {"E": dict((t, rep) for t, (rep, _v) in enumerate(pattern) if rep is not None)}
        for t, (_rep, vals) in enumerate(pattern):
            for di, vs in vals:
                size[di] = max(size.get(di, 0), max(vs) + 1)
                values.setdefault("d%d" % di, {})[t] = ("v%d" % vs[0]) if len(vs) == 1 else ["v%d" % x for x in vs]
        dims = dict(("d%d" % di, tuple("v%d" % i for i in range(k))) for di, k in size.items())
        try:
            return "ok", W.entity(ref, "x", dims, values)
        except (ValueError, RuntimeError) as ex:
            return "refused", 0, str(ex)

    def value_at(self, thing, dim, line, raw):
        """The value of the dimension that the entity reads at the row's tick (the value row's own value; the written value where the module refused the thing)."""
        st = self.state.get(thing)
        if st is None:
            return raw
        e, tick, dn, vt = st
        d, t = dn.get(dim), tick.get(line)
        if d is None or t is None:
            return raw
        sym = e["by_dim"][d](t)
        return raw if sym is None else vt[d][int(sym[1:])]

    def exists_at(self, thing, line):
        """The total observed existence the entity reads at the row's tick: 1, 0, or None (a thing the module refused, or no report)."""
        st = self.state.get(thing)
        if st is None:
            return None
        e, tick, _dn, _vt = st
        t = tick.get(line)
        return None if t is None else e["E"](t)


class Report:
    def __init__(self, n):
        self.asked = None
        self.cells = [dict((c, NA) for c in CHECKS) for _ in range(n + 1)]          # index by line position
        self.why = {}                                                                    # (n, check) -> reason
        self.region = None
        self.acts = None
        self.l25_counted, self.l25_open, self.breakdowns, self.extra, self.listed, self.kinds = [], [], [], [], [], {}

    def set(self, n, check, state, why=None):
        cur = self.cells[n][check]
        order = {REFUSE: 3, NOTCHK: 2, PASS: 1, NA: 0}
        if order[state] >= order[cur]:
            self.cells[n][check] = state
            if why:
                key = (n, check)
                self.why[key] = (self.why[key] + " | " + why) if (key in self.why and state == cur and why not in self.why[key]) else (self.why.get(key, why) if (key in self.why and state == cur) else why)


def run_checks(cand, ref=REF, cases=False):
    """Every check over every row. -> Report. Pure: nothing is written; the copy is not touched. With cases=True check 5's region half also reads the worked cases of build (c1) (REGION-CASES.tsv)."""
    rows = cand.rows
    rep = Report(len(rows))
    asks = rep.asked = Asks(len(rows))          # NOTE[SW6E-PM5B] word 21 and word 18 are asked of every row (class Asks)
    rel = set(cand.ids_named(*REL_NAMES))
    opb = set(cand.ids_named(*OP_BIRTH_NAMES))
    seal = cand.one(SEAL_NAME)
    existence = cand.one(RQ.EXISTENCE_NAME)          # NOTE[RT1-S2] the existence parameter, when the record births one (the copy births none: every decision reads as a decision)
    nest = set(cand.ids_named(*NEST_WORDS))
    f_kind, f_scope, f_break = cand.one(FIELD_KIND), cand.one(FIELD_SCOPE), cand.one(FIELD_BREAKDOWN)
    f_shape, f_range, f_default = cand.one(FIELD_SHAPE), cand.one(FIELD_RANGE), cand.one(FIELD_DEFAULT)
    gone = cand.one(GONE_NAME)
    cut = cut_line(cand)          # the end seal (the oath row)
    things = [r.obj if r.obj != "_" else None for r in rows]
    births = BI.Births(things, [cand.name(r.action) for r in rows], None if cut is None else cut - 1)          # NOTE[SW6E-PM5A] word 24 (the births view): the birth, the identity and the era of everything the checks below read; no table of births by hand
    first_obj = BI.first_births(things, 1)          # thing -> the line of its birth row
    asks.births = births
    ents = Entities(asks)          # NOTE[SW6E-PM5A] word 12: every thing the rows are about, asked of words.entity; L25 reads the value and the existence at a row from it
    ents.read(cand, rows, rel, nest, f_scope, gone, births)
    seal_row = first_obj.get(seal) if seal else None
    region_idx = region_row_lines(cand)          # the lines of the region store's rows, read by act: [] when the candidate holds none
    region_first = region_idx[0] if region_idx else None          # the first of them; the first decision row of a region rule is the first line any rule is in force
    region_decide = region_inforce_first(cand, region_idx)          # NOTE[DF1] mtr :9667 (3) (b): the first line any region rule is in force, an asserted rule from its own last region row
    rule_life = rule_rows(cand, region_idx)          # each rule's rows, for the one in-force reading
    decide_line = {}
    for r in rows:
        if life_of(cand, r, existence) == RQ.IF_DECIDE and r.obj != "_":
            decide_line.setdefault(r.obj, r.n)
    # ---- the running tables, filled as the rows are read in line order (a table is read only up to the row asked about)
    placed, placed_class = {}, {}            # member -> line of its first placement; member -> its container ids
    ops_declared = set()                      # things a CREATE-OP row created
    decided = {}                              # rule -> line of its decision row
    retired = {}
    dead = set()
    defs = {}                                 # parameter -> {"kind": name, "choices": [ids], "line": n, "shape": name, "range": name}
    scope = {}                                # kind -> [dimension ids]
    scope_dims = set()
    members = {}                              # kind -> {member id: True} in order
    values = {}                               # thing -> {dimension: value}
    seen_pairs = set()
    extents = {}                              # id -> {dimension: (lo, hi)}
    actor_ids = set(i for r in rows for i in ids_in(r.actor))          # only an actor's placement is asked of the module (a short set), whatever else is placed
    placed_set, ops_list, decided_list = [], [], []                   # as lists the module's dot reads; memo: a member once found stays found (the lists only grow)
    memo_placed, memo_ops, memo_decided = set(), set(), set()
    for r in rows:
        n = r.n
        # C7 first: a time piece is a well-formed mark; the id a row carries and the order of its times are asked of word 21 and word 18 (NOTE[SW6E-PM5B]: the hand reading of the birth's id against the line is chopped, design/88 [L4])
        asks.row(cand, rep, r, n, births)
        try:
            nxt = W.line(ref, n - 1, n - 1, after=(n, n))["consecutive"]
        except ValueError as e:
            nxt = False
            rep.set(n, "c7", REFUSE, "the module refuses the line position: %s" % e)
        if not nxt:
            rep.set(n, "c7", REFUSE, "line %d is not the next on the line after %d" % (n, n - 1))
        bad_t = [t for t in r.times if not TIME_RE.match(t)]
        if bad_t:
            rep.set(n, "c7", REFUSE, "the time pieces %s are not marks of 13 characters" % bad_t)
        rep.set(n, "c7", PASS)
        # C3: object and target
        for piece, role in ((r.obj, "object"), (r.tgt, "target")):
            for i in ids_in(piece):
                born = first_obj.get(i)
                if born is None:
                    rep.set(n, "c3", REFUSE, "the %s %s has no birth row" % (role, cand.name(i)))
                    continue
                if born == n:
                    rep.set(n, "c3", PASS)
                    continue
                try:
                    W.line(ref, born, n)                              # S(birth, row): the module refuses a segment that runs from its stop to its start
                    rep.set(n, "c3", PASS)
                except ValueError:
                    rep.set(n, "c3", REFUSE, "the %s %s was created at line %d, after this line" % (role, cand.name(i), born))
        # C1: the actor
        a_ids = ids_in(r.actor)
        for a in a_ids:
            born = first_obj.get(a)
            if born is None or born > n:
                rep.set(n, "c1", REFUSE, "the actor %s is created at line %s, after this line" % (cand.name(a), born))
                continue
            if a in memo_placed or W.dot(a, tuple(placed_set)):
                memo_placed.add(a)
                classes = placed_class.get(a, [])
                live = [c for c in classes if c not in dead and first_obj.get(c, n + 1) <= n]
                if live:
                    rep.set(n, "c1", PASS)
                else:
                    rep.set(n, "c1", REFUSE, "the actor %s has a placement and no class in force (its classes %s are retired or not born)" % (cand.name(a), [cand.name(c) for c in classes]))
            else:
                rep.set(n, "c1", NOTCHK, "no placement yet: no relationship row places the actor %s (counted against CC7's list)" % cand.name(a))
        # C2: the action (the kind of the row first)
        act = ids_in(r.action)
        for a in act:
            born = first_obj.get(a)
            kind = act_kind(cand.name(a))
            if kind is not None:
                rep.kinds[(kind[0], cand.name(a))] = rep.kinds.get((kind[0], cand.name(a)), 0) + 1
            if kind is not None:
                if kind[0] in ("decision row", "drafted rule", "region-store row"):
                    rep.set(n, "c2", NA, "%s: not an act that needs an operation (%s)" % (kind[0], cand.name(a)))
                else:
                    rep.set(n, "c2", NOTCHK, "listed: %s (%s)" % (kind[1], cand.name(a)))
                    rep.listed.append((n, cand.name(a), kind[1]))
                continue
            if born is not None and born > n:
                rep.set(n, "c2", REFUSE, "the action %s is created at line %d, after this line" % (cand.name(a), born))
            elif a in memo_ops or W.dot(a, tuple(ops_list)) or (born == n and r.action in opb):
                memo_ops.add(a)
                rep.set(n, "c2", PASS)
            else:
                rep.set(n, "c2", REFUSE, "the action %s is no operation: no CREATE-OP row created it (declaration row missing)" % cand.name(a))
        # C5 cite half
        if r.rule == "_":
            rep.set(n, "c5cite", REFUSE, "the row cites no rule: a creator's assertion cites the sealing row's written form and nothing else (L3, section 4 steps 1 to 5); actor %s, act %s" % (cand.name(r.actor), cand.name(r.action)))
        else:
            for ru in ids_in(r.rule):
                if ru == seal:
                    rep.set(n, "c5cite", PASS, "the creator's assertion cites the sealing row's form")
                elif first_obj.get(ru) is None or first_obj[ru] > n:
                    rep.set(n, "c5cite", REFUSE, "the rule %s is created at line %s, after this line" % (cand.name(ru), first_obj.get(ru)))
                elif ru in retired and retired[ru] <= n:
                    rep.set(n, "c5cite", REFUSE, "the rule %s was retired at line %d" % (cand.name(ru), retired[ru]))
                elif ru in memo_decided or W.dot(ru, tuple(decided_list)):
                    memo_decided.add(ru)
                    rep.set(n, "c5cite", PASS)
                elif decide_line.get(ru, 0) > n:
                    rep.set(n, "c5cite", REFUSE, "the rule %s is decided only at line %d, after this line" % (cand.name(ru), decide_line[ru]))
                else:
                    state, why, _kind = cite_in_force(cand, ru, n, cut, rule_life)
                    rep.set(n, "c5cite", state, why)
        region_row(cand, rep, r, n, seal, seal_row, (region_decide or len(rows) + 1) if region_idx else None)
        # C4: the details
        is_default = f_default is not None and r.tgt == f_default          # a default row: the object is the operation with the detail input-value, the target the field word field-default
        for role, d in (("action", r.act_det), ("object", r.obj_det), ("target", r.tgt_det)):
            if not d:
                continue
            m = re.fullmatch("(" + LF.ID_PATTERN + ")-(.+)", d)
            for i in ids_in(d):
                if first_obj.get(i) is None or first_obj[i] > n:
                    rep.set(n, "c4", REFUSE, "the detail names %s, created at line %s, after this line" % (cand.name(i), first_obj.get(i)))
            if not m:
                rep.set(n, "c4", NOTCHK, "the detail is not written as a parameter and a value: no parameter to read a definition of")
                continue
            p, v = m.group(1), m.group(2)
            if p not in defs:
                rep.set(n, "c4", NOTCHK, "the parameter %s has no definition rows" % cand.name(p))
                continue
            own = own_field(cand, v, defs) if (is_default and role == "object") else None
            if own is not None:
                rep.set(n, "c4", NOTCHK, "the default of %s reads the act's own value on the field %s: read at the act, no dot of the range (listed)" % (cand.name(p), own))
                continue
            rep.set(n, "c4", *c4_value(cand, ref, defs[p], p, v))
        # C6: a geometry word on a relationship row, the ends' extents
        if r.action in rel and r.tgt_det and r.tgt_det in GEOMETRY_IDS(cand):
            wname = cand.name(r.tgt_det)
            ea, eb = extents.get(r.obj), extents.get(r.tgt)
            shared = sorted(set(ea or {}) & set(eb or {}))
            if not shared:
                rep.set(n, "c6", NOTCHK, "the ends carry no extent rows (position dimensions): nothing to read the word %s against" % wname)
            else:
                for dim in shared:
                    try:
                        got = W.nested(ref, tuple(ea[dim]), tuple(eb[dim]))
                    except ValueError as e:
                        rep.set(n, "c6", REFUSE, "the module refuses the ends on %s: %s" % (dim, e))
                        continue
                    if got != wname:
                        rep.set(n, "c6", REFUSE, "the word %s disagrees with the ends on %s: the module reads %s" % (wname, dim, got))
                    else:
                        rep.set(n, "c6", PASS)
        # ---- the tables take the row (after the row's own checks, so a table never holds the row it checks)
        if r.action in opb and r.obj != "_":
            ops_declared.add(r.obj)
            ops_list.append(r.obj)
        if life_of(cand, r, existence) == RQ.IF_DECIDE and r.obj != "_" and r.obj not in decided:
            decided[r.obj] = n
            decided_list.append(r.obj)
        if life_of(cand, r, existence) == RQ.IF_RETIRE and r.obj != "_":
            retired.setdefault(r.obj, n)
        is_rel = r.action in rel
        if is_rel and r.tgt_det in nest and r.tgt != "_":
            if r.obj not in placed:
                placed[r.obj] = n
                if r.obj in actor_ids:
                    placed_set.append(r.obj)
            placed_class.setdefault(r.obj, []).append(r.tgt)
        if is_rel and gone and r.tgt_det == gone and r.obj == r.tgt and ents.exists_at(r.obj, n) != 1:          # NOTE[SW6E-PM5A] removed where word 12's entity reads the thing's existence as not 1
            dead.add(r.obj)
        if is_rel and f_kind and r.tgt_det == f_kind and r.obj != "_":
            defs.setdefault(r.obj, new_definition(n)).update({"kind": cand.name(r.tgt), "choices": [], "line": n})
        if is_rel and f_shape and r.tgt_det == f_shape and r.obj != "_":
            defs.setdefault(r.obj, new_definition(n))["shape"] = cand.name(r.tgt)
        if is_rel and f_range and r.tgt_det == f_range and r.obj != "_":
            defs.setdefault(r.obj, new_definition(n))["range"] = cand.name(r.tgt)
        # choices of a definition: a thing nested in the parameter, born after the definition's kind row
        if is_rel and r.tgt_det in nest and r.tgt in defs and r.obj != r.tgt:
            defs[r.tgt]["choices"].append(r.obj)
            if defs[r.tgt].get("kind") == TWO_CHOICES and len(defs[r.tgt]["choices"]) > 2:          # AWIG-FR1 part 1C R1 (archi :10460 (2)): a definition of kind two choices holds exactly two choices, counted AT THE COLLECTION; a third is red
                rep.set(n, "c4", REFUSE, "the definition of %s is of kind %s and holds a third choice %s: two choices hold exactly two" % (cand.name(r.tgt), TWO_CHOICES, cand.name(r.obj)))
        # the extents and breakdowns come from payload blobs
        if r.slot and r.obj != "_" and births.is_birth(n - 1):          # NOTE[SW6E-PM5A] the birth row of the object, the births view
            b = cand.blob(r.slot)
            if b:
                try:
                    j = json.loads(b.decode("utf-8"))
                except Exception:
                    j = None
                if isinstance(j, dict) and isinstance(j.get("extent"), dict):
                    extents[r.obj] = dict((k, tuple(v)) for k, v in j["extent"].items())
        if is_rel and f_break and r.tgt_det == f_break:
            c06(cand, rep, r, ref)
        l25_row(cand, rep, r, ref, is_rel, nest, f_scope, gone, scope, scope_dims, members, values, dead, placed_class, first_obj, ents)
    if asks.tie:
        asks.tie_births(births)          # NOTE[SW6E-PM5A] the check mode of the births view: words.identity asked the same questions over windows of the copy
    rep.region = region_cases(cand, region_idx) if cases else None
    rep.acts = region_acts(cand, rep, region_idx, rep.region, region_decide, seal) if cases else None
    # the kinds counted
    for kind, ms in sorted(members.items(), key=lambda kv: (-len(kv[1]), kv[0])):
        rep.l25_counted.append((cand.name(kind), len(ms), "yes: %d dimensions" % len(scope[kind]) if kind in scope else "no scope row: counted, never merged"))
    return rep


def region_row_lines(cand):
    """The lines of the region store's rows, BY ACT. A row of the store acts (region, holds, scope, outcome, cite, narrows, made-by) is one; a decision or retirement row (approve-rule, decide, retire) is one when its object is a rule the store
    scopes (it has a scope or outcome row) and the row stands after that rule's first scope or outcome row (the old record's own approve-rule rows come before it and are not the store's). -> sorted list of line numbers, [] when the candidate holds no region row."""
    rows = cand.rows
    acts_ = store_row_acts()
    store = [r.n for r in rows if cand.name(r.action) in acts_]
    if not any(cand.name(rows[n - 1].action) in ("region", "holds") for n in store):
        return []
    first = {}
    for n in store:
        if cand.name(rows[n - 1].action) in ("scope", "outcome") and rows[n - 1].obj != "_":
            first.setdefault(rows[n - 1].obj, n)
    life = [r.n for r in rows if cand.name(r.action) in LIFECYCLE_ACTS and r.obj in first and r.n > first[r.obj]]
    return sorted(store + life)


def kind_link_lines(cand):
    """AWIG-SW6E PART KD-1: the lines of the link rows into a kind class (the frame's spelling class:<kind>): a thing's one kind link, a kind class's link into the mark, a kind of a kind. -> sorted list of line numbers. Read by the worked cases' scratch record only; no other check reads them."""
    return [r.n for r in cand.rows if cand.name(r.action).endswith("CREATE-RELATIONSHIP") and isinstance(r.tgt, str) and cand.name(r.tgt).startswith("class:") and cand.name(r.tgt) not in ("class:kind", "class:class")]


def kind_loop_rows(scratch, decoded, kind_lines, bic, rar):
    """AWIG-SW6E PART KD-1: the worked cases that keep the generator's own world (a `_world` or an `at`) are asked of the scratch record over the region rows; a kind set lists no member row of a thing that carries its kind link, so the scratch record must carry the KIND LINKS in the form the decider reads (a CREATE-RELATIONSHIP row with the NS detail), and the mark that lists the kind classes (class:kind, itself linked into the kind class of classes, the root). `decoded` holds the one decode of the copy (one spelling of every name); `kind_lines` the lines of the kind links. -> the scratch rows with the births and the link rows added; nothing else changes."""
    born = set(r["object"] for r in scratch if r.get("action") == bic.rs.CREATE)
    links, kinds = [], set()
    for (ln, _actor, act, _det, obj, tgt, _cite) in decoded:
        if ln in kind_lines:
            lk = bic.link_of(act, tgt)
            if lk is not None:
                links.append((obj, lk[1]))
                kinds.add(lk[1])
                if obj.startswith("class:"):
                    kinds.add(obj)
    if not links:
        return scratch
    mark, root = "class:kind", "class:class"
    links += [(k, mark) for k in sorted(kinds)] + [(mark, root)]
    names = [x for pair in links for x in pair] + [rar.CREATE_REL, rar.NS_DETAIL]
    new_births = [{"actor": bic.rs.CREATOR, "action": bic.rs.CREATE, "object": n} for n in dict.fromkeys(names) if n not in born]
    first = next((i for i, r in enumerate(scratch) if r.get("action") != bic.rs.CREATE), len(scratch))
    rows = [{"actor": bic.rs.CREATOR, "action": rar.CREATE_REL, "object": a, "target": bic.lf.Detailed(b, rar.NS_DETAIL)} for a, b in dict.fromkeys(links)]
    return scratch[:first] + new_births + scratch[first:] + rows


def region_inforce_first(cand, region_idx):
    """The first line from which any region rule is in force (mtr :9667 (3) (b)). NOTE[RT1-S3] items 2 and 3 (mtr :9790 (2), (3)): each rule's rows (a region row: scope, outcome, cite or narrows; a draft-rule row; a decision row or an end row read by life_of) are handed to
    region_query.in_force, the ONE reading, and the least in-force row of any rule is taken: a DECIDED rule from its decision row, an ASSERTED rule (no decision row, section 4 step 4, L3) from its last region row BEFORE THE CUT (a cite row after the cut moves nothing), an undecided
    draft never, a decision row before all of the rule's region rows nothing. The cut is the first row of the recording office (the oath row), None when the candidate has none. -> the least such line, or None when the candidate holds no region rule in force."""
    cut = cut_line(cand)
    by_rule = rule_rows(cand, region_idx)
    lines = [f for f in (RQ.in_force(rr, None, cut) for rr in by_rule.values()) if f is not None]
    return min(lines) if lines else None


def cut_line(cand):
    """The end seal: the line of the oath row, the first row whose object is the recording office; None when the candidate has none (a record with no cut is not one the gate is asked about)."""
    ob = cand.one("recording-office")
    return next((r.n for r in cand.rows if ob is not None and r.obj == ob), None)


def rule_rows(cand, region_idx):
    """The rows of each rule that the one in-force reading takes (region_query.in_force): {rule id: [(line, kind)]}. A region row (scope, outcome, cite or narrows with the rule as object) is IF_REGION; a decision row or an end row of a rule the store scopes, standing
    after that rule's first scope or outcome row, is read by life_of; a draft-rule row of any rule is IF_DRAFT. A rule with no region row and no draft-rule row has no entry."""
    rows = cand.rows
    existence = cand.one(RQ.EXISTENCE_NAME)
    by_rule, first_scope = {}, {}
    for n in region_idx:
        r = rows[n - 1]
        nm = cand.name(r.action)
        if nm in ("scope", "outcome", "cite", "narrows") and r.obj != "_":
            first_scope.setdefault(r.obj, n)
            by_rule.setdefault(r.obj, []).append((n, RQ.IF_REGION))
        elif nm in LIFECYCLE_ACTS and r.obj in first_scope:
            kind = life_of(cand, r, existence)
            if kind is not None:
                by_rule[r.obj].append((n, kind))
    for r in rows:
        if r.obj != "_" and cand.name(r.action) == DRAFT_NAME:
            by_rule.setdefault(r.obj, []).append((r.n, RQ.IF_DRAFT))
    return by_rule


def cite_in_force(cand, ru, n, cut, by_rule):
    """THE CITE CHECK'S LAST BRANCH (design/79 L3, section 4 step 4): the rule cited at line n was born at or before n, is not retired and has no decision row at or before n or after it. -> (state, reason, kind of refusal or None).
    AFTER THE END SEAL (n above the cut) the rule is read by the ONE in-force reading (region_query.in_force) at line n: in force passes (an asserted rule: region rows before the cut and no draft row); in force at no line is REFUSED by name (a statement: a draft-rule
    row never decided; a rule with no region row; a rule whose region rows all stand after the cut; a rule asserted but not in force at this line). BEFORE THE SEAL, or in a record with no cut, the exemptions E1 to E6 stand: not checked."""
    name = cand.name(ru)
    if cut is None or n <= cut:
        return NOTCHK, "no decision row for the rule %s in the candidate (the rule lifecycle is not rows here; before the end seal the exemptions stand)" % name, None
    rows = by_rule.get(ru, [])
    got = RQ.in_force(rows, n, cut)
    if got is not None:
        return PASS, "the rule %s is in force at this line, from line %d (asserted: no decision row)" % (name, got), None
    if any(k == RQ.IF_DRAFT for _, k in rows):
        return REFUSE, "the rule %s is in force at no line: a draft-rule row and no decision row (a statement, never decided)" % name, "statement"
    region = [p for p, k in rows if k == RQ.IF_REGION]
    if not region:
        return REFUSE, "the rule %s is in force at no line: no region row and no decision row" % name, "no region row"
    if not [p for p in region if p < cut]:
        return REFUSE, "the rule %s is in force at no line: region rows only after the cut (line %d), and no decision row; a cite row after the cut is no assertion" % (name, cut), "region rows only after the cut"
    return REFUSE, "the rule %s is in force at no line: its region rows before the cut put it in force at no line the reading finds" % name, "not in force"


def candidate_cases(cand, rar, rec_cand, hcases):
    """AWIG-SW6E BUILD 4A-3 (b) (mtr :13166 (ii), archi :13145): THE WORKED CASES ARE ASKED OF THE LOOP'S RECORD OVER THE CANDIDATE'S OWN ROWS (the record region_acts reads: loop_record), not of a record made of the region rows alone: a class told by a world lists no member row, so its
    members are the things whose recorded chain reaches the world, and only the copy's own rows hold that chain (the placement of each thing and the definition row of each class). A case asked at the END of the record with no later act's rows is the loop's decide over that record, the case's point as it stands;
    a case asked AT a rule's decision or with a world's rows laid after (the case's `at`, its `_world`) needs the generator's event positions and keeps the generator's own world over the region rows (rar.run_cases). -> (rows, red, holes) as rar.run_cases."""
    if getattr(cand, "_loop_memo", None) is None:
        cand._loop_memo = loop_record(cand)          # read once: the per-row gate acts below read the same record
    scn, lrec = cand._loop_memo
    rows, red, holes = [], [], []
    loop = scn.loop
    for c in hcases:
        if c.point.get("_world") or c.at:
            r1, red1, holes1 = rar.run_cases(rec_cand, [c])
            rows += r1
            red += red1
            holes += holes1
            continue
        v = loop.decide(dict((k, x) for k, x in c.point.items() if k != "_world"), lrec)
        want = {"ALLOWED": loop.ALLOW, "REFUSED": loop.REFUSE}.get(c.expect)
        ok = True if want is None else v["verdict"] == want
        if not ok:
            (holes if c.role == "info" else red).append(c.id)
        rows.append((c.id, c.expect, v["verdict"], v["cite"], ok))
    return rows, red, holes


def region_cases(cand, region_idx):
    """CHECK 5, REGION HALF, the worked cases (mtr :9544 (3)). Build (c1)'s hand cases (CASES.tsv with their points) are read by membership TWICE through build (c1)'s rule book: over (c1)'s side file, and over the region rows of the candidate
    (RG1's rows, decoded and written again in the store's scratch form); the two verdicts and the answer written for the case are lined up. NOTE[SW6E-PM2] (design/88 [L7], B4; board :12359) EVERY ANSWER HERE IS THE ONE DECIDER's: the generator's run_cases builds each case's world as rows (Record.loop_world: this record's rows,
    a world's rows laid at their end) and asks loop.decide; the generator holds no decide of its own. A case answered other than as written is red and the check lists it; no other code reads it again. A case the candidate's rows answer other than as written is a refusal (red); where the candidate holds no
    region rows the candidate column reads 'no region rows'. -> {'side_sha', 'rows': [(case, expect, side verdict, candidate verdict, cite, ok)], 'red': [...], 'holes': [...], 'note'}."""
    from . import born_in_candidate as bic          # NOTE[DF1] mtr :9544 (3): the region half reads build (c1)'s rules as rows (RG1's decode and scratch form) and calls (c1)'s rule book; read and called, never edited
    rar = bic.rar
    out = {"side_sha": None, "rows": [], "red": [], "holes": [], "note": None}
    import hashlib
    with open(SIDE_PATH, "rb") as fh:
        raw = fh.read()
    out["side_sha"] = hashlib.sha256(raw).hexdigest()
    pack = rar.Pack()
    hcases, _listed = rar.hand_cases(pack)
    rec_side, _rows, _lines, _side = rar.build_record(raw.decode("utf-8"))
    side_rows, side_red, side_holes = rar.run_cases(rec_side, hcases)
    out["holes"] = side_holes          # a case of a rule that stays a statement (role info) that no region refuses is a HOLE, listed for mtr's completeness read, never red
    cand_rows = None
    if region_idx:
        names = sorted(cand.names.items(), key=lambda kv: LF.parse_id(kv[0]))
        kind_lines = set(kind_link_lines(cand))
        want = set(region_idx) | kind_lines          # AWIG-SW6E PART KD-1: the region rows and the KIND LINKS (a kind set lists no member row of a thing that carries its kind link, so the worked cases that keep the generator's own world read the links); one decode of the copy, so one spelling of every name
        decoded = [t for t in bic.decode_rows(cand.raw, names, 0) if t[0] in want]
        scratch, _odd = bic.scratch_rows([t for t in decoded if t[0] not in kind_lines or t[0] in set(region_idx)])
        scratch = kind_loop_rows(scratch, decoded, kind_lines, bic, rar)
        try:
            table, lines2 = bic.rs.encode(scratch)
            rec_cand = rar.Record(lines2, table)
            out["_rec"] = rec_cand          # NOTE[BLOCK1] the record is kept for the WORKED CASES below (the generator's own cases, run by its run_cases and asked of the one decider, NOTE[SW6E-PM2]); the per-row gate acts are decided by the loop over the copy's own rows
            rec_cand.side_text = raw.decode("utf-8")          # NOTE[DF1] RG1 close :9639 (1): the side file's C46 cases call rec_cand.world(...), which stops on side_text None
            cand_rows, cand_red, cand_holes = candidate_cases(cand, rar, rec_cand, hcases)
            out["holes"] = cand_holes
        except ValueError as e:          # the rule book refuses the rows as the copy stands (a narrowing beside a wide rule still in force, a decision before its scope): a finding about the copy, never repaired here
            out["refused"] = str(e)
            out["note"] = "the region rows of the copy are refused by the rule book: %s" % e
    else:
        out["note"] = "no region rows in the candidate: the cases are read over the side file only"
    if region_idx:
        try:
            if getattr(cand, "_loop_memo", None) is None:
                cand._loop_memo = loop_record(cand)
            out["_loop"] = cand._loop_memo          # NOTE[BLOCK1] the per-row gate acts are decided by the loop over the candidate's own rows, whatever the rule book makes of the region rows
        except Exception as e:
            out["loop_refused"] = str(e)
            out["note"] = (out["note"] + "; " if out.get("note") else "") + "the loop cannot read the rows of the copy: %s" % e
    for i, sr in enumerate(side_rows):
        cr = cand_rows[i] if cand_rows else None
        case, expect, sv, cite = sr[0], sr[1], sr[2], sr[3]
        ok = (sr[4] if cr is None else cr[4])
        out["rows"].append((case, expect, sv, cr[2] if cr else ("refused by the rule book" if out.get("refused") else "no region rows"), (cr[3] if cr else cite), ("not read" if out.get("refused") else ("yes" if ok else "NO"))))
        if not ok and case not in out["holes"]:
            out["red"].append(case)
    return out


def loop_record(cand):
    """-> (scenarios module, loop.Record) the loop's Record over the candidate's own lines (the payload after the tab left off, the axis written as an id): the record the loop reads when it decides over a copy (tools/gate_loop/scenarios.py Copy). NOTE[BLOCK1]."""
    from . import scenarios as scn          # NOTE[BLOCK1] segment 3B (mtr :9818): the loop (tools/gate_loop) is THE decider; this checker builds the loop's Record over the candidate's own rows (scenarios.copy_table) and calls loop.decide, run and not edited
    lines = [ln.rstrip("\n").partition("\t")[0] + "\n" for ln in cand.raw]
    table = scn.copy_table(list(cand.names.items()), lines)
    return scn, scn.loop.Record(lines, table, axis_ids=True)


def act_names(scn, lrec, n):
    """-> (actor, operation, object, target) of the row at line n as the loop's names table spells them (a name with a detail is the name); the target is the object when the row has no third thing."""
    row = scn.loop.line_form.decode_line(lrec.lines[n - 1], lrec.table)[0]
    plain = lambda v: v.value if isinstance(v, scn.loop.line_form.Detailed) else v
    actor, opn, obj, tgt = plain(row.get("actor")), plain(row.get("action")), plain(row.get("object")), plain(row.get("target"))
    return actor, opn, obj, tgt or obj


def region_acts(cand, rep, region_idx, reg, first_inforce, seal):
    """CHECK 5, REGION HALF, every gate act from the first line a region rule is in force (mtr :9667 (3) (b), :9630 (3)): the act's point (actor, operation, object, target; the target is the object when there is no third thing; the situation
    axes of the operation read inside, as for the worked cases: a recorded act passed its checks) is asked of THE LOOP'S decide (tools/gate_loop/loop.py; NOTE[BLOCK1], mtr :9818: the one decider; the generator's rule book is no longer called per row) over the
    candidate's own rows, at the act's own line position. ALLOW citing the rule: passing. REFUSE: refused, each LISTED for mtr's word and never re-attributed. A row the loop cannot read stays not checked with its reason.
    Overrides the placeholder cells; -> the counts."""
    out = {"passed": 0, "refused": 0, "unread": 0, "owner": {}, "cut": None, "kinds": {}}
    if not reg or "_loop" not in reg:
        return out
    scn, lrec = reg["_loop"]
    ob = cand.one("recording-office")
    cut = None
    for r in cand.rows:
        if ob is not None and r.obj == ob:
            cut = r.n
            break
    out["cut"] = cut
    if first_inforce is None:
        return out
    loop = scn.loop
    actors = {}
    for r in cand.rows:
        n = r.n
        drafted = cand.name(r.action) == loop.DRAFT          # R3 (AWIG-FR1 part 1C; archi :10334 (1), :10474 T6): a rule's draft row is the FIRST ROW of the rule's write and is asked ONCE for the whole write (loop.Record.rule_write); the rule's other rows are not gate acts here
        if n < first_inforce or r.rule == "_" or (seal is not None and seal in ids_in(r.rule)) or (act_kind(cand.name(r.action)) is not None and not drafted):
            continue
        if drafted:
            told = lrec.act_of_write(n, tuple(x for _k, ws in ACT_KINDS for x in ws), tuple(x for x, _why in ACT_LISTED))
            if told is None or told["form"] != loop.FORM_RULE or told["write"] != n or told["operation"] is None:
                continue          # no write told at this row (a rule with no draft write, or no operation spelled in the record): the row stays as it was
            actor, opn, obj, tgt = told["actor"], told["operation"], told["object"], told["target"]
        else:
            actor, opn, obj, tgt = act_names(scn, lrec, n)
            own = lrec.act_of_write(n, tuple(x for _k, ws in ACT_KINDS for x in ws), tuple(x for x, _why in ACT_LISTED))
            if own is not None and own["form"] == loop.FORM_LINK and own["operation"] is not None and own["write"] != n:          # AWIG-SW6E BUILD 4A-3 (b) (mtr's text 3fb7f9db, item (4)): a link row of a BIRTH WRITE is asked as the write's own act (the told operation over the told object), as write_acts classify asks it, and never as its own CREATE-RELATIONSHIP: the kind link of a thing names a kind class, which lies in no place
                actor, opn, obj, tgt = own["actor"], own["operation"], own["object"], own["target"]
        actors[n] = actor
        try:
            act = {"actor": actor, "operation": opn, "object": obj, "target": tgt, "at": n}
            if lrec.term_set("operation", opn, n) is not None:          # the operation's set read at the row's own line (the ruling of 13 Nov on membership, M2)
                act.update(scn.situation_axes(lrec, opn, n))          # the situation axes of the operation read inside: the class the first rule in force names on each
            told = lrec.act_of_write(n, tuple(x for _k, ws in ACT_KINDS for x in ws), tuple(x for x, _why in ACT_LISTED))          # FR1 part 1E (archi :10570): the ONE telling gives the write (a creating row, a repeat creating row, the owner's creating write of a thing born before the cut) and its rows; the told form is passed to the decider (ONE argument)
            w = {"rows": told["rows"]} if told is not None and told["rows"] is not None else None
            v = loop.decide(act, lrec, w["rows"] if w is not None else None, told["form"] if told is not None and lrec.lists_a_member_at(n) else None)
        except Exception as e:          # a row the loop cannot read: not checked, with the reason, never a pass
            rep.cells[n]["c5region"] = NOTCHK
            rep.why[(n, "c5region")] = "the loop cannot read the act: %s" % e
            out["unread"] += 1
            continue
        if v["verdict"] == loop.ALLOW:
            rep.cells[n]["c5region"] = PASS
            rep.why[(n, "c5region")] = "ALLOW citing %s" % v["cite"]
            out["passed"] += 1
            state = "passed"
        else:
            axis = v["axes"][0] if v["by"] == "form" and v["axes"] else ""
            rep.cells[n]["c5region"] = REFUSE
            rep.why[(n, "c5region")] = "the act is refused by the regions: %s by %s%s (actor %s, operation %s, object %s, target %s)" % (v["cite"], v["by"], (" on the axis " + axis) if axis else "", actor, opn, obj, tgt)
            out["refused"] += 1
            state = "refused"
            k = (v["by"], v["cite"], axis)
            out["kinds"][k] = out["kinds"].get(k, 0) + 1
        if cut is not None and n > cut and actor == "owner":
            out["owner"][state] = out["owner"].get(state, 0) + 1
    if cut is not None:
        owner_rows = [r.n for r in cand.rows if r.n > cut and act_names(scn, lrec, r.n)[0] == "owner"]
        out["owner"]["not checked"] = sum(1 for n in owner_rows if rep.cells[n]["c5region"] == NOTCHK)
        out["owner"]["not applicable"] = sum(1 for n in owner_rows if rep.cells[n]["c5region"] == NA)
    return out


def region_row(cand, rep, r, n, seal, seal_row, region_decide):
    """CHECK 5, REGION HALF, per row (mtr :9544 (3)). A creator's assertion (it cites the sealing row's form), a bootstrap row and a row of the region store or of a rule's lifecycle are not gate acts: not applicable. A row that is a gate act is not checked,
    and the reason names the missing rows: no region rows in the candidate, or no rule in force at its line position (the rules' decision rows come after the acts: the genesis order, CC4's). The worked cases (REGION-CASES.tsv) are the lines that read the regions."""
    if r.rule == "_" or (seal is not None and seal in ids_in(r.rule)):
        rep.set(n, "c5region", NA, "a creator's assertion (it cites the sealing row's form, or nothing: refused by the cite half): a z row, not under a region (L3)")
        return
    if act_kind(cand.name(r.action)) is not None and act_kind(cand.name(r.action))[0] in ("decision row", "drafted rule", "region-store row"):
        rep.set(n, "c5region", NA, "a row of the region store or of a rule's lifecycle, not a gate act")
        return
    if region_decide is None:
        rep.set(n, "c5region", NOTCHK, "no region rows in the candidate (the allowed regions are build (c1)'s side file; RG1 writes them as rows into a copy)")
    elif n < region_decide:
        rep.set(n, "c5region", NOTCHK, "no rule is in force at this line position: the first decision row of a region rule is at line %d, after it (the genesis order, CC4's)" % region_decide)
    else:
        rep.set(n, "c5region", NOTCHK, "the row carries no situation values: the situation axes are read from the operation's check rows, not rows here")


def act_kind(name):
    """-> (kind, why) for an action word the checker reads by kind, else None."""
    for kind, words in ACT_KINDS:
        if name in words:
            return (kind, kind)
    for w, why in ACT_LISTED:
        if name == w:
            return ("listed", why)
    if name in store_row_acts():          # AWIG-SW6E PART 4 SITTING 2: a word of the facts that the generator lays as link rows is a region-store row, as made-by is (the generator's tuple, read at the call)
        return ("region-store row", "region-store row")
    return None


def GEOMETRY_IDS(cand):
    cache = getattr(cand, "_geom", None)
    if cache is None:
        cache = set()
        for w in GEOMETRY:
            cache.update(cand.by_name.get(w, []))
        cand._geom = cache
    return cache


def new_definition(n):
    """The definition of one parameter as its rows arrive: the kind, the shape and the range by name, the choices nested in it."""
    return {"kind": None, "choices": [], "line": n, "shape": None, "range": None}


def value_dots(v):
    """How many dots a value text holds (word 3): ids joined by hyphens, one dot each; a mark, a number or any other text is one dot."""
    parts = v.split("-")
    return len(parts) if all(ID_RE.fullmatch(x) for x in parts) else 1


def own_field(cand, v, defs):
    """A default that reads the act's own value on a field (the architect's ruling on the defaults, part 2 sentence 2): its value is a column of the row (the born axis word actor) or another input's parameter (a thing with definition rows). -> its name, else None."""
    if not ID_RE.fullmatch(v):
        return None
    name = cand.name(v)
    return name if (name in ACT_FIELDS or v in defs) else None


def c4_value(cand, ref, d, p, v):
    """One value against one parameter's definition rows: -> (state, reason). The shape is read first (one dot: a value of two dots is refused; tuple: not checked). The dimension is then built by the module from the kind and the choices, and the module's
    value() decides. The range 'not stated' is a written value that refuses nothing: a value that is none of the listed choices is not refused (not checked, no red); a STATED range, or no range row, refuses a value that is no declared dot, by name.
    The kind classes takes the declared choices as dots, each one dot, in the order laid, at the measure one step (T-K-008)."""
    name = cand.name(p)
    shown = "-".join(cand.name(x) for x in v.split("-")) if (value_dots(v) > 1 or ID_RE.fullmatch(v)) else v
    kind, shape, rng, choices = d.get("kind"), d.get("shape"), d.get("range"), d["choices"]
    if shape == SHAPE_ONE_DOT:
        if value_dots(v) != 1:
            return REFUSE, "%s: the shape is one dot and the value %s holds %d dots" % (name, shown, value_dots(v))
    elif shape == SHAPE_TUPLE:
        return NOTCHK, "the shape of %s is tuple: the slots of a tuple are rows of a host, not read here (listed)" % name
    elif shape is not None:
        return NOTCHK, "the shape %r of %s is no shape this check reads (listed)" % (shape, name)
    if kind is None:
        return NOTCHK, "the parameter %s has definition rows but no kind row" % name
    if kind not in W.KINDS:
        return NOTCHK, "the kind %r is no kind of word 10's list" % kind
    if kind == "line of numbers":
        return NOTCHK, "the kind %r: no build writes its setup rows yet (origin, measure, range, classes); nothing to build the dimension from" % kind
    if rng == NOT_STATED and kind != "two choices" and v not in choices:
        return NOTCHK, "%s: the range is not stated, so the value %s is refused by nothing (listed, no red)" % (name, shown)
    dots = tuple(dict.fromkeys(choices))
    if kind == "two choices":
        setup = None
    elif kind == "injective values":
        setup = {"line": dots} if dots else None
    elif kind == "order":
        setup = {"sequence": dots} if dots else None
    else:
        setup = {"range": (1, len(dots)), "measure": 1, "classes": dict((c, i) for i, c in enumerate(dots, 1))} if dots else None
    cache = getattr(cand, "_dims", None)
    if cache is None:
        cache = cand._dims = {}
    D = cache.get((name, kind, dots))
    if D is None:
        try:
            D = cache[(name, kind, dots)] = W.dimension(ref, name, kind, setup)
        except ValueError as e:
            return REFUSE, "%s: %s" % (name, e)
    stated = rng is not None and rng != NOT_STATED
    try:
        if kind == "classes":
            D["value"](dots.index(v) + 1 if v in dots else len(dots) + 1)
        else:
            D["value"](int(v) if (kind == "two choices" and NUMBER_RE.match(v)) else v)
    except ValueError as e:
        if D["attached"] and kind == "classes":
            return REFUSE, "%s: the value %s is outside the range of the declared dots%s, refused by name (%s)" % (name, shown, (", the stated range %s" % rng) if stated else "", e)
        if D["attached"] and stated:
            return REFUSE, "%s: the value %s lies outside the stated range %s (%s)" % (name, shown, rng, e)
        return REFUSE, "%s: %s" % (name, e)
    return PASS, None


def l25_row(cand, rep, r, ref, is_rel, nest, f_scope, gone, scope, scope_dims, members, values, dead, placed_class, first_obj, ents):
    """L25 at this row: a scope row, a placement, a change of a scope dimension, a gone row."""
    n = r.n
    if not is_rel:
        return
    if f_scope and r.tgt_det == f_scope:                                            # a scope row: object the kind, target a dimension
        kind = r.obj
        if cand.name(kind) in ROW_KINDS:
            rep.set(n, "l25", REFUSE, "a scope row on the kind %s: no scope on rows or representations (L12)" % cand.name(kind))
            return
        scope.setdefault(kind, []).append(r.tgt)
        scope_dims.add(r.tgt)
        # an equality that arises with no act: the scope arrives after the members, listed OPEN and never ruled
        keys = {}
        for m in members.get(kind, []):
            if m not in dead:
                keys.setdefault(tuple(values.get(m, {}).get(d) for d in scope[kind]), []).append(m)
        for k, ms in keys.items():
            if len(ms) >= 2 and all(x is not None for x in k):
                rep.l25_open.append((n, cand.name(kind), ",".join(cand.name(x) for x in ms), "equal on the scope with no act (the scope row arrived after them)"))
        rep.set(n, "l25", PASS, "scope row on %s" % cand.name(kind))
        return
    if gone and r.tgt_det == gone and r.obj == r.tgt:
        rep.set(n, "l25", PASS, "gone row")
        return
    if r.tgt_det in nest and r.tgt != "_":                                         # a placement: the member joins the container (the kind)
        kind, x = r.tgt, r.obj
        already = x in members.get(kind, {})
        was_dead = x in dead
        if not already:
            members.setdefault(kind, {})[x] = True
        if ents.exists_at(x, n) != 0:          # NOTE[SW6E-PM5A] a placement re-creates a removed thing: word 12's entity reads its existence as 1 there
            dead.discard(x)
        if kind not in scope:
            return
        key = tuple(values.get(x, {}).get(d) for d in scope[kind])
        if any(k is None for k in key):
            miss = [cand.name(d) for d, k in zip(scope[kind], key) if k is None]
            rep.set(n, "l25", REFUSE, "the scope dimension %s of %s has no value: unknown is not equal, a birth refused by name" % (", ".join(miss), cand.name(x)))
            return
        eq_live, eq_dead = [], []
        for y in members.get(kind, []):
            if y == x:
                continue
            ky = tuple(values.get(y, {}).get(d) for d in scope[kind])
            if any(k is None for k in ky) or not all(W.distinction(a, b) == 0 for a, b in zip(key, ky)):
                continue
            (eq_dead if y in dead else eq_live).append(y)
        counted = W.distance(ref, eq_live, op="count")
        if counted >= 1:
            rep.set(n, "l25", REFUSE, "%s is equal on the scope of %s to the living %s (the first named)" % (cand.name(x), cand.name(kind), cand.name(eq_live[0])))
            return
        ndead = W.distance(ref, eq_dead, op="count")
        if ndead >= 2 and not (was_dead and already):
            rep.set(n, "l25", REFUSE, "%s is equal on the scope of %s to %d dead things (%s): ambiguous, the actor re-creates by naming the dead thing's id" % (cand.name(x), cand.name(kind), ndead, ", ".join(cand.name(y) for y in eq_dead)))
            return
        if ndead == 1 and not already:
            rep.set(n, "l25", PASS, "equal to the one dead thing %s: read as its re-creation (E 0 to 1, one id)" % cand.name(eq_dead[0]))
            return
        rep.set(n, "l25", PASS)
        return
    if r.tgt != "_" and r.tgt_det is not None and r.obj != "_":                    # a value row: the thing's value on a dimension, recorded whatever the dimension (a scope may arrive after the values)
        x, dim, v = r.obj, r.tgt, r.tgt_det
        v = ents.value_at(x, dim, n, v)          # NOTE[SW6E-PM5A] the value the entity reads at this row, not a value kept by hand
        values.setdefault(x, {})[dim] = v
        if dim not in scope_dims:
            return
        judged = False
        for kind in [k for k, ms in members.items() if x in ms and k in scope and dim in scope[k]]:
            key = tuple(values.get(x, {}).get(d) for d in scope[kind])
            if any(k is None for k in key) or x in dead:
                continue
            for y in members[kind]:
                if y == x or y in dead:
                    continue
                ky = tuple(values.get(y, {}).get(d) for d in scope[kind])
                if any(k is None for k in ky):
                    continue
                if all(W.distinction(a, b) == 0 for a, b in zip(key, ky)):
                    rep.set(n, "l25", REFUSE, "this act makes %s and the living %s equal on the scope of %s (the first named: %s)" % (cand.name(x), cand.name(y), cand.name(kind), cand.name(y)))
                    judged = True
                    break
        if not judged and any(x in ms and k in scope and dim in scope[k] for k, ms in members.items() for k in [k]):
            rep.set(n, "l25", PASS)


def c06(cand, rep, r, ref):
    b = cand.blob(r.slot)
    try:
        j = json.loads(b.decode("utf-8"))
        dims, parent, children = j["dimensions"], j["parent"], j["children"]
    except Exception as e:
        rep.set(r.n, "c06", REFUSE, "the breakdown of %s carries no readable blob (dimensions, parent, children): %s" % (cand.name(r.obj), e))
        rep.breakdowns.append((r.n, cand.name(r.obj), "REFUSED", "no readable blob"))
        return
    bref = W.Ref("a", "b", CHOSEN_A, measure=1, ticks=(0,), universe=("anchor",))
    anchor = W.entity(bref, "anchor", {}, {"E": {0: 1}})
    try:
        W.mece_breakdown(bref, anchor, dict((k, tuple(v)) for k, v in parent.items()), [dict((k, tuple(v)) for k, v in c.items()) for c in children], dims, 0)
    except (ValueError, RuntimeError) as e:
        rep.set(r.n, "c06", REFUSE, str(e))
        rep.breakdowns.append((r.n, cand.name(r.obj), "REFUSED", str(e)))
        return
    rep.set(r.n, "c06", PASS)
    rep.breakdowns.append((r.n, cand.name(r.obj), "PASS", "%d children, dimensions %s" % (len(children), sorted(dims))))


# ------------------------------------------------------------------------------------------------------------------------------------- the files
def tsv(head, rows):
    return "\t".join(head) + "\n" + "".join("\t".join(str(c) for c in r) + "\n" for r in rows)


def case_owner(row):
    """Who owns a worked case answered other than written: when the side file answers as written and the candidate's region rows do not, the rows are RG1's (born_in_candidate.py), inferred; else nobody yet."""
    want = {"ALLOWED": "ALLOW", "REFUSED": "REFUSE"}.get(row[1])
    if want is not None and row[2] == want and row[3] != want:
        return "RG1 (born_in_candidate.py), inferred: the side file answers as written, the candidate's region rows do not"
    return "UNOWNED"


def owner_of(why):
    """Who owns a refusal: the genesis order's (CC4) when the reason is the order of the rows; else nobody yet."""
    if any(w in why for w in ORDER_WORDS):
        return "CC4 (the genesis order)"
    if why.startswith("the row cites no rule: a creator's assertion cites"):
        return "OR1 (the cite map, mtr :9667 (2))"
    if " is in force at no line: " in why:
        return "RH2 (the re-cite of the rows that cite a statement, mtr :9941)"
    if why.startswith("the act is refused by the regions"):
        return "LISTED for mtr's word (:9630 (3)), never re-attributed"
    return "UNOWNED"


def write_report(cand, rep, out):
    os.makedirs(out, exist_ok=True)
    rows = cand.rows
    lines = []
    for r in rows:
        c = rep.cells[r.n]
        lines.append((r.n, cand.name(r.actor), cand.name(r.action), cand.name(r.obj)) + tuple(c[k] for k in CHECKS))
    open(os.path.join(out, "CHECKS.tsv"), "w", encoding="utf-8").write(tsv(("line", "actor", "action", "object") + CHECKS, lines))
    reds, nots = [], {}
    for (n, check), why in sorted(rep.why.items()):
        st = rep.cells[n][check]
        if st == REFUSE:
            reds.append((n, check, cand.name(rows[n - 1].obj), why))
        elif st == NOTCHK:
            nots.setdefault((check, why.split(" (")[0].split(":")[0][:60] if check == "c5region" else re.sub(LF.ID_PATTERN, "ID", why)[:140]), []).append(n)
    reds = [(n, c, o, w, owner_of(w)) for (n, c, o, w) in reds]
    if rep.region is not None and rep.region.get("refused"):
        reds.append(("region rows", "c5region", "the region store", "the region rows of the copy are refused by the rule book, so the worked cases cannot be read over them: %s" % rep.region["refused"], "CC4 (the genesis order), inferred: the same rows read on the appended copy"))
    if rep.region is not None:
        by_case = dict((r[0], r) for r in rep.region["rows"])
        reds += [("case " + c, "c5region", c, "the worked case %s is answered other than the answer written for it (written %s; side file %s; candidate rows %s citing %s)" % (c, by_case[c][1], by_case[c][2], by_case[c][3], by_case[c][4]), case_owner(by_case[c])) for c in rep.region["red"]]
    if rep.asked is not None:          # NOTE[SW6E-PM5B] the refusals of word 21 and word 18 that check 7's cell does not hold are rows of their own; the count of the questions is printed (main) and zero is red
        reds += [(n, chk, cand.name(rows[n - 1].obj), why, owner_of(why)) for (n, chk, why, in_cell) in rep.asked.refused if not in_cell]
        if len(rows) and not (rep.asked.q["W21"] + rep.asked.q["W18"]):
            reds.append(("questions", "w21", "the checker", "no question of word 21 or word 18 was asked of any row of the copy: a check that asked nothing is red (design/88 I3)", "UNOWNED"))
    if rep.asked is not None and len(rows):          # NOTE[SW6E-PM5A] word 24 and word 12 are asked too; a check that asked nothing of either is red (design/88 I3)
        for w, chk, who in (("W24", "w24", "identity"), ("W12", "w12", "entity")):
            if not rep.asked.q[w]:
                reds.append(("questions", chk, "the checker", "no question of word %s (%s) was asked of any row of the copy: a check that asked nothing is red (design/88 I3)" % (w[1:], who), "UNOWNED"))
    open(os.path.join(out, "REDS.tsv"), "w", encoding="utf-8").write(tsv(("line", "check", "object", "refusal_by_name", "owner"), reds))
    open(os.path.join(out, "LISTED.tsv"), "w", encoding="utf-8").write(tsv(("line", "act_word", "why_listed"), rep.listed))
    open(os.path.join(out, "ACT-KINDS.tsv"), "w", encoding="utf-8").write(tsv(("kind", "act_word", "rows"), [(k[0], k[1], v) for k, v in sorted(rep.kinds.items())]))
    open(os.path.join(out, "NOT-CHECKED.tsv"), "w", encoding="utf-8").write(tsv(("check", "missing_rows_or_reason", "rows", "first_lines"), [(k[0], k[1], len(v), ",".join(str(x) for x in v[:5])) for k, v in sorted(nots.items())]))
    if rep.acts is not None:
        open(os.path.join(out, "REGION-ACTS.tsv"), "w", encoding="utf-8").write(tsv(("verdict_by", "cite", "axis", "acts"), [(k[0], k[1], k[2], v) for k, v in sorted(rep.acts["kinds"].items(), key=lambda kv: -kv[1])]))
    if rep.region is not None:
        open(os.path.join(out, "REGION-CASES.tsv"), "w", encoding="utf-8").write(tsv(("case", "answer_written", "side_file_verdict", "candidate_rows_verdict", "cite", "agrees"), rep.region["rows"]))
    open(os.path.join(out, "L25-COUNTED.tsv"), "w", encoding="utf-8").write(tsv(("kind_container", "members", "scope"), rep.l25_counted))
    open(os.path.join(out, "L25-OPEN.tsv"), "w", encoding="utf-8").write(tsv(("line", "kind", "things", "why"), rep.l25_open))
    open(os.path.join(out, "BREAKDOWNS.tsv"), "w", encoding="utf-8").write(tsv(("line", "parent", "verdict", "detail"), rep.breakdowns))
    tally = dict((k, {PASS: 0, REFUSE: 0, NOTCHK: 0, NA: 0}) for k in CHECKS)
    for r in rows:
        for k in CHECKS:
            tally[k][rep.cells[r.n][k]] += 1
    s = ["ROW CHECK of %d rows (words.py loaded by path; nothing written to the candidate)" % len(rows)]
    for k in CHECKS:
        t = tally[k]
        s.append("%-9s %-72s pass %6d  refused %5d  not checked %6d  not applicable %6d" % (k, CHECK_NAMES[k], t[PASS], t[REFUSE], t[NOTCHK], t[NA]))
    if rep.region is not None:
        rg = rep.region
        s.append("CHECK 5, REGION HALF, the worked cases of build (c1) (side file sha256 %s): %d cases, %d red%s%s; HOLES listed for mtr's completeness read (a refusal of the old that no region carries): %s" % (
            rg["side_sha"][:16], len(rg["rows"]), len(rg["red"]), (" -> " + ", ".join(rg["red"][:8])) if rg["red"] else "", ("; " + rg["note"]) if rg["note"] else "", ", ".join(rg["holes"]) or "none"))
        for row in rg["rows"]:
            if row[0] in ("C15b", "C16b"):
                s.append("   %s (%s): answer written %s, side file %s, candidate rows %s, cite %s, agrees %s" % (row[0], "L23 AMEND-PACK of dual-audit-actions" if row[0] == "C15b" else "L07 HANDOVER to a non-human successor", row[1], row[2], row[3], row[4], row[5]))
    if rep.acts is not None:
        a = rep.acts
        s.append("CHECK 5, REGION HALF, THE GATE ACTS from the first line a region rule is in force: %d passing (ALLOW citing a rule), %d refused (each LISTED for mtr's word, REDS.tsv and REGION-ACTS.tsv by kind), %d the book cannot read" % (a["passed"], a["refused"], a["unread"]))
        if a["cut"] is not None:
            o = a["owner"]
            s.append("   the OWNER'S acts after the cut (line %d): passing %d, refused %d, not checked %d, not applicable %d" % (a["cut"], o.get("passed", 0), o.get("refused", 0), o.get("not checked", 0), o.get("not applicable", 0)))
    s.append("L25: %d containers counted, %d with a scope row, %d equalities listed OPEN; breakdowns declared: %d" % (len(rep.l25_counted), sum(1 for x in rep.l25_counted if x[2].startswith("yes")), len(rep.l25_open), len(rep.breakdowns)))
    s.append("refusals in REDS.tsv: %d (owned by CC4, the genesis order: %d; UNOWNED: %d); rows listed for mtr's word (LISTED.tsv): %d" % (len(reds), sum(1 for x in reds if x[4].startswith("CC4")), sum(1 for x in reds if x[4] == "UNOWNED"), len(rep.listed)))
    open(os.path.join(out, "SUMMARY.txt"), "w", encoding="utf-8").write("\n".join(s) + "\n")
    return reds, "\n".join(s)


def main(argv):
    if not argv or argv[0].startswith("-"):
        print(__doc__)
        return 3
    d = argv[0]
    out = os.path.join(d, "row-check")
    if "--out" in argv:
        out = argv[argv.index("--out") + 1]
    try:
        cand = read_candidate(d)
        rep = run_checks(cand, cases="--no-cases" not in argv)
    except (OSError, ValueError) as e:
        print("row_check: cannot run: %s" % e)
        return 2
    reds, summary = write_report(cand, rep, out)
    print(summary)
    for ln in rep.asked.lines():          # NOTE[SW6E-PM5B] the count of the questions of word 21 and word 18 (to the output only, so no file of the report changes when the copy passes)
        print(ln)
    return 1 if reds else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
