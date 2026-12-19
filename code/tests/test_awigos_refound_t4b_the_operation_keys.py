# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: engine-tests · OS-architecture vocabulary (a script that writes the cell of each operation definition as a class membership of the operation, the declared
# kind, default and structural mark of an input as parameter rows on the input, and the anchor guard as a parameter row on the operation, drops the keys, and proves over a scratch copy of the founding pack that no value
# is lost). HOST ONLY: scratch copies, no guest, no boot, no lock.
# NON-GOAL: no offensive capability. Full declaration: SCOPE-STATEMENT.md.
"""AWIG-REFOUND-T4B - THE TABLE WRITES THE FOUR OPERATION KEYS NO PLAN OWNED (CELL, PARAM_KINDS, PARAM_DEFAULTS, ANCHOR_GUARD) AS ROWS AND A SCRATCH RUN SHOWS NONE IS LOST: tools/refound/table_gen.py --opkeys.
(the plan, sha256 b2366fad0c6ce5ec4dd4eadf4adf56ec1413dcb168e245898f819033144542de, 44 lines, countersigned at board :8349 on archi's four meanings, with the name delta of archi :8385: an input's value kind is
param:value-kind and NOT param:kind. The binding read for tests/suite_classes.py is the tool's path: tools/refound/table_gen.py.)

HOST ONLY. The real pack (src/awigos/founding/founding-pack.json) is only COPIED, once, into a scratch folder this module makes and removes by its explicit path; every run is over the copy.
Every expected value is typed by hand from the unit's A0 census and A2 runs (taken by command before this module was written), never read back from the tool (rule 16).

  V0  static: the tool source carries the provenance header, opens no path of the plans folder, none of the old estate name; this module none; the constants are the rulings and the name delta (:8385).
  V1  THE CENSUS: the five keys by hand (99 cells S, 19 kinds on 14 operations, 20 defaults on 16, 1 guard, 94 structural of which 93 are derivable); Appendix A's rows agree; a changed row, a changed count, an early-held
      name, an eleventh held default and the strict reading refuse.
  V2  THE READING: the account of each entry; the cases that hold (null, an empty list, false), that are a path variable or a thing, that are a word; the inputs with no declaration row.
  V3  THE TABLE: 158 lines R1213 to R1370, each preceded by its reasoning comment; typed lines by hand; the table's own check is green and red for a missing line and a missing comment.
  V4  THE NAMES: 4 attribute names with the type reference, 1 cell class, 12 labels, born before first use; param:value-kind and not param:kind.
  V5  THE SCRATCH RUN, THIS PART ALONE: 276 rows in, 428 out; the oracle and the inverse; every check green; two runs byte-equal.
  V6  THE PLANTS: PLANT 1 a cell dropped, PLANT 2 a default changed by one letter, PLANT 3 a kind on the wrong input, PLANT 4 a comment removed, PLANT 5 the name param:kind used, PLANT 6 a structural mark removed,
      PLANT 7 a guard member changed, PLANT 8 a row for a held default, and the direct plants on the output; each reds its check; the control is green.
  V7  THE COMBINED RUN (the first half and parts one to five, then this part): 276 in, 1639 out; the earlier output is part five's recorded combined pack; the keys gone; the held list; the premise.
  V8  THE LAW: the tool refuses a pack or an output folder under src/, writes nothing with --check, refuses --opkeys with another part but --names; the names part reads the chain with this part in it; the real pack is byte-equal.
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
TOOL = os.path.join(REPO, "tools", "refound", "table_gen.py")
PACK = os.path.join(REPO, "src", "awigos", "founding", "founding-pack.json")
C1 = os.path.join(REPO, "planning", "evidence", "AWIG-REFOUND-C1-THE-CALL-CENSUS-THE-PAYLOAD-FIELD-CENSUS-AND-THE-PILOT-FIT-SPIKE")
Q4 = os.path.join(C1, "Q4.txt")
PATHS = os.path.join(C1, "commands", "q4-paths.tsv")
Q3 = os.path.join(C1, "commands", "q3-table.tsv")
OVERRIDES = os.path.join(REPO, "tools", "refound", "papers_overrides.tsv")
APPENDIX = os.path.join(REPO, "planning", "method", "AWIG-REFOUND-PAPER-ONE-APPENDIX-A.md")

# typed by hand from the unit's A0 census and A2 runs
PACK_SHA = "312a351f98c2177935b7d5a97282a0e925d8da5db147d00c47f1eafe5fa7e8a3"
ALONE_PACK_SHA = "2b4bbfe823547df2108b3051a63881169ebb6f516c715636d94b8d3ef498fdbf"
# sitting 5-1g: the two pack hashes, the earlier and combined row counts and the id range of the old list are retired (see the RETIRED notes below); the counts that stay are the input rows, the rows this part adds and its line count
ROWS_IN, ALONE_OUT, INSERTED, LINES = 276, 428, 152, 158
KIND_LINES = {"NAMEBIRTH": 4, "CLASSBIRTH": 1, "LABELBIRTH": 12, "CELL": 99, "KIND": 19, "DEFAULT": 12, "GUARD": 1, "STRUCT": 4, "DROP": 5, "DROPKEY": 1}
APPENDIX_COUNTS = {"A050": ("definition.cell", 99), "A048": ("definition.anchor_guard", 1), "A132": ("definition.param_defaults", 16), "A133": ("definition.param_defaults.<param>", 16),
                   "A134": ("definition.param_kinds", 14), "A135": ("definition.param_kinds.<param>", 14), "A157": ("definition.structural_params", 94), "A158": ("definition.structural_params[]", 94)}
# every value kind of the pack, in pack order: (operation, input, kind)
KINDS = [("op:AMEND-BUDGET", "ceiling", "quantity"), ("op:MEM-GRANT", "size", "quantity"), ("op:CREATE-RULE", "value", "text"), ("op:CREATE-RULE", "text", "text"), ("op:DICT-ENTRY", "term", "text"),
         ("op:VERIFY-ACCOUNT", "target", "text"), ("op:VERIFY-ACCOUNT", "evidence_kind", "text"), ("op:FILE-TRUNCATE", "length", "quantity"), ("op:FILE-XATTR-SET", "value", "bytes"),
         ("op:FILE-XATTR-LAW", "value", "text"), ("op:FILE-LOCK", "length", "quantity"), ("op:FILE-UNLOCK", "length", "quantity"), ("op:FILE-READ-AGGREGATE", "bytes", "quantity"),
         ("op:DECLARE-INTAKE", "max_arrivals", "measurement"), ("op:DECLARE-INTAKE", "arrivals_per_admitted_act", "measurement"), ("op:DEVICE-INTAKE-COVER", "arrival_count", "measurement"),
         ("op:DEVICE-INTAKE-COVER", "byte_total", "measurement"), ("op:RECEIPT", "disclosure_level", "text"), ("op:RECEIPT", "address_form", "text")]
# every default of the pack, in pack order: (operation, input, value, input has a declaration row, account)
DEFAULTS = [("op:MEM-GRANT", "holder", "$actor", False, "DREF"), ("op:MEM-GRANT", "prot", "rw", False, "DLABEL"), ("op:SCHED-ADMIT", "priority", "normal", False, "DLABEL"),
            ("op:SCHED-HALT", "scope", "system", False, "DLABEL"), ("op:SCHED-RESUME", "scope", "system", False, "DLABEL"), ("op:COMMS-OPEN", "endpoints", [], False, "HELD"),
            ("op:SHM-GRANT", "grantees", [], False, "HELD"), ("op:SHM-GRANT", "mode", "rw", False, "DLABEL"), ("op:FILE-CREATE", "perm", "644", True, "DLABEL"),
            ("op:FILE-CREATE", "node_type", "file", True, "DLABEL"), ("op:CREATE-RULE", "exclusive", False, True, "HELD"), ("op:COMPARE", "basis", None, False, "HELD"),
            ("op:DICT-ENTRY", "tags", None, False, "HELD"), ("op:DICT-ENTRY", "definition_ref", None, False, "HELD"), ("op:CREATE-ROLE", "space", "space:root", False, "DREF"),
            ("op:GRANT", "role", None, False, "HELD"), ("op:ANSWER-RETURNED", "claimed_crossing", None, False, "HELD"), ("op:FILE-MKDIR", "perm", "755", True, "DLABEL"),
            ("op:FILE-XATTR-LAW", "space", "space:root", True, "DREF"), ("op:SESSION-OPEN", "account", "$actor", True, "DREF")]
HELD_OPS = ["op:COMMS-OPEN", "op:SHM-GRANT", "op:CREATE-RULE", "op:COMPARE", "op:DICT-ENTRY", "op:GRANT", "op:ANSWER-RETURNED"]
LABELS = ["label:value-kind:quantity", "label:default:prot:rw", "label:default:priority:normal", "label:default:scope:system", "label:default:mode:rw", "label:default:node_type:file",
          "label:default:perm:644", "label:value-kind:text", "label:default:perm:755", "label:value-kind:bytes", "label:anchor-guard:post-state", "label:value-kind:measurement"]
ATTR_NAMES = ["param:value-kind", "param:default", "param:structural", "param:anchor-guard"]
FIVE = ("cell", "param_kinds", "param_defaults", "anchor_guard", "structural_params")

SCRATCH = []
_N = itertools.count(1)


def scratch_dir():
    d = tempfile.mkdtemp(prefix="awigos-t4b-test-")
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
    spec = importlib.util.spec_from_file_location("t4b_table_gen_under_test_%d" % next(_N), TOOL)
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
    res = TG.papers.build(Q4, PATHS, Q3, OVERRIDES, 359, 737)
    t2 = TG.make_plan(doc, TG.first_half(res, app_rows, app_counts))
    ch = TG.opkeys_chain(doc, t2, app_rows)
    names, things = TG.ok_earlier_names(ch["p4"], ch["p6"], ch["p7"]), TG.ok_earlier_things(ch["p4"], ch["p6"], ch["p7"])
    plan = TG.opkeys_plan(doc, app_rows, ch["p7"]["last_id"] + 1, names, things)
    table = TG.render_opkeys_table(plan, ["x"])
    early = "\n".join([TG.render_table(t2, TG.first_half_head(t2, PACK_SHA)), TG.render_links_table(ch["links"], ["x"]), TG.render_inputs_table(ch["p4"], ["x"]), TG.render_checks_table(ch["p5"], ["x"]),
                       TG.render_blobs_table(ch["p6"], ["x"]), TG.render_templates_table(ch["p7"], ["x"])])
    alone_path, both_path, early_path = os.path.join(d, "ALONE.txt"), os.path.join(d, "BOTH.txt"), os.path.join(d, "EARLIER.txt")
    write(alone_path, table)
    write(both_path, early + "\n" + table)
    write(early_path, early)
    STATE.update(dir=d, copy=copy_path, doc=doc, app_rows=app_rows, plan=plan, chain=ch, names=names, things=things, table=table, early=early, t2=t2)
    STATE["earlier"] = TG.run_scratch(copy_path, early_path, PATHS, os.path.join(d, "earlier"))
    STATE["r1"] = TG.run_scratch(copy_path, alone_path, PATHS, os.path.join(d, "run1"))
    STATE["r2"] = TG.run_scratch(copy_path, alone_path, PATHS, os.path.join(d, "run2"))
    STATE["out1"], STATE["out2"] = os.path.join(d, "run1"), os.path.join(d, "run2")
    STATE["c1"] = TG.run_scratch(copy_path, both_path, PATHS, os.path.join(d, "comb1"))
    STATE["c2"] = TG.run_scratch(copy_path, both_path, PATHS, os.path.join(d, "comb2"))
    STATE["cout1"], STATE["cout2"] = os.path.join(d, "comb1"), os.path.join(d, "comb2")


def rows_of(doc):
    return TG.all_rows(doc)


def ops_of(doc):
    return [r for r in rows_of(doc) if r["action"] == "CREATE-OP"]


def op_row(doc, name):
    return next(r for r in ops_of(doc) if r["object"] == name)


def run_cli(*args):
    r = subprocess.run([sys.executable, "-I", TOOL] + list(args), capture_output=True, text=True, cwd=REPO, env=dict(os.environ, PYTHONDONTWRITEBYTECODE="1"))
    return r.returncode, r.stdout + r.stderr


def cli_args(pack, out=None, *extra):
    a = ["--pack", pack, "--q4", Q4, "--paths", PATHS, "--q3", Q3, "--overrides", OVERRIDES, "--appendix", APPENDIX, "--inventory", PATHS]
    if out:
        a += ["--out", out]
    return a + list(extra)


def run_text(text, early_text=None):
    d = scratch_dir()
    p = os.path.join(d, "table.txt")
    pre = STATE["early"] if early_text is None else early_text
    write(p, (pre + "\n" + text) if pre else text)
    return TG.run_scratch(STATE["copy"], p, PATHS, os.path.join(d, "out"))[2]


def checks(text, early_text=None):
    """The three checks a plant aims at: (i)(ii) every value one account and each key rebuilt, the born names, the table's own check."""
    out = run_text(text, early_text)
    _c, _po, items = TG.ok_findings(STATE["doc"], out, True)
    _a, _cl, _l, names_p = TG.ok_names_findings(STATE["doc"], out)
    return items, names_p, TG.check_opkeys_table_text(text, STATE["plan"], STATE["app_rows"])


