# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: engine-tests · OS-architecture vocabulary (a script that writes each operation's declared checks as rows beside its creating row: a check
# instance, one parameter row for each of its other keys and each list member, and its message as a blob with one linking row; creates the founded check kinds and names before their first use, drops the
# payload path those rows consumed, and proves over a scratch copy of the founding pack that no check, key or list member is lost). HOST ONLY: scratch copies, no guest, no boot, no lock.
# NON-GOAL: no offensive capability. Full declaration: SCOPE-STATEMENT.md.
"""AWIG-REFOUND-T5 - THE TABLE WRITES EACH OPERATION'S CHECKS AS ROWS, A CHECK INSTANCE, ITS PARAMETERS AND ITS MESSAGE, AND A SCRATCH RUN SHOWS NO CHECK IS LOST: tools/refound/table_gen.py --checks.
(plan sha256 c7321fcd5cf8ab11cd58320ad18edd5584a9100e4ed4b32070cacd0b5c6ae0d1, 44 lines. The binding read for tests/suite_classes.py is the tool's path: tools/refound/table_gen.py.)

HOST ONLY. The real pack (src/awigos/founding/founding-pack.json) is only COPIED, once, into a scratch folder this module makes and removes by its explicit path; every run is over the copy.
Every expected value is typed by hand from the unit's A0 census and A2 runs (taken by command before this module was written), never read back from the tool (rule 16).

  V0  static: the tool source carries the provenance header, opens no path of the plans folder, none of the old estate name; this module none; the constants are the rulings; the closed set equals opdefs.OP_CHECKS.
  V1  THE CENSUS: 98 of 99 operations carry definition.checks (59 an empty list), 72 checks in 39 operations, 17 kinds with their counts, 49 keys, the value shapes; Appendix A's rows agree and a changed row refuses.
  V2  THE READING OF ONE CHECK: CREATE-RELATIONSHIP (the design check), a list and a nested key (COMMS-SEND), a nested literal, a number, a check with no cite, a key that names no declared input.
  V3  THE TABLE: 488 lines R614 to R1101, each preceded by its reasoning comment; typed lines by hand; the table's own check is green and red for a missing line and a missing comment.
  V4  THE FOUNDED NAMES: 37 born (17 check kinds, 20 key names), 31 listed untyped; typed only when every use implies one type; a kind outside the closed set is marked and not born.
  V5  THE SCRATCH RUN, THIS PART ALONE: 276 rows in, 763 out; the oracle and the inverse; the checks; the design check by hand; the paths; two runs byte-equal.
  V6  THE PLANTS: PLANT 1 a check dropped, PLANT 2 a list member lost, PLANT 3 a message not linked, PLANT 4 a comment removed, and more; each reds its check; the control is green.
  V7  THE COMBINED RUN (the first half, part one, part two, this part): 276 in, 1382 out; the earlier output is part two's recorded combined pack; the same checks.
  V8  THE LAW: the tool refuses a pack or an output folder under src/ and writes nothing with --check; keys that cannot carry a row keep the path; the real pack is byte-equal at the end.
"""
import ast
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
T4_COMBINED_PACK_SHA = "f876d2e830a40c982b67f74286ff963455db95c13f2d449e2f711894e8870fd7"       # part two's recorded combined pack (its close)
ROWS_IN, ALONE_OUT, COMBINED_OUT, INSERTED, EARLIER_ROWS, LINES = 276, 763, 1382, 487, 619, 488
FIRST_ID, LAST_ID = 614, 1101
KIND_LINES = {"BIRTH": 37, "INSTANCE": 72, "PARAM": 254, "BLOB": 62, "LINK": 62, "DROP": 1}
CHECKS_PER_OP = {0: 60, 1: 22, 2: 6, 3: 8, 4: 1, 5: 2}
KIND_COUNTS = {"require_prior": 24, "binding": 12, "kind": 6, "value_domain": 6, "live_present": 5, "fold_threshold": 4, "prior_value": 3, "contains": 2, "entry_ref": 2, "bound_field": 1,
               "ceiling": 1, "consistency": 1, "definition_ref": 1, "fingerprint": 1, "live_slot": 1, "sop": 1, "space_tree": 1}
KEY_ROWS = {"action": 28, "add_action": 4, "aggregate_action": 1, "aggregate_field": 1, "amount_param": 1, "binds_kind.from_key": 2, "binds_kind.literal": 2, "binds_kind.param": 1, "cite_correlation": 1,
            "cite_cycle": 1, "cite_dangling": 1, "cite_missing": 1, "cite_unresolved": 1, "close_action": 6, "close_actor_key": 4, "crossing_param": 1, "domain": 14, "effect": 8, "entity_kind_param": 1,
            "field": 28, "fold_name": 4, "forbid": 2, "holder_field": 1, "holder_param": 1, "id_param": 1, "instance_param": 1, "key_field": 4, "key_of": 6, "key_param": 26, "key_params": 9,
            "open_action": 6, "operator": 4, "param": 34, "parent_param": 1, "policy_key_param": 1, "policy_key_prefix": 1, "present.channel": 4, "present.entity": 2, "present.region": 1,
            "removal_action": 1, "require": 20, "seq_param": 2, "slot_params": 2, "sub_action": 1, "target_param": 1, "term_param": 1, "threshold": 4, "value_field": 4, "value_param": 1, "when_unbound": 1}
ENTRIES = {"REF": 87, "LIT": 163, "NUM": 4, "MSG": 62}
LIST_MEMBERS, NESTED_PARTS, MESSAGES = 25, 12, 62
BORN_KEYS = {"message": "reference", "param": "reference", "amount_param": "reference", "key_param": "reference", "instance_param": "reference", "slot_params": "reference",
             "present.channel": "reference", "threshold": "whole-number", "present.region": "reference", "binds_kind.param": "reference", "binds_kind.from_key": "reference", "id_param": "reference",
             "policy_key_param": "reference", "value_param": "reference", "target_param": "reference", "seq_param": "reference", "entity_kind_param": "reference", "term_param": "reference",
             "parent_param": "reference", "crossing_param": "reference"}
UNTYPED_KEYS = ["action", "field", "aggregate_action", "aggregate_field", "holder_field", "holder_param", "policy_key_prefix", "removal_action", "close_action", "domain", "open_action",
                "close_actor_key", "key_params", "present.entity", "add_action", "fold_name", "key_field", "operator", "sub_action", "effect", "key_of", "require", "forbid", "cite_dangling",
                "cite_unresolved", "cite_cycle", "cite_missing", "cite_correlation", "binds_kind.literal", "value_field", "when_unbound"]
NO_CITE = ["chk:op:USE-TERM:0", "chk:op:CREATE-SPACE:0"]
CLOSED = ["require_prior", "sight", "ceiling", "consistency", "sop", "definition_ref", "entry_ref", "space_tree", "fingerprint", "binding", "kind", "contains", "prior_value", "value_domain",
          "live_slot", "bound_field", "every_member", "live_present", "fold_threshold"]

SCRATCH = []
_N = itertools.count(1)


def scratch_dir():
    d = tempfile.mkdtemp(prefix="awigos-t5-test-")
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
    spec = importlib.util.spec_from_file_location("t5_table_gen_under_test_%d" % next(_N), TOOL)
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
    plan = T.checks_plan(doc, app_rows, FIRST_ID)
    table = T.render_checks_table(plan, ["x"])
    table_path = os.path.join(d, "ALONE.txt")
    write(table_path, table)
    r1 = T.run_scratch(copy_path, table_path, PATHS, os.path.join(d, "run1"))
    r2 = T.run_scratch(copy_path, table_path, PATHS, os.path.join(d, "run2"))
    STATE.update(dir=d, copy=copy_path, doc=doc, app_rows=app_rows, plan=plan, table=table, table_path=table_path, r1=r1, r2=r2, out1=os.path.join(d, "run1"), out2=os.path.join(d, "run2"))


