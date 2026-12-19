# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: engine-tests · OS-architecture vocabulary (a script that writes each blob-homed or sealed input of an operation as a declaration row beside the
# operation's creating row, accounts every other entry of the three maps, births the two verdict kind labels before any use, drops the three payload paths those entries consumed, and proves over a scratch copy
# of the founding pack that no entry is lost). HOST ONLY: scratch copies, no guest, no boot, no lock.
# NON-GOAL: no offensive capability. Full declaration: SCOPE-STATEMENT.md.
"""AWIG-REFOUND-T6 - THE TABLE WRITES THE BLOB-HOMED AND SEALED INPUTS AS DECLARATION ROWS AND A SCRATCH RUN SHOWS NONE IS LOST: tools/refound/table_gen.py --blobs.
(the re-cut plan, sha256 868078164e44ff7dec2354e2ee83ba701c8e676a7aeacc6107242215dc4d98a2, 44 lines, countersigned at board :8317 on archi's ruling :8307. The binding read for tests/suite_classes.py is the
tool's path: tools/refound/table_gen.py. This module REPLACES the previous builder's A0 pin module of the same name, whose premise :8307 ruled false.)

HOST ONLY. The real pack (src/awigos/founding/founding-pack.json) is only COPIED, once, into a scratch folder this module makes and removes by its explicit path; every run is over the copy.
Every expected value is typed by hand from the unit's A0 census and A2 runs (taken by command before this module was written), never read back from the tool (rule 16).

  V0  static: the tool source carries the provenance header, opens no path of the plans folder, none of the old estate name; this module none; the constants are the rulings; the hash type is the third type.
  V1  THE CENSUS: six operations carry the three maps, the entries typed by hand, Appendix A's eleven rows agree; a changed row, a changed count, a verdict-prefixed name or a pack that is not this one refuses.
  V2  THE READING OF THE ENTRIES: the 24 entries of the six operations and the account of each (6 declarations, 2 read from T4's rows, 4 hash names, 2 length names, 4 listed slots, 6 paths); the cases that keep a path.
  V3  THE TABLE: 11 lines R1102 to R1112, each preceded by its reasoning comment; typed lines by hand; the table's own check is green and red for a missing line and a missing comment.
  V4  THE LABELS AND THE TYPES: the hash type is the third of three; MATCH and NO-MATCH are born by name before the verify operation, with no type; the four input names are listed untyped and not born.
  V5  THE SCRATCH RUN, THIS PART ALONE: 276 rows in, 284 out; the oracle and the inverse; every check green; the six declaration rows by hand; the three paths gone; two runs byte-equal.
  V6  THE PLANTS: PLANT 1 a declaration dropped, PLANT 2 a hash row and a length row written, PLANT 3 a label used before it is born, PLANT 4 a comment removed, and more; each reds its check; the control is green.
  V7  THE COMBINED RUN (the first half and parts one to three, then this part): 276 in, 1390 out; the earlier output is part three's recorded combined pack; the name input of the verify pair is read from T4's row.
  V8  THE LAW: the tool refuses a pack or an output folder under src/, writes nothing with --check, refuses two parts together; the real pack is byte-equal at the end.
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
T5_COMBINED_PACK_SHA = "91bcd5f16ede38de7ff89c4b415b06dce12665796ade702db7bb0aa40eb9ea8c"       # part three's recorded combined pack (its close)
ROWS_IN, ALONE_OUT, COMBINED_OUT, INSERTED, EARLIER_ROWS, LINES = 276, 284, 1390, 8, 1106, 11
FIRST_ID, LAST_ID = 1102, 1112
KIND_LINES = {"BIRTH": 2, "DECLARE": 6, "DROP": 3}
MAPS = {
    "op:COMMS-SEND": {"content_params": {"message": "message_hash"}},
    "op:FILE-WRITE": {"content_params": {"content": {"hash": "content_hash", "length": "length"}}},
    "op:SEAL-SECRET": {"secret_params": {"value": "secret_hash"}},
    "op:VERIFY-SECRET": {"secret_verify": {"name_param": "name", "candidate_param": "candidate", "result_field": "result", "hash_field": "secret_hash"}},
    "op:PRESENT-CREDENTIAL": {"secret_verify": {"name_param": "name", "candidate_param": "candidate", "result_field": "result", "hash_field": "secret_hash"}},
    "op:FILE-TRUNCATE": {"content_params": {"content": {"hash": "content_hash", "length": "length"}}},
}
APPENDIX_COUNTS = {"A112": ("definition.content_params", 3), "A113": ("definition.content_params.<param>", 3), "A114": ("definition.content_params.<param>.hash", 2),
                   "A115": ("definition.content_params.<param>.length", 2), "A148": ("definition.secret_params", 1), "A149": ("definition.secret_params.<param>", 1),
                   "A150": ("definition.secret_verify", 2), "A151": ("definition.secret_verify.candidate_param", 2), "A152": ("definition.secret_verify.hash_field", 2),
                   "A153": ("definition.secret_verify.name_param", 2), "A154": ("definition.secret_verify.result_field", 2)}
# the account of each of the 24 entries, per operation: DECL declared here, EARLIER read from T4's row, HASH / LENGTH names of a blob row's details, SLOT listed, PATH the map itself
ACCOUNTS = {"op:COMMS-SEND": {"DECL": 1, "HASH": 1, "PATH": 1}, "op:FILE-WRITE": {"DECL": 1, "HASH": 1, "LENGTH": 1, "PATH": 1}, "op:SEAL-SECRET": {"DECL": 1, "HASH": 1, "PATH": 1},
            "op:VERIFY-SECRET": {"DECL": 1, "EARLIER": 1, "SLOT": 2, "PATH": 1}, "op:PRESENT-CREDENTIAL": {"DECL": 1, "EARLIER": 1, "SLOT": 2, "PATH": 1},
            "op:FILE-TRUNCATE": {"DECL": 1, "HASH": 1, "LENGTH": 1, "PATH": 1}}
NEW_INPUTS = {"op:COMMS-SEND": "message", "op:FILE-WRITE": "content", "op:SEAL-SECRET": "value", "op:VERIFY-SECRET": "candidate", "op:PRESENT-CREDENTIAL": "candidate", "op:FILE-TRUNCATE": "content"}
CARRIER_ORDER = ["op:COMMS-SEND", "op:FILE-WRITE", "op:SEAL-SECRET", "op:VERIFY-SECRET", "op:PRESENT-CREDENTIAL", "op:FILE-TRUNCATE"]
CLOSED_PATHS = {"content_params": 3, "secret_params": 1, "secret_verify": 2}

SCRATCH = []
_N = itertools.count(1)


def scratch_dir():
    d = tempfile.mkdtemp(prefix="awigos-t6-test-")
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
    spec = importlib.util.spec_from_file_location("t6_table_gen_under_test_%d" % next(_N), TOOL)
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
    res = T.papers.build(Q4, PATHS, Q3, OVERRIDES, 359, 737)
    t2 = T.make_plan(doc, T.first_half(res, app_rows, app_counts))
    t2_table = T.render_table(t2, T.first_half_head(t2, PACK_SHA))
    link_first = 1 + sum(1 for e in t2 if e["status"] == "LINED")
    links = T.link_plan(doc, app_rows, link_first)
    links_table = T.render_links_table(links, ["x"])
    plan4 = T.inputs_plan(doc, app_rows, link_first + 2 * sum(1 for e in links if e["status"] == "LINED"))
    t4_table = T.render_inputs_table(plan4, ["x"])
    plan5 = T.checks_plan(doc, app_rows, plan4["last_id"] + 1)
    t5_table = T.render_checks_table(plan5, ["x"])
    plan = T.blobs_plan(doc, app_rows, plan5["last_id"] + 1)
    table = T.render_blobs_table(plan, ["x"])
    early = t2_table + "\n" + links_table + "\n" + t4_table + "\n" + t5_table
    alone_path, both_path, early_path = os.path.join(d, "ALONE.txt"), os.path.join(d, "BOTH.txt"), os.path.join(d, "EARLIER.txt")
    write(alone_path, table)
    write(both_path, early + "\n" + table)
    write(early_path, early)
    STATE.update(dir=d, copy=copy_path, doc=doc, app_rows=app_rows, plan=plan, plan5=plan5, table=table, early=early)
    STATE["earlier"] = T.run_scratch(copy_path, early_path, PATHS, os.path.join(d, "earlier"))
    STATE["earlier_dir"] = os.path.join(d, "earlier")
    STATE["r1"] = T.run_scratch(copy_path, alone_path, PATHS, os.path.join(d, "run1"))
    STATE["r2"] = T.run_scratch(copy_path, alone_path, PATHS, os.path.join(d, "run2"))
    STATE["out1"], STATE["out2"] = os.path.join(d, "run1"), os.path.join(d, "run2")
    STATE["c1"] = T.run_scratch(copy_path, both_path, PATHS, os.path.join(d, "comb1"))
    STATE["c2"] = T.run_scratch(copy_path, both_path, PATHS, os.path.join(d, "comb2"))
    STATE["cout1"], STATE["cout2"] = os.path.join(d, "comb1"), os.path.join(d, "comb2")


def rows_of(doc):
    return T.all_rows(doc)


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


def run_text(text, with_early):
    """The scratch run over the copy of the pack: this part's table text alone, or after the earlier parts' table. -> the output pack document."""
    d = scratch_dir()
    p = os.path.join(d, "table.txt")
    write(p, (STATE["early"] + "\n" + text) if with_early else text)
    return T.run_scratch(STATE["copy"], p, PATHS, os.path.join(d, "out"))[2]


def checks(text, with_early=True):
    """The three checks a plant aims at: (i) every entry, (ii) the labels and the type, (i) the table's own check."""
    out = run_text(text, with_early)
    _c, _po, items = T.blob_findings(STATE["doc"], out, with_early)
    _l, names = T.blob_names_findings(STATE["doc"], out)
    return items, names, T.check_blobs_table_text(text, STATE["plan"], STATE["app_rows"])


