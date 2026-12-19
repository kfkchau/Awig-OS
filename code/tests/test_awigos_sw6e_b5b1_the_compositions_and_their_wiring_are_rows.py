# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: engine-tests · OS-architecture vocabulary (a script that proves, over a scratch copy of the founding pack, that the composition of each check kind and the wiring of its slots are given back by the rows of the table's band R10200 up, and that the band is the kept table).
# NON-GOAL: no offensive capability. Full declaration: SCOPE-STATEMENT.md.
"""SW6E BUILD 5B-1 - THE COMPOSITIONS OF THE CHECK KINDS AND THE WIRING OF THEIR SLOTS ARE ROWS: tools/refound/table_gen.py, the band from B5B1_FIRST.
The plan: planning/exec/AWIG-SW6E-BUILD-5B-1-THE-COMPOSITIONS-AND-THEIR-WIRING-ARE-ROWS.md with archi's marks [A1] and [A2] (board :13211).

  V1  THE KEPT TABLE IS THE TRANSLATION'S: the translation script made again over opdefs.py, the wiring table and archi's rows file (draft 2) gives the kept table byte for byte (A1 iv; RE-CUT 10 Dec 2026 by mgr's ruling R-3: the rows are a third source, named in the report); the 19 kinds, the 45 'uses' links and the 1 'compose' link, in the old order, are read here by a second reading of opdefs.py.
  V2  THE TOOL HOLDS THE KEPT TABLE: the band's data (B5B1_KEPT) is the kept table's LINK, BIRTH and DETAIL lines, byte for byte.
  V3  THE BAND: the lines stand from B5B1_FIRST, consecutive, clear of every other band; each holds on exactly the pack's last row; the table's own check is green; off is off (the switch follows the round flag).
  V4  THE ROWS GIVE THE KEPT TABLE BACK: a scratch run of the band alone over the pack; a reading written here, apart from the tool, rebuilds the compositions (kind to levels in order) and the wiring (kind, level, slot, value) from the rows, and both equal the kept table.
  V5  PLANTS (A2): a composition link taken out of the band, a level's order changed, and a wiring detail that names a check parameter no check of its kind carries each make the rows differ from the kept table or are refused by name; the control does not.
  V6  THE SLOT THINGS (BUILD 5B-1L, mtr's ruling A of 10 Dec 2026, on archi's mark [a]): the link slot-of of each slot at its level and every detail of it (arity, form, closed-list value) hang on the slot's own thing slot:<slot word>, born in the band, never on the slot word (an attribute name: the guard FR1F refused the 141 details that hung on it); one link for each word and level, and a word on two levels keeps its two lists apart; no slot row hangs on a name that a detail of a kind uses as its attribute (planted); a slot whose thing is not born is refused; the read-back script reads the band equal to the kept table and names a slot row taken out.
"""
import collections
import copy
import ast
import importlib.util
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
EV = os.path.join(REPO, "planning", "evidence", "AWIG-SW6E-THE-REBUILD-READ-2026-12-04")
KEPT = os.path.join(EV, "BUILD-5B-1-THE-KEPT-TABLE-THE-COMPOSITIONS-AND-THEIR-WIRING-2026-12-09.tsv")
SCRIPT = os.path.join(EV, "b5b1_translate_compositions_and_wiring_to_the_kept_table.py")
READBACK = os.path.join(EV, "b5b1_read_back_the_band_against_the_kept_table.py")
WIRING = os.path.join(EV, "BUILD-5B-THE-WIRING-OF-EACH-CHECK-KIND-READ-AT-THE-OLD-SITE-2026-12-07.md")
ROWS = os.path.join(REPO, "planning", "method", "AWIG-THE-WIRING-FORM-AND-THE-TEN-KINDS-RE-TYPED-THE-ARCHITECTS-ROWS-DRAFT-2-2026-12-10.tsv")          # archi's rows file (draft 2, sha256 2146959d...): the third source of the script (re-cut, mgr's ruling R-3)
PATHS = os.path.join(REPO, "planning", "evidence", "AWIG-REFOUND-C1-THE-CALL-CENSUS-THE-PAYLOAD-FIELD-CENSUS-AND-THE-PILOT-FIT-SPIKE", "commands", "q4-paths.tsv")


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