def direct(doc_out):
    _c, _po, items = TG.ok_findings(STATE["doc"], doc_out, True)
    _a, _cl, _l, names_p = TG.ok_names_findings(STATE["doc"], doc_out)
    return items, names_p


def line_of(kind, op, ref_end=None):
    return next(l for l in STATE["plan"]["lines"] if l["kind"] == kind and l["op"] == op and (ref_end is None or l["ref"].endswith(ref_end)))


def without(lids):
    raw = STATE["table"].split("\n")
    skip = set()
    for lid in lids:
        i = next(k for k, l in enumerate(raw) if l.startswith(lid + " IF "))
        skip.update((i - 1, i))
    return "\n".join(l for k, l in enumerate(raw) if k not in skip)


def analysis(name):
    return next(a for a in STATE["plan"]["analyses"].values() if a["object"] == name)


def cdoc():
    return copy.deepcopy(STATE["c1"][2])


def block(doc, name):
    return TG._groups(rows_of(doc))[name]


def entries(name, key=None):
    return [e for e in analysis(name)["entries"] if key is None or e["key"] == key]


def fresh_plan(doc=None, app_rows=None, names=None, things=None):
    return TG.opkeys_plan(doc or STATE["doc"], app_rows or STATE["app_rows"], STATE["plan"]["first_id"], STATE["names"] if names is None else names, STATE["things"] if things is None else things)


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

    def test_the_constants_are_the_rulings_and_the_name_delta(self):
        self.assertEqual((TG.OK_RULING, TG.OK_NAME_RULING), (":8349", ":8385"))
        self.assertEqual((TG.KIND_ATTR, TG.DEFAULT_ATTR, TG.STRUCT_ATTR, TG.GUARD_ATTR), ("value-kind", "default", "structural", "anchor-guard"))
        self.assertEqual(TG.pname(TG.KIND_ATTR), "param:value-kind")
        self.assertNotEqual(TG.pname(TG.KIND_ATTR), "param:kind")
        self.assertEqual((TG.CELL_CLASS, TG.KIND_LABEL, TG.DEFAULT_LABEL, TG.GUARD_LABEL), ("class:", "label:value-kind:", "label:default:", "label:anchor-guard:"))
        self.assertEqual((TG.OK_HELD_MAX, TG.OK_WORDS_AS_LABELS), (10, True))
        self.assertEqual(TG.OK_KEYS, FIVE)


    def test_t6bs_param_kind_stays_t6bs(self):
        self.assertEqual(TG.templates_plan.__name__, "templates_plan")
        names = [a["name"] for a in STATE["chain"]["p7"]["attr_names"]]
        self.assertIn("param:kind", names)
        self.assertNotIn("param:kind", [a["name"] for a in STATE["plan"]["attr_names"]])


