#!/usr/bin/env python3
# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: build-tooling · OS-architecture vocabulary (a standard-library writer that reads a driver run's candidate (its row lines and names table) and the side file of the rules as
# allowed regions, writes a COPY of the candidate with the rules' birth rows and region rows added after the last row, reads the copy's added rows back through the region store and the rule book, and compares them with the side file; it opens no
# file of the record, edits no driver, no side file and no table, builds no chain and signs nothing). NON-GOAL: no offensive capability.
# Validate by reading and by running its module. Full declaration: SCOPE-STATEMENT.md. · SPDX-License-Identifier: GPL-3.0-or-later · Copyright (C) Kelvin Chau · see LICENSE and LICENSING.md
"""born_in_candidate.py - THE RULES' REGION ROWS BORN IN THE CANDIDATE (AWIG-RG1, build c1's second tool; design/79 v0.35 sections 4 and 5; the plan list v3 Addendum 4 item 1).

    python3 -I tools/regions/born_in_candidate.py DIR --out OUT [--side PATH] [--pack PATH] [--plants]

DIR holds a driver run's candidate: candidate-founding.lines, candidate-names.tsv and blobs/ (the driver's DIR, DIR/ledger or DIR/definitions). OUT gets a COPY of it with this tool's rows added after the last row (candidate-founding.lines,
candidate-names.tsv, blobs/), and RG1-ROWS.lines and RG1-NAMES.tsv (the added rows and names alone), BIRTH-KEY.tsv, RESOLVE.tsv, COUNT.txt, CHECKS.txt, READ-BACK.txt and INPUTS.txt. The input is never touched.

THE ROWS (every piece an id, a number, a time or a hash reference; the written form of tools/refound/line_form.py; the side file's rows in the side file's own order):
  part 1  a BIRTH row for every name the side file uses that the candidate does not hold: the acts (region holds scope outcome cite narrows decide retire), the relations, the axes, the classes, the things, the laws and families a cite row
          names, and each rule. A name the candidate holds ONCE (its full name, or its name under a kind prefix) is that thing and is not born again (one spelling, LF3); a name held more than once takes the actor's birth on the actor axis
          and the first birth elsewhere; every such choice is a line of RESOLVE.tsv. A class's or thing's region is born by its own region row (the first row whose object is the region).
  part 2  the side file's rows, each in its own place: a class or thing is a region row and a holds row, a member a holds row, a link its own act, a rule's scope, outcome, cite and narrows rows, its decision rows, its retirement rows.
THE FORM OF A RULE'S ROWS (by its old row, the plan section 1 (a); the choice is one function, form_of, and revertable):
  ASSERTED  the old row is a pack record of a constitutional rule (CREATE-RULE with root true) or a row of the ledger (T-B-006, L21, T-L-045, T-B-004: the constitution's own block): the creator's assertion, actor the founder, the act CREATE-INFO
            for the birth, every row citing the sealing row's form; NO decide row (mtr :9579 (1)): the rule is never decided by an act (design/79 section 4 step 4, L3) and its in-force row is its assertion, the last row of
            each run of its region rows.
  DECIDED   the old row is a pack record that is no constitutional rule (a law rule, the openness grant): the law's FIRST ACTS (mtr :9587 (2), archi :9585): the draft, its region rows and its decision rows are the OWNER's (L21), through the
            rule-making region (the pack rule CAP-IS-LAW, T-B-006), with the old record's own acts `draft-rule` and `approve-rule`. The move of the decider from the old record's (PC_RUNTIME) is a DEPARTURE, one line per rule in
            DEPARTURE.tsv (design/81 section 7). The operations and the actor classes the constitution reads (the classes, things, members, links) stay the creator's assertions (z, design/79 section 4 step 3).
  DRAFT     a hand-case fixture (old row 'case fixture') or a pack rule the side file never decides: born by its draft row (the owner's), its region rows written, NO decision row; listed in DRAFTS.tsv, never born as a decided rule.
  a rule of the side file that the candidate already holds (SYS-RECORD, OWNER-TUNNEL, EXTERNAL-TUNNEL, DICT-LAW, NET-LAW-FILTER) keeps its old birth row; only its region rows are added.
THE ORDER IS NOT THIS TOOL'S: the rows follow the side file; a rule cited before the row that decides it is the genesis order's (CC4), listed by the row checker, never fixed here.

THE CHECKS (each can fail; the plants prove it; exit 0 when all hold, 1 when one fails, 2 when it cannot run, 3 bad arguments):
  (i)   READ BACK: the added rows are decoded, written again in the store's own scratch form and read by the region store and the rule book; each rule block (its decision rows, their scopes and outcomes, its cites, its narrowings, its
        retirements) and each class and thing (its region, read back by id, with its declared members) equals the side file's; every rule is read back by its id in the copy;
  (ii)  ADDITIONS ONLY: the copy less the added rows equals the input candidate byte for byte (rows and names);
  (iii) NO TEXT AND NO DENY: every added row is ids, numbers, times and hash references; no added name and no act says deny;
  (iv)  TWO RUNS byte-equal.
"""
import sys

sys.dont_write_bytecode = True

import hashlib
import json
import os
import re
import shutil

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))


if not __package__:                    # run by its path: the repository root on the path, the package named and imported
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
    __package__ = "tools.constitution"
    __import__(__package__)
from . import rules_as_regions as rar      # read only: its side-file reader, rule book and record reader
from . import births as BR      # AWIG-SW6E PART M1A: the births of a record, their place and the alias that names it, are the one module's (design/88 [L2], [L4])
from . import loop      # read only: root_birth, the ONE rule for the record's root that the decider and this chain's resolve of the side file's 'root' share (AWIG-SW6E PART LT-D)
lf = rar.line_form
rs = rar.rs

# the names of the candidate this tool reads (all born in its first rows; the ledger flag reads the same)
FOUNDER, BIRTH, SEAL = "PC_RUNTIME", "CREATE-INFO", "event-store"
DRAFT, APPROVE = "draft-rule", "approve-rule"
RULE_MAKING = "CAP-IS-LAW"                       # the rule-making region of the pack (ledger T-B-006)
DECIDE_ASSERTED, RETIRE = "decide", "retire"
CREATE_OP = "CREATE-OP"
# NOTE[RG1] mtr :9629: NO NEW ACT WORD. A nesting link is the old record's CREATE-RELATIONSHIP row with the NS detail on its target (the form of ORDER.txt, 'SYSTEM system:NS'); a nesting source is a definition row in DF1's form
# (a CREATE-RELATIONSHIP row whose target carries the field thing of a definition: field-range, the world the class by world ranges over)
REL, NS, FIELD_RANGE = "op:CREATE-RELATIONSHIP", "NS", "field-range"
FIELD_KIND, FIELD_SHAPE, EM, NOT_STATED = rar.FIELD_KIND, rar.FIELD_SHAPE, rar.EM_DETAIL, rar.NOT_STATED          # AWIG-SV1 part 2B: the other words of a definition row and of an input row (the held ledger step's), each the detail of a CREATE-RELATIONSHIP row
DEFINITION_WORDS = (FIELD_KIND, FIELD_SHAPE, FIELD_RANGE, EM)
NESTING_LINK, NESTING_SOURCE = "nesting-link", "nesting-source"
VALUE_WORD, VALUE_CHOICES = rar.MEMBERS_TOLD_BY, (rar.SET_BY_CONDITION, rar.SET_BY_LISTING)          # AWIG-FR1 part 1C R1: the founder's dimension and its two choices, born by step 1's frame; every class carries ONE value link on it (a CREATE-RELATIONSHIP row, the word as its detail)
ACTS_ADDED = (rs.REGION, rs.HOLDS) + rar.ACT_NAMES
MINTS_WORD = rar.MINTS_WORD          # AWIG-SW6E PART LT-E: the relation word of a FOUNDS row's side line (link mints <operation> <input>) and the founding word of a definition, the name the pack's own definitions hold


class FoundingObject(str):
    """AWIG-SW6E PART LT-E: the object of a founding-word row: the operation (it compares and hashes as the operation's name, so every reader of an entry sees the operation) carrying the input whose value names the thing the operation founds. The row it is written as is the
    pack's own: act CREATE-OP, object <operation>:<founding word>-<input>, no target, the rule-making region as its cite (a definition's row of tools/refound/lift.py's block). input_id is the id of the input AS THE OPERATION'S OWN ROWS CARRY IT (never a pick by name:
    'window' is held twice)."""

    def __new__(cls, operation, input_name, input_id):
        o = str.__new__(cls, operation)
        o.input, o.input_id = input_name, input_id
        return o

# refusals by name
CANDIDATE_LACKS = "candidate-lacks-name"
UNBORN_IN_ROWS = "unborn-name-in-the-rows"
GLYPH_IN_NAME = "glyph-in-name"
ROW_BEFORE_END = "row-inserted-before-the-end"
NAME_CHANGED = "name-changed-before-the-end"
TEXT_IN_ROW = "text-in-a-row"
DENY_IN_ROW = "deny-in-a-row"
READ_BACK_DIFFERS = "read-back-differs"
DECIDER_NOT_OWNER = "decider-is-not-the-owner"
BORN_AFTER_USE = "born-after-its-use"
Z_NAMES_LAW_BIRTH = "z-row-names-a-law-birth"
LAW_ONLY_BORN_BY_CREATOR = "law-only-name-born-by-the-creator"
FOUNDING_SECOND_FORM = "founding-word-in-a-second-form"          # AWIG-SW6E PART LT-E: a founding word written as an act, not as the pack's own row
FOUNDING_NOT_ONCE = "founding-word-not-written-once"          # AWIG-SW6E PART LT-E: a FOUNDS line written twice, or not at all
FOUNDS_INPUT_UNDECLARED = "founds-input-undeclared"          # AWIG-SW6E PART LT-E: a FOUNDS line of the side file whose operation the candidate does not hold, or whose input no row of the operation declares
CLASS_WITHOUT_ONE_VALUE = "class-without-one-value"          # AWIG-FR1 part 1C R1: a class of the side file with no value row, or two, or one that is no choice of members-told-by: the translator stops, no candidate written

MADE_UP_FAMILY = lf.ID_FAMILIES[1]          # NOTE[TF1B] archi :10226 (2): a made-up name is born in the second family of an id, read from the written form's module; no family is typed here
ID_RE = re.compile("^" + lf.ID_PATTERN + "$")
ID_DETAIL_RE = re.compile("^" + lf.ID_PATTERN + "(:" + lf.ID_PATTERN + ")?$")
FOUNDING_OBJECT_RE = re.compile("^" + lf.ID_PATTERN + ":" + lf.ID_PATTERN + re.escape(lf.JOIN) + lf.ID_PATTERN + "$")          # PART LT-E: the one object form that carries a joined detail, the pack's own founding-word row's (<operation>:<founding word>-<input>), each piece an id
HASH_RE = re.compile(r"^sha256:[0-9a-f]{64}$")
OLD_ROW_RE = re.compile(r"^steps\[(\d+)\]\.records\[(\d+)\]$")
ASSERTED, DECIDED, DRAFTED = "ASSERTED", "DECIDED", "DRAFT"
OWNER = "owner"                                  # NOTE[RG1] mtr :9587 (2): the law's first acts are decided by the owner (L21), through the rule-making region


class BornRefused(ValueError):
    def __init__(self, name, reason, listing=None):
        ValueError.__init__(self, "REFUSED %s: %s" % (name, reason))
        self.name, self.reason, self.listing = name, reason, list(listing or [])


def sha256_file(path):
    with open(path, "rb") as fh:
        return hashlib.sha256(fh.read()).hexdigest()


# ---------------------------------------------------------------------------------------------------------------------------------- reading the candidate

def read_candidate(d):
    """-> (lines, names): the row lines (each with its new line) and [(id, name)] of a candidate folder."""
    with open(os.path.join(d, "candidate-founding.lines"), encoding="utf-8", newline="") as fh:
        lines = fh.read().splitlines(True)
    names = []
    with open(os.path.join(d, "candidate-names.tsv"), encoding="utf-8", newline="") as fh:
        for ln in fh.read().splitlines():
            if ln:
                i, _, n = ln.partition("\t")
                names.append((i, n))
    return lines, names


