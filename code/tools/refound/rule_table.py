#!/usr/bin/env python3
# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: build-tooling · OS-architecture vocabulary (a parser and a set of row-edit verbs for a
# table of condition-and-write lines in the owner's own form, applied to the rows of a founding pack; no run state, no I/O beyond the text it is handed).
# NON-GOAL: no offensive capability. Validate by running its module. Full declaration: SCOPE-STATEMENT.md. · SPDX-License-Identifier: GPL-3.0-or-later · Copyright (C) Kelvin Chau · see LICENSE and LICENSING.md
"""rule_table.py - THE RULE TABLE: the owner's condition-and-write line, parsed, and the verbs that apply it to ONE row (AWIG-REFOUND-T1, T1B).

THE LINE FORM (one line, one write, an id first; blank lines and lines starting with # are ignored):

    R001 IF [NOT] <path> <is|has|startswith|in> <value> [AND [NOT] <path> <op> <value>]... THEN <verb> ...

    R001 IF actor is PC_RUNTIME THEN ADD target WITH [x;y]          (the owner's sentence: "if field X says Y, add to field A with [B;C]")
    R002 IF action is CREATE-RULE AND NOT payload.scope is "space:root" THEN DROP payload.rule_id

A rule that must write two fields is TWO lines with the same condition, each its own id, so each write is audited alone. Keywords, operators and verbs are
read in either case; paths and values are case-sensitive. There is NO OR: two lines do it, each audited alone.

PATH      the row fields actor, action, object, rule_cited, target and payload, then dotted keys into dicts: payload.definition.description. A key that holds
          a space or a dot is written in double quotes: payload.levels."human user". A path may pass through the items of a list: payload.levels[].op. In a
          condition such a path holds if ANY item satisfies it; in DROP, RENAME, SET and REPLACE it acts on EVERY item that is a dict. A write path never ends in [],
          and ADD and MOVE do not take [] at all.
VALUE     one word, or a double-quoted string (backslash-quote and backslash-backslash escape), or a list [a;b;c] whose items are words or quoted strings.
          @<path>   (a write only) the value at that path of the INPUT row, as it is (a list copies as a list); a path that is not in the input row refuses the run
          #true #false #null #12   the JSON value, not text (SET payload.root WITH #true writes a boolean; a bare 12 is the string "12")
          A quoted value is always text, so "@x" and "#true" in quotes are text.
CONDITION is  the value at the path, as text, equals the value (strings as they are; numbers, true, false, null as their JSON text); a #-value compares as JSON
          has   a list at the path holds the value as an item; a dict holds it as a key; a string contains it
          startswith  a string at the path starts with the value
          in    the value at the path, as text, is one item of the given list
          A path that is not in the row makes the condition false (so under NOT it holds). EVERY CONDITION READS THE ROW AS THE INPUT HAD IT, never as an earlier
          line left it. The conditions of one line are ANDed; a NOT inverts the one condition it stands before.
VERBS     ADD path WITH v|[a;b]|@p  add the items to the list at the path (made if absent); an item already there is not added twice; a non-list is refused.
                                    Two ADD lines holding on one row and writing one list path are NOT a conflict: the items are added in line-id order.
          SET path WITH v|[a;b]|@p|#j   the path now holds the string, the list of strings, the copied value or the JSON value
          DROP path                 the key leaves its parent (a key that is not there is no change)
          MOVE path WITH path2      the value goes to path2 and the key leaves path; path2 already holding a key is refused
          RENAME path WITH name     the last key of the path is called name, in the same place among its siblings; a name already used is refused
          REPLACE path WITH [old;new]   every occurrence of old inside the string at the path becomes new; a value that is not a string is refused
          INSERT AFTER|BEFORE row WITH {json}   one new row beside each matched row; the object holds row fields only; a string value in it that begins with @ is
                                    replaced by the input row's value at that path; inserted rows follow (or precede) the anchor in line-id order; no line is
                                    ever matched against an inserted row
          CUT row                   the whole row leaves the pack
          FOLD row WITH object-text the whole row leaves; the row it folds into is the ONE surviving row whose object is object-text (none or more than
                                    one refuses the run); the trail records that destination, and no content moves (the content is the table's own lines)
"""
import copy
import json
import re

