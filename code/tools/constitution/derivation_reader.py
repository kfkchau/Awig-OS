#!/usr/bin/env python3
# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: build-tooling · OS-architecture vocabulary (a standard-library reader that tells the value of a check axis of an act at its line by running, over the act rows of the record that stand below the line, the derivations that the
# record's own rows compose for the check's kind; it opens no file, writes no row, stores no value and names no check kind, no operation and no value outside the lists the record's slot rows hold).
# NON-GOAL: no offensive capability.
# Validate by reading and by running its module. Full declaration: SCOPE-STATEMENT.md. · SPDX-License-Identifier: GPL-3.0-or-later · Copyright (C) Kelvin Chau · see LICENSE and LICENSING.md
"""derivation_reader.py - THE EVALUATOR READS THE DERIVATIONS (AWIG-SW6E BUILD 5B-2; archi's marks [A1] to [A4] and rules R1 to R9 of the wiring form, mtr's mark [M1]).

    read_axes(record, op, obj, at, tgt, details, actor, only, why)  ->  {axis: 'passes' | 'fails'}      the axes of op that this reader reads, each at the line `at`; `why` (a dict) collects {axis: the cause of an axis left unread}

THE ROWS IT READS (BUILD 5B-1L): for each check kind, links by the word `uses` to levels of the derivations with one composition-order row each; on each link the wiring details (a slot attribute and its value); for each slot at a level a thing slot:<attribute> with a
slot-of link to that level, its arity, its forms and the closed list of its constants. The reader holds NO LIST of kinds: a kind is a thing that has such links. What it holds is the MEANING of the derivations (what LOCATE does, what COUNT does) and the words of the form.
THE DETAILS' THREE FORMS: a value that starts with the form's word for an act input names the check parameter whose own value names the act input (form I); a value in the slot's closed list (or a value that matches a pattern of it) is a constant (form C); any other value, where
the slot lays form P, names a check parameter whose own value fills the slot (form P).
THE RULES: R1 a detail whose slot has no thing at its level, or whose constant is no value of the slot's list, or whose slot or constant the code has no meaning for, leaves the kind UNREAD and named (never a guessed value). R2 a form P detail whose check parameter is absent in an
instance leaves that instance UNREAD (the record holds no mark that a slot is optional: ruled by mgr, Q1). R3 an absent act input: the slot's own absent-input answer where laid, else the relation is asked with no value (no value is no member, is not equal, is not present, matches no row).
R6/R9 an absent act input that the operation's own rows default has that default before any slot is filled (the acting actor where the default is the actor's word). R7 every derivation reads the rows in the record's order. A reading that needs the acting actor is UNREAD where none is handed.
NOTE[SW6E-P5B] THE SEVEN RULES OF ARCHI'S ROWS OF 12 DEC (board :13540, :13541): R15 a kind may use a level twice, the second use named with its number after a dot (MATCH.2: the derivation is the name before the dot, and a match that holds leaves the reading to the next level); R16 a level that refuses may bear slot-cite, the check parameter whose value is the law
cited when THAT level refuses (read_axes hands it to the form by `cites`); R17 several fields compared against as many values, in order (LOC, SEL); R18 a LOC row that a live member names by its line is no candidate (slot-row-excluded-by the-live-members); R19 LIVE with slot-close-order any-order: a close closes its key wherever it stands; R20 MATCH takes a part of a text
(slot-side-a-part) and the things of the class that a prefix word names (slot-prefix-word, slot-prefix-class, the-things-of-the-prefix-class: the member reading of the record); R21 the level WALK over the tree that the rows of one act word state (the-nodes, the-walk). THE STREAM of an action (the old gate's record stream: an unbind's row stands in the bind's stream) is read from the operations' own
definition rows (STREAM_ATTR on the object of a CREATE-OP row), so the latest row of a stream can be the row that ends a binding.
NOTE[SW6E-P5C] ARCHI'S MARK [A4] (board :13557, :13558): A FIELD THAT A ROW'S OPERATION DERIVES IS COMPUTED HERE, at the read, from the row's inputs and the operation's own derivation rows (derived_field: a copy of an input, a template with its placeholders filled; never laid a second time, never typed); THE RULES IN FORCE of the levels LPK and SEL are the record's own reading of the rows whose operation makes a rule
(it declares or derives rule_id) less the retired (rules_in_force); a rule whose key or identity cannot be read leaves the kind UNREAD (the closed side): 'no rule bears the key' is answered only where every rule in force could be read. A word that an act's input carries and no birth row holds is a LABEL (archi's R22, tools/refound/lift.py free_words): the readers name it as the word it is, the asked act's own births included (names).
THE ACT ROWS: a row without a detail starts an act; a row with a detail joins the latest act of its actor, action, object and target (or starts one); an act's fields are its object and target by the operation's roles and the details of its rows (a detail stands on the action (a K2 input, design/87 ADDENDUM 3), the object or the target), each with the line of the row that held it:
a field counts below a line only when its row stands below it. ONE INDEX is grown with the record (per action: the rows; per action and field: the acts by value), kept per record and extended from the nearest earlier record that is a prefix of this one.
"""
import sys

sys.dont_write_bytecode = True

import bisect
import operator
import re

if not __package__:                    # run by its path: the repository root on the path, the package named and imported
    import os
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
    __package__ = "tools.constitution"
    __import__(__package__)
from . import loop

line_form = loop.line_form
PASSES, FAILS = "passes", "fails"
AXIS_PREFIX = loop.SITUATION
USES, COMPOSE, SLOT_OF = "uses", "compose", "slot-of"          # the words of the band's links
ORDER_ATTR, ARITY_ATTR, FORM_ATTR, VALUE_ATTR = "composition-order", "slot-arity", "slot-form", "slot-value"
SLOT_FAMILY, SLOT_THING = "slot-", "slot:"          # the attribute family of a wiring detail, and the thing that carries its slot (one function ties them: slot_thing)
INPUT_PREFIX = "input-named-by-"
FORM_I, FORM_P, FORM_C = "I", "P", "C"
ARITY_ONE, ARITY_MANY, ARITY_JOINED = "arity-one", "arity-many", "arity-joined"          # NOTE[SW6E-P5A] archi's draft 2 (:13496): the third value of the one-or-many column; the details of a joined slot make ONE text (R11)
PATTERNS = (("payload-field", "payload-"), ("literal-text", "literal:"), ("act-operation", "act:"), ("class-kind", "class:"))          # (the list's token, the prefix of a value that the token stands for)
OBJECT_WORD, TARGET_WORD = "object", "target"          # the words of the definition rows that name an operation's object and target inputs
MESSAGE_PARAM = "message"
ACTOR_REF = "$actor"          # NOTE[SW6E-B5C] the word of a map row's value that is the acting actor (the old definition's $actor)
ACTOR_DEFAULT = "actor"          # the founding's own word of a default that is the acting actor (the old definition's $actor)
FALSE_WORDS = frozenset(("", "0", "no", "false", "none", "null"))          # a value that reads not true (the old code's truth test of a field: absent, false, empty, zero)
OPERATORS = {">": operator.gt, ">=": operator.ge, "<": operator.lt, "<=": operator.le, "==": operator.eq, "!=": operator.ne}          # the closed list of the ordering (opdefs.py _FOLD_OPERATORS)
OPERATOR_WORDS = {"exceeds": ">", "at-least": ">=", "below": "<", "at-most": "<=", "equals": "==", "differs": "!="}          # NOTE[SW6E-P5A] the six operators spelled as words, for the rows that the band lays with a constant: a name with an angle bracket or a mark of negation breaks the readers of the band's lines (BUILD 5B-1L third cut) and the form refuses a mark in a name
DERIVATIONS = ("LOC", "SEL", "LPK", "LIVE", "CNT", "ORD", "MATCH", "WALK")          # the derivations this reader runs; a level outside it leaves its kind unread; NOTE[SW6E-P5B] WALK is archi's new level (R21)
LEVEL_SEP = "."          # NOTE[SW6E-P5B] R15: a kind may use one level more than once: the second use is the level's name with its number after a dot (MATCH.2); the derivation is the name before the dot
STREAM_ATTR = "record_stream"          # NOTE[SW6E-P5B] the attribute (a detail on the object of an operation's CREATE-OP row) that names the stream an operation's rows land in: the old gate indexed UNBIND's rows under BIND-DEVICE (opdefs.py RECORD_STREAM)
ACT_PREFIX, FIELD_PREFIX, LITERAL_PREFIX, CLASS_PREFIX = "act:", "payload-", "literal:", "class:"
RULE_FIELD, RETIRE_ACT = "rule_id", "RETIRE-RULE"          # NOTE[SW6E-P5C] [A4] THE RULES IN FORCE: the word by which the old fold recognises a row of a rule (views.py:562, active_rules) and the act word that ends one (views.py:542, RULE_RETIRE_ACTION); an operation that declares or derives the first makes rules
DERIVE_ROOT, TPL_END, COPY_ATTR = "definition.payload_derive.", ".tpl", "copied_to"          # NOTE[SW6E-P5C] [A4] THE OPERATION'S OWN DERIVATION ROWS as the chain lays them (table_gen part five and part B): a template with a placeholder is the detail definition.payload_derive.<field>.tpl on the operation's CREATE-OP row; a copy of an input is the parameter row copied_to (object the operation, target the input, value the field)
PLACEHOLDER = re.compile(r"\{([^{}]+)\}")          # NOTE[SW6E-P5B] the prefixes of the constants that the closed lists stand for (PATTERNS)


def deriv(level):
    """NOTE[SW6E-P5B] R15: the derivation of a level word: MATCH.2 is the second use of MATCH"""
    return level.split(LEVEL_SEP, 1)[0]


def plain(v):
    """NOTE[SW6E-P5B] the name that a constant of a closed list stands for: act:DISPUTE is the act word DISPUTE, payload-ref_seq is the field ref_seq; any other value is its own name"""
    v = base(v)
    return v[len(ACT_PREFIX):] if v.startswith(ACT_PREFIX) else (v[len(FIELD_PREFIX):] if v.startswith(FIELD_PREFIX) else v)