class TestV1TheCensus(unittest.TestCase):
    def test_the_cell_is_s_in_all_99_operations(self):
        self.assertEqual([r["payload"]["definition"]["cell"] for r in ops_of(STATE["doc"])], ["S"] * 99)

    def test_the_param_kinds_by_hand(self):
        got = [(r["object"], k, v) for r in ops_of(STATE["doc"]) for k, v in r["payload"]["definition"].get("param_kinds", {}).items()]
        self.assertEqual(got, KINDS)
        self.assertEqual(len(set(o for o, _k, _v in got)), 14)
        self.assertEqual(sorted(set(v for _o, _k, v in got)), sorted(TG.OK_KIND_SET))

    def test_every_kind_names_a_declared_param(self):
        for r in ops_of(STATE["doc"]):
            d = r["payload"]["definition"]
            for k in d.get("param_kinds", {}):
                self.assertIn(k, d["params"], r["object"])

    def test_the_param_defaults_by_hand(self):
        got = [(r["object"], k, v) for r in ops_of(STATE["doc"]) for k, v in r["payload"]["definition"].get("param_defaults", {}).items()]
        self.assertEqual(got, [(o, i, v) for o, i, v, _d, _a in DEFAULTS])
        self.assertEqual(len(set(o for o, _i, _v in got)), 16)
        for o, i, v, decl, _a in DEFAULTS:
            self.assertEqual(i in op_row(STATE["doc"], o)["payload"]["definition"]["params"], decl, (o, i))

    def test_fourteen_of_twenty_defaults_name_an_input_with_no_declaration(self):
        self.assertEqual(sum(1 for d in DEFAULTS if not d[3]), 14)
        self.assertEqual(len(DEFAULTS), 20)

    def test_the_anchor_guard_is_post_state_on_overturn_alone(self):
        self.assertEqual([(r["object"], r["payload"]["definition"]["anchor_guard"]) for r in ops_of(STATE["doc"]) if "anchor_guard" in r["payload"]["definition"]], [("op:OVERTURN", "post-state")])

    def test_structural_params_94_carry_93_derive_and_one_does_not(self):
        carriers = [r for r in ops_of(STATE["doc"]) if "structural_params" in r["payload"]["definition"]]
        self.assertEqual(len(carriers), 94)
        non = [r["object"] for r in carriers if not TG._ok_derivable(r)]
        self.assertEqual(non, ["op:CREATE-RELATIONSHIP"])
        self.assertEqual(op_row(STATE["doc"], "op:CREATE-RELATIONSHIP")["payload"]["definition"]["structural_params"], ["subject", "object", "geometry", "zone"])

    def test_the_earlier_lines_leave_structural_params_on_that_one_operation_alone(self):
        prev = STATE["earlier"][2]
        self.assertEqual([r["object"] for r in ops_of(prev) if "structural_params" in r["payload"]["definition"]], ["op:CREATE-RELATIONSHIP"])
        for key in ("cell", "param_kinds", "param_defaults", "anchor_guard"):
            self.assertEqual([r["object"] for r in ops_of(prev) if key in r["payload"]["definition"]], [r["object"] for r in ops_of(STATE["doc"]) if key in r["payload"]["definition"]], key)
        self.assertEqual(TG.ok_premise_findings(STATE["doc"], prev), [])

    # RETIRED (sitting 5-1g, owner ruling 2026-12-12 'every test step must be justified by quality', board :13573): test_the_earlier_output_is_part_fives_recorded_combined_pack held two pins only, the pack hash (57d142f6...) and the row count (1487) of an old list. The guard of the premise it named: the premise test above (ok_premise_findings over the earlier output) and the figures of the whole output at mgr's close run.

    def test_the_appendix_rows_part_five_b_cites_agree_with_the_pack(self):
        for aid, (field, n) in APPENDIX_COUNTS.items():
            a = STATE["app_rows"][aid]
            self.assertEqual((a[2], a[3], int(a[5].split("/")[0])), ("CREATE-OP", field, n), aid)
        self.assertEqual(dict((a, f) for ids in TG.OK_AIDS.values() for a, f in ids), dict((a, f) for a, (f, _n) in APPENDIX_COUNTS.items()))

    def _bad_appendix(self, aid, old, new):
        text = read(APPENDIX).decode("utf-8")
        row = [ln for ln in text.split("\n") if ln.startswith("| %s |" % aid)][0]
        d = scratch_dir()
        p = os.path.join(d, "appendix-bad.md")
        write(p, text.replace(row, row.replace(old, new, 1)))
        rows, _c = TG.read_appendix(p)
        return rows

    def test_a_changed_appendix_field_refuses(self):
        rows = self._bad_appendix("A134", "| definition.param_kinds |", "| definition.param_kind |")
        with self.assertRaises(TG.Refusal) as cm:
            fresh_plan(app_rows=rows)
        self.assertIn("A134", str(cm.exception))

    def test_a_changed_appendix_pack_count_refuses(self):
        rows = self._bad_appendix("A050", "| 99/99 |", "| 98/99 |")
        with self.assertRaises(TG.Refusal) as cm:
            fresh_plan(app_rows=rows)
        self.assertIn("A050", str(cm.exception))

    def test_a_pack_that_already_holds_a_name_this_part_births_refuses(self):
        for row in ({"actor": "x", "action": "CREATE-INFO", "object": "class:structured", "rule_cited": "R", "payload": {}},
                    {"actor": "x", "action": "CREATE-INFO", "object": "o", "target": "label:default:perm:644", "rule_cited": "R", "payload": {}},
                    {"actor": "x", "action": "CREATE-INFO", "object": "param:value-kind", "rule_cited": "R", "payload": {}}):
            doc = copy.deepcopy(STATE["doc"])
            doc["steps"][0]["records"].append(row)
            with self.assertRaises(TG.Refusal):
                fresh_plan(doc=doc)

    def test_a_label_an_earlier_part_holds_refuses(self):
        with self.assertRaises(TG.Refusal) as cm:
            fresh_plan(things=set(STATE["things"]) | set(["label:value-kind:text"]))
        self.assertIn("label:value-kind:text", str(cm.exception))

    def test_a_name_an_earlier_part_births_after_this_parts_first_use_refuses(self):
        names = copy.deepcopy(STATE["names"])
        names["param:default"] = {"status": "BORN", "first": 10 ** 6}
        with self.assertRaises(TG.Refusal) as cm:
            fresh_plan(names=names)
        self.assertIn("param:default", str(cm.exception))

    def test_a_name_an_earlier_part_lists_untyped_is_listed_untyped_and_not_born(self):
        names = copy.deepcopy(STATE["names"])
        names["param:default"] = {"status": "UNTYPED", "first": None}
        plan = fresh_plan(names=names)
        self.assertEqual([a["status"] for a in plan["attr_names"] if a["name"] == "param:default"], ["UNTYPED"])
        self.assertNotIn("param:default", [ln["tmpl"]["object"] for ln in plan["lines"] if ln["kind"] == "NAMEBIRTH"])

    def test_an_eleventh_held_default_stops_at_stop_b(self):
        doc = copy.deepcopy(STATE["doc"])
        op_row(doc, "op:GRANT")["payload"]["definition"]["param_defaults"].update({"a1": None, "a2": None, "a3": None})
        with self.assertRaises(TG.Refusal) as cm:
            fresh_plan(doc=doc)
        self.assertIn("STOP (b)", str(cm.exception))
        self.assertIn("11 default values", str(cm.exception))

    def test_the_strict_reading_holds_sixteen_and_stops_at_stop_b(self):
        keep = TG.OK_WORDS_AS_LABELS
        TG.OK_WORDS_AS_LABELS = False
        try:
            with self.assertRaises(TG.Refusal) as cm:
                fresh_plan()
        finally:
            TG.OK_WORDS_AS_LABELS = keep
        self.assertIn("STOP (b)", str(cm.exception))
        self.assertIn("16 default values", str(cm.exception))

    def test_a_pack_with_two_equal_operation_rows_refuses(self):
        doc = copy.deepcopy(STATE["doc"])
        rows = rows_of(doc)
        ops = [r for r in rows if r["action"] == "CREATE-OP"]
        ops[1]["object"] = ops[0]["object"]
        with self.assertRaises(TG.Refusal):
            fresh_plan(doc=doc)


