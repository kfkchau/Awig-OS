# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: engine-tests · OS-architecture vocabulary (tests of tools/constitution/math_census.py, the census of the math as a command: each site of each tool read as CALL, TIED VIEW, TOOL-ONLY or UNTIED; every class is shown on a crafted copy that refuses its plant). NON-GOAL: no offensive capability. Validate by reading and by running its module. Full declaration: SCOPE-STATEMENT.md. · SPDX-License-Identifier: GPL-3.0-or-later · Copyright (C) Kelvin Chau · see LICENSE and LICENSING.md
"""PART M0 (design/88 plan row M0): tests/test_awigos_sw6e_m0_the_math_census.py - tools/constitution/math_census.py and MATH-SITES.tsv.

A crafted root holds a copy of words.py, one toy tool and (when asked) a tie check and a view module. Each class has a base that reads it and a plant that moves it:
a gained call reads CALL, a taken-away call reads UNTIED, a view coded in two modules reads RED, a table naming a function that does not exist is refused by name.
"""
import os
import shutil
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
sys.path.insert(0, REPO)
keep, sys.dont_write_bytecode = sys.dont_write_bytecode, True
try:
    from tools.constitution import math_census as mc
finally:
    sys.dont_write_bytecode = keep

HDR = "\t".join(mc.COLS)
TOOL_CALLS = "from . import words\n\n\ndef decide(x):\n    return words.line(x)\n"
TOOL_PLAIN = "from . import words\n\n\ndef decide(x):\n    return x + 1\n"


def make_root(tool_src, view_src=None, extra_tool=None, with_tie=True):
    root = tempfile.mkdtemp(prefix="m0-")
    d = os.path.join(root, "tools", "constitution")
    os.makedirs(d)
    shutil.copy(os.path.join(REPO, "tools", "constitution", "words.py"), d)
    with open(os.path.join(d, "toy.py"), "w") as fh:
        fh.write(tool_src)
    if with_tie:
        with open(os.path.join(d, "tie.py"), "w") as fh:
            fh.write("# the tie check\n")
    if view_src is not None:
        with open(os.path.join(d, "viewmod.py"), "w") as fh:
            fh.write(view_src)
    if extra_tool is not None:
        with open(os.path.join(d, "other.py"), "w") as fh:
            fh.write(extra_tool)
    return root


def table(root, role="decider", fn="decide", formula="W06", view="-", tie="-", file="tools/constitution/toy.py"):
    p = os.path.join(root, "sites.tsv")
    with open(p, "w") as fh:
        fh.write(HDR + "\n" + "\t".join(["S001", role, file, fn, formula, "-", view, tie, "sure", "1-2"]) + "\n")
    return p


