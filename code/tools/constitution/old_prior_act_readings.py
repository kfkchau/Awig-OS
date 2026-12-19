#!/usr/bin/env python3
# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: build-tooling · OS-architecture vocabulary (a standard-library reader of the situation: the value of a prior-act axis of an act at its line, told from the rows of the
# record that stand below the line and from the operation's definition rows; it opens no file, writes no row, stores no value and names no operation).
# NON-GOAL: no offensive capability.
# Validate by reading and by running its module. Full declaration: SCOPE-STATEMENT.md. · SPDX-License-Identifier: GPL-3.0-or-later · Copyright (C) Kelvin Chau · see LICENSE and LICENSING.md
"""old_prior_act_readings.py - THE TWO OLDER READINGS OF A PRIOR-ACT AXIS (the form existence of AWIG-SW6E PART III and BUILD 5A), MOVED OUT OF tools/constitution/prior_act_reader.py (AWIG-SW6E PART 6, sitting 1) AND UNCHANGED.
THIS IS A PROOF-SIDE MODULE: the product loads none of it (the decider reads a check through the derivations' reader and the state-of-a-key reader, tools/constitution/key_state_reader.py); the scenario run (scenarios.py read_prior_axes) and the test modules of the two
readings call it. THE DERIVATIONS' READER DOUBLES BOTH READINGS (archi's ADDENDUM 37 (1) (c)); this module leaves in sitting 2 of PART 6 with the test modules that pin it. Moved, not cut: no test of the two readings is loosened and no answer of the scenario run moves.

    value of the axis for (op, object, record, line)          the axis is one of op's checks of the kind require_prior or live_present, written by the generator as  sit.<OP>.<n>-require-prior  or  sit.<OP>.<n>-live-present
    read_axes(record, op, obj, at, tgt, details)  ->  {axis: 'passes' | 'fails'}       the axes of op that this reader reads, each with its value at the line `at`
    listed_axes(record, op)         ->  {axis: why}                      the other axes of the two kinds: the reader gives no value on them (they keep their present reading)

THE READING (the old gate's, opdefs.py:3763-3790 and :3289-3350, each check read by the kind that its definition states):
  require_prior   PASSES when ANY row of the prior operation X stands below the line whose object is this act's object; else FAILS. (Any such row: a later close moves nothing.)
  live_present    PASSES when a row of X stands below the line whose object is this act's object and no later row of X's close operation (on the same object, below the line) follows it; else FAILS.
  No row below the line, no value but FAILS: a later row moves no earlier verdict (the reading is made at the act's line).

WHERE THE TERMS COME FROM. Never from a list in this file: from the DEFINITION ROWS of the record (the link rows of the operation's definition: its object input, and each check instance's own parameter rows, grouped by the instance's message row, whose blob name
carries the instance's index, so the axis's n is that index plus one). An axis is READ only when its definition rows say the whole check, and the check's key is the act's object (the check is ON THE OBJECT: pre-flight ADD3 section 2):
  require_prior   the rows hold the prior operation (action) and the parameter (param) is the operation's own object input; the field (the key F of the prior operation's own record) is the prior operation's object input, so the prior operation's act row carries it as its
                  object. A `field` row that names another input makes the axis LISTED; a field with no row is read as the prior operation's object input (the census of tests/test_awigos_sw6e_p3_the_form_existence.py checks that against the pack).
  live_present    the rows hold the open operation, the close operation, the key list and the pinned entries, each pinned entry the operation's object input and each key the open operation's object input; the close operation's own object input is that key;
                  an operation that is ITSELF the close it names reads a closer's key, which no row of the record holds: LISTED.
AWIG-SW6E BUILD 5A: a require_prior check whose key is ANOTHER input than the operation's object input is READ too, over the value that the ACT carries for that input (its object or target where the definition rows give the input that role, else the detail of its rows that names it:
  `details` = [(field, detail text)] as loop.read_details reads them) against the field of the prior operation's rows (its object or target, else the detail of its rows that names the field). An act that carries no value for the input FAILS: nothing recorded is unrelated (the owner's default).
Every other axis (a key on another input, a term the rows do not hold, another check kind) is LISTED with its reason and keeps its present reading; no value is given and none is carried for it by this reader.

THE ACT ROWS are the rows of the record below the line whose action word is the operation's name and whose object is the act's object; the reader decodes a row only when its action piece matches (one index of the record, read once and kept by the record's own line list).
"""
import sys

sys.dont_write_bytecode = True

import bisect

if not __package__:                    # run by its path: the repository root on the path, the package named and imported
    import os
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
    __package__ = "tools.constitution"
    __import__(__package__)
from . import loop
from .key_state_reader import base, axis_name, _name, roles, rows_of, targets_of, PASSES, FAILS, OBJECT_WORD, TARGET_WORD, INDEX_OF          # the helpers both sides use, one copy each (the state of a key's own module)

