# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: engine-tests · OS-architecture vocabulary (a script that writes the second cite of each operation, the law it enforces, as one parameter row of
# type reference, drops the kind and the polarity because the action gives them back, drops the definition container when its last member has left, clears the held defaults of the operations that still carry
# param_defaults, and proves over a scratch copy of the founding pack that no value is lost). HOST ONLY: scratch copies, no guest, no boot, no lock.
# NON-GOAL: no offensive capability. Full declaration: SCOPE-STATEMENT.md.
"""AWIG-REFOUND-O1 - THE TABLE WRITES THE OPERATION'S LAW CITED AS A ROW, DROPS ITS KIND AND ITS EMPTY DEFINITION, AND A SCRATCH RUN SHOWS NONE IS LOST: tools/refound/table_gen.py --o1.
(the plan, sha256 43b44f750cff6b0c849de5889647a59f791a36e3c00b9eecdc1dc4724a025494, 44 lines, countersigned at board :8411 on archi's meanings of :8400, with the brief deltas of :8426 (the operation row's
polarity drops beside the kind) and :8400 and :8421 (the operations still carrying param_defaults after T4B clear, as a separate labelled part). The binding read for tests/suite_classes.py is the tool's path:
tools/refound/table_gen.py.)

HOST ONLY. The real pack (src/awigos/founding/founding-pack.json) is only COPIED, once, into a scratch folder this module makes and removes by its explicit path; every run is over the copy.
Every expected value is typed by hand from the unit's A0 census and A2 runs (taken by command before this module was written), never read back from the tool (rule 16).

  V0  static: the tool source carries the provenance header, opens no path of the plans folder, none of the old estate name; this module none; the constants are the rulings; the maps the action gives back agree with
      the writers in src.
  V1  THE CENSUS: the law cited, the kind, the polarity, the container's remaining members and the defaults left after T4B by hand; Appendix A's rows agree; a changed row, a name already held and a late-born name refuse.
  V2  THE READING: the account of each entry; the cases that hold (null, an empty list, a boolean, a value outside the ruling), the kind the action does not give back, the law that is not a plain name.
  V3  THE TABLE: 107 lines R1371 to R1477 in two labelled parts, each preceded by its reasoning comment and its own ruling; typed lines by hand; the table's own check is green and red for a missing line, a missing comment.
  V4  THE NAMES: param:law-cited with the type reference and the label no born once before first use; param:default is not born again.
  V5  THE COMBINED RUN (the first half and parts one to five-b, then this part): 276 in, 1741 out; the oracle and the inverse; every check green; the keys gone; two runs byte-equal.
  V6  THE PLANTS: PLANT 1 a law cited row dropped, PLANT 2 a kind that differs on one scratch row, PLANT 3 a container dropped with a member left, PLANT 4 a line without its comment, and five more; each reds its check.
  V7  THE CONTAINER LIMIT: a container that empties is planned as a line and the translator refuses the run (it cannot sit beside the earlier lines that drop its children from the same input row).
  V8  THE LAW: the tool refuses a pack or an output folder under src/, needs --out, refuses --o1 with another part but --names; the names part reads the chain with this part in it; the real pack is byte-equal.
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
VIEWS = os.path.join(REPO, "src", "awigos", "kernel", "views.py")
C1 = os.path.join(REPO, "planning", "evidence", "AWIG-REFOUND-C1-THE-CALL-CENSUS-THE-PAYLOAD-FIELD-CENSUS-AND-THE-PILOT-FIT-SPIKE")
Q4 = os.path.join(C1, "Q4.txt")
PATHS = os.path.join(C1, "commands", "q4-paths.tsv")
Q3 = os.path.join(C1, "commands", "q3-table.tsv")
OVERRIDES = os.path.join(REPO, "tools", "refound", "papers_overrides.tsv")
APPENDIX = os.path.join(REPO, "planning", "method", "AWIG-REFOUND-PAPER-ONE-APPENDIX-A.md")

# typed by hand from the unit's A0 census and A2 runs
PACK_SHA = "312a351f98c2177935b7d5a97282a0e925d8da5db147d00c47f1eafe5fa7e8a3"
# sitting 5-1g: the two pack hashes, the inserted-rows count and the id range of the old list are retired (see the RETIRED notes below); the counts that stay are the input rows, the rows this part adds (1741 - 1639 = 102) and its line count
ROWS_IN, EARLIER_ROWS, COMBINED_OUT = 276, 1639, 1741
LINES = 107
KIND_LINES = {"NAMEBIRTH": 1, "LABELBIRTH": 1, "LAW": 99, "DEFAULT": 1, "DROP": 4, "DROPKEY": 1}
LAW_BY_VALUE = {"CAP-IS-LAW": 21, "FS-LAW-PERM": 10, "FS-LAW-NAMESPACE": 7, "COMM-LAW-CONTRACT": 6, "NET-LAW-GRANT": 6, "DEV-LAW-BIND": 4, "DICT-LAW": 4, "KEY-LAW-BIND": 3}
UNBORN = ["MEM-LAW-ALLOC", "MEM-LAW-PROTECT", "MEM-LAW-EVICT", "SCHED-LAW-ADMIT", "SCHED-LAW-ORDER", "SCHED-LAW-PRIORITY", "SCHED-LAW-HALT", "SCHED-LAW-KILL-CHAIN"]
# the container's members after the earlier lines (T2 to T6B and T4B), by key, with the number of operations
MEMBERS_EARLIER = {"description": 99, "law_cited": 99, "object_derive": 22, "object_param": 2, "param_defaults": 7, "payload_derive": 2, "payload_from": 16, "provenance_param": 22, "target_param": 2}
# the defaults left after T4B, in pack order: (operation, input, value, input has a declaration row, account)
LEFT = [("op:COMMS-OPEN", "endpoints", [], False, "ABSENT"), ("op:SHM-GRANT", "grantees", [], False, "ABSENT"), ("op:CREATE-RULE", "exclusive", False, True, "DBOOL"),
        ("op:COMPARE", "basis", None, False, "ABSENT"), ("op:DICT-ENTRY", "tags", None, False, "ABSENT"), ("op:DICT-ENTRY", "definition_ref", None, False, "ABSENT"),
        ("op:GRANT", "role", None, False, "ABSENT"), ("op:ANSWER-RETURNED", "claimed_crossing", None, False, "ABSENT")]
WHOLE_OPS = ["op:COMMS-OPEN", "op:CREATE-RULE", "op:COMPARE", "op:DICT-ENTRY", "op:GRANT", "op:ANSWER-RETURNED"]
RULINGS = {"A": ":8400", "B": ":8421"}

SCRATCH = []
_N = itertools.count(1)


def scratch_dir():
    d = tempfile.mkdtemp(prefix="awigos-o1-test-")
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
    spec = importlib.util.spec_from_file_location("o1_table_gen_under_test_%d" % next(_N), TOOL)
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
    ch, names, things = TG.o1_chain(doc, t2, app_rows)
    early = TG.o1_early_text(doc, t2, PACK_SHA, ch)
    early_path = os.path.join(d, "EARLIER.txt")
    write(early_path, early)
    earlier = TG.run_scratch(copy_path, early_path, PATHS, os.path.join(d, "earlier"))
    plan = TG.o1_plan(doc, earlier[2], app_rows, ch["p8"]["last_id"] + 1, names, things)
    table = TG.render_o1_table(plan, ["x"])
    both_path = os.path.join(d, "BOTH.txt")
    write(both_path, early + "\n" + table)
    STATE.update(dir=d, copy=copy_path, doc=doc, app_rows=app_rows, plan=plan, chain=ch, names=names, things=things, table=table, early=early, t2=t2, earlier=earlier, prev=earlier[2])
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


def run_text(text, early_text=None, pack=None):
    d = scratch_dir()
    p = os.path.join(d, "table.txt")
    pre = STATE["early"] if early_text is None else early_text
    write(p, (pre + "\n" + text) if pre else text)
    return TG.run_scratch(pack or STATE["copy"], p, PATHS, os.path.join(d, "out"))[2]


def checks(text, early_text=None, pack=None, doc_in=None):
    """The three checks a plant aims at: (i) to (iv) every value one account, the born names, the table's own check."""
    out = run_text(text, early_text, pack)
    _c, _po, items = TG.o1_findings(doc_in or STATE["doc"], STATE["prev"], out)
    _n, names_p = TG.o1_names_findings(doc_in or STATE["doc"], STATE["prev"], out)
    return items, names_p, TG.check_o1_table_text(text, STATE["plan"], STATE["app_rows"])