class TestV2TheReading(unittest.TestCase):
    def test_the_account_of_each_default(self):
        for o, i, v, decl, acct in DEFAULTS:
            es = [e for e in entries(o, "param_defaults") if e["ref"] == "param_defaults.%s" % i]
            self.assertEqual(len(es), 1, (o, i))
            self.assertEqual(es[0]["acct"][0], acct, (o, i))
            self.assertEqual(es[0]["acct"][3], decl, (o, i))

    def test_totals_for_the_defaults(self):
        tot = {}
        for a in STATE["plan"]["analyses"].values():
            for e in a["entries"]:
                if e["key"] == "param_defaults":
                    tot[e["acct"][0]] = tot.get(e["acct"][0], 0) + 1
        self.assertEqual(tot, {"DLABEL": 8, "DREF": 4, "HELD": 8})

    def test_the_value_classes(self):
        things = STATE["plan"]["thing_names"]
        cls = lambda v: TG.ok_default_class(v, things)[0]
        self.assertEqual([cls("$actor"), cls("space:root"), cls("rw"), cls("644"), cls(None), cls([]), cls(False), cls(True), cls(0), cls(""), cls({})],
                         ["REF", "REF", "LABEL", "LABEL", "HELD", "HELD", "HELD", "HELD", "HELD", "HELD", "HELD"])
        self.assertEqual(cls("$"), "LABEL")                      # a lone dollar is a word, not a path variable
        self.assertEqual(cls("a{b}"), "HELD")

    def test_totals_for_the_kinds_the_guard_and_the_structural_marks(self):
        tot = {}
        for a in STATE["plan"]["analyses"].values():
            for e in a["entries"]:
                tot[(e["key"], e["acct"][0])] = tot.get((e["key"], e["acct"][0]), 0) + 1
        self.assertEqual(tot, {("cell", "CELL"): 99, ("param_kinds", "KIND"): 19, ("param_defaults", "DLABEL"): 8, ("param_defaults", "DREF"): 4, ("param_defaults", "HELD"): 8,
                               ("anchor_guard", "GUARD"): 1, ("structural_params", "DERIVED"): 93, ("structural_params", "STRUCT"): 4})

    def test_the_drop_mode_per_operation(self):
        modes = dict((a["object"], a["drop"]) for a in STATE["plan"]["analyses"].values())
        self.assertEqual(modes["op:SHM-GRANT"]["param_defaults"], "KEYS")
        self.assertEqual(analysis("op:SHM-GRANT")["drop_names"], {"param_defaults": ["mode"]})
        for o in HELD_OPS:
            if o != "op:SHM-GRANT":
                self.assertEqual(modes[o]["param_defaults"], "NONE", o)
        for o in ("op:MEM-GRANT", "op:SCHED-ADMIT", "op:SCHED-HALT", "op:SCHED-RESUME", "op:FILE-CREATE", "op:CREATE-ROLE", "op:FILE-MKDIR", "op:FILE-XATTR-LAW", "op:SESSION-OPEN"):
            self.assertEqual(modes[o]["param_defaults"], "WHOLE", o)
        self.assertEqual(modes["op:CREATE-RELATIONSHIP"]["structural_params"], "WHOLE")
        self.assertEqual(modes["op:REGISTER-CAPABILITY"]["structural_params"], "NONE")
        self.assertEqual(sum(1 for m in modes.values() if m["cell"] == "WHOLE"), 99)

    def test_a_cell_outside_the_plain_words_is_held(self):
        doc = copy.deepcopy(STATE["doc"])
        op_row(doc, "op:MEM-PROTECT")["payload"]["definition"]["cell"] = "U{s}"
        plan = fresh_plan(doc=doc)
        a = next(a for a in plan["analyses"].values() if a["object"] == "op:MEM-PROTECT")
        self.assertEqual(a["entries"][0]["acct"][0], "HELD")
        self.assertEqual(a["drop"]["cell"], "NONE")

    def test_a_kind_naming_an_undeclared_input_is_held(self):
        doc = copy.deepcopy(STATE["doc"])
        op_row(doc, "op:MEM-GRANT")["payload"]["definition"]["param_kinds"]["nowhere"] = "text"
        plan = fresh_plan(doc=doc)
        a = next(a for a in plan["analyses"].values() if a["object"] == "op:MEM-GRANT")
        self.assertEqual([e["acct"][0] for e in a["entries"] if e["key"] == "param_kinds"], ["KIND", "HELD"])
        self.assertEqual(a["drop"]["param_kinds"], "KEYS")

    def test_a_guard_that_is_a_list_has_one_row_per_member(self):
        doc = copy.deepcopy(STATE["doc"])
        op_row(doc, "op:OVERTURN")["payload"]["definition"]["anchor_guard"] = ["post-state", "second"]
        plan = fresh_plan(doc=doc)
        a = next(a for a in plan["analyses"].values() if a["object"] == "op:OVERTURN")
        self.assertEqual([e["acct"] for e in a["entries"] if e["key"] == "anchor_guard"], [("GUARD", "post-state"), ("GUARD", "second")])

    def test_an_operation_with_a_structural_list_that_is_not_derivable_gets_a_row_per_input(self):
        a = analysis("op:CREATE-RELATIONSHIP")
        self.assertEqual([e["acct"] for e in a["entries"] if e["key"] == "structural_params"],
                         [("STRUCT", "subject", True), ("STRUCT", "object", True), ("STRUCT", "geometry", True), ("STRUCT", "zone", True)])

    def test_the_kinds_of_one_operation_keep_their_order(self):
        self.assertEqual([e["acct"][1:] for e in entries("op:DECLARE-INTAKE", "param_kinds")], [("max_arrivals", "measurement"), ("arrivals_per_admitted_act", "measurement")])