def lines_of(plan, **kw):
    return [l for l in plan["lines"] if all(l.get(k) == v for k, v in kw.items())]


def without(lids):
    raw = STATE["table"].split("\n")
    skip = set()
    for lid in lids:
        i = next(k for k, l in enumerate(raw) if l.startswith(lid + " IF "))
        skip.update((i - 1, i))
    return "\n".join(l for k, l in enumerate(raw) if k not in skip)


def analysis(name):
    return next(a for a in STATE["plan"]["analyses"].values() if a["object"] == name)


def block(doc, name):
    """The operation row and the rows that follow it up to the next row that is not one of the parts' rows beside it."""
    g = T._groups(rows_of(doc))
    return g[name]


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
        self.assertEqual(T.RULING_B, ":8307")
        self.assertEqual((T.VERDICT_PREFIX, T.VERDICTS), ("verdict:", ("MATCH", "NO-MATCH")))
        self.assertEqual((T.BLOB_LANDING, T.LAND_CONTENT), ("content", "content"))
        self.assertEqual(T.BLOB_KEYS, ("content_params", "secret_params", "secret_verify"))
        self.assertEqual((T.EXPECT_BLOB_OPS, T.EXPECT_OPS), (6, 99))
        self.assertEqual(T.SLOT_PARTS, ("result_field", "hash_field"))
        self.assertEqual((T.DECLARE_ACT, T.FOUND_ACT, T.LANDS_KEY), ("declare-input", "found-name", "lands_in"))

    def test_the_hash_type_is_the_third_of_three_value_types(self):
        self.assertEqual((T.TYPE_REF, T.TYPE_HASH, T.TYPE_NUM), ("reference", "hash", "whole-number"))
        self.assertEqual(T.VALUE_TYPES, ("reference", "hash", "whole-number"))


class TestV1TheCensus(unittest.TestCase):
    def carriers(self):
        return [r for r in ops_of(STATE["doc"]) if any(k in r["payload"]["definition"] for k in ("content_params", "secret_params", "secret_verify"))]

    def test_exactly_six_operations_carry_the_maps_with_the_entries_typed_by_hand(self):
        got = dict((r["object"], dict((k, r["payload"]["definition"][k]) for k in ("content_params", "secret_params", "secret_verify") if k in r["payload"]["definition"])) for r in self.carriers())
        self.assertEqual(got, MAPS)
        self.assertEqual([r["object"] for r in self.carriers()], CARRIER_ORDER)

    def test_the_counts_by_appendix_field(self):
        c = T.blob_pack_counts(STATE["plan"]["rows"], STATE["plan"]["op_idx"])
        self.assertEqual(dict((T.BLOB_AIDS[k][0], v) for k, v in c.items()), dict((a, n) for a, (_f, n) in APPENDIX_COUNTS.items()))

    def test_the_appendix_rows_part_four_cites_agree_with_the_pack(self):
        for aid, (field, n) in APPENDIX_COUNTS.items():
            a = STATE["app_rows"][aid]
            self.assertEqual((a[2], a[3], int(a[5].split("/")[0])), ("CREATE-OP", field, n), aid)
        self.assertEqual(dict((a, f) for k, (a, f) in T.BLOB_AIDS.items()), dict((a, f) for a, (f, _n) in APPENDIX_COUNTS.items()))

    def test_no_key_of_the_three_maps_is_named_nowhere(self):
        known = {"hash", "length"}
        for r in self.carriers():
            d = r["payload"]["definition"]
            for k in ("content_params", "secret_params"):
                for spec in (d.get(k) or {}).values():
                    if isinstance(spec, dict):
                        self.assertTrue(set(spec) <= known, spec)
            if "secret_verify" in d:
                self.assertEqual(set(d["secret_verify"]), {"name_param", "candidate_param", "result_field", "hash_field"})

    def _bad_appendix(self, aid, old, new):
        text = read(APPENDIX).decode("utf-8")
        row = [ln for ln in text.split("\n") if ln.startswith("| %s |" % aid)][0]
        d = scratch_dir()
        p = os.path.join(d, "appendix-bad.md")
        write(p, text.replace(row, row.replace(old, new, 1)))
        rows, _c = T.read_appendix(p)
        return rows

    def test_a_changed_appendix_field_refuses(self):
        rows = self._bad_appendix("A153", "| definition.secret_verify.name_param |", "| definition.secret_verify.name |")
        with self.assertRaises(T.Refusal) as cm:
            T.blobs_plan(STATE["doc"], rows, FIRST_ID)
        self.assertIn("A153", str(cm.exception))

    def test_a_changed_appendix_pack_count_refuses(self):
        rows = self._bad_appendix("A152", "| 2/99 |", "| 3/99 |")
        with self.assertRaises(T.Refusal) as cm:
            T.blobs_plan(STATE["doc"], rows, FIRST_ID)
        self.assertIn("A152", str(cm.exception))

    def test_a_pack_that_holds_a_verdict_prefixed_name_refuses(self):
        for row in ({"actor": "x", "action": "CREATE-INFO", "object": "verdict:x", "rule_cited": "R", "payload": {}},
                    {"actor": "x", "action": "CREATE-INFO", "object": "o", "target": "verdict:MATCH", "rule_cited": "R", "payload": {}}):
            doc = copy.deepcopy(STATE["doc"])
            doc["steps"][0]["records"].append(row)
            with self.assertRaises(T.Refusal):
                T.blobs_plan(doc, STATE["app_rows"], FIRST_ID)

    def test_a_pack_that_is_not_the_one_the_plan_was_cut_for_refuses(self):
        doc = copy.deepcopy(STATE["doc"])
        del op_row(doc, "op:SEAL-SECRET")["payload"]["definition"]["secret_params"]
        with self.assertRaises(T.Refusal) as cm:
            T.blobs_plan(doc, STATE["app_rows"], FIRST_ID)
        self.assertIn("A148", str(cm.exception))


