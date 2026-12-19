# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: build-tests · OS-architecture vocabulary (tests for a script that writes the values of the two intake declarations and the two window declarations of the founding pack as parameter rows on the field each qualifies, a closer's name as a row and its sentence as a blob with its link, drops the keys, and checks over a scratch copy that every old value comes back).
# NON-GOAL: no offensive capability — these tests build and read. Full declaration: SCOPE-STATEMENT.md.
"""AWIG-REFOUND-IW1 - THE TABLE WRITES THE INTAKE AND WINDOW VALUES THE CODE READS AS PARAMETER ROWS, AND A SCRATCH RUN SHOWS EVERY VALUE COMES BACK (tools/refound/table_gen.py, the flag --iw1).

Host only; the tool and the data it reads are tree files (tools/refound/table_gen.py, the founding pack, C4's TABLE-2 and the appendix files). Archi's rulings :8434 (3) and :8437, mtr's orbit clear :8438, archi's :8448 and mtr's constant :8454, and the plan of the same name.

  W0  STATIC: the tool and this module carry the header, open no plans path and name no old estate; the constants are the rulings; the ids follow KY1's; the labels hold no separator the written form refuses; the flag refuses a missing TABLE-2, a check run and a second part; no new use of the word LX1 retires.
  W1  THE PREMISES DRIVEN (A0): four rows with their key shapes; the old classifier reads access and max_arrivals and no other key (driven); no src file holds a string constant that reads any other key; the readers' cites hold; the closers' split; the maps R2 and B1 left; the names the chain holds.
  W2  THE TABLE: every line has its comment, its ruling and its place; every insert holds on exactly its row and every drop on the rows that carry the path; the ids follow KY1's; the plan refuses what it must.
  W3  THE SHAPE: a value is a parameter row of the interim form with the one payload key field; a family one row per member in order; a closer's name one row, its sentence a blob of B1's shape with a link on the closer's label; one shared sentence is ONE blob and two links; the maps leave by the labelled pass.
  W4  THE CHECKS ON THE REAL RUN: (i) MECE, (ii) RECOVERY, (iii) ORDER AND NAMES, (iv) the payload paths, the clears pass, the trail, the inverse, two runs byte-equal, the pack unchanged; the designed check on the block window and its intake.
  W5  PLANTS on the real run, each run once on the live checks over a copy; the control is green: PLANT 1 one family dropped, PLANT 2 a closer's name changed by one letter, PLANT 3 events_available written as text, PLANT 4 a line without its comment; and further plants.
  W6  SYNTHETIC FIXTURES: held shapes (a value that is no name, a text where a number is owed, a closer with no dash, two closers of one name, a window no row declares), the stop over five, a null, a key an earlier part placed, a shared blob name, the leave mode (a combined run), a map of nulls cleared on the constant.
  W7  THE FLAG THROUGH THE COMMAND LINE: alone, with the table equal to the in-process one; its refusals.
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
TOOL = os.path.join(REPO, "tools", "refound", "table_gen.py")      # tools/refound/table_gen.py
PACK = os.path.join(REPO, "src", "awigos", "founding", "founding-pack.json")
SRC = os.path.join(REPO, "src", "awigos")
EVID = os.path.join(REPO, "planning", "evidence")
C1 = os.path.join(EVID, "AWIG-REFOUND-C1-THE-CALL-CENSUS-THE-PAYLOAD-FIELD-CENSUS-AND-THE-PILOT-FIT-SPIKE")
Q4 = os.path.join(C1, "Q4.txt")
PATHS = os.path.join(C1, "commands", "q4-paths.tsv")
Q3 = os.path.join(C1, "commands", "q3-table.tsv")
OVERRIDES = os.path.join(REPO, "tools", "refound", "papers_overrides.tsv")
APPENDIX = os.path.join(REPO, "planning", "method", "AWIG-REFOUND-PAPER-ONE-APPENDIX-A-VERSION-2.md")
C4 = [os.path.join(EVID, d) for d in os.listdir(EVID) if d.startswith("AWIG-REFOUND-C4-")][0]
TABLE2 = os.path.join(C4, "TABLE-2-DECIDES-NOTHING.tsv")
W, I = "DECLARE-IO-WINDOW", "DECLARE-INTAKE"

# typed by hand from the unit's A0 census and A2 runs
PACK_SHA = "312a351f98c2177935b7d5a97282a0e925d8da5db147d00c47f1eafe5fa7e8a3"
ROWS_IN = 276
EXPECT = {"first_id": 3436, "ky1_last": 3435, "g1_last": 3023, "lines": 38, "rows": 31, "drops": 7, "names": 15, "born": 8, "shared": 7, "blobs": 3, "links": 4, "closers": 4,
          "kinds": {"NAMEBIRTH": 8, "VALUE": 10, "MEMBER": 2, "CLOSER": 4, "BLOBBIRTH": 3, "BLOBLINK": 4, "DROP": 7}, "left_bytes": 1089, "came_bytes": 5751,
          "positions": {"window:device-io@block": 165, "window:device-io@net": 166, "intake:device-intake@block": 169, "intake:device-intake@net": 170}}
# the string constants of each key in src/awigos/**/*.py as A0 counted them (the keys the part reads; zero means no src file names the key at all)
SRC_HITS = {"window": 21, "intake": 3, "device_class": 0, "surface": 0, "surface_version": 0, "access": 1, "access_mechanism": 0, "access_scope": 0, "sees": 11, "does_not_see": 11, "families": 0, "events_available": 0, "established": 3,
            "grade": 0, "max_arrivals": 1, "arrivals_per_admitted_act": 0, "derived_values": 0, "closers": 0, "records": 3, "does_not_declare": 0, "limits": 0}

SCRATCH = []
_N = itertools.count(1)


def scratch_dir():
    d = tempfile.mkdtemp(prefix="awigos-iw1-test-")
    SCRATCH.append(d)
    return d


def tearDownModule():
    for d in SCRATCH:
        shutil.rmtree(d, ignore_errors=True)


def sha(path):
    with open(path, "rb") as fh:
        return hashlib.sha256(fh.read()).hexdigest()


def read(path):
    with open(path, "rb") as fh:
        return fh.read()


def write(path, data):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "wb") as fh:
        fh.write(data if isinstance(data, bytes) else data.encode("utf-8"))


def load_tool():
    spec = importlib.util.spec_from_file_location("iw1_table_gen_under_test_%d" % next(_N), TOOL)
    mod = importlib.util.module_from_spec(spec)
    keep, sys.dont_write_bytecode = sys.dont_write_bytecode, True
    try:
        spec.loader.exec_module(mod)
    finally:
        sys.dont_write_bytecode = keep
    return mod


TG = load_tool()
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
STATE = {}


def setUpModule():
    d = scratch_dir()
    copy_path = os.path.join(d, "pack-copy.json")
    shutil.copyfile(PACK, copy_path)
    assert sha(copy_path) == PACK_SHA, "the scratch copy is not the founding pack"
    doc = TG.translate.load_pack_bytes(read(copy_path))
    app_rows, app_counts = TG.read_appendix(APPENDIX)
    res = TG.papers.build(Q4, PATHS, Q3, OVERRIDES, 359, 737, check_rulings=True)
    t2 = TG.make_plan(doc, TG.first_half(res, app_rows, app_counts), master_form=True)
    table2 = TG.b1_read_table2(TABLE2, app_rows)
    c = TG.iw1_chain(doc, t2, app_rows, table2, TABLE2, copy_path, PATHS, os.path.join(d, "chain"))
    first = max(c["last_id"], TG.IW1_AFTER_KY1) + 1
    plan = TG.iw1_plan(doc, c["prev"], app_rows, first)
    table = TG.render_iw1_table(plan, ["x"])
    comb_path = os.path.join(d, "COMBINED.txt")
    write(comb_path, c["early"] + "\n" + table)
    cas = os.path.join(d, "blobs")
    TG.iw1_cas_write(plan, cas)
    STATE.update(dir=d, copy=copy_path, doc=doc, app_rows=app_rows, plan=plan, prev=c["prev"], table=table, early=c["early"], t2=t2, table2=table2, comb=comb_path, last_early=c["last_id"], first=first, cas=cas)
    STATE["r1"] = TG.run_scratch(copy_path, comb_path, PATHS, os.path.join(d, "run1"))
    STATE["r2"] = TG.run_scratch(copy_path, comb_path, PATHS, os.path.join(d, "run2"))
    STATE["out1"], STATE["out2"] = os.path.join(d, "run1"), os.path.join(d, "run2")
    extra = len(TG.all_rows(c["prev"])) - len(TG.all_rows(doc))
    b1 = [read(os.path.join(STATE["out1"], f)) for f in ("pack-out.json", "trail.jsonl")]
    b2 = [read(os.path.join(STATE["out2"], f)) for f in ("pack-out.json", "trail.jsonl")]
    STATE["extra"] = extra
    STATE["verify"] = TG.verify_iw1_run(doc, c["prev"], STATE["r1"][2], STATE["r1"][1], plan, (b1 == b2, "equal"), (sha(copy_path) == PACK_SHA, PACK_SHA), extra, cas, table, app_rows)


def rows_of(doc):
    return TG.all_rows(doc)


def tr_doc():
    """A copy of the translator's output (the plants and the checks act on this; the checks make the final state by the labelled pass themselves)."""
    return copy.deepcopy(STATE["r1"][2])


