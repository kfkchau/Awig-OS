# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: engine-tests · OS-architecture vocabulary (a script that writes each operation's declared inputs and routing as relationship and
# parameter rows beside its creating row, creates the founded names before their first use, drops the payload paths those rows consumed, and proves over a scratch copy of the founding pack that
# no declared entry is lost). HOST ONLY: scratch copies, no guest, no boot, no lock. NON-GOAL: no offensive capability. Full declaration: SCOPE-STATEMENT.md.
"""AWIG-REFOUND-T4 - THE TABLE BIRTHS THE FOUNDED NAMES AND WRITES EACH OPERATION'S INPUTS AND ROUTING AS ROWS, AND A SCRATCH RUN SHOWS NONE IS LOST: tools/refound/table_gen.py --inputs.
(plan sha256 b512d5665ac416104c905c2d9907b7b8296870b3437e9a74cb897577f1ca326d, 44 lines. The binding read for tests/suite_classes.py is the tool's path: tools/refound/table_gen.py.)

HOST ONLY. The real pack (src/awigos/founding/founding-pack.json) is only COPIED, once, into a scratch folder this module makes and removes by its explicit path; every run is over the copy.
Every expected value is typed by hand from the unit's A0 census and A2 runs (taken by command before this module was written), never read back from the tool (rule 16).

  V0  static: the tool source holds no path of the plans folder, carries the provenance header, none of the old estate name; this module carries none.
  V1  THE CENSUS: 99 operation rows, 296 declared inputs (198 required, 98 optional), 155 input names, the key counts of the definitions, the appendix rows part two cites agree and a changed row refuses.
  V2  THE READING OF ONE OPERATION: REGISTER-CAPABILITY, CREATE-RELATIONSHIP (the new order, zone optional), COMMS-SEND (a deferred input), SCHED-HALT (a routing that names an undeclared input), provenance and object_derive kept.
  V3  THE TABLE: 586 lines R028 to R613, each preceded by its reasoning comment; typed lines; the table's own check is green and red for a missing line and a missing comment.
  V4  THE FOUNDED NAMES: 43 born (28 inputs, 13 attributes, 2 classes), 125 listed untyped; a name is typed only when every use implies one type; the genesis is no founded name; a collision refuses.
  V5  THE SCRATCH RUN, THIS PART ALONE: 276 rows in, 847 out; the oracle and the inverse; the declaration check green; the typed rows after REGISTER-CAPABILITY; the paths; two runs byte-equal.
  V6  THE PLANTS: PLANT 1 an input dropped, PLANT 2 a name born after its first use, PLANT 3 a row for the default required, PLANT 4 a comment removed; each reds its check; the control is green.
  V7  THE COMBINED RUN (the first half, part one, this part): 276 in, 895 out; the same checks.
  V8  THE LAW: the tool refuses a pack or an output folder under src/ and writes nothing with --check; the real pack is byte-equal at the end.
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
ROWS_IN, ALONE_OUT, COMBINED_OUT, INSERTED, LINK_ROWS, LINES = 276, 847, 895, 571, 48, 586
FIRST_ID, LAST_ID = 28, 613
KIND_COUNTS = {"BIRTH": 43, "DECLARE": 291, "OPTIONAL": 99, "ATTR": 39, "TIER": 99, "DROP": 15}
KEY_COUNTS = {"act_kind": 2, "anchor_guard": 1, "authority_regime": 4, "cell": 99, "checks": 98, "content_form": 2, "content_params": 3, "description": 99, "evidence_default": 1, "evidence_param": 1,
              "law_cited": 99, "mints": 13, "mints_from": 3, "object_derive": 22, "object_param": 77, "occurrence_time_param": 6, "param_defaults": 16, "param_kinds": 14, "params": 99,
              "payload_derive": 34, "payload_from": 98, "provenance_param": 22, "record_stream": 1, "secret_params": 1, "secret_verify": 2, "stamp_actor": 4, "structural_params": 94, "target_param": 5}
LANDINGS = {"content": 180, "detail": 1, "none": 24, "object": 76, "occurrence_time": 6, "target": 4}
ATTR_COUNTS = {"act_kind": 2, "authority_regime": 4, "content_form": 2, "evidence_default.aggregate": 1, "evidence_default.coverage": 1, "evidence_default.value": 1, "evidence_param": 1,
               "mints": 13, "mints_from": 3, "occurrence_time_param.when_absent": 6, "record_stream": 1, "stamp_actor": 4}
BORN_INPUTS = {"ceiling": "whole-number", "holder": "reference", "region": "reference", "size": "whole-number", "proc": "reference", "channel": "reference", "path": "reference", "new_path": "reference",
               "target_path": "reference", "mount_point": "reference", "rule_id": "reference", "object": "reference", "watcher": "reference", "a": "reference", "term": "reference", "ref_seq": "reference",
               "on": "reference", "account_id": "reference", "geometry": "reference", "subject": "reference", "successor": "reference", "length": "whole-number", "handle": "reference",
               "piece": "reference", "socket": "reference", "crossing_id": "reference", "content_hash": "reference", "connection": "reference"}
BORN_ATTRS = ["mints", "optional", "record_stream", "occurrence_time_param.when_absent", "evidence_default.aggregate", "evidence_default.coverage", "evidence_default.value", "evidence_param",
              "stamp_actor", "mints_from", "content_form", "authority_regime", "act_kind"]
KEPT = {"params": ["op:COMMS-SEND", "op:FILE-WRITE", "op:SEAL-SECRET", "op:VERIFY-SECRET", "op:PRESENT-CREDENTIAL", "op:FILE-TRUNCATE"],
        "object_param": ["op:SCHED-HALT", "op:SCHED-RESUME"], "target_param": ["op:COMMS-SEND", "op:SHM-GRANT"]}
KEPT_PAYLOAD_FROM = 16
GENESIS = ["PC_RUNTIME", "CREATE-OP", "CREATE-VIEW", "CREATE-INFO", "CREATE-ACTOR", "CREATE-TUNNEL", "FOUND-STORE"]

SCRATCH = []
_N = itertools.count(1)


def scratch_dir():
    d = tempfile.mkdtemp(prefix="awigos-t4-test-")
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
    spec = importlib.util.spec_from_file_location("t4_table_gen_under_test_%d" % next(_N), TOOL)
    mod = importlib.util.module_from_spec(spec)
    keep, sys.dont_write_bytecode = sys.dont_write_bytecode, True
    try:
        spec.loader.exec_module(mod)
    finally:
        sys.dont_write_bytecode = keep
    return mod


T = load_tool()
STATE = {}


def setUpModule():
    d = scratch_dir()
    copy_path = os.path.join(d, "pack-copy.json")
    shutil.copyfile(PACK, copy_path)
    assert sha(copy_path) == PACK_SHA, "the scratch copy is not the founding pack"
    doc = T.translate.load_pack_bytes(read(copy_path))
    app_rows, app_counts = T.read_appendix(APPENDIX)
    plan = T.inputs_plan(doc, app_rows, FIRST_ID)
    table = T.render_inputs_table(plan, ["x"])
    table_path = os.path.join(d, "ALONE.txt")
    write(table_path, table)
    r1 = T.run_scratch(copy_path, table_path, PATHS, os.path.join(d, "run1"))
    r2 = T.run_scratch(copy_path, table_path, PATHS, os.path.join(d, "run2"))
    STATE.update(dir=d, copy=copy_path, doc=doc, app_rows=app_rows, plan=plan, table=table, table_path=table_path, r1=r1, r2=r2, out1=os.path.join(d, "run1"), out2=os.path.join(d, "run2"))


def rows_of(doc):
    return T.all_rows(doc)


def op_row(doc, name):
    return next(r for r in rows_of(doc) if r.get("action") == "CREATE-OP" and r["object"] == name)


def run_alone(text, pack=None):
    d = scratch_dir()
    p = os.path.join(d, "table.txt")
    write(p, text)
    return T.run_scratch(pack or STATE["copy"], p, PATHS, os.path.join(d, "out"))


def run_cli(*args):
    r = subprocess.run([sys.executable, "-I", TOOL] + list(args), capture_output=True, text=True, cwd=REPO, env=dict(os.environ, PYTHONDONTWRITEBYTECODE="1"))
    return r.returncode, r.stdout + r.stderr


def cli_args(pack, out=None, *extra):
    a = ["--pack", pack, "--q4", Q4, "--paths", PATHS, "--q3", Q3, "--overrides", OVERRIDES, "--appendix", APPENDIX, "--inventory", PATHS]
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

    def test_the_constants_are_the_rulings(self):
        self.assertEqual((T.DECLARE_ACT, T.PARAM_ACT), ("declare-input", "parameter"))
        self.assertEqual(list(T.GENESIS), GENESIS)
        self.assertEqual(T.RELATIONSHIP_LANDINGS, (("subject", "object"), ("object", "target"), ("geometry", "detail")))
        self.assertEqual(T.RELATIONSHIP_EXTRA, ("zone",))
        self.assertEqual(T.RULING_Q, ":8221")


class TestV1TheCensus(unittest.TestCase):
    def ops(self):
        return [r for r in rows_of(STATE["doc"]) if r["action"] == "CREATE-OP"]

    def test_ninety_nine_operations_and_their_declared_inputs(self):
        ops = self.ops()
        self.assertEqual(len(ops), 99)
        vals = [v for r in ops for v in r["payload"]["definition"]["params"].values()]
        self.assertEqual((len(vals), vals.count("required"), vals.count("optional")), (296, 198, 98))
        self.assertEqual(len(set(n for r in ops for n in r["payload"]["definition"]["params"])), 155)

    def test_every_key_of_the_definitions_with_its_row_count(self):
        c = {}
        for r in self.ops():
            for k in r["payload"]["definition"]:
                c[k] = c.get(k, 0) + 1
        self.assertEqual(c, KEY_COUNTS)

    def test_the_four_keys_archis_list_names_nowhere(self):
        for k in ("anchor_guard", "cell", "param_defaults", "param_kinds"):
            self.assertIn(k, T.NOT_THIS_UNIT)
            self.assertIn("named in no list of archi's", T.NOT_THIS_UNIT[k])
        self.assertEqual(sum(1 for r in self.ops() if r["payload"]["definition"]["law_cited"] == r["rule_cited"]), 21)

    def test_the_appendix_rows_part_two_cites_agree(self):
        for key, (aid, field) in T.APPX_IDS.items():
            a = STATE["app_rows"][aid]
            self.assertEqual((a[2], a[3]), ("CREATE-OP", field), key)
        for key, n in T.APPX_COUNTS.items():
            self.assertEqual(STATE["app_rows"][T.APPX_IDS[key][0]][5], "%d/99" % n, key)

    def _bad_appendix(self, old, new):
        text = read(APPENDIX).decode("utf-8")
        self.assertEqual(text.count(old), 1)
        d = scratch_dir()
        p = os.path.join(d, "appendix-bad.md")
        write(p, text.replace(old, new))
        rows, _c = T.read_appendix(p)
        return rows

    def test_a_changed_appendix_field_refuses(self):
        row = [ln for ln in read(APPENDIX).decode("utf-8").split("\n") if ln.startswith("| A128 |")][0]
        rows = self._bad_appendix(row, row.replace("| definition.object_param |", "| definition.object_params |", 1))
        with self.assertRaises(T.Refusal) as cm:
            T.inputs_plan(STATE["doc"], rows, FIRST_ID)
        self.assertIn("A128", str(cm.exception))

    def test_a_changed_appendix_pack_count_refuses(self):
        row = [ln for ln in read(APPENDIX).decode("utf-8").split("\n") if ln.startswith("| A128 |")][0]
        rows = self._bad_appendix(row, row.replace("| 77/99 |", "| 78/99 |", 1))
        with self.assertRaises(T.Refusal) as cm:
            T.inputs_plan(STATE["doc"], rows, FIRST_ID)
        self.assertIn("A128", str(cm.exception))

    def test_a_pack_with_a_part_two_row_or_a_founded_prefix_refuses(self):
        doc = copy.deepcopy(STATE["doc"])
        doc["steps"][0]["records"].append({"actor": "x", "action": "declare-input", "object": "o", "target": "t", "rule_cited": "R"})
        with self.assertRaises(T.Refusal):
            T.inputs_plan(doc, STATE["app_rows"], FIRST_ID)
        doc = copy.deepcopy(STATE["doc"])
        doc["steps"][0]["records"].append({"actor": "x", "action": "CREATE-INFO", "object": "param:x", "rule_cited": "R", "payload": {}})
        with self.assertRaises(T.Refusal):
            T.inputs_plan(doc, STATE["app_rows"], FIRST_ID)


class TestV2TheReadingOfOneOperation(unittest.TestCase):
    def analysis(self, name):
        return next(a for a in STATE["plan"]["analyses"].values() if a["object"] == name)

    def test_register_capability_by_hand(self):
        a = self.analysis("op:REGISTER-CAPABILITY")
        self.assertEqual([(i["name"], i["value"], i["landing"]) for i in a["inputs"]], [("driver", "required", "object"), ("device_class", "optional", "content"), ("capabilities", "optional", "content")])
        self.assertEqual([(x["attr"], x["value"]) for x in a["attrs"]], [("mints", "driver")])
        self.assertEqual(a["tier"], "owner")
        self.assertEqual(a["drop_keys"], ["params", "payload_from", "object_param", "mints"])
        self.assertEqual(a["keep_keys"], set())

    def test_create_relationship_is_declared_in_the_new_order_with_zone_optional(self):
        a = self.analysis("op:CREATE-RELATIONSHIP")
        self.assertEqual([(i["name"], i["value"], i["landing"]) for i in a["inputs"]],
                         [("subject", "required", "object"), ("object", "required", "target"), ("geometry", "required", "detail"), ("zone", "optional", "content")])
        self.assertEqual(a["drop_keys"], ["params", "payload_from"])
        self.assertEqual(a["keep_keys"], set(["object_derive"]))
        self.assertEqual(a["tier"], "owner")

    def test_create_relationship_declares_first_in_the_table(self):
        decl = [ln for ln in STATE["plan"]["lines"] if ln["kind"] == "DECLARE"]
        self.assertEqual(decl[0]["op"], "op:CREATE-RELATIONSHIP")
        self.assertEqual([ln["op"] for ln in decl[:4]], ["op:CREATE-RELATIONSHIP"] * 4)
        self.assertEqual(decl[4]["op"], "op:REGISTER-CAPABILITY")

    def test_a_blob_homed_input_is_deferred_and_params_stays(self):
        a = self.analysis("op:COMMS-SEND")
        self.assertEqual(a["deferred"], ["message"])
        self.assertEqual([i["name"] for i in a["inputs"]], ["channel"])
        self.assertIn("params", a["keep_keys"])
        self.assertNotIn("params", a["drop_keys"])

    def test_a_routing_that_names_an_undeclared_input_keeps_its_path(self):
        a = self.analysis("op:SCHED-HALT")
        self.assertEqual(a["inputs"], [])
        self.assertIn("object_param", a["keep_keys"])
        self.assertIn("payload_from", a["keep_keys"])
        self.assertEqual(a["drop_keys"], ["params"])

    def test_provenance_and_object_derive_are_never_dropped(self):
        for a in STATE["plan"]["analyses"].values():
            self.assertNotIn("provenance_param", a["drop_keys"])
            self.assertNotIn("object_derive", a["drop_keys"])
        self.assertEqual(sum(1 for a in STATE["plan"]["analyses"].values() if "provenance_param" in a["keep_keys"]), 22)
        self.assertEqual(sum(1 for a in STATE["plan"]["analyses"].values() if "object_derive" in a["keep_keys"]), 22)
        text = STATE["table"]
        self.assertNotIn("DROP payload.definition.provenance_param", text)
        self.assertNotIn("DROP payload.definition.object_derive", text)
        self.assertNotIn("DROP payload.definition.law_cited", text)

    def test_the_occurrence_time_routing_lands_in_the_time_and_its_absence_is_a_parameter_row(self):
        a = self.analysis("op:AMEND-BUDGET")
        self.assertEqual([(i["name"], i["landing"]) for i in a["inputs"]], [("holder", "object"), ("ceiling", "content"), ("occurrence_time", "occurrence_time")])
        self.assertEqual([(x["attr"], x["value"]) for x in a["attrs"]], [("occurrence_time_param.when_absent", "default")])
        self.assertIn("occurrence_time_param", a["drop_keys"])

    def test_two_routings_that_name_one_input_write_no_landing_and_keep_both_paths(self):
        row = {"actor": "A", "action": "CREATE-OP", "object": "op:X", "rule_cited": "R", "payload": {"tier": "owner", "definition": {"params": {"p": "required"}, "object_param": "p", "target_param": "p", "payload_from": ["p"]}}}
        a = T.analyse_op(row)
        self.assertEqual([i["landing"] for i in a["inputs"]], [None])
        self.assertTrue({"object_param", "target_param", "payload_from"} <= a["keep_keys"])

    def test_a_value_that_is_not_required_or_optional_keeps_params(self):
        row = {"actor": "A", "action": "CREATE-OP", "object": "op:X", "rule_cited": "R", "payload": {"tier": "ordinary", "definition": {"params": {"p": "many"}}}}
        a = T.analyse_op(row)
        self.assertEqual(a["inputs"], [])
        self.assertIn("params", a["keep_keys"])

    def test_a_list_valued_routing_item_that_is_not_a_plain_word_keeps_its_path(self):
        row = {"actor": "A", "action": "CREATE-OP", "object": "op:X", "rule_cited": "R", "payload": {"tier": "owner", "definition": {"params": {}, "mints": ["@x"]}}}
        a = T.analyse_op(row)
        self.assertEqual(a["attrs"], [])
        self.assertIn("mints", a["keep_keys"])


class TestV3TheTable(unittest.TestCase):
    def table_lines(self):
        return [ln for ln in STATE["table"].split("\n") if ln and not ln.startswith("#")]

    def check(self, text):
        return T.check_inputs_table_text(text, STATE["plan"], STATE["app_rows"])

    def test_586_lines_r028_to_r613_in_order_and_the_kinds(self):
        lines = self.table_lines()
        self.assertEqual(len(lines), LINES)
        self.assertEqual([ln.split(" ", 1)[0] for ln in lines], ["R%03d" % i for i in range(FIRST_ID, LAST_ID + 1)])
        kinds = {}
        for ln in STATE["plan"]["lines"]:
            kinds[ln["kind"]] = kinds.get(ln["kind"], 0) + 1
        self.assertEqual(kinds, KIND_COUNTS)

    def test_typed_lines_by_hand(self):
        by_id = dict((ln.split(" ", 1)[0], ln) for ln in self.table_lines())
        decl = [ln for ln in STATE["plan"]["lines"] if ln["kind"] == "DECLARE"][0]
        self.assertEqual(decl["text"], 'R%s IF action is CREATE-OP AND object is "op:CREATE-RELATIONSHIP" THEN INSERT AFTER row WITH '
                         '{"actor":"@actor","action":"declare-input","object":"@object","target":"param:subject","rule_cited":"@rule_cited","payload":{"lands_in":"object"}}' % decl["lid"][1:])
        drops = dict((ln["key"], ln["text"]) for ln in STATE["plan"]["drops"])
        self.assertEqual(drops["tier"].split(" ", 1)[1], "IF action is CREATE-OP AND payload has tier THEN DROP payload.tier")
        self.assertEqual(drops["mints"].split(" ", 1)[1], "IF action is CREATE-OP AND payload.definition has mints THEN DROP payload.definition.mints")
        self.assertEqual(drops["params"].split(" ", 1)[1],
                         'IF action is CREATE-OP AND payload.definition has params AND NOT object in ["op:COMMS-SEND";"op:FILE-WRITE";"op:SEAL-SECRET";"op:VERIFY-SECRET";"op:PRESENT-CREDENTIAL";"op:FILE-TRUNCATE"] '
                         'THEN DROP payload.definition.params')
        self.assertEqual(len(by_id), LINES)

    def test_every_line_has_its_reasoning_comment_directly_before_it(self):
        raw = STATE["table"].split("\n")
        n = 0
        for i, ln in enumerate(raw):
            if re.match(r"R\d{3} IF ", ln):
                n += 1
                lid = ln.split(" ", 1)[0]
                self.assertTrue(raw[i - 1].startswith("# %s | ids " % lid), lid)
                for part in ("| place: ", "| treatment: ", "| ruling: :8221 | "):
                    self.assertIn(part, raw[i - 1], lid)
        self.assertEqual(n, LINES)

    def test_the_table_s_own_check_is_green(self):
        self.assertEqual(self.check(STATE["table"]), [])

    def test_generation_conservation_each_line_holds_on_exactly_its_rows(self):
        self.assertEqual(T.generation_conservation(STATE["plan"]), [])

    def test_a_missing_line_reds_the_table_check(self):
        raw = STATE["table"].split("\n")
        i = next(k for k, l in enumerate(raw) if l.startswith("R077 IF "))
        self.assertTrue(any("R077" in p for p in self.check("\n".join(raw[:i - 1] + raw[i + 1:]))))

    def test_a_missing_comment_reds_the_table_check(self):
        raw = STATE["table"].split("\n")
        i = next(k for k, l in enumerate(raw) if l.startswith("R077 IF "))
        self.assertTrue(any("no reasoning comment" in p for p in self.check("\n".join(raw[:i - 1] + raw[i:]))))

    def test_a_line_twice_a_foreign_line_and_a_changed_line_red_the_table_check(self):
        raw = STATE["table"].split("\n")
        i = next(k for k, l in enumerate(raw) if l.startswith("R077 IF "))
        self.assertTrue(self.check("\n".join(raw + raw[i - 1:i + 1])))
        self.assertTrue(any("differs" in p for p in self.check(STATE["table"].replace('"target":"param:driver"', '"target":"param:driverx"', 1))))
        self.assertTrue(any("not a line of the plan" in p for p in self.check(STATE["table"] + "# R900 | ids A137 | x | place: p | treatment: T | ruling: :8221 | c\nR900 IF action is CREATE-OP THEN DROP payload.tier\n")))

    def test_a_declaration_of_another_operation_written_first_reds_the_table_check(self):
        plan = copy.deepcopy(STATE["plan"])
        lines = plan["lines"]
        i = next(k for k, l in enumerate(lines) if l["kind"] == "DECLARE" and l["op"] != "op:CREATE-RELATIONSHIP")
        j = next(k for k, l in enumerate(lines) if l["kind"] == "DECLARE" and l["op"] == "op:CREATE-RELATIONSHIP")
        lines[i], lines[j] = lines[j], lines[i]
        self.assertTrue(any("first operation declaration" in p for p in T.check_inputs_table_text(T.render_inputs_table(plan, ["x"]), plan, STATE["app_rows"])))


class TestV4TheFoundedNames(unittest.TestCase):
    def names(self):
        return STATE["plan"]["names"]

    def test_43_born_28_inputs_13_attributes_2_classes_and_125_untyped(self):
        born = [n for n in self.names() if n["status"] == "BORN"]
        self.assertEqual((len(born), sum(1 for n in born if n["kind"] == "input"), sum(1 for n in born if n["kind"] == "attribute"), sum(1 for n in born if n["kind"] == "class")), (43, 28, 13, 2))
        self.assertEqual(sum(1 for n in self.names() if n["status"] == "UNTYPED"), 125)
        self.assertEqual(len(self.names()), 168)

    def test_the_typed_inputs_by_hand(self):
        got = dict((n["name"][len("param:"):], n["type"]) for n in self.names() if n["status"] == "BORN" and n["kind"] == "input")
        self.assertEqual(got, BORN_INPUTS)

    def test_the_attributes_and_classes_by_hand(self):
        self.assertEqual(sorted(n["name"][len("param:"):] for n in self.names() if n["status"] == "BORN" and n["kind"] == "attribute"), sorted(BORN_ATTRS))
        self.assertEqual(sorted(n["name"] for n in self.names() if n["kind"] == "class"), ["class:ordinary", "class:owner"])
        self.assertTrue(all(n["type"] == "reference" for n in self.names() if n["kind"] == "attribute"))

    def test_a_name_is_typed_only_when_every_use_implies_one_type(self):
        by = dict((n["name"], n) for n in self.names())
        self.assertEqual(by["param:name"]["status"], "UNTYPED")
        self.assertEqual(by["param:name"]["lenient"], "reference")
        self.assertIn("9 of 10 uses imply no type", by["param:name"]["reason"])
        self.assertEqual(by["param:device"]["status"], "UNTYPED")
        self.assertEqual(sum(1 for n in self.names() if n.get("lenient")), 8)
        self.assertEqual(by["param:zone"]["status"], "UNTYPED")
        self.assertEqual(by["param:occurrence_time"]["status"], "UNTYPED")

    def test_two_types_for_one_name_is_untyped(self):
        ops = []
        for k, (landing, kind) in enumerate((("object", None), ("content", "quantity"))):
            ops.append({"object": "op:X%d" % k, "inputs": [{"name": "q", "value": "required", "landing": landing, "why": ""}], "attrs": [], "tier": None, "kinds": {"q": kind} if kind else {}})
        got = T.founded_names(dict(enumerate(ops)), [0, 1])
        q = next(n for n in got if n["name"] == "param:q")
        self.assertEqual(q["status"], "UNTYPED")
        self.assertIn("two types", q["reason"])

    def test_the_genesis_is_no_founded_name_and_the_seven_are_not_in_the_table(self):
        names = set(n["name"] for n in self.names())
        for g in GENESIS:
            self.assertNotIn(g, names)
            self.assertNotIn('"object":"%s"' % g, STATE["table"])

    def test_every_founded_name_carries_a_prefix_so_none_meets_a_pack_object(self):
        objs = set(r["object"] for r in rows_of(STATE["doc"]) if isinstance(r.get("object"), str))
        self.assertIn("owner", objs)
        for n in self.names():
            self.assertTrue(n["name"].startswith(("param:", "class:")))
            self.assertNotIn(n["name"], objs)

    def test_each_birth_precedes_the_first_operation_that_uses_it_in_pack_order(self):
        rows = rows_of(STATE["doc"])
        for n in STATE["plan"]["born"]:
            first = min(i for i in STATE["plan"]["op_idx"] if STATE["plan"]["analyses"][i]["object"] in set(u[0] for u in n["uses"]))
            self.assertEqual(n["first"], first, n["name"])


class TestV5TheScratchRunAlone(unittest.TestCase):
    def test_the_counts(self):
        text, trail, out = STATE["r1"]
        s = trail[0]
        self.assertEqual((s["rows_in"], s["rows_out"], s["rows_inserted"], s["rows_cut"], s["rows_folded"], s["steps_left_empty"]), (ROWS_IN, ALONE_OUT, INSERTED, 0, 0, 0))
        self.assertEqual((s["lines"], s["dead_lines"], s["inert_lines"]), (LINES, [], []))
        self.assertEqual(len([r for r in rows_of(out) if r["action"] == "CREATE-OP"]), 99)

    def test_the_inserted_rows_by_kind(self):
        out = rows_of(STATE["r1"][2])
        self.assertEqual(sum(1 for r in out if r["action"] == "found-name"), 43)
        self.assertEqual(sum(1 for r in out if r["action"] == "declare-input"), 291)
        self.assertEqual(sum(1 for r in out if r["action"] == "parameter" and r["target"] == "param:optional"), 99)
        attrs = {}
        for r in out:
            if r["action"] == "parameter" and r["target"] != "param:optional":
                a = r["target"][len("param:"):]
                attrs[a] = attrs.get(a, 0) + 1
        self.assertEqual(attrs, ATTR_COUNTS)
        self.assertEqual(sum(1 for r in out if r["action"] == "CREATE-RELATIONSHIP" and r["target"].startswith("class:")), 99)
        self.assertEqual(sum(1 for r in out if r["action"] == "CREATE-RELATIONSHIP"), 99)

    def test_landing_fields_by_count(self):
        out = rows_of(STATE["r1"][2])
        c = {}
        for r in out:
            if r["action"] == "declare-input":
                k = r.get("payload", {}).get("lands_in", "none")
                c[k] = c.get(k, 0) + 1
        self.assertEqual(c, LANDINGS)
        self.assertTrue(all("payload" not in r for r in out if r["action"] == "declare-input" and r["target"] == "param:provenance"))

    def test_the_oracle_the_inverse_and_the_checkers(self):
        text, trail, out = STATE["r1"]
        plan, doc = STATE["plan"], STATE["doc"]
        self.assertEqual(T.inputs_oracle(doc, plan), out)
        self.assertEqual(T.restore_before_inputs(out, doc, plan), doc)
        counts, per_op, problems = T.declaration_findings(doc, out)
        self.assertEqual(problems, [])
        self.assertEqual(len(per_op), 99)
        self.assertEqual(counts["inputs"], 291)
        self.assertEqual(counts["optional"], 99)
        self.assertEqual(counts["rows owed and found"], 291 + 99 + 39 + 99)
        typed, untyped, nproblems = T.founded_names_findings(doc, out)
        self.assertEqual((len(typed), len(untyped), nproblems), (43, 125, []))
        self.assertEqual(T.defaults_silent(doc, out), [])

    def test_the_manager_s_design_check_register_capability(self):
        out = rows_of(STATE["r1"][2])
        i = next(k for k, r in enumerate(out) if r["object"] == "op:REGISTER-CAPABILITY" and r["action"] == "CREATE-OP")
        got = [(r["action"], r["target"], r.get("payload")) for r in out[i + 1:i + 8]]
        self.assertEqual(got, [("declare-input", "param:driver", {"lands_in": "object"}),
                               ("declare-input", "param:device_class", {"lands_in": "content"}), ("parameter", "param:optional", {"on": "param:device_class", "value": "yes"}),
                               ("declare-input", "param:capabilities", {"lands_in": "content"}), ("parameter", "param:optional", {"on": "param:capabilities", "value": "yes"}),
                               ("parameter", "param:mints", {"value": "driver"}), ("CREATE-RELATIONSHIP", "class:owner", {"geometry": "IN"})])
        d = out[i]["payload"]["definition"]
        for gone in ("params", "payload_from", "object_param", "mints"):
            self.assertNotIn(gone, d)
        self.assertIn("checks", d)
        self.assertNotIn("tier", out[i]["payload"])

    def test_create_relationship_s_rows_in_the_new_order(self):
        out = rows_of(STATE["r1"][2])
        got = [(r["target"], r.get("payload")) for r in out if r["action"] == "declare-input" and r["object"] == "op:CREATE-RELATIONSHIP"]
        self.assertEqual(got, [("param:subject", {"lands_in": "object"}), ("param:object", {"lands_in": "target"}), ("param:geometry", {"lands_in": "detail"}), ("param:zone", {"lands_in": "content"})])
        opt = [r for r in out if r["action"] == "parameter" and r["object"] == "op:CREATE-RELATIONSHIP"]
        self.assertEqual([(r["target"], r["payload"]) for r in opt], [("param:optional", {"on": "param:zone", "value": "yes"})])
        self.assertFalse(any("zone" in json.dumps(r) for r in out if r["action"] == "CREATE-RELATIONSHIP"))
        d = op_row(STATE["r1"][2], "op:CREATE-RELATIONSHIP")["payload"]["definition"]
        self.assertEqual(sorted(d), ["cell", "checks", "description", "law_cited", "object_derive", "structural_params"])

    def test_the_kept_paths_by_hand(self):
        out = STATE["r1"][2]
        for key, ops in KEPT.items():
            have = sorted(r["object"] for r in rows_of(out) if r["action"] == "CREATE-OP" and key in r["payload"]["definition"])
            if key == "params":
                self.assertEqual(have, sorted(ops))
            else:
                self.assertEqual(have, sorted(ops))
        self.assertEqual(sum(1 for r in rows_of(out) if r["action"] == "CREATE-OP" and "payload_from" in r["payload"]["definition"]), KEPT_PAYLOAD_FROM)
        self.assertEqual(sum(1 for r in rows_of(out) if r["action"] == "CREATE-OP" and "provenance_param" in r["payload"]["definition"]), 22)
        self.assertEqual(sum(1 for r in rows_of(out) if r["action"] == "CREATE-OP" and "object_derive" in r["payload"]["definition"]), 22)
        self.assertEqual(sum(1 for r in rows_of(out) if r["action"] == "CREATE-OP" and "law_cited" in r["payload"]["definition"]), 99)

    def test_the_trail_names_each_insert_and_nothing_but_drops_and_inserts(self):
        trail = STATE["r1"][1]
        kinds = {}
        for r in trail[1:]:
            kinds[r["kind"]] = kinds.get(r["kind"], 0) + 1
        self.assertEqual(kinds["insert"], INSERTED)
        self.assertTrue(all(r["verb"] in ("DROP", "INSERT") for r in trail[1:]))
        self.assertEqual(kinds["change"], 960 - INSERTED)

    def test_two_runs_are_byte_equal_and_the_copy_is_unchanged(self):
        for f in ("pack-out.json", "trail.jsonl"):
            self.assertEqual(read(os.path.join(STATE["out1"], f)), read(os.path.join(STATE["out2"], f)))
        self.assertEqual(sha(STATE["copy"]), PACK_SHA)

    def test_the_inserted_rows_hold_no_time_and_only_their_columns(self):
        for r in rows_of(STATE["r1"][2]):
            if r["action"] in ("declare-input", "parameter", "found-name"):
                self.assertEqual(set(r) - set(["payload", "target"]), set(["actor", "action", "object", "rule_cited"]))
                self.assertFalse(T.TIMEY.search(json.dumps(r)))


class TestV6ThePlants(unittest.TestCase):
    def checks(self, text):
        out = run_alone(text)[2]
        doc = STATE["doc"]
        return (T.declaration_findings(doc, out)[2], T.founded_names_findings(doc, out)[2], T.defaults_silent(doc, out), T.check_inputs_table_text(text, STATE["plan"], STATE["app_rows"]))

    def test_control_the_unmodified_table_is_green_on_every_check(self):
        self.assertEqual(self.checks(STATE["table"]), ([], [], [], []))

    def test_plant_1_an_input_dropped_from_the_table_reds_the_declaration_check(self):
        drv = next(l for l in STATE["plan"]["lines"] if l["kind"] == "DECLARE" and l["op"] == "op:REGISTER-CAPABILITY" and '"param:driver"' in l["text"])
        raw = STATE["table"].split("\n")
        i = next(k for k, l in enumerate(raw) if l.startswith(drv["lid"] + " IF "))
        got = self.checks("\n".join(raw[:i - 1] + raw[i + 1:]))
        self.assertTrue(any("input driver has 0 declaration rows" in p for p in got[0]), got[0][:2])

    def test_plant_2_a_founded_name_created_after_its_first_use_reds_the_order_check(self):
        b = next(l for l in STATE["plan"]["lines"] if l["kind"] == "BIRTH" and '"object":"param:path"' in l["text"])
        bad = b["text"].replace('object is "op:FILE-CREATE"', 'object is "op:FILE-OPEN"')
        self.assertNotEqual(bad, b["text"])
        got = self.checks(STATE["table"].replace(b["text"], bad))
        self.assertTrue(any("param:path is born at row" in p and "after its first use" in p for p in got[1]), got[1][:2])

    def test_plant_3_a_row_for_the_default_required_reds_the_defaults_check(self):
        extra = ('R900 IF action is CREATE-OP AND object is "op:BIND-DEVICE" THEN INSERT AFTER row WITH {"actor":"@actor","action":"parameter","object":"@object",'
                 '"target":"param:required","rule_cited":"@rule_cited","payload":{"on":"param:device","value":"yes"}}')
        got = self.checks(STATE["table"] + "# R900 | ids A137 | op:BIND-DEVICE | place: x | treatment: OPTIONAL-ATTRIBUTE | ruling: :8221 | planted\n" + extra + "\n")
        self.assertTrue(any("default required" in p for p in got[2]), got[2][:2])
        self.assertTrue(got[0])

    def test_plant_3b_an_optional_row_on_a_required_input_reds_the_defaults_check(self):
        extra = ('R901 IF action is CREATE-OP AND object is "op:BIND-DEVICE" THEN INSERT AFTER row WITH {"actor":"@actor","action":"parameter","object":"@object",'
                 '"target":"param:optional","rule_cited":"@rule_cited","payload":{"on":"param:device","value":"yes"}}')
        got = self.checks(STATE["table"] + extra + "\n")
        self.assertTrue(any("not an optional input" in p for p in got[2]), got[2][:2])

    def test_plant_4_a_line_without_its_comment_reds_the_table_check(self):
        raw = STATE["table"].split("\n")
        i = next(k for k, l in enumerate(raw) if l.startswith("R077 IF "))
        got = self.checks("\n".join(raw[:i - 1] + raw[i:]))
        self.assertTrue(any("R077 has no reasoning comment" in p for p in got[3]))

    def test_plant_5_a_landing_changed_reds_the_declaration_check(self):
        got = self.checks(STATE["table"].replace('"target":"param:driver","rule_cited":"@rule_cited","payload":{"lands_in":"object"}', '"target":"param:driver","rule_cited":"@rule_cited","payload":{"lands_in":"target"}', 1))
        self.assertTrue(any("input driver lands in 'target'" in p for p in got[0]), got[0][:2])

    def test_plant_6_a_drop_without_its_rows_reds_the_declaration_check(self):
        # the object_param drop of an operation whose input row is removed: the path is gone and an entry has no row
        raw = STATE["table"].split("\n")
        i = next(k for k, l in enumerate(raw) if l.startswith("R078 IF "))
        got = self.checks("\n".join(raw[:i - 1] + raw[i + 1:]))
        self.assertTrue(any("device_class has 0 declaration rows" in p for p in got[0]))

    def test_plant_7_a_dropped_path_that_still_has_an_entry_without_a_row_reds(self):
        # drop provenance_param although no row stands for it: the kept-by-ruling check reds
        extra = 'R902 IF action is CREATE-OP AND payload.definition has provenance_param THEN DROP payload.definition.provenance_param'
        got = self.checks(STATE["table"] + extra + "\n")
        self.assertTrue(any("provenance_param has no row and was dropped" in p for p in got[0]), got[0][:2])


class TestV7TheCombinedRun(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        d = scratch_dir()
        doc = STATE["doc"]
        res = T.papers.build(Q4, PATHS, Q3, OVERRIDES, 359, 737)
        app_rows, app_counts = T.read_appendix(APPENDIX)
        t2 = T.make_plan(doc, T.first_half(res, app_rows, app_counts))
        t2_table = T.render_table(t2, T.first_half_head(t2, PACK_SHA))
        links = T.link_plan(doc, app_rows, 1 + sum(1 for e in t2 if e["status"] == "LINED"))
        links_table = T.render_links_table(links, ["x"])
        plan = T.inputs_plan(doc, app_rows, 1 + sum(1 for e in t2 if e["status"] == "LINED") + 2 * sum(1 for e in links if e["status"] == "LINED"))
        cls.plan = plan
        earlier = os.path.join(d, "EARLIER.txt")
        both = os.path.join(d, "BOTH.txt")
        write(earlier, t2_table + "\n" + links_table)
        write(both, t2_table + "\n" + links_table + "\n" + T.render_inputs_table(plan, ["x"]))
        cls.earlier = T.run_scratch(STATE["copy"], earlier, PATHS, os.path.join(d, "earlier"))
        cls.r1 = T.run_scratch(STATE["copy"], both, PATHS, os.path.join(d, "run1"))
        cls.r2 = T.run_scratch(STATE["copy"], both, PATHS, os.path.join(d, "run2"))
        cls.out1, cls.out2 = os.path.join(d, "run1"), os.path.join(d, "run2")

    def test_the_part_one_ids_precede_and_the_ids_here_follow(self):
        self.assertEqual((self.plan["first_id"], self.plan["last_id"]), (FIRST_ID, LAST_ID))

    def test_counts_and_every_check_green(self):
        eq = (all(read(os.path.join(self.out1, f)) == read(os.path.join(self.out2, f)) for f in ("pack-out.json", "trail.jsonl")), "equal")
        checks, counts, per_op, (typed, untyped) = T.verify_inputs_run(STATE["doc"], self.earlier[2], self.r1[2], self.r1[1], self.plan, eq, (True, "x"), LINK_ROWS)
        red = [(n, d) for n, ok, d in checks if not ok]
        self.assertEqual(red, [])
        self.assertEqual(self.r1[1][0]["rows_out"], COMBINED_OUT)
        self.assertEqual(len(checks), 14)

    def test_part_one_s_link_rows_are_untouched(self):
        a = [r for r in rows_of(self.earlier[2]) if r["action"] == "CREATE-RELATIONSHIP"]
        b = [r for r in rows_of(self.r1[2]) if r["action"] == "CREATE-RELATIONSHIP" and not r["target"].startswith("class:")]
        self.assertEqual((len(a), a), (LINK_ROWS, b))


class TestV8TheLaw(unittest.TestCase):
    def test_a_pack_under_src_is_refused_and_nothing_written(self):
        code, out = run_cli(*cli_args(os.path.join(REPO, "src", "awigos", "founding", "founding-pack.json"), None, "--inputs", "--check"))
        self.assertEqual(code, 2)
        self.assertIn("under src/", out)

    def test_an_output_folder_under_src_is_refused(self):
        code, out = run_cli(*cli_args(STATE["copy"], os.path.join(REPO, "src", "t4-x"), "--inputs"))
        self.assertEqual(code, 2)
        self.assertFalse(os.path.exists(os.path.join(REPO, "src", "t4-x")))

    def test_links_and_inputs_together_are_refused(self):
        code, out = run_cli(*cli_args(STATE["copy"], None, "--inputs", "--links", "--check"))
        self.assertEqual(code, 2)

    def test_check_writes_nothing_and_exits_3_with_entries_kept(self):
        d = scratch_dir()
        out = os.path.join(d, "o")
        code, text = run_cli(*cli_args(STATE["copy"], out, "--inputs", "--check"))
        self.assertEqual(code, 3, text[-300:])
        self.assertFalse(os.path.exists(out))
        self.assertIn("MECE and reasoning check: green (586 lines)", text)

    def test_the_real_pack_is_byte_equal_at_the_end(self):
        self.assertEqual(sha(PACK), PACK_SHA)


if __name__ == "__main__":
    unittest.main()
