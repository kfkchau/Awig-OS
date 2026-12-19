# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: engine-tests · OS-architecture vocabulary (a script that proves, over a scratch copy of the founding pack, that an operation's object template is given back by three kinds of rows of the table's output: the naming input's landing in the object field, the object's kind as one attribute row, a constant object as one parameter row; each in a band of line ids of its own). HOST ONLY: scratch copies, no guest, no boot, no lock.
# NON-GOAL: no offensive capability. Full declaration: SCOPE-STATEMENT.md.
"""SW6E BUILD 3B (items 2 and 3) - THE THREE FACTS OF AN OBJECT TEMPLATE ARE ROWS: tools/refound/table_gen.py, part O1 (the band from O1F_FIRST).
The plan: planning/exec/AWIG-SW6E-BUILD-3B-THREE-FACTS-OF-A-DECLARATION-ARE-STEP-ONES-ROWS.md with archi's marks [A2] and his strike at board :13052 (items 2 and 3 alone).

  V1  THE ROWS GIVE THE TEMPLATE BACK: for each of the 22 operations of the pack that carry object_derive, the template rebuilds exactly from the rows (the kind row, the naming inputs' object and target landings, the constant row), and the generator's own reading
      (rules_as_regions.Op: the kind and the constant) equals the rows' reading. The control reads the same facts from the OLD definitions.
  V2  THE BAND: every new line stands from O1F_FIRST up; the lines the part wrote before are the same, id for id and text for text, with the band off and on; the band is 58 lines (typed from the A0 census, by hand).
  V3  THE PART'S OWN CHECKS: with the band forced on over the plain table, the part's run is green (oracle, inverse, trail, paths), two runs byte-equal.
  V4  OFF IS OFF: the switch follows the round flag; off, the table is the table the part wrote before.
  V5  PLANTS: a kind row, a landing row and a constant row each dropped from the table, and one kind label changed, make the rebuilt template differ from the old one; the control does not. A template of another form and a constant with two birth rows are refused.
"""
import contextlib
import copy
import importlib.util
import io
import json
import os
import re
import shutil
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
TOOL = os.path.join(REPO, "tools", "refound", "table_gen.py")
RAR_PATH = os.path.join(REPO, "tools", "constitution", "rules_as_regions.py")
PACK = os.path.join(REPO, "src", "awigos", "founding", "founding-pack.json")
C1 = os.path.join(REPO, "planning", "evidence", "AWIG-REFOUND-C1-THE-CALL-CENSUS-THE-PAYLOAD-FIELD-CENSUS-AND-THE-PILOT-FIT-SPIKE")
Q4, PATHS, Q3 = os.path.join(C1, "Q4.txt"), os.path.join(C1, "commands", "q4-paths.tsv"), os.path.join(C1, "commands", "q3-table.tsv")
OVERRIDES = os.path.join(REPO, "tools", "refound", "papers_overrides.tsv")
APPENDIX = os.path.join(REPO, "planning", "method", "AWIG-REFOUND-PAPER-ONE-APPENDIX-A.md")


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


TG = load("awigos_b3b_table_gen", TOOL)
STATE = {}
N_TEMPLATES, N_BAND = 22, 58          # typed by hand from the A0 census: 22 templates of the pack; 15 births + 22 kind rows + 17 landing rows + 4 constant rows


def run_part(out, facts):
    """The part's own command over a copy of the pack, the band forced on or off. -> (exit code, printed text)."""
    saved = TG.O1_FACTS
    TG.O1_FACTS = facts
    buf = io.StringIO()
    try:
        with contextlib.redirect_stdout(buf):
            code = TG.main(["--pack", STATE["copy"], "--q4", Q4, "--paths", PATHS, "--q3", Q3, "--overrides", OVERRIDES, "--appendix", APPENDIX, "--inventory", PATHS, "--out", out, "--o1", "--run"])
    finally:
        TG.O1_FACTS = saved
    return code, buf.getvalue()


def rows_of(path):
    with open(path, encoding="utf-8") as fh:
        doc = json.load(fh)
    return [r for s in doc["steps"] for r in s["records"]]


def facts_from_rows(rows):
    """{operation object: the template its rows give back}. Written here, apart from the tool: the kind row, the landings in the object and target fields, the constant row."""
    kind, const, lands = {}, {}, {}
    for r in rows:
        if r.get("action") == "parameter" and r.get("target") == "param:object-kind":
            kind[r["object"]] = r["payload"]["value"][len("label:object-kind:object-of-"):]
        elif r.get("action") == "parameter" and r.get("target") == "param:object-const":
            const[r["object"]] = r["payload"]["value"]
        elif r.get("action") == "declare-input" and (r.get("payload") or {}).get("lands_in") in ("object", "target"):
            lands.setdefault(r["object"], {}).setdefault(r["payload"]["lands_in"], []).append(r["target"][len("param:"):])
    out = {}
    for op, k in kind.items():
        if op in const:
            out[op] = const[op]
        else:
            names = lands.get(op, {}).get("object", []) + lands.get(op, {}).get("target", [])
            out[op] = k + ":" + ":".join("{%s}" % n for n in names)
    return out


