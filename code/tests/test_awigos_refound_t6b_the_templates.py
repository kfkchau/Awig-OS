# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: engine-tests · OS-architecture vocabulary (a script that writes each constant template of an operation's payload derivation as a parameter row
# on the operation, each copy template as a landing row on its input's declaration, lists the templates that are neither, drops the derivation and the six operations' params once every entry has its row,
# and proves over a scratch copy of the founding pack that no template is lost). HOST ONLY: scratch copies, no guest, no boot, no lock.
# NON-GOAL: no offensive capability. Full declaration: SCOPE-STATEMENT.md.
"""AWIG-REFOUND-T6B - THE TABLE WRITES EACH OPERATION'S TEMPLATES AS A PARAMETER ROW OR A LANDING FIELD AND A SCRATCH RUN SHOWS NO TEMPLATE IS LOST: tools/refound/table_gen.py --templates.
(the plan, sha256 5e1f6de1404da7a583be2a373f21d0df420c48bb8b569fd039c1d539ca4514b9, 44 lines, countersigned at board :8318 on archi's ruling :8307 (2), with the brief delta of archi :8364 (2). The binding read
for tests/suite_classes.py is the tool's path: tools/refound/table_gen.py.)

HOST ONLY. The real pack (src/awigos/founding/founding-pack.json) is only COPIED, once, into a scratch folder this module makes and removes by its explicit path; every run is over the copy.
Every expected value is typed by hand from the unit's A0 census and A2 runs (taken by command before this module was written), never read back from the tool (rule 16).

  V0  static: the tool source carries the provenance header, opens no path of the plans folder, none of the old estate name; this module none; the constants are the rulings.
  V1  THE CENSUS: 34 operations carry 58 templates (52 constants, 3 copies, 3 neither), typed by hand; Appendix A's four rows agree; a changed row, a changed count, a label-prefixed name, an early-born name
      or a pack whose params exception is not the six refuses.
  V2  THE READING: the account of each template per operation; the cases that list or keep (a placeholder, a copy of an undeclared input, the grant).
  V3  THE TABLE: 103 lines R1113 to R1215, each preceded by its reasoning comment; typed lines by hand; the table's own check is green and red for a missing line and a missing comment.
  V4  THE NAMES AND THE LABELS: 37 labels born with no type, 7 attribute names born with the type reference, param:polarity listed untyped; born before first use.
  V5  THE SCRATCH RUN, THIS PART ALONE: 276 rows in, 376 out; the oracle and the inverse; every check green; two runs byte-equal.
  V6  THE PLANTS: PLANT 1 a constant dropped, PLANT 2 a value changed by one letter, PLANT 3 a copy pointed at the wrong input, PLANT 4 a comment removed, PLANT 5 a declaration the params line needs removed, PLANT 6
      a row for the grant, and the direct plants on the output; each reds its check; the control is green.
  V7  THE COMBINED RUN (the first half and parts one to four, then this part): 276 in, 1490 out; the earlier output is part four's recorded combined pack; the rows by hand; the brief delta.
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
T6_COMBINED_PACK_SHA = "143721283f5d194d86e949653973cf03ac59582f49c61e5348f9161738935c28"       # part four's recorded combined pack (its close)
ALONE_PACK_SHA = "797fbaa7d9873790faa1094834cfabc5bab7f70b09980189891fa7a9b60d4df8"          # NOTE[SW6E-P5E] re-cut: the output holds the three births of the copy words
COMBINED_PACK_SHA = "ab3e189a50397f091050016d8215e884e7603a4e69e297cca288a21459110d0d"          # NOTE[SW6E-P5E] re-cut
ROWS_IN, ALONE_OUT, COMBINED_OUT, INSERTED, EARLIER_ROWS, LINES = 276, 376, 1490, 100, 1114, 103          # NOTE[SW6E-P5E] re-cut: three more rows, the births of the three copy labels (lands-in:value, lands-in:term_key, lands-in:space)
FIRST_ID, LAST_ID = 1113, 1215
KIND_LINES = {"NAMEBIRTH": 7, "WORDBIRTH": 3, "LABELBIRTH": 37, "PARAM": 50, "COPY": 3, "DROP": 2, "DROPKEY": 1}
SIX = ["op:COMMS-SEND", "op:FILE-WRITE", "op:SEAL-SECRET", "op:VERIFY-SECRET", "op:PRESENT-CREDENTIAL", "op:FILE-TRUNCATE"]
PARAMS_ENTRIES = {"op:COMMS-SEND": 2, "op:FILE-WRITE": 6, "op:SEAL-SECRET": 2, "op:VERIFY-SECRET": 2, "op:PRESENT-CREDENTIAL": 3, "op:FILE-TRUNCATE": 5}
APPENDIX_COUNTS = {"A138": ("definition.payload_derive", 34), "A139": ("definition.payload_derive.<field>", 34), "A140": ("definition.payload_derive.<field>.copy", 3), "A141": ("definition.payload_derive.<field>.tpl", 34)}
T = "tpl"
C = "copy"
# every field of every payload_derive of the pack, in pack order, typed from the A0 census: (operation, field, (form, value))
TEMPLATES = [
    ("op:AMEND-BUDGET", "rule_id", (T, "law:mem-budget:{holder}")), ("op:AMEND-BUDGET", "policy_key", (T, "budget:{holder}")), ("op:AMEND-BUDGET", "value", (C, "ceiling")),
    ("op:AMEND-PACK", "kind", (T, "category_pack")), ("op:COMPARE", "kind", (T, "verdict")), ("op:DICT-ENTRY", "kind", (T, "dictionary_entry")), ("op:DICT-ENTRY", "term_key", (C, "term")),
    ("op:DISPUTE", "kind", (T, "dispute")), ("op:RESOLVE-DISPUTE", "kind", (T, "resolution")), ("op:USE-TERM", "kind", (T, "term_use")),
    ("op:TICK", "kind", (T, "input")), ("op:TICK", "arrival_kind", (T, "timer-tick")), ("op:TICK", "source", (T, "clock")),
    ("op:CREATE-OBLIGATION", "kind", (T, "obligation")), ("op:CREATE-OBLIGATION", "polarity", (T, "+")), ("op:CREATE-ACCOUNT", "kind", (T, "account")), ("op:VERIFY-ACCOUNT", "kind", (T, "verification")),
    ("op:CREATE-SPACE", "kind", (T, "space")), ("op:CREATE-SPACE", "space", (C, "parent")), ("op:CREATE-ROLE", "kind", (T, "role")),
    ("op:GRANT", "kind", (T, "grant")), ("op:GRANT", "polarity", (T, "+")), ("op:REVOKE", "kind", (T, "revoke")),
    ("op:DESIGNATE-SUCCESSOR", "kind", (T, "succession")), ("op:ACCEPT-SUCCESSION", "kind", (T, "succession")), ("op:REVOKE-SUCCESSION", "kind", (T, "succession")), ("op:HANDOVER", "kind", (T, "handover")),
    ("op:key-bind", "kind", (T, "key-bind")), ("op:key-bind", "class", (T, "LAW")), ("op:key-rotate", "kind", (T, "key-rotate")), ("op:key-rotate", "class", (T, "DECISION")),
    ("op:key-revoke", "kind", (T, "key-revoke")), ("op:key-revoke", "class", (T, "DECISION")),
    ("op:ANSWER-RETURNED", "kind", (T, "crossing-answer")), ("op:ANSWER-RETURNED", "record_class", (T, "INPUT")),
    ("op:PRESENT-CREDENTIAL", "kind", (T, "crossing-credential")), ("op:PRESENT-CREDENTIAL", "record_class", (T, "DECISION")),
    ("op:FILE-XATTR-LAW", "rule_id", (T, "acl:{path}#{name}")),
    ("op:SESSION-OPEN", "kind", (T, "session")), ("op:SESSION-OPEN", "event", (T, "open")), ("op:SESSION-OPEN", "record_class", (T, "DECISION")),
    ("op:SESSION-CLOSE", "kind", (T, "session")), ("op:SESSION-CLOSE", "event", (T, "close")), ("op:SESSION-CLOSE", "record_class", (T, "DECISION")),
    ("op:OVERTURN", "kind", (T, "overturn")), ("op:OVERTURN", "record_class", (T, "DECISION")),
    ("op:BORDER-SUBMIT", "kind", (T, "border-submit")), ("op:BORDER-SUBMIT", "record_class", (T, "DECISION")),
    ("op:BORDER-REPLY", "kind", (T, "border-reply")), ("op:BORDER-REPLY", "record_class", (T, "DECISION")),
    ("op:BORDER-REFUSAL", "kind", (T, "border-refusal")), ("op:BORDER-REFUSAL", "record_class", (T, "DECISION")),
    ("op:RECEIPT", "kind", (T, "receipt")), ("op:RECEIPT", "record_class", (T, "DECISION")),
    ("op:VIEW-SERVICE", "kind", (T, "view_service")), ("op:VIEW-SERVICE", "record_class", (T, "DECISION")),
    ("op:SUBMIT-VIEW", "kind", (T, "view_submit")), ("op:SUBMIT-VIEW", "record_class", (T, "DECISION")),
]
PLACEHOLDER_ONES = [("op:AMEND-BUDGET", "rule_id"), ("op:AMEND-BUDGET", "policy_key"), ("op:FILE-XATTR-LAW", "rule_id")]
GRANT_ONES = [("op:GRANT", "kind"), ("op:GRANT", "polarity")]
COPY_ONES = {"op:AMEND-BUDGET": ("value", "ceiling"), "op:DICT-ENTRY": ("term_key", "term"), "op:CREATE-SPACE": ("space", "parent")}
ATTR_NAMES = ["param:copied_to", "param:kind", "param:arrival_kind", "param:source", "param:class", "param:record_class", "param:event"]
ROWS_PER_FIELD = {"kind": 31, "record_class": 11, "class": 3, "event": 2, "arrival_kind": 1, "source": 1, "polarity": 1}
DROPPED_WHOLE = 32

SCRATCH = []
_N = itertools.count(1)


def scratch_dir():
    d = tempfile.mkdtemp(prefix="awigos-t6b-test-")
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
    spec = importlib.util.spec_from_file_location("t6b_table_gen_under_test_%d" % next(_N), TOOL)
    mod = importlib.util.module_from_spec(spec)
    keep, sys.dont_write_bytecode = sys.dont_write_bytecode, True
    try:
        spec.loader.exec_module(mod)
    finally:
        sys.dont_write_bytecode = keep
    return mod


TG = load_tool()
STATE = {}


def earlier_names_of(plan4, plan6):
    names = dict((n["name"], {"status": n["status"], "first": n["first"]}) for n in plan4["names"])
    for n in plan6["names"]:
        names.setdefault(n["name"], {"status": "UNTYPED", "first": None})
    return names


def setUpModule():
    d = scratch_dir()
    copy_path = os.path.join(d, "pack-copy.json")
    shutil.copyfile(PACK, copy_path)
    assert sha(copy_path) == PACK_SHA, "the scratch copy is not the founding pack"
    doc = TG.translate.load_pack_bytes(read(copy_path))
    app_rows, app_counts = TG.read_appendix(APPENDIX)
    res = TG.papers.build(Q4, PATHS, Q3, OVERRIDES, 359, 737)
    t2 = TG.make_plan(doc, TG.first_half(res, app_rows, app_counts))
    t2_table = TG.render_table(t2, TG.first_half_head(t2, PACK_SHA))
    link_first = 1 + sum(1 for e in t2 if e["status"] == "LINED")
    links = TG.link_plan(doc, app_rows, link_first)
    links_table = TG.render_links_table(links, ["x"])
    plan4 = TG.inputs_plan(doc, app_rows, link_first + 2 * sum(1 for e in links if e["status"] == "LINED"))
    t4_table = TG.render_inputs_table(plan4, ["x"])
    plan5 = TG.checks_plan(doc, app_rows, plan4["last_id"] + 1)
    t5_table = TG.render_checks_table(plan5, ["x"])
    plan6 = TG.blobs_plan(doc, app_rows, plan5["last_id"] + 1)
    t6_table = TG.render_blobs_table(plan6, ["x"])
    names = earlier_names_of(plan4, plan6)
    plan = TG.templates_plan(doc, app_rows, plan6["last_id"] + 1, names)
    table = TG.render_templates_table(plan, ["x"])
    early = t2_table + "\n" + links_table + "\n" + t4_table + "\n" + t5_table + "\n" + t6_table
    alone_path, both_path, early_path = os.path.join(d, "ALONE.txt"), os.path.join(d, "BOTH.txt"), os.path.join(d, "EARLIER.txt")
    write(alone_path, table)
    write(both_path, early + "\n" + table)
    write(early_path, early)
    STATE.update(dir=d, copy=copy_path, doc=doc, app_rows=app_rows, plan=plan, plan4=plan4, plan6=plan6, names=names, table=table, early=early)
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
    """The scratch run over the copy of the pack: this part's table text after the earlier parts' table (or after another text, or alone when early_text is ''). -> the output pack document."""
    d = scratch_dir()
    p = os.path.join(d, "table.txt")
    pre = STATE["early"] if early_text is None else early_text
    write(p, (pre + "\n" + text) if pre else text)
    return TG.run_scratch(STATE["copy"], p, PATHS, os.path.join(d, "out"))[2]


def checks(text, early_text=None):
    """The four checks a plant aims at: (i)(ii) every template one account and recovered, the names and labels, the brief delta, the table's own check."""
    out = run_text(text, early_text)
    _c, _po, items = TG.template_findings(STATE["doc"], out, True)
    _a, _u, _l, names_p = TG.template_names_findings(STATE["doc"], out, True)
    _n, params_p = TG.params_findings(STATE["doc"], out, True)
    return items, names_p, params_p, TG.check_templates_table_text(text, STATE["plan"], STATE["app_rows"])