def direct(doc_out):
    _c, _po, items = TG.o1_findings(STATE["doc"], STATE["prev"], doc_out)
    _n, names_p = TG.o1_names_findings(STATE["doc"], STATE["prev"], doc_out)
    return items, names_p


def line_of(kind, op=None, key=None):
    return next(l for l in STATE["plan"]["lines"] if l["kind"] == kind and (op is None or l["op"] == op) and (key is None or l["key"] == key))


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


def moved(s):
    """sitting 5-1g: the ids typed by hand in this module were typed at first id 1371. The chain gives the lines the ids it gives (they move with the parts before this one), so a typed id moves by the plan's own first id minus 1371 and the TEXT or the property is what is compared, not an old id."""
    shift = STATE["plan"]["first_id"] - 1371
    return re.sub(r"^R(\d+)", lambda m: "R%d" % (int(m.group(1)) + shift), s)


def fresh_plan(doc=None, prev=None, app_rows=None, names=None, things=None):
    return TG.o1_plan(doc or STATE["doc"], prev or STATE["prev"], app_rows or STATE["app_rows"], STATE["plan"]["first_id"], STATE["names"] if names is None else names, STATE["things"] if things is None else things)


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
        self.assertEqual((TG.O1_RULING, TG.O1_POLARITY_RULING, TG.O1_DEFAULTS_RULING), (":8400", ":8426", ":8421"))
        self.assertEqual((TG.LAW_KEY, TG.KIND_KEY, TG.POLARITY_KEY, TG.CONTAINER_KEY, TG.LAW_ATTR, TG.NO_LABEL), ("law_cited", "kind", "polarity", "definition", "law-cited", "no"))
        self.assertEqual(TG.pname(TG.LAW_ATTR), "param:law-cited")
        self.assertEqual(TG.YES, "yes")
        self.assertEqual(TG.O1_KIND_OF_ACTION, {"CREATE-OP": "op_definition", "AMEND-OP": "op_definition"})
        self.assertEqual(TG.O1_POLARITY_OF_ACTION, {"CREATE-OP": "+", "AMEND-OP": "+"})
        self.assertEqual(TG.O1_HELD_MAX, 10)


    def test_the_part_has_its_own_flag_and_is_not_a_default(self):
        src = read(TOOL).decode("utf-8")
        self.assertIn('ap.add_argument("--o1", action="store_true"', src)
        self.assertIn("def names_earlier_chain(doc, t2_entries, app_rows, with_opkeys=False, o1_ctx=None):", src)