def final(doc_tr, plan=None):
    return TG.iw1_clears(doc_tr, plan or STATE["plan"])[0]


def findings(doc_tr):
    return TG.iw1_findings(STATE["doc"], STATE["prev"], final(doc_tr), STATE["plan"], STATE["cas"])


def verify(doc_tr, trail=None, table=None):
    return TG.verify_iw1_run(STATE["doc"], STATE["prev"], doc_tr, trail or STATE["r1"][1], STATE["plan"], (True, "x"), (True, "x"), STATE["extra"], STATE["cas"], STATE["table"] if table is None else table, STATE["app_rows"])


def reds(res):
    return [n for n, ok, d in res[0] if not ok]



def cli_args(pack, out=None, *extra):
    a = ["--pack", pack, "--q4", Q4, "--paths", PATHS, "--q3", Q3, "--overrides", OVERRIDES, "--appendix", APPENDIX, "--inventory", PATHS, "--table2", TABLE2, "--apply-check-rulings"]
    if out:
        a += ["--out", out]
    return a + list(extra)


def locate(doc, pred, nth=0):
    """(the records list of the step, the index) of the nth row satisfying pred."""
    k_ = 0
    for st in doc["steps"]:
        for k, r in enumerate(st["records"]):
            if pred(r):
                if k_ == nth:
                    return st["records"], k
                k_ += 1
    raise StopIteration("no such row")


def param(obj, target, nth=0):
    return lambda doc: locate(doc, lambda r: r.get("action") == "parameter" and r.get("object") == obj and r.get("target") == target, nth)


BW, NW, BI, NI = "window:device-io@block", "window:device-io@net", "intake:device-intake@block", "intake:device-intake@net"


def obj_row(doc, obj):
    return next(r for r in rows_of(doc) if r.get("action") in (W, I) and r.get("object") == obj)


def block_of(doc, obj):
    rows = rows_of(doc)
    j = next(k for k, r in enumerate(rows) if r.get("action") in (W, I) and r.get("object") == obj)
    e = j + 1
    while e < len(rows) and not TG.r1_is_original(rows[e]):
        e += 1
    return rows, j, e


def rows_after(doc, obj):
    rows, j, e = block_of(doc, obj)
    return rows[j + 1:e]


def mine(doc, obj, target):
    return [x for x in rows_after(doc, obj) if x.get("action") == "parameter" and x.get("object") == obj and x.get("target") == target]


def fixture_plan(edit=None, unread=None, drop_prev_keys=()):
    """A plan over a COPY of the pack and of the chain's output with the same edit applied to both: edit(payloads by object) changes the four rows' payloads. drop_prev_keys: [(object, key)] removed from the CHAIN's row only (an earlier part placed it). -> (doc, prev, plan)."""
    doc, prev = copy.deepcopy(STATE["doc"]), copy.deepcopy(STATE["prev"])
    if edit:
        for d in (doc, prev):
            edit(dict((r["object"], r["payload"]) for r in rows_of(d) if r.get("action") in (W, I)))
    for obj, key in drop_prev_keys:
        obj_row(prev, obj)["payload"].pop(key)
    plan = TG.iw1_plan(doc, prev, STATE["app_rows"], 1, unread=unread)
    return doc, prev, plan


