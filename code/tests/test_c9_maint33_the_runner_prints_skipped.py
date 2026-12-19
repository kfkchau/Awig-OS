# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: engine-tests · OS-architecture vocabulary (the one-line regression runner
# printing how many tests skipped, so a pass that hides skipped guest classes says so). HOST ONLY: scratch trees of tiny modules, no guest, no boot.
# NON-GOAL: no offensive capability. Full declaration: SCOPE-STATEMENT.md.
"""C9-MAINT-33: the one-line runner (tools/test/run.py) prints ` skipped=N` when N tests skipped.

tools/test/run.py is driven as a process on a scratch tree of a few tiny modules (two tests that skip and one that passes; none that skip; a red with
one skip; an error with two skips; a module that cannot start). The reference is THE OLD RUNNER, made here as the live runner with the three lines that
add the suffix removed (a mutant); it prints no count, and every plant turns a case red on it before the new runner is believed.

    A2 (i)   two skips and one pass          new line ends `skipped=2`; old prints none
    A2 (ii)  none skipped                    the line is BYTE-EQUAL old and new (the green control)
    A2 (iii) one failure and one skip        the first line of the red carries `skipped=1`; the per-test lines are byte-equal
    A2 (iv)  `FAILED (errors=1, skipped=2)` and `FAILED (skipped=2, failures=1)` both parse (the second by the function alone: unittest never writes that order)
    A2 (v)   --guest (scratch locks, floor 0.01)   the order is label, skipped, then GUEST
    A2 (vi)  a run that cannot start         the COULD NOT RUN line is unchanged

C9-MAINT-37 ADDS (the reader looks only at the text after unittest's last `Ran N tests in Ts` line; the reference is the live runner with that anchor removed):
    A2 (vii)  an earlier `FAILED (..., skipped=5)` line a test printed, then a bare OK     the runner line carries no count; the reference invents one
    A2 (viii) an inner `Ran 1 test in 0.0s` + `OK (skipped=7)` printed, then a bare OK     the same
    A2 (ix)   text printed AFTER the verdict (an exit handler) under `OK (skipped=2)`      the count is still 2 (a last-non-empty-line anchor would hide it)
    A2 (x)    seven crafted outputs by the function alone, hand answer beside each; the reference reads wrong on exactly three
"""
import importlib.util
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RUN = os.path.join(REPO, "tools", "test", "run.py")
SWEEP = os.path.join(REPO, "tools", "test", "sweep.py")

SKIP2 = ("import unittest\nclass T(unittest.TestCase):\n"
         "    def test_a(self):\n        self.assertTrue(True)\n"
         "    @unittest.skip('one')\n    def test_b(self):\n        pass\n"
         "    @unittest.skip('two')\n    def test_c(self):\n        pass\n")
NONE = "import unittest\nclass T(unittest.TestCase):\n    def test_a(self):\n        self.assertTrue(True)\n    def test_b(self):\n        self.assertTrue(True)\n"
RED1 = ("import unittest\nclass T(unittest.TestCase):\n"
        "    def test_red(self):\n        self.assertEqual(1, 2)\n"
        "    @unittest.skip('one')\n    def test_b(self):\n        pass\n")
ERR1 = ("import unittest\nclass T(unittest.TestCase):\n"
        "    def test_boom(self):\n        raise RuntimeError('boom')\n"
        "    @unittest.skip('one')\n    def test_b(self):\n        pass\n"
        "    @unittest.skip('two')\n    def test_c(self):\n        pass\n")
NOSTART = "import os, sys\nsys.stderr.write('cannot start here\\n')\nos._exit(2)\n"
# C9-MAINT-37: modules whose test prints a verdict-shaped line of its own to stderr (before unittest's own closing line), and one with text after the verdict
NOISY = ("import sys, unittest\nclass T(unittest.TestCase):\n"
         "    def test_a(self):\n        sys.stderr.write('FAILED (failures=1, skipped=5)\\n')\n"
         "    def test_b(self):\n        sys.stderr.write('OK (skipped=9)\\n')\n")
INNER = ("import sys, unittest\nclass T(unittest.TestCase):\n"
         "    def test_a(self):\n        sys.stderr.write('Ran 1 test in 0.0s\\n\\nOK (skipped=7)\\n')\n")