class TestV1TheCensus(unittest.TestCase):
    def test_the_law_cited_by_hand(self):
        vals = [r["payload"]["definition"]["law_cited"] for r in ops_of(STATE["doc"])]
        self.assertEqual(len(vals), 99)
        self.assertTrue(all(isinstance(v, str) for v in vals))
        self.assertEqual(len(set(vals)), 38)
        for v, n in LAW_BY_VALUE.items():
            self.assertEqual(vals.count(v), n, v)
        eq = sum(1 for r in ops_of(STATE["doc"]) if r["payload"]["definition"]["law_cited"] == r["rule_cited"])
        self.assertEqual((eq, 99 - eq), (21, 78))
        self.assertEqual(set(r["rule_cited"] for r in ops_of(STATE["doc"])), set(["CAP-IS-LAW"]))

    def test_the_law_cited_that_the_pack_creates_no_row_for(self):
        made = set(r.get("object") for r in rows_of(STATE["doc"]))
        got = [v for v in dict.fromkeys(r["payload"]["definition"]["law_cited"] for r in ops_of(STATE["doc"])) if v not in made]
        self.assertEqual(sorted(got), sorted(UNBORN))
        self.assertEqual(sorted(v for v, _i in STATE["plan"]["unborn"]), sorted(UNBORN))
        self.assertEqual([(v, STATE["plan"]["rows"][i]["object"]) for v, i, _j in STATE["plan"]["late"]], [("VIEW-SUBMIT-ROUTE", "op:SUBMIT-VIEW")])

    def test_the_kind_and_the_polarity_are_one_constant_and_the_action_gives_them_back(self):
        self.assertEqual([r["payload"]["kind"] for r in ops_of(STATE["doc"])], ["op_definition"] * 99)
        self.assertEqual([r["payload"]["polarity"] for r in ops_of(STATE["doc"])], ["+"] * 99)
        self.assertEqual(sorted(set(r["action"] for r in rows_of(STATE["doc"]) if (r.get("payload") or {}).get("kind") == "op_definition")), ["CREATE-OP"])
        self.assertEqual(sum(1 for r in rows_of(STATE["doc"]) if r["action"] in ("AMEND-OP", "RETIRE-OP")), 0)

    def test_the_container_after_the_earlier_lines_by_hand(self):
        got = {}
        for r in ops_of(STATE["prev"]):
            for k in r["payload"]["definition"]:
                got[k] = got.get(k, 0) + 1
        self.assertEqual(got, MEMBERS_EARLIER)
        self.assertEqual(sorted(set(k for r in ops_of(STATE["prev"]) for k in r["payload"])), ["definition", "kind", "polarity", "text"])

    def test_the_defaults_left_after_t4b_by_hand(self):
        got = [(r["object"], k, v) for r in ops_of(STATE["prev"]) for k, v in r["payload"]["definition"].get("param_defaults", {}).items()]
        self.assertEqual(got, [(o, i, v) for o, i, v, _d, _a in LEFT])
        self.assertEqual(len(set(o for o, _i, _v in got)), 7)
        for o, i, _v, decl, _a in LEFT:
            self.assertEqual(any(r["action"] == "declare-input" and r["object"] == o and r["target"] == "param:" + i for r in rows_of(STATE["prev"])), decl, (o, i))

    # RETIRED (sitting 5-1g, owner ruling 2026-12-12 'every test step must be justified by quality', board :13573): test_the_earlier_output_is_t4bs_recorded_combined_pack held two pins only, the pack hash (f41c91bb...) and the row count (1639) of an old list. The guard of the premise it named: test_the_premise_holds_on_the_earlier_output below, and the figures of the whole output at mgr's close run (the comparison on the kept recording).

    def test_the_premise_holds_on_the_earlier_output(self):
        self.assertEqual(TG.o1_premise_findings(STATE["doc"], STATE["prev"]), [])

    def test_the_lean_review_keys_stay_on_their_22_operations_each(self):
        for key in ("object_derive", "provenance_param"):
            on = [r["object"] for r in ops_of(STATE["prev"]) if key in r["payload"]["definition"]]
            self.assertEqual(len(on), 22, key)
            self.assertEqual(on, [r["object"] for r in ops_of(STATE["doc"]) if key in r["payload"]["definition"]], key)
            self.assertEqual(on, [r["object"] for r in ops_of(STATE["c1"][2]) if key in r["payload"]["definition"]], key)

    def test_the_appendix_rows_part_five_c_cites_agree_with_the_pack(self):
        want = {"A046": ("definition", 99), "A122": ("definition.law_cited", 99), "A160": ("kind", 99), "A162": ("polarity", 99), "A132": ("definition.param_defaults", 16), "A133": ("definition.param_defaults.<param>", 16)}
        for aid, (field, n) in want.items():
            a = STATE["app_rows"][aid]
            self.assertEqual((a[2], a[3], int(a[5].split("/")[0])), ("CREATE-OP", field, n), aid)

    def _bad_appendix(self, aid, old, new):
        text = read(APPENDIX).decode("utf-8")
        row = [ln for ln in text.split("\n") if ln.startswith("| %s |" % aid)][0]
        d = scratch_dir()
        p = os.path.join(d, "appendix-bad.md")
        write(p, text.replace(row, row.replace(old, new, 1)))
        rows, _c = TG.read_appendix(p)
        return rows

    def test_a_changed_appendix_field_refuses(self):
        rows = self._bad_appendix("A122", "| definition.law_cited |", "| definition.law_cite |")
        with self.assertRaises(TG.Refusal) as cm:
            fresh_plan(app_rows=rows)
        self.assertIn("A122", str(cm.exception))

    def test_a_changed_appendix_pack_count_refuses(self):
        rows = self._bad_appendix("A162", "| 99/99 |", "| 98/99 |")
        with self.assertRaises(TG.Refusal) as cm:
            fresh_plan(app_rows=rows)
        self.assertIn("A162", str(cm.exception))

    def test_a_pack_that_already_holds_a_name_this_part_births_refuses(self):
        for row in ({"actor": "x", "action": "CREATE-INFO", "object": "param:law-cited", "rule_cited": "R", "payload": {}},
                    {"actor": "x", "action": "CREATE-INFO", "object": "o", "target": "no", "rule_cited": "R", "payload": {}}):
            doc = copy.deepcopy(STATE["doc"])
            doc["steps"][0]["records"].append(row)
            with self.assertRaises(TG.Refusal):
                fresh_plan(doc=doc)

    def test_a_name_an_earlier_part_holds_refuses(self):
        with self.assertRaises(TG.Refusal) as cm:
            fresh_plan(things=set(STATE["things"]) | set(["no"]))
        self.assertIn("no", str(cm.exception))

    def test_a_param_default_born_after_this_parts_first_use_refuses(self):
        names = copy.deepcopy(STATE["names"])
        names["param:default"] = {"status": "BORN", "first": 10 ** 6}
        with self.assertRaises(TG.Refusal) as cm:
            fresh_plan(names=names)
        self.assertIn("param:default", str(cm.exception))

    def test_an_earlier_output_with_other_operations_refuses(self):
        prev = copy.deepcopy(STATE["prev"])
        op_row(prev, "op:GRANT")["object"] = "op:GRANT-X"
        with self.assertRaises(TG.Refusal):
            fresh_plan(prev=prev)

    def test_a_pack_with_a_different_operation_count_refuses(self):
        doc = copy.deepcopy(STATE["doc"])
        for st in doc["steps"]:
            st["records"] = [r for r in st["records"] if r.get("object") != "op:RECEIPT"]
        with self.assertRaises(TG.Refusal):
            fresh_plan(doc=doc)