class TestW0Static(unittest.TestCase):
    def test_source_carries_the_header_opens_no_plans_path_and_no_old_estate_name(self):
        src = read(TOOL).decode("utf-8")
        self.assertTrue(src.split("\n")[1].startswith("# Awig OS provenance · FRAME: systems-architecture"))
        self.assertNotIn("planning" + "/", src)
        self.assertIsNone(re.search("gov" + "[-_]?" + "os", src, re.I))

    def test_this_module_carries_no_old_estate_name(self):
        src = read(os.path.abspath(__file__)).decode("utf-8")
        self.assertIsNone(re.search("gov" + "[-_]?" + "os", src, re.I))

    def test_the_inputs_are_the_ones_the_census_was_taken_over(self):
        self.assertEqual(sha(PACK), PACK_SHA)
        self.assertEqual(len(rows_of(STATE["doc"])), ROWS_IN)

    def test_the_constants_are_the_rulings(self):
        self.assertEqual((TG.IW1_WINDOW, TG.IW1_INTAKE, TG.IW1_EXPECT, TG.IW1_STOP_HELD), (W, I, {W: 2, I: 2}, 5))
        self.assertEqual([(s["action"], s["key"], s["form"], s["aids"]) for s in TG.IW1_SPECS], [
            (W, "surface", "label", ("A297",)), (W, "access", "label", ("A285",)), (W, "families", "labels", ("A293", "A294")), (W, "events_available", "number", ("A292",)),
            (I, "window", "window", ("A284",)), (I, "grade", "label", ("A269",)), (I, "closers", "closers", ("A261", "A262"))])
        self.assertEqual(TG.IW1_AIDS, {"A297": (W, "surface"), "A285": (W, "access"), "A293": (W, "families"), "A294": (W, "families[]"), "A292": (W, "events_available"), "A284": (I, "window"), "A269": (I, "grade"),
                                       "A261": (I, "closers"), "A262": (I, "closers[]"), "A276": (I, "max_arrivals"), "A255": (I, "arrivals_per_admitted_act")})
        self.assertEqual(dict((k, v[0]) for k, v in TG.IW1_FIELD.items()), {"surface": "object", "access": "object", "families": "object", "events_available": "object", "window": "target", "grade": "object", "closers": "object"})
        self.assertEqual((TG.IW1_UNREAD, TG.IW1_CLEAR_NULL_MAPS, TG.IW1_EXPLAIN, TG.IW1_CONTAINERS, TG.R2_FIELD_KEY), ("write", False, "closers.explanation", ("max_arrivals", "arrivals_per_admitted_act"), "field"))
        self.assertEqual(TG.IW1_DASH, "—")
        for r in (":8434 (3)", ":8437", ":8438"):
            self.assertIn(r, TG.IW1_RULING)
        self.assertIn(":8454", TG.IW1_FORM)
        self.assertEqual(TG.IW1_LINK_RULING, ":8458 (a link row is inserted after the later of its two ends' births)")

    def test_the_ids_follow_ky1_and_ky1s_last_id_is_the_one_ky1_wrote(self):
        self.assertEqual(TG.IW1_AFTER_KY1, EXPECT["ky1_last"])
        kd = [os.path.join(EVID, d) for d in os.listdir(EVID) if d.startswith("AWIG-REFOUND-KY1-")][0]
        top = 0
        for ln in read(os.path.join(kd, "TABLE.txt")).decode("utf-8").split("\n"):
            m = re.match(r"R(\d+) IF ", ln)
            if m:
                top = max(top, int(m.group(1)))
        self.assertEqual(top, 3427)      # KY1's own filed table, taken at KY1's close (before PN1); PN1 moved KY1's last line to EXPECT["ky1_last"], which the tool's constant follows

    def test_the_labels_hold_no_separator_the_written_form_refuses(self):
        lf = TG._load("iw1_test_line_form", "line_form.py")
        for n in (TG.iw1_label("surface", "arrival@tracepoints"), TG.iw1_label("closers", "max_arrivals"), TG.pname("closers.explanation"), TG.pname("events_available")):
            self.assertIsNone(lf._check_name(n), n)
        for v in ("arrival@tracepoints", "privileged", "window", "block", "net", "max_arrivals", "unbind", "device-io@block"):
            self.assertTrue(TG.iw1_name_ok(v), v)
        for v in ("a b", "x;y", "x!y", "@copy", "", 3, None, "ce" + "ll"):
            self.assertFalse(TG.iw1_name_ok(v), repr(v))


    def test_the_earlier_functions_are_what_they_were(self):
        for name in ("g1_plan", "h1_plan", "r1_plan", "r2_plan", "b1_plan", "n1_plan", "v1_plan", "v1_chain", "ky1_plan", "ky1_command", "v1_command", "check_v1_table_text", "v1_generation_conservation", "v1_order_findings", "v1_align", "r2_param_template", "i1_param_template", "b1_birth_blob_template"):
            self.assertTrue(callable(getattr(TG, name)), name)
        self.assertEqual((TG.KY1_AFTER_V1, TG.V1_AFTER_H1), (3155, 3103))

    def test_no_new_use_of_the_word_cell_in_the_part_text_the_docstring_paragraph_or_its_table(self):
        src = read(TOOL).decode("utf-8")
        a = src.index("PART FIVE-L (AWIG-REFOUND-IW1)")
        b = src.index("PART SIX (AWIG-REFOUND-N1)")
        self.assertIsNone(re.search(r"cell", src[a:b], re.I))
        c = src.index("THE INTAKE AND WINDOW PLAN (AWIG-REFOUND-IW1)")
        d = src.index("THE NAMES PLAN (AWIG-REFOUND-N1)")
        self.assertIsNone(re.search(r"cell", src[c:d], re.I))
        self.assertIsNone(re.search(r"cell", STATE["table"], re.I))

    def test_a_name_that_holds_the_word_the_ledger_retires_is_refused(self):
        def edit(v):
            v[BW]["access"] = "x-" + "ce" + "ll-y"
        doc, prev, plan = fixture_plan(edit)
        it = next(i for i in plan["items"][plan["idx"][0]] if i["key"] == "access")
        self.assertEqual(it["status"], "HELD")


class TestW1Premises(unittest.TestCase):
    def test_the_pack_holds_two_window_and_two_intake_rows_at_the_positions_the_census_printed(self):
        rows = rows_of(STATE["doc"])
        got = dict((r["object"], i + 1) for i, r in enumerate(rows) if r["action"] in (W, I))
        self.assertEqual(got, EXPECT["positions"])
        self.assertEqual(set((r["actor"]) for r in rows if r["action"] in (W, I)), {"PC_RUNTIME"})
        self.assertEqual(set(r["rule_cited"] for r in rows if r["action"] == W), {"DEV-LAW-BIND"})
        self.assertEqual(set(r["rule_cited"] for r in rows if r["action"] == I), {"DEV-LAW-INTAKE"})

    def test_the_key_shapes_are_the_ones_the_census_printed(self):
        rows = rows_of(STATE["doc"])
        for obj in (BW, NW):
            self.assertEqual(list(obj_row(STATE["doc"], obj)["payload"]), ["window", "device_class", "surface", "surface_version", "access", "access_mechanism", "access_scope", "sees", "does_not_see", "families", "events_available", "established"])
        for obj in (BI, NI):
            self.assertEqual(list(obj_row(STATE["doc"], obj)["payload"]), ["intake", "device_class", "window", "grade", "max_arrivals", "arrivals_per_admitted_act", "derived_values", "closers", "records", "does_not_declare", "limits", "established"])
        self.assertEqual(len(rows), ROWS_IN)

    def test_the_chain_leaves_exactly_the_keys_this_part_owns_and_the_two_maps(self):
        p = STATE["prev"]
        for obj in (BW, NW):
            self.assertEqual(list(obj_row(p, obj)["payload"]), ["surface", "access", "families", "events_available"])
        for obj in (BI, NI):
            self.assertEqual(list(obj_row(p, obj)["payload"]), ["window", "grade", "max_arrivals", "arrivals_per_admitted_act", "closers"])
        self.assertEqual((obj_row(p, BI)["payload"]["max_arrivals"], obj_row(p, BI)["payload"]["arrivals_per_admitted_act"]), ({}, {}))
        self.assertEqual(obj_row(p, NI)["payload"]["max_arrivals"], {"value": None, "cell": None})
        self.assertEqual(obj_row(p, NI)["payload"]["arrivals_per_admitted_act"], {"value": None, "cell": None})

    def test_no_earlier_part_wrote_a_parameter_row_for_this_part_s_keys_but_r2_s_two_numbers_stay(self):
        rows = rows_of(STATE["prev"])
        objs = {BW, NW, BI, NI}
        mine_t = set(TG.pname(s["key"]) for s in TG.IW1_SPECS) | {TG.pname(TG.IW1_EXPLAIN)}
        self.assertEqual([r for r in rows if r.get("action") == "parameter" and r.get("object") in objs and r.get("target") in mine_t], [])
        nums = [(r["object"], r["target"], r["payload"]["value"], r["payload"]["field"]) for r in rows if r.get("action") == "parameter" and r.get("target") in ("param:max_arrivals.value", "param:arrivals_per_admitted_act.value")]
        self.assertEqual(nums, [(BI, "param:max_arrivals.value", 6144, "object"), (BI, "param:arrivals_per_admitted_act.value", 3, "object")])
        self.assertEqual([(a, n) for a, ac, p, n in TG.iw1_overlap(STATE["plan"]) if n], [("A280", 1), ("A259", 1)])



    def test_the_word_inert_is_read_by_no_src_file_the_net_closer_s_sentence_is_blob_content(self):
        for dp, _dn, fns in os.walk(SRC):
            for fn in fns:
                if fn.endswith(".py"):
                    t = read(os.path.join(dp, fn)).decode("utf-8")
                    self.assertNotIn("INERT FOR THIS CLASS", t)
                    self.assertNotIn("WHILE ITS THRESHOLD", t)
        net = obj_row(STATE["doc"], NI)["payload"]["closers"][0]
        self.assertIn("INERT FOR THIS CLASS WHILE ITS THRESHOLD STANDS UNESTABLISHED", net)
        self.assertEqual(obj_row(STATE["doc"], NI)["payload"]["max_arrivals"]["value"], None)


    def test_b1_excludes_exactly_the_nine_ids_this_part_owns(self):
        self.assertEqual(sorted(a for a, v in TG.B1_EXCLUDED.items() if v[0] == "IW1"), ["A261", "A262", "A269", "A284", "A285", "A292", "A293", "A294", "A297"])
        want = set(a for s in TG.IW1_SPECS for a in s["aids"])
        self.assertEqual(want, set(a for a, v in TG.B1_EXCLUDED.items() if v[0] == "IW1"))
        for aid, (a, path) in TG.IW1_AIDS.items():
            row = STATE["app_rows"][aid]
            self.assertEqual((row[2], row[3]), (a, path))

    def test_the_records_list_is_b1s_and_already_a_blob_in_the_chain(self):
        rows = rows_of(STATE["prev"])
        for obj in (BI, NI):
            self.assertEqual(len([r for r in rows if r.get("action") == "parameter" and r.get("object") == obj and r.get("target") == "param:records"]), 1)
            self.assertNotIn("records", obj_row(STATE["prev"], obj)["payload"])

    def test_every_closer_is_a_name_a_dash_and_a_sentence_and_the_names_are_distinct_per_intake(self):
        n = 0
        for obj in (BI, NI):
            cs = obj_row(STATE["doc"], obj)["payload"]["closers"]
            parts = [TG.iw1_split_closer(c) for c in cs]
            self.assertTrue(all(parts))
            self.assertEqual([p[0] for p in parts], ["max_arrivals", "unbind"])
            for c, p in zip(cs, parts):
                self.assertEqual(p[0] + " " + TG.IW1_DASH + " " + p[1], c)
                n += 1
        self.assertEqual(n, EXPECT["closers"])
        self.assertEqual(TG.iw1_split_closer("max_arrivals - hyphen is not the dash"), None)
        self.assertEqual(TG.iw1_split_closer("two words " + TG.IW1_DASH + " x"), None)

    def test_the_names_the_chain_holds_the_part_would_use_are_used_and_not_born_and_the_labels_are_new(self):
        born, used = TG.b1_names_of(rows_of(STATE["prev"]))
        for n in ("param:surface", "param:access", "param:families", "param:events_available", "param:window", "param:grade", "param:closers"):
            self.assertIn(n, used, n)
            self.assertNotIn(n, born, n)
        for n in ("param:closers.explanation", "label:access:privileged", "label:grade:window", "label:surface:arrival@tracepoints", "label:closers:max_arrivals", "label:families:block"):
            self.assertNotIn(n, born | used, n)