def old_templates():
    with open(PACK, encoding="utf-8") as fh:
        doc = json.load(fh)
    return dict((r["object"], r["payload"]["definition"]["object_derive"]["tpl"]) for s in doc["steps"] for r in s["records"] if r["action"] == "CREATE-OP" and "object_derive" in r["payload"]["definition"])


def setUpModule():
    STATE["dir"] = tempfile.mkdtemp(prefix="b3b-")
    STATE["copy"] = os.path.join(STATE["dir"], "pack.json")
    shutil.copyfile(PACK, STATE["copy"])
    STATE["on"] = os.path.join(STATE["dir"], "on")
    STATE["off"] = os.path.join(STATE["dir"], "off")
    STATE["code_on"], STATE["text_on"] = run_part(STATE["on"], True)
    STATE["code_off"], STATE["text_off"] = run_part(STATE["off"], False)


def tearDownModule():
    shutil.rmtree(STATE["dir"], ignore_errors=True)


def table_lines(d):
    with open(os.path.join(d, "TABLE.txt"), encoding="utf-8") as fh:
        return [ln for ln in fh.read().split("\n") if re.match(r"R\d+ ", ln)]


class TestV1TheRowsGiveTheTemplateBack(unittest.TestCase):
    def test_the_old_pack_has_22_templates(self):
        self.assertEqual(len(old_templates()), N_TEMPLATES)

    def test_each_template_rebuilds_from_the_rows(self):
        got = facts_from_rows(rows_of(os.path.join(STATE["on"], "run1", "pack-out.json")))
        want = dict(("op:" + k[3:] if not k.startswith("op:") else k, v) for k, v in old_templates().items())
        self.assertEqual(got, want)

    def test_the_generators_reading_equals_the_rows_reading(self):
        rar = load("awigos_b3b_rar", RAR_PATH)
        got = facts_from_rows(rows_of(os.path.join(STATE["on"], "run1", "pack-out.json")))
        with open(PACK, encoding="utf-8") as fh:
            doc = json.load(fh)
        n = 0
        for s in doc["steps"]:
            for r in s["records"]:
                if r["action"] != "CREATE-OP" or "object_derive" not in r["payload"]["definition"]:
                    continue
                op = rar.Op(r["payload"]["name"], r["payload"]["definition"], "ordinary", "x")
                tpl = got[r["object"]]
                self.assertEqual(op.obj_kind, rar.Op._clean(tpl.split(":")[0]))
                c = op.constant_template()
                self.assertEqual(c[1] if c else None, tpl if "{" not in tpl else None)
                n += 1
        self.assertEqual(n, 22)

    def test_the_counts_of_the_three_facts(self):
        rows = rows_of(os.path.join(STATE["on"], "run1", "pack-out.json"))
        self.assertEqual(sum(1 for r in rows if r.get("target") == "param:object-kind"), 22)
        self.assertEqual(sum(1 for r in rows if r.get("target") == "param:object-const"), 4)


class TestV2TheBand(unittest.TestCase):
    def test_every_new_line_stands_in_the_band_and_no_old_line_moves(self):
        on, off = table_lines(STATE["on"]), table_lines(STATE["off"])
        self.assertEqual(on[:len(off)], off)
        new = on[len(off):]
        self.assertEqual(len(new), N_BAND)
        ids = [int(re.match(r"R(\d+) ", ln).group(1)) for ln in new]
        self.assertEqual(ids, list(range(TG.O1F_FIRST, TG.O1F_FIRST + N_BAND)))
        self.assertGreater(TG.O1F_FIRST, 9983)

    def test_the_band_is_clear_of_every_other_band(self):
        for lo in (TG.TH1_LIT_FIRST, TG.TH1B_LANDING_FIRST, TG.RR1E_LEVELS_FIRST, TG.NB1_FIRST, TG.RR1E_FIRST, TG.RR1M_FIRST):
            self.assertLess(lo, TG.O1F_FIRST)

    def test_kinds_by_count(self):
        k = {}
        for ln in table_lines(STATE["on"])[len(table_lines(STATE["off"])):]:
            m = re.search(r'"action":"([^"]+)","object":"([^"]+)"(?:,"target":"([^"]+)")?', ln)
            key = (m.group(1), m.group(3) if m.group(1) == "parameter" else (m.group(3) or "birth"))
            k[key] = k.get(key, 0) + 1
        self.assertEqual(k[("parameter", "param:object-kind")], 22)
        self.assertEqual(k[("parameter", "param:object-const")], 4)
        self.assertEqual(sum(v for (a, _t), v in k.items() if a == "declare-input"), 17)
        self.assertEqual(k[("found-name", "birth")], 15)


class TestV3TheOwnChecks(unittest.TestCase):
    def test_the_run_is_green(self):
        self.assertIn(STATE["code_on"], (0, 3), STATE["text_on"][-600:])          # exit 3 is the part's own "green with rules no row of the pack creates, listed"
        with open(os.path.join(STATE["on"], "RUN-REPORT.txt"), encoding="utf-8") as fh:
            rep = fh.read()
        self.assertEqual(len(re.findall(r"^RED ", rep, flags=re.M)), 0)
        self.assertIn("oracle compared whole", rep)

    def test_off_is_green_and_has_no_band(self):
        self.assertIn(STATE["code_off"], (0, 3))
        self.assertFalse([ln for ln in table_lines(STATE["off"]) if int(re.match(r"R(\d+) ", ln).group(1)) >= TG.O1F_FIRST])


