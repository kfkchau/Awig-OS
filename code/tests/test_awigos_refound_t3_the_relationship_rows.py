# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: engine-tests · OS-architecture vocabulary (a script that takes the payload fields that are one end of a link and writes
# for each a relationship row beside its creating row and a drop of the field, each line with its reasoning beside it, and proves over a scratch copy of the founding pack that every
# carrying row got exactly its link and left the field). HOST ONLY: scratch copies, no guest, no boot, no lock. NON-GOAL: no offensive capability. Full declaration: SCOPE-STATEMENT.md.
"""AWIG-REFOUND-T3 - THE TABLE WRITES A RELATIONSHIP ROW FOR EACH PAYLOAD FIELD THAT IS ONE END OF A LINK, AND A SCRATCH RUN SHOWS NO LINK IS LOST: tools/refound/table_gen.py --links.
(plan sha256 1e413b5c58a3f28d92d4496b12a8dfb705573e7b37184177dbdab6763d63ca67, 44 lines. The binding read for tests/suite_classes.py is the tool's path: tools/refound/table_gen.py.)

HOST ONLY. The real pack (src/awigos/founding/founding-pack.json) is only COPIED, once, into a scratch folder this module makes and removes by its explicit path; every run is over the copy.
Every expected value is typed by hand from the unit's A0 census and A2 runs (taken by command before this module was written), never read back from the tool (rule 16).

  V0  static: the tool source holds no path of the plans folder, carries the provenance header, carries none of the working words; this module carries no old estate name.
  V1  THE EIGHT: eight link fields with their Appendix A ids; the appendix agrees (action, field, the pack count) and a changed row refuses; the first half's 41 tests are T2's own module.
  V2  THE CENSUS: rows carrying each field, the class of every value (born, unborn, prose), the unborn names, the parents of the views born by EARLIER rows; 6 fields lined, 2 held.
  V3  THE TABLE: twelve lines R016 to R027, each preceded by its reasoning comment; the typed texts; the table's own check is green and red for PLANT 3 (a ninth field, and a first-half id),
      PLANT 4 (a comment removed), a line for a held field, two inserts for one field.
  V4  CONSERVATION AT GENERATION: both lines of a field hold on exactly the rows that carry it; a value that names no thing keeps its row out of the line (the stop-a mechanism, driven on a crafted pack).
  V5  THE SCRATCH RUN: 276 rows in, 324 out, 48 link rows, the output equals an oracle written without the translator and the inverse gives the first half's output back; the typed link rows;
      the trail; two runs byte-equal; PLANT 1 (a drop without its insert) and PLANT 2 (an insert whose target is another field) each red the link check; the control is green.
  V6  THE TRANSLATOR AS BUILT: a detail cannot be glued to a copied target; the presence condition `has` selects the carrying rows; no link row carries a list or a time.
  V7  THE LAW: the tool refuses a pack or an output folder under src/ and writes nothing; --check writes nothing; the real pack is byte-equal at the end.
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
T2_TABLE_SHA = "b8bbd7e35082ee78e46ce5892e6e18298c02507c785844412c44de57c8f7b5bc"        # T2's evidence TABLE.txt
T2_OUT_SHA = "61899af6dc1f46c8c623ac1451ac526b425919d7a72f81dcb443416c75ce93de"          # T2's output pack (its close)
TABLE_SHA = "ade5b6c2ff5b88d39a419ed8017649779435be0f38f2286afed6c303b25684ea"           # the part-one TABLE.txt the command writes (header lines included)
COMBINED_TABLE_SHA = "6bf558041090f7ff61eda475c1547760590e800bcf26069e6479d9dd05820898"  # the first half's table, a blank line, the part-one table
OUT_SHA = "41f318b3185cebcc1686abb1dd209302eeba651a0b31c8f0c90af0ee56ddadeb"             # the output pack of the scratch run (the comments do not enter it)
TRAIL_SHA = "f92da05183d227ebdd4ba736c97edcc9fa456fb9323a4b210c3a132011e2a777"           # the trail (its summary holds the table's sha256)
# id, action, field: (rows carrying, rows of the action)
EIGHT = [("A001", "CREATE-ACTOR", "actor_class", 2, 2), ("A003", "CREATE-ACTOR", "role", 2, 2), ("A004", "CREATE-INFO", "amends", 2, 31), ("A010", "CREATE-INFO", "composed_from", 1, 31),
         ("A235", "CREATE-TUNNEL", "permitted", 1, 1), ("A236", "CREATE-TUNNEL", "sender", 1, 1), ("A238", "CREATE-VIEW", "bind", 19, 42), ("A240", "CREATE-VIEW", "derive.from", 23, 42)]
HELD = ["amends", "composed_from"]
LINED = ["actor_class", "role", "permitted", "sender", "bind", "derive.from"]
LINE_IDS = {"actor_class": ("R016", "R017"), "role": ("R018", "R019"), "permitted": ("R020", "R021"), "sender": ("R022", "R023"), "bind": ("R024", "R025"), "derive.from": ("R026", "R027")}
UNBORN = {"actor_class": ["human", "system"], "role": ["governed-execution", "root-instruction-authority"], "permitted": ["instruction information"],
          "bind": sorted(["active_rules", "actors", "resources", "permissions", "relationships", "op_definitions", "view_definitions", "rule_changing_acts", "acts_under_rules", "rules",
                          "old_rules", "items", "active_items", "static_composite", "old_items", "old_relationships"])}
PARENTS = ["1.1", "1.2", "2.1", "2.2", "3.2", "4", "4.1", "4.2"]                       # the eight distinct parents the 23 derive.from values name
ROWS_IN, ROWS_OUT, LINKS, TRAIL_RECORDS = 276, 324, 48, 703
TYPED_LINES = {
    "R016": 'R016 IF action is CREATE-ACTOR AND payload has actor_class THEN INSERT AFTER row WITH {"actor":"@actor","action":"CREATE-RELATIONSHIP","object":"@object","target":"@payload.actor_class","rule_cited":"@rule_cited","payload":{"geometry":"IN"}}',
    "R017": "R017 IF action is CREATE-ACTOR AND payload has actor_class THEN DROP payload.actor_class",
    "R019": "R019 IF action is CREATE-ACTOR AND payload has role THEN DROP payload.role",
    "R021": "R021 IF action is CREATE-TUNNEL AND payload has permitted THEN DROP payload.permitted",
    "R022": 'R022 IF action is CREATE-TUNNEL AND payload has sender THEN INSERT AFTER row WITH {"actor":"@actor","action":"CREATE-RELATIONSHIP","object":"@payload.sender","target":"@object","rule_cited":"@rule_cited","payload":{"geometry":"IN"}}',
    "R025": "R025 IF action is CREATE-VIEW AND payload has bind THEN DROP payload.bind",
    "R026": 'R026 IF action is CREATE-VIEW AND payload.derive has from THEN INSERT AFTER row WITH {"actor":"@actor","action":"CREATE-RELATIONSHIP","object":"@object","target":"@payload.derive.from","rule_cited":"@rule_cited","payload":{"geometry":"IN"}}',
    "R027": "R027 IF action is CREATE-VIEW AND payload.derive has from THEN DROP payload.derive.from",
}
REL = {"actor": "PC_RUNTIME", "action": "CREATE-RELATIONSHIP", "payload": {"geometry": "IN"}}

SCRATCH = []
_N = itertools.count(1)


def scratch_dir():
    d = tempfile.mkdtemp(prefix="awigos-t3-test-")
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
    spec = importlib.util.spec_from_file_location("t3_table_gen_under_test_%d" % next(_N), TOOL)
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
    res = T.papers.build(Q4, PATHS, Q3, OVERRIDES, 359, 737)
    app_rows, app_counts = T.read_appendix(APPENDIX)
    t2_entries = T.make_plan(doc, T.first_half(res, app_rows, app_counts))
    t2_table = T.render_table(t2_entries, T.first_half_head(t2_entries, PACK_SHA))
    entries = T.link_plan(doc, app_rows, 1 + sum(1 for e in t2_entries if e["status"] == "LINED"))
    table = T.render_links_table(entries, ["x"])
    t2_path = os.path.join(d, "FIRST.txt")
    both_path = os.path.join(d, "BOTH.txt")
    write(t2_path, t2_table)
    write(both_path, t2_table + "\n" + table)
    t2_run = T.run_scratch(copy_path, t2_path, PATHS, os.path.join(d, "run-first"))
    r1 = T.run_scratch(copy_path, both_path, PATHS, os.path.join(d, "run1"))
    r2 = T.run_scratch(copy_path, both_path, PATHS, os.path.join(d, "run2"))
    STATE.update(dir=d, copy=copy_path, doc=doc, app_rows=app_rows, app_counts=app_counts, t2_entries=t2_entries, t2_table=t2_table, entries=entries, table=table, both_path=both_path,
                 t2_run=t2_run, r1=r1, r2=r2, out1=os.path.join(d, "run1"), out2=os.path.join(d, "run2"), t2_out=os.path.join(d, "run-first"))


def entry(field):
    return next(e for e in STATE["entries"] if e["spec"].field == field)


def run_cli(*args):
    r = subprocess.run([sys.executable, "-I", TOOL] + list(args), capture_output=True, text=True, cwd=REPO, env=dict(os.environ, PYTHONDONTWRITEBYTECODE="1"))
    return r.returncode, r.stdout + r.stderr


def cli_args(pack, out=None, *extra):
    a = ["--pack", pack, "--q4", Q4, "--paths", PATHS, "--q3", Q3, "--overrides", OVERRIDES, "--appendix", APPENDIX, "--inventory", PATHS]
    if out:
        a += ["--out", out]
    return a + list(extra)


def run_table(text, pack=None):
    """Run the first half's table plus the given part-one text over the scratch copy (or a crafted pack). -> (translate text, trail, output doc)."""
    d = scratch_dir()
    p = os.path.join(d, "table.txt")
    write(p, STATE["t2_table"] + "\n" + text)
    return T.run_scratch(pack or STATE["copy"], p, PATHS, os.path.join(d, "out"))


