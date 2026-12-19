#!/usr/bin/env python3
# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: build-tooling · OS-architecture vocabulary (the one function that gives the rows of ONE openness grant for an operation that a person creates, in the record's own stored form, read from the record's own grants: no pack, no law table, no list by hand).
# NON-GOAL: no offensive capability.
# Validate by reading and by running its module. Full declaration: SCOPE-STATEMENT.md. · SPDX-License-Identifier: GPL-3.0-or-later · Copyright (C) Kelvin Chau · see LICENSE and LICENSING.md
"""grant_rows.py - THE ROWS OF ONE OPENNESS GRANT FOR A CREATED OPERATION (AWIG-SW6E, the created operation opens; the plan list's ADDENDUM 53 and 56; mtr's rulings, board :13789).

An operation that a person creates at the shell does not exist at the build, so the making's grant for it is never laid. THE ONE WRITER lays it at the operation's birth, in the same write, by THIS ONE FUNCTION, from the record's own rows:
  1. THE CLASSES are the last words of the names GRANT/<operation>/<class> that the record holds as rules, in the order of their first birth (the record's own four: no class is typed here).
  2. THE SHARED SCOPE of a class is the region of THE OPENNESS LAW ITSELF: the group of the class's grants whose scope has the object OPENNESS_CLASS@<class> and the target OPENNESS_CLASS.target@<class> (the law's own '*': every thing; the architect's mark [A1], board :13793). The class's grants are grouped by (the scope's object, the scope's target, the family cite = the first cite row of the grant); the record carries no 'old row' of a grant (that column is the side file's, the generator's), so it stands out of the key; it is one value in all 445 grants.
     THE LARGEST GROUP IS THE CHECK, never the selector: the selected group must be the one largest group of the class. A class whose largest group is another region, or ties with the selected one, or that holds no group of the law's own region, or no grant in force or ended: refused, the class named, nothing written (GrantRefused).
     The one name that this module types is OPENNESS_CLASS, the name of the class of the openness law (the law table's CLASS row 'lists:root'); the spelling of its region for a class is the generator's own (@<class>, .target@<class>), typed once in openness_region.
  3. THE TEMPLATE is the first grant, in the record's order of birth, of the largest group. Its rows are decoded from the record's own lines (the lines of loop.Record.rule_write), the rule's name, the names of its two regions and the operation's name are put in, and every cite row after the family is cut: a created operation has no pack operation and no cites of its own, so each grant cites the family alone.
  4. THE BIRTHS: a name the rows bear is born at the first row of the write in which it stands. They are read from the template's own births in the record (the template's rule, region-object and region-target names stand at the same rows) and the function REFUSES a template whose births stand elsewhere.
  5. THE OPERATION's OWN REGION on the operation axis (two rows: its region row and its own holds row) is laid with the grants, read from the template grant's own operation in the same way (its name and its region's name put in). WITHOUT IT the grant's scope value, the operation, lists no member: a term with no region of its own on an axis holds nothing and is held by nothing (loop.Record.member), and every act of the operation stays refused by L4 whatever grant names it. The record's own operations hold this region on the operation axis (112 of 112) and on three more axes (object, target, sit.record-level) that the grant does not read and that this function does not lay.
The rows come in the name form that rows_of gives ({action, object, target}, a Detailed value where the record holds a detail); the one writer encodes them with its own encode_rows. This module holds no actor, no cite of the write and no time: the writer's.
Standard library and the product's own modules only (loop, region_query, region_store, line_form: the shell's tree holds all four); it imports no tool of the chain and opens no file.
"""
import sys

sys.dont_write_bytecode = True

import os

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
if REPO not in sys.path:
    sys.path.insert(0, REPO)

from tools.constitution import loop                  # run only: the Record, the words of a rule's own rows (DRAFT, SCOPE, REGION_ROWS)
from tools.constitution import region_query as rq    # run only: segments_in_force (the stretches in which a rule stands in force)
from tools.constitution import region_store as rs    # run only: REGION and HOLDS, the words of a rule's own region rows
from tools.refound import line_form                  # run only: decode_line and Detailed