ROW_FIELDS = ("actor", "action", "object", "rule_cited", "target", "payload")
VERBS = ("ADD", "SET", "DROP", "MOVE", "RENAME", "CUT", "FOLD", "REPLACE", "INSERT")
OPS = ("is", "has", "startswith", "in")
PLACES = ("AFTER", "BEFORE")
_ID = re.compile(r"[A-Za-z][A-Za-z0-9_-]*$")


class TableError(Exception):
    """A table line the tool will not read, or a write it will not make. The run is refused; nothing is written."""


class _ItemsMark(object):
    """The [] segment of a path: 'every item of the list here'. One object, compared by identity, so a key that is literally called [] is not it."""
    __slots__ = ()

    def __repr__(self):
        return "[]"


ITEMS = _ItemsMark()


class Copy(object):
    """A value written @<path>: the value at that path of the input row."""
    __slots__ = ("path",)

    def __init__(self, path):
        self.path = path

    def __eq__(self, other):
        return isinstance(other, Copy) and self.path == other.path

    def __hash__(self):
        return hash(("copy", self.path))

    def __repr__(self):
        return "Copy(%s)" % path_text(self.path)


class Typed(object):
    """A value written #true #false #null #12: that JSON value, not text."""
    __slots__ = ("value",)

    def __init__(self, value):
        self.value = value

    def __eq__(self, other):
        return isinstance(other, Typed) and _same(self.value, other.value)

    def __hash__(self):
        return hash(("typed", json.dumps(self.value)))

    def __repr__(self):
        return "Typed(%s)" % json.dumps(self.value)


def _same(a, b):
    """JSON equality that keeps true apart from 1 (Python's == does not)."""
    return json.dumps(a, sort_keys=True) == json.dumps(b, sort_keys=True)


class Line(object):
    __slots__ = ("id", "lineno", "cond_path", "op", "cond_value", "verb", "path", "with_value", "text", "conds", "place")

    def __init__(self, id, lineno, cond_path, op, cond_value, verb, path, with_value, text, conds=None, place=None):
        self.id, self.lineno, self.cond_path, self.op, self.cond_value = id, lineno, cond_path, op, cond_value
        self.verb, self.path, self.with_value, self.text = verb, path, with_value, text
        # the conditions of the line: (negated, path, op, value), all ANDed; cond_path, op and cond_value are the first of them
        self.conds = conds if conds is not None else ((False, cond_path, op, cond_value),)
        self.place = place

    def signature(self):
        """What the line writes: two lines with the same signature on one row are one write, not a conflict."""
        return (self.verb, self.path, self.with_value, self.place)

    def written_paths(self):
        """The paths a matched line touches on a row; () is the whole row; an INSERT touches no path of the matched row."""
        if self.verb in ("CUT", "FOLD"):
            return [()]
        if self.verb == "INSERT":
            return []
        if self.verb == "MOVE":
            return [self.path, self.with_value]
        if self.verb == "RENAME":
            return [self.path, self.path[:-1] + (self.with_value,)]
        return [self.path]


def natural_key(text):
    return [int(p) if p.isdigit() else p for p in re.split(r"(\d+)", text)]


def path_text(path):
    """A path tuple back to the dotted form, quoting a segment that needs it; the items mark is written []."""
    if path == ():
        return "row"
    out = ""
    for s in path:
        if s is ITEMS:
            out += "[]"
        else:
            seg = s if re.match(r"[^\s\".\[\];]+$", s) else json.dumps(s, ensure_ascii=False)
            out += ("." + seg) if out else seg
    return out