class TestV3TheTable(unittest.TestCase):
    def test_the_lines_and_their_kinds(self):
        lines = STATE["plan"]["lines"]
        self.assertEqual(len(lines), LINES)
        # RETIRED (sitting 5-1g, owner ruling 2026-12-12 'every test step must be justified by quality', board :13573): the pin of the id range of an old list (R1213 to R1370); the line count above stays, and the ids are one run from the plan's own first id (the first id follows part five's last: test_the_ids_follow_part_five).
        self.assertEqual([ln["lid"] for ln in lines], ["R%d" % n for n in range(STATE["plan"]["first_id"], STATE["plan"]["first_id"] + LINES)])
        kinds = {}
        for ln in lines:
            kinds[ln["kind"]] = kinds.get(ln["kind"], 0) + 1
        self.assertEqual(kinds, KIND_LINES)
        self.assertEqual(STATE["plan"]["last_id"], STATE["plan"]["first_id"] + LINES - 1)

    def test_the_ids_follow_part_five(self):
        # RETIRED (sitting 5-1g, owner ruling 2026-12-12 'every test step must be justified by quality', board :13573): the pin of the old id (this part's first, 1213, as the one after part five's last 1212); the property stays as the relation.
        self.assertEqual(STATE["chain"]["p7"]["last_id"], STATE["plan"]["first_id"] - 1)

    def test_every_line_has_its_comment_directly_before_it(self):
        raw = STATE["table"].split("\n")
        for k, l in enumerate(raw):
            m = re.match(r"(R\d+) IF ", l)
            if m:
                self.assertTrue(raw[k - 1].startswith("# %s | ids " % m.group(1)), l[:60])

    def test_the_comments_name_the_key_the_reader_and_the_ruling(self):
        raw = STATE["table"].split("\n")
        for ln in STATE["plan"]["lines"]:
            if ln["kind"] in ("CELL", "KIND", "DEFAULT", "GUARD", "STRUCT", "DROP", "DROPKEY"):
                c = next(raw[k - 1] for k, l in enumerate(raw) if l.startswith(ln["lid"] + " IF "))
                self.assertIn("ruling: :8349", c)
                self.assertIn(".py:", c)
                self.assertIn(ln["key"] if ln["key"] else "", c)

    def test_the_table_text_is_the_plans_and_its_own_check_is_green(self):
        self.assertEqual(TG.check_opkeys_table_text(STATE["table"], STATE["plan"], STATE["app_rows"]), [])
        self.assertEqual(TG.opkeys_generation_conservation(STATE["plan"]), [])

    def test_a_missing_line_and_a_missing_comment_red_the_tables_own_check(self):
        ln = line_of("CELL", "op:MEM-GRANT")
        self.assertTrue(TG.check_opkeys_table_text(without([ln["lid"]]), STATE["plan"], STATE["app_rows"]))
        raw = STATE["table"].split("\n")
        i = next(k for k, l in enumerate(raw) if l.startswith(ln["lid"] + " IF "))
        self.assertTrue(TG.check_opkeys_table_text("\n".join(raw[:i - 1] + raw[i:]), STATE["plan"], STATE["app_rows"]))

    def test_typed_lines_by_hand(self):
        cell = line_of("CELL", "op:MEM-GRANT")
        self.assertEqual(cell["text"], cell["lid"] + ' IF action is CREATE-OP AND object is "op:MEM-GRANT" THEN INSERT AFTER row WITH '
                         '{"actor":"@actor","action":"CREATE-RELATIONSHIP","object":"@object","target":"class:structured","rule_cited":"@rule_cited","payload":{"geometry":"IN","side":"input"}}')
        kind = line_of("KIND", "op:MEM-GRANT", "size")
        self.assertEqual(kind["text"], kind["lid"] + ' IF action is CREATE-OP AND object is "op:MEM-GRANT" THEN INSERT AFTER row WITH '
                         '{"actor":"@actor","action":"parameter","object":"@object","target":"param:value-kind","rule_cited":"@rule_cited","payload":{"on":"param:size","value":"label:value-kind:quantity"}}')
        dflt = line_of("DEFAULT", "op:SHM-GRANT", "mode")
        self.assertEqual(dflt["text"], dflt["lid"] + ' IF action is CREATE-OP AND object is "op:SHM-GRANT" THEN INSERT AFTER row WITH '
                         '{"actor":"@actor","action":"parameter","object":"@object","target":"param:default","rule_cited":"@rule_cited","payload":{"on":"param:mode","value":"label:default:mode:rw"}}')
        ref = line_of("DEFAULT", "op:SESSION-OPEN", "account")
        self.assertIn('"payload":{"on":"param:account","value":"$actor"}', ref["text"])
        guard = line_of("GUARD", "op:OVERTURN")
        self.assertEqual(guard["text"], guard["lid"] + ' IF action is CREATE-OP AND object is "op:OVERTURN" THEN INSERT AFTER row WITH '
                         '{"actor":"@actor","action":"parameter","object":"@object","target":"param:anchor-guard","rule_cited":"@rule_cited","payload":{"value":"label:anchor-guard:post-state"}}')
        struct = line_of("STRUCT", "op:CREATE-RELATIONSHIP", "[]:zone")
        self.assertIn('"target":"param:structural"', struct["text"])
        self.assertIn('"payload":{"on":"param:zone","value":"yes"}', struct["text"])

    def test_the_drop_lines_by_hand(self):
        drops = dict((ln["key"] + ("." + ln["sub"] if ln["kind"] == "DROPKEY" else ""), ln) for ln in STATE["plan"]["drops"])
        self.assertEqual(sorted(drops), ["anchor_guard", "cell", "param_defaults", "param_defaults.mode", "param_kinds", "structural_params"])
        self.assertEqual(drops["cell"]["text"], drops["cell"]["lid"] + " IF action is CREATE-OP AND payload.definition has cell THEN DROP payload.definition.cell")
        self.assertEqual(sorted(drops["param_defaults"]["kept_on"]), sorted(HELD_OPS))
        self.assertEqual(drops["structural_params"]["only_on"], ["op:CREATE-RELATIONSHIP"])
        self.assertEqual(drops["param_defaults.mode"]["text"], drops["param_defaults.mode"]["lid"] + ' IF action is CREATE-OP AND object is "op:SHM-GRANT" THEN DROP payload.definition.param_defaults.mode')
        self.assertEqual([drops[k]["carry"] for k in ("cell", "param_kinds", "param_defaults", "anchor_guard", "structural_params")], [99, 14, 9, 1, 1])

    def test_no_line_carries_a_hash_an_id_or_a_time(self):
        for ln in STATE["plan"]["lines"]:
            self.assertIsNone(TG.TIMEY.search(ln["text"]), ln["text"])
            self.assertIsNone(re.search(r"\b[0-9a-f]{32,}\b", ln["text"]))

    def test_a_row_per_operation_for_the_cell_in_pack_order(self):
        cells = [ln["op"] for ln in STATE["plan"]["lines"] if ln["kind"] == "CELL"]
        self.assertEqual(cells, [r["object"] for r in ops_of(STATE["doc"])])


class TestV4TheNames(unittest.TestCase):
    def test_the_attribute_names_are_born_with_the_type_reference_and_param_kind_is_not_among_them(self):
        births = [ln for ln in STATE["plan"]["lines"] if ln["kind"] == "NAMEBIRTH"]
        self.assertEqual(sorted(ln["tmpl"]["object"] for ln in births), sorted(ATTR_NAMES))
        for ln in births:
            self.assertEqual(ln["tmpl"]["payload"], {"type": "reference"})
        self.assertNotIn("param:kind", [ln["tmpl"]["object"] for ln in STATE["plan"]["lines"] if ln["kind"] in ("NAMEBIRTH", "LABELBIRTH", "CLASSBIRTH")])

    def test_the_cell_class_and_the_twelve_labels_are_born_with_no_type(self):
        cls = [ln for ln in STATE["plan"]["lines"] if ln["kind"] == "CLASSBIRTH"]
        self.assertEqual([ln["tmpl"]["object"] for ln in cls], ["class:structured"])
        labels = [ln for ln in STATE["plan"]["lines"] if ln["kind"] == "LABELBIRTH"]
        self.assertEqual(sorted(ln["tmpl"]["object"] for ln in labels), sorted(LABELS))
        for ln in cls + labels:
            self.assertNotIn("payload", ln["tmpl"])

    def test_the_births_stand_before_the_first_operation_that_uses_each(self):
        first = dict((ln["tmpl"]["object"], ln["op"]) for ln in STATE["plan"]["lines"] if ln["kind"] in ("NAMEBIRTH", "CLASSBIRTH", "LABELBIRTH"))
        self.assertEqual(first["class:structured"], "op:REGISTER-CAPABILITY")
        self.assertEqual(first["param:value-kind"], "op:AMEND-BUDGET")
        self.assertEqual(first["label:default:prot:rw"], "op:MEM-GRANT")
        self.assertEqual(first["label:anchor-guard:post-state"], "op:OVERTURN")
        self.assertEqual(first["param:structural"], "op:CREATE-RELATIONSHIP")

    def test_the_names_check_is_green_on_the_combined_output_and_counts(self):
        a, c, l, problems = TG.ok_names_findings(STATE["doc"], STATE["c1"][2])
        self.assertEqual(problems, [])
        self.assertEqual((len(a), len(c), len(l)), (4, 1, 12))

    def test_a_name_born_after_its_first_use_reds_the_names_check(self):
        out = cdoc()
        birth = None
        for s in out["steps"]:
            for i, r in enumerate(s["records"]):
                if r["action"] == "found-name" and r["object"] == "label:value-kind:quantity":
                    birth = s["records"].pop(i)
                    break
            if birth:
                break
        self.assertIsNotNone(birth)
        out["steps"][-1]["records"].append(birth)
        self.assertTrue(any("after its first use" in p for p in direct(out)[1]))

    def test_a_label_born_twice_and_a_label_not_born_red_the_names_check(self):
        out = cdoc()
        for s in out["steps"]:
            for i, r in enumerate(s["records"]):
                if r["action"] == "found-name" and r["object"] == "label:value-kind:bytes":
                    s["records"].insert(i, copy.deepcopy(r))
                    break
            else:
                continue
            break
        self.assertTrue(any("born 2 times" in p for p in direct(out)[1]))
        out = cdoc()
        for s in out["steps"]:
            s["records"] = [r for r in s["records"] if not (r["action"] == "found-name" and r["object"] == "label:default:perm:755")]
        self.assertTrue(any("no birth row" in p for p in direct(out)[1]))