def rows_of(doc):
    return T.all_rows(doc)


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

    def test_the_first_half_is_reproduced_byte_for_byte(self):
        self.assertEqual(hashlib.sha256(STATE["t2_table"].encode("utf-8")).hexdigest(), T2_TABLE_SHA)
        self.assertEqual(sha(os.path.join(STATE["t2_out"], "pack-out.json")), T2_OUT_SHA)


class TestV1TheEight(unittest.TestCase):
    def test_eight_fields_with_their_ids_and_the_appendix_agrees(self):
        specs = T.LINK_SPECS
        self.assertEqual(len(specs), 8)
        self.assertEqual([(s.ids[0][0], s.action, s.field) for s in specs], [(a, b, c) for a, b, c, _n, _m in EIGHT])
        self.assertEqual([x[0] for x in specs[3].ids], ["A010", "A011"])
        for aid, action, field, n, of in EIGHT:
            a = STATE["app_rows"][aid]
            self.assertEqual((a[2], a[3]), (action, field if aid != "A010" else "composed_from"))
            self.assertEqual(a[5], "%d/%d" % (n, of))

    def test_the_appendix_prints_stays_for_four_of_them_and_the_comment_records_the_conflict(self):
        stays = [e["spec"].field for e in STATE["entries"] if e["label"] != T.LINK_LABEL]
        self.assertEqual(sorted(stays), sorted(["actor_class", "role", "permitted", "bind"]))
        text = STATE["table"]
        for field in stays:
            c = [ln for ln in text.split("\n") if ln.startswith("# R") and " payload.%s " % field in ln and "LINK-INSERT" in ln][0]
            self.assertIn("appendix prints: stays in the payload - CONFLICT", c)
        c = [ln for ln in text.split("\n") if ln.startswith("# R022 ")][0]
        self.assertIn("appendix prints: becomes a row linking two things", c)
        self.assertNotIn("CONFLICT", c)

    def _bad_appendix(self, old, new):
        text = read(APPENDIX).decode("utf-8")
        self.assertEqual(text.count(old), 1)
        d = scratch_dir()
        p = os.path.join(d, "appendix-bad.md")
        write(p, text.replace(old, new))
        rows, _counts = T.read_appendix(p)
        return rows

    def test_a_changed_appendix_field_refuses(self):
        row = [ln for ln in read(APPENDIX).decode("utf-8").split("\n") if ln.startswith("| A236 |")][0]
        rows = self._bad_appendix(row, row.replace("| sender |", "| senders |", 1))
        with self.assertRaises(T.Refusal) as cm:
            T.link_plan(STATE["doc"], rows, 16)
        self.assertIn("A236", str(cm.exception))

    def test_a_changed_appendix_pack_count_refuses(self):
        row = [ln for ln in read(APPENDIX).decode("utf-8").split("\n") if ln.startswith("| A238 |")][0]
        rows = self._bad_appendix(row, row.replace("| 19/42 |", "| 20/42 |", 1))
        with self.assertRaises(T.Refusal) as cm:
            T.link_plan(STATE["doc"], rows, 16)
        self.assertIn("A238", str(cm.exception))

    def test_a_pack_that_already_holds_relationship_rows_refuses(self):
        doc = copy.deepcopy(STATE["doc"])
        doc["steps"][0]["records"].append(dict(REL, object="x", target="y", rule_cited="R"))
        with self.assertRaises(T.Refusal):
            T.link_plan(doc, STATE["app_rows"], 16)