def rows_of(doc):
    return T.all_rows(doc)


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


def ops_of(doc):
    return [r for r in rows_of(doc) if r["action"] == "CREATE-OP"]


def op_row(doc, name):
    return next(r for r in ops_of(doc) if r["object"] == name)


def lines_of(plan, **kw):
    return [l for l in plan["lines"] if all(l.get(k) == v for k, v in kw.items())]


def block_of(doc, name):
    """The rows of the output from the instance named, to the row before the next row that is not this check's."""
    rows = rows_of(doc)
    i = next(k for k, r in enumerate(rows) if r.get("action") == "declare-check" and r["payload"]["instance"] == name)
    j = i + 1
    while j < len(rows) and (rows[j].get("object") in (name, "blob:" + name)):
        j += 1
    return rows[i:j]


def crafted_pack(mutate):
    """A COPY of the pack document with one change, written to a scratch file. -> (the doc, the path)."""
    doc = copy.deepcopy(STATE["doc"])
    mutate(doc)
    d = scratch_dir()
    p = os.path.join(d, "crafted.json")
    write(p, T.translate.dump_pack(doc))
    return doc, p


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
        self.assertEqual((T.CHECK_ACT, T.BLOB_ACT, T.PARAM_ACT, T.FOUND_ACT), ("declare-check", "found-blob", "parameter", "found-name"))
        self.assertEqual((T.CHECK_PREFIX, T.CKEY_PREFIX, T.INSTANCE_PREFIX, T.BLOB_PREFIX), ("check:", "check-key:", "chk:", "blob:"))
        self.assertEqual((T.INSTANCE_KEY, T.CONTENT_KEY, T.VALUE_KEY, T.TYPE_KEY), ("instance", "content", "value", "type"))
        self.assertEqual(T.RULING_C, ":8221")
        self.assertEqual((T.EXPECT_CARRY, T.EXPECT_CHECK_OPS, T.EXPECT_CHECKS), (98, 39, 72))
        self.assertEqual(T.UNFOUNDED, "UNFOUNDED")


    def test_the_reference_keys_are_the_keys_that_name_an_input_not_a_record_field(self):
        for p in ("param", "key_param", "amount_param", "holder_param", "key_params[]", "slot_params[]", "binds_kind.param", "binds_kind.from_key", "present.channel", "present.entity", "present.region"):
            self.assertTrue(T.is_ref_path(p), p)
        for p in ("field", "key_field", "value_field", "holder_field", "aggregate_field", "action", "domain[]", "binds_kind.literal", "require", "threshold"):
            self.assertFalse(T.is_ref_path(p), p)


class TestV1TheCensus(unittest.TestCase):
    def checks(self):
        return [(r, i, ch) for r in ops_of(STATE["doc"]) for i, ch in enumerate(r["payload"]["definition"].get("checks", []))]

    def test_98_operations_carry_the_path_59_an_empty_list_72_checks_in_39_operations(self):
        ops = ops_of(STATE["doc"])
        self.assertEqual(len(ops), 99)
        self.assertEqual(sum(1 for r in ops if "checks" in r["payload"]["definition"]), 98)
        self.assertTrue(all(isinstance(r["payload"]["definition"]["checks"], list) for r in ops if "checks" in r["payload"]["definition"]))
        per = {}
        for r in ops:
            n = len(r["payload"]["definition"].get("checks", []))
            per[n] = per.get(n, 0) + 1
        self.assertEqual(per, CHECKS_PER_OP)
        self.assertEqual(sum(1 for r in ops if r["payload"]["definition"].get("checks") == []), 59)
        self.assertEqual(len(self.checks()), 72)

    def test_the_17_kinds_with_their_counts_are_all_in_the_closed_set(self):
        c = {}
        for _r, _i, ch in self.checks():
            c[ch["check"]] = c.get(ch["check"], 0) + 1
        self.assertEqual(c, KIND_COUNTS)
        self.assertTrue(set(c) <= set(CLOSED))
        self.assertEqual(sorted(set(CLOSED) - set(c)), ["every_member", "sight"])

    def test_49_keys_and_the_value_shapes(self):
        keys, shapes = {}, {}
        for _r, _i, ch in self.checks():
            for k, v in ch.items():
                keys[k] = keys.get(k, 0) + 1
                s = "object" if isinstance(v, dict) else "list" if isinstance(v, list) else "number" if isinstance(v, int) else "string"
                shapes[s] = shapes.get(s, 0) + 1
        self.assertEqual(len(keys), 49)
        self.assertEqual((keys["check"], keys["cite"], keys["message"]), (72, 70, 62))
        self.assertEqual(shapes, {"string": 417, "list": 12, "number": 4, "object": 10})

    def test_the_nested_keys_and_the_lists(self):
        nest, lists = {}, {}
        for _r, _i, ch in self.checks():
            for k, v in ch.items():
                if isinstance(v, dict):
                    for s in v:
                        nest["%s.%s" % (k, s)] = nest.get("%s.%s" % (k, s), 0) + 1
                if isinstance(v, list):
                    lists[(k, len(v))] = lists.get((k, len(v)), 0) + 1
        self.assertEqual(nest, {"binds_kind.from_key": 2, "binds_kind.literal": 2, "binds_kind.param": 1, "present.channel": 4, "present.entity": 2, "present.region": 1})
        self.assertEqual(lists, {("domain", 1): 1, ("domain", 2): 3, ("domain", 3): 1, ("domain", 4): 1, ("key_params", 1): 1, ("key_params", 2): 4, ("slot_params", 2): 1})

    def test_the_messages_and_the_two_checks_with_no_cite(self):
        msgs = [ch["message"] for _r, _i, ch in self.checks() if "message" in ch]
        self.assertEqual((len(msgs), min(map(len, msgs)), max(map(len, msgs))), (62, 51, 489))
        self.assertEqual([m for m in msgs if "\n" in m or m.startswith("@")], [])
        self.assertEqual(sorted((r["object"], i) for r, i, ch in self.checks() if "cite" not in ch), [("op:CREATE-SPACE", 0), ("op:USE-TERM", 0)])

    def test_the_appendix_rows_part_three_cites_agree_with_the_pack(self):
        for key, (aid, field) in T.CHECK_AIDS.items():
            a = STATE["app_rows"][aid]
            self.assertEqual((a[2], a[3]), ("CREATE-OP", field), key)
        got = T.appendix_check_counts(STATE["plan"]["rows"], STATE["plan"]["op_idx"], STATE["plan"]["app_by_field"], STATE["app_rows"])
        self.assertEqual(len(got), 60)
        self.assertTrue(all(w == h for _a, _f, w, h in got), [g for g in got if g[2] != g[3]])
        self.assertEqual(dict((f, w) for _a, f, w, _h in got)["definition.checks[].key_param"], 13)

    def _bad_appendix(self, aid, old, new):
        text = read(APPENDIX).decode("utf-8")
        row = [ln for ln in text.split("\n") if ln.startswith("| %s |" % aid)][0]
        d = scratch_dir()
        p = os.path.join(d, "appendix-bad.md")
        write(p, text.replace(row, row.replace(old, new, 1)))
        rows, _c = T.read_appendix(p)
        return rows

    def test_a_changed_appendix_field_refuses(self):
        rows = self._bad_appendix("A062", "| definition.checks[].check |", "| definition.checks[].checks |")
        with self.assertRaises(T.Refusal) as cm:
            T.checks_plan(STATE["doc"], rows, FIRST_ID)
        self.assertIn("A062", str(cm.exception))

    def test_a_changed_appendix_pack_count_refuses(self):
        rows = self._bad_appendix("A085", "| 13/99 |", "| 14/99 |")
        with self.assertRaises(T.Refusal) as cm:
            T.checks_plan(STATE["doc"], rows, FIRST_ID)
        self.assertIn("A085", str(cm.exception))

    def test_a_pack_with_a_part_three_row_or_a_prefixed_name_refuses(self):
        for row in ({"actor": "x", "action": "declare-check", "object": "o", "target": "t", "rule_cited": "R"},
                    {"actor": "x", "action": "CREATE-INFO", "object": "check:x", "rule_cited": "R", "payload": {}},
                    {"actor": "x", "action": "CREATE-INFO", "object": "o", "target": "check-key:x", "rule_cited": "R", "payload": {}},
                    {"actor": "x", "action": "CREATE-INFO", "object": "chk:x", "rule_cited": "R", "payload": {}}):
            doc = copy.deepcopy(STATE["doc"])
            doc["steps"][0]["records"].append(row)
            with self.assertRaises(T.Refusal):
                T.checks_plan(doc, STATE["app_rows"], FIRST_ID)

    def test_a_pack_that_is_not_the_one_the_plan_was_cut_for_refuses(self):
        doc = copy.deepcopy(STATE["doc"])
        d = op_row(doc, "op:CREATE-RELATIONSHIP")["payload"]["definition"]
        d["checks"].append(copy.deepcopy(d["checks"][0]))
        with self.assertRaises(T.Refusal) as cm:
            T.checks_plan(doc, STATE["app_rows"], FIRST_ID)
        self.assertIn("73 checks", str(cm.exception))