line_form = loop.line_form
REQUIRE, LIVE = "require_prior", "live_present"
KINDS = (REQUIRE, LIVE)
MESSAGE = "message"          # the parameter row that ends a check instance's rows
_DEFS, _PRIORS = {}, {}          # kept per record: the definition rows (keyed by the record's link list) and the prior operations' field values; each entry holds its key object, so a key is never reused by another list


def definitions(record):
    """-> {operation: {'object': its object input, 'checks': [instance]}} read from the record's definition link rows (op -> kind with a detail 'param-value', and op -> input with the word object). An instance is {kind, index, rows: {param: value}, lists: {param: [values]}}.
    Kept per record (its link list)."""
    links = record.links
    hit = _DEFS.get(id(links))
    if hit is not None and hit[0] is links and hit[1] == len(links):
        return hit[2]
    table, defs, cur = record.table, {}, {}
    for frm, to, word in links:
        if not isinstance(frm, str) or not isinstance(word, str):
            continue
        d = defs.setdefault(frm, {"object": None, "checks": []})
        if word == OBJECT_WORD and isinstance(to, str):
            d["object"] = to
            continue
        if to not in KINDS or "-" not in word:
            continue
        p, v = word.split("-", 1)
        param, val = _name(table, p), _name(table, v)
        if param is None or val is None:
            continue
        inst = cur.setdefault(frm, {"kind": to, "index": None, "rows": {}, "lists": {}})
        inst["lists"].setdefault(param, []).append(val)
        inst["rows"].setdefault(param, val)
        if param == MESSAGE:
            m = INDEX_OF.search(val)
            inst["index"] = int(m.group(1)) if m else None
            d["checks"].append(inst)
            del cur[frm]
    for d in defs.values():
        d["checks"] = [c for c in d["checks"] if c["index"] is not None]
    _DEFS[id(links)] = (links, len(links), defs)
    return defs


def readings(record):
    """-> {operation: {axis: reading}}: for each check instance of the two kinds, its axis and its reading {kind, prior, close, key, why}; `why` is '' when the axis is READ, else the reason it is LISTED. Terms only from the definition rows."""
    defs = definitions(record)
    out = {}
    for op, d in defs.items():
        for c in d["checks"]:
            ax = axis_name(op, c["index"], c["kind"])
            out.setdefault(op, {})[ax] = _reading(defs, op, d, c)
    return out


def _reading(defs, op, d, c):
    r, lists, mine = c["rows"], c["lists"], base(d["object"])
    rd = {"kind": c["kind"], "prior": None, "close": None, "key": None, "field_stated": False, "why": ""}

    def listed(why):
        rd["why"] = why
        return rd
    if mine is None:
        return listed("the operation's definition rows hold no object input")
    if c["kind"] == REQUIRE:
        x = r.get("action")
        rd["prior"] = x
        if x is None:
            return listed("the check's rows hold no prior operation")
        xo = base((defs.get(x) or {}).get("object"))
        if base(r.get("param")) != mine:
            if r.get("param") is None:
                return listed("the key is the input %s, not the operation's object input %s" % ("(no row)", mine))
            field = base(r["field"]) if "field" in r else xo          # AWIG-SW6E BUILD 5A: the key is the INPUT the check's own rows name; the field is the prior operation's own input that its rows hold (a field with no row is its object input)
            if field is None:
                return listed("the check's rows name no key field of the prior operation %s and its definition rows hold no object input" % x)
            rd["key_input"], rd["field"], rd["op"], rd["key"] = base(r["param"]), field, op, field
            return rd
        if xo is None:
            return listed("the prior operation %s holds no object input in its definition rows" % x)
        if "field" in r:
            rd["field_stated"] = True
            if base(r["field"]) != xo:
                return listed("the key field %s is not the object input %s of the prior operation %s" % (base(r["field"]), xo, x))
        rd["key"] = xo
        return rd
    x, cl = r.get("open_action"), r.get("close_action")
    rd["prior"], rd["close"] = x, cl
    if x is None:
        return listed("the check's rows hold no open operation")
    if cl is None:
        return listed("the check's rows hold no close operation (a name born after the definition is no row)")
    if cl == op:
        return listed("the operation is itself the close it names: the closer's key is no row of the record")
    xo = base((defs.get(x) or {}).get("object"))
    co = base((defs.get(cl) or {}).get("object"))
    if xo is None or co != xo:
        return listed("the open operation %s and the close operation %s do not hold one object input in their definition rows" % (x, cl))
    keys = [base(k) for k in lists.get("key_params", [])]
    pins = dict((k[len("present."):], base(v)) for k, vs in lists.items() if k.startswith("present.") for v in vs[:1])
    if not keys or not pins:
        return listed("the check's rows hold no key list or no pinned entry")
    if any(k != xo for k in keys) or any(v != mine for v in pins.values()) or any(base(k) not in keys for k in pins):
        return listed("a key or a pinned entry is another input than the object")
    rd["key"] = xo
    return rd