class TestV5TheAloneRun(unittest.TestCase):
    def test_rows_in_and_out(self):
        self.assertEqual(len(rows_of(STATE["doc"])), ROWS_IN)
        self.assertEqual(len(rows_of(STATE["r1"][2])), ALONE_OUT)
        self.assertEqual(ALONE_OUT - ROWS_IN, INSERTED)

    def test_every_check_is_green_alone(self):
        eq = (read(os.path.join(STATE["out1"], "pack-out.json")) == read(os.path.join(STATE["out2"], "pack-out.json")) and read(os.path.join(STATE["out1"], "trail.jsonl")) == read(os.path.join(STATE["out2"], "trail.jsonl")), "eq")
        res, counts, per_op, born = TG.verify_opkeys_run(STATE["doc"], STATE["doc"], STATE["r1"][2], STATE["r1"][1], STATE["plan"], eq, (True, "same"), 0, False)
        self.assertEqual([n for n, ok, _d in res if not ok], [])
        self.assertEqual(len(res), 14)

    def test_the_alone_pack_hash(self):
        self.assertEqual(sha(os.path.join(STATE["out1"], "pack-out.json")), ALONE_PACK_SHA)

    def test_two_runs_are_byte_equal(self):
        for f in ("pack-out.json", "trail.jsonl"):
            self.assertEqual(read(os.path.join(STATE["out1"], f)), read(os.path.join(STATE["out2"], f)))

    def test_the_oracle_and_the_inverse_are_whole(self):
        self.assertEqual(TG.ok_oracle(STATE["doc"], STATE["plan"]), STATE["r1"][2])
        self.assertEqual(TG.restore_before_opkeys(STATE["r1"][2], STATE["doc"], STATE["plan"]), STATE["doc"])

    def test_alone_the_structural_list_stays_on_the_93_derivable_operations(self):
        out = STATE["r1"][2]
        self.assertEqual(sum(1 for r in ops_of(out) if "structural_params" in r["payload"]["definition"]), 93)
        self.assertNotIn("structural_params", op_row(out, "op:CREATE-RELATIONSHIP")["payload"]["definition"])

    def test_the_keys_that_are_gone_alone(self):
        out = STATE["r1"][2]
        self.assertEqual(sum(1 for r in ops_of(out) if "cell" in r["payload"]["definition"]), 0)
        self.assertEqual(sum(1 for r in ops_of(out) if "param_kinds" in r["payload"]["definition"]), 0)
        self.assertEqual(sum(1 for r in ops_of(out) if "anchor_guard" in r["payload"]["definition"]), 0)
        self.assertEqual(sorted(r["object"] for r in ops_of(out) if "param_defaults" in r["payload"]["definition"]), sorted(HELD_OPS))

    def test_the_trail_has_one_record_per_insert_line(self):
        trail = STATE["r1"][1]
        self.assertEqual(trail[0]["rows_inserted"], INSERTED)
        self.assertEqual(trail[0]["dead_lines"], [])
        self.assertEqual(trail[0]["inert_lines"], [])


class TestV7TheCombinedRun(unittest.TestCase):
    def test_rows_in_and_out(self):
        # RETIRED (sitting 5-1g, owner ruling 2026-12-12 'every test step must be justified by quality', board :13573): the pin of the combined row count (1639) of an old list; the rows this part inserts into the earlier output stay pinned at their own count.
        self.assertEqual(len(rows_of(STATE["c1"][2])) - len(rows_of(STATE["earlier"][2])), INSERTED)

    def test_every_check_is_green_combined(self):
        eq = (all(read(os.path.join(STATE["cout1"], f)) == read(os.path.join(STATE["cout2"], f)) for f in ("pack-out.json", "trail.jsonl")), "eq")
        res, counts, per_op, born = TG.verify_opkeys_run(STATE["doc"], STATE["earlier"][2], STATE["c1"][2], STATE["c1"][1], STATE["plan"], eq, (True, "same"), len(rows_of(STATE["earlier"][2])) - ROWS_IN, True)          # sitting 5-1g: the earlier run's own row count, no longer the typed 1487
        self.assertEqual([n for n, ok, _d in res if not ok], [])
        self.assertEqual(len(res), 14)
        self.assertEqual(counts["cell (one class-membership row)"], 99)
        self.assertEqual(counts["kind (one parameter row on the input)"], 19)
        self.assertEqual(counts["default (one parameter row on the input): LABEL"], 8)
        self.assertEqual(counts["default (one parameter row on the input): REF"], 4)
        self.assertEqual(counts["default held (no row, the value stays in the payload)"], 8)
        self.assertEqual(counts["default whose input has a declaration row"], 5)
        self.assertEqual(counts["default whose input has NO declaration row"], 7)
        self.assertEqual(counts["anchor guard member (one parameter row on the operation)"], 1)
        self.assertEqual(counts["structural mark (one parameter row on the input)"], 4)
        self.assertEqual(counts["structural list consumed by T2 (the derivation from the declared inputs)"], 93)

    # RETIRED (sitting 5-1g, owner ruling 2026-12-12 'every test step must be justified by quality', board :13573): test_the_combined_pack_hash held one pin only, the combined pack hash (f41c91bb...) of an old list. The guards: the two runs are byte-equal and every check is green (test_every_check_is_green_combined, with its 14 checks), and the figures of the whole output are the comparison's at mgr's close run.

    def test_the_four_keys_are_gone_except_the_held_defaults_and_structural_is_gone_from_all(self):
        out = STATE["c1"][2]
        for key in ("cell", "param_kinds", "anchor_guard", "structural_params"):
            self.assertEqual(sum(1 for r in ops_of(out) if key in r["payload"]["definition"]), 0, key)
        self.assertEqual(sorted(r["object"] for r in ops_of(out) if "param_defaults" in r["payload"]["definition"]), sorted(HELD_OPS))
        held = {}
        for o, i, v, _d, a in DEFAULTS:
            if a == "HELD":
                held.setdefault(o, {})[i] = v
        for o, h in held.items():
            self.assertEqual(op_row(out, o)["payload"]["definition"]["param_defaults"], h, o)

    def test_each_key_comes_back_from_its_rows(self):
        out = STATE["c1"][2]
        # the cell of every operation
        for r in ops_of(STATE["doc"]):
            g = block(out, r["object"])["after"]
            cells = [{"structured": "S", "unstructured": "U"}[x["target"][len("class:"):]] for x in g if x["action"] == "CREATE-RELATIONSHIP" and x.get("target", "") in ("class:structured", "class:unstructured") and x["payload"].get("side") == "input"]
            self.assertEqual(cells, [r["payload"]["definition"]["cell"]], r["object"])
        # the kinds
        want = {}
        for o, i, k in KINDS:
            want.setdefault(o, {})[i] = k
        for o, kinds in want.items():
            g = block(out, o)["after"]
            got = dict((x["payload"]["on"][len("param:"):], x["payload"]["value"][len("label:value-kind:"):]) for x in g if x["action"] == "parameter" and x.get("target") == "param:value-kind")
            self.assertEqual(got, kinds, o)
        # the defaults: every row plus every held entry gives the old dict
        for o in set(d[0] for d in DEFAULTS):
            g = block(out, o)["after"]
            got = {}
            for x in g:
                if x["action"] == "parameter" and x.get("target") == "param:default":
                    name = x["payload"]["on"][len("param:"):]
                    v = x["payload"]["value"]
                    pre = "label:default:%s:" % name
                    got[name] = v[len(pre):] if v.startswith(pre) else v
            got.update(block(out, o)["row"]["payload"]["definition"].get("param_defaults") or {})
            self.assertEqual(got, dict((i, v) for oo, i, v, _d, _a in DEFAULTS if oo == o), o)
        # the guard and the structural marks
        g = block(out, "op:OVERTURN")["after"]
        self.assertEqual([x["payload"]["value"] for x in g if x.get("target") == "param:anchor-guard"], ["label:anchor-guard:post-state"])
        g = block(out, "op:CREATE-RELATIONSHIP")["after"]
        self.assertEqual([x["payload"]["on"] for x in g if x.get("target") == "param:structural"], ["param:subject", "param:object", "param:geometry", "param:zone"])

    def test_no_other_operation_row_changed_but_by_the_five_keys(self):
        out, prev = STATE["c1"][2], STATE["earlier"][2]
        for r in ops_of(prev):
            o = op_row(out, r["object"])
            a, b = copy.deepcopy(r["payload"]["definition"]), copy.deepcopy(o["payload"]["definition"])
            for key in FIVE:
                a.pop(key, None)
                b.pop(key, None)
            self.assertEqual(a, b, r["object"])

    def test_the_rows_beside_each_operation_keep_the_earlier_order(self):
        out, prev = STATE["c1"][2], STATE["earlier"][2]
        mine_t = ("param:value-kind", "param:default", "param:structural", "param:anchor-guard")
        for r in ops_of(prev):
            before = [(x["action"], x.get("target")) for x in block(prev, r["object"])["after"]]
            after = [(x["action"], x.get("target")) for x in block(out, r["object"])["after"] if not (x.get("target") in mine_t or (x["action"] == "CREATE-RELATIONSHIP" and x.get("target", "") in ("class:structured", "class:unstructured")))]
            self.assertEqual(before, after, r["object"])

    def test_the_premise_holds_and_a_broken_premise_is_found(self):
        self.assertEqual(TG.ok_premise_findings(STATE["doc"], STATE["earlier"][2]), [])
        prev = copy.deepcopy(STATE["earlier"][2])
        op_row(prev, "op:MEM-PROTECT")["payload"]["definition"]["structural_params"] = ["x"]
        self.assertTrue(TG.ok_premise_findings(STATE["doc"], prev))

    def test_t6bs_param_kind_rows_are_not_this_parts_and_are_not_confused(self):
        out = STATE["c1"][2]
        t6b = [x for x in rows_of(out) if x["action"] == "parameter" and x.get("target") == "param:kind"]
        self.assertEqual(len(t6b), 31)
        for x in t6b:
            self.assertNotIn("on", x["payload"])
            self.assertTrue(x["payload"]["value"].startswith("label:kind:"))
        self.assertEqual(sum(1 for x in rows_of(out) if x["action"] == "parameter" and x.get("target") == "param:value-kind"), 19)