# --------------------------------------------------------------------------------------------------------------------------------- the scanner

class _Scan(object):
    def __init__(self, text, where):
        self.s, self.i, self.where = text, 0, where

    def fail(self, why):
        raise TableError("%s: %s (at column %d of: %s)" % (self.where, why, self.i + 1, self.s))

    def ws(self):
        while self.i < len(self.s) and self.s[self.i].isspace():
            self.i += 1

    def end(self):
        self.ws()
        return self.i >= len(self.s)

    def word(self):
        """A bare run up to whitespace."""
        self.ws()
        j = self.i
        while j < len(self.s) and not self.s[j].isspace():
            j += 1
        if j == self.i:
            self.fail("a word was expected")
        w, self.i = self.s[self.i:j], j
        return w

    def peek(self):
        """The next bare word without taking it ('' at the end)."""
        keep = self.i
        self.ws()
        j = self.i
        while j < len(self.s) and not self.s[j].isspace():
            j += 1
        w = self.s[self.i:j]
        self.i = keep
        return w

    def quoted(self):
        if self.s[self.i] != '"':
            self.fail("a double quote was expected")
        j, out = self.i + 1, []
        while j < len(self.s):
            c = self.s[j]
            if c == "\\" and j + 1 < len(self.s) and self.s[j + 1] in '"\\':
                out.append(self.s[j + 1])
                j += 2
            elif c == '"':
                self.i = j + 1
                return "".join(out)
            else:
                out.append(c)
                j += 1
        self.fail("a quoted string is not closed")

    def segment(self):
        if self.i < len(self.s) and self.s[self.i] == '"':
            seg = self.quoted()
        else:
            j = self.i
            while j < len(self.s) and not self.s[j].isspace() and self.s[j] not in '."[];':
                j += 1
            seg, self.i = self.s[self.i:j], j
        if seg == "":
            self.fail("an empty key in a path")
        return seg

    def path(self, items=True):
        self.ws()
        segs = [self.segment()]
        while True:
            while self.s.startswith("[]", self.i):
                if not items:
                    self.fail("a path into the items of a list is not allowed here")
                self.i += 2
                segs.append(ITEMS)
            if self.i < len(self.s) and self.s[self.i] == ".":
                self.i += 1
                segs.append(self.segment())
                continue
            break
        if self.i < len(self.s) and self.s[self.i] == "[":
            self.fail("only [] (every item of a list) may follow a key in square brackets")
        if self.i < len(self.s) and not self.s[self.i].isspace():
            self.fail("unexpected character %r after a path" % self.s[self.i])
        if segs[0] not in ROW_FIELDS:
            self.fail("%r is not a row field (the row fields are %s)" % (segs[0], ", ".join(ROW_FIELDS)))
        return tuple(segs)

    def typed(self, tok):
        body = tok[1:]
        if body == "true":
            return Typed(True)
        if body == "false":
            return Typed(False)
        if body == "null":
            return Typed(None)
        if re.match(r"-?[0-9]+$", body):
            return Typed(int(body))
        self.fail("%r is not a typed value (#true, #false, #null or #<integer>); write text in double quotes" % tok)

    def value(self):
        self.ws()
        if self.i >= len(self.s):
            self.fail("a value was expected")
        c = self.s[self.i]
        if c == '"':
            return self.quoted()
        if c == "@":
            self.i += 1
            return Copy(self.path(items=False))
        if c == "[":
            self.i += 1
            items = []
            while True:
                self.ws()
                if self.i >= len(self.s):
                    self.fail("a list is not closed")
                if self.s[self.i] == '"':
                    items.append(self.quoted())
                else:
                    j = self.i
                    while j < len(self.s) and not self.s[j].isspace() and self.s[j] not in '";[]':
                        j += 1
                    if j == self.i:
                        self.fail("an empty list item")
                    if self.s[self.i] in "@#":
                        self.fail("a list item that begins with @ or # must be written in double quotes (a copy or a typed value is not a list item)")
                    items.append(self.s[self.i:j])
                    self.i = j
                self.ws()
                if self.i < len(self.s) and self.s[self.i] == ";":
                    self.i += 1
                    continue
                if self.i < len(self.s) and self.s[self.i] == "]":
                    self.i += 1
                    return tuple(items)
                self.fail("a list item must be followed by ; or ]")
        j = self.i
        while j < len(self.s) and not self.s[j].isspace() and self.s[j] not in '";[]':
            j += 1
        if j == self.i:
            self.fail("a value was expected")
        v, self.i = self.s[self.i:j], j
        if v.startswith("#"):
            return self.typed(v)
        return v

    def keyword(self, want):
        w = self.word()
        if w.upper() != want:
            self.i -= len(w)
            self.fail("%s was expected, found %r" % (want, w))