class Plants(unittest.TestCase):
    def tearDown(self):
        for r in getattr(self, "roots", []):
            shutil.rmtree(r, ignore_errors=True)

    def root(self, *a, **k):
        r = make_root(*a, **k)
        self.roots = getattr(self, "roots", []) + [r]
        return r

    def cls(self, root, **k):
        rows, red = mc.census(table(root, **k), root)
        return rows[0][1], red

    def test_site_that_calls_its_formula_reads_call(self):
        r = self.root(TOOL_CALLS)
        self.assertEqual(self.cls(r)[0], "CALL")

    def test_call_taken_away_reads_untied_and_gained_reads_call(self):
        r = self.root(TOOL_PLAIN)
        self.assertEqual(self.cls(r)[0], "UNTIED")
        with open(os.path.join(r, "tools/constitution/toy.py"), "w") as fh:
            fh.write(TOOL_CALLS)
        self.assertEqual(self.cls(r)[0], "CALL")
        with open(os.path.join(r, "tools/constitution/toy.py"), "w") as fh:
            fh.write(TOOL_PLAIN)
        self.assertEqual(self.cls(r)[0], "UNTIED")

    def test_a_call_of_another_formula_is_no_call(self):
        r = self.root(TOOL_CALLS)
        self.assertEqual(self.cls(r, formula="W09")[0], "UNTIED")       # words.line is W06's; the site's formula is W09 (nested)

    def test_name_imported_from_words_and_alias_read_as_call(self):
        r = self.root("from .words import line as ln\n\n\ndef decide(x):\n    return ln(x)\n")
        self.assertEqual(self.cls(r)[0], "CALL")
        r2 = self.root("from . import words as w\n\n\ndef decide(x):\n    return w.line(x)\n")
        self.assertEqual(self.cls(r2)[0], "CALL")

    def test_a_call_in_a_nested_function_counts_and_a_comment_does_not(self):
        r = self.root("from . import words\n\n\ndef decide(x):\n    def inner(y):\n        return words.line(y)\n    return inner(x)\n")
        self.assertEqual(self.cls(r)[0], "CALL")
        r2 = self.root("from . import words\n\n\ndef decide(x):\n    # words.line(x) is not called here\n    return x\n")
        self.assertEqual(self.cls(r2)[0], "UNTIED")

    def test_tied_view_read_when_the_one_view_is_called(self):
        r = self.root("from . import viewmod\n\n\ndef decide(x):\n    return viewmod.view_line(x)\n", view_src="def view_line(x):\n    return x\n")
        self.assertEqual(self.cls(r, view="tools/constitution/viewmod.py:view_line"), ("TIED VIEW", []))

    def test_view_not_called_is_untied(self):
        r = self.root(TOOL_PLAIN, view_src="def view_line(x):\n    return x\n")
        self.assertEqual(self.cls(r, view="tools/constitution/viewmod.py:view_line")[0], "UNTIED")

    def test_view_coded_in_two_modules_is_red(self):
        r = self.root("from . import viewmod\n\n\ndef decide(x):\n    return viewmod.view_line(x)\n", view_src="def view_line(x):\n    return x\n",
                      extra_tool="def view_line(x):\n    return x + 0\n")
        p = table(r, view="tools/constitution/viewmod.py:view_line")
        with open(p, "a") as fh:
            fh.write("\t".join(["S002", "decider", "tools/constitution/other.py", "view_line", "W06", "-", "-", "-", "sure", "1-2"]) + "\n")
        rows, red = mc.census(p, r)
        self.assertEqual(len(red), 1)
        self.assertIn("view view_line is coded in 2 modules", red[0])
        self.assertEqual(mc.main(["--sites", p, "--root", r]), 1)

    def test_view_named_at_two_modules_in_the_table_is_red(self):
        r = self.root(TOOL_PLAIN, view_src="def view_line(x):\n    return x\n")
        p = table(r, view="tools/constitution/viewmod.py:view_line")
        with open(p, "a") as fh:
            fh.write("\t".join(["S002", "decider", "tools/constitution/toy.py", "decide", "W06", "-", "tools/constitution/toy.py:view_line", "-", "sure", "1-2"]) + "\n")
        rows, red = mc.census(p, r)
        self.assertTrue(any("named at 2 modules" in x for x in red))

    def test_function_that_does_not_exist_is_refused_by_name(self):
        r = self.root(TOOL_CALLS)
        with self.assertRaises(mc.Refused) as cm:
            mc.census(table(r, fn="no_such_function"), r)
        self.assertIn("no_such_function", str(cm.exception))
        self.assertEqual(mc.main(["--sites", table(r, fn="no_such_function"), "--root", r]), 2)

    def test_file_or_formula_that_does_not_exist_is_refused(self):
        r = self.root(TOOL_CALLS)
        with self.assertRaises(mc.Refused):
            mc.census(table(r, file="tools/constitution/nope.py"), r)
        with self.assertRaises(mc.Refused):
            mc.census(table(r, formula="W99"), r)

    def test_tool_only_needs_a_chain_or_measure_role_and_a_present_tie(self):
        r = self.root(TOOL_PLAIN)
        self.assertEqual(self.cls(r, role="chain", tie="tools/constitution/tie.py")[0], "TOOL-ONLY")
        self.assertEqual(self.cls(r, role="measure", tie="tools/constitution/tie.py")[0], "TOOL-ONLY")
        self.assertEqual(self.cls(r, role="decider", tie="tools/constitution/tie.py")[0], "UNTIED")      # a decider is never tied by output
        self.assertEqual(self.cls(r, role="generator", tie="tools/constitution/tie.py")[0], "UNTIED")
        self.assertEqual(self.cls(r, role="chain", tie="tools/constitution/missing.py")[0], "UNTIED")    # a tie that is not there ties nothing
        r2 = self.root(TOOL_CALLS)
        self.assertEqual(self.cls(r2, role="chain", tie="tools/constitution/tie.py")[0], "CALL")         # a call outranks the tie

    def test_ms1_a_function_words_py_does_not_define_is_refused_by_name(self):
        r = self.root(TOOL_CALLS)
        with self.assertRaises(mc.Refused) as cm:
            mc.census(table(r, formula="no_such_slots"), r)
        self.assertIn("no_such_slots", str(cm.exception))
        self.assertEqual(mc.main(["--sites", table(r, formula="no_such_slots"), "--root", r]), 2)
        self.assertEqual(self.cls(r, formula="tuple_slots")[0], "UNTIED")          # a function named by its own name is accepted; a marked one (line) is not read by its own name
        with self.assertRaises(mc.Refused):
            mc.census(table(r, formula="line"), r)

    def test_ms1_a_row_naming_tuple_slots_reads_call_when_its_site_gains_a_call_of_it(self):
        r = self.root(TOOL_PLAIN)
        self.assertEqual(self.cls(r, formula="tuple_slots")[0], "UNTIED")
        with open(os.path.join(r, "tools/constitution/toy.py"), "w") as fh:
            fh.write("from . import words\n\n\ndef decide(x):\n    return words.tuple_slots(None, x)\n")
        self.assertEqual(self.cls(r, formula="tuple_slots")[0], "CALL")
        self.assertEqual(self.cls(r, formula="W06")[0], "UNTIED")          # that call is no call of W06's line

    def test_malformed_table_is_refused(self):
        r = self.root(TOOL_CALLS)
        p = os.path.join(r, "bad.tsv")
        with open(p, "w") as fh:
            fh.write(HDR + "\nS001\tdecider\n")
        with self.assertRaises(mc.Refused):
            mc.census(p, r)
        with open(p, "w") as fh:
            fh.write("wrong\theader\n")
        with self.assertRaises(mc.Refused):
            mc.census(p, r)