class Held(object):
    """The things the candidate already holds: by full name, and by name under a kind prefix; each thing's birth row's act."""

    def __init__(self, lines, names):
        self.name_of = dict(names)
        self.full, self.stripped = {}, {}
        for i, n in names:
            self.full.setdefault(n, []).append(i)
            for p in lf.KIND_PREFIXES:
                if n.startswith(p):
                    self.stripped.setdefault(n[len(p):], []).append(i)
        self.lines = lines
        self.B = BR.Births.of_lines(lines, self.name_of)          # the births of the candidate's rows, the act told by the names table

    def births_of(self, name):
        out = list(self.full.get(name, []))
        for i in self.stripped.get(name, []):
            if i not in out:
                out.append(i)
        return sorted(out, key=self.B.row_index)

    def act_of_birth(self, ident):
        """the name of the act of the row that births the thing, or None"""
        return self.B.acts[self.B.row_index(ident)]


# ---------------------------------------------------------------------------------------------------------------------------------- the forms

def pack_record(pack, old_row):
    m = OLD_ROW_RE.match(old_row or "")
    if not m:
        return None
    steps = pack["steps"]
    i, j = int(m.group(1)), int(m.group(2))
    if i >= len(steps) or j >= len(steps[i]["records"]):
        return None
    return steps[i]["records"][j]


def form_of(rule, old_row, family, pack, approvers, decided=None):
    """-> (form, decider name or None, why). NOTE[RG1] the one function that decides a rule's form from its old row; read the module docstring. `approvers` is {family: actor name of the candidate's approve-rule row}.
    `decided` is the set of the rules that carry a decide row in the side file (AWIG-SV1 part 2B, archi :10469 (5)): a test rule that carries one is read as DECIDED, one with none as a draft, told by the row and never by its source mark."""
    if (old_row or "").startswith("case fixture"):
        if decided is not None and rule in decided:
            return DECIDED, None, "old row %r: a test rule that carries a decide row in the side file: decided by the owner in the copy" % old_row
        return DRAFTED, None, "old row %r: a hand-case fixture draft, never decided; it stays a draft (listed in DRAFTS.tsv)" % old_row
    rec = pack_record(pack, old_row)
    if rec is None:
        return ASSERTED, None, "old row %r is a ledger row, not a pack record: the constitution's own block, asserted (listed for the owner's word: no decider and no pack step)" % old_row
    payload = rec.get("payload") or {}
    if rec.get("action") == "CREATE-RULE" and isinstance(payload, dict) and payload.get("root") is True:
        return ASSERTED, None, "pack record %s is a constitutional rule (root true): the creator's assertion" % old_row
    decider = approvers.get(family) or approvers.get(rule) or rec.get("actor")
    return DECIDED, decider, "pack record %s (%s) is no constitutional rule: decided by %s in the old record" % (old_row, rec.get("action"), decider)


# AWIG-FR1 part 2A (archi :11672 (3), :11674, :11677): a REAL DECLARED SET is a class the translation makes for a kind, an actor class or a world (OBJ.<type>, TGT.<type>, their @class forms, the PACKS and DRAFTS classes: rules_as_regions.py:599, :618, :622, :885-892);
# its place is the creator's block, as frame, before every rule that names it and every member. Three kinds of set stay where they are, each LISTED with its reason: a set that only hand cases name (the maker's own words), a set whose
# world, actor class or kind the owner first makes after the cut, and a set that holds a creator's own thing (the genesis order already pulls its rows before the cut).
SET_PREFIXES = ("OBJ.", "TGT.", rar.PACKS_NOT_Z.split(".")[0] + ".", rar.DRAFTS_PACK.split(".")[0] + ".")
SET_HAND, SET_LATE = "a set that only hand cases name", "a set whose world, actor class or kind the owner first makes after the cut"
SET_PULLED = "a set that holds a creator's own thing: the genesis order already pulls it before the cut"


def declared_sets(side, rules, zn, lawset, held):
    """-> (moved, listed): the real declared sets the z path lays, in the side file's order, and the (name, reason, detail) of each set it leaves to the y path. Pure: it reads the side file, the rules, the names the creator holds
    (`zn`, the candidate through `held`) and writes nothing."""
    naming = {}
    for kind, a, b_, c, d, ln in side:
        if kind in ("scope", "outcome", "cite", "narrows") and c != "-":
            naming.setdefault(c, set()).add(a)
    members_of = {}
    for kind, a, b_, c, d, ln in side:
        if kind == "member":
            members_of.setdefault(a, []).append(c)
    ends = {}
    for kind, a, b_, c, d, ln in side:
        if kind == "link" and a == NESTING_SOURCE:
            ends.setdefault(b_, []).append(c)
    sidenames = set()          # the names the side file uses as a thing, a class, a member or the end of a link
    for kind, a, b_, c, d, ln in side:
        for x in ((a,) if kind in ("thing", "class") else (a, c) if kind == "member" else (b_, c) if kind == "link" else ()):
            sidenames.add(x)

    def owner_made(x):
        """True when the owner makes the name after the cut: the candidate lacks it and this build's y path births it, or the candidate holds it and its FIRST birth row is one of the law's acts (it cites the rule-making region; the actor
        map of the oath step turns that row's actor into the owner's), not a creator's row (the seal, or a boot rule)"""
        ids = held.births_of(x)
        if ids:
            row = held.lines[held.B.row_index(ids[0])].split(" ")
            return held.name_of.get(row[4]) == RULE_MAKING or held.name_of.get(row[0]) == OWNER
        return x in sidenames

    moved, listed = [], []
    for kind, a, b_, c, d, ln in side:
        if kind != "class" or a in zn or a in lawset or not a.startswith(SET_PREFIXES):
            continue
        rs_ = naming.get(a, ())
        if d.startswith("a hand ") or (rs_ and all((rules[r][0] or "").startswith(rar.CASE_FIXTURE) for r in rs_ if r in rules) and all(r in rules for r in rs_)):
            listed.append((a, SET_HAND, "note %r; named by %s" % (d[:50], ",".join(sorted(rs_)) or "no rule")))
            continue
        if any(m in zn and not m.startswith("class:") for m in members_of.get(a, ())):
            listed.append((a, SET_PULLED, "its creator's members: %s" % ",".join(m for m in members_of[a] if m in zn and not m.startswith("class:"))))
            continue
        late = [x for x in re.split(r"[.@~]", a)[1:] + ends.get(a, []) if (held.births_of(x) or x in sidenames) and owner_made(x)]
        if late:
            listed.append((a, SET_LATE, "the owner first makes %s" % ",".join(late)))
            continue
        moved.append(a)
    return moved, listed


# ---------------------------------------------------------------------------------------------------------------------------------- the build

def side_names(side):
    """-> (acts, relations, axes, names): the names the side file uses, each list in the order of first use; the region names are not among them (a region row births its own)."""
    relations, axes, names, seen = [], [], [], set()

    def see(lst, x):
        if x not in seen:
            seen.add(x)
            lst.append(x)

    for x in ACTS_ADDED:
        seen.add(x)
    for kind, a, b_, c, d, _ in side:
        if kind == "link" and a not in relations:
            relations.append(a)
            seen.add(a)
    for kind, a, b_, c, d, _ in side:
        if kind in ("thing", "class", "member", "scope") and b_ != "-":
            see(axes, b_)
    for kind, a, b_, c, d, _ in side:
        if kind in ("name", "thing", "class", "rule", "scope", "outcome", "cite", "narrows", "decide", "retire"):
            see(names, a)
        if kind == "member":
            see(names, a)
            see(names, c)
        if kind == "link":
            see(names, b_)
            see(names, c)
        if kind == rar.LOAD:
            see(names, a)
        if kind in ("scope", "outcome", "cite", "narrows") and c != "-":
            see(names, c)
    return [x for x in ACTS_ADDED if x != DECIDE_ASSERTED], relations, axes, names      # NOTE[RG1] no row uses the act `decide` since :9579 (1)


def input_ids_of(lines, name_of, rel_id, op_id, input_name):
    """AWIG-SW6E PART LT-E. -> [id] the ids of the INPUT `input_name` AS THE OPERATION's OWN ROWS CARRY THEM, in the candidate's order: the target piece of each CREATE-RELATIONSHIP row whose object is the operation ('window:content' of its definition's block),
    read by the id the row holds. A name held twice ('window') is never picked by its name."""
    out = []
    for ln_ in lines:
        p_ = ln_.split("\t", 1)[0].split(" ")
        if len(p_) >= 4 and p_[1] == rel_id and p_[2] == op_id and ":" in p_[3]:
            tid = p_[3].partition(":")[0]
            if name_of.get(tid) == input_name and tid not in out:
                out.append(tid)
    return out


