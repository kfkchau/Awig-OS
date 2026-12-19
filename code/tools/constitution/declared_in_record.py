#!/usr/bin/env python3
# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: build-tooling · OS-architecture vocabulary (a standard-library tool that reads a scratch COPY of the refounded record, finds the old views and folds that already stand in it as rows,
# derives each one's declaration from the old fold code by reading it (the fold's function, the rows it reads, what it keeps; a narrowing view from its parent view's declaration), and writes a second copy with the declaration rows added after the last row, in the reader's form (tools/views/reader.py), each citing the decided rule of the copy that allows the owner's act;
# it also declares one view per actor class; it opens no file of the record, edits no reader, signs nothing and decides nothing).
# NON-GOAL: no offensive capability.
# Validate by reading and by running its module. Full declaration: SCOPE-STATEMENT.md. · SPDX-License-Identifier: GPL-3.0-or-later · Copyright (C) Kelvin Chau · see LICENSE and LICENSING.md
"""declared_in_record.py - THE VIEWS DECLARED IN THE RECORD (AWIG-VW1 re-cut 1; design/79 v0.35 section 9, word 24, L25; mtr :9714 (3), :9715).

    python3 -I tools/views/declared_in_record.py --in COPYDIR --out OUTDIR [--evidence EVDIR]     read COPYDIR (candidate-founding.lines, candidate-names.tsv, blobs/), write the copy with the declaration rows added to OUTDIR, the
                                                                                                   evidence files (FOLD-TO-DECLARATION.tsv, VIEW-KEY.tsv, VIEWS-DECLARED.txt, CHECKS.txt) to EVDIR
    python3 -I tools/views/declared_in_record.py --in COPYDIR --out OUTDIR --plants                 the three plants, each made on a copy of the output and each red; the unplanted control green

WHAT IT DOES. The 42 old views (CREATE-VIEW rows) and the 16 folds (bare CREATE-INFO rows) already STAND in the copy: this tool births none of them (L25: a second birth is refused by name). For each fold it reads the old code (src/awigos/kernel/views.py and authority.py,
by ast, read only): the function that computes it, the operations it reads, whether it keeps the latest row per key, the earlier rows or every row, and what its kind cannot hold; the VE4 kind that holds it is derived from that. Each declaration is written as rows in the
reader's form (vkind, vfor, vmeasure, vshows, vregion, vunion, vpreserves, vloses), by the owner, after the last row (a y row). A fold the reader's kinds cannot hold is a line of VIEW-KEY.tsv (for archi), never a new word. One view per actor class is declared (thing, declaration,
nesting link to its viewer); the OS's view is nested in the body SYSTEM and alone shows ids and exact times. An alias is a relationship row of the thing to a name by hash (the row's payload slot holds sha256:<hex>, the text is the blob), never text in a row.

THE THIRD RUN (mtr :9753, 8 Nov). (1) The four rule folds test the payload key rule_id over every row of the store; the class of rows the key stands for is the rows of the operations that write it, found by command (rule_id_writers: the pack's records, the pack's operation definitions, src by ast), and the folds are declared over
those operations' classes. (2) The reader is given the copy's lines as they are (Record(..., blobs=dir)): the alias hand-over, the box-number hand-over and the viewer-id spelling are gone. (4) A viewer resolves in the ACTOR family (the things born by CREATE-ACTOR) only: the information thing owner#z.2n2 resolves to the owner actor.
(5) A narrowing view takes its dimension and value from the old code's own seed (the pack's derive spec of the view), cross-checked with the copy's where row, and its parent's declaration narrowed by that one dimension; a dimension the copy holds no class for is listed with the line of views.py that computes it. NOT DONE, plan stop (b), named in VIEW-KEY.tsv:
the composite kind (the latest per thing intersected with existence E=1, archi :9746 (2)) and the declaration words as dimensions of the view thing in DF1's definition form (mtr :9753 (3)): the reader holds neither, so no workaround is built.

THE FOURTH RUN (mtr :9817, 8 Nov; VE4 resume 3 closed :9815). (1) Every declaration row is a row of the action CREATE-VIEW whose OBJECT is the view with the detail `<declaration word>-<value>`, the word written as its id (class Word, resolved when the rows are assembled); the old form (the word as the action) is no longer written.
(2) Every alias is a CREATE-VIEW row, the thing the object with the detail `alias-<blob id>`, the viewer the target; the text is a blob thing born before it (CREATE-INFO, object detail sha256:<hex>), the file blobs/<hex> of the content store. (3) A blob thing is named by its carrier and parameter by the record's own names ("the enforced_by of ROOT-NEG-5");
a thing with no name in the record is LISTED, and a view that holds it declares the loss (vhides object -> the object field is a declared loss), never an id shown. (4) active_rules and permissions take the kind in-force, op_definitions composite. (5) One definition row per declaration word (CREATE-RELATIONSHIP <word> <kind>:field-kind), the kind read from the field kinds the copy holds; a word no held kind fits is LISTED.

THE ONE DEFINITION (the build method 3c rule 11). Every reading of membership of a row in a region is the reader's call of words.region (rd.select, rd.in_region); every region of the store is read through the store's own query (rd.Record, rq). This module defines none.
"""
import sys

sys.dont_write_bytecode = True

import ast
import hashlib
import json
import os
import re
import shutil
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
VIEWS_PY = os.path.join(REPO, "src", "awigos", "kernel", "views.py")
AUTH_PY = os.path.join(REPO, "src", "awigos", "kernel", "authority.py")
SRC_DIR = os.path.join(REPO, "src", "awigos")
PACK_JSON = os.path.join(REPO, "src", "awigos", "founding", "founding-pack.json")


if not __package__:                    # run by its path: the repository root on the path, the package named and imported
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
    __package__ = "tools.constitution"
    __import__(__package__)
from . import words
from . import region_query as rq
from . import reader as rd
lf = rd.line_form
KC_NAME = "awigos_constitution_kept_old_code"


def _kc():
    """AWIG-SW6E BUILD 3A PART 2: the kept-table reader, one instance under the one name. The making step reads the old code's readings (the folds of views.py and authority.py, the writers of rule_id) from the KEPT TABLE, made once by tools/constitution/make_kept_old_code.py."""
    import importlib.util
    mod = sys.modules.get(KC_NAME)
    if mod is None:
        spec = importlib.util.spec_from_file_location(KC_NAME, os.path.join(HERE, "kept_old_code.py"))
        mod = importlib.util.module_from_spec(spec)
        sys.modules[KC_NAME] = mod
        spec.loader.exec_module(mod)
    return mod

MAKER = "owner"                        # the owner makes the declarations (archi :9585 (1)); the creator is the first owner
VIEW_KIND_CLASS = "class:view"          # AWIG-SW6E PART KD-1: the kind class of the views that the frame of kinds bears (the spelling of loop.KIND_CLASS_PREFIX and the kind 'view'); the copy's class views link into it as every other view does
NS_ACT = "op:CREATE-RELATIONSHIP"
CLASS_NAMES = ("human", "ai", "program", "system", "counterparty", "human-user", "LLM-model", "user-application", "service", "driver", "firmware", "OS")
CLASS_MEASURE = 86400                  # NOTE[VW1] scratch default for every non-OS view: one day. The old record's own time form is ISO-8601 UTC at microsecond resolution (reconcile.py:85), exact, which only the OS may show; the owner's setting replaces this (:9671)
OS_MEASURE = 1
AXIS_OF_COLUMN = {"actor": "actor_class"}
CREATE_VIEW, BLOB_ACT, GHOST = "CREATE-VIEW", "CREATE-INFO", "blob:ghost-of-an-alias-text"
HASH_PREFIX = rd.HASH_PREFIX
CITED_ACTS = ("CREATE-VIEW", "CREATE-INFO", NS_ACT)   # the acts of this build that a decided rule of the copy can name: the declaration and the alias (CREATE-VIEW, archi :9746 (1)), the birth of a word or a blob (CREATE-INFO), the nesting link and the definition row (CREATE-RELATIONSHIP)
RULE_CLASS_PREFIXES = ("DRAFTS.", "RULES.")          # NOTE[BLOCK1] mtr :9827 (3): the classes of the rule things on the object axis (the objects of the draft-rule rows are held by the DRAFTS.* classes; RULES.* where it holds rules)
FAMILY_CITE = "OPENNESS-GRANT"          # NOTE[BLOCK1] archi :9814: the grants are the rules that carry a cite row to this family
ENDED_FOLDS = ("old_rules",)          # archi :9867: old_rules is every version of a rule whose segment in force has ended, over the boxes active_rules has
IN_FORCE_FOLDS, COMPOSITE_FOLDS = ("active_rules", "permissions"), ("op_definitions",)         # NOTE[VW1-R4] mtr :9817 (4): a grant is a rule row (design/79 5.0), so permissions is read as the rules in force; op_definitions drops what ENDED, the composite kind
# the value domain of each declaration word, read from design/79 section 3 (the field map): a reference to a thing -> injective values; a number with a measure -> a line of numbers; a closed set of names -> classes
WORD_DOMAIN = {"alias": "reference", "vfor": "reference", "vunion": "reference", "vregion": "reference", "vmeasure": "number",
               "vkind": "closed set", "vshows": "closed set", "vpreserves": "closed set", "vloses": "closed set", "vhides": "closed set"}
DOMAIN_KIND = {"reference": "injective values", "number": "line of numbers", "closed set": "classes"}
ACTS_BORN = ("vkind", "vfor", "vmeasure", "vshows", "vunion", "vregion", "vpreserves", "vloses", "vhides", "alias")        # the declaration words: ALIAS, SCOPE and the vk... acts; only those a row uses are born


class Refused(ValueError):
    """A refusal by name; .name is the name, .listing what it reports."""

    def __init__(self, name, reason, listing=None):
        ValueError.__init__(self, "REFUSED %s: %s" % (name, reason))
        self.name = name
        self.reason = reason
        self.listing = list(listing or [])


SECOND_BIRTH, NO_COPY, BAD_COPY, STOP_QUARTER = "second-birth", "no-copy", "bad-copy", "more-than-a-quarter-of-the-folds-in-view-key"


# ---------------------------------------------------------------------------------------------------------------------------------- reading the copy

def read_copy(d):
    """-> (lines, names, table): the copy's lines (each with its new line), [(id, name text)] and the reader's name table (a name born twice keeps its first birth, the later ones are name#id)."""
    try:
        lines, names = rd.read_candidate(d)
    except OSError as e:
        raise Refused(NO_COPY, "the copy %s cannot be read: %s" % (d, e))
    return lines, names, rd.candidate_table(names)


def axis_key(lines, table):
    """{axis name: the key the store writes it under}: the reader's own reading (rd.axes_are_ids) says whether the copy writes the axis of a region row as an id; the reader maps its axis names to those keys itself (Record(axis_key=...))."""
    return dict((ax, table.id_of(ax)) for ax in rd.EVENT_AXES if ax in table.births) if rd.axes_are_ids(lines, table) else {}


def memo_region_reading(fn):
    """The reader's in_region (words.region over the class's dots) asked once per (classes, point) and kept on the record: a view asks it for every event row and the views of one record share the answers. The answer is the reader's, unchanged."""
    def asked(rec, classes, point):
        cache = rec.__dict__.setdefault("_vw1_memo", {})
        k = (tuple(sorted(classes.items())), tuple(sorted(point.items())))
        if k not in cache:
            cache[k] = fn(rec, classes, point)
        return cache[k]
    return asked


rd.in_region = memo_region_reading(rd.in_region)


def make_record(lines, table, blobs):
    """The reader's own Record over the copy as it stands (VE4 resume 2, :9764): an alias or a declaration row whose payload is a blob reference is read by its hash from the content store (`blobs`), a box number the same way, an alias row's viewer written as an id is read as the viewer's name, the OS viewer is the oath row's target and a region is read by its id. NOTE[VW1] 8 Nov (mtr :9753 (2)): the three in-memory hand-overs of the earlier runs are RETIRED; this tool gives the reader the lines as they are."""
    return rd.Record(lines, table, axis_key=axis_key(lines, table), blobs=blobs)


def decode(ln, table):
    head, _, _ = ln.rstrip("\n").partition("\t")
    return lf.decode_line(head + "\n", table)[0]


def decl_of(row, table):
    """-> (view, word, value, target) of a CREATE-VIEW row whose object carries the detail `<declaration word>-<value>` (the reader's own split: the word is its id or its name, the value the rest after the first hyphen); None for any other row."""
    o = row.get("object")
    if row.get("action") == CREATE_VIEW and isinstance(o, lf.Detailed) and isinstance(o.extra, str):
        left, sep, value = o.extra.partition("-")
        if sep:
            try:
                word = table.names.get(lf.parse_id(left), left)
            except lf.LineFormRefused:
                word = left
            if word in rd.DECL_ACTS:
                return o.value, word, value, row.get("target")
    return None


def terms_on(rec, axis):
    held = rec.ak(axis)                      # the axis as the region rows hold it (an id in the copy, the name in the reader's scratch set)
    return sorted(set(r["term"] for r in rec.store.regions.values() if r["axis"] == held))


def op_term(rec, const):
    """The operation-axis class (term) of the copy for an old operation name: the name itself or op:<name>; None when the copy holds none."""
    ops = terms_on(rec, "operation")
    for c in (const, "op:" + const):
        if c in ops:
            return c
    return None


# ---------------------------------------------------------------------------------------------------------------------------------- the old code (read only)

def _funcs(path):
    with open(path, encoding="utf-8") as fh:
        src = fh.read()
    tree = ast.parse(src)
    funcs, attrs = {}, {}
    for n in ast.walk(tree):
        if isinstance(n, ast.FunctionDef):
            funcs.setdefault(n.name, (n, src))
        if isinstance(n, ast.ClassDef):
            for b in n.body:
                if isinstance(b, ast.Assign) and isinstance(b.targets[0], ast.Name) and isinstance(b.value, ast.Constant) and isinstance(b.value.value, str):
                    attrs[b.targets[0].id] = b.value.value
    return funcs, attrs, tree


def fold_names(tree):
    for n in tree.body:
        if isinstance(n, ast.Assign) and isinstance(n.targets[0], ast.Name) and n.targets[0].id == "FOLD_NAMES":
            return tuple(ast.literal_eval(n.value))
    raise Refused("no-fold-names", "FOLD_NAMES is not in %s" % VIEWS_PY)