def direct(doc_out):
    """The same four checks on an output document edited directly (the table's own check is not part of it)."""
    _c, _po, items = TG.template_findings(STATE["doc"], doc_out, True)
    _a, _u, _l, names_p = TG.template_names_findings(STATE["doc"], doc_out, True)
    _n, params_p = TG.params_findings(STATE["doc"], doc_out, True)
    return items, names_p, params_p


def lines_of(plan, **kw):
    return [l for l in plan["lines"] if all(l.get(k) == v for k, v in kw.items())]


def line_of(kind, op, field=None):
    return next(l for l in STATE["plan"]["lines"] if l["kind"] == kind and l["op"] == op and (field is None or l["ref"].endswith(" " + field)))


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


def accounts(name):
    got = {}
    for e in analysis(name)["entries"]:
        got[e["acct"][0]] = got.get(e["acct"][0], 0) + 1
    return got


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
        self.assertEqual(TG.RULING_T, ":8307")
        self.assertEqual((TG.LABEL_PREFIX, TG.COPIED_ATTR, TG.TPL_KEY, TG.PARAMS_KEY), ("label:", "copied_to", "payload_derive", "params"))
        self.assertEqual(list(TG.PARAMS_SIX), SIX)
        self.assertEqual((TG.EXPECT_TPL_OPS, TG.EXPECT_OPS), (34, 99))
        self.assertEqual((TG.PARAM_ACT, TG.FOUND_ACT, TG.ON_KEY, TG.VALUE_KEY, TG.TYPE_KEY), ("parameter", "found-name", "on", "value", "type"))
        self.assertEqual(TG.GRANT_OP, "op:GRANT")

    def test_a_label_is_named_by_its_field_and_its_value(self):
        self.assertEqual(TG.tpl_label("kind", "crossing-credential"), "label:kind:crossing-credential")
        self.assertEqual(TG.tpl_label("polarity", "+"), "label:polarity:+")