def build(lines, names, side_text, pack):
    """-> a dict: the added lines and names, the birth key, the resolution lines. Pure: it reads, it writes nothing."""
    held = Held(lines, names)
    side = rar.parse_side(side_text)
    base_n = len(lines)
    t3 = lines[0].split(" ")[5]
    resolved = []                                        # (name, how, ids, taken)
    hmap = {}                                            # side name or core name -> a held id

    actor_names, op_names = set(), set()
    for kind, a, b_, c, d, _ in side:
        if kind in ("thing", "class", "member") and b_ == "actor":
            actor_names.add(a)
            if kind == "member":
                actor_names.add(c)
        if kind == "scope" and b_ == "actor":
            actor_names.add(c)
        if kind == "thing" and b_ == "operation":
            op_names.add(a)

    def resolve(name, core=False):
        if name in hmap:
            return hmap[name]
        cands = held.births_of(name)
        if not cands:
            if core:
                raise BornRefused(CANDIDATE_LACKS, "the candidate holds no thing named %r, which this tool reads" % name, [name])
            return None
        pick = cands[0]
        if len(cands) > 1 and name == "root":
            # NOTE[RG1] c1 listed it (:9617): 'root' is held three times; the side file means R16's root, the governed space, whose birth is under the kind prefix space:
            root_name = loop.root_birth(held.name_of[i] for i in cands)          # NOTE[SW6E-PLT-D] the decider's own rule (loop.root_birth), not a second one typed here
            rooted = [i for i in cands if held.name_of[i] == root_name]
            if rooted:
                pick = rooted[0]
            resolved.append((name, "held %d times: taken by the kind prefix space: (R16's root, the governed space)" % len(cands), ";".join(cands), pick))
        elif len(cands) > 1:
            # NOTE[RG1] a name held more than once is one spelling for one thing (LF3); the candidate's duplicate births are CC4's. The pick: an actor's birth for a name on the actor axis, an operation's for a name on the operation axis, else the first
            for axis_names, birth_act in ((op_names, "CREATE-OP"), (actor_names, "CREATE-ACTOR")):
                if name in axis_names:
                    chosen = [i for i in cands if held.act_of_birth(i) == birth_act]
                    if chosen:
                        pick = chosen[0]
                        break
            resolved.append((name, "held %d times: taken by the birth act the axis names (CREATE-OP on the operation axis, CREATE-ACTOR on the actor axis), else the first" % len(cands), ";".join(cands), pick))
        else:
            resolved.append((name, "held once", cands[0], pick))
        hmap[name] = pick
        return pick

    for core in (FOUNDER, BIRTH, SEAL, DRAFT, APPROVE, RULE_MAKING, CREATE_OP, REL, NS, FIELD_RANGE, VALUE_WORD) + VALUE_CHOICES:
        resolve(core, core=True)
    class_values = {}          # AWIG-FR1 part 1C R1: class -> its value rows of the side file (link members-told-by <class> <choice>)
    for kind, a, b_, c, d, _ in side:
        if kind == "link" and a == VALUE_WORD:
            class_values.setdefault(b_, []).append(c)
    class_names = [a for kind, a, b_, c, d, _ in side if kind == "class"]
    bad_values = [n for n in class_names if len(class_values.get(n, ())) != 1 or class_values[n][0] not in VALUE_CHOICES] + [n for n in class_values if n not in set(class_names)]
    if bad_values:
        raise BornRefused(CLASS_WITHOUT_ONE_VALUE, "%d class(es) of the side file with no value, two, or a value that is no choice of %s (%s): no candidate is written" % (len(bad_values), VALUE_WORD, ", ".join(VALUE_CHOICES)), bad_values)
    valued = set()          # the classes whose value link row is written
    founding_input = {}          # PART LT-E: (operation, input) of a FOUNDS line -> the id of the input as the operation's own CREATE-RELATIONSHIP rows carry it (the rows 'window:content' of the definition's block); refused by name when the candidate holds no such row
    for kind, a, b_, c, d, _ in side:
        if kind == "link" and a == MINTS_WORD:
            opid = resolve(b_)
            found = input_ids_of(lines, held.name_of, hmap[REL], opid, c) if opid is not None else []
            if opid is None or not found:
                raise BornRefused(FOUNDS_INPUT_UNDECLARED, "the candidate holds %s for the FOUNDS line (%s %s): no row of the operation declares that input" % ("no operation" if opid is None else "the operation", b_, c), [b_, c])
            founding_input[(b_, c)] = found[0]

    # the old decider of a family: the actor of the candidate's approve-rule row whose object is the family
    approvers = {}
    approve_id = hmap[APPROVE]
    for ln in lines:
        p = ln.split("\t", 1)[0].split(" ")
        if len(p) >= 3 and p[1] == approve_id:
            approvers.setdefault(held.name_of.get(p[2], p[2]), held.name_of.get(p[0], p[0]))

    acts, relations, axes, nms = side_names(side)
    rules = {}
    for kind, a, b_, c, d, _ in side:
        if kind == "rule":
            rules[a] = (b_, c, d)
    actor_names.add(OWNER)
    resolve(OWNER, core=True)
    decided_rules = set(a for kind, a, b_, c, d, _ in side if kind == "decide")
    old_forms = dict((r, form_of(r, o, f, pack, approvers, decided_rules)) for r, (o, f, _n) in rules.items())
    forms, departure, drafts = {}, [], []
    for r, (fm, old_dec, why) in old_forms.items():
        # NOTE[RG1] mtr :9587 (2): a pack grant or law rule is a DECISION ROW of the owner through the rule-making region (CAP-IS-LAW, L21); the move from the old decider is a DEPARTURE, listed (design/81 section 7); a rule with no decide row in the side file stays a draft, listed
        if fm == DECIDED and r not in decided_rules:
            fm = DRAFTED
            why += "; the side file holds no decide row for it: it stays a draft"
        if fm == ASSERTED:
            forms[r] = (fm, None, why)
        else:
            forms[r] = (fm, OWNER, why)
            if fm == DECIDED:
                if not (rules[r][0] or "").startswith(rar.CASE_FIXTURE):          # AWIG-SV1 part 2B: a decided test rule has no old decider: it is no departure (and no draft)
                    departure.append((r, rules[r][0], rules[r][1], old_dec or FOUNDER, OWNER, sum(1 for kind, a, *_x in side if kind == "decide" and a == r)))
            else:
                drafts.append((r, rules[r][0], rules[r][1], old_dec or "-", why))

    # NOTE[RG1] mtr :9617 RAISE-7 (design/79 section 4 step 3, L24, archi :9585 (1)): the owner's drafts are LAW and stand in y. A class, thing, member or link that ANY z row names stays z, born by the creator. One that ONLY law
    # rows name is born in y by the OWNER's draft act, after the draft's birth row and before its scope rows; an operation only the law names is born by the owner's CREATE-OP before the first draft that names it (design/79 section 10).
    asserted = set(r for r, f in forms.items() if f[0] == ASSERTED)
    lawset = set(rules) - asserted
    rule_kinds = ("scope", "outcome", "cite", "narrows", "decide", "retire")
    zn = set()
    for kind, a, b_, c, d, ln in side:
        if kind == "rule" and a in asserted:
            zn.add(a)
        elif kind in rule_kinds and a in asserted:
            zn.add(a)
            if kind == "scope":
                zn.add(b_)
            if c != "-":
                zn.add(c)
        elif kind == rar.LOAD:
            zn.add(a)          # NOTE[SV1P1] a program's load row is the creator's, as the set-mode row is; its act word is the record's own operation INCARNATION-LOAD, born by no row of this build
    for nm in list(relations) + list(axes) + list(nms):
        if nm not in lawset and resolve(nm) is not None:
            zn.add(nm)          # NOTE[RG1] a name the candidate already holds is born before every row of this build: its declarations and member rows are the creator's
    # NOTE[RG1] the actor classes and things the constitution reads stay z (design/79 section 4 step 3; mtr :9587 (2)): a declaration whose side-file note names a root-true rule of the pack (CAT.human 'category human of CONST-ACTOR-CATEGORY') is read by the constitution
    root_ids = set()
    for step in pack.get("steps", ()):
        for rec in step.get("records", ()):
            pl = rec.get("payload")
            if rec.get("action") == "CREATE-RULE" and isinstance(pl, dict) and pl.get("root") is True and pl.get("rule_id"):
                root_ids.add(pl["rule_id"])
    read_by_constitution = []
    for kind, a, b_, c, d, ln in side:
        if kind in ("thing", "class") and a not in lawset and any(re.search(r"(?<![A-Za-z0-9-])" + re.escape(rid) + r"(?![A-Za-z0-9-])", d) for rid in root_ids):
            zn.add(a)
            read_by_constitution.append((a, b_, d))
    decls, members, declared, repeats = {}, [], set(), []
    for kind, a, b_, c, d, ln in side:
        if kind in ("thing", "class"):
            if (b_, a) in declared:          # NOTE[RG1] the side file declares (axis, name) twice (c1's file, read only): the region is born once; the repeat is listed
                repeats.append((ln, kind, a, b_))
                continue
            declared.add((b_, a))
            decls.setdefault(a, []).append((b_, kind, ln))
        elif kind == "member":
            members.append((ln, a, b_, c))
    changed = True
    while changed:
        changed = False
        for name, lst in decls.items():
            if name in zn:
                for (axis, _k, _l) in lst:
                    if axis not in zn:
                        zn.add(axis)
                        changed = True
        for (ln, cls, axis, m) in members:
            if cls in zn:
                for x in (axis, m):
                    if x not in zn and x not in lawset:
                        zn.add(x)
                        changed = True
    op_names = set(op_names)
    # NOTE[TF1B2] a test name: a thing the rules file's tool marked 'case fixture', a rule whose own source is 'case fixture', or a rule whose scope names a marked thing; no list of names and no pack walk
    marked = set(a for kind, a, _b, _c, d, _ln in side if kind == "thing" and d == rar.CASE_FIXTURE)
    made_up = set(marked)
    made_up.update(r for r, (src, _fam, _note) in rules.items() if (src or "").startswith(rar.CASE_FIXTURE))
    made_up.update(a for kind, a, _b, c, _d, _ln in side if kind == "scope" and c in marked)

    # AWIG-FR1 part 2A: the real declared sets join the creator's names AFTER the closure, so the closure pulls no member of theirs: a member born after the cut keeps its birth and its own write; a member that is already the creator's (a kind class)
    # has its member row written by the z loop below as the creator's row
    set_moved, set_listed = declared_sets(side, rules, zn, lawset, held)
    zn.update(set_moved)

    entries = []           # (actor, act, act detail or None, object, target or None, cite): each a side name or a core name
    layer = []             # 'z' or 'y' for each entry
    key = []               # BIRTH-KEY.tsv lines
    born = {}              # name -> position
    family = {}            # name -> the family of its id, for a made-up name only (a name not here takes the written form's default family)
    emitted = set()        # side line numbers of the structure rows already written

    def add(lay, actor, act, detail, obj, tgt, cite):
        entries.append((actor, act, detail, obj, tgt, cite))
        layer.append(lay)
        if obj not in born and obj not in hmap and resolve(obj) is None:
            born[obj] = BR.position(base_n + len(entries) - 1)
            if obj in made_up:
                family[obj] = MADE_UP_FAMILY

    def region(axis, term):
        return rs.region_name(axis, term)

    def actor_of(rule):
        return FOUNDER if forms[rule][0] == ASSERTED else forms[rule][1]

    def cite_of(rule):
        return SEAL if forms[rule][0] == ASSERTED else RULE_MAKING

    def link_entry(actor, rel, b_, c, cite):
        """the row of a link: made-by and the like keep their relation as the act; nesting-link is CREATE-RELATIONSHIP with the NS detail; nesting-source is CREATE-RELATIONSHIP with the definition field (mtr :9629); a value link (R1) is CREATE-RELATIONSHIP with the word members-told-by as its detail"""
        if rel == MINTS_WORD:          # AWIG-SW6E PART LT-E: a founding word, as the pack's own definitions hold it: CREATE-OP on the operation with the detail <founding word>-<input>
            return (actor, CREATE_OP, None, FoundingObject(b_, c, founding_input[(b_, c)]), None, cite)
        if rel == VALUE_WORD:
            return (actor, REL, None, b_, (c, VALUE_WORD), cite)
        if rel == NESTING_LINK:
            return (actor, REL, None, b_, (c, NS), cite)
        if rel == NESTING_SOURCE:
            return (actor, REL, None, b_, (c, FIELD_RANGE), cite)
        if rel in DEFINITION_WORDS:          # AWIG-SV1 part 2B: a definition row (kind, shape, range) or an input row nested with EM: the word is the detail of the CREATE-RELATIONSHIP row, as nesting-source writes field-range
            return (actor, REL, None, b_, (c, rel), cite)
        return (actor, rel, None, b_, c, cite)

    # --- the z rows, symbolic: the creator's assertions, in the side file's order
    zrows = []
    for kind, a, b_, c, d, ln in side:
        if kind in ("thing", "class") and a in zn:
            if any(x[2] == ln for x in decls.get(a, ())):
                zrows.append((FOUNDER, rs.REGION, b_, region(b_, a), a, SEAL))
                zrows.append((FOUNDER, rs.HOLDS, b_, a, region(b_, a), SEAL))
                emitted.add(ln)
                if a in class_values and a not in valued:
                    valued.add(a)
                    zrows.append(link_entry(FOUNDER, VALUE_WORD, a, class_values[a][0], SEAL))          # R1: the class's value, right after its region and holds rows (the z path)
        elif kind == "member" and a in zn and c in zn:
            zrows.append((FOUNDER, rs.HOLDS, b_, c, region(b_, a), SEAL))
            emitted.add(ln)
        elif kind == "link" and a != VALUE_WORD and a != MINTS_WORD and b_ in zn and c in zn:          # PART LT-E: a founding word is the owner's row of the definition's block, never the creator's
            zrows.append(link_entry(FOUNDER, a, b_, c, SEAL))
            emitted.add(ln)
        elif kind == rar.LOAD:
            zrows.append((FOUNDER, rar.INCARNATION_LOAD, None, a, None, SEAL))          # NOTE[SV1P1] one z row of the founder: the load row of the program, no target
            emitted.add(ln)
        elif kind in rule_kinds and a in asserted:
            if kind == "scope":
                zrows.append((FOUNDER, rar.SCOPE, b_, a, c, SEAL))
            elif kind in ("outcome", "cite", "narrows"):
                zrows.append((FOUNDER, kind, None, a, c, SEAL))
            elif kind == "retire":
                zrows.append((FOUNDER, RETIRE, None, a, a, SEAL))
            # a decide row of an asserted rule is never written (mtr :9579 (1))
            emitted.add(ln)
        elif kind == "rule" and a in asserted:
            emitted.add(ln)
    pack_links, pack_unheld = [], []
    side_pairs = set((resolve(b_), resolve(c)) for kind, a, b_, c, d, ln in side if kind == "link" and a == NESTING_LINK)
    for (pk, rec, world, _w) in rar.founding_pack_links():
        if resolve(pk) is not None and resolve(world) is not None and (resolve(pk), resolve(world)) in side_pairs:
            continue          # the side file already links it (dual-audit-actions, law-lifecycle-actions): one row, not two
        if resolve(pk) is not None and resolve(world) is not None:
            zrows.append(link_entry(FOUNDER, NESTING_LINK, pk, world, SEAL))
            pack_links.append((pk, rec, world))
        else:
            pack_unheld.append((pk, rec, world))
    used = []
    for row in zrows:
        for nm in (row[1], row[2], row[3]) + (tuple(row[4]) if isinstance(row[4], tuple) else (row[4],)):
            if nm is not None and nm not in used and not nm.startswith("RGN."):
                used.append(nm)
    for r in sorted(asserted):
        if r not in used:
            used.append(r)
    order = {}
    for i, nm in enumerate(list(acts) + list(relations) + list(axes) + list(nms)):
        order.setdefault(nm, i)
    used.sort(key=lambda nm: order.get(nm, len(order)))
    zregions = set(row[3] for row in zrows if isinstance(row[1], str) and row[1] == rs.REGION)
    for nm in used:
        if nm in zregions or resolve(nm) is not None or nm in born:
            continue
        if nm in lawset:
            continue          # a law rule named by a z row would be a forward name: left to its draft row and listed by the checks (Z_NAMES_LAW_BIRTH)
        add("z", FOUNDER, BIRTH, None, nm, None, SEAL)
    for row in zrows:
        add("z", *row)

    # --- the y rows: the owner's drafts, with the law-only names born inline by the owner
    pending_members = {}
    for (ln, cls, axis, m) in members:
        if ln not in emitted:
            pending_members.setdefault(cls, []).append((ln, cls, axis, m))
            pending_members.setdefault(m, []).append((ln, cls, axis, m))
    pending_links = {}
    for kind, a, b_, c, d, ln in side:
        if kind == "link" and a != VALUE_WORD and ln not in emitted:
            pending_links.setdefault(b_, []).append((ln, a, b_, c))
            pending_links.setdefault(c, []).append((ln, a, b_, c))

    def is_born(x):
        return x in born or resolve(x) is not None

    def ensure(name):
        if name is None or is_born(name) or name.startswith("RGN.") or name in (NESTING_LINK, NESTING_SOURCE):
            return
        if name in rules:
            add("y", forms[name][1], DRAFT, None, name, None, RULE_MAKING)
        else:
            add("y", OWNER, CREATE_OP if name in op_names else BIRTH, None, name, None, RULE_MAKING)
        attach(name)

    def emit_member(ln, axis, cls, m):
        if ln in emitted:
            return
        ensure(axis)
        ensure(cls)
        ensure(m)
        if ln in emitted or (axis, cls) not in declared or region(axis, cls) not in born:
            return
        emitted.add(ln)
        add("y", OWNER, rs.HOLDS, axis, m, region(axis, cls), RULE_MAKING)

    def attach(name):
        for (axis, kind, ln) in decls.get(name, ()):
            if ln not in emitted:
                emitted.add(ln)
                ensure(axis)
                add("y", OWNER, rs.REGION, axis, region(axis, name), name, RULE_MAKING)
                add("y", OWNER, rs.HOLDS, axis, name, region(axis, name), RULE_MAKING)
                if name in class_values and name not in valued:
                    valued.add(name)
                    add("y", *link_entry(OWNER, VALUE_WORD, name, class_values[name][0], RULE_MAKING))          # R1: the class's value, right after its region and holds rows (the y path)
        for (ln, cls, axis, m) in list(pending_members.get(name, ())):
            if ln not in emitted:
                emit_member(ln, axis, cls, m)
        for (ln, rel, b_, c) in list(pending_links.get(name, ())):
            if ln in emitted:
                continue
            if is_born(b_) and is_born(c):
                emitted.add(ln)
                ensure(rel)
                add("y", *link_entry(OWNER, rel, b_, c, RULE_MAKING))

    def op_of_rule(rule):
        return [c for kind, a, b_, c, d, _ in side if kind == "scope" and a == rule and b_ == "operation"]

    for kind, a, b_, c, d, ln in side:
        if kind == "rule" and a in lawset:
            for op in op_of_rule(a):
                ensure(op)
            ensure(a)
        elif kind in rule_kinds and a in lawset:
            ensure(a)
            if kind == "scope":
                ensure(b_)
                ensure(c)
            elif kind in ("outcome", "cite", "narrows"):
                ensure(c)
            if kind == "scope":
                ensure(rar.SCOPE)
                add("y", actor_of(a), rar.SCOPE, b_, a, c, cite_of(a))
            elif kind in ("outcome", "cite", "narrows"):
                ensure(kind)
                add("y", actor_of(a), kind, None, a, c, cite_of(a))
            elif kind == "decide":
                add("y", actor_of(a), APPROVE, None, a, a, cite_of(a))
            elif kind == "retire":
                ensure(RETIRE)
                add("y", actor_of(a), RETIRE, None, a, a, cite_of(a))
            emitted.add(ln)
    for nm in list(acts) + list(relations) + list(axes) + list(nms):
        ensure(nm)
    for (ln, cls, axis, m) in members:
        emit_member(ln, axis, cls, m)
    for kind, a, b_, c, d, ln in side:
        if kind == "link" and a != VALUE_WORD and ln not in emitted:
            ensure(b_)
            if a != MINTS_WORD:          # PART LT-E: a founding word's input is no thing born or picked by its name (its id is the operation's own)
                ensure(c)
            ensure(a)
            emitted.add(ln)
            add("y", *link_entry(OWNER, a, b_, c, RULE_MAKING))
    for r, (o, f, n) in sorted(rules.items(), key=lambda kv: kv[0]):
        fm, dec, why = forms[r]
        held_rule = hmap.get(r)
        flag = "-"
        if fm == DRAFTED:
            flag = "DRAFT: born as a draft, no decide row, listed in DRAFTS.tsv"
        elif pack_record(pack, o) is None:
            flag = "FOR-MTR: no pack step and no decider (plan stop (c)); asserted as the ledger's own block, revertable in form_of"
        elif f.startswith(("L21", "RULE-MAKING")):
            flag = "CHECK: the family is a ledger family and the old row a pack record; the form follows the old row"
        key.append((r, o, f, fm, dec or FOUNDER, SEAL if fm == ASSERTED else RULE_MAKING,
                    ("held: birth row at line %d, the old record's" % BR.alias_position(held_rule)) if held_rule else ("born at line %d" % born.get(r, 0)), flag, why))

    def born_id(name):
        return lf.id_text(born[name], family.get(name, lf.ID_FAMILY))

    def ident(name):
        if name in born:
            return born_id(name)
        if name in hmap:
            return hmap[name]
        raise BornRefused(UNBORN_IN_ROWS, "the name %r has no birth row and no held birth" % name, [name])

    new_lines, new_names = [], []
    for (actor, act, detail, obj, tgt, cite) in entries:
        a_ = ident(act) + ((":" + ident(detail)) if detail is not None else "")
        t_ = "_" if tgt is None else (ident(tgt[0]) + ":" + ident(tgt[1]) if isinstance(tgt, tuple) else ident(tgt))
        o_ = ident(obj) + ((":" + ident(MINTS_WORD) + lf.JOIN + obj.input_id) if isinstance(obj, FoundingObject) else "")
        new_lines.append("%s %s %s %s %s %s %s %s\n" % (ident(actor), a_, o_, t_, ident(cite), t3, t3, t3))
    for nm in sorted(born, key=lambda n: born[n]):
        bad = [ch for ch in nm if ch in lf.NAME_FORBIDDEN]
        if bad:
            raise BornRefused(GLYPH_IN_NAME, "the name %r holds %r" % (nm, bad), [nm])
        new_names.append((born_id(nm), nm))
    return {"lines": new_lines, "names": new_names, "key": key, "resolved": resolved, "forms": forms, "entries": entries, "side": side,
            "born": born, "hmap": hmap, "t3": t3, "base_n": base_n, "rules": rules, "repeats": repeats, "departure": departure, "drafts": drafts, "decl_names": set(decls), "read_by_constitution": read_by_constitution, "layer": layer, "pack_links": pack_links, "pack_unheld": pack_unheld, "zn": zn, "set_moved": set_moved, "set_listed": set_listed}


