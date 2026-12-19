#!/usr/bin/env python3
# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: build-tooling · machine register. · SPDX-License-Identifier: GPL-3.0-or-later · Copyright (C) Kelvin Chau · see LICENSE and LICENSING.md
# AWIG-SW6E BUILD 3A PART 1 (planning/exec/AWIG-SW6E-BUILD-3A-1-OF-2.md; archi's [A2], board :13008): THE KEPT TABLE OF THE OLD GATE'S READINGS.
# Step 1 of the chain asked the old Python part (src/awigos/kernel/opdefs.py) three questions over the records and definitions of the pack: term_of (the term of a record or an operation),
# declared_params and param_door_sets (the declared and the stamped input names of a definition). The old part leaves the making path: the answers are KEPT, made ONCE by one script
# (tools/refound/make_kept_old_gate.py, the only file of this set that opens the old part) into planning/method/AWIG-KEPT-OLD-GATE-READINGS-2026-12-06.tsv, one line per question:
#   <key: sha256 of the question>  TAB  <function>  TAB  <the answer, JSON>  TAB  <the old file and line the answer was read from: src/awigos/kernel/opdefs.py:N>
# The table's header carries the sha256 of the pack the questions were asked over. A question the table does not hold is a question of another pack: the reader REFUSES, by name (kept-table-other-pack).
# A line that cites no old file and line is refused at load (kept-line-cites-nothing). This module opens no file under src/awigos and imports nothing of the old part.
# NO ROW OF THE LAW TABLE IS ADDED. NON-GOAL: no offensive capability. Validate by running and reading. Full declaration: SCOPE-STATEMENT.md.
import hashlib
import json
import os
import re
import sys

sys.dont_write_bytecode = True

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
MODULE_NAME = "awigos_refound_kept_old_gate"          # the one name the tools register this module under, so that table_gen.py and lift.py read ONE instance
KEPT_REL = os.path.join("planning", "method", "AWIG-KEPT-OLD-GATE-READINGS-2026-12-06.tsv")
KEPT_PATH = os.path.join(REPO, KEPT_REL)
MAKER = "tools/refound/make_kept_old_gate.py"
FUNCTIONS = ("term_of", "declared_params", "param_door_sets")
CITE = re.compile(r"^src/awigos/[A-Za-z0-9_./-]+\.py:[1-9][0-9]*$")
SHA = re.compile(r"^[0-9a-f]{64}$")
RECORDER = [None]          # set by the one maker script alone: a callable (function name, args, kwargs) -> (True, the old part's answer, the old file and line) or (False, what it raised, the old file and line); None on every making step


class KeptRefused(Exception):
    """a question the kept table cannot answer, or a table that is not whole: `code` names the refusal."""
    def __init__(self, code, message):
        Exception.__init__(self, "%s: %s" % (code, message))
        self.code = code


class KeptReadingRaised(Exception):
    """the old part raised on this definition when the table was made; `args[0]` is the name of what it raised."""


def canon(o):
    return json.dumps(o, sort_keys=True, separators=(",", ":"), ensure_ascii=True)


def digest(o):
    return hashlib.sha256(canon(o).encode("ascii")).hexdigest()


class Packs(dict):
    """the category packs as the classifier takes them, with the digest of its content made once."""
    def __init__(self, *a, **k):
        dict.__init__(self, *a, **k)
        self.kept_digest = None


def packs_digest(packs):
    if packs is None:
        return digest(None)
    d = getattr(packs, "kept_digest", None)
    if d is None:
        d = digest(packs)
        if isinstance(packs, Packs):
            packs.kept_digest = d
    return d


def sha256_file(path):
    with open(path, "rb") as fh:
        return hashlib.sha256(fh.read()).hexdigest()


_TABLES = {}