class TestV2TheCensus(unittest.TestCase):
    def test_rows_carrying_each_field_and_the_partition_six_lined_two_held(self):
        for aid, action, field, n, of in EIGHT:
            e = entry(field)
            self.assertEqual((len(e["carrying"]), e["rows_action"]), (n, of), field)
        self.assertEqual(sorted(e["spec"].field for e in STATE["entries"] if e["status"] == "LINED"), sorted(LINED))
        self.assertEqual(sorted(e["spec"].field for e in STATE["entries"] if e["status"] == "HELD"), sorted(HELD))
        self.assertEqual(sum(len(e["accepted"]) for e in STATE["entries"]), LINKS)

    def test_the_class_of_every_value(self):
        classes = dict((e["spec"].field, T_class(e)) for e in STATE["entries"])
        self.assertEqual(classes["actor_class"], {"UNBORN": 2})
        self.assertEqual(classes["role"], {"UNBORN": 2})
        self.assertEqual(classes["permitted"], {"UNBORN": 1})
        self.assertEqual(classes["sender"], {"BORN": 1})
        self.assertEqual(classes["bind"], {"UNBORN": 19})
        self.assertEqual(classes["derive.from"], {"BORN": 23})
        self.assertEqual(classes["amends"], {"PROSE": 2})
        self.assertEqual(classes["composed_from"], {"PROSE": 1})

    def test_the_values_by_hand(self):
        rows = rows_of(STATE["doc"])
        for field, names in UNBORN.items():
            e = entry(field)
            got = sorted(set(T.rule_table.get(rows[i], e["spec"].path) for i in e["carrying"]))
            self.assertEqual(got, names, field)
        self.assertEqual(sorted(set(T.rule_table.get(rows[i], entry("derive.from")["spec"].path) for i in entry("derive.from")["carrying"])), PARENTS)
        self.assertEqual([T.rule_table.get(rows[i], entry("sender")["spec"].path) for i in entry("sender")["carrying"]], ["owner"])

    def test_every_parent_view_is_born_by_an_earlier_row(self):
        rows = rows_of(STATE["doc"])
        e = entry("derive.from")
        for i in e["carrying"]:
            parent = "view:" + T.rule_table.get(rows[i], e["spec"].path)
            first = next(k for k, r in enumerate(rows) if r["object"] == parent)
            self.assertLess(first, i, rows[i]["object"])
            self.assertEqual(e["verdicts"][i], ("BORN", parent))

    def test_the_two_held_fields_hold_prose_and_a_container(self):
        rows = rows_of(STATE["doc"])
        for i in entry("amends")["carrying"]:
            v = rows[i]["payload"]["amends"]
            self.assertIsInstance(v, str)
            self.assertGreater(len(v), 100)
            self.assertIsNone(T.NAME_RE.match(v))
        v = rows[entry("composed_from")["carrying"][0]]["payload"]["composed_from"]
        self.assertEqual(sorted(v), ["pack:actor-classes", "system"])