# THE MEANING THE CODE HAS FOR EACH SLOT OF EACH DERIVATION: the constants it can run (a trailing * stands for a pattern of the closed list); forms are the record's. A laid constant outside it leaves the kind unread, named.
MEANS = {
    "LOC": {"slot-action": ("all-actions", "act:*"), "slot-field-compared": ("envelope-object", "envelope-seq", "envelope-actor", "payload-*"), "slot-value-sought": ("the-acting-actor",), "slot-pick": ("any", "earliest", "latest", "by-seq"),
            "slot-field-read": ("no-field-read", "envelope-actor", "payload-*"), "slot-not-found": ("pass", "closed-refuse"), "slot-not-found-by": (), "slot-not-found-pass-value": ("literal:*",),
            "slot-unresolved-read": ("pass", "closed-refuse"), "slot-absent-input": ("pass", "closed-refuse"),
            "slot-row-excluded-by": ("the-live-members",), "slot-cite": ()},          # NOTE[SW6E-P5B] R18 (the rows that a live member names are no candidate), R16 (the law cited when this level refuses)
    "SEL": {"slot-rows": ("rules-in-force",), "slot-field-compared": ("payload-*",), "slot-value-sought": ("the-acting-actor",), "slot-field-true": ("payload-*",), "slot-absent-input": ("pass", "closed-refuse")},
    "LPK": {"slot-rows": ("rules-in-force",), "slot-field-compared": ("payload-*",), "slot-value-sought": (), "slot-field-read": ("payload-*",), "slot-not-found": ("pass", "refuse"), "slot-absent-input": ("pass", "refuse")},          # NOTE[SW6E-P5A] the ceiling's rows (archi :13479, :13480): the bound is the value of the latest row in force that bears the key
    "LIVE": {"slot-open-action": ("act:*",), "slot-close-action": ("act:*",), "slot-key-fields": ("payload-*",), "slot-close-key-fields": (), "slot-close-actor-field": (), "slot-open-scope-field": (), "slot-open-scope-value": (), "slot-member-value-field": (), "slot-asked-act": ("counted", "not-counted"), "slot-asked-act-value": (),
             "slot-close-order": ("in-order", "any-order")},          # NOTE[SW6E-P5B] the form C of the three slots (archi :13539) and R19
    "CNT": {"slot-adds-action": (), "slot-removes-action": (), "slot-key-field": (), "slot-scope": (), "slot-measure": ("count",)},
    "ORD": {"slot-operand": ("the-count", "the-sum-of-the-live-values"), "slot-operand-path": (), "slot-operator": tuple(OPERATORS) + tuple(OPERATOR_WORDS), "slot-bound": ("the-read",), "slot-polarity": ("refuse-on-match", "refuse-on-no-match")},          # NOTE[SW6E-P5A] the form I of the operand (an act input against a bound: archi's kind input_bound, R10) and the form C of the operator and the bound
    "WALK": {"slot-node-action": ("the-checks-own-operation",), "slot-node-parent-field": (), "slot-root": ("the-root-world",), "slot-from": ()},          # NOTE[SW6E-P5B] R21: the tree that the rows of one act word state
    "MATCH": {"slot-side-a": ("the-read", "the-found", "the-acting-actor", "the-selected", "the-acts-object", "literal:*"), "slot-side-b": ("the-live-members", "the-acting-actor", "the-things-of-the-prefix-class", "the-walk", "the-nodes", "literal:*"), "slot-member-field": ("payload-*",),
              "slot-side-a-part": ("whole", "before-first-colon", "after-first-colon"), "slot-prefix-word": ("literal:*",), "slot-prefix-class": ("class:*",), "slot-cite": (),          # NOTE[SW6E-P5B] R20, R16
              "slot-relation": ("equal", "not-equal", "member", "member-on-named-fields", "present", "is-true"), "slot-quantifier": ("some-member",), "slot-polarity": ("refuse-on-match", "refuse-on-no-match"), "slot-polarity-by": (),
              "slot-polarity-no-match-value": ("literal:*",)},
}
# THE SLOTS A DERIVATION CANNOT RUN WITHOUT: a kind whose composition lays a level without one of them is UNREAD (a detail taken out is never made up by a default). The others are alternatives or options by the derivation's own meaning.
REQUIRED = {
    "LOC": ("slot-action", "slot-field-compared", "slot-value-sought", "slot-pick", "slot-field-read"),
    "SEL": ("slot-rows", "slot-field-compared", "slot-value-sought"),
    "LPK": ("slot-rows",),          # the new LPK slots are options: a kind that lays slot-rows alone keeps its reading (the rules in force, as before)
    "LIVE": ("slot-open-action", "slot-close-action", "slot-key-fields"),
    "CNT": ("slot-adds-action", "slot-key-field", "slot-scope", "slot-measure"),
    "ORD": ("slot-operand", "slot-operator", "slot-bound", "slot-polarity"),
    "MATCH": ("slot-side-a", "slot-relation"),
    "WALK": ("slot-node-action", "slot-node-parent-field", "slot-root", "slot-from"),
}
_BANDS, _DEFS, _ROLES, _DEFAULTS, _INDEXES = [], [], [], {}, []


def _kept(cache, links, tag, relevant):
    """the value kept for a link list: the same list, else the nearest earlier list that is its prefix when no link laid after it is `relevant` to the value (a record grown by acts keeps the band and the definitions it had); None where there is none"""
    for ent in cache:
        if ent[3] == tag and ent[1] == len(links) and (ent[0] is links or ent[0] == links):
            return ent[2]
    for ent in cache:
        n = ent[1]
        if ent[3] == tag and n < len(links) and links[:n] == ent[0] and not any(relevant(lk) for lk in links[n:]):
            cache.insert(0, (links, len(links), ent[2], tag))
            del cache[6:]
            return ent[2]
    return None


def _keep(cache, links, tag, value):
    cache.insert(0, (links, len(links), value, tag))
    del cache[6:]
    return value


class Unread(Exception):
    """an axis or a kind that the reader leaves without a value, with its cause (never a guessed value)"""


class _Absent(object):
    def __repr__(self):
        return "ABSENT"

    def __bool__(self):
        return False


ABSENT = _Absent()          # no value: an absent act input, a field no row holds, a path that does not resolve


def base(name):
    """a name without the disambiguation the record's table adds to it (role#z.3Pv is the input role)"""
    return name.split("#", 1)[0] if isinstance(name, str) else name


def slot_thing(attribute):
    """THE ONE SPELLING RULE tying a detail's attribute to its slot's thing: the thing is `slot:` and the attribute's name (archi's pin, board :13296)"""
    return SLOT_THING + attribute


def axis_name(op, n, kind):
    """the name the generator gives the axis of check number n (1-based) of an operation: sit.<OP>.<n>-<kind with a dash>"""
    return "%s%s.%d-%s" % (AXIS_PREFIX, op, n, kind.replace("_", "-"))


# ---------------------------------------------------------------------------------------------------------------------------------- THE ACTS OF A RECORD, AND THE INDEX

class Act(object):
    __slots__ = ("seq", "actor", "action", "object", "target", "fields")

    def __init__(self, seq, actor, action, obj, tgt):
        self.seq, self.actor, self.action, self.object, self.target, self.fields = seq, actor, action, obj, tgt, {}

    def get(self, field, at):
        """the value of a field of the act as the rows below the line hold it, else ABSENT"""
        f = self.fields.get(field)
        return f[0] if f is not None and f[1] < at else ABSENT


class ActStore(object):
    """the acts of ONE action, built from its rows in line order; counts[field][value] = the lines at which an act's field took that value (sorted)"""

    def __init__(self, action, roles):
        self.action, self.roles, self.acts, self.cur, self.counts, self.seqs = action, roles, [], {}, {}, []

    def set_field(self, act, name, value, pos):
        if name in act.fields:
            return
        act.fields[name] = (value, pos)
        self.counts.setdefault(name, {}).setdefault(value, []).append(pos)

    def add_row(self, pos, actor, obj, tgt, detail):
        key = (actor, obj, tgt)
        act = self.cur.get(key)
        if detail is None or act is None:
            act = Act(pos, actor, self.action, obj, tgt)
            self.acts.append(act)
            self.seqs.append(pos)
            self.cur[key] = act
            for name, roles in self.roles.items():
                if OBJECT_WORD in roles and isinstance(obj, str):
                    self.set_field(act, name, obj, pos)
                if TARGET_WORD in roles and isinstance(tgt, str):
                    self.set_field(act, name, tgt, pos)
        if detail is not None:
            self.set_field(act, detail[0], detail[1], pos)

    def count(self, field, value, at):
        """the acts whose field took the value below the line (the index; a scan of the acts gives the same)"""
        got = self.counts.get(field, {}).get(value)
        return bisect.bisect_left(got, at) if got else 0

    def act_at(self, pos):
        i = bisect.bisect_left(self.seqs, pos)
        return self.acts[i] if i < len(self.seqs) and self.seqs[i] == pos else None


class Source(object):
    """what the derivations ask of a record: acts(action), rows_by_object(value), row_at(pos), count(action, field, value, at), rules(at). Two makers: ListSource (rows given) and RecordSource (a loop.Record)."""

    def acts(self, action):
        raise NotImplementedError

    def rows_by_object(self, value):
        raise NotImplementedError

    def row_at(self, pos):
        raise NotImplementedError

    def count(self, action, field, value, at):
        return self.store(action).count(field, value, at)

    def rules(self, at):
        return []

    def declares(self, action, name):
        """whether the operation declares an input of that name: True, False, or None where this source cannot tell"""
        return None

    def actions(self):
        """the actions whose rows this source holds (NOTE[SW6E-P5A]: the LPK level looks across the operations that hold a field)"""
        raise NotImplementedError

    def in_force(self, obj, at):
        """NOTE[SW6E-P5A] whether the row of an act whose object is `obj` stands in force at the line: a row whose object is a rule of the record stands while that rule does; any other row stands always"""
        return True

    def store(self, action):
        raise NotImplementedError

    def stream(self, action, at):
        """NOTE[SW6E-P5B] the actions whose rows count as rows of `action`'s stream, `action` first: the old gate indexed an operation's rows under the stream its definition names (record_stream: UNBIND's rows stand in BIND-DEVICE's stream, so the latest row of that stream is an unbind that ends a binding). Read from the rows, never listed here."""
        return [action]

    def root(self):
        """NOTE[SW6E-P5B] R21: the record's own root world (the tree's root); None where none is declared"""
        return None

    def of_class(self, cls, name, at):
        """NOTE[SW6E-P5B] R20: whether the thing is of the class at the line (a kind class that the thing's own links reach); False where this source cannot tell"""
        return False

    def text_of(self, value):
        """NOTE[SW6E-P5C] [A4] the TEXT that a template's value stands for (a template of a derivation row is a text, or a blob whose content the record may hold): None where this source holds none (a blob's hash is no text: the template then reads UNREAD, never a guessed text)"""
        return None

    def derivation(self, op, field, at):
        """NOTE[SW6E-P5C] [A4] THE OPERATION'S OWN DERIVATION ROW of a field that its rows bear and no input gives: ('tpl', text or None) from the detail definition.payload_derive.<field>.tpl on the operation's CREATE-OP row below the line (None: the row is there and its text is not), ('copy', the input) from a copied_to row of the operation whose value is the field; None where the operation's rows hold neither. Read from the rows, never listed here."""
        name = DERIVE_ROOT + field + TPL_END
        got = None
        for a in self.store(loop.CREATE_OP_WORD).acts:
            f = a.fields.get(name)
            if f is not None and f[1] < at and a.object == op:
                got = ("tpl", self.text_of(f[0]))
        if got is not None:
            return got
        key = (op, field)
        cache = self.__dict__.setdefault("_copies", {})
        if key not in cache:
            cache[key] = None
            for a in self.store(loop.REL_NAMES[0]).acts:
                f = a.fields.get(COPY_ATTR)
                if f is not None and f[1] < at and a.object == op and landing_field(f[0]) == field and isinstance(a.target, str):
                    cache[key] = ("copy", base(a.target))
        return cache[key]

    def rule_ops(self, at):
        """NOTE[SW6E-P5C] [A4] the operations whose rows are rules: those that declare the field rule_id as an input or derive it by a template (the record's own definition rows); the act that ends a rule is among them"""
        name = DERIVE_ROOT + RULE_FIELD + TPL_END
        derived = set(a.object for a in self.store(loop.CREATE_OP_WORD).acts if a.fields.get(name) is not None and a.fields[name][1] < at)
        return [op for op in self.actions() if self.declares(op, RULE_FIELD) or op in derived]


