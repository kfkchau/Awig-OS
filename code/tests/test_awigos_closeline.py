# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: engine-tests · OS-architecture vocabulary (tests of the tool that writes a close line's fields from a run file).
# NON-GOAL: no offensive capability. Validate by reading and by running its module. Full declaration: SCOPE-STATEMENT.md.
"""tests/test_awigos_closeline.py - AWIG-LT1: tools/test/closeline.py writes the fields of a close line from a RUN.txt and writes the red, never CLOSED, over a red.

  TestTheFields       a run file made here (green): the commit, the status, each module with its count, the hash lists equal, the sentence; the arguments echoed; the tokens against the price names.
  TestTheRed          a module changed to FAIL, one input hash changed, a start list with no end list, a file with no module line, a PASS line beside a non-zero exit line: each RED with its reason, none CLOSED.
  TestTheRealFiles    the tool over the run files of AC1 (take 2), AWIG-VE4 (resume 4) and AWIG-RT1 segment 3 (take 2), the files three filed close lines name: the same figures mgr filed.
  TestThePlant        PLANT 2: a copy of the tool that writes CLOSED over a red; the red check fails on it (the check can fail).
"""
import glob
import importlib.util
import os
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
TOOL = os.path.join(REPO, "tools", "test", "closeline.py")
EVID = os.path.join(REPO, "planning", "evidence")

_spec = importlib.util.spec_from_file_location("awigos_lt1_closeline", TOOL)
cl = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(cl)

H1, H2, H3 = "a" * 64, "b" * 64, "c" * 64


def run_text(modules=(("test_awigos_one", "PASS 12 tests 1.50s [test_awigos_one]", 0), ("test_awigos_two", "PASS 7 tests 0.20s [test_awigos_two] skipped=2", 0)),
             end_hash=H2, sentence=True, start_list=True, end_list=True, after=()):
    out = ["commit at the start: abc123def 2026-11-12T10:00:00+11:00", "MemAvailable MB before: 2500", "$ git status --short src tests tools planning/contracts   (BEFORE)", "(end of status)",
           "INPUT FILES the run reads, sha256 AT START:"] if start_list else ["commit at the start: abc123def 2026-11-12T10:00:00+11:00"]
    if start_list:
        out += ["%s  tools/one.py" % H1, "%s  tests/two.py" % H3]
    for name, line, code in modules:
        out += ["MemAvailable MB before %s: 2400" % name, line, "# exit %d for %s at 2026-11-12T00:00:00Z" % (code, name)]
    if end_list:
        out += ["INPUT FILES sha256 AT END:", "%s  tools/one.py" % (H1 if end_hash == H2 else end_hash), "%s  tests/two.py" % H3]
    if sentence:
        out.append("INPUTS: none moved between start and end")
    out += ["commit at the end: fed321cba 2026-11-12T10:30:00+11:00", "$ git status --short src tests tools planning/contracts   (AFTER)"] + list(after) + ["(end of status)", ""]
    return "\n".join(out)


def read(path):
    with open(path, encoding="utf-8") as fh:
        return fh.read()


def tool(path, *extra, tool_path=TOOL):
    r = subprocess.run([sys.executable, "-B", tool_path, path] + list(extra), capture_output=True, text=True, timeout=60, cwd=REPO)
    return r.returncode, r.stdout, r.stderr


def written(text, *extra, tool_path=TOOL):
    with tempfile.TemporaryDirectory() as d:
        p = os.path.join(d, "RUN.txt")
        with open(p, "w", encoding="utf-8") as fh:
            fh.write(text)
        return tool(p, *extra, tool_path=tool_path)


def red_line_problems(code, out):
    """What is wrong with a tool's answer over a RED run file: it must exit 1, say RED, give a reason, and never hold the word CLOSED."""
    bad = []
    if code != 1:
        bad.append("exit %d, not 1" % code)
    if "RED" not in out:
        bad.append("no RED")
    if "CLOSED" in out:
        bad.append("the word CLOSED is written")
    return bad


