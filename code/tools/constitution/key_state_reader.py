#!/usr/bin/env python3
# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: build-tooling · OS-architecture vocabulary (a standard-library reader of the state of a key: what each key of a key space is bound to and holds, after every act row below a line,
# told from the rows of the record that stand below the line and from the operation's definition rows; it opens no file, writes no row, stores no value and names no operation).
# NON-GOAL: no offensive capability.
# Validate by reading and by running its module. Full declaration: SCOPE-STATEMENT.md. · SPDX-License-Identifier: GPL-3.0-or-later · Copyright (C) Kelvin Chau · see LICENSE and LICENSING.md
"""key_state_reader.py - THE STATE OF A KEY: THE ONE READER OF A CHECK THAT READS A STATE (AWIG-SW6E PART 6, sitting 1: moved, its logic unchanged, from tools/constitution/prior_act_reader.py;
archi's ADDENDUM 37 (1) (c): 'the state-of-a-key reading STAYS in the product and moves, its logic unchanged, into a module named by what it does').

    read_axes(record, op, obj, at, tgt, details)  ->  {axis: 'passes' | 'fails'}       the axes of op of the kinds binding, kind and contains that this reader reads, each with its value at the line `at`
    listed_axes(record, op)         ->  {axis: why}                      the other axes of those kinds: the reader gives no value on them (they keep their present reading)
    state_readings(record), state_value(record, rd, obj, tgt, at), state_fold(record), key_state(record, key, at), declared_roots(record), canonical(record, value), container_of(record, value)   the reading, in full

The decider reads a check of these kinds through this module (loop.py, check_values: dr, par = _readers()); the derivations' reader (derivation_reader.py) reads every other kind. This module is a product module: it loads no proof tool and reads nothing of the old part.
WHERE THE TERMS COME FROM. Never from a list in this file: from the DEFINITION ROWS of the record (the link rows of the operation's definition: its object input and its target input, and each check instance's own parameter rows, grouped by the instance's message row, whose blob name
carries the instance's index, so the axis's n is that index plus one).
AWIG-SW6E PART RD-1: TWO MORE KINDS, READ FROM THE SAME DEFINITION ROWS (a check of the kinds binding and kind: the state of a key of the file tree at the act's line).
  binding   PASSES when the key's bound-ness is what the check requires ('bound' or 'unbound'); a binding row that requires nothing is an effect-only row (it asks nothing: PASSES).
  kind      PASSES when the class the key holds is the required one (require), or is not the forbidden one (forbid); a key bound with no class holds none (require FAILS, forbid PASSES).
  THE STATE OF THE KEYS is ONE fold over the act rows below the line (state_fold), the second side's own order: an act's effects apply only when every requirement of its binding checks held in the state before it; a gift (the class a bind gives its key: a literal,
  or the class of another key, or an input of the act) is resolved before the act's own effects; the declared root (the rows of a rule that name a root and its class) is bound from its own row and no act unbinds it. A key is the act's object or target as the
  definition rows say ('object' / 'target' of the input the check names); a key of 'container' is the key's container, the root's own spelling the separator (no root, no container read).
  THE CLASS OF A CREATED FILE FROM AN INPUT (binds_kind.param) IS UNREAD (ruled, board :12710 (4)): a key bound by such an act holds the class UNREAD, and a kind axis over it is given no value (the axis keeps its present reading); the count stands in unread_count().
  NOTE[SW6E-P5B] (archi's STATE row of 12 Dec, board :13540 (1), mtr's order :13543) contains: the state of a key's THIRD reading, with no row of the derivations. FAILS when the instance requires empty and SOME key that stands bound below the act's line has the act's key as its container; PASSES when none has; the same fold, the same container, read at the same line.
  A requirement outside the closed list (empty), a key that is no text, a fold poisoned before the line and no declared root leave the axis UNREAD (the old code passed a key that its derivation did not give: closed here).
  Each axis is READ only when its rows say the whole check; else it is LISTED with its reason (listed_axes).

THE ACT ROWS are the rows of the record below the line whose action word is the operation's name; the reader decodes a row only when its action piece matches (one index of the record, read once and kept by the record's own line list).
"""
import sys

sys.dont_write_bytecode = True

import bisect
import re

if not __package__:                    # run by its path: the repository root on the path, the package named and imported
    import os
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
    __package__ = "tools.constitution"
    __import__(__package__)
from . import loop