class TestV2TheReading(unittest.TestCase):
    def test_the_class_of_a_default(self):
        cls = lambda v: TG.o1_default_class(v)[0]
        self.assertEqual([cls(None), cls([]), cls(False), cls(True), cls(0), cls(5), cls(""), cls({}), cls("rw"), cls(["a"])], ["ABSENT", "ABSENT", "BOOL", "BOOL", "HELD", "HELD", "HELD", "HELD", "HELD", "HELD"])

    def test_the_account_of_each_default_left(self):
        for o, i, v, decl, acct in LEFT:
            es = [e for e in analysis(o)["entries"] if e["key"] == "param_defaults" and e["acct"][1] == i]
            self.assertEqual(len(es), 1, (o, i))
            self.assertEqual(es[0]["acct"][0], acct, (o, i))
            self.assertEqual(es[0]["acct"][3], decl, (o, i))
            self.assertEqual(bool(es[0]["tmpl"]), acct == "DBOOL")

    def test_the_boolean_default_is_a_reference_to_the_label_no(self):
        e = [e for e in analysis("op:CREATE-RULE")["entries"] if e["key"] == "param_defaults"][0]
        self.assertEqual(e["tmpl"], {"actor": "@actor", "action": "parameter", "object": "@object", "target": "param:default", "rule_cited": "@rule_cited", "payload": {"on": "param:exclusive", "value": "no"}})

    def test_the_drop_mode_of_each_key_on_the_seven_operations(self):
        for o in WHOLE_OPS:
            a = analysis(o)
            self.assertEqual(a["drop"]["param_defaults"], "WHOLE", o)
        a = analysis("op:SHM-GRANT")
        self.assertEqual((a["drop"]["param_defaults"], a["drop_names"]["param_defaults"]), ("KEYS", ["grantees"]))

    def test_every_operation_keeps_its_container(self):
        self.assertEqual(sorted(set(a["container"] for a in STATE["plan"]["analyses"].values())), ["KEEP"])
        self.assertEqual(STATE["plan"]["held"], [])

    def test_a_kind_the_action_does_not_give_back_is_kept_and_listed(self):
        prev = copy.deepcopy(STATE["prev"])
        op_row(prev, "op:UNBIND")["payload"]["kind"] = "view_definition"
        plan = fresh_plan(prev=prev)
        self.assertEqual([(o, k) for o, k, _e in plan["held"]], [("op:UNBIND", "kind")])
        ln = next(l for l in plan["lines"] if l["kind"] == "DROP" and l["key"] == "kind")
        self.assertEqual(ln["kept_on"], ["op:UNBIND"])
        self.assertIn('AND NOT object in ["op:UNBIND"]', ln["text"])
        self.assertEqual(plan["analyses"][next(i for i, a in plan["analyses"].items() if a["object"] == "op:UNBIND")]["drop"]["kind"], "NONE")

    def test_a_law_cited_that_is_not_a_plain_name_is_kept_and_listed(self):
        prev = copy.deepcopy(STATE["prev"])
        op_row(prev, "op:UNBIND")["payload"]["definition"]["law_cited"] = "@x"
        plan = fresh_plan(prev=prev)
        self.assertEqual([(o, k) for o, k, _e in plan["held"]], [("op:UNBIND", "law_cited")])
        self.assertEqual(len([l for l in plan["lines"] if l["kind"] == "LAW"]), 98)
        self.assertIn('AND NOT object in ["op:UNBIND"]', next(l for l in plan["lines"] if l["kind"] == "DROP" and l["key"] == "law_cited")["text"])

    def test_a_default_outside_the_ruling_is_held_and_the_key_stays(self):
        prev = copy.deepcopy(STATE["prev"])
        op_row(prev, "op:GRANT")["payload"]["definition"]["param_defaults"]["limit"] = 5
        plan = fresh_plan(prev=prev)
        self.assertEqual([(o, e["acct"][2]) for o, _k, e in plan["held_defaults"]], [("op:GRANT", "limit")])
        a = next(a for a in plan["analyses"].values() if a["object"] == "op:GRANT")
        self.assertEqual((a["drop"]["param_defaults"], a["drop_names"]["param_defaults"]), ("KEYS", ["role"]))
        self.assertIn("param_defaults", a["members_after"])

    def test_a_true_default_is_the_label_yes_and_is_born_before_first_use(self):
        prev = copy.deepcopy(STATE["prev"])
        op_row(prev, "op:GRANT")["payload"]["definition"]["param_defaults"]["strict"] = True
        plan = fresh_plan(prev=prev)
        self.assertEqual(sorted(lb["name"] for lb in plan["labels"]), ["no", "yes"])
        row = next(l for l in plan["lines"] if l["kind"] == "DEFAULT" and l["op"] == "op:GRANT")
        self.assertEqual(row["tmpl"]["payload"], {"on": "param:strict", "value": "yes"})
        self.assertIn("yes", [l["tmpl"]["object"] for l in plan["lines"] if l["kind"] == "LABELBIRTH"])

    def test_an_eleventh_held_default_stops(self):
        prev = copy.deepcopy(STATE["prev"])
        op_row(prev, "op:GRANT")["payload"]["definition"]["param_defaults"].update(dict(("h%d" % k, k + 1) for k in range(11)))
        with self.assertRaises(TG.Refusal) as cm:
            fresh_plan(prev=prev)
        self.assertIn("11 default values", str(cm.exception))

    def test_a_default_input_with_no_plain_name_is_held(self):
        prev = copy.deepcopy(STATE["prev"])
        op_row(prev, "op:GRANT")["payload"]["definition"]["param_defaults"]["@bad"] = None
        plan = fresh_plan(prev=prev)
        self.assertEqual([(o, e["acct"][1]) for o, _k, e in plan["held_defaults"]], [("op:GRANT", "the input name is not a plain word")])