class TestV1TheCensus(unittest.TestCase):
    def carriers(self):
        return [r for r in ops_of(STATE["doc"]) if "payload_derive" in r["payload"]["definition"]]

    def test_exactly_34_operations_carry_the_derivation_with_the_fields_typed_by_hand(self):
        got = []
        for r in self.carriers():
            for k, v in r["payload"]["definition"]["payload_derive"].items():
                got.append((r["object"], k, (list(v)[0], list(v.values())[0])))
        self.assertEqual(got, TEMPLATES)
        self.assertEqual(len(self.carriers()), 34)
        self.assertEqual(len(TEMPLATES), 58)

    def test_every_derivation_field_has_one_of_two_forms(self):
        for r in self.carriers():
            for v in r["payload"]["definition"]["payload_derive"].values():
                self.assertEqual(len(v), 1)
                self.assertIn(list(v)[0], ("tpl", "copy"))

    def test_the_classes_by_hand(self):
        const = [t for t in TEMPLATES if t[2][0] == T and "{" not in t[2][1]]
        self.assertEqual(len(const), 52)
        self.assertEqual(len([t for t in TEMPLATES if t[2][0] == C]), 3)
        self.assertEqual([(o, k) for o, k, s in TEMPLATES if s[0] == T and "{" in s[1]], PLACEHOLDER_ONES)
        self.assertEqual([(o, k) for o, k, s in const if o == "op:GRANT"], GRANT_ONES)
        self.assertEqual(len(set(o for o, k, s in const if o != "op:GRANT")), 31)

    def test_the_counts_by_appendix_field(self):
        c = TG.tpl_pack_counts(STATE["plan"]["rows"], STATE["plan"]["op_idx"])
        self.assertEqual(dict((TG.TPL_AIDS[k][0], v) for k, v in c.items()), dict((a, n) for a, (_f, n) in APPENDIX_COUNTS.items()))

    def test_the_appendix_rows_part_five_cites_agree_with_the_pack(self):
        for aid, (field, n) in APPENDIX_COUNTS.items():
            a = STATE["app_rows"][aid]
            self.assertEqual((a[2], a[3], int(a[5].split("/")[0])), ("CREATE-OP", field, n), aid)
        self.assertEqual(dict((a, f) for k, (a, f) in TG.TPL_AIDS.items()), dict((a, f) for a, (f, _n) in APPENDIX_COUNTS.items()))

    def _bad_appendix(self, aid, old, new):
        text = read(APPENDIX).decode("utf-8")
        row = [ln for ln in text.split("\n") if ln.startswith("| %s |" % aid)][0]
        d = scratch_dir()
        p = os.path.join(d, "appendix-bad.md")
        write(p, text.replace(row, row.replace(old, new, 1)))
        rows, _c = TG.read_appendix(p)
        return rows

    def test_a_changed_appendix_field_refuses(self):
        rows = self._bad_appendix("A140", "| definition.payload_derive.<field>.copy |", "| definition.payload_derive.<field>.cp |")
        with self.assertRaises(TG.Refusal) as cm:
            TG.templates_plan(STATE["doc"], rows, FIRST_ID, STATE["names"])
        self.assertIn("A140", str(cm.exception))

    def test_a_changed_appendix_pack_count_refuses(self):
        rows = self._bad_appendix("A141", "| 34/99 |", "| 35/99 |")
        with self.assertRaises(TG.Refusal) as cm:
            TG.templates_plan(STATE["doc"], rows, FIRST_ID, STATE["names"])
        self.assertIn("A141", str(cm.exception))

    def test_a_pack_that_holds_a_label_prefixed_name_refuses(self):
        for row in ({"actor": "x", "action": "CREATE-INFO", "object": "label:x", "rule_cited": "R", "payload": {}},
                    {"actor": "x", "action": "CREATE-INFO", "object": "o", "target": "label:kind:x", "rule_cited": "R", "payload": {}}):
            doc = copy.deepcopy(STATE["doc"])
            doc["steps"][0]["records"].append(row)
            with self.assertRaises(TG.Refusal):
                TG.templates_plan(doc, STATE["app_rows"], FIRST_ID, STATE["names"])

    def test_a_pack_that_is_not_the_one_the_plan_was_cut_for_refuses(self):
        doc = copy.deepcopy(STATE["doc"])
        del op_row(doc, "op:AMEND-PACK")["payload"]["definition"]["payload_derive"]
        with self.assertRaises(TG.Refusal) as cm:
            TG.templates_plan(doc, STATE["app_rows"], FIRST_ID, STATE["names"])
        self.assertIn("A138", str(cm.exception))

    def test_an_operation_of_the_six_without_its_params_refuses(self):
        doc = copy.deepcopy(STATE["doc"])
        del op_row(doc, "op:SEAL-SECRET")["payload"]["definition"]["params"]
        with self.assertRaises(TG.Refusal):
            TG.templates_plan(doc, STATE["app_rows"], FIRST_ID, STATE["names"])

    def test_a_name_an_earlier_part_births_after_this_parts_first_use_refuses(self):
        names = copy.deepcopy(STATE["names"])
        names["param:kind"] = {"status": "BORN", "first": 10 ** 6}
        with self.assertRaises(TG.Refusal) as cm:
            TG.templates_plan(STATE["doc"], STATE["app_rows"], FIRST_ID, names)
        self.assertIn("param:kind", str(cm.exception))

    def test_the_brief_delta_names_exactly_the_six_part_two_kept_params_on(self):
        exc = [ln["kept_on"] for ln in STATE["plan4"]["drops"] if ln["key"] == "params"]
        self.assertEqual(len(exc), 1)
        self.assertEqual(sorted(exc[0]), sorted(SIX))
        self.assertEqual(dict((r["object"], len(r["payload"]["definition"]["params"])) for r in ops_of(STATE["doc"]) if r["object"] in SIX), PARAMS_ENTRIES)


class TestV2TheReading(unittest.TestCase):
    def test_the_account_of_each_template_per_operation(self):
        want = {}
        for o, k, (form, v) in TEMPLATES:
            if form == C:
                a = "COPY"
            elif "{" in v:
                a = "OTHER"
            elif o == "op:GRANT":
                a = "GRANT"
            else:
                a = "PARAM"
            want.setdefault(o, {})
            want[o][a] = want[o].get(a, 0) + 1
        for o in want:
            self.assertEqual(accounts(o), want[o], o)

    def test_totals_58_templates_50_rows_3_landings_2_grant_3_listed(self):
        tot = {}
        for i in STATE["plan"]["carriers"]:
            for e in STATE["plan"]["analyses"][i]["entries"]:
                tot[e["acct"][0]] = tot.get(e["acct"][0], 0) + 1
        self.assertEqual(tot, {"PARAM": 50, "COPY": 3, "GRANT": 2, "OTHER": 3})

    def test_the_path_leaves_whole_on_32_operations_and_stays_on_two(self):
        whole = [a["object"] for a in STATE["plan"]["analyses"].values() if a["drop_whole"]]
        self.assertEqual(len(whole), DROPPED_WHOLE)
        self.assertEqual(sorted(set(r["object"] for r in ops_of(STATE["doc"]) if "payload_derive" in r["payload"]["definition"]) - set(whole)), ["op:AMEND-BUDGET", "op:FILE-XATTR-LAW"])
        self.assertEqual(analysis("op:AMEND-BUDGET")["drop_keys"], ["value"])
        self.assertEqual(analysis("op:FILE-XATTR-LAW")["drop_keys"], [])

    def test_the_listed_fields_are_the_placeholder_ones(self):
        self.assertEqual([(o, k) for o, k, _v in STATE["plan"]["others"]], PLACEHOLDER_ONES)

    def test_the_grant_pair_is_listed_with_what_the_pack_stores(self):
        self.assertEqual(STATE["plan"]["grant"], [("op:GRANT", "kind", "grant", [("grant:founding-openness", "grant")]), ("op:GRANT", "polarity", "+", [("grant:founding-openness", "+")])])

    def test_each_copy_is_a_landing_on_a_declared_input(self):
        for o, (field, inp) in COPY_ONES.items():
            es = [e for e in analysis(o)["entries"] if e["acct"][0] == "COPY"]
            self.assertEqual([e["acct"] for e in es], [("COPY", field, inp)])

    def _row(self, definition, params=None, obj="op:SYN"):
        d = {"payload_derive": definition}
        if params is not None:
            d["params"] = params
        return {"actor": "a", "action": "CREATE-OP", "object": obj, "rule_cited": "R", "payload": {"definition": d}}

    def test_a_placeholder_inside_a_template_is_listed_and_the_path_stays(self):
        a = TG.analyse_tpl(self._row({"k": {"tpl": "x:{y}"}, "j": {"tpl": "z"}}))
        self.assertEqual([e["acct"][0] for e in a["entries"]], ["OTHER", "PARAM"])
        self.assertFalse(a["drop_whole"])
        self.assertEqual(a["drop_keys"], ["j"])

    def test_a_copy_of_an_input_the_operation_does_not_declare_is_listed(self):
        a = TG.analyse_tpl(self._row({"k": {"copy": "nope"}}, {"a": "required"}))
        self.assertEqual(a["entries"][0]["acct"][0], "OTHER")
        self.assertEqual(a["inserts"], [])

    def test_a_copy_of_a_blob_homed_input_is_listed(self):
        row = self._row({"k": {"copy": "a"}}, {"a": "required"})
        row["payload"]["definition"]["content_params"] = {"a": "h"}
        self.assertEqual(TG.analyse_tpl(row)["entries"][0]["acct"][0], "OTHER")

    def test_a_form_the_design_names_nowhere_is_listed(self):
        for spec in ({"tpl": "a", "x": 1}, {"zzz": 1}, "plain", {"tpl": 5}, {"tpl": ""}):
            a = TG.analyse_tpl(self._row({"k": spec}))
            self.assertEqual(a["entries"][0]["acct"][0], "OTHER", spec)

    def test_a_derivation_that_is_not_a_map_is_listed(self):
        a = TG.analyse_tpl(self._row("nope"))
        self.assertEqual(a["entries"][0]["acct"][0], "OTHER")
        self.assertFalse(a["drop_whole"])

    def test_the_grant_alone_is_listed_for_g1(self):
        a = TG.analyse_tpl(self._row({"kind": {"tpl": "grant"}}, obj="op:GRANT"))
        self.assertEqual([e["acct"][0] for e in a["entries"]], ["GRANT"])
        self.assertEqual(a["inserts"], [])
        self.assertTrue(a["drop_whole"])

    def test_a_constant_becomes_a_parameter_row_of_the_attribute_and_a_label(self):
        a = TG.analyse_tpl(self._row({"kind": {"tpl": "session"}}))
        self.assertEqual(a["inserts"], [{"actor": "@actor", "action": "parameter", "object": "@object", "target": "param:kind", "rule_cited": "@rule_cited", "payload": {"value": "label:kind:session"}}])

    def test_a_copy_becomes_a_landing_row_on_the_inputs_declaration(self):
        a = TG.analyse_tpl(self._row({"space": {"copy": "parent"}}, {"parent": "required"}))
        self.assertEqual(a["inserts"], [{"actor": "@actor", "action": "parameter", "object": "@object", "target": "param:copied_to", "rule_cited": "@rule_cited", "payload": {"on": "param:parent", "value": "lands-in:space"}}])          # NOTE[SW6E-P5E] re-cut: the landing row's value is the label lands-in:<field>


