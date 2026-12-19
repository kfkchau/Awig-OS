# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: engine-tests · OS-architecture vocabulary (the regression test of
# AWIG-RN1B: the second definition of design/79's words 9, 10, 13 and constructions C03, C06, C11, written from dot sets alone and
# hashed before the module was read, is held to its hash, to its independence and to the text; and the exhaustive check over the
# bounded lattice runs it against the module). Host only. NON-GOAL: no offensive capability. Full declaration: SCOPE-STATEMENT.md.
"""tests/test_awigos_foundation_lattice.py - AWIG-RN1B, design/81 section 6 kind (g). HOST ONLY: no guest, no record, no src.

Reads tools/foundation/run_lattice.py, tools/foundation/lattice_second.py and tools/foundation/words.py by path (TREE_BOUND), and the
SECOND-HASH.txt of the RN1B evidence folder. The long families (BOX worlds, every BREAKDOWN) run in the tool, not here; here run the
families and slices that finish in seconds, and every probe the build made lands as a test.
"""
import ast
import hashlib
import importlib.util
import io
import os
import re
import shutil
import tempfile
import tokenize
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RUN_LATTICE = os.path.join(ROOT, "tools/foundation/run_lattice.py")
SECOND = os.path.join(ROOT, "tools/foundation/lattice_second.py")
WORDS = os.path.join(ROOT, "tools/constitution/words.py")
EVIDENCE = os.path.join(ROOT, "planning/evidence/AWIG-RN1B-THE-RUNNER-PART-TWO-THE-EXHAUSTIVE-CHECK-OVER-A-BOUNDED-LATTICE-AGAINST-A-"
                              "SECOND-DEFINITION-WRITTEN-FROM-DOT-SETS-ALONE")
SECOND_SHA = "c01ce70e639e5c240e4d18cde524320738af009a0acc605c7063c40a1a164340"


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


RL = load(RUN_LATTICE, "rn1b_run_lattice")


def sha256(path):
    with open(path, "rb") as fh:
        return hashlib.sha256(fh.read()).hexdigest()


class TheSecondDefinitionIsApart(unittest.TestCase):
    """A2 (i): the second file is the one hashed before the module was read, and it names no function of the module."""

    def test_the_second_file_is_the_one_hashed_before_the_module_was_read(self):
        self.assertEqual(sha256(SECOND), SECOND_SHA)
        self.assertEqual(RL.SECOND_SHA, SECOND_SHA)
        with open(os.path.join(EVIDENCE, "SECOND-HASH.txt"), encoding="utf-8") as fh:
            text = fh.read()
        self.assertIn("sha256: " + SECOND_SHA, text)

    def test_the_second_file_names_no_function_of_the_module_and_imports_nothing(self):
        with open(WORDS, encoding="utf-8") as fh:
            module_names = {n.name for n in ast.walk(ast.parse(fh.read())) if isinstance(n, (ast.FunctionDef, ast.ClassDef))}
        with open(SECOND, encoding="utf-8") as fh:
            src = fh.read()
        names = {t.string for t in tokenize.generate_tokens(io.StringIO(src).readline) if t.type == tokenize.NAME}
        self.assertGreater(len(module_names), 50)
        self.assertEqual(module_names & names, set())
        self.assertEqual([n for n in ast.walk(ast.parse(src)) if isinstance(n, (ast.Import, ast.ImportFrom))], [])

    def test_a_run_against_an_unhashed_second_file_is_refused_unless_it_says_plant(self):
        with tempfile.TemporaryDirectory() as tmp:
            copy = os.path.join(tmp, "second_copy.py")
            shutil.copy(SECOND, copy)
            with open(copy, "a", encoding="utf-8") as fh:
                fh.write("\n# one byte more\n")
            self.assertEqual(RL.main(["--family", "SEG", "--out", tmp, "--second", copy]), 2)