class TestV2TheReadingOfOneCheck(unittest.TestCase):
    def analysis(self, name):
        return next(a for a in STATE["plan"]["analyses"].values() if a["object"] == name)

    def entries(self, name, index):
        return [(e["path"], e["name"], e["kind"], e["value"]) for e in self.analysis(name)["checks"][index]["entries"]]

    def test_create_relationship_by_hand(self):
        a = self.analysis("op:CREATE-RELATIONSHIP")
        self.assertEqual(len(a["checks"]), 1)
        c = a["checks"][0]
        self.assertEqual((c["kind"], c["target"], c["rule"], c["cite"], c["name"]), ("value_domain", "check:value_domain", "CAP-IS-LAW", "CAP-IS-LAW", "chk:op:CREATE-RELATIONSHIP:0"))
        msg = op_row(STATE["doc"], "op:CREATE-RELATIONSHIP")["payload"]["definition"]["checks"][0]["message"]
        self.assertEqual(self.entries("op:CREATE-RELATIONSHIP", 0),
                         [("param", "param", "REF", "param:geometry"), ("domain[]", "domain", "LIT", "AD"), ("domain[]", "domain", "LIT", "IN"), ("domain[]", "domain", "LIT", "NS"),
                          ("domain[]", "domain", "LIT", "EM"), ("message", "message", "MSG", msg)])
        self.assertFalse(a["keep"])

    def test_a_list_and_a_nested_key_and_an_engine_fact_and_an_undeclared_name(self):
        # COMMS-SEND's second check: live_present, key_params [entity, channel], present {entity: $actor, channel: channel}
        got = self.entries("op:COMMS-SEND", 1)
        self.assertEqual([g for g in got if g[1] in ("key_params", "present.entity", "present.channel")],
                         [("key_params[]", "key_params", "LIT", "entity"), ("key_params[]", "key_params", "REF", "param:channel"), ("present.entity", "present.entity", "LIT", "$actor"),
                          ("present.channel", "present.channel", "REF", "param:channel")])
        notes = dict((e["path"] + "=" + e["raw"], e["note"]) for e in self.analysis("op:COMMS-SEND")["checks"][1]["entries"] if e["note"])
        self.assertIn("key_params[]=entity", notes)
        self.assertIn("engine's own fact", notes["present.entity=$actor"])

    def test_a_nested_param_and_a_nested_literal_and_a_nested_from_key(self):
        self.assertIn(("binds_kind.param", "binds_kind.param", "REF", "param:node_type"), self.entries("op:FILE-CREATE", 0))
        self.assertIn(("binds_kind.literal", "binds_kind.literal", "LIT", "dir"), self.entries("op:FILE-MKDIR", 0))
        self.assertIn(("binds_kind.from_key", "binds_kind.from_key", "REF", "param:target_path"), self.entries("op:FILE-LINK", 2))

    def test_a_number_is_a_whole_number_row_and_zero_is_one(self):
        got = [e for e in self.entries("op:COMMS-RECV", 1) if e[1] == "threshold"]
        self.assertEqual(got, [("threshold", "threshold", "NUM", 0)])
        self.assertIs(type(got[0][3]), int)
        self.assertEqual([e[3] for e in self.entries("op:INSTALL-PRESS", 0) if e[1] == "threshold"], [1])

    def test_a_check_with_no_cite_takes_the_operation_rules_and_is_listed(self):
        c = self.analysis("op:USE-TERM")["checks"][0]
        self.assertEqual((c["kind"], c["cite"], c["rule"]), ("definition_ref", None, "@rule_cited"))
        self.assertEqual([e["name"] for e in c["entries"]], ["entity_kind_param", "term_param", "cite_unresolved", "cite_dangling"])
        self.assertEqual([e["name"] for e in self.analysis("op:CREATE-SPACE")["checks"][0]["entries"]], ["parent_param", "cite_cycle", "cite_missing"])

    def test_a_field_key_is_the_plain_word_even_when_it_shares_an_inputs_name(self):
        got = [e for e in self.analysis("op:BIND-DEVICE")["checks"][0]["entries"] if e["name"] == "field"]
        self.assertEqual([(e["kind"], e["note"]) for e in got], [("LIT", None)])

    def test_a_key_the_operation_does_not_declare_is_the_plain_word_with_a_note(self):
        e = [e for e in self.analysis("op:MEM-GRANT")["checks"][0]["entries"] if e["name"] == "holder_param"][0]
        self.assertEqual((e["kind"], e["value"], e["raw"]), ("LIT", "holder", "holder"))
        self.assertIn("does not declare", e["note"])

    def test_no_check_key_is_unnamed_or_unwritable_in_the_pack(self):
        self.assertTrue(all(not a["problems"] and not a["keep"] for a in STATE["plan"]["analyses"].values()))