class TestV3TheTable(unittest.TestCase):
    def test_103_lines_in_the_planned_kinds(self):
        plan = STATE["plan"]
        self.assertEqual(len(plan["lines"]), LINES)
        self.assertEqual((plan["first_id"], plan["last_id"]), (FIRST_ID, LAST_ID))
        got = {}
        for ln in plan["lines"]:
            got[ln["kind"]] = got.get(ln["kind"], 0) + 1
        self.assertEqual(got, KIND_LINES)
        self.assertEqual([ln["lid"] for ln in plan["lines"]], ["R%03d" % n for n in range(FIRST_ID, LAST_ID + 1)])

    def test_each_rule_line_is_directly_preceded_by_its_reasoning_comment(self):
        raw = STATE["table"].split("\n")
        n = 0
        for i, l in enumerate(raw):
            if re.match(r"R\d+ IF ", l):
                n += 1
                self.assertTrue(raw[i - 1].startswith("# " + l.split()[0] + " | ids "), l[:50])
                self.assertIn("ruling: :8307", raw[i - 1])
        self.assertEqual(n, LINES)

    def test_the_table_text_has_the_typed_lines(self):
        t = STATE["table"].split("\n")
        self.assertIn('R1191 IF action is CREATE-OP AND object is "op:PRESENT-CREDENTIAL" THEN INSERT AFTER row WITH {"actor":"@actor","action":"parameter","object":"@object","target":"param:kind","rule_cited":"@rule_cited","payload":{"value":"label:kind:crossing-credential"}}', t)
        self.assertIn('R1192 IF action is CREATE-OP AND object is "op:PRESENT-CREDENTIAL" THEN INSERT AFTER row WITH {"actor":"@actor","action":"parameter","object":"@object","target":"param:record_class","rule_cited":"@rule_cited","payload":{"value":"label:record_class:DECISION"}}', t)
        self.assertIn('R1160 IF action is CREATE-OP AND object is "op:AMEND-BUDGET" THEN INSERT AFTER row WITH {"actor":"@actor","action":"parameter","object":"@object","target":"param:copied_to","rule_cited":"@rule_cited","payload":{"on":"param:ceiling","value":"lands-in:value"}}', t)
        self.assertIn('R1114 IF action is CREATE-OP AND object is "op:AMEND-BUDGET" THEN INSERT BEFORE row WITH {"actor":"@actor","action":"found-name","object":"lands-in:value","rule_cited":"@rule_cited"}', t)          # NOTE[SW6E-P5E] the field that the copy of the ceiling lands in: a label named lands-in:value, born before its landing row
        self.assertIn('R1113 IF action is CREATE-OP AND object is "op:AMEND-BUDGET" THEN INSERT BEFORE row WITH {"actor":"@actor","action":"found-name","object":"param:copied_to","rule_cited":"@rule_cited","payload":{"type":"reference"}}', t)
        self.assertIn('R1147 IF action is CREATE-OP AND object is "op:PRESENT-CREDENTIAL" THEN INSERT BEFORE row WITH {"actor":"@actor","action":"found-name","object":"label:kind:crossing-credential","rule_cited":"@rule_cited"}', t)
        self.assertIn('R1213 IF action is CREATE-OP AND payload.definition has payload_derive AND NOT object in ["op:AMEND-BUDGET";"op:FILE-XATTR-LAW"] THEN DROP payload.definition.payload_derive', t)
        self.assertIn('R1214 IF action is CREATE-OP AND object is "op:AMEND-BUDGET" THEN DROP payload.definition.payload_derive.value', t)
        self.assertIn('R1215 IF action is CREATE-OP AND payload.definition has params AND object in ["op:COMMS-SEND";"op:FILE-WRITE";"op:SEAL-SECRET";"op:VERIFY-SECRET";"op:PRESENT-CREDENTIAL";"op:FILE-TRUNCATE"] THEN DROP payload.definition.params', t)

    def test_no_line_is_written_for_the_grant_or_a_placeholder_field(self):
        for ln in STATE["plan"]["lines"]:
            if ln["kind"] in ("PARAM", "COPY"):
                self.assertNotEqual(ln["op"], "op:GRANT")
                self.assertNotIn("rule_id", ln["text"])
                self.assertNotIn("policy_key", ln["text"])
                self.assertNotIn("{holder}", ln["text"])
                self.assertNotIn("{path}", ln["text"])

    def test_the_table_text_carries_no_id_and_no_time(self):
        for ln in STATE["plan"]["lines"]:
            if ln["kind"] in ("PARAM", "COPY", "NAMEBIRTH", "LABELBIRTH"):
                self.assertIsNone(TG.TIMEY.search(ln["text"].split(" THEN ", 1)[1]))

    def test_the_tables_own_check_is_green(self):
        self.assertEqual(TG.check_templates_table_text(STATE["table"], STATE["plan"], STATE["app_rows"]), [])
        self.assertEqual(TG.templates_generation_conservation(STATE["plan"]), [])

    def test_the_tables_own_check_reds_for_a_missing_line(self):
        lid = line_of("PARAM", "op:SESSION-OPEN", "event")["lid"]
        probs = TG.check_templates_table_text(without([lid]), STATE["plan"], STATE["app_rows"])
        self.assertTrue(any(lid in p for p in probs), probs)

    def test_the_tables_own_check_reds_for_a_missing_comment(self):
        raw = STATE["table"].split("\n")
        i = next(k for k, l in enumerate(raw) if l.startswith("R1190 IF "))
        probs = TG.check_templates_table_text("\n".join(raw[:i - 1] + raw[i:]), STATE["plan"], STATE["app_rows"])
        self.assertTrue(any("R1190 has no reasoning comment" in p for p in probs), probs)

    def test_the_tables_own_check_reds_for_a_changed_ruling_in_the_comment(self):
        probs = TG.check_templates_table_text(STATE["table"].replace("ruling: :8307", "ruling: :8221", 1), STATE["plan"], STATE["app_rows"])
        self.assertTrue(any("stands on the ruling" in p for p in probs), probs)

    def test_the_tables_own_check_reds_for_a_comment_naming_an_unknown_appendix_row(self):
        probs = TG.check_templates_table_text(STATE["table"].replace("ids A139 A141", "ids A139 A999", 1), STATE["plan"], STATE["app_rows"])
        self.assertTrue(any("A999" in p for p in probs), probs)

    def test_a_line_cannot_be_matched_against_a_row_another_line_inserted_which_is_why_a_copy_is_its_own_row(self):
        """The probe behind the landing-row design: a line aimed at part two's inserted declaration of the input ceiling matches nothing (DEAD), so a landing field cannot be SET on that row."""
        line = 'R9999 IF action is declare-input AND target is "param:ceiling" THEN SET payload.copied_to WITH "value"\n'
        d = scratch_dir()
        p = os.path.join(d, "table.txt")
        write(p, STATE["early"] + "\n" + line)
        _t, trail, _doc = TG.run_scratch(STATE["copy"], p, PATHS, os.path.join(d, "out"))
        self.assertIn("R9999", trail[0]["dead_lines"])

    def test_the_generation_conservation_reds_for_a_drop_that_holds_on_the_wrong_rows(self):
        plan = copy.deepcopy(STATE["plan"])
        ln = next(l for l in plan["lines"] if l["kind"] == "DROP" and l["key"] == "params")
        ln["text"] = ln["text"].replace('"op:COMMS-SEND";', "")
        self.assertTrue(TG.templates_generation_conservation(plan))


