# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: engine-tests · OS-architecture vocabulary (a script that reads a table of condition-and-write lines in the
# owner's own form and applies them over the rows of a founding pack, writing a new pack and a separate trail of which line changed which row, and refusing a pack whose
# payload paths are not all in the measured inventory). HOST ONLY: scratch copies, no guest, no boot, no lock. NON-GOAL: no offensive capability. Full declaration: SCOPE-STATEMENT.md.
"""AWIG-REFOUND-T1 - THE RULE-TABLE TRANSLATOR RUNS HIS LINES OVER THE ROWS AND KEEPS A TRAIL: tools/refound/translate.py with tools/refound/rule_table.py.
(planning/exec/AWIG-REFOUND-T1-THE-RULE-TABLE-TRANSLATOR-RUNS-HIS-LINES-OVER-THE-ROWS-AND-KEEPS-A-TRAIL.md, plan sha256
ce7f06bed1af90ff1408dd09b6757dcb86012d0e72f3af5416c447d1f5e4dae2. The binding read for tests/suite_classes.py is the tool's path: tools/refound/translate.py.)

HOST ONLY. The real pack (src/awigos/founding/founding-pack.json) and the unit's copy of the census inventory are only READ; every file a run writes goes to a scratch folder
this module makes and removes by its explicit path. Every expected value is written by hand from the plan or taken once by command and typed here (rule 16).

  T0  static: the tool sources hold no planning/ path (the release renderer refuses a tool that opens one), carry the provenance header, and carry none of the working words
      the rename gate searches; each plant term occurs exactly once in the live source.
  T1  THE LINE FORM: the owner's sentence parses; ids run in natural order; every refusal of the grammar names its line (a list path, an unknown verb, a missing WITH, ...).
  T2  CONDITIONS: is, has (list item, dict key, substring), startswith, in; a path that is not in the row is false; a condition reads the INPUT row.
  T3  VERBS on a five-row pack: ADD, SET, DROP, MOVE, RENAME, CUT, FOLD each do exactly their one thing; a list value writes both items; a false condition changes nothing;
      a dead line is reported; an unknown destination of a FOLD, a collision of a MOVE or a RENAME, an ADD onto a non-list each refuse.
  T4  CONFLICTS: two different writes of one path, a path inside another, a cut beside an edit, an ADD beside a SET of one path all refuse; an identical duplicate and
      disjoint rows do not.
  T5  IDENTITY: the real pack and an empty table give the pack byte for byte and a trail of 276 carried rows and no change.
  T6  THE TRAIL: one record per (row, line) with both content hashes (recomputed here); the new pack carries no old hash, no line id and no key the table did not write;
      two runs give identical bytes.
  T7  THE INVENTORY CHECK: the real pack passes; one extra payload key refuses naming the path; one inventory path absent refuses; one pack path absent refuses; a refusal
      writes nothing.
  T8  THE TOOL NEVER WRITES src/ OR THE PACK IN PLACE; the command line exits 0 on a run and 2 on a refusal.
  T9  PLANTS, each the live tool's source with ONE term changed (asserted to occur once), each run once on the real check before it was believed
      (planning/evidence/AWIG-REFOUND-T1-*/A2-plants-first-run.txt): 1 the conflict check removed, 2 the inventory comparison always true, 3 the trail written inside the
      output pack, 4 the order of the lines made random, 5 an unmatched row dropped instead of carried.
"""
import copy
import hashlib
import importlib.util
import itertools
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
TOOL_DIR = os.path.join(REPO, "tools", "refound")
PACK = os.path.join(REPO, "src", "awigos", "founding", "founding-pack.json")
EVID = os.path.join(REPO, "planning", "evidence", "AWIG-REFOUND-T1-THE-RULE-TABLE-TRANSLATOR-RUNS-HIS-LINES-OVER-THE-ROWS-AND-KEEPS-A-TRAIL")
INVENTORY = os.path.join(EVID, "INVENTORY-q4-paths.tsv")

# typed by hand from the unit's A0 census (taken by command before any edit)
PACK_SHA = "312a351f98c2177935b7d5a97282a0e925d8da5db147d00c47f1eafe5fa7e8a3"
INVENTORY_SHA = "933aa28f6273da12f97e089c14caf75d35908d4d660767c20f7fdec118f16fcf"
INVENTORY_HEAD = "action\tpath\tpack_rows/of\tworld_rows/of\ttypes\tdistinct_vals_pack\tdistinct_vals_world\texample"

SCRATCH = []                 # every scratch folder this module makes; removed by explicit path in tearDownModule
_N = itertools.count(1)


def scratch_dir():
    d = tempfile.mkdtemp(prefix="awigos-t1-test-")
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
    spec = importlib.util.spec_from_file_location("t1_translate_under_test_%d" % next(_N), os.path.join(folder, "translate.py"))
    mod = importlib.util.module_from_spec(spec)
    keep, sys.dont_write_bytecode = sys.dont_write_bytecode, True            # a load writes no bytecode folder into tools/ or into a plant's copy
    try:
        spec.loader.exec_module(mod)
    finally:
        sys.dont_write_bytecode = keep
    return mod


def parse(T, text):
    return T.rule_table.parse_table(text)


# --------------------------------------------------------------------------------------------------------------------------------- the five-row pack