line_form = loop.line_form
PASSES, FAILS = "passes", "fails"
OBJECT_WORD = "object"          # the word of the definition row that names an operation's object input
INDEX_OF = re.compile(r":(\d+)$")
BINDING, KIND_CHECK, CONTAINS = "binding", "kind", "contains"          # the check kinds of the state of a key (the form's own words)
STATE_KINDS = (BINDING, KIND_CHECK, CONTAINS)
STATE_READ = (BINDING, KIND_CHECK, CONTAINS)          # the three this reader reads (NOTE[SW6E-P5B] contains: archi's STATE row of 12 Dec, board :13540 (1); mtr :13543)
EMPTY = "empty"          # NOTE[SW6E-P5B] the one requirement of the kind contains: the key holds nothing
KEY_PARAM, KEY_OF, REQUIRE_W, FORBID_W, EFFECT_W, BINDS_KIND = "key_param", "key_of", "require", "forbid", "effect", "binds_kind"
BOUND, UNBOUND, BIND, UNBIND, CONTAINER = "bound", "unbound", "bind", "unbind", "container"
TARGET_WORD = "target"          # the definition row that names an operation's target input
ROOT_WORD, ROOT_KIND_WORD = "key_space.root", "key_space.root_kind"          # the two details of a rule's rows that declare a key space's root and its class
ROOT_HELD = False          # HELD (coordinator, 5 Dec, mtr's line after :12730, archi :12726 (2)): the root's reading waits for the copy that PLACES the root as a thing of the object axis; while True no root is read, a key whose container is asked gets no value, and no value is given after an act whose requirements could not be told
UNREAD = "<unread>"          # the class of a key whose class an input of its binding act gives (ruled unread until its part)
AXIS_PREFIX = loop.SITUATION
_ROWS, _STATE, _FOLD, _ROOTS = {}, {}, {}, {}          # kept per record: the act rows by action piece (keyed by its line list) and the state's own indexes; each entry holds its key object, so a key is never reused by another list


def base(name):
    """a name without the disambiguation the table adds to it (socket#z.3zd is the input socket)"""
    return name.split("#", 1)[0] if isinstance(name, str) else name


def axis_name(op, index, kind):
    """the name the generator gives the axis of check number `index` (0-based) of the operation: sit.<OP>.<n>-<kind with a dash>"""
    return "%s%s.%d-%s" % (AXIS_PREFIX, op, index + 1, kind.replace("_", "-"))


def _name(table, piece):
    try:
        return table.names[line_form.parse_id(piece)]
    except Exception:
        return None


# ---------------------------------------------------------------------------------------------------------------------------------- AWIG-SW6E PART RD-1: THE STATE OF A KEY (binding, kind)

def roles(record):
    """-> {operation: {input: set of roles}}: the roles ('object', 'target') that the definition rows give each input of an operation. Kept per record."""
    links = record.links
    hit = _STATE.get(("roles", id(links)))
    if hit is not None and hit[0] is links and hit[1] == len(links):
        return hit[2]
    out = {}
    for frm, to, word in links:
        if isinstance(frm, str) and isinstance(to, str) and word in (OBJECT_WORD, TARGET_WORD) and base(to) not in STATE_KINDS:
            out.setdefault(frm, {}).setdefault(base(to), set()).add(word)
    _STATE[("roles", id(links))] = (links, len(links), out)
    return out


def _fits(param, val, inst):
    """whether a row of the parameter can belong to the instance by what the instance's own rows say: a class given to a key (binds_kind) belongs to an instance whose effect is bind; an effect of unbind to one that does not require its key unbound"""
    r = inst["rows"]
    if param.startswith(BINDS_KIND + "."):
        return r.get(EFFECT_W) == BIND
    if param == EFFECT_W and val == UNBIND:
        return r.get(REQUIRE_W) != UNBOUND
    return True