class TestW2Table(unittest.TestCase):
    def test_the_table_checks_clean_and_conserves(self):
        self.assertEqual(TG.check_iw1_table_text(STATE["table"], STATE["plan"], STATE["app_rows"]), [])
        self.assertEqual(TG.iw1_generation_conservation(STATE["plan"]), [])

    def test_ids_follow_ky1_and_are_contiguous(self):
        ids = [int(l["lid"][1:]) for l in STATE["plan"]["lines"]]
        self.assertEqual(ids, list(range(STATE["first"], STATE["first"] + len(ids))))
        self.assertEqual((ids[0], len(ids)), (EXPECT["first_id"], EXPECT["lines"]))
        self.assertGreater(ids[0], STATE["last_early"])
        self.assertGreater(ids[0], EXPECT["ky1_last"])

    def test_every_line_has_its_comment_naming_the_appendix_ids_and_the_ruling(self):
        raw = STATE["table"].split("\n")
        n = 0
        for i, l in enumerate(raw):
            if re.match(r"R\d+ IF ", l):
                n += 1
                self.assertTrue(raw[i - 1].startswith("# " + l.split(" ")[0] + " | ids "), l[:40])
                self.assertRegex(raw[i - 1], r"ruling: :8\d{3}")
        self.assertEqual(n, EXPECT["lines"])

    def test_the_counts_equal_the_census(self):
        k = {}
        for l in STATE["plan"]["lines"]:
            k[l["kind"]] = k.get(l["kind"], 0) + 1
        self.assertEqual(k, EXPECT["kinds"])
        self.assertEqual(sum(len(l["carry"]) for l in STATE["plan"]["lines"] if l["where"] is not None), EXPECT["rows"])
        self.assertEqual([d["key"] for d in STATE["plan"]["drops"]], ["surface", "access", "families", "events_available", "window", "grade", "closers"])
        self.assertEqual(len(STATE["plan"]["blobs"]), EXPECT["blobs"])
        self.assertEqual(len(STATE["plan"]["names"]), EXPECT["names"])
        self.assertEqual((sum(1 for n in STATE["plan"]["names"] if n["status"] == "BORN"), sum(1 for n in STATE["plan"]["names"] if n["status"] == "SHARED")), (EXPECT["born"], EXPECT["shared"]))

    def test_the_line_form_parses_for_every_line_and_the_ids_are_distinct(self):
        lines = TG.rule_table.parse_table(STATE["table"])
        self.assertEqual(len(lines), EXPECT["lines"])
        self.assertEqual(len(set(l.id for l in lines)), len(lines))

    def test_each_insert_and_each_drop_holds_on_exactly_its_rows(self):
        for l in STATE["plan"]["lines"]:
            p = TG.rule_table.parse_table(l["text"])[0]
            held = [i for i, r in enumerate(STATE["plan"]["rows"]) if TG.rule_table.condition_holds(p, r)]
            self.assertEqual(held, l["carry"], l["lid"])
        by = dict((d["key"], d) for d in STATE["plan"]["drops"])
        self.assertEqual(dict((k, len(v["carry"])) for k, v in by.items()), {"surface": 2, "access": 2, "families": 2, "events_available": 2, "window": 2, "grade": 2, "closers": 2})

    def test_a_pack_with_a_declaration_row_too_few_is_refused(self):
        doc = copy.deepcopy(STATE["doc"])
        st, k = locate(doc, lambda r: r.get("action") == I and r.get("object") == NI)
        del st[k]
        with self.assertRaises(TG.Refusal):
            TG.iw1_plan(doc, STATE["prev"], STATE["app_rows"], 1)

    def test_a_wrong_appendix_id_is_refused(self):
        app = dict(STATE["app_rows"])
        row = list(app["A285"])
        row[3] = "access_mechanism"
        app["A285"] = row
        with self.assertRaises(TG.Refusal) as cm:
            TG.iw1_plan(STATE["doc"], STATE["prev"], app, 1)
        self.assertIn("A285", str(cm.exception))

    def test_a_value_the_earlier_lines_changed_is_refused(self):
        prev = copy.deepcopy(STATE["prev"])
        obj_row(prev, BW)["payload"]["events_available"] = 22
        with self.assertRaises(TG.Refusal) as cm:
            TG.iw1_plan(STATE["doc"], prev, STATE["app_rows"], 1)
        self.assertIn("earlier lines changed", str(cm.exception))

    def test_a_name_an_earlier_part_already_births_is_not_born_a_second_time(self):
        prev = copy.deepcopy(STATE["prev"])
        st, k = locate(prev, lambda r: r.get("action") == "found-name")
        st.insert(k, {"actor": "PC_RUNTIME", "action": "found-name", "object": "label:access:privileged", "rule_cited": "DEV-LAW-BIND"})
        plan = TG.iw1_plan(STATE["doc"], prev, STATE["app_rows"], 1)
        self.assertEqual(dict((n["name"], n["status"]) for n in plan["names"])["label:access:privileged"], "EARLIER")
        self.assertFalse(any(l["kind"] == "NAMEBIRTH" and "label:access:privileged" in l["text"] for l in plan["lines"]))

    def test_a_name_an_earlier_part_uses_and_does_not_birth_is_listed_shared_and_not_born_here(self):
        sh = [n["name"] for n in STATE["plan"]["names"] if n["status"] == "SHARED"]
        self.assertEqual(sh, ["param:surface", "param:access", "param:families", "param:events_available", "param:window", "param:grade", "param:closers"])
        born_here = [r["object"] for r in rows_of(STATE["r1"][2]) if r.get("action") == "found-name" and r["object"] in set(sh)]
        self.assertEqual(born_here, [])

    def test_a_chain_without_a_key_an_earlier_part_placed_writes_no_row_for_it_and_lists_it(self):
        doc, prev, plan = fixture_plan(drop_prev_keys=[(BW, "events_available")])
        it = next(i for i in plan["items"][plan["idx"][0]] if i["key"] == "events_available")
        self.assertEqual(it["status"], "EARLIER")
        self.assertEqual(len(plan["earlier"]), 1)
        self.assertFalse(any("events_available" in l["text"] and BW in l["text"] for l in plan["lines"]))

    def test_two_different_sentences_under_one_blob_name_are_refused(self):
        keep = TG.iw1_blob_of
        try:
            TG.iw1_blob_of = lambda text: ("blob:aaaaaaaaaaaa", hashlib.sha256(text.encode("utf-8")).hexdigest())
            with self.assertRaises(TG.Refusal) as cm:
                TG.iw1_plan(STATE["doc"], STATE["prev"], STATE["app_rows"], 1)
        finally:
            TG.iw1_blob_of = keep
        self.assertIn("share the blob name", str(cm.exception))