def _templated(obj, sc):
    """The object of an INSERT with every string that begins with @ turned into a Copy (its path read now, so a bad one refuses at the table line)."""
    if isinstance(obj, str):
        if obj.startswith("@"):
            sub = _Scan(obj[1:], sc.where + ", inside the INSERT object")
            p = sub.path(items=False)
            if not sub.end():
                sub.fail("text after the path of a copy")
            return Copy(p)
        return obj
    if isinstance(obj, dict):
        return dict((k, _templated(v, sc)) for k, v in obj.items())
    if isinstance(obj, list):
        return [_templated(v, sc) for v in obj]
    return obj


def parse_line(text, lineno=0):
    """One table line -> a Line, or TableError naming the line."""
    where = "table line %d" % lineno
    sc = _Scan(text.strip(), where)
    lid = sc.word()
    if not _ID.match(lid):
        sc.fail("the line id %r is not a letter followed by letters, digits, - or _" % lid)
    sc.keyword("IF")
    conds = []
    while True:
        neg = False
        if sc.peek().upper() == "NOT":
            sc.word()
            neg = True
        cpath = sc.path()
        op = sc.word().lower()
        if op not in OPS:
            sc.fail("the condition word %r is not one of %s" % (op, ", ".join(OPS)))
        cval = sc.value()
        if isinstance(cval, Copy):
            sc.fail("a copy (@path) is for a write, not for a condition")
        if op == "in":
            if isinstance(cval, Typed):
                sc.fail("'in' takes words, not a typed value")
            if isinstance(cval, str):
                cval = (cval,)
        elif isinstance(cval, tuple):
            sc.fail("%r takes one value, not a list" % op)
        elif isinstance(cval, Typed) and op not in ("is", "has"):
            sc.fail("%r takes text, not a typed value" % op)
        conds.append((neg, cpath, op, cval))
        nxt = sc.word()
        if nxt.upper() == "AND":
            continue
        if nxt.upper() == "THEN":
            break
        sc.i -= len(nxt)
        if nxt.upper() == "OR":
            sc.fail("there is no OR (two lines do it, each audited alone)")
        sc.fail("AND or THEN was expected, found %r" % nxt)
    verb = sc.word().upper()
    if verb not in VERBS:
        sc.fail("the verb %r is not one of %s (a verb that is not in the list is priced for T2, not invented here)" % (verb, ", ".join(VERBS)))
    first = conds[0]

    def make(path, wval, place=None):
        return Line(lid, lineno, first[1], first[2], first[3], verb, path, wval, text.strip(), tuple(conds), place)

    if verb == "INSERT":
        place = sc.word().upper()
        if place not in PLACES:
            sc.fail("INSERT is followed by AFTER or BEFORE, found %r" % place)
        w = sc.word()
        if w != "row":
            sc.fail("INSERT acts beside the whole row; write the word row, not %r" % w)
        sc.keyword("WITH")
        rest = sc.s[sc.i:].strip()
        if not rest:
            sc.fail("INSERT needs a JSON object after WITH")
        try:
            obj = json.loads(rest)
        except ValueError as e:
            sc.fail("the INSERT row is not one JSON object to the end of the line (%s)" % e)
        if not isinstance(obj, dict):
            sc.fail("the INSERT row must be a JSON object")
        bad = [k for k in obj if k not in ROW_FIELDS]
        if bad:
            sc.fail("the INSERT row holds %s, which are not row fields (the row fields are %s)" % (", ".join(repr(k) for k in bad), ", ".join(ROW_FIELDS)))
        sc.i = len(sc.s)
        return make((), _templated(obj, sc), place)
    if verb in ("CUT", "FOLD"):
        w = sc.word()
        if w != "row":
            sc.fail("%s acts on the whole row; write the word row, not %r" % (verb, w))
        path = ()
    else:
        path = sc.path()
        if path[-1] is ITEMS:
            sc.fail("a write path never ends in [] (name a key inside the items)")
        if ITEMS in path and verb in ("ADD", "MOVE"):
            sc.fail("%s does not go through the items of a list (it is not in the forms)" % verb)
    wval = None
    sc.ws()
    if not sc.end():
        sc.keyword("WITH")
        if verb == "MOVE":
            wval = sc.path(items=False)
        else:
            wval = sc.value()
    if not sc.end():
        sc.fail("text after the end of the line")
    if verb in ("DROP", "CUT") and wval is not None:
        sc.fail("%s takes no WITH" % verb)
    if verb in ("ADD", "SET", "MOVE", "RENAME", "FOLD", "REPLACE") and wval is None:
        sc.fail("%s needs a WITH" % verb)
    if verb in ("RENAME", "FOLD", "REPLACE", "MOVE") and isinstance(wval, (Copy, Typed)):
        sc.fail("%s takes text, not a copy or a typed value" % verb)
    if verb in ("RENAME", "FOLD") and isinstance(wval, tuple):
        sc.fail("%s takes one word, not a list" % verb)
    if verb == "RENAME" and not re.match(r"[^\s\[\];]+$", wval):
        sc.fail("the new name %r cannot be used (no whitespace, brackets or semicolons)" % wval)
    if verb == "REPLACE":
        if not isinstance(wval, tuple) or len(wval) != 2:
            sc.fail("REPLACE takes exactly [old;new]")
        if wval[0] == "":
            sc.fail("REPLACE needs a non-empty old text")
    return make(path, wval)