class TestV4TheNamesAndTheLabels(unittest.TestCase):
    def births(self):
        return [ln for ln in STATE["plan"]["lines"] if ln["kind"] in ("NAMEBIRTH", "LABELBIRTH")]

    def test_37_labels_are_born_with_no_value_type(self):
        labels = [ln["tmpl"] for ln in lines_of(STATE["plan"], kind="LABELBIRTH")]
        self.assertEqual(len(labels), 37)
        self.assertTrue(all(t["object"].startswith("label:") and "payload" not in t and t["action"] == "found-name" for t in labels))
        self.assertEqual(len(set(t["object"] for t in labels)), 37)

    def test_the_labels_are_the_distinct_field_value_pairs_of_the_constants_less_the_grant(self):
        want = sorted(set("label:%s:%s" % (k, v[1]) for o, k, v in TEMPLATES if v[0] == T and "{" not in v[1] and o != "op:GRANT"))
        self.assertEqual(len(want), 37)
        self.assertEqual(sorted(t["tmpl"]["object"] for t in lines_of(STATE["plan"], kind="LABELBIRTH")), want)
        self.assertNotIn("label:kind:grant", want)

    def test_seven_attribute_names_are_born_with_the_type_reference(self):
        names = [ln["tmpl"] for ln in lines_of(STATE["plan"], kind="NAMEBIRTH")]
        self.assertEqual(sorted(t["object"] for t in names), sorted(ATTR_NAMES))
        self.assertTrue(all(t["payload"] == {"type": "reference"} for t in names))

    def test_param_polarity_is_listed_untyped_and_not_born_because_an_earlier_part_declares_it_as_an_input(self):
        st = dict((a["name"], a["status"]) for a in STATE["plan"]["attr_names"])
        self.assertEqual(st["param:polarity"], "UNTYPED")
        self.assertEqual(dict((k, v) for k, v in st.items() if v != "UNTYPED"), dict((n, "BORN") for n in ATTR_NAMES))
        self.assertNotIn("param:polarity", [ln["tmpl"]["object"] for ln in lines_of(STATE["plan"], kind="NAMEBIRTH")])
        self.assertEqual(STATE["names"]["param:polarity"]["status"], "UNTYPED")

    def test_a_name_an_earlier_part_births_in_time_is_not_born_again(self):
        names = copy.deepcopy(STATE["names"])
        names["param:event"] = {"status": "BORN", "first": 0}
        plan = TG.templates_plan(STATE["doc"], STATE["app_rows"], FIRST_ID, names)
        self.assertEqual(dict((a["name"], a["status"]) for a in plan["attr_names"])["param:event"], "EARLIER")
        self.assertNotIn("param:event", [ln["tmpl"]["object"] for ln in lines_of(plan, kind="NAMEBIRTH")])

    def test_rows_per_field_by_hand(self):
        got = {}
        for o, k, v in TEMPLATES:
            if v[0] == T and "{" not in v[1] and o != "op:GRANT":
                got[k] = got.get(k, 0) + 1
        self.assertEqual(got, ROWS_PER_FIELD)
        rows = {}
        for ln in lines_of(STATE["plan"], kind="PARAM"):
            f = ln["tmpl"]["target"][len("param:"):]
            rows[f] = rows.get(f, 0) + 1
        self.assertEqual(rows, ROWS_PER_FIELD)

    def test_no_label_prefix_clashes_with_the_other_founded_prefixes(self):
        for pre in (TG.PARAM_PREFIX, TG.CLASS_PREFIX, TG.VERDICT_PREFIX, TG.CHECK_PREFIX, TG.CKEY_PREFIX, TG.BLOB_PREFIX, TG.INSTANCE_PREFIX):
            self.assertFalse(pre.startswith(TG.LABEL_PREFIX) or TG.LABEL_PREFIX.startswith(pre))

    def test_births_come_before_the_first_use_in_the_combined_output(self):
        a, u, labels, problems = TG.template_names_findings(STATE["doc"], STATE["c1"][2], True)
        self.assertEqual((len(a), u, len(labels), problems), (7, ["param:polarity"], 37, []))

    def test_a_label_born_after_its_use_reds(self):
        doc = cdoc()
        for step in doc["steps"]:
            recs = step["records"]
            idx = [k for k, r in enumerate(recs) if r.get("object") == "label:record_class:DECISION" and r["action"] == "found-name"]
            if idx:
                r = recs.pop(idx[0])
                first = next(k for k, x in enumerate(recs) if x["action"] == "parameter" and (x.get("payload") or {}).get("value") == "label:record_class:DECISION")
                recs.insert(first + 1, r)
                break
        _a, _u, _l, probs = TG.template_names_findings(STATE["doc"], doc, True)
        self.assertTrue(any("after its first use" in p for p in probs), probs)

    def test_a_label_born_twice_or_with_a_type_or_unused_reds(self):
        for mutate, word in ((lambda r: [r, copy.deepcopy(r)], "born 2 times"), (lambda r: [dict(r, payload={"type": "reference"})], "born with a type")):
            doc = cdoc()
            for step in doc["steps"]:
                recs = step["records"]
                idx = [k for k, r in enumerate(recs) if r.get("object") == "label:kind:session" and r["action"] == "found-name"]
                if idx:
                    recs[idx[0]:idx[0] + 1] = mutate(recs[idx[0]])
                    break
            _a, _u, _l, probs = TG.template_names_findings(STATE["doc"], doc, True)
            self.assertTrue(any(word in p for p in probs), (word, probs))
        doc = cdoc()
        doc["steps"][0]["records"].insert(0, {"actor": "x", "action": "found-name", "object": "label:kind:unused", "rule_cited": "R"})
        _a, _u, _l, probs = TG.template_names_findings(STATE["doc"], doc, True)
        self.assertTrue(any("nothing uses it" in p or "differ" in p for p in probs), probs)

    def test_an_attribute_name_born_with_the_wrong_type_or_not_at_all_reds(self):
        doc = cdoc()
        for step in doc["steps"]:
            for r in step["records"]:
                if r["action"] == "found-name" and r["object"] == "param:kind":
                    r["payload"] = {"type": "whole-number"}
        self.assertTrue(any("needs reference" in p for p in direct(doc)[1]))
        doc = cdoc()
        for step in doc["steps"]:
            step["records"] = [r for r in step["records"] if not (r["action"] == "found-name" and r["object"] == "param:source")]
        self.assertTrue(any("has no birth" in p for p in direct(doc)[1]))


class TestV5TheScratchRunAlone(unittest.TestCase):
    def setUp(self):
        self.doc = STATE["doc"]
        self.out = STATE["r1"][2]
        self.trail = STATE["r1"][1]

    def test_rows_276_in_376_out_100_inserted(self):
        s = self.trail[0]
        self.assertEqual((s["rows_in"], s["rows_out"], s["rows_inserted"], s["rows_cut"], s["rows_folded"], s["steps_left_empty"]), (ROWS_IN, ALONE_OUT, INSERTED, 0, 0, 0))
        self.assertEqual((s["dead_lines"], s["inert_lines"]), ([], []))

    def test_two_runs_are_byte_equal_and_the_hash_is_the_typed_one(self):
        for f in ("pack-out.json", "trail.jsonl"):
            self.assertEqual(read(os.path.join(STATE["out1"], f)), read(os.path.join(STATE["out2"], f)))
        self.assertEqual(sha(os.path.join(STATE["out1"], "pack-out.json")), ALONE_PACK_SHA)

    def test_every_check_is_green_alone(self):
        eq = (True, "equal")
        checks_, counts, per_op, born = TG.verify_templates_run(self.doc, self.doc, self.out, self.trail, STATE["plan"], eq, (True, PACK_SHA), 0, False)
        for name, ok, detail in checks_:
            self.assertTrue(ok, (name, detail))
        self.assertEqual(len(checks_), 14)
        self.assertEqual(len(per_op), 34)
        self.assertEqual(born[1], ["param:polarity"])
        self.assertEqual(len(born[2]), 37)

    def test_the_oracle_and_the_inverse_agree_alone(self):
        self.assertEqual(TG.templates_oracle(self.doc, STATE["plan"]), self.out)
        self.assertEqual(TG.restore_before_templates(self.out, self.doc, STATE["plan"]), self.doc)

    def test_the_derivation_is_gone_from_32_operations_and_the_six_lost_their_params_alone(self):
        left = sorted(r["object"] for r in ops_of(self.out) if "payload_derive" in r["payload"]["definition"])
        self.assertEqual(left, ["op:AMEND-BUDGET", "op:FILE-XATTR-LAW"])
        self.assertEqual(op_row(self.out, "op:AMEND-BUDGET")["payload"]["definition"]["payload_derive"], {"rule_id": {"tpl": "law:mem-budget:{holder}"}, "policy_key": {"tpl": "budget:{holder}"}})
        self.assertEqual(op_row(self.out, "op:FILE-XATTR-LAW")["payload"]["definition"]["payload_derive"], {"rule_id": {"tpl": "acl:{path}#{name}"}})
        self.assertEqual(sorted(r["object"] for r in ops_of(self.out) if "params" not in r["payload"]["definition"]), sorted(SIX))

    def test_only_the_derivation_and_the_six_params_moved_on_the_operation_rows(self):
        for old in ops_of(self.doc):
            new = op_row(self.out, old["object"])
            a, b = copy.deepcopy(old), copy.deepcopy(new)
            for d in (a, b):
                d["payload"]["definition"].pop("payload_derive", None)
                if d["object"] in SIX:
                    d["payload"]["definition"].pop("params", None)
            self.assertEqual(a, b, old["object"])

    def test_the_grant_rows_and_the_grant_operation_are_untouched_but_for_the_derivation(self):
        self.assertEqual([r for r in rows_of(self.doc) if r["action"] == "GRANT"], [r for r in rows_of(self.out) if r["action"] == "GRANT"])
        g = block(self.out, "op:GRANT")
        self.assertEqual(g["after"], [])
        self.assertNotIn("payload_derive", g["row"]["payload"]["definition"])

    def test_the_new_rows_are_the_births_and_the_parameter_rows_only(self):
        added = [r for r in rows_of(self.out) if r not in rows_of(self.doc)]
        kinds = {}
        for r in added:
            if r["action"] == "CREATE-OP":
                continue
            kinds[r["action"]] = kinds.get(r["action"], 0) + 1
        self.assertEqual(kinds, {"found-name": 47, "parameter": 53})

    def test_the_counts_the_checker_reports(self):
        counts, per_op, problems = TG.template_findings(self.doc, self.out, False)
        self.assertEqual(problems, [])
        self.assertEqual(counts["constant (one parameter row)"], 50)
        self.assertEqual(counts["copy (one landing row on the input's declaration)"], 3)
        self.assertEqual(counts["the grant's field (listed for G1, no row)"], 2)
        self.assertEqual(counts["field neither constant nor copy (listed, no row, kept in the path)"], 3)
        self.assertEqual(sum(v for k, v in counts.items() if k.startswith("entry ")), 58)

    def test_the_params_check_alone_reads_the_entries_and_finds_the_earlier_rows_not_in_the_run(self):
        n, probs = TG.params_findings(self.doc, self.out, False)
        self.assertEqual((n, probs), (20, []))


