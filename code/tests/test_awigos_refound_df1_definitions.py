# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: engine-tests · OS-architecture vocabulary (a default-off flag on the new-founding driver that gives each held parameter its definition as rows in a copy of the ledger flag's
# copy: its kind, its value shape and its range declared 'not stated', its fate listed; and the value check that asks the foundation module whether a classes definition holds at its creation: a dot in two classes, a hole, a mark that names no dot
# and a class outside the range, each refused by name). HOST ONLY: scratch copies, no guest, no boot; the real pack, the held world and the record are only read. NON-GOAL: no offensive capability.
# Validate by reading and by running its module. Full declaration: SCOPE-STATEMENT.md.
"""AWIG-DF1 (build b2) - THE DEFINITION ROWS: tools/refound/new_founding.py --definitions and tools/refound/df1_value_check.py
(plan sha256 8eb9567ff6abcdbb57955815aac6ba36ae0a0704e72f0c554d1f328c14a0757a. The binding read for tests/suite_classes.py is the driver's path: tools/refound/new_founding.py).

HOST ONLY. No figure of the real candidate is typed here: the flag's pure functions are shown on crafted held rows, and the driver is run once on scratch copies of the pack and the held world.

  V1  WORD 10's ANSWERS by the value check: the survey at 0.1 (1.0 and 2.0, no hole), at 0.01 (the same and the nine hole dots), at measure 1 (the mark 2.9 names no dot), the people's cut passes, a class 3.5 over 0 to 3 outside the range
  V2  A ONE-DOT CLASS IS READ BY MEMBERSHIP, NEVER BY WORD 9 (PLANT: the call of word 9 on a one-dot side is the module's own refusal)
  V3  A DIMENSION NOT SET UP TO ITS KIND'S BASIC LEVEL IS NOT ATTACHED and a value in it is refused at the attachment by name; every kind of the open list
  V4  the value check copies no word of the module and decides nothing itself
  D1  THE FATES: a row with no host or no value is LISTED; every other row has its parameter born with its definition; with the observed-choices constant a value is PLACED (information only)
  D2  THE DEFINITION ROWS: each parameter has a kind row, a shape row (a tuple when a host holds two rows of it) and a range row whose value is the declared dot 'not stated'; observed values are never the range
  D3  ADDITIONS ONLY, THE CITE, NO TEXT, ONE FATE EACH, TWO BUILDS BYTE-EQUAL
  I1  THE DRIVER, flag on, on scratch copies: the definitions copy equals the ledger flag's copy plus DEFINITIONS-ROWS.lines; one fate line per held row; the row checker reads the copy
  W1  PD1 PART 2 (every parameter of the copy carries its three definition rows, taken by its id; a number parameter by the table of readings; one list): the set, the id, the kind, the shape, the listed, the refused, the plant
"""
import collections
import hashlib
import importlib.util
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
TOOL = os.path.join(REPO, "tools", "refound", "new_founding.py")
VC = os.path.join(REPO, "tools", "refound", "df1_value_check.py")
PACK = os.path.join(REPO, "src", "awigos", "founding", "founding-pack.json")
EVIDENCE = os.path.join(REPO, "planning", "evidence")
HELD_WORLD = os.path.join(os.path.expanduser("~"), "gov" + "-lab", "gov" + "os-w4", "rec.jsonl")
STREAM = os.path.join(EVIDENCE, "C9-P5c0-THE-COPIER-WALK-SPIKE", "Q1-hash-acts.txt")
SCRATCH = []


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    keep, sys.dont_write_bytecode = sys.dont_write_bytecode, True
    try:
        spec.loader.exec_module(mod)
    finally:
        sys.dont_write_bytecode = keep
    return mod


def scratch():
    d = tempfile.mkdtemp(prefix="awigos-df1-")
    SCRATCH.append(d)
    return d


def tearDownModule():
    for d in SCRATCH:
        shutil.rmtree(d, ignore_errors=True)


VCM = load("awigos_test_df1_value_check", VC)
NF = None


def nf():
    global NF
    if NF is None:
        NF = load("awigos_test_df1_new_founding", TOOL)
    return NF


class V1WordTenAnswers(unittest.TestCase):
    def test_the_survey_at_measure_0_1_is_refused_for_the_dots_1_0_and_2_0_and_has_no_hole(self):
        r = VCM.check_classes(VCM.SURVEY["range"], "0.1", VCM.SURVEY["classes"])
        self.assertFalse(r["ok"])
        self.assertEqual([x.kind for x in r["refusals"]], ["two-classes"])
        self.assertIn("1.0 (Low, Medium)", r["refusals"][0].what)
        self.assertIn("2.0 (Medium, High)", r["refusals"][0].what)

    def test_the_survey_at_measure_0_01_adds_the_nine_hole_dots_2_91_to_2_99(self):
        r = VCM.check_classes(VCM.SURVEY["range"], "0.01", VCM.SURVEY["classes"])
        kinds = sorted(x.kind for x in r["refusals"])
        self.assertEqual(kinds, ["hole", "two-classes"])
        hole = [x for x in r["refusals"] if x.kind == "hole"][0]
        self.assertEqual(hole.what.split(", "), ["2.9%d" % i for i in range(1, 10)])

    def test_the_survey_at_measure_1_the_mark_2_9_names_no_dot(self):
        r = VCM.check_classes(VCM.SURVEY["range"], "1", VCM.SURVEY["classes"])
        self.assertEqual([x.kind for x in r["refusals"]], ["no-dot"])
        self.assertIn("2.9", r["refusals"][0].what)

    def test_the_peoples_cut_passes_at_0_1_and_reads_values_by_membership(self):
        r = VCM.check_classes(VCM.SURVEY["range"], "0.1", VCM.PEOPLES_CUT)
        self.assertTrue(r["ok"], r["refusals"])
        got = [VCM.check_value(r["dimension"], m)[0] for m in ("0", "1.0", "1.9", "2.9", "3.0")]
        self.assertEqual(got, ["Low", "Medium", "Medium", "High", "Very high"])
        v, why = VCM.check_value(r["dimension"], "3.5")
        self.assertIsNone(v)
        self.assertEqual([x.kind for x in why], ["value-in-no-class"])

    def test_a_class_3_5_over_the_range_0_to_3_is_outside_the_range(self):
        r = VCM.check_classes(("0", "3"), "0.1", {"All": ("0", "3.5")})
        self.assertIn("outside-range", [x.kind for x in r["refusals"]])

    def test_ownership_of_a_split_dot_is_a_way_of_writing_and_the_conflict_check_passes(self):
        r = VCM.check_classes(("1", "3"), "0.1", {"Low": ("1", "2"), "High": ("2", "3")}, owned={"2": "second"})
        self.assertTrue(r["ok"], r["refusals"])
        self.assertEqual(VCM.check_value(r["dimension"], "2.0")[0], "High")

    def test_the_example_prints_the_five_answers_and_the_one_dot_read(self):
        ans = dict((t[:2], x) for t, x in VCM.example())
        self.assertEqual(len(ans), 8)
        self.assertTrue(any("REFUSED" in x for x in ans.values()))