def load(path=None):
    """-> {"pack": the pack's sha256, "files": {old file: sha256}, "lines": {key: (function, answer, cite)}}. Refuses a table that is not whole."""
    path = path or KEPT_PATH
    if path in _TABLES:
        return _TABLES[path]
    try:
        with open(path, encoding="utf-8") as fh:
            text = fh.read()
    except OSError as ex:
        raise KeptRefused("kept-table-missing", "the kept table %s cannot be read (%s)" % (path, ex))
    pack, files, lines = None, {}, {}
    for n, ln in enumerate(text.split("\n"), 1):
        if not ln:
            continue
        if ln.startswith("#"):
            w = ln[1:].split()
            if len(w) == 2 and w[0] == "PACK-SHA256" and SHA.match(w[1]):
                pack = w[1]
            elif len(w) == 4 and w[0] == "OLD-FILE" and w[2] == "sha256" and SHA.match(w[3]):
                files[w[1]] = w[3]
            continue
        f = ln.split("\t")
        if len(f) != 4 or not SHA.match(f[0]) or f[1] not in FUNCTIONS:
            raise KeptRefused("kept-table-malformed", "%s line %d is not <key> TAB <function> TAB <answer> TAB <cite>" % (path, n))
        if not CITE.match(f[3]):
            raise KeptRefused("kept-line-cites-nothing", "%s line %d cites no old file and line (%r)" % (path, n, f[3]))
        if f[0] in lines:
            raise KeptRefused("kept-table-malformed", "%s line %d repeats a key" % (path, n))
        try:
            ans = json.loads(f[2])
        except ValueError:
            raise KeptRefused("kept-table-malformed", "%s line %d holds an answer that is not JSON" % (path, n))
        lines[f[0]] = (f[1], ans, f[3])
    if pack is None:
        raise KeptRefused("kept-table-malformed", "%s carries no PACK-SHA256 header" % path)
    t = _TABLES[path] = {"pack": pack, "files": files, "lines": lines}
    return t


def hold_pack(pack_path, path=None):
    """a making step that is given the pack FILE: refuses, by name, a pack other than the one the table was made over."""
    have = sha256_file(pack_path)
    if RECORDER[0] is not None:          # the maker is making the table over this pack: there is none to hold yet
        return have
    t = load(path)
    if have != t["pack"]:
        raise KeptRefused("kept-table-other-pack", "the pack %s has sha256 %s; the kept table is made over the pack with sha256 %s" % (pack_path, have, t["pack"]))
    return have


def _encode(fn, ans):
    if fn == "term_of":
        return {"status": ans["status"], "term": ans["term"], "conflict_with": list(ans["conflict_with"] or ())}
    if fn == "declared_params":
        return sorted(ans)
    return [sorted(ans[0]), sorted(ans[1])]


def _decode(fn, v):
    if fn == "term_of":
        return {"status": v["status"], "term": v["term"], "conflict_with": list(v["conflict_with"])}
    if fn == "declared_params":
        return frozenset(v)
    return frozenset(v[0]), frozenset(v[1])


RECORDED = {}          # the maker's: key -> (function, answer, cite)


def _ask(fn, qkey, args, kwargs, path=None):
    key = digest([fn, qkey])
    rec = RECORDER[0]
    if rec is not None:
        ok, ans, cite = rec(fn, args, kwargs)
        RECORDED[key] = (fn, {"ok": _encode(fn, ans)} if ok else {"raised": type(ans).__name__}, cite)
        if not ok:
            raise ans
        return ans
    t = load(path)
    hit = t["lines"].get(key)
    if hit is None or hit[0] != fn:
        raise KeptRefused("kept-table-other-pack", "the question %s %s is not one the kept table holds: the table is made over the pack with sha256 %s, and this is a record or a definition of another pack" % (fn, key[:16], t["pack"]))
    val = hit[1]
    if "raised" in val:
        raise KeptReadingRaised(val["raised"])
    return _decode(fn, val["ok"])


class Reader(object):
    """THE OLD GATE'S THREE READINGS, answered from the kept table: the same names and the same answers as the old part's opdefs module (term_of, declared_params, param_door_sets) over the pack's own records and definitions."""
    def __init__(self, path=None):
        self.path = path

    def term_of(self, kind, definition, packs=None, name=None, view_defs=None):
        if kind not in ("record", "op") or view_defs is not None:
            raise KeptRefused("kept-table-other-pack", "the kept table holds the term of a record and of an operation of the pack, not of a %r read with view definitions" % (kind,))
        return _ask("term_of", [kind, definition, name, packs_digest(packs)], (kind, definition, packs), {"name": name}, self.path)

    def declared_params(self, d):
        return _ask("declared_params", [d], (d,), {}, self.path)

    def param_door_sets(self, d):
        return _ask("param_door_sets", [d], (d,), {}, self.path)