def state_definitions(record):
    """-> {operation: {'instances': [instance], 'why': ''}} read from the definition link rows of the check kinds binding, kind and contains. An instance starts at its key_param row and holds
    {kind, rows: {param: value}, index}; a later row of a parameter goes to the latest instance of its kind that holds none of it (a literal after the message row, an effect row at the end of the operation's rows), and where two
    instances of the kind could take it and the newest is closed, the operation's `why` says so (its axes are LISTED, nothing is guessed). The index of an instance is its message row's (the blob name's last number); an instance with no message row is the next after the one before it."""
    links = record.links
    hit = _STATE.get(("defs", id(links)))
    if hit is not None and hit[0] is links and hit[1] == len(links):
        return hit[2]
    table, out = record.table, {}
    for frm, to, word in links:
        if not isinstance(frm, str) or not isinstance(word, str) or "-" not in word or base(to) not in STATE_KINDS:
            continue
        p, v = word.split("-", 1)
        param, val = _name(table, p), _name(table, v)
        if param is None or val is None:
            continue
        kind = base(to)
        op = out.setdefault(frm, {"instances": [], "why": ""})
        insts = op["instances"]
        if param == KEY_PARAM:
            insts.append({"kind": kind, "rows": {param: val}, "index": None})
            continue
        cands = [i for i in insts if i["kind"] == kind and param not in i["rows"] and _fits(param, val, i)]
        if len(cands) == 1:
            cands[0]["rows"][param] = val
        elif cands:
            newest = [i for i in insts if i["kind"] == kind][-1]
            if newest is cands[-1] and newest["rows"].get("message") is None:
                newest["rows"][param] = val
            else:
                op["why"] = "the row %s of a check of the kind %s fits two instances and the newest is closed" % (param, kind)
        elif param not in ("message",):
            op["why"] = "the row %s of a check of the kind %s fits no open instance" % (param, kind)
    for op in out.values():
        prev = -1
        for i in op["instances"]:
            m = INDEX_OF.search(i["rows"].get("message") or "")
            i["index"] = int(m.group(1)) if m else prev + 1
            prev = i["index"]
    _STATE[("defs", id(links))] = (links, len(links), out)
    return out


def _state_reading(op, d, inst, rl):
    """the reading of one instance: {kind, state: True, role, key_of, require, forbid, effect, binds, why}"""
    r = inst["rows"]
    key_param = base(r.get(KEY_PARAM))
    got = (rl.get(op) or {}).get(key_param) or set()
    rd = {"kind": inst["kind"], "state": True, "role": None, "key_of": r.get(KEY_OF), "require": r.get(REQUIRE_W), "forbid": r.get(FORBID_W), "effect": r.get(EFFECT_W), "binds": None, "why": ""}
    for k, v in r.items():
        if k.startswith(BINDS_KIND + "."):
            rd["binds"] = (k[len(BINDS_KIND) + 1:], base(v))
    if d["why"]:
        rd["why"] = d["why"]
    elif inst["kind"] not in STATE_READ:
        rd["why"] = "the check kind %s is not read by this reader" % inst["kind"]
    elif len(got) != 1:
        rd["why"] = "the key input %s is the operation's object or target in no single row" % (key_param or "(no row)")
    elif rd["key_of"] not in (None, CONTAINER):
        rd["why"] = "the key is derived by %s, which the reader does not read" % rd["key_of"]
    else:
        rd["role"] = next(iter(got))
    return rd


def state_readings(record):
    """-> {operation: {axis: reading}} for the instances of the check kinds binding, kind and contains (the axis is the generator's, from the instance's index)"""
    rl, out = roles(record), {}
    for op, d in state_definitions(record).items():
        for inst in d["instances"]:
            out.setdefault(op, {})[axis_name(op, inst["index"], inst["kind"])] = _state_reading(op, d, inst, rl)
    return out


def declared_roots(record):
    """-> {root key: (its class or None, the line of the later of its two rows)}: the key spaces that a rule's rows declare, each read from the rule's details ROOT_WORD and ROOT_KIND_WORD (the law's own declaration), never from a list here.
    Kept per record's line list."""
    if ROOT_HELD:
        return {}
    lines = record.lines
    hit = _ROOTS.get(id(lines))
    if hit is not None and hit[0] is lines and hit[1] == len(lines):
        return hit[2]
    table, found = record.table, {}
    try:
        ids = dict((w, table.id_of(w)) for w in (ROOT_WORD, ROOT_KIND_WORD))
    except Exception:
        ids = {}
    if len(ids) == 2:
        marks = dict((":" + i + "-", w) for w, i in ids.items())
        for pos, ln in enumerate(lines, 1):
            for m, w in marks.items():
                if m in ln:
                    row = line_form.decode_line(ln, table)[0]
                    o = row.get("object")
                    if isinstance(o, line_form.Detailed) and o.extra.startswith(ids[w] + "-"):
                        val = _name(table, o.extra.split("-", 1)[1])
                        if val is not None:
                            found.setdefault(o.value, {})[w] = (val, pos)
    out = {}
    for rule in found.values():
        if ROOT_WORD in rule:
            kind = rule.get(ROOT_KIND_WORD)
            out[rule[ROOT_WORD][0]] = (kind[0] if kind else None, max(v[1] for v in rule.values()))
    _ROOTS[id(lines)] = (lines, len(lines), out)
    return out