class V2OneDotByMembership(unittest.TestCase):
    def test_a_one_dot_class_is_read_by_membership_and_the_call_of_word_9_on_it_is_the_modules_refusal(self):
        r = VCM.check_classes(VCM.SURVEY["range"], "0.1", VCM.PEOPLES_CUT)
        self.assertEqual(VCM.check_value(r["dimension"], "3.0")[0], "Very high")            # the class Very high is the one dot 3.0, read by membership
        text = VCM.check_word9_one_dot_side()
        self.assertIsNotNone(text, "PLANT: word 9 must refuse a one-dot side")
        self.assertIn("read by membership", text)


class V3NotAttached(unittest.TestCase):
    def test_every_kind_of_the_open_list_with_no_setup_is_not_attached_except_two_choices(self):
        W = VCM.W
        for kind, need in W.KINDS.items():
            d = VCM.check_definition(kind, None)
            self.assertEqual(d["attached"], not need, kind)
            self.assertEqual(d["missing"], list(need), kind)

    def test_a_value_in_a_dimension_not_attached_is_refused_at_the_attachment_by_name(self):
        ok, why = VCM.value_in_definition("injective values", None, "live")
        self.assertFalse(ok)
        self.assertEqual(why[0].kind, "not-attached")
        self.assertIn("holds no value", why[0].text)
        ok, why = VCM.value_in_definition("injective values", {"line": ("live", "deferred", "inert")}, "live")
        self.assertTrue(ok, why)
        ok, why = VCM.value_in_definition("injective values", {"line": ("live", "deferred", "inert")}, "paused")
        self.assertFalse(ok)

    def test_a_line_of_numbers_with_no_unit_origin_or_measure_stated_is_not_attached(self):
        d = VCM.check_definition("line of numbers", {"origin": 0})
        self.assertFalse(d["attached"])
        self.assertEqual(d["missing"], ["measure"])


class V4NoCopy(unittest.TestCase):
    def test_the_value_check_decides_by_calls_of_the_module_and_copies_no_word(self):
        src = open(VC, encoding="utf-8").read()
        for fn in ("def distinction", "def dot(", "def nested(", "def dimension(", "def line(", "def distance("):
            self.assertNotIn(fn, src)
        self.assertIn("W.dimension(", src)
        self.assertIn("W.nested(", src)
        self.assertEqual(open(VC, encoding="utf-8").read().split("\n")[1][:15], "# Awig OS prove")


def base_fixture():
    """A tiny candidate: the names the flag reads, a few lines, the t3 stand-in; and a ledger-result stand-in with t3."""
    names = ["PC_RUNTIME", "CREATE-INFO", "op:CREATE-RELATIONSHIP", "event-store", "foundation-world", "EM", "space:root", "rule-one", "host-a", "host-b", "members-told-by", "set-by-condition", "set-by-listing", "existence", "not-there", "there"]
    T3 = "1A72Ui0000000"
    lines = ["%s %s %s _ _ %s %s %s\n" % ("z.1", "z.2", NF_ID(i), T3, T3, T3) for i in range(1, len(names) + 1)]
    names_txt = "".join("%s\t%s\n" % (NF_ID(i), nm) for i, nm in enumerate(names, 1))
    return lines, names_txt, {"t3": T3}


def NF_ID(i):
    return nf().lf.id_text(i)


def held(target, host, value, reason="a word with no birth row", n=1, part="R2"):
    return {"writing_line": "R%d" % n, "part": part, "source_old_row": str(n), "row": {"actor": "PC_RUNTIME", "action": "parameter", "object": host, "target": target, "rule_cited": "rule-one"},
            "payload": {"value": value}, "reason": reason}


class D1Fates(unittest.TestCase):
    def test_a_row_with_no_host_or_no_value_is_listed_with_its_reason_every_other_has_its_parameter_born(self):
        N = nf()
        cases = [("handle:a condition row", "LISTED"), ("on param:scope with no declaration or link row of that object", "LISTED"), ("the host row has no value in its target", "LISTED"),
                 ("V1's untold dimension (constant 10)", "LISTED"), ("a word with no birth row", "BORN-WITH-DEFINITION"), ("the value names op:X, born at or after this row (a forward id cannot be written)", "BORN-WITH-DEFINITION")]
        for reason, want in cases:
            fate, why = N.df_fate(held("param:p", "host-a", "v", reason))
            self.assertEqual(fate, want, reason)
            self.assertIn(reason, why)
        fate, _w = N.df_fate(held("param:p", "host-a", "v", "a word with no birth row"), observed=True)
        self.assertEqual(fate, "PLACED")

    def test_a_row_held_by_an_unknown_reason_is_still_given_exactly_one_fate(self):
        N = nf()
        fate, _w = N.df_fate(held("param:p", "host-a", "v", "some new reason"))
        self.assertIn(fate, ("LISTED", "BORN-WITH-DEFINITION"))


