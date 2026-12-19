# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: engine-tests · OS-architecture vocabulary (the comparison tool lays a recorded act as one act row and its restating rows, each declared input the one detail of its field, the value folded by the chain's own fold; the decider is not handed them: no answer moves)
# the kept comparison tool and the kept scenario tool over a made-up table; no guest, no boot, no recording. NON-GOAL: no offensive capability. Full declaration: SCOPE-STATEMENT.md.
"""AWIG-SW6E PART IN-1 - THE MEASURE LAYS EVERY DECLARED INPUT OF A RECORDED ACT: tools/constitution/sw6e_comparison.py (landings, lay_inputs, read_back, inputs_entry) and tools/constitution/scenarios.py (laid_act). (plan sha256 c2e1244a0f9debb360876e89922723a8649983886a794e53373aba3e8de74628; design/87 [L1] to [L5], [L8], [L9], I1, I2, I4.)
THE ACCEPTANCE A2, each one a plant that its check must refuse: (1) an input laid as a SECOND detail on one row turns red (the read-back's I1 reading); (2) a SECOND FOLD of a value beside lift.py's turns red (a source reading of lay_inputs, and a changed fold against an independent figure); (3) an undeclared key laid as an input turns red; (4) an act whose restating rows join apart turns red.
Also checked: an input that lands in no act field is listed and never laid; a value the fold cannot write (a list, a null, a word with no birth row, a name born at or after the line) is listed; a required input that the call lacks is listed (the old gate refuses it: gate.py:1908-1916); the act row that holds a detail already makes every input restate it; the ask is the same ask (no key of the result, no key of the act is added).
Each check is a function that asserts; each plant is a change that the same check must refuse. The binding read for tests/suite_classes.py is the comparison tool's path: tools/constitution/sw6e_comparison.py; its suite line and typed-figures row are the manager's."""
import ast
import os
import sys
import types
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
sys.dont_write_bytecode = True
sys.path.insert(0, REPO)
from tools.constitution import sw6e_comparison as C
from tools.constitution import scenarios as sc

TOOL = os.path.join(REPO, "tools", "constitution", "sw6e_comparison.py")
SCEN = os.path.join(REPO, "tools", "constitution", "scenarios.py")
AT = 100
DEFS = {"OP-A": {"params": {"a": "required", "b": "optional", "c": "optional", "d": "optional", "e": "required", "f": "optional"}}, "OP-B": {"params": {"a": "optional", "b": "optional"}}}
LAND = {"OP-A": {"a": ["object"], "b": ["target"], "c": ["content", "payload"], "d": ["object"], "f": ["occurrence-time"]}, "OP-B": {"a": ["object"], "b": ["object"]}}          # PART 5 SITTING 1: f lands in the occurrence time, the one landing that is no detail
NAMES = ["CREATE-INFO", "OP-A", "OP-B", "owner", "a", "b", "c", "d", "e", "f", "thing1", "thing2", "yes", "no"]


def read(path):
    with open(path, encoding="utf-8") as fh:
        return fh.read()


def function_source(src, name):
    start = src.index("def %s(" % name)
    end = src.find("\ndef ", start + 1)
    return src[start:end if end > 0 else len(src)]


def table():
    C._load()
    return C.lf.NameTable(dict((n, i + 1) for i, n in enumerate(NAMES)), {}, [], [])


def stub(tab):
    return types.SimpleNamespace(dir="in1-test", lines=[], table=tab)


class Held(unittest.TestCase):
    def setUp(self):
        C._load()
        self.saved = dict((k, C.S[k]) for k in ("defs", "landings:in1-test") if k in C.S)
        C.S["defs"] = DEFS
        C.S["landings:in1-test"] = LAND
        self.tab = table()
        self.copy = stub(self.tab)

    def tearDown(self):
        for k in ("defs", "landings:in1-test"):
            C.S.pop(k, None)
        C.S.update(self.saved)

    def lay(self, params, op="OP-A", **kw):
        return C.lay_inputs(op, params, "owner", "thing1", "thing2", self.tab, AT, copy=self.copy, **kw)

    def idt(self, name):
        return self.tab.id_of(name)