LANDING_PREFIX = "lands-in:"          # NOTE[SW6E-P5E] the name of a label that a copy's landing row holds as its value: lands-in:<the field of the written row> (table_gen part five lays it)
BLOB_PREFIX = "blob:"          # NOTE[SW6E-P5E] the name of a blob in the record (a hash, no text); a detail's value that names a thing but not a blob is a label whose name is the text


def landing_field(v):
    """NOTE[SW6E-P5E] the field that the value of a copy's landing row names: the label lands-in:<field> is the field; any other value is read as a constant of a closed list is (plain)"""
    v = base(v)
    return v[len(LANDING_PREFIX):] if isinstance(v, str) and v.startswith(LANDING_PREFIX) else plain(v)


def label_text(value):
    """NOTE[SW6E-P5E] THE TEXT OF A LABEL-NAMED TEMPLATE: a detail's value that names a thing of the record (a str that is no RawText: a hash or a number is no name) and is no blob's name stands for its own name; any other value is no text (None: the template then reads UNREAD, never a guessed text)"""
    return base(value) if isinstance(value, str) and value and not isinstance(value, RawText) and not value.startswith(BLOB_PREFIX) else None          # base: a name that the table holds twice is written name#id for the second birth; the text is the name without it


class ListSource(Source):
    """a source over rows given as (pos, actor, action, object, target, detail or None) in line order; roles = {action: {input: {'object', 'target'}}}; rules = [object names of the rules in force]"""

    def __init__(self, rows, roles=None, rules=(), declared=None, streams=None, root=None, classes=None, texts=None):
        self.roles, self._rules, self.stores, self.rows, self.declared = roles or {}, list(rules), {}, list(rows), declared
        self.texts = texts or {}          # NOTE[SW6E-P5C] {blob name: its text}: a template that a row names by a blob
        self.streams, self._root, self.classes = streams or {}, root, classes or {}          # NOTE[SW6E-P5B] {action: [the actions that record into its stream]}, the root world, {thing: {its classes}}
        for pos, actor, action, obj, tgt, detail in self.rows:
            self.store(action).add_row(pos, actor, obj, tgt, detail)

    def store(self, action):
        st = self.stores.get(action)
        if st is None:
            st = self.stores[action] = ActStore(action, self.roles.get(action, {}))
        return st

    def acts(self, action):
        return self.store(action).acts

    def rows_by_object(self, value):
        return [Act(p, a, ac, o, t) for p, a, ac, o, t, d in self.rows if o == value]

    def row_at(self, pos):
        for p, a, ac, o, t, d in self.rows:
            if p == pos:
                return self.store(ac).act_at(pos) or Act(p, a, ac, o, t)
        return None

    def rules(self, at):
        return [Act(0, None, None, r, None) for r in self._rules]

    def declares(self, action, name):
        return None if self.declared is None else name in self.declared.get(action, ())

    def stream(self, action, at):
        return [action] + [a for a in self.streams.get(action, ()) if a != action]

    def root(self):
        return self._root

    def of_class(self, cls, name, at):
        return cls in self.classes.get(name, ())

    def text_of(self, value):
        return self.texts.get(value, value if isinstance(value, str) and value not in self.texts and not value.startswith("blob:") else None)          # NOTE[SW6E-P5C] a template given as a text is its text; a blob name has the text that the source was given for it, else none

    def actions(self):
        return sorted(self.stores)

    def in_force(self, obj, at):
        return obj not in getattr(self, "retired", ())


class _Index(object):
    """the rows of one record's line list: by action id and by object id (positions), and the stores built from them on demand; extended from an earlier record's index that is a prefix"""

    def __init__(self, lines):
        self.lines, self.n, self.by_action, self.by_object, self.stores, self.table = lines, 0, {}, {}, {}, None
        self.extend(lines, 0)

    def extend(self, lines, start):
        self.lines = lines
        for pos in range(start + 1, len(lines) + 1):
            sp = lines[pos - 1].split(" ", 3)
            if len(sp) > 2:
                self.by_action.setdefault(sp[1].split(":", 1)[0], []).append(pos)
                self.by_object.setdefault(sp[2].split(":", 1)[0], []).append(pos)
        self.n = len(lines)

    def grown(self, lines):
        """a new index for the longer line list, sharing nothing mutable with this one (a world that branches here stays as it was)"""
        new = _Index.__new__(_Index)
        new.by_action = dict((k, v[:]) for k, v in self.by_action.items())
        new.by_object = dict((k, v[:]) for k, v in self.by_object.items())
        new.stores, new.n = {}, self.n
        new.extend(lines, self.n)
        return new


def _index_of(lines, table):
    """the index of a line list over its names table, from the kept ones: the same lines over the same names, else the nearest earlier list that is its prefix over names this table keeps (grown), else built"""
    for ent in _INDEXES:
        if ent.n == len(lines) and (ent.table is table or ent.table.names == table.names) and (ent.lines is lines or ent.lines == lines):
            return ent
    best = None
    for ent in _INDEXES:
        if ent.n < len(lines) and (best is None or ent.n > best.n) and lines[:ent.n] == ent.lines and (ent.table is table or ent.table.names.items() <= table.names.items()):
            best = ent
    new = best.grown(lines) if best is not None else _Index(lines)
    new.table = table
    _INDEXES.insert(0, new)
    del _INDEXES[8:]
    return new


def _row_parts(record, pos):
    """(actor, action, object, target, detail) of the row at a line: detail = (the input's name, its value's name or text) where the row holds one"""
    row = line_form.decode_line(record.lines[pos - 1], record.table)[0]
    act, o, t = row.get("action"), row.get("object"), row.get("target")
    act_d = act          # NOTE[SW6E-P5A] design/87 ADDENDUM 3: a K2 input is the one detail of the ACTION by default; the object's and the target's details are read as before
    act = act.value if isinstance(act, line_form.Detailed) else act
    detail = None
    for d in (act_d, o, t):
        if isinstance(d, line_form.Detailed) and isinstance(d.extra, str):
            m = loop.DETAIL_RE.fullmatch(d.extra)
            name = record.id_name(m.group(1)) if m else None
            if name is not None:
                got = record.id_name(m.group(2))
                detail = (base(name), got if got is not None else RawText(m.group(2)))
                break
    return (row.get("actor"), act, o.value if isinstance(o, line_form.Detailed) else o, t.value if isinstance(t, line_form.Detailed) else t, detail)


class RecordSource(Source):
    """the source over a loop.Record, below any line (the line is asked of each derivation)"""

    def __init__(self, record):
        self.record, self.index = record, _index_of(record.lines, record.table)
        self.roles = roles_of(record)

    def store(self, action):
        ix = self.index
        st = ix.stores.get(action)
        if st is None:
            st = ix.stores[action] = [ActStore(action, self.roles.get(action, {})), 0]
        store, done = st
        try:
            ident = self.record.table.id_of(action)
        except Exception:
            ident = None
        pos = ix.by_action.get(ident, ())
        if done < len(pos):
            for p in pos[done:]:
                actor, act, o, t, d = _row_parts(self.record, p)
                if act == action:
                    store.add_row(p, actor, o, t, d)
            st[1] = len(pos)
        return store

    def acts(self, action):
        return self.store(action).acts

    def rows_by_object(self, value):
        try:
            ident = self.record.table.id_of(value)
        except Exception:
            return []
        out = []
        for p in self.index.by_object.get(ident, ()):
            actor, act, o, t, d = _row_parts(self.record, p)
            if o == value:
                out.append(Act(p, actor, act, o, t))
        return out

    def row_at(self, pos):
        if not isinstance(pos, int) or not 1 <= pos <= len(self.record.lines):
            return None
        actor, act, o, t, d = _row_parts(self.record, pos)
        return self.store(act).act_at(pos) or Act(pos, actor, act, o, t)

    def rules(self, at):
        rec = self.record
        return [Act(0, None, None, r, None) for r in rec.rules if rec.in_force(r, at)]

    def declares(self, action, name):
        return any(kind == "declare" and base(n) == name for _p, kind, n, _e in self.record.input_rows.get(action, ()))          # a row of no operation (a region or a holds row) declares no input: no field is held there

    def stream(self, action, at):
        """NOTE[SW6E-P5B] the operations whose definition row (the CREATE-OP row of the operation: a detail on its object) names `action` as its record stream, read from the rows below the line through the store of those rows"""
        st = self.store(loop.CREATE_OP_WORD)
        got = st.counts.get(STREAM_ATTR, {}).get(action)
        out = [action]
        for pos in (got[:bisect.bisect_left(got, at)] if got else ()):
            i = bisect.bisect_right(st.seqs, pos) - 1
            o = st.acts[i].object if i >= 0 else None
            if isinstance(o, str) and o not in out:
                out.append(o)
        return out

    def root(self):
        return self.record.root

    def of_class(self, cls, name, at):
        return isinstance(name, str) and cls in self.record.chain(name, None, (), at)

    def text_of(self, value):
        fn = getattr(self.record, "text_of", None)          # NOTE[SW6E-P5C] the record holds the content of a blob only where its caller hands it a reader of it (none today: a template that is a blob reads UNREAD)
        if callable(fn) and isinstance(value, str):
            return fn(value)
        return label_text(value)          # NOTE[SW6E-P5E] a template laid as a LABEL is the label's own name (the chain's one fold writes the detail as the id of a born thing, id_name gives its name back): no blob is read; a blob's name and a hash stay no text

    def actions(self):
        return sorted(a for a in self.record.input_rows if a in getattr(self.record, "table").births)

    def in_force(self, obj, at):
        rec = self.record
        return obj not in rec.rules or rec.in_force(obj, at)