GRANT_PREFIX = "GRANT/"                              # the record's one rule of names for a grant: GRANT/<operation>/<class> (one_writer.GRANT_PREFIX is this)
SCOPE, OUTCOME, CITE = loop.SCOPE, loop.REGION_ROWS[0], loop.REGION_ROWS[1]          # the words of a grant's scope, outcome and cite rows, read from the decider's own tuple, never typed here
OPENNESS_CLASS = "ROOT.every-thing"          # the class of the openness law: the law's own '*' (every thing in the root); the architect's mark [A1] names its region as the one the writer takes
NO_SHARED_GROUP, TWO_LARGEST_GROUPS, LARGEST_IS_ANOTHER_REGION, TEMPLATE_SHAPE, NAME_STANDS = "grant:no-shared-group", "grant:two-largest-groups", "grant:largest-is-another-region", "grant:template-shape", "grant:name-stands"


class GrantRefused(Exception):
    """A refusal of the function: .check names the check, .words its words, .cls the class it concerns (or None)."""

    def __init__(self, check, words, cls=None):
        Exception.__init__(self, "%s: %s" % (check, words))
        self.check, self.words, self.cls = check, words, cls


def plain(v):
    return v.value if isinstance(v, line_form.Detailed) else v


def grant_names(rec):
    """-> [(name, class)] of the record's rules named GRANT/<operation>/<class>, in the order of their first birth (a name with no operation or no class is none)."""
    out = []
    for name, line in rec.table.births.items():
        if isinstance(name, str) and name.startswith(GRANT_PREFIX) and name in rec.rows:
            op, _slash, cls = name[len(GRANT_PREFIX):].rpartition("/")
            if op and cls:
                out.append((line, name, cls))
    out.sort()
    return [(name, cls) for _line, name, cls in out]


def classes_of(rec):
    """-> the classes of the record's grants, in the order of the first birth of a grant of each (the names' last words; none typed)."""
    seen = []
    for _name, cls in grant_names(rec):
        if cls not in seen:
            seen.append(cls)
    return seen


def last_scope(rec, grant):
    """-> the scope (axis -> value) of the grant in force at the record's next line, else of its last stretch in force (a revoked grant keeps its scope), else None (a grant that was never in force)."""
    at = rec.next_position()
    scope = rec.scope_at(grant, at)
    if scope is not None:
        return scope
    rows = rec.rows.get(grant)
    segments = rq.segments_in_force(rows, rec.cut) if rows else None
    if not segments or segments[-1][1][1] is None:
        return None
    return rec.scope_at(grant, segments[-1][1][1])


def lines_of(rec, grant):
    """-> the write of the rule: [(line, row)] of every line of the rule's own write in order (loop.Record.rule_write), each row as the record holds it (actor, action, object, target, rule_cited)."""
    write = rec.rule_write(grant)
    if write is None:
        raise GrantRefused(TEMPLATE_SHAPE, "the record holds no write of the rule %s" % grant)
    return write, [(p, line_form.decode_line(rec.lines[p - 1], rec.table)[0]) for p in write["lines"]]


def family_of(rows):
    """-> the family cite of a grant: the target of its first cite row, or None."""
    for _p, row in rows:
        if plain(row.get("action")) == CITE:
            return plain(row.get("target"))
    return None


def groups_of(rec, cls):
    """-> {(object, target, family cite): [grant names in the order of birth]} of the class's grants in the record (a grant never in force is left out)."""
    groups = {}
    for name, c in grant_names(rec):
        if c != cls:
            continue
        scope = last_scope(rec, name)
        if scope is None:
            continue
        _write, rows = lines_of(rec, name)
        groups.setdefault((scope.get("object"), scope.get("target"), family_of(rows)), []).append(name)
    return groups


def openness_region(cls):
    """-> (object, target) of the openness law's own region for an actor class: the class of the law met with the class's view, and its twin on the target axis, as the generator spells them."""
    return "%s@%s" % (OPENNESS_CLASS, cls), "%s.target@%s" % (OPENNESS_CLASS, cls)