class TestV2TheReadingOfTheEntries(unittest.TestCase):
    def test_the_account_of_each_entry_per_operation(self):
        for name in CARRIER_ORDER:
            got = {}
            for e in analysis(name)["entries"]:
                got[e["acct"][0]] = got.get(e["acct"][0], 0) + 1
            self.assertEqual(got, ACCOUNTS[name], name)

    def test_24_entries_in_all_and_the_totals(self):
        tot = {}
        for name in CARRIER_ORDER:
            for e in analysis(name)["entries"]:
                tot[e["acct"][0]] = tot.get(e["acct"][0], 0) + 1
        self.assertEqual(tot, {"DECL": 6, "EARLIER": 2, "HASH": 4, "LENGTH": 2, "SLOT": 4, "PATH": 6})
        self.assertEqual(sum(tot.values()), 24)

    def test_the_inputs_declared_here_and_the_name_inputs_read(self):
        for name in CARRIER_ORDER:
            a = analysis(name)
            self.assertEqual(a["new_inputs"], [NEW_INPUTS[name]], name)
            self.assertEqual(a["earlier"], ["name"] if name in ("op:VERIFY-SECRET", "op:PRESENT-CREDENTIAL") else [], name)
            self.assertEqual(a["drop_keys"], list(MAPS[name]), name)
            self.assertEqual(a["keep_keys"], set(), name)

    def test_the_name_input_is_read_with_the_landing_t4_gives_it(self):
        e = [x for x in analysis("op:VERIFY-SECRET")["entries"] if x["acct"][0] == "EARLIER"]
        self.assertEqual(len(e), 1)
        self.assertEqual(e[0]["acct"], ("EARLIER", "name", "content"))
        self.assertEqual(e[0]["aids"], ["A153"])

    def test_the_slots_are_listed_and_the_grant_is_listed(self):
        self.assertEqual(STATE["plan"]["slots"], [("op:VERIFY-SECRET", "result_field", "result"), ("op:VERIFY-SECRET", "hash_field", "secret_hash"),
                                                  ("op:PRESENT-CREDENTIAL", "result_field", "result"), ("op:PRESENT-CREDENTIAL", "hash_field", "secret_hash")])
        self.assertEqual(STATE["plan"]["grant"], [("kind", {"tpl": "grant"}, [("grant:founding-openness", "grant")]), ("polarity", {"tpl": "+"}, [("grant:founding-openness", "+")])])

    def test_the_hash_and_length_names_are_the_blob_rows_and_get_no_input(self):
        for name in ("op:FILE-WRITE", "op:FILE-TRUNCATE"):
            self.assertEqual(sorted((e["acct"][0], e["acct"][1]) for e in analysis(name)["entries"] if e["acct"][0] in ("HASH", "LENGTH")), [("HASH", "content_hash"), ("LENGTH", "length")])
        self.assertEqual([e["acct"] for e in analysis("op:COMMS-SEND")["entries"] if e["acct"][0] == "HASH"], [("HASH", "message_hash")])
        self.assertEqual([e["acct"] for e in analysis("op:SEAL-SECRET")["entries"] if e["acct"][0] == "HASH"], [("HASH", "secret_hash")])

    def _row(self, name, mutate):
        row = copy.deepcopy(op_row(STATE["doc"], name))
        mutate(row["payload"]["definition"])
        return T.analyse_blob(row)

    def test_an_optional_blob_input_keeps_its_path_and_gets_no_declaration(self):
        a = self._row("op:FILE-TRUNCATE", lambda d: d["params"].__setitem__("content", "optional"))
        self.assertEqual(a["new_inputs"], [])
        self.assertEqual(a["keep_keys"], {"content_params"})
        self.assertEqual(a["drop_keys"], [])
        self.assertTrue(any(e["acct"][0] == "KEEP" and "optional" in e["acct"][1] for e in a["entries"]))

    def test_an_input_the_operation_does_not_declare_keeps_the_path(self):
        a = self._row("op:SEAL-SECRET", lambda d: d["params"].pop("value"))
        self.assertEqual((a["new_inputs"], a["keep_keys"]), ([], {"secret_params"}))
        a = self._row("op:VERIFY-SECRET", lambda d: d["secret_verify"].__setitem__("name_param", "nosuch"))
        self.assertEqual(a["keep_keys"], {"secret_verify"})

    def test_a_part_the_design_names_nowhere_keeps_the_path(self):
        a = self._row("op:VERIFY-SECRET", lambda d: d["secret_verify"].__setitem__("zzz_unnamed", "x"))
        self.assertEqual((a["keep_keys"], a["drop_keys"]), ({"secret_verify"}, []))
        a = self._row("op:FILE-WRITE", lambda d: d["content_params"]["content"].__setitem__("zzz", "x"))
        self.assertEqual(a["keep_keys"], {"content_params"})
        a = self._row("op:FILE-WRITE", lambda d: d["content_params"].__setitem__("content", 5))
        self.assertEqual(a["keep_keys"], {"content_params"})

    def test_a_slot_that_is_not_a_plain_word_keeps_the_path(self):
        a = self._row("op:VERIFY-SECRET", lambda d: d["secret_verify"].__setitem__("result_field", "@x"))
        self.assertEqual(a["keep_keys"], {"secret_verify"})

    def test_a_name_input_routed_elsewhere_is_read_with_the_landing_t4_gives_it(self):
        a = self._row("op:VERIFY-SECRET", lambda d: d.__setitem__("object_param", "name"))
        self.assertEqual([e["acct"] for e in a["entries"] if e["acct"][0] == "EARLIER"], [("EARLIER", "name", "object")])