def fold_derivations(tree):
    for n in tree.body:
        if isinstance(n, ast.Assign) and isinstance(n.targets[0], ast.Name) and n.targets[0].id == "FOLD_DERIVATIONS":
            return ast.literal_eval(n.value)
    return {}


def handler_of(vf):
    """{fold: the method `_fold` resolves its bind to}, read from the dict `_fold` returns (a lambda over view_fold("N") resolves to _N)."""
    fn = vf["_fold"][0]
    ret = [n for n in ast.walk(fn) if isinstance(n, ast.Dict)][0]      # the dict `_fold` indexes with .get(name)
    out = {}
    for k, v in zip(ret.keys, ret.values):
        if isinstance(v, ast.Attribute) and isinstance(v.value, ast.Name) and v.value.id == "self":
            out[k.value] = v.attr
        elif isinstance(v, ast.Lambda):
            m = re.search(r'view_fold\("(\w+)"', ast.get_source_segment(vf["_fold"][1], v) or "")
            out[k.value] = "_" + m.group(1) if m else None
        else:
            out[k.value] = None
    return out


def _kinds_in(fn):
    """{kind literal: the operation} of one function: the body is read in order; a loop over by_action(<op>) sets the operation, and every dict literal with a "kind" key at or after it, until the next such loop, is a row of that operation (the old band rows of
    old_items say kind actor in the part that follows the CREATE-ACTOR loop and kind resource in the part that follows the CREATE-INFO loop)."""
    out, cur = {}, None
    for st in fn.body:
        if isinstance(st, ast.For) and isinstance(st.iter, ast.Call) and isinstance(st.iter.func, ast.Attribute) and st.iter.func.attr == "by_action" and st.iter.args and isinstance(st.iter.args[0], ast.Constant):
            cur = st.iter.args[0].value
        for n in ast.walk(st):
            if isinstance(n, ast.Dict):
                for k, v in zip(n.keys, n.values):
                    if cur and isinstance(k, ast.Constant) and k.value == "kind" and isinstance(v, ast.Constant) and isinstance(v.value, str):
                        out[v.value] = cur
    return out


def pack_records():
    """The records of the founding pack (read only): [(step, index, record)]."""
    with open(PACK_JSON, encoding="utf-8") as fh:
        pack = json.load(fh)
    return [(si, ri, r) for si, st in enumerate(pack["steps"]) for ri, r in enumerate(st.get("records", []))]


def src_writers(src_dir=None):
    """THE READING OF THE SOURCE ITSELF (the maker's, or a caller that names a folder): -> [(operation, what says so, 'file:line')] for each dict display in a .py file of the folder whose "action" is a string and whose "payload" display holds the key rule_id, read by ast, in walk order."""
    out = []
    for root, _, files in sorted(os.walk(src_dir or SRC_DIR)):
        for fn in sorted(files):
            if not fn.endswith(".py"):
                continue
            path = os.path.join(root, fn)
            with open(path, encoding="utf-8") as fh:
                try:
                    tree = ast.parse(fh.read())
                except SyntaxError:
                    continue
            for n in ast.walk(tree):
                if isinstance(n, ast.Dict):
                    ks = dict((k.value, v) for k, v in zip(n.keys, n.values) if isinstance(k, ast.Constant))
                    act, pay = ks.get("action"), ks.get("payload")
                    if isinstance(act, ast.Constant) and isinstance(act.value, str) and isinstance(pay, ast.Dict) and any(isinstance(k, ast.Constant) and k.value == "rule_id" for k in pay.keys):
                        rel = os.path.relpath(path, REPO).replace(os.sep, "/")
                        out.append((act.value, "src %s:%d writes a row of this action with rule_id in its payload" % (rel, n.lineno), "%s:%d" % (rel, n.lineno)))
    return out


def kept_src_writers():
    """-> [(operation, what says so)] from the kept table (the writers of rule_id in src, read once by the maker; each line cites its old file and line)."""
    kc = _kc()
    return [(a[0], a[1]) for _k, a, _c in kc.of_kind(kc.load(kc.VIEWS), "writer")]


def rule_id_writers(src_dir=None):
    """-> {operation name: [what says so]}: the operations whose rows carry the payload key rule_id, found by command from the old code and its pack (read only). The old folds recognise a rule by that key in the payload of ANY row of the store (views.py _active_rules :562, _old_rules :3812, _events_by_effect :3895), so the class
    of rows the key stands for is the rows of the operations that write it: (a) a record of the pack whose payload holds rule_id, by its action; (b) an operation whose pack definition names rule_id in payload_from or payload_derive (the key is built into its payload); (c) a dict in src whose "action" is a name and whose "payload" dict
    holds rule_id (the writers in opdefs.py and reconcile.py), read by ast."""
    out = {}

    def add(op, why):
        out.setdefault(op, [])
        if why not in out[op]:
            out[op].append(why)
    count = {}
    for si, ri, r in pack_records():
        pl = r.get("payload") or {}
        if "rule_id" in pl:
            count[r.get("action")] = count.get(r.get("action"), 0) + 1
        d = pl.get("definition")
        if isinstance(d, dict) and r.get("action") == "CREATE-OP" and ("rule_id" in (d.get("payload_from") or []) or "rule_id" in (d.get("payload_derive") or {})):
            add(pl.get("name"), "pack definition names rule_id in payload_from or payload_derive (step %d record %d)" % (si, ri))
    for op, n in sorted(count.items()):
        add(op, "%d pack records of this action carry rule_id in their payload" % n)
    for act, why in ([(a, w) for a, w, _c in src_writers(src_dir)] if src_dir is not None else kept_src_writers()):
        add(act, why)
    return out


def seed_derivations():
    """-> {view name: {"from": parent view, "where": {dimension: value}}}: the derive spec each narrowing view carries in the old code's own seed (the pack's CREATE-VIEW records), read by command; the copy's own where rows are checked against it."""
    out = {}
    for si, ri, r in pack_records():
        pl = r.get("payload") or {}
        if r.get("action") == "CREATE-VIEW" and isinstance(pl.get("derive"), dict):
            out[r["object"]] = pl["derive"]
    return out


def actor_family(lines, table):
    """{name: birth line}: the things born by CREATE-ACTOR. An actor field resolves in this family only (mtr :9753 (4), :9700)."""
    fam = {}
    for pos, ln in enumerate(lines, 1):
        row = decode(ln, table)
        if row.get("action") == "CREATE-ACTOR" and isinstance(row.get("object"), str):
            fam.setdefault(row["object"], pos)
    return fam


def resolve_in_actor_family(thing, family, text_of):
    """-> (the actor the thing resolves to, the reason). A thing in the actor family stands for itself; a thing outside it (an information thing born under the same text) resolves to the ONE actor of that text; none or several -> (None, reason)."""
    if thing in family:
        return thing, "is an actor"
    txt = text_of.get(thing, thing.split("#")[0])
    same = [a for a in family if text_of.get(a, a.split("#")[0]) == txt]
    if len(same) == 1:
        return same[0], "%s is no actor (born by another act); the one actor of the text %r is %s" % (thing, txt, same[0])
    return None, "%s is no actor and the actor family holds %d actors of the text %r" % (thing, len(same), txt)


def analyse_fold(fold, handlers, vf, af, attrs, folds, rec):
    """What the old code says of one fold: the chain of functions that compute it, the operation names it reads, and how it keeps its rows. All read from the ast of the source; nothing is run."""
    entry = handlers.get(fold)
    meth_of_fold = {}
    for f in folds:
        for m in (f, "_" + f):
            if m in vf:
                meth_of_fold[m] = f
        if handlers.get(f):
            meth_of_fold[handlers[f]] = f
    out = {"fold": fold, "entry": entry, "chain": [], "consts": [], "parts": [], "unreadable": None, "latest": False, "pop": False, "complement": False, "negation": False, "rule_key": False, "marker": False, "tier": False,
           "rule_lines": [], "rule_ops": [], "every_row": False, "kinds": {}}
    if not entry or entry not in vf:
        out["unreadable"] = "no function for the bind %s in Views._fold" % fold
        return out
    todo, seen, texts = [(entry, "views")], set(), []
    follow = ("events_by_effect", "_events_by_effect", "spaces")
    while todo:
        nm, which = todo.pop(0)
        funcs, path = (vf, VIEWS_PY) if which == "views" else (af, AUTH_PY)
        if nm not in funcs or (which, nm) in seen:
            continue
        seen.add((which, nm))
        node, src = funcs[nm]
        text = ast.get_source_segment(src, node)
        texts.append((which, nm, node, text))
        rel = os.path.relpath(path, REPO).replace(os.sep, "/")
        out["chain"].append("%s:%s:%d" % (rel, nm, node.lineno))
        out["_rel_" + nm] = (rel, src)
        for m in re.findall(r'self\.cached\("\w+",\s*as_of,\s*lambda:\s*self\.(_\w+)\(', text):
            if m not in meth_of_fold or meth_of_fold[m] == fold:
                todo.append((m, "views"))
        for m in re.findall(r'self\.view_fold\("(\w+)"', text):
            todo.append(("_" + m, "views"))
        for m in re.findall(r'self\.authority_fold\("(\w+)"', text):
            todo.append((m, "auth"))
        for m in re.findall(r'self\.(\w+)\(', text):
            if m in follow:
                todo.append((m, "views" if m in vf else "auth"))
            elif m in meth_of_fold and meth_of_fold[m] != fold and meth_of_fold[m] not in out["parts"]:
                out["parts"].append(meth_of_fold[m])
        for m in re.findall(r'self\._fold\("(\w+)"\)|\bf\("(\w+)"\)', text):
            p = m[0] or m[1]
            if p != fold and p not in out["parts"]:
                out["parts"].append(p)
        for m in re.findall(r'(?<![\w.])(relation_rows_by_currency)\(', text) + re.findall(r'_relation_rows_by_currency\(', text):
            todo.append(("relation_rows_by_currency", "auth"))
    consts = set()
    for which, nm, node, text in texts:
        for n in ast.walk(node):
            if isinstance(n, ast.Constant) and isinstance(n.value, str):
                consts.add(n.value)
            if isinstance(n, ast.Attribute) and isinstance(n.value, ast.Name) and n.value.id == "self" and n.attr in attrs:
                consts.add(attrs[n.attr])
            if isinstance(n, (ast.Assign, ast.AugAssign)):
                tg = n.targets[0] if isinstance(n, ast.Assign) else n.target
                if isinstance(tg, ast.Subscript) and isinstance(tg.value, ast.Name):
                    out["latest"] = True
            if isinstance(n, ast.Delete):
                out["pop"] = True
            if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute) and n.func.attr == "pop":
                out["pop"] = True
        if "_relation_withdrawn" in text or "WITHDRAWN" in text:
            out["marker"] = True
        if re.search(r'\["seq"\]\s*!=', text):
            out["complement"] = True      # NOTE[VW1] the old band folds keep a row whose seq is NOT the latest's: the complement, which VE4 holds as the kind earlier
    out["consts"] = sorted(c for c in consts if re.match(r"^[A-Z][A-Z0-9-]*$", c))
    out["rule_key"] = "rule_id" in consts
    for which, nm, node, text in texts:
        rel, src = out["_rel_" + nm]
        for n in ast.walk(node):
            if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute) and n.func.attr == "get" and n.args and isinstance(n.args[0], ast.Constant) and n.args[0].value == "rule_id":
                out["rule_lines"].append("%s:%d" % (rel, n.lineno))
            if isinstance(n, ast.For):                                   # how the function selects the rows it tests: by an operation (a class of the copy) or every row of the store
                it = ast.get_source_segment(src, n.iter) or ""
                m = re.search(r'by_action\("([A-Z][A-Z0-9-]*)"', it)
                if m:
                    if "rule_id" in (ast.get_source_segment(src, n) or "") and m.group(1) not in out["rule_ops"]:
                        out["rule_ops"].append(m.group(1))
                elif ".all(" in it and "rule_id" in (ast.get_source_segment(src, n) or ""):
                    out["every_row"] = True
    for which, nm, node, text in texts:
        out["kinds"].update(_kinds_in(node))
    for k in [k for k in out if k.startswith("_rel_")]:
        del out[k]
    out["tier"] = "constitutional" in consts
    # a partition of the events (events_by_effect): the key that takes the else branch is the negation
    for which, nm, node, text in texts:
        for n in ast.walk(node):
            if isinstance(n, ast.IfExp) and isinstance(n.body, ast.Name) and isinstance(n.orelse, ast.Name):
                rets = [r.value for r in ast.walk(node) if isinstance(r, ast.Return) and isinstance(r.value, ast.Dict)]
                for d in rets:
                    for k, v in zip(d.keys, d.values):
                        if isinstance(k, ast.Constant) and k.value == fold and isinstance(v, ast.Name) and v.id == n.orelse.id:
                            out["negation"] = True
    return out


# ---------------------------------------------------------------------------------------------------------------------------------- the census of the copy

def census(lines, table, rec, folds):
    """The standing views and folds of the copy: {view: {line, links}}, {fold: line}, where rows, the viewer of each view, the actor class things. Read from the rows."""
    views, foldline, where = {}, {}, {}
    fold_set = set(folds)
    for pos, ln in enumerate(lines, 1):
        row = decode(ln, table)
        act, obj, tgt = row.get("action"), row.get("object"), row.get("target")
        if act == "CREATE-VIEW" and isinstance(obj, str) and obj.startswith("view:"):
            views.setdefault(obj, {"line": pos, "links": []})
        elif act == "CREATE-INFO" and isinstance(obj, str) and obj in fold_set and obj not in foldline:
            foldline[obj] = pos
        elif act == NS_ACT and isinstance(obj, str) and obj.startswith("view:") and isinstance(tgt, lf.Detailed):
            views.setdefault(obj, {"line": 0, "links": []})["links"].append((tgt.value, tgt.extra))
        elif act == "any-action" and isinstance(row.get("rule_cited"), str) and row["rule_cited"].startswith("view:"):
            where[row["rule_cited"]] = {"actor": row.get("actor"), "object": row.get("object") if isinstance(row.get("object"), str) else None, "target": tgt if isinstance(tgt, str) else None, "line": pos}
    return views, foldline, where