def canonical(record, value):
    """the namespace's one spelling of a key: the declared root's own spelling leads it and the root's spelling is trimmed from both its ends (the old kernel's canon, read from the root, never typed); the root itself stands as the root; None where no root is declared or the value is no text"""
    roots = sorted(declared_roots(record))
    if not isinstance(value, str):
        return None
    if not roots:
        return value
    root = roots[0]
    while value.startswith(root):
        value = value[len(root):]
    while value.endswith(root):
        value = value[:-len(root)]
    return root + value if value else root


def container_of(record, value):
    """the key that holds `value`: its canonical spelling up to the last separator, the declared root's own spelling being the separator; the root has none; None where no root is declared or the value is no text"""
    key = canonical(record, value)
    if key is None or not declared_roots(record):
        return None
    root = sorted(declared_roots(record))[0]
    if key == root:
        return None
    return key.rsplit(root, 1)[0] or root


def _key(record, rd, role_value):
    return container_of(record, role_value) if rd["key_of"] == CONTAINER else canonical(record, role_value)


def state_fold(record):
    """-> {'hist': {key: ([lines], [(bound, class)])}, 'unread': the keys now holding the class UNREAD}: the state of every key after each act row of the binding operations, ONE walk over their rows in line order
    (the second side's: an act's effects apply when every requirement of its binding checks held before it; the gifts are resolved before its effects; a declared root is no act's to unbind). Kept per record's line list."""
    lines = record.lines
    hit = _FOLD.get(id(lines))
    if hit is not None and hit[0] is lines and hit[1] == len(lines):
        return hit[2]
    st, rl, roots = state_readings(record), roles(record), declared_roots(record)
    hist, live, merged, poison = {}, {}, [], []

    def put(key, pos, state):
        h = hist.setdefault(key, ([], []))
        h[0].append(pos)
        h[1].append(state)
    for root, (kind, pos) in sorted(roots.items(), key=lambda kv: kv[1][1]):
        live[root] = kind
        put(root, pos, (True, kind))
    defs = state_definitions(record)
    plan = {}
    for op, axes in st.items():
        rds = [(inst, _state_reading(op, defs[op], inst, rl)) for inst in defs[op]["instances"] if inst["kind"] == BINDING]
        if rds and all(rd["why"] == "" for _, rd in rds):
            plan[op] = [(inst["rows"], rd) for inst, rd in rds]
            pos_, obj = rows_of(record, op)
            tg = targets_of(record, op)
            merged.extend((p, op, obj[p], tg[p]) for p in pos_)
    merged.sort(key=lambda m: m[0])
    for pos, op, o, t in merged:
        decl = plan[op]
        val = lambda param: canonical(record, o if next(iter(rl[op].get(base(param)) or (None,))) == OBJECT_WORD else t)
        if any(rd["require"] is not None and rd["key_of"] == CONTAINER and not roots for r, rd in decl):
            poison.append(pos)          # the root is not read: the act's requirement cannot be told, so what it did is unknown from this line on
            break
        if not all(((_key(record, rd, val(r[KEY_PARAM])) in live) == (rd["require"] == BOUND)) for r, rd in decl if rd["require"] is not None):
            continue
        given = {}
        for r, rd in decl:
            if rd["binds"] is None:
                continue
            how, what = rd["binds"]
            if how == "literal":
                given[r[KEY_PARAM]] = what
            elif how == "param":
                given[r[KEY_PARAM]] = UNREAD
            else:
                given[r[KEY_PARAM]] = live.get(val(what))
        for r, rd in decl:
            key = val(r[KEY_PARAM])
            if rd["effect"] == BIND:
                live[key] = given.get(r[KEY_PARAM])
                put(key, pos, (True, live[key]))
            elif rd["effect"] == UNBIND and key not in roots:
                live.pop(key, None)
                put(key, pos, (False, None))
    out = {"hist": hist, "unread": [k for k, c in live.items() if c == UNREAD], "poison": poison[0] if poison else None}
    _FOLD[id(lines)] = (lines, len(lines), out)
    return out


def unread_count(record):
    """the number of keys that stand bound now holding the class UNREAD (a created file's class from an input: listed, not read)"""
    return len(state_fold(record)["unread"])