# ---------------------------------------------------------------------------------------------------------------------------------- reading the copy back

def prefix_kept(copy_lines, copy_names):
    """AWIG-SW6E PART LT-C [M1] (1). -> the set of the copy's names whose kind prefix stays when the copy is spelled: a name whose bare spelling is exactly ONE other birth of the copy, a birth by the same act ('system:clock' and 'clock', both CREATE-INFO):
    dropping the prefix would make two things of one line one spelling. Computed from the copy, never a list. A bare spelling that several births already carry ('root', which the chain resolves by its own rule) and one carried by a birth of another act ('op:key-bind' beside the
    thing 'key-bind', which the chain resolves by the operation axis) are left as they were: every other spelling is byte-equal."""
    held = Held(copy_lines, copy_names)
    keep = set()
    for i, n in copy_names:
        for p in lf.KIND_PREFIXES:
            if n.startswith(p):
                others = held.full.get(n[len(p):], [])
                if len(others) == 1 and others[0] != i and held.act_of_birth(others[0]) == held.act_of_birth(i):
                    keep.add(n)
                break
    return keep


def _spelled(name, keep=None):
    """The name as the copy spells it: without its kind prefix, except a name of `keep` (prefix_kept)."""
    if keep and name in keep:
        return name
    for p in lf.KIND_PREFIXES:
        if name.startswith(p):
            return name[len(p):]
    return name


def link_of(act, tgt):
    """(relation, target) of a decoded row about a link: CREATE-RELATIONSHIP with the NS detail reads as nesting-link, with the definition field as nesting-source; any other act is its own relation. None when the row is no link row."""
    if act == "CREATE-RELATIONSHIP" and isinstance(tgt, str) and ":" in tgt:
        world, _, det = tgt.rpartition(":")
        if det == NS:
            return NESTING_LINK, world
        if det == FIELD_RANGE:
            return (FIELD_RANGE, world) if world == NOT_STATED else (NESTING_SOURCE, world)          # SV1 part 2B: a range row whose value is the word 'not stated' is a definition's, any other a nesting source's
        if det in (FIELD_KIND, FIELD_SHAPE, EM):
            return det, world
        if det == VALUE_WORD:
            return VALUE_WORD, world          # R1: a value link, read back as the relation members-told-by from the class to its choice
    return None


def links_of(decoded):
    """[(relation, member, container)] the link rows of the decoded added rows, sorted: the nesting links, the nesting sources, and made-by."""
    out = []
    store_words = (rar.SCOPE, rar.OUTCOME, rar.CITE, rar.NARROWS, "region", "holds")          # AWIG-SW6E PART 4 SITTING 2b (g): the words of the region store's own rows are never link rows, though a declared fact word may spell one (the fact of the two duty classes is the draft's own scope row, archi :13421 (b)); row_check.store_row_acts holds the same six
    for (ln, actor, act, det, obj, tgt, cite) in decoded:
        if actor is None:
            continue
        lk = link_of(act, tgt)
        if lk is not None:
            out.append((lk[0], obj, lk[1]))
        elif act == MINTS_WORD or (act in rar.declared_fact_words() and act not in store_words):          # PART LT-E: a founding word is the link mints <operation> <input>; the words of the facts that the generator lays as link rows (made-by, opened-for, own-region-for)
            out.append((act, obj, tgt))
    return sorted(out)