class D2bTheFoundersTwoDimensions(unittest.TestCase):
    """AWIG-SH1 P3f R1 (archi :10567): the parameter existence is defined in members-told-by's form: its kind row to the kind word 'two choices' (born once, by members-told-by's branch, never again), its shape row 'one dot', its range row 'not stated', its two
    choices not-there (the value 0) and there (the value 1) nested with EM, in the order of their values; members-told-by's rows stand as they were; a name of the dimension not born by step 1's frame, or born twice, is refused."""
    MTB = ("members-told-by", "set-by-condition", "set-by-listing")
    EXI = ("existence", "not-there", "there")

    def build(self, drop=(), names_extra=()):
        N = nf()
        lines, names_txt, led = base_fixture()
        keep = [ln for ln in names_txt.splitlines() if ln.split("\t")[1] not in drop]
        names_txt = "".join(ln + "\n" for ln in keep) + "".join("%s\t%s\n" % (NF_ID(1000 + i), nm) for i, nm in enumerate(names_extra))
        return N, N.df_build(lines, names_txt, led, [held("param:enforcement", "host-a", "live", n=1)], [], [])

    def test_existence_is_defined_in_the_form_of_members_told_by_with_its_own_two_choices_in_the_order_of_their_values(self):
        N, res = self.build()
        rels = res["rels"]
        mine = [r for r in rels if r[0] == "existence" or r[1] == "existence"]
        self.assertEqual(mine, [("existence", "two choices", "field-kind"), ("existence", "one dot", "field-shape"), ("existence", "not stated", "field-range"), ("not-there", "existence", "EM"), ("there", "existence", "EM")])
        theirs = [r for r in rels if r[0] == "members-told-by" or r[1] == "members-told-by"]
        self.assertEqual(theirs, [("members-told-by", "two choices", "field-kind"), ("members-told-by", "one dot", "field-shape"), ("members-told-by", "not stated", "field-range"), ("set-by-condition", "members-told-by", "EM"), ("set-by-listing", "members-told-by", "EM")])
        order = [r[0] for r in rels if r[1] in ("existence", "members-told-by") and r[2] == "EM"]
        self.assertEqual(order, ["set-by-condition", "set-by-listing", "not-there", "there"])          # the order of the EM rows is the only telling of a choice's value

    def test_the_kind_word_two_choices_is_born_once_and_none_of_the_dimensions_three_names_is_born_again(self):
        N, res = self.build()
        born = [nm for nm, _h in res["births"]]
        self.assertEqual(born.count("two choices"), 1)
        self.assertEqual([nm for nm in born if nm in self.MTB + self.EXI], [])          # born by step 1's frame, never here
        self.assertEqual([nm for _i, nm in res["new_names"] if nm in ("no", "yes")], [])          # no second no or yes
        self.assertEqual(len(res["new_lines"]), len(res["births"]) + len(res["rels"]))

    def test_a_name_of_existence_not_born_or_born_twice_is_refused_by_name(self):
        for gone in self.EXI:
            with self.assertRaises(nf().Refused) as cm:
                self.build(drop=(gone,))
            self.assertIn(repr(gone), str(cm.exception))
        with self.assertRaises(nf().Refused) as cm:
            self.build(names_extra=("not-there",))
        self.assertIn("'not-there'", str(cm.exception))

    def test_the_plant_a_candidate_without_the_three_names_reads_refused_not_a_silent_definition(self):
        N = nf()
        lines, names_txt, led = base_fixture()
        bare = "".join(ln + "\n" for ln in names_txt.splitlines() if ln.split("\t")[1] not in self.EXI)
        with self.assertRaises(N.Refused):
            N.df_build(lines, bare, led, [], [], [])


class D2D3Rows(unittest.TestCase):
    def build(self, rows, observed=False):
        N = nf()
        lines, names_txt, led = base_fixture()
        return N, N.df_build(lines, names_txt, led, rows, [], [], observed), lines

    def rows(self):
        return [held("param:enforcement", "host-a", "live", n=1), held("param:enforcement", "host-b", "deferred", n=2), held("param:row_fields", "host-a", "class", n=3),
                held("param:row_fields", "host-a", "seal", n=4), held("param:scope", "host-a", "x", "on param:scope with no declaration or link row of that object", n=5)]

    def test_each_parameter_has_a_kind_row_a_shape_row_and_a_range_row_declared_not_stated(self):
        N, res, _l = self.build(self.rows())
        back = N.df_read_back(res)
        self.assertEqual(sorted(back), ["param:enforcement", "param:row_fields", "param:scope"])
        self.assertTrue(all(all(v) for v in back.values()), back)
        defs = dict((d[0], d) for d in res["defs"])
        self.assertEqual(defs["param:enforcement"][2:5], ("injective values", "one dot", "not stated"))
        self.assertEqual(defs["param:row_fields"][3], "tuple")            # one host holds two rows of it
        names = dict((nm, i) for i, nm in res["new_names"])
        self.assertIn("not stated", [nm for _i, nm in res["new_names"]])
        # the observed values are observations, never the range: no choice is born, no value is placed
        self.assertFalse([nm for _i, nm in res["new_names"] if "/" in nm])
        self.assertEqual(res["placed"], 0)
        self.assertEqual(defs["param:enforcement"][10], json.dumps(["live", "deferred"]))

    def test_additions_only_cite_and_no_text(self):
        N, res, lines = self.build(self.rows())
        parsed = N.lr_parse(res["new_lines"])
        self.assertEqual(N.lr_check_text(parsed, res["t3"]), [])
        self.assertTrue(all(t[6] == res["seal"] for t in parsed))
        self.assertEqual(len(res["new_lines"]), len(res["births"]) + len(res["rels"]))
        self.assertEqual(res["base_n"], len(lines))
        # a thing's id is the position of its birth row
        for (nm, _h), (i, _nm) in zip(res["births"], res["new_names"]):
            self.assertEqual(N.lf.parse_id(i), res["base_n"] + [b[0] for b in res["births"]].index(nm) + 1)

    def test_two_builds_are_byte_equal_and_every_held_row_has_one_fate(self):
        N, res, _l = self.build(self.rows())
        N2, res2, _l2 = self.build(self.rows())
        self.assertEqual((res["new_lines"], res["new_names"], res["fates"]), (res2["new_lines"], res2["new_names"], res2["fates"]))
        self.assertEqual(len(res["fates"]), 5)
        self.assertEqual([f[6] for f in res["fates"]], ["BORN-WITH-DEFINITION"] * 4 + ["LISTED"])

    def test_the_observed_choices_variant_writes_choices_nested_in_the_definition_and_places_the_values(self):
        N, res, _l = self.build(self.rows(), observed=True)
        choice_names = [nm for _i, nm in res["new_names"] if "/" in nm]
        self.assertEqual(sorted(choice_names), ["param:enforcement/deferred", "param:enforcement/live", "param:row_fields/class", "param:row_fields/seal", "param:scope/x"])
        self.assertEqual(res["placed"], 4)          # the four rows with a host and a value are placed after the later of the host and the choice; the fifth has no host and stays LISTED
        self.assertEqual([f[6] for f in res["fates"]], ["PLACED"] * 4 + ["LISTED"])
        self.assertEqual(len(res["new_lines"]), len(res["births"]) + len(res["rels"]) + 4)

    def test_a_parameter_name_already_born_is_refused_not_duplicated(self):
        N = nf()
        lines, names_txt, led = base_fixture()
        with self.assertRaises(N.Refused):
            N.df_build(lines, names_txt, led, [held("host-a", "host-b", "v")], [], [])

    def test_what_the_old_definitions_name_is_read_not_guessed(self):
        N = nf()
        recs = [{"action": "CREATE-OP", "payload": {"name": "OP", "definition": {"param_kinds": {"size": "quantity", "value": "text"}, "checks": [{"check": "value_domain", "param": "role", "domain": ["a", "b"]}]}}}]
        kinds, dom = N.df_old_names(recs, [])
        self.assertEqual(kinds["size"], {"quantity"})
        self.assertEqual(dom["role"], [["a", "b"]])
        lines, names_txt, led = base_fixture()
        res = N.df_build(lines, names_txt, led, [held("param:size", "host-a", "v")], recs, [])
        d = res["defs"][0]
        self.assertEqual((d[7], d[4]), ("quantity", "not stated"))          # the old row names a kind word; no unit, origin, measure or range: the range stays 'not stated'


