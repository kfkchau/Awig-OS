# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: engine-tests · OS-architecture vocabulary (a script that takes from the measured payload-field census the fields that leave a
# row with no new row, writes for each a condition-and-write line with its reasoning beside it, proves over a scratch copy of the founding pack that each value it removes equalled the column
# or the derivation that carries it, and runs the translator over that copy). HOST ONLY: scratch copies, no guest, no boot, no lock. NON-GOAL: no offensive capability. Full declaration: SCOPE-STATEMENT.md.
"""AWIG-REFOUND-T2 - THE TABLE DROPS THE PAYLOAD FIELDS THAT LEAVE WITHOUT A NEW ROW, AND A SCRATCH RUN SHOWS THE PACK LOSES NONE OF THEM: tools/refound/table_gen.py.
(planning/exec/AWIG-REFOUND-T2-THE-TABLE-DROPS-THE-PAYLOAD-FIELDS-THAT-LEAVE-WITHOUT-A-NEW-ROW-AND-A-SCRATCH-RUN-SHOWS-THE-PACK-LOSES-NONE-OF-THEM.md, plan sha256
ae6bc528d2f6c47cc392b6c55633d36f53b6fb65d659219e8c69e88af42934c7. The binding read for tests/suite_classes.py is the tool's path: tools/refound/table_gen.py.)

HOST ONLY. The real pack (src/awigos/founding/founding-pack.json) is only COPIED, once, into a scratch folder this module makes and removes by its explicit path; every run is over the copy.
Every expected value is typed by hand from the unit's A0 census and A2 runs (taken by command before the module was written), never read back from the tool (rule 16).

  U0  static: the tool source holds no planning/ path (the release renderer refuses a tool that opens one), carries the provenance header, carries none of the working words.
  U1  THE 33: the classification gives 33 first-half lines in the counts 8 / 10 / 5 / 6 / 4 and agrees with Appendix A row for row; a one-count change of the appendix's count table refuses.
  U2  THE PARTITION: 16 ids get 15 table lines; 5 ids are withheld by the conservation check (A251 and the four GRANT fields); 12 ids have no pack row; no id is in two groups.
  U3  THE TABLE: its fifteen lines are the typed lines (the conditional three by their typed breaking rows), each preceded by its reasoning comment; the table's own check is green
      and red for PLANT 3 (a line outside the 33) and PLANT 5 (a comment removed), for an id that is no row of Appendix A and for a ruling that exists nowhere.
  U4  CONSERVATION: per line the rows carrying, dropped, kept and absent are the typed counts and no difference; PLANT 2 (one crafted row whose carrier differs) reds it and withholds the line;
      the four GRANT lines and A251 are withheld with their rows named.
  U5  THE SCRATCH RUN: 276 rows in and out, none cut, folded or inserted; 274 rows changed, 2 carried; the output is the input minus each field where it equals its carrier; the trail names every
      changed row; the conditional lines keep the field on exactly the breaking rows; two runs are byte-equal; PLANT 1 (a conditional line without its NOT condition) and PLANT 4
      (a line that matches no row) each red the run's checks; the control (no plant) is green in every case.
  U6  THE LAW: the tool refuses a pack or an output folder under src/ and writes nothing; --check writes nothing; the real pack is byte-equal at the end.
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

# typed by hand from the unit's A0 census and A2 runs (taken by command before this module was written)
PACK_SHA = "312a351f98c2177935b7d5a97282a0e925d8da5db147d00c47f1eafe5fa7e8a3"
INVENTORY_SHA = "933aa28f6273da12f97e089c14caf75d35908d4d660767c20f7fdec118f16fcf"
COUNTS = {"SLOT-CARRIED": 8, "RULED-SLOT": 10, "RULED-DROP": 5, "DROP-RECOMPUTED": 6, "KEEP-EXCEPTIONS": 4}
LINED = "A002 A014 A021 A157 A158 A161 A163 A164 A205 A234 A248 A250 A265 A270 A288 A299".split()
WITHHELD = "A251 A327 A329 A330 A333".split()
WORLD_ONLY = "A337 A342 A344 A346 A348 A351 A353 A354 A355 A356 A357 A359".split()
# the unconditional table lines, typed: id, action, path
PLAIN = {
    "R001": ("CREATE-ACTOR", "payload.actor_id"), "R002": ("CREATE-INFO", "payload.kind"), "R005": ("CREATE-OP", "payload.name"), "R006": ("CREATE-OP", "payload.rule_id"),
    "R008": ("CREATE-RULE", "payload.rule_id"), "R009": ("CREATE-TUNNEL", "payload.name"), "R010": ("CREATE-VIEW", "payload.name"), "R011": ("CREATE-VIEW", "payload.rule_id"),
    "R012": ("DECLARE-INTAKE", "payload.device_class"), "R013": ("DECLARE-INTAKE", "payload.intake"), "R014": ("DECLARE-IO-WINDOW", "payload.device_class"),
    "R015": ("DECLARE-IO-WINDOW", "payload.window"),
}
# line id -> (rows of the action carrying the field, dropped, kept, absent)
ROWS = {"R001": (2, 2, 0, 0), "R002": (31, 31, 0, 0), "R003": (31, 28, 3, 0), "R004": (94, 93, 1, 5), "R005": (99, 99, 0, 0), "R006": (99, 99, 0, 0), "R007": (99, 67, 32, 0),
        "R008": (95, 95, 0, 0), "R009": (1, 1, 0, 0), "R010": (42, 42, 0, 0), "R011": (42, 42, 0, 0), "R012": (2, 2, 0, 0), "R013": (2, 2, 0, 0), "R014": (2, 2, 0, 0), "R015": (2, 2, 0, 0)}
R003_KEPT = ["system:clock", "system:succession", "system:root-authority"]
R004_KEPT = ["op:CREATE-RELATIONSHIP"]

SCRATCH = []
_N = itertools.count(1)


def scratch_dir():
    d = tempfile.mkdtemp(prefix="awigos-t2-test-")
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
    spec = importlib.util.spec_from_file_location("t2_table_gen_under_test_%d" % next(_N), TOOL)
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
    lines = T.first_half(res, app_rows, app_counts)
    entries = T.make_plan(doc, lines)
    head = ["x"]
    table = T.render_table(entries, head)
    override_ids = T.appendix_rulings(OVERRIDES)
    out1, out2 = os.path.join(d, "run1"), os.path.join(d, "run2")
    table_path = os.path.join(d, "TABLE.txt")
    write(table_path, table)
    r1 = T.run_scratch(copy_path, table_path, PATHS, out1)
    r2 = T.run_scratch(copy_path, table_path, PATHS, out2)
    STATE.update(dir=d, copy=copy_path, doc=doc, res=res, app_rows=app_rows, app_counts=app_counts, lines=lines, entries=entries, table=table, table_path=table_path,
                 override_ids=override_ids, run1=r1, run2=r2, out1=out1, out2=out2)


def entry(aid):
    return next(e for e in STATE["entries"] if e["aid"] == aid)


def run_cli(*args):
    r = subprocess.run([sys.executable, "-I", TOOL] + list(args), capture_output=True, text=True, cwd=REPO, env=dict(os.environ, PYTHONDONTWRITEBYTECODE="1"))
    return r.returncode, r.stdout + r.stderr


def cli_args(pack, out=None, *extra):
    a = ["--pack", pack, "--q4", Q4, "--paths", PATHS, "--q3", Q3, "--overrides", OVERRIDES, "--appendix", APPENDIX, "--inventory", PATHS]
    if out:
        a += ["--out", out]
    return a + list(extra)


class TestU0Static(unittest.TestCase):
    def test_source_carries_the_header_opens_no_planning_path_and_no_working_word(self):
        src = read(TOOL).decode("utf-8")
        self.assertTrue(src.split("\n")[1].startswith("# Awig OS provenance · FRAME: systems-architecture"))
        self.assertNotIn("planning" + "/", src)
        self.assertIsNone(re.search("gov" + "[-_]?" + "os", src, re.I))

    def test_the_inputs_are_the_ones_the_census_was_taken_over(self):
        self.assertEqual(sha(PACK), PACK_SHA)
        self.assertEqual(sha(PATHS), INVENTORY_SHA)
        self.assertEqual(STATE["doc"]["steps"].__len__(), 70)
        self.assertEqual(len(T.all_rows(STATE["doc"])), 276)


class TestU1TheThirtyThree(unittest.TestCase):
    def test_thirty_three_lines_in_the_five_counts_and_the_appendix_agrees(self):
        lines = STATE["lines"]
        self.assertEqual(len(lines), 33)
        got = {}
        for L in lines:
            got[L.treatment] = got.get(L.treatment, 0) + 1
        self.assertEqual(got, COUNTS)
        for t, n in COUNTS.items():
            self.assertEqual(STATE["app_counts"][T.papers.TREATMENT_LABEL[t]], n)
        self.assertEqual(sorted(L.aid for L in lines), sorted(LINED + WITHHELD + WORLD_ONLY))

    def test_a_changed_appendix_count_refuses(self):
        text = read(APPENDIX).decode("utf-8")
        old = "| carried by another field of the row | 8 |"
        self.assertEqual(text.count(old), 1)
        d = scratch_dir()
        bad = os.path.join(d, "appendix-bad.md")
        write(bad, text.replace(old, "| carried by another field of the row | 9 |"))
        rows, counts = T.read_appendix(bad)
        with self.assertRaises(T.Refusal) as cm:
            T.first_half(STATE["res"], rows, counts)
        self.assertIn("count table", str(cm.exception))

    def test_a_changed_appendix_label_refuses(self):
        text = read(APPENDIX).decode("utf-8")
        row = [ln for ln in text.split("\n") if ln.startswith("| A002 |")][0]
        d = scratch_dir()
        bad = os.path.join(d, "appendix-bad.md")
        write(bad, text.replace(row, row.replace("carried by another field of the row", "stays in the payload", 1)))
        rows, counts = T.read_appendix(bad)
        with self.assertRaises(T.Refusal) as cm:
            T.first_half(STATE["res"], rows, counts)
        self.assertIn("A002", str(cm.exception))


class TestU2ThePartition(unittest.TestCase):
    def test_sixteen_ids_get_fifteen_lines_five_are_withheld_twelve_have_no_pack_row(self):
        groups = {}
        for e in STATE["entries"]:
            groups.setdefault(e["status"], []).append(e["aid"])
        self.assertEqual(sorted(groups["LINED"] + groups["COVERED-LINED"]), sorted(LINED))
        self.assertEqual(groups["COVERED-LINED"], ["A158"])
        self.assertEqual(sorted(groups["WITHHELD"]), sorted(WITHHELD))
        self.assertEqual(sorted(groups["WORLD-ONLY"]), sorted(WORLD_ONLY))
        self.assertEqual(len(groups["LINED"]), 15)
        self.assertEqual(len(set(LINED) | set(WITHHELD) | set(WORLD_ONLY)), 33)

    def test_the_world_only_ids_are_the_lines_the_census_gives_no_pack_row(self):
        for aid in WORLD_ONLY:
            self.assertEqual(entry(aid)["pack"], "0/0", aid)
        for aid in LINED + WITHHELD:
            self.assertNotEqual(entry(aid)["pack"], "0/0", aid)


class TestU3TheTable(unittest.TestCase):
    def table_lines(self):
        return [ln for ln in STATE["table"].split("\n") if ln and not ln.startswith("#")]

    def test_fifteen_lines_the_plain_ones_typed_the_conditional_three_by_their_breaking_rows(self):
        lines = self.table_lines()
        self.assertEqual([ln.split(" ", 1)[0] for ln in lines], ["R%03d" % i for i in range(1, 16)])
        by_id = dict((ln.split(" ", 1)[0], ln) for ln in lines)
        for lid, (action, path) in PLAIN.items():
            self.assertEqual(by_id[lid], "%s IF action is %s THEN DROP %s" % (lid, action, path))
        self.assertEqual(by_id["R003"], "R003 IF action is CREATE-INFO AND NOT object in [%s] THEN DROP payload.name" % ";".join('"%s"' % o for o in R003_KEPT))
        self.assertEqual(by_id["R004"], "R004 IF action is CREATE-OP AND NOT object in [%s] THEN DROP payload.definition.structural_params" % ";".join('"%s"' % o for o in R004_KEPT))
        r7 = by_id["R007"]
        self.assertTrue(r7.startswith("R007 IF action is CREATE-OP AND NOT object in ["))
        self.assertTrue(r7.endswith("] THEN DROP payload.text"))
        self.assertEqual(r7.count('"op:') , 32)

    def test_r007_keeps_exactly_the_ops_whose_text_is_not_the_sentence_over_name_and_law(self):
        tpl = "operation %s: when invoked and its checks pass -> append a %s decision citing %s"
        want = sorted(r["object"] for r in T.all_rows(STATE["doc"]) if r["action"] == "CREATE-OP"
                      and r["payload"]["text"] != tpl % (r["payload"]["name"], r["payload"]["name"], r["payload"]["definition"]["law_cited"]))
        self.assertEqual(len(want), 32)
        listed = sorted(re.findall(r'"(op:[^"]+)"', [ln for ln in self.table_lines() if ln.startswith("R007 ")][0]))
        self.assertEqual(listed, want)

    def test_every_line_has_its_reasoning_comment_directly_before_it(self):
        raw = STATE["table"].split("\n")
        n = 0
        for i, ln in enumerate(raw):
            if re.match(r"R\d{3} IF ", ln):
                n += 1
                lid = ln.split(" ", 1)[0]
                self.assertTrue(raw[i - 1].startswith("# %s | ids A" % lid), lid)
                for field in ("| place: ", "| treatment: ", "| ruling: ", "| carrier: ", "| rows: "):
                    self.assertIn(field, raw[i - 1], lid)
        self.assertEqual(n, 15)
        r4 = [ln for ln in raw if ln.startswith("# R004 ")][0]
        self.assertIn("ids A157 A158", r4)

    def test_the_table_check_is_green_on_the_real_table(self):
        self.assertEqual(T.check_table_text(STATE["table"], STATE["entries"], STATE["app_rows"], STATE["override_ids"]), [])

    def _check(self, text):
        return T.check_table_text(text, STATE["entries"], STATE["app_rows"], STATE["override_ids"])

    def test_plant_3_a_line_for_a_path_outside_the_33_reds_the_check(self):
        text = STATE["table"].replace("R006 IF action is CREATE-OP THEN DROP payload.rule_id", "R006 IF action is CREATE-OP THEN DROP payload.polarity")
        self.assertNotEqual(text, STATE["table"])
        probs = self._check(text)
        self.assertTrue(any("R006" in p and "payload.polarity" in p for p in probs), probs)

    def test_plant_3b_an_extra_line_produces_ids_twice(self):
        extra = "# R016 | ids A163 | CREATE-OP payload.rule_id | place: x | treatment: SLOT-CARRIED | ruling: R-C-SLOT | carrier: x | rows: x\nR016 IF action is CREATE-OP THEN DROP payload.rule_id\n"
        probs = self._check(STATE["table"] + extra)
        self.assertTrue(any("A163 has 2 table lines" in p for p in probs), probs)

    def test_plant_5_a_comment_removed_reds_the_check(self):
        raw = STATE["table"].split("\n")
        i = next(k for k, ln in enumerate(raw) if ln.startswith("# R005 "))
        del raw[i]
        probs = self._check("\n".join(raw))
        self.assertTrue(any("R005" in p and "no reasoning comment" in p for p in probs), probs)

    def test_a_line_naming_an_id_that_is_no_row_of_appendix_a_reds_the_check(self):
        text = STATE["table"].replace("# R005 | ids A161 |", "# R005 | ids A999 |")
        probs = self._check(text)
        self.assertTrue(any("A999" in p for p in probs), probs)

    def test_a_line_naming_a_first_half_outsider_reds_the_check(self):
        text = STATE["table"].replace("# R005 | ids A161 |", "# R005 | ids A051 |")
        probs = self._check(text)
        self.assertTrue(any("A051" in p and "not one of the first-half" in p for p in probs), probs)

    def test_a_ruling_that_exists_nowhere_reds_the_check(self):
        text = STATE["table"].replace("| ruling: O13 |", "| ruling: O99 |")
        self.assertNotEqual(text, STATE["table"])
        probs = self._check(text)
        self.assertTrue(any("O99" in p for p in probs), probs)

    def test_the_rulings_named_exist_and_the_appendix_names_the_same_source(self):
        for e in STATE["entries"]:
            if e["status"] == "LINED":
                row = STATE["app_rows"][e["aid"]]
                if e["token"].startswith("O"):
                    self.assertEqual(row[12], "my ruling " + e["token"])
                else:
                    self.assertEqual(row[12], T.papers.RULE_LABEL[e["token"]])


class TestU4Conservation(unittest.TestCase):
    def test_the_rows_per_line_are_the_typed_counts_and_no_difference(self):
        seen = 0
        for e in STATE["entries"]:
            if e["status"] != "LINED":
                continue
            f = e["find"]
            self.assertEqual((f["carrying"], f["dropped"], f["kept"], f["absent"]), ROWS[e["lid"]], e["aid"])
            self.assertEqual(f["diffs"], [], e["aid"])
            self.assertEqual(f["kept_equal"], [], e["aid"])
            seen += 1
        self.assertEqual(seen, 15)

    def test_the_conditional_lines_keep_the_typed_rows(self):
        self.assertEqual(sorted(entry("A021")["find"]["kept_objects"]), sorted(R003_KEPT))
        self.assertEqual(entry("A157")["find"]["kept_objects"], R004_KEPT)
        self.assertEqual(len(entry("A164")["find"]["kept_objects"]), 32)

    def test_a_carried_value_is_the_object_text_for_the_object_lines_by_my_own_reading(self):
        rows = T.all_rows(STATE["doc"])
        for r in rows:
            p = r["payload"]
            if r["action"] in ("CREATE-RULE", "CREATE-VIEW", "CREATE-OP"):
                self.assertEqual(p["rule_id"], r["object"])
            if r["action"] == "CREATE-ACTOR":
                self.assertEqual(p["actor_id"], r["object"])
            if r["action"] == "CREATE-OP":
                self.assertEqual("op:" + p["name"], r["object"])
            if r["action"] in ("DECLARE-INTAKE", "DECLARE-IO-WINDOW"):
                self.assertEqual(p["device_class"], r["object"].split("@")[-1])

    def test_the_withheld_lines_are_withheld_with_their_rows_named(self):
        f = entry("A251")["find"]
        self.assertEqual((f["carrying"], f["dropped"], len(f["diffs"])), (42, 42, 35))
        self.assertTrue(all(isinstance(d[2], str) and d[2].startswith("NO CARRIER") for d in f["diffs"]))
        views = [r for r in T.all_rows(STATE["doc"]) if r["action"] == "CREATE-VIEW"]
        masters = [r for r in views if not r["payload"].get("derive") and r["payload"]["name"] in T.MASTER_VIEWS]
        self.assertEqual(len(masters), 7)
        for aid, want in (("A327", "GRANT"), ("A329", "PC_RUNTIME"), ("A330", "grant:founding-openness")):
            d = entry(aid)["find"]["diffs"]
            self.assertEqual([(x[0], x[2]) for x in d], [("grant:founding-openness", want)], aid)
        d = entry("A333")["find"]["diffs"]
        self.assertEqual((d[0][0], d[0][1]), ("grant:founding-openness", "space:root"))
        self.assertTrue(d[0][2].startswith("NO CARRIER"))

    def test_plant_2_one_crafted_row_whose_carrier_differs_reds_the_check_and_withholds_the_line(self):
        doc = copy.deepcopy(STATE["doc"])
        crafted = next(r for r in T.all_rows(doc) if r["action"] == "CREATE-OP" and r["object"] == "op:GRANT")
        crafted["payload"]["rule_id"] = "op:NOT-THE-OBJECT"
        e = entry("A163")
        f = T.conserve(e["text"], e, T.all_rows(doc))
        self.assertEqual([(d[0], d[1]) for d in f["diffs"]], [("op:GRANT", "op:NOT-THE-OBJECT")])
        control = T.conserve(e["text"], e, T.all_rows(STATE["doc"]))
        self.assertEqual(control["diffs"], [])
        plan = T.make_plan(doc, STATE["lines"])
        self.assertEqual(next(x for x in plan if x["aid"] == "A163")["status"], "WITHHELD")
        self.assertEqual(sum(1 for x in plan if x["status"] == "LINED"), 14)

    def test_a_conditional_line_whose_census_no_longer_holds_is_withheld(self):
        doc = copy.deepcopy(STATE["doc"])
        for r in T.all_rows(doc):
            if r["action"] == "CREATE-INFO" and r["object"] == "system:clock":
                r["payload"]["name"] = "clock"              # now the rule holds on 29 of 31: the census says 28 of 31
        plan = T.make_plan(doc, STATE["lines"])
        self.assertEqual(next(x for x in plan if x["aid"] == "A021")["status"], "WITHHELD")


class TestU5TheScratchRun(unittest.TestCase):
    def verify(self, trail_doc=None, entries=None):
        text, trail, doc_out = trail_doc or STATE["run1"]
        return T.verify_run(STATE["doc"], doc_out, trail, entries or STATE["entries"], None)

    def test_the_control_run_is_green_in_every_check(self):
        res = self.verify()
        self.assertEqual([c[0] for c in res if not c[1]], [])
        self.assertGreaterEqual(len(res), 10)

    def test_the_counts_of_the_run(self):
        s = STATE["run1"][1][0]
        self.assertEqual((s["rows_in"], s["rows_out"], s["rows_carried_unmatched"], s["rows_matched"], s["rows_changed"], s["rows_matched_no_change"]), (276, 276, 2, 274, 274, 0))
        self.assertEqual((s["rows_cut"], s["rows_folded"], s["rows_inserted"], s["steps_left_empty"], s["lines"]), (0, 0, 0, 0, 15))
        self.assertEqual((s["dead_lines"], s["inert_lines"], s["trail_records"]), ([], [], 607))
        self.assertTrue(s["input_reserialises_identically"])
        self.assertEqual(s["pack_sha256"], PACK_SHA)
        self.assertEqual(s["inventory_file_sha256"], INVENTORY_SHA)

    def test_the_unmatched_rows_are_found_store_and_grant(self):
        doc_in, doc_out = T.all_rows(STATE["doc"]), T.all_rows(STATE["run1"][2])
        same = [r["action"] for a, b, r in zip(doc_in, doc_out, doc_in) if a == b]
        self.assertEqual(sorted(same), ["FOUND-STORE", "GRANT"])

    def test_the_fields_that_left_are_the_typed_ones_and_nothing_else_changed(self):
        ri, ro = T.all_rows(STATE["doc"]), T.all_rows(STATE["run1"][2])
        gone = {}
        for a, b in zip(ri, ro):
            self.assertEqual((a["actor"], a["action"], a["object"], a["rule_cited"]), (b["actor"], b["action"], b["object"], b["rule_cited"]))
            for k in a["payload"]:
                if k not in b["payload"]:
                    gone.setdefault(a["action"], set()).add(k)
            for k in b["payload"]:
                self.assertIn(k, a["payload"])
        self.assertEqual(gone["CREATE-OP"], {"name", "rule_id", "text"})
        self.assertEqual(gone["CREATE-INFO"], {"kind", "name"})
        self.assertEqual(gone["CREATE-VIEW"], {"name", "rule_id"})
        self.assertEqual(gone["CREATE-ACTOR"], {"actor_id"})
        self.assertEqual(gone["DECLARE-INTAKE"], {"device_class", "intake"})
        self.assertNotIn("GRANT", gone)

    def test_the_conditional_fields_stay_on_exactly_the_breaking_rows(self):
        ro = T.all_rows(STATE["run1"][2])
        self.assertEqual(sorted(r["object"] for r in ro if r["action"] == "CREATE-INFO" and "name" in r["payload"]), sorted(R003_KEPT))
        self.assertEqual(sorted(r["object"] for r in ro if r["action"] == "CREATE-OP" and "structural_params" in r["payload"]["definition"]), R004_KEPT)
        self.assertEqual(sum(1 for r in ro if r["action"] == "CREATE-OP" and "text" in r["payload"]), 32)

    def test_two_runs_are_byte_equal(self):
        for f in ("pack-out.json", "trail.jsonl"):
            self.assertEqual(read(os.path.join(STATE["out1"], f)), read(os.path.join(STATE["out2"], f)))

    def test_the_input_copy_is_byte_equal_after_the_runs(self):
        self.assertEqual(sha(STATE["copy"]), PACK_SHA)

    def test_every_trail_line_id_is_a_table_line(self):
        ids = set(ln.split(" ", 1)[0] for ln in STATE["table"].split("\n") if re.match(r"R\d{3} IF ", ln))
        for r in STATE["run1"][1][1:]:
            self.assertIn(r["line"], ids)

    def _run_table(self, text):
        d = scratch_dir()
        path = os.path.join(d, "TABLE.txt")
        write(path, text)
        return T.run_scratch(STATE["copy"], path, PATHS, os.path.join(d, "out"))

    def test_plant_1_a_conditional_line_without_its_not_condition_reds_the_conditional_checks(self):
        text = re.sub(r"(R003 IF action is CREATE-INFO) AND NOT object in \[[^\]]*\]", r"\1", STATE["table"])
        self.assertNotEqual(text, STATE["table"])
        res = self.verify(self._run_table(text))
        red = [c[0] for c in res if not c[1]]
        self.assertTrue(any("conditional line R003" in n for n in red), red)
        self.assertTrue(any(n.startswith("the output pack equals the input") for n in red), red)

    def test_plant_4_a_line_that_matches_no_row_reds_the_run_as_dead(self):
        text = STATE["table"] + "R999 IF action is NO-SUCH-ACTION THEN DROP payload.x\n"
        res = self.verify(self._run_table(text))
        red = [c for c in res if not c[1]]
        self.assertEqual([c[0] for c in red], ["no DEAD line, no inert line"])
        self.assertIn("R999", red[0][2])

    def test_plant_1_and_4_have_a_green_control_in_the_same_harness(self):
        res = self.verify(self._run_table(STATE["table"]))
        self.assertEqual([c[0] for c in res if not c[1]], [])


class TestU6TheLaw(unittest.TestCase):
    def test_the_command_on_the_copy_exits_3_with_the_finding_and_writes_the_table(self):
        d = scratch_dir()
        out = os.path.join(d, "out")
        code, text = run_cli(*cli_args(STATE["copy"], out, "--run"))
        self.assertEqual(code, 3, text[-1500:])
        for name in ("TABLE.txt", "CONSERVATION.txt", "RUN-REPORT.txt"):
            self.assertTrue(os.path.isfile(os.path.join(out, name)), name)
        body = lambda t: t.split("\n\n", 1)[1]                      # the lines and their comments; the header block above them differs only in its pack-sha line
        self.assertEqual(body(read(os.path.join(out, "TABLE.txt")).decode("utf-8")), body(STATE["table"]))
        self.assertNotIn("RED ", read(os.path.join(out, "RUN-REPORT.txt")).decode("utf-8"))
        self.assertEqual(sha(STATE["copy"]), PACK_SHA)

    def test_check_writes_nothing(self):
        d = scratch_dir()
        out = os.path.join(d, "never")
        code, text = run_cli(*cli_args(STATE["copy"], out, "--check"))
        self.assertEqual(code, 3, text[-800:])
        self.assertFalse(os.path.exists(out))

    def test_a_pack_under_src_is_refused_and_nothing_is_written(self):
        d = scratch_dir()
        out = os.path.join(d, "out")
        code, text = run_cli(*cli_args(PACK, out))
        self.assertEqual(code, 2, text[-500:])
        self.assertIn("under src/", text)
        self.assertFalse(os.path.exists(out))

    def test_an_output_folder_under_src_is_refused(self):
        code, text = run_cli(*cli_args(STATE["copy"], os.path.join(REPO, "src", "awigos", "founding", "t2-never-written")))
        self.assertEqual(code, 2, text[-500:])
        self.assertFalse(os.path.exists(os.path.join(REPO, "src", "awigos", "founding", "t2-never-written")))

    def test_run_with_check_is_refused(self):
        code, text = run_cli(*cli_args(STATE["copy"], None, "--check", "--run"))
        self.assertEqual(code, 2, text[-500:])


class TestZZNothingMoved(unittest.TestCase):
    def test_the_real_pack_is_byte_equal_at_the_end(self):
        self.assertEqual(sha(PACK), PACK_SHA)


if __name__ == "__main__":
    unittest.main()
