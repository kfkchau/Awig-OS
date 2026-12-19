# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: engine-tests · OS-architecture vocabulary (a script that reads a table of condition-and-write lines in the
# owner's own form and applies them over the rows of a founding pack; this unit adds to its line form: two additive lines on one list merge, a condition may be a conjunction
# with a negation, a value may be copied from another field of the input row, a path may run through the items of a list, a phrase inside prose may be replaced, and a new row
# may be inserted beside a matched one). HOST ONLY: scratch copies, no guest, no boot, no lock. NON-GOAL: no offensive capability. Full declaration: SCOPE-STATEMENT.md.
"""AWIG-REFOUND-T1B - THE TRANSLATOR LEARNS MERGE AND NOT AND COPY AND LIST ITEMS AND REPLACE AND INSERT: tools/refound/rule_table.py and tools/refound/translate.py.
(planning/exec/AWIG-REFOUND-T1B-THE-TRANSLATOR-LEARNS-MERGE-AND-NOT-AND-COPY-AND-LIST-ITEMS-AND-REPLACE-AND-INSERT-SO-THE-THREE-WORKED-SHAPES-OF-PAPER-ONE-ARE-TABLE-LINES.md,
plan sha256 45eb25d16195dcf49d3e5024c49828012a32bbe430f9778d4d72b0cde1655b7c. The binding read for tests/suite_classes.py is the tool's path: tools/refound/translate.py.)

HOST ONLY. EVERY CHECK RUNS OVER CRAFTED PACKS, NEVER A TRANSLATION OF THE REAL ROWS (the owner's review law). The one use of the real pack is the identity run (an empty
table, byte-equal output), the same one the T1 module makes. Every expected value is typed here by hand from the plan or from paper one's printed text (rule 16).

  T0  static: the tool sources hold no planning path, carry the header and no working word; each plant term occurs exactly once in the live source.
  T1  THE LINE FORM: AND, NOT, [] paths, @ copies, # values, REPLACE and INSERT parse; every refusal of the new grammar names its table line; there is no OR.
  T2  THE MERGE (A2 i): two ADD lines of different items on one list give the union in line-id order, a reversed table file gives equal bytes, two SETs still refuse.
  T3  AND (A2 ii): a conjunction holds only when every part holds.   T4  NOT (A2 ii): inverts one condition; a missing path under NOT holds.
  T5  COPY (A2 iii): reads the INPUT row, not the edited one; a list copies as a list; a missing source refuses naming the line.
  T6  LIST ITEMS (A2 iv): a condition holds on any item; DROP, SET, RENAME, REPLACE act on every dict item and leave the rest.
  T7  REPLACE (A2 v): every occurrence; a non-string refuses.
  T8  INSERT (A2 vi): after, before, @ values, line-id order, one `insert` trail record each, positions of later records shifted.
  T9  TYPED VALUES (A2 vii): #true #false #null #12 are JSON values, a bare 12 is a string.
  T10 THE THREE WORKED SHAPES OF PAPER ONE (A2 viii) as table lines over crafted rows, output equal to the new rows typed here from the paper's text.
  T11 IDENTITY (A2 ix): the real pack and an empty table give the pack byte for byte.
  T12 PLANTS (A2 x), each the live tool's source with ONE term changed (asserted to occur once), each run once on the real check before it was believed
      (planning/evidence/AWIG-REFOUND-T1B-*/A2-plants-first-run.txt): 1 the merge exemption removed, 2 AND read as OR, 3 NOT ignored, 4 COPY reading the edited row,
      5 INSERT placed before its anchor, 6 REPLACE replacing the first occurrence only, 7 (AWIG-DS1 part 1) one character of a filed wanted text changed.
  T13 THE LINE INDEX (AWIG-DS1 part 1): the lines kept on every row by the tool's index equal the lines kept by the reference loop of today (written in this module, not in the
      tool), in the table's order; the two forms of a wanted value (a word or text, a # value) against the kinds of value; the whole translate is byte-equal to the tool run by the reference loop.
"""
import copy
import hashlib
import importlib.util
import itertools
import json
import os
import re
import shutil
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
TOOL_DIR = os.path.join(REPO, "tools", "refound")
PACK = os.path.join(REPO, "src", "awigos", "founding", "founding-pack.json")
INVENTORY = os.path.join(REPO, "planning", "evidence", "AWIG-REFOUND-T1-THE-RULE-TABLE-TRANSLATOR-RUNS-HIS-LINES-OVER-THE-ROWS-AND-KEEPS-A-TRAIL", "INVENTORY-q4-paths.tsv")
INVENTORY_HEAD = "action\tpath\tpack_rows/of\tworld_rows/of\ttypes\tdistinct_vals_pack\tdistinct_vals_world\texample"

SCRATCH = []                 # every scratch folder this module makes; removed by explicit path in tearDownModule
_N = itertools.count(1)


def scratch_dir():
    d = tempfile.mkdtemp(prefix="awigos-t1b-test-")
    SCRATCH.append(d)
    return d


def tearDownModule():
    for d in SCRATCH:
        shutil.rmtree(d, ignore_errors=True)


def read(path):
    with open(path, "rb") as fh:
        return fh.read()


def write(path, data):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "wb") as fh:
        fh.write(data if isinstance(data, bytes) else data.encode("utf-8"))


def load_tool(folder):
    """Load translate.py (which loads its sibling rule_table.py) from FOLDER under a fresh module name."""
    spec = importlib.util.spec_from_file_location("t1b_translate_under_test_%d" % next(_N), os.path.join(folder, "translate.py"))
    mod = importlib.util.module_from_spec(spec)
    keep, sys.dont_write_bytecode = sys.dont_write_bytecode, True
    try:
        spec.loader.exec_module(mod)
    finally:
        sys.dont_write_bytecode = keep
    return mod


def parse(T, text):
    return T.rule_table.parse_table(text)