class TestTheFields(unittest.TestCase):
    def test_a_green_run_file_gives_the_commit_the_modules_the_lists_and_the_sentence(self):
        code, out, err = written(run_text(), "--unit", "AWIG-X", "--level", "4", "--diff", "git diff abc HEAD -- tools", "--sentence", "mgr's sentence.")
        self.assertEqual((code, err), (0, ""), out)
        self.assertEqual(out.count("\n"), 1)                                        # ONE line
        for want in ("AWIG-X; CLOSED; LEVEL 4;", "commit abc123def at the start, fed321cba at the end", "2 of 2 PASS: test_awigos_one 12, test_awigos_two 7 skipped=2",
                     "EQUAL by path and by sha256", "'INPUTS: none moved between start and end': present", "git status before: empty; after: empty", "diff: git diff abc HEAD -- tools; mgr's sentence."):
            self.assertIn(want, out)

    def test_the_status_after_is_listed_when_it_holds_lines(self):
        _, out, _ = written(run_text(after=("?? tests/test_new.py", " M tests/suite_classes.py")))
        self.assertIn("after: 2 line(s): ?? tests/test_new.py | M tests/suite_classes.py", out)

    def test_the_tokens_are_read_against_the_last_price_name(self):
        for tokens, want in (("120,000", "UNDER"), ("300,000", "INSIDE"), ("500,000", "OVER by 50,000 (11 percent of the high name)")):
            _, out, _ = written(run_text(), "--tokens", tokens, "--first-price", "250,000 to 450,000", "--last-price", "250,000 to 450,000")
            self.assertIn("against the LAST name 250,000 to 450,000: " + want, out, tokens)

    def test_a_file_that_cannot_be_read_or_a_bad_price_is_exit_2(self):
        self.assertEqual(tool("/nonexistent/RUN.txt")[0], 2)
        self.assertEqual(written(run_text(), "--tokens", "9", "--last-price", "one number only 5")[0], 2)

    def test_the_out_file_holds_the_line(self):
        with tempfile.TemporaryDirectory() as d:
            p, o = os.path.join(d, "RUN.txt"), os.path.join(d, "LINE.txt")
            with open(p, "w", encoding="utf-8") as fh:
                fh.write(run_text())
            code, out, _ = tool(p, "--out", o)
            with open(o, encoding="utf-8") as fh:
                self.assertEqual(fh.read(), out)

    def test_the_tool_runs_no_git_and_reads_no_clock(self):
        src = read(TOOL)
        code = "\n".join(ln for ln in src.split("\n") if not ln.lstrip().startswith("#"))
        for word in ("subprocess", "import time", "datetime", "os.system"):
            self.assertNotIn(word, code)