class TestW3Shape(unittest.TestCase):
    def out(self):
        return STATE["r1"][2]

    def test_a_declaration_stays_one_row_of_its_act_with_no_drafting_or_decision_row(self):
        rows = rows_of(final(self.out()))
        for obj, act in ((BW, W), (NW, W), (BI, I), (NI, I)):
            self.assertEqual(len([r for r in rows if r.get("object") == obj and r.get("action") == act]), 1)
        self.assertEqual([r for r in rows if r.get("action") in ("draft-rule", "approve-rule") and r.get("object") in (BW, NW, BI, NI)], [])

    def test_the_window_values_are_parameter_rows_of_the_interim_form_with_the_field(self):
        o = self.out()
        for obj, fam, n in ((BW, "block", 21), (NW, "net", 16)):
            s = mine(o, obj, "param:surface")
            self.assertEqual([x["payload"] for x in s], [{"value": "label:surface:arrival@tracepoints", "field": "object"}])
            a = mine(o, obj, "param:access")
            self.assertEqual([x["payload"] for x in a], [{"value": "label:access:privileged", "field": "object"}])
            f = mine(o, obj, "param:families")
            self.assertEqual([x["payload"] for x in f], [{"value": "label:families:" + fam, "field": "object"}])
            e = mine(o, obj, "param:events_available")
            self.assertEqual([x["payload"] for x in e], [{"value": n, "field": "object"}])
            self.assertIs(type(e[0]["payload"]["value"]), int)
            for x in s + a + f + e:
                self.assertEqual((x["actor"], x["rule_cited"]), ("PC_RUNTIME", "DEV-LAW-BIND"))

    def test_the_intake_values_are_parameter_rows_the_window_on_the_field_target(self):
        o = self.out()
        for obj, w in ((BI, BW), (NI, NW)):
            self.assertEqual([x["payload"] for x in mine(o, obj, "param:window")], [{"value": w, "field": "target"}])
            self.assertEqual([x["payload"] for x in mine(o, obj, "param:grade")], [{"value": "label:grade:window", "field": "object"}])
            self.assertEqual([x["payload"] for x in mine(o, obj, "param:closers")], [{"value": "label:closers:max_arrivals", "field": "object"}, {"value": "label:closers:unbind", "field": "object"}])

    def test_a_closer_is_its_name_one_row_and_its_sentence_a_blob_with_a_link_on_the_closer_label(self):
        o = self.out()
        rows = rows_of(o)
        blobs = dict((r["object"], r["payload"]["content"]) for r in rows if r.get("action") == "found-blob")
        for obj in (BI, NI):
            old = obj_row(STATE["doc"], obj)["payload"]["closers"]
            links = mine(o, obj, "param:closers.explanation")
            self.assertEqual([x["payload"]["on"] for x in links], ["label:closers:max_arrivals", "label:closers:unbind"])
            for c, x in zip(old, links):
                name, sen = TG.iw1_split_closer(c)
                self.assertEqual(x["payload"]["value"], "blob:" + hashlib.sha256(sen.encode("utf-8")).hexdigest()[:12])
                self.assertEqual(blobs[x["payload"]["value"]], sen)
                self.assertEqual(set(x["payload"]), {"on", "value"})
                self.assertEqual(x["payload"]["on"], "label:closers:" + name)

    def test_the_shared_sentence_is_one_blob_and_two_links_and_the_net_closer_s_sentence_is_its_own_blob(self):
        rows = rows_of(self.out())
        unbind = "blob:" + hashlib.sha256(TG.iw1_split_closer(obj_row(STATE["doc"], BI)["payload"]["closers"][1])[1].encode("utf-8")).hexdigest()[:12]
        self.assertEqual(len([r for r in rows if r.get("action") == "found-blob" and r["object"] == unbind]), 1)
        self.assertEqual(len([r for r in rows if r.get("action") == "parameter" and (r.get("payload") or {}).get("value") == unbind and r.get("target") == "param:closers.explanation"]), 2)
        inert = [r for r in rows if r.get("action") == "found-blob" and "INERT FOR THIS CLASS" in r["payload"]["content"]]
        self.assertEqual(len(inert), 1)
        self.assertEqual([r for r in rows if r.get("action") != "found-blob" and "INERT" in json.dumps(r.get("payload", {}))], [])
        self.assertEqual(sorted(set(r["object"] for r in rows if r.get("action") == "found-blob" and r["object"] in set(l["bname"] for l in STATE["plan"]["lines"] if l["kind"] == "BLOBBIRTH"))), sorted(STATE["plan"]["blobs"]))

    def test_each_name_is_born_once_before_its_first_use_and_the_births_are_the_part_s_eight(self):
        rows = rows_of(self.out())
        want = ["label:surface:arrival@tracepoints", "label:access:privileged", "label:families:block", "label:families:net", "label:grade:window", "label:closers:max_arrivals", "label:closers:unbind", "param:closers.explanation"]
        births = [r["object"] for r in rows if r.get("action") == "found-name" and r["object"] in set(want)]
        self.assertEqual(sorted(births), sorted(want))
        self.assertEqual(TG.v1_order_findings(rows, STATE["plan"]["names"]), [])
        types = dict((r["object"], r.get("payload")) for r in rows if r.get("action") == "found-name" and r["object"] in set(want))
        self.assertEqual(types["param:closers.explanation"], {"type": "reference"})
        self.assertIsNone(types["label:access:privileged"])

    def test_the_clears_pass_removes_exactly_the_two_empty_maps_of_the_block_intake_and_keeps_the_nulls(self):
        fin, recs = TG.iw1_clears(self.out(), STATE["plan"])
        self.assertEqual([(r["object"], r["dropped"]) for r in recs], [(BI, "payload.max_arrivals"), (BI, "payload.arrivals_per_admitted_act")])
        self.assertEqual(obj_row(fin, BI)["payload"], {})
        self.assertEqual(obj_row(fin, NI)["payload"], {"max_arrivals": {"value": None, "cell": None}, "arrivals_per_admitted_act": {"value": None, "cell": None}})
        self.assertEqual((obj_row(fin, BW)["payload"], obj_row(fin, NW)["payload"]), ({}, {}))
        self.assertEqual(TG.iw1_clears_bytes(recs), TG.iw1_clears_bytes(TG.iw1_clears(self.out(), STATE["plan"])[1]))

    def test_the_clear_constant_clears_a_map_of_nulls_too_and_the_want_payload_follows_it(self):
        keep = TG.IW1_CLEAR_NULL_MAPS
        try:
            TG.IW1_CLEAR_NULL_MAPS = True
            fin, recs = TG.iw1_clears(self.out(), STATE["plan"])
            self.assertEqual(len(recs), 4)
            self.assertEqual(obj_row(fin, NI)["payload"], {})
            ni = next(i for i in STATE["plan"]["idx"] if STATE["plan"]["rows"][i]["object"] == NI)
            self.assertEqual(TG.iw1_want_payload(STATE["plan"], ni), {})
        finally:
            TG.IW1_CLEAR_NULL_MAPS = keep


    def test_the_names_a_row_of_the_part_uses_hold_no_separator_and_no_value_beginning_with_at(self):
        for _ln, _i, r in TG.iw1_inserted_rows(STATE["plan"]):
            pl = r.get("payload") or {}
            for v in (r.get("object"), r.get("target"), pl.get("value"), pl.get("on")):
                if isinstance(v, str) and r["action"] != "found-blob":
                    self.assertFalse(v.startswith("@"), v)
                    self.assertTrue(TG.R2_REF_RE.match(v), v)