def T_class(e):
    c = {}
    for i in e["carrying"]:
        c[e["verdicts"][i][0]] = c.get(e["verdicts"][i][0], 0) + 1
    return c


class TestV3TheTable(unittest.TestCase):
    def table_lines(self):
        return [ln for ln in STATE["table"].split("\n") if ln and not ln.startswith("#")]

    def check(self, text):
        return T.check_links_table_text(text, STATE["entries"], STATE["app_rows"])

    def test_twelve_lines_r016_to_r027_in_order(self):
        lines = self.table_lines()
        self.assertEqual([ln.split(" ", 1)[0] for ln in lines], ["R%03d" % i for i in range(16, 28)])
        by_id = dict((ln.split(" ", 1)[0], ln) for ln in lines)
        for lid, text in TYPED_LINES.items():
            self.assertEqual(by_id[lid], text, lid)
        for field, (i, d) in LINE_IDS.items():
            self.assertIn("THEN INSERT AFTER row WITH ", by_id[i])
            self.assertTrue(by_id[d].endswith(" THEN DROP payload.%s" % field), d)

    def test_every_line_has_its_reasoning_comment_directly_before_it(self):
        raw = STATE["table"].split("\n")
        n = 0
        for i, ln in enumerate(raw):
            if re.match(r"R\d{3} IF ", ln):
                n += 1
                lid = ln.split(" ", 1)[0]
                self.assertTrue(raw[i - 1].startswith("# %s | ids A" % lid), lid)
                for part in ("| place: ", "| treatment: LINK-", "| ruling: :81", "| rows: "):
                    self.assertIn(part, raw[i - 1], lid)
        self.assertEqual(n, 12)
        ins = [ln for ln in raw if ln.startswith("# R024 ")][0]
        self.assertIn("geometry IN INTERIM", ins)
        self.assertIn("no time, no zone", ins)
        self.assertIn("values: UNBORN 19", ins)

    def test_the_table_check_is_green_on_the_real_table(self):
        self.assertEqual(self.check(STATE["table"]), [])

    def test_no_line_is_written_for_a_held_field(self):
        body = STATE["table"].split("\n\n", 1)[1]
        self.assertNotIn("amends", body)
        self.assertNotIn("composed_from", body)
        self.assertEqual(T.links_totals(STATE["entries"]), {"LINED": 6, "HELD": 2})

    def test_plant_3_a_ninth_field_reds_the_check(self):
        extra = ("# R028 | ids A238 | CREATE-VIEW payload.tier | place: x | treatment: LINK-DROP | ruling: :8172 | pairs with R024 | rows: x\n"
                 "R028 IF action is CREATE-VIEW AND payload has tier THEN DROP payload.tier\n")
        probs = self.check(STATE["table"] + extra)
        self.assertTrue(any("R028" in p and "payload.tier" in p for p in probs), probs)

    def test_plant_3b_a_first_half_id_is_not_one_of_the_eight(self):
        extra = ("# R028 | ids A002 | CREATE-ACTOR payload.actor_id | place: x | treatment: LINK-DROP | ruling: :8172 | pairs with R016 | rows: x\n"
                 "R028 IF action is CREATE-ACTOR THEN DROP payload.actor_id\n")
        probs = self.check(STATE["table"] + extra)
        self.assertTrue(any("A002" in p and "not one of the eight" in p for p in probs), probs)

    def test_plant_4_a_comment_removed_reds_the_check(self):
        raw = STATE["table"].split("\n")
        i = next(k for k, ln in enumerate(raw) if ln.startswith("# R020 "))
        del raw[i]
        probs = self.check("\n".join(raw))
        self.assertTrue(any("R020" in p and "no reasoning comment" in p for p in probs), probs)

    def test_a_line_for_a_held_field_reds_the_check(self):
        extra = ("# R028 | ids A004 | CREATE-INFO payload.amends | place: x | treatment: LINK-DROP | ruling: :8172 | pairs with R016 | rows: x\n"
                 "R028 IF action is CREATE-INFO AND payload has amends THEN DROP payload.amends\n")
        probs = self.check(STATE["table"] + extra)
        self.assertTrue(any("R028" in p and "(HELD)" in p for p in probs), probs)

    def test_two_inserts_for_one_field_red_the_check(self):
        ins = [ln for ln in STATE["table"].split("\n") if ln.startswith("R016 ")][0]
        cm = [ln for ln in STATE["table"].split("\n") if ln.startswith("# R016 ")][0]
        probs = self.check(STATE["table"] + cm.replace("R016", "R028") + "\n" + ins.replace("R016", "R028", 1) + "\n")
        self.assertTrue(any("CREATE-ACTOR payload.actor_class has 2 INSERT lines" in p for p in probs), probs)

    def test_a_drop_without_its_insert_reds_the_text_check_too(self):
        raw = [ln for ln in STATE["table"].split("\n")]
        i = next(k for k, ln in enumerate(raw) if ln.startswith("R024 "))
        del raw[i - 1:i + 1]
        probs = self.check("\n".join(raw))
        self.assertTrue(any("payload.bind has 0 INSERT lines" in p for p in probs), probs)

    def test_a_ruling_the_comment_names_is_the_ruling_it_stands_on(self):
        want = {"actor_class": ":8155", "role": ":8172", "permitted": ":8172", "sender": ":8172", "bind": ":8172", "derive.from": ":8172"}
        for field, (i, d) in LINE_IDS.items():
            for lid in (i, d):
                c = [ln for ln in STATE["table"].split("\n") if ln.startswith("# %s " % lid)][0]
                self.assertIn("| ruling: %s |" % want[field], c, lid)