class TestV3TheTable(unittest.TestCase):
    def checks_of(self, text):
        return T.check_blobs_table_text(text, STATE["plan"], STATE["app_rows"])

    def test_11_lines_r1102_to_r1112_in_order_and_the_kinds(self):
        p = STATE["plan"]
        self.assertEqual((len(p["lines"]), p["first_id"], p["last_id"]), (LINES, FIRST_ID, LAST_ID))
        self.assertEqual([l["lid"] for l in p["lines"]], ["R%03d" % i for i in range(FIRST_ID, LAST_ID + 1)])
        kinds = {}
        for l in p["lines"]:
            kinds[l["kind"]] = kinds.get(l["kind"], 0) + 1
        self.assertEqual(kinds, KIND_LINES)
        self.assertEqual([l["kind"] for l in p["lines"]], ["BIRTH"] * 2 + ["DECLARE"] * 6 + ["DROP"] * 3)
        self.assertEqual(STATE["plan5"]["last_id"], 1101)

    def test_the_birth_lines_by_hand(self):
        by = dict((l["lid"], l["text"]) for l in STATE["plan"]["lines"])
        self.assertEqual(by["R1102"], 'R1102 IF action is CREATE-OP AND object is "op:VERIFY-SECRET" THEN INSERT BEFORE row WITH '
                         '{"actor":"@actor","action":"found-name","object":"verdict:MATCH","rule_cited":"@rule_cited"}')
        self.assertEqual(by["R1103"], 'R1103 IF action is CREATE-OP AND object is "op:VERIFY-SECRET" THEN INSERT BEFORE row WITH '
                         '{"actor":"@actor","action":"found-name","object":"verdict:NO-MATCH","rule_cited":"@rule_cited"}')

    def test_the_declaration_lines_by_hand(self):
        want = [("R1104", "op:COMMS-SEND", "message"), ("R1105", "op:FILE-WRITE", "content"), ("R1106", "op:SEAL-SECRET", "value"), ("R1107", "op:VERIFY-SECRET", "candidate"),
                ("R1108", "op:PRESENT-CREDENTIAL", "candidate"), ("R1109", "op:FILE-TRUNCATE", "content")]
        by = dict((l["lid"], l["text"]) for l in STATE["plan"]["lines"])
        for lid, op, inp in want:
            self.assertEqual(by[lid], '%s IF action is CREATE-OP AND object is "%s" THEN INSERT AFTER row WITH {"actor":"@actor","action":"declare-input","object":"@object","target":"param:%s",'
                             '"rule_cited":"@rule_cited","payload":{"lands_in":"content"}}' % (lid, op, inp))

    def test_the_drop_lines_by_hand(self):
        by = dict((l["lid"], l["text"]) for l in STATE["plan"]["lines"])
        for lid, key in (("R1110", "content_params"), ("R1111", "secret_params"), ("R1112", "secret_verify")):
            self.assertEqual(by[lid], "%s IF action is CREATE-OP AND payload.definition has %s THEN DROP payload.definition.%s" % (lid, key, key))
        self.assertEqual([(l["key"], l["carry"], l["kept_on"]) for l in STATE["plan"]["drops"]], [("content_params", 3, []), ("secret_params", 1, []), ("secret_verify", 2, [])])

    def test_no_line_writes_a_hash_a_length_a_slot_or_a_template_row(self):
        for l in STATE["plan"]["lines"]:
            if l["kind"] == "DROP":
                continue
            row = json.loads(l["text"].split(" WITH ", 1)[1])
            self.assertIn(row["action"], ("found-name", "declare-input"))
            for bad in ("hash", "length", "result", "template", "tpl"):
                self.assertNotIn(bad, row.get("target", "") + row.get("object", ""), l["lid"])

    def test_every_line_has_its_reasoning_comment_directly_before_it(self):
        raw = STATE["table"].split("\n")
        n = 0
        for i, l in enumerate(raw):
            if re.match(r"R\d+ IF ", l):
                n += 1
                m = re.match(r"# (R\d+) \| ids (.+?) \| (.+?) \| place: .*? \| treatment: ([A-Z-]+) \| ruling: (\S+) \| ", raw[i - 1])
                self.assertTrue(m, l[:40])
                self.assertEqual((m.group(1), m.group(5)), (l.split(" ")[0], ":8307"))
                for a in (m.group(2).split() if m.group(2) != "-" else []):
                    self.assertIn(a, STATE["app_rows"])
        self.assertEqual(n, LINES)

    def test_the_declaration_comment_names_the_appendix_id_the_operation_and_the_input(self):
        raw = STATE["table"].split("\n")
        i = next(k for k, l in enumerate(raw) if l.startswith("R1105 IF "))
        self.assertIn("ids A113 | op:FILE-WRITE content |", raw[i - 1])
        self.assertIn("treatment: DECLARE-BLOB-INPUT", raw[i - 1])
        i = next(k for k, l in enumerate(raw) if l.startswith("R1112 IF "))
        self.assertIn("ids A150 A151 A152 A153 A154 |", raw[i - 1])

    def test_the_table_s_own_check_is_green(self):
        self.assertEqual(self.checks_of(STATE["table"]), [])

    def test_generation_conservation_each_line_holds_on_exactly_its_rows(self):
        self.assertEqual(T.blobs_generation_conservation(STATE["plan"]), [])

    def test_a_missing_line_reds_the_table_check(self):
        got = self.checks_of(without(["R1105"]))
        self.assertTrue(any("R1105 appears 0 times" in p for p in got), got[:2])

    def test_a_missing_comment_reds_the_table_check(self):
        raw = STATE["table"].split("\n")
        i = next(k for k, l in enumerate(raw) if l.startswith("R1105 IF "))
        got = self.checks_of("\n".join(raw[:i - 1] + raw[i:]))
        self.assertTrue(any("R1105 has no reasoning comment" in p for p in got), got[:2])

    def test_a_line_twice_a_foreign_line_and_a_changed_line_red_the_table_check(self):
        raw = STATE["table"].split("\n")
        i = next(k for k, l in enumerate(raw) if l.startswith("R1105 IF "))
        self.assertTrue(any("appears 2 times" in p for p in self.checks_of(STATE["table"] + raw[i] + "\n")))
        foreign = 'R9999 IF action is CREATE-OP AND object is "op:BIND-DEVICE" THEN INSERT AFTER row WITH {"actor":"@actor","action":"declare-input","object":"@object","target":"param:x","rule_cited":"X"}'
        self.assertTrue(any("R9999" in p for p in self.checks_of(STATE["table"] + "# R9999 | ids - | x | place: x | treatment: DECLARE-BLOB-INPUT | ruling: :8307 | x\n" + foreign + "\n")))
        changed = STATE["table"].replace('"target":"param:message"', '"target":"param:messagx"', 1)
        self.assertNotEqual(changed, STATE["table"])
        self.assertTrue(any("differs from the plan's text" in p for p in self.checks_of(changed)))

    def test_a_comment_that_stands_on_another_ruling_reds_the_table_check(self):
        changed = STATE["table"].replace("ruling: :8307 | the blob-homed or sealed input message", "ruling: :8100 | the blob-homed or sealed input message", 1)
        self.assertNotEqual(changed, STATE["table"])
        self.assertTrue(any("stands on the ruling :8100" in p for p in self.checks_of(changed)))


class TestV4TheLabelsAndTheTypes(unittest.TestCase):
    def test_the_four_input_names_are_listed_untyped_and_not_born(self):
        self.assertEqual([(n["name"], len(n["uses"])) for n in STATE["plan"]["names"]], [("param:message", 1), ("param:content", 2), ("param:value", 1), ("param:candidate", 2)])
        born = set(r["object"] for r in rows_of(STATE["c1"][2]) if r["action"] == "found-name")
        for n in ("param:message", "param:content", "param:value", "param:candidate"):
            self.assertNotIn(n, born)

    def test_the_labels_are_born_once_each_with_no_type_before_the_verify_operation(self):
        rows = rows_of(STATE["c1"][2])
        idx = [k for k, r in enumerate(rows) if r["action"] == "found-name" and r["object"].startswith("verdict:")]
        self.assertEqual([rows[k]["object"] for k in idx], ["verdict:MATCH", "verdict:NO-MATCH"])
        self.assertTrue(all("payload" not in rows[k] for k in idx))
        v = next(k for k, r in enumerate(rows) if r["action"] == "CREATE-OP" and r["object"] == "op:VERIFY-SECRET")
        self.assertEqual(idx, [v - 2, v - 1])

    def test_the_labels_are_apart_from_the_derivation_level_of_the_same_word(self):
        self.assertTrue(any('"MATCH"' in json.dumps(r) and r["action"] == "CREATE-INFO" for r in rows_of(STATE["doc"])))
        self.assertFalse(any(r.get("object") in ("MATCH", "NO-MATCH") for r in rows_of(STATE["c1"][2])))

    def _faulted(self, mutate):
        """The combined output with one fault made in the step that holds the rows the fault touches. -> the labels check's problems."""
        o = copy.deepcopy(STATE["c1"][2])
        mutate([r for st in o["steps"] for r in st["records"]], o)
        return T.blob_names_findings(STATE["doc"], o)[1]

    def test_the_labels_check_is_green_on_the_output_and_reds_for_each_fault(self):
        self.assertEqual(T.blob_names_findings(STATE["doc"], STATE["c1"][2])[1], [])
        lab = lambda rs, name: next(r for r in rs if r.get("object") == name)

        def twice(rs, o):
            st = next(st for st in o["steps"] if any(r.get("object") == "verdict:MATCH" for r in st["records"]))
            st["records"].append(copy.deepcopy(lab(rs, "verdict:MATCH")))

        def typed(rs, o):
            lab(rs, "verdict:MATCH")["payload"] = {"type": "reference"}

        def missing(rs, o):
            st = next(st for st in o["steps"] if any(r.get("object") == "verdict:NO-MATCH" for r in st["records"]))
            st["records"] = [r for r in st["records"] if r.get("object") != "verdict:NO-MATCH"]

        def bogus(rs, o):
            next(r for r in rs if r.get("action") == "found-name" and r["object"].startswith("param:") and (r.get("payload") or {}).get("type")).__setitem__("payload", {"type": "bogus"})

        for fn, word in ((twice, "born 2 times"), (typed, "with a type"), (missing, "plan owes"), (bogus, "value types")):
            got = self._faulted(fn)
            self.assertTrue(any(word in p for p in got), (word, got[:2]))

    def test_a_param_birth_of_the_hash_type_is_a_lawful_birth(self):
        o = copy.deepcopy(STATE["c1"][2])
        for step in o["steps"]:
            for r in step["records"]:
                if r.get("action") == "found-name" and r["object"] == "param:length":
                    r["payload"]["type"] = "hash"
        self.assertEqual(T.blob_names_findings(STATE["doc"], o)[1], [])

    def test_part_two_s_and_part_three_s_checks_accept_the_hash_type_too(self):
        o = copy.deepcopy(STATE["c1"][2])
        for r in rows_of(o):
            if r.get("action") == "found-name" and r["object"] in ("param:length", "check-key:threshold"):
                r["payload"]["type"] = "hash"
        self.assertFalse(any("born without one of the three value types" in p for p in T.founded_names_findings(STATE["doc"], o)[2]))
        self.assertFalse(any("born without one of the three value types" in p for p in T.check_names_findings(STATE["doc"], o)[3]))
        for r in rows_of(o):
            if r.get("action") == "found-name" and r["object"] == "param:length":
                r["payload"]["type"] = "bogus"
        self.assertTrue(any("param:length is born without one of the three value types" in p for p in T.founded_names_findings(STATE["doc"], o)[2]))