class D4Lf3(unittest.TestCase):
    """LF3 (mtr :9544 (2)): a held parameter whose respelled name names a born thing of a compatible kind IS that thing; else born under its own name."""

    def fixture(self):
        N = nf()
        lines, names_txt, led = base_fixture()
        T3 = led["t3"]
        extra = [("enforcement", "z.2"), ("dupname", "z.2"), ("dupname", "z.2"), ("wasop", "z.3"), ("op:withprefix", "z.2")]
        n = len(lines)
        for nm, act in extra:
            n += 1
            lines.append("z.1 %s %s _ _ %s %s %s\n" % (act, N.lf.id_text(n), T3, T3, T3))
            names_txt += "%s\t%s\n" % (N.lf.id_text(n), nm)
        return N, lines, names_txt, led

    def test_a_compatible_born_thing_is_the_parameter_no_second_birth_and_each_case_is_a_line(self):
        N, lines, names_txt, led = self.fixture()
        rows = [held("param:enforcement", "host-a", "live", n=1), held("check-key:enforcement", "host-b", "x", n=2), held("param:dupname", "host-a", "v", n=3), held("param:wasop", "host-a", "v", n=4),
                held("param:fresh", "host-a", "v", n=5), held("param:withprefix", "host-a", "v", n=6)]
        res = N.df_build(lines, names_txt, led, rows, [], [])
        born = [nm for _i, nm in res["new_names"]]
        self.assertNotIn("param:enforcement", born)                                  # it IS the thing 'enforcement'
        self.assertEqual(res["thing_of"]["param:enforcement"], "enforcement")
        self.assertIn("check-key:enforcement", born)                                 # the thing is already the parameter of the first target: born under its own name
        self.assertIn("param:dupname", born)                                          # two things under the respelled name: not one thing
        self.assertIn("param:wasop", born)                                            # born by another act, not of a compatible kind
        self.assertIn("param:fresh", born)                                            # no thing of the respelled name
        self.assertNotIn("param:withprefix", born)                                   # the name under a kind prefix is the thing (one spelling)
        self.assertEqual(res["thing_of"]["param:withprefix"], "op:withprefix")
        defs = dict((d[0], d) for d in res["defs"])
        self.assertEqual(len(defs["param:enforcement"]), 13)
        self.assertTrue(defs["param:enforcement"][11].startswith("IS enforcement"))
        self.assertIn("IS that thing", defs["param:enforcement"][12])
        self.assertIn("2 things are born", defs["param:dupname"][12])
        self.assertIn("not of a compatible kind", defs["param:wasop"][12])
        self.assertIn("already the parameter of", defs["check-key:enforcement"][12])
        back = N.df_read_back(res)
        self.assertTrue(all(all(v) for v in back.values()), back)                      # the kind, shape and range rows read back on the thing itself
        parsed = N.lr_parse(res["new_lines"])
        enf_id = [i for i in (N.lf.id_text(k) for k in range(1, len(lines) + 1)) if (i + "\tenforcement") in names_txt][0]
        self.assertTrue([t for t in parsed if t[0] != "BAD" and t[3] == enf_id and t[5] == res["field_kind"]], "the kind row is on the existing thing")
        self.assertEqual([t for t in parsed if t[0] != "BAD" and t[3] == enf_id and t[5] == res["em"]], [])      # no second nesting link for the existing thing
        self.assertEqual(N.lr_check_text(parsed, res["t3"]), [])

    def test_two_builds_are_byte_equal_with_lf3(self):
        N, lines, names_txt, led = self.fixture()
        rows = [held("param:enforcement", "host-a", "live", n=1), held("param:fresh", "host-a", "v", n=2)]
        a = N.df_build(lines, names_txt, led, rows, [], [])
        b = N.df_build(lines, names_txt, led, rows, [], [])
        self.assertEqual((a["new_lines"], a["new_names"], a["defs"]), (b["new_lines"], b["new_names"], b["defs"]))


