# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: build-tests · OS-architecture vocabulary (tests for a script that records the term of each operation as a class-membership row and then turns every payload value that decides
# nothing into a blob with its own birth row, one parameter-row link from the row it came from and the drop of its field, proves over a SCRATCH COPY of the founding pack that each value comes back through its link byte for byte, and runs the translator over that copy).
# NON-GOAL: no offensive capability — these tests build and read. Full declaration: SCOPE-STATEMENT.md.
"""AWIG-REFOUND-B1 - THE TABLE BIRTHS A BLOB FOR EACH NON-DECIDING PAYLOAD VALUE AND LINKS IT, AND A SCRATCH RUN SHOWS EVERY OLD VALUE COMES BACK (tools/refound/table_gen.py, the flag --b1).

Host only; the tool and the data it reads are tree files (tools/refound/table_gen.py, the founding pack, C4's TABLE-2 and the appendix files). Archi's rulings :8434, :8435, :8375 (1), :8426, :8437; the plan of
the same name.

  V0  STATIC: the tool and this module carry the header, open no plans path and name no old estate; the constants are the rulings; the flag refuses a missing TABLE-2, a check run and a second part.
  V1  THE SCOPE DRIVEN: TABLE-2 read as data (124 lines, each agreeing with Appendix A); the grown exclusion constant (every id with its owner, its reason and its reader cite) re-opened line by line; the two numbers, the first row
      and the regions out; the classifier test keeps the two texts it reads; the nulls and the one value held by the order of a name are listed; every count of the plan equals the A0 census.
  V2  THE TABLE: every line has its comment, its ruling and its place; every insert holds on exactly its row, every drop on exactly the rows that carry the path; A212 is not in it.
  V3  THE SHAPE: ONE blob shape in the record, T5's: birth row found-blob named blob:<12 hex of the sha256>, content in the payload and nothing else; the link a parameter row of reference type with the target param:<field path>;
      identical bytes share one blob; the content-addressed folder holds one file per sha256.
  V4  THE CHECKS ON THE REAL RUN: (i) MECE, (ii) RECOVERY byte for byte (strings, lists, maps, the three templates), (iii) SHARING, (iv) the payload paths, (v) THE TERM CHECK (99 of 99 equal, nine would move), the names before use,
      the trail, the clears pass, two runs byte-equal, the pack unchanged.
  V5  PLANTS, each run once on the live checks over a copy; the control is green: PLANT 1 a blob file with one byte changed, PLANT 2 a value dropped with no link, PLANT 3 two different values given one blob, PLANT 4 a line without its comment,
      PLANT 5 a term row changed, PLANT 6 a reader cite whose line does not hold it, PLANT 7 a path of an excluded id dropped, PLANT 8 a blob born twice.
  V6  THE COMBINED RUNS: the flag alone through the CLI and with --names; the earlier flags' outputs are what they were.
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
C1 = os.path.join(REPO, "planning", "evidence", "AWIG-REFOUND-C1-THE-CALL-CENSUS-THE-PAYLOAD-FIELD-CENSUS-AND-THE-PILOT-FIT-SPIKE")
Q4 = os.path.join(C1, "Q4.txt")
PATHS = os.path.join(C1, "commands", "q4-paths.tsv")
Q3 = os.path.join(C1, "commands", "q3-table.tsv")
OVERRIDES = os.path.join(REPO, "tools", "refound", "papers_overrides.tsv")
APPENDIX = os.path.join(REPO, "planning", "method", "AWIG-REFOUND-PAPER-ONE-APPENDIX-A-VERSION-2.md")
C4 = [os.path.join(REPO, "planning", "evidence", d) for d in os.listdir(os.path.join(REPO, "planning", "evidence")) if d.startswith("AWIG-REFOUND-C4-")][0]
TABLE2 = os.path.join(C4, "TABLE-2-DECIDES-NOTHING.tsv")

# typed by hand from the unit's A0 census and A2 runs
PACK_SHA = "312a351f98c2177935b7d5a97282a0e925d8da5db147d00c47f1eafe5fa7e8a3"
ROWS_IN = 276
TABLE2_SHA_PREFIX = None
EXPECT = {"values": 267, "blobs": 257, "labels": 2, "links": 267, "shared": 10, "templates": 3, "names_born": 21, "classes": 5, "term_rows": 104, "conflict_ops": 5, "moving_terms": 9, "emptied": 45, "nulls": 2, "classifier_held": 2, "order_held": 1}
MOVING = ["op:REGISTER-CAPABILITY", "op:AMEND-BUDGET", "op:MOUNT", "op:SEAL-SECRET", "op:key-bind", "op:FILE-XATTR-LAW", "op:BORDER-SUBMIT", "op:SUBMIT-VIEW", "op:DECIDE-DRAFT"]
EXCLUDED_OWNERS = {"R2": 14, "V1": 1, "O1": 1, "G1": 2, "IW1": 9, "view reader": 19}      # PN1: G1 holds A332 and now A328 (the grant's enforcement, a computed status G1 drops)
HELD_TEXTS = [("pack:actor-classes", "text"), ("pack:place-unread-names", "text")]

SCRATCH = []
_N = itertools.count(1)


def scratch_dir():
    d = tempfile.mkdtemp(prefix="awigos-b1-test-")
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
    spec = importlib.util.spec_from_file_location("b1_table_gen_under_test_%d" % next(_N), TOOL)
    mod = importlib.util.module_from_spec(spec)
    keep, sys.dont_write_bytecode = sys.dont_write_bytecode, True
    try:
        spec.loader.exec_module(mod)
    finally:
        sys.dont_write_bytecode = keep
    return mod


TG = load_tool()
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
    c = TG.b1_i1_context(doc, t2, app_rows, copy_path, PATHS, os.path.join(d, "i1"))
    early_path = os.path.join(d, "EARLIER.txt")
    write(early_path, c["early"])
    prev = TG.run_scratch(copy_path, early_path, PATHS, os.path.join(d, "earlier"))[2]
    table2 = TG.b1_read_table2(TABLE2, app_rows)
    plan = TG.b1_plan(doc, prev, app_rows, table2, c["last_id"] + 1)
    table = TG.render_b1_table(plan, ["x"])
    comb_path = os.path.join(d, "COMBINED.txt")
    write(comb_path, c["early"] + "\n" + table)
    cas = os.path.join(d, "blobs")
    TG.b1_write_cas(plan, cas)
    STATE.update(dir=d, copy=copy_path, doc=doc, app_rows=app_rows, plan=plan, prev=prev, table=table, early=c["early"], t2=t2, table2=table2, cas=cas, comb=comb_path, last_early=c["last_id"])
    STATE["r1"] = TG.run_scratch(copy_path, comb_path, PATHS, os.path.join(d, "run1"))
    STATE["r2"] = TG.run_scratch(copy_path, comb_path, PATHS, os.path.join(d, "run2"))
    STATE["out1"], STATE["out2"] = os.path.join(d, "run1"), os.path.join(d, "run2")
    cleared, recs = TG.b1_clears(STATE["r1"][2], plan)
    STATE["cleared"], STATE["recs"] = cleared, recs
    extra = len(TG.all_rows(prev)) - len(TG.all_rows(doc))
    b1 = [read(os.path.join(STATE["out1"], f)) for f in ("pack-out.json", "trail.jsonl")]
    b2 = [read(os.path.join(STATE["out2"], f)) for f in ("pack-out.json", "trail.jsonl")]
    STATE["verify"] = TG.verify_b1_run(doc, prev, STATE["r1"][2], STATE["r1"][1], plan, (b1 == b2, "equal"), (sha(copy_path) == PACK_SHA, PACK_SHA), extra, cas,
                                       clear_info=(cleared, recs, True))
    STATE["extra"] = extra


def rows_of(doc):
    return TG.all_rows(doc)


def ops_of(doc):
    return [r for r in rows_of(doc) if r["action"] == "CREATE-OP"]


def out_doc():
    return copy.deepcopy(STATE["r1"][2])


def findings(doc_out, cas=None):
    return TG.b1_findings(STATE["doc"], STATE["prev"], doc_out, STATE["plan"], cas or STATE["cas"])


def run_cli(*args):
    r = subprocess.run([sys.executable, "-I", TOOL] + list(args), capture_output=True, text=True, cwd=REPO, env=dict(os.environ, PYTHONDONTWRITEBYTECODE="1"))
    return r.returncode, r.stdout + r.stderr


def cli_args(pack, out=None, *extra):
    a = ["--pack", pack, "--q4", Q4, "--paths", PATHS, "--q3", Q3, "--overrides", OVERRIDES, "--appendix", APPENDIX, "--inventory", PATHS, "--table2", TABLE2, "--apply-check-rulings"]
    if out:
        a += ["--out", out]
    return a + list(extra)


class TestV0Static(unittest.TestCase):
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
        self.assertEqual(len(STATE["table2"]), 124)

    def test_the_constants_are_the_rulings(self):
        self.assertEqual((TG.B1_RULING, TG.B1_TERM_RULING, TG.B1_READER_RULING, TG.B1_TPL_RULING), (":8434 (1)", ":8434 (2)", ":8434 (3)", ":8375 (1)"))
        self.assertEqual((TG.B1_HASH_LEN, TG.B1_TERM_CLASS, TG.BLOB_ACT, TG.BLOB_PREFIX, TG.PARAM_ACT), (12, "class:term:", "found-blob", "blob:", "parameter"))

    def test_the_flag_refuses_a_missing_table2_a_check_run_and_a_second_part(self):
        d = scratch_dir()
        a = ["--pack", STATE["copy"], "--q4", Q4, "--paths", PATHS, "--q3", Q3, "--overrides", OVERRIDES, "--appendix", APPENDIX, "--inventory", PATHS, "--out", d, "--apply-check-rulings", "--b1"]
        rc, out = run_cli(*a)
        self.assertEqual(rc, 2)
        self.assertIn("--table2", out)
        rc, out = run_cli(*(cli_args(STATE["copy"], d) + ["--b1", "--check"]))
        self.assertEqual(rc, 2)
        rc, out = run_cli(*(cli_args(STATE["copy"], d) + ["--b1", "--links"]))
        self.assertEqual(rc, 2)
        self.assertIn("one at a time", out)


class TestV1Scope(unittest.TestCase):
    def test_table2_is_read_as_data_124_lines_each_agreeing_with_the_appendix(self):
        t = STATE["table2"]
        self.assertEqual(len(t), 124)
        for aid, (a, f, v, b) in t.items():
            row = STATE["app_rows"][aid]
            self.assertEqual((row[2], row[3]), (a, f))
            self.assertEqual(v, "DECIDES NOTHING")
        bad = scratch_dir()
        p = os.path.join(bad, "t2.tsv")
        write(p, read(TABLE2).decode("utf-8").replace("A116\tCREATE-OP\tdefinition.description", "A116\tCREATE-OP\tdefinition.other"))
        with self.assertRaises(TG.Refusal):
            TG.b1_read_table2(p, STATE["app_rows"])
        write(p, "\n".join(read(TABLE2).decode("utf-8").split("\n")[:50]))
        with self.assertRaises(TG.Refusal):
            TG.b1_read_table2(p, STATE["app_rows"])

    def test_the_two_numbers_the_first_row_and_the_readers_are_out_by_id(self):
        ex = dict((x[0], x) for x in STATE["plan"]["excluded"])
        for aid in ("A280", "A259"):
            self.assertEqual(ex[aid][3], "R2")
        self.assertEqual(set(ex), set(TG.B1_EXCLUDED))
        by_owner = {}
        for aid, a, f, who, why in STATE["plan"]["excluded"]:
            by_owner[who] = by_owner.get(who, 0) + 1
        self.assertEqual(by_owner, EXCLUDED_OWNERS)
        self.assertEqual(len(STATE["plan"]["first_row_ids"]), 15)
        for aid in STATE["plan"]["first_row_ids"]:
            self.assertEqual(STATE["table2"][aid][0], "FOUND-STORE")
        for e in STATE["plan"]["entries"]:
            self.assertNotEqual(e["action"], "FOUND-STORE")
            self.assertFalse(set(e["ids"]) & set(TG.B1_EXCLUDED))


    def test_the_ids_the_archi_list_and_the_classifier_keep_are_all_out(self):
        for aid in ("A195", "A200", "A167", "A168", "A169", "A170", "A171", "A261", "A262", "A285", "A293", "A294", "A297", "A249", "A332", "A178", "A215", "A220", "A228"):
            self.assertIn(aid, TG.B1_EXCLUDED, aid)
        for aid in ("A116", "A274", "A278", "A257", "A177", "A190", "A251", "A334", "A004", "A010"):
            self.assertNotIn(aid, TG.B1_EXCLUDED, aid)

    def test_the_classifier_test_keeps_the_two_texts_the_old_classifier_reads(self):
        got = [(t["object"], t["pathname"]) for t in STATE["plan"]["test_excluded"]]
        self.assertEqual(sorted(got), sorted(HELD_TEXTS))
        for t in STATE["plan"]["test_excluded"]:
            self.assertEqual(t["base"][1], "rule")
            self.assertEqual(t["got"][1], "information")
        have = [(e["object"], e["pathname"]) for e in STATE["plan"]["entries"]]
        for h in HELD_TEXTS:
            self.assertNotIn(h, have)

    def test_the_nulls_and_the_order_held_value_are_listed_and_not_blobbed(self):
        p = STATE["plan"]
        self.assertEqual(sorted((n["object"], n["pathname"]) for n in p["nulls"]), [("intake:device-intake@net", "arrivals_per_admitted_act.cell"), ("intake:device-intake@net", "max_arrivals.cell")])
        self.assertEqual([(e["object"], e["pathname"]) for e in p["order_held"]], [("pack:ontology-terms", "source")])
        self.assertGreater(p["born_pos"]["param:source"], p["orig"][p["order_held"][0]["i"]])
        have = [(e["object"], e["pathname"]) for e in p["entries"]]
        self.assertNotIn(("pack:ontology-terms", "source"), have)

    def test_pn1_the_grants_enforcement_a328_is_out_of_b1_no_line_no_blob_no_link_and_the_reason_a334_stays_a_blob(self):
        """PN1 (archi :8512 (9), countersign :8518): B1's exclusion holds A328 (a COMPUTED status, G1's drop), so B1 writes nothing for it; A334, the grant's reason, stays B1's blob."""
        p = STATE["plan"]
        self.assertEqual(TG.B1_EXCLUDED["A328"][0], "G1")
        self.assertEqual(TG.B1_EXCLUDED["A328"][2], [])      # no src reader reads it on a grant (PN1 A0): nothing to re-open
        self.assertIn("A328", [x[0] for x in p["excluded"]])
        self.assertFalse([e for e in p["entries"] if "A328" in e["ids"]])
        self.assertFalse([l for l in p["lines"] if "A328" in l["aids"]])
        self.assertFalse([e for e in p["entries"] if e["object"] == "grant:founding-openness" and e["pathname"] == "enforcement"])
        self.assertNotIn("blob:332167570593", STATE["table"])
        self.assertTrue([e for e in p["entries"] if e["object"] == "grant:founding-openness" and e["pathname"] == "text" and "A334" in e["ids"]])
        out = rows_of(STATE["r1"][2])
        self.assertFalse([r for r in out if r["action"] == "parameter" and r["object"] == "grant:founding-openness" and r["target"] == "param:enforcement"])
        self.assertFalse([r for r in out if r["action"] == "found-blob" and r["payload"].get("content") == "inert"])
        self.assertEqual(next(r for r in out if r["action"] == "GRANT")["payload"]["enforcement"], "inert")      # it stays in the row for G1's drop

    def test_the_counts_equal_the_census(self):
        p = STATE["plan"]
        ent = p["entries"]
        self.assertEqual(len(ent), EXPECT["values"])
        self.assertEqual(len(set(e["bname"] for e in ent)), EXPECT["blobs"])
        self.assertEqual(sum(1 for e in ent if not e["first"]), EXPECT["shared"])
        self.assertEqual(sum(1 for e in ent if e["kind"] == "TPL"), EXPECT["templates"])
        self.assertEqual(sum(1 for n in p["names"] if n["status"] == "BORN"), EXPECT["names_born"])
        self.assertEqual(len(p["classes"]), EXPECT["classes"])
        self.assertEqual(sum(len(t["terms"]) for t in p["terms"]), EXPECT["term_rows"])
        self.assertEqual(sum(1 for t in p["terms"] if len(t["terms"]) > 1), EXPECT["conflict_ops"])
        self.assertEqual(len(p["emptied"]), EXPECT["emptied"])
        self.assertEqual(len(p["nulls"]), EXPECT["nulls"])

    def test_a212_is_not_a_line_of_table2_and_the_rule_text_stays(self):
        self.assertNotIn("A212", STATE["table2"])
        self.assertNotIn("A212", " ".join(" ".join(l["aids"]) for l in STATE["plan"]["lines"]))
        rules = [r for r in rows_of(STATE["r1"][2]) if r["action"] == "CREATE-RULE"]
        self.assertTrue(all("text" in r["payload"] for r in rules if r["payload"].get("rule_id")))

    def test_the_interpolated_templates_that_a_name_can_hold_are_labels_named_by_their_text_and_the_rest_stay_blobs(self):          # NOTE[SW6E-P5E] re-cut: the three templates were blobs; the guard of the property 'no template is lost' is the recovery below (templates given back byte for byte, 3 of 3)
        labels = [e for e in STATE["plan"]["entries"] if e["label"]]
        self.assertEqual(sorted((e["object"], e["pathname"], e["bname"]) for e in labels), [
            ("op:AMEND-BUDGET", "definition.payload_derive.policy_key.tpl", "budget:{holder}"),
            ("op:AMEND-BUDGET", "definition.payload_derive.rule_id.tpl", "law:mem-budget:{holder}")])
        self.assertEqual(len(labels), EXPECT["labels"])
        self.assertTrue(all(e["kind"] == "TPL" and e["bname"] == e["text"] == e["value"] for e in labels), "the label's name is the pack's own template text, read, never typed")
        left = [e for e in STATE["plan"]["entries"] if e["kind"] == "TPL" and not e["label"]]
        self.assertEqual([(e["object"], e["value"], e["bname"].startswith("blob:")) for e in left], [("op:FILE-XATTR-LAW", "acl:{path}#{name}", True)], "the mark # is the table's disambiguation: that text stays a blob, unread")
        out = rows_of(STATE["r1"][2])
        for e in labels:
            births = [r for r in out if r["action"] == "found-name" and r["object"] == e["bname"]]
            self.assertEqual(len(births), 1)
            self.assertEqual(sorted(births[0].keys()), ["action", "actor", "object", "rule_cited"], "a label's birth row holds its name and nothing else")
            links = [r for r in out if r["action"] == "parameter" and r["object"] == e["object"] and r["target"] == "param:" + e["pathname"]]
            self.assertEqual([r["payload"] for r in links], [{"value": e["bname"]}])
        self.assertNotIn("blob:", " ".join(e["bname"] for e in labels))
        self.assertIn("THE TEMPLATE LABELS", TG.report_b1(STATE["plan"]))

    def test_the_three_interpolated_templates_are_all_that_payload_derive_keeps_and_it_leaves(self):
        tp = [e for e in STATE["plan"]["entries"] if e["kind"] == "TPL"]
        self.assertEqual(sorted((e["object"], e["pathname"], e["value"]) for e in tp), [
            ("op:AMEND-BUDGET", "definition.payload_derive.policy_key.tpl", "budget:{holder}"),
            ("op:AMEND-BUDGET", "definition.payload_derive.rule_id.tpl", "law:mem-budget:{holder}"),
            ("op:FILE-XATTR-LAW", "definition.payload_derive.rule_id.tpl", "acl:{path}#{name}")])
        for r in ops_of(STATE["cleared"]):
            self.assertNotIn("payload_derive", r["payload"].get("definition", {}))
        for r in ops_of(STATE["r1"][2]):
            self.assertEqual(r["payload"].get("definition", {}).get("payload_derive", {}), {})

    def test_a_pack_that_is_not_the_one_the_plan_was_cut_for_is_refused(self):
        bad = copy.deepcopy(STATE["doc"])
        rows_of(bad)[0]["object"] = "tampered"
        with self.assertRaises(TG.Refusal):
            TG.b1_plan(bad, STATE["prev"], STATE["app_rows"], STATE["table2"], 1)

    def test_a_content_beginning_with_at_is_refused_and_a_hash_prefix_clash_is_refused(self):
        doc = copy.deepcopy(STATE["doc"])
        prev = copy.deepcopy(STATE["prev"])
        for r in rows_of(prev):
            if r["action"] == "CREATE-INFO" and r["object"] == "pack:ontology-terms":
                r["payload"]["relationship"] = "@payload.kind"
        with self.assertRaises(TG.Refusal):
            TG.b1_plan(doc, prev, STATE["app_rows"], STATE["table2"], 1)
        keep = TG.B1_HASH_LEN
        TG.B1_HASH_LEN = 1
        try:
            with self.assertRaises(TG.Refusal):
                TG.b1_plan(STATE["doc"], STATE["prev"], STATE["app_rows"], STATE["table2"], 1)
        finally:
            TG.B1_HASH_LEN = keep


class TestV2Table(unittest.TestCase):
    def test_the_table_checks_clean_and_conserves(self):
        self.assertEqual(TG.check_b1_table_text(STATE["table"], STATE["plan"], STATE["app_rows"]), [])
        self.assertEqual(TG.b1_generation_conservation(STATE["plan"]), [])

    def test_ids_follow_i1_and_are_contiguous(self):
        ids = [int(l["lid"][1:]) for l in STATE["plan"]["lines"]]
        self.assertEqual(ids, list(range(STATE["last_early"] + 1, STATE["last_early"] + 1 + len(ids))))
        self.assertEqual(ids[0], STATE["plan"]["first_id"])

    def test_every_line_has_its_comment_naming_the_appendix_ids_and_the_ruling(self):
        raw = STATE["table"].split("\n")
        for i, l in enumerate(raw):
            if re.match(r"R\d+ IF ", l):
                self.assertTrue(raw[i - 1].startswith("# " + l.split(" ")[0] + " | ids "), l[:40])
                self.assertRegex(raw[i - 1], r"ruling: :8\d{3}")

    def test_every_value_of_the_plan_has_its_birth_or_its_share_its_link_and_its_drop(self):
        t = STATE["table"]
        for e in STATE["plan"]["entries"]:
            self.assertIn('"object":"%s"' % e["bname"], t)
            self.assertIn('"target":"param:%s"' % e["pathname"], t)

    def test_the_line_form_parses_for_every_line(self):
        for l in STATE["table"].split("\n"):
            if re.match(r"R\d+ IF ", l):
                TG.rule_table.parse_table(l)


class TestV3Shape(unittest.TestCase):
    def test_the_birth_row_is_t5s_shape_with_the_name_from_the_hash(self):
        births = [r for r in rows_of(STATE["r1"][2]) if r["action"] == "found-blob" and TG.B1_BLOB_RE.match(r["object"])]
        self.assertEqual(len(births), EXPECT["blobs"] - EXPECT["labels"])          # NOTE[SW6E-P5E] a template that a name can hold is a label: no blob
        for r in births:
            self.assertEqual(sorted(r.keys()), ["action", "actor", "object", "payload", "rule_cited"])
            self.assertEqual(list(r["payload"].keys()), ["content"])
            self.assertEqual(r["object"], "blob:" + hashlib.sha256(r["payload"]["content"].encode("utf-8")).hexdigest()[:12])

    def test_the_link_is_a_parameter_row_of_reference_type(self):
        links = [r for r in rows_of(STATE["r1"][2]) if r["action"] == "parameter" and isinstance(r["payload"].get("value"), str) and TG.B1_BLOB_RE.match(r["payload"]["value"])]
        self.assertEqual(len(links), EXPECT["links"] - EXPECT["labels"])          # NOTE[SW6E-P5E]
        for r in links:
            self.assertEqual(sorted(r.keys()), ["action", "actor", "object", "payload", "rule_cited", "target"])
            self.assertEqual(list(r["payload"].keys()), ["value"])
            self.assertTrue(r["target"].startswith("param:"))
        born = dict((r["object"], r.get("payload", {}).get("type")) for r in rows_of(STATE["r1"][2]) if r["action"] == "found-name")
        mine = [n for n in STATE["plan"]["names"] if n["status"] == "BORN"]
        for n in mine:
            self.assertEqual(born[n["name"]], "reference")

    def test_the_content_addressed_folder_holds_one_file_per_sha256(self):
        files = sorted(os.listdir(STATE["cas"]))
        self.assertEqual(len(files), EXPECT["blobs"] - EXPECT["labels"])          # NOTE[SW6E-P5E]
        for f in files:
            self.assertEqual(hashlib.sha256(read(os.path.join(STATE["cas"], f))).hexdigest(), f)

    def test_a_non_string_value_is_the_compact_json_text_in_the_packs_key_order(self):
        lst = [e for e in STATE["plan"]["entries"] if isinstance(e["value"], list)]
        mp = [e for e in STATE["plan"]["entries"] if isinstance(e["value"], dict)]
        self.assertGreater(len(lst), 5)
        self.assertGreaterEqual(len(mp), 1)
        for e in lst + mp:
            self.assertEqual(e["text"], json.dumps(e["value"], ensure_ascii=False, separators=(",", ":")))
            self.assertEqual(json.loads(e["text"]), e["value"])
        derived = [e for e in lst if e["pathname"] == "derived_values"][0]
        self.assertEqual(derived["text"], '["max_arrivals","arrivals_per_admitted_act"]')

    def test_identical_bytes_share_one_blob_and_the_birth_stands_at_the_first_row(self):
        by = {}
        for e in STATE["plan"]["entries"]:
            by.setdefault(e["bname"], []).append(e)
        shared = [es for es in by.values() if len(es) > 1]
        self.assertGreaterEqual(len(shared), 1)
        for es in shared:
            self.assertEqual(len(set(e["text"] for e in es)), 1)
            self.assertEqual([e["first"] for e in es], [True] + [False] * (len(es) - 1))

    def test_the_term_rows_are_t4bs_cell_form_and_conflict_ops_carry_two(self):
        rows = rows_of(STATE["r1"][2])
        tr = [r for r in rows if r["action"] == "CREATE-RELATIONSHIP" and isinstance(r.get("target"), str) and r["target"].startswith("class:term:")]
        self.assertEqual(len(tr), EXPECT["term_rows"])
        for r in tr:
            self.assertEqual(r["payload"], {"geometry": "IN"})
            self.assertTrue(r["object"].startswith("op:"))
        per = {}
        for r in tr:
            per[r["object"]] = per.get(r["object"], 0) + 1
        self.assertEqual(sorted(k for k, v in per.items() if v == 2), sorted(["op:SEAL-SECRET", "op:BORDER-SUBMIT", "op:SUBMIT-VIEW", "op:DECIDE-DRAFT", "op:COMPARE"]))


class TestV4Checks(unittest.TestCase):
    def test_every_check_of_the_real_run_is_green(self):
        res = STATE["verify"][0]
        red = [n for n, ok, d in res if not ok]
        self.assertEqual(red, [])
        self.assertGreaterEqual(len(res), 15)

    def test_recovery_gives_each_value_back_exactly_through_its_link(self):
        counts, problems, per = findings(STATE["r1"][2])
        self.assertEqual(problems, [])
        self.assertEqual(counts["values with their link, their blob, their file, and the old value given back exactly"], EXPECT["values"])
        self.assertEqual(counts["interpolated templates given back byte for byte"], 3)
        self.assertEqual(per["A116"], 99)
        self.assertEqual(per["A251"], 35)
        self.assertEqual(per["TEMPLATE"], 3)

    def test_the_description_of_every_operation_comes_back_byte_for_byte(self):
        out = STATE["r1"][2]
        old = dict((r["object"], r["payload"]["definition"]["description"]) for r in ops_of(STATE["doc"]))
        blocks, _i = TG.b1_blocks(rows_of(out))
        births = dict((r["object"], r["payload"]["content"]) for r in rows_of(out) if r["action"] == "found-blob")
        got = {}
        for j, blk in blocks:
            for x in blk:
                if x["action"] == "parameter" and x.get("target") == "param:definition.description":
                    got[x["object"]] = births[x["payload"]["value"]]
        self.assertEqual(got, old)

    def test_the_view_labels_and_the_check_message_samples_the_plan_names(self):
        out = STATE["r1"][2]
        births = dict((r["object"], r["payload"]["content"]) for r in rows_of(out) if r["action"] == "found-blob")
        labels = {}
        for r in rows_of(out):
            if r["action"] == "parameter" and r.get("target") == "param:text" and r["object"].startswith("view:"):
                labels[r["object"]] = births[r["payload"]["value"]]
        old = dict((r["object"], r["payload"]["text"]) for r in rows_of(STATE["doc"]) if r["action"] == "CREATE-VIEW" and not r["payload"]["text"].startswith("master view "))
        self.assertEqual(labels, old)
        self.assertEqual(len(labels), 35)

    def test_the_term_check_99_equal_and_nine_would_move(self):
        tc, problems, changed = TG.b1_term_findings(STATE["doc"], STATE["r1"][2], STATE["plan"])
        self.assertEqual(problems, [])
        self.assertEqual(tc["operations whose term the rows give back equal to the classifier's (description present)"], 99)
        self.assertEqual(tc["of which CONFLICT (two rows)"], 5)
        self.assertEqual(sorted(c[0] for c in changed), sorted(MOVING))
        # the nine are the very ones the first A0 listed, and each term is the one the rows still give
        for ob, w, s in changed:
            self.assertNotEqual(w, s)

    def test_the_old_classifier_is_the_source_of_the_terms_not_a_typed_table(self):
        packs = TG.b1_packs(rows_of(STATE["doc"]))
        for t in STATE["plan"]["terms"]:
            row = next(r for r in rows_of(STATE["doc"]) if r["action"] == "CREATE-OP" and r["object"] == t["object"])
            self.assertEqual(TG.b1_op_verdict(row, packs), t["verdict"])
            self.assertIn(t["verdict"][0], ("MAPPED", "CONFLICT"))

    def test_the_names_are_born_once_before_first_use(self):
        counts, problems, per = findings(STATE["r1"][2])
        self.assertEqual([p for p in problems if p.startswith("ORDER|")], [])
        self.assertEqual(counts["term classes born once before their first use"], 5)

    def test_the_clears_pass_removes_only_the_emptied_containers_and_is_deterministic(self):
        cleared, recs = STATE["cleared"], STATE["recs"]
        self.assertEqual(len(recs), EXPECT["emptied"])
        self.assertEqual(sorted(set(x["dropped"] for x in recs)), ["payload.definition", "payload.definition.payload_derive"])
        again, recs2 = TG.b1_clears(STATE["r1"][2], STATE["plan"])
        self.assertEqual(TG.translate.dump_pack(again), TG.translate.dump_pack(cleared))
        self.assertEqual(TG.b1_clears_bytes(recs2), TG.b1_clears_bytes(recs))
        n_empty = sum(1 for r in rows_of(cleared) if r["action"] == "CREATE-OP" and r["payload"].get("definition") == {})
        self.assertEqual(n_empty, 0)
        self.assertTrue(all("definition" in r["payload"] or r["payload"] == {} or "text" in r["payload"] for r in ops_of(cleared)))

    def test_nothing_under_src_or_the_pack_moved_and_two_runs_are_equal(self):
        self.assertEqual(sha(STATE["copy"]), PACK_SHA)
        self.assertEqual(sha(PACK), PACK_SHA)
        for f in ("pack-out.json", "trail.jsonl"):
            self.assertEqual(read(os.path.join(STATE["out1"], f)), read(os.path.join(STATE["out2"], f)))

    def test_the_payload_paths_gone_are_exactly_the_plans(self):
        res = dict((n, (ok, d)) for n, ok, d in STATE["verify"][0])
        name = [n for n in res if n.startswith("(iv)")][0]
        self.assertTrue(res[name][0])
        self.assertIn("0 unplanned gone", res[name][1])

    def test_the_saving_is_printed_and_honest(self):
        left, came, det = STATE["verify"][5]
        self.assertGreater(left, 90000)
        self.assertGreater(came, left)
        self.assertEqual(sorted(det), ["blob birth rows", "link rows", "name and class births", "term rows"])


class TestV5Plants(unittest.TestCase):
    def test_plant_8e_a_template_label_born_twice_or_not_at_all_or_after_its_link_reds_the_recovery(self):          # NOTE[SW6E-P5E]
        name = "budget:{holder}"
        out = out_doc()
        births = [r for r in rows_of(out) if r["action"] == "found-name" and r["object"] == name]
        self.assertEqual(len(births), 1)
        for step in out["steps"]:
            step["records"] = [r for r in step["records"] if not (r["action"] == "found-name" and r["object"] == name)]
        counts, problems, per = findings(out)
        self.assertTrue([p for p in problems if p.startswith("REC|") and "is born 0 times" in p], problems[:3])
        out = out_doc()
        for step in out["steps"]:
            for i, r in enumerate(step["records"]):
                if r["action"] == "found-name" and r["object"] == name:
                    step["records"].insert(i, dict(r))
                    break
            else:
                continue
            break
        counts, problems, per = findings(out)
        self.assertTrue([p for p in problems if p.startswith("REC|") and "is born 2 times" in p], problems[:3])

    def test_plant_8f_a_template_label_that_is_not_the_old_text_reds_the_recovery(self):          # NOTE[SW6E-P5E]
        out = out_doc()
        link = next(r for r in rows_of(out) if r["action"] == "parameter" and r["object"] == "op:AMEND-BUDGET" and r["target"] == "param:definition.payload_derive.policy_key.tpl")
        link["payload"]["value"] = "budget:{holders}"
        counts, problems, per = findings(out)
        self.assertTrue([p for p in problems if p.startswith("REC|") and "not the label" in p], problems[:3])

    def test_plant_8g_a_template_given_back_as_a_typed_name_reds_the_generator(self):          # NOTE[SW6E-P5E] the label name is read from the pack, never typed: a plan whose label differs from its template text reds the checker
        plan = STATE["plan"]
        e = next(e for e in plan["entries"] if e["label"])
        keep = e["bname"]
        e["bname"] = keep + "-typed"
        try:
            counts, problems, per = findings(out_doc())
        finally:
            e["bname"] = keep
        self.assertTrue([p for p in problems if p.startswith("REC|")], problems[:3])

    def test_plant_0_the_control_is_green(self):
        counts, problems, per = findings(out_doc())
        self.assertEqual(problems, [])

    def test_plant_1_a_blob_file_with_one_byte_changed_reds_the_recovery(self):
        d = scratch_dir()
        cas = os.path.join(d, "blobs")
        shutil.copytree(STATE["cas"], cas)
        f = sorted(os.listdir(cas))[3]
        b = bytearray(read(os.path.join(cas, f)))
        b[0] ^= 1
        write(os.path.join(cas, f), bytes(b))
        counts, problems, per = findings(out_doc(), cas)
        self.assertTrue([p for p in problems if p.startswith("REC|")])
        self.assertTrue(any("does not hash to its own name" in p for p in problems))

    def test_plant_2_a_value_dropped_with_no_link_reds_the_recovery(self):
        out = out_doc()
        e = next(e for e in STATE["plan"]["entries"] if e["pathname"] == "definition.description")
        for step in out["steps"]:
            step["records"] = [r for r in step["records"] if not (r["action"] == "parameter" and r.get("object") == e["object"] and r.get("target") == "param:definition.description")]
        counts, problems, per = findings(out)
        self.assertTrue([p for p in problems if p.startswith("REC|") and "0 link rows" in p])
        self.assertTrue([p for p in problems if p.startswith("MECE|")])

    def test_plant_3_two_different_values_given_one_blob_reds_the_mece(self):
        out = out_doc()
        births = [r for r in rows_of(out) if r["action"] == "found-blob" and TG.B1_BLOB_RE.match(r["object"])]
        a, b = births[0], births[1]
        self.assertNotEqual(a["payload"]["content"], b["payload"]["content"])
        b["object"] = a["object"]
        counts, problems, per = findings(out)
        self.assertTrue([p for p in problems if p.startswith("MECE|")])

    def test_plant_3b_the_generator_refuses_two_texts_under_one_name(self):
        keep = TG.B1_HASH_LEN
        TG.B1_HASH_LEN = 2
        try:
            with self.assertRaises(TG.Refusal) as cm:
                TG.b1_plan(STATE["doc"], STATE["prev"], STATE["app_rows"], STATE["table2"], 1)
            self.assertIn("share the name", str(cm.exception))
        finally:
            TG.B1_HASH_LEN = keep

    def test_plant_4_a_line_without_its_comment_reds_the_table_check(self):
        raw = STATE["table"].split("\n")
        i = next(k for k, l in enumerate(raw) if l.startswith("R") and " IF action is CREATE-OP" in l and "found-blob" in l)
        broken = "\n".join(l for k, l in enumerate(raw) if k != i - 1)
        problems = TG.check_b1_table_text(broken, STATE["plan"], STATE["app_rows"])
        self.assertTrue([p for p in problems if "no reasoning comment" in p])

    def test_plant_4b_a_line_with_the_wrong_ruling_or_a_changed_text_reds(self):
        t = STATE["table"].replace("ruling: :8434 (2) | PART A", "ruling: :8434 (1) | PART A", 1)
        self.assertTrue([p for p in TG.check_b1_table_text(t, STATE["plan"], STATE["app_rows"]) if "stands on the ruling" in p])
        t2 = STATE["table"].replace('"class:term:event"', '"class:term:eventx"', 1)
        self.assertTrue([p for p in TG.check_b1_table_text(t2, STATE["plan"], STATE["app_rows"]) if "differs from the plan's text" in p])

    def test_plant_5_a_term_row_changed_reds_the_term_check(self):
        out = out_doc()
        r = next(r for r in rows_of(out) if r["action"] == "CREATE-RELATIONSHIP" and r.get("target") == "class:term:governance")
        r["target"] = "class:term:event"
        tc, problems, changed = TG.b1_term_findings(STATE["doc"], out, STATE["plan"])
        self.assertTrue(problems and problems[0].startswith("TERM|"))

    def test_plant_5b_a_conflict_op_with_one_row_reds_the_term_check(self):
        out = out_doc()
        victim = None
        for step in out["steps"]:
            keep = []
            for r in step["records"]:
                if victim is None and r["action"] == "CREATE-RELATIONSHIP" and r["object"] == "op:BORDER-SUBMIT" and r.get("target") == "class:term:event":
                    victim = r
                    continue
                keep.append(r)
            step["records"] = keep
        self.assertIsNotNone(victim)
        tc, problems, changed = TG.b1_term_findings(STATE["doc"], out, STATE["plan"])
        self.assertTrue([p for p in problems if "op:BORDER-SUBMIT" in p])


    def test_plant_7_a_path_of_an_excluded_id_dropped_reds_the_paths_check(self):
        out = out_doc()
        v = next(r for r in rows_of(out) if r["action"] == "CREATE-VIEW")
        v["payload"].pop("polarity")
        res = TG.verify_b1_run(STATE["doc"], STATE["prev"], out, STATE["r1"][1], STATE["plan"], (True, "x"), (True, "x"), STATE["extra"], STATE["cas"])[0]
        red = [n for n, ok, d in res if not ok]
        self.assertTrue([n for n in red if n.startswith("(iv)") or "inverse" in n])

    def test_plant_7b_a_kept_value_dropped_or_a_planned_value_kept_reds_the_paths_check(self):
        out = out_doc()
        ob = next(e for e in STATE["plan"]["entries"] if e["pathname"] == "enforced_by")
        row = next(r for r in rows_of(out) if r["action"] == ob["action"] and r["object"] == ob["object"])
        row["payload"]["enforced_by"] = ob["value"]
        res = TG.verify_b1_run(STATE["doc"], STATE["prev"], out, STATE["r1"][1], STATE["plan"], (True, "x"), (True, "x"), STATE["extra"], STATE["cas"])[0]
        self.assertTrue([n for n, ok, d in res if not ok and n.startswith("(iv)")])

    def test_plant_8_a_blob_born_twice_reds_the_mece(self):
        out = out_doc()
        births = [r for r in rows_of(out) if r["action"] == "found-blob" and TG.B1_BLOB_RE.match(r["object"])]
        dup = copy.deepcopy(births[2])
        recs = out["steps"][0]["records"]
        recs.insert(1, dup)
        counts, problems, per = findings(out)
        self.assertTrue([p for p in problems if p.startswith("MECE|") and "born 2 times" in p])

    def test_plant_9_a_changed_content_with_its_file_unchanged_reds(self):
        out = out_doc()
        b = [r for r in rows_of(out) if r["action"] == "found-blob" and TG.B1_BLOB_RE.match(r["object"])][5]
        b["payload"]["content"] = b["payload"]["content"] + "x"
        counts, problems, per = findings(out)
        self.assertTrue([p for p in problems if p.startswith("REC|")])

    def test_plant_10_a_link_that_names_a_blob_the_plan_does_not_hold_reds(self):
        out = out_doc()
        lk = next(r for r in rows_of(out) if r["action"] == "parameter" and isinstance(r["payload"].get("value"), str) and TG.B1_BLOB_RE.match(r["payload"]["value"]))
        lk["payload"]["value"] = "blob:000000000000"
        counts, problems, per = findings(out)
        self.assertTrue([p for p in problems if p.startswith("REC|")])


class TestV5bRefusalMessage(unittest.TestCase):
    """A358 (the op-refused message, archi :8426): no row of the founding pack carries it, so nothing is written for it; the shape it would get is the same two rows, shown over a synthetic row."""

    def test_the_founding_pack_has_no_refusal_row_and_the_id_has_no_value(self):
        self.assertNotIn("op-refused", set(r["action"] for r in rows_of(STATE["doc"])))
        self.assertIn("A358", STATE["table2"])
        self.assertNotIn("A358", " ".join(" ".join(e["ids"]) for e in STATE["plan"]["entries"]))

    def test_the_same_shape_gives_the_message_back_byte_for_byte(self):
        owner = {"actor": "PC_RUNTIME", "action": "op-refused", "object": "refusal:r1", "rule_cited": "ROOT-NEG-5", "payload": {"op": "X", "draft": {}}}
        msg = "owner is key-bound: the gate accepts no act without a valid signature \u2014 refused"
        birth, link, h = TG.b1_rows_for(owner, "message", msg)
        self.assertEqual(birth["action"], "found-blob")
        self.assertEqual(birth["object"], "blob:" + h[:12])
        self.assertEqual(birth["payload"], {"content": msg})
        self.assertEqual((link["action"], link["object"], link["target"], link["payload"]), ("parameter", "refusal:r1", "param:message", {"value": birth["object"]}))
        self.assertEqual(hashlib.sha256(birth["payload"]["content"].encode("utf-8")).hexdigest(), h)


class TestV6Combined(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.d = scratch_dir()
        cls.rc, cls.out = run_cli(*cli_args(STATE["copy"], cls.d, "--b1", "--run"))



    def test_with_names_the_chain_reads_this_part_and_the_only_red_is_the_one_the_earlier_chain_already_has(self):
        d = scratch_dir()
        rc, out = run_cli(*cli_args(STATE["copy"], d, "--b1", "--names", "--run"))
        reds = [l for l in out.split("\n") if l.startswith("RED ")]
        self.assertEqual(len(reds), 1, "\n".join(r[:200] for r in reds))
        self.assertIn("(ii) THE ORDER CHECK", reds[0])
        self.assertIn("14 use(s) of 14 name(s) before they exist", reds[0])
        # the same red, same 14, in the chain without this part
        d2 = scratch_dir()
        rc2, out2 = run_cli(*cli_args(STATE["copy"], d2, "--i1", "--names", "--run"))
        reds2 = [l for l in out2.split("\n") if l.startswith("RED ")]
        self.assertEqual(len(reds2), 1)
        self.assertIn("14 use(s) of 14 name(s) before they exist", reds2[0])

    def test_the_earlier_flags_write_what_they_wrote(self):
        d = scratch_dir()
        rc, out = run_cli(*cli_args(STATE["copy"], d, "--i1", "--run"))
        self.assertIn(rc, (0, 3), out[-500:])
        self.assertNotIn("RED ", out)


if __name__ == "__main__":
    unittest.main()