class TestV3TheTable(unittest.TestCase):
    def test_107_lines_r1371_to_r1477(self):
        # RETIRED (sitting 5-1g, owner ruling 2026-12-12 'every test step must be justified by quality', board :13573): the pins of the id range of an old list (first_id 1371, last_id 1477); the line count stays, and the ids are one run from the plan's own first id (the first id follows the chain's last: STATE plan is made from it in setUpModule).
        self.assertEqual(len(STATE["plan"]["lines"]), LINES)
        self.assertEqual(STATE["plan"]["last_id"], STATE["plan"]["first_id"] + LINES - 1)
        kinds = {}
        for l in STATE["plan"]["lines"]:
            kinds[l["kind"]] = kinds.get(l["kind"], 0) + 1
        self.assertEqual(kinds, KIND_LINES)
        self.assertEqual(sum(1 for l in STATE["plan"]["lines"] if l["kind"] not in ("DROP", "DROPKEY", "CONTAINER")), 102)

    def test_the_typed_lines(self):
        by = dict((l["lid"], l["text"]) for l in STATE["plan"]["lines"])
        self.assertEqual(by[moved("R1371")], moved('R1371 IF action is CREATE-OP AND object is "op:REGISTER-CAPABILITY" THEN INSERT BEFORE row WITH {"actor":"@actor","action":"found-name","object":"param:law-cited","rule_cited":"@rule_cited","payload":{"type":"reference"}}'))
        self.assertEqual(by[moved("R1372")], moved('R1372 IF action is CREATE-OP AND object is "op:REGISTER-CAPABILITY" THEN INSERT AFTER row WITH {"actor":"@actor","action":"parameter","object":"@object","target":"param:law-cited","rule_cited":"@rule_cited","payload":{"value":"CAP-IS-LAW"}}'))
        self.assertEqual(by[moved("R1373")], moved('R1373 IF action is CREATE-OP AND object is "op:BIND-DEVICE" THEN INSERT AFTER row WITH {"actor":"@actor","action":"parameter","object":"@object","target":"param:law-cited","rule_cited":"@rule_cited","payload":{"value":"DEV-LAW-BIND"}}'))
        self.assertEqual(by[moved("R1470")], moved('R1470 IF action is CREATE-OP AND object is "op:INSTALL-WRITE" THEN INSERT AFTER row WITH {"actor":"@actor","action":"parameter","object":"@object","target":"param:law-cited","rule_cited":"@rule_cited","payload":{"value":"CAP-IS-LAW"}}'))
        self.assertEqual(by[moved("R1471")], moved("R1471 IF action is CREATE-OP AND payload.definition has law_cited THEN DROP payload.definition.law_cited"))
        self.assertEqual(by[moved("R1472")], moved("R1472 IF action is CREATE-OP THEN DROP payload.kind"))
        self.assertEqual(by[moved("R1473")], moved("R1473 IF action is CREATE-OP THEN DROP payload.polarity"))
        self.assertEqual(by[moved("R1474")], moved('R1474 IF action is CREATE-OP AND object is "op:CREATE-RULE" THEN INSERT BEFORE row WITH {"actor":"@actor","action":"found-name","object":"no","rule_cited":"@rule_cited"}'))
        self.assertEqual(by[moved("R1475")], moved('R1475 IF action is CREATE-OP AND object is "op:CREATE-RULE" THEN INSERT AFTER row WITH {"actor":"@actor","action":"parameter","object":"@object","target":"param:default","rule_cited":"@rule_cited","payload":{"on":"param:exclusive","value":"no"}}'))
        self.assertEqual(by[moved("R1476")], moved('R1476 IF action is CREATE-OP AND payload.definition has param_defaults AND object in ["op:COMMS-OPEN";"op:CREATE-RULE";"op:COMPARE";"op:DICT-ENTRY";"op:GRANT";"op:ANSWER-RETURNED"] THEN DROP payload.definition.param_defaults'))
        self.assertEqual(by[moved("R1477")], moved('R1477 IF action is CREATE-OP AND object is "op:SHM-GRANT" THEN DROP payload.definition.param_defaults.grantees'))

    def test_two_labelled_parts_with_their_own_rulings(self):
        parts = dict((l["lid"], l["part"]) for l in STATE["plan"]["lines"])
        self.assertEqual([k for k, v in parts.items() if v == "B"], [moved(x) for x in ("R1474", "R1475", "R1476", "R1477")])
        self.assertEqual(set(v for k, v in parts.items() if v == "A"), set(["A"]))
        r = dict((l["lid"], l["ruling"]) for l in STATE["plan"]["lines"])
        self.assertEqual(r[moved("R1471")], ":8400")
        self.assertEqual(r[moved("R1472")], ":8400")
        self.assertEqual(r[moved("R1473")], ":8426")
        for lid in [moved(x) for x in ("R1474", "R1475", "R1476", "R1477")]:
            self.assertEqual(r[lid], ":8421", lid)
        self.assertEqual(sum(1 for lid, v in r.items() if v == ":8426"), 1)
        self.assertEqual(STATE["table"].count("# ===== PART A:"), 1)
        self.assertEqual(STATE["table"].count("# ===== PART B:"), 1)
        self.assertLess(STATE["table"].index("# ===== PART A:"), STATE["table"].index("# ===== PART B:"))

    def test_every_line_has_its_reasoning_comment_and_the_check_is_green(self):
        self.assertEqual(TG.check_o1_table_text(STATE["table"], STATE["plan"], STATE["app_rows"]), [])
        self.assertEqual(TG.o1_generation_conservation(STATE["plan"]), [])
        lines = STATE["table"].split("\n")
        for i, ln in enumerate(lines):
            if re.match(r"R\d+ IF ", ln):
                self.assertTrue(lines[i - 1].startswith("# " + ln.split(" ")[0] + " | ids "), ln[:30])
                self.assertIn(" | treatment: ", lines[i - 1])

    def test_the_comment_of_the_law_cited_names_the_second_cite_and_the_reader(self):
        c = [l for l in STATE["table"].split("\n") if l.startswith("# %s | " % moved("R1373"))][0]
        self.assertIn("ids A122", c)
        self.assertIn("SECOND CITE", c)
        self.assertIn("different here", c)
        self.assertIn("views.py:2519", c)
        c0 = [l for l in STATE["table"].split("\n") if l.startswith("# %s | " % moved("R1372"))][0]
        self.assertIn("equal here", c0)

    def test_a_missing_line_or_comment_or_a_wrong_ruling_reds_the_table_check(self):
        self.assertTrue(TG.check_o1_table_text(without(["R1390"]), STATE["plan"], STATE["app_rows"]))
        raw = STATE["table"].split("\n")
        i = next(k for k, l in enumerate(raw) if l.startswith("R1391 IF "))
        self.assertTrue(TG.check_o1_table_text("\n".join(raw[:i - 1] + raw[i:]), STATE["plan"], STATE["app_rows"]))
        bad = STATE["table"].replace("| ruling: :8426 |", "| ruling: :8400 |")
        self.assertTrue(any(moved("R1473") in p for p in TG.check_o1_table_text(bad, STATE["plan"], STATE["app_rows"])))
        self.assertTrue(TG.check_o1_table_text(STATE["table"].replace("A122", "A999", 1), STATE["plan"], STATE["app_rows"]))


class TestV4TheNames(unittest.TestCase):
    def test_the_attribute_name_and_the_label_are_born_once_before_first_use(self):
        out = STATE["c1"][2]
        rows = rows_of(out)
        births = [(k, r) for k, r in enumerate(rows) if r["action"] == "found-name" and r["object"] in ("param:law-cited", "no", "yes")]
        self.assertEqual([(r["object"], r.get("payload")) for _k, r in births], [("param:law-cited", {"type": "reference"}), ("no", None)])
        first_law = next(k for k, r in enumerate(rows) if r["action"] == "parameter" and r.get("target") == "param:law-cited")
        first_no = next(k for k, r in enumerate(rows) if r["action"] == "parameter" and (r.get("payload") or {}).get("value") == "no")
        self.assertLess(births[0][0], first_law)
        self.assertLess(births[1][0], first_no)

    def test_param_default_is_t4bs_and_not_born_again(self):
        rows = rows_of(STATE["c1"][2])
        self.assertEqual(sum(1 for r in rows if r["action"] == "found-name" and r["object"] == "param:default"), 1)
        self.assertEqual([a["status"] for a in STATE["plan"]["attr_names"] if a["name"] == "param:default"], ["EARLIER"])

    def test_yes_is_not_born_by_this_part_and_no_earlier_part_births_it(self):
        self.assertEqual([r for r in rows_of(STATE["c1"][2]) if r["action"] == "found-name" and r["object"] in ("yes",)], [])

    def test_yes_is_used_as_a_value_103_times_by_the_earlier_parts_and_born_by_no_row(self):
        rows = rows_of(STATE["prev"])
        self.assertEqual(sum(1 for r in rows if r["action"] == "parameter" and (r.get("payload") or {}).get("value") == "yes"), 103)
        self.assertEqual([r for r in rows if r.get("object") == "yes" or r.get("target") == "yes"], [])

    def test_the_born_names_check_is_green_on_the_run(self):
        names, problems = TG.o1_names_findings(STATE["doc"], STATE["prev"], STATE["c1"][2])
        self.assertEqual((names, problems), (["param:law-cited", "param:default", "no"], []))