def shared_group(groups, cls):
    """THE SELECTOR AND ITS CHECK. -> (the key, the grants) of the group whose region is the openness law's own for the class (the ONE such group); then THE CHECK that it is also the one largest group of the class.
    GrantRefused naming the class where the class has no group, no group of the law's own region, two groups of the law's own region (two families of cite), a largest group that is another region (LARGEST_IS_ANOTHER_REGION), or a largest size that another group shares (TWO_LARGEST_GROUPS)."""
    if not groups:
        raise GrantRefused(NO_SHARED_GROUP, "the class %s holds no grant in the record: no shared scope can be read" % cls, cls)
    own = [k for k in groups if k[:2] == openness_region(cls)]
    if len(own) != 1:
        raise GrantRefused(NO_SHARED_GROUP, "the class %s holds %d groups whose region is the openness law's own (%s, %s): the writer takes one" % ((cls, len(own)) + openness_region(cls)), cls)
    top = max(len(v) for v in groups.values())
    largest = [k for k, v in groups.items() if len(v) == top]
    if own[0] not in largest:
        raise GrantRefused(LARGEST_IS_ANOTHER_REGION, "the class %s: the largest group of its grants (%d) is the region %s, not the openness law's own (%d grants): the shared scope is not read" % (cls, top, " ".join(str(x) for x in sorted(largest, key=repr)[0][:2]), len(groups[own[0]])), cls)
    if len(largest) != 1:
        raise GrantRefused(TWO_LARGEST_GROUPS, "the class %s has %d groups of %d grants each as its largest: the openness law's own region is not the one largest group" % (cls, len(largest), top), cls)
    return own[0], groups[own[0]]


class Planned(object):
    """One grant's rows: .rule (its name), .rows (the rows in the name form), .births ([(name, index of the row that bears it first)]), .template (the grant they were made from), .key (the group's (object, target, family)),
    .op_axis (the id of the operation axis, the detail of the template's scope row that names its operation) and .template_op (the template's operation)."""

    def __init__(self, rule, rows, births, template, key, op_axis=None, template_op=None):
        self.rule, self.rows, self.births, self.template, self.key = rule, rows, births, template, key
        self.op_axis, self.template_op = op_axis, template_op


class Lay(object):
    """What a created operation's birth write lays beside its birth rows: .rows (the operation's own region rows, then the grants' rows in the classes' order), .births ([(name, position)]), .region ((region name, first line, last line)), .grants ([(Planned, first line, last line)])."""

    def __init__(self, rows, births, region, grants):
        self.rows, self.births, self.region, self.grants = rows, births, region, grants


def first_row_of(rows, name):
    """-> the index of the first row in which the name stands as an object or a target (a value of a Detailed one too), or None."""
    for i, row in enumerate(rows):
        if name in (plain(row.get("object")), plain(row.get("target"))):
            return i
    return None


def one_grant(rec, operation, cls, standing_ok=False, shared=None):
    """THE ONE FUNCTION: -> Planned, the rows of GRANT/<operation>/<cls> made from the first grant of the class's largest group in the record. GrantRefused where the class has no one largest group, where the template's shape is not the shape of a grant's write, or where a name of the new grant stands in the record already
    (standing_ok True: the proof's call, which asks for the rows of a grant that the record holds, to compare them with the record's own; shared = the class's (key, grants) of shared_group where the caller holds it already: the proof asks for every grant of a class)."""
    key, grants = shared if shared is not None else shared_group(groups_of(rec, cls), cls)
    template = grants[0]
    t_op = template[len(GRANT_PREFIX):].rpartition("/")[0]
    rule = "%s%s/%s" % (GRANT_PREFIX, operation, cls)
    write, found = lines_of(rec, template)
    regions = [plain(r.get("object")) for _p, r in found if plain(r.get("action")) == rs.REGION]
    if len(regions) != 2 or any(template not in n for n in regions):
        raise GrantRefused(TEMPLATE_SHAPE, "the template %s holds %d region rows and its regions do not carry its name" % (template, len(regions)), cls)
    names = dict([(template, rule)] + [(n, n.replace(template, rule)) for n in regions])
    ops = [i for i, (_p, r) in enumerate(found) if plain(r.get("action")) == SCOPE and plain(r.get("target")) == t_op]
    if len(ops) != 1:
        raise GrantRefused(TEMPLATE_SHAPE, "the template %s holds %d scope rows that name its operation %s" % (template, len(ops), t_op), cls)
    rows, kept_family = [], False
    for i, (_p, r) in enumerate(found):
        if plain(r.get("action")) == CITE:
            if kept_family:
                continue          # a cite after the family is the operation's own: a created operation has none
            kept_family = True
        row = {}
        for col in ("action", "object", "target"):
            v = r.get(col)
            if v is None:
                continue
            p = plain(v)
            p = operation if (i == ops[0] and col == "target") else names.get(p, p)
            row[col] = line_form.Detailed(p, v.extra) if isinstance(v, line_form.Detailed) else p
        rows.append(row)
    births = []
    for old, new in names.items():
        at_row = first_row_of(rows, new)
        old_row = first_row_of([r for _p, r in found], old)
        if at_row is None or at_row != old_row or rec.table.births.get(old) != write["lines"][old_row]:
            raise GrantRefused(TEMPLATE_SHAPE, "the template's name %s is not born at the row that bears it first" % old, cls)
        if new in rec.table.births and not standing_ok:
            raise GrantRefused(NAME_STANDS, "the name %s stands in the record already (line %d)" % (new, rec.table.births[new]), cls)
        births.append((new, at_row))
    op_axis = found[ops[0]][1]["action"].extra
    return Planned(rule, rows, sorted(births, key=lambda b: b[1]), template, key, op_axis, t_op)