def parse_table(text):
    """The whole table text -> the lines in id order (natural order: R2 before R10). Duplicate ids refuse."""
    lines, seen = [], {}
    for n, raw in enumerate(text.split("\n"), 1):
        t = raw.strip()
        if not t or t.startswith("#"):
            continue
        ln = parse_line(t, n)
        if ln.id in seen:
            raise TableError("table line %d: the id %s is already used on line %d" % (n, ln.id, seen[ln.id]))
        seen[ln.id] = n
        lines.append(ln)
    lines.sort(key=lambda l: natural_key(l.id))
    return lines


# --------------------------------------------------------------------------------------------------------------------------------- reading a row

_MISSING = object()


def get(row, path):
    cur = row
    for seg in path:
        if isinstance(cur, dict) and seg in cur:
            cur = cur[seg]
        else:
            return _MISSING
    return cur


def values_at(row, path):
    """Every value the path reaches: one for a plain path (none if it is not there), one per item for a path through [] ."""
    curs = [row]
    for seg in path:
        nxt = []
        for cur in curs:
            if seg is ITEMS:
                if isinstance(cur, list):
                    nxt.extend(cur)
            elif isinstance(cur, dict) and seg in cur:
                nxt.append(cur[seg])
        curs = nxt
    return curs


def leaf_text(v):
    if isinstance(v, str):
        return v
    if v is None or isinstance(v, (bool, int, float)):
        return json.dumps(v)
    return None