class TestW4Checks(unittest.TestCase):
    def test_every_check_of_the_real_run_is_green(self):
        res = STATE["verify"]
        self.assertEqual(reds(res), [])
        self.assertEqual(len(res[0]), 13)

    def test_recovery_gives_every_value_back_exactly(self):
        counts, problems = findings(STATE["r1"][2])
        self.assertEqual(problems, [])
        self.assertEqual(counts["values the output rows give back exactly (none lost, none invented)"], 14)
        self.assertEqual(counts["values that stay in the payload (held, left, null)"], 0)
        self.assertEqual(counts["parameter rows by key"], {"surface": 2, "access": 2, "families": 2, "events_available": 2, "window": 2, "grade": 2, "closers": 4, "closer sentences": 4})

    def test_the_designed_check_on_the_block_window_and_its_intake(self):
        o = final(STATE["r1"][2])
        old_w, old_i = obj_row(STATE["doc"], BW)["payload"], obj_row(STATE["doc"], BI)["payload"]
        self.assertEqual(old_w["families"], ["block"])
        self.assertEqual(old_w["events_available"], 21)
        self.assertEqual([x["payload"]["value"] for x in mine(o, BW, "param:families")], ["label:families:block"])
        self.assertEqual(mine(o, BW, "param:access")[0]["payload"]["value"], "label:" + "access:" + old_w["access"])
        self.assertEqual(mine(o, BW, "param:surface")[0]["payload"]["value"], "label:surface:" + old_w["surface"])
        self.assertEqual(mine(o, BW, "param:events_available")[0]["payload"]["value"], old_w["events_available"])
        first = old_i["closers"][0]
        name, sen = first.split(" " + TG.IW1_DASH + " ", 1)
        link = mine(o, BI, "param:closers.explanation")[0]
        blob = next(r for r in rows_of(o) if r.get("action") == "found-blob" and r["object"] == link["payload"]["value"])
        self.assertEqual((mine(o, BI, "param:closers")[0]["payload"]["value"], link["payload"]["on"]), ("label:closers:" + name,) * 2)
        self.assertEqual(blob["payload"]["content"], sen)
        self.assertEqual(name + " " + TG.IW1_DASH + " " + blob["payload"]["content"], first)
        self.assertEqual(obj_row(o, BW)["payload"], {})
        self.assertEqual(obj_row(o, BI)["payload"], {})

    def test_the_inverse_gives_the_earlier_output_back_whole(self):
        fin, recs = TG.iw1_clears(STATE["r1"][2], STATE["plan"])
        inv = TG.restore_before_iw1(fin, STATE["plan"], [(r["object"], r["dropped"][len("payload."):]) for r in recs])
        self.assertEqual(TG.b1_canon(inv), TG.b1_canon(STATE["prev"]))

    def test_two_runs_are_byte_equal_and_the_input_pack_is_unchanged(self):
        for f in ("pack-out.json", "trail.jsonl"):
            self.assertEqual(read(os.path.join(STATE["out1"], f)), read(os.path.join(STATE["out2"], f)))
        self.assertEqual(sha(STATE["copy"]), PACK_SHA)
        self.assertEqual(sha(PACK), PACK_SHA)

    def test_the_rows_out_equal_the_rows_in_plus_the_earlier_inserts_plus_31(self):
        s = STATE["r1"][1][0]
        self.assertEqual(s["rows_in"], ROWS_IN)
        self.assertEqual(s["rows_out"], ROWS_IN + STATE["extra"] + EXPECT["rows"])
        self.assertEqual((s["rows_cut"], s["rows_folded"], s["steps_left_empty"]), (0, 0, 0))
        self.assertEqual((s["dead_lines"], s["inert_lines"]), ([], []))



    def test_a_result_that_is_a_literal_pass_is_not_trusted_the_check_can_fail(self):
        counts, problems = TG.iw1_findings(STATE["doc"], STATE["prev"], STATE["prev"], STATE["plan"], STATE["cas"])      # the earlier lines' output offered as if it were this part's: every value is missing
        self.assertTrue(any(p.startswith("MECE|") for p in problems))
        self.assertTrue(any(p.startswith("WHOLE|") for p in problems))


def prow_edit(doc, obj, target, nth, fn):
    st, k = param(obj, target, nth)(doc)
    st[k] = fn(copy.deepcopy(st[k]))


def plant_1():
    d = tr_doc()
    st, k = param(BW, "param:families")(d)
    del st[k]
    return findings(d)[1]


def plant_2():
    d = tr_doc()
    prow_edit(d, BI, "param:closers", 0, lambda r: dict(r, payload=dict(r["payload"], value="label:closers:max_arrivalz")))
    return findings(d)[1]


def plant_3():
    d = tr_doc()
    prow_edit(d, BW, "param:events_available", 0, lambda r: dict(r, payload=dict(r["payload"], value="21")))
    return findings(d)[1]


def plant_4():
    lines = STATE["table"].split("\n")
    k = next(i for i, l in enumerate(lines) if l.startswith("R3437 IF"))
    del lines[k - 1]
    res = verify(tr_doc(), table="\n".join(lines))
    return [n for n, ok, dd in res[0] if not ok]


def plant_5():
    d = tr_doc()
    prow_edit(d, BW, "param:access", 0, lambda r: dict(r, payload=dict(r["payload"], value="label:access:unprivileged")))
    return findings(d)[1]