class TestV4Conservation(unittest.TestCase):
    def test_both_lines_of_a_field_hold_on_exactly_the_rows_that_carry_it(self):
        rows = rows_of(STATE["doc"])
        for field in LINED:
            e = entry(field)
            for text in (e["insert"], e["drop"]):
                ln = T.rule_table.parse_table(text)[0]
                held = [i for i, r in enumerate(rows) if T.rule_table.condition_holds(ln, r)]
                self.assertEqual(held, e["carrying"], (field, ln.id))
            self.assertEqual(e["excepted"], [], field)

    def test_the_condition_names_no_row_a_field_does_not_have(self):
        rows = rows_of(STATE["doc"])
        carrying_view = [i for i, r in enumerate(rows) if r["action"] == "CREATE-VIEW" and "bind" in r["payload"]]
        self.assertEqual(len(carrying_view), 19)
        self.assertEqual(carrying_view, entry("bind")["carrying"])

    def _crafted(self, mutate):
        doc = copy.deepcopy(STATE["doc"])
        mutate(rows_of(doc))
        d = scratch_dir()
        p = os.path.join(d, "crafted.json")
        write(p, T.translate.dump_pack(doc))
        return doc, p

    def test_a_value_that_names_no_thing_keeps_its_row_out_of_the_line(self):
        def mutate(rows):
            owner = next(r for r in rows if r["action"] == "CREATE-ACTOR" and r["object"] == "owner")
            owner["payload"]["role"] = "mystery-role"                                                  # a name the pack does not create and no list knows
            view = next(r for r in rows if r["object"] == "view:rule-master")
            view["payload"]["bind"] = "this binds the active rules, which is a sentence and not a name."   # prose
        doc, path = self._crafted(mutate)
        entries = T.link_plan(doc, STATE["app_rows"], 16)
        role, bind = [e for e in entries if e["spec"].field == "role"][0], [e for e in entries if e["spec"].field == "bind"][0]
        self.assertEqual(role["status"], "LINED")
        self.assertEqual([role["verdicts"][i][0] for i in role["excepted"]], ["UNKNOWN"])
        self.assertIn('AND NOT object in ["owner"]', role["insert"])
        self.assertIn('AND NOT object in ["owner"]', role["drop"])
        self.assertEqual([bind["verdicts"][i][0] for i in bind["excepted"]], ["PROSE"])
        self.assertEqual(len(bind["accepted"]), 18)
        table = T.render_links_table(entries, ["x"])
        self.assertEqual(T.check_links_table_text(table, entries, STATE["app_rows"]), [])
        d = scratch_dir()
        tp = os.path.join(d, "table.txt")
        write(tp, table)
        _t, trail, out = T.run_scratch(path, tp, PATHS, os.path.join(d, "o"))
        results, problems = T.link_findings(doc, out, entries)
        self.assertEqual(problems, [])
        outrows = rows_of(out)
        owner = next(r for r in outrows if r["action"] == "CREATE-ACTOR" and r["object"] == "owner")
        self.assertEqual(owner["payload"]["role"], "mystery-role")                  # kept: no link lost, nothing dropped for it
        self.assertEqual(sum(1 for r in outrows if r["action"] == T.REL_ACTION), LINKS - 2)
        self.assertEqual(trail[0]["rows_inserted"], LINKS - 2)

    def test_a_parent_view_born_by_a_later_row_is_held_out(self):
        def mutate(rows):
            v = next(r for r in rows if r["object"] == "view:1.1.1")
            v["payload"]["derive"]["from"] = "4.2.3"                                                      # born by a LATER row
        doc, _p = self._crafted(mutate)
        e = [x for x in T.link_plan(doc, STATE["app_rows"], 16) if x["spec"].field == "derive.from"][0]
        self.assertEqual([e["verdicts"][i][0] for i in e["excepted"]], ["LATER"])
        self.assertEqual(len(e["accepted"]), 22)