def classes_of(lines, table):
    """{class name: the key of the class thing}: the first born thing of the name that carries CC5's reading rows (a target that names an A0x.dim thing, or is detailed by one), else the sole thing of the name; a name held by several things none
    of which carries a reading is refused by name."""
    cand = {}
    for n in table.births:
        if n.split("#")[0] in CLASS_NAMES:
            cand.setdefault(n.split("#")[0], []).append(n)
    keys = set(k for v in cand.values() for k in v)
    dim = re.compile(r"^A\d\d\.dim")
    reading = {}
    for ln in lines:
        row = decode(ln, table)
        o, t = row.get("object"), row.get("target")
        if isinstance(o, str) and o in keys and isinstance(t, lf.Detailed):
            tv = t.value if isinstance(t.value, str) else ""
            te = table.names.get(lf.parse_id(t.extra), "") if isinstance(t.extra, str) and t.extra.startswith(lf.ID_FAMILIES) else ""
            if dim.match(tv.split("#")[0]) or dim.match(te.split("#")[0]):
                reading[o] = reading.get(o, 0) + 1
    out = {}
    for c in CLASS_NAMES:
        ks = cand.get(c, [])
        read = [k for k in ks if reading.get(k)]
        if len(read) == 1:
            out[c] = read[0]
        elif len(ks) == 1:
            out[c] = ks[0]
        else:
            raise Refused(NO_COPY, "the class %s: %d things of the name, %d with reading rows" % (c, len(ks), len(read)), ks)
    return out


# ---------------------------------------------------------------------------------------------------------------------------------- deriving the declarations

def fold_plan(rec, folds, handlers, vf, af, attrs, tree, writers=None, analyses=None):
    """One plan per fold: its analysis, the VE4 kind that holds it, its region (boxes of one class per axis), its status and its caveats.
    NOTE[VW1] 8 Nov (mtr :9739 (2), (b)): a fold the old code recognises by the payload key rule_id is declared only if the code itself ties its rows to an operation (the loop that tests the key runs over by_action(<op>)); a fold that tests the key over every row of the store
    is tied to no class by the code, so it is a VIEW-KEY line (a payload key is on no axis); a fold with a VIEW-KEY part is a VIEW-KEY line (a union with a part left out is not the fold)."""
    plans = {}
    writers = rule_id_writers() if writers is None else writers
    for f in folds:
        a = analyse_fold(f, handlers, vf, af, attrs, folds, rec) if analyses is None else json.loads(json.dumps(analyses[f]))          # BUILD 3A PART 2: the making path hands the analyses KEPT; a caller that hands the parsed functions gets them read
        p = dict(a)
        p.update({"actions": [], "missing": [], "boxes": [], "caveats": [], "status": "HELD", "reason": "", "kind": "filter"})
        if a["unreadable"]:
            p.update(status="KEY", reason=a["unreadable"])
            plans[f] = p
            continue
        for c in a["consts"]:
            t = op_term(rec, c)
            if t:
                p["actions"].append((c, t))
        p["missing"] = [c for c in a["consts"] if not op_term(rec, c) and c in ("RETIRE-OP", "RETIRE-RULE", "AMEND-OP", "REVOKE", "GRANT")]
        p["kind"] = "earlier" if a["complement"] else ("latest" if a["latest"] else "filter")
        p["boxes"] = [{"operation": t} for c, t in p["actions"]]
        ruled_key = False
        if a["rule_key"]:
            tied = [(c, op_term(rec, c)) for c in a["rule_ops"] if op_term(rec, c)]
            if tied and not a["every_row"]:
                p["boxes"] = [{"operation": t} for c, t in tied]
                p["caveats"].append("recognises a rule by the payload key rule_id inside the rows of %s (the loop runs over by_action); rows of that operation without the key are not excluded here" % ", ".join(c for c, t in tied))
            else:
                # NOTE[VW1] 8 Nov (mtr :9753 (1)): the fold tests rule_id over EVERY row of the store; the class of rows the key stands for is the rows of the operations that write it, found by command (rule_id_writers: pack, pack definitions, src by ast)
                tied = [(c, op_term(rec, c), why) for c, why in sorted(writers.items()) if op_term(rec, c)]
                if tied:
                    p["boxes"] = [{"operation": t} for c, t, _ in tied]
                    p["actions"] = [(c, t) for c, t, _ in tied]
                    p["writers"] = [(c, t, why) for c, t, why in tied]
                    p["caveats"].append("recognises a rule by the payload key rule_id in EVERY row of the store (%s); the class of rows the key stands for is the rows of the operations that write it (%s, found by command); a row of those operations without the key is not excluded here" % (
                        ", ".join(sorted(set(a["rule_lines"]))) or "no .get call found", ", ".join(c for c, t, _ in tied)))
                else:
                    ruled_key = True
        if a["pop"]:
            p["caveats"].append("a later row of the ending operation drops the key in the old fold; the kind shows that row as the key's latest, the drop is not carried")
        if f in IN_FORCE_FOLDS or f in COMPOSITE_FOLDS:
            p["kind"] = rd.IN_FORCE if f in IN_FORCE_FOLDS else rd.COMPOSITE
            p["caveats"].append("kind %s (mtr :9817 (4), the kind only; the boxes stay as derived): %s" % (p["kind"], "the rules in force at the view's time (a grant is a rule row, design/79 5.0); a rule decided and then ended is out" if f in IN_FORCE_FOLDS else "the latest row per thing, of the things that exist at the view's time; a thing declared and then ended is out"))
        elif a["pop"] or a["marker"] or a["latest"] or a["complement"]:
            p["composite"] = True
            p["caveats"].append("NOT HELD: the old fold also drops the things that ENDED (a second declared filter: existence E=1 at the view's time, archi :9746 (2), mtr :9748 (5)); the reader now holds the composite kind (VE4 resume 3) and mtr :9817 (4) names it for op_definitions only, so this fold keeps its kind %s and shows an end row as an ordinary row of the thing" % p["kind"])
        if a["tier"]:
            p["caveats"].append("tier-aware latest (a constitutional entry is superseded only by a constitutional write); the tier is a value in the payload, not carried")
        if a["parts"]:
            p["caveats"].append("composite of %s, keyed by source in the old fold; declared as the union of the parts' rows" % ", ".join(a["parts"]))
        if a["negation"]:
            p.update(status="KEY", reason="the fold keeps the events that are NOT rule-changing (the else branch of a partition); a region is a union of boxes and no kind holds a complement")
        elif ruled_key:
            p.update(status="KEY", reason="the old code recognises the rows by the payload key rule_id (%s) tested over every row of the store, and no operation that writes the key has a class in the copy (writers found by command: %s); a payload key is on no axis (read by ast: %s)" % (
                ", ".join(sorted(set(a["rule_lines"]))) or "no .get call found", ", ".join(sorted(writers)) or "none", " -> ".join(a["chain"])))
        elif a["marker"]:
            p.update(status="KEY", reason="the fold keeps a row by relation identity (a pair read from the payload) and drops a row carrying the self-declared end marker; neither the pair nor the marker is on an axis")
        elif p["caveats"]:
            p["status"] = "HELD+CAVEAT"
        if not p["boxes"] and not a["parts"] and p["status"] != "KEY":
            p.update(status="KEY", reason="no operation of the fold has a class in the copy")
        plans[f] = p
    moved = True
    while moved:                                                  # a fold with a VIEW-KEY part is a VIEW-KEY line, to the end of the chain
        moved = False
        for f in folds:
            p = plans[f]
            bad = [x for x in p["parts"] if plans[x]["status"] == "KEY"]
            if p["status"] != "KEY" and bad:
                p.update(status="KEY", reason="its part %s is a VIEW-KEY line (%s); a union with a part left out is not the fold" % (", ".join(bad), plans[bad[0]]["reason"]))
                moved = True
    return plans


def narrow_box(rec, box, narrow):
    """The parent's box narrowed by one more class of one axis: the narrowing class where the box names none on the axis; where it names one, the word of venn2 between the two classes (the region query's, rec.query.word) decides: the parent's class holds the
    narrowing one -> the narrowing class; it lies inside -> the box stands; the two are separate -> None (the box leaves the view); one common member or overlap -> a refusal by name (a region of two boxes cannot say the cut)."""
    out = dict(box)
    for ax, term in narrow.items():
        if ax not in box:
            out[ax] = term
            continue
        ans = rq.WORD_ANSWER[rec.query.word(box[ax], term, rec.ak(ax))]
        if ans in (rq.SAME, rq.HOLDS):
            out[ax] = term
        elif ans == rq.SEPARATE:
            return None
        elif ans != rq.HELD_BY:
            raise Refused("cut-not-a-box", "the class %s and the class %s on the %s axis overlap without one holding the other" % (box[ax], term, ax))
    return out


def narrow_boxes(rec, boxes, narrow):
    """-> the parent's boxes each narrowed by `narrow` ({axis: class}); a box the narrowing leaves empty is dropped."""
    got = [narrow_box(rec, b, narrow) for b in (boxes or [{}])]
    return [b for b in got if b is not None]


def derive_branches(vf):
    """{dimension: line}: the branch of views.py _derive_value that computes each derive dimension, read by ast."""
    out = {}
    if "_derive_value" not in vf:
        return out
    for n in ast.walk(vf["_derive_value"][0]):
        if isinstance(n, ast.If) and isinstance(n.test, ast.Compare) and isinstance(n.test.left, ast.Name) and n.test.left.id == "dim" and n.test.comparators and isinstance(n.test.comparators[0], ast.Constant):
            out[n.test.comparators[0].value] = n.lineno
    return out


def read_old_views(views_py=None, auth_py=None):
    """THE READING OF THE OLD CODE ITSELF, the maker's only (tools/constitution/make_kept_old_code.py): -> {"folds": [fold names], "handlers": {fold: the method it binds to}, "analyses": {fold: analyse_fold's answer}, "branches": {dimension: line}, "lines": {name: line}}.
    `lines` holds the old line each answer was read from (the cite of each kept line)."""
    vf, vattrs, vtree = _funcs(views_py or VIEWS_PY)
    af, _, _ = _funcs(auth_py or AUTH_PY)
    folds = fold_names(vtree)
    handlers = handler_of(vf)
    analyses = dict((f, analyse_fold(f, handlers, vf, af, vattrs, folds, None)) for f in folds)
    lines = {"_fold": vf["_fold"][0].lineno if "_fold" in vf else 0}
    for n in vtree.body:
        if isinstance(n, ast.Assign) and isinstance(n.targets[0], ast.Name) and n.targets[0].id == "FOLD_NAMES":
            lines["FOLD_NAMES"] = n.lineno
    if "_fold" in vf:
        lines["handlers"] = [x for x in ast.walk(vf["_fold"][0]) if isinstance(x, ast.Dict)][0].lineno
    return {"folds": list(folds), "handlers": handlers, "analyses": analyses, "branches": derive_branches(vf), "lines": lines}


def kept_old_views():
    """-> the same answers as read_old_views, from the kept table (each line cites the old file and line it was read from). A fold the table does not hold is refused by name."""
    kc = _kc()
    t = kc.load(kc.VIEWS)
    folds = tuple(kc.one(t, "folds", "FOLD_NAMES")[0])
    handlers = dict((k, a) for k, a, _c in kc.of_kind(t, "handler"))
    analyses = dict((k, a) for k, a, _c in kc.of_kind(t, "analysis"))
    missing = [f for f in folds if f not in analyses]
    if missing:
        raise kc.KeptRefused("kept-reading-missing", "the kept table holds no analysis of the folds %s" % ", ".join(missing))
    return {"folds": folds, "handlers": handlers, "analyses": analyses, "branches": dict((k, a) for k, a, _c in kc.of_kind(t, "branch"))}