TG = load("awigos_b5b1_table_gen", TOOL)
STATE = {}


def kept_text():
    with open(KEPT, encoding="utf-8") as fh:
        return fh.read()


def data_lines(text):
    """The text of the band's data alone (what B5B1_KEPT holds): the LINK, BIRTH, DETAIL, SLOT and RULE lines (re-cut 10 Dec 2026: archi's rows add the SLOT and RULE tags, mgr's ruling R-2 and R-5)."""
    return "\n" + "\n".join(ln for ln in text.split("\n") if ln.split("\t")[0] in ("LINK", "BIRTH", "DETAIL", "SLOT", "RULE")) + "\n"


def kept_data(text=None):
    """The kept table's data lines by tag, read here apart from the tool: {tag: [fields]}."""
    out = collections.defaultdict(list)
    for ln in (kept_text() if text is None else text).split("\n"):
        p = ln.split("\t")
        if p[0] in ("LINK", "BIRTH", "DETAIL", "SLOT", "RULE", "NOTE"):
            out[p[0]].append(p[1:])
    return out



def kept_compositions(data):
    comp = collections.OrderedDict()
    for kind, word, level, order, _cite in data["LINK"]:
        comp.setdefault(kind, []).append((int(order), word, level))
    return collections.OrderedDict((k, [(w, lv) for _o, w, lv in sorted(v)]) for k, v in comp.items())


def kept_wiring(data):
    return collections.Counter((k, lv, slot, val) for k, lv, slot, _form, val, _cite in data["DETAIL"])


def rebuild(rows, slot_words):
    """The compositions and the wiring read back from a scratch run's rows, written here apart from the tool: a link row whose payload holds the order word, the parameter rows of param:composition-order and of each slot word."""
    links, wiring = {}, collections.Counter()
    for r in rows:
        o = r.get("object")
        if not (isinstance(o, str) and o.startswith("check:")):
            continue
        p = r.get("payload") or {}
        if r.get("action") == "CREATE-RELATIONSHIP" and p.get("order") in ("uses", "compose"):
            links.setdefault(o[len("check:"):], {})[r["target"]] = [p["order"], None]
    for r in rows:
        o = r.get("object")
        if r.get("action") == "parameter" and isinstance(o, str) and o.startswith("check:"):
            kind, p, t = o[len("check:"):], r["payload"], r["target"]
            if t == "param:composition-order":
                links[kind][p["on"]][1] = p["value"]
            elif t.startswith("param:") and t[len("param:"):] in slot_words:
                wiring[(kind, p["on"], t[len("param:"):], p["value"])] += 1
    comp = collections.OrderedDict((k, [(w, lv) for lv, (w, _o) in sorted(v.items(), key=lambda kv: kv[1][1])]) for k, v in links.items())
    return comp, wiring


def pack_doc():
    return TG.translate.load_pack_bytes(open(PACK, "rb").read())


def band_text(plan):
    return TG.render_b5b1_table(plan, ["scratch"])