class TestV6ThePlants(unittest.TestCase):
    def setUp(self):
        self.assertFalse(any(checks(STATE["table"])), "the control is red")

    def red(self, got, i):
        self.assertTrue(got[i], "the targeted check did not red")

    def test_plant_1_a_cell_line_removed_reds_the_account_check(self):
        p = line_of("CELL", "op:MEM-GRANT")
        got = checks(without([p["lid"]]))
        self.red(got, 0)
        self.assertIn("op:MEM-GRANT: the cell S has 0 rows", got[0][0])
        self.red(got, 2)

    def test_plant_2_a_default_changed_by_one_letter_reds_the_recovery(self):
        p = line_of("DEFAULT", "op:SHM-GRANT", "mode")
        changed = STATE["table"].replace(p["text"], p["text"].replace("label:default:mode:rw", "label:default:mode:rx"))
        self.assertNotEqual(changed, STATE["table"])
        got = checks(changed)
        self.red(got, 0)
        self.assertIn("comes back as", got[0][0])
        self.red(got, 1)

    def test_plant_3_a_kind_on_the_wrong_input_reds_the_recovery(self):
        p = line_of("KIND", "op:MEM-GRANT", "size")
        changed = STATE["table"].replace(p["text"], p["text"].replace('"on":"param:size"', '"on":"param:region"'))
        self.assertNotEqual(changed, STATE["table"])
        got = checks(changed)
        self.red(got, 0)
        self.assertIn("the kind of size has 0 rows", got[0][0])

    def test_plant_4_a_comment_removed_reds_the_tables_own_check(self):
        raw = STATE["table"].split("\n")
        i = next(k for k, l in enumerate(raw) if l.startswith(STATE["plan"]["lines"][0]["lid"] + " IF "))
        got = checks("\n".join(raw[:i - 1] + raw[i:]))
        self.red(got, 2)
        self.assertIn("has no reasoning comment directly before it", got[2][0])

    def test_plant_5_the_name_param_kind_written_for_a_value_kind_reds_the_account_check(self):
        p = line_of("KIND", "op:MEM-GRANT", "size")
        changed = STATE["table"].replace(p["text"], p["text"].replace('"target":"param:value-kind"', '"target":"param:kind"'))
        got = checks(changed)
        self.red(got, 0)
        self.assertTrue(any("param:kind" in x or "the kind of size has 0 rows" in x for x in got[0]))

    def test_plant_5b_a_param_kind_row_on_an_input_in_the_output_is_named_as_the_collision(self):
        out = cdoc()
        g = block(out, "op:MEM-GRANT")
        for x in g["after"]:
            if x["action"] == "parameter" and x.get("target") == "param:value-kind":
                x["target"] = "param:kind"
        items, _names = direct(out)
        self.assertTrue(any("is T6B's" in x for x in items))

    def test_plant_6_a_structural_mark_removed_reds_the_account_check(self):
        p = line_of("STRUCT", "op:CREATE-RELATIONSHIP", "[]:zone")
        got = checks(without([p["lid"]]))
        self.red(got, 0)
        self.assertIn("op:CREATE-RELATIONSHIP: the structural marks come back as", got[0][0])

    def test_plant_7_a_guard_member_changed_by_one_letter_reds_the_recovery(self):
        p = line_of("GUARD", "op:OVERTURN")
        changed = STATE["table"].replace(p["text"], p["text"].replace("label:anchor-guard:post-state", "label:anchor-guard:post-statf"))
        got = checks(changed)
        self.red(got, 0)
        self.assertIn("anchor guard members come back", got[0][0])

    def test_plant_8_a_row_for_a_held_default_reds_the_account_check(self):
        row = ('# R9999 | ids A133 | op:DICT-ENTRY | place: x | treatment: DEFAULT-PARAMETER | ruling: :8349 | PLANTED\n'
               'R9999 IF action is CREATE-OP AND object is "op:DICT-ENTRY" THEN INSERT AFTER row WITH '
               '{"actor":"@actor","action":"parameter","object":"@object","target":"param:default","rule_cited":"@rule_cited","payload":{"on":"param:tags","value":"label:default:tags:none"}}')
        got = checks(STATE["table"].rstrip("\n") + "\n" + row + "\n")
        self.red(got, 0)
        self.assertIn("is held and has a row", got[0][0])

    def test_plant_9_the_drop_of_a_key_whose_entry_is_held_reds_the_account_check(self):
        # the whole drop of param_defaults without its exceptions (and without the one entry drop) would lose the held values
        p = next(ln for ln in STATE["plan"]["drops"] if ln["kind"] == "DROP" and ln["key"] == "param_defaults")
        k = next(ln for ln in STATE["plan"]["drops"] if ln["kind"] == "DROPKEY")
        raw = STATE["table"].replace(p["text"], "%s IF action is CREATE-OP AND payload.definition has param_defaults THEN DROP payload.definition.param_defaults" % p["lid"]).split("\n")
        i = next(n for n, l in enumerate(raw) if l.startswith(k["lid"] + " IF "))
        got = checks("\n".join(raw[:i - 1] + raw[i + 1:]))
        self.red(got, 0)
        self.assertTrue(any("held defaults" in x or "rebuilt from the rows" in x for x in got[0]))

    # direct plants on the output
    def test_direct_a_cell_row_deleted(self):
        out = cdoc()
        for s in out["steps"]:
            s["records"] = [r for r in s["records"] if not (r["action"] == "CREATE-RELATIONSHIP" and r["object"] == "op:UNBIND" and r["target"] == "class:structured")]
        self.assertTrue(any("op:UNBIND: the cell S has 0 rows" in p for p in direct(out)[0]))

    def test_direct_a_cell_still_in_the_payload(self):
        out = cdoc()
        op_row(out, "op:UNBIND")["payload"]["definition"]["cell"] = "S"
        self.assertTrue(any("still in the payload" in p for p in direct(out)[0]))

    def test_direct_a_kind_value_changed(self):
        out = cdoc()
        for x in block(out, "op:RECEIPT")["after"]:
            if x.get("target") == "param:value-kind" and x["payload"]["on"] == "param:address_form":
                x["payload"]["value"] = "label:value-kind:bytes"
        self.assertTrue(any("the kind of address_form comes back" in p for p in direct(out)[0]))

    def test_direct_a_default_row_moved_to_the_other_input(self):
        out = cdoc()
        for x in block(out, "op:FILE-CREATE")["after"]:
            if x.get("target") == "param:default" and x["payload"]["on"] == "param:perm":
                x["payload"]["on"] = "param:node_type"
        items = direct(out)[0]
        self.assertTrue(items)

    def test_direct_a_held_default_lost_from_the_payload(self):
        out = cdoc()
        del op_row(out, "op:DICT-ENTRY")["payload"]["definition"]["param_defaults"]["tags"]
        self.assertTrue(any("held defaults" in p for p in direct(out)[0]))

    def test_direct_an_accounted_default_left_in_the_payload(self):
        out = cdoc()
        op_row(out, "op:SHM-GRANT")["payload"]["definition"]["param_defaults"]["mode"] = "rw"
        self.assertTrue(any("held defaults" in p for p in direct(out)[0]))

    def test_direct_a_guard_row_deleted(self):
        out = cdoc()
        for s in out["steps"]:
            s["records"] = [r for r in s["records"] if r.get("target") != "param:anchor-guard"]
        self.assertTrue(any("anchor guard members come back as []" in p for p in direct(out)[0]))

    def test_direct_a_structural_mark_value_changed(self):
        out = cdoc()
        for x in block(out, "op:CREATE-RELATIONSHIP")["after"]:
            if x.get("target") == "param:structural" and x["payload"]["on"] == "param:geometry":
                x["payload"]["value"] = "no"
        self.assertTrue(any("structural marks come back" in p for p in direct(out)[0]))

    def test_direct_a_derivable_structural_list_left_in_the_payload(self):
        out = cdoc()
        op_row(out, "op:UNBIND")["payload"]["definition"]["structural_params"] = list(op_row(STATE["doc"], "op:UNBIND")["payload"]["definition"]["structural_params"])
        self.assertTrue(any("derivable, T2 dropped it" in p for p in direct(out)[0]))

    def test_direct_a_row_nothing_owes(self):
        out = cdoc()
        g = block(out, "op:UNBIND")
        idx = next(i for s in out["steps"] for i, r in enumerate(s["records"]) if r is g["row"])
        step = next(s for s in out["steps"] if any(r is g["row"] for r in s["records"]))
        step["records"].insert(idx + 1, {"actor": "PC_RUNTIME", "action": "parameter", "object": "op:UNBIND", "target": "param:structural", "rule_cited": "CAP-IS-LAW", "payload": {"on": "param:driver", "value": "yes"}})
        self.assertTrue(any("a row of this part nothing owes" in p or "have rows" in p or "and has rows" in p for p in direct(out)[0]))