class TestTheRed(unittest.TestCase):
    def check(self, text):
        code, out, _ = written(text)
        self.assertEqual(red_line_problems(code, out), [], out)
        return out

    def test_a_module_changed_to_FAIL_is_RED_and_names_it(self):
        out = self.check(run_text(modules=(("test_awigos_one", "PASS 12 tests 1.50s [test_awigos_one]", 0), ("test_awigos_two", "FAIL 1 of 7 [test_awigos_two]", 1))))
        self.assertIn("1 of 2 PASS", out)
        self.assertIn("test_awigos_two FAIL 1 of 7", out)
        self.assertIn("RED BECAUSE: FAIL 1 of 7 [test_awigos_two]", out)

    def test_one_input_hash_changed_is_RED_and_the_unequal_list_names_the_path(self):
        out = self.check(run_text(end_hash=H3))
        self.assertIn("input hash lists unequal: tools/one.py: sha256 aaaaaaaa at start, cccccccc at end", out)
        self.assertIn("NOT EQUAL", out)

    def test_a_start_list_with_no_end_list_is_RED(self):
        self.assertIn("a hash list at the start has none at the end", self.check(run_text(end_list=False, sentence=False)))

    def test_a_file_with_no_module_line_is_RED(self):
        self.assertIn("the file holds no module line", self.check(run_text(modules=())))

    def test_a_PASS_line_beside_a_non_zero_exit_line_is_RED(self):
        self.assertIn("has a PASS line and an exit line of 1", self.check(run_text(modules=(("test_awigos_one", "PASS 12 tests 1.50s [test_awigos_one]", 1),))))

    def test_a_second_take_in_one_file_pairs_its_end_list_with_the_start_list_and_is_still_checked(self):
        take = run_text()
        second = "\n".join(["MemAvailable MB before test_awigos_three: 2300", "PASS 3 tests 0.10s [test_awigos_three]", "# exit 0 for test_awigos_three at 2026-11-12T00:00:00Z",
                            "INPUT FILES sha256 AT END:", "%s  tools/one.py" % H1, "%s  tests/two.py" % H3, "INPUTS: none moved between start and end", ""])
        code, out, _ = written(take + second)
        self.assertEqual(code, 0, out)
        self.assertIn("2 list(s)", out)
        self.assertIn("3 of 3 PASS", out)
        changed = second.replace("%s  tools/one.py" % H1, "%s  tools/one.py" % H3)
        code, out, _ = written(take + changed)
        self.assertEqual(red_line_problems(code, out), [], out)
        self.assertIn("input hash lists unequal: tools/one.py", out)

    def test_the_equals_heading_form_of_a_run_file_is_read_and_a_changed_hash_there_is_red(self):
        text = "\n".join(["AWIG-X RUN (all) started", "commit: 0123456789abcdef", "== git status --short src tests tools planning/contracts (BEFORE)", "INPUTS: a b",
                          "== sha256 of every input at START", "%s  tools/one.py" % H1, "== sha256 of every input at END", "%s  tools/one.py" % H3,
                          "PASS 5 tests 0.10s [test_awigos_one]", "== git status --short src tests tools planning/contracts (AFTER)", " M tests/x.py", "AWIG-X RUN (all) ended", ""])
        code, out, _ = written(text)
        self.assertEqual(red_line_problems(code, out), [], out)
        self.assertIn("input hash lists unequal: tools/one.py: sha256 aaaaaaaa at start, cccccccc at end", out)
        self.assertIn("after: 1 line(s): M tests/x.py", out)

    def test_a_missing_sentence_with_equal_lists_is_not_a_red_and_is_said_absent(self):
        code, out, _ = written(run_text(sentence=False))
        self.assertEqual(code, 0)
        self.assertIn(": absent", out)


def real(pattern):
    found = glob.glob(os.path.join(EVID, pattern))
    assert len(found) == 1, (pattern, found)
    return found[0]