class TestV5TheScratchRunThisPartAlone(unittest.TestCase):
    def test_counts(self):
        s = STATE["r1"][1][0]
        self.assertEqual((s["rows_in"], s["rows_out"], s["rows_inserted"], s["rows_cut"], s["rows_folded"], s["steps_left_empty"]), (ROWS_IN, ALONE_OUT, INSERTED, 0, 0, 0))
        self.assertEqual((s["dead_lines"], s["inert_lines"]), ([], []))

    def test_every_check_green(self):
        eq = (all(read(os.path.join(STATE["out1"], f)) == read(os.path.join(STATE["out2"], f)) for f in ("pack-out.json", "trail.jsonl")), "equal")
        checks_, counts, per_op, labels = T.verify_blobs_run(STATE["doc"], STATE["doc"], STATE["r1"][2], STATE["r1"][1], STATE["plan"], eq, (True, "x"), 0, False)
        self.assertEqual([(n, d) for n, ok, d in checks_ if not ok], [])
        self.assertEqual(len(checks_), 13)
        self.assertEqual(labels, ["verdict:MATCH", "verdict:NO-MATCH"])
        self.assertEqual(len(per_op), 6)

    def test_the_six_declaration_rows_by_hand(self):
        rows = rows_of(STATE["r1"][2])
        got = [r for r in rows if r["action"] == "declare-input"]
        self.assertEqual([(r["object"], r["target"], r["payload"]) for r in got],
                         [(op, "param:" + NEW_INPUTS[op], {"lands_in": "content"}) for op in CARRIER_ORDER])
        for r in got:
            self.assertEqual(r["rule_cited"], op_row(STATE["doc"], r["object"])["rule_cited"])
            self.assertEqual((r["actor"], set(r)), (op_row(STATE["doc"], r["object"])["actor"], {"actor", "action", "object", "target", "rule_cited", "payload"}))

    def test_each_declaration_row_follows_its_operation_row_directly(self):
        rows = rows_of(STATE["r1"][2])
        for k, r in enumerate(rows):
            if r["action"] == "CREATE-OP" and r["object"] in NEW_INPUTS:
                self.assertEqual((rows[k + 1]["action"], rows[k + 1]["object"], rows[k + 1]["target"]), ("declare-input", r["object"], "param:" + NEW_INPUTS[r["object"]]))

    def test_the_three_paths_are_gone_and_no_other_path_moved(self):
        for name in CARRIER_ORDER:
            d = op_row(STATE["r1"][2], name)["payload"]["definition"]
            for k in ("content_params", "secret_params", "secret_verify"):
                self.assertNotIn(k, d, name)
            old = op_row(STATE["doc"], name)["payload"]["definition"]
            self.assertEqual(dict((k, v) for k, v in old.items() if k not in ("content_params", "secret_params", "secret_verify")), d, name)
        pin, pout = T.translate.payload_paths(rows_of(STATE["doc"])), T.translate.payload_paths(rows_of(STATE["r1"][2]))
        self.assertEqual(sorted(p for p in pout - pin), [("declare-input", "payload.lands_in")])
        self.assertTrue(all(p[0] == "CREATE-OP" and re.match(r"payload\.definition\.(content_params|secret_params|secret_verify)", p[1]) for p in pin - pout))
        self.assertEqual(len(pin - pout), 12)

    def test_params_stays_on_the_six_operations(self):
        for name in CARRIER_ORDER:
            self.assertEqual(op_row(STATE["r1"][2], name)["payload"]["definition"]["params"], op_row(STATE["doc"], name)["payload"]["definition"]["params"])

    def test_the_oracle_and_the_inverse(self):
        self.assertEqual(T.blobs_oracle(STATE["doc"], STATE["plan"]), STATE["r1"][2])
        self.assertEqual(T.restore_before_blobs(STATE["r1"][2], STATE["doc"], STATE["plan"]), STATE["doc"])

    def test_two_runs_are_byte_equal(self):
        for f in ("pack-out.json", "trail.jsonl"):
            self.assertEqual(read(os.path.join(STATE["out1"], f)), read(os.path.join(STATE["out2"], f)))

    def test_no_row_for_a_slot_a_hash_a_length_or_a_template(self):
        new = [r for r in rows_of(STATE["r1"][2]) if r not in rows_of(STATE["doc"]) and r["action"] != "CREATE-OP"]
        self.assertEqual(len(new), INSERTED)
        self.assertEqual(sorted(r["action"] for r in new), ["declare-input"] * 6 + ["found-name"] * 2)
        self.assertEqual(sorted(r.get("target", r["object"]) for r in new if r["action"] == "declare-input"), ["param:candidate", "param:candidate", "param:content", "param:content", "param:message", "param:value"])

    def test_the_pack_copy_is_byte_equal_after(self):
        self.assertEqual(sha(STATE["copy"]), PACK_SHA)