class D5FoldedValues(unittest.TestCase):
    """PD1 PART 2: the case none (mtr :9590 (1)) is GONE. A parameter with folded values carries its three definition rows like any other; the folded values stand, untouched. (It was: no definition rows while folded values stand.)"""

    def fixture(self):
        N = nf()
        lines, names_txt, led = base_fixture()
        T3 = led["t3"]
        n = len(lines)
        ids = {}
        for nm in ("enforcement", "livething", "fresh-host"):
            n += 1
            ids[nm] = N.lf.id_text(n)
            lines.append("z.1 z.2 %s _ _ %s %s %s\n" % (ids[nm], T3, T3, T3))
            names_txt += "%s\t%s\n" % (ids[nm], nm)
        n += 1
        lines.append("z.1 z.2 %s %s:%s-%s _ %s %s %s\n" % (N.lf.id_text(n), ids["fresh-host"], ids["enforcement"], ids["livething"], T3, T3, T3))          # a row holding the folded value 'enforcement-livething' in its target's detail
        names_txt += "%s\tfolded-row\n" % N.lf.id_text(n)
        return N, lines, names_txt, led

    def rows(self):
        return [held("param:enforcement", "host-a", "live", n=1), held("param:fresh", "host-a", "v", n=2), held("param:scope", "host-a", "x", "on param:scope with no declaration or link row of that object", n=3)]

    def test_a_parameter_with_folded_values_carries_its_three_rows_once_the_case_none_is_gone(self):
        N, lines, names_txt, led = self.fixture()
        res = N.df_build(lines, names_txt, led, self.rows(), [], [])
        self.assertNotIn("nodef", res)
        self.assertEqual(res["listed"], {})
        back = N.df_read_back(res)
        self.assertEqual(back["param:enforcement"], (True, True, True))                 # kind, shape and range rows, on the thing the parameter IS
        self.assertEqual(back["param:fresh"], (True, True, True))
        defs = dict((d[0], d) for d in res["defs"])
        self.assertEqual(defs["param:enforcement"][2:5], ("injective values", "one dot", "not stated"))
        self.assertNotIn("NO DEFINITION ROWS", defs["param:enforcement"][12])
        self.assertEqual([f[6] for f in res["fates"] if f[4] == "param:enforcement"], ["BORN-WITH-DEFINITION"])
        self.assertNotIn("NOT-DEFINED", [f[6] for f in res["fates"]])
        self.assertEqual(len(res["fates"]), 3)
        parsed = N.lr_parse(res["new_lines"])
        enf = [i for i in (N.lf.id_text(k) for k in range(1, len(lines) + 1)) if (i + "\tenforcement") in names_txt][0]
        kinds = [t for t in parsed if t[0] != "BAD" and t[3] == enf and t[5] in (res["field_kind"], res["field_shape"], res["field_range"])]
        self.assertEqual(len(kinds), 3)                                                   # the three rows, exactly once (held and written are ONE member)

    def test_the_folded_values_stand_the_added_rows_never_touch_them(self):
        N, lines, names_txt, led = self.fixture()
        res = N.df_build(lines, names_txt, led, self.rows(), [], [])
        self.assertEqual(N.df_folded(lines + res["new_lines"]), N.df_folded(lines))              # the folded values of the candidate are the same with the added rows

    def test_without_folded_values_the_definition_is_written_as_before(self):
        N, lines, names_txt, led = D4Lf3().fixture()
        res = N.df_build(lines, names_txt, led, [held("param:enforcement", "host-a", "live", n=1)], [], [])
        self.assertEqual(res["listed"], {})
        self.assertEqual(N.df_read_back(res)["param:enforcement"], (True, True, True))

    def test_the_observed_variant_keeps_the_definition_its_range_is_the_observations(self):
        N, lines, names_txt, led = self.fixture()
        res = N.df_build(lines, names_txt, led, self.rows(), [], [], observed=True)
        self.assertEqual(res["listed"], {})

    def test_the_folded_count_reads_the_lifts_form_on_the_action_object_and_target(self):
        N = nf()
        T = "1A72Ui0000000"
        lines = ["z.1 z.2:z.5-z.6 z.3:z.5-z.7 z.4:z.8-z.9 _ %s %s %s\n" % (T, T, T), "z.1 z.2 z.3 z.4:z.5 _ %s %s %s\n" % (T, T, T)]
        self.assertEqual(dict(N.df_folded(lines)), {"z.5": 2, "z.8": 1})