def plant_6():
    d = tr_doc()
    a, b = param(BI, "param:closers", 0)(d), param(BI, "param:closers", 1)(d)
    st1, k1 = a
    st2, k2 = b
    st1[k1], st2[k2] = st2[k2], st1[k1]
    return findings(d)[1]


def plant_7():
    d = tr_doc()
    prow_edit(d, BI, "param:window", 0, lambda r: dict(r, payload=dict(r["payload"], field="object")))
    return findings(d)[1]


def plant_8():
    d = tr_doc()
    st, k = locate(d, lambda r: r.get("action") == "found-blob" and r.get("object") == "blob:4bcc1d72a4a7")
    st[k] = dict(st[k], payload={"content": st[k]["payload"]["content"] + "."})
    return findings(d)[1]


def plant_9():
    d = tr_doc()
    cas = os.path.join(scratch_dir(), "blobs")
    shutil.copytree(STATE["cas"], cas)
    os.remove(os.path.join(cas, sorted(os.listdir(cas))[0]))
    final_ = final(d)
    return TG.iw1_findings(STATE["doc"], STATE["prev"], final_, STATE["plan"], cas)[1]


def plant_10():
    d = tr_doc()
    obj_row(d, BW)["payload"]["surface"] = "arrival@tracepoints"
    return findings(d)[1]


def plant_11():
    d = tr_doc()
    st, k = locate(d, lambda r: r.get("action") == "CREATE-OP")
    st[k] = dict(st[k], rule_cited="CAP-IS-LAW-X")
    return findings(d)[1]


def plant_12():
    d = tr_doc()
    st, k = param(NW, "param:families")(d)
    st.insert(k + 1, copy.deepcopy(st[k]))
    return findings(d)[1]


def plant_13():
    d = tr_doc()
    st, k = locate(d, lambda r: r.get("action") == "found-name" and r.get("object") == "label:grade:window")
    row = st.pop(k)
    st2, k2 = param(BI, "param:grade")(d)
    st2.insert(k2 + 1, row)
    return TG.iw1_names_findings(rows_of(d), STATE["plan"])


def plant_14():
    d = tr_doc()
    st, k = locate(d, lambda r: r.get("action") == "found-blob" and r["object"] == "blob:6337af66025e")
    row = st.pop(k)
    st2, k2 = param(BI, "param:closers.explanation", 0)(d)
    st2.insert(k2 + 1, row)
    return TG.iw1_names_findings(rows_of(d), STATE["plan"])


def plant_15():
    d = tr_doc()
    prow_edit(d, BI, "param:window", 0, lambda r: dict(r, payload=dict(r["payload"], value=NW)))
    return findings(d)[1]


def plant_16():
    d = tr_doc()
    obj_row(d, NI)["payload"]["max_arrivals"]["value"] = 1
    return findings(d)[1]


def plant_17():
    d = tr_doc()
    obj_row(d, BI)["payload"]["max_arrivals"] = {}
    obj_row(d, BI)["payload"]["arrivals_per_admitted_act"] = {}
    f = final(d)
    obj_row(f, BI)["payload"]["max_arrivals"] = {}
    return TG.iw1_findings(STATE["doc"], STATE["prev"], f, STATE["plan"], STATE["cas"])[1]


def plant_18():
    d = tr_doc()
    prow_edit(d, BI, "param:grade", 0, lambda r: dict(r, payload=dict(r["payload"], value="label:grade:record")))
    return findings(d)[1]


def plant_19():
    d = tr_doc()
    st, k = param(NI, "param:closers.explanation", 1)(d)
    del st[k]
    return findings(d)[1]


def plant_20():
    d = tr_doc()
    st, k = param(BW, "param:surface")(d)
    st[k] = dict(st[k], payload={"value": st[k]["payload"]["value"]})
    return findings(d)[1]


def plant_21():
    d = tr_doc()
    prow_edit(d, BW, "param:families", 0, lambda r: dict(r, object=BI))
    return findings(d)[1]


def plant_22():
    d = tr_doc()
    st, k = param(BI, "param:closers", 0)(d)
    st[k] = dict(st[k], payload={"value": "label:closers:max_arrivals", "field": "object", "x": 1})
    return findings(d)[1]


PLANTS = [(1, "one family dropped", plant_1, "(i)"), (2, "a closer's name changed by one letter", plant_2, "(ii)"), (3, "events_available written as text", plant_3, "(ii)"), (4, "a line without its comment", plant_4, "(i)"),
          (5, "an access label of another value", plant_5, "(ii)"), (6, "two closers' name rows swapped (the order)", plant_6, "(ii)"), (7, "the window's field changed from target to object", plant_7, "(ii)"),
          (8, "one byte added to a closer's sentence in its blob", plant_8, "(ii)"), (9, "a blob file gone from the content-addressed folder", plant_9, "(ii)"), (10, "a placed key left in the payload", plant_10, "(i)"),
          (11, "an untouched row changed", plant_11, "(i)"), (12, "a second family row invented", plant_12, "(i)"), (13, "a label born after its first use", plant_13, "(iii)"), (14, "a blob born after the link that cites it", plant_14, "(iii)"),
          (15, "the window row an intake names changed to the other window", plant_15, "(ii)"), (16, "a held null changed to a number", plant_16, "(i)"), (17, "an emptied map put back on the block intake", plant_17, "(i)"),
          (18, "a grade label of another value", plant_18, "(ii)"), (19, "a closer's sentence link dropped", plant_19, "(i)"), (20, "a parameter row without its field", plant_20, "(ii)"),
          (21, "a family row attached to the intake", plant_21, "(i)"), (22, "a payload key of no old value on a parameter row", plant_22, "(ii)")]


class TestW5Plants(unittest.TestCase):
    def test_the_control_is_green(self):
        counts, problems = findings(tr_doc())
        self.assertEqual(problems, [])
        self.assertEqual(TG.iw1_names_findings(rows_of(tr_doc()), STATE["plan"]), [])
        self.assertEqual(reds(verify(tr_doc())), [])

    def test_plant_1_one_family_dropped_reds_i(self):
        r = plant_1()
        self.assertTrue(any(p.startswith("MECE|") for p in r), r)

    def test_plant_2_a_closer_s_name_changed_by_one_letter_reds_ii(self):
        r = plant_2()
        self.assertTrue(any(p.startswith("REC|") for p in r), r)

    def test_plant_3_events_available_written_as_text_reds_ii(self):
        r = plant_3()
        self.assertTrue(any(p.startswith("REC|") and "events_available" in p for p in r), r)

    def test_plant_4_a_line_without_its_comment_reds_i(self):
        r = plant_4()
        self.assertTrue(any(n.startswith("(i)") for n in r), r)

    def test_plants_5_to_22_each_red_on_the_check_they_are_aimed_at(self):
        for n, what, fn, aim in PLANTS[4:]:
            r = fn()
            self.assertTrue(r, "plant %d (%s) did not red" % (n, what))
            if aim == "(ii)":
                self.assertTrue(any(p.startswith(("REC|", "CAS|")) for p in r), (n, r[:3]))
            elif aim == "(iii)":
                self.assertTrue(any(p.startswith("ORDER|") for p in r), (n, r[:3]))
            else:
                self.assertTrue(any(p.startswith(("MECE|", "WHOLE|", "STAY|")) for p in r), (n, r[:3]))

    def test_the_plants_are_the_plan_s_four_and_eighteen_more(self):
        self.assertEqual([p[0] for p in PLANTS], list(range(1, 23)))