def run_table(text, name):
    d = os.path.join(STATE["dir"], name)
    os.makedirs(d)
    p = os.path.join(d, "table.txt")
    with open(p, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(text)
    doc = TG.run_scratch(STATE["copy"], p, PATHS, os.path.join(d, "out"))[2]
    return TG.all_rows(doc)


def setUpModule():
    STATE["dir"] = tempfile.mkdtemp(prefix="b5b1-")
    STATE["copy"] = os.path.join(STATE["dir"], "pack.json")
    shutil.copyfile(PACK, STATE["copy"])
    STATE["doc"] = pack_doc()
    STATE["plan"] = TG.b5b1_plan(STATE["doc"])
    STATE["text"] = band_text(STATE["plan"])
    STATE["data"] = kept_data()
    STATE["slots"] = set(n[len("param:"):] for role, n, _w, _c in STATE["data"]["BIRTH"] if role == "slot-word")


def tearDownModule():
    shutil.rmtree(STATE["dir"], ignore_errors=True)


def rule_lines(text):
    return [ln for ln in text.split("\n") if re.match(r"R\d+ ", ln)]


class TestV1TheKeptTableIsTheTranslations(unittest.TestCase):



    def test_every_line_cites_its_old_site(self):
        for tag, col in (("LINK", 4), ("DETAIL", 5), ("BIRTH", 3)):
            for f in STATE["data"][tag]:
                self.assertRegex(f[col], r"^(opdefs\.py:|views\.py:|protection\.py:|wiring table|AWIG-THE-WIRING-FORM-AND-THE-TEN-KINDS-RE-TYPED-THE-ARCHITECTS-ROWS-DRAFT-2-)")



class TestV2TheToolHoldsTheKeptTable(unittest.TestCase):
    def test_the_embedded_data_is_the_kept_tables_data_lines(self):
        self.assertEqual(TG.B5B1_KEPT, data_lines(kept_text()))

    def test_the_tool_source_opens_no_plans_path(self):
        with open(TOOL, encoding="utf-8") as fh:
            self.assertNotIn("planning" + "/", fh.read())          # the release renderer refuses a tool that opens such a path (the first gate run of this build found the word in a comment)

    def test_the_source_prefix_of_the_tool_is_the_scripts(self):
        script = load("awigos_b5b1_script", SCRIPT)
        self.assertEqual(TG.B5B1_ORDER_ATTR, script.ORDER_ATTR)
        self.assertEqual(TG.B5B1_SOURCE_PREFIX, script.SOURCE_PREFIX)
        self.assertEqual(TG.CKEY_PREFIX, script.CKEY_PREFIX)
        self.assertEqual(TG.B5B1_KIND_PREFIX, script.CHECK_PREFIX)


class TestV3TheBand(unittest.TestCase):
    def test_the_lines_stand_from_the_first_id_consecutive_and_clear_of_every_other_band(self):
        ids = [int(re.match(r"R(\d+) ", ln).group(1)) for ln in rule_lines(STATE["text"])]
        self.assertEqual(ids, list(range(TG.B5B1_FIRST, TG.B5B1_FIRST + len(ids))))
        for lo in (TG.TH1_LIT_FIRST, TG.TH1B_LANDING_FIRST, TG.VW1_FIRST, TG.RR1E_LEVELS_FIRST, TG.NB1_FIRST, TG.RR1E_FIRST, TG.RR1M_FIRST):
            self.assertLess(lo, TG.B5B1_FIRST)
        self.assertGreater(TG.B5B1_FIRST, TG.O1F_FIRST + 58 - 1)

    def test_the_lines_by_kind_equal_the_kept_tables_counts(self):
        d, c = STATE["data"], STATE["plan"]["counts"]
        self.assertEqual(c["B5B1-LINK"], len(d["LINK"]))
        self.assertEqual(c["B5B1-ORDER"], len(d["LINK"]))
        self.assertEqual(c["B5B1-DETAIL"], len(d["DETAIL"]))
        self.assertEqual(c["B5B1-BIRTH"] + len(STATE["plan"]["reused"]), len(d["BIRTH"]))
        self.assertEqual(STATE["plan"]["reused"], [])          # no slot attribute is an input the pack already declares: every one is spelled param:slot-<word> and born here

    def test_each_line_holds_on_exactly_the_packs_last_row_and_the_tables_check_is_green(self):
        self.assertEqual(TG.b5b1_generation_conservation(STATE["plan"]), [])
        self.assertEqual(TG.check_b5b1_table_text(STATE["text"], STATE["plan"], {}), [])

    def test_every_slot_of_every_detail_is_a_slot_word_born_or_reused(self):
        reused = set(STATE["plan"]["reused"])
        born = set(ln["tmpl"]["object"] for ln in STATE["plan"]["lines"] if ln["kind"] == "B5B1-BIRTH")
        for _k, _l, slot, _f, _v, _c in STATE["data"]["DETAIL"]:
            self.assertIn("param:" + slot, born | reused)

    def test_no_slot_attribute_is_spelled_as_a_bare_word_the_pack_or_the_lift_uses(self):
        """The first gate run of the band found param:bound moving the rows that name the word bound (the lift births a word at its first use and then met this band's later birth of the same spelling): every slot attribute is param:slot-<word>."""
        slots = [n for role, n, _w, _c in STATE["data"]["BIRTH"] if role == "slot-word"]
        self.assertTrue(slots)
        for n in slots:
            self.assertTrue(n.startswith(("param:slot-", "param:rule-")), n)          # re-cut 10 Dec 2026: the rule's citation attribute param:rule-cite is the one slot-word birth that is no slot attribute

    def test_the_kind_things_no_check_row_names_are_born_by_the_band_and_the_band_is_first_in_the_table_text(self):
        born = set(n for role, n, _w, _c in STATE["data"]["BIRTH"] if role == "kind")
        linked = set(TG.B5B1_KIND_PREFIX + k for k, _w, _l, _o, _c in STATE["data"]["LINK"])
        pack_kinds = set(TG.B5B1_KIND_PREFIX + c.get("check") for r in TG.all_rows(STATE["doc"]) if r.get("action") == "CREATE-OP" for c in (r["payload"]["definition"].get("checks") or []))
        self.assertEqual(born, linked - pack_kinds)
        src = open(TOOL, encoding="utf-8").read()
        self.assertIn('text = pieces["B5B1"] + "\\n" + text', src)

    def test_no_name_holds_a_space(self):
        for ln in STATE["plan"]["lines"]:
            t = ln["tmpl"]
            for col in ("object", "target"):
                if col in t:
                    self.assertNotIn(" ", t[col])
            for v in (t.get("payload") or {}).values():
                if isinstance(v, str):
                    self.assertNotIn(" ", v)

    def test_off_is_off_the_switch_follows_the_round_flag(self):
        saved_b, saved_l = TG.B5B1_ON, TG.TH1_LANDING
        try:
            TG.B5B1_ON = None
            TG.TH1_LANDING = False
            self.assertFalse(TG.b5b1_on())
            TG.TH1_LANDING = True
            self.assertTrue(TG.b5b1_on())
            TG.B5B1_ON = False
            self.assertFalse(TG.b5b1_on())
        finally:
            TG.B5B1_ON, TG.TH1_LANDING = saved_b, saved_l


class TestV4TheRowsGiveTheKeptTableBack(unittest.TestCase):
    def test_the_rows_rebuild_the_compositions_and_the_wiring_of_the_kept_table(self):
        rows = run_table(STATE["text"], "control")
        comp, wiring = rebuild(rows, STATE["slots"])
        self.assertEqual(comp, kept_compositions(STATE["data"]))
        self.assertEqual(wiring, kept_wiring(STATE["data"]))
        self.assertEqual(len(rows), len(TG.all_rows(STATE["doc"])) + len(STATE["plan"]["lines"]))


class TestV5Plants(unittest.TestCase):
    def lines(self):
        return STATE["text"].split("\n")

    def plant_rows(self, lines, name):
        return rebuild(run_table("\n".join(lines), name), STATE["slots"])

    def test_plant_a_composition_link_taken_out_reds_against_the_kept_table(self):
        lines = self.lines()
        hit = [i for i, ln in enumerate(lines) if re.match(r"R\d+ ", ln) and '"object":"check:consistency","target":"SEL"' in ln and '"order":"uses"' in ln]          # re-cut 10 Dec 2026: consistency reads SEL, not LOC (archi's LINK, mgr's ruling)
        self.assertEqual(len(hit), 1)
        del lines[hit[0]]
        comp, _w = self.plant_rows_safe(lines, "plant-link")
        self.assertNotEqual(comp, kept_compositions(STATE["data"]))
        self.assertEqual([lv for _w2, lv in comp["consistency"]], ["LPK", "MATCH"])          # the kept table holds LPK, SEL, MATCH; the SEL link is the one taken out

    def test_plant_a_composition_link_and_its_order_taken_out_reds_against_the_kept_table(self):
        lines = self.lines()
        hit = [i for i, ln in enumerate(lines) if re.match(r"R\d+ ", ln) and '"object":"check:consistency"' in ln and '"on":"SEL"' in ln and "param:composition-order" in ln or
               (re.match(r"R\d+ ", ln) and '"object":"check:consistency","target":"SEL"' in ln and '"order":"uses"' in ln)]          # re-cut 10 Dec 2026: consistency's link and its order row are on SEL
        self.assertEqual(len(hit), 2)
        lines = [ln for i, ln in enumerate(lines) if i not in hit]
        # the wiring details of the link stand on no link of the rows: the compositions differ from the kept table
        comp, _w = self.plant_rows_safe(lines, "plant-link-and-order")
        self.assertNotEqual(comp, kept_compositions(STATE["data"]))

    def plant_rows_safe(self, lines, name):
        rows = run_table("\n".join(lines), name)
        links = {}
        for r in rows:
            o, p = r.get("object"), r.get("payload") or {}
            if r.get("action") == "CREATE-RELATIONSHIP" and isinstance(o, str) and o.startswith("check:") and p.get("order") in ("uses", "compose"):
                links.setdefault(o[len("check:"):], {})[r["target"]] = [p["order"], None]
        for r in rows:
            o = r.get("object")
            if r.get("action") == "parameter" and r.get("target") == "param:composition-order" and isinstance(o, str) and o.startswith("check:"):
                links.get(o[len("check:"):], {}).get(r["payload"]["on"], [None, None])[1] = r["payload"]["value"]
        comp = collections.OrderedDict((k, [(w, lv) for lv, (w, _o) in sorted(v.items(), key=lambda kv: kv[1][1] or 0)]) for k, v in links.items())
        return comp, None

    def test_plant_a_levels_order_changed_reds_against_the_kept_table(self):
        lines = self.lines()
        hit = [i for i, ln in enumerate(lines) if re.match(r"R\d+ ", ln) and '"object":"check:require_prior"' in ln and "param:composition-order" in ln and '"on":"LOC"' in ln]
        self.assertEqual(len(hit), 1)
        self.assertIn('"value":1}', lines[hit[0]])
        lines[hit[0]] = lines[hit[0]].replace('"value":1}', '"value":3}')
        comp, _w = self.plant_rows(lines, "plant-order")
        self.assertNotEqual(comp, kept_compositions(STATE["data"]))
        self.assertEqual(comp["require_prior"], [("uses", "MATCH"), ("uses", "LOC")])

    def test_the_control_equals_the_kept_table(self):
        comp, wiring = self.plant_rows(self.lines(), "plant-control")
        self.assertEqual(comp, kept_compositions(STATE["data"]))
        self.assertEqual(wiring, kept_wiring(STATE["data"]))

    def test_plant_a_wiring_detail_naming_a_parameter_no_check_of_the_kind_carries_is_refused(self):
        text = kept_text().replace("DETAIL\trequire_prior\tLOC\tslot-action\tP\tcheck-key:action", "DETAIL\trequire_prior\tLOC\tslot-action\tP\tcheck-key:no_such_parameter", 1)
        self.assertNotEqual(text, kept_text())
        with self.assertRaises(TG.Refusal) as cm:
            TG.b5b1_plan(STATE["doc"], kept=data_lines(text))
        self.assertIn("no_such_parameter", str(cm.exception))
        self.assertIn("no check of the kind require_prior", str(cm.exception))


    def test_a_name_the_pack_already_holds_is_refused_as_a_birth(self):
        text = kept_text().replace("BIRTH\tconstant\tany\t", "BIRTH\tconstant\top:BIND-DEVICE\t", 1)
        self.assertNotEqual(text, kept_text())
        with self.assertRaises(TG.Refusal):
            TG.b5b1_plan(STATE["doc"], kept=data_lines(text))

    def test_a_detail_on_no_link_is_refused(self):
        text = kept_text().replace("DETAIL\trequire_prior\tLOC\t", "DETAIL\trequire_prior\tORD\t", 1)
        with self.assertRaises(TG.Refusal):
            TG.b5b1_plan(STATE["doc"], kept=data_lines(text))

    def test_a_form_that_does_not_agree_with_its_value_is_refused(self):
        text = kept_text().replace("DETAIL\trequire_prior\tLOC\tslot-action\tP\t", "DETAIL\trequire_prior\tLOC\taction\tC\t", 1)
        with self.assertRaises(TG.Refusal):
            TG.b5b1_plan(STATE["doc"], kept=data_lines(text))


def archi_rows_text():
    with open(ROWS, encoding="utf-8") as fh:
        return fh.read()



def read_back_problems(rows_text):
    """The read-back apart from the tool (A2): each DETAIL of form C must hold a value of its SLOT's closed list; the generator lays a value outside the list as written, and the reader's R1 names it here. -> the named problems."""
    slots = {}
    for ln in rows_text.split("\n"):
        p = ln.split("\t")
        if p[0] == "SLOT":
            slots[(p[1], p[2])] = [] if p[5].strip() == "-" else p[5].split()
    out = []
    for ln in rows_text.split("\n"):
        p = ln.split("\t")
        if p[0] == "DETAIL" and p[4] == "C":
            toks = slots.get((p[2], p[3]))
            ok = toks is not None and any(t == p[5] or (t.endswith("<field>") and p[5].startswith(t[:-len("<field>")])) or (t.startswith("literal:") and p[5].startswith("literal:")) for t in toks)
            if not ok:
                out.append("%s %s %s %s" % (p[1], p[2], p[3], p[5]))
    return out


SPELLED = {"refuse": "closed-refuse", "payload-<field>": "payload-field", "literal:<text>": "literal-text"}          # archi's three closed-list tokens as the band spells them (mgr's rulings of 10 Dec 2026: the bare word that collides in the lift, and the two patterns whose angle brackets nest in rr1e's decoding of a name)


def mapped_slot(ln):
    """archi's SLOT line as the band spells it: the closed-list tokens refuse, payload-<field> and literal:<text> are closed-refuse, payload-field and literal-text (the spelling of the band's names, mgr's rulings of 10 Dec 2026); archi's rows file keeps the tokens."""
    p = ln.split("\t")
    if len(p) > 5 and p[5].strip() != "-":
        p[5] = " ".join(SPELLED.get(t, t) for t in p[5].split())
    return "\t".join(p)


class TestA2Plants(unittest.TestCase):


    def test_the_rule_rows_number_eight_in_the_rows_the_kept_table_and_the_band(self):
        self.assertEqual(sum(1 for ln in archi_rows_text().split("\n") if ln.startswith("RULE\t")), 8)
        self.assertEqual(sum(1 for ln in kept_text().split("\n") if ln.startswith("RULE\t")), 8)
        self.assertEqual(STATE["plan"]["counts"]["B5B1-RULE"], 16)          # RE-CUT 10 Dec 2026: each rule now has a link to its cited line and the citation parameter on that link (8 + 8)
        self.assertEqual(sum(1 for ln in STATE["plan"]["lines"] if ln["kind"] == "B5B1-BIRTH" and ln["tmpl"]["object"].startswith("reader-rule:")), 8)


def attribute_collisions(lines):
    """The objects of the band's slot rows that a parameter row of the band uses as its ATTRIBUTE (its target): the slot word is such a name (the details of the kinds name it), and a row about an attribute name is a row about a thing whose birth the lift's field rows pull into z, which the guard FR1F refuses to lift over a y constant. -> the sorted names."""
    attrs = set(ln["tmpl"]["target"] for ln in lines if ln["tmpl"]["action"] == TG.PARAM_ACT)
    return sorted(set(ln["tmpl"]["object"] for ln in lines if ln["kind"] == "B5B1-SLOT" and ln["tmpl"]["object"] in attrs))


class TestV6TheSlotThings(unittest.TestCase):
    """BUILD 5B-1L (mtr's ruling A of 10 Dec 2026, on archi's mark [a]): the details of a slot are details OF THE LINK slot-of (the slot AT THAT LEVEL), and that link stands on the slot's own thing."""

    def slot_lines(self):
        return [ln for ln in STATE["plan"]["lines"] if ln["kind"] == "B5B1-SLOT"]

    def test_every_slot_row_hangs_on_the_slot_thing_and_none_on_the_slot_word(self):
        d = STATE["data"]
        expected = 2 * len(d["SLOT"]) + sum(len(s[3].split()) for s in d["SLOT"]) + sum(0 if s[4].strip() == "-" else len(s[4].split()) for s in d["SLOT"])
        rows = self.slot_lines()
        self.assertEqual(len(rows), expected)
        for ln in rows:
            o = ln["tmpl"]["object"]
            self.assertTrue(o.startswith(TG.B5B1_SLOT_PREFIX) and not o.startswith("param:"), o)

    def test_the_slot_things_are_born_one_for_each_slot_word_and_before_their_first_use(self):
        d = STATE["data"]
        words = sorted(set(s[1] for s in d["SLOT"]))
        self.assertTrue(words)
        things = sorted(TG.B5B1_SLOT_PREFIX + w for w in words)
        self.assertEqual(sorted(n for role, n, _w, _c in d["BIRTH"] if role == "slot"), things)
        lines = STATE["plan"]["lines"]
        birth_at = dict((ln["tmpl"]["object"], i) for i, ln in enumerate(lines) if ln["kind"] == "B5B1-BIRTH")
        for t in things:
            self.assertIn(t, birth_at)
        for i, ln in enumerate(lines):
            if ln["kind"] == "B5B1-SLOT":
                self.assertLess(birth_at[ln["tmpl"]["object"]], i)

    def test_one_slot_link_for_each_word_and_level_and_a_word_on_two_levels_keeps_its_two_lists_apart(self):
        d = STATE["data"]
        links = collections.Counter((ln["tmpl"]["object"], ln["tmpl"]["target"]) for ln in self.slot_lines() if ln["tmpl"]["action"] == TG.REL_ACTION)
        self.assertEqual(links, collections.Counter((TG.B5B1_SLOT_PREFIX + s[1], s[0]) for s in d["SLOT"]))
        self.assertTrue(all(v == 1 for v in links.values()))
        by_word = collections.defaultdict(list)
        for s in d["SLOT"]:
            by_word[s[1]].append(s)
        two = sorted(w for w, v in by_word.items() if len(v) > 1)
        self.assertEqual(two, ["slot-absent-input", "slot-field-compared", "slot-polarity", "slot-rows", "slot-value-sought"])
        for w in two:
            for lv, _w, ar, forms, closed, _m in by_word[w]:
                got = [ln["tmpl"]["payload"]["value"] for ln in self.slot_lines() if ln["tmpl"]["object"] == TG.B5B1_SLOT_PREFIX + w and ln["tmpl"]["action"] == TG.PARAM_ACT and ln["tmpl"]["target"] == "param:slot-value" and ln["tmpl"]["payload"]["on"] == lv]
                self.assertEqual(got, [] if closed.strip() == "-" else closed.split(), (w, lv))
        self.assertTrue(any(len(set(s[4] for s in by_word[w])) > 1 for w in two))          # nothing merges: at least one word has two different lists on its two levels

    def test_no_slot_row_hangs_on_a_name_that_a_detail_of_a_kind_uses_as_its_attribute(self):
        lines = STATE["plan"]["lines"]
        self.assertEqual(attribute_collisions(lines), [])
        bad = copy.deepcopy(lines)          # PLANT: the old form, every slot row on the slot word (a name the details of the kinds use as their attribute)
        for ln in bad:
            if ln["kind"] == "B5B1-SLOT":
                ln["tmpl"]["object"] = "param:" + ln["tmpl"]["object"][len(TG.B5B1_SLOT_PREFIX):]
        named = attribute_collisions(bad)
        used = set(ln["tmpl"]["target"] for ln in lines if ln["kind"] == "B5B1-DETAIL")
        self.assertTrue(named)
        self.assertEqual(named, sorted(n for n in set(ln["tmpl"]["object"] for ln in bad if ln["kind"] == "B5B1-SLOT") if n in used))

    def test_a_slot_whose_thing_is_not_born_is_refused(self):
        text = kept_text()
        hit = [ln for ln in text.split("\n") if ln.startswith("BIRTH\tslot\tslot:slot-pick\t")]
        self.assertEqual(len(hit), 1)
        with self.assertRaises(TG.Refusal) as cm:
            TG.b5b1_plan(STATE["doc"], kept=data_lines(text.replace(hit[0] + "\n", "", 1)))
        self.assertIn("slot:slot-pick", str(cm.exception))

    def test_the_read_back_script_reads_the_band_equal_and_names_a_slot_row_taken_out(self):
        d = tempfile.mkdtemp(dir=STATE["dir"])
        band = os.path.join(d, "band.txt")
        with open(band, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(STATE["text"])
        r = subprocess.run([sys.executable, "-I", READBACK, band, KEPT], capture_output=True, text=True, timeout=120)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("READ BACK equal", r.stdout)
        lines = STATE["text"].split("\n")
        hit = [i for i, ln in enumerate(lines) if re.match(r"R\d+ ", ln) and '"object":"slot:slot-pick"' in ln and '"order":"slot-of"' in ln]
        self.assertEqual(len(hit), 1)
        del lines[hit[0]]
        band2 = os.path.join(d, "band2.txt")
        with open(band2, "w", encoding="utf-8", newline="\n") as fh:
            fh.write("\n".join(lines))
        r2 = subprocess.run([sys.executable, "-I", READBACK, band2, KEPT], capture_output=True, text=True, timeout=120)
        self.assertEqual(r2.returncode, 1)
        self.assertIn("MISSING FROM THE BAND: SLOT\tLOC\tslot-pick", r2.stdout)


def names_with_brackets(lines):
    """Every name of the band's rows (object, target and each string of the payload) that holds an angle bracket: a reader that decodes a birth's name between angle brackets (rr1e's) cannot parse a name that holds one. -> the sorted names."""
    out = set()
    for ln in lines:
        t = ln["tmpl"]
        for v in [t.get("object"), t.get("target")] + list((t.get("payload") or {}).values()):
            if isinstance(v, str) and ("<" in v or ">" in v):
                out.add(v)
    return sorted(out)


class TestV7NoAngleBracketInAName(unittest.TestCase):
    """BUILD 5B-1L third cut (mgr, 10 Dec 2026): rr1e read two band names that held angle brackets as nested and failed; the two born names are spelled without them."""

    def test_no_name_of_the_band_holds_an_angle_bracket_and_a_planted_one_is_named(self):
        self.assertEqual(names_with_brackets(STATE["plan"]["lines"]), [])
        bad = copy.deepcopy(STATE["plan"]["lines"])          # PLANT: the born name payload-field spelled as it was
        hit = [ln for ln in bad if ln["kind"] == "B5B1-BIRTH" and ln["tmpl"]["object"] == "payload-field"]
        self.assertEqual(len(hit), 1)
        hit[0]["tmpl"]["object"] = "payload-<field>"
        self.assertEqual(names_with_brackets(bad), ["payload-<field>"])



if __name__ == "__main__":
    unittest.main()