class TestV3TheTable(unittest.TestCase):
    def checks_of(self, text):
        return T.check_checks_table_text(text, STATE["plan"], STATE["app_rows"])

    def test_488_lines_r614_to_r1101_in_order_and_the_kinds(self):
        p = STATE["plan"]
        self.assertEqual((len(p["lines"]), p["first_id"], p["last_id"]), (LINES, FIRST_ID, LAST_ID))
        self.assertEqual([l["lid"] for l in p["lines"]], ["R%03d" % i for i in range(FIRST_ID, LAST_ID + 1)])
        kinds = {}
        for l in p["lines"]:
            kinds[l["kind"]] = kinds.get(l["kind"], 0) + 1
        self.assertEqual(kinds, KIND_LINES)
        self.assertEqual(p["lines"][-1]["kind"], "DROP")

    def test_the_drop_line_by_hand(self):
        d = STATE["plan"]["drop"]
        self.assertEqual(d["text"], "R1101 IF action is CREATE-OP AND payload.definition has checks THEN DROP payload.definition.checks")
        self.assertEqual((d["carry"], d["kept_on"]), (98, []))

    def test_the_design_check_lines_by_hand(self):
        mine = [l for l in STATE["plan"]["lines"] if l["ref"] == "op:CREATE-RELATIONSHIP #0"]
        self.assertEqual(len(mine), 8)
        self.assertEqual([l["kind"] for l in mine], ["INSTANCE"] + ["PARAM"] * 5 + ["BLOB", "LINK"])
        self.assertEqual(mine[0]["text"], 'R825 IF action is CREATE-OP AND object is "op:CREATE-RELATIONSHIP" THEN INSERT AFTER row WITH '
                         '{"actor":"@actor","action":"declare-check","object":"@object","target":"check:value_domain","rule_cited":"CAP-IS-LAW","payload":{"instance":"chk:op:CREATE-RELATIONSHIP:0"}}')
        self.assertEqual(mine[1]["text"], 'R826 IF action is CREATE-OP AND object is "op:CREATE-RELATIONSHIP" THEN INSERT AFTER row WITH '
                         '{"actor":"@actor","action":"parameter","object":"chk:op:CREATE-RELATIONSHIP:0","target":"check-key:param","rule_cited":"@rule_cited","payload":{"value":"param:geometry"}}')
        self.assertEqual([json.loads(l["text"].split(" WITH ", 1)[1])["payload"]["value"] for l in mine[2:6]], ["AD", "IN", "NS", "EM"])
        self.assertEqual(json.loads(mine[7]["text"].split(" WITH ", 1)[1]), {"actor": "@actor", "action": "parameter", "object": "chk:op:CREATE-RELATIONSHIP:0", "target": "check-key:message",
                                                                             "rule_cited": "@rule_cited", "payload": {"value": "blob:chk:op:CREATE-RELATIONSHIP:0"}})
        self.assertEqual(list(json.loads(mine[6]["text"].split(" WITH ", 1)[1])), ["actor", "action", "object", "rule_cited", "payload"])

    def test_every_line_has_its_reasoning_comment_directly_before_it(self):
        raw = STATE["table"].split("\n")
        n = 0
        for i, l in enumerate(raw):
            if re.match(r"R\d+ IF ", l):
                n += 1
                m = re.match(r"# (R\d+) \| ids (.+?) \| (.+?) \| place: .*? \| treatment: ([A-Z-]+) \| ruling: (\S+) \| ", raw[i - 1])
                self.assertTrue(m, l[:40])
                self.assertEqual((m.group(1), m.group(5)), (l.split(" ")[0], ":8221"))
                for a in (m.group(2).split() if m.group(2) != "-" else []):
                    self.assertIn(a, STATE["app_rows"])
        self.assertEqual(n, LINES)

    def test_the_instance_comment_names_the_appendix_ids_the_operation_and_the_index(self):
        raw = STATE["table"].split("\n")
        i = next(k for k, l in enumerate(raw) if l.startswith("R825 IF "))
        self.assertIn("ids A051 A052 A062 A063 | op:CREATE-RELATIONSHIP #0 |", raw[i - 1])
        self.assertIn("treatment: CHECK-INSTANCE", raw[i - 1])

    def test_the_table_s_own_check_is_green(self):
        self.assertEqual(self.checks_of(STATE["table"]), [])

    def test_generation_conservation_each_line_holds_on_exactly_its_rows(self):
        self.assertEqual(T.checks_generation_conservation(STATE["plan"]), [])

    def test_a_missing_line_reds_the_table_check(self):
        raw = STATE["table"].split("\n")
        i = next(k for k, l in enumerate(raw) if l.startswith("R830 IF "))
        got = self.checks_of("\n".join(raw[:i - 1] + raw[i + 1:]))
        self.assertTrue(any("R830 appears 0 times" in p for p in got), got[:2])

    def test_a_missing_comment_reds_the_table_check(self):
        raw = STATE["table"].split("\n")
        i = next(k for k, l in enumerate(raw) if l.startswith("R830 IF "))
        got = self.checks_of("\n".join(raw[:i - 1] + raw[i:]))
        self.assertTrue(any("R830 has no reasoning comment" in p for p in got), got[:2])

    def test_a_line_twice_a_foreign_line_and_a_changed_line_red_the_table_check(self):
        raw = STATE["table"].split("\n")
        i = next(k for k, l in enumerate(raw) if l.startswith("R830 IF "))
        self.assertTrue(any("appears 2 times" in p for p in self.checks_of(STATE["table"] + raw[i] + "\n")))
        foreign = 'R9999 IF action is CREATE-OP AND object is "op:BIND-DEVICE" THEN INSERT AFTER row WITH {"actor":"@actor","action":"declare-check","object":"@object","target":"check:kind","rule_cited":"X","payload":{"instance":"x"}}'
        self.assertTrue(any("R9999" in p for p in self.checks_of(STATE["table"] + "# R9999 | ids - | x | place: x | treatment: CHECK-INSTANCE | ruling: :8221 | x\n" + foreign + "\n")))
        changed = STATE["table"].replace('"value":"AD"', '"value":"AX"', 1)
        self.assertNotEqual(changed, STATE["table"])
        self.assertTrue(any("differs from the plan's text" in p for p in self.checks_of(changed)))

    def test_a_comment_that_stands_on_another_ruling_reds_the_table_check(self):
        changed = STATE["table"].replace("ruling: :8221 | check 0 of op:CREATE-RELATIONSHIP", "ruling: :8100 | check 0 of op:CREATE-RELATIONSHIP", 1)
        self.assertNotEqual(changed, STATE["table"])
        self.assertTrue(any("not :8221" in p for p in self.checks_of(changed)))