def roles_of(record):
    """-> {operation: {input: {'object', 'target'}}} from the definition link rows (the words object and target); kept per record's link list"""
    links = record.links
    got = _kept(_ROLES, links, None, lambda lk: lk[2] in (OBJECT_WORD, TARGET_WORD))
    if got is not None:
        return got
    kinds = set(band(record)["kinds"])
    out = {}
    for frm, to, word in links:
        if isinstance(frm, str) and isinstance(to, str) and word in (OBJECT_WORD, TARGET_WORD) and base(to) not in kinds:
            out.setdefault(frm, {}).setdefault(base(to), set()).add(word)
    return _keep(_ROLES, links, None, out)


# ---------------------------------------------------------------------------------------------------------------------------------- THE RULES IN FORCE, AND A DERIVED FIELD (NOTE[SW6E-P5C], archi's mark [A4])

class RuleRow(object):
    """NOTE[SW6E-P5C] [A4] one rule of the rules in force: the latest row of one rule_id that no row of a retirement follows. Its fields are read from the row itself where its operation takes the field as an input, else COMPUTED at the read from the operation's own derivation rows (derived_field): never laid a second time, never typed. A field that the rows cannot give is UNREAD, never absent."""
    __slots__ = ("seq", "object", "actor", "act", "source")

    def __init__(self, source, act):
        self.source, self.act, self.seq, self.object, self.actor = source, act, act.seq, act.object, act.actor

    def get(self, field, at):
        return derived_field(self.source, self.act, field, at)


def derived_field(source, act, field, at):
    """NOTE[SW6E-P5C] [A4] (1): THE VALUE OF A FIELD OF A ROW, at the line. A field that the act carries (an input of its operation, a detail or the object) is that value. A field that the act does not carry and that the operation's own derivation rows give is COMPUTED from the row's inputs: a copy of an input is that input's value; a template is its text with each
    placeholder replaced by the value of the input it names. A template whose text the record does not hold (a blob's hash is no text), or whose input the act carries no value for, leaves the read UNREAD with its cause (never a guessed value). A field that neither the act nor a derivation gives is ABSENT."""
    v = act.get(field, at)
    if v is not ABSENT:
        return v
    d = source.derivation(act.action, field, at)
    if d is None:
        return ABSENT
    kind, x = d
    if kind == "copy":
        return act.get(x, at)
    if x is None:
        raise Unread("the operation %s derives the field %s by a template whose text the record does not hold" % (act.action, field))
    def sub(m):
        got = act.get(m.group(1), at)
        if got is ABSENT or got is None:
            raise Unread("the template of %s of the operation %s names the input %s and the act carries no value for it" % (field, act.action, m.group(1)))
        return str(got)
    return PLACEHOLDER.sub(sub, x)


def rules_in_force(source, at):
    """NOTE[SW6E-P5C] [A4] (2) THE RULES IN FORCE of the levels LPK and SEL: the record's own reading of the rows whose operation makes a rule (it declares or derives rule_id), less the retired. In the record's order: the row of a rule_id replaces an earlier row of the same rule_id (the latest wins, with its own fields), a row of the retiring act ends the rule of its rule_id, a row whose object is a
    rule of the record that is not in force at the line stands not. -> [RuleRow], by the line of each rule's latest row. A rule_id that the rows cannot give (a derived one with no text) leaves the reading UNREAD: where this reading does not stand for a row, the kind is unread, and a kind that asks 'no rule bears the key' is never answered by it."""
    rows = []
    for op in source.rule_ops(at):
        rows += [a for a in source.acts(op) if a.seq < at]
    rows.sort(key=lambda a: a.seq)
    live = {}
    for a in rows:
        rid = derived_field(source, a, RULE_FIELD, at)
        if rid is ABSENT:
            rid = ("act", a.seq)
        if a.action == RETIRE_ACT:
            live.pop(rid, None)
        elif source.in_force(a.object, at):
            live[rid] = RuleRow(source, a)
    return sorted(live.values(), key=lambda r: r.seq)


# ---------------------------------------------------------------------------------------------------------------------------------- THE DERIVATIONS (written once; driven only by the details)

def field_of(act, spec, at):
    """the value of a field spec ('envelope-object', 'envelope-seq', 'envelope-actor', 'payload-<field>') of an act"""
    if spec == "envelope-object":
        return act.object if act.object is not None else ABSENT
    if spec == "envelope-seq":
        return act.seq
    if spec == "envelope-actor":
        return act.actor if act.actor is not None else ABSENT
    return act.get(spec[len("payload-"):], at)


class RawText(str):
    """NOTE[SW6E-P5A] a detail's value text that names no thing of the record (a whole number in base62, or a hash): it equals the text it holds and may be read as a number (number_of); a value that names a thing is the thing's own name, a plain str, and is never a number"""
    __slots__ = ()


def number_of(v):
    """NOTE[SW6E-P5A] the number that a value holds: a whole number as given, or the base62 text of a RawText (the written form's own number: line_form.ALPHABET, a leading hyphen for a negative), else None (a thing's name, a hash, no value)."""
    if isinstance(v, bool):
        return None
    if isinstance(v, int):
        return v
    if not isinstance(v, RawText) or not v or v.startswith("sha256:"):
        return None
    neg = v.startswith("-")
    body = v[1:] if neg else v
    if not body or any(ch not in line_form.ALPHABET for ch in body):
        return None
    n = 0
    for ch in body:
        n = n * line_form.BASE + line_form.ALPHABET.index(ch)
    return -n if neg else n


def same(a, b):
    """equal as typed values the record holds; no value is equal to nothing; a line (a whole number) equals the text of that number"""
    if a is ABSENT or b is ABSENT or a is None or b is None:
        return False
    if isinstance(a, int) != isinstance(b, int):
        x, y = (a, b) if isinstance(a, int) else (b, a)
        return str(y).isdigit() and int(y) == x
    return a == b


def locate(source, at, action, field, value, pick, excluded=()):
    """LOC: -> (found, the picked act or None). The rows searched are the acts of `action` (or every row for all-actions); the one picked is any (the first), earliest, latest or by-seq (the one whose line is the value).
    NOTE[SW6E-P5B] R17: `field` and `value` may be lists of the same length, in order: a row matches when each compared field equals the value of the same place. The rows searched are the rows of the action's STREAM (the old gate's record stream: an unbind stands in the bind's stream), in line order.
    R18: `excluded` are lines: a row whose own line is one of them is no candidate."""
    fields = list(field) if isinstance(field, (list, tuple)) else [field]
    values = list(value) if isinstance(value, (list, tuple)) else [value]
    if len(fields) != len(values):
        raise Unread("%d fields compared against %d values" % (len(fields), len(values)))
    if any(v is ABSENT or v is None for v in values):
        return False, None
    field, value = fields[0], values[0]
    if action is None:
        if len(fields) != 1:
            raise Unread("the rows of every action are searched on one field only")
        if field == "envelope-object":
            cands = [r for r in source.rows_by_object(value) if r.seq < at]
        elif field == "envelope-seq":
            if not str(value).isdigit():
                raise Unread("the value %s is no line of the record" % (value,))
            row = source.row_at(int(value))
            cands = [row] if row is not None and row.seq < at else []
        else:
            raise Unread("the rows of every action are searched by their object or their line only")
    else:
        names = source.stream(action, at)
        cands = [a for n in names for a in source.acts(n) if a.seq < at and all(same(field_of(a, f, at), v) for f, v in zip(fields, values))]
        if len(names) > 1:
            cands.sort(key=lambda a: a.seq)
    if excluded:
        cands = [a for a in cands if a.seq not in excluded]
    if not cands:
        return False, None
    return True, (cands[-1] if pick == "latest" else cands[0])


def select(rows, at, field, value, true_fields=()):
    """SEL: the rows whose field equals the value and whose true_fields all read true, in the record's order (no reduction). NOTE[SW6E-P5B] R17: lists of fields and values, in order, as locate takes them"""
    fields = list(field) if isinstance(field, (list, tuple)) else [field]
    values = list(value) if isinstance(value, (list, tuple)) else [value]
    out = []
    for r in rows:
        if not all(same(field_of(r, f, at), v) for f, v in zip(fields, values)):
            continue
        if all(_truth(field_of(r, f, at)) for f in true_fields):
            out.append(r)
    return out


def _truth(v):
    return not (v is ABSENT or v is None or (isinstance(v, str) and v.strip().lower() in FALSE_WORDS))


def live_members(source, at, open_action, close_action, key_fields, close_key_fields=None, close_actor_field=None):
    """LIVE: the members that the opens leave and the closes do not remove, folded in line order. A member's key is the tuple of its key fields; a re-open of a key replaces it; a close removes every member that equals it on the close's key fields (the whole
    key where none is named); a close's value on the field named by close_actor_field is its actor."""
    ck = list(close_key_fields) if close_key_fields else list(key_fields)
    acts = [a for a in source.acts(open_action) if a.seq < at]
    if close_action is not None and close_action != open_action:
        acts += [a for a in source.acts(close_action) if a.seq < at]
    acts.sort(key=lambda a: a.seq)
    live = {}
    for a in acts:
        if a.action == open_action:
            live[tuple(a.get(f, at) for f in key_fields)] = a
            continue
        want = []
        for f in ck:
            want.append(a.actor if close_actor_field is not None and f == close_actor_field else a.get(f, at))
        for key in [k for k in live if all(same(k[key_fields.index(f)], w) for f, w in zip(ck, want) if f in key_fields)]:
            del live[key]
    return [(k, v) for k, v in live.items()]


def live_members_any_order(source, at, open_action, close_action, key_fields):
    """NOTE[SW6E-P5B] R19, LIVE with slot-close-order any-order: a close row closes the members of its key wherever it stands in the record below the line, before the open or after it (the old dictionary's reading, views.py _disputed_entry_seqs: the opens less the closes, as sets). A member's key is the tuple of its key fields; a re-open of a key replaces it."""
    opens = sorted((a for a in source.acts(open_action) if a.seq < at), key=lambda a: a.seq)
    closes = [tuple(a.get(f, at) for f in key_fields) for a in source.acts(close_action) if a.seq < at] if close_action is not None and close_action != open_action else []
    live = {}
    for a in opens:
        live[tuple(a.get(f, at) for f in key_fields)] = a
    return [(k, v) for k, v in live.items() if not any(len(k) == len(ck) and all(same(x, y) for x, y in zip(k, ck)) for ck in closes)]