def view_plan(views, foldline, where, plans, rec, classes, family=None, seed=None, branches=None):
    """One plan per standing old view, parents before children (a view's line is after its parent's). A view bound to a fold is declared as that fold's union with the owner's viewer. NOTE[VW1] 8 Nov (mtr :9739 (2) (a)): a NARROWING view takes its parent VIEW's
    declaration (the boxes the parent reads) narrowed by its one dimension; the narrowing value is a class of the copy on that axis, found in the copy or derived from the old code by ast (item kind -> the operation whose loop writes that kind); a value the copy does not
    hold, or a parent that is itself a VIEW-KEY line, lists the view with the reason and invents no class."""
    out = {}
    actor_terms = terms_on(rec, "actor")
    for v in sorted(views, key=lambda k: views[k]["line"]):
        links = views[v]["links"]
        bound = [t for t, d in links if d == "NS" and t in foldline]
        parent = [t for t, d in links if d == "NS" and t in views]
        viewer = [t for t, d in links if d == "NS" and t not in foldline and t not in views]
        # NOTE[SV-1] 6 Dec (archi :12937, [A1]): the viewer is the FIRST nesting link whose target resolves in the actor family; a link into a space (the view's place) or a kind class is passed over; where none resolves, the first link's reason stands
        vlink = viewer[0] if viewer else None
        resolved, why = (resolve_in_actor_family(viewer[0], family, {}) if viewer and family is not None else (viewer[0] if viewer else None, "the link's target"))
        if viewer and family is not None and resolved is None:
            for t in viewer[1:]:
                r2, w2 = resolve_in_actor_family(t, family, {})
                if r2 is not None:
                    vlink, resolved, why = t, r2, w2
                    break
        p = {"view": v, "line": views[v]["line"], "links": links, "viewer": resolved, "viewer_link": vlink, "viewer_why": why, "bind": bound[0] if bound else None, "parent": parent[0] if parent else None, "status": "HELD", "reason": "", "boxes": [], "eff": [],
             "dimension": None, "value": None, "fold": None}
        if not viewer:
            p.update(status="KEY", reason="the copy holds no nesting link of the view to a viewer")
        elif resolved is None:
            p.update(status="KEY", reason="the viewer %s of the nesting link does not resolve in the actor family: %s" % (viewer[0], why))
        elif p["bind"]:
            fp = plans[p["bind"]]
            p["kind"] = fp["kind"]
            p["fold"] = p["bind"]
            if fp["status"] == "KEY":
                p.update(status="KEY", reason="its fold %s is a KEY line: %s" % (p["bind"], fp["reason"]))
            else:
                p["eff"] = [bx for f in [p["bind"]] + union_closure(p["bind"], plans) for bx in plans[f]["boxes"]]
        else:
            pp = out.get(p["parent"])
            w = where.get(v) or {}
            sd = ((seed or {}).get(v) or {}).get("where") or {}
            if sd:                                                          # NOTE[VW1] 8 Nov (mtr :9753 (5)): the narrowing dimension and value are read from the old code's own seed (the pack's derive spec of the view); the copy's where row is the cross-check
                dim, val = next(iter(sd.items()))
            elif w.get("actor") not in (None, "any-actor"):
                dim, val = "actor_class", w["actor"]
            elif w.get("target"):
                dim, val = "scope_class", w["target"]
            elif w.get("object"):
                dim, val = "item_kind", w["object"]
            else:
                dim, val = None, None
            copy_val = w.get("actor") if dim == "actor_class" and w.get("actor") not in (None, "any-actor") else (w.get("target") if dim == "scope_class" else (w.get("object") if dim == "item_kind" else None))
            p["copy_agrees"] = "no value in the copy" if copy_val is None else ("agrees" if str(copy_val).split("#")[0] == str(val).split("#")[0] else "DISAGREES: the copy names %s" % copy_val)
            base = (val or "").split("#")[0]
            p.update(dimension=dim, value=val, fold=pp["fold"] if pp else None, kind=pp.get("kind") if pp else None)
            own = {"scope_class": "narrows the rules by scope_class = %s: the old code computes it from the PAYLOAD field scope of the rule row (views.py _derive_value:%s, _scope_class); in the copy a rule's scope is rows of the store (SOURCE scope) joined to a row by its object, not a class of the rows of the parent's region, so no box of the parent holds it; the copy's where row: %s" % (base, (branches or {}).get("scope_class", "?"), p["copy_agrees"]),
                   "liveness": "narrows the relationships by liveness = %s: the old code keeps the rows whose seq is NOT in the seqs of the old_relationships fold (views.py _derive_value:%s, _old_relationship_seqs), a complement of a fold that is a VIEW-KEY line (relation identity and the end marker are in the payload); the copy's where row: %s" % (base, (branches or {}).get("liveness", "?"), p["copy_agrees"]),
                   "tree_kind": "narrows the relationships by tree_kind = %s: the old code reads the row's payload field geometry and whether both ends are established actors (views.py _derive_value:%s, authority.is_established), a payload field and a placement computation, on no axis of the parent's rows; the copy's where row: %s" % (base, (branches or {}).get("tree_kind", "?"), p["copy_agrees"])}.get(dim)
            if pp is None:
                p.update(status="KEY", reason="the copy holds no standing parent view of %s" % v)
            elif pp["status"] == "KEY":
                p.update(status="KEY", reason="its parent view %s is a VIEW-KEY line (%s); there is no declaration to narrow%s" % (p["parent"], pp["reason"], ("; its own narrowing: " + own) if own else "; its narrowing: %s = %s" % (dim, base)))
            elif dim is None:
                p.update(status="KEY", reason="neither the old seed nor the where row of the copy names a narrowing dimension and value for this view")
            elif dim == "actor_class":
                if "CAT." + base in actor_terms:
                    p["boxes"] = narrow_boxes(rec, pp["eff"], {"actor": "CAT." + base})
                else:
                    p.update(status="KEY", reason="no actor-axis class CAT.%s in the copy" % base)
            elif dim == "item_kind":
                kinds = plans[pp["fold"]].get("kinds") if pp["fold"] else {}
                for f in ([pp["fold"]] + union_closure(pp["fold"], plans)) if pp["fold"] else []:
                    kinds = dict(plans[f].get("kinds") or {}, **kinds)
                ops = sorted(set(op for k, op in kinds.items() if (k == base if base == "actor" else k != "actor")))
                terms = [op_term(rec, o) for o in ops]
                if not ops or None in terms:
                    p.update(status="KEY", reason="narrows the items by kind (%s); the old code writes the kinds %s by operation and the copy holds no operation class for %s" % (base, ", ".join(sorted(kinds)) or "none", ", ".join(o for o, t in zip(ops, terms) if t is None) or "this kind"))
                else:
                    try:
                        p["boxes"] = [b for t in terms for b in narrow_boxes(rec, pp["eff"], {"operation": t})]
                        p["kind_ops"] = ops
                    except Refused as e:
                        p.update(status="KEY", reason=e.reason)
            elif own:
                p.update(status="KEY", reason=own)
            else:
                p.update(status="KEY", reason="narrows by the dimension %s = %s, which the copy holds no class for" % (dim, base))
            if p["status"] != "KEY":
                if not p["boxes"]:
                    p.update(status="KEY", reason="the narrowing by %s = %s leaves no box of the parent's region" % (dim, base))
                p["eff"] = p["boxes"]
        out[v] = p
    return out


def class_plan(rec, classes, readings):
    objs = terms_on(rec, "object")
    out = {}
    for c in CLASS_NAMES:
        p = {"class": c, "thing": classes[c], "viewer": classes[c], "name": "view:class-" + c, "status": "HELD", "reason": "", "boxes": [], "union": [], "shows": "names", "measure": CLASS_MEASURE}
        if c == "OS":
            p.update(viewer=rec.os_body, shows="positions", measure=OS_MEASURE, union="folds")
        elif "VIEW." + c in objs:
            p["boxes"] = [{"object": "VIEW." + c}]
        else:
            rd_ = readings.get(c, [])
            p.update(status="KEY", reason="the copy holds no class VIEW.%s (the things this class sees) on the object axis; its CC5 reading rows (%d%s) say what the class is, not the things it sees, so they give no honest region; no region is invented" % (
                c, len(rd_), ": " + ", ".join(rd_) if rd_ else ""))
        out[c] = p
    return out


def allowing_rules(rec, maker, acts):
    """{act: [the decided rules that allow `maker` that act]}, found in the copy by the reader's own selections: a rule is DECIDED when an approve-rule row names it, it PERMITS when an outcome row gives it OUT.permit, and it allows the act when its scope rows
    name the act's operation class on the operation axis and a class on the actor axis that holds the maker (rd.in_region, which calls words.region). The act is the row's action word; an operation class is the word or op:<word> (op_term)."""
    decided = set(e["object"] for e in rec.events if e["operation"] == "approve-rule")
    permit = set(e["object"] for e in rec.events if e["operation"] == "outcome" and e["target"] == "OUT.permit")
    out = {}
    for act in acts:
        term = op_term(rec, act[3:] if act.startswith("op:") else act)
        hits = []
        for rule in sorted(decided & permit):
            sc = dict((rec.axis_name(ax), cls) for ax, cls in rec.scopes.get(rule, {}).items())
            if term and sc.get("operation") == term and sc.get("actor") and rd.in_region(rec, {"actor": sc["actor"]}, {"actor": maker}):
                hits.append(rule)
        out[act] = hits
    return out


def reading_rows(lines, table, classes):
    """{class name: [the reading labels CC5 wrote for the class thing]}: the rows whose object is the class thing and whose target is detailed by an A0x.dim reading."""
    dim = re.compile(r"^A\d\d\.dim")
    keys = dict((v, k) for k, v in classes.items())
    out = dict((c, []) for c in classes)
    for ln in lines:
        row = decode(ln, table)
        o, t = row.get("object"), row.get("target")
        if isinstance(o, str) and o in keys and isinstance(t, lf.Detailed) and isinstance(t.value, str) and dim.match(t.value):
            out[keys[o]].append(t.value)
    return out


def viewer_identity(rec, lines, table, viewer):
    """(e): is the viewer thing of the old views the owner ACTOR? -> a dict of the facts read from the copy: its birth row, whether the end seal's actor is it, and the actor classes it lies in."""
    pos = table.births.get(viewer)
    row = decode(lines[pos - 1], table) if pos else {}
    seal = oath_line(lines, table)
    actor = decode(lines[seal - 1], table).get("actor")
    classes = sorted(t for t in terms_on(rec, "actor") if rd.in_region(rec, {"actor": t}, {"actor": viewer}))
    named = sum(1 for ln in lines for r in [decode(ln, table)] if viewer in (r.get("object"), r.get("target")) or (isinstance(r.get("target"), lf.Detailed) and r["target"].value == viewer))
    return {"viewer": viewer, "birth_line": pos, "birth_act": row.get("action"), "birth_cite": row.get("rule_cited"), "birth_actor": row.get("actor"), "seal_line": seal, "seal_actor": actor, "same": viewer == actor,
            "actor_birth_line": table.births.get(actor), "actor_birth_act": decode(lines[table.births[actor] - 1], table).get("action") if actor in table.births else None, "classes_of_viewer": classes, "rows_naming_it": named,
            "after_seal": bool(pos and pos > seal)}


# ---------------------------------------------------------------------------------------------------------------------------------- the rows

class ExactTable(lf.NameTable):
    """The name table with the one change this build needs: a name resolves to its own birth and to no other (the copy holds names that a kind prefix makes ambiguous, such as succession and space:succession; every name this build writes is a key of the table)."""

    def resolve(self, column, name):
        if name not in self.births:
            raise lf.LineFormRefused(lf.UNBORN_NAME, "the name %r has no birth in the copy" % name, [name])
        return self.births[name]


class Word(object):
    """The detail of a CREATE-VIEW row's object: `<declaration word>-<value>` (reader.py Record.declaration_detail). The word is written as its id and, for an alias, the value is the id of the blob thing; both are resolved when the rows are assembled (the births have their line positions then)."""

    def __init__(self, word, value, value_is_name=False):
        self.word, self.value, self.value_is_name = word, value, value_is_name


class RowSet(object):
    """The rows this build adds, in order, with the names they birth. A birth of a thing the copy already holds is refused by name (L25)."""

    def __init__(self, table, maker=MAKER, birth_act="CREATE-INFO", cites=None):
        self.table = table
        self.maker = maker
        self.birth_act = birth_act
        self.cites = dict(cites or {})        # {act: the name of the decided rule that allows the maker that act} (found in the copy by allowing_rules); an act with no rule here cites none
        self.births = []           # (name, act)
        self.rows = []             # (row dict, payload dict or None)
        self.blob_hex = {}         # {blob thing name: the hex of the sha256 of its text}
        self.blob_text = {}        # {hex: the text}, written to the content store

    def birth(self, name, act=None):
        act = act or self.birth_act
        if name in self.table.births or any(n == name for n, _ in self.births):
            raise Refused(SECOND_BIRTH, "%s already stands in the copy; a second birth of a living thing is refused (L25)" % name, [name])
        self.births.append((name, act))

    def birth_blob(self, text):
        """-> the name of the blob thing whose text is `text`: blob:<12 hex> (the record's own blob name, tools/refound/lift.py); born once, its row carries the hash as the object's detail; the text is the file blobs/<hex>.
        NOTE[BLOCK1] (mtr :9827 (1)) an alias text's blob is born IN its CREATE-VIEW write, by the operation CREATE-VIEW, never by CREATE-INFO: the views' own rows are in no non-OS view, so the regress (a blob needs an alias, which needs a blob) ends."""
        h = hashlib.sha256(text.encode("utf-8")).hexdigest()
        name = "blob:" + h[:12]
        if name not in self.blob_hex:
            self.birth(name, CREATE_VIEW)
            self.blob_hex[name] = h
            self.blob_text[h] = text
        return name

    def add(self, row, payload=None):
        r = dict(row)
        r.setdefault("actor", self.maker)
        c = self.cites.get(r["action"]) if isinstance(r["action"], str) else None
        if c:
            r.setdefault("rule_cited", c)
        self.rows.append((r, payload))


def union_closure(f, plans, seen=None):
    """The folds a fold unions, all the way down (the reader takes the boxes of a unioned view and not the unions of it): the parts that are not KEY lines, each once, parts before the part that holds them."""
    seen = [] if seen is None else seen
    for x in plans[f]["parts"]:
        if plans[x]["status"] != "KEY" and x not in seen:
            union_closure(x, plans, seen)
            seen.append(x)
    return seen


def direct_members(f, plans):
    """the folds a fold unions, its DIRECT members only, the parts that are not KEY lines, in the order the old code names them. The reader follows a member's own members itself (union_walk), so a declaration names no member of a member."""
    return [x for x in plans[f]["parts"] if plans[x]["status"] != "KEY"]


def top_folds(folds, plans):
    """The folds that are no direct member of another declared fold, in the order given: the direct members of a view that unions every fold."""
    held = [f for f in folds if plans[f]["status"] != "KEY"]
    return [f for f in held if not any(f in direct_members(g, plans) for g in held if g != f)]


def declared_kind(kind, boxes, unions):
    """a view with members and no box of its own has no row of its own for a kind to choose among, so it is declared with the kind filter; a view with a box of its own, or with no member, keeps its kind."""
    return "filter" if unions and not boxes and kind in rd.REDUCING_KINDS else kind


def declaration_rows(rs_, obj, kind, viewer, measure, shows, boxes, unions, hides=()):
    """The declaration of one view as rows of the action CREATE-VIEW, the view the object with the detail `<word>-<value>` (archi :9746 (1); reader.py declaration_detail)."""
    D = lf.Detailed

    def row(word, value, target=None, payload=None):
        r = {"action": CREATE_VIEW, "object": D(obj, Word(word, value))}
        if target is not None:
            r["target"] = target
        rs_.add(r, payload)
    row(rd.V_KIND, kind)
    row(rd.V_FOR, "viewer", target=viewer)
    row(rd.V_MEASURE, str(measure))
    row(rd.V_SHOWS, shows)
    for u in unions:
        row(rd.V_UNION, "view", target=u)
    for i, bx in enumerate(boxes, 1):
        for ax in sorted(bx):
            row(rd.V_REGION, ax, target=bx[ax], payload={"box": str(i)})
    for h in hides:
        row(rd.V_HIDES, h)
    pres, loss = rd.author_labels(kind, viewer, measure, shows, list(hides))
    for lab in pres:
        row(rd.V_PRESERVES, lab)
    for lab in loss:
        row(rd.V_LOSES, lab)


alias_texts = rd.alias_texts          # NOTE[SW6E-VN1] moved to reader.py (a view names a thing by a reading there); imported here


# NOTE[SW6E-B4A2] (mtr [M3], the owner's word of 6 Dec 23:30) add_alias_rows ENDS: no alias row is written and no blob thing is born for an alias text; a view names a thing by a reading (reader.py things_named, part VN-1), and nothing read a stored alias row


blob_carriers = rd.blob_carriers      # NOTE[SW6E-VN1] moved to reader.py
carrier_texts = rd.carrier_texts          # NOTE[SW6E-VN1] moved to reader.py