def decode_rows(copy_lines, copy_names, start):
    """-> [(line number, actor, act, detail, object, target, cite)] the rows from line `start`+1 on, each piece as a name (an id with no name stays the id)."""
    keep = prefix_kept(copy_lines, copy_names)
    nm = dict((i, _spelled(n, keep)) for i, n in copy_names)         # NOTE[RG1] a held thing is written without its kind prefix, as the written form's column spelling does
    out = []
    for k in range(start, len(copy_lines)):
        head = copy_lines[k].split("\t", 1)[0].rstrip("\n").split(" ")
        if len(head) != 8:
            out.append((k + 1, None, None, None, None, None, None))
            continue
        act, _, det = head[1].partition(":")
        if nm.get(act, act) == CREATE_OP and FOUNDING_OBJECT_RE.match(head[2]) and nm.get(head[2].partition(":")[2].partition(lf.JOIN)[0]) == MINTS_WORD:          # PART LT-E: a founding-word row reads as the link it says: mints <operation> <input>
            op_, _s, dt = head[2].partition(":")
            out.append((k + 1, nm.get(head[0], head[0]), MINTS_WORD, None, nm.get(op_, op_), nm.get(dt.partition(lf.JOIN)[2], dt.partition(lf.JOIN)[2]), nm.get(head[4], head[4])))
            continue
        out.append((k + 1, nm.get(head[0], head[0]), nm.get(act, act), nm.get(det, det) if det else None, nm.get(head[2], head[2]),
                    None if head[3] == "_" else _tgt_name(head[3], nm), nm.get(head[4], head[4])))
    return out


def _tgt_name(piece, nm):
    t, _, d = piece.partition(":")
    return nm.get(t, t) + ((":" + nm.get(d, d)) if d else "")


def scratch_rows(decoded):
    """The decoded rows written again as the store's own scratch rows (names, no ids): the births, then the region, holds, scope, outcome, cite, narrows, decide, retire and link rows. A birth row (its act is a birth act) is
    dropped and replaced by the scratch birth of every name. -> (rows, [(line, reason)] the rows that read as nothing)."""
    rows, odd, used = [], [], []
    seen = set()

    def use(x):
        if x not in seen:
            seen.add(x)
            used.append(x)

    body = []
    run = {"obj": None, "asserted": False, "scope": False, "after_other": False}

    def close_run():
        if run["obj"] is not None and run["asserted"] and run["scope"]:
            body.append({"actor": rs.CREATOR, "action": rar.DECIDE, "object": run["obj"], "target": run["obj"]})
        run.update(obj=None, asserted=False, scope=False, after_other=False)

    for (ln, actor, act, det, obj, tgt, cite) in decoded:
        if actor is None:
            odd.append((ln, "not eight pieces"))
            continue
        if act in (BIRTH, DRAFT):
            use(obj)
            continue
        if act in (rar.SCOPE, rar.OUTCOME, rar.CITE, rar.NARROWS, DECIDE_ASSERTED, APPROVE, RETIRE):
            # NOTE[RG1] an asserted rule (its region rows cite the sealing row) has no decide row: its version is in force at the last row of its run of region rows, so the reader closes each run with the decide event the rule book needs
            if run["obj"] != obj or (act == rar.SCOPE and run["after_other"]):
                close_run()
                run.update(obj=obj, asserted=(cite == SEAL), scope=False, after_other=False)      # NOTE[RG1] a scope row that follows an outcome, cite or narrows row of the same rule opens its next version
            if act == rar.SCOPE:
                run["scope"] = True
            else:
                run["after_other"] = True
            if act in (DECIDE_ASSERTED, APPROVE):
                if run["asserted"]:
                    odd.append((ln, "a decide row on the asserted rule %s: an asserted rule is never decided by an act (design/79 section 4 step 4)" % obj))
                    continue
                run["scope"] = False
            if act == RETIRE:
                close_run()
        if act == rs.REGION:
            body.append({"actor": rs.CREATOR, "action": lf.Detailed(rs.REGION, det), "object": obj, "target": tgt})
            use(tgt)
        elif act == rs.HOLDS:
            body.append({"actor": rs.CREATOR, "action": lf.Detailed(rs.HOLDS, det), "object": obj, "target": tgt})
            use(obj)
        elif act == rar.SCOPE:
            body.append({"actor": rs.CREATOR, "action": lf.Detailed(rar.SCOPE, det), "object": obj, "target": tgt})
            use(obj)
            use(tgt)
        elif act in (rar.OUTCOME, rar.CITE, rar.NARROWS):
            body.append({"actor": rs.CREATOR, "action": act, "object": obj, "target": tgt})
            use(obj)
            use(tgt)
        elif act in (DECIDE_ASSERTED, APPROVE):
            body.append({"actor": rs.CREATOR, "action": rar.DECIDE, "object": obj, "target": obj})
            use(obj)
        elif act == RETIRE:
            body.append({"actor": rs.CREATOR, "action": rar.RETIRE, "object": obj, "target": obj})
            use(obj)
        else:
            lk = link_of(act, tgt)
            if lk is not None:
                if lk[0] in rar.DEFINITION_ROW_WORDS:
                    continue          # AWIG-SV1 part 2B: a definition row reads as nothing in the scratch store (its kind word has spaces the written form cannot spell); links_of reads it from the decoded rows
                act, tgt = lk
            body.append({"actor": rs.CREATOR, "action": act, "object": obj, "target": tgt})
            use(obj)
            use(tgt)
    close_run()
    acts = [x for x in (rs.REGION, rs.HOLDS) + rar.ACT_NAMES]
    rels = []
    for r in body:
        a = r["action"]
        if isinstance(a, str) and a not in acts and a not in rels:
            rels.append(a)
    births = [{"actor": rs.CREATOR, "action": rs.CREATE, "object": s} for s in rs.vw.SEEDS]
    births += [{"actor": rs.CREATOR, "action": rs.CREATE, "object": x} for x in rs.ACTS + rar.ACT_NAMES + tuple(rels)]
    regions = set(r["object"] for r in body if isinstance(r["action"], lf.Detailed) and r["action"].value == rs.REGION)
    fixed = set(rs.ACTS + rar.ACT_NAMES + tuple(rels)) | set(rs.vw.SEEDS)
    births += [{"actor": rs.CREATOR, "action": rs.CREATE, "object": x} for x in used if x not in regions and x not in fixed and x is not None]
    return births + body, odd


def _no_positions(blocks):
    return dict((r, [(sc, oc) for (_p, sc, oc) in v]) for r, v in blocks.items())


CORE_NAMES = (FOUNDER, BIRTH, SEAL, DRAFT, APPROVE, RULE_MAKING, CREATE_OP, REL, NS, FIELD_RANGE, VALUE_WORD, OWNER) + VALUE_CHOICES      # the names the tool itself reads: its own picks, never the side file's


def _side_name_fields(row):
    """-> the cells of a side row that hold the name of a THING (a rule row's other cells are its old row and its family; the axis cell of a thing, class, member or scope row and the relation word of a link row are the chain's own words)."""
    kind, a, b_, c = row[0], row[1], row[2], row[3]
    if kind in ("rule", "name", "thing", "class", "decide", "retire"):
        return (a,)
    if kind == "link":
        return (b_,) if a == MINTS_WORD else (b_, c)          # PART LT-E: a founding word's input is the operation's own id, no name picked
    return (a, c)          # scope, member, outcome, cite, narrows


def by_id_form(side, copy_lines, copy_names, built):
    """AWIG-SW6E PART LT-A [M4]. -> (side', refused [(name, why)], strays [(subject, why)]). The side file's names as the CHAIN picked them (built['hmap'] for a held thing, the born name for a new one; the same pick that wrote the rows), each written
    as the copy spells that thing without its kind prefix (the spelling decode_rows gives the copy's rows): 'system:succession' and 'succession' are two spellings, the id decides. A name whose pick was 'else the first' (held more than once, on
    no axis the chain reads and not the root) is REFUSED BY NAME: the copy cannot say which of its births the side file means. A stray is an id of an added row, held under a spelling that more than one thing carries, that is no pick of the chain."""
    held = Held(copy_lines, copy_names)
    name_of = dict(copy_names)
    hmap, born = built["hmap"], built["born"]
    keep = prefix_kept(copy_lines, copy_names)          # [LT-C M1 (1)] the names of the copy that keep their kind prefix

    def spell_of(name):
        i = hmap.get(name)
        if i is not None:
            return _spelled(name_of.get(i, name), keep)
        return _spelled(name, keep) if name in born else name

    actor_names, op_names = set(), set()
    for kind, a, b_, c, d, _ in side:          # the same axis reading as build()
        if kind in ("thing", "class", "member") and b_ == "actor":
            actor_names.add(a)
            if kind == "member":
                actor_names.add(c)
        if kind == "scope" and b_ == "actor":
            actor_names.add(c)
        if kind == "thing" and b_ == "operation":
            op_names.add(a)
    actor_names.add(OWNER)
    refused, used = [], []
    for row in side:
        for x in _side_name_fields(row):
            if x not in used:
                used.append(x)
    resolved = dict((r[0], r) for r in built["resolved"])
    for x in used:
        r = resolved.get(x)
        if r is None or x in CORE_NAMES:
            continue
        cands = r[2].split(";")
        if len(cands) < 2:
            continue
        if x == "root" and held.name_of.get(r[3]) == loop.root_birth(held.name_of[i] for i in cands) != x:          # NOTE[SW6E-PLT-D] the chain's pick IS the decider's root, the kind-prefixed birth (loop.root_birth)
            continue
        by_axis = False
        for axis_names, birth_act in ((op_names, "CREATE-OP"), (actor_names, "CREATE-ACTOR")):
            if x in axis_names and any(held.act_of_birth(i) == birth_act for i in cands):
                by_axis = True
        if not by_axis:
            refused.append((x, "held %d times (%s) and taken by 'else the first': the copy cannot tell which birth the side file means; spell it as one birth only" % (len(cands), ", ".join("%s %s" % (i, held.name_of.get(i)) for i in cands))))
    mapped = []
    for row in side:
        cells = list(row)
        for k in ((1,) if row[0] == "rule" else (1, 2, 3)):
            cells[k] = spell_of(cells[k])
        mapped.append(tuple(cells))
    # the ids of the added rows: each one of a spelling that several births carry must be a pick of the chain
    group = {}
    for i, n in copy_names:
        group.setdefault(_spelled(n, keep), []).append(i)
    picks = set(hmap.values()) | set(i for i, _n in built["names"])
    strays = []
    for k in range(built["base_n"], len(copy_lines)):
        head = copy_lines[k].split("\t", 1)[0].rstrip("\n").split(" ")
        if len(head) != 8:
            continue
        ids = [head[0], head[2], head[4]] + [x for x in head[1].split(":")] + ([] if head[3] == "_" else head[3].split(":"))
        for i in ids:
            n = name_of.get(i)
            if n is not None and len(group.get(_spelled(n, keep), ())) > 1 and i not in picks:
                strays.append(("line %d" % (k + 1), "the id %s (%s) is one of %d births of that spelling and is no pick of the chain (its picks: %s)" % (
                    i, n, len(group[_spelled(n, keep)]), ", ".join(sorted(j for j in group[_spelled(n, keep)] if j in picks)) or "none")))
    return mapped, refused, strays