def _test(v, op, want):
    typed = isinstance(want, Typed)
    if op == "is":
        if typed:
            return _same(v, want.value)
        t = leaf_text(v)
        return t is not None and t == want
    if op == "has":
        if isinstance(v, list):
            if typed:
                return any(_same(x, want.value) for x in v)
            return any(leaf_text(x) == want for x in v)
        if typed:
            return False
        if isinstance(v, dict):
            return want in v
        if isinstance(v, str):
            return want in v
        return False
    if op == "startswith":
        return isinstance(v, str) and v.startswith(want)
    if op == "in":
        t = leaf_text(v)
        return t is not None and t in want
    return False


def condition_holds(line, row):
    results = []
    for neg, path, op, want in line.conds:
        r = any(_test(v, op, want) for v in values_at(row, path))
        results.append((not r) if neg else r)
    return all(results)


# --------------------------------------------------------------------------------------------------------------------------------- the verbs

def _parent(row, path, create, line):
    cur = row
    for seg in path[:-1]:
        if isinstance(cur, dict) and seg in cur:
            cur = cur[seg]
        elif create and isinstance(cur, dict):
            cur[seg] = {}
            cur = cur[seg]
        else:
            if create:
                raise TableError("line %s: %s cannot be written, the key %r sits inside something that is not a dict" % (line.id, path_text(path), seg))
            return None
        if not isinstance(cur, dict):
            if create:
                raise TableError("line %s: %s cannot be written, %r holds a value that is not a dict" % (line.id, path_text(path), seg))
            return None
    return cur


def _parents(row, path, create, line):
    """Every dict that holds the last key of the path: one for a plain path, one per dict item for a path through [] (items that are not dicts are skipped;
    a list that is not there has no items, and is never made)."""
    if ITEMS not in path:
        p = _parent(row, path, create, line)
        return [] if p is None else [p]
    curs = [row]
    for j, seg in enumerate(path[:-1]):
        nxt = []
        for cur in curs:
            if seg is ITEMS:
                if isinstance(cur, list):
                    nxt.extend(x for x in cur if isinstance(x, (dict, list)))
            elif isinstance(cur, dict):
                if seg in cur:
                    nxt.append(cur[seg])
                elif create and ITEMS not in path[j + 1:]:
                    cur[seg] = {}
                    nxt.append(cur[seg])
        curs = nxt
    return [c for c in curs if isinstance(c, dict)]


def _items(w):
    return list(w) if isinstance(w, tuple) else [w]


def _copy_of(src, path, line):
    v = get(src, path)
    if v is _MISSING:
        raise TableError("line %s: the copy @%s has no source, the input row holds nothing at that path" % (line.id, path_text(path)))
    return copy.deepcopy(v)


def _value_of(w, src, line):
    if isinstance(w, Copy):
        return _copy_of(src, w.path, line)
    if isinstance(w, Typed):
        return w.value
    if isinstance(w, tuple):
        return list(w)
    return w


def _add_items(w, src, line):
    if isinstance(w, Copy):
        v = _copy_of(src, w.path, line)
        return v if isinstance(v, list) else [v]
    if isinstance(w, Typed):
        return [w.value]
    return _items(w)


def _has(lst, item):
    return any(_same(x, item) for x in lst)


def _resolved(tmpl, src, line):
    if isinstance(tmpl, Copy):
        return _copy_of(src, tmpl.path, line)
    if isinstance(tmpl, dict):
        return dict((k, _resolved(v, src, line)) for k, v in tmpl.items())
    if isinstance(tmpl, list):
        return [_resolved(v, src, line) for v in tmpl]
    return tmpl


def make_insert(line, src):
    """The new row an INSERT line makes beside a matched row: its object with every @path replaced by the INPUT row's value (src)."""
    return _resolved(line.with_value, src, line)