class TestV4TheFoundedNames(unittest.TestCase):
    def test_37_born_17_kinds_20_keys_and_31_untyped(self):
        names = STATE["plan"]["names"]
        born = [n for n in names if n["status"] == "BORN"]
        self.assertEqual((len(names), len(born), len([n for n in names if n["status"] == "UNTYPED"])), (68, 37, 31))
        self.assertEqual((sum(1 for n in born if n["kind"] == "check"), sum(1 for n in born if n["kind"] == "key")), (17, 20))
        self.assertEqual(sorted(n["name"][len("check:"):] for n in born if n["kind"] == "check"), sorted(KIND_COUNTS))

    def test_the_typed_keys_by_hand(self):
        got = dict((n["name"][len("check-key:"):], n["type"]) for n in STATE["plan"]["names"] if n["kind"] == "key" and n["status"] == "BORN")
        self.assertEqual(got, BORN_KEYS)

    def test_the_untyped_keys_by_hand(self):
        got = sorted(n["name"][len("check-key:"):] for n in STATE["plan"]["names"] if n["status"] == "UNTYPED")
        self.assertEqual(got, sorted(UNTYPED_KEYS))

    def test_a_check_kind_is_born_with_no_type(self):
        for n in STATE["plan"]["names"]:
            if n["kind"] == "check":
                self.assertIsNone(n["type"])
        births = [l for l in STATE["plan"]["lines"] if l["kind"] == "BIRTH" and '"object":"check:' in l["text"]]
        self.assertEqual(len(births), 17)
        self.assertTrue(all('"payload"' not in l["text"] for l in births))

    def test_a_name_is_typed_only_when_every_use_implies_one_type(self):
        # key_params: 5 uses name an input, 4 do not: untyped, with the lenient reading recorded
        n = next(n for n in STATE["plan"]["names"] if n["name"] == "check-key:key_params")
        self.assertEqual((n["status"], n["type"], n["lenient"]), ("UNTYPED", None, "reference"))
        self.assertIn("4 of 9 uses imply no type", n["reason"])
        # the message and the threshold
        by = dict((n["name"], n) for n in STATE["plan"]["names"])
        self.assertEqual((by["check-key:message"]["type"], by["check-key:threshold"]["type"]), ("reference", "whole-number"))

    def test_two_types_for_one_name_is_untyped(self):
        doc = copy.deepcopy(STATE["doc"])
        # a key whose values are an input in one operation and a number in another: make BIND-DEVICE's first check's key_param a number
        op_row(doc, "op:BIND-DEVICE")["payload"]["definition"]["checks"][0]["param"] = 5
        an = dict((i, T.analyse_checks(r, STATE["plan"]["app_by_field"])) for i, r in enumerate(rows_of(doc)) if r.get("action") == "CREATE-OP")
        names = T.check_founded_names(an, sorted(an))
        n = next(x for x in names if x["name"] == "check-key:param")
        self.assertEqual((n["status"], n["type"]), ("UNTYPED", None))
        self.assertIn("two types", n["reason"])

    def test_each_birth_precedes_the_first_operation_that_uses_it_in_pack_order(self):
        rows = STATE["plan"]["rows"]
        for n in STATE["plan"]["names"]:
            uses = [i for i in STATE["plan"]["op_idx"] if any(n["name"] in (T.CHECK_PREFIX + c["kind"],) or any(T.CKEY_PREFIX + e["name"] == n["name"] for e in c["entries"])
                                                                for c in STATE["plan"]["analyses"][i]["checks"])]
            self.assertEqual(n["first"], uses[0], n["name"])
            if n["status"] == "BORN":
                line = next(l for l in STATE["plan"]["lines"] if l["kind"] == "BIRTH" and ('"object":"%s"' % n["name"]) in l["text"])
                self.assertEqual(line["op"], rows[uses[0]]["object"])
                self.assertIn(" THEN INSERT BEFORE row ", line["text"])

    def test_the_names_are_apart_from_part_two_s_and_the_genesis(self):
        for n in STATE["plan"]["names"]:
            self.assertTrue(n["name"].startswith(("check:", "check-key:")))
        text = STATE["table"]
        for g in ("PC_RUNTIME", "FOUND-STORE", "CREATE-ACTOR", "CREATE-TUNNEL"):
            self.assertNotIn('"object":"%s"' % g, text)

    def test_a_kind_outside_the_closed_set_is_marked_listed_and_not_born(self):
        def mut(doc):
            op_row(doc, "op:CREATE-RELATIONSHIP")["payload"]["definition"]["checks"][0]["check"] = "wild_kind"
        doc, _p = crafted_pack(mut)
        plan = T.checks_plan(doc, STATE["app_rows"], FIRST_ID)
        c = next(a for a in plan["analyses"].values() if a["object"] == "op:CREATE-RELATIONSHIP")["checks"][0]
        self.assertEqual(c["target"], "check:UNFOUNDED:wild_kind")
        self.assertNotIn("check:wild_kind", [n["name"] for n in plan["names"]])
        self.assertNotIn('"object":"check:UNFOUNDED', plan["lines"] and "\n".join(l["text"] for l in plan["lines"]))
        self.assertIn('"target":"check:UNFOUNDED:wild_kind"', next(l for l in plan["lines"] if l["ref"] == "op:CREATE-RELATIONSHIP #0")["text"])
        self.assertIn("OUTSIDE the closed set", next(l for l in plan["lines"] if l["ref"] == "op:CREATE-RELATIONSHIP #0")["core"])
        self.assertIn("check:UNFOUNDED:wild_kind", T.report_check_names(plan))