class RealTable(unittest.TestCase):
    def test_the_table_holds_the_164_sites_and_every_function_exists(self):
        rows, red = mc.census()
        import re as _re
        with open(mc.SITES if hasattr(mc, "SITES") else "tools/constitution/MATH-SITES.tsv") as fh:
            said = int(_re.search(r"\((\d+)\)", fh.readline()).group(1))
        self.assertEqual(len(rows), said)
        self.assertEqual(red, [])
        self.assertEqual(len({s["site"] for s, _ in rows}), said)

    def test_census_counts_match_the_census_text_by_tool(self):
        rows, _ = mc.census()
        n = {}
        for s, _k in rows:
            n[s["file"].rsplit("/", 1)[1]] = n.get(s["file"].rsplit("/", 1)[1], 0) + 1
        want = {"loop.py": 28, "reader.py": 20, "region_query.py": 8, "region_store.py": 3, "genesis_order.py": 17, "lift.py": 16, "oath_row.py": 15,
                "born_in_candidate.py": 11, "rules_as_regions.py": 14, "sw6e_comparison.py": 13, "scenarios.py": 12, "copy_reader.py": 1}          # PART 6 sitting 1: S159 (copy_table) moved with its function, unchanged, from scenarios.py to copy_reader.py
        self.assertEqual(n, want)

    def test_two_runs_are_byte_equal_and_the_last_line_names_the_untied(self):
        a = mc.render(*mc.census())
        b = mc.render(*mc.census())
        self.assertEqual(a, b)
        last = a.rstrip("\n").split("\n")[-1]
        self.assertRegex(last, r"^UNTIED decider=\d+ generator=\d+$")

    def test_every_class_is_one_of_the_four(self):
        rows, _ = mc.census()
        self.assertTrue(all(k in mc.CLASSES for _s, k in rows))


if __name__ == "__main__":
    unittest.main()