def live_values(source, at, open_action, close_action, key_fields, scope_field=None, scope_value=None, value_field=None, asked=None):
    """NOTE[SW6E-P5A] LIVE with the slots of archi's ceiling rows (:13480; rules R12 to R14): -> {key: value}, the members that the opens leave and the closes do not remove, folded in line order (R7).
    R12: with a scope field, an open row whose scope field differs from the scope value opens no member and replaces none; a close row is read with no such filter. R13: a member's value is `value_field` of its LATEST open row; an open row with no such field has the value zero; a value that is no number leaves the instance UNREAD, named.
    R14: `asked` = (key tuple, value): the asked act folded after the record's last row as ONE open row, so a re-grant of a key replaces that key's value and is never added on top. A close names the key fields (the whole key); it frees the key whoever names it (no actor field)."""
    acts = [a for a in source.acts(open_action) if a.seq < at]
    if close_action is not None and close_action != open_action:
        acts += [a for a in source.acts(close_action) if a.seq < at]
    acts.sort(key=lambda a: a.seq)
    live = {}
    for a in acts:
        if a.action == open_action:
            if scope_field is not None and not same(a.get(scope_field, at), scope_value):
                continue
            key = tuple(a.get(f, at) for f in key_fields)
            if value_field is None:
                live[key] = 0
                continue
            v = a.get(value_field, at)
            if v is ABSENT:
                live[key] = 0
                continue
            n = number_of(v)
            if n is None:
                raise Unread("the value %r of the member's field %s is no number" % (v, value_field))
            live[key] = n
            continue
        want = tuple(a.get(f, at) for f in key_fields)
        for key in [k for k in live if all(same(x, w) for x, w in zip(k, want))]:
            del live[key]
    if asked is not None:
        live[asked[0]] = asked[1]
    return live


def count_rows(source, at, adds, removes, field, scope):
    """CNT: the acts of `adds` whose field equals the scope minus those of `removes` (none where removes is None), by the index"""
    if scope is ABSENT or scope is None:
        return 0
    return source.count(adds, field, scope, at) - (source.count(removes, field, scope, at) if removes is not None else 0)


def ordering(value, op, bound):
    """ORD: whether value op bound holds, by the closed list of operators"""
    return OPERATORS[op](value, bound)


def holds(relation, a, b, members=None):
    """MATCH: whether the relation holds of side a (a tuple of values) against side b (a tuple, or a list of tuples for member). A side with a missing element has no value: it is no member, is not equal, is not present."""
    if relation == "is-true":
        return bool(a)
    if relation == "present":
        return all(x is not ABSENT and x is not None for x in a)
    if relation == "member":
        return all(x is not ABSENT and x is not None for x in a) and tuple(a) in [tuple(m) for m in b]
    eq = len(a) == len(b) and all(same(x, y) for x, y in zip(a, b))
    return eq if relation == "equal" else not eq


# ---------------------------------------------------------------------------------------------------------------------------------- THE BAND: WHAT THE RECORD'S ROWS COMPOSE

def _pair(record, word):
    """(attribute, value) of a detail word: the attribute's id, a hyphen, the value (a name's id, else the value as written); None where the word is no such pair"""
    if not isinstance(word, str) or "-" not in word:
        return None
    head, tail = word.split("-", 1)
    attr = record.id_name(head)
    if attr is None:
        return None
    got = record.id_name(tail)
    return attr, (got if got is not None else tail)


def _pair_attr(record, word):
    pr = _pair(record, word)
    return pr[0] if pr is not None else None


def band(record):
    """-> {'kinds': {kind: {'levels': [(order, level, details [(attribute, value)])], 'compose': bool}}, 'slots': {(level, attribute): {'linked', 'arity', 'forms', 'values'}}} read from the record's links; kept per record's link list.
    A kind is any thing with a link of the word `uses` or `compose` to a level."""
    links = record.links
    got = _kept(_BANDS, links, None, lambda lk: isinstance(lk[0], str) and (lk[0].startswith(SLOT_THING) or lk[2] in (USES, COMPOSE, SLOT_OF) or _pair_attr(record, lk[2]) is not None and _pair_attr(record, lk[2]).startswith((SLOT_FAMILY, ORDER_ATTR))))
    if got is not None:
        return got
    kinds, lv, slots = {}, {}, {}
    for a, b, w in links:
        if not isinstance(a, str) or not isinstance(b, str):
            continue
        if w in (USES, COMPOSE) and not a.startswith(SLOT_THING):
            k = kinds.setdefault(base(a), {"levels": [], "compose": False})
            if w == COMPOSE:
                k["compose"] = True
            else:
                lv[(base(a), b)] = {"order": None, "details": []}
        elif w == SLOT_OF and a.startswith(SLOT_THING):
            slots.setdefault((b, a[len(SLOT_THING):]), {"linked": False, "arity": [], "forms": [], "values": []})["linked"] = True
    for a, b, w in links:
        if not isinstance(a, str) or not isinstance(b, str):
            continue
        pr = _pair(record, w)
        if pr is None:
            continue
        attr, val = pr
        if a.startswith(SLOT_THING):
            g = slots.setdefault((b, a[len(SLOT_THING):]), {"linked": False, "arity": [], "forms": [], "values": []})
            if attr == ARITY_ATTR:
                g["arity"].append(val)
            elif attr == FORM_ATTR:
                g["forms"].append(val[len("form-"):] if val.startswith("form-") else val)
            elif attr == VALUE_ATTR:
                g["values"].append(val)
        elif (base(a), b) in lv:
            if attr == ORDER_ATTR:
                lv[(base(a), b)]["order"] = int(val) if str(val).isdigit() else None
            elif attr.startswith(SLOT_FAMILY):
                lv[(base(a), b)]["details"].append((attr, val))
    for (k, level), d in lv.items():
        kinds[k]["levels"].append((d["order"] if d["order"] is not None else 10 ** 6, level, d["details"]))
    for k in kinds.values():
        k["levels"].sort(key=lambda x: x[0])
    return _keep(_BANDS, links, None, {"kinds": kinds, "slots": slots})


def _means(level, slot, value):
    ok = MEANS.get(level, {}).get(slot)
    if ok is None:
        return False
    return any(value == m or (m.endswith("*") and value.startswith(m[:-1]) and len(value) > len(m) - 1) for m in ok)


def _classify(level, slot, value, info):
    """-> (form, x): I with the check parameter's name, C with the constant, P with the check parameter's name; raises Unread with the cause (R1)"""
    forms = info["forms"]
    if not value.startswith(INPUT_PREFIX) and base(value) in [base(v) for v in info["values"]]:
        value = base(value)          # NOTE[SW6E-P5A] a word that two births share is spelled word#id by the record's table, and the closed list may hold the other birth: the constant is the word
    info = dict(info, values=[base(v) if not v.startswith(INPUT_PREFIX) else v for v in info["values"]])
    if value.startswith(INPUT_PREFIX) and len(value) > len(INPUT_PREFIX):
        if FORM_I not in forms:
            raise Unread("form I is not laid for %s at %s (R1)" % (slot, level))
        return FORM_I, value[len(INPUT_PREFIX):]
    closed = info["values"]
    if value in closed or any(tok in closed and value.startswith(pre) and len(value) > len(pre) for tok, pre in PATTERNS):
        if FORM_C not in forms:
            raise Unread("form C is not laid for %s at %s (R1)" % (slot, level))
        if not _means(level, slot, value):
            raise Unread("the reader has no meaning for the constant %s of %s at %s" % (value, slot, level))
        return FORM_C, value
    if FORM_P in forms:
        return FORM_P, value
    raise Unread("the constant %s is no value of the list of %s at %s (R1)" % (value, slot, level))


def compile_plans(b):
    """-> {kind: [(level, {slot: [(form, x)]})] in the composition's order, or the cause (a string) that leaves the kind UNREAD} over a band (band(record)'s value); the whole of R1 stands here"""
    out = {}
    for kind, k in b["kinds"].items():
        try:
            if k["compose"]:
                raise Unread("a compose level is read by no rule of the reader")
            if not k["levels"]:
                raise Unread("no level is laid")
            plan = []
            for _order, level, details in sorted(k["levels"], key=lambda x: x[0]):          # the composition's order is the order rows' own
                dv = deriv(level)          # NOTE[SW6E-P5B] R15: the second use of a level is its name with its number after a dot; the slots, the meaning and the required slots are the derivation's
                if dv not in DERIVATIONS:
                    raise Unread("the level %s is outside the derivations this reader runs" % level)
                if not details:
                    raise Unread("no wiring detail is laid at %s" % level)
                d = {}
                for slot, value in details:
                    info = b["slots"].get((dv, slot))
                    if info is None or not info["linked"]:
                        raise Unread("no thing %s with a slot-of link to %s (the pin)" % (slot_thing(slot), dv))
                    if slot not in MEANS[dv]:
                        raise Unread("the reader has no meaning for the slot %s of %s" % (slot, dv))
                    d.setdefault(slot, []).append(_classify(dv, slot, value, info))
                for slot, got in d.items():
                    info = b["slots"][(dv, slot)]
                    if ARITY_ONE in info["arity"] and ARITY_MANY not in info["arity"] and len(got) > 1:
                        raise Unread("%d details of %s at %s, whose arity is one (R1)" % (len(got), slot, level))
                for slot in REQUIRED[dv]:
                    if slot not in d:
                        raise Unread("the detail of %s at %s is not laid" % (slot, level))
                plan.append((level, d))
            out[kind] = plan
        except Unread as e:
            out[kind] = str(e)
    return out


def plans(record):
    """-> compile_plans over the record's band; kept with it"""
    b = band(record)
    hit = b.get("plans")
    if hit is None:
        hit = b["plans"] = compile_plans(b)
    return hit


# ---------------------------------------------------------------------------------------------------------------------------------- THE INSTANCES OF AN OPERATION'S DEFINITION