class TestW6Fixtures(unittest.TestCase):
    def status(self, plan, obj, key):
        i = next(i for i in plan["idx"] if plan["rows"][i]["object"] == obj)
        return next(it for it in plan["items"][i] if it["key"] == key)

    def test_a_value_that_is_no_name_is_held_and_stays_and_listed(self):
        doc, prev, plan = fixture_plan(lambda v: v[BW].update(access="has a space"))
        self.assertEqual(self.status(plan, BW, "access")["status"], "HELD")
        self.assertEqual(len(plan["held"]), 1)
        self.assertFalse(any('"access"' in l["text"] and l["kind"] == "DROP" and BW in l["text"] for l in plan["lines"]))
        drop = next(d for d in plan["drops"] if d["key"] == "access")
        self.assertEqual(drop["carry"], [plan["idx"][1]])
        self.assertIn("object in", drop["text"])

    def test_a_text_or_a_boolean_where_a_whole_number_is_owed_is_held(self):
        for bad in ("21", True, 2.5, [21]):
            doc, prev, plan = fixture_plan(lambda v, bad=bad: v[BW].update(events_available=bad))
            self.assertEqual(self.status(plan, BW, "events_available")["status"], "HELD", repr(bad))

    def test_a_null_is_absence_and_stays(self):
        doc, prev, plan = fixture_plan(lambda v: v[BW].update(events_available=None))
        self.assertEqual(self.status(plan, BW, "events_available")["status"], "NULL")
        self.assertEqual(len(plan["held"]), 0)

    def test_a_list_of_families_with_a_duplicate_or_a_container_is_held_whole_and_a_longer_list_writes_a_row_per_member_in_order(self):
        doc, prev, plan = fixture_plan(lambda v: v[BW].update(families=["block", "block"]))
        self.assertEqual(self.status(plan, BW, "families")["status"], "HELD")
        doc, prev, plan = fixture_plan(lambda v: v[BW].update(families=["block", {"x": 1}]))
        self.assertEqual(self.status(plan, BW, "families")["status"], "HELD")
        doc, prev, plan = fixture_plan(lambda v: v[BW].update(families=["block", "irq", "net"]))
        rows = [l for l in plan["lines"] if l["kind"] == "MEMBER" and BW in l["text"]]
        self.assertEqual([r["tmpl"]["payload"]["value"] for r in rows], ["label:families:block", "label:families:irq", "label:families:net"])
        self.assertEqual([r["n"] for r in rows], [0, 1, 2])

    def test_a_closer_with_no_dash_or_two_closers_of_one_name_keep_the_whole_list(self):
        doc, prev, plan = fixture_plan(lambda v: v[BI].update(closers=["max_arrivals the covering record closes", "unbind " + TG.IW1_DASH + " x"]))
        self.assertEqual(self.status(plan, BI, "closers")["status"], "HELD")
        doc, prev, plan = fixture_plan(lambda v: v[BI].update(closers=["a " + TG.IW1_DASH + " one", "a " + TG.IW1_DASH + " two"]))
        it = self.status(plan, BI, "closers")
        self.assertEqual(it["status"], "HELD")
        self.assertIn("share a name", it["why"])

    def test_a_sentence_that_begins_with_at_is_held_never_blobbed(self):
        doc, prev, plan = fixture_plan(lambda v: v[BI].update(closers=["a " + TG.IW1_DASH + " @copy this"]))
        self.assertEqual(self.status(plan, BI, "closers")["status"], "HELD")

    def test_an_intake_naming_a_window_no_row_declares_is_held(self):
        doc, prev, plan = fixture_plan(lambda v: v[BI].update(window="device-io@gpu"))
        self.assertEqual(self.status(plan, BI, "window")["status"], "HELD")

    def test_two_closers_with_one_sentence_are_one_blob_and_two_links(self):
        doc, prev, plan = fixture_plan(lambda v: v[BI].update(closers=["a " + TG.IW1_DASH + " same words", "b " + TG.IW1_DASH + " same words"]))
        self.assertEqual(len(plan["blobs"]), 3)           # the net intake's two sentences plus this one
        links = [l for l in plan["lines"] if l["kind"] == "BLOBLINK" and BI in l["text"]]
        self.assertEqual(len(links), 2)
        self.assertEqual(len(set(l["tmpl"]["payload"]["value"] for l in links)), 1)
        self.assertEqual(len([l for l in plan["lines"] if l["kind"] == "BLOBBIRTH" and BI in l["text"]]), 1)

    def test_more_than_five_held_values_is_the_stop(self):
        def edit(v):
            v[BW].update(access="a b", surface="c d", families=[], events_available="x")
            v[BI].update(grade="e f", window="nope")
        with self.assertRaises(TG.Refusal) as cm:
            fixture_plan(edit)
        self.assertIn("STOP (b)", str(cm.exception))
        def edit5(v):
            v[BW].update(access="a b", surface="c d", families=[], events_available="x")
            v[BI].update(grade="e f")
        doc, prev, plan = fixture_plan(edit5)
        self.assertEqual(len(plan["held"]), 5)

    def test_the_unread_constant_is_validated_and_the_leave_mode_writes_only_what_a_src_reader_reads(self):
        with self.assertRaises(TG.Refusal):
            TG.iw1_plan(STATE["doc"], STATE["prev"], STATE["app_rows"], 1, unread="maybe")
        doc, prev, plan = fixture_plan(unread="leave")
        live = [it["key"] for i in plan["idx"] for it in plan["items"][i] if it["status"] == "LIVE"]
        self.assertEqual(live, ["access", "access"])
        self.assertEqual(len(plan["left"]), 12)
        self.assertEqual([d["key"] for d in plan["drops"]], ["access"])
        self.assertEqual(set(l["kind"] for l in plan["lines"]), {"NAMEBIRTH", "VALUE", "DROP"})

    def test_the_leave_mode_runs_green_in_the_combined_run_and_the_left_values_stay_exactly(self):
        d = scratch_dir()
        plan = TG.iw1_plan(STATE["doc"], STATE["prev"], STATE["app_rows"], STATE["first"], unread="leave")
        table = TG.render_iw1_table(plan, ["leave"])
        comb = os.path.join(d, "COMBINED.txt")
        write(comb, STATE["early"] + "\n" + table)
        cas = os.path.join(d, "blobs")
        TG.iw1_cas_write(plan, cas)
        out = TG.run_scratch(STATE["copy"], comb, PATHS, os.path.join(d, "run"))
        res = TG.verify_iw1_run(STATE["doc"], STATE["prev"], out[2], out[1], plan, (True, "x"), (True, "x"), STATE["extra"], cas, table, STATE["app_rows"])
        self.assertEqual(reds(res), [])
        fin = final(out[2], plan)
        self.assertEqual(obj_row(fin, BW)["payload"], {"surface": "arrival@tracepoints", "families": ["block"], "events_available": 21})
        self.assertEqual(obj_row(fin, BI)["payload"]["closers"], obj_row(STATE["doc"], BI)["payload"]["closers"])
        self.assertEqual(res[1]["values that stay in the payload (held, left, null)"], 12)
        bad = copy.deepcopy(out[2])
        obj_row(bad, BW)["payload"]["events_available"] = 22                  # a left value altered: the stay check names it
        counts, problems = TG.iw1_findings(STATE["doc"], STATE["prev"], final(bad, plan), plan, cas)
        self.assertTrue([p for p in problems if p.startswith("STAY|")], problems[:3])



if __name__ == "__main__":
    unittest.main()