def rule_boxes(rec, prefixes=RULE_CLASS_PREFIXES):
    """-> (boxes, uncovered): the box of the in-force views, THE RULE THINGS' CLASSES (mtr :9827 (3)), read by command. The rule things are the objects of the rule rows the reader keeps (rec.rule_marks: a decision row or an outcome row over them); a class is a
    term of the object axis named by `prefixes`; the classes are chosen by a greedy cover, the class holding the most rule things not yet held first (ties by name), until no class adds one; a rule thing no class holds that has a region of its own on the object axis is its own box;
    the rest are `uncovered` (listed, never given a class). A view takes the in-force row of each rule in force at its time (region_query.in_force, by the reader), so the box only says which rules the view is about."""
    sets = rec.query.sets.get(rec.ak("object"), {})
    rules = set(rec.rule_marks)
    classes = sorted(t for t in sets if any(t.startswith(x) for x in prefixes))
    left, boxes = set(rules), []
    while left and classes:
        best = sorted(classes, key=lambda t: (-len(sets[t] & left), t))[0]
        got = sets[best] & left
        if not got:
            break
        boxes.append({"object": best})
        left -= got
    own = sorted(t for t in left if t in sets)
    boxes += [{"object": t} for t in own]
    return boxes, sorted(left - set(own))


def grant_family(rec, lines, table, cite_target=FAMILY_CITE):
    """-> (boxes, uncovered): the box of the permissions view, THE OPENNESS-GRANT FAMILY (mtr :9827 (3), archi :9814): the rule things that carry a cite row to the family (a row whose action is cite, whose object is a rule thing and whose target is the family), each its own box on
    the object axis (a thing with a region of its own); a member with no region of its own is `uncovered`."""
    sets = rec.query.sets.get(rec.ak("object"), {})
    rules = set(rec.rule_marks)
    family = set()
    for ln in lines:
        row = decode(ln, table)
        if row.get("action") == "cite" and row.get("target") == cite_target and isinstance(row.get("object"), str) and row["object"] in rules:
            family.add(row["object"])
    return [{"object": t} for t in sorted(family) if t in sets], sorted(t for t in family if t not in sets)


def set_in_force_boxes(plans, rec, lines, table):
    """NOTE[BLOCK1] mtr :9827 (3): the boxes of the in-force folds are the RULE THINGS' classes (active_rules), the OPENNESS-GRANT family (permissions), never the old operation boxes (the rules' life rows are decision, outcome and scope rows that no operation-axis class holds). Sets the plans' boxes
    and their caveats; the dependents of a fold (a view bound to it, a union) read the boxes from the plan. -> {fold: (boxes, uncovered)}."""
    out = {}
    for f, fn in (("active_rules", lambda: rule_boxes(rec)), ("permissions", lambda: grant_family(rec, lines, table))):
        p = plans.get(f)
        if p is None or p["status"] == "KEY" or p["kind"] != rd.IN_FORCE:
            continue
        boxes, uncovered = fn()
        out[f] = (boxes, uncovered)
        p["actions"] = []
        p["boxes"] = boxes
        p["caveats"] = [c for c in p["caveats"] if not c.startswith("kind in-force") and not c.startswith("recognises a rule")]
        p["caveats"].append("kind %s (mtr :9817 (4)); the boxes are %s (mtr :9827 (3), read by command): %d box(es)%s" % (rd.IN_FORCE, "the rule things' classes (the DRAFTS.* and RULES.* classes that hold the rules, chosen by a greedy cover, then a rule no class holds as its own box)" if f == "active_rules"
                            else "the OPENNESS-GRANT family (a rule thing with a cite row to it, each its own box)", len(boxes), "; %d rule thing(s) with no region of their own are listed, not boxed" % len(uncovered) if uncovered else ""))
        if not boxes:
            p.update(status="KEY", reason="no class of the copy holds a rule thing and no rule thing has a region of its own, so the in-force view has no box")
        elif p["status"] == "HELD":
            p["status"] = "HELD+CAVEAT"
    return out


def set_ended_boxes(plans):
    """(archi :9867) old_rules is declared with ITS OWN box, the boxes active_rules has, and the kind ended, with no member: it shows every version of a rule whose segment in force has ended, which is the rules active_rules shows (or showed) read at their ended segments.
    The old code's meaning (the replaced versions and every record of a retired rule, views.py _old_rules) is the complement of active_rules over the rule records; here that is the ended segments of the same rules. A fold of ENDED_FOLDS whose plan or whose active_rules plan is a KEY line, or whose active_rules
    has no box, is left as it stands. -> [the folds changed]."""
    out = []
    src = plans.get("active_rules")
    for f in ENDED_FOLDS:
        p = plans.get(f)
        if p is None or p["status"] == "KEY" or src is None or src["status"] == "KEY" or src["kind"] != rd.IN_FORCE or not src["boxes"]:
            continue
        p.update(kind=rd.ENDED, boxes=[dict(b) for b in src["boxes"]], parts=[], actions=[])
        p["caveats"] = [c for c in p["caveats"] if not c.startswith("composite of") and not c.startswith("recognises a rule")]
        p["caveats"].append("kind %s (archi :9867): every version of a rule whose segment in force has ended at the view's time (a decision with existence 0, or a later decision on the same id); the boxes are the ones active_rules has (%d box(es)); no member" % (rd.ENDED, len(p["boxes"])))
        if p["status"] == "HELD":
            p["status"] = "HELD+CAVEAT"
        out.append(f)
    return out


def definition_plan(lines, table, words_used):
    """-> ({word: (kind, shape, range)}, [(word, why listed)], held kinds {kind: parameters}): the WHOLE FORM of a definition (mtr :9827 (4)): a parameter of the copy carries a field-kind row, a field-shape row and a field-range row (a CREATE-RELATIONSHIP row whose target detail is the thing
    field-kind, field-shape or field-range: `<thing>:<field id>`). The kinds the copy holds are read from its field-kind rows; for a word whose domain (WORD_DOMAIN, design/79 section 3) has a held kind, the shape and the range are the ones most of the copy's parameters of that kind carry
    (else most of all its parameters; ties by name), read by command. A word whose kind the copy does not hold is LISTED, and a kind is never made."""
    ids = dict((w, table.id_of(w)) for w in ("field-kind", "field-shape", "field-range") if w in table.births)
    fk = table.births.get("field-kind")
    held, got = {}, {}
    for ln in lines:
        row = decode(ln, table)
        t = row.get("target")
        if row.get("action") == NS_ACT and isinstance(t, lf.Detailed) and isinstance(t.value, str) and isinstance(row.get("object"), str):
            for w, i in ids.items():
                if t.extra == i:
                    got.setdefault(row["object"], {})[w] = t.value
    for params in got.values():
        if "field-kind" in params:
            held[params["field-kind"]] = held.get(params["field-kind"], 0) + 1

    def usual(field, kind):
        """The value of `field` that most parameters of the kind carry, when more than one does (a value only one parameter carries, such as the range thing a parameter was born with, is that parameter's own and is not followed); else the value most parameters of the copy carry."""
        def most(pool):
            counts = {}
            for v in pool:
                counts[v] = counts.get(v, 0) + 1
            return counts
        of_kind = most([p[field] for p in got.values() if field in p and p.get("field-kind") == kind])
        shared = dict((v, n) for v, n in of_kind.items() if n > 1)
        counts = shared or most([p[field] for p in got.values() if field in p])
        return sorted(counts, key=lambda v: (-counts[v], v))[0] if counts else None
    plan, listed = {}, []
    for w in words_used:
        dom = WORD_DOMAIN.get(w)
        kind = DOMAIN_KIND.get(dom)
        if fk is None:
            listed.append((w, "the copy holds no thing field-kind"))
        elif kind in held:
            shape, rng = usual("field-shape", kind), usual("field-range", kind)
            if shape is None or rng is None:
                listed.append((w, "the copy holds the kind %s but no field-shape or no field-range row to follow" % kind))
            else:
                plan[w] = (kind, shape, rng)
        else:
            listed.append((w, "its values are %s (design/79 section 3: %s) and the copy holds the field kinds %s, none of them %s" % (dom, kind, ", ".join("%s x %d" % kv for kv in sorted(held.items())), kind)))
    return plan, listed, held


def definition_rows(rs_, plan, ids):
    """Three definition rows per word: CREATE-RELATIONSHIP <word> <kind>:field-kind, <word> <shape>:field-shape, <word> <range>:field-range (the form of the copy's rows at lines 4402 to 4404). ids = {'field-kind': id text, ...}."""
    for w, (kind, shape, rng) in plan.items():
        for field, value in (("field-kind", kind), ("field-shape", shape), ("field-range", rng)):
            rs_.add({"action": NS_ACT, "object": w, "target": lf.Detailed(value, ids[field])})


def word_of(rw):
    """The declaration word of a row of a RowSet (before assembly) whose object detail is a Word, else None."""
    o = rw.get("object")
    return o.extra.word if isinstance(o, lf.Detailed) and isinstance(o.extra, Word) else None


def view_boxes(p, plans):
    """The boxes a declared old view or class view reads (the closure of its unions for a view bound to a fold)."""
    if p.get("bind"):
        return [bx for f in [p["bind"]] + union_closure(p["bind"], plans) for bx in plans[f]["boxes"]]
    return list(p.get("boxes") or [])


def hides_for(rec, boxes, events, unaliased):
    """['object'] when some event the boxes hold names a thing in `unaliased` as its object (it has no alias in the view of a non-OS viewer: the view declares the loss of the object field, vhides); else []. A thing in `unaliased` in any other field is a refusal by name."""
    for ev in events:
        if ev["object"] not in unaliased:
            continue
        if any(rd.in_region(rec, bx, dict((ax, ev.get(ax)) for ax in bx)) for bx in boxes):
            return ["object"]
    return []


def build_rows(lines, names, table, rec, folds, plans, vplans, cplans, cites=None, hides=None, defs=None, def_ids=None, words=None):
    rs_ = RowSet(table, cites=cites)
    hides = hides or {}
    # the declaration words and the new view things are born once, in the order first used
    births_needed = [a for a in (words if words is not None else ACTS_BORN) if a not in table.births]
    for a in births_needed:
        rs_.birth(a)
    for c in CLASS_NAMES:
        if cplans[c]["status"] == "HELD":
            rs_.birth(cplans[c]["name"], "CREATE-VIEW")
    D = lf.Detailed
    for c in CLASS_NAMES:                                     # AWIG-SW6E PART KD-1 (archi :13184 [A2]): the ONE kind link of each class view, stated at its birth: into the kind class of the views (the form of the other views' own kind links); the link into its viewer's class (a kind class of the actors) was a SECOND kind step and is gone: the viewer is the declaration's own row (V_FOR)
        p = cplans[c]
        if p["status"] == "HELD":
            rs_.add({"action": NS_ACT, "object": p["name"], "target": D(VIEW_KIND_CLASS, "NS")})
    if defs:
        definition_rows(rs_, defs, def_ids)
    for f in folds:                                           # the folds
        p = plans[f]
        if p["status"] == "KEY":
            continue
        members = direct_members(f, plans)
        declaration_rows(rs_, f, declared_kind(p["kind"], p["boxes"], members), rec.os_body, OS_MEASURE, "positions", p["boxes"], members)
    for v, p in vplans.items():                               # the old views
        if p["status"] == "KEY":
            continue
        if p["bind"]:
            declaration_rows(rs_, v, declared_kind(p["kind"], [], [p["bind"]]), p["viewer"], CLASS_MEASURE, "names", [], [p["bind"]], hides.get(v, ()))
        else:
            declaration_rows(rs_, v, p["kind"], p["viewer"], CLASS_MEASURE, "names", p["boxes"], [], hides.get(v, ()))
    for c in CLASS_NAMES:                                     # the class views
        p = cplans[c]
        if p["status"] == "KEY":
            continue
        unions = top_folds(folds, plans) if p["union"] == "folds" else []
        declaration_rows(rs_, p["name"], "filter", p["viewer"], p["measure"], p["shows"], p["boxes"], unions, hides.get(p["name"], ()))
    return rs_


def resolve_words(row, t2):
    """The row with every Word detail of its object or target written as the string the reader reads: `<word id>-<value>`, the value the blob thing's id for an alias."""
    r = dict(row)
    for col in ("object", "target"):
        v = r.get(col)
        if isinstance(v, lf.Detailed) and isinstance(v.extra, Word):
            w = v.extra
            r[col] = lf.Detailed(v.value, "%s-%s" % (t2.id_of(w.word), t2.id_of(w.value) if w.value_is_name else w.value))
    return r


def assemble(lines, table, rs_):
    """-> (new lines, new name lines, blobs {hex: text}, the table with the births, the first added position). The added births come first, each a row of its own (a blob's carries its hash as the object's detail); every row after is encoded in the copy's own form with the copy's own stand-in times."""
    n = len(lines)
    when = lf.decode_line(lines[-1].rstrip("\n").partition("\t")[0] + "\n", table)[1]
    pos = dict((name, n + 1 + i) for i, (name, _) in enumerate(rs_.births))
    births = dict(table.births)
    births.update(pos)
    t2 = ExactTable(births, {}, [], [], dict((n, f) for n, f in table.families.items() if n not in pos))
    out, blobs = [], {}
    for name, act in rs_.births:
        row = {"actor": rs_.maker, "action": act, "object": name}
        if name in rs_.blob_hex:
            row["object"] = lf.Detailed(name, HASH_PREFIX + rs_.blob_hex[name])
        if rs_.cites.get(act):
            row["rule_cited"] = rs_.cites[act]
        out.append(lf.encode_row(row, t2, list(when)))
    for r, payload in rs_.rows:
        head = lf.encode_row(resolve_words(r, t2), t2, list(when))
        if payload is not None:
            text = json.dumps(payload, separators=(",", ":"), ensure_ascii=False, allow_nan=False)
            h = hashlib.sha256(text.encode("utf-8")).hexdigest()
            blobs[h] = text
            head = head.rstrip("\n") + "\tsha256:" + h + "\n"
        out.append(head)
    blobs.update(rs_.blob_text)
    names_new = ["%s\t%s\n" % (lf.id_text(pos[name]), name) for name, _ in rs_.births]
    return list(lines) + out, names_new, blobs, t2, n + 1