def check_one_detail_a_row(rows):
    """I1: no row holds two details (read by the written form's reader, over the rows as lines)"""
    t = table()
    out = C.read_back(rows, [("a", "object", C.lf.id_text(1) + "-x", "x")], t, AT)
    assert out["ok"], out["defects"]


def check_value_fold_is_the_chains(laid_text, name_id, value_text):
    """I4 against an independent figure: the detail of an input holding the whole number 7 is the input's id, the join, and the number in base 62 as the form writes it ('7'); the fold is never another"""
    assert laid_text == name_id + "-" + value_text, (laid_text, name_id, value_text)


def check_no_second_fold(src_of_lay):
    """I4 by reading (re-cut at PART 5 SITTING 1, the property kept): lay_inputs calls the chain's ONE function of a detail's text (lift.input_detail_text, the function the writer calls too), which calls the chain's value fold, join, reference and id writer; lay_inputs holds no base-62 writer of its own"""
    assert "L.input_detail_text(" in src_of_lay, "lay_inputs does not call the chain's one function of a detail's text"
    fold = function_source(read(os.path.join(REPO, "tools", "refound", "lift.py")), "input_detail_text")
    for must in ("value_pieces(", "DETAIL_JOIN", "ref_id(", "Ref("):
        assert must in fold, "the chain's function of a detail's text does not call the chain's fold: " + must
    for never in ("to_base62", "base62", "ALPHABET", "divmod("):
        assert never not in src_of_lay + fold, "a second fold of a value: " + never


def check_laid_are_declared(r, declared):
    """[L9]: every laid input is a declared input of the operation"""
    for k, *_ in r["laid"]:
        assert k in declared, "an undeclared key is laid as an input: %r" % k


def check_rows_join(r):
    """[L1]: one actor, action, object and target over the act row and its restating rows"""
    assert r["readback"]["ok"], r["readback"]["defects"]