class TestV5TheScratchRunAlone(unittest.TestCase):
    def test_the_counts(self):
        s = STATE["r1"][1][0]
        self.assertEqual((s["rows_in"], s["rows_out"], s["rows_inserted"]), (ROWS_IN, ALONE_OUT, INSERTED))
        self.assertEqual((s["rows_cut"], s["rows_folded"], s["steps_left_empty"], s["dead_lines"], s["inert_lines"]), (0, 0, 0, [], []))
        self.assertEqual(len(rows_of(STATE["r1"][2])), ALONE_OUT)

    def test_the_inserted_rows_by_kind(self):
        rows = rows_of(STATE["r1"][2])
        self.assertEqual(sum(1 for r in rows if r["action"] == "declare-check"), 72)
        self.assertEqual(sum(1 for r in rows if r["action"] == "found-blob"), 62)
        self.assertEqual(sum(1 for r in rows if r["action"] == "parameter" and r["target"].startswith("check-key:")), 254 + 62)
        self.assertEqual(sum(1 for r in rows if r["action"] == "parameter" and r["target"] == "check-key:message"), 62)
        self.assertEqual(sum(1 for r in rows if r["action"] == "found-name"), 37)

    def test_the_oracle_the_inverse_and_the_checkers(self):
        eq = (all(read(os.path.join(STATE["out1"], f)) == read(os.path.join(STATE["out2"], f)) for f in ("pack-out.json", "trail.jsonl")), "equal")
        checks, counts, per_check, per_op, (typed, untyped, unfounded) = T.verify_checks_run(STATE["doc"], STATE["doc"], STATE["r1"][2], STATE["r1"][1], STATE["plan"], eq, (True, "x"), 0)
        self.assertEqual([(n, d) for n, ok, d in checks if not ok], [])
        self.assertEqual(len(checks), 14)
        self.assertEqual((counts["checks in the old pack"], counts["instance rows found"], counts["message blobs"], counts["message links"]), (72, 72, MESSAGES, MESSAGES))
        self.assertEqual((counts["list members"], counts["nested parts"]), (LIST_MEMBERS, NESTED_PARTS))
        self.assertEqual(dict((k[len("instances "):], v) for k, v in counts.items() if k.startswith("instances ")), KIND_COUNTS)
        self.assertEqual(dict((k[len("key "):], v) for k, v in counts.items() if k.startswith("key ")), KEY_ROWS)
        self.assertEqual(counts["rows owed and found"], INSERTED - 37)
        self.assertEqual((len(typed), len(untyped), unfounded), (37, 31, []))
        self.assertEqual(sorted(n[len("check-key:"):] for n in untyped), sorted(UNTYPED_KEYS))
        self.assertEqual(len(per_check), 72)
        self.assertTrue(all(c["full"] for c in per_check))

    def test_the_manager_s_design_check_create_relationship(self):
        rows = block_of(STATE["r1"][2], "chk:op:CREATE-RELATIONSHIP:0")
        old = op_row(STATE["doc"], "op:CREATE-RELATIONSHIP")["payload"]["definition"]["checks"][0]
        self.assertEqual(len(rows), 8)
        i = rows[0]
        self.assertEqual((i["actor"], i["action"], i["object"], i["target"], i["rule_cited"], i["payload"]),
                         ("PC_RUNTIME", "declare-check", "op:CREATE-RELATIONSHIP", "check:value_domain", "CAP-IS-LAW", {"instance": "chk:op:CREATE-RELATIONSHIP:0"}))
        self.assertEqual([(r["object"], r["target"], r["payload"]["value"]) for r in rows[1:6]],
                         [("chk:op:CREATE-RELATIONSHIP:0", "check-key:param", "param:geometry")] + [("chk:op:CREATE-RELATIONSHIP:0", "check-key:domain", v) for v in ("AD", "IN", "NS", "EM")])
        self.assertEqual((rows[6]["action"], rows[6]["object"], rows[6]["payload"]), ("found-blob", "blob:chk:op:CREATE-RELATIONSHIP:0", {"content": old["message"]}))
        self.assertEqual((rows[7]["action"], rows[7]["object"], rows[7]["target"], rows[7]["payload"]), ("parameter", "chk:op:CREATE-RELATIONSHIP:0", "check-key:message", {"value": "blob:chk:op:CREATE-RELATIONSHIP:0"}))
        self.assertNotIn("check-key:cite", [r.get("target") for r in rows])
        out_op = op_row(STATE["r1"][2], "op:CREATE-RELATIONSHIP")
        self.assertNotIn("checks", out_op["payload"]["definition"])
        self.assertEqual(rows_of(STATE["r1"][2]).index(rows[0]), rows_of(STATE["r1"][2]).index(out_op) + 1)

    def test_a_list_a_nested_key_and_a_number_in_the_output_by_hand(self):
        rows = block_of(STATE["r1"][2], "chk:op:COMMS-SEND:1")
        self.assertEqual(rows[0]["rule_cited"], "COMM-LAW-CONTRACT")
        self.assertEqual([(r["target"], r["payload"]["value"]) for r in rows[1:8]],
                         [("check-key:open_action", "COMMS-OPEN"), ("check-key:close_action", "COMMS-CLOSE"), ("check-key:key_params", "entity"), ("check-key:key_params", "param:channel"),
                          ("check-key:close_actor_key", "entity"), ("check-key:present.entity", "$actor"), ("check-key:present.channel", "param:channel")])
        self.assertEqual((len(rows), rows[8]["action"], rows[9]["target"]), (10, "found-blob", "check-key:message"))
        th = [r for r in rows_of(STATE["r1"][2]) if r.get("target") == "check-key:threshold"]
        self.assertEqual(len(th), 4)
        self.assertTrue(all(type(r["payload"]["value"]) is int for r in th))

    def test_a_check_with_no_cite_carries_the_operation_rule(self):
        rows = block_of(STATE["r1"][2], "chk:op:USE-TERM:0")
        self.assertEqual(rows[0]["rule_cited"], op_row(STATE["doc"], "op:USE-TERM")["rule_cited"])
        self.assertEqual(sorted(n for n in NO_CITE), sorted(c["name"] for a in STATE["plan"]["analyses"].values() for c in a["checks"] if not c["cite"]))

    def test_the_path_leaves_all_98_and_only_that_path_moves(self):
        out_ops = ops_of(STATE["r1"][2])
        self.assertEqual(len(out_ops), 99)
        self.assertTrue(all("checks" not in r["payload"]["definition"] for r in out_ops))
        old = dict((r["object"], r) for r in ops_of(STATE["doc"]))
        for r in out_ops:
            want = copy.deepcopy(old[r["object"]])
            want["payload"]["definition"].pop("checks", None)
            self.assertEqual(r, want, r["object"])

    def test_the_trail_names_each_insert_and_the_98_drops(self):
        trail = STATE["r1"][1][1:]
        per = {}
        for r in trail:
            per[r["line"]] = per.get(r["line"], 0) + 1
        self.assertEqual(sum(1 for r in trail if r["kind"] == "insert"), INSERTED)
        self.assertEqual(per["R1101"], 98)
        self.assertEqual(sum(1 for r in trail if r["kind"] == "change"), 98)
        self.assertTrue(all(per[l["lid"]] == 1 for l in STATE["plan"]["lines"] if l["kind"] != "DROP"))

    def test_two_runs_are_byte_equal_and_the_copy_is_unchanged(self):
        for f in ("pack-out.json", "trail.jsonl"):
            self.assertEqual(read(os.path.join(STATE["out1"], f)), read(os.path.join(STATE["out2"], f)))
        self.assertEqual(sha(STATE["copy"]), PACK_SHA)

    def test_the_inserted_rows_hold_no_time_only_their_columns_and_no_name_the_writer_refuses(self):
        for r in rows_of(STATE["r1"][2]):
            if r["action"] in ("declare-check", "found-blob") or (r["action"] == "parameter" and r["target"].startswith("check-key:")) or (r["action"] == "found-name" and r["object"].startswith(("check:", "check-key:"))):
                want = set(["actor", "action", "object", "target", "rule_cited", "payload"])
                if r["action"] in ("found-blob", "found-name"):
                    want.discard("target")
                if r["action"] == "found-name" and r["object"].startswith("check:"):
                    want.discard("payload")
                self.assertEqual(set(r), want, r)
                for col in ("object", "target"):
                    v = r.get(col)
                    if isinstance(v, str):
                        self.assertIsNone(re.search(r"[ \t\n\r!;]", v), v)
                        self.assertIsNone(T.TIMEY.search(v), v)