def read_back(decoded, side_text, extra_links=(), copy_lines=None, copy_names=None, built=None):
    """-> (ok, report lines, mismatches [(subject, why)]). The decoded added rows are written again in the scratch form, read by the region store and the rule book (rules_as_regions.Record), and compared with the side file.
    AWIG-SW6E PART LT-A [M4]: given the copy (copy_lines, copy_names) and the build's own picks (built), the side file's names are compared as the ids the chain picked for them (by_id_form), not as the spellings the side file uses."""
    side = rar.parse_side(side_text)
    mism = []
    if built is not None and copy_lines is not None and copy_names is not None:
        side, refused, strays = by_id_form(side, copy_lines, copy_names, built)
        mism += [(n, "refused by name: " + why) for n, why in refused] + strays
    want_book = rar.RuleBook(rar.events_of_side(side))
    want_blocks = _no_positions(rar.read_back_blocks(want_book))      # NOTE[RG1] the copy writes the creator's rows first and the owner's after, so a decision row's line position differs from the side file's; the blocks are compared without positions, the rule book reading the copy's own order
    decl = rar.class_declarations(side)
    rows, odd = scratch_rows(decoded)
    for ln, why in odd:
        mism.append(("line %d" % ln, why))
    try:
        table, lines = rs.encode(rows)
        rec = rar.Record(lines, table)
    except rar.RulesRefused as e:
        subj = e.listing[0] if e.listing else "the rows"
        return False, ["READ BACK refused by the rule book: %s" % e], [(subj, "refused %s: %s" % (e.name, e.reason))] + mism
    except lf.LineFormRefused as e:
        return False, ["READ BACK refused by the written form: %s" % e], [((e.listing or ["the rows"])[0], "line form %s: %s" % (e.name, e.reason))] + mism
    got_blocks = _no_positions(rar.read_back_blocks(rec.book))
    for r in sorted(set(want_blocks) | set(got_blocks)):
        if want_blocks.get(r) != got_blocks.get(r):
            mism.append((r, "decision rows differ: the side file has %d, the copy %d" % (len(want_blocks.get(r, [])), len(got_blocks.get(r, [])))))
    for r in sorted(set(want_book.cites) | set(rec.book.cites)):
        if want_book.cites.get(r) != rec.book.cites.get(r):
            mism.append((r, "cites differ: side %s, copy %s" % (want_book.cites.get(r), rec.book.cites.get(r))))
    for r in sorted(set(want_book.narrows) | set(rec.book.narrows)):
        if want_book.narrows.get(r) != rec.book.narrows.get(r):
            mism.append((r, "narrowings differ: side %s, copy %s" % (want_book.narrows.get(r), rec.book.narrows.get(r))))
    for r in sorted(set(want_book.retires) | set(rec.book.retires)):
        if len(want_book.retires.get(r, ())) != len(rec.book.retires.get(r, ())):
            mism.append((r, "retirements differ: side %s, copy %s" % (want_book.retires.get(r), rec.book.retires.get(r))))
    want_links = sorted((a, b_, c) for kind, a, b_, c, d, _ in side if kind == "link")
    got_links = [x for x in links_of(decoded) if x not in (set(extra_links) - set(want_links))]      # the founding packs' links to the root are this build's own, listed in PACK-LINKS.tsv
    if want_links != got_links:
        missing = [x for x in want_links if x not in got_links]
        extra = [x for x in got_links if x not in want_links]
        mism.append(("links", "the side file has %d link rows, the copy %d; missing %s; extra %s" % (len(want_links), len(got_links), missing[:2] or "none", extra[:2] or "none")))
    for (axis, cls), mem in sorted(decl.items()):
        rid = rec.store.id_of(cls, axis)
        got = rec.store.ask(rid) if rid else None
        if got is None or not got["found"] or frozenset(got["members"]) != frozenset(mem):
            mism.append(("%s %s" % (axis, cls), "region read back by id holds %s, the side file declares %d members" % ("nothing" if not got or not got["found"] else "%d members" % len(got["members"]), len(mem))))
    n_dec = sum(len(v) for v in got_blocks.values())
    rep = ["READ BACK %s: %d rules, %d decision rows, %d classes and things with their members, %d region rows in the store" % (
        "equal" if not mism else "DIFFERS", len(want_blocks), n_dec, len(decl), len(rec.store.regions))]
    return not mism, rep, mism


def check_by_id(built, copy_lines, copy_names):
    """Each rule of the side file is read back by its id in the copy: the id the copy's names table gives it names a row of the copy whose object is that id. -> [(rule, why)] the failures."""
    by_name = dict((n, i) for i, n in copy_names)
    bad = []
    for r in sorted(built["rules"]):
        i = by_name.get(r)
        if i is None:
            bad.append((r, "no id in the copy's names"))
            continue
        pos = BR.alias_position(i)
        if pos > len(copy_lines) or copy_lines[pos - 1].split(" ")[2] != i:
            bad.append((r, "the id %s is not the object of the row at its position" % i))
    return bad


# ---------------------------------------------------------------------------------------------------------------------------------- the other checks

def check_additions(in_lines, in_names, copy_lines, copy_names):
    """-> [(name, reason)]: the copy less its added rows equals the input, rows and names, byte for byte."""
    bad = []
    n = len(in_lines)
    if len(copy_lines) < n:
        bad.append((ROW_BEFORE_END, "the copy holds %d rows, fewer than the input's %d" % (len(copy_lines), n)))
    else:
        for k in range(n):
            if copy_lines[k] != in_lines[k]:
                bad.append((ROW_BEFORE_END, "row %d of the copy is not row %d of the input (a row inserted, changed or moved before the input's last row)" % (k + 1, k + 1)))
                break
    m = len(in_names)
    if copy_names[:m] != in_names:
        bad.append((NAME_CHANGED, "the first %d names of the copy are not the input's" % m))
    return bad


def check_deciders(decoded):
    """-> [(name, reason)]: every row of a rule that is not asserted (it cites the rule-making region) is the owner's, and every row that cites the sealing row is the founder's (mtr :9587 (2); L21). The old decider (PC_RUNTIME) deciding a founding grant is refused by name, naming the rule."""
    bad = []
    for (ln, actor, act, det, obj, tgt, cite) in decoded:
        if actor is None:
            continue
        if cite == RULE_MAKING and actor != OWNER:
            bad.append((DECIDER_NOT_OWNER, "line %d: the rule %s is %s by %s, not by the owner: the law's first acts are the owner's decision rows through the rule-making region (L21)" % (ln, obj, act, actor)))
        if cite == SEAL and actor != FOUNDER:
            bad.append((DECIDER_NOT_OWNER, "line %d: the creator's assertion about %s is made by %s, not by the founder" % (ln, obj, actor)))
    return bad


def _ids_of(line):
    head = line.split("\t", 1)[0].rstrip("\n").split(" ")
    if len(head) != 8:
        return None
    act, _, det = head[1].partition(":")
    tgt, _, tdet = head[3].partition(":")
    return head[0], act, det or None, head[2].partition(":")[0], None if tgt == "_" else tgt, tdet or None, head[4]          # PART LT-E: the operation of a founding-word row, without its detail


def check_layers(added_lines, start, built, copy_names):
    """-> [(name, reason)]: the order and the layers of the added rows (mtr :9617, design/79 section 4 step 3, L24).
    BORN_AFTER_USE: a row names a thing whose birth row (the thing's id is its position) stands after the row, or is the row itself and the thing is not its object (an operation born after the first draft that names it);
    Z_NAMES_LAW_BIRTH: a creator's row names a thing the owner's row births (a z row never names a later, y, birth);
    LAW_ONLY_BORN_BY_CREATOR: a thing that only the owner's rows name (beyond its own birth and declaration rows) is born by the creator."""
    bad = []
    founder, owner = built["hmap"][FOUNDER], built["hmap"][OWNER]
    nm = dict(copy_names)
    birth_actor, naming = {}, {}
    region_act, holds_act = built["hmap"].get(rs.REGION), built["hmap"].get(rs.HOLDS)
    parsed = []
    for k, ln in enumerate(added_lines):
        at = start + k + 1
        p = _ids_of(ln)
        parsed.append(p)
        if p is None:
            continue
        actor, act, det, obj, tgt, tdet, cite = p
        for x in (act, det, tgt, tdet, cite, actor):
            if x is None or x not in nm:
                continue
            pos = BR.alias_position(x)
            if pos >= at:
                bad.append((BORN_AFTER_USE, "line %d names %s (%s), which is born at line %d" % (at, nm[x], x, pos)))
        if obj in nm:
            pos = BR.alias_position(obj)
            if pos > at:
                bad.append((BORN_AFTER_USE, "line %d is about %s (%s), which is born at line %d" % (at, nm[obj], obj, pos)))
            if pos == at:
                birth_actor[obj] = actor
    for k, p in enumerate(parsed):
        if p is None:
            continue
        at = start + k + 1
        actor, act, det, obj, tgt, tdet, cite = p
        refs = [x for x in (act, det, tgt, tdet, cite) if x in birth_actor]
        if actor == founder:
            for x in refs:
                if birth_actor[x] == owner:
                    bad.append((Z_NAMES_LAW_BIRTH, "line %d (the creator's) names %s, which the owner births at line %d" % (at, nm[x], BR.alias_position(x))))
        own_decl = act in (region_act, holds_act)
        for x in refs + ([obj] if obj in birth_actor and BR.alias_position(obj) != at and not (own_decl and act == holds_act) else []):
            if own_decl and (x == tgt or x == obj):
                continue
            naming.setdefault(x, []).append(actor)
    for x, who in sorted(naming.items(), key=lambda kv: BR.alias_position(kv[0])):
        if birth_actor.get(x) == founder and not nm[x].startswith("RGN.") and who and all(a == owner for a in who):
            bad.append((LAW_ONLY_BORN_BY_CREATOR, "%s (%s) is named only by the owner's rows and is born by the creator at line %d" % (nm[x], x, BR.alias_position(x))))
    return bad


def check_no_text_no_deny(added_lines, added_names, t3):
    """-> [(name, reason)]: every added row is ids, numbers, times and hash references; no added name and no act says deny."""
    bad = []
    acts = set()
    for k, ln in enumerate(added_lines, 1):
        head, tab, slot = ln.rstrip("\n").partition("\t")
        p = head.split(" ")
        if len(p) != 8:
            bad.append((TEXT_IN_ROW, "added row %d is not eight pieces" % k))
            continue
        for nm, v in (("actor", p[0]), ("action", p[1]), ("object", p[2]), ("rule", p[4])):
            if nm == "object" and FOUNDING_OBJECT_RE.match(v):          # PART LT-E: the pack's own founding-word row: <operation>:<founding word>-<input>, three ids and nothing else
                continue
            if not ID_DETAIL_RE.match(v) or (nm != "action" and ":" in v):
                bad.append((TEXT_IN_ROW, "added row %d: the %s piece %r is not an id" % (k, nm, v)))
        if p[3] != "_" and not ID_DETAIL_RE.match(p[3]):
            bad.append((TEXT_IN_ROW, "added row %d: the target piece %r is not an id" % (k, p[3])))
        if p[5:8] != [t3, t3, t3]:
            bad.append((TEXT_IN_ROW, "added row %d: the times are not the candidate's" % k))
        if tab and not HASH_RE.match(slot):
            bad.append((TEXT_IN_ROW, "added row %d: the payload slot is not a hash reference" % k))
        acts.add(p[1].partition(":")[0])
    by_id = dict(added_names)
    for i, n in added_names:
        if rar.DENY_WORDS.search(n):
            bad.append((DENY_IN_ROW, "the added name %r (%s) says a word of refusal: a rule is an allowed region and nothing denies (L4)" % (n, i)))
    for a in sorted(acts):
        n = by_id.get(a)
        if n is not None and rar.DENY_WORDS.search(n):
            bad.append((DENY_IN_ROW, "an added row has the act %r" % n))
    return bad


def check_founding_words(added_lines, copy_names, side, keep):
    """AWIG-SW6E PART LT-E. -> [(name, reason)]: each FOUNDS line of the side file is written ONCE, in the pack's own form (act CREATE-OP, object <operation>:<founding word>-<input>), and no founding word is written as an act (a second form)."""
    nm = dict(copy_names)
    want = sorted((b_, c) for kind, a, b_, c, d, _ in side if kind == "link" and a == MINTS_WORD)
    got, bad = [], []
    for k, ln in enumerate(added_lines, 1):
        p = ln.split("\t", 1)[0].rstrip("\n").split(" ")
        if len(p) != 8:
            continue
        act = nm.get(p[1].partition(":")[0])
        if act in rar.FOUNDING_ATTRS:
            bad.append((FOUNDING_SECOND_FORM, "added row %d writes the founding word %r as an act: the pack's own form is CREATE-OP on <operation>:<founding word>-<input>" % (k, act)))
        elif act == CREATE_OP and FOUNDING_OBJECT_RE.match(p[2]):
            op_, _s, dt = p[2].partition(":")
            mw, _j, inp = dt.partition(lf.JOIN)
            if nm.get(mw) != MINTS_WORD:
                bad.append((FOUNDING_SECOND_FORM, "added row %d: the founding word of the row is %r, not %r" % (k, nm.get(mw), MINTS_WORD)))
            got.append((_spelled(nm.get(op_, op_), keep), nm.get(inp, inp)))
    if sorted(got) != want:
        bad.append((FOUNDING_NOT_ONCE, "the side file has %d FOUNDS line(s) %s, the copy %d founding-word row(s) %s: each is written once" % (len(want), want[:3], len(got), sorted(got)[:3])))
    return bad