def definitions(record):
    """-> {operation: [instance]}: instance = {'check': kind, 'n': its number, 'rows': {parameter: [values]}, 'message': its message row}, read from the definition link rows (an operation, a kind, a word that is a parameter and its value).
    A row goes to the open instance of its kind (one with no message row yet), else to the one closed instance of its kind that holds none of that parameter (the newest where several), else it opens an instance; two closed ones that could take it and the newest is not
    one of them leave the operation AMBIGUOUS. n = the message row's index + 1 where it stands, else the previous instance's n + 1 (1 for the first): the number the generator gives the axis. Kept per record's link list."""
    links = record.links
    kinds = set(band(record)["kinds"])
    got = _kept(_DEFS, links, id(band(record)), lambda lk: isinstance(lk[1], str) and base(lk[1]) in kinds)
    if got is not None:
        return got
    rows = {}
    declared = dict((o, set(base(n) for _p, _k, n, _e in rs)) for o, rs in getattr(record, "input_rows", {}).items())          # NOTE[SW6E-B5C] archi [A9] (:13424 (1)): a link row of an INPUT the operation declares belongs to the input, whatever the input's name: an input named as a check kind (AMEND-BUDGET's ceiling) births no check instance
    for a, b, w in links:
        if isinstance(a, str) and isinstance(b, str) and base(b) in kinds and not a.startswith(SLOT_THING) and base(a) not in kinds and base(b) not in declared.get(a, ()):
            pr = _pair(record, w)
            if pr is not None:
                rows.setdefault(a, []).append((base(b), pr[0], pr[1]))
    out = {}
    for op, rs in rows.items():
        inst, ambiguous = [], False
        for k, prm, val in rs:
            mine = [i for i in inst if i["check"] == k]
            opn = [i for i in mine if i["message"] is None]
            if opn:
                tgt = opn[-1]
            else:
                cands = [i for i in mine if prm not in i["rows"]]
                if len(cands) == 1:
                    tgt = cands[0]
                elif len(cands) > 1 and cands[-1] is mine[-1]:
                    tgt = cands[-1]
                elif cands:
                    ambiguous = True
                    continue
                else:
                    tgt = {"check": k, "n": None, "rows": {}, "message": None}
                    inst.append(tgt)
            tgt["rows"].setdefault(prm, []).append(val)
            if prm == MESSAGE_PARAM:
                tgt["message"] = val
        prev = 0
        for i in inst:
            tail = str(i["message"] or "").rsplit(":", 1)[-1]
            i["n"] = int(tail) + 1 if tail.isdigit() else prev + 1
            prev = i["n"]
        out[op] = {"instances": inst, "ambiguous": ambiguous}
    return _keep(_DEFS, links, id(band(record)), out)


def defaults_of(record):
    """-> {operation: {input: the default's value}} from the operation's own default rows (an operation, a pair of the input and its default value, the word that marks a default); kept per record's line list"""
    lines = record.lines
    hit = _DEFAULTS.get(id(lines))
    if hit is not None and hit[0] is lines and hit[1] == len(lines):
        return hit[2]
    out = {}
    for op, rows in record.input_rows.items():
        for pos, kind, name, _extra in rows:
            if kind != "default":
                continue
            o = line_form.decode_line(lines[pos - 1], record.table)[0].get("object")
            m = loop.ID_PAIR_RE.fullmatch(o.extra) if isinstance(o, line_form.Detailed) and isinstance(o.extra, str) else None
            if m:
                got = record.id_name(m.group(2))
                out.setdefault(op, {})[base(name)] = got if got is not None else m.group(2)
    _DEFAULTS[id(lines)] = (lines, len(lines), out)
    return out


# ---------------------------------------------------------------------------------------------------------------------------------- THE READING OF ONE INSTANCE

class _Ctx(object):
    def __init__(self, source, at, op, inst, getin, actor, rules_rows, obj=None):
        self.source, self.at, self.op, self.inst, self.getin, self.actor = source, at, op, inst, getin, actor
        self.obj, self.cite, self.walk, self.nodes = obj, None, None, None          # NOTE[SW6E-P5B] the asked act's own object (R20), the law cited by the level that refused (R16), the tree's walk and nodes (R21)
        self.found, self.picked, self.read, self.selected, self.live, self.count, self.lpk, self.verdict = None, None, ABSENT, None, None, None, None, None
        self.live_keys, self.live_vals = None, None
        self.rules_rows = rules_rows

    def param(self, name):
        got = self.inst["rows"].get(name)
        if got is None:
            raise Unread("a detail names the check parameter %s, which this instance does not carry (R2: the record holds no OPTIONAL row)" % name)
        return got

    def values(self, detail, lenient=False):
        """the values a detail gives, as a list: I the act inputs the check parameter names, P the check parameter's values, C the constant. An act input the act carries no value for leaves the instance UNREAD (mgr's ruling after the scenario run:
        an instance that cannot be read from what the call hands is never read as FAILS), except where the caller asks the absent value itself (lenient: the slot's own absent-input answer follows)."""
        form, x = detail
        if form == FORM_I:
            got = [self.getin(base(n)) for n in self.param(x)]
            if not lenient and any(v is ABSENT for v in got):
                raise Unread("the act carries no value for the input %s" % ", ".join(base(n) for n, v in zip(self.param(x), got) if v is ABSENT))
            return got
        if form == FORM_P:
            return list(self.param(x))
        return [x]

    def one(self, d, slot, lenient=False):
        got = d.get(slot)
        if not got:
            return None
        vals = self.values(got[0], lenient)
        if len(vals) != 1:
            raise Unread("the slot %s takes one value and its detail gives %d" % (slot, len(vals)))
        return vals[0]

    def const(self, d, slot):
        got = d.get(slot)
        return got[0][1] if got and got[0][0] == FORM_C else None

    def joined(self, d, slot):
        """NOTE[SW6E-P5A] R11: the values of the details of a JOINED slot, in the details' order, made ONE text (each value as the record holds its text); a part with no value gives no key: ABSENT. None where the slot is not laid."""
        got = d.get(slot)
        if not got:
            return None
        parts = []
        for form, x in got:
            if form == FORM_C:
                parts.append(x)
            elif form == FORM_P:
                parts.extend(str(v) for v in self.param(x))
            else:
                for n in self.param(x):
                    v = self.getin(base(n))
                    if v is ABSENT or v is None:
                        return ABSENT
                    parts.append(str(v))
        return "".join(parts)

    def sought(self, d):
        """the value a slot-value-sought detail gives (the acting actor where the detail is that constant; unread where none is handed)"""
        got = d.get("slot-value-sought")
        if got and got[0] == (FORM_C, "the-acting-actor"):
            if self.actor is None:
                raise Unread("the acting actor reaches no reader")
            return self.actor
        return self.one(d, "slot-value-sought", True)

    def answer(self, d):
        """the slot-absent-input answer where laid: PASSES, FAILS or None"""
        c = self.const(d, "slot-absent-input")
        return None if c is None else (PASSES if c == "pass" else FAILS)

    def end(self, d, verdict):
        """NOTE[SW6E-P5B] R16: a level ends the reading with a verdict; a level that REFUSES and bears slot-cite cites the check parameter's own value (the law of THAT level); with no such detail the check's own cite stands (loop.check_cite)"""
        self.verdict = verdict
        got = d.get("slot-cite")
        if verdict == FAILS and got and got[0][0] == FORM_P:
            vals = self.values(got[0])
            self.cite = base(vals[0]) if vals else None

    def sought_list(self, d):
        """NOTE[SW6E-P5B] R17: the values the details of slot-value-sought give, in order, one each (the acting actor where the detail is that constant; an act input that the act carries no value for gives the absent value, the slot's own answer follows)"""
        out = []
        for form, x in d.get("slot-value-sought", ()):
            if (form, x) == (FORM_C, "the-acting-actor"):
                if self.actor is None:
                    raise Unread("the acting actor reaches no reader")
                out.append(self.actor)
                continue
            vals = self.values((form, x), True)
            if len(vals) != 1:
                raise Unread("the slot slot-value-sought takes one value for each detail and a detail gives %d" % len(vals))
            out.append(vals[0])
        return out

    def fields_list(self, d, slot="slot-field-compared"):
        """NOTE[SW6E-P5B] R17: the fields that the details of a slot name, in order ('payload-<field>' for the form P)"""
        out = []
        for form, x in d.get(slot, ()):
            if form == FORM_C:
                out.append(x)
                continue
            vals = self.values((form, x))
            if len(vals) != 1:
                raise Unread("the slot %s takes one field for each detail and a detail gives %d" % (slot, len(vals)))
            out.append((FIELD_PREFIX + base(vals[0])) if form == FORM_P else vals[0])
        return out


def _spec(d, slot, ctx):
    got = d.get(slot)
    if not got:
        return None
    form, x = got[0]
    return x if form == FORM_C else ctx.one(d, slot)