class TestV6ThePlants(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.lines = STATE["table"].split("\n")
        cls.abf = STATE["plan"]["app_by_field"]

    def checks(self, text):
        out = run_alone(text)[2]
        _c, _pc, _po, items = T.check_findings(STATE["doc"], out, self.abf)
        _n, rec = T.recoverable_findings(STATE["doc"], out, self.abf)
        _m, msg = T.message_findings(STATE["doc"], out)
        _t, _u, _f, names = T.check_names_findings(STATE["doc"], out)
        return items, rec, msg, names, T.check_checks_table_text(text, STATE["plan"], STATE["app_rows"])

    def idx(self, lid):
        return next(k for k, l in enumerate(self.lines) if l.startswith(lid + " IF "))

    def without(self, lids):
        skip = set()
        for lid in lids:
            i = self.idx(lid)
            skip.update((i - 1, i))
        return "\n".join(l for k, l in enumerate(self.lines) if k not in skip)

    def mine(self):
        return [l for l in STATE["plan"]["lines"] if l["ref"] == "op:CREATE-RELATIONSHIP #0"]

    def test_control_the_unmodified_table_is_green_on_every_check(self):
        self.assertEqual([bool(g) for g in self.checks(STATE["table"])], [False] * 5)

    def test_plant_1_a_check_dropped_from_the_table_reds_the_every_check_check(self):
        got = self.checks(self.without([l["lid"] for l in self.mine()]))
        self.assertTrue(any("has 0 rows, it needs exactly one" in p for p in got[0]), got[0][:2])

    def test_plant_2_a_list_member_lost_reds_the_every_check_check(self):
        dom = [l for l in self.mine() if l["kind"] == "PARAM" and '"target":"check-key:domain"' in l["text"]]
        self.assertEqual(len(dom), 4)
        got = self.checks(self.without([dom[1]["lid"]]))
        self.assertTrue(any("not the rows the check owes" in p for p in got[0]), got[0][:2])
        self.assertTrue(got[1], "the read-back reds too")

    def test_plant_3_a_message_not_linked_reds_the_message_check(self):
        link = next(l for l in self.mine() if l["kind"] == "LINK")
        got = self.checks(self.without([link["lid"]]))
        self.assertTrue(any("linked by 0 parameter rows" in p for p in got[2]), got[2][:2])

    def test_plant_3b_a_blob_without_its_text_or_a_link_to_another_name_reds_the_message_check(self):
        blob = next(l for l in self.mine() if l["kind"] == "BLOB")
        got = self.checks(STATE["table"].replace(blob["text"], blob["text"].replace('"content":"', '"content":"X', 1)))
        self.assertTrue(any("not the message text" in p for p in got[2]), got[2][:2])

    def test_plant_4_a_line_without_its_comment_reds_the_table_check(self):
        i = self.idx(self.mine()[0]["lid"])
        got = self.checks("\n".join(self.lines[:i - 1] + self.lines[i:]))
        self.assertTrue(any("has no reasoning comment" in p for p in got[4]), got[4][:2])
        self.assertFalse(got[0], "the output is unchanged, so the output check stays green: the table check is the one that reds")

    def test_plant_5_a_value_changed_reds_the_every_check_check(self):
        got = self.checks(STATE["table"].replace('"value":"AD"', '"value":"AX"', 1))
        self.assertTrue(any("not the rows the check owes" in p for p in got[0]), got[0][:2])

    def test_plant_6_a_cite_changed_reds_the_every_check_check(self):
        # a check whose cite differs from its operation's own rule: COMMS-SEND #1 (COMM-LAW-CONTRACT against CAP-IS-LAW)
        inst = next(l for l in STATE["plan"]["lines"] if l["ref"] == "op:COMMS-SEND #1" and l["kind"] == "INSTANCE")
        got = self.checks(STATE["table"].replace(inst["text"], inst["text"].replace('"rule_cited":"COMM-LAW-CONTRACT"', '"rule_cited":"@rule_cited"', 1)))
        self.assertTrue(any("not the rows the check owes" in p for p in got[0]), got[0][:2])

    def test_plant_7_a_name_born_after_its_first_use_reds_the_names_check(self):
        b = next(l for l in STATE["plan"]["lines"] if l["kind"] == "BIRTH" and '"object":"check-key:param"' in l["text"])
        bad = b["text"].replace('object is "op:BIND-DEVICE"', 'object is "op:FILE-CREATE"')
        self.assertNotEqual(bad, b["text"])
        got = self.checks(STATE["table"].replace(b["text"], bad))
        self.assertTrue(any("after its first use" in p for p in got[3]), got[3][:2])

    def test_plant_8_an_invented_row_reds_the_every_check_check(self):
        extra = ('R9000 IF action is CREATE-OP AND object is "op:BIND-DEVICE" THEN INSERT AFTER row WITH {"actor":"@actor","action":"parameter","object":"chk:op:BIND-DEVICE:0",'
                 '"target":"check-key:param","rule_cited":"@rule_cited","payload":{"value":"param:driver"}}')
        got = self.checks(STATE["table"] + "# R9000 | ids - | x | place: x | treatment: CHECK-PARAMETER | ruling: :8221 | planted\n" + extra + "\n")
        self.assertTrue(got[0], "an invented parameter row on an instance reds")

    def test_plant_9_a_nested_part_lost_reds_the_read_back(self):
        part = next(l for l in STATE["plan"]["lines"] if l["ref"] == "op:FILE-CREATE #0" and '"target":"check-key:binds_kind.param"' in l["text"])
        got = self.checks(self.without([part["lid"]]))
        self.assertTrue(got[0] and got[1], (got[0][:1], got[1][:1]))

    def test_plant_10_two_list_members_swapped_reds_the_every_check_check(self):
        dom = [l for l in self.mine() if '"target":"check-key:domain"' in l["text"]]
        a, b = dom[0], dom[1]
        text = STATE["table"].replace(a["text"], "@@A@@").replace(b["text"], "@@B@@")
        text = text.replace("@@A@@", a["text"].replace(a["lid"], b["lid"], 1)).replace("@@B@@", b["text"].replace(b["lid"], a["lid"], 1))
        got = self.checks(text)
        self.assertTrue(any("not the rows the check owes" in p for p in got[0]), got[0][:2])

    def test_plant_11_the_drop_line_removed_reds_the_every_check_check(self):
        got = self.checks(self.without(["R1101"]))
        self.assertTrue(any("is still in the payload" in p for p in got[0]), got[0][:2])

    def test_plant_12_the_last_list_member_lost_reds_the_every_check_check(self):
        # the last member removed while the drop line stays: the path is gone and a member has no row
        dom = [l for l in self.mine() if '"target":"check-key:domain"' in l["text"]]
        got = self.checks(self.without([dom[3]["lid"]]))
        self.assertTrue(any("not the rows the check owes (row 6 of 8 owed" in p for p in got[0]), got[0][:2])

    def test_plant_14_a_doubled_row_reds_the_every_check_check(self):
        dom = [l for l in self.mine() if '"target":"check-key:domain"' in l["text"]][0]
        twice = dom["text"].replace(dom["lid"], "R9001", 1)
        got = self.checks(STATE["table"] + "# R9001 | ids - | x | place: x | treatment: CHECK-PARAMETER | ruling: :8221 | planted\n" + twice + "\n")
        self.assertTrue(got[0], got[0][:1])

    def test_plant_13_an_instance_whose_check_kind_is_changed_reds_the_every_check_check(self):
        inst = self.mine()[0]
        got = self.checks(STATE["table"].replace(inst["text"], inst["text"].replace("check:value_domain", "check:require_prior", 1)))
        self.assertTrue(any("not the rows the check owes" in p for p in got[0]), got[0][:2])


class TestV7TheCombinedRun(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        d = scratch_dir()
        doc = STATE["doc"]
        res = T.papers.build(Q4, PATHS, Q3, OVERRIDES, 359, 737)
        app_rows, app_counts = T.read_appendix(APPENDIX)
        t2 = T.make_plan(doc, T.first_half(res, app_rows, app_counts))
        t2_table = T.render_table(t2, T.first_half_head(t2, PACK_SHA))
        link_first = 1 + sum(1 for e in t2 if e["status"] == "LINED")
        links = T.link_plan(doc, app_rows, link_first)
        links_table = T.render_links_table(links, ["x"])
        plan4 = T.inputs_plan(doc, app_rows, link_first + 2 * sum(1 for e in links if e["status"] == "LINED"))
        t4_table = T.render_inputs_table(plan4, ["x"])
        plan = T.checks_plan(doc, app_rows, plan4["last_id"] + 1)
        cls.plan4, cls.plan = plan4, plan
        earlier, both = os.path.join(d, "EARLIER.txt"), os.path.join(d, "BOTH.txt")
        write(earlier, t2_table + "\n" + links_table + "\n" + t4_table)
        write(both, t2_table + "\n" + links_table + "\n" + t4_table + "\n" + T.render_checks_table(plan, ["x"]))
        cls.earlier = T.run_scratch(STATE["copy"], earlier, PATHS, os.path.join(d, "earlier"))
        cls.r1 = T.run_scratch(STATE["copy"], both, PATHS, os.path.join(d, "run1"))
        cls.r2 = T.run_scratch(STATE["copy"], both, PATHS, os.path.join(d, "run2"))
        cls.out1, cls.out2, cls.earlier_dir = os.path.join(d, "run1"), os.path.join(d, "run2"), os.path.join(d, "earlier")

    def test_the_ids_here_follow_part_two_s(self):
        self.assertEqual((self.plan4["last_id"], self.plan["first_id"], self.plan["last_id"]), (613, FIRST_ID, LAST_ID))

    def test_the_earlier_output_is_part_two_s_recorded_combined_pack(self):
        self.assertEqual(sha(os.path.join(self.earlier_dir, "pack-out.json")), T4_COMBINED_PACK_SHA)

    def test_counts_and_every_check_green(self):
        eq = (all(read(os.path.join(self.out1, f)) == read(os.path.join(self.out2, f)) for f in ("pack-out.json", "trail.jsonl")), "equal")
        checks, counts, per_check, per_op, (typed, untyped, unfounded) = T.verify_checks_run(STATE["doc"], self.earlier[2], self.r1[2], self.r1[1], self.plan, eq, (True, "x"), EARLIER_ROWS)
        self.assertEqual([(n, d) for n, ok, d in checks if not ok], [])
        self.assertEqual(len(checks), 14)
        self.assertEqual(self.r1[1][0]["rows_out"], COMBINED_OUT)
        self.assertEqual((counts["checks in the old pack"], counts["instance rows found"]), (72, 72))

    def test_part_two_s_rows_are_untouched_and_this_part_follows_them(self):
        earlier_rows = copy.deepcopy(rows_of(self.earlier[2]))
        for r in earlier_rows:
            if r["action"] == "CREATE-OP":
                r["payload"]["definition"].pop("checks", None)
        out_rows = [r for r in rows_of(self.r1[2]) if not (r["action"] in ("declare-check", "found-blob") or (r["action"] == "found-name" and r["object"].startswith(("check:", "check-key:"))) or
                                                           (r["action"] == "parameter" and r["target"].startswith("check-key:")))]
        self.assertEqual(out_rows, earlier_rows)
        rows = rows_of(self.r1[2])
        i = next(k for k, r in enumerate(rows) if r["action"] == "CREATE-OP" and r["object"] == "op:CREATE-RELATIONSHIP")
        self.assertEqual([r["action"] for r in rows[i + 1:i + 8]], ["declare-input"] * 4 + ["parameter", "CREATE-RELATIONSHIP", "declare-check"])


class TestV8TheLaw(unittest.TestCase):
    def test_a_pack_under_src_is_refused_and_nothing_written(self):
        code, out = run_cli(*cli_args(os.path.join(REPO, "src", "awigos", "founding", "founding-pack.json"), None, "--checks", "--check"))
        self.assertEqual(code, 2)
        self.assertIn("under src/", out)

    def test_an_output_folder_under_src_is_refused(self):
        code, out = run_cli(*cli_args(STATE["copy"], os.path.join(REPO, "src", "t5-x"), "--checks"))
        self.assertEqual(code, 2)
        self.assertFalse(os.path.exists(os.path.join(REPO, "src", "t5-x")))

    def test_two_parts_together_are_refused(self):
        for pair in (("--inputs", "--checks"), ("--links", "--checks"), ("--links", "--inputs")):
            code, out = run_cli(*cli_args(STATE["copy"], None, *(pair + ("--check",))))
            self.assertEqual(code, 2, pair)
            self.assertIn("run one at a time", out)

    def test_check_writes_nothing_and_exits_3_with_untyped_names(self):
        d = scratch_dir()
        out = os.path.join(d, "o")
        code, text = run_cli(*cli_args(STATE["copy"], out, "--checks", "--check"))
        self.assertEqual(code, 3, text[-300:])
        self.assertFalse(os.path.exists(out))
        self.assertIn("MECE and reasoning check: green (488 lines)", text)

    def test_run_with_check_is_refused(self):
        code, text = run_cli(*cli_args(STATE["copy"], os.path.join(scratch_dir(), "o"), "--checks", "--check", "--run"))
        self.assertEqual(code, 2)

    def test_keys_that_cannot_carry_a_row_keep_the_path_and_the_checker_agrees(self):
        # a null list member and a decimal each keep definition.checks on their operation, are listed, and the scratch run over such a pack is green
        def mut(doc):
            op_row(doc, "op:CREATE-RELATIONSHIP")["payload"]["definition"]["checks"][0]["domain"] = ["AD", None, "NS", "EM"]
            op_row(doc, "op:COMMS-RECV")["payload"]["definition"]["checks"][1]["threshold"] = 1.5
        doc, path = crafted_pack(mut)
        plan = T.checks_plan(doc, STATE["app_rows"], FIRST_ID)
        self.assertEqual(plan["drop"]["kept_on"], ["op:COMMS-RECV", "op:CREATE-RELATIONSHIP"])
        self.assertIn("AND NOT object in [", plan["drop"]["text"])
        self.assertTrue(all(any("domain" in p or "threshold" in p for p in a["problems"]) for a in plan["analyses"].values() if a["keep"]))
        self.assertEqual(T.check_checks_table_text(T.render_checks_table(plan, ["x"]), plan, STATE["app_rows"]), [])
        self.assertEqual(T.checks_generation_conservation(plan), [])
        out = run_alone(T.render_checks_table(plan, ["x"]), path)
        eq = (True, "x")
        checks, counts, per_check, per_op, _n = T.verify_checks_run(doc, doc, out[2], out[1], plan, eq, (True, "x"), 0)
        self.assertEqual([(n, d) for n, ok, d in checks if not ok], [])
        kept = [r["op"] for r in per_op if not r["dropped"] and r["checks"]]
        self.assertEqual(sorted(kept), ["op:COMMS-RECV", "op:CREATE-RELATIONSHIP"])
        self.assertEqual(sum(1 for c in per_check if not c["full"]), 2)
        for name in kept:
            self.assertIn("checks", op_row(out[2], name)["payload"]["definition"])
        self.assertEqual(sum(1 for r in rows_of(out[2]) if r["action"] == "declare-check"), 72)

    def test_an_empty_list_an_empty_object_a_boolean_and_a_deep_value_are_problems_not_rows(self):
        base = op_row(STATE["doc"], "op:CREATE-RELATIONSHIP")
        for key, val, word in (("domain", [], "empty list"), ("present", {}, "empty object"), ("threshold", True, "not a plain word or a whole number"), ("present", {"channel": {"b": "c"}}, "not a plain word or a whole number"),
                               ("param", "", "not a plain word or a whole number")):
            row = copy.deepcopy(base)
            row["payload"]["definition"]["checks"][0][key] = val
            a = T.analyse_checks(row, STATE["plan"]["app_by_field"])
            self.assertTrue(a["keep"], key)
            self.assertTrue(any(word in p for p in a["problems"]), (key, a["problems"]))
            owed, why = T.expected_block(row, 0, row["payload"]["definition"]["checks"][0], STATE["plan"]["app_by_field"])
            self.assertTrue(why, key)

    def test_a_key_the_appendix_names_nowhere_keeps_the_path(self):
        def mut(doc):
            op_row(doc, "op:CREATE-RELATIONSHIP")["payload"]["definition"]["checks"][0]["zzz_unnamed"] = "x"
        doc = copy.deepcopy(STATE["doc"])
        mut(doc)
        plan = T.checks_plan(doc, STATE["app_rows"], FIRST_ID)
        self.assertEqual(plan["drop"]["kept_on"], ["op:CREATE-RELATIONSHIP"])
        a = next(a for a in plan["analyses"].values() if a["object"] == "op:CREATE-RELATIONSHIP")
        self.assertTrue(any("zzz_unnamed is named in no row of Appendix A" in p for p in a["problems"]), a["problems"])
        self.assertNotIn("zzz_unnamed", "\n".join(l["text"] for l in plan["lines"]))

    def test_the_real_pack_is_byte_equal_at_the_end(self):
        self.assertEqual(sha(PACK), PACK_SHA)


if __name__ == "__main__":
    unittest.main()