class TestV4OffIsOff(unittest.TestCase):
    def test_the_switch_follows_the_round_flag(self):
        saved_f, saved_l = TG.O1_FACTS, TG.TH1_LANDING
        try:
            TG.O1_FACTS = None
            TG.TH1_LANDING = False
            self.assertFalse(TG.o1f_on())
            TG.TH1_LANDING = True
            self.assertTrue(TG.o1f_on())
            TG.O1_FACTS = False
            self.assertFalse(TG.o1f_on())
        finally:
            TG.O1_FACTS, TG.TH1_LANDING = saved_f, saved_l


class TestV5Plants(unittest.TestCase):
    def rebuild(self, table_text):
        d = os.path.join(STATE["dir"], "plant%d" % len(os.listdir(STATE["dir"])))
        os.makedirs(d)
        p = os.path.join(d, "table.txt")
        with open(p, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(table_text)
        out = TG.run_scratch(STATE["copy"], p, PATHS, os.path.join(d, "out"))[2]
        return facts_from_rows(TG.all_rows(out))

    def combined(self):
        with open(os.path.join(STATE["on"], "COMBINED-TABLE.txt"), encoding="utf-8") as fh:
            return fh.read()

    def want(self):
        return dict(old_templates())

    def test_control(self):
        self.assertEqual(self.rebuild(self.combined()), self.want())

    def drop(self, pattern):
        lines = self.combined().split("\n")
        hit = [i for i, ln in enumerate(lines) if re.match(r"R1\d{4} ", ln) and re.search(pattern, ln)]
        self.assertEqual(len(hit), 1, pattern)
        del lines[hit[0]]
        return "\n".join(lines)

    def test_plant_a_kind_row_dropped(self):
        got = self.rebuild(self.drop(r'"object":"@object","target":"param:object-kind".*label:object-kind:object-of-role'))
        self.assertNotEqual(got, self.want())
        self.assertNotIn("op:CREATE-ROLE", got)

    def test_plant_a_landing_row_dropped(self):
        got = self.rebuild(self.drop(r'object is "op:CREATE-ROLE" THEN INSERT AFTER row WITH .*"declare-input".*"lands_in":"object"'))
        self.assertNotEqual(got, self.want())

    def test_plant_a_constant_row_dropped(self):
        got = self.rebuild(self.drop(r'param:object-const.*"value":"system:clock"'))
        self.assertNotEqual(got, self.want())

    def test_plant_a_label_changed(self):
        lines = self.combined().split("\n")
        hit = [i for i, ln in enumerate(lines) if re.match(r"R1\d{4} ", ln) and '"target":"param:object-kind"' in ln and "label:object-kind:object-of-role" in ln]
        self.assertEqual(len(hit), 1)
        lines[hit[0]] = lines[hit[0]].replace("label:object-kind:object-of-role", "label:object-kind:object-of-rolx")
        got = self.rebuild("\n".join(lines))
        self.assertNotEqual(got, self.want())
        self.assertEqual(got["op:CREATE-ROLE"], "rolx:{name}")

    def test_a_template_of_another_form_is_refused(self):
        doc = TG.translate.load_pack_bytes(open(PACK, "rb").read() if False else __import__("pathlib").Path(PACK).read_bytes())
        rows = TG.all_rows(doc)
        idx = [i for i, r in enumerate(rows) if r.get("action") == "CREATE-OP"]
        bad = copy.deepcopy(rows)
        for i in idx:
            if "object_derive" in bad[i]["payload"]["definition"]:
                bad[i]["payload"]["definition"]["object_derive"]["tpl"] = "space:{name}-{x}"
                break
        with self.assertRaises(TG.Refusal):
            TG.o1f_lines(bad, idx, set(), set())

    def test_a_constant_with_two_birth_rows_is_refused(self):
        doc = TG.translate.load_pack_bytes(open(PACK, "rb").read() if False else __import__("pathlib").Path(PACK).read_bytes())
        rows = TG.all_rows(doc)
        idx = [i for i, r in enumerate(rows) if r.get("action") == "CREATE-OP"]
        bad = copy.deepcopy(rows) + [dict(r) for r in rows if r.get("object") == "system:clock"]
        with self.assertRaises(TG.Refusal):
            TG.o1f_lines(bad, idx, set(), set())

    def test_a_name_already_held_is_refused(self):
        doc = TG.translate.load_pack_bytes(open(PACK, "rb").read() if False else __import__("pathlib").Path(PACK).read_bytes())
        rows = TG.all_rows(doc)
        idx = [i for i, r in enumerate(rows) if r.get("action") == "CREATE-OP"]
        with self.assertRaises(TG.Refusal):
            TG.o1f_lines(rows, idx, set(["param:object-kind"]), set())


if __name__ == "__main__":
    unittest.main()