def key_state(record, key, at):
    """(bound, class) of the key below the line `at`"""
    h = state_fold(record)["hist"].get(key)
    if not h:
        return False, None
    i = bisect.bisect_left(h[0], at) - 1
    return h[1][i] if i >= 0 else (False, None)


def state_value(record, rd, obj, tgt, at):
    """'passes' | 'fails' | None (the reader gives no value: the key or its class is unread) for a binding or a kind check at the line"""
    if rd["kind"] == BINDING and rd["require"] is None:
        return PASSES
    value = obj if rd["role"] == OBJECT_WORD else tgt
    key = _key(record, rd, value)
    if not isinstance(value, str) or (rd["key_of"] == CONTAINER and not declared_roots(record)):
        return None
    poisoned = state_fold(record)["poison"]
    if poisoned is not None and poisoned < at:
        return None
    if rd["kind"] == CONTAINS:          # NOTE[SW6E-P5B] the key holds nothing: no key bound at the line has it as its container
        if rd["require"] != EMPTY or key is None or not declared_roots(record):
            return None
        return FAILS if any(key_state(record, k, at)[0] and container_of(record, k) == key for k in state_fold(record)["hist"]) else PASSES
    if rd["kind"] == BINDING:
        if rd["require"] not in (BOUND, UNBOUND):
            return None
        return PASSES if key_state(record, key, at)[0] == (rd["require"] == BOUND) else FAILS
    held = key_state(record, key, at)[1]
    if held == UNREAD:
        return None
    if rd["require"] is not None and held != rd["require"]:
        return FAILS
    if rd["forbid"] is not None and held == rd["forbid"]:
        return FAILS
    return PASSES


def rows_of(record, name):
    """-> ([positions], {position: object}) of the rows of the record whose action word is `name`, in line order (an index of the record's own line list: one scan, each matching row decoded once, kept)"""
    lines, table = record.lines, record.table
    ent = _ROWS.get(id(lines))
    if ent is None or ent[0] is not lines or ent[1] != len(lines):
        idx = {}
        for pos, ln in enumerate(lines, 1):
            sp = ln.split(" ", 2)
            if len(sp) > 2:
                idx.setdefault(sp[1].split(":", 1)[0], []).append(pos)
        ent = _ROWS[id(lines)] = (lines, len(lines), idx, {})
    idx, done = ent[2], ent[3]
    if name not in done:
        try:
            ident = table.id_of(name)
        except Exception:
            ident = None
        pos_, obj, tgt = [], {}, {}
        for p in idx.get(ident, ()):
            row = line_form.decode_line(lines[p - 1], table)[0]
            act = row.get("action")
            if (act.value if isinstance(act, line_form.Detailed) else act) != name:
                continue
            o = row.get("object")
            o = o.value if isinstance(o, line_form.Detailed) else o
            t = row.get("target")
            pos_.append(p)
            obj[p] = o
            tgt[p] = t.value if isinstance(t, line_form.Detailed) else t
        done[name] = (pos_, obj)
        done[(name, TARGET_WORD)] = tgt
    return done[name]


def targets_of(record, name):
    """-> {position: target} of the rows of `name` (rows_of's rows, the target column; None where the row names none)"""
    rows_of(record, name)
    return _ROWS[id(record.lines)][3][(name, TARGET_WORD)]


def listed_axes(record, op):
    """-> {axis: why} for each axis of the operation's check kinds of the state of a key (binding, kind, contains) that this reader does not read. (PART 6: the half of the old listed_axes that reads the state of a key; the half of the two older kinds is old_prior_act_readings.listed_axes.)"""
    return dict((a, rd["why"]) for a, rd in state_readings(record).get(op, {}).items() if rd["why"])


def read_axes(record, op, obj, at, tgt=None, details=None):
    """-> {axis: 'passes' | 'fails'} for the axes of the operation of the kinds binding, kind and contains that this reader reads, each at the line `at` over the object `obj` (and the target `tgt` where a check keys on it); {} for an operation with no definition rows or an object that is no name.
    An axis of the state of a key whose key or class is unread is given no value. `details` is accepted as the older call handed it and is not read here. (PART 6: the half of the old read_axes that reads the state of a key; its loop body is the old one's, for the state readings.)"""
    if not isinstance(obj, str) or not obj:
        return {}
    out = {}
    for a, rd in state_readings(record).get(op, {}).items():
        if rd["why"]:
            continue
        v = state_value(record, rd, obj, tgt, at)
        if v is not None:
            out[a] = v
    return out


if __name__ == "__main__":
    print(__doc__)