class TestV8TheLaw(unittest.TestCase):
    def test_the_tool_refuses_a_pack_or_output_under_src(self):
        rc, out = run_cli(*cli_args(os.path.join(REPO, "src", "x.json"), None, "--check", "--opkeys"))
        self.assertEqual(rc, 2)
        self.assertIn("under src/", out)
        rc, out = run_cli(*cli_args(STATE["copy"], os.path.join(REPO, "src", "scratch-out"), "--opkeys"))
        self.assertEqual(rc, 2)
        self.assertIn("under src/", out)

    def test_opkeys_goes_with_no_other_part_but_names(self):
        for other in ("--templates", "--blobs", "--checks", "--inputs", "--links"):
            rc, out = run_cli(*cli_args(STATE["copy"], None, "--check", "--opkeys", other))
            self.assertEqual(rc, 2, other)
            self.assertIn("run one at a time", out)

    def test_the_six_old_parts_still_refuse_each_other_with_the_old_words(self):
        rc, out = run_cli(*cli_args(STATE["copy"], None, "--check", "--templates", "--blobs"))
        self.assertEqual(rc, 2)
        self.assertIn("six parts of the table", out)

    def test_check_writes_nothing_and_prints_the_green_table_check(self):
        d = scratch_dir()
        out = os.path.join(d, "never")
        rc, text = run_cli(*cli_args(STATE["copy"], out, "--check", "--opkeys"))
        self.assertEqual(rc, 3, text[-400:])
        self.assertFalse(os.path.exists(out))
        self.assertIn("MECE and reasoning check: green (158 lines)", text)
        self.assertRegex(text, r"part five-b over the 99 operation rows: 158 lines \(R\d+ to R\d+\)")          # sitting 5-1g: the id range (R1213 to R1370) of an old list is not pinned; the 99 rows and the 158 lines are

    def test_run_together_with_check_refuses(self):
        rc, text = run_cli(*cli_args(STATE["copy"], scratch_dir(), "--check", "--opkeys", "--run"))
        self.assertEqual(rc, 2)

    def test_the_names_part_reads_the_chain_with_this_part_in_it_and_stays_as_it_was_without(self):
        d = scratch_dir()
        rc, text = run_cli(*cli_args(STATE["copy"], os.path.join(d, "with"), "--names", "--opkeys", "--run"))
        self.assertEqual(rc, 0, text[-600:])                                     # N1's third re-mint (:8392): five declared exceptions, no residual
        self.assertRegex(text, r"\(R\d+ to R\d+\)")                                # RETIRED (sitting 5-1g, owner ruling 2026-12-12 'every test step must be justified by quality', board :13573): the pin of the ids (R1371 to R1557) of an old list; the names ids still follow part five-b's last id, whatever it is (the chain gives them)
        self.assertIn("the names 180", text)                                     # the names block census does not change: this part's names are all born by its own rows
        self.assertEqual(len(re.findall(r"^PASS", text, re.M)), 14)
        reds = re.findall(r"^RED .*", text, re.M)
        self.assertEqual(len(reds), 0)                                           # N1-R3 is ruled (:8388): BOOT-INT's own cite is the fifth declared exception
        self.assertRegex(text, r"out \d+ \(earlier output \d+ \+ 187\)")        # RETIRED (sitting 5-1g, owner ruling 2026-12-12 'every test step must be justified by quality', board :13573): the pins of the output rows (1826) and the earlier output's rows (1639) of an old list; this part's 187 stay
        rc, text = run_cli(*cli_args(STATE["copy"], os.path.join(d, "without"), "--names", "--run"))
        self.assertEqual(rc, 0, text[-600:])
        self.assertRegex(text, r"\(R\d+ to R\d+\)")                                # RETIRED (sitting 5-1g, owner ruling 2026-12-12 'every test step must be justified by quality', board :13573): the pins of the ids (R1213 to R1399), of the output rows (1674) and of the earlier output's rows (1487) of an old list; this part's 187 stay
        self.assertRegex(text, r"out \d+ \(earlier output \d+ \+ 187\)")

    def test_the_real_pack_is_byte_equal(self):
        self.assertEqual(sha(PACK), PACK_SHA)
        self.assertEqual(sha(STATE["copy"]), PACK_SHA)


if __name__ == "__main__":
    unittest.main()