def write_copy(indir, outdir, new_lines, names_new, blobs):
    os.makedirs(outdir, exist_ok=True)
    with open(os.path.join(indir, "candidate-founding.lines"), "rb") as fh:
        base = fh.read()
    n_in = base.count(b"\n")
    with open(os.path.join(outdir, "candidate-founding.lines"), "wb") as fh:
        fh.write(base + "".join(new_lines[n_in:]).encode("utf-8"))
    with open(os.path.join(indir, "candidate-names.tsv"), "rb") as fh:
        nb = fh.read()
    with open(os.path.join(outdir, "candidate-names.tsv"), "wb") as fh:
        fh.write(nb + ("" if nb.endswith(b"\n") or not nb else "\n").encode() + "".join(names_new).encode("utf-8"))
    bd = os.path.join(outdir, "blobs")
    if os.path.isdir(bd):
        shutil.rmtree(bd)
    shutil.copytree(os.path.join(indir, "blobs"), bd) if os.path.isdir(os.path.join(indir, "blobs")) else os.makedirs(bd)
    for h, text in blobs.items():
        with open(os.path.join(bd, h), "w", encoding="utf-8", newline="") as fh:
            fh.write(text)


# ---------------------------------------------------------------------------------------------------------------------------------- the checks

ID_TOKEN = re.compile(lf.ID_PATTERN)
EXACT_TIME = re.compile(r"\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d")


def shown(rec, name):
    """-> (declaration, output lines) of a view as the reader shows it from the record."""
    decl = rec.declaration(name)
    return decl, rd.show(rec, decl)


def check_view(rec, name):
    """The reader's verification of one declared view, with the cases it cannot measure named: -> dict(state, rows, findings, measured, declared)."""
    decl = rec.declaration(name)
    out = {"name": name, "viewer": decl.viewer, "kind": decl.kind, "measure": decl.measure, "shows": decl.shows}
    try:
        rows = rd.reduce_rows(decl, rd.select(rec, decl))
    except rd.ViewRefused as e:
        out.update(state="REFUSED", rows=0, findings=[str(e)], measured=[], declared=sorted(decl.loses))
        return out
    out["rows"] = len(rows)
    scan = rd.reduce_rows(decl, rd.select_scan(rec, decl))
    out["scan_equal"] = [r["pos"] for r in rows] == [r["pos"] for r in scan]
    if not rows:
        out.update(state="EMPTY", findings=[] if out["scan_equal"] else ["the rows held differ from the plain scan"], measured=[], declared=sorted(decl.loses))
        return out
    try:
        res = rd.verify(rec, decl)
    except rd.ViewRefused as e:
        out.update(state="UNMEASURED", findings=[], note=str(e), measured=[], declared=sorted(decl.loses))
        return out
    out.update(state="GREEN" if not res["findings"] and out["scan_equal"] else "RED", findings=res["findings"], measured=res["measured"], declared=res["declared"], lines=res["lines"])
    return out


def who_sees(rec, name, lines):
    """The finding rows of the rule 'only the OS sees ids and exact times' over one view's output: a non-OS view shows no id and no exact time; the OS view shows both."""
    decl = rec.declaration(name)
    ids = sorted(set(m for ln in lines for m in ID_TOKEN.findall(ln)))
    exact = sorted(set(m for ln in lines for m in EXACT_TIME.findall(ln)))
    f = []
    if decl.viewer != rec.os_body:
        if ids:
            f.append("the view %s of %s shows an id: %s" % (name, decl.viewer, ", ".join(ids[:3])))
        if exact:
            f.append("the view %s of %s shows an exact time: %s" % (name, decl.viewer, ", ".join(exact[:2])))
    elif lines:
        if not ids:
            f.append("the OS view %s shows no id" % name)
        if not exact:
            f.append("the OS view %s shows no exact time" % name)
    return f


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


# ---------------------------------------------------------------------------------------------------------------------------------- the run

def run(indir, outdir, evdir=None, expect=(42, 16)):
    lines, names, table = read_copy(indir)
    blobs_in = os.path.join(indir, "blobs")
    rec0 = make_record(lines, table, blobs_in)
    if rec0.os_body is None:
        raise Refused(NO_COPY, "the copy holds no oath row, so the record names no body that holds the recording office (the OS's viewer is read from it, never named here)")
    old = kept_old_views()          # BUILD 3A PART 2: the old code's readings are KEPT; this step opens no file of src/awigos
    folds, handlers = old["folds"], old["handlers"]
    writers = rule_id_writers()
    plans = fold_plan(rec0, folds, handlers, None, None, None, None, writers, analyses=old["analyses"])
    in_force_boxes = set_in_force_boxes(plans, rec0, lines, table)          # NOTE[BLOCK1] {fold: (boxes, uncovered)} for the result
    set_ended_boxes(plans)                                                    # old_rules takes the boxes active_rules has and the kind ended
    unread = [f for f in folds if plans[f]["unreadable"]]          # NOTE[VW1] plan stop 7 (c) counts the folds whose computing function CANNOT BE READ from src; a fold whose function is read and whose rows no class or kind holds is a VIEW-KEY line by mtr's order (:9739 (2)), not a stop
    if len(unread) * 4 > len(folds):
        raise Refused(STOP_QUARTER, "%d of %d folds have a function that cannot be read (more than a quarter): %s" % (len(unread), len(folds), ", ".join(unread)), unread)       # plan 7 (c): STOP
    views, foldline, where = census(lines, table, rec0, folds)
    if len(views) != expect[0] or len(foldline) != expect[1]:
        raise Refused(NO_COPY, "the copy holds %d old views and %d of %d folds (the plan names %d and %d)" % (len(views), len(foldline), len(folds), expect[0], expect[1]))
    classes = classes_of(lines, table)
    family = actor_family(lines, table)
    vplans = view_plan(views, foldline, where, plans, rec0, classes, family, seed_derivations(), old["branches"])
    readings = reading_rows(lines, table, classes)
    cplans = class_plan(rec0, classes, readings)
    rules = allowing_rules(rec0, MAKER, CITED_ACTS)
    cites = dict((a, hits[0]) for a, hits in rules.items() if len(hits) == 1)       # CREATE-VIEW is the act of the declaration rows and the alias rows (archi :9746 (1)): they cite its grant; the rule found is the owner's class region on CREATE-VIEW
    # the names the added rows give before any row is built: the words and the class views are born first; their line positions follow the copy's last line
    n = len(lines)
    words_used = list(ACTS_BORN)
    new_names = [a for a in words_used if a not in table.births] + [cplans[c]["name"] for c in CLASS_NAMES if cplans[c]["status"] == "HELD"]
    newpos = dict((name, n + 1 + i) for i, name in enumerate(new_names))
    pos_of = dict(table.births)
    pos_of.update(newpos)
    text_of = dict((lf.parse_id(i), t) for i, t in names)
    text_of.update((p, nm) for nm, p in newpos.items())
    # an alias for everything a non-OS view shows: every value of every field of every event row (the reader's own measure changes a field to another value of the pool) and the things this build births
    pool = set(v for f in rd.EVENT_AXES for v in rec0.pool[f])
    things = set(k for k in pool if k in pos_of) | set(newpos)
    blob_things = sorted(k for k in things if k.startswith("blob:"))
    carriers = blob_carriers(lines, table, blob_things)                                 # NOTE[VW1-R4] mtr :9817 (3): a blob is named by its carrier and parameter, the record's own names
    ctext = carrier_texts(carriers, lambda t: text_of.get(pos_of.get(t), t))
    unnamed = sorted(b for b in blob_things if b not in ctext)                          # a thing with no name in the record: LISTED; no alias is made for it and the views that hold it declare the loss
    for b, t in ctext.items():
        text_of[pos_of[b]] = t
    # NOTE[BLOCK1] (mtr :9827 (2)) the reader reads the oath by its place (VE4 resume 4: the first office row that is a birth act other than CREATE-VIEW), so an alias row of recording-office is an alias and the oath thing is named like any thing
    atext = alias_texts(pos_of, text_of, things - set(unnamed))
    viewers = sorted(set(p["viewer"] for p in vplans.values() if p["viewer"] and p["status"] == "HELD") | set(p["viewer"] for p in cplans.values() if p["status"] == "HELD" and p["shows"] == "names"))
    # NOTE[BLOCK1] the alias texts are blob things born by CREATE-VIEW, in their alias row's write: each is an event of the CREATE-VIEW class and no non-OS view holds the views' own rows, so none declares the loss of the object field for them; a view whose region DOES hold a CREATE-VIEW event still would, and is found here by the same measure as for a thing with no name
    ghost = {"actor": MAKER, "operation": CREATE_VIEW, "object": GHOST, "target": None, "cite": cites.get(CREATE_VIEW)}
    unaliased = set(unnamed) | {GHOST}
    events_u = [e for e in rec0.events if e["object"] in unaliased] + [ghost]
    hides = {}
    for v, p in vplans.items():
        if p["status"] != "KEY" and p["kind"] not in (rd.IN_FORCE, rd.ENDED):
            h = hides_for(rec0, view_boxes(p, plans), events_u, unaliased)
            if h:
                hides[v] = h
    for c in CLASS_NAMES:
        p = cplans[c]
        if p["status"] != "KEY" and p["shows"] == "names":
            h = hides_for(rec0, view_boxes(p, plans), events_u, unaliased)
            if h:
                hides[p["name"]] = h
    words_used = [w for w in words_used if w != rd.V_HIDES or hides]
    defs, listed_defs, held_kinds = definition_plan(lines, table, words_used)
    def_ids = dict((w, table.id_of(w)) for w in ("field-kind", "field-shape", "field-range") if w in table.births)
    rs_ = build_rows(lines, names, table, rec0, folds, plans, vplans, cplans, cites, hides, defs, def_ids, words_used)
    blob_of = {}          # NOTE[SW6E-B4A2] no alias row is written (add_alias_rows ended): no text is born as a blob for one
    alias_viewers = dict((v, atext) for v in viewers)
    new_lines, names_new, blobs, t2, first = assemble(lines, table, rs_)
    write_copy(indir, outdir, new_lines, names_new, blobs)
    return {"lines": lines, "names": names, "table": table, "table2": t2, "rec0": rec0, "folds": folds, "plans": plans, "views": views, "vplans": vplans, "cplans": cplans, "rs": rs_, "first": first, "added": len(new_lines) - len(lines),
            "alias_viewers": alias_viewers, "classes": classes, "foldline": foldline, "where": where, "blobs": blobs, "rules": rules, "cites": cites, "hides": hides, "defs": defs, "listed_defs": listed_defs, "held_kinds": held_kinds,
            "in_force_boxes": in_force_boxes, "unnamed": unnamed, "carriers": carriers, "ctext": ctext, "blob_of": blob_of, "atext": atext, "words_used": words_used,
            "owner_viewer": viewer_identity(rec0, lines, table, next(iter(sorted(set(p["viewer_link"] for p in vplans.values() if p["viewer_link"]))), None)), "readings": readings, "writers": writers, "family": family}


def read_back(outdir):
    lines, names, table = read_copy(outdir)
    return lines, table, make_record(lines, table, os.path.join(outdir, "blobs"))


def oath_line(lines, table):
    for pos, ln in enumerate(lines, 1):
        o = decode(ln, table).get("object")
        if isinstance(o, lf.Detailed) and o.value == "recording-office":
            return pos
    raise Refused(NO_COPY, "the copy holds no end seal (a recording-office row)")


# ---------------------------------------------------------------------------------------------------------------------------------- the checks A2, the plants, the evidence

def added_rows(lines2, table2, first):
    """[(position, row)] of the rows this build added."""
    return [(pos, decode(ln, table2)) for pos, ln in enumerate(lines2, 1) if pos >= first]


def declaration_text(lines2, table2, first, name):
    out = []
    for pos, row in added_rows(lines2, table2, first):
        d_ = decl_of(row, table2)
        if d_ and d_[0] == name and d_[1] in rd.VIEW_ACTS:
            t = d_[3]
            out.append("%d CREATE-VIEW %s:%s-%s%s%s" % (pos, name, d_[1], d_[2], " -> %s" % t if isinstance(t, str) else "", "  payload by hash" if "\t" in lines2[pos - 1] else ""))
    return out