class TheSecondDefinitionReadsTheText(unittest.TestCase):
    """The second definition gives design/79's own answers: word 9's table and examples, word 10's survey."""

    @classmethod
    def setUpClass(cls):
        cls.S = load(SECOND, "rn1b_second_for_text")

    def test_word9_the_procedure_agrees_with_the_thirteen_row_table_on_every_pair_of_8_dots(self):
        table = {("+", "+", "+", "+"): "UR", ("+", "+", "0", "+"): "AD", ("+", "+", "-", "+"): "IN", ("+", "+", "-", "0"): "NSi",
                 ("+", "+", "-", "-"): "EMi", ("0", "+", "-", "+"): "NS", ("0", "+", "-", "0"): "SAME", ("0", "+", "-", "-"): "NSi",
                 ("-", "+", "-", "+"): "EM", ("-", "+", "-", "0"): "NS", ("-", "+", "-", "-"): "IN", ("-", "0", "-", "-"): "AD",
                 ("-", "-", "-", "-"): "UR"}
        sign = lambda x, y: "+" if x < y else ("0" if x == y else "-")
        wide = [(j, k) for j in range(8) for k in range(j + 1, 8)]
        reached = set()
        for a in wide:
            for b in wide:
                key = (sign(a[0], b[0]), sign(a[0], b[1]), sign(a[1], b[0]), sign(a[1], b[1]))
                reached.add(key)
                self.assertEqual(self.S.ds_w9(self.S.ds_dots(*a), self.S.ds_dots(*b)), table[key], (a, b))
        self.assertEqual(reached, set(table))

    def test_word9_the_owners_five_examples_against_0_to_10(self):
        for a, want in (((12, 15), "UR"), ((10, 15), "AD"), ((7, 14), "IN"), ((0, 5), "NS"), ((3, 7), "EM")):
            self.assertEqual(self.S.ds_w9(self.S.ds_dots(*a), self.S.ds_dots(0, 10)), want)

    def test_word9_a_one_dot_side_is_refused(self):
        self.assertEqual(self.S.ds_w9(self.S.ds_dots(3, 3), self.S.ds_dots(0, 5)), "REFUSED")
        self.assertEqual(self.S.ds_w9(self.S.ds_dots(0, 5), self.S.ds_dots(5, 5)), "REFUSED")

    def test_word10_the_survey_at_measure_point_one_and_point_zero_one(self):
        d = self.S.ds_dots
        self.assertEqual(self.S.ds_class_check(0, 30, [d(0, 10), d(10, 20), d(20, 29), d(30, 30)]), ("REFUSED", (), (10, 20), ()))
        got = self.S.ds_class_check(0, 300, [d(0, 100), d(100, 200), d(200, 290), d(300, 300)])
        self.assertEqual((got[2], got[3]), ((100, 200), tuple(range(291, 300))))
        self.assertEqual(self.S.ds_class_check(0, 30, [d(0, 9), d(10, 19), d(20, 29), d(30, 30)])[0], "PASS")
        self.assertEqual(self.S.ds_class_check(0, 30, [d(0, 29), d(35, 35)])[1], (1,))


class TheBound(unittest.TestCase):
    """A2 (ii): each family's case count equals the A0 census figure, and the second definition's answer counts equal the formula's."""

    @classmethod
    def setUpClass(cls):
        cls.S = load(SECOND, "rn1b_second_for_bound")

    def test_every_family_counts_the_a0_figure(self):
        self.assertEqual(RL.A0_COUNTS, {"SEG": 1296, "CLASS": 10946, "BOX": 171700, "BREAKDOWN": 515000, "REGION": 4320})
        for fam in RL.FAMILIES:
            self.assertEqual(RL.count_family(fam), RL.A0_COUNTS[fam], fam)

    def test_the_second_definitions_answer_counts_equal_the_formula(self):
        S = self.S
        tally = {}
        for a, b in RL.seg_cases():
            w = S.ds_w9(S.ds_dots(*a), S.ds_dots(*b))
            tally[w] = tally.get(w, 0) + 1
        self.assertEqual(tally, {"SAME": 28, "UR": 140, "AD": 112, "IN": 140, "NS": 112, "NSi": 112, "EM": 70, "EMi": 70, "REFUSED": 512})
        passing = sum(1 for _o, _s, _e, p in RL.class_cases() if S.ds_class_check(0, 6, [S.ds_dots(a, b) for a, b in p])[0] == "PASS")
        self.assertEqual(passing, 144)
        regs = RL.regions()
        member = sum(1 for i, (p, q) in RL.region_cases()
                     if S.ds_region_holds({n: S.ds_dots(*regs[i][n]) for n in regs[i]}, {"x": p, "y": q}) == "MEMBER")
        self.assertEqual(member, 640)