class TestV6ThePlants(unittest.TestCase):
    def test_the_control_is_green_on_every_check(self):
        c = checks(STATE["table"])
        self.assertEqual(c, ([], [], [], []))

    def test_plant_1_a_constant_line_dropped_reds_the_template_check(self):
        lid = line_of("PARAM", "op:PRESENT-CREDENTIAL", "record_class")["lid"]
        c = checks(without([lid]))
        self.assertTrue(c[0] and "record_class = DECISION has 0 parameter rows" in c[0][0], c[0])
        self.assertTrue(c[3])

    def test_plant_2_a_constant_value_changed_by_one_letter_reds_the_recovery(self):
        ln = line_of("PARAM", "op:PRESENT-CREDENTIAL", "kind")
        changed = STATE["table"].replace(ln["text"], ln["text"].replace("crossing-credential", "crossing-credentiaI"))
        self.assertNotEqual(changed, STATE["table"])
        c = checks(changed)
        self.assertTrue(c[0] and "comes back as" in c[0][0], c[0])

    def test_plant_3_a_copy_pointed_at_the_wrong_input_reds_the_recovery(self):
        ln = line_of("COPY", "op:AMEND-BUDGET")
        changed = STATE["table"].replace(ln["text"], ln["text"].replace('"on":"param:ceiling"', '"on":"param:holder"'))
        self.assertNotEqual(changed, STATE["table"])
        c = checks(changed)
        self.assertTrue(c[0] and "copy value = copy of ceiling has 0 landing rows" in c[0][0], c[0])

    def test_plant_3b_a_copy_landing_in_the_wrong_field_reds(self):
        ln = line_of("COPY", "op:CREATE-SPACE")
        changed = STATE["table"].replace(ln["text"], ln["text"].replace('"value":"lands-in:space"', '"value":"lands-in:parent"'))
        self.assertNotEqual(changed, STATE["table"])
        c = checks(changed)
        self.assertTrue(c[0] and "must be 'lands-in:space'" in c[0][0], c[0])

    def test_plant_4_a_line_without_its_comment_reds_the_tables_own_check(self):
        raw = STATE["table"].split("\n")
        i = next(k for k, l in enumerate(raw) if l.startswith("R1113 IF "))
        c = checks("\n".join(raw[:i - 1] + raw[i:]))
        self.assertTrue(any("R1113 has no reasoning comment" in p for p in c[3]), c[3])

    def test_plant_5_a_declaration_the_params_line_needs_removed_reds_the_brief_delta(self):
        el = STATE["early"].split("\n")
        k = next(j for j, l in enumerate(el) if 'object is "op:FILE-TRUNCATE"' in l and '"target":"param:length"' in l and '"declare-input"' in l)
        early5 = "\n".join(el[:k - 1] + el[k + 1:])
        c = checks(STATE["table"], early5)
        self.assertTrue(c[2] and "op:FILE-TRUNCATE" in c[2][0], c[2])

    def test_plant_6_a_row_for_the_grants_kind_reds(self):
        row = ('# R1216 | ids A139 A141 | op:GRANT kind | place: a row beside the operation\'s row | treatment: TEMPLATE-CONSTANT-PARAMETER | ruling: :8307 | PLANTED\n'
               'R1216 IF action is CREATE-OP AND object is "op:GRANT" THEN INSERT AFTER row WITH {"actor":"@actor","action":"parameter","object":"@object","target":"param:kind","rule_cited":"@rule_cited","payload":{"value":"label:kind:grant"}}')
        c = checks(STATE["table"].rstrip("\n") + "\n" + row + "\n")
        self.assertTrue(c[0] and "nothing owes" in c[0][0], c[0])

    def test_plant_7_the_params_line_over_a_seventh_operation_is_not_the_plans_line(self):
        ln = next(l for l in STATE["plan"]["lines"] if l["kind"] == "DROP" and l["key"] == "params")
        changed = STATE["table"].replace(ln["text"], ln["text"].replace('"op:COMMS-SEND";', '"op:COMMS-SEND";"op:COMMS-OPEN";'))
        self.assertNotEqual(changed, STATE["table"])
        probs = TG.check_templates_table_text(changed, STATE["plan"], STATE["app_rows"])
        self.assertTrue(any("R1215 differs from the plan's text" in p for p in probs), probs)

    def test_the_copy_words_are_born_as_labels_before_their_landing_rows(self):          # NOTE[SW6E-P5E] the lay held each copy row ('a word with no birth row'); the value is a label named lands-in:<field> (the one reader reads it as the field), a thing with no type and no class
        plan = STATE["plan"]
        self.assertEqual([cw["name"] for cw in plan["copy_words"]], ["lands-in:" + COPY_ONES[o][0] for o in ("op:AMEND-BUDGET", "op:DICT-ENTRY", "op:CREATE-SPACE")], "the labels are named lands-in:<the field of the pack's own copy template>, in pack order")
        doc = cdoc()
        rows = rows_of(doc)
        for op, (word, inp) in COPY_ONES.items():
            word = "lands-in:" + word
            births = [k for k, r in enumerate(rows) if r["action"] == "found-name" and r["object"] == word]
            self.assertEqual(len(births), 1, word)
            self.assertEqual(sorted(rows[births[0]].keys()), ["action", "actor", "object", "rule_cited"], "a label's birth row holds its name and nothing else")
            land = next(k for k, r in enumerate(rows) if r["action"] == "parameter" and r["object"] == op and r.get("target") == "param:copied_to")
            self.assertLess(births[0], land)
            self.assertEqual(rows[land]["payload"], {"on": "param:" + inp, "value": word})
        self.assertEqual(direct(doc)[1], [], "the names check is green with the labels")

    def test_direct_plant_a_copy_word_unborn_or_born_twice_or_typed_or_late_reds_the_names_check(self):          # NOTE[SW6E-P5E]
        for fault, expect in (("drop", "has no birth row"), ("twice", "is born 2 times"), ("typed", "is born with a type"), ("late", "after its first use")):
            doc = cdoc()
            done = False
            for step in doc["steps"]:
                recs = step["records"]
                k = next((j for j, r in enumerate(recs) if r["action"] == "found-name" and r["object"] == "lands-in:term_key"), None)
                if k is None:
                    continue
                if fault == "drop":
                    del recs[k]
                elif fault == "twice":
                    recs.insert(k, copy.deepcopy(recs[k]))
                elif fault == "typed":
                    recs[k]["payload"] = {"type": "reference"}
                else:
                    row = recs.pop(k)
                    j = next(j for j, r in enumerate(recs) if r["action"] == "parameter" and r["object"] == "op:DICT-ENTRY" and r.get("target") == "param:copied_to")
                    recs.insert(j + 1, row)
                done = True
                break
            self.assertTrue(done, fault)
            self.assertTrue(any(expect in p for p in direct(doc)[1]), (fault, direct(doc)[1][:3]))

    def test_direct_plant_a_parameter_row_removed(self):
        doc = cdoc()
        g = block(doc, "op:TICK")
        victim = next(r for r in g["after"] if r.get("target") == "param:source")
        for step in doc["steps"]:
            step["records"] = [r for r in step["records"] if r is not victim]
        self.assertTrue(any("source = clock has 0 parameter rows" in p for p in direct(doc)[0]))

    def test_direct_plant_a_parameter_row_doubled(self):
        doc = cdoc()
        for step in doc["steps"]:
            recs = step["records"]
            k = next((j for j, r in enumerate(recs) if r["action"] == "parameter" and r["object"] == "op:TICK" and r.get("target") == "param:source"), None)
            if k is not None:
                recs.insert(k, copy.deepcopy(recs[k]))
                break
        self.assertTrue(any("has 2 parameter rows" in p for p in direct(doc)[0]))

    def test_direct_plant_the_derivation_put_back_where_every_field_has_its_account(self):
        doc = cdoc()
        op_row(doc, "op:TICK")["payload"]["definition"]["payload_derive"] = {"kind": {"tpl": "input"}}
        self.assertTrue(any("still in the payload" in p for p in direct(doc)[0]))

    def test_direct_plant_a_listed_field_lost_from_the_path(self):
        doc = cdoc()
        del op_row(doc, "op:AMEND-BUDGET")["payload"]["definition"]["payload_derive"]["policy_key"]
        self.assertTrue(any("must hold exactly the listed fields" in p for p in direct(doc)[0]))

    def test_direct_plant_the_accounted_copy_left_in_the_path(self):
        doc = cdoc()
        op_row(doc, "op:AMEND-BUDGET")["payload"]["definition"]["payload_derive"]["value"] = {"copy": "ceiling"}
        self.assertTrue(any("must hold exactly the listed fields" in p for p in direct(doc)[0]))

    def test_direct_plant_a_row_on_an_operation_with_no_derivation(self):
        doc = cdoc()
        row = {"actor": "a", "action": "parameter", "object": "op:CREATE-RULE", "target": "param:kind", "rule_cited": "R", "payload": {"value": "label:kind:session"}}
        g = block(doc, "op:CREATE-RULE")
        for step in doc["steps"]:
            recs = step["records"]
            k = next((j for j, r in enumerate(recs) if r is g["row"]), None)
            if k is not None:
                recs.insert(k + 1, row)
                break
        self.assertTrue(any("carries no derivation" in p for p in direct(doc)[0]))

    def test_direct_plant_params_put_back_on_one_of_the_six(self):
        doc = cdoc()
        op_row(doc, "op:SEAL-SECRET")["payload"]["definition"]["params"] = {"name": "required", "value": "required"}
        self.assertTrue(any("still in the payload" in p for p in direct(doc)[2]))

    def test_direct_plant_params_still_on_a_seventh_operation_in_the_combined_run(self):
        doc = cdoc()
        op_row(doc, "op:COMMS-OPEN")["payload"]["definition"]["params"] = {"a": "required"}
        self.assertTrue(any("op:COMMS-OPEN: carries definition.params" in p for p in direct(doc)[2]))

    def test_direct_plant_an_optional_row_missing_or_extra_or_a_landing_changed_for_a_params_entry(self):
        doc = cdoc()
        g = block(doc, "op:FILE-WRITE")
        victim = next(r for r in g["after"] if r.get("target") == "param:optional" and r["payload"]["on"] == "param:inode")
        for step in doc["steps"]:
            step["records"] = [r for r in step["records"] if r is not victim]
        self.assertTrue(any("inode is optional and has 0 optional rows" in p for p in direct(doc)[2]))
        doc = cdoc()
        g = block(doc, "op:COMMS-SEND")
        next(r for r in g["after"] if r.get("target") == "param:message")["payload"]["lands_in"] = "object"
        self.assertTrue(any("message lands in 'object'" in p for p in direct(doc)[2]))
        doc = cdoc()
        g = block(doc, "op:FILE-TRUNCATE")
        for r in g["after"]:
            if r.get("target") == "param:path":
                r["target"] = "param:pathx"
        self.assertTrue(any("path has 0 declaration rows" in p for p in direct(doc)[2]))

    def test_direct_plant_a_declaration_doubled_for_a_params_entry(self):
        doc = cdoc()
        g = block(doc, "op:SEAL-SECRET")
        victim = next(r for r in g["after"] if r.get("target") == "param:name")
        for step in doc["steps"]:
            recs = step["records"]
            k = next((j for j, r in enumerate(recs) if r is victim), None)
            if k is not None:
                recs.insert(k, copy.deepcopy(victim))
                break
        self.assertTrue(any("declaration rows for" in p for p in direct(doc)[2]))

    def test_direct_plant_a_wrong_label_value_on_a_row(self):
        doc = cdoc()
        g = block(doc, "op:RECEIPT")
        next(r for r in g["after"] if r.get("target") == "param:record_class")["payload"]["value"] = "label:record_class:INPUT"
        self.assertTrue(any("comes back as" in p for p in direct(doc)[0]))

    def test_direct_plant_a_row_of_this_part_moved_to_another_operation(self):
        doc = cdoc()
        g = block(doc, "op:RECEIPT")
        victim = next(r for r in g["after"] if r.get("target") == "param:record_class")
        for step in doc["steps"]:
            step["records"] = [r for r in step["records"] if r is not victim]
        h = block(doc, "op:VIEW-SERVICE")
        for step in doc["steps"]:
            recs = step["records"]
            k = next((j for j, r in enumerate(recs) if r is h["row"]), None)
            if k is not None:
                recs.insert(k + 1, victim)
                break
        probs = direct(doc)[0]
        self.assertTrue(any("op:RECEIPT" in p for p in probs) and any("op:VIEW-SERVICE" in p for p in probs), probs)