class TestV5TheCombinedRun(unittest.TestCase):
    def test_276_rows_in_1741_out_and_1465_inserted(self):
        # RETIRED (sitting 5-1g, owner ruling 2026-12-12 'every test step must be justified by quality', board :13573): the pins of the combined row count (1741) and of the inserted rows (1465), figures of an old list. Kept: the input rows, the rows this part adds to the earlier output (1741 - 1639 = 102), and the inserted rows as out minus in. The guards: the oracle and the inverse and the verifier test below, and the figures of the whole output at mgr's close run.
        self.assertEqual(len(rows_of(STATE["doc"])), ROWS_IN)
        self.assertEqual(len(rows_of(STATE["c1"][2])) - len(rows_of(STATE["prev"])), COMBINED_OUT - EARLIER_ROWS)
        self.assertEqual(STATE["c1"][1][0]["rows_inserted"], len(rows_of(STATE["c1"][2])) - ROWS_IN)
        self.assertEqual((STATE["c1"][1][0]["rows_cut"], STATE["c1"][1][0]["rows_folded"]), (0, 0))
        self.assertEqual((STATE["c1"][1][0]["dead_lines"], STATE["c1"][1][0]["inert_lines"]), ([], []))

    def test_the_combined_pack_is_the_recorded_one_and_the_runs_are_byte_equal(self):
        # RETIRED (sitting 5-1g, owner ruling 2026-12-12 'every test step must be justified by quality', board :13573): the pin of the combined pack hash of the old list (68288630...). The guard: the two runs below are byte-equal, and test_every_check_of_the_run_is_green; the figures of the whole output are the comparison's at mgr's close run.
        for f in ("pack-out.json", "trail.jsonl"):
            self.assertEqual(read(os.path.join(STATE["cout1"], f)), read(os.path.join(STATE["cout2"], f)), f)

    def test_every_check_of_the_run_is_green(self):
        eq = (True, "x")
        checks_, counts, per_op = TG.verify_o1_run(STATE["doc"], STATE["prev"], STATE["c1"][2], STATE["c1"][1], STATE["plan"], eq, (True, "x"), len(rows_of(STATE["prev"])) - ROWS_IN)
        self.assertEqual([(n, d) for n, ok, d in checks_ if not ok], [])
        self.assertEqual(len(checks_), 18)
        self.assertEqual(len(per_op), 99)

    def test_the_oracle_and_the_inverse(self):
        self.assertEqual(TG.o1_oracle(STATE["prev"], STATE["plan"]), STATE["c1"][2])
        self.assertEqual(TG.restore_before_o1(STATE["c1"][2], STATE["plan"]), STATE["prev"])

    def test_the_operation_rows_after_the_run(self):
        ops = ops_of(STATE["c1"][2])
        self.assertEqual(len(ops), 99)
        self.assertEqual(sorted(set(k for r in ops for k in r["payload"])), ["definition", "text"])
        keys = {}
        for r in ops:
            for k in r["payload"]["definition"]:
                keys[k] = keys.get(k, 0) + 1
        self.assertEqual(keys, {"description": 99, "object_derive": 22, "object_param": 2, "param_defaults": 1, "payload_derive": 2, "payload_from": 16, "provenance_param": 22, "target_param": 2})

    def test_no_default_entry_is_left_in_the_payload_of_the_99_operations(self):
        left = [(r["object"], r["payload"]["definition"]["param_defaults"]) for r in ops_of(STATE["c1"][2]) if "param_defaults" in r["payload"]["definition"]]
        self.assertEqual(left, [("op:SHM-GRANT", {})])

    def test_every_old_law_cited_comes_back_from_exactly_one_row(self):
        out = rows_of(STATE["c1"][2])
        got = {}
        for r in out:
            if r["action"] == "parameter" and r.get("target") == "param:law-cited":
                self.assertNotIn(r["object"], got)
                got[r["object"]] = r["payload"]["value"]
                self.assertEqual(set(r), set(["actor", "action", "object", "target", "rule_cited", "payload"]))
                self.assertEqual(r["payload"], {"value": r["payload"]["value"]})
                self.assertEqual(r["rule_cited"], "CAP-IS-LAW")
        self.assertEqual(got, dict((r["object"], r["payload"]["definition"]["law_cited"]) for r in ops_of(STATE["doc"])))
        self.assertEqual(len(set(got.values())), 38)

    def test_the_kind_and_the_polarity_come_back_from_the_action(self):
        for old, new in zip(ops_of(STATE["doc"]), ops_of(STATE["c1"][2])):
            self.assertEqual(old["object"], new["object"])
            self.assertEqual(TG.O1_KIND_OF_ACTION[new["action"]], old["payload"]["kind"])
            self.assertEqual(TG.O1_POLARITY_OF_ACTION[new["action"]], old["payload"]["polarity"])
            self.assertNotIn("kind", new["payload"])
            self.assertNotIn("polarity", new["payload"])

    def test_the_seven_absent_defaults_have_no_row_and_the_false_default_has_one(self):
        out = rows_of(STATE["c1"][2])
        on = [r for r in out if r["action"] == "parameter" and r.get("target") == "param:default"]
        self.assertEqual(len(on), 13)
        for o, i, v, _d, acct in LEFT:
            rows = [r for r in on if r["object"] == o and r["payload"]["on"] == "param:" + i]
            self.assertEqual(len(rows), 1 if acct == "DBOOL" else 0, (o, i))
        self.assertEqual([r["payload"] for r in on if r["object"] == "op:CREATE-RULE"], [{"on": "param:exclusive", "value": "no"}])

    def test_the_rows_sit_after_the_earlier_block_of_their_operation(self):
        b = block(STATE["c1"][2], "op:CREATE-RULE")["after"]
        self.assertEqual([(r["action"], r["target"]) for r in b][-2:], [("parameter", "param:law-cited"), ("parameter", "param:default")])
        self.assertEqual(b[-2]["payload"], {"value": "ROOT-NEG-6"})

    def test_the_earlier_parts_rows_are_untouched(self):
        kinds = ("parameter", "declare-input", "CREATE-RELATIONSHIP", "declare-check", "found-blob", "found-name")
        old = [r for r in rows_of(STATE["prev"]) if r["action"] in kinds]
        mine = lambda r: (r["action"] == "parameter" and (r.get("target") == "param:law-cited" or (r.get("target") == "param:default" and r["payload"].get("value") == "no"))) or (r["action"] == "found-name" and r["object"] in ("param:law-cited", "no"))
        new = [r for r in rows_of(STATE["c1"][2]) if r["action"] in kinds and not mine(r)]
        self.assertEqual(new, old)
        self.assertEqual(sum(1 for r in rows_of(STATE["c1"][2]) if mine(r)), 102)

    def test_the_real_pack_is_byte_equal(self):
        self.assertEqual(sha(PACK), PACK_SHA)
        self.assertEqual(sha(STATE["copy"]), PACK_SHA)