def standing(record, name, obj, at):
    """-> the positions below the line `at` of the rows whose action is `name` and whose object is `obj`"""
    pos_, o = rows_of(record, name)
    return [p for p in pos_[:bisect.bisect_left(pos_, at)] if o[p] == obj]


def detail_value(record, text, name):
    """AWIG-SW6E BUILD 5A: the value that a detail text holds for the input `name`, as the decider's own reading splits it (loop.DETAIL_RE, Record.id_name: the input's id, a hyphen, the typed value); a value that is an id is read as the thing it names, else as its text. None where the text is no detail of that input."""
    m = loop.DETAIL_RE.fullmatch(text) if isinstance(text, str) else None
    got = record.id_name(m.group(1)) if m else None
    if got is None or base(got) != name:
        return None
    return record.id_name(m.group(2)) or m.group(2)


def input_value(record, op, name, obj, tgt, details):
    """AWIG-SW6E BUILD 5A: the value that the ACT carries for its input `name`: the object or the target where the definition rows give the input that role, else the value of the detail of the act's rows (`details` = [(field, detail text)] as loop.read_details reads them) that names the input; None where the act carries none (an act that carries no details carries no input)."""
    role = (roles(record).get(op) or {}).get(name) or set()
    if OBJECT_WORD in role:
        return obj if isinstance(obj, str) else None
    if TARGET_WORD in role:
        return tgt if isinstance(tgt, str) else None
    for _field, text in details or ():
        v = detail_value(record, text, name)
        if v is not None:
            return v
    return None


def field_values(record, x, field):
    """AWIG-SW6E BUILD 5A: {value: the first line} of the field `field` over the rows of the prior operation x: the row's object or target where the definition rows give the field that role, else the value of the detail of the row that names the field (the written form of a recorded act: one detail a row). Kept per record's line list."""
    lines = record.lines
    ent = _PRIORS.get((id(lines), x, field))
    if ent is not None and ent[0] is lines and ent[1] == len(lines):
        return ent[2]
    pos_, obj = rows_of(record, x)
    role = (roles(record).get(x) or {}).get(field) or set()
    out = {}
    if OBJECT_WORD in role:
        for p in pos_:
            out.setdefault(obj[p], p)
    elif TARGET_WORD in role:
        tg = targets_of(record, x)
        for p in pos_:
            out.setdefault(tg[p], p)
    else:
        for p in pos_:
            row = line_form.decode_line(lines[p - 1], record.table)[0]
            for f in (OBJECT_WORD, TARGET_WORD):
                d = row.get(f)
                v = detail_value(record, d.extra, field) if isinstance(d, line_form.Detailed) else None
                if v is not None:
                    out.setdefault(v, p)
    _PRIORS[(id(lines), x, field)] = (lines, len(lines), out)
    return out


def value_of(record, rd, obj, at, tgt=None, details=None):
    """the value of one read axis for the object at the line (AWIG-SW6E BUILD 5A: a check keyed on an input other than the object is read over the value that the act carries for that input: FAILS where it carries none, and where no prior row holds it below the line)"""
    if rd.get("key_input") is not None:
        got = input_value(record, rd["op"], rd["key_input"], obj, tgt, details)
        first = field_values(record, rd["prior"], rd["field"]).get(got) if got is not None else None
        return PASSES if first is not None and first < at else FAILS
    opened = standing(record, rd["prior"], obj, at)
    if rd["kind"] == REQUIRE:
        return PASSES if opened else FAILS
    if not opened:
        return FAILS
    closed = standing(record, rd["close"], obj, at)
    return PASSES if not closed or closed[-1] < opened[-1] else FAILS


def listed_axes(record, op):
    """-> {axis: why} for each axis of the operation's two older check kinds that this reader does not read. (PART 6: the half of the old listed_axes that reads the two older kinds; the half of the state of a key is key_state_reader.listed_axes.)"""
    return dict((a, rd["why"]) for a, rd in readings(record).get(op, {}).items() if rd["why"])


def read_axes(record, op, obj, at, tgt=None, details=None):
    """-> {axis: 'passes' | 'fails'} for the axes of the operation of the two older kinds that this reader reads, each at the line `at` over the object `obj` (and the target `tgt` where a check keys on it); {} for an operation with no definition rows or an object that is no name.
    (PART 6: the half of the old read_axes that reads the two older kinds; its loop body is the old one's, for the readings.)"""
    if not isinstance(obj, str) or not obj:
        return {}
    out = {}
    for a, rd in readings(record).get(op, {}).items():
        if rd["why"]:
            continue
        v = value_of(record, rd, obj, at, tgt, details)
        if v is not None:
            out[a] = v
    return out


if __name__ == "__main__":
    print(__doc__)