class TestV7TheCombinedRun(unittest.TestCase):
    def setUp(self):
        self.doc = STATE["doc"]
        self.out = STATE["c1"][2]
        self.trail = STATE["c1"][1]
        self.earlier = STATE["earlier"][2]

    def test_the_earlier_output_is_part_fours_recorded_combined_pack(self):
        self.assertEqual(sha(os.path.join(STATE["dir"], "earlier", "pack-out.json")), T6_COMBINED_PACK_SHA)
        self.assertEqual(len(rows_of(self.earlier)), 1390)

    def test_rows_276_in_1490_out_100_inserted_by_this_part(self):
        s = self.trail[0]
        self.assertEqual((s["rows_in"], s["rows_out"], s["rows_inserted"]), (ROWS_IN, COMBINED_OUT, EARLIER_ROWS + INSERTED))
        self.assertEqual((s["rows_cut"], s["rows_folded"], s["steps_left_empty"], s["dead_lines"], s["inert_lines"]), (0, 0, 0, [], []))

    def test_two_runs_are_byte_equal_and_the_hash_is_the_typed_one(self):
        for f in ("pack-out.json", "trail.jsonl"):
            self.assertEqual(read(os.path.join(STATE["cout1"], f)), read(os.path.join(STATE["cout2"], f)))
        self.assertEqual(sha(os.path.join(STATE["cout1"], "pack-out.json")), COMBINED_PACK_SHA)

    def test_every_check_is_green_combined(self):
        checks_, counts, per_op, born = TG.verify_templates_run(self.doc, self.earlier, self.out, self.trail, STATE["plan"], (True, "equal"), (True, PACK_SHA), EARLIER_ROWS, True)
        for name, ok, detail in checks_:
            self.assertTrue(ok, (name, detail))
        self.assertEqual((len(per_op), len(born[0]), born[1], len(born[2])), (34, 7, ["param:polarity"], 37))

    def test_the_oracle_and_the_inverse_agree_combined(self):
        self.assertEqual(TG.templates_oracle(self.earlier, STATE["plan"]), self.out)
        self.assertEqual(TG.restore_before_templates(self.out, self.doc, STATE["plan"]), self.earlier)

    def test_the_rows_beside_present_credential_by_hand(self):
        g = block(self.out, "op:PRESENT-CREDENTIAL")
        got = [(r["action"], r.get("target"), r.get("payload")) for r in g["after"]]
        self.assertEqual(got, [("declare-input", "param:handout_seq", {"lands_in": "content"}), ("declare-input", "param:name", {"lands_in": "content"}), ("CREATE-RELATIONSHIP", "class:owner", {"geometry": "IN"}),
                               ("declare-input", "param:candidate", {"lands_in": "content"}), ("parameter", "param:kind", {"value": "label:kind:crossing-credential"}),
                               ("parameter", "param:record_class", {"value": "label:record_class:DECISION"})])
        self.assertEqual(sorted(g["row"]["payload"]["definition"]), ["cell", "description", "law_cited", "object_derive"])

    def test_the_rows_beside_amend_budget_by_hand(self):
        g = block(self.out, "op:AMEND-BUDGET")
        got = [(r["action"], r.get("target"), r.get("payload")) for r in g["after"]]
        self.assertEqual(got, [("declare-input", "param:holder", {"lands_in": "object"}), ("declare-input", "param:ceiling", {"lands_in": "content"}), ("declare-input", "param:occurrence_time", {"lands_in": "occurrence_time"}),
                               ("parameter", "param:optional", {"on": "param:occurrence_time", "value": "yes"}), ("parameter", "param:occurrence_time_param.when_absent", {"value": "default"}),
                               ("CREATE-RELATIONSHIP", "class:owner", {"geometry": "IN"}), ("parameter", "param:copied_to", {"on": "param:ceiling", "value": "lands-in:value"})])
        self.assertEqual(g["row"]["payload"]["definition"]["payload_derive"], {"rule_id": {"tpl": "law:mem-budget:{holder}"}, "policy_key": {"tpl": "budget:{holder}"}})

    def test_the_landing_rows_of_the_other_two_copies_by_hand(self):
        for o, field, inp in (("op:DICT-ENTRY", "term_key", "term"), ("op:CREATE-SPACE", "space", "parent")):
            g = block(self.out, o)
            mine = [r for r in g["after"] if r.get("target") == "param:copied_to"]
            self.assertEqual([r["payload"] for r in mine], [{"on": "param:" + inp, "value": "lands-in:" + field}], o)
            decl = [r for r in g["after"] if r["action"] == "declare-input" and r.get("target") == "param:" + inp]
            self.assertEqual(len(decl), 1)

    def test_tick_gets_three_rows_and_the_session_pair_get_three_each(self):
        t = [(r.get("target"), r["payload"]["value"]) for r in block(self.out, "op:TICK")["after"] if r.get("target") in ("param:kind", "param:arrival_kind", "param:source")]
        self.assertEqual(t, [("param:kind", "label:kind:input"), ("param:arrival_kind", "label:arrival_kind:timer-tick"), ("param:source", "label:source:clock")])
        for o, ev in (("op:SESSION-OPEN", "open"), ("op:SESSION-CLOSE", "close")):
            s = [(r.get("target"), r["payload"]["value"]) for r in block(self.out, o)["after"] if r.get("target") in ("param:kind", "param:event", "param:record_class")]
            self.assertEqual(s, [("param:kind", "label:kind:session"), ("param:event", "label:event:" + ev), ("param:record_class", "label:record_class:DECISION")])

    def test_the_kind_label_a_constant_refers_to_is_born_once_and_before_first_use(self):
        recs = rows_of(self.out)
        for lab in ("label:kind:crossing-credential", "label:record_class:DECISION", "label:kind:session", "label:polarity:+"):
            b = [k for k, r in enumerate(recs) if r["action"] == "found-name" and r["object"] == lab]
            u = [k for k, r in enumerate(recs) if r["action"] == "parameter" and r.get("payload", {}).get("value") == lab]
            self.assertEqual(len(b), 1, lab)
            self.assertTrue(u and b[0] < min(u), lab)

    def test_the_grant_gets_no_row_and_polarity_is_used_by_the_obligation_alone(self):
        self.assertEqual(block(self.out, "op:GRANT")["after"][-1]["action"] in ("declare-input", "parameter", "CREATE-RELATIONSHIP", "declare-check", "found-blob"), True)
        self.assertFalse([r for r in block(self.out, "op:GRANT")["after"] if r.get("target") in ("param:kind", "param:polarity")])
        pol = [r for r in rows_of(self.out) if r["action"] == "parameter" and r.get("target") == "param:polarity"]
        self.assertEqual([(r["object"], r["payload"]["value"]) for r in pol], [("op:CREATE-OBLIGATION", "label:polarity:+")])

    def test_the_brief_delta_no_operation_of_the_99_carries_params_and_the_entries_have_rows(self):
        self.assertEqual([r["object"] for r in ops_of(self.out) if "params" in r["payload"]["definition"]], [])
        n, probs = TG.params_findings(self.doc, self.out, True)
        self.assertEqual((n, probs), (20, []))
        for o in SIX:
            g = block(self.out, o)
            self.assertEqual(len([r for r in g["after"] if r["action"] == "declare-input"]), PARAMS_ENTRIES[o], o)

    def test_the_seven_optional_entries_of_the_six_have_their_optional_rows(self):
        got = []
        for o in SIX:
            for r in block(self.out, o)["after"]:
                if r.get("target") == "param:optional":
                    got.append((o, r["payload"]["on"]))
        self.assertEqual(got, [("op:FILE-WRITE", "param:inode"), ("op:FILE-WRITE", "param:coalesced_events"), ("op:FILE-WRITE", "param:coalescing_policy"), ("op:FILE-WRITE", "param:provenance"),
                               ("op:FILE-TRUNCATE", "param:inode"), ("op:FILE-TRUNCATE", "param:length"), ("op:FILE-TRUNCATE", "param:provenance")])

    def test_the_earlier_rows_other_than_the_derivation_and_params_are_untouched(self):
        for old in ops_of(self.earlier):
            new = op_row(self.out, old["object"])
            a, b = copy.deepcopy(old), copy.deepcopy(new)
            for d in (a, b):
                d["payload"]["definition"].pop("payload_derive", None)
                d["payload"]["definition"].pop("params", None)
            self.assertEqual(a, b, old["object"])

    def test_the_checker_reds_if_an_earlier_part_left_params_on_one_operation_it_does_not_name(self):
        doc = cdoc()
        op_row(doc, "op:HANDOVER")["payload"]["definition"]["params"] = {}
        self.assertTrue(any("op:HANDOVER: carries definition.params" in p for p in direct(doc)[2]))