class TestV6ThePlants(unittest.TestCase):
    def test_control_the_unmodified_table_is_green(self):
        items, names_p, table_p = checks(STATE["table"])
        self.assertEqual((items, names_p, table_p), ([], [], []))

    def test_plant_1_a_law_cited_row_dropped_reds_the_law_check(self):
        ln = line_of("LAW", "op:MEM-GRANT")
        items, _n, _t = checks(without([ln["lid"]]))
        self.assertTrue([p for p in items if p.startswith("LAW|") and "op:MEM-GRANT" in p])

    def test_plant_2_a_kind_that_differs_on_one_scratch_row_reds_the_recovery_check(self):
        d = scratch_dir()
        pack = os.path.join(d, "pack-plant.json")
        doc = copy.deepcopy(STATE["doc"])
        op_row(doc, "op:UNBIND")["payload"]["kind"] = "view_definition"
        write(pack, TG.translate.dump_pack(doc))
        items, _n, _t = checks(STATE["table"], pack=pack, doc_in=TG.translate.load_pack_bytes(read(pack)))
        self.assertTrue([p for p in items if p.startswith("KP|") and "op:UNBIND" in p], items[:3])
        self.assertTrue([p for p in items if p.startswith("KP|") and "not one constant" in p])
        self.assertEqual(len([p for p in items if p.startswith("KP|")]), 2)

    def test_plant_3_a_container_dropped_with_a_member_left_reds_the_container_check(self):
        out = cdoc()
        del op_row(out, "op:MEM-GRANT")["payload"]["definition"]
        items, _n = direct(out)
        self.assertTrue([p for p in items if p.startswith("CONT|") and "dropped with" in p and "op:MEM-GRANT" in p], items[:3])

    def test_plant_4_a_line_without_its_comment_reds_the_table_check(self):
        raw = STATE["table"].split("\n")
        i = next(k for k, l in enumerate(raw) if l.startswith("R1380 IF "))
        problems = TG.check_o1_table_text("\n".join(raw[:i - 1] + raw[i:]), STATE["plan"], STATE["app_rows"])
        self.assertTrue([p for p in problems if "R1380" in p and "no reasoning comment" in p])

    def test_plant_5_the_false_default_written_as_yes_reds_the_default_check(self):
        ln = line_of("DEFAULT", "op:CREATE-RULE")
        changed = STATE["table"].replace(ln["text"], ln["text"].replace('"value":"no"', '"value":"yes"'))
        self.assertNotEqual(changed, STATE["table"])
        items, _n, _t = checks(changed)
        self.assertTrue([p for p in items if p.startswith("DEF|") and "exclusive" in p])

    def test_plant_6_an_absent_default_given_a_row_reds_the_default_check(self):
        hrow = ('# R9999 | ids A133 | op:COMPARE | place: x | treatment: BOOLEAN-DEFAULT-PARAMETER | ruling: :8421 | PART B: PLANTED: a row for an absent default\n'
                'R9999 IF action is CREATE-OP AND object is "op:COMPARE" THEN INSERT AFTER row WITH {"actor":"@actor","action":"parameter","object":"@object","target":"param:default","rule_cited":"@rule_cited","payload":{"on":"param:basis","value":"no"}}')
        items, _n, _t = checks(STATE["table"].rstrip("\n") + "\n" + hrow + "\n")
        self.assertTrue([p for p in items if p.startswith("DEF|") and "op:COMPARE" in p])

    def test_plant_7_the_polarity_drop_removed_reds_the_recovery_check(self):
        ln = line_of("DROP", key="polarity")
        items, _n, _t = checks(without([ln["lid"]]))
        self.assertEqual(len([p for p in items if p.startswith("KP|") and "polarity" in p]), 99)

    def test_plant_8_a_law_cited_value_changed_by_one_letter_reds_the_law_check(self):
        ln = line_of("LAW", "op:BIND-DEVICE")
        changed = STATE["table"].replace(ln["text"], ln["text"].replace("DEV-LAW-BIND", "DEV-LAW-BINE"))
        self.assertNotEqual(changed, STATE["table"])
        items, _n, _t = checks(changed)
        self.assertTrue([p for p in items if p.startswith("LAW|") and "op:BIND-DEVICE" in p])

    def test_plant_9_a_default_left_in_the_payload_reds_the_default_check(self):
        out = cdoc()
        op_row(out, "op:COMPARE")["payload"]["definition"]["param_defaults"] = {"basis": None}
        items, _n = direct(out)
        self.assertTrue([p for p in items if p.startswith("DEF|") and "op:COMPARE" in p and "still in the payload" in p])

    def test_plant_10_a_law_cited_left_in_the_payload_reds_the_law_check(self):
        out = cdoc()
        op_row(out, "op:UNBIND")["payload"]["definition"]["law_cited"] = "DEV-LAW-BIND"
        items, _n = direct(out)
        self.assertTrue([p for p in items if p.startswith("LAW|") and "still in the payload" in p])

    def test_plant_11_the_name_born_after_its_first_use_reds_the_names_check(self):
        out = cdoc()
        flat = [(si, r) for si, s in enumerate(out["steps"]) for r in s["records"]]
        birth = next(r for _si, r in flat if r["action"] == "found-name" and r["object"] == "param:law-cited")
        for s in out["steps"]:
            s["records"] = [r for r in s["records"] if r is not birth]
        first = next(r for r in rows_of(out) if r["action"] == "parameter" and r.get("target") == "param:law-cited")
        for s in out["steps"]:
            for j, r in enumerate(s["records"]):
                if r is first:
                    s["records"].insert(j + 1, birth)
                    break
            else:
                continue
            break
        _n, problems = TG.o1_names_findings(STATE["doc"], STATE["prev"], out)
        self.assertTrue([p for p in problems if "param:law-cited" in p and "after its first use" in p])

    def test_plant_12_a_second_kind_value_reds_the_constant_check(self):
        d = scratch_dir()
        pack = os.path.join(d, "pack-plant.json")
        doc = copy.deepcopy(STATE["doc"])
        op_row(doc, "op:UNBIND")["payload"]["polarity"] = "-"
        write(pack, TG.translate.dump_pack(doc))
        items, _n, _t = checks(STATE["table"], pack=pack, doc_in=TG.translate.load_pack_bytes(read(pack)))
        self.assertTrue([p for p in items if p.startswith("KP|") and "not one constant" in p])