def run_checks(in_lines, in_names, copy_lines, copy_names, side_text, built):
    """-> (ok, report lines): the checks (i) to (iii) on a copy."""
    rep, ok = [], True
    n = len(in_lines)
    decoded = decode_rows(copy_lines, copy_names, n)
    good, r_rep, mism = read_back(decoded, side_text, [(NESTING_LINK, _spelled(a, prefix_kept(copy_lines, copy_names)), _spelled(c, prefix_kept(copy_lines, copy_names))) for (a, _r, c) in built['pack_links']], copy_lines=copy_lines, copy_names=copy_names, built=built)
    by_id = check_by_id(built, copy_lines, copy_names)
    allbad = mism + by_id
    rep.append("(i) READ BACK %s: %s%s" % ("yes" if good and not by_id else "NO", r_rep[0], "" if not by_id else "; by id: %d rules not read back by their id" % len(by_id)))
    if allbad:
        ok = False
        rep += ["      %s: %s" % x for x in allbad[:12]]
    lay_bad = check_layers(copy_lines[n:], n, built, copy_names)
    rep.append("(vi) LAYERS %s: every thing is born before the row that names it; no creator's row names an owner's birth; every thing only the law names is born by the owner%s" % (
        "yes" if not lay_bad else "NO", "" if not lay_bad else "; " + "; ".join("%s: %s" % x for x in lay_bad[:3]) + (" (%d in all)" % len(lay_bad) if len(lay_bad) > 3 else "")))
    ok = ok and not lay_bad
    dec_bad = check_deciders(decoded)
    rep.append("(v) DECIDERS %s: every draft, region and decision row of a grant or law rule is the owner's, citing the rule-making region; every creator's assertion is the founder's%s" % (
        "yes" if not dec_bad else "NO", "" if not dec_bad else "; " + "; ".join("%s: %s" % x for x in dec_bad[:3])))
    ok = ok and not dec_bad
    adds = check_additions(in_lines, in_names, copy_lines, copy_names)
    rep.append("(ii) ADDITIONS ONLY %s: the copy less its %d added rows is the input's %d rows and %d names byte for byte%s" % (
        "yes" if not adds else "NO", len(copy_lines) - n, n, len(in_names), "" if not adds else "; " + "; ".join("%s: %s" % x for x in adds[:3])))
    ok = ok and not adds
    text = check_no_text_no_deny([ln for ln in copy_lines[n:]], copy_names[len(in_names):], built["t3"])
    rep.append("(iii) NO TEXT AND NO DENY %s: %d added rows, %d added names%s" % ("yes" if not text else "NO", len(copy_lines) - n, len(copy_names) - len(in_names),
                                                                              "" if not text else "; " + "; ".join("%s: %s" % x for x in text[:3])))
    ok = ok and not text
    side_ = rar.parse_side(side_text)
    fw_bad = check_founding_words(copy_lines[n:], copy_names, side_, prefix_kept(copy_lines, copy_names))
    if fw_bad or any(k_ == "link" and a_ == MINTS_WORD for k_, a_, *_x in side_):          # a table with no FOUNDS row says nothing here (the report is the base's byte for byte)
        rep.append("(vii) FOUNDING WORDS %s: each FOUNDS line of the side file is one row of the pack's own form%s" % ("yes" if not fw_bad else "NO", "" if not fw_bad else "; " + "; ".join("%s: %s" % x for x in fw_bad[:3])))
    ok = ok and not fw_bad
    return ok, rep


# ---------------------------------------------------------------------------------------------------------------------------------- the plants

def plants(in_lines, in_names, built, side_text):
    """-> (ok, report lines): each plant is made on a copy and must be red by its own check; the control (the copy as built) is green."""
    rep, ok = [], True
    n = len(in_lines)
    copy_lines = list(in_lines) + built["lines"]
    copy_names = list(in_names) + built["names"]
    good, _ = run_checks(in_lines, in_names, copy_lines, copy_names, side_text, built)
    rep.append("CONTROL (the copy as built): %s" % ("green" if good else "RED"))
    ok = ok and good
    # PLANT 1: one region row dropped (the first scope row of the first rule); the read-back names the rule
    dec = decode_rows(copy_lines, copy_names, n)
    victim = next(d for d in dec if d[2] == rar.SCOPE)
    p1 = copy_lines[:victim[0] - 1] + copy_lines[victim[0]:]
    g1, r1 = run_checks(in_lines, in_names, p1, copy_names, side_text, built)
    named = any(victim[4] in x for x in r1)
    rep.append("PLANT 1 (the scope row of line %d, on the axis %s of the rule %s, dropped): %s" % (victim[0], victim[3], victim[4], "red, the read-back names the rule" if (not g1 and named) else "STAYS GREEN OR NAMES NOTHING"))
    rep += ["    " + x for x in r1 if x.startswith("(i) ") or x.startswith("      ")][:3]
    ok = ok and (not g1) and named
    # PLANT 2: one row inserted before the candidate's last row
    p2 = copy_lines[:n - 1] + [built["lines"][0]] + copy_lines[n - 1:]
    g2, r2 = run_checks(in_lines, in_names, p2, copy_names, side_text, built)
    named2 = any(ROW_BEFORE_END in x for x in r2)
    rep.append("PLANT 2 (one row inserted before the candidate's last row): %s" % ("red, refused by name %s" % ROW_BEFORE_END if (not g2 and named2) else "STAYS GREEN OR NAMES NOTHING"))
    rep += ["    " + x for x in r2 if x.startswith("(ii)")]
    ok = ok and (not g2) and named2
    # PLANT 3: a deny row (a name that says deny, born by one more row)
    new_id = lf.id_text(len(copy_lines) + 1)
    p3 = copy_lines + ["%s %s %s _ %s %s %s %s\n" % (built["hmap"][FOUNDER], built["hmap"][BIRTH], new_id, built["hmap"][SEAL], built["t3"], built["t3"], built["t3"])]
    p3n = copy_names + [(new_id, "deny-outbound")]
    g3, r3 = run_checks(in_lines, in_names, p3, p3n, side_text, built)
    named3 = any(DENY_IN_ROW in x for x in r3)
    rep.append("PLANT 3 (a deny row added): %s" % ("red, refused by name %s" % DENY_IN_ROW if (not g3 and named3) else "STAYS GREEN OR NAMES NOTHING"))
    rep += ["    " + x for x in r3 if x.startswith("(iii)")]
    ok = ok and (not g3) and named3
    # PLANT 4: a decide row added to an asserted rule (mtr :9579 (1)); the read-back names the rule
    asserted = next((r for r, (fm, _d, _w) in built["forms"].items() if fm == ASSERTED and r in built["born"]), None)
    if asserted is not None:
        names_by = dict((nm, i) for i, nm in copy_names)
        rid = names_by[asserted]
        p4 = copy_lines + ["%s %s %s %s %s %s %s %s\n" % (built["hmap"][FOUNDER], built["hmap"][APPROVE], rid, rid, built["hmap"][SEAL], built["t3"], built["t3"], built["t3"])]
        g4, r4 = run_checks(in_lines, in_names, p4, copy_names, side_text, built)
        named4 = any(("asserted rule " + asserted) in x for x in r4)
        rep.append("PLANT 4 (a decide row added to the asserted rule %s): %s" % (asserted, "red, the read-back names the rule" if (not g4 and named4) else "STAYS GREEN OR NAMES NOTHING"))
        rep += ["    " + x for x in r4 if x.startswith("      ")][:1]
        ok = ok and (not g4) and named4
    # PLANT 6 and 7 (mtr :9617): a law-only class or thing born by the creator; a law-only thing born after the first row that names it (an operation born after its first naming draft is the same check, tested in the crafted case)
    ent, lay = built["entries"], built["layer"]
    cand = []
    for i, e in enumerate(ent):
        nmx = e[3]
        if lay[i] == "y" and e[1] == BIRTH and e[0] == OWNER and built["born"].get(nmx) == built["base_n"] + i + 1 and not nmx.startswith("RGN.") and nmx not in built["rules"] and nmx in built["decl_names"]:
            own = lambda e2: (e2[1] == rs.REGION and e2[4] == nmx) or (e2[1] == rs.HOLDS and e2[3] == nmx and e2[4] == rs.region_name(e2[2], nmx)) or (e2[1] == REL and e2[3] == nmx and isinstance(e2[4], tuple) and e2[4][1] == VALUE_WORD)          # R1: the class's own value link is its own row, as its region and holds rows are
            flat = lambda e2: (e2[1], e2[2], e2[5]) + (tuple(e2[4]) if isinstance(e2[4], tuple) else (e2[4],))
            later = [j for j in range(i + 1, len(ent)) if not own(ent[j]) and (nmx in flat(ent[j]) or ent[j][3] == nmx)]
            only_owner = later and all(ent[j][0] == OWNER for j in later)
            if only_owner:
                cand.append((i, nmx, later[0]))
    if cand:
        i, nmx, j = cand[0]
        p6 = list(copy_lines)
        q = p6[n + i].split(" ")
        q[0], q[4] = built["hmap"][FOUNDER], built["hmap"][SEAL]
        p6[n + i] = " ".join(q)
        g6, r6 = run_checks(in_lines, in_names, p6, copy_names, side_text, built)
        named6 = any(LAW_ONLY_BORN_BY_CREATOR in x and nmx in x for x in r6)
        rep.append("PLANT 6 (the law-only %s born by the creator): %s" % (nmx, "red, refused by name %s" % LAW_ONLY_BORN_BY_CREATOR if (not g6 and named6) else "STAYS GREEN OR NAMES NOTHING"))
        ok = ok and (not g6) and named6
        p7 = list(copy_lines)
        p7[n + i], p7[n + j] = p7[n + j], p7[n + i]
        g7, r7 = run_checks(in_lines, in_names, p7, copy_names, side_text, built)
        named7 = any(BORN_AFTER_USE in x for x in r7)
        rep.append("PLANT 7 (the law-only %s born after the first row that names it, line %d): %s" % (nmx, n + j + 1, "red, refused by name %s" % BORN_AFTER_USE if (not g7 and named7) else "STAYS GREEN OR NAMES NOTHING"))
        ok = ok and (not g7) and named7
    # PLANT 5: a founding grant decided by the old decider (PC_RUNTIME) in place of the owner, refused by name
    granted = next((r for r, (fm, _d, _w) in built["forms"].items() if fm == DECIDED and r in built["born"]), None)
    if granted is not None:
        names_by = dict((nm, i) for i, nm in copy_names)
        rid, appr, founder, owner = names_by[granted], built["hmap"][APPROVE], built["hmap"][FOUNDER], built["hmap"][OWNER]
        p5 = list(copy_lines)
        for k in range(n, len(p5)):
            q = p5[k].split(" ")
            if q[0] == owner and q[1] == appr and q[2] == rid:
                q[0] = founder
                p5[k] = " ".join(q)
                break
        g5, r5 = run_checks(in_lines, in_names, p5, copy_names, side_text, built)
        named5 = any(DECIDER_NOT_OWNER in x and granted in x for x in r5)
        rep.append("PLANT 5 (the founding grant %s decided by PC_RUNTIME): %s" % (granted, "red, refused by name %s" % DECIDER_NOT_OWNER if (not g5 and named5) else "STAYS GREEN OR NAMES NOTHING"))
        rep += ["    " + x for x in r5 if x.startswith("(v)")]
        ok = ok and (not g5) and named5
    return ok, rep


# ---------------------------------------------------------------------------------------------------------------------------------- the files

def tsv(head, rows):
    return "\t".join(head) + "\n" + "".join("\t".join(str(c) for c in r) + "\n" for r in rows)