class W1WrittenParameters(unittest.TestCase):
    """PD1 PART 2 (board :10011): the set is every id the counting function finds plus the held rows' parameters; a written parameter is taken by its id; a number parameter gets its kind from the table of readings, never by default; one list."""

    COUNT, LISTED = "a count at the measure 1", "listed"

    def fixture(self, line_born=0, pieces=None):
        N = nf()
        lines, names_txt, led = base_fixture()
        T3 = led["t3"]
        n = len(lines)
        ids = {}

        def thing(key, name):
            nonlocal n, names_txt
            n += 1
            ids[key] = N.lf.id_text(n)
            lines.append("z.1 z.2 %s _ _ %s %s %s\n" % (ids[key], T3, T3, T3))
            names_txt += "%s\t%s\n" % (ids[key], name)
        for key, name in (("host", "fresh-host"), ("ref", "reference-param"), ("cnt", "level-order"), ("siz", "value.max_bytes"), ("unk", "mystery-number"), ("shA", "shared"), ("shB", "shared"), ("twA", "twice"), ("twB", "twice"),
                          ("mix", "mixed"), ("pair", "pair"), ("val", "livething")):
            thing(key, name)
        for _k in range(line_born):
            thing("line%d" % _k, "line of numbers")
        pieces = pieces if pieces is not None else [("ref", "val"), ("ref", "host"), ("cnt", "1"), ("cnt", "C"), ("siz", "4OmW"), ("unk", "5"), ("shA", "7"), ("shB", "8"), ("twA", "val"), ("twB", "host"),
                                                        ("mix", "val"), ("mix", "3"), ("pair", "%s-%s" % ("val", "host"))]
        for param, value in pieces:
            n += 1
            v = "-".join(ids.get(x, x) for x in value.split("-")) if all(x in ids for x in value.split("-")) else value
            lines.append("z.1 z.2 %s %s:%s-%s _ %s %s %s\n" % (N.lf.id_text(n), ids["host"], ids[param], v, T3, T3, T3))
            names_txt += "%s\trow-%d\n" % (N.lf.id_text(n), n)
        return N, lines, names_txt, led, ids

    def table(self):
        return {"level-order": (self.COUNT, "the position of a level word"), "value.max_bytes": (self.LISTED, "a size: its unit is the byte"), "shared": (self.COUNT, "w")}

    def build(self, rows=None, table=None, **kw):
        N, lines, names_txt, led, ids = self.fixture(**kw)
        res = N.df_build(lines, names_txt, led, rows or [], [], [], False, self.table() if table is None else table)
        return N, res, ids, lines

    def build_ok(self, **kw):
        # the mixed parameter would refuse the whole build: it is dropped from the fixture for every case but its own
        pieces = [("ref", "val"), ("ref", "host"), ("cnt", "1"), ("cnt", "C"), ("siz", "4OmW"), ("unk", "5"), ("shA", "7"), ("shB", "8"), ("twA", "val"), ("twB", "host"), ("pair", "val-host")]
        return self.build(pieces=pieces, **kw)

    def test_a_written_reference_parameter_gets_the_three_rows_on_the_id_its_piece_names_and_no_thing_is_born(self):
        N, res, ids, _l = self.build_ok()
        k = ids["ref"]
        self.assertEqual(N.df_read_back(res)[k], (True, True, True))
        d = dict((x[1], x) for x in res["defs"])[ids["ref"]]
        self.assertEqual((d[2], d[3], d[4]), ("injective values", "one dot", "not stated"))
        born = [nm for _i, nm in res["new_names"]]
        self.assertNotIn("reference-param", born)
        self.assertEqual(born[:7], ["field-kind", "field-shape", "field-range", "injective values", "one dot", "tuple", "not stated"])
        parsed = N.lr_parse(res["new_lines"])
        self.assertEqual(len([t for t in parsed if t[0] != "BAD" and t[3] == ids["ref"]]), 3)

    def test_a_held_parameter_keeps_its_rows_as_before_its_id_apart_from_the_written_ones(self):
        N, res, ids, _l = self.build_ok(rows=[held("param:fresh", "host-a", "v", n=1)])
        self.assertEqual(N.df_read_back(res)["param:fresh"], (True, True, True))
        self.assertIn("param:fresh", [nm for _i, nm in res["new_names"]])
        fresh_id = dict((nm, i) for i, nm in res["new_names"])["param:fresh"]
        self.assertNotIn(fresh_id, ids.values())
        self.assertEqual(dict((x[0], x) for x in res["defs"])["param:fresh"][2:5], ("injective values", "one dot", "not stated"))

    def test_a_number_parameter_the_table_calls_a_count_gets_the_kind_line_of_numbers_and_the_word_is_born_once(self):
        N, res, ids, _l = self.build_ok()
        d = dict((x[1], x) for x in res["defs"])[ids["cnt"]]
        self.assertEqual((d[2], d[3], d[4]), ("line of numbers", "one dot", "not stated"))
        self.assertEqual(N.df_read_back(res)[ids["cnt"]], (True, True, True))
        born = [nm for _i, nm in res["new_names"]]
        self.assertEqual(born.count("line of numbers"), 1)

    def test_a_number_parameter_the_table_lists_gets_no_row_and_stands_on_the_list_with_the_reason(self):
        N, res, ids, _l = self.build_ok()
        self.assertIn("a size: its unit is the byte", res["listed"][ids["siz"]])
        self.assertEqual(N.df_read_back(res)[ids["siz"]], (False, False, False))
        parsed = N.lr_parse(res["new_lines"])
        self.assertEqual([t for t in parsed if t[0] != "BAD" and t[3] == ids["siz"]], [])
        line = [r for r in N.df_list_rows(res) if r[1] == ids["siz"]]
        self.assertEqual(len(line), 1)
        self.assertEqual((line[0][2], line[0][3], line[0][4], line[0][6], line[0][7]), ("", "none", "", "", ""))          # its reason and empty cells
        self.assertIn("a size", line[0][5])

    def test_a_number_parameter_the_table_does_not_hold_gets_no_row_and_is_listed(self):
        N, res, ids, _l = self.build_ok()
        self.assertIn("holds no row", res["listed"][ids["unk"]])
        self.assertEqual(N.df_read_back(res)[ids["unk"]], (False, False, False))

    def test_a_name_of_the_table_that_two_things_carry_gets_no_row_for_either(self):
        N, res, ids, _l = self.build_ok()
        for k in ("shA", "shB"):
            self.assertIn("carried by 2 things", res["listed"][ids[k]])
            self.assertEqual(N.df_read_back(res)[ids[k]], (False, False, False))

    def test_with_no_table_every_number_parameter_is_listed_a_kind_is_never_defaulted(self):
        N, res, ids, _l = self.build_ok(table={})
        self.assertIn("holds no row", res["listed"][ids["cnt"]])
        self.assertNotIn("line of numbers", [nm for _i, nm in res["new_names"]])

    def test_a_parameter_with_a_reference_and_a_mark_is_refused_by_name_and_no_row_is_written(self):
        N = nf()
        with self.assertRaises(N.Refused) as cm:
            self.build()          # the full fixture holds the parameter 'mixed' with the reference livething and the mark 3
        self.assertIn("mixed", str(cm.exception))
        self.assertIn("references AND marks", str(cm.exception))

    def test_a_written_value_of_two_dots_gives_the_shape_tuple_by_the_checkers_own_count(self):
        N, res, ids, _l = self.build_ok()
        self.assertEqual(dict((x[1], x) for x in res["defs"])[ids["pair"]][3], "tuple")
        self.assertEqual(dict((x[1], x) for x in res["defs"])[ids["ref"]][3], "one dot")
        with open(TOOL, encoding="utf-8") as fh:
            self.assertIn("RCK.value_dots", fh.read())

    def test_a_name_born_twice_the_rows_stand_on_the_id_of_the_piece_and_no_thing_is_born(self):
        N, res, ids, _l = self.build_ok()
        for k in ("twA", "twB"):
            self.assertEqual(N.df_read_back(res)[ids[k]], (True, True, True))
        self.assertNotIn("twice", [nm for _i, nm in res["new_names"]])
        parsed = N.lr_parse(res["new_lines"])
        self.assertEqual(len([t for t in parsed if t[0] != "BAD" and t[3] in (ids["twA"], ids["twB"])]), 6)

    def test_the_word_line_of_numbers_already_in_the_copy_is_not_born_again_and_born_twice_is_refused(self):
        N, res, ids, _l = self.build_ok(line_born=1)
        self.assertNotIn("line of numbers", [nm for _i, nm in res["new_names"]])
        self.assertEqual(N.df_read_back(res)[ids["cnt"]], (True, True, True))
        with self.assertRaises(N.Refused):
            self.build_ok(line_born=2)

    def test_the_list_holds_one_line_for_each_parameter_of_the_set_the_name_first_the_id_last(self):
        N, res, ids, _l = self.build_ok(rows=[held("param:fresh", "host-a", "v", n=1)])
        rows = N.df_list_rows(res)
        self.assertEqual(len(rows), len(res["params"]))
        self.assertTrue(all(len(r) == 9 for r in rows))
        self.assertEqual([r[0] for r in rows if r[0] == "param:fresh"], ["param:fresh"])
        self.assertEqual(sorted(r[8] for r in rows if r[8] in res["written"]), sorted(res["written"]))          # every id of the counting function, once, as the last column
        self.assertTrue(all(r[1] == r[8] for r in rows))

    def test_PLANT_one_written_parameter_left_out_of_the_set_is_named_by_the_set_check(self):
        N, res, ids, _l = self.build_ok()
        self.assertEqual(N.df_unaccounted(res, res["written"]), [])
        left = dict(res)
        left["params"] = collections.OrderedDict((k, v) for k, v in res["params"].items() if k != ids["ref"])
        self.assertEqual(N.df_unaccounted(left, res["written"]), [ids["ref"]])

    def test_the_table_of_readings_is_read_by_path_and_sha256_and_a_bad_reading_is_refused(self):
        N = nf()
        t = N.df_number_table(REPO)
        self.assertEqual(len(t), 11)
        counts = sorted(k for k, v in t.items() if v[0] == self.COUNT)
        listed = sorted(k for k, v in t.items() if v[0] == self.LISTED)
        self.assertEqual((len(counts), len(listed)), (7, 4))
        self.assertEqual(listed, ["level-errno", "value", "value.cycle", "value.max_bytes"])
        d = scratch()
        bad = os.path.join(d, "t.tsv")
        with open(bad, "w", encoding="utf-8") as fh:
            fh.write("parameter\treading\twhy\nx\ta size\tw\n")
        with open(bad, "rb") as fh:
            sha = hashlib.sha256(fh.read()).hexdigest()
        with self.assertRaises(N.Refused) as cm:
            N.df_number_table(REPO, (bad, sha))
        self.assertIn("neither", str(cm.exception))
        with self.assertRaises(N.Refused):
            N.df_number_table(REPO, (bad, "0" * 64))

    def test_the_counting_function_hands_back_each_id_with_its_values_and_df_folded_is_its_count(self):
        N = nf()
        T = "1A72Ui0000000"
        lines = ["z.1 z.2:z.5-z.6 z.3:z.5-z.7 z.4:z.8-9 _ %s %s %s\n" % (T, T, T)]
        self.assertEqual(dict(N.df_written(lines)), {"z.5": ["z.6", "z.7"], "z.8": ["9"]})
        self.assertEqual(dict(N.df_folded(lines)), {"z.5": 2, "z.8": 1})

    def test_the_kind_word_of_the_step_is_the_word_the_actor_classes_step_reuses(self):
        self.assertEqual(nf().DF_KIND_LINE, nf().AC_KIND_LINE)