def _level(level, d, c):
    """run one level over the context; sets c.verdict where the level ends the reading"""
    if level == "LOC":
        action = _spec(d, "slot-action", c)
        if action is not None and action.startswith(ACT_PREFIX):          # NOTE[SW6E-P5B] the constant act:<operation> is the act word of that operation
            action = action[len(ACT_PREFIX):]
        values = c.sought_list(d)          # NOTE[SW6E-P5B] R17: one or several (fields compared, values sought), in order
        if any(v is ABSENT or v is None for v in values):
            if c.answer(d) is None:
                raise Unread("the act carries no value for the input of slot-value-sought")
            c.end(d, c.answer(d))
            return
        fields = c.fields_list(d)
        excluded = ()
        if c.const(d, "slot-row-excluded-by") == "the-live-members":          # NOTE[SW6E-P5B] R18: a row whose own line is the key of a live member of the kind's LIVE level is no candidate
            if c.live is None or c.live_keys is None or len(c.live_keys) != 1:
                raise Unread("the rows excluded by the live members need a LIVE level of ONE key field before this level")
            excluded = frozenset(n for n in (number_of(k[0]) for k, _m in c.live) if n is not None)
        pick = c.const(d, "slot-pick")
        c.found, c.picked = locate(c.source, c.at, None if action == "all-actions" else action, fields, values, pick, excluded)
        if not c.found:
            by = d.get("slot-not-found-by")
            pas = c.const(d, "slot-not-found-pass-value")
            if by and pas and c.values(by[0])[0] == pas[len("literal:"):]:
                c.verdict = PASSES
                return
            nf = c.const(d, "slot-not-found")
            if nf is not None:
                c.end(d, PASSES if nf == "pass" else FAILS)
            return
        rd = d.get("slot-field-read")
        spec = rd[0][1] if rd and rd[0][0] == FORM_C else (c.one(d, "slot-field-read") if rd else "no-field-read")
        if rd and rd[0][0] == FORM_P:
            spec = "payload-" + base(spec)
        if spec == "no-field-read":
            c.read = ABSENT
            return
        c.read = field_of(c.picked, spec, c.at)
        if c.read is ABSENT and spec.startswith("payload-"):
            fname = spec[len("payload-"):].split(".", 1)[0]
            stream = c.source.stream(action, c.at) if action not in (None, "all-actions") else [c.picked.action]          # NOTE[SW6E-P5B] a row of the stream that does not declare the field (an unbind in the bind's stream) holds none: the field is the stream's, a typo is no operation's
            if all(c.source.declares(x, fname) is False for x in stream):
                raise Unread("the field %s is no input of the operation %s: no row of the record holds it" % (fname, c.picked.action))
        if c.read is ABSENT:
            ur = c.const(d, "slot-unresolved-read")
            if ur is not None:
                c.end(d, PASSES if ur == "pass" else FAILS)
    elif level == "SEL":
        value = c.sought_list(d)          # NOTE[SW6E-P5B] R17: several fields and values, in order
        if any(v is ABSENT or v is None for v in value):
            if c.answer(d) is None:
                raise Unread("the act carries no value for the input of slot-value-sought")
            c.verdict = c.answer(d)
            return
        src = d.get("slot-rows")[0]
        rows = (c.lpk if c.lpk is not None else rules_in_force(c.source, c.at)) if src == (FORM_C, "rules-in-force") else [a for a in c.source.acts(c.one(d, "slot-rows")) if a.seq < c.at]
        field = c.fields_list(d)
        c.selected = select(rows, c.at, field, value, [x for _f, x in d.get("slot-field-true", ())])
    elif level == "LPK":
        c.lpk = None          # NOTE[SW6E-P5C] [A4] (2): the rules in force are the record's own reading of the rows of rule-making operations less the retired, made where a level ASKS for them (a kind that asks nothing of them, an act with no key to ask, reads none); a row that cannot be read leaves the kind UNREAD
        if "slot-field-compared" in d:          # NOTE[SW6E-P5A] the bound (archi :13480 (1)): the value of the LATEST row in force whose field equals the key sought; no such row: the kind's own answer (pass, the law's text: no recorded ceiling is no bound); no value for the key's holder: slot-absent-input
            key = c.joined(d, "slot-value-sought")
            if key is ABSENT or key is None:
                if c.answer(d) is None:
                    raise Unread("the act carries no value for the input of slot-value-sought")
                c.verdict = c.answer(d)
                return
            field = _spec(d, "slot-field-compared", c)
            best = None
            c.lpk = rules_in_force(c.source, c.at)
            for a in c.lpk:          # NOTE[SW6E-P5C] [A4]: every rule in force is asked its key (a derived key is computed here): 'no rule bears the key' is answered only where every one could be read
                if same(field_of(a, field, c.at), key) and (best is None or a.seq > best.seq):
                    best = a
            if best is None:
                nf = c.const(d, "slot-not-found")
                if nf is None:
                    raise Unread("no row bears the key and no answer is laid for it")
                c.verdict = PASSES if nf == "pass" else FAILS
                return
            rd = d.get("slot-field-read")
            if rd and rd[0][0] == FORM_C:
                c.read = field_of(best, rd[0][1], c.at)
    elif level == "LIVE":
        def many(slot):
            got = d.get(slot)
            return None if not got else [plain(v) for det in got for v in c.values(det)]          # NOTE[SW6E-P5B] a constant act:<operation> or payload-<field> stands for its name
        got_cak = d.get("slot-close-actor-field")
        cak = None if got_cak and all(f == FORM_P and x not in c.inst["rows"] for f, x in got_cak) else many("slot-close-actor-field")          # NOTE[SW6E-B5C] [A7]: the wiring form's SLOT line 23 says OPTIONAL for this one slot (its R2): the check parameter absent in an instance leaves the slot empty; the record holds no OPTIONAL row, so the reader names the one slot here
        c.live_keys = many("slot-key-fields")          # NOTE[SW6E-B5C] [A7]: the key fields in the members' key order, read by the match that holds a member on named fields
        if any(s_ in d for s_ in ("slot-open-scope-field", "slot-member-value-field", "slot-asked-act")):          # NOTE[SW6E-P5A] the ceiling's fold (R12 to R14)
            sf = c.one(d, "slot-open-scope-field") if "slot-open-scope-field" in d else None
            sv = c.one(d, "slot-open-scope-value") if sf is not None else None
            vf = base(c.one(d, "slot-member-value-field")) if "slot-member-value-field" in d else None
            asked = None
            if c.const(d, "slot-asked-act") == "counted":
                key = tuple(c.getin(f) for f in c.live_keys)
                if any(k is ABSENT for k in key):
                    raise Unread("the act carries no value for the key field of the member that it asks")
                val = c.one(d, "slot-asked-act-value")
                n = number_of(val)
                if n is None:
                    raise Unread("the asked act's value %r is no number" % (val,))
                asked = (key, n)
            c.live_vals = live_values(c.source, c.at, plain(c.one(d, "slot-open-action")), plain(c.one(d, "slot-close-action")), c.live_keys, sf and base(sf), sv, vf, asked)
            c.live = [(k, None) for k in c.live_vals]
        elif c.const(d, "slot-close-order") == "any-order":          # NOTE[SW6E-P5B] R19
            c.live = live_members_any_order(c.source, c.at, plain(c.one(d, "slot-open-action")), plain(c.one(d, "slot-close-action")), c.live_keys)
        else:
            c.live = live_members(c.source, c.at, plain(c.one(d, "slot-open-action")), plain(c.one(d, "slot-close-action")), many("slot-key-fields"), many("slot-close-key-fields"), cak[0] if cak else None)
    elif level == "CNT":
        rm = d.get("slot-removes-action")
        removes = None if not rm or all(f == FORM_P and x not in c.inst["rows"] for f, x in rm) else c.one(d, "slot-removes-action")          # NOTE[SW6E-P5N] the wiring form's SLOT line 25 says OPTIONAL for this one slot (its R2: 'absent in an instance: no row removes'): the check parameter absent in an instance (sub_action) leaves the slot empty, as line 1174 leaves slot-close-actor-field; the record holds no OPTIONAL row, so the reader names the slot here; an instance that carries the parameter reads it as before, and any other slot's missing parameter stays unread
        c.count = count_rows(c.source, c.at, c.one(d, "slot-adds-action"), removes, base(c.one(d, "slot-key-field")), c.one(d, "slot-scope"))
    elif level == "ORD":
        op = c.one(d, "slot-operator")
        op = OPERATOR_WORDS.get(op, op)          # NOTE[SW6E-P5A] a word of the six is its symbol
        got_b = d.get("slot-bound")
        bound = (c.read if got_b[0] == (FORM_C, "the-read") else c.one(d, "slot-bound")) if got_b else c.one(d, "slot-bound")          # NOTE[SW6E-P5A] the form C of the bound: the field that the LPK read
        if op not in OPERATORS:
            raise Unread("the operator %r is outside the closed list" % (op,))
        bn = number_of(bound) if isinstance(bound, RawText) or isinstance(bound, int) else (int(bound) if str(bound).lstrip("-").isdigit() else None)
        if bn is None:
            raise Unread("the bound %r is no whole number" % (bound,))
        operand = d.get("slot-operand")
        if operand and operand[0][0] == FORM_I:          # NOTE[SW6E-P5A] archi's kind input_bound (rows of 10 Dec, R10): the act's own input against the bound; an optional path inside a structured input is read by no one here
            if d.get("slot-operand-path") and any(f == FORM_P and x in c.inst["rows"] for f, x in d["slot-operand-path"]):
                raise Unread("a path inside a structured input is read by no reading here")
            val = c.getin(base(c.param(operand[0][1])[0]))
            n = None if val is ABSENT else number_of(val)
            if val is not ABSENT and n is None:
                raise Unread("the input's value %r is no number" % (val,))
            ok = False if n is None else ordering(n, op, bn)          # R10: an ordering asked of no value does not hold
        elif operand and operand[0] == (FORM_C, "the-sum-of-the-live-values"):          # NOTE[SW6E-P5A] the ceiling's operand (archi :13480 (3))
            if c.live_vals is None:
                raise Unread("no level has produced the live values before the ordering")
            ok = ordering(sum(c.live_vals.values()), op, bn)
        else:
            ok = ordering(c.count, op, bn)
        pol = c.const(d, "slot-polarity")
        c.verdict = FAILS if (ok if pol == "refuse-on-match" else not ok) else PASSES
    elif level == "WALK":
        _walk(d, c)
    elif level == "MATCH":
        _match(d, c)


def _walk(d, c):
    """NOTE[SW6E-P5B] R21 (archi :13540, :13541): WALK reads a tree that rows of one act word state. Each node is the object of such a row; its parent is the named field of the LATEST row of that object below the line; a row whose object is the root states no node; the root is a node with no parent.
    c.nodes = the node ids with the root; c.walk = the start and each parent reached from it, until a thing with no parent row or one met before. A start that is no node is still the first thing of the walk. Unread: no root declared, no value for the start."""
    if c.const(d, "slot-node-action") != "the-checks-own-operation":
        raise Unread("the rows of the tree are the rows of the operation that bears the check, and no other constant is laid")
    if c.const(d, "slot-root") != "the-root-world":
        raise Unread("the root of the tree is the record's own root world, and no other constant is laid")
    root = c.source.root()
    if not isinstance(root, str) or not root:
        raise Unread("the record declares no root world")
    field = base(c.one(d, "slot-node-parent-field"))
    start = c.one(d, "slot-from")
    parent = {}
    for a in c.source.acts(c.op):
        if a.seq < c.at and a.object != root and isinstance(a.object, str):
            parent[a.object] = a.get(field, c.at)
    c.nodes = set(parent) | set((root,))
    walk, cur = [start], start
    seen = set((start,))
    while True:
        p = parent.get(cur)
        if p is None or p is ABSENT or p in seen:
            break
        walk.append(p)
        seen.add(p)
        cur = p
    c.walk = walk


def _side(c, d, slot, member_fields):
    """a side of a match: ('set', [tuples]) for the live members or the selected rows, else ('tuple', values) ('found', bool) for the found flag"""
    vals = []
    for form, x in d.get(slot, ()):
        if form == FORM_C and x == "the-read":
            vals.append(c.read)
        elif form == FORM_C and x == "the-found":
            return "found", bool(c.found)
        elif form == FORM_C and x == "the-acting-actor":
            if c.actor is None:
                raise Unread("the acting actor reaches no reader")
            vals.append(c.actor)
        elif form == FORM_C and x == "the-acts-object":          # NOTE[SW6E-P5B] R20: the object of the asked act as its operation derives it
            if not isinstance(c.obj, str) or not c.obj:
                raise Unread("the asked act's object is no name")
            vals.append(c.obj)
        elif form == FORM_C and x in ("the-walk", "the-nodes"):          # NOTE[SW6E-P5B] R21: the things of the WALK level
            got = c.walk if x == "the-walk" else (sorted(c.nodes) if c.nodes is not None else None)
            if got is None:
                raise Unread("no level has produced %s before the match" % x)
            vals.extend(got)
        elif form == FORM_C and x in ("the-selected", "the-live-members"):
            rows = c.selected if x == "the-selected" else [m for _k, m in (c.live or [])]
            if rows is None or (x == "the-live-members" and c.live is None):
                raise Unread("no level has produced %s before the match" % x)
            if member_fields is None and x == "the-live-members":
                return "set", [k for k, _m in c.live]
            if member_fields is None:
                raise Unread("the selected rows are compared on named fields only")
            return "set", [tuple(field_of(r, f, c.at) for f in member_fields) for r in rows]
        elif form == FORM_C and x.startswith("literal:"):
            vals.append(x[len("literal:"):])
        else:
            vals.extend(c.values((form, x)))
    return "tuple", tuple(vals)