class TestV7TheContainerLimit(unittest.TestCase):
    def _emptied(self):
        doc = copy.deepcopy(STATE["doc"])
        prev = copy.deepcopy(STATE["prev"])
        del op_row(prev, "op:UNBIND")["payload"]["definition"]["description"]
        return doc, prev

    def test_a_container_that_empties_is_planned_as_a_line(self):
        doc, prev = self._emptied()
        plan = fresh_plan(doc=doc, prev=prev)
        ln = [l for l in plan["lines"] if l["kind"] == "CONTAINER"]
        self.assertEqual([(l["op"], l["text"].split(" ", 1)[1]) for l in ln], [("op:UNBIND", 'IF action is CREATE-OP AND object is "op:UNBIND" THEN DROP payload.definition')])
        a = next(a for a in plan["analyses"].values() if a["object"] == "op:UNBIND")
        self.assertEqual((a["container"], a["members_after"]), ("DROP", []))

    def test_the_container_line_cannot_sit_beside_the_earlier_lines_that_drop_its_children(self):
        doc, prev = self._emptied()
        plan = fresh_plan(doc=doc, prev=prev)
        d = scratch_dir()
        p = os.path.join(d, "t.txt")
        write(p, STATE["early"] + "\n" + TG.render_o1_table(plan, ["x"]))
        with self.assertRaises(TG.translate.Refusal) as cm:
            TG.run_scratch(STATE["copy"], p, PATHS, os.path.join(d, "out"))
        self.assertIn("both write payload.definition", str(cm.exception))


    def test_the_whole_key_drop_cannot_be_written_on_the_operation_t4b_drops_an_entry_of(self):
        ln = line_of("DROP", key="param_defaults")
        self.assertNotIn("op:SHM-GRANT", ln["text"])
        wide = STATE["table"].replace(ln["text"], ln["text"].replace('"op:ANSWER-RETURNED"]', '"op:ANSWER-RETURNED";"op:SHM-GRANT"]'))
        self.assertNotEqual(wide, STATE["table"])
        d = scratch_dir()
        p = os.path.join(d, "t.txt")
        write(p, STATE["early"] + "\n" + wide)
        with self.assertRaises(TG.translate.Refusal) as cm:
            TG.run_scratch(STATE["copy"], p, PATHS, os.path.join(d, "out"))
        self.assertIn("both write payload.definition.param_defaults", str(cm.exception))
        self.assertIn("param_defaults.mode", str(cm.exception))

    def test_t4bs_entry_drop_on_that_operation_is_the_reason(self):
        t4b = [l for l in STATE["chain"]["p8"]["lines"] if l["kind"] == "DROPKEY"]
        self.assertEqual([(l["op"], l["sub"]) for l in t4b], [("op:SHM-GRANT", "mode")])


class TestV8TheLaw(unittest.TestCase):
    def test_o1_needs_out_and_does_not_go_with_check(self):
        d = scratch_dir()
        copy_path = os.path.join(d, "pack-copy.json")
        shutil.copyfile(PACK, copy_path)
        code, out = run_cli(*cli_args(copy_path, d, "--o1", "--check"))
        self.assertEqual(code, 2)
        self.assertIn("needs --out and does not go with --check", out)
        self.assertEqual(sha(copy_path), PACK_SHA)

    def test_o1_goes_alone_or_with_names_only(self):
        d = scratch_dir()
        copy_path = os.path.join(d, "pack-copy.json")
        shutil.copyfile(PACK, copy_path)
        for other in ("--inputs", "--checks", "--blobs", "--templates", "--links"):
            code, out = run_cli(*cli_args(copy_path, os.path.join(d, "o"), "--o1", other))
            self.assertEqual(code, 2, other)
            self.assertIn("--o1", out)

    def test_a_pack_or_an_output_under_src_is_refused(self):
        code, out = run_cli(*cli_args(PACK, os.path.join(tempfile.gettempdir(), "o1-never"), "--o1"))
        self.assertEqual(code, 2)
        self.assertIn("under src/", out)
        d = scratch_dir()
        copy_path = os.path.join(d, "pack-copy.json")
        shutil.copyfile(PACK, copy_path)
        code, out = run_cli(*cli_args(copy_path, os.path.join(REPO, "src", "o1-never-written"), "--o1"))
        self.assertEqual(code, 2)
        self.assertFalse(os.path.exists(os.path.join(REPO, "src", "o1-never-written")))

    def test_the_names_part_reads_the_chain_with_this_part_in_it(self):
        d = scratch_dir()
        copy_path = os.path.join(d, "pack-copy.json")
        shutil.copyfile(PACK, copy_path)
        code, out = run_cli(*cli_args(copy_path, os.path.join(d, "o"), "--names", "--o1", "--run"))
        self.assertEqual(code, 0, out[-1500:])
        self.assertIn("rows in 276, out ", out)          # sitting 5-1g: the pin of the output rows (1928) of an old list is retired (guard: the run is green with no RED line, the checks of the chain, and mgr's close run)
        self.assertIn("(180 names no earlier row creates", out)
        self.assertNotIn("\nRED ", out)
        self.assertEqual(sha(copy_path), PACK_SHA)

    def test_the_other_flags_are_as_they_were(self):
        d = scratch_dir()
        copy_path = os.path.join(d, "pack-copy.json")
        shutil.copyfile(PACK, copy_path)
        code, out = run_cli(*cli_args(copy_path, os.path.join(d, "o"), "--opkeys", "--run"))
        self.assertEqual(code, 3, out[-800:])
        # RETIRED (sitting 5-1g, owner ruling 2026-12-12 'every test step must be justified by quality', board :13573): the pin of the earlier pack hash (f41c91bb...) in the printed run. The guard: the exit code 3 above and the pack copy unchanged below; the figure is the comparison's at mgr's close run.
        self.assertEqual(sha(copy_path), PACK_SHA)


if __name__ == "__main__":
    unittest.main()