class TestV6ThePlants(unittest.TestCase):
    def test_the_control_is_green_alone_and_combined(self):
        for with_early in (False, True):
            got = checks(STATE["table"], with_early)
            self.assertEqual([g for g in got if g], [], with_early)

    def test_plant_1_a_declaration_dropped_from_the_table_reds_the_every_entry_check(self):
        for lid, op, inp in (("R1105", "op:FILE-WRITE", "content"), ("R1104", "op:COMMS-SEND", "message"), ("R1107", "op:VERIFY-SECRET", "candidate"), ("R1109", "op:FILE-TRUNCATE", "content")):
            got = checks(without([lid]))
            self.assertTrue(any(p.startswith(op + ": the declaration rows are not exactly the inputs owed") and "an input with no row: param:" + inp in p for p in got[0]), (lid, got[0][:2]))
            self.assertTrue(any("has 0 declaration rows, it needs exactly one" in p for p in got[0]), (lid, got[0][:3]))
            self.assertEqual(got[1], [])

    def test_plant_1_alone_too(self):
        got = checks(without(["R1106"]), False)
        self.assertTrue(any("op:SEAL-SECRET" in p and "param:value" in p for p in got[0]), got[0][:2])

    def test_plant_2a_a_hash_row_written_reds_the_every_entry_check(self):
        for tgt in ("param:content_hash", "param:message_hash", "param:secret_hash"):
            row = ('# R1113 | ids A114 | op:FILE-WRITE | place: x | treatment: DECLARE-BLOB-INPUT | ruling: :8307 | planted\n'
                   'R1113 IF action is CREATE-OP AND object is "op:FILE-WRITE" THEN INSERT AFTER row WITH {"actor":"@actor","action":"declare-input","object":"@object","target":"%s",'
                   '"rule_cited":"@rule_cited","payload":{"lands_in":"content"}}' % tgt)
            got = checks(STATE["table"].rstrip("\n") + "\n" + row + "\n")
            self.assertTrue(any("a row nothing owes: " + tgt in p for p in got[0]), (tgt, got[0][:2]))

    def test_plant_2b_a_length_row_written_reds_the_every_entry_check(self):
        for tgt in ("param:blob-length", "param:blob-hash", "param:sealed-hash", "field:length", "param:length"):
            row = ('# R1113 | ids A115 | op:FILE-WRITE | place: x | treatment: DECLARE-BLOB-INPUT | ruling: :8307 | planted\n'
                   'R1113 IF action is CREATE-OP AND object is "op:FILE-WRITE" THEN INSERT AFTER row WITH {"actor":"@actor","action":"parameter","object":"@object","target":"%s",'
                   '"rule_cited":"@rule_cited","payload":{"value":"1"}}' % tgt)
            got = checks(STATE["table"].rstrip("\n") + "\n" + row + "\n")
            self.assertTrue(any("a row for the hash, the length or a listed slot (%s)" % tgt in p for p in got[0]), (tgt, got[0][:2]))

    def test_plant_2c_a_slot_row_written_reds_the_every_entry_check(self):
        for tgt in ("param:result", "param:secret_hash", "field:result"):
            row = ('# R1113 | ids A154 | op:VERIFY-SECRET | place: x | treatment: DECLARE-BLOB-INPUT | ruling: :8307 | planted\n'
                   'R1113 IF action is CREATE-OP AND object is "op:VERIFY-SECRET" THEN INSERT AFTER row WITH {"actor":"@actor","action":"parameter","object":"@object","target":"%s",'
                   '"rule_cited":"@rule_cited","payload":{"value":"verdict:MATCH"}}' % tgt)
            got = checks(STATE["table"].rstrip("\n") + "\n" + row + "\n")
            self.assertTrue(any("a row for the hash, the length or a listed slot (%s)" % tgt in p for p in got[0]), (tgt, got[0][:2]))

    def test_plant_3_a_label_used_before_it_is_born_reds_the_labels_check(self):
        births = [l["lid"] for l in STATE["plan"]["lines"] if l["kind"] == "BIRTH"]
        use = ('# R2000 | ids - | op:VERIFY-SECRET | place: x | treatment: FOUND-VERDICT-LABEL | ruling: :8307 | planted\n'
               'R2000 IF action is CREATE-OP AND object is "op:VERIFY-SECRET" THEN INSERT BEFORE row WITH {"actor":"@actor","action":"parameter","object":"@object","target":"verdict:MATCH",'
               '"rule_cited":"@rule_cited","payload":{"value":"yes"}}')
        text = STATE["table"].rstrip("\n")
        for old, new_id in zip(births, ("R2001", "R2002")):
            text = text.replace(old + " IF ", new_id + " IF ").replace("# " + old + " |", "# " + new_id + " |")
        got = checks(text + "\n" + use + "\n")
        self.assertTrue(any("verdict:MATCH is born at row" in p and "after its first use" in p for p in got[1]), got[1][:2])
        self.assertEqual(got[0], [])

    def test_plant_3b_a_label_used_and_never_born_reds_the_labels_check(self):
        use = ('# R2000 | ids - | op:VERIFY-SECRET | place: x | treatment: FOUND-VERDICT-LABEL | ruling: :8307 | planted\n'
               'R2000 IF action is CREATE-OP AND object is "op:VERIFY-SECRET" THEN INSERT AFTER row WITH {"actor":"@actor","action":"parameter","object":"@object","target":"verdict:NO-MATCH",'
               '"rule_cited":"@rule_cited","payload":{"value":"yes"}}')
        got = checks(without(["R1103"]).rstrip("\n") + "\n" + use + "\n")
        self.assertTrue(any("verdict:NO-MATCH is used" in p and "no birth row" in p for p in got[1]), got[1][:3])

    def test_plant_4_a_comment_removed_reds_the_table_check(self):
        raw = STATE["table"].split("\n")
        i = next(k for k, l in enumerate(raw) if l.startswith("R1102 IF "))
        got = checks("\n".join(raw[:i - 1] + raw[i:]))
        self.assertTrue(any("R1102 has no reasoning comment" in p for p in got[2]), got[2][:2])

    def test_plant_5_a_drop_line_removed_reds_the_every_entry_check_path_still_there(self):
        got = checks(without(["R1111"]))
        self.assertTrue(any("op:SEAL-SECRET: secret_params has an account for every entry and is still in the payload" in p for p in got[0]), got[0][:2])

    def test_plant_6_a_declaration_whose_landing_is_changed_reds_the_every_entry_check(self):
        text = STATE["table"].replace('"target":"param:message","rule_cited":"@rule_cited","payload":{"lands_in":"content"}', '"target":"param:message","rule_cited":"@rule_cited","payload":{"lands_in":"object"}', 1)
        self.assertNotEqual(text, STATE["table"])
        got = checks(text)
        self.assertTrue(any("op:COMMS-SEND: the blob-homed input message lands in 'object', it lands in content" in p for p in got[0]), got[0][:2])

    def test_plant_7_a_declaration_written_twice_reds_the_every_entry_check(self):
        raw = STATE["table"].split("\n")
        i = next(k for k, l in enumerate(raw) if l.startswith("R1105 IF "))
        text = STATE["table"].rstrip("\n") + "\n" + raw[i - 1].replace("R1105", "R1113") + "\n" + raw[i].replace("R1105", "R1113") + "\n"
        got = checks(text)
        self.assertTrue(any("op:FILE-WRITE" in p and "doubled: param:content" in p for p in got[0]), got[0][:2])

    def test_plant_8_a_declaration_for_a_name_input_written_here_reds_the_every_entry_check(self):
        row = ('# R1113 | ids A153 | op:VERIFY-SECRET | place: x | treatment: DECLARE-BLOB-INPUT | ruling: :8307 | planted\n'
               'R1113 IF action is CREATE-OP AND object is "op:VERIFY-SECRET" THEN INSERT AFTER row WITH {"actor":"@actor","action":"declare-input","object":"@object","target":"param:name",'
               '"rule_cited":"@rule_cited","payload":{"lands_in":"content"}}')
        got = checks(STATE["table"].rstrip("\n") + "\n" + row + "\n")
        self.assertTrue(any("op:VERIFY-SECRET" in p and "doubled: param:name" in p for p in got[0]), got[0][:2])
        got = checks(STATE["table"].rstrip("\n") + "\n" + row + "\n", False)
        self.assertTrue(any("this part wrote a declaration for the name input name" in p or "a row nothing owes: param:name" in p for p in got[0]), got[0][:2])

    def test_plant_9_a_label_born_twice_reds_the_labels_check(self):
        raw = STATE["table"].split("\n")
        i = next(k for k, l in enumerate(raw) if l.startswith("R1102 IF "))
        text = STATE["table"].rstrip("\n") + "\n" + raw[i - 1].replace("R1102", "R1113") + "\n" + raw[i].replace("R1102", "R1113") + "\n"
        got = checks(text)
        self.assertTrue(any("verdict:MATCH is born 2 times" in p for p in got[1]), got[1][:2])

    def test_plant_10_the_grant_row_moved_reds_the_listed_check(self):
        prev = STATE["earlier"][2]
        out = copy.deepcopy(STATE["c1"][2])
        for r in rows_of(out):
            if r["action"] == "GRANT":
                r["payload"]["kind"] = "grant-x"
        self.assertTrue(any("a GRANT row of the pack moved" in p for p in T.listed_findings(STATE["doc"], prev, out)))
        self.assertEqual(T.listed_findings(STATE["doc"], prev, STATE["c1"][2]), [])
        out = copy.deepcopy(STATE["c1"][2])
        op_row(out, "op:GRANT")["payload"]["definition"].pop("payload_derive")
        self.assertTrue(any("op:GRANT's operation row moved" in p for p in T.listed_findings(STATE["doc"], prev, out)))

    def test_plant_11_a_map_path_put_back_where_every_entry_has_its_account_reds(self):
        out = copy.deepcopy(STATE["c1"][2])
        op_row(out, "op:SEAL-SECRET")["payload"]["definition"]["secret_params"] = {"value": "secret_hash"}
        got = T.blob_findings(STATE["doc"], out, True)[2]
        self.assertTrue(any("still in the payload" in p for p in got), got[:2])

    def test_plant_12_a_path_dropped_while_an_entry_has_no_account_reds(self):
        out = copy.deepcopy(STATE["c1"][2])
        rows = [r for s in out["steps"] for r in s["records"]]
        for s in out["steps"]:
            s["records"] = [r for r in s["records"] if not (r.get("action") == "declare-input" and r.get("object") == "op:PRESENT-CREDENTIAL" and r.get("target") == "param:candidate")]
        got = T.blob_findings(STATE["doc"], out, True)[2]
        self.assertTrue(any("op:PRESENT-CREDENTIAL: secret_verify was dropped and an entry under it has no account" in p for p in got), got[:3])

    def test_plant_13_the_inputs_oracle_rejects_a_stray_row(self):
        out = copy.deepcopy(STATE["r1"][2])
        out["steps"][0]["records"].append({"actor": "x", "action": "declare-input", "object": "op:COMMS-SEND", "target": "param:zzz", "rule_cited": "R"})
        self.assertNotEqual(T.blobs_oracle(STATE["doc"], STATE["plan"]), out)