class T0Static(unittest.TestCase):
    def test_the_flag_is_default_off_needs_the_ledger_flag_and_the_constant_is_off(self):
        src = open(TOOL, encoding="utf-8").read()
        self.assertIn('ap.add_argument("--definitions", action="store_true"', src)
        self.assertIn("DF_OBSERVED_CHOICES = False", src)
        self.assertIn("--definitions needs --by-reference and --ledger-rows", src)
        self.assertTrue(nf().DF_OBSERVED_CHOICES is False)



@unittest.skipUnless(os.path.exists(HELD_WORLD) and os.path.exists(STREAM), "the held world copy and the stream are the lab's and are not here")
class I1Driver(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.d = scratch()
        inp = os.path.join(cls.d, "in")
        os.makedirs(inp)
        shutil.copy(PACK, os.path.join(inp, "pack-copy.json"))
        shutil.copy(HELD_WORLD, os.path.join(inp, "held-copy.jsonl"))
        shutil.copy(STREAM, os.path.join(inp, "stream-copy.txt"))
        cls.out = os.path.join(cls.d, "run")
        cls.cp = subprocess.run([sys.executable, "-I", TOOL, "--pack", os.path.join(inp, "pack-copy.json"), "--held-world", os.path.join(inp, "held-copy.jsonl"), "--obs-stream", os.path.join(inp, "stream-copy.txt"),
                                 "--out", cls.out, "--round", "--by-reference", "--skip-own-checks", "--ledger-rows", "--definitions"], capture_output=True, text=True, cwd=REPO)

    def rd(self, *p):
        with open(os.path.join(self.out, *p), encoding="utf-8") as fh:
            return fh.read()

    def test_the_run_is_green_and_the_definitions_copy_is_the_ledger_copy_plus_the_added_rows(self):
        self.assertEqual(self.cp.returncode, 0, self.cp.stdout[-800:] + self.cp.stderr[-800:])
        led = self.rd("ledger", "candidate-founding.lines")
        copy = self.rd("definitions", "candidate-founding.lines")
        added = self.rd("definitions", "DEFINITIONS-ROWS.lines")
        self.assertEqual(copy, led + added)
        self.assertIn("(DF1 iii) ONE FATE EACH", self.rd("CHECKS.txt"))
        self.assertIsNone(re.search(r"RED +\(DF1", self.rd("CHECKS.txt")))

    def test_one_fate_line_per_held_parameter_row(self):
        held_rows = [x for x in self.rd("HELD-INTERIM.tsv").split("\n") if x][1:]
        fates = [x for x in self.rd("definitions", "FATES.tsv").split("\n") if x][1:]
        self.assertEqual(len(fates), len(held_rows))
        self.assertTrue(all(f.split("\t")[6] in ("LISTED", "BORN-WITH-DEFINITION") for f in fates))
        self.assertEqual([f for f in fates if f.split("\t")[6] == "NOT-DEFINED"], [], "the case none is gone")

    def test_the_row_checker_reads_the_definitions_copy_and_the_added_rows_refuse_nothing(self):
        from tools.constitution import row_check as rc
        d = os.path.join(self.out, "definitions")
        cand = rc.read_candidate(d)
        rep = rc.run_checks(cand)
        first_added = len(self.rd("ledger", "candidate-founding.lines").split("\n")) - 1
        refused = [n for n in range(first_added + 1, len(cand.rows) + 1) for k in rc.CHECKS if rep.cells[n][k] == rc.REFUSE]
        self.assertEqual(refused, [], "the definition rows break a check")

    def test_the_region_rows_of_rg1_are_read_by_the_checker_c15b_and_c16b_are_lines_of_its_output_and_every_refusal_is_owned(self):
        born = os.path.join(REPO, "tools", "constitution", "born_in_candidate.py")
        rg = os.path.join(self.d, "rg1")
        cp = subprocess.run([sys.executable, "-I", born, os.path.join(self.out, "definitions"), "--out", rg], capture_output=True, text=True, cwd=REPO)
        self.assertEqual(cp.returncode, 0, cp.stdout[-600:] + cp.stderr[-600:])
        rcpath = os.path.join(REPO, "tools", "constitution", "row_check.py")
        cp = subprocess.run([sys.executable, "-I", rcpath, rg, "--out", os.path.join(rg, "row-check")], capture_output=True, text=True, cwd=REPO)
        self.assertIn(cp.returncode, (0, 1), cp.stdout[-600:] + cp.stderr[-600:])
        cases = dict((l.split("\t")[0], l.split("\t")) for l in open(os.path.join(rg, "row-check", "REGION-CASES.tsv"), encoding="utf-8").read().split("\n")[1:] if l)
        for case in ("C15b", "C16b"):
            self.assertEqual((cases[case][1], cases[case][2], cases[case][3], cases[case][5]), ("REFUSED", "REFUSE", "REFUSE", "yes"), case)     # the candidate's own region rows refuse L23's and L07's cases
        reds = [l.split("\t") for l in open(os.path.join(rg, "row-check", "REDS.tsv"), encoding="utf-8").read().split("\n")[1:] if l]
        self.assertEqual([r for r in reds if r[4] == "UNOWNED"], [], "a refusal with no owner")
        self.assertTrue(all(r[4].startswith(("CC4", "RG1", "OR1", "LISTED")) for r in reds), set(r[4] for r in reds))          # the genesis order's, a worked case the candidate's region rows answer other than the side file (RG1's, inferred), a row citing nothing (OR1's cite map), a gate act the regions refuse (LISTED for mtr's word)
        self.assertEqual([r for r in reds if r[1] == "c4"], [], "a folded value refused for a range nobody stated (mtr :9590 (1))")
        listed = [l.split("\t")[1] for l in open(os.path.join(rg, "row-check", "LISTED.tsv"), encoding="utf-8").read().split("\n")[1:] if l]
        self.assertTrue(listed and set(listed) <= {"any-action", "append_op", "refrain"}, set(listed))

    def test_the_worked_cases_read_by_act_on_the_reordered_copy_c15b_and_c16b_are_lines_of_the_output(self):
        rg = os.path.join(self.d, "rg1")
        if not os.path.isdir(rg):
            self.test_the_region_rows_of_rg1_are_read_by_the_checker_c15b_and_c16b_are_lines_of_its_output_and_every_refusal_is_owned()
        go = os.path.join(self.d, "go")
        cp = subprocess.run([sys.executable, "-I", os.path.join(REPO, "tools", "refound", "genesis_order.py"), rg, "--out", go], capture_output=True, text=True, cwd=REPO)
        self.assertEqual(cp.returncode, 0, cp.stdout[-600:] + cp.stderr[-600:])
        cp = subprocess.run([sys.executable, "-I", os.path.join(REPO, "tools", "constitution", "row_check.py"), go, "--out", os.path.join(go, "row-check")], capture_output=True, text=True, cwd=REPO)
        self.assertIn(cp.returncode, (0, 1), cp.stdout[-600:] + cp.stderr[-600:])
        cases = dict((l.split("\t")[0], l.split("\t")) for l in open(os.path.join(go, "row-check", "REGION-CASES.tsv"), encoding="utf-8").read().split("\n")[1:] if l)
        for case in ("C15b", "C16b"):
            self.assertEqual((cases[case][1], cases[case][2]), ("REFUSED", "REFUSE"), case)          # the side file's verdict; the candidate column reads REFUSE or says the rule book refused the reordered rows (a finding, listed in REDS.tsv)
            self.assertIn(cases[case][3], ("REFUSE", "refused by the rule book"), case)
        reds = open(os.path.join(go, "row-check", "REDS.tsv"), encoding="utf-8").read()
        if "refused by the rule book" in cases["C15b"][3]:
            self.assertIn("the region rows of the copy are refused by the rule book", reds)

    def test_the_list_holds_every_id_of_the_counting_function_once_and_every_held_parameter_by_name(self):
        N = nf()
        led = self.rd("ledger", "candidate-founding.lines").splitlines(True)
        ids = set(N.df_written(led))
        lst = [x.split("\t") for x in self.rd("definitions", "NOT-STATED.tsv").split("\n") if x]
        self.assertEqual(lst[0][0], "parameter")
        self.assertEqual(lst[0][-1], "thing_id")
        body = lst[1:]
        last = [r[-1] for r in body]
        self.assertEqual(len(last), len(set(last)))
        self.assertTrue(ids <= set(last), sorted(ids - set(last))[:5])
        held_targets = set(f.split("\t")[4] for f in self.rd("definitions", "FATES.tsv").split("\n")[1:] if f)
        self.assertTrue(held_targets <= set(r[0] for r in body))
        self.assertEqual([r for r in body if r[0] == "param:default"], [])

    def test_the_number_parameters_by_the_table_the_counts_have_the_kind_and_the_listed_have_no_row(self):
        N = nf()
        table = N.df_number_table(REPO)
        names = [x.split("\t") for x in self.rd("definitions", "candidate-names.tsv").split("\n") if x]
        self.assertEqual([nm for _i, nm in names].count("line of numbers"), 1)
        defs = dict((r.split("\t")[0], r.split("\t")) for r in self.rd("definitions", "DEFINITIONS.tsv").split("\n")[1:] if r)
        for nm, (reading, _why) in table.items():
            r = defs.get(nm) or defs.get("param:" + nm)          # a held parameter that is also written keeps its held name
            self.assertIsNotNone(r, nm)
            if reading == N.DF_READING_COUNT:
                self.assertEqual(r[2], "line of numbers", nm)
            else:
                self.assertEqual(r[2:5], ["-", "-", "-"], nm)
        lst = dict((r.split("\t")[0], r.split("\t")) for r in self.rd("definitions", "NOT-STATED.tsv").split("\n")[1:] if r)
        for nm, (reading, _why) in table.items():
            self.assertEqual((lst.get(nm) or lst["param:" + nm])[3], "written" if reading == N.DF_READING_COUNT else "none", nm)

    def test_the_candidate_files_of_the_run_are_unchanged_by_the_flag(self):
        # the base candidate of the run equals the copy less the ledger and definition rows
        base = self.rd("candidate-founding.lines")
        copy = self.rd("definitions", "candidate-founding.lines")
        self.assertTrue(copy.startswith(base))


if __name__ == "__main__":
    unittest.main()