class Tests(Held):
    def test_every_declared_input_that_lands_in_an_act_field_is_laid_and_reads_back(self):
        r = self.lay({"a": "thing1", "b": 7, "c": "thing1"})
        self.assertEqual([(k, f) for k, f, *_ in r["laid"]], [("a", "object"), ("b", "target"), ("c", "action")])          # PART 5 SITTING 1: c is a qualifying input: the one detail of the ACTION
        self.assertEqual(len(r["rows"]), 3)          # the act row with the first input, one restating row with each further one
        act, restate, third = r["rows"]
        self.assertEqual(third["action"].extra, self.idt("c") + "-" + self.idt("thing1"))
        self.assertEqual((act["object"].extra, act["target"]), (self.idt("a") + "-" + self.idt("thing1"), "thing2"))
        self.assertEqual((restate["target"].extra, restate["object"]), (self.idt("b") + "-7", "thing1"))
        for k in ("actor", "action"):
            self.assertEqual(act[k], restate[k])
        self.assertTrue(r["readback"]["ok"], r["readback"]["defects"])
        self.assertEqual(r["carried"], ["a", "b", "c"])

    def test_an_input_that_lands_in_no_detail_is_listed_and_never_laid(self):          # PART 5 SITTING 1 (the property kept: what is no detail is listed and never laid; a content is the action's detail)
        r = self.lay({"f": 3})
        self.assertEqual(r["laid"], [])
        self.assertIn("lands in occurrence-time", r["listed"][0][1])
        self.assertEqual(len(r["rows"]), 1)          # the act row alone
        self.assertEqual(self.lay({"a": "thing1"}, op="OP-B")["listed"], [])
        self.assertIn("no declare-input row", self.lay({"e": "thing1"})["listed"][0][1])

    def test_a_value_the_fold_cannot_write_is_listed_never_folded_by_another_form(self):
        for v, part in (([1, 2], "list"), (None, "NoneType"), ("a-word-with-no-birth", "no birth row"), (3.5, "float")):
            r = self.lay({"a": v})
            self.assertEqual(r["laid"], [], v)
            self.assertIn(part, r["listed"][0][1], v)
        r = self.lay({"a": "thing1"}, op="OP-A")
        late = types.SimpleNamespace(births=dict(self.tab.births, **{"thing1": AT + 5}), _candidates=self.tab._candidates, id_of=self.tab.id_of)
        r2 = C.lay_inputs("OP-A", {"a": "thing1"}, "owner", "thing1", "thing2", late, AT, copy=self.copy)
        self.assertEqual(r2["laid"], [])          # a name born at or after the line is no value
        self.assertEqual(len(r["laid"]), 1)

    def test_the_first_input_is_on_the_act_row_unless_it_holds_a_detail_already(self):
        r = self.lay({"a": "thing1", "b": 7}, act_row_full=True)
        self.assertEqual(len(r["rows"]), 3)
        self.assertFalse(any(isinstance(r["rows"][0].get(f), C.lf.Detailed) for f in ("actor", "action", "object", "target")))
        self.assertTrue(r["readback"]["ok"], r["readback"]["defects"])

    def test_two_inputs_of_one_field_are_two_rows_each_with_one_detail(self):
        r = self.lay({"a": "thing1", "d": 12}, op="OP-A")
        self.assertEqual(len(r["rows"]), 2)
        for row in r["rows"]:
            self.assertEqual(sum(isinstance(row.get(f), C.lf.Detailed) for f in ("actor", "action", "object", "target")), 1)
        self.assertTrue(r["readback"]["ok"], r["readback"]["defects"])

    def test_a_negative_number_a_hash_and_a_yes_are_the_chains_own_values(self):
        for v, tail in ((-3, "--3"), (62, "10"), ("sha256:" + "ab" * 16, "sha256:" + "ab" * 16), (True, "")):
            r = self.lay({"a": v})
            self.assertEqual(len(r["laid"]), 1, v)
            self.assertTrue(r["readback"]["ok"], (v, r["readback"]["defects"]))
            if tail:
                self.assertTrue(r["laid"][0][2].endswith("-" + tail) or r["laid"][0][2].endswith(tail), (v, r["laid"][0][2]))
            else:
                self.assertTrue(r["laid"][0][2].endswith(self.idt("yes")))

    def test_the_undeclared_keys_are_listed_and_the_missing_required_inputs_are_named(self):
        r = self.lay({"a": "thing1", "zz": 1, "kind": "x"})
        self.assertEqual(r["undeclared"], ["kind", "zz"])
        self.assertEqual(r["missing"], ["e"])          # e is required and absent; the old gate refuses a required input that is None or empty (gate.py:1908-1916)
        self.assertEqual(self.lay({"a": "thing1", "e": ""})["missing"], ["e"])
        self.assertEqual(self.lay({"a": "thing1", "e": "thing1"})["missing"], [])
        check_laid_are_declared(r, DEFS["OP-A"]["params"])

    # ------------------------------------------------------------------------------------------------------------ the plants (A2)
    def test_plant_1_an_input_laid_as_a_second_detail_on_one_row_turns_red(self):
        t = self.tab
        two = [{"actor": "owner", "action": "OP-A", "object": C.lf.Detailed("thing1", self.idt("a") + "-7"), "target": C.lf.Detailed("thing2", self.idt("b") + "-7")}]
        with self.assertRaises(AssertionError):
            check_one_detail_a_row(two)
        one = [{"actor": "owner", "action": "OP-A", "object": C.lf.Detailed("thing1", self.idt("a") + "-7"), "target": "thing2"}]
        out = C.read_back(two, [("a", "object", self.idt("a") + "-7", 7), ("b", "target", self.idt("b") + "-7", 7)], t, AT)
        self.assertFalse(out["ok"])
        self.assertTrue(any("I1" in d for d in out["defects"]), out["defects"])
        self.assertTrue(C.read_back(one, [("a", "object", self.idt("a") + "-7", 7)], t, AT)["ok"])

    def test_plant_2_a_second_fold_of_a_value_beside_the_chains_turns_red(self):
        src = function_source(read(TOOL), "lay_inputs")
        check_no_second_fold(src)          # the tool as it stands
        with self.assertRaises(AssertionError):
            check_no_second_fold(src.replace("L.input_detail_text(k, v, resolve, tl)", "(lf.to_base62(v), None)"))          # PART 5 SITTING 1c: the call names the table with the labels (tl)
        r = self.lay({"b": 7})
        check_value_fold_is_the_chains(r["laid"][0][2], self.idt("b"), "7")
        real = C.L.value_pieces
        try:
            C.L.value_pieces = lambda v, resolve: (["9"], [], None)          # a different fold of the same value
            r2 = self.lay({"b": 7})
        finally:
            C.L.value_pieces = real
        with self.assertRaises(AssertionError):
            check_value_fold_is_the_chains(r2["laid"][0][2], self.idt("b"), "7")

    def test_plant_3_an_undeclared_key_laid_as_an_input_turns_red(self):
        r = self.lay({"a": "thing1", "zz": "thing2"})
        check_laid_are_declared(r, DEFS["OP-A"]["params"])
        r["laid"].append(("zz", "object", self.idt("a") + "-" + self.idt("thing2"), "thing2"))
        with self.assertRaises(AssertionError):
            check_laid_are_declared(r, DEFS["OP-A"]["params"])
        # the laying itself never lays a key that the definition does not declare, whatever its landing says
        C.S["landings:in1-test"] = dict(LAND, **{"OP-A": dict(LAND["OP-A"], zz=["object"])})
        self.assertEqual([k for k, *_ in self.lay({"zz": "thing2"})["laid"]], [])

    def test_plant_4_an_act_whose_restating_rows_join_apart_turns_red(self):
        r = self.lay({"a": "thing1", "b": 7})
        check_rows_join(r)
        apart = [dict(r["rows"][0]), dict(r["rows"][1], object="thing2")]
        bad = C.read_back(apart, r["laid"], self.tab, AT)
        self.assertFalse(bad["ok"])
        self.assertTrue(any("L1" in d for d in bad["defects"]), bad["defects"])
        with self.assertRaises(AssertionError):
            check_rows_join({"readback": bad})

    def test_a_detail_that_names_a_thing_born_at_or_after_the_line_turns_red(self):
        r = self.lay({"a": "thing1"})
        late = [("a", "object", self.idt("a") + "-" + C.lf.id_text(AT + 4), "thing1")]
        out = C.read_back(r["rows"], late, self.tab, AT)
        self.assertFalse(out["ok"])

    # ------------------------------------------------------------------------------------------------------------ no answer moves
    def test_the_ask_is_the_same_ask(self):
        src = read(TOOL)
        ac = function_source(src, "ask_and_classify")
        self.assertIn('act = {"actor": actor, "operation": opx, "object": obj, "target": tgt}', ac)          # the four fields and no `details`: the decider is not handed the rows (PART IN-2)
        self.assertIn("v = ask(bd, act, lr_names if old == \"OK\" else [], links, place=res.get(\"asked_place\") if old == \"OK\" else None, details=ent.get(\"details\"), labels=ent.get(\"labels\") or ())", ac)          # PART 5 SITTING 1: the details go beside the act as the ask's own argument, never as a key of the act (the form's arms stay unengaged)
        ie = ast.parse(function_source(src, "inputs_entry").strip())
        for node in ast.walk(ie):
            if isinstance(node, ast.Subscript) and isinstance(node.ctx, ast.Store):
                self.fail("inputs_entry writes a subscript: it must write no key of the result")
        with self.assertRaises(AssertionError):          # the plant: the act dict carries `details`
            self.assertNotIn('"details"', ac.replace('"target": tgt}', '"target": tgt, "details": 1}'))

    def test_the_scenario_run_lays_its_acts_by_the_comparison_tools_one_function(self):
        src = function_source(read(SCEN), "laid_act")
        self.assertIn("cmp.lay_inputs(", src)
        for never in ("base62", "value_pieces", "encode_row", "ref_id"):
            self.assertNotIn(never, src)
        C.S["defs"] = DEFS
        li = sc.laid_act({"actor": "owner", "operation": "OP-A", "object": "thing1", "target": "thing2"}, self.copy)
        self.assertEqual((len(li["rows"]), li["missing"], li["readback"]["ok"]), (1, ["a", "e"], True))          # a scenario states no input: the act row alone, every required input listed as missing


if __name__ == "__main__":
    unittest.main()