def apply_edit(row, line, src=None):
    """Apply ONE matched line's write to the row IN PLACE (the caller hands it a copy, and the INPUT row as src for the @ copies; given no src, the row
    itself is the source). CUT, FOLD and INSERT are the runner's, not an edit of a row."""
    src = row if src is None else src
    verb, path, w = line.verb, line.path, line.with_value
    if verb == "SET":
        for par in _parents(row, path, True, line):
            par[path[-1]] = _value_of(w, src, line)
    elif verb == "ADD":
        par = _parent(row, path, True, line)
        want = _add_items(w, src, line)
        cur = par.get(path[-1], _MISSING)
        if cur is _MISSING:
            out = []
            for it in want:
                if not _has(out, it):
                    out.append(it)
            par[path[-1]] = out
        elif isinstance(cur, list):
            for it in want:
                if not _has(cur, it):
                    cur.append(it)
        else:
            raise TableError("line %s: ADD needs a list at %s, the row holds a %s there" % (line.id, path_text(path), type(cur).__name__))
    elif verb == "DROP":
        for par in _parents(row, path, False, line):
            if path[-1] in par:
                del par[path[-1]]
    elif verb == "REPLACE":
        for par in _parents(row, path, False, line):
            if path[-1] in par:
                v = par[path[-1]]
                if not isinstance(v, str):
                    raise TableError("line %s: REPLACE needs a string at %s, the row holds a %s there" % (line.id, path_text(path), type(v).__name__))
                par[path[-1]] = v.replace(w[0], w[1])
    elif verb == "MOVE":
        par = _parent(row, path, False, line)
        if par is None or path[-1] not in par:
            return
        dest = w
        if dest[:len(path)] == path or path[:len(dest)] == dest:
            raise TableError("line %s: MOVE from %s to %s: one path holds the other" % (line.id, path_text(path), path_text(dest)))
        dpar = _parent(row, dest, True, line)
        if dest[-1] in dpar:
            raise TableError("line %s: MOVE to %s: that key is already there" % (line.id, path_text(dest)))
        value = par.pop(path[-1])
        dpar[dest[-1]] = value
    elif verb == "RENAME":
        for par in _parents(row, path, False, line):
            if path[-1] not in par or path[-1] == w:
                continue
            if w in par:
                raise TableError("line %s: RENAME %s to %s: that key is already there" % (line.id, path_text(path), w))
            items = list(par.items())
            par.clear()
            for k, v in items:
                par[w if k == path[-1] else k] = v
    else:
        raise TableError("line %s: %s is not a row edit" % (line.id, verb))


def conflicts(matched):
    """matched: the lines that hold on ONE row. -> a list of messages, one per pair that write the same path (or one inside the other) with different writes.
    Two ADD lines of one list path are not a pair (their items merge in line-id order); an INSERT writes no path, and refuses only beside a row that is removed."""
    out = []
    for a in range(len(matched)):
        for b in range(a + 1, len(matched)):
            la, lb = matched[a], matched[b]
            if la.verb == "INSERT" or lb.verb == "INSERT":
                other = lb if la.verb == "INSERT" else la
                if other.verb in ("CUT", "FOLD"):
                    out.append("lines %s and %s: one inserts beside a row the other removes (%s row / INSERT row)" % (la.id, lb.id, other.verb))
                continue
            if la.signature() == lb.signature():
                continue
            if la.verb == "ADD" and lb.verb == "ADD" and la.path == lb.path:
                continue
            hit = None
            for pa in la.written_paths():
                for pb in lb.written_paths():
                    n = min(len(pa), len(pb))
                    if hit is None and pa[:n] == pb[:n]:
                        hit = pa if len(pa) <= len(pb) else pb
            if hit is not None:
                out.append("lines %s and %s both write %s (%s %s / %s %s)" % (la.id, lb.id, path_text(hit), la.verb, path_text(la.path), lb.verb, path_text(lb.path)))
    return out