class TestV5TheScratchRun(unittest.TestCase):
    def out_doc(self):
        return STATE["r1"][2]

    def test_rows_in_and_out_and_the_summary(self):
        s = STATE["r1"][1][0]
        self.assertEqual((s["rows_in"], s["rows_out"], s["rows_inserted"]), (ROWS_IN, ROWS_OUT, LINKS))
        self.assertEqual((s["rows_cut"], s["rows_folded"], s["steps_left_empty"]), (0, 0, 0))
        self.assertEqual((s["dead_lines"], s["inert_lines"]), ([], []))
        self.assertEqual(s["lines"], 27)
        self.assertEqual(len(STATE["r1"][1]) - 1, TRAIL_RECORDS)
        self.assertEqual(sum(1 for r in STATE["r1"][1][1:] if r["kind"] == "insert"), LINKS)

    def test_every_check_of_the_run_is_green(self):
        checks, results = T.verify_links_run(STATE["doc"], STATE["t2_run"][2], self.out_doc(), STATE["r1"][1], STATE["t2_entries"], STATE["entries"], (True, "x"), (True, "x"))
        self.assertEqual(len(checks), 11)
        for name, ok, detail in checks:
            self.assertTrue(ok, "%s -- %s" % (name, detail))
        got = dict((r["field"], (r["carrying"], r["owed"], r["found"], r["left"], r["held_kept"])) for r in results)
        self.assertEqual(got, {"actor_class": (2, 2, 2, 0, 0), "role": (2, 2, 2, 0, 0), "amends": (2, 0, 0, 0, 2), "composed_from": (1, 0, 0, 0, 1), "permitted": (1, 1, 1, 0, 0),
                               "sender": (1, 1, 1, 0, 0), "bind": (19, 19, 19, 0, 0), "derive.from": (23, 23, 23, 0, 0)})

    def test_the_typed_link_rows_sit_directly_after_their_creating_rows(self):
        rows = rows_of(self.out_doc())
        # the output positions are typed from the A2 run (1-based): the SYSTEM actor row 2, owner 5, the tunnel 10, view:rule-master 193, view:1.1.1 213
        self.assertEqual(rows[1]["object"], "SYSTEM")
        self.assertEqual(rows[2], dict(REL, object="SYSTEM", target="system", rule_cited="BOOT-INT"))
        self.assertEqual(rows[3], dict(REL, object="SYSTEM", target="governed-execution", rule_cited="BOOT-INT"))
        self.assertEqual(rows[4]["object"], "owner")
        self.assertEqual(rows[5], dict(REL, object="owner", target="human", rule_cited="BOOT-INT"))
        self.assertEqual(rows[6], dict(REL, object="owner", target="root-instruction-authority", rule_cited="BOOT-INT"))
        self.assertEqual(rows[9]["object"], "owner-tunnel")
        self.assertEqual(rows[10], dict(REL, object="owner-tunnel", target="instruction information", rule_cited="BOOT-INT"))
        self.assertEqual(rows[11], dict(REL, object="owner", target="owner-tunnel", rule_cited="BOOT-INT"))             # the one reversed direction: the sender is the object
        self.assertEqual(rows[192]["object"], "view:rule-master")
        self.assertEqual(rows[193], dict(REL, object="view:rule-master", target="active_rules", rule_cited="ROOT-NEG-6"))
        self.assertEqual(rows[212]["object"], "view:1.1.1")
        self.assertEqual(rows[213], dict(REL, object="view:1.1.1", target="1.1", rule_cited="ROOT-NEG-6"))

    def test_the_creating_rows_no_longer_carry_the_six_fields_and_still_carry_the_held_ones(self):
        rows = rows_of(self.out_doc())
        for r in rows:
            p = r.get("payload") or {}
            if r["action"] == "CREATE-ACTOR":
                self.assertNotIn("actor_class", p)
                self.assertNotIn("role", p)
            if r["action"] == "CREATE-TUNNEL":
                self.assertNotIn("permitted", p)
                self.assertNotIn("sender", p)
                self.assertEqual(p, {"target": "SYSTEM"})
            if r["action"] == "CREATE-VIEW":
                self.assertNotIn("bind", p)
                self.assertNotIn("from", p.get("derive", {}))
        held = [r["object"] for r in rows if r["action"] == "CREATE-INFO" and ("amends" in r["payload"] or "composed_from" in r["payload"])]
        self.assertEqual(held, ["pack:syscall-ops", "pack:rule-errno", "pack:axis-category"])
        view = next(r for r in rows if r["object"] == "view:1.1.1")
        self.assertEqual(view["payload"]["derive"], {"where": {"actor_class": "program"}})                           # the narrowing stays as content

    def test_the_link_rows_hold_the_five_columns_and_the_interim_geometry_and_no_time(self):
        links = [r for r in rows_of(self.out_doc()) if r["action"] == T.REL_ACTION]
        self.assertEqual(len(links), LINKS)
        for r in links:
            self.assertEqual(sorted(r), sorted(["actor", "action", "object", "target", "rule_cited", "payload"]))
            self.assertEqual(r["payload"], {"geometry": "IN"})
            self.assertIsInstance(r["target"], str)
            self.assertIsInstance(r["object"], str)
            self.assertNotIn("time", " ".join(r))
            self.assertIsNone(re.search(r"\d{4}-\d{2}-\d{2}|\d{2}:\d{2}:\d{2}", json.dumps(r)))
        self.assertEqual(T.link_rows_clean(self.out_doc()), [])

    def test_two_runs_are_byte_equal_and_the_input_copy_is_unchanged(self):
        for f in ("pack-out.json", "trail.jsonl"):
            self.assertEqual(read(os.path.join(STATE["out1"], f)), read(os.path.join(STATE["out2"], f)), f)
        self.assertEqual(sha(STATE["copy"]), PACK_SHA)
        self.assertEqual(sha(PACK), PACK_SHA)

    def test_the_typed_digest_of_the_output_pack(self):
        self.assertEqual(sha(os.path.join(STATE["out1"], "pack-out.json")), OUT_SHA)

    # ---- the plants, each run once on the live checks, each with the control green
    def findings(self, out_doc):
        return T.link_findings(STATE["doc"], out_doc, STATE["entries"])

    def test_control_the_unplanted_output_is_green(self):
        results, problems = self.findings(self.out_doc())
        self.assertEqual(problems, [])
        self.assertEqual(len(results), 8)

    def test_plant_1_a_line_that_drops_without_inserting_reds_the_link_check(self):
        raw = STATE["table"].split("\n")
        i = next(k for k, ln in enumerate(raw) if ln.startswith("R024 "))
        del raw[i - 1:i + 1]                                                                              # the bind insert and its comment: the drop stays
        _t, trail, out = run_table("\n".join(raw))
        self.assertEqual(trail[0]["rows_inserted"], LINKS - 19)
        results, problems = self.findings(out)
        self.assertTrue(any("payload.bind of CREATE-VIEW: 19 rows carried it, 0 link rows found" in p for p in problems), problems)
        checks, _r = T.verify_links_run(STATE["doc"], STATE["t2_run"][2], out, trail, STATE["t2_entries"], STATE["entries"], (True, "x"), (True, "x"))
        red = [n for n, ok, _d in checks if not ok]
        self.assertTrue(any(n.startswith("NO LINK LOST") for n in red), red)
        self.assertTrue(any(n.startswith("rows out = rows in") for n in red), red)

    def test_plant_2_an_insert_whose_target_is_another_field_reds_the_link_check(self):
        text = STATE["table"].replace('"target":"@payload.actor_class"', '"target":"@payload.role"')
        self.assertNotEqual(text, STATE["table"])
        _t, trail, out = run_table(text)
        self.assertEqual(trail[0]["rows_inserted"], LINKS)                       # the counts alone are equal: only the targets differ
        results, problems = self.findings(out)
        self.assertTrue(any("payload.actor_class of CREATE-ACTOR: 2 rows carried it, 0 link rows found" in p for p in problems), problems)
        self.assertEqual(next(r for r in results if r["field"] == "actor_class")["found"], 0)

    def test_plant_5_a_drop_that_is_missing_reds_the_link_check_with_the_field_still_there(self):
        raw = STATE["table"].split("\n")
        i = next(k for k, ln in enumerate(raw) if ln.startswith("R021 "))
        del raw[i - 1:i + 1]
        _t, trail, out = run_table("\n".join(raw))
        results, problems = self.findings(out)
        self.assertTrue(any("payload.permitted of CREATE-TUNNEL" in p and "1 left in the payload" in p for p in problems), problems)

    def test_plant_6_a_held_field_that_loses_its_value_reds_the_link_check(self):
        extra = ("# R028 | ids A004 | CREATE-INFO payload.amends | place: x | treatment: LINK-DROP | ruling: :8172 | pairs with R016 | rows: x\n"
                 "R028 IF action is CREATE-INFO AND payload has amends THEN DROP payload.amends\n")
        _t, trail, out = run_table(STATE["table"] + extra)
        results, problems = self.findings(out)
        self.assertTrue(any("payload.amends of CREATE-INFO is held and 2 of 2 carrying rows did not keep it" in p for p in problems), problems)