def check_all(indir, outdir, r, rec2, lines2, table2, res, outputs):
    """-> [(label, ok, detail)]: the checks A2 (i) to (iv) over the written copy; (v) is the caller's (two runs)."""
    out = []
    first = r["first"]
    standing = list(r["views"]) + list(r["folds"])
    key_ids = set([f for f in r["folds"] if r["plans"][f]["status"] == "KEY"] + [v for v, p in r["vplans"].items() if p["status"] == "KEY"])
    declared = set(rec2.view_order)
    missing = [x for x in standing if x not in declared and x not in key_ids]
    both = [x for x in standing if x in declared and x in key_ids]
    births = {}
    for ln in lines2:
        row = decode(ln, table2)
        o = row.get("object")
        if row.get("action") in ("CREATE-VIEW", "CREATE-INFO") and isinstance(o, lf.Detailed) and isinstance(o.extra, str) and o.extra.startswith(HASH_PREFIX) and isinstance(o.value, str):
            births[o.value] = births.get(o.value, 0) + 1                           # a blob thing's birth carries its hash as the object's detail
        elif row.get("action") in ("CREATE-VIEW", "CREATE-INFO") and isinstance(o, str):
            births[o] = births.get(o, 0) + 1
    twice = sorted(x for x in standing if births.get(x, 0) != 1)
    new_births = [n for n, _ in r["rs"].births]
    reborn = sorted(n for n in new_births if births.get(n, 0) != 1)
    try:
        RowSet(table2).birth("view:rule-master")
        planted = "NOT refused"
    except Refused as e:
        planted = e.name
    out.append(("A2(i)", not missing and not both and not twice and not reborn and planted == SECOND_BIRTH,
                "%d old views and folds stand: %d declared, %d VIEW-KEY lines, %d missing, %d in both; each born once (%d births at other than one); the %d new births once each; a second birth of view:rule-master is refused by name: %s" % (
                    len(standing), len(declared & set(standing)), len(key_ids), len(missing), len(both), len(twice), len(new_births), planted)))
    states = {}
    for v, c in res.items():
        states[c["state"]] = states.get(c["state"], 0) + 1
    bad = [v for v, c in res.items() if c["state"] in ("RED", "REFUSED") or not c.get("scan_equal", True)]
    out.append(("A2(ii)", not bad, "%d declared views read back from the record: %s; rows held equal the plain scan in every view; measured losses equal declared losses in every GREEN view; bad: %s" % (
        len(res), ", ".join("%s %d" % kv for kv in sorted(states.items())), ", ".join(bad) or "none")))
    seen, finds = {"os": 0, "other": 0}, []
    for v, lines_ in outputs.items():
        if not lines_:
            continue
        f = who_sees(rec2, v, lines_)
        finds += f
        seen["os" if rec2.declaration(v).viewer == rec2.os_body else "other"] += 1
    out.append(("A2(iii)", not finds, "%d non-OS views with rows show no id and no exact time; %d OS views with rows show both; findings: %s" % (seen["other"], seen["os"], "; ".join(finds[:3]) or "none")))
    with open(os.path.join(indir, "candidate-founding.lines"), "rb") as fh:
        base = fh.read()
    with open(os.path.join(outdir, "candidate-founding.lines"), "rb") as fh:
        got = fh.read()
    oath = oath_line(lines2, table2)
    rows = added_rows(lines2, table2, first)
    notowner = [p for p, row in rows if row.get("actor") != MAKER]
    used = sorted(set(d_[1] for pos, row in rows for d_ in [decl_of(row, table2)] if d_))
    defined = sorted(w for pos, row in rows if row.get("action") == NS_ACT and isinstance(row.get("target"), lf.Detailed) and row["target"].extra == table2.id_of("field-kind") and isinstance(row.get("object"), str) for w in [row["object"]])
    listed = sorted(w for w, _ in r["listed_defs"])
    undefined = [w for w in used if w not in defined and w not in listed]
    out.append(("A2(vi)", not undefined and sorted(defined) == sorted(r["defs"]), "%d declaration words are used: %d have a definition row (%s), %d are LISTED (%s); none used without one or the other: %s" % (
        len(used), len(defined), ", ".join(defined), len(listed), ", ".join(listed), "none" if not undefined else ", ".join(undefined))))
    out.append(("A2(iv)", got.startswith(base) and len(base.splitlines()) == first - 1 and first > oath and not notowner,
                "the copy less the %d added lines equals the input byte for byte (%d bytes); the end seal is line %d, the first added line %d (every added row a y row); every added row is the owner's (%d not)" % (len(rows), len(base), oath, first, len(notowner))))
    return out


def plant_second_birth(table):
    """PLANT 1: a second birth of a standing view. -> the name of the refusal, or None when nothing refused it."""
    try:
        RowSet(table).birth("view:rule-master", "CREATE-VIEW")
    except Refused as e:
        return e.name
    return None


def plant_loses_removed(lines2, table2, first, blobs, view):
    """PLANT 2: one 'loses' row of a view removed from a copy. -> the reader's finding for that view on the planted copy."""
    keep, removed = [], None
    for pos, ln in enumerate(lines2, 1):
        d_ = decl_of(decode(ln, table2), table2) if pos >= first else None
        if removed is None and d_ and d_[0] == view and d_[1] == rd.V_LOSES and d_[2] == "time-finer-than-measure":
            removed = pos
            continue
        keep.append(ln)
    rec = make_record(keep, table2, blobs)
    c = check_view(rec, view)
    return removed, c["state"], c["findings"]


def plant_id_shown(rec, view, thing="owner"):
    """PLANT 3: the alias of a thing in the view's viewer replaced by the thing's id, on the reader's record in memory (the alias map the reader built from the rows). -> (the finding rows of the rule over the view's output, the number of aliases changed)."""
    decl = rec.declaration(view)
    saved = rec.aliases[decl.viewer].get(thing)
    n = 0
    if saved is not None:
        rec.aliases[decl.viewer][thing] = rec.table.id_of(thing)
        n = 1
    try:
        return who_sees(rec, view, rd.show(rec, decl)), n
    finally:
        if saved is not None:
            rec.aliases[decl.viewer][thing] = saved


def plant_class_shows_positions(lines2, table2, first, blobs, view):
    """PLANT 3b: a class's view declared to show positions, on a copy. -> the name of the reader's refusal."""
    keep = []
    for pos, ln in enumerate(lines2, 1):
        d_ = decl_of(decode(ln, table2), table2) if pos >= first else None
        if d_ and d_[0] == view and d_[1] == rd.V_SHOWS:
            parts = ln.split(" ")
            parts[2] = parts[2][:parts[2].rindex("-") + 1] + "positions"
            ln = " ".join(parts)
        keep.append(ln)
    rec = make_record(keep, table2, blobs)
    try:
        rec.declaration(view)
    except rd.ViewRefused as e:
        return e.name
    return None


def plant_word_unchecked(lines2, table2, first, blobs, view):
    """PLANT 4 (item 1): the word of one declaration row of a view is no declaration word, on a copy. The reader refuses the detail by name (not-a-declaration-word) and reads the row as no declaration. -> (the refusal name listed, the number of declaration rows the view lost)."""
    keep, hit = [], None
    for pos, ln in enumerate(lines2, 1):
        d_ = decl_of(decode(ln, table2), table2) if pos >= first else None
        if hit is None and d_ and d_[0] == view and d_[1] == rd.V_SHOWS:
            parts = ln.split(" ")
            left, _, value = parts[2].rpartition(":")[2].partition("-")
            parts[2] = parts[2].rpartition(":")[0] + ":not-a-word-" + value
            ln, hit = " ".join(parts), pos
        keep.append(ln)
    rec = make_record(keep, table2, blobs)
    return [x["name"] for x in rec.refused if x["pos"] == hit], rec.raw[view]["shows"]


def plant_definition_dropped(lines2, table2, first, listed=(), word="vmeasure"):
    """PLANT 5 (item 5): the definition row of a word dropped from a copy: the definitions check (A2(vi)) names the word."""
    fk = table2.id_of("field-kind")
    keep = [ln for pos, ln in enumerate(lines2, 1) if not (pos >= first and decode(ln, table2).get("object") == word and decode(ln, table2).get("action") == NS_ACT and isinstance(decode(ln, table2).get("target"), lf.Detailed) and decode(ln, table2)["target"].extra == fk)]
    used = sorted(set(d_[1] for pos, ln in enumerate(keep, 1) if pos >= first for d_ in [decl_of(decode(ln, table2), table2)] if d_))
    defined = set(decode(ln, table2)["object"] for pos, ln in enumerate(keep, 1) if pos >= first and decode(ln, table2).get("action") == NS_ACT and isinstance(decode(ln, table2).get("target"), lf.Detailed) and decode(ln, table2)["target"].extra == fk)
    return len(lines2) - len(keep), [w for w in used if w not in defined and w not in listed]


TSV_HEAD = "kind\tid\tborn_line\tnesting\tfunction (read only)\trows_read\tkeeps\tve4_kind\tregion\tstatus\tcaveat_or_reason\tdecl_rows\trows_held\n"


def region_text(boxes, unions=()):
    t = " | ".join("{" + ", ".join("%s=%s" % (a, b[a]) for a in sorted(b)) + "}" for b in boxes)
    if unions:
        t += (" | " if t else "") + "union of " + ", ".join(unions)
    return t or "none"


def keeps_text(kind):
    return {"latest": "the latest row per object", "earlier": "every row but the latest per object (the complement)", "filter": "every row", "in-force": "the row each rule in force at the view's time is in force from", "composite": "the latest row per object, of the things that exist at the view's time", "ended": "the rows of every version of a rule whose segment in force has ended at the view's time"}[kind]


def evidence_texts(r, res, lines2, table2):
    """-> (FOLD-TO-DECLARATION.tsv, VIEW-KEY.tsv) texts."""
    first = r["first"]
    per_obj = {}
    for pos, row in added_rows(lines2, table2, first):
        d_ = decl_of(row, table2)
        if d_ and d_[1] in rd.VIEW_ACTS:
            per_obj[d_[0]] = per_obj.get(d_[0], 0) + 1
    held = lambda n: str(res[n]["rows"]) if n in res else "-"
    tsv, key = [TSV_HEAD], ["thing\tfield\twhat the copy or the tool lacks\treason, for archi\n"]
    for f in r["folds"]:
        p = r["plans"][f]
        nest = "fold thing (a bare CREATE-INFO); bound by %s" % ", ".join(v for v, vp in r["vplans"].items() if vp["bind"] == f)
        reads = "; ".join("%s (class %s)" % (c, t) for c, t in p["actions"]) or ("rows whose object is a rule thing" if p["rule_key"] else "the rows of " + ", ".join(p["parts"]))
        if p["missing"]:
            reads += "; no class in the copy for " + ", ".join(p["missing"])
        tsv.append("\t".join(["fold", f, str(r["foldline"][f]), nest, " -> ".join(p["chain"]), reads, keeps_text(p["kind"]), p["kind"] + (" + union" if p["parts"] else ""),
                              region_text(p["boxes"], union_closure(f, r["plans"]) if p["status"] != "KEY" else ()) if p["status"] != "KEY" else "none", p["status"], "; ".join(p["caveats"]) if p["status"] != "KEY" else p["reason"], str(per_obj.get(f, 0)), held(f)]) + "\n")
        if p["status"] == "KEY":
            key.append("%s\tdeclaration\tVE4's kinds do not hold the fold\t%s\n" % (f, p["reason"]))
    for v, p in r["vplans"].items():
        nest = "; ".join("%s:%s" % kv for kv in p["links"])
        fold = p["bind"] or p.get("fold")
        fp = r["plans"].get(fold) if fold else None
        if p["bind"]:
            reads, kind, region = "the rows of the fold %s" % fold, p["kind"], region_text([], [p["bind"]] + union_closure(p["bind"], r["plans"]))
        else:
            reads = "the rows of the fold %s narrowed by %s = %s" % (fold, p["dimension"], p["value"]) if p["dimension"] else "the rows of the fold %s narrowed by one dimension whose value the copy does not hold" % fold
            kind, region = p.get("kind") or "-", region_text(p["boxes"])
        tsv.append("\t".join(["view", v, str(p["line"]), nest, " -> ".join(fp["chain"]) if fp else "-", reads, keeps_text(kind) if kind in ("latest", "earlier", "filter", "in-force", "composite", "ended") else "-", kind or "-", region if p["status"] != "KEY" else "none", p["status"], p["reason"] or "; ".join(fp["caveats"] if fp else []), str(per_obj.get(v, 0)), held(v)]) + "\n")
        if p["status"] == "KEY":
            key.append("%s\tdeclaration\tno declaration written\t%s\n" % (v, p["reason"]))
    for c in CLASS_NAMES:
        p = r["cplans"][c]
        tsv.append("\t".join(["class-view", p["name"], "-", "NS %s (its one kind link; the viewer %s of the class thing %s is the declaration's own row)" % (VIEW_KIND_CLASS, p["viewer"], p["thing"]), "tools/views/declared_in_record.py:class_plan", "the things the class sees (object class VIEW.%s)" % c if p["boxes"] else ("the rows of the OS's folds" if c == "OS" else "none"),
                              "every row", "filter", region_text(p["boxes"], union_closure_all(r) if c == "OS" else ()) if p["status"] != "KEY" else "none", p["status"], p["reason"], str(per_obj.get(p["name"], 0)), held(p["name"])]) + "\n")
        if p["status"] == "KEY":
            key.append("%s\tview of the actor class\tno region\t%s\n" % (c, p["reason"]))
    key.append("all non-OS views\ttime measure\tthe owner's setting (:9671) is not in the copy\tscratch default one day (%d); the old record's own time form is ISO-8601 UTC at microsecond resolution (src/awigos/kernel/reconcile.py:85), exact, which only the OS may show; CONFLICT with ruling :9714 (3) 'the old record's own display measure'; the owner's setting replaces it\n" % CLASS_MEASURE)
    ovw = r["owner_viewer"]
    n_old = sum(1 for p in r["vplans"].values() if p["status"] != "KEY")
    res_ = sorted(set((p["viewer_link"], p["viewer"], p["viewer_why"]) for p in r["vplans"].values() if p["viewer_link"]))
    key.append("the %d declared old views\tviewer (mtr :9753 (4))\tthe viewer each old view's nesting link names is the thing %s, an information thing and no actor; an actor field resolves in the ACTOR family only (:9700), found by command (actor_family: the things born by CREATE-ACTOR: %s)\t%s. The thing %s was born at line %s by %s citing %s (%s the end seal at line %s); the actor of the end seal is %s (born at line %s by %s); %s lies in no actor-axis class (%s); %d rows name it. The declaration rows (vfor) and the alias rows name the actor %s; the nesting links of the old views stay as the copy holds them (no second birth); the lift's root fix stays owed (not this build's)\n" % (
        n_old, ovw["viewer"], ", ".join(sorted(r["family"])), "; ".join("%s -> %s (%s)" % t for t in res_), ovw["viewer"], ovw["birth_line"], ovw["birth_act"], ovw["birth_cite"], "after" if ovw["after_seal"] else "before", ovw["seal_line"], ovw["seal_actor"], ovw["actor_birth_line"],
        ovw["actor_birth_act"], ovw["viewer"], ", ".join(ovw["classes_of_viewer"]) or "none", ovw["rows_naming_it"], ", ".join(sorted(set(p["viewer"] for p in r["vplans"].values() if p["viewer"] and p["status"] != "KEY")))))
    cited = {}
    for rw, _ in r["rs"].rows:
        k = rw.get("rule_cited") or "none"
        cited[k] = cited.get(k, 0) + 1
    nb = {}
    for n_, act in r["rs"].births:
        k = r["cites"].get(act) or "none"
        nb[k] = nb.get(k, 0) + 1
    n_alias = sum(1 for rw, _ in r["rs"].rows if word_of(rw) == rd.ALIAS)
    key.append("the added rows\trule cited (archi :9746 (1))\tdecided rules of the copy found by command (allowing_rules: an approve-rule row, an OUT.permit outcome, the operation class on the operation axis, an actor-axis class that holds the owner): %s\tcited by act: births %s; all added rows by the rule they cite: %s. Every declaration row (%d declaration words) and every alias row (%d) is a CREATE-VIEW row and cites the grant of CREATE-VIEW; the blob births cite the grant of CREATE-INFO; the nesting links and the definition rows the grant of CREATE-RELATIONSHIP. FOR ARCHI: which rule allows the declaration of a view stays the creation reading\n" % (
        "; ".join("%s -> %s" % (a, ", ".join(h) or "NONE") for a, h in r["rules"].items()), ", ".join("%s x %d" % kv for kv in sorted(nb.items())), ", ".join("%s x %d" % kv for kv in sorted(cited.items()) if kv[0] != "none") or "none",
        sum(1 for rw, _ in r["rs"].rows if word_of(rw) in rd.VIEW_ACTS), n_alias))
    key.append("tools/views/reader.py\tthe three hand-overs (mtr :9753 (2))\tRETIRED: this tool gives the reader the copy's lines as they are (Record(lines, table, axis_key, blobs=dir)); an alias or a declaration row whose payload is a blob reference is read by its hash\tnone left of the three\n")
    key.append("the alias rows\ttext as a blob thing (mtr :9809 (1))\tevery alias is a CREATE-VIEW row, the thing the object with the detail alias-<blob id>, the viewer the target; the text is the file blobs/<hex> of a blob thing born before the row (CREATE-INFO, object detail sha256:<hex>)\t%d alias rows over %d distinct texts (%d blob births); %d texts disambiguated by (n) because two things share a name\n" % (
        n_alias, len(r["blob_of"]), len(r["blob_of"]), sum(1 for t in r["atext"].values() if t.endswith(")"))))
    nonos = sorted(set(r["alias_viewers"]))
    key.append("the blob things of the copy\talias by carrier (mtr :9817 (3))\t%d blob things shown by the reader's events; each named by its first carrier row and parameter, the record's own names (case: blob:418f7acb9c70 -> %r)\t%d named by a carrier, %d LISTED with no carrier (%s)\n" % (
        len([t for t in r["atext"] if t.startswith("blob:")]) + len(r["unnamed"]), r["atext"].get("blob:418f7acb9c70"), len(r["ctext"]), len(r["unnamed"]), ", ".join(r["unnamed"][:6]) or "none"))
    key.append("the alias blobs born by this build\tno alias of their own (NOT AN ID SHOWN)\ta blob thing born for an alias text is a CREATE-INFO event; its own alias would need a new blob with a new text (alias names are unique per viewer, alias-names-two-things), whose birth needs an alias: no finite set of blobs closes (an injective map of things to blobs cannot cover its own images)\tLISTED. The views whose region holds a CREATE-INFO birth declare the loss (vhides object, the object field a declared loss): %s. FOR mtr: the other ways are a birth by an operation no non-OS view holds, or the reader leaving blob rows out of the events (both outside this fence)\n" % (", ".join(sorted(r["hides"])) or "none"))
    key.append("the declaration words\tdefinition rows (mtr :9753 (3), item 5)\tthe field kinds the copy holds, read from its CREATE-RELATIONSHIP rows with the target detail field-kind: %s; the value domain of each word is read from design/79 section 3 (a reference -> injective values, a number with a measure -> a line of numbers, a closed set -> classes)\t%d words have a definition row (%s); %d LISTED, no kind made: %s\n" % (
        ", ".join("%s x %d" % kv for kv in sorted(r["held_kinds"].items())), len(r["defs"]), ", ".join("%s:%s" % kv for kv in r["defs"].items()), len(r["listed_defs"]), "; ".join("%s (%s)" % kv for kv in r["listed_defs"])[:600]))
    key.append("tools/views/reader.py (loaded by this tool)\tin_region speed\tthe reader asks words.region for every row of every view; the four class views over 290-object classes cost minutes\tthis tool keeps each (classes, point) answer on the record in memory (memo_region_reading); the answer is the reader's, unchanged\n")
    zero = [v for v, c in res.items() if c["state"] == "EMPTY"]
    key.append("%d declared views\tmeasure\tthe view holds no row in the copy\tits loss cannot be measured by VE4's measure; the declaration is written and read back empty: %s\n" % (len(zero), ", ".join(zero)))
    un = [v for v, c in res.items() if c["state"] == "UNMEASURED"]
    key.append("%d declared views\tmeasure\tthe reader refuses the probe\t%s\n" % (len(un), "; ".join("%s (%s)" % (v, res[v].get("note", "")[:70]) for v in un)))
    return "".join(tsv), "".join(key)