ATEXIT = ("import atexit, sys, unittest\natexit.register(lambda: sys.stderr.write('exit handler says bye\\n'))\nclass T(unittest.TestCase):\n"
          "    def test_a(self):\n        self.assertTrue(True)\n"
          "    @unittest.skip('one')\n    def test_b(self):\n        pass\n"
          "    @unittest.skip('two')\n    def test_c(self):\n        pass\n")
MODULES = (("test_skip2", SKIP2), ("test_none", NONE), ("test_red1", RED1), ("test_err1", ERR1), ("test_nostart", NOSTART),
           ("test_noisy", NOISY), ("test_inner", INNER), ("test_atexit", ATEXIT))

# the three lines the new runner adds; removing them is the OLD runner (it prints no count)
SUFFIX_BLOCK = ('    sk = skipped_of(r.stderr)\n'
                '    if sk:\n'
                '        tag = " skipped=%d%s" % (sk, tag)          # C9-MAINT-33: label, skipped, then GUEST; byte-equal to the old line when nothing skipped\n')


def mask(s):
    return re.sub(r"\d+\.\d\ds", "Ns", s)


def load_runner(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    saved = sys.dont_write_bytecode
    sys.dont_write_bytecode = True
    try:
        spec.loader.exec_module(mod)
    finally:
        sys.dont_write_bytecode = saved
    return mod


class Scene:
    """A scratch folder: a tree of the tiny modules, a TMPDIR, scratch locks; and runners, each beside its own copy of sweep.py."""

    def __init__(self, d):
        self.d = os.path.realpath(d)
        self.tree = os.path.join(self.d, "tree")
        self.tmp = os.path.join(self.d, "tmp")
        self.sl, self.bl = os.path.join(self.d, "sweep.lock"), os.path.join(self.d, "boot.lock")
        os.makedirs(os.path.join(self.tree, "tests"))
        os.makedirs(self.tmp)
        for n, src in MODULES:
            with open(os.path.join(self.tree, "tests", n + ".py"), "w") as fh:
                fh.write(src)
        with open(RUN, encoding="utf-8") as fh:
            self.live_text = fh.read()
        self.new = self.runner("new", self.live_text)
        self.old = self.runner("old", self.live_text.replace(SUFFIX_BLOCK, ""))     # THE REFERENCE: no count

    def runner(self, name, text):
        folder = os.path.join(self.d, "runner-" + name)
        os.makedirs(folder)
        shutil.copy(SWEEP, os.path.join(folder, "sweep.py"))
        path = os.path.join(folder, "run.py")
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(text)
        return path

    def run(self, runner, target, *args):
        env = dict(os.environ)
        env["TMPDIR"] = self.tmp
        env.pop("AWIGOS_GUEST_BLOCKED", None)
        return subprocess.run([sys.executable, runner, target, "--root", self.tree] + list(args), cwd="/", env=env, capture_output=True, text=True,
                              stdin=subprocess.DEVNULL, timeout=120)

    def guest(self):
        return ["--guest", "--sweep-lock", self.sl, "--boot-lock", self.bl, "--min-mem-gib", "0.01"]


def lines(r):
    return mask(r.stdout).split("\n")


# ------------------------------------------------------------------------------------------------------------------ the checks
# Each takes a Scene and the runner under test, and returns (ok, what was seen). The live runner must give ok; each mutant of it must not.
def chk_two_skips_are_counted(s, runner):
    r = s.run(runner, "test_skip2")
    return mask(r.stdout) == "PASS 3 tests Ns [test_skip2] skipped=2\n" and r.returncode == 0, repr(r.stdout)


def chk_none_skipped_is_byte_equal_old_and_new(s, runner):
    r = s.run(runner, "test_none")
    o = s.run(s.old, "test_none")
    return (mask(r.stdout) == mask(o.stdout) == "PASS 2 tests Ns [test_none]\n" and r.returncode == o.returncode == 0), "%r | old %r" % (r.stdout, o.stdout)


def chk_red_with_one_skip_carries_it_on_the_first_line_only(s, runner):
    r = s.run(runner, "test_red1")
    o = s.run(s.old, "test_red1")
    rl, ol = lines(r), lines(o)
    ok = (r.returncode == o.returncode == 1 and rl[0] == "FAIL 1 of 2 [test_red1] skipped=1" and ol[0] == "FAIL 1 of 2 [test_red1]"
          and rl[1:] == ol[1:] and len(rl) == 3 and rl[1].startswith("  tests.test_red1.T.test_red  tests/test_red1.py:4  AssertionError"))
    return ok, "%r | old %r" % (r.stdout, o.stdout)


def chk_errors_and_skips_parse(s, runner):
    r = s.run(runner, "test_err1")
    o = s.run(s.old, "test_err1")
    rl, ol = lines(r), lines(o)
    return (r.returncode == o.returncode == 1 and rl[0] == "FAIL 1 of 3 [test_err1] skipped=2" and ol[0] == "FAIL 1 of 3 [test_err1]"
            and rl[1:] == ol[1:]), "%r | old %r" % (r.stdout, o.stdout)


def chk_guest_order_is_label_skipped_guest(s, runner):
    r = s.run(runner, "test_skip2", *s.guest())
    g = s.run(runner, "test_none", *s.guest())
    gr = s.run(runner, "test_red1", *s.guest())
    return (mask(r.stdout) == "PASS 3 tests Ns [test_skip2] skipped=2 GUEST\n" and mask(g.stdout) == "PASS 2 tests Ns [test_none] GUEST\n"
            and lines(gr)[0] == "FAIL 1 of 2 [test_red1] skipped=1 GUEST"), "%r | %r | %r" % (r.stdout, g.stdout, gr.stdout)


def chk_could_not_run_is_unchanged(s, runner):
    r = s.run(runner, "test_nostart")
    o = s.run(s.old, "test_nostart")
    return (r.returncode == o.returncode == 2 and r.stdout == o.stdout == "COULD NOT RUN test_nostart: cannot start here\n"), "%r | old %r" % (r.stdout, o.stdout)


def chk_earlier_verdict_line_invents_no_count(s, runner):
    r = s.run(runner, "test_noisy")
    return mask(r.stdout) == "PASS 2 tests Ns [test_noisy]\n" and r.returncode == 0, repr(r.stdout)


def chk_inner_ran_and_verdict_invent_no_count(s, runner):
    r = s.run(runner, "test_inner")
    return mask(r.stdout) == "PASS 1 tests Ns [test_inner]\n" and r.returncode == 0, repr(r.stdout)


def chk_text_after_the_verdict_still_counts(s, runner):
    r = s.run(runner, "test_atexit")
    return mask(r.stdout) == "PASS 3 tests Ns [test_atexit] skipped=2\n" and r.returncode == 0, repr(r.stdout)


CHECKS = [chk_earlier_verdict_line_invents_no_count, chk_inner_ran_and_verdict_invent_no_count, chk_text_after_the_verdict_still_counts,
          chk_two_skips_are_counted, chk_none_skipped_is_byte_equal_old_and_new, chk_red_with_one_skip_carries_it_on_the_first_line_only,
          chk_errors_and_skips_parse, chk_guest_order_is_label_skipped_guest, chk_could_not_run_is_unchanged]


def mutant(live_text, edits):
    for old, new, count in edits:
        assert live_text.count(old) == count, ("the live run.py no longer holds %r exactly %d times (holds %d): the mutant would equal the original"
                                               % (old, count, live_text.count(old)))
        live_text = live_text.replace(old, new)
    return live_text


# every mutant: (name, [(string, replacement, occurrences in the live source)], the checks that must go red)
MUTANTS = [
    ("no-suffix", [(SUFFIX_BLOCK, "", 1)], [chk_two_skips_are_counted, chk_red_with_one_skip_carries_it_on_the_first_line_only,
                                            chk_errors_and_skips_parse, chk_guest_order_is_label_skipped_guest]),
    ("suffix-after-guest", [('tag = " skipped=%d%s" % (sk, tag)', 'tag = "%s skipped=%d" % (tag, sk)', 1)], [chk_guest_order_is_label_skipped_guest]),
    ("suffix-even-at-zero", [("    if sk:\n        tag =", "    if True:\n        tag =", 1)],
     [chk_none_skipped_is_byte_equal_old_and_new, chk_guest_order_is_label_skipped_guest]),
    # C9-MAINT-37: the anchor removed (the reader looks at the whole stderr again = the pre-edit reader); the first Ran line; the last non-empty line
    ("reads-the-whole-stderr", [('tail = stderr[ran[-1].end():] if ran else ""', 'tail = stderr', 1)],
     [chk_earlier_verdict_line_invents_no_count, chk_inner_ran_and_verdict_invent_no_count]),
    ("reads-after-the-first-ran-line", [("ran[-1].end()", "ran[0].end()", 1)], [chk_inner_ran_and_verdict_invent_no_count]),
    ("reads-the-last-non-empty-line-only", [('tail = stderr[ran[-1].end():] if ran else ""', 'tail = ([l for l in stderr.split("\\n") if l.strip()] or [""])[-1]', 1)],
     [chk_text_after_the_verdict_still_counts]),
    ("skips-read-from-stdout", [("skipped_of(r.stderr)", "skipped_of(r.stdout)", 1)], [chk_two_skips_are_counted, chk_errors_and_skips_parse]),
    ("count-read-as-failures", [('(?:^|, )skipped=(\\d+)', '(?:^|, )failures=(\\d+)', 1)], [chk_two_skips_are_counted, chk_errors_and_skips_parse]),
]


class Base(unittest.TestCase):
    def scene(self):
        d = tempfile.mkdtemp(prefix="maint33-")
        self.addCleanup(shutil.rmtree, d, ignore_errors=True)
        return Scene(d)


class TestA2TheLiveRunner(Base):
    def test_i_two_skips_are_counted_and_the_old_runner_prints_none(self):
        s = self.scene()
        ok, seen = chk_two_skips_are_counted(s, s.new)
        self.assertTrue(ok, seen)
        o = s.run(s.old, "test_skip2")                                                      # THE REFERENCE prints no count: the plant is a case it misses
        self.assertEqual(mask(o.stdout), "PASS 3 tests Ns [test_skip2]\n")

    def test_ii_none_skipped_is_byte_equal_old_and_new(self):
        s = self.scene()
        ok, seen = chk_none_skipped_is_byte_equal_old_and_new(s, s.new)
        self.assertTrue(ok, seen)

    def test_iii_a_red_with_one_skip_carries_it_on_the_first_line_and_the_per_test_lines_are_equal(self):
        s = self.scene()
        ok, seen = chk_red_with_one_skip_carries_it_on_the_first_line_only(s, s.new)
        self.assertTrue(ok, seen)

    def test_iv_an_error_with_two_skips_parses_through_the_real_runner(self):
        s = self.scene()
        ok, seen = chk_errors_and_skips_parse(s, s.new)
        self.assertTrue(ok, seen)

    def test_v_guest_order_is_label_then_skipped_then_guest(self):
        s = self.scene()
        ok, seen = chk_guest_order_is_label_skipped_guest(s, s.new)
        self.assertTrue(ok, seen)

    def test_vi_a_run_that_cannot_start_prints_its_could_not_run_line_unchanged(self):
        s = self.scene()
        ok, seen = chk_could_not_run_is_unchanged(s, s.new)
        self.assertTrue(ok, seen)

    def test_vii_an_earlier_verdict_line_a_test_printed_invents_no_count(self):
        s = self.scene()
        ok, seen = chk_earlier_verdict_line_invents_no_count(s, s.new)
        self.assertTrue(ok, seen)

    def test_viii_an_inner_ran_line_and_verdict_a_test_printed_invent_no_count(self):
        s = self.scene()
        ok, seen = chk_inner_ran_and_verdict_invent_no_count(s, s.new)
        self.assertTrue(ok, seen)

    def test_ix_text_after_the_verdict_does_not_hide_the_count(self):
        s = self.scene()
        ok, seen = chk_text_after_the_verdict_still_counts(s, s.new)
        self.assertTrue(ok, seen)

    def test_the_old_reference_is_the_live_runner_with_exactly_the_suffix_block_removed(self):
        s = self.scene()
        with open(s.old, encoding="utf-8") as fh:
            old_text = fh.read()
        self.assertEqual(old_text, s.live_text.replace(SUFFIX_BLOCK, ""))
        self.assertNotEqual(old_text, s.live_text)
        self.assertEqual(s.live_text.count(SUFFIX_BLOCK), 1)


class TestA2TheClosingLineReader(unittest.TestCase):
    """skipped_of, by the function alone, on every closing line unittest writes and on the shapes it must not read."""

    @classmethod
    def setUpClass(cls):
        cls.fn = staticmethod(load_runner(RUN, "awigos_run_under_maint33").skipped_of)

    def test_iv_every_closing_line_unittest_writes_and_the_reversed_order(self):
        for text, want in (("Ran 3 tests in 0.1s\n\nOK (skipped=2)\n", 2),
                           ("Ran 3 tests in 0.1s\n\nFAILED (errors=1, skipped=2)\n", 2),
                           ("Ran 3 tests in 0.1s\n\nFAILED (failures=1, skipped=2)\n", 2),
                           ("Ran 3 tests in 0.1s\n\nFAILED (skipped=2, failures=1)\n", 2),            # reversed: unittest never writes it, the reader accepts it
                           ("Ran 3 tests in 0.1s\n\nFAILED (skipped=2, errors=1)\n", 2),
                           ("Ran 3 tests in 0.1s\n\nFAILED (failures=1, errors=2, skipped=3)\n", 3),
                           ("Ran 3 tests in 0.1s\n\nFAILED (failures=1, skipped=14, expected failures=1)\n", 14),
                           ("Ran 3 tests in 0.1s\n\nOK (skipped=2, expected failures=1)\n", 2),
                           ("Ran 3 tests in 0.1s\n\nOK (skipped=2)", 2),                              # no trailing newline
                           ("Ran 3 tests in 0.1s\n\nOK (skipped=2) \n", 2)):
            self.assertEqual(self.fn(text), want, text)

    def test_the_shapes_that_name_no_skip_read_zero(self):
        for text in ("", "Ran 1 test in 0.0s\n\nOK\n", "Ran 1 test in 0.0s\n\nFAILED (failures=1)\n", "Ran 1 test in 0.0s\n\nOK (expected failures=1)\n",
                     "Ran 1 test in 0.0s\n\nFAILED (failures=1, xskipped=2)\n", "Ran 1 test in 0.0s\n\nOK (skipped=)\n", "OK (skipped=2) trailing words\n",
                     "  OK (skipped=2)\n"):
            self.assertEqual(self.fn(text), 0, text)

    def test_the_last_closing_line_wins_over_an_earlier_one_a_test_printed(self):
        text = "Ran 3 tests in 0.1s\n\nOK (skipped=9)\nFAILED (failures=1, skipped=2)\n"          # CONTROL for the mutant that reads the first (C9-MAINT-37: both lines now sit after the Ran line)
        self.assertEqual(self.fn(text), 2)
        self.assertEqual(self.fn(text.replace("skipped=2", "skipped=5")), 5)


SEVEN = (("1 FAILED(skipped=5), Ran, bare OK", "FAILED (failures=1, skipped=5)\nRan 2 tests in 0.1s\n\nOK\n", 0),
         ("2 OK(skipped=9), Ran, bare OK", "OK (skipped=9)\nRan 2 tests in 0.1s\n\nOK\n", 0),
         ("3 inner Ran and OK(skipped=7), final bare OK", "Ran 1 test in 0.0s\n\nOK (skipped=7)\nRan 3 tests in 0.2s\n\nOK\n", 0),
         ("4 plain OK(skipped=2)", "Ran 3 tests in 0.1s\n\nOK (skipped=2)\n", 2),
         ("5 trailing blank lines", "Ran 3 tests in 0.1s\n\nOK (skipped=2)\n\n\n", 2),
         ("6 FAILED(skipped=2, failures=1)", "Ran 3 tests in 0.1s\n\nFAILED (skipped=2, failures=1)\n", 2),
         ("7 text after the verdict", "Ran 3 tests in 0.1s\n\nOK (skipped=4)\nexit handler says bye\n", 4))
ADDED = (("8 two Ran lines, the second is read", "Ran 1 test in 0.0s\n\nOK (skipped=3)\nRan 2 tests in 0.0s\n\nOK (skipped=6)\n", 6),
         ("9 no Ran line", "OK (skipped=3)\n", 0),
         ("10 a bare OK", "Ran 1 test in 0.0s\n\nOK\n", 0),
         ("11 FAILED (errors=1)", "Ran 1 test in 0.0s\n\nFAILED (errors=1)\n", 0))


class TestA2XTheAnchoredReader(unittest.TestCase):
    """C9-MAINT-37: skipped_of by the function alone on the seven crafted outputs and four added ones, hand answer beside each; the reference is the live
    function with the anchor removed (the whole stderr read, the pre-edit reader), which must read wrong on exactly the first three."""

    @classmethod
    def setUpClass(cls):
        cls.fn = staticmethod(load_runner(RUN, "awigos_run_under_maint37").skipped_of)
        with open(RUN, encoding="utf-8") as fh:
            live = fh.read()
        cls.tmp = tempfile.mkdtemp(prefix="maint37-")
        ref = os.path.join(cls.tmp, "ref.py")
        with open(ref, "w", encoding="utf-8") as fh:
            fh.write(mutant(live, [('tail = stderr[ran[-1].end():] if ran else ""', "tail = stderr", 1)]))
        cls.ref = staticmethod(load_runner(ref, "awigos_run_reference_maint37").skipped_of)

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp, ignore_errors=True)

    def test_x_the_live_reader_equals_the_hand_answer_on_all_eleven(self):
        for name, text, want in SEVEN + ADDED:
            self.assertEqual(self.fn(text), want, name)

    def test_x_the_reference_reader_is_wrong_on_exactly_the_first_three(self):
        wrong = [name for name, text, want in SEVEN if self.ref(text) != want]
        self.assertEqual(wrong, [SEVEN[0][0], SEVEN[1][0], SEVEN[2][0]])
        self.assertEqual([name for name, text, want in ADDED if self.ref(text) != want], [ADDED[1][0]])      # of the added four only "no Ran line": the old reader reads the bare OK(...) line
        self.assertEqual([self.ref(t) for _, t, _ in SEVEN[:3]], [5, 9, 7])

    def test_x_the_last_non_empty_line_anchor_would_read_wrong_on_case_seven(self):
        def last_line(text):
            ls = [l for l in text.split("\n") if l.strip()]
            m = re.match(r"^(?:OK|FAILED) \((.*)\)[ \t]*$", ls[-1]) if ls else None
            k = re.search(r"(?:^|, )skipped=(\d+)(?:,|$)", m.group(1)) if m else None
            return int(k.group(1)) if k else 0
        self.assertEqual([n for n, t, w in SEVEN if last_line(t) != w], [SEVEN[6][0]])      # the anchor the plan rejected hides the skips under text after the verdict


