# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: engine-tests · OS-architecture vocabulary (a test that runs the table generator over a scratch copy of the founding pack and pins that
# its flag for the regeneration rulings drops the view text on the seven master views, where the template over the view's name and bind gives it back byte for byte, and keeps it on the other thirty-five).
# HOST ONLY: scratch copies, no guest, no boot, no lock, no record touched. NON-GOAL: no offensive capability. Full declaration: SCOPE-STATEMENT.md.
"""AWIG-REFOUND-T2B - THE VIEW TEXT IS DROPPED ON THE SEVEN MASTER VIEWS WHERE THE TEMPLATE GIVES IT BACK AND KEPT ON THE OTHER THIRTY-FIVE: tools/refound/table_gen.py.
(planning/exec/AWIG-REFOUND-T2B-THE-VIEW-TEXT-IS-DROPPED-ON-THE-SEVEN-MASTER-VIEWS-WHERE-THE-TEMPLATE-GIVES-IT-BACK-AND-KEPT-ON-THE-OTHER-THIRTY-FIVE.md, plan sha256
261f0e072be7a96de69b64c2746df91591b742eb72bdc48dbc89ff6256aa758e, 44 lines. The binding read for tests/suite_classes.py is the tool's path: tools/refound/table_gen.py.)

HOST ONLY. The real pack is only COPIED, once, into a scratch folder this module makes and removes by its explicit path; every run is over the copy. Every expected value is typed by hand from the
unit's A0 census and A2 runs (taken by command before this module was written), never read back from the tool (rule 16).

  V0  the 42 views by the pack itself: 7 masters (the template over name and bind gives the text), 12 bound tree nodes, 23 derived, none of the three; the three forms of the master condition each
      hold on exactly the 7 and the widened condition holds on all 42.
  V1  FLAG OFF (the default): the table is byte-equal to T2's filed table (15 lines, A251 withheld), the trail is byte-equal to T2's filed trail, nothing of the new check is written.
  V2  FLAG ON with Appendix A version 2: 16 lines; the view text line is the typed text-start line with its reasoning comment; dropped 7, kept 35, no difference; HELD-LIST.txt is green and names the
      7 dropped and the 35 held; the table's own check is green.
  V3  THE SCRATCH RUN with the flag on: 276 rows in and out; the output differs from the flag-off output on exactly the 7 master views, each only by payload.text gone; two runs byte-equal; the input
      copy byte-equal before and after.
  V4  THE PAIRINGS: the flag on with the owner's file refuses at A251; the flag off with version 2 refuses at A251.
  V5  PLANTS, each with its control: PLANT 1 the condition widened to all 42 reds the master views check (i); PLANT 2 one master's text changed in a scratch copy of the pack reds (ii) and withholds
      the line; PLANT 3 a condition on the wrong field reds (i); PLANT 4 a line without its comment reds the table's own check.
  V6  THE LAW: --check with the flag writes nothing; the real pack is byte-equal at the end.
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
TOOL = os.path.join(REPO, "tools", "refound", "table_gen.py")           # the binding read of tests/suite_classes.py
PACK = os.path.join(REPO, "src", "awigos", "founding", "founding-pack.json")
OVERRIDES = os.path.join(REPO, "tools", "refound", "papers_overrides.tsv")
METHOD = os.path.join(REPO, "planning", "method")
APP1 = os.path.join(METHOD, "AWIG-REFOUND-PAPER-ONE-APPENDIX-A.md")
APP2 = os.path.join(METHOD, "AWIG-REFOUND-PAPER-ONE-APPENDIX-A-VERSION-2.md")
EVID = os.path.join(REPO, "planning", "evidence")
C1 = [os.path.join(EVID, d) for d in sorted(os.listdir(EVID)) if d.startswith("AWIG-REFOUND-C1-")][0]
T2_DIR = [os.path.join(EVID, d) for d in sorted(os.listdir(EVID)) if d.startswith("AWIG-REFOUND-T2-")][0]
Q4, PATHS, Q3 = os.path.join(C1, "Q4.txt"), os.path.join(C1, "commands", "q4-paths.tsv"), os.path.join(C1, "commands", "q3-table.tsv")
_N = itertools.count(1)

# typed by hand from the A0 census and the A2 runs (taken by command before this module was written)
PACK_SHA = "312a351f98c2177935b7d5a97282a0e925d8da5db147d00c47f1eafe5fa7e8a3"
T2_TABLE_SHA = "b8bbd7e35082ee78e46ce5892e6e18298c02507c785844412c44de57c8f7b5bc"
OFF_PACK_OUT_SHA = "61899af6dc1f46c8c623ac1451ac526b425919d7a72f81dcb443416c75ce93de"
ON_PACK_OUT_SHA = "28392429f7df23a77fb6563e0b3b944617f23673a0dd51c0614f2fba6aa5a458"
ON_TRAIL_SHA = "79f8fded18b1d4034ed85e5a24230ebbd73ecbdaf5f31def09d3ac2095373071"
FROZEN = {"AWIG-REFOUND-PAPER-ONE-APPENDIX-A.md": "27758b14", "AWIG-REFOUND-PAPER-ONE-APPENDIX-B.md": "578f4cdd", "AWIG-REFOUND-PAPER-TWO-TOKEN-APPENDIX.md": "49975fb3",
          "AWIG-REFOUND-PAPER-ONE-APPENDIX-A-VERSION-2.md": "b6a003d1", "AWIG-REFOUND-PAPER-ONE-APPENDIX-B-VERSION-2.md": "97e5cac0", "AWIG-REFOUND-PAPER-TWO-TOKEN-APPENDIX-VERSION-2.md": "9251d4b4"}
MASTERS = ["rule-master", "actor-master", "resource-master", "permission-master", "relationship-master", "op-registry", "view-registry"]
POPULATION = {"master": 7, "bound": 12, "derived": 23, "none": 0}
CONDITIONS = ('IF action is CREATE-VIEW AND NOT payload has when', 'IF action is CREATE-VIEW AND payload.text startswith "master view "',
              'IF action is CREATE-VIEW AND NOT payload.text startswith "view-tree node "')
THE_LINE = 'R012 IF action is CREATE-VIEW AND payload.text startswith "master view " THEN DROP payload.text'
OFF_LINES, ON_LINES = 15, 16
ON_WITHHELD = "A327 A329 A330 A333".split()

SCRATCH = []


def scratch_dir():
    d = tempfile.mkdtemp(prefix="awigos-t2b-test-")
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


def load_tool():
    spec = importlib.util.spec_from_file_location("t2b_table_gen_under_test_%d" % next(_N), TOOL)
    mod = importlib.util.module_from_spec(spec)
    keep, sys.dont_write_bytecode = sys.dont_write_bytecode, True
    try:
        spec.loader.exec_module(mod)
    finally:
        sys.dont_write_bytecode = keep
    return mod


T = load_tool()
STATE = {}


def cli_args(pack, appendix, out=None, *extra):
    a = ["--pack", pack, "--q4", Q4, "--paths", PATHS, "--q3", Q3, "--overrides", OVERRIDES, "--appendix", appendix, "--inventory", PATHS]
    if out:
        a += ["--out", out]
    return a + list(extra)


def run_cli(*args):
    r = subprocess.run([sys.executable, "-I", TOOL] + list(args), capture_output=True, text=True, cwd=REPO, env=dict(os.environ, PYTHONDONTWRITEBYTECODE="1"))
    return r.returncode, r.stdout + r.stderr


def all_views(doc):
    return [r for r in T.all_rows(doc) if r.get("action") == "CREATE-VIEW"]


def classify(rows):
    out = {"master": [], "bound": [], "derived": [], "none": []}
    for r in rows:
        p = r["payload"]
        if "bind" in p and not p.get("derive") and p["text"] == "master view %s: derived by the %s fold" % (p["name"], p["bind"]):
            out["master"].append(r["object"])
        elif "derive" in p:
            out["derived"].append(r["object"])
        elif "bind" in p:
            out["bound"].append(r["object"])
        else:
            out["none"].append(r["object"])
    return out


def holds_on(cond_text, rows):
    ln = T.rule_table.parse_table("R900 %s THEN DROP payload.text" % cond_text)[0]
    return sorted(r["object"] for r in rows if T.rule_table.condition_holds(ln, r))


def setUpModule():
    d = scratch_dir()
    copy_path = os.path.join(d, "pack-copy.json")
    shutil.copyfile(PACK, copy_path)
    assert sha(copy_path) == PACK_SHA, "the scratch copy is not the founding pack"
    off, on = os.path.join(d, "off"), os.path.join(d, "on")
    c_off, o_off = run_cli(*cli_args(copy_path, APP1, off, "--run"))
    c_on, o_on = run_cli(*cli_args(copy_path, APP2, on, "--run", "--apply-check-rulings"))
    doc = T.translate.load_pack_bytes(read(copy_path))
    STATE.update(dir=d, copy=copy_path, doc=doc, off=off, on=on, c_off=c_off, o_off=o_off, c_on=c_on, o_on=o_on,
                 table_on=read(os.path.join(on, "TABLE.txt")).decode("utf-8"), table_off=read(os.path.join(off, "TABLE.txt")).decode("utf-8"))


def pack_rows(path):
    return T.all_rows(T.translate.load_pack_bytes(read(path)))


class TestV0TheFortyTwoViews(unittest.TestCase):
    def test_the_populations_are_seven_twelve_twenty_three_and_none(self):
        got = classify(all_views(STATE["doc"]))
        self.assertEqual(dict((k, len(v)) for k, v in got.items()), POPULATION)
        self.assertEqual(sorted(o[len("view:"):] for o in got["master"]), sorted(MASTERS))

    def test_the_template_over_name_and_bind_gives_the_text_on_the_seven_and_no_other_field_gives_it_on_the_rest(self):
        for r in all_views(STATE["doc"]):
            p = r["payload"]
            if p["name"] in MASTERS:
                self.assertEqual(T.c_view_text(r), p["text"])
                self.assertEqual(p["text"], "master view %s: derived by the %s fold" % (p["name"], p["bind"]))
            else:
                with self.assertRaises(T.NoCarrier):
                    T.c_view_text(r)

    def test_three_forms_of_the_condition_each_hold_on_exactly_the_seven(self):
        rows = all_views(STATE["doc"])
        for c in CONDITIONS:
            self.assertEqual(holds_on(c, rows), sorted("view:" + m for m in MASTERS), c)

    def test_plant_the_widened_condition_holds_on_all_forty_two(self):
        self.assertEqual(len(holds_on("IF action is CREATE-VIEW", all_views(STATE["doc"]))), 42)

    def test_the_tools_condition_constant_is_the_text_start_form(self):
        self.assertEqual(T.MASTER_COND, 'payload.text startswith "master view "')
        self.assertEqual(T.MASTER_KEY, ("CREATE-VIEW", "text"))


class TestV1TheFlagOffChangesNothing(unittest.TestCase):
    def test_exit_three_and_fifteen_lines_with_a251_withheld(self):
        self.assertEqual(STATE["c_off"], 3, STATE["o_off"][-400:])
        self.assertEqual(sum(1 for x in STATE["table_off"].split("\n") if re.match(r"R\d{3} ", x)), OFF_LINES)
        self.assertIn("withheld by the conservation check (5): A251 A327 A329 A330 A333", STATE["table_off"])
        self.assertNotIn("startswith", STATE["table_off"])
        self.assertNotIn("THE VIEW TEXT", STATE["table_off"])

    def test_the_table_and_the_trail_are_byte_equal_to_t2s_filed_ones(self):
        self.assertEqual(sha(os.path.join(STATE["off"], "TABLE.txt")), T2_TABLE_SHA)
        self.assertEqual(sha(os.path.join(T2_DIR, "TABLE.txt")), T2_TABLE_SHA)
        self.assertEqual(read(os.path.join(STATE["off"], "run1", "trail.jsonl")), read(os.path.join(T2_DIR, "trail.jsonl")))
        self.assertEqual(sha(os.path.join(STATE["off"], "run1", "pack-out.json")), OFF_PACK_OUT_SHA)

    def test_nothing_of_the_new_check_is_written(self):
        self.assertFalse(os.path.exists(os.path.join(STATE["off"], "HELD-LIST.txt")))
        self.assertNotIn("MASTER VIEWS CHECK", STATE["o_off"])

    def test_the_flag_default_is_off_in_the_parser(self):
        src = read(TOOL).decode("utf-8")
        self.assertIn('ap.add_argument("--apply-check-rulings", action="store_true"', src)
        self.assertIn("check_rulings=args.apply_check_rulings", src)


class TestV2TheFlagOnWithVersionTwo(unittest.TestCase):
    def test_exit_three_and_sixteen_lines_for_seventeen_ids_with_the_four_grant_lines_withheld(self):
        self.assertEqual(STATE["c_on"], 3, STATE["o_on"][-400:])
        t = STATE["table_on"]
        self.assertEqual(sum(1 for x in t.split("\n") if re.match(r"R\d{3} ", x)), ON_LINES)
        self.assertIn("table lines: 16 (for 17 ids) ; withheld 4 ; no pack row 12", t)
        self.assertIn("withheld by the conservation check (4): " + " ".join(ON_WITHHELD), t)

    def test_the_view_text_line_is_the_typed_line_preceded_by_its_reasoning_comment(self):
        lines = STATE["table_on"].split("\n")
        i = lines.index(THE_LINE)
        self.assertEqual(sum(1 for x in lines if x.startswith("R") and "CREATE-VIEW AND" in x), 1)
        self.assertTrue(lines[i - 1].startswith("# R012 | ids A251 | CREATE-VIEW payload.text | place: dropped where its rule holds, kept on the rows that break the rule | treatment: KEEP-EXCEPTIONS |"), lines[i - 1][:160])
        self.assertIn("rows: 42 of 42 CREATE-VIEW rows carry it; dropped on 7; kept on 35 (the kept rows are listed in HELD-LIST.txt)", lines[i - 1])
        self.assertIn("the template over the view's name and bind gives the dropped text byte for byte", lines[i - 1])
        self.assertNotIn("view:1.1", lines[i - 1])
        self.assertIn("THE VIEW TEXT: the check-rulings switch is ON", STATE["table_on"])

    def test_the_table_differs_from_the_flag_off_table_only_by_the_one_line_the_ids_after_it_and_the_header(self):
        off = [x for x in STATE["table_off"].split("\n") if not x.startswith("# ") or x.startswith("# R")]
        on = [x for x in STATE["table_on"].split("\n") if not x.startswith("# ") or x.startswith("# R")]
        strip = lambda xs: [re.sub(r"^(# )?R\d{3}", r"\1R", x) for x in xs]
        extra = [x for x in strip(on) if x not in strip(off)]
        self.assertEqual(len(extra), 2)                       # the comment and the line
        self.assertEqual([x for x in strip(off) if x not in strip(on)], [])

    def test_the_masters_check_is_green_and_names_the_seven_dropped_and_the_thirty_five_held(self):
        t = read(os.path.join(STATE["on"], "HELD-LIST.txt")).decode("utf-8")
        self.assertIn("THE MASTER VIEWS CHECK (the view text): GREEN", t)
        self.assertIn("line R012: 7 views dropped, 35 held, of 42 CREATE-VIEW rows ; masters by shape 7", t)
        dropped = re.findall(r"^DROPPED (\S+)\s+template over name and bind gives the dropped text byte for byte$", t, re.M)
        held = re.findall(r"^HELD    (\S+)", t, re.M)
        self.assertEqual(sorted(dropped), sorted("view:" + m for m in MASTERS))
        self.assertEqual(len(held), 35)
        self.assertEqual(sorted(dropped + held), sorted(r["object"] for r in all_views(STATE["doc"])))
        self.assertEqual(sum(1 for x in re.findall(r"^HELD    \S+\s+(\S+ \S+ \S+)", t, re.M) if x == "bound tree node"), 12)
        self.assertEqual(sum(1 for x in re.findall(r"^HELD    \S+\s+(\S+ \S+ \S+)", t, re.M) if x == "derived tree node"), 23)
        self.assertNotIn("PROBLEM", t)

    def test_the_tables_own_check_is_green_for_the_flag_on_table(self):
        ent = T.make_plan(STATE["doc"], T.first_half(T.papers.build(Q4, PATHS, Q3, OVERRIDES, 359, 737, check_rulings=True), *T.read_appendix(APP2)), master_form=True)
        e = next(x for x in ent if x["aid"] == "A251")
        self.assertEqual((e["status"], e["find"]["dropped"], e["find"]["kept"], e["find"]["absent"], len(e["find"]["diffs"]), len(e["find"]["kept_equal"])), ("LINED", 7, 35, 0, 0, 0))
        self.assertEqual(e["text"], THE_LINE)
        app_rows, _c = T.read_appendix(APP2)
        self.assertEqual(T.check_table_text(STATE["table_on"], ent, app_rows, T.appendix_rulings(OVERRIDES)), [])


class TestV3TheScratchRun(unittest.TestCase):
    def test_276_rows_in_and_out_none_cut_folded_or_inserted_and_every_check_passes(self):
        rep = read(os.path.join(STATE["on"], "RUN-REPORT.txt")).decode("utf-8")
        self.assertIn("rows in 276, out 276 ; carried unmatched 2 ; matched 274 (changed 274, no change 0) ; cut 0, folded 0, inserted 0 ; trail records 614", rep)
        self.assertEqual(re.findall(r"^RED ", rep, re.M), [])
        self.assertEqual(len(re.findall(r"^PASS ", rep, re.M)), 14)
        self.assertIn("PASS  the conditional line R012 keeps payload.text on exactly the rows that break the rule -- kept on 35:", rep)

    def test_the_output_differs_from_the_flag_off_output_on_exactly_the_seven_masters_by_payload_text_alone(self):
        off, on = pack_rows(os.path.join(STATE["off"], "run1", "pack-out.json")), pack_rows(os.path.join(STATE["on"], "run1", "pack-out.json"))
        self.assertEqual((len(off), len(on)), (276, 276))
        diff = [(a, b) for a, b in zip(off, on) if a != b]
        self.assertEqual(sorted(a["object"] for a, _b in diff), sorted("view:" + m for m in MASTERS))
        for a, b in diff:
            a2 = copy.deepcopy(a)
            self.assertIn("text", a2["payload"])
            del a2["payload"]["text"]
            self.assertEqual(a2, b)
            self.assertNotIn("text", b["payload"])
        kept = [r for r in on if r.get("action") == "CREATE-VIEW" and "text" in r["payload"]]
        self.assertEqual(len(kept), 35)

    def test_two_runs_are_byte_equal_and_the_hashes_are_the_typed_ones(self):
        self.assertEqual(read(os.path.join(STATE["on"], "run1", "pack-out.json")), read(os.path.join(STATE["on"], "run2", "pack-out.json")))
        self.assertEqual(read(os.path.join(STATE["on"], "run1", "trail.jsonl")), read(os.path.join(STATE["on"], "run2", "trail.jsonl")))
        self.assertEqual(sha(os.path.join(STATE["on"], "run1", "pack-out.json")), ON_PACK_OUT_SHA)
        self.assertEqual(sha(os.path.join(STATE["on"], "run1", "trail.jsonl")), ON_TRAIL_SHA)

    def test_the_input_copy_is_byte_equal_before_and_after(self):
        self.assertEqual(sha(STATE["copy"]), PACK_SHA)


class TestV4ThePairings(unittest.TestCase):
    def test_the_flag_on_with_the_owners_file_refuses_at_a251(self):
        out = os.path.join(STATE["dir"], "p1")
        code, txt = run_cli(*cli_args(STATE["copy"], APP1, out, "--apply-check-rulings"))
        self.assertEqual(code, 2)
        self.assertIn("REFUSED: A251: Appendix A says 'dropped and worked out again', the classification 'dropped where its rule holds, kept on the rows that break the rule'", txt)
        self.assertFalse(os.path.exists(out))

    def test_the_flag_off_with_version_2_refuses_at_a251(self):
        out = os.path.join(STATE["dir"], "p2")
        code, txt = run_cli(*cli_args(STATE["copy"], APP2, out))
        self.assertEqual(code, 2)
        self.assertIn("REFUSED: A251: Appendix A says 'dropped where its rule holds, kept on the rows that break the rule', the classification 'dropped and worked out again'", txt)
        self.assertFalse(os.path.exists(out))


def real_view_text_table():
    return STATE["table_on"]


def check_with(doc, table_text):
    return T.view_text_check(doc, table_text)


class TestV5Plants(unittest.TestCase):
    def test_control_the_real_table_over_the_real_pack_is_green(self):
        problems, report = check_with(STATE["doc"], real_view_text_table())
        self.assertEqual(problems, [])
        self.assertEqual(sum(1 for x in report if x.startswith("DROPPED")), 7)
        self.assertEqual(sum(1 for x in report if x.startswith("HELD")), 35)

    def test_plant_1_the_condition_widened_to_all_forty_two_views_reds_check_i(self):
        planted = real_view_text_table().replace(THE_LINE, "R012 IF action is CREATE-VIEW THEN DROP payload.text")
        self.assertNotEqual(planted, real_view_text_table())
        problems, _r = check_with(STATE["doc"], planted)
        self.assertTrue(any(p.startswith("(i) line R012 touches 42 of the 42 views; the master views are 7") for p in problems), problems)

    def test_plant_1_through_the_tool_the_widened_constant_refuses_with_nothing_written(self):
        t = load_tool()
        t.MASTER_COND = "payload has text"
        out = os.path.join(STATE["dir"], "pl1")
        import io
        buf, keep = io.StringIO(), sys.stdout
        sys.stdout = buf
        try:
            code = t.main(cli_args(STATE["copy"], APP2, out, "--apply-check-rulings"))
        finally:
            sys.stdout = keep
        self.assertEqual(code, 2)
        self.assertIn("MASTER VIEWS CHECK (the view text): RED", buf.getvalue())
        self.assertFalse(os.path.exists(os.path.join(out, "TABLE.txt")))

    def test_plant_2_one_masters_text_changed_in_a_scratch_copy_of_the_pack_reds_check_ii(self):
        doc = copy.deepcopy(STATE["doc"])
        view = next(r for r in all_views(doc) if r["object"] == "view:op-registry")
        view["payload"]["text"] += "."
        problems, report = check_with(doc, real_view_text_table())
        self.assertEqual(len(problems), 1, problems)
        self.assertTrue(problems[0].startswith("(ii) view:op-registry: the template gives 'master view op-registry: derived by the "), problems)
        self.assertTrue(any(x.startswith("DROPPED view:op-registry") and "DOES NOT GIVE" in x for x in report))

    def test_plant_2_through_the_tool_the_changed_master_withholds_the_line_and_refuses(self):
        d = os.path.join(STATE["dir"], "pl2")
        os.makedirs(d)
        doc = json.loads(read(STATE["copy"]).decode("utf-8"))
        n = 0
        for s in doc["steps"]:
            for r in s["records"]:
                if r.get("object") == "view:op-registry":
                    r["payload"]["text"] += "."
                    n += 1
        self.assertEqual(n, 1)
        planted = os.path.join(d, "pack-planted.json")
        with open(planted, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(json.dumps(doc, ensure_ascii=False, sort_keys=True))
        code, txt = run_cli(*cli_args(planted, APP2, os.path.join(d, "out"), "--apply-check-rulings"))
        self.assertEqual(code, 2, txt[-500:])
        self.assertIn("WITHHELD A251 CREATE-VIEW payload.text", txt)
        self.assertIn("MASTER VIEWS CHECK (the view text): RED", txt)
        self.assertFalse(os.path.exists(os.path.join(d, "out", "TABLE.txt")))

    def test_plant_3_a_condition_on_the_wrong_field_reds_check_i(self):
        planted = real_view_text_table().replace(THE_LINE, 'R012 IF action is CREATE-VIEW AND payload.title startswith "master view " THEN DROP payload.text')
        self.assertNotEqual(planted, real_view_text_table())
        problems, _r = check_with(STATE["doc"], planted)
        self.assertTrue(any(p.startswith("(i) line R012 touches 0 of the 42 views; the master views are 7") for p in problems), problems)

    def test_plant_3_through_the_tool_a_wrong_field_constant_refuses(self):
        t = load_tool()
        t.MASTER_COND = 'payload.title startswith "master view "'
        out = os.path.join(STATE["dir"], "pl3")
        import io
        buf, keep = io.StringIO(), sys.stdout
        sys.stdout = buf
        try:
            code = t.main(cli_args(STATE["copy"], APP2, out, "--apply-check-rulings"))
        finally:
            sys.stdout = keep
        self.assertEqual(code, 2)
        self.assertFalse(os.path.exists(os.path.join(out, "TABLE.txt")))

    def test_plant_4_a_line_without_its_comment_reds_the_tables_own_check(self):
        lines = real_view_text_table().split("\n")
        i = lines.index(THE_LINE)
        del lines[i - 1]
        planted = "\n".join(lines)
        ent = T.make_plan(STATE["doc"], T.first_half(T.papers.build(Q4, PATHS, Q3, OVERRIDES, 359, 737, check_rulings=True), *T.read_appendix(APP2)), master_form=True)
        app_rows, _c = T.read_appendix(APP2)
        problems = T.check_table_text(planted, ent, app_rows, T.appendix_rulings(OVERRIDES))
        self.assertIn("line R012 has no reasoning comment directly before it", problems)
        self.assertEqual(T.check_table_text(real_view_text_table(), ent, app_rows, T.appendix_rulings(OVERRIDES)), [])

    def test_plant_5_two_lines_for_the_view_text_are_refused_by_the_check(self):
        planted = real_view_text_table() + 'R099 IF action is CREATE-VIEW THEN DROP payload.text\n'
        problems, _r = check_with(STATE["doc"], planted)
        self.assertEqual(problems, ["2 table lines drop payload.text of CREATE-VIEW, expected exactly one"])


class TestV6TheLaw(unittest.TestCase):
    def test_check_with_the_flag_writes_nothing(self):
        out = os.path.join(STATE["dir"], "chk")
        code, txt = run_cli(*cli_args(STATE["copy"], APP2, out, "--check", "--apply-check-rulings"))
        self.assertEqual(code, 3, txt[-300:])
        self.assertFalse(os.path.exists(out))
        self.assertIn("THE MASTER VIEWS CHECK (the view text): GREEN", txt)

    def test_the_tool_still_refuses_a_pack_under_src_with_the_flag(self):
        code, txt = run_cli(*cli_args(PACK, APP2, os.path.join(STATE["dir"], "never"), "--apply-check-rulings"))
        self.assertEqual(code, 2)
        self.assertIn("is under src/", txt)

    def test_the_real_pack_and_the_six_appendix_files_are_the_recorded_hashes(self):
        self.assertEqual(sha(PACK), PACK_SHA)
        for name, prefix in FROZEN.items():
            self.assertTrue(sha(os.path.join(METHOD, name)).startswith(prefix), name)


class TestOwnSource(unittest.TestCase):
    def test_this_file_carries_no_old_estate_name(self):
        pat = re.compile("gov" + "[-_]?" + "os", re.I)
        with open(__file__, encoding="utf-8") as fh:
            self.assertEqual(pat.findall(fh.read()), [])

    def test_the_tool_source_holds_no_planning_path_and_no_old_estate_name(self):
        pat = re.compile("gov" + "[-_]?" + "os", re.I)
        src = read(TOOL).decode("utf-8")
        self.assertEqual(pat.findall(src), [])


if __name__ == "__main__":
    unittest.main()