class TheComparison(unittest.TestCase):
    """A2 (iii): the module against the second definition, case by case, on the families that run in seconds."""

    @classmethod
    def setUpClass(cls):
        cls.lat = RL.Lattice()

    def test_seg_every_one_of_1296_pairs_agrees(self):
        bad = [t for t, same in map(self.lat.seg_line, RL.seg_cases()) if not same]
        self.assertEqual(bad, [])

    def test_region_every_one_of_4320_cases_agrees(self):
        bad = [t for t, same in map(self.lat.region_line, RL.region_cases()) if not same]
        self.assertEqual(bad, [])

    def test_box_pairs_agree_on_every_pair_and_a_box_one_cell_wide_is_refused_by_both(self):
        """AWIG-CC2F: the root of every BOX difference of RN1B is fixed in the module. The box rule reads a one-dot side as word 9 does and the second
        definition does (its reading R1, design/79 word 9 and C06): REFUSED. All 10000 ordered pairs of boxes agree, and every pair with a box one cell
        wide is REFUSED on both sides. (RN1B pinned the old answer here: the two sides differed exactly where a box is one cell wide.)"""
        one = lambda i: self.lat.boxes[i][0] == self.lat.boxes[i][1] or self.lat.boxes[i][2] == self.lat.boxes[i][3]
        for i in range(100):
            for j in range(100):
                sd, md = self.lat.second_box_word(i, j), self.lat.module_box_word(i, j)
                self.assertEqual(sd, md, (i, j, sd, md))
                if one(i) or one(j):
                    self.assertEqual(sd, "REFUSED")

    def test_box_worlds_of_three_wide_boxes_agree_on_a_slice(self):
        wide = [i for i, b in enumerate(self.lat.boxes) if b[0] < b[1] and b[2] < b[3]]
        import itertools
        worlds = list(itertools.combinations_with_replacement(wide, 3))[::40]
        bad = [t for t, same in map(self.lat.box_line, worlds) if not same]
        self.assertEqual(bad, [])

    def test_class_every_cut_agrees_in_the_stored_runs_and_in_the_owned_writing_in_either_order(self):
        """AWIG-CC2F: the two roots of every CLASS difference of RN1B are fixed in the module. With a class outside the range the module names it AND counts the dots in
        two classes and the holes (root 1); the owned writing of a split dot, read in increasing and in decreasing order of the marks, gives the stored runs (root 2).
        Every one of the 10946 cuts agrees with the second definition in all three readings, verdict and values. (RN1B pinned the old answer here.)"""
        bad = [t for t, same in map(self.lat.class_line, RL.class_cases()) if not same]
        self.assertEqual(bad, [])

    def test_breakdown_agrees_on_a_slice_of_every_parent(self):
        import itertools
        cases = list(itertools.islice(RL.breakdown_cases(), 0, 515000, 1030))
        bad = [t for t, same in map(self.lat.breakdown_line, cases) if not same]
        self.assertEqual(bad, [])


class ThePlant(unittest.TestCase):
    """A2 (iv): one answer of the second definition flipped on a scratch copy; the comparison names that case, red."""

    def test_a_flipped_word9_answer_is_named_and_red(self):
        with open(SECOND, encoding="utf-8") as fh:
            src = fh.read()
        anchor = '    if len(za) < 2 or len(zb) < 2:\n        return "REFUSED"\n'
        self.assertEqual(src.count(anchor), 1)
        planted = src.replace(anchor, anchor + '    if za == frozenset((1, 2, 3)) and zb == frozenset((3, 4, 5)):\n        return "UR"\n')
        with tempfile.TemporaryDirectory() as tmp:
            copy = os.path.join(tmp, "second_planted.py")
            with open(copy, "w", encoding="utf-8") as fh:
                fh.write(planted)
            lat = RL.Lattice(copy)
            bad = [t for t, same in map(lat.seg_line, RL.seg_cases()) if not same]
            self.assertEqual(bad, ["SEG 1-3 3-5 | SD UR | MOD AD"])
            self.assertEqual(RL.main(["--family", "SEG", "--out", tmp, "--second", copy, "--plant"]), 1)
            with open(os.path.join(tmp, "SEG.diff"), encoding="utf-8") as fh:
                self.assertEqual(fh.read(), "SEG 1-3 3-5 | SD UR | MOD AD | DIFFER\n")


if __name__ == "__main__":
    unittest.main()