class TestV7TheCombinedRun(unittest.TestCase):
    def test_the_ids_here_follow_part_three_s(self):
        self.assertEqual((STATE["plan5"]["last_id"], STATE["plan"]["first_id"], STATE["plan"]["last_id"]), (1101, FIRST_ID, LAST_ID))

    def test_the_earlier_output_is_part_three_s_recorded_combined_pack(self):
        self.assertEqual(sha(os.path.join(STATE["earlier_dir"], "pack-out.json")), T5_COMBINED_PACK_SHA)

    def test_counts_and_every_check_green(self):
        eq = (all(read(os.path.join(STATE["cout1"], f)) == read(os.path.join(STATE["cout2"], f)) for f in ("pack-out.json", "trail.jsonl")), "equal")
        checks_, counts, per_op, labels = T.verify_blobs_run(STATE["doc"], STATE["earlier"][2], STATE["c1"][2], STATE["c1"][1], STATE["plan"], eq, (True, "x"), EARLIER_ROWS, True)
        self.assertEqual([(n, d) for n, ok, d in checks_ if not ok], [])
        self.assertEqual(len(checks_), 13)
        self.assertEqual(STATE["c1"][1][0]["rows_out"], COMBINED_OUT)
        self.assertEqual((counts["declaration (this part)"], counts["declaration (an earlier part's, read)"]), (6, 2))
        self.assertEqual((counts.get("hash name (the blob row's detail, no row)"), counts.get("length name (the blob row's detail, no row)"), counts.get("listed slot (no row)")), (4, 2, 4))

    def test_the_counts_by_appendix_id_are_the_entries_cited(self):
        _c, _po, _p = T.blob_findings(STATE["doc"], STATE["c1"][2], True)
        self.assertEqual(dict((k[len("entry "):], v) for k, v in _c.items() if k.startswith("entry ")),
                         {"A112": 3, "A113": 4, "A114": 2, "A115": 2, "A148": 1, "A149": 2, "A150": 2, "A151": 2, "A152": 2, "A153": 2, "A154": 2})

    def test_the_earlier_parts_rows_are_untouched_and_this_part_follows_them(self):
        earlier = copy.deepcopy(rows_of(STATE["earlier"][2]))
        for r in earlier:
            if r["action"] == "CREATE-OP":
                for k in ("content_params", "secret_params", "secret_verify"):
                    r["payload"]["definition"].pop(k, None)
        mine = lambda r: r["action"] == "found-name" and r["object"].startswith("verdict:")
        out_rows = [r for r in rows_of(STATE["c1"][2]) if not mine(r)]
        new_decl = set((n, "param:" + i) for n, i in NEW_INPUTS.items())
        out_rows = [r for r in out_rows if not (r["action"] == "declare-input" and (r["object"], r["target"]) in new_decl)]
        self.assertEqual(out_rows, earlier)
        g = T._groups(rows_of(STATE["c1"][2]))
        for name, inp in NEW_INPUTS.items():
            self.assertEqual(g[name]["after"][-1]["target"], "param:" + inp, name)
            self.assertEqual(g[name]["after"][-1]["action"], "declare-input")

    def test_the_verify_operation_s_block_is_the_name_the_tier_and_then_the_candidate(self):
        g = T._groups(rows_of(STATE["c1"][2]))
        self.assertEqual([(r["action"], r["target"]) for r in g["op:VERIFY-SECRET"]["after"]],
                         [("declare-input", "param:name"), ("CREATE-RELATIONSHIP", "class:owner"), ("declare-input", "param:candidate")])
        self.assertEqual([(r["action"], r["target"]) for r in g["op:PRESENT-CREDENTIAL"]["after"]],
                         [("declare-input", "param:handout_seq"), ("declare-input", "param:name"), ("CREATE-RELATIONSHIP", "class:owner"), ("declare-input", "param:candidate")])

    def test_the_name_input_has_exactly_one_declaration_and_it_is_t4_s(self):
        g = T._groups(rows_of(STATE["c1"][2]))
        for name in ("op:VERIFY-SECRET", "op:PRESENT-CREDENTIAL"):
            m = [r for r in g[name]["after"] if r["action"] == "declare-input" and r["target"] == "param:name"]
            self.assertEqual(len(m), 1)
            self.assertEqual(m[0]["payload"], {"lands_in": "content"})
        self.assertFalse(any(l["op"] in ("op:VERIFY-SECRET", "op:PRESENT-CREDENTIAL") and '"param:name"' in l["text"] for l in STATE["plan"]["lines"]))

    def test_the_checker_reads_the_name_landing_from_t4_s_word_not_from_content(self):
        # the OLD definition says the name is routed to the object: the word T4's closed set gives it is `object`; the output as T4 wrote it says `content`, so the check reds; with the output's
        # declaration changed to `object` it is green. The checker follows T4's function, whatever the word.
        doc = copy.deepcopy(STATE["doc"])
        op_row(doc, "op:VERIFY-SECRET")["payload"]["definition"]["object_param"] = "name"
        self.assertEqual(T.old_landing(op_row(doc, "op:VERIFY-SECRET")["payload"]["definition"], "name", None), "object")
        got = T.blob_findings(doc, STATE["c1"][2], True)[2]
        self.assertTrue(any("op:VERIFY-SECRET: the name input name lands in 'content', T4's closed set gives it 'object'" in p for p in got), got[:2])
        out = copy.deepcopy(STATE["c1"][2])
        for r in rows_of(out):
            if r["action"] == "declare-input" and r["object"] == "op:VERIFY-SECRET" and r["target"] == "param:name":
                r["payload"]["lands_in"] = "object"
        self.assertEqual(T.blob_findings(doc, out, True)[2], [])

    def test_a_name_declaration_missing_or_doubled_or_moved_reds_the_combined_check(self):
        out = copy.deepcopy(STATE["c1"][2])
        for s in out["steps"]:
            s["records"] = [r for r in s["records"] if not (r.get("action") == "declare-input" and r.get("object") == "op:VERIFY-SECRET" and r.get("target") == "param:name")]
        got = T.blob_findings(STATE["doc"], out, True)[2]
        self.assertTrue(any("op:VERIFY-SECRET: the name input name" in p and "0 declaration rows" in p for p in got), got[:3])
        out = copy.deepcopy(STATE["c1"][2])
        for r in rows_of(out):
            if r["action"] == "declare-input" and r["object"] == "op:PRESENT-CREDENTIAL" and r["target"] == "param:name":
                r["payload"]["lands_in"] = "target"
        got = T.blob_findings(STATE["doc"], out, True)[2]
        self.assertTrue(any("op:PRESENT-CREDENTIAL: the name input name lands in 'target'" in p for p in got), got[:2])

    def test_only_this_part_s_paths_moved_against_the_earlier_output(self):
        pin, pout = T.translate.payload_paths(rows_of(STATE["earlier"][2])), T.translate.payload_paths(rows_of(STATE["c1"][2]))
        self.assertEqual(pout - pin, set())
        self.assertEqual(len(pin - pout), 12)

    def test_two_combined_runs_are_byte_equal(self):
        for f in ("pack-out.json", "trail.jsonl"):
            self.assertEqual(read(os.path.join(STATE["cout1"], f)), read(os.path.join(STATE["cout2"], f)))

    def test_the_trail_names_each_line(self):
        recs = STATE["c1"][1][1:]
        per = {}
        for r in recs:
            per[r["line"]] = per.get(r["line"], 0) + 1
        self.assertEqual(dict((l["lid"], per.get(l["lid"])) for l in STATE["plan"]["lines"]),
                         {"R1102": 1, "R1103": 1, "R1104": 1, "R1105": 1, "R1106": 1, "R1107": 1, "R1108": 1, "R1109": 1, "R1110": 3, "R1111": 1, "R1112": 2})