class TestV8TheLaw(unittest.TestCase):
    def test_the_tool_refuses_a_pack_or_output_under_src(self):
        rc, out = run_cli(*cli_args(os.path.join(REPO, "src", "x.json"), None, "--check", "--templates"))
        self.assertEqual(rc, 2)
        self.assertIn("under src/", out)
        rc, out = run_cli(*cli_args(STATE["copy"], os.path.join(REPO, "src", "scratch-out"), "--templates"))
        self.assertEqual(rc, 2)
        self.assertIn("under src/", out)

    def test_two_parts_together_refuse(self):
        rc, out = run_cli(*cli_args(STATE["copy"], None, "--check", "--templates", "--blobs"))
        self.assertEqual(rc, 2)
        self.assertIn("run one at a time", out)

    def test_check_writes_nothing_and_prints_the_green_table_check(self):
        d = scratch_dir()
        out = os.path.join(d, "never")
        rc, text = run_cli(*cli_args(STATE["copy"], out, "--check", "--templates"))
        self.assertEqual(rc, 3, text[-400:])
        self.assertFalse(os.path.exists(out))
        self.assertIn("MECE and reasoning check: green (103 lines)", text)
        self.assertIn("part five over the 99 operation rows: 103 lines (R1113 to R1215)", text)

    def test_run_together_with_check_refuses(self):
        rc, text = run_cli(*cli_args(STATE["copy"], scratch_dir(), "--check", "--templates", "--run"))
        self.assertEqual(rc, 2)
        self.assertIn("does not go with --check", text)

    def test_the_command_end_to_end_writes_the_files_and_exits_green_with_listed_fields(self):
        d = os.path.join(scratch_dir(), "final")
        rc, text = run_cli(*cli_args(STATE["copy"], d, "--templates", "--run"))
        self.assertEqual(rc, 3, text[-600:])
        for f in ("TABLE.txt", "TEMPLATE-PLAN.txt", "TEMPLATE-LEDGER.txt", "RUN-REPORT.txt", "ALONE-TABLE.txt", "COMBINED-TABLE.txt"):
            self.assertTrue(os.path.exists(os.path.join(d, f)), f)
        self.assertEqual([l for l in read(os.path.join(d, "TABLE.txt")).decode("utf-8").split("\n") if l.startswith("R")], [l for l in STATE["table"].split("\n") if l.startswith("R")])
        self.assertEqual(text.count("\nPASS "), 28)
        self.assertNotIn("\nRED ", text)
        self.assertEqual(sha(os.path.join(d, "run1", "pack-out.json")), COMBINED_PACK_SHA)
        self.assertEqual(sha(os.path.join(d, "alone1", "pack-out.json")), ALONE_PACK_SHA)
        self.assertEqual(sha(STATE["copy"]), PACK_SHA)

    def test_the_command_refuses_when_part_twos_params_exception_is_not_the_six(self):
        import contextlib
        import io
        tg = load_tool()
        tg.PARAMS_SIX = tg.PARAMS_SIX[:-1]
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            rc = tg.main(cli_args(STATE["copy"], None, "--check", "--templates"))
        self.assertEqual(rc, 2)
        self.assertIn("part two's params exception is", buf.getvalue())

    def test_the_real_pack_is_byte_equal_at_the_end(self):
        self.assertEqual(sha(PACK), PACK_SHA)


if __name__ == "__main__":
    unittest.main()