class TestV6TheTranslatorAsBuilt(unittest.TestCase):
    CRAFTED = {"actor": "A", "action": "X", "object": "o", "rule_cited": "R", "payload": {"c": "human"}}

    def make(self, text):
        ln = T.rule_table.parse_table(text)[0]
        return T.rule_table.make_insert(ln, self.CRAFTED)

    def test_a_copy_is_the_whole_string_and_a_detail_cannot_be_glued_on(self):
        self.assertEqual(self.make('R1 IF action is X THEN INSERT AFTER row WITH {"target":"@payload.c"}')["target"], "human")
        with self.assertRaises(T.rule_table.TableError):
            self.make('R1 IF action is X THEN INSERT AFTER row WITH {"target":"@payload.c:IN"}')
        self.assertEqual(self.make('R1 IF action is X THEN INSERT AFTER row WITH {"target":"view:@payload.c"}')["target"], "view:@payload.c")      # literal text, not a copy

    def test_a_copy_reads_the_input_row_so_an_earlier_set_does_not_reach_it(self):
        t = 'R1 IF action is X THEN SET payload.c WITH "view:human"\nR2 IF action is X THEN INSERT AFTER row WITH {"target":"@payload.c"}\n'
        doc = {"steps": [{"step": "s", "records": [copy.deepcopy(self.CRAFTED)]}]}
        nd, _trail = T.translate.translate(doc, T.rule_table.parse_table(t))
        self.assertEqual(nd["steps"][0]["records"][1]["target"], "human")

    def test_a_list_target_would_carry_the_word_but_the_table_writes_none(self):
        self.assertEqual(self.make('R1 IF action is X THEN INSERT AFTER row WITH {"target":["@payload.c","IN"]}')["target"], ["human", "IN"])
        for r in rows_of(STATE["r1"][2]):
            if r["action"] == T.REL_ACTION:
                self.assertNotIsInstance(r["target"], list)
        self.assertNotIn('"target":["', STATE["table"])

    def test_the_presence_condition_selects_the_rows_that_have_the_field(self):
        has = T.rule_table.parse_table("R1 IF action is X AND payload has c THEN DROP payload.c")[0]
        no = T.rule_table.parse_table("R1 IF action is X AND payload has zz THEN DROP payload.c")[0]
        self.assertTrue(T.rule_table.condition_holds(has, self.CRAFTED))
        self.assertFalse(T.rule_table.condition_holds(no, self.CRAFTED))
        nested = {"action": "X", "payload": {"derive": {"from": "1"}}}
        self.assertTrue(T.rule_table.condition_holds(T.rule_table.parse_table("R1 IF action is X AND payload.derive has from THEN DROP payload.derive.from")[0], nested))
        self.assertFalse(T.rule_table.condition_holds(T.rule_table.parse_table("R1 IF action is X AND payload.derive has from THEN DROP payload.derive.from")[0], {"action": "X", "payload": {}}))

    def test_a_copy_of_a_missing_path_refuses_so_a_line_without_the_presence_condition_would_stop_the_run(self):
        text = STATE["t2_table"] + "\nR016 IF action is CREATE-VIEW THEN INSERT AFTER row WITH " + T.link_template(entry("bind")["spec"]) + "\n"
        with self.assertRaises(T.rule_table.TableError):
            d = scratch_dir()
            p = os.path.join(d, "t.txt")
            write(p, text)
            T.run_scratch(STATE["copy"], p, PATHS, os.path.join(d, "o"))