def union_closure_all(r):
    return top_folds(r["folds"], r["plans"])


def views_declared_text(r, res, outputs, lines2, table2, check_lines, plant_lines):
    first = r["first"]
    out = ["# AWIG-VW1 re-cut 1: THE VIEWS DECLARED IN THE RECORD (read by eye: three exhibits, then every declared view, then the checks and the plants)",
           "added to the copy: %d lines (%d births, %d rows: %d declaration rows, %d alias rows); the copy's first added line %d; the end seal is line %d" % (
               r["added"], len(r["rs"].births), len(r["rs"].rows), sum(1 for rw, _ in r["rs"].rows if word_of(rw) in rd.VIEW_ACTS),
               sum(1 for rw, _ in r["rs"].rows if word_of(rw) == rd.ALIAS), first, oath_line(lines2, table2)),
           "folds: %d of 16 declared (%s), %d KEY; old views: %d of 42 declared, %d KEY; class views: %d of 12 declared, %d KEY" % (
               sum(1 for p in r["plans"].values() if p["status"] != "KEY"), "HELD %d, HELD+CAVEAT %d" % (sum(1 for p in r["plans"].values() if p["status"] == "HELD"), sum(1 for p in r["plans"].values() if p["status"] == "HELD+CAVEAT")),
               sum(1 for p in r["plans"].values() if p["status"] == "KEY"), sum(1 for p in r["vplans"].values() if p["status"] != "KEY"), sum(1 for p in r["vplans"].values() if p["status"] == "KEY"),
               sum(1 for p in r["cplans"].values() if p["status"] != "KEY"), sum(1 for p in r["cplans"].values() if p["status"] == "KEY")), ""]
    ex = [("OLD VIEW BOUND TO A FOLD", "view:3.1.1"), ("OLD VIEW NARROWED FROM ITS PARENT'S DECLARATION", "view:3.2.1"), ("FOLD", "relationships"), ("ACTOR CLASS VIEW", "view:class-human"), ("THE OS'S VIEW", "view:class-OS")]
    for label, name in ex:
        out.append("== EXHIBIT %s: %s" % (label, name))
        if name not in res:
            out.append("   (not declared)")
            continue
        c = res[name]
        out.append("   declaration rows (position act:extra -> target):")
        out += ["     " + t for t in declaration_text(lines2, table2, first, name)[:12]] + (["     ... (%d rows in all)" % len(declaration_text(lines2, table2, first, name))] if len(declaration_text(lines2, table2, first, name)) > 12 else [])
        out.append("   its line of FOLD-TO-DECLARATION.tsv: id %s, status %s" % (name, c["state"]))
        out.append("   viewer %s, kind %s, measure %d, shows %s; rows held %d" % (c["viewer"], c["kind"], c["measure"], c["shows"], c["rows"]))
        out.append("   declared losses: %s | measured losses: %s | %s" % (", ".join(c["declared"]) or "none", ", ".join(c["measured"]) or ("none" if c["state"] == "GREEN" else "not measured (%s)" % c["state"]), c["state"]))
        out.append("   the reader's output from the record (first 4 lines):")
        out += ["     | " + ln for ln in outputs.get(name, [])[:4]] or ["     | (no row held)"]
    out.append("")
    out.append("== EVERY DECLARED VIEW (name, viewer, kind, measure, shows, rows held, state, declared losses, measured losses)")
    for v, c in res.items():
        out.append("%s | %s | %s | %d | %s | %d | %s | %s | %s" % (v, c["viewer"], c["kind"], c["measure"], c["shows"], c["rows"], c["state"], ",".join(c["declared"]) or "none", ",".join(c["measured"]) or "-"))
    out.append("")
    ov = r["owner_viewer"]
    out.append("== ANSWERS BY COMMAND")
    out.append("(d) the decided rules that allow the owner's view acts: %s; cited by the added rows: view births and declaration rows %s, nesting links and alias rows %s, word births %s (the declaration and alias rows by analogy, see VIEW-KEY.tsv; whether the declaration words are operations is archi's creation reading)" % (
        "; ".join("%s -> %s" % (a, ", ".join(h) or "NONE") for a, h in r["rules"].items()), r["cites"].get("CREATE-VIEW"), r["cites"].get(NS_ACT), r["cites"].get("CREATE-INFO")))
    out.append("(e) is the viewer %s the owner actor? %s: born at line %s (%s, cite %s, %s the end seal at line %s); the owner actor %s is born at line %s (%s) and is the actor of the end seal; the viewer lies in actor-axis classes: %s; %d rows name it" % (
        ov["viewer"], "YES" if ov["same"] else "NO", ov["birth_line"], ov["birth_act"], ov["birth_cite"], "after" if ov["after_seal"] else "before", ov["seal_line"], ov["seal_actor"], ov["actor_birth_line"], ov["actor_birth_act"],
        ", ".join(ov["classes_of_viewer"]) or "none", ov["rows_naming_it"]))
    out.append("")
    out += check_lines
    out += plant_lines
    return "\n".join(out) + "\n"


def hash_set(paths):
    return dict((p, sha256_file(p)) for p in paths if os.path.exists(p))


def tools_watched():
    return [os.path.join(REPO, *p.split("/")) for p in ("tools/constitution/reader.py", "tools/constitution/stamp.py", "tools/constitution/words.py", "tools/constitution/region_query.py", "tools/constitution/region_store.py", "tools/refound/line_form.py",
                                                        "src/awigos/kernel/views.py", "src/awigos/kernel/authority.py", "planning/method/AWIG-RULES-AS-REGIONS-v0.1-2026-11-06.tsv", "design/79-THE-FOUNDATION-AS-FORMULAS.md")]


def full_run(indir, outdir, evdir):
    """The run, the read back and the checks A2 (i) to (iv) and the plants. -> (report lines, ok). Writes the evidence files when evdir is given."""
    inputs = [os.path.join(indir, "candidate-founding.lines"), os.path.join(indir, "candidate-names.tsv")]
    before = hash_set(inputs + tools_watched())
    r = run(indir, outdir)
    lines2, table2, rec2 = read_back(outdir)
    blobs = os.path.join(outdir, "blobs")
    res, outputs = {}, {}
    for v in rec2.view_order:
        res[v] = check_view(rec2, v)
        decl = rec2.declaration(v)
        outputs[v] = rd.show(rec2, decl) if res[v]["rows"] else []
    checks = check_all(indir, outdir, r, rec2, lines2, table2, res, outputs)
    p1 = plant_second_birth(table2)
    pv = next(v for v, c in res.items() if c["state"] == "GREEN" and "time-finer-than-measure" in c["declared"] and rec2.declaration(v).viewer != rec2.os_body)          # the first declared non-OS view that holds rows and is green
    removed, state, finds = plant_loses_removed(lines2, table2, r["first"], blobs, pv)
    shown_ids, n_alias = plant_id_shown(rec2, pv, "owner")
    refused = plant_class_shows_positions(lines2, table2, r["first"], blobs, "view:class-human")
    control = who_sees(rec2, pv, outputs[pv])
    w_refused, w_shows = plant_word_unchecked(lines2, table2, r["first"], blobs, pv)
    n_dropped, undefined = plant_definition_dropped(lines2, table2, r["first"], [w for w, _ in r["listed_defs"]])
    plants = [("PLANT 1", p1 == SECOND_BIRTH, "a second birth of view:rule-master on a copy: refused by name %s; control (a fresh name) born once" % p1),
              ("PLANT 2", state == "RED" and any("undeclared loss: time-finer-than-measure" in f for f in finds), "one 'loses time-finer-than-measure' row of %s removed (line %s) on a copy: %s, %s; control GREEN: %s" % (pv, removed, state, "; ".join(finds)[:160], res[pv]["state"])),
              ("PLANT 3", bool(shown_ids) and refused == rd.OS_ONLY and not control, "the alias of the thing owner replaced by its id (%d alias) in the reader's alias map: %s; a class view declared to show positions: refused by name %s; control: no finding (%d)" % (n_alias, "; ".join(shown_ids)[:120], refused, len(control))),
              ("PLANT 4", bool(w_refused) and w_refused == [rd.NOT_A_WORD] and w_shows is None, "the word of one declaration row of %s is no declaration word, on a copy: the reader lists the detail refused by name %s and the view reads no shows (%r)" % (pv, ",".join(w_refused), w_shows)),
              ("PLANT 5", n_dropped == 1 and undefined == ["vmeasure"], "the definition row of vmeasure dropped from a copy (%d row): the definitions check names the word without one: %s" % (n_dropped, ", ".join(undefined)))]
    after = hash_set(inputs + tools_watched())
    moved = sorted(p for p in before if before[p] != after.get(p))
    report = ["CHECKS A2 (read from the written copy)"] + ["%s %s: %s" % (lab, "GREEN" if ok else "RED", d) for lab, ok, d in checks] + ["A2(v) inputs and tools: %s" % ("none moved (%d files hashed at start and end)" % len(before) if not moved else "MOVED " + ", ".join(moved))]
    plant_lines = ["", "PLANTS (each made on a copy in memory; each must be red, the control green)"] + ["%s %s: %s" % (lab, "RED as designed" if ok else "NOT RED", d) for lab, ok, d in plants]
    ok = all(c[1] for c in checks) and all(p[1] for p in plants) and not moved
    if evdir:
        os.makedirs(evdir, exist_ok=True)
        t1, t2 = evidence_texts(r, res, lines2, table2)
        for name, text in (("FOLD-TO-DECLARATION.tsv", t1), ("VIEW-KEY.tsv", t2), ("VIEWS-DECLARED.txt", views_declared_text(r, res, outputs, lines2, table2, report, plant_lines))):
            with open(os.path.join(evdir, name), "w", encoding="utf-8", newline="") as fh:
                fh.write(text)
    return report + plant_lines, ok, r


def main(argv):
    import argparse
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--in", dest="indir", required=True)
    ap.add_argument("--out", dest="outdir", required=True)
    ap.add_argument("--evidence")
    ap.add_argument("--write-only", action="store_true", help="write the copy and stop (no read back, no checks)")
    a = ap.parse_args(argv)
    if a.write_only:
        r = run(a.indir, a.outdir)
        print("added %d lines (%d births, %d rows)" % (r["added"], len(r["rs"].births), len(r["rs"].rows)))
        return 0
    rep, ok, r = full_run(a.indir, a.outdir, a.evidence)
    print("\n".join(rep))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