def my_hash(row):
    return hashlib.sha256(json.dumps(row, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")).hexdigest()


# --------------------------------------------------------------------------------------------------------------------------------- the crafted pack

def base():
    """Five crafted rows (nothing from the real pack)."""
    r1 = {"actor": "owner", "action": "CREATE-ACTOR", "object": "A1",
          "payload": {"role": "root", "tags": ["a"], "n": 3, "flag": True, "text": "cat sat on the cat mat",
                      "levels": [{"op": "read", "errno": "E1"}, {"op": "write"}, "plain", {"op": "read", "errno": "E2", "name": "x"}]},
          "rule_cited": "RULE-1"}
    r2 = {"actor": "PC_RUNTIME", "action": "CREATE-SPACE", "object": "S1", "payload": {"kind": "space", "note": "alpha beta", "levels": []}, "rule_cited": "RULE-2"}
    r3 = {"actor": "PC_RUNTIME", "action": "CREATE-RULE", "object": "RULE-1", "payload": {"text": "alpha", "enforced_by": "gate"}, "rule_cited": "RULE-2"}
    r4 = {"actor": "owner", "action": "CREATE-RULE", "object": "RULE-2", "payload": {"text": "beta"}, "rule_cited": "RULE-1"}
    r5 = {"actor": "owner", "action": "CREATE-INFO", "object": "I1", "payload": {"kind": "pack", "levels": ["l1", "l2"]}, "rule_cited": "RULE-1"}
    return {"founding_version": "0.0.0", "description": "d", "mother_space": "m",
            "steps": [{"step": "s1", "records": [r1, r2, r3]}, {"step": "s2", "records": [r4, r5]}]}


def rows(doc):
    return [r for s in doc["steps"] for r in s["records"]]


def run_t(T, table, doc=None):
    return T.translate(doc if doc is not None else base(), parse(T, table))


def objects_where(T, cond):
    """The objects of the rows whose payload.hit a one-line table SET when its condition (the text between IF and THEN) held."""
    doc, _ = run_t(T, "H1 IF %s THEN SET payload.hit WITH 1\n" % cond)
    return [r["object"] for r in rows(doc) if "hit" in r["payload"]]


def tool_json(doc):
    return (json.dumps(doc, indent=2, ensure_ascii=False) + "\n").encode("utf-8")


def my_paths(rows_):
    """An independent walker for the census grammar (a.b a key of a dict, a[] the items of a list)."""
    found = set()
    for r in rows_:
        def walk(v, p, a=r["action"]):
            if isinstance(v, dict):
                for k, x in v.items():
                    found.add((a, p + "." + k))
                    walk(x, p + "." + k)
            elif isinstance(v, list):
                for x in v:
                    found.add((a, p + "[]"))
                    walk(x, p + "[]")
        walk(r["payload"], "payload")
    return found


def write_inventory(path, pairs):
    lines = [INVENTORY_HEAD] + ["%s\t%s\t1/1\t-\tstr1\t1\t-\t\"x\"" % (a, p) for a, p in sorted(pairs)]
    write(path, "PACK rows x ; WORLD rows 0 ; distinct (action,path) lines %d\n" % len(pairs) + "\n".join(lines) + "\n")


def refuses(T, table, doc=None, kinds=None):
    """-> the refusal text, or None when the run went through."""
    kinds = kinds or (T.Refusal, T.TableError)
    try:
        run_t(T, table, doc)
    except kinds as e:
        return str(e)
    return None


# --------------------------------------------------------------------------------------------------------------------------------- the checks (each returns a list of failures; empty = holds)

def safe(T, f, label, table, doc=None):
    """Run a table; -> (doc, trail), or None after noting in F that the run was refused."""
    try:
        return run_t(T, table, doc)
    except (T.Refusal, T.TableError) as e:
        f.append("%s did not merge, the run was refused: %s" % (label, str(e).splitlines()[0] + " " + " ".join(str(e).splitlines()[1:2])))
        return None


def chk_merge(T):
    f = []
    r = safe(T, f, "two ADD lines of different items", "M1 IF action is CREATE-ACTOR THEN ADD payload.tags WITH x\nM2 IF object is A1 THEN ADD payload.tags WITH [y;a;z]\n")
    if r:
        got = rows(r[0])[0]["payload"]["tags"]
        if got != ["a", "x", "y", "z"]:
            f.append("two ADD lines did not merge to the union in line-id order: %r" % (got,))
    # the order is the line ids' (M2 before M10), not the file's
    r = safe(T, f, "M10 and M2", "M10 IF object is A1 THEN ADD payload.tags WITH q\nM2 IF object is A1 THEN ADD payload.tags WITH p\n")
    if r and rows(r[0])[0]["payload"]["tags"] != ["a", "p", "q"]:
        f.append("the merge followed the file order and not the line ids: %r" % (rows(r[0])[0]["payload"]["tags"],))
    # a reversed table file gives equal bytes
    table = "M1 IF object is A1 THEN ADD payload.tags WITH x\nM2 IF object is A1 THEN ADD payload.tags WITH [y;z]\nM3 IF object is A1 THEN ADD payload.tags WITH w\n"
    rev = "".join(reversed(table.splitlines(True)))
    a, b = safe(T, f, "a table of three ADD lines", table), safe(T, f, "the same table reversed", rev)
    if a and b and (T.dump_pack(a[0]) != T.dump_pack(b[0]) or T.trail_bytes(a[1]) != T.trail_bytes(b[1])):
        f.append("a reversed table file gave different bytes")
    # an ADD that creates the list, merged
    r = safe(T, f, "two ADD lines onto an absent list", "N1 IF object is S1 THEN ADD payload.fresh WITH u\nN2 IF object is S1 THEN ADD payload.fresh WITH v\n")
    if r and rows(r[0])[1]["payload"].get("fresh") != ["u", "v"]:
        f.append("two ADD lines onto an absent list did not make [u, v]: %r" % (rows(r[0])[1]["payload"].get("fresh"),))
    # everything else that writes one path two ways still refuses
    for why, t in (("two SET lines with different values", "C1 IF object is A1 THEN SET payload.role WITH a\nC2 IF object is A1 THEN SET payload.role WITH b\n"),
                   ("an ADD and a SET of one path", "C1 IF object is A1 THEN ADD payload.tags WITH a\nC2 IF object is A1 THEN SET payload.tags WITH b\n"),
                   ("an ADD and a DROP of one path", "C1 IF object is A1 THEN ADD payload.tags WITH a\nC2 IF object is A1 THEN DROP payload.tags\n"),
                   ("an ADD on a path and an ADD inside it", "C1 IF object is A1 THEN ADD payload.tags WITH a\nC2 IF object is A1 THEN ADD payload.tags.deeper WITH b\n")):
        msg = refuses(T, t, kinds=(T.Refusal,))
        if msg is None:
            f.append("NOT refused as a conflict: %s" % why)
        elif "C1" not in msg or "C2" not in msg:
            f.append("the refusal does not name both lines: %s" % why)
    return f


def chk_and(T):
    f = []
    cases = (
        ("action is CREATE-RULE AND actor is PC_RUNTIME", ["RULE-1"]),
        ("action is CREATE-RULE AND actor is owner", ["RULE-2"]),
        ("action is CREATE-RULE AND actor is nobody", []),
        ("actor is owner AND payload.kind is pack AND object is I1", ["I1"]),
        ("actor is owner AND payload.kind is pack AND object is A1", []),
        ("action is CREATE-ACTOR AND action is CREATE-SPACE", []),                 # an OR would give two rows
        ("actor is PC_RUNTIME and action IS CREATE-SPACE", ["S1"]),                # keywords in either case
    )
    for cond, want in cases:
        got = objects_where(T, cond)
        if got != want:
            f.append("AND: %r held on %r, wanted %r" % (cond, got, want))
    return f


def chk_not(T):
    f = []
    cases = (
        ("action is CREATE-RULE AND NOT actor is PC_RUNTIME", ["RULE-2"]),
        ("NOT action is CREATE-RULE", ["A1", "S1", "I1"]),                         # a NOT may open the line
        ("NOT actor is owner AND NOT action is CREATE-RULE", ["S1"]),
        ("NOT payload.nothing is x", ["A1", "S1", "RULE-1", "RULE-2", "I1"]),      # a missing path is false, so under NOT it holds
        ("action is CREATE-SPACE AND NOT payload.nothing is x", ["S1"]),
        ("NOT payload.tags has a", ["S1", "RULE-1", "RULE-2", "I1"]),
        ("not object in [A1;S1]", ["RULE-1", "RULE-2", "I1"]),
    )
    for cond, want in cases:
        got = objects_where(T, cond)
        if got != want:
            f.append("NOT: %r held on %r, wanted %r" % (cond, got, want))
    return f


def chk_copy(T):
    f = []
    doc, _ = run_t(T, "C1 IF object is A1 THEN SET actor WITH Z\nC2 IF object is A1 THEN SET payload.who WITH @actor\n")
    r = rows(doc)[0]
    if r["actor"] != "Z" or r["payload"].get("who") != "owner":
        f.append("a copy did not read the INPUT row: actor %r, who %r (wanted Z and owner)" % (r["actor"], r["payload"].get("who")))
    src = base()
    d2, _ = T.translate(src, parse(T, "C1 IF object is A1 THEN SET payload.tags2 WITH @payload.tags\nC2 IF object is A1 THEN SET payload.f2 WITH @payload.flag\n"
                                      "C3 IF object is A1 THEN SET payload.n2 WITH @payload.n\n"))
    p = rows(d2)[0]["payload"]
    if p.get("tags2") != ["a"] or p["tags2"] is rows(src)[0]["payload"]["tags"]:
        f.append("a list did not copy as an independent list: %r" % (p.get("tags2"),))
    if p.get("f2") is not True or p.get("n2") != 3 or isinstance(p.get("n2"), bool):
        f.append("a copied boolean or number lost its type: %r %r" % (p.get("f2"), p.get("n2")))
    if src != base():
        f.append("the input document was changed by a run")
    d3, _ = run_t(T, "C1 IF object is A1 THEN ADD payload.tags WITH @payload.levels\n")
    if rows(d3)[0]["payload"]["tags"][:2] != ["a", {"op": "read", "errno": "E1"}]:
        f.append("ADD WITH a copied list did not add its items: %r" % (rows(d3)[0]["payload"]["tags"][:2],))
    msg = refuses(T, "C9 IF object is A1 THEN SET payload.x WITH @payload.nothing\n", kinds=(T.TableError,))
    if msg is None:
        f.append("a copy with no source was NOT refused")
    elif "C9" not in msg or "payload.nothing" not in msg:
        f.append("the refusal of a missing source does not name the line and the path: %s" % msg[:200])
    if refuses(T, "C9 IF object is NOWHERE THEN SET payload.x WITH @payload.nothing\n") is not None:
        f.append("a copy on a line that matches no row was refused (only a matched row reads its source)")
    return f


def chk_items(T):
    f = []
    for cond, want in (("payload.levels[].op is write", ["A1"]),
                       ("payload.levels[].op is read", ["A1"]),
                       ("payload.levels[].op is nothing", []),
                       ("payload.levels[].errno is E2", ["A1"]),
                       ("payload.levels[] is l1", ["I1"]),                          # the items themselves
                       ("NOT payload.levels[].op is write", ["S1", "RULE-1", "RULE-2", "I1"]),
                       ("payload.levels[].op is write AND payload.levels[].errno is E1", ["A1"]),
                       ("payload.levels[].op has ea", ["A1"])):                     # a substring of an item's value
        got = objects_where(T, cond)
        if got != want:
            f.append("ITEMS condition: %r held on %r, wanted %r" % (cond, got, want))
    src = base()
    doc, trail = T.translate(src, parse(T, "L1 IF object is A1 THEN DROP payload.levels[].errno\n"))
    if rows(doc)[0]["payload"]["levels"] != [{"op": "read"}, {"op": "write"}, "plain", {"op": "read", "name": "x"}]:
        f.append("DROP through the items: %r" % (rows(doc)[0]["payload"]["levels"],))
    if rows(doc)[1:] != rows(base())[1:]:
        f.append("DROP through the items changed a row it should leave")
    d2, _ = run_t(T, "L1 IF object is A1 THEN SET payload.levels[].seen WITH #true\nL2 IF object is I1 THEN SET payload.levels[].seen WITH #true\nL3 IF object is S1 THEN SET payload.levels[].seen WITH #true\n")
    if rows(d2)[0]["payload"]["levels"] != [{"op": "read", "errno": "E1", "seen": True}, {"op": "write", "seen": True}, "plain", {"op": "read", "errno": "E2", "name": "x", "seen": True}]:
        f.append("SET through the items: %r" % (rows(d2)[0]["payload"]["levels"],))
    if rows(d2)[4]["payload"]["levels"] != ["l1", "l2"] or rows(d2)[1]["payload"]["levels"] != []:
        f.append("SET through the items touched items that are not dicts")
    d3, _ = run_t(T, "L1 IF object is A1 THEN RENAME payload.levels[].op WITH verb\n")
    if rows(d3)[0]["payload"]["levels"][0] != {"verb": "read", "errno": "E1"}:
        f.append("RENAME through the items did not keep the place: %r" % (rows(d3)[0]["payload"]["levels"][0],))
    d4, _ = run_t(T, "L1 IF object is A1 THEN REPLACE payload.levels[].op WITH [re;RE]\n")
    if [x.get("op") for x in rows(d4)[0]["payload"]["levels"] if isinstance(x, dict)] != ["REad", "write", "REad"]:
        f.append("REPLACE through the items: %r" % (rows(d4)[0]["payload"]["levels"],))
    d5, _ = run_t(T, "L1 IF actor is owner THEN DROP payload.nothing[].x\nL2 IF actor is PC_RUNTIME THEN SET payload.nothing[].x WITH 1\n")
    if rows(d5) != rows(base()):
        f.append("a path through a list that is not there made or changed something")
    if refuses(T, "L1 IF object is A1 THEN RENAME payload.levels[].op WITH errno\n", kinds=(T.TableError,)) is None:
        f.append("a RENAME through the items onto a key already in an item was NOT refused")
    return f


def chk_replace(T):
    f = []
    doc, trail = run_t(T, "P1 IF object is A1 THEN REPLACE payload.text WITH [cat;dog]\n")
    if rows(doc)[0]["payload"]["text"] != "dog sat on the dog mat":
        f.append("REPLACE did not replace every occurrence: %r" % (rows(doc)[0]["payload"]["text"],))
    if trail[0]["trail_records"] != 1:
        f.append("REPLACE did not leave one trail record")
    d2, _ = run_t(T, 'P1 IF object is A1 THEN REPLACE payload.text WITH ["the cat";"a dog"]\nP2 IF object is S1 THEN REPLACE payload.note WITH [beta;""]\n')
    if rows(d2)[0]["payload"]["text"] != "cat sat on a dog mat" or rows(d2)[1]["payload"]["note"] != "alpha ":
        f.append("REPLACE with quoted phrases or an empty new text: %r / %r" % (rows(d2)[0]["payload"]["text"], rows(d2)[1]["payload"]["note"]))
    d3, tr3 = run_t(T, "P1 IF object is A1 THEN REPLACE payload.nothing WITH [a;b]\nP2 IF object is A1 THEN REPLACE payload.text WITH [zzz;y]\n")
    if rows(d3)[0] != base()["steps"][0]["records"][0] or tr3[0]["trail_records"] != 0:
        f.append("REPLACE of an absent path or an absent phrase changed something")
    for why, t in (("an integer", "P1 IF object is A1 THEN REPLACE payload.n WITH [3;4]\n"),
                   ("a list", "P1 IF object is A1 THEN REPLACE payload.tags WITH [a;b]\n"),
                   ("a boolean", "P1 IF object is A1 THEN REPLACE payload.flag WITH [true;false]\n")):
        if refuses(T, t, kinds=(T.TableError,)) is None:
            f.append("REPLACE of %s was NOT refused" % why)
    return f


def chk_insert(T):
    f = []
    src = base()
    doc, trail = T.translate(src, parse(T, 'I1 IF object is A1 THEN INSERT AFTER row WITH {"actor":"@actor","action":"RELATE","object":"@payload.role","target":"@object","payload":{"k":"@payload.tags"},"rule_cited":"RULE-9"}\n'))
    r = rows(doc)
    if [x["object"] for x in r] != ["A1", "root", "S1", "RULE-1", "RULE-2", "I1"]:
        f.append("INSERT AFTER did not put the new row right after its anchor: %r" % ([x["object"] for x in r],))
        return f
    if r[1] != {"actor": "owner", "action": "RELATE", "object": "root", "target": "A1", "payload": {"k": ["a"]}, "rule_cited": "RULE-9"}:
        f.append("the inserted row is not the object with its @ values copied: %r" % (r[1],))
    if r[1]["payload"]["k"] is rows(src)[0]["payload"]["tags"]:
        f.append("an @ list was not copied independently")
    ins = [x for x in trail if x["kind"] == "insert"]
    if len(ins) != 1:
        f.append("the trail holds %d insert records, wanted 1" % len(ins))
    else:
        rec = ins[0]
        if (rec["line"], rec["old_row"], rec["new_row"], rec["anchor_new_row"]) != ("I1", 1, 2, 1):
            f.append("the insert record's positions: %r" % ((rec["line"], rec["old_row"], rec["new_row"], rec["anchor_new_row"]),))
        if rec["old_hash"] != my_hash(rows(src)[0]) or rec["new_hash"] != my_hash(r[1]):
            f.append("the insert record's hashes are not the anchor's old hash and the new row's hash")
    if trail[0]["rows_in"] != 5 or trail[0]["rows_out"] != 6 or trail[0]["rows_inserted"] != 1:
        f.append("the summary counts of an insert: %r" % ({k: trail[0].get(k) for k in ("rows_in", "rows_out", "rows_inserted")},))
    # BEFORE puts it first
    d2, _ = run_t(T, 'I1 IF object is A1 THEN INSERT BEFORE row WITH {"actor":"g","action":"G","object":"G1","payload":{}}\n')
    if [x["object"] for x in rows(d2)][:2] != ["G1", "A1"]:
        f.append("INSERT BEFORE did not put the new row first: %r" % ([x["object"] for x in rows(d2)][:2],))
    # two lines on one row land in line-id order; before rows, the anchor, after rows
    d3, _ = run_t(T, 'I10 IF object is S1 THEN INSERT AFTER row WITH {"action":"G","object":"X10"}\nI2 IF object is S1 THEN INSERT AFTER row WITH {"action":"G","object":"X2"}\n'
                     'I3 IF object is S1 THEN INSERT BEFORE row WITH {"action":"G","object":"X3"}\n')
    if [x["object"] for x in rows(d3)] != ["A1", "X3", "S1", "X2", "X10", "RULE-1", "RULE-2", "I1"]:
        f.append("inserts on one row are not in line-id order around the anchor: %r" % ([x["object"] for x in rows(d3)],))
    # a row after an insert is numbered after it, in the change records
    d4, t4 = run_t(T, 'I1 IF object is A1 THEN INSERT AFTER row WITH {"action":"G","object":"X1"}\nI2 IF object is S1 THEN SET payload.kind WITH area\n')
    ch = [x for x in t4 if x["kind"] == "change"]
    if len(ch) != 1 or (ch[0]["old_row"], ch[0]["new_row"]) != (2, 3):
        f.append("a change record after an insert is not renumbered: %r" % ([(x["old_row"], x["new_row"]) for x in ch],))
    elif ch[0]["new_hash"] != my_hash(rows(d4)[2]):
        f.append("the renumbered change record does not point at its row")
    # an @ value is the INPUT row's, not the edited one
    d5, _ = run_t(T, 'I1 IF object is A1 THEN SET payload.role WITH changed\nI2 IF object is A1 THEN INSERT AFTER row WITH {"action":"G","object":"@payload.role"}\n')
    if rows(d5)[1]["object"] != "root":
        f.append("an INSERT @ value read the edited row: %r" % (rows(d5)[1]["object"],))
    # inserted rows are matched by no line
    d6, t6 = run_t(T, 'I1 IF object is A1 THEN INSERT AFTER row WITH {"action":"NEWACT","object":"N1","payload":{"a":"b"}}\nI2 IF action is NEWACT THEN DROP payload.a\n')
    if rows(d6)[1] != {"action": "NEWACT", "object": "N1", "payload": {"a": "b"}} or t6[0]["dead_lines"] != ["I2"]:
        f.append("a line was matched against an inserted row")
    msg = refuses(T, 'I7 IF object is A1 THEN INSERT AFTER row WITH {"action":"G","object":"@payload.nothing"}\n', kinds=(T.TableError,))
    if msg is None or "I7" not in msg or "payload.nothing" not in msg:
        f.append("a missing @ source of an INSERT is not refused naming the line and the path: %r" % (msg,))
    if refuses(T, 'I1 IF object is A1 THEN INSERT AFTER row WITH {"action":"G"}\nI2 IF object is A1 THEN CUT row\n', kinds=(T.Refusal,)) is None:
        f.append("an INSERT beside a CUT of the same row was NOT refused")
    return f


def chk_typed(T):
    f = []
    doc, _ = run_t(T, "V1 IF object is S1 THEN SET payload.t WITH #true\nV2 IF object is S1 THEN SET payload.u WITH #false\nV3 IF object is S1 THEN SET payload.v WITH #null\n"
                      "V4 IF object is S1 THEN SET payload.w WITH #12\nV5 IF object is S1 THEN SET payload.x WITH 12\nV6 IF object is S1 THEN SET payload.y WITH #-3\n"
                      'V7 IF object is S1 THEN SET payload.z WITH "#true"\nV8 IF object is S1 THEN ADD payload.l WITH [a;b]\nV9 IF object is S1 THEN ADD payload.l WITH #7\n')
    p = rows(doc)[1]["payload"]
    if p.get("t") is not True or p.get("u") is not False or "v" not in p or p["v"] is not None:
        f.append("#true #false #null did not write the JSON values: %r" % ({k: p.get(k) for k in "tuv"},))
    if p.get("w") != 12 or isinstance(p.get("w"), bool) or p.get("y") != -3:
        f.append("#12 or #-3 is not an integer: %r %r" % (p.get("w"), p.get("y")))
    if p.get("x") != "12":
        f.append("a bare 12 is not the string: %r" % (p.get("x"),))
    if p.get("z") != "#true":
        f.append("a quoted #true is not text: %r" % (p.get("z"),))
    if p.get("l") != ["a", "b", 7]:
        f.append("ADD WITH #7 : %r" % (p.get("l"),))
    for cond, want in (("payload.flag is #true", ["A1"]), ("payload.flag is true", ["A1"]), ("payload.n is #3", ["A1"]), ("payload.n is #1", []),
                       ("payload.flag is #1", []), ("payload.tags has a", ["A1"])):
        got = objects_where(T, cond)
        if got != want:
            f.append("typed condition %r held on %r, wanted %r" % (cond, got, want))
    return f


def chk_insert_order_only(T):
    """The narrow check of PLANT 5: an AFTER row sits after its anchor."""
    doc, _ = run_t(T, 'I1 IF object is A1 THEN INSERT AFTER row WITH {"action":"G","object":"X1"}\n')
    return [] if [x["object"] for x in rows(doc)][:2] == ["A1", "X1"] else ["INSERT AFTER put the new row before its anchor: %r" % ([x["object"] for x in rows(doc)][:2],)]


def chk_replace_every(T):
    doc, _ = run_t(T, "P1 IF object is A1 THEN REPLACE payload.text WITH [cat;dog]\n")
    return [] if rows(doc)[0]["payload"]["text"] == "dog sat on the dog mat" else ["REPLACE did not replace every occurrence: %r" % (rows(doc)[0]["payload"]["text"],)]


# --------------------------------------------------------------------------------------------------------------------------------- the three worked shapes (paper one, section 1)

def shapes_old():
    """Three crafted rows in the shapes paper one prints, plus one decoy row. NOT the pack's rows: the values are the paper's text."""
    actor = {"actor": "PC_RUNTIME", "action": "CREATE-ACTOR", "object": "SYSTEM", "payload": {"actor_id": "SYSTEM", "role": "governed-execution", "actor_class": "system"}, "rule_cited": "BOOT-INT"}
    tunnel = {"actor": "PC_RUNTIME", "action": "CREATE-TUNNEL", "object": "owner-tunnel",
              "payload": {"name": "owner-tunnel", "sender": "owner", "target": "SYSTEM", "permitted": "instruction information"}, "rule_cited": "BOOT-INT"}
    rule = {"actor": "PC_RUNTIME", "action": "CREATE-RULE", "object": "ROOT-NEG-1",
            "payload": {"rule_id": "ROOT-NEG-1", "root": True, "polarity": "-", "text": "no valid authorising rule chain -> no state-changing activity",
                        "when": [], "then": [{"refuse": "ROOT-NEG-1"}], "enforcement": "live", "enforced_by": "require_prior + ceiling checks", "scope": "space:root"},
            "rule_cited": "BOOT-INT"}
    decoy = {"actor": "owner", "action": "CREATE-SPACE", "object": "S9", "payload": {"kind": "space"}, "rule_cited": "BOOT-INT"}
    return {"founding_version": "0.0.0", "description": "d", "mother_space": "m",
            "steps": [{"step": "s1", "records": [actor, tunnel]}, {"step": "s2", "records": [rule, decoy]}]}


SHAPE_TABLE = "\n".join((
    "# shape 1, an actor row: the payload actor_id repeats the object slot, so it leaves",
    "A1 IF action is CREATE-ACTOR THEN DROP payload.actor_id",
    "# shape 2, a tunnel row: the target moves to the fourth slot, the sender becomes a relation row, the name leaves",
    "T1 IF action is CREATE-TUNNEL THEN SET target WITH @payload.target",
    'T2 IF action is CREATE-TUNNEL THEN INSERT AFTER row WITH {"actor":"@actor","action":"RELATE","object":"@payload.sender","target":"@object","payload":{},"rule_cited":"@rule_cited"}',
    "T3 IF action is CREATE-TUNNEL THEN DROP payload.name",
    "T4 IF action is CREATE-TUNNEL THEN DROP payload.sender",
    "T5 IF action is CREATE-TUNNEL THEN DROP payload.target",
    "# shape 3, a rule row: six payload fields leave and scope stays (19 of the 95 rules lack it), four of the six reappear as pattern rows",
    'R1 IF action is CREATE-RULE THEN INSERT AFTER row WITH {"actor":"@actor","action":"PATTERN-WHEN","object":"@object","payload":{"root":"@payload.root","polarity":"@payload.polarity","when":"@payload.when"},"rule_cited":"@rule_cited"}',
    'R2 IF action is CREATE-RULE THEN INSERT AFTER row WITH {"actor":"@actor","action":"PATTERN-THEN","object":"@object","payload":{"then":"@payload.then"},"rule_cited":"@rule_cited"}',
    "R3 IF action is CREATE-RULE THEN DROP payload.rule_id",
    "R5 IF action is CREATE-RULE THEN DROP payload.root",
    "R6 IF action is CREATE-RULE THEN DROP payload.polarity",
    "R7 IF action is CREATE-RULE THEN DROP payload.when",
    "R8 IF action is CREATE-RULE THEN DROP payload.then",
    "R9 IF action is CREATE-RULE THEN DROP payload.enforcement",
)) + "\n"


def shapes_expected():
    """The new rows, typed by hand from paper one's printed text. The paper fixes: the actor row loses actor_id; the tunnel row keeps permitted only and gains the
    fourth slot SYSTEM, plus one relation row (object owner, target owner-tunnel); the rule row keeps text and enforced_by, plus pattern rows carrying root, polarity,
    when and then. The paper does not fix the relation row's action or the pattern rows' action names and split: those two are this module's crafted placeholders."""
    actor = {"actor": "PC_RUNTIME", "action": "CREATE-ACTOR", "object": "SYSTEM", "payload": {"role": "governed-execution", "actor_class": "system"}, "rule_cited": "BOOT-INT"}
    tunnel = {"actor": "PC_RUNTIME", "action": "CREATE-TUNNEL", "object": "owner-tunnel", "payload": {"permitted": "instruction information"}, "rule_cited": "BOOT-INT", "target": "SYSTEM"}
    relation = {"actor": "PC_RUNTIME", "action": "RELATE", "object": "owner", "target": "owner-tunnel", "payload": {}, "rule_cited": "BOOT-INT"}
    rule = {"actor": "PC_RUNTIME", "action": "CREATE-RULE", "object": "ROOT-NEG-1",
            "payload": {"text": "no valid authorising rule chain -> no state-changing activity", "enforced_by": "require_prior + ceiling checks", "scope": "space:root"}, "rule_cited": "BOOT-INT"}
    when = {"actor": "PC_RUNTIME", "action": "PATTERN-WHEN", "object": "ROOT-NEG-1", "payload": {"root": True, "polarity": "-", "when": []}, "rule_cited": "BOOT-INT"}
    then = {"actor": "PC_RUNTIME", "action": "PATTERN-THEN", "object": "ROOT-NEG-1", "payload": {"then": [{"refuse": "ROOT-NEG-1"}]}, "rule_cited": "BOOT-INT"}
    decoy = {"actor": "owner", "action": "CREATE-SPACE", "object": "S9", "payload": {"kind": "space"}, "rule_cited": "BOOT-INT"}
    return {"founding_version": "0.0.0", "description": "d", "mother_space": "m",
            "steps": [{"step": "s1", "records": [actor, tunnel, relation]}, {"step": "s2", "records": [rule, when, then, decoy]}]}


def chk_identity(T, scratch):
    f = []
    table = os.path.join(scratch, "empty-%d.txt" % next(_N))
    write(table, "# an empty table\n\n")
    out = os.path.join(scratch, "id-%d" % next(_N))
    try:
        _text, s = T.run(PACK, table, INVENTORY, out)
    except Exception as e:           # noqa: BLE001 - any failure to run is a failure of the check
        return ["the identity run did not complete: %r" % e]
    if read(os.path.join(out, "pack-out.json")) != read(PACK):
        f.append("the output pack is not the input pack byte for byte")
    trail = read(os.path.join(out, "trail.jsonl")).decode("utf-8").split("\n")
    if len(trail) != 2 or trail[1] != "":
        f.append("the trail is not exactly the one summary line: %d lines" % (len(trail) - 1))
    for k, want in (("rows_in", 276), ("rows_out", 276), ("rows_carried_unmatched", 276), ("rows_changed", 0), ("rows_inserted", 0), ("trail_records", 0), ("lines", 0)):
        if s.get(k) != want:
            f.append("summary %s is %r, wanted %r" % (k, s.get(k), want))
    return f


# --------------------------------------------------------------------------------------------------------------------------------- the tests

class TestT0Static(unittest.TestCase):
    def test_sources_carry_the_header_open_no_planning_path_and_name_no_old_word(self):
        for name in ("rule_table.py", "translate.py"):
            src = read(os.path.join(TOOL_DIR, name)).decode("utf-8")
            self.assertTrue(src.split("\n")[1].startswith("# Awig OS provenance · FRAME: systems-architecture"), name)
            self.assertNotIn("planning" + "/", src, name)
            self.assertIsNone(re.search("gov" + "[-_]?" + "os", src, re.I), name)
        mine = read(os.path.abspath(__file__)).decode("utf-8")
        self.assertIsNone(re.search("gov" + "[-_]?" + "os", mine, re.I))

    def test_the_plant_terms_each_occur_once(self):
        srcs = {"translate.py": read(os.path.join(TOOL_DIR, "translate.py")).decode("utf-8"), "rule_table.py": read(os.path.join(TOOL_DIR, "rule_table.py")).decode("utf-8")}
        for n, (term, _new) in PLANT_TERMS.items():
            self.assertEqual(srcs[PLANT_FILE[n]].count(term), 1, (n, term))


class TestT1TheNewLineForm(unittest.TestCase):
    T = load_tool(TOOL_DIR)

    def test_and_and_not_parse_into_conditions(self):
        ln = parse(self.T, 'R1 IF action is CREATE-RULE and NOT payload.scope is "space:root" AND payload.levels[].op has x THEN DROP payload.rule_id')[0]
        self.assertEqual(len(ln.conds), 3)
        self.assertEqual([c[0] for c in ln.conds], [False, True, False])
        self.assertEqual(ln.conds[2][1], ("payload", "levels", self.T.rule_table.ITEMS, "op"))
        self.assertEqual((ln.cond_path, ln.op, ln.cond_value), (("action",), "is", "CREATE-RULE"))        # the first condition, as in T1

    def test_paths_copies_and_typed_values_parse(self):
        rt = self.T.rule_table
        ln = parse(self.T, "R1 IF actor is a THEN SET target WITH @payload.target")[0]
        self.assertEqual(ln.with_value, rt.Copy(("payload", "target")))
        self.assertEqual(parse(self.T, "R1 IF actor is a THEN SET payload.x WITH #true")[0].with_value, rt.Typed(True))
        self.assertEqual(rt.path_text(parse(self.T, 'R1 IF actor is a THEN DROP payload.levels[]."human user"')[0].path), 'payload.levels[]."human user"')
        self.assertNotEqual(rt.Typed(True), rt.Typed(1))

    def test_insert_and_replace_parse(self):
        ln = parse(self.T, 'R1 IF actor is a THEN INSERT before row WITH {"action":"G","object":"@object"}')[0]
        self.assertEqual((ln.verb, ln.place, ln.path), ("INSERT", "BEFORE", ()))
        self.assertEqual(ln.with_value, {"action": "G", "object": self.T.rule_table.Copy(("object",))})
        ln2 = parse(self.T, "R1 IF actor is a THEN REPLACE payload.text WITH [old;new]")[0]
        self.assertEqual((ln2.verb, ln2.with_value), ("REPLACE", ("old", "new")))

    def test_every_refusal_of_the_new_grammar_names_its_line(self):
        bad = {
            "an OR": "R1 IF actor is a OR actor is b THEN DROP payload.x",
            "an AND with nothing after it": "R1 IF actor is a AND THEN DROP payload.x",
            "a NOT with nothing after it": "R1 IF NOT THEN DROP payload.x",
            "a condition with no THEN after an AND part": "R1 IF actor is a AND actor is b DROP payload.x",
            "a bracket that is not []": "R1 IF payload.levels[0] is a THEN DROP payload.x",
            "a write path ending in []": "R1 IF actor is a THEN DROP payload.levels[]",
            "ADD through the items": "R1 IF actor is a THEN ADD payload.levels[].x WITH y",
            "MOVE through the items": "R1 IF actor is a THEN MOVE payload.levels[].x WITH payload.y",
            "MOVE to a path with items": "R1 IF actor is a THEN MOVE payload.x WITH payload.levels[].y",
            "an item path as a copy source": "R1 IF actor is a THEN SET payload.x WITH @payload.levels[].op",
            "a copy in a condition": "R1 IF actor is @actor THEN DROP payload.x",
            "a copy with a bad field": "R1 IF actor is a THEN SET payload.x WITH @nope.y",
            "an empty copy": "R1 IF actor is a THEN SET payload.x WITH @",
            "a bare # word that is not typed": "R1 IF actor is a THEN SET payload.x WITH #maybe",
            "a typed value after startswith": "R1 IF actor startswith #1 THEN DROP payload.x",
            "a typed value in a list": "R1 IF actor is a THEN ADD payload.x WITH [#1;b]",
            "a copy in a list": "R1 IF actor is a THEN ADD payload.x WITH [@actor;b]",
            "a copy for RENAME": "R1 IF actor is a THEN RENAME payload.x WITH @actor",
            "REPLACE with one item": "R1 IF actor is a THEN REPLACE payload.x WITH [old]",
            "REPLACE with three items": "R1 IF actor is a THEN REPLACE payload.x WITH [a;b;c]",
            "REPLACE with a bare word": "R1 IF actor is a THEN REPLACE payload.x WITH old",
            "REPLACE with an empty old": 'R1 IF actor is a THEN REPLACE payload.x WITH ["";b]',
            "REPLACE without WITH": "R1 IF actor is a THEN REPLACE payload.x",
            "INSERT with no place": 'R1 IF actor is a THEN INSERT row WITH {"action":"G"}',
            "INSERT with a wrong place": 'R1 IF actor is a THEN INSERT NEAR row WITH {"action":"G"}',
            "INSERT without the word row": 'R1 IF actor is a THEN INSERT AFTER payload WITH {"action":"G"}',
            "INSERT without WITH": "R1 IF actor is a THEN INSERT AFTER row",
            "INSERT with an empty rest": "R1 IF actor is a THEN INSERT AFTER row WITH",
            "INSERT with text that is not JSON": "R1 IF actor is a THEN INSERT AFTER row WITH {action: G}",
            "INSERT with a JSON list": "R1 IF actor is a THEN INSERT AFTER row WITH [1,2]",
            "INSERT with a key that is not a row field": 'R1 IF actor is a THEN INSERT AFTER row WITH {"action":"G","extra":1}',
            "INSERT with a bad @ path": 'R1 IF actor is a THEN INSERT AFTER row WITH {"action":"@nope.y"}',
            "INSERT with an @ path through items": 'R1 IF actor is a THEN INSERT AFTER row WITH {"payload":{"x":"@payload.levels[].op"}}',
            "INSERT with text after the @ path": 'R1 IF actor is a THEN INSERT AFTER row WITH {"action":"@actor and more"}',
        }
        for why, line in bad.items():
            with self.assertRaises(self.T.TableError, msg=why) as cm:
                parse(self.T, "# lead\n" + line + "\n")
            self.assertIn("table line 2", str(cm.exception), why)

    def test_a_quoted_value_is_always_text(self):
        ln = parse(self.T, 'R1 IF actor is "@actor" THEN SET payload.x WITH "#true"')[0]
        self.assertEqual((ln.cond_value, ln.with_value), ("@actor", "#true"))

    def test_the_old_forms_still_read_the_same(self):
        ln = parse(self.T, "R001 IF actor is PC_RUNTIME THEN ADD target WITH [x;y]")[0]
        self.assertEqual((ln.id, ln.cond_path, ln.op, ln.cond_value, ln.verb, ln.path, ln.with_value, ln.place),
                         ("R001", ("actor",), "is", "PC_RUNTIME", "ADD", ("target",), ("x", "y"), None))
        self.assertEqual(ln.conds, ((False, ("actor",), "is", "PC_RUNTIME"),))


class TestT2TheMerge(unittest.TestCase):
    T = load_tool(TOOL_DIR)

    def test_the_merge_cases(self):
        self.assertEqual(chk_merge(self.T), [])

    def test_the_merge_leaves_one_trail_record_per_line_that_changed_the_row(self):
        doc, trail = run_t(self.T, "M1 IF object is A1 THEN ADD payload.tags WITH x\nM2 IF object is A1 THEN ADD payload.tags WITH [x;y]\nM3 IF object is A1 THEN ADD payload.tags WITH a\n")
        self.assertEqual(rows(doc)[0]["payload"]["tags"], ["a", "x", "y"])
        self.assertEqual([(r["line"], r["kind"]) for r in trail[1:]], [("M1", "change"), ("M2", "change")])     # M3 added nothing new
        self.assertEqual(trail[0]["inert_lines"], ["M3"])


class TestT3And(unittest.TestCase):
    T = load_tool(TOOL_DIR)

    def test_a_conjunction_holds_only_when_every_part_holds(self):
        self.assertEqual(chk_and(self.T), [])


class TestT4Not(unittest.TestCase):
    T = load_tool(TOOL_DIR)

    def test_not_inverts_one_condition_and_a_missing_path_under_not_holds(self):
        self.assertEqual(chk_not(self.T), [])


class TestT5Copy(unittest.TestCase):
    T = load_tool(TOOL_DIR)

    def test_copy_reads_the_input_row(self):
        self.assertEqual(chk_copy(self.T), [])


class TestT6ListItems(unittest.TestCase):
    T = load_tool(TOOL_DIR)

    def test_conditions_and_verbs_through_the_items(self):
        self.assertEqual(chk_items(self.T), [])


class TestT7Replace(unittest.TestCase):
    T = load_tool(TOOL_DIR)

    def test_replace_cases(self):
        self.assertEqual(chk_replace(self.T), [])

    def test_replace_is_not_recursive(self):
        d = base()
        rows(d)[0]["payload"]["text"] = "aaa"
        doc, _ = run_t(self.T, "P1 IF object is A1 THEN REPLACE payload.text WITH [aa;b]\n", d)
        self.assertEqual(rows(doc)[0]["payload"]["text"], "ba")


class TestT8Insert(unittest.TestCase):
    T = load_tool(TOOL_DIR)

    def test_insert_cases(self):
        self.assertEqual(chk_insert(self.T), [])

    def test_the_command_run_over_a_crafted_pack_carries_an_insert_through_the_trail_file(self):
        scratch = scratch_dir()
        doc = base()
        pack, inv, tab = os.path.join(scratch, "p.json"), os.path.join(scratch, "i.tsv"), os.path.join(scratch, "t.txt")
        write(pack, tool_json(doc))
        write_inventory(inv, my_paths(rows(doc)))
        write(tab, 'I1 IF object is S1 THEN INSERT AFTER row WITH {"actor":"@actor","action":"G","object":"@object","target":"x","payload":{}}\n')
        text, s = self.T.run(pack, tab, inv, os.path.join(scratch, "o"))
        self.assertIn("inserted 1", text)
        self.assertEqual((s["rows_in"], s["rows_out"], s["rows_inserted"], s["rows_changed"], s["rows_matched_no_change"], s["trail_records"]), (5, 6, 1, 0, 0, 1))
        recs = [json.loads(x) for x in read(os.path.join(scratch, "o", "trail.jsonl")).decode("utf-8").split("\n") if x]
        self.assertEqual((recs[1]["kind"], recs[1]["old_row"], recs[1]["new_row"]), ("insert", 2, 3))
        out = json.loads(read(os.path.join(scratch, "o", "pack-out.json")).decode("utf-8"))
        self.assertEqual(rows(out)[2], {"actor": "PC_RUNTIME", "action": "G", "object": "S1", "target": "x", "payload": {}})
        self.assertNotIn(recs[1]["new_hash"], read(os.path.join(scratch, "o", "pack-out.json")).decode("utf-8"))


class TestT9Typed(unittest.TestCase):
    T = load_tool(TOOL_DIR)

    def test_typed_values(self):
        self.assertEqual(chk_typed(self.T), [])


class TestT10TheThreeWorkedShapes(unittest.TestCase):
    T = load_tool(TOOL_DIR)

    def test_each_shape_is_table_lines_and_the_output_is_the_typed_new_rows(self):
        old = shapes_old()
        doc, trail = self.T.translate(old, parse(self.T, SHAPE_TABLE))
        want = shapes_expected()
        self.assertEqual(doc, want)
        self.assertEqual(self.T.dump_pack(doc), tool_json(want))
        self.assertEqual(shapes_old(), old)                                      # the input was not changed

    def test_a_copied_boolean_stays_a_json_boolean_and_key_order_is_pinned(self):
        doc, _ = self.T.translate(shapes_old(), parse(self.T, SHAPE_TABLE))
        r = rows(doc)
        self.assertIs(r[4]["payload"]["root"], True)
        self.assertEqual(list(r[1].keys()), ["actor", "action", "object", "payload", "rule_cited", "target"])        # a new key goes last, as in T1
        self.assertEqual(list(r[2].keys()), ["actor", "action", "object", "target", "payload", "rule_cited"])        # an inserted row keeps the object's own order

    def test_the_trail_of_the_shapes(self):
        old = shapes_old()
        doc, trail = self.T.translate(old, parse(self.T, SHAPE_TABLE))
        s = trail[0]
        # counted by hand: actor 1 drop ; tunnel 1 set + 3 drops (4 change) + 1 insert ; rule 6 drops (6 change; scope stays) + 2 inserts ; decoy carried
        self.assertEqual((s["rows_in"], s["rows_out"], s["rows_inserted"], s["rows_changed"], s["rows_carried_unmatched"], s["trail_records"]), (4, 7, 3, 3, 1, 1 + 4 + 6 + 3))
        kinds = [r["kind"] for r in trail[1:]]
        self.assertEqual((kinds.count("change"), kinds.count("insert")), (11, 3))
        self.assertEqual(s["dead_lines"], [])
        ins = [r for r in trail if r["kind"] == "insert"]
        self.assertEqual([(r["line"], r["old_row"], r["new_row"]) for r in ins], [("T2", 2, 3), ("R1", 3, 5), ("R2", 3, 6)])
        old_rows = rows(old)
        new_rows = rows(doc)
        for r in ins:
            self.assertEqual(r["old_hash"], my_hash(old_rows[r["old_row"] - 1]))
            self.assertEqual(r["new_hash"], my_hash(new_rows[r["new_row"] - 1]))
        # the tunnel row: four change records, the last of which holds the finished row's hash
        tun = [r for r in trail if r["kind"] == "change" and r["old_row"] == 2]
        self.assertEqual([r["line"] for r in tun], ["T1", "T3", "T4", "T5"])
        self.assertEqual(tun[0]["old_hash"], my_hash(old_rows[1]))
        self.assertEqual(tun[0]["new_hash"], my_hash(new_rows[1]))

    def test_the_managers_designed_check_a_tunnel_shaped_row_by_copy_insert_and_three_drops(self):
        """The close verifier's check (plan section 8): COPY moves the target to the slot, INSERT adds a relation row after it from two @ values, three drops leave
        only `permitted`; the trail holds one change record per write and one insert record. A tunnel-shaped row of its own, not the paper's values."""
        old_row = {"actor": "pen", "action": "CREATE-TUNNEL", "object": "tn-7", "payload": {"name": "tn-7", "sender": "snd", "target": "dst", "permitted": "p q"}, "rule_cited": "BOOT"}
        doc = {"founding_version": "0.0.0", "description": "d", "mother_space": "m", "steps": [{"step": "s", "records": [old_row]}]}
        table = ("D1 IF action is CREATE-TUNNEL THEN SET target WITH @payload.target\n"
                 'D2 IF action is CREATE-TUNNEL THEN INSERT AFTER row WITH {"actor":"pen","action":"LINK","object":"@payload.sender","target":"@object","payload":{}}\n'
                 "D3 IF action is CREATE-TUNNEL THEN DROP payload.name\nD4 IF action is CREATE-TUNNEL THEN DROP payload.sender\nD5 IF action is CREATE-TUNNEL THEN DROP payload.target\n")
        out, trail = self.T.translate(doc, parse(self.T, table))
        r = rows(out)
        self.assertEqual(len(r), 2)
        self.assertEqual(r[0]["target"], "dst")                                                      # the slot is filled
        self.assertEqual(r[0]["payload"], {"permitted": "p q"})                                       # the payload holds only permitted
        self.assertEqual(r[1], {"actor": "pen", "action": "LINK", "object": "snd", "target": "tn-7", "payload": {}})   # the relation row, right after, from two @ values
        recs = trail[1:]
        self.assertEqual([x["kind"] for x in recs], ["change", "insert", "change", "change", "change"])
        self.assertEqual([x["line"] for x in recs], ["D1", "D2", "D3", "D4", "D5"])
        self.assertEqual(sum(1 for x in recs if x["kind"] == "insert"), 1)
        self.assertEqual([x["path"] for x in recs if x["kind"] == "change" and x["verb"] == "DROP"], ["payload.name", "payload.sender", "payload.target"])

    def test_the_command_run_over_the_crafted_pack_of_the_shapes(self):
        scratch = scratch_dir()
        old = shapes_old()
        pack, inv, tab = os.path.join(scratch, "p.json"), os.path.join(scratch, "i.tsv"), os.path.join(scratch, "t.txt")
        write(pack, tool_json(old))
        write_inventory(inv, my_paths(rows(old)))
        write(tab, SHAPE_TABLE)
        self.T.run(pack, tab, inv, os.path.join(scratch, "o"))
        self.assertEqual(read(os.path.join(scratch, "o", "pack-out.json")), tool_json(shapes_expected()))
        # from the reversed file: the same pack bytes and the same trail records (the summary line holds the table file's own sha256, which differs by design)
        rev = os.path.join(scratch, "rev.txt")
        write(rev, "".join(reversed(SHAPE_TABLE.splitlines(True))))
        self.T.run(pack, rev, inv, os.path.join(scratch, "o2"))
        self.assertEqual(read(os.path.join(scratch, "o", "pack-out.json")), read(os.path.join(scratch, "o2", "pack-out.json")))
        a, b = [read(os.path.join(scratch, d, "trail.jsonl")).split(b"\n") for d in ("o", "o2")]
        self.assertNotEqual(a[0], b[0])
        self.assertEqual(a[1:], b[1:])


class TestT11Identity(unittest.TestCase):
    T = load_tool(TOOL_DIR)

    def test_the_real_pack_and_an_empty_table_give_the_pack_byte_for_byte(self):
        self.assertEqual(chk_identity(self.T, scratch_dir()), [])


# --------------------------------------------------------------------------------------------------------------------------------- the line index (AWIG-DS1 part 1)

def ref_loop(T):
    """THE REFERENCE LOOP of today (every line tested on every row), written here and not in the tool: -> a function in the shape of T.lines_holding."""
    return lambda lines: (lambda row: [ln for ln in lines if T.rule_table.condition_holds(ln, row)])


def index_failures(T, table, rows_, label):
    """Run the table's lines over ROWS_ by the tool's index and by the reference loop. -> the failures, each naming the row."""
    lines = parse(T, table)
    f = []
    got, want = T.lines_holding(lines), ref_loop(T)(lines)
    for i, row in enumerate(rows_, 1):
        a, b = [ln.id for ln in got(row)], [ln.id for ln in want(row)]
        if a != b:
            f.append("%s: row %d (%s %s): the index kept %s, the reference loop kept %s" % (label, i, row.get("action"), row.get("object"), a, b))
    return f


def value_rows():
    """One row for each kind of value under payload.v, and one row with no payload.v at all."""
    vals = [12, "12", 12.0, True, "true", None, "null", {"a": 1}, [12], ""]
    out = [{"actor": "x", "action": "CREATE-INFO", "object": "V%d" % i, "payload": {"v": v}, "rule_cited": "R"} for i, v in enumerate(vals)]
    out.append({"actor": "x", "action": "CREATE-INFO", "object": "NONE", "payload": {}, "rule_cited": "R"})
    return out


FORMS_TABLE = "".join("%s IF payload.v is %s THEN SET payload.hit WITH 1\n" % (i, w) for i, w in (
    ("W12", "12"), ("T12", "#12"), ("Q12", '"12"'), ("WT", "true"), ("TT", "#true"), ("WN", "null"), ("TN", "#null"), ("WD", "12.0"), ("WM", "a")))
# typed by hand from rule_table._test: a word or a quoted text is equal to a value's leaf text; a # value is equal by json with sorted keys
FORMS_KEPT = {"V0": ["T12", "W12", "Q12"], "V1": ["W12", "Q12"], "V2": ["WD"], "V3": ["TT", "WT"], "V4": ["WT"], "V5": ["TN", "WN"], "V6": ["WN"],
              "V7": [], "V8": [], "V9": [], "NONE": []}


def chk_index_forms(T):
    f = index_failures(T, FORMS_TABLE, value_rows(), "forms")
    got = T.lines_holding(parse(T, FORMS_TABLE))
    for row in value_rows():
        ids = sorted(ln.id for ln in got(row))
        if ids != sorted(FORMS_KEPT[row["object"]]):
            f.append("forms: row %s kept %s, typed by hand %s" % (row["object"], ids, sorted(FORMS_KEPT[row["object"]])))
    return f


MIXED_TABLE = "\n".join((
    "A1 IF action is CREATE-RULE AND object is RULE-1 THEN SET payload.a WITH 1",
    "A2 IF action is CREATE-RULE THEN SET payload.b WITH 1",
    "A3 IF payload.text has alpha THEN SET payload.c WITH 1",
    "A4 IF NOT action is CREATE-RULE THEN SET payload.d WITH 1",
    "A5 IF action is CREATE-RULE AND payload.text is beta THEN SET payload.e WITH 1",
    "A6 IF payload.levels[].op is write THEN SET payload.f WITH 1",
    "A7 IF payload.n is #3 AND payload.flag is #true THEN SET payload.g WITH 1",
    "A8 IF object is RULE-1 AND NOT payload.text is beta THEN SET payload.h WITH 1",
    "A9 IF action is CREATE-RULE THEN SET payload.b WITH 1",
    "A10 IF action is CREATE-RULE THEN SET payload.b WITH 1",
    "A11 IF payload.n is 3 THEN SET payload.i WITH 1",
    "A12 IF payload.kind is space THEN SET payload.j WITH 1",
    ""))
# typed by hand: the ids each row of base() keeps, in the table's order (natural: A2 before A10)
MIXED_KEPT = {"A1": ["A4", "A6", "A7", "A11"], "S1": ["A4", "A12"], "RULE-1": ["A1", "A2", "A3", "A8", "A9", "A10"], "RULE-2": ["A2", "A5", "A9", "A10"], "I1": ["A4"]}


def chk_index_mixed(T):
    f = index_failures(T, MIXED_TABLE, rows(base()), "mixed")
    got = T.lines_holding(parse(T, MIXED_TABLE))
    for row in rows(base()):
        ids = [ln.id for ln in got(row)]
        if ids != MIXED_KEPT[row["object"]]:
            f.append("mixed: row %s kept %s, typed by hand %s" % (row["object"], ids, MIXED_KEPT[row["object"]]))
    return f


def chk_index(T):
    return chk_index_forms(T) + chk_index_mixed(T)


class TestT13TheLineIndex(unittest.TestCase):
    L = load_tool(TOOL_DIR)

    def test_the_two_forms_of_a_wanted_value_against_each_kind_of_value(self):
        self.assertEqual(chk_index_forms(self.L), [])

    def test_the_cases_of_lines_and_rows_equal_the_reference_loop_and_the_hand_typed_ids(self):
        self.assertEqual(chk_index_mixed(self.L), [])

    def test_a_line_with_no_equality_condition_is_tested_on_every_row_and_a_negated_one_is_not_filed(self):
        table = "N1 IF payload.text has alpha THEN SET payload.c WITH 1\nN2 IF NOT action is CREATE-RULE THEN SET payload.d WITH 1\n"
        self.assertEqual(index_failures(self.L, table, rows(base()), "no-is"), [])
        seen = []
        T = load_tool(TOOL_DIR)
        real = T.rule_table.condition_holds
        T.rule_table.condition_holds = lambda ln, row: (seen.append((ln.id, row["object"])), real(ln, row))[1]
        got = T.lines_holding(parse(T, table))
        for row in rows(base()):
            got(row)
        self.assertEqual(sorted(seen), sorted((i, r["object"]) for i in ("N1", "N2") for r in rows(base())))

    def test_a_line_is_tested_only_on_rows_its_chosen_condition_can_hold_on(self):
        table = "B1 IF action is CREATE-RULE AND object is RULE-1 THEN SET payload.a WITH 1\nB2 IF action is CREATE-RULE THEN SET payload.b WITH 1\n"
        seen = []
        T = load_tool(TOOL_DIR)
        real = T.rule_table.condition_holds
        T.rule_table.condition_holds = lambda ln, row: (seen.append((ln.id, row["object"])), real(ln, row))[1]
        got = T.lines_holding(parse(T, table))
        for row in rows(base()):
            got(row)
        # B1 is filed under object (its first condition is on action, its second on object): tested on RULE-1 only; B2 under action: on both rules
        self.assertEqual(sorted(seen), [("B1", "RULE-1"), ("B2", "RULE-1"), ("B2", "RULE-2")])

    def test_a_wanted_value_that_is_neither_a_text_nor_a_typed_value_is_tested_on_every_row(self):
        T = load_tool(TOOL_DIR)
        ln = T.rule_table.Line("H1", 1, ("action",), "is", ("CREATE-RULE", "CREATE-SPACE"), "SET", ("payload", "k"), "1", "H1 by hand")
        seen = []
        real = T.rule_table.condition_holds
        T.rule_table.condition_holds = lambda l, row: (seen.append(row["object"]), real(l, row))[1]
        got = T.lines_holding([ln])
        self.assertEqual([[x.id for x in got(r)] for r in rows(base())], [[], [], [], [], []])
        self.assertEqual(len(seen), 5)

    def test_two_lines_on_one_condition_are_both_kept_in_the_tables_order(self):
        table = "R10 IF action is CREATE-RULE THEN SET payload.b WITH 1\nR2 IF action is CREATE-RULE THEN SET payload.b WITH 1\nR3 IF object is RULE-2 THEN SET payload.b WITH 1\n"
        got = self.L.lines_holding(parse(self.L, table))
        self.assertEqual([[x.id for x in got(r)] for r in rows(base())][3], ["R2", "R3", "R10"])

    def test_the_whole_translate_is_byte_equal_to_the_same_tool_run_by_the_reference_loop(self):
        P = load_tool(TOOL_DIR)
        P.lines_holding = ref_loop(P)
        forms_doc = {"founding_version": "0.0.0", "description": "d", "mother_space": "m", "steps": [{"step": "s", "records": value_rows()}]}
        for table, doc in ((MIXED_TABLE, base()), (FORMS_TABLE, forms_doc)):
            a_doc, a_tr = run_t(self.L, table, doc)
            b_doc, b_tr = run_t(P, table, doc)
            self.assertEqual(tool_json(a_doc), tool_json(b_doc))
            self.assertEqual(self.L.trail_bytes(a_tr), P.trail_bytes(b_tr))


# --------------------------------------------------------------------------------------------------------------------------------- the plants

# plant number -> (the live-source term, what it is replaced by). Each term occurs once in its file (T0 asserts it).
PLANT_TERMS = {
    1: ('            if la.verb == "ADD" and lb.verb == "ADD" and la.path == lb.path:\n                continue\n', "            if False:\n                continue\n"),
    2: ("    return all(results)\n", "    return any(results)\n"),
    3: ("        results.append((not r) if neg else r)\n", "        results.append(r)\n"),
    4: ("rule_table.apply_edit(row, ln, old_rows[i])", "rule_table.apply_edit(row, ln, row)"),
    5: ("            kept.extend(before_rows)\n            kept.append(row)\n            kept.extend(after_rows)\n",
        "            kept.extend(before_rows)\n            kept.extend(after_rows)\n            kept.append(row)\n"),
    6: ("par[path[-1]] = v.replace(w[0], w[1])", "par[path[-1]] = v.replace(w[0], w[1], 1)"),
    7: ('            kind, key = "text", want\n', '            kind, key = "text", want[:-1] + "~"\n'),
}
PLANT_FILE = {1: "rule_table.py", 2: "rule_table.py", 3: "rule_table.py", 4: "translate.py", 5: "translate.py", 6: "rule_table.py", 7: "translate.py"}


def make_plant(n):
    folder = scratch_dir()
    for name in ("translate.py", "rule_table.py"):
        shutil.copy(os.path.join(TOOL_DIR, name), os.path.join(folder, name))
    path = os.path.join(folder, PLANT_FILE[n])
    src = read(path).decode("utf-8")
    old, new = PLANT_TERMS[n]
    assert src.count(old) == 1, (n, old)
    write(path, src.replace(old, new))
    return load_tool(folder)


class TestT12Plants(unittest.TestCase):
    L = load_tool(TOOL_DIR)

    def test_plant_1_the_merge_exemption_removed_refuses_two_additive_lines(self):
        P = make_plant(1)
        fails = chk_merge(P)
        self.assertTrue(fails and any("did not merge" in x or "NOT" in x or "Refusal" in x or "conflict" in x.lower() or "reversed" in x for x in fails), fails)
        self.assertEqual(chk_merge(self.L), [])

    def test_plant_2_and_read_as_or_lets_a_half_true_conjunction_through(self):
        P = make_plant(2)
        fails = chk_and(P)
        self.assertTrue(any("AND:" in x for x in fails), fails)
        self.assertEqual(chk_and(self.L), [])

    def test_plant_3_not_ignored_reds_the_negation_cases(self):
        P = make_plant(3)
        fails = chk_not(P)
        self.assertTrue(any("NOT:" in x for x in fails), fails)
        self.assertEqual(chk_not(self.L), [])

    def test_plant_4_copy_reading_the_edited_row_reds_the_copy_case(self):
        P = make_plant(4)
        fails = chk_copy(P)
        self.assertTrue(any("did not read the INPUT row" in x for x in fails), fails)
        self.assertEqual(chk_copy(self.L), [])

    def test_plant_5_insert_placed_before_its_anchor_reds_the_insert_case(self):
        P = make_plant(5)
        self.assertTrue(chk_insert_order_only(P))
        fails = chk_insert(P)
        self.assertTrue(any("right after its anchor" in x for x in fails), fails)
        self.assertEqual(chk_insert(self.L), [])

    def test_plant_6_replace_of_the_first_occurrence_only_reds_the_replace_case(self):
        P = make_plant(6)
        self.assertTrue(chk_replace_every(P))
        fails = chk_replace(P)
        self.assertTrue(any("every occurrence" in x for x in fails), fails)
        self.assertEqual(chk_replace(self.L), [])

    def test_plant_7_one_character_of_a_filed_wanted_text_changed_reds_the_index_compare_and_names_a_row(self):
        P = make_plant(7)
        fails = chk_index(P)
        self.assertTrue(any(x.startswith("forms: row ") and "the index kept" in x for x in fails), fails)
        self.assertTrue(any(x.startswith("mixed: row ") for x in fails), fails)
        self.assertEqual(chk_index(self.L), [])


if __name__ == "__main__":
    unittest.main()