class TestTheRealFiles(unittest.TestCase):
    def test_ac1_take_2_the_filed_close_line_figures(self):                                    # board :9831
        code, out, _ = tool(real("AWIG-AC1-THE-ACTS-FOR-THE-OLD-OPERATIONS-*/RUN-take2.txt"))
        self.assertEqual(code, 0, out)
        self.assertIn("commit 77b335924add05c4a731e41fdc910c31f56ec345 at the start", out)
        self.assertIn("6 of 6 PASS: test_awigos_gl1_gate_loop 99, test_awigos_cc8_the_stamper 106, test_awigos_foundation_region_query 90 skipped=1, test_awigos_foundation_region_store 35, "
                      "test_c9_p8b_linux_entry 13 skipped=9, test_awigos_rename_bulk_the_move_the_words_and_the_repoint 12", out)
        self.assertIn("the INPUTS line is a list of 24 file(s), no hashes", out)               # the difference mgr named: the file has no 'none moved' sentence
        self.assertIn("1 list(s), 24 hash line(s) at start; EQUAL by path and by sha256", out)   # the file's own headings are `== sha256 of every input at START` and `... at END`
        self.assertIn("git status before: empty; after: empty", out)                            # `== git status ... (BEFORE)` and `(AFTER)`, no `(end of status)` line

    def test_ve4_resume_4_the_filed_close_line_figures(self):                                  # board :9830
        code, out, _ = tool(real("AWIG-VE4-THE-READER-*/resume4/RUN.txt"))
        self.assertEqual(code, 0, out)
        self.assertIn("commit c55cfc4f5 at the start, 744245eca at the end", out)
        self.assertIn("4 of 4 PASS: test_awigos_ve4_the_reader 117, test_awigos_cc8_the_stamper 106, test_awigos_vw1_views_declared_in_the_record 67, "
                      "test_awigos_rename_bulk_the_move_the_words_and_the_repoint 12", out)
        self.assertIn("EQUAL by path and by sha256", out)
        self.assertIn("present", out)
        self.assertIn("git status before: empty; after: empty", out)

    def test_rt1_segment_3_take_2_the_filed_close_line_names_one_red_and_the_tool_writes_it(self):    # board :9824
        code, out, _ = tool(real("AWIG-RT1-S3-THE-ONE-IN-FORCE-READING-*/RUN-take2.txt"))
        self.assertEqual(red_line_problems(code, out), [], out)
        self.assertIn("17 of 18 PASS", out)
        self.assertIn("test_awigos_rename_bulk_the_move_the_words_and_the_repoint FAIL 1 of 12", out)
        self.assertIn("test_awigos_foundation_words 199", out)
        self.assertIn("commit 0af53152a at the start", out)


class TestThePlant(unittest.TestCase):
    def test_plant_2_a_tool_that_writes_CLOSED_over_a_red_fails_the_red_check_and_the_real_tool_passes_it(self):
        text = run_text(modules=(("test_awigos_one", "FAIL 2 of 12 [test_awigos_one]", 1),))
        code, out, _ = written(text)
        self.assertEqual(red_line_problems(code, out), [])                                      # the real tool: the check is green
        src = read(TOOL)
        old = '    fields.append(RED if red else CLOSED)'
        self.assertEqual(src.count(old), 1)
        with tempfile.TemporaryDirectory() as d:
            planted = os.path.join(d, "closeline_planted.py")
            with open(planted, "w", encoding="utf-8") as fh:
                fh.write(src.replace(old, '    fields.append(CLOSED)'))
            code, out, _ = written(text, tool_path=planted)
            self.assertIn("CLOSED", out)
            self.assertIn("the word CLOSED is written", red_line_problems(code, out))          # the check can fail

    def test_plant_5_a_tool_that_ignores_the_hash_lists_is_not_red_on_a_changed_hash_and_the_check_catches_it(self):
        src = read(TOOL)
        old = '    for a, b in pairs(parsed["lists"]):\n        if a is None:'
        self.assertEqual(src.count(old), 1)
        with tempfile.TemporaryDirectory() as d:
            planted = os.path.join(d, "closeline_planted.py")
            with open(planted, "w", encoding="utf-8") as fh:
                fh.write(src.replace(old, '    for a, b in []:\n        if a is None:'))
            code, out, _ = written(run_text(end_hash=H3), tool_path=planted)
            self.assertNotEqual(red_line_problems(code, out), [])


class TestSuiteEntry(unittest.TestCase):
    def test_suite_classes_names_this_module_once_tree_bound_with_the_tools_path(self):
        spec = importlib.util.spec_from_file_location("awigos_suite_classes_lt1", os.path.join(HERE, "suite_classes.py"))
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        self.assertEqual(mod.SUITE_CLASSES["test_awigos_closeline"], (mod.TREE_BOUND, "tools/test/closeline.py"))


if __name__ == "__main__":
    unittest.main()