def read_back_text(built, copy_lines, copy_names, picks):
    """READ-BACK.txt: for each picked rule, its birth row with its form and its region rows as the copy holds them, and the side file's rows beside them."""
    nm = dict(copy_names)
    out = []

    def show(k):
        head = copy_lines[k - 1].split("\t", 1)[0].rstrip("\n").split(" ")
        act, _, det = head[1].partition(":")
        return "line %d: %s | %s%s | %s | %s | cites %s" % (k, nm.get(head[0], head[0]), nm.get(act, act), (":" + nm.get(det, det)) if det else "", nm.get(head[2], head[2]),
                                                          "_" if head[3] == "_" else nm.get(head[3], head[3]), nm.get(head[4], head[4]))

    start = built["base_n"]
    dec = decode_rows(copy_lines, copy_names, start)
    for (title, rule) in picks:
        fm, dec_by, why = built["forms"][rule]
        out.append("=== %s: %s" % (title, rule))
        out.append("old row %s, family %s; form %s%s; %s" % (built["rules"][rule][0], built["rules"][rule][1], fm, (", decided by " + dec_by) if dec_by else "", why))
        held = built["hmap"].get(rule)
        if held:
            out.append("birth row: held, the old record's row at line %d (%s)" % (BR.alias_position(held), copy_lines[BR.alias_position(held) - 1].split("\t", 1)[0].rstrip("\n")))
        mine = [d for d in dec if (d[4] == rule and d[2] not in (rs.HOLDS, rs.REGION)) or (d[5] == rule and d[2] in (rar.NARROWS,))]
        member_rows = [d for d in dec if d[4] == rule and d[2] == rs.HOLDS]
        for d in mine:
            out.append("  " + show(d[0]))
        if fm == DRAFTED:
            out.append("A DRAFT: born by its draft row, listed in DRAFTS.tsv, no decision row (mtr :9587 (2) c)")
        if fm == ASSERTED:
            ends, last, other = [], None, False
            for d in sorted((x for x in mine if x[4] == rule and x[2] in (rar.SCOPE, rar.OUTCOME, rar.CITE, rar.NARROWS)), key=lambda x: x[0]):
                if d[2] == rar.SCOPE and other:
                    ends.append(last)
                    other = False
                other = other or d[2] != rar.SCOPE
                last = d[0]
            ends.append(last)
            out.append("NO DECIDE ROW (an asserted rule is never decided by an act, design/79 section 4 step 4; mtr :9579 (1)): its in-force row is its assertion, the last row of each run of its region rows: line(s) %s" % ", ".join(str(x) for x in ends))
        out.append("  (%d holds rows name it as a member of a class or a thing's region; read back with the classes)" % len(member_rows))
        for d in dec:
            if d[2] == rar.NARROWS and d[4] == rule:        # NOTE[RG1] the narrowing's rows are read against the row it narrows: its first scope row stands after the narrowed rule's retirement row
                first = min(x[0] for x in dec if x[4] == rule and x[2] == rar.SCOPE)
                ret = [x[0] for x in dec if x[4] == d[5] and x[2] == RETIRE]
                out.append("NARROWING: %s narrows %s; its first scope row is line %d, the row it narrows is retired at line %s: %s" % (rule, d[5], first, ret[0] if ret else "none", "after" if ret and first > ret[0] else "NOT AFTER"))
        out.append("the side file's rows of the rule:")
        for kind, a, b_, c, d, ln in built["side"]:
            if a == rule and kind in ("rule", "scope", "outcome", "cite", "narrows", "decide", "retire"):
                out.append("  side line %d: %s\t%s\t%s\t%s" % (ln, kind, a, b_, c))
        out.append("")
    return "\n".join(out) + "\n"


def write_copy(d, out, built, in_lines, in_names):
    os.makedirs(out, exist_ok=True)
    with open(os.path.join(out, "candidate-founding.lines"), "w", encoding="utf-8", newline="") as fh:
        fh.write("".join(in_lines) + "".join(built["lines"]))
    with open(os.path.join(out, "candidate-names.tsv"), "w", encoding="utf-8", newline="") as fh:
        fh.write("".join("%s\t%s\n" % x for x in in_names) + "".join("%s\t%s\n" % x for x in built["names"]))
    if os.path.isdir(os.path.join(d, "blobs")) and not os.path.exists(os.path.join(out, "blobs")):
        shutil.copytree(os.path.join(d, "blobs"), os.path.join(out, "blobs"))
    with open(os.path.join(out, "RG1-ROWS.lines"), "w", encoding="utf-8", newline="") as fh:
        fh.write("".join(built["lines"]))
    with open(os.path.join(out, "RG1-NAMES.tsv"), "w", encoding="utf-8", newline="") as fh:
        fh.write("".join("%s\t%s\n" % x for x in built["names"]))
    with open(os.path.join(out, "BIRTH-KEY.tsv"), "w", encoding="utf-8", newline="") as fh:
        fh.write(tsv(("rule", "old_row", "family", "form", "actor", "cites", "birth", "flag", "why"), built["key"]))
    with open(os.path.join(out, "RESOLVE.tsv"), "w", encoding="utf-8", newline="") as fh:
        fh.write(tsv(("name", "how", "held_ids", "taken"), built["resolved"]))
    with open(os.path.join(out, "DEPARTURE.tsv"), "w", encoding="utf-8", newline="") as fh:       # NOTE[RG1] design/81 section 7: the move of the decider from the old record's PC_RUNTIME to the owner, one line per rule
        fh.write(tsv(("rule", "old_row", "family", "old_decider", "new_decider", "decision_rows"), built["departure"]))
    with open(os.path.join(out, "DRAFTS.tsv"), "w", encoding="utf-8", newline="") as fh:
        fh.write(tsv(("rule", "old_row", "family", "old_decider", "why_it_stays_a_draft"), built["drafts"]))
    with open(os.path.join(out, "PACK-LINKS.tsv"), "w", encoding="utf-8", newline="") as fh:       # NOTE[RG1] mtr :9617 (c): the founding pack's packs each owe a nesting link to the root as an install-time z row (archi :9610 (2)), written here beside the end of the creator's rows and listed
        base = built["base_n"]
        rows_ = []
        for k, (actor, act, detail, obj, tgt, cite) in enumerate(built["entries"]):
            if act == REL and actor == FOUNDER and isinstance(tgt, tuple) and tgt[1] == NS and (obj, tgt[0]) in [(a, c) for (a, _r, c) in built["pack_links"]]:
                rows_.append((obj, tgt[0], base + k + 1, "z, the creator's: CREATE-RELATIONSHIP with the NS detail"))
        fh.write(tsv(("pack", "world", "line", "layer"), rows_) + "".join("%s\t%s\tNOT HELD BY THE CANDIDATE: no link written\t-\n" % (a, c) for (a, _r, c) in built["pack_unheld"]))
    with open(os.path.join(out, "LAYERS.tsv"), "w", encoding="utf-8", newline="") as fh:
        lc = {}
        for k, (actor, act, detail, obj, tgt, cite) in enumerate(built["entries"]):
            birth = built["born"].get(obj) == built["base_n"] + k + 1
            key_ = (built["layer"][k], actor, "birth row" if birth else "other row")
            lc[key_] = lc.get(key_, 0) + 1
        fh.write(tsv(("layer", "actor", "kind_of_row", "rows"), sorted((a, b_, c, v) for (a, b_, c), v in lc.items())))
    counts = {}
    for (actor, act, detail, obj, tgt, cite) in built["entries"]:
        k = (act, "yes" if detail is not None else "no", actor, cite)
        counts[k] = counts.get(k, 0) + 1
    with open(os.path.join(out, "ACTS.tsv"), "w", encoding="utf-8", newline="") as fh:       # NOTE[RG1] the act words of the added rows with their counts: the names a row checker recognises the rows by
        fh.write(tsv(("act", "axis_detail", "actor", "cites", "rows"), sorted(((k[0], k[1], k[2], k[3], v) for k, v in counts.items()), key=lambda r: (-r[4], r[0]))))


def main(argv):
    args = list(argv)
    d = out = None
    side_path, pack_path, do_plants = rar.SIDE_PATH, rar.PACK_PATH, False
    try:
        while args:
            a = args.pop(0)
            if a == "--out":
                out = args.pop(0)
            elif a == "--side":
                side_path = args.pop(0)
            elif a == "--pack":
                pack_path = args.pop(0)
            elif a == "--plants":
                do_plants = True
            elif d is None and not a.startswith("--"):
                d = a
            else:
                raise IndexError(a)
    except IndexError:
        print(__doc__)
        return 3
    if d is None or out is None:
        print(__doc__)
        return 3
    try:
        in_lines, in_names = read_candidate(d)
        with open(side_path, encoding="utf-8") as fh:
            side_text = fh.read()
        with open(pack_path, encoding="utf-8") as fh:
            pack = json.load(fh)
        built = build(in_lines, in_names, side_text, pack)
        built2 = build(in_lines, in_names, side_text, pack)
    except (OSError, ValueError, rar.RulesRefused, BornRefused, lf.LineFormRefused) as e:
        print("cannot run: %s" % e)
        return 2
    write_copy(d, out, built, in_lines, in_names)
    copy_lines, copy_names = read_candidate(out)
    ok, rep = run_checks(in_lines, in_names, copy_lines, copy_names, side_text, built)
    same = built["lines"] == built2["lines"] and built["names"] == built2["names"]
    rep.append("(iv) TWO RUNS BYTE-EQUAL %s: %d rows, %d names" % ("yes" if same else "NO", len(built["lines"]), len(built["names"])))
    ok = ok and same
    if do_plants:
        pok, prep = plants(in_lines, in_names, built, side_text)
        rep += prep
        ok = ok and pok
    forms = {}
    for r, (fm, _dec, _w) in built["forms"].items():
        forms[fm] = forms.get(fm, 0) + 1
    count = ["input candidate: %d rows, %d names (sha256 %s)" % (len(in_lines), len(in_names), hashlib.sha256("".join(in_lines).encode("utf-8")).hexdigest()),
             "added: %d rows, %d names (%d births of names, %d regions born by their region rows, %d rows of the side file's rows: holds, link, scope, outcome, cite, narrows, decide, retire)" % (
                 len(built["lines"]), len(built["names"]), len(built["born"]) - sum(1 for n in built["born"] if n.startswith("RGN.")), sum(1 for n in built["born"] if n.startswith("RGN.")),
                 len(built["lines"]) - len(built["born"])),
             "rules: %d (%s); held in the candidate already: %d; resolved to held things: %d names" % (len(built["rules"]), ", ".join("%s %d" % kv for kv in sorted(forms.items())), sum(1 for r in built["rules"] if r in built["hmap"]), len(built["hmap"]))]
    for ln, kind, a, b_ in built["repeats"]:
        count.append("the side file declares %s %s on the axis %s a second time (side line %d): its region is born once, the repeat skipped" % (kind, a, b_, ln))
    with open(os.path.join(out, "COUNT.txt"), "w", encoding="utf-8", newline="") as fh:
        fh.write("\n".join(count) + "\n")
    with open(os.path.join(out, "CHECKS.txt"), "w", encoding="utf-8", newline="") as fh:
        fh.write("\n".join(rep) + "\n")
    picks = [("a constitutional rule", "SYS-RECORD"), ("the openness grant's region for one operation and one actor class", "GRANT/SESSION-OPEN/human"), ("the rule-making region with its later rows (the bounds)", "RULE-MAKING/DECIDE-DRAFT"),
             ("a draft that stays a draft", "DRAFT/wide-sight")]
    picks = [p for p in picks if p[1] in built["rules"]]
    with open(os.path.join(out, "READ-BACK.txt"), "w", encoding="utf-8", newline="") as fh:
        fh.write(read_back_text(built, copy_lines, copy_names, picks))
    with open(os.path.join(out, "INPUTS.txt"), "w", encoding="utf-8", newline="") as fh:
        fh.write("%s  candidate-founding.lines (input)\n%s  candidate-names.tsv (input)\n%s  side file %s\n%s  pack %s\n%s  tools/constitution/rules_as_regions.py\n" % (
            sha256_file(os.path.join(d, "candidate-founding.lines")), sha256_file(os.path.join(d, "candidate-names.tsv")), sha256_file(side_path), os.path.relpath(side_path, REPO),
            sha256_file(pack_path), os.path.relpath(pack_path, REPO), sha256_file(os.path.join(REPO, "tools", "constitution", "rules_as_regions.py"))))
    print("\n".join(count + rep))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