class TestA2ThePlantsCanFail(Base):
    """Every check above, run against a mutant of the live runner, must go red; each mutant is one named string of run.py replaced."""

    def run_mutant(self, name, edits, checks):
        s = self.scene()
        path = s.runner("mut-" + name, mutant(s.live_text, edits))
        for fn in checks:
            ok, seen = fn(s, path)
            self.assertFalse(ok, "THE CHECK CANNOT FAIL: mutant %s passed %s (%s)" % (name, fn.__name__, seen))

    def test_the_unmutated_copy_passes_every_check_the_mutants_must_fail(self):
        s = self.scene()
        for fn in CHECKS:
            ok, seen = fn(s, s.new)
            self.assertTrue(ok, "the unmutated copy fails %s (%s): the mutants prove nothing" % (fn.__name__, seen))

    def test_mutant_reading_the_first_closing_line_is_caught_by_the_pure_reader_check(self):
        s = self.scene()
        path = s.runner("mut-first", mutant(s.live_text, [("last[-1]", "last[0]", 1)]))
        fn = load_runner(path, "awigos_run_mutant_first").skipped_of
        self.assertNotEqual(fn("Ran 3 tests in 0.1s\n\nOK (skipped=9)\nFAILED (failures=1, skipped=2)\n"), 2)


def _add(name, spec):
    def t(self):
        self.run_mutant(*spec)
    t.__name__ = "test_mutant_" + name.replace("-", "_")
    setattr(TestA2ThePlantsCanFail, t.__name__, t)


for _m in MUTANTS:
    _add(_m[0], _m)


class TestA1TheEditIsWhatTheNotesSay(unittest.TestCase):
    def test_parse_unittest_and_the_suffix_live_where_the_plan_says(self):
        with open(RUN, encoding="utf-8") as fh:
            text = fh.read()
        self.assertEqual(text.count(SUFFIX_BLOCK), 1)
        self.assertIn("def skipped_of(stderr):", text)
        self.assertIn("C9-MAINT-33", text.split('"""', 2)[1])                                   # the docstring names the change
        self.assertIn("skipped=N", text.split('"""', 2)[1])
        self.assertIn("run.py", os.listdir(os.path.join(REPO, "tools", "test")))                  # its own file is present; others may stand beside it


if __name__ == "__main__":
    unittest.main()