class TestV7TheLaw(unittest.TestCase):
    def test_refuses_a_pack_or_an_output_folder_under_src(self):
        d = scratch_dir()
        code, out = run_cli(*cli_args(PACK, os.path.join(d, "o"), "--links", "--check"))
        self.assertEqual(code, 2)
        self.assertIn("is under src/", out)
        code, out = run_cli(*cli_args(STATE["copy"], os.path.join(REPO, "src", "awigos", "t3-out"), "--links"))
        self.assertEqual(code, 2)
        self.assertIn("is under src/", out)
        self.assertFalse(os.path.exists(os.path.join(REPO, "src", "awigos", "t3-out")))

    def test_check_writes_nothing_and_exits_3_with_the_two_held_fields(self):
        d = scratch_dir()
        out_dir = os.path.join(d, "never")
        code, out = run_cli(*cli_args(STATE["copy"], out_dir, "--links", "--check"))
        self.assertEqual(code, 3, out)
        self.assertFalse(os.path.exists(out_dir))
        self.assertIn("MECE and reasoning check: green (12 lines for 6 fields, 2 held)", out)

    def test_a_full_run_writes_the_table_the_check_and_the_report_and_the_pack_stays_byte_equal(self):
        d = scratch_dir()
        out_dir = os.path.join(d, "final")
        code, out = run_cli(*cli_args(STATE["copy"], out_dir, "--links", "--run"))
        self.assertEqual(code, 3, out)
        for f in ("TABLE.txt", "LINK-CONSERVATION.txt", "LINK-CHECK.txt", "RUN-REPORT.txt", "COMBINED-TABLE.txt", "FIRST-HALF-TABLE.txt"):
            self.assertTrue(os.path.exists(os.path.join(out_dir, f)), f)
        written = read(os.path.join(out_dir, "TABLE.txt")).decode("utf-8")
        self.assertEqual([ln for ln in written.split("\n") if ln and not ln.startswith("#")], [ln for ln in STATE["table"].split("\n") if ln and not ln.startswith("#")])
        self.assertEqual(sha(os.path.join(out_dir, "FIRST-HALF-TABLE.txt")), T2_TABLE_SHA)
        self.assertEqual(sha(os.path.join(out_dir, "run1", "pack-out.json")), OUT_SHA)
        self.assertEqual(sha(os.path.join(out_dir, "TABLE.txt")), TABLE_SHA)
        self.assertEqual(sha(os.path.join(out_dir, "COMBINED-TABLE.txt")), COMBINED_TABLE_SHA)
        self.assertEqual(sha(os.path.join(out_dir, "run1", "trail.jsonl")), TRAIL_SHA)
        self.assertNotIn("RED ", read(os.path.join(out_dir, "RUN-REPORT.txt")).decode("utf-8"))
        self.assertEqual(sha(STATE["copy"]), PACK_SHA)
        self.assertEqual(sha(PACK), PACK_SHA)

    def test_the_first_half_still_runs_from_the_command_line_unchanged(self):
        d = scratch_dir()
        out_dir = os.path.join(d, "t2")
        code, out = run_cli(*cli_args(STATE["copy"], out_dir, "--run"))
        self.assertEqual(code, 3, out)
        self.assertEqual(sha(os.path.join(out_dir, "TABLE.txt")), T2_TABLE_SHA)
        self.assertEqual(sha(os.path.join(out_dir, "run1", "pack-out.json")), T2_OUT_SHA)


if __name__ == "__main__":
    unittest.main()