def operation_rows(rec, operation, template_op, op_axis, standing_ok=False):
    """-> (the rows, [(name, index of the row that bears it first)]) of the operation's own region on the operation axis: the template operation's region row and its own holds row, decoded from the record, the operation's name and its region's name put in. GrantRefused where the template holds no such region."""
    own = [(rline, name, holds) for rline, _ax, name, holds in rec.own_regions_index().get(template_op, ())
           if getattr(line_form.decode_line(rec.lines[rline - 1], rec.table)[0].get("action"), "extra", None) == op_axis]
    if len(own) != 1 or template_op not in own[0][1] or len(own[0][2]) != 1:
        raise GrantRefused(TEMPLATE_SHAPE, "the operation %s holds %d own regions on the operation axis, each with one holds row of its own, and its region's name carries its name" % (template_op, len(own)))
    rline, region, holds = own[0]
    new = region.replace(template_op, operation)
    if new in rec.table.births and not standing_ok:
        raise GrantRefused(NAME_STANDS, "the name %s stands in the record already (line %d)" % (new, rec.table.births[new]))
    rows = []
    for p in (rline, holds[0]):
        row = line_form.decode_line(rec.lines[p - 1], rec.table)[0]
        out = {}
        for col in ("action", "object", "target"):
            v = row.get(col)
            if v is None:
                continue
            q = plain(v)
            q = operation if q == template_op else (new if q == region else q)
            out[col] = line_form.Detailed(q, v.extra) if isinstance(v, line_form.Detailed) else q
        rows.append(out)
    if first_row_of(rows, new) != 0 or rec.table.births.get(region) != rline:
        raise GrantRefused(TEMPLATE_SHAPE, "the region %s is not born at its own region row" % region)
    return rows, [(new, 0)]


def grants_for(rec, operation, at):
    """-> the Lay of a created operation's birth write when its first laid row (the operation's own region row) stands at the line `at`: the operation's own region rows, then the grants of the operation for every class of the record in the classes' order, and the names they birth with their positions; None where the record holds no grant at all. GrantRefused naming the class where one class cannot be read."""
    classes = classes_of(rec)
    plans = [one_grant(rec, operation, cls) for cls in classes]
    if not plans:
        return None          # a record that holds no grant has no openness law to lay for the operation: the birth stands as it did
    rows, births = operation_rows(rec, operation, plans[0].template_op, plans[0].op_axis)
    births = [(n, at + i) for n, i in births]
    region = (births[0][0], at, at + len(rows) - 1)
    lay = []
    for planned in plans:
        first = at + len(rows)
        rows = rows + planned.rows
        births += [(name, first + i) for name, i in planned.births]
        lay.append((planned, first, first + len(planned.rows) - 1))
    return Lay(rows, births, region, lay)