NAMED_FIELDS = "member-on-named-fields"          # NOTE[SW6E-B5C] [A7] (archi :13388, :13390; mtr's sizing: way 2): the ONE meaning of the live_present row, 'some member of side b equals side a on every field that side a names'


def _member_on_named_fields(d, c):
    """NOTE[SW6E-B5C] [A7] MATCH, relation member-on-named-fields: side a is the MAP that the check's own rows state (the check parameter named by the side-a detail, one row for each field it names: <parameter>.<field>, its value an act input or the acting actor's word);
    side b is the live members that the LIVE level made. True when SOME live member holds, on EVERY field that the map names, the value that the map gives (the typed equality of the relation equal). A field of the map that the member's key does not hold is read from the member act's own field.
    An act input that the act carries no value for, or the acting actor where none is handed, leaves the instance UNREAD (never a guessed value). -> bool"""
    a, b = d.get("slot-side-a"), d.get("slot-side-b")
    if not a or len(a) != 1 or a[0][0] != FORM_P:
        raise Unread("the side a of a member on named fields is the check's own map parameter, one detail of the form P")
    if not b or b[0] != (FORM_C, "the-live-members") or len(b) != 1:
        raise Unread("the side b of a member on named fields is the live members")
    if c.live is None:
        raise Unread("no level has produced the-live-members before the match")
    head = base(a[0][1]) + "."
    fields = [(k[len(head):], v[0]) for k, v in c.inst["rows"].items() if k.startswith(head) and v]
    if not fields:
        raise Unread("the check carries no row of the map %s" % base(a[0][1]))
    want = []
    for name, v in fields:
        if v == ACTOR_REF:
            if c.actor is None:
                raise Unread("the acting actor reaches no reader")
            val = c.actor
        else:
            val = c.getin(base(v))
            if val is ABSENT:
                raise Unread("the act carries no value for the input %s" % base(v))
        want.append((name, val))
    keys = c.live_keys or []
    for k in keys:          # NOTE[SW6E-B5C] mtr :13409 (A), D11 of part 1: the asked act's OWN key fields hold a value, or the instance is UNREAD (never 'fails'): a call that hands no details has no value for a key field that no object or target role gives
        if k not in dict(want) and c.getin(k) is ABSENT:
            raise Unread("the act carries no value for the key field %s" % k)
    for key, member in c.live:
        if all(same(key[keys.index(name)] if name in keys else member.get(name, c.at), val) for name, val in want):
            return True
    return False


def _match(d, c):
    mf = None
    if d.get("slot-member-field"):
        mf = []
        for form, x in d["slot-member-field"]:
            if form == FORM_P:
                mf.extend("payload-" + base(v) for v in c.values((form, x)))
            else:
                mf.append(x)
    rel = c.const(d, "slot-relation")
    if rel == NAMED_FIELDS:
        got = _member_on_named_fields(d, c)
        pol = c.const(d, "slot-polarity")
        if pol not in ("refuse-on-match", "refuse-on-no-match"):
            raise Unread("no polarity is laid")
        c.end(d, FAILS if (got if pol == "refuse-on-match" else not got) else PASSES)
        return
    if rel in ("equal", "not-equal", "member") and not d.get("slot-side-b"):
        raise Unread("the relation %s asks a second side and none is laid" % rel)
    ka, a = _side(c, d, "slot-side-a", mf)
    part = c.const(d, "slot-side-a-part")          # NOTE[SW6E-P5B] R20: the part of side a's text that enters the relation
    text = a[0] if ka == "tuple" and len(a) == 1 and isinstance(a[0], str) else None
    if part is not None and part != "whole":
        if text is None:
            raise Unread("the part of side a is asked of a side that is not one text")
        head, colon, tail = text.partition(":")
        a = ((head,) if part == "before-first-colon" else (tail if colon else "",))
    if d.get("slot-side-b") and (FORM_C, "the-things-of-the-prefix-class") in d["slot-side-b"]:          # NOTE[SW6E-P5B] R20: side b is the things of the class paired, by their order, with the word that side a's text bears before its first colon; no colon, or a word that no pair names: an empty side b
        words = [x[len(LITERAL_PREFIX):] for f, x in d.get("slot-prefix-word", ()) if f == FORM_C]
        classes = [x for f, x in d.get("slot-prefix-class", ()) if f == FORM_C]
        if len(words) != len(classes) or not words:
            raise Unread("the prefix words and the prefix classes are laid in pairs, by their order")
        if text is None:
            raise Unread("the prefix of side a is asked of a side that is not one text")
        head, colon, _tail = text.partition(":")
        cls = classes[words.index(head)] if colon and head in words else None
        got = bool(cls is not None and rel == "member" and len(a) == 1 and isinstance(a[0], str) and a[0] != "" and c.source.of_class(cls, a[0], c.at))
        if rel != "member":
            raise Unread("the things of the prefix class are asked by the relation member only")
        pol = c.const(d, "slot-polarity")
        if pol not in ("refuse-on-match", "refuse-on-no-match"):
            raise Unread("no polarity is laid")
        c.end(d, FAILS if (got if pol == "refuse-on-match" else not got) else PASSES)
        return
    if rel in ("equal", "not-equal") and ka == "set":
        if "slot-quantifier" not in d:
            raise Unread("a set side is asked of its members and no quantifier is laid")
        if a:
            kb, b = _side(c, d, "slot-side-b", mf)
            got = any(holds(rel, m, b) for m in a)
        else:
            got = False          # the relation is asked of no member: nothing to read on the other side
    else:
        kb, b = _side(c, d, "slot-side-b", mf) if d.get("slot-side-b") else ("tuple", ())
        if rel == "is-true":
            got = a if ka == "found" else bool(a)
        elif rel == "member":
            got = holds("member", a, b if kb == "set" else [(x,) for x in b])
        else:
            got = holds(rel, a, b)
    pol = c.const(d, "slot-polarity")
    if pol is None:
        by = d.get("slot-polarity-by")
        no = c.const(d, "slot-polarity-no-match-value")
        if not by or not no:
            raise Unread("no polarity is laid")
        pol = "refuse-on-no-match" if c.values(by[0])[0] == no[len("literal:"):] else "refuse-on-match"
    c.end(d, FAILS if (got if pol == "refuse-on-match" else not got) else PASSES)


def read_instance(record, source, op, inst, plan, obj, tgt, details, at, actor, sink=None, names=None):
    """-> 'passes' | 'fails' for one instance by its plan; raises Unread with the cause. NOTE[SW6E-P5B] R16: `sink` (a dict) takes {'cite': the law of the level that refused} where that level bears slot-cite"""
    roles = roles_of(record).get(op, {})
    dflt = defaults_of(record).get(op, {})
    id_name = names or record.id_name          # NOTE[SW6E-P5C] an id of the act's own details names a thing that the act's own rows birth (a label, R22) through the act's view, where the caller hands it

    def getin(name):
        r = roles.get(name) or set()
        if OBJECT_WORD in r:
            return obj if isinstance(obj, str) else ABSENT
        if TARGET_WORD in r:
            return tgt if isinstance(tgt, str) else ABSENT
        for _f, text in details or ():
            m = loop.DETAIL_RE.fullmatch(text) if isinstance(text, str) else None
            got = id_name(m.group(1)) if m else None
            if got is not None and base(got) == name:
                v = id_name(m.group(2))
                return v if v is not None else RawText(m.group(2))
        if name in dflt:          # R9: the operation's own default stands before any slot is filled
            if dflt[name] == ACTOR_DEFAULT:
                if actor is None:
                    raise Unread("the default of the input %s is the acting actor, and none is handed" % name)
                return actor
            return dflt[name]
        return ABSENT
    if actor is None and any((FORM_C, "the-acting-actor") in dets for _lv, d in plan for dets in d.values()):
        raise Unread("the acting actor reaches no reader")          # mgr's ruling Q2: a reading that needs the actor is unread where none is handed, found row or not
    return run_plan(plan, _Ctx(source, at, op, inst, getin, actor, None, obj), sink)


def run_plan(plan, c, sink=None):
    """NOTE[SW6E-P5B] the levels of a plan run in the composition's order over one context; the first level that ends the reading gives the verdict. R15: a match that refuses ends the reading; a match that holds leaves it to the next level of the composition (the last level's verdict is the kind's).
    -> 'passes' | 'fails'; `sink` (a dict) takes {'cite': the law of the level that refused} (R16); raises Unread where no level ends the reading."""
    for n, (level, d) in enumerate(plan):
        _level(deriv(level), d, c)
        if c.verdict == PASSES and deriv(level) == "MATCH" and n + 1 < len(plan):
            c.verdict = None
            continue
        if c.verdict is not None:
            if sink is not None and c.cite:
                sink["cite"] = c.cite
            return c.verdict
    raise Unread("no level of the composition ends in a verdict")


def read_axes(record, op, obj, at, tgt=None, details=None, actor=None, only=None, why=None, cites=None, names=None):
    """-> {axis: 'passes' | 'fails'} for the axes of the operation's instances that this reader reads at the line `at`, over the act's object, target, details and actor; {} for an object that is no name. `only` limits the axes asked;
    `why` collects {axis: the cause} for each axis left unread. NOTE[SW6E-P5B] R16: `cites` collects {axis: the law of the level that refused} for each axis that fails at a level bearing slot-cite."""
    if not isinstance(obj, str) or not obj:
        return {}
    defs = definitions(record).get(op)
    if not defs:
        return {}
    pl, out, source = plans(record), {}, None
    for inst in defs["instances"]:
        ax = axis_name(op, inst["n"], inst["check"])
        if only is not None and ax not in only:
            continue
        try:
            if defs["ambiguous"]:
                raise Unread("the definition's rows fit two instances and the newest is closed")
            plan = pl.get(inst["check"])
            if plan is None:
                raise Unread("the check kind has no row of the band")
            if isinstance(plan, str):
                raise Unread(plan)
            source = source or RecordSource(record)
            sink = {}
            out[ax] = read_instance(record, source, op, inst, plan, obj, tgt, details, at, actor, sink, names)
            if cites is not None and sink.get("cite"):
                cites[ax] = sink["cite"]
        except Unread as e:
            if why is not None:
                why[ax] = str(e)
    return out


if __name__ == "__main__":
    print(__doc__)