def mini():
    r1 = {"actor": "owner", "action": "CREATE-ACTOR", "object": "A1",
          "payload": {"role": "root", "tags": ["a", "b"], "levels": {"human user": "x"}, "n": 3}, "rule_cited": "RULE-1"}
    r2 = {"actor": "PC_RUNTIME", "action": "CREATE-SPACE", "object": "S1", "payload": {"kind": "space", "note": "alpha beta"}, "rule_cited": "RULE-2"}
    r3 = {"actor": "PC_RUNTIME", "action": "CREATE-RULE", "object": "RULE-1", "payload": {"text": "alpha", "enforced_by": "gate"}, "rule_cited": "RULE-2"}
    r4 = {"actor": "owner", "action": "CREATE-RULE", "object": "RULE-2", "payload": {"text": "beta"}, "rule_cited": "RULE-1"}
    r5 = {"actor": "owner", "action": "CREATE-INFO", "object": "I1", "payload": {"kind": "pack", "levels": ["l1", "l2"]}, "rule_cited": "RULE-1"}
    return {"founding_version": "0.0.0", "description": "d", "mother_space": "m",
            "steps": [{"step": "s1", "records": [r1, r2, r3]}, {"step": "s2", "records": [r4, r5]}]}


def rows(doc):
    return [r for s in doc["steps"] for r in s["records"]]


def my_paths(rows_):
    """An independent walker for the census grammar (a.b a key of a dict, a[] the items of a list)."""
    found = set()

    def walk(v, p):
        if isinstance(v, dict):
            for k, x in v.items():
                found_add(p + "." + k)
                walk(x, p + "." + k)
        elif isinstance(v, list):
            for x in v:
                found_add(p + "[]")
                walk(x, p + "[]")
    for r in rows_:
        def found_add(p, a=r["action"]):
            found.add((a, p))
        walk(r["payload"], "payload")
    return found


def write_inventory(path, pairs):
    lines = [INVENTORY_HEAD]
    lines += ["%s\t%s\t1/1\t-\tstr1\t1\t-\t\"x\"" % (a, p) for a, p in sorted(pairs)]
    write(path, "PACK rows 5 ; WORLD rows 0 ; distinct (action,path) lines %d\n" % len(pairs) + "\n".join(lines) + "\n")


def tool_json(doc):
    return (json.dumps(doc, indent=2, ensure_ascii=False) + "\n").encode("utf-8")