class TestV8TheLaw(unittest.TestCase):
    def test_a_pack_under_src_is_refused_and_nothing_written(self):
        code, out = run_cli(*cli_args(os.path.join(REPO, "src", "awigos", "founding", "founding-pack.json"), None, "--blobs", "--check"))
        self.assertEqual(code, 2)
        self.assertIn("under src/", out)

    def test_an_output_folder_under_src_is_refused(self):
        code, out = run_cli(*cli_args(STATE["copy"], os.path.join(REPO, "src", "t6-x"), "--blobs"))
        self.assertEqual(code, 2)
        self.assertFalse(os.path.exists(os.path.join(REPO, "src", "t6-x")))

    def test_two_parts_together_are_refused(self):
        for pair in (("--blobs", "--checks"), ("--blobs", "--inputs"), ("--blobs", "--links"), ("--inputs", "--checks")):
            code, out = run_cli(*cli_args(STATE["copy"], None, *(pair + ("--check",))))
            self.assertEqual(code, 2, pair)
            self.assertIn("run one at a time", out)

    def test_check_writes_nothing_and_exits_0_with_nothing_kept(self):
        d = scratch_dir()
        out = os.path.join(d, "o")
        code, text = run_cli(*cli_args(STATE["copy"], out, "--blobs", "--check"))
        self.assertEqual(code, 0, text[-300:])
        self.assertFalse(os.path.exists(out))
        self.assertIn("MECE and reasoning check: green (11 lines)", text)

    def test_run_with_check_is_refused(self):
        code, text = run_cli(*cli_args(STATE["copy"], os.path.join(scratch_dir(), "o"), "--blobs", "--check", "--run"))
        self.assertEqual(code, 2)

    def test_the_command_writes_its_files_and_the_run_is_green(self):
        d = scratch_dir()
        out = os.path.join(d, "o")
        code, text = run_cli(*cli_args(STATE["copy"], out, "--blobs", "--run"))
        self.assertEqual(code, 0, text[-400:])
        self.assertEqual(sorted(f for f in os.listdir(out) if os.path.isfile(os.path.join(out, f))),
                         ["ALONE-TABLE.txt", "BLOB-LEDGER.txt", "BLOB-PLAN.txt", "COMBINED-TABLE.txt", "EARLIER-TABLE.txt", "RUN-REPORT.txt", "TABLE.txt"])
        tab = read(os.path.join(out, "TABLE.txt")).decode("utf-8")
        self.assertTrue(tab.startswith("# AWIG-REFOUND-T6 THE SECOND HALF OF THE RULE TABLE, PART FOUR"))
        self.assertEqual([l.split(" ")[0] for l in tab.split("\n") if re.match(r"R\d+ IF ", l)], ["R%03d" % i for i in range(FIRST_ID, LAST_ID + 1)])
        self.assertEqual(text.count("RED "), 0)
        self.assertEqual(text.count("PASS "), 26)
        self.assertEqual(sha(STATE["copy"]), PACK_SHA)

    def test_a_kept_path_exits_3_and_lists_the_entry(self):
        doc = copy.deepcopy(STATE["doc"])
        op_row(doc, "op:VERIFY-SECRET")["payload"]["definition"]["secret_verify"]["zzz_unnamed"] = "x"
        plan = T.blobs_plan(doc, STATE["app_rows"], FIRST_ID)
        self.assertEqual([(l["key"], l["kept_on"]) for l in plan["drops"]], [("content_params", []), ("secret_params", []), ("secret_verify", ["op:VERIFY-SECRET"])])
        self.assertIn("AND NOT object in [\"op:VERIFY-SECRET\"]", plan["drops"][2]["text"])
        self.assertIn("zzz_unnamed", T.report_blobs(plan))
        self.assertEqual(T.check_blobs_table_text(T.render_blobs_table(plan, ["x"]), plan, STATE["app_rows"]), [])
        self.assertEqual(T.blobs_generation_conservation(plan), [])

    def test_a_crafted_pack_with_a_kept_path_runs_green_and_the_checker_agrees(self):
        # an OPTIONAL blob input (a value change only: every path shape stays in the inventory) keeps content_params on its operation, gets no declaration, and the checker agrees
        doc = copy.deepcopy(STATE["doc"])
        op_row(doc, "op:FILE-TRUNCATE")["payload"]["definition"]["params"]["content"] = "optional"
        d = scratch_dir()
        p = os.path.join(d, "crafted.json")
        write(p, T.translate.dump_pack(doc))
        plan = T.blobs_plan(doc, STATE["app_rows"], FIRST_ID)
        self.assertEqual([(l["key"], l["kept_on"]) for l in plan["drops"]], [("content_params", ["op:FILE-TRUNCATE"]), ("secret_params", []), ("secret_verify", [])])
        self.assertEqual(sum(1 for l in plan["lines"] if l["kind"] == "DECLARE"), 5)
        write(os.path.join(d, "t.txt"), T.render_blobs_table(plan, ["x"]))
        out = T.run_scratch(p, os.path.join(d, "t.txt"), PATHS, os.path.join(d, "out"))
        checks_, counts, per_op, labels = T.verify_blobs_run(doc, doc, out[2], out[1], plan, (True, "x"), (True, "x"), 0, False)
        self.assertEqual([(n, d_) for n, ok, d_ in checks_ if not ok], [])
        self.assertIn("content_params", op_row(out[2], "op:FILE-TRUNCATE")["payload"]["definition"])
        self.assertNotIn("content_params", op_row(out[2], "op:FILE-WRITE")["payload"]["definition"])
        self.assertEqual(counts["kept entry (no row, the path stays)"], 1)
        self.assertFalse(any(r["action"] == "declare-input" and r["object"] == "op:FILE-TRUNCATE" for r in rows_of(out[2])))
        # the same output against the pack as it is: the checker reds (the real pack owes the declaration)
        self.assertTrue(T.blob_findings(STATE["doc"], out[2], False)[2])

    def test_the_checker_reds_a_declaration_written_for_a_kept_entry_and_a_dropped_path_over_it(self):
        doc = copy.deepcopy(STATE["doc"])
        op_row(doc, "op:FILE-TRUNCATE")["payload"]["definition"]["params"]["content"] = "optional"
        got = T.blob_findings(doc, STATE["r1"][2], False)[2]
        self.assertTrue(any("op:FILE-TRUNCATE" in p and "param:content" in p for p in got), got[:3])
        self.assertTrue(any("op:FILE-TRUNCATE: content_params was dropped and an entry under it has no account" in p for p in got), got[:3])

    def test_the_real_pack_is_byte_equal_at_the_end(self):
        self.assertEqual(sha(PACK), PACK_SHA)


if __name__ == "__main__":
    unittest.main()