def my_hash(row):
    return hashlib.sha256(json.dumps(row, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")).hexdigest()


def make_mini_files(folder, doc=None):
    doc = doc or mini()
    pack = os.path.join(folder, "mini-pack.json")
    inv = os.path.join(folder, "mini-inventory.tsv")
    write(pack, tool_json(doc))
    write_inventory(inv, my_paths(rows(doc)))
    return pack, inv


# --------------------------------------------------------------------------------------------------------------------------------- the checks (each returns a list of failures; empty = holds)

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
    for k, want in (("rows_in", 276), ("rows_out", 276), ("rows_carried_unmatched", 276), ("rows_changed", 0), ("rows_cut", 0), ("rows_folded", 0), ("trail_records", 0), ("lines", 0)):
        if s.get(k) != want:
            f.append("summary %s is %r, wanted %r" % (k, s.get(k), want))
    return f


CONFLICT_TABLES = (
    ("two different SETs of one path", "C1 IF object is S1 THEN SET payload.kind WITH a\nC2 IF action is CREATE-SPACE THEN SET payload.kind WITH b\n"),
    ("a path inside another", "C1 IF object is S1 THEN SET payload WITH a\nC2 IF object is S1 THEN SET payload.kind WITH b\n"),
    ("a cut beside an edit", "C1 IF object is S1 THEN CUT row\nC2 IF object is S1 THEN SET payload.kind WITH b\n"),
    ("an ADD beside a SET of one path", "C1 IF actor is PC_RUNTIME THEN ADD target WITH x\nC2 IF object is S1 THEN SET target WITH y\n"),
)


def chk_conflict(T):
    f = []
    for why, table in CONFLICT_TABLES:
        try:
            T.translate(mini(), parse(T, table))
            f.append("the run was NOT refused: %s" % why)
        except T.Refusal:
            pass
        except Exception as e:           # noqa: BLE001 - a conflict that reaches an edit is not the conflict refusal
            f.append("the conflict was not refused as a conflict, an edit failed instead: %s (%r)" % (why, e))
    return f


def chk_inventory(T, scratch):
    f = []
    empty = os.path.join(scratch, "empty-inv-%d.txt" % next(_N))
    write(empty, "# nothing\n")
    try:
        T.run(PACK, empty, INVENTORY, os.path.join(scratch, "inv-ok-%d" % next(_N)))
    except Exception as e:           # noqa: BLE001
        f.append("the real pack did not pass the inventory check: %r" % e)
    # one extra payload key
    doc = json.loads(read(PACK).decode("utf-8"))
    rows(doc)[4]["payload"]["zz_unseen_key"] = "v"
    extra_pack = os.path.join(scratch, "extra-%d.json" % next(_N))
    write(extra_pack, tool_json(doc))
    out = os.path.join(scratch, "inv-extra-%d" % next(_N))
    try:
        T.run(extra_pack, empty, INVENTORY, out)
        f.append("a pack with one extra payload key was NOT refused")
    except T.Refusal as e:
        if "payload.zz_unseen_key" not in str(e):
            f.append("the refusal does not name the extra path: %s" % str(e)[:200])
    if os.path.exists(out):
        f.append("a refused run left an output folder")
    # one inventory path absent
    lines = read(INVENTORY).decode("utf-8").split("\n")
    drop = next(i for i, ln in enumerate(lines) if ln.startswith("CREATE-ACTOR\tpayload.role\t"))
    short_inv = os.path.join(scratch, "short-inv-%d.tsv" % next(_N))
    write(short_inv, "\n".join(lines[:drop] + lines[drop + 1:]))
    out2 = os.path.join(scratch, "inv-short-%d" % next(_N))
    try:
        T.run(PACK, empty, short_inv, out2)
        f.append("an inventory with one path absent was NOT refused")
    except T.Refusal as e:
        if "CREATE-ACTOR payload.role" not in str(e):
            f.append("the refusal does not name the path the inventory lacks: %s" % str(e)[:200])
    if os.path.exists(out2):
        f.append("a refused run left an output folder")
    return f


def chk_born_clean(T, scratch):
    f = []
    table = ("ZQ7701 IF actor is PC_RUNTIME THEN ADD target WITH [x;y]\nZQ7702 IF action is CREATE-SPACE THEN SET payload.kind WITH area\n"
             "ZQ7703 IF object is A1 THEN DROP payload.n\nZQ7705 IF object is I1 THEN CUT row\n")
    old = mini()
    folder = os.path.join(scratch, "bc-%d" % next(_N))
    pack, inv = make_mini_files(folder, old)
    tab = os.path.join(folder, "table.txt")
    write(tab, table)
    out = os.path.join(folder, "out")
    try:
        T.run(pack, tab, inv, out)
    except Exception as e:           # noqa: BLE001
        return ["the run did not complete: %r" % e]
    pack_bytes = read(os.path.join(out, "pack-out.json")).decode("utf-8")
    trail = [json.loads(ln) for ln in read(os.path.join(out, "trail.jsonl")).decode("utf-8").split("\n") if ln]
    if len(trail) < 2:
        return ["no trail record was made"]
    for rec in trail[1:]:
        for key in ("old_hash", "new_hash"):
            if rec.get(key) and rec[key] in pack_bytes:
                f.append("the new pack holds a row hash (%s of line %s)" % (key, rec["line"]))
    for lid in ("ZQ7701", "ZQ7702", "ZQ7703", "ZQ7705"):
        if lid in pack_bytes:
            f.append("the new pack holds the line id %s" % lid)

    def keys(v, out_):
        if isinstance(v, dict):
            for k, x in v.items():
                out_.add(k)
                keys(x, out_)
        elif isinstance(v, list):
            for x in v:
                keys(x, out_)
        return out_
    new_doc = json.loads(pack_bytes)
    allowed = keys(old, set()) | {"target"}
    extra = keys(new_doc, set()) - allowed
    if extra:
        f.append("the new pack holds keys nothing in the table wrote: %s" % sorted(extra))
    if sorted(new_doc.keys()) != sorted(old.keys()):
        f.append("the new pack's top-level keys changed: %s" % sorted(new_doc.keys()))
    return f


def chk_determinism(T, scratch):
    f = []
    table = "".join("R%d IF action is CREATE-SPACE THEN SET payload.k%d WITH v%d\n" % (i, i, i) for i in range(1, 9))
    for _ in range(5):
        a_doc, a_tr = T.translate(mini(), parse(T, table))
        b_doc, b_tr = T.translate(mini(), parse(T, table))
        if T.dump_pack(a_doc) != T.dump_pack(b_doc):
            f.append("two runs gave different pack bytes")
            break
        if T.trail_bytes(a_tr) != T.trail_bytes(b_tr):
            f.append("two runs gave different trail bytes")
            break
    return f


# --------------------------------------------------------------------------------------------------------------------------------- the tests

class TestT0Static(unittest.TestCase):
    def test_sources_exist_carry_the_header_and_open_no_planning_path(self):
        for name in ("rule_table.py", "translate.py"):
            src = read(os.path.join(TOOL_DIR, name)).decode("utf-8")
            self.assertTrue(src.split("\n")[1].startswith("# Awig OS provenance · FRAME: systems-architecture"), name)
            self.assertNotIn("planning" + "/", src, name)            # the release renderer refuses a tool that opens such a path
            self.assertIsNone(re.search("gov" + "[-_]?" + "os", src, re.I), name)

    def test_the_plant_terms_each_occur_once(self):
        tr = read(os.path.join(TOOL_DIR, "translate.py")).decode("utf-8")
        rt = read(os.path.join(TOOL_DIR, "rule_table.py")).decode("utf-8")
        for term, src in ((PLANT_TERMS[1][0], tr), (PLANT_TERMS[2][0], tr), (PLANT_TERMS[3][0], tr), (PLANT_TERMS[4][0], rt), (PLANT_TERMS[5][0], tr)):
            self.assertEqual(src.count(term), 1, term)


class TestT1TheLineForm(unittest.TestCase):
    T = load_tool(TOOL_DIR)

    def test_the_owners_sentence_parses(self):
        ln = parse(self.T, "R001 IF actor is PC_RUNTIME THEN ADD target WITH [x;y]")[0]
        self.assertEqual((ln.id, ln.cond_path, ln.op, ln.cond_value, ln.verb, ln.path, ln.with_value),
                         ("R001", ("actor",), "is", "PC_RUNTIME", "ADD", ("target",), ("x", "y")))

    def test_ids_run_in_natural_order_and_comments_and_blanks_are_ignored(self):
        lines = parse(self.T, "# a comment\n\nR10 IF actor is a THEN DROP payload.a\nR2 IF actor is a THEN DROP payload.b\nR9 IF actor is a THEN DROP payload.c\n")
        self.assertEqual([l.id for l in lines], ["R2", "R9", "R10"])

    def test_keywords_are_read_in_either_case_and_quoted_keys_and_values_work(self):
        ln = parse(self.T, 'q1 if payload.levels."human user" has "a b" then set payload.x.y with "q r"')[0]
        self.assertEqual((ln.cond_path, ln.op, ln.cond_value, ln.verb, ln.path, ln.with_value),
                         (("payload", "levels", "human user"), "has", "a b", "SET", ("payload", "x", "y"), "q r"))

    def test_every_refusal_of_the_grammar_names_its_line(self):
        bad = {
            "a bracket that is not []": "R1 IF payload.levels[0] is a THEN DROP payload.x",
            "an unknown verb": "R1 IF actor is a THEN FOO payload.x",
            "ADD without WITH": "R1 IF actor is a THEN ADD target",
            "DROP with WITH": "R1 IF actor is a THEN DROP payload.x WITH y",
            "an unknown row field": "R1 IF nope is a THEN DROP payload.x",
            "a list after is": "R1 IF actor is [a;b] THEN DROP payload.x",
            "an unknown condition word": "R1 IF actor says a THEN DROP payload.x",
            "text after the end": "R1 IF actor is a THEN DROP payload.x extra",
            "CUT without the word row": "R1 IF actor is a THEN CUT payload",
            "an unclosed list": "R1 IF actor is a THEN ADD target WITH [x;y",
            "an empty key": "R1 IF actor is a THEN DROP payload..x",
            "a missing THEN": "R1 IF actor is a DROP payload.x",
        }
        for why, line in bad.items():
            with self.assertRaises(self.T.TableError, msg=why) as cm:
                parse(self.T, "# lead\n" + line + "\n")
            self.assertIn("table line 2", str(cm.exception), why)

    def test_a_duplicate_id_refuses(self):
        with self.assertRaises(self.T.TableError):
            parse(self.T, "R1 IF actor is a THEN DROP payload.x\nR1 IF actor is b THEN DROP payload.y\n")


def run_mini(T, table, doc=None):
    return T.translate(doc or mini(), parse(T, table))


class TestT2Conditions(unittest.TestCase):
    T = load_tool(TOOL_DIR)

    def matched(self, cond):
        """The objects of the rows a one-line table's condition holds on (the line SETs payload.hit on them, so we read it back)."""
        doc, _ = run_mini(self.T, "R1 IF %s THEN SET payload.hit WITH 1\n" % cond)
        return [r["object"] for r in rows(doc) if "hit" in r["payload"]]

    def test_each_condition_word(self):
        self.assertEqual(self.matched("payload.tags has b"), ["A1"])                 # a list holds the item
        self.assertEqual(self.matched('payload.levels has "human user"'), ["A1"])    # a dict holds the key (r5's levels is a list without it)
        self.assertEqual(self.matched("payload.note has beta"), ["S1"])              # a string contains
        self.assertEqual(self.matched("payload.text startswith al"), ["RULE-1"])
        self.assertEqual(self.matched("object in [RULE-1;RULE-2]"), ["RULE-1", "RULE-2"])
        self.assertEqual(self.matched("object is RULE-2"), ["RULE-2"])
        self.assertEqual(self.matched("payload.n is 3"), ["A1"])                      # a number is compared as its JSON text
        self.assertEqual(self.matched("actor is owner"), ["A1", "RULE-2", "I1"])

    def test_a_path_not_in_the_row_is_false(self):
        self.assertEqual(self.matched("payload.nothing is x"), [])
        self.assertEqual(self.matched("payload.role.deeper is x"), [])

    def test_a_condition_reads_the_input_row(self):
        doc, trail = run_mini(self.T, "R1 IF object is S1 THEN SET payload.kind WITH x\nR2 IF payload.kind is x THEN SET payload.flag WITH y\n")
        r2 = rows(doc)[1]
        self.assertEqual(r2["payload"], {"kind": "x", "note": "alpha beta"})          # R2 never saw R1's write
        self.assertEqual(trail[0]["dead_lines"], ["R2"])


class TestT3Verbs(unittest.TestCase):
    T = load_tool(TOOL_DIR)

    def test_add_creates_a_list_with_both_items_and_appends_without_a_duplicate(self):
        doc, trail = run_mini(self.T, "R1 IF actor is PC_RUNTIME THEN ADD target WITH [x;y]\nR2 IF object is A1 THEN ADD payload.tags WITH [b;c;c]\n")
        r = rows(doc)
        self.assertEqual(r[1]["target"], ["x", "y"])
        self.assertEqual(list(r[1].keys()), ["actor", "action", "object", "payload", "rule_cited", "target"])        # a new key goes last
        self.assertEqual(r[2]["target"], ["x", "y"])
        self.assertEqual(r[0]["payload"]["tags"], ["a", "b", "c"])
        self.assertEqual(trail[0]["rows_changed"], 3)
        self.assertEqual(trail[0]["trail_records"], 3)

    def test_add_onto_a_non_list_refuses(self):
        with self.assertRaises(self.T.TableError):
            run_mini(self.T, "R1 IF object is A1 THEN ADD payload.role WITH z\n")

    def test_set_a_string_a_list_and_a_nested_path(self):
        doc, _ = run_mini(self.T, "R1 IF object is S1 THEN SET payload.kind WITH area\nR2 IF object is S1 THEN SET payload.a.b WITH [p;q]\nR3 IF object is A1 THEN SET target WITH t\n")
        r = rows(doc)
        self.assertEqual(r[1]["payload"], {"kind": "area", "note": "alpha beta", "a": {"b": ["p", "q"]}})
        self.assertEqual(r[0]["target"], "t")

    def test_set_through_something_that_is_not_a_dict_refuses(self):
        with self.assertRaises(self.T.TableError):
            run_mini(self.T, "R1 IF object is A1 THEN SET payload.role.deeper WITH z\n")

    def test_drop_removes_the_key_and_an_absent_key_is_no_change(self):
        doc, trail = run_mini(self.T, "R1 IF object is A1 THEN DROP payload.n\nR2 IF object is A1 THEN DROP payload.absent\n")
        self.assertEqual(list(rows(doc)[0]["payload"].keys()), ["role", "tags", "levels"])
        self.assertEqual(trail[0]["inert_lines"], ["R2"])
        self.assertEqual(trail[0]["trail_records"], 1)

    def test_move_puts_the_value_at_the_new_path_and_a_collision_refuses(self):
        doc, _ = run_mini(self.T, "R1 IF object is A1 THEN MOVE payload.role WITH payload.who.is\n")
        self.assertEqual(rows(doc)[0]["payload"], {"tags": ["a", "b"], "levels": {"human user": "x"}, "n": 3, "who": {"is": "root"}})
        with self.assertRaises(self.T.TableError):
            run_mini(self.T, "R1 IF object is A1 THEN MOVE payload.role WITH payload.n\n")
        with self.assertRaises(self.T.TableError):
            run_mini(self.T, "R1 IF object is A1 THEN MOVE payload.levels WITH payload.levels.inner\n")

    def test_rename_keeps_the_place_among_the_siblings_and_a_collision_refuses(self):
        doc, _ = run_mini(self.T, "R1 IF object is A1 THEN RENAME payload.role WITH job\nR2 IF object is A1 THEN RENAME payload.levels.\"human user\" WITH person\n")
        self.assertEqual(list(rows(doc)[0]["payload"].keys()), ["job", "tags", "levels", "n"])
        self.assertEqual(rows(doc)[0]["payload"]["levels"], {"person": "x"})
        with self.assertRaises(self.T.TableError):
            run_mini(self.T, "R1 IF object is A1 THEN RENAME payload.role WITH n\n")

    def test_cut_removes_the_row_and_nothing_else(self):
        doc, trail = run_mini(self.T, "R1 IF object is S1 THEN CUT row\n")
        self.assertEqual([r["object"] for r in rows(doc)], ["A1", "RULE-1", "RULE-2", "I1"])
        self.assertEqual(rows(doc)[0], mini()["steps"][0]["records"][0])
        self.assertEqual((trail[0]["rows_in"], trail[0]["rows_out"], trail[0]["rows_cut"], trail[0]["rows_changed"]), (5, 4, 1, 0))
        self.assertEqual(trail[1]["kind"], "cut")
        self.assertEqual((trail[1]["old_row"], trail[1]["new_row"], trail[1]["new_hash"]), (2, None, None))

    def test_fold_removes_the_row_and_records_where_it_folded(self):
        doc, trail = run_mini(self.T, "R1 IF object is RULE-1 THEN FOLD row WITH RULE-2\n")
        self.assertEqual([r["object"] for r in rows(doc)], ["A1", "S1", "RULE-2", "I1"])
        self.assertEqual(rows(doc)[2], mini()["steps"][1]["records"][0])             # no content moved
        self.assertEqual((trail[1]["kind"], trail[1]["old_row"], trail[1]["fold_into_old_row"]), ("fold", 3, 4))
        self.assertEqual(trail[0]["rows_folded"], 1)

    def test_fold_with_no_destination_or_two_refuses(self):
        with self.assertRaises(self.T.Refusal):
            run_mini(self.T, "R1 IF object is RULE-1 THEN FOLD row WITH NOWHERE\n")
        two = mini()
        two["steps"][1]["records"][1]["object"] = "RULE-2"
        with self.assertRaises(self.T.Refusal):
            run_mini(self.T, "R1 IF object is RULE-1 THEN FOLD row WITH RULE-2\n", two)
        gone = "R1 IF object is RULE-1 THEN FOLD row WITH RULE-2\nR2 IF object is RULE-2 THEN CUT row\n"
        with self.assertRaises(self.T.Refusal):                    # the destination is itself cut: no surviving row
            run_mini(self.T, gone)

    def test_a_false_condition_changes_nothing_and_the_line_is_dead(self):
        doc, trail = run_mini(self.T, "Rdead IF object is NOPE THEN SET payload.kind WITH z\n")
        self.assertEqual(doc, mini())
        self.assertEqual((trail[0]["dead_lines"], trail[0]["rows_carried_unmatched"], trail[0]["trail_records"]), (["Rdead"], 5, 0))

    def test_the_input_document_is_not_changed(self):
        before = mini()
        d = mini()
        self.T.translate(d, parse(self.T, "R1 IF actor is owner THEN SET payload.q WITH 1\nR2 IF object is S1 THEN CUT row\n"))
        self.assertEqual(d, before)

    def test_lines_apply_in_natural_id_order(self):
        doc, _ = run_mini(self.T, "R10 IF object is S1 THEN SET payload.second WITH 2\nR9 IF object is S1 THEN SET payload.first WITH 1\n")
        self.assertEqual(list(rows(doc)[1]["payload"].keys()), ["kind", "note", "first", "second"])


class TestT4Conflicts(unittest.TestCase):
    T = load_tool(TOOL_DIR)

    def test_each_conflict_refuses_and_names_both_lines(self):
        for why, table in CONFLICT_TABLES:
            with self.assertRaises(self.T.Refusal, msg=why) as cm:
                run_mini(self.T, table)
            self.assertIn("C1", str(cm.exception), why)
            self.assertIn("C2", str(cm.exception), why)
        self.assertEqual(chk_conflict(self.T), [])

    def test_an_identical_duplicate_is_one_write_and_disjoint_rows_do_not_conflict(self):
        doc, trail = run_mini(self.T, "D1 IF object is S1 THEN SET payload.kind WITH z\nD2 IF action is CREATE-SPACE THEN SET payload.kind WITH z\n")
        self.assertEqual(rows(doc)[1]["payload"]["kind"], "z")
        self.assertEqual(trail[0]["inert_lines"], ["D2"])
        doc2, _ = run_mini(self.T, "E1 IF object is S1 THEN SET payload.kind WITH a\nE2 IF object is I1 THEN SET payload.kind WITH b\n")
        self.assertEqual((rows(doc2)[1]["payload"]["kind"], rows(doc2)[4]["payload"]["kind"]), ("a", "b"))

    def test_two_lines_that_write_different_paths_of_one_row_do_not_conflict(self):
        doc, _ = run_mini(self.T, "F1 IF object is S1 THEN SET payload.kind WITH a\nF2 IF object is S1 THEN DROP payload.note\n")
        self.assertEqual(rows(doc)[1]["payload"], {"kind": "a"})


class TestT5Identity(unittest.TestCase):
    T = load_tool(TOOL_DIR)

    def test_the_pack_file_is_the_serialisation_the_tool_writes(self):
        self.assertEqual(hashlib.sha256(read(PACK)).hexdigest(), PACK_SHA)
        self.assertEqual(self.T.dump_pack(self.T.load_pack_bytes(read(PACK))), read(PACK))

    def test_the_real_pack_and_an_empty_table_give_the_pack_and_a_trail_of_276_carried_rows(self):
        self.assertEqual(chk_identity(self.T, scratch_dir()), [])

    def test_the_inventory_copy_is_the_one_the_unit_pinned(self):
        self.assertEqual(hashlib.sha256(read(INVENTORY)).hexdigest(), INVENTORY_SHA)
        lines = [ln for ln in read(INVENTORY).decode("utf-8").split("\n")[2:] if ln]
        self.assertEqual(len(lines), 737)
        self.assertEqual(sum(1 for ln in lines if ln.split("\t")[2] != "-"), 656)       # pack-present; 81 are world-only
        self.assertEqual(len(self.T.read_inventory(INVENTORY)[1]), 656)


class TestT6TheTrail(unittest.TestCase):
    T = load_tool(TOOL_DIR)

    def test_one_record_per_row_and_line_with_both_hashes_recomputed_here(self):
        table = "P1 IF actor is PC_RUNTIME THEN ADD target WITH [x;y]\nP2 IF object is S1 THEN SET payload.kind WITH area\nP3 IF object is I1 THEN CUT row\n"
        old = mini()
        new, trail = run_mini(self.T, table, old)
        recs = trail[1:]
        self.assertEqual([(r["line"], r["old_row"], r["new_row"]) for r in recs], [("P1", 2, 2), ("P2", 2, 2), ("P1", 3, 3), ("P3", 5, None)])
        old_rows, new_rows = rows(old), rows(new)
        for r in recs[:3]:
            self.assertEqual(r["old_hash"], my_hash(old_rows[r["old_row"] - 1]))
            self.assertEqual(r["new_hash"], my_hash(new_rows[r["new_row"] - 1]))
            self.assertNotEqual(r["old_hash"], r["new_hash"])
        self.assertEqual(recs[3]["old_hash"], my_hash(old_rows[4]))
        self.assertIsNone(recs[3]["new_hash"])
        self.assertEqual(recs[0]["old_hash"], recs[1]["old_hash"])                    # one row, two lines, one pair of hashes
        self.assertEqual(recs[0]["new_hash"], recs[1]["new_hash"])
        s = trail[0]
        self.assertEqual((s["rows_in"], s["rows_out"], s["rows_carried_unmatched"], s["rows_matched"], s["rows_changed"], s["rows_cut"], s["trail_records"]), (5, 4, 2, 3, 2, 1, 4))

    def test_the_new_pack_carries_nothing_of_the_old_record(self):
        self.assertEqual(chk_born_clean(self.T, scratch_dir()), [])

    def test_the_real_pack_with_a_real_looking_table_counts_and_is_born_clean(self):
        scratch = scratch_dir()
        table = os.path.join(scratch, "t.txt")
        write(table, "Z0001 IF action is CREATE-ACTOR THEN ADD target WITH [x;y]\nZ0002 IF action is CREATE-VIEW THEN SET payload.zq WITH n1\n"
                     "Z0003 IF object is ROOT-NEG-4 THEN FOLD row WITH ROOT-NEG-1\nZ0004 IF object is NO-SUCH-OBJECT THEN DROP payload.x\n")
        outs = []
        for i in (1, 2):
            out = os.path.join(scratch, "run%d" % i)
            _text, s = self.T.run(PACK, table, INVENTORY, out)
            outs.append(out)
        # 2 CREATE-ACTOR rows + 42 CREATE-VIEW rows changed, ROOT-NEG-4 (row 13) folded into ROOT-NEG-1 (row 8): taken by command from the pack
        self.assertEqual((s["rows_in"], s["rows_out"], s["rows_matched"], s["rows_carried_unmatched"], s["rows_changed"], s["rows_folded"], s["trail_records"]),
                         (276, 275, 45, 231, 44, 1, 45))
        self.assertEqual(s["dead_lines"], ["Z0004"])
        for name in ("pack-out.json", "trail.jsonl"):
            self.assertEqual(read(os.path.join(outs[0], name)), read(os.path.join(outs[1], name)), name)
        pack_text = read(os.path.join(outs[0], "pack-out.json")).decode("utf-8")
        trail = [json.loads(ln) for ln in read(os.path.join(outs[0], "trail.jsonl")).decode("utf-8").split("\n") if ln]
        for rec in trail[1:]:
            for key in ("old_hash", "new_hash"):
                if rec.get(key):
                    self.assertNotIn(rec[key], pack_text)
        for lid in ("Z0001", "Z0002", "Z0003"):
            self.assertNotIn(lid, pack_text)
        fold = [r for r in trail if r["kind"] == "fold"][0]
        self.assertEqual((fold["old_row"], fold["fold_into_old_row"]), (13, 8))
        self.assertEqual(sum(1 for r in trail if r["kind"] == "change"), 44)

    def test_two_runs_give_identical_bytes(self):
        self.assertEqual(chk_determinism(self.T, scratch_dir()), [])


class TestT7TheInventoryCheck(unittest.TestCase):
    T = load_tool(TOOL_DIR)

    def test_the_four_cases(self):
        self.assertEqual(chk_inventory(self.T, scratch_dir()), [])

    def test_the_refusal_names_each_side_and_gives_both_list_hashes(self):
        scratch = scratch_dir()
        pack, inv = make_mini_files(scratch)
        doc = mini()
        rows(doc)[0]["payload"]["fresh"] = 1
        del rows(doc)[1]["payload"]["note"]
        bad = os.path.join(scratch, "bad.json")
        write(bad, tool_json(doc))
        table = os.path.join(scratch, "t.txt")
        write(table, "")
        with self.assertRaises(self.T.Refusal) as cm:
            self.T.run(bad, table, inv, os.path.join(scratch, "o"))
        msg = str(cm.exception)
        self.assertIn("EXTRA 1", msg)
        self.assertIn("CREATE-ACTOR payload.fresh", msg)
        self.assertIn("MISSING 1", msg)
        self.assertIn("CREATE-SPACE payload.note", msg)
        self.assertRegex(msg, r"pack list sha256 [0-9a-f]{64}, inventory list sha256 [0-9a-f]{64}")

    def test_the_mini_inventory_holds_13_paths_counted_by_hand(self):
        self.assertEqual(len(my_paths(rows(mini()))), 13)
        scratch = scratch_dir()
        pack, inv = make_mini_files(scratch)
        self.assertEqual(len(self.T.read_inventory(inv)[1]), 13)
        table = os.path.join(scratch, "t.txt")
        write(table, "R1 IF object is A1 THEN DROP payload.n\n")
        text, s = self.T.run(pack, table, inv, os.path.join(scratch, "o"))
        self.assertEqual((s["rows_in"], s["rows_changed"]), (5, 1))

    def test_a_file_that_is_not_the_census_refuses(self):
        scratch = scratch_dir()
        junk = os.path.join(scratch, "junk.tsv")
        write(junk, "hello\nworld\n")
        with self.assertRaises(self.T.Refusal):
            self.T.read_inventory(junk)


class TestT8TheCommandAndTheFences(unittest.TestCase):
    T = load_tool(TOOL_DIR)

    def test_the_tool_never_writes_src_and_never_the_pack_in_place(self):
        scratch = scratch_dir()
        table = os.path.join(scratch, "t.txt")
        write(table, "")
        inside = os.path.join(REPO, "src", "awigos", "t1_never_written_here")
        with self.assertRaises(self.T.Refusal):
            self.T.run(PACK, table, INVENTORY, inside)
        self.assertFalse(os.path.exists(inside))
        same = os.path.join(scratch, "inplace")
        write(os.path.join(same, "pack-out.json"), read(PACK))
        before = read(os.path.join(same, "pack-out.json"))
        with self.assertRaises(self.T.Refusal):
            self.T.run(os.path.join(same, "pack-out.json"), table, INVENTORY, same)
        self.assertEqual(read(os.path.join(same, "pack-out.json")), before)

    def cli(self, *args, env_out=None):
        env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
        env.pop("AWIGOS_EVIDENCE_OUT", None)
        if env_out:
            env["AWIGOS_EVIDENCE_OUT"] = env_out
        return subprocess.run([sys.executable, "-B", os.path.join(TOOL_DIR, "translate.py")] + list(args), capture_output=True, text=True, env=env, timeout=120)

    def test_the_command_exits_0_on_a_run_and_2_on_a_refusal_and_defaults_to_the_scratch_folder(self):
        scratch = scratch_dir()
        table = os.path.join(scratch, "t.txt")
        write(table, "R1 IF action is CREATE-ACTOR THEN SET payload.q WITH 1\n")
        res = self.cli("--pack", PACK, "--table", table, "--inventory", INVENTORY, env_out=scratch)
        self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
        self.assertIn("rows in 276, out 276", res.stdout)
        self.assertTrue(os.path.exists(os.path.join(scratch, "AWIGOS-REFOUND-T1-translate", "pack-out.json")))
        write(table, "R1 IF actor is PC_RUNTIME THEN SET payload.q WITH 1\nR2 IF action is CREATE-ACTOR THEN SET payload.q WITH 2\n")
        res2 = self.cli("--pack", PACK, "--table", table, "--inventory", INVENTORY, "--out", os.path.join(scratch, "refused"))
        self.assertEqual(res2.returncode, 2, res2.stdout + res2.stderr)
        self.assertTrue(res2.stdout.startswith("REFUSED:"))
        self.assertFalse(os.path.exists(os.path.join(scratch, "refused")))
        write(table, "R1 IF actor is PC_RUNTIME THEN FLY payload.q\n")
        res3 = self.cli("--pack", PACK, "--table", table, "--inventory", INVENTORY, "--out", os.path.join(scratch, "refused3"))
        self.assertEqual(res3.returncode, 2)
        self.assertIn("table line 1", res3.stdout)


# --------------------------------------------------------------------------------------------------------------------------------- the line index over the real pack (AWIG-DS1 part 1)

def ref_kept(T, lines, row):
    """THE REFERENCE LOOP of today (every line tested on a row), written here and not in the tool."""
    return [ln.id for ln in lines if T.rule_table.condition_holds(ln, row)]


def table_from_the_pack(rows_):
    """A table made from the real pack's own rows: for each (action, object) pair two shapes of line, for each action one, and two lines with no equality that can be filed."""
    pairs = sorted(set((r.get("action"), r.get("object")) for r in rows_ if isinstance(r.get("action"), str) and isinstance(r.get("object"), str) and re.match(r"[A-Z0-9-]+$", r["action"])))
    out = []
    for k, (a, o) in enumerate(pairs):
        q = '"%s"' % o.replace("\\", "\\\\").replace('"', '\\"')
        out.append("P%d IF action is %s AND object is %s THEN SET payload.ds1_a%d WITH 1" % (k, a, q, k))
        out.append("Q%d IF object is %s AND NOT action is %s THEN SET payload.ds1_b%d WITH 1" % (k, q, a, k))
    for k, a in enumerate(sorted(set(a for a, _o in pairs))):
        out.append("A%d IF action is %s THEN SET payload.ds1_c%d WITH 1" % (k, a, k))
    out.append("ZH IF object has A THEN SET payload.ds1_h WITH 1")
    out.append("ZN IF NOT action is CREATE-OP THEN SET payload.ds1_n WITH 1")
    return "\n".join(out) + "\n"


class TestT10TheLineIndexOverTheRealPack(unittest.TestCase):
    T = load_tool(TOOL_DIR)

    @classmethod
    def setUpClass(cls):
        cls.doc = json.loads(read(PACK).decode("utf-8"))
        cls.rows = rows(cls.doc)
        cls.table = table_from_the_pack(cls.rows)
        cls.lines = parse(cls.T, cls.table)

    def test_for_every_row_of_the_real_pack_the_index_keeps_the_lines_the_reference_loop_keeps_in_the_same_order(self):
        got = self.T.lines_holding(self.lines)
        bad = [(i, r.get("action"), r.get("object")) for i, r in enumerate(self.rows, 1) if [ln.id for ln in got(r)] != ref_kept(self.T, self.lines, r)]
        self.assertEqual(bad, [])
        self.assertEqual(len(self.rows), 276)
        self.assertTrue(sum(len(ref_kept(self.T, self.lines, r)) for r in self.rows) > len(self.rows))              # the compare is not vacuous

    def test_the_index_tests_far_fewer_pairs_than_rows_times_lines(self):
        T = load_tool(TOOL_DIR)
        calls = []
        real = T.rule_table.condition_holds
        T.rule_table.condition_holds = lambda ln, row: (calls.append(1), real(ln, row))[1]
        got = T.lines_holding(parse(T, self.table))
        for r in self.rows:
            got(r)
        self.assertTrue(len(calls) * 10 < len(self.rows) * len(self.lines), (len(calls), len(self.rows), len(self.lines)))

    def test_the_whole_translate_over_the_real_pack_is_byte_equal_to_the_same_tool_run_by_the_reference_loop(self):
        P = load_tool(TOOL_DIR)
        P.lines_holding = lambda lines: (lambda row: [ln for ln in lines if P.rule_table.condition_holds(ln, row)])
        a_doc, a_tr = self.T.translate(self.doc, self.lines)
        b_doc, b_tr = P.translate(self.doc, parse(P, self.table))
        self.assertEqual(self.T.dump_pack(a_doc), P.dump_pack(b_doc))
        self.assertEqual(self.T.trail_bytes(a_tr), P.trail_bytes(b_tr))

    def test_a_real_table_and_pack_named_by_two_environment_variables_keep_the_same_lines_on_every_row(self):
        table, pack = os.environ.get("AWIG_DS1_COMBINED_TABLE"), os.environ.get("AWIG_DS1_PACK_COPY")
        if not table or not pack:
            self.skipTest("the two environment variables AWIG_DS1_COMBINED_TABLE and AWIG_DS1_PACK_COPY are not set")
        lines = parse(self.T, read(table).decode("utf-8"))
        got = self.T.lines_holding(lines)
        bad = [i for i, r in enumerate(rows(json.loads(read(pack).decode("utf-8"))), 1) if [ln.id for ln in got(r)] != ref_kept(self.T, lines, r)]
        self.assertEqual(bad, [])



# --------------------------------------------------------------------------------------------------------------------------------- the plants

# plant number -> (the live-source term, what it is replaced by). Each term occurs once in its file (T0 asserts it).
PLANT_TERMS = {
    1: ("        for msg in rule_table.conflicts(m):\n", "        for msg in []:\n"),
    2: ("    if a != b:\n", "    if False:\n"),
    3: ("    pack_out = dump_pack(new_doc)\n", "    new_doc[\"trail\"] = trail[1:]\n    pack_out = dump_pack(new_doc)\n"),
    4: ("    lines.sort(key=lambda l: natural_key(l.id))\n", "    lines.sort(key=lambda l: __import__(\"random\").random())\n"),
    5: ("            kept.append(row)\n", "            if matched_by_row[i]:\n                kept.append(row)\n"),
}
PLANT_FILE = {1: "translate.py", 2: "translate.py", 3: "translate.py", 4: "rule_table.py", 5: "translate.py"}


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


class TestT9Plants(unittest.TestCase):
    def test_plant_1_the_conflict_check_removed_lets_two_writers_through(self):
        P = make_plant(1)
        self.assertEqual(len(chk_conflict(P)), len(CONFLICT_TABLES))              # none of the four conflicts is refused
        self.assertEqual(chk_conflict(load_tool(TOOL_DIR)), [])

    def test_plant_2_the_inventory_comparison_always_true_lets_the_extra_key_through(self):
        P = make_plant(2)
        fails = chk_inventory(P, scratch_dir())
        self.assertTrue(any("extra payload key was NOT refused" in x for x in fails), fails)
        self.assertTrue(any("one path absent was NOT refused" in x for x in fails), fails)

    def test_plant_3_the_trail_written_inside_the_output_pack_is_not_born_clean(self):
        P = make_plant(3)
        fails = chk_born_clean(P, scratch_dir())
        self.assertTrue(any("row hash" in x for x in fails), fails)
        self.assertTrue(any("keys nothing in the table wrote" in x for x in fails), fails)

    def test_plant_4_the_order_of_the_lines_made_random_reds_the_determinism_case(self):
        P = make_plant(4)
        fails = chk_determinism(P, scratch_dir())
        self.assertTrue(fails and "different" in fails[0], fails)

    def test_plant_5_an_unmatched_row_dropped_reds_the_identity_case(self):
        P = make_plant(5)
        fails = chk_identity(P, scratch_dir())
        self.assertTrue(any("byte for byte" in x for x in fails), fails)
        self.assertTrue(any("rows_out" in x for x in fails), fails)


if __name__ == "__main__":
    unittest.main()
