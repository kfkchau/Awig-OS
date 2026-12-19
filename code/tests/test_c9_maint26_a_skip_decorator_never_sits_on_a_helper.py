# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: engine-tests · OS-architecture
# vocabulary (a census that no test module carries a skip decorator above a module-level helper function, and two plants that put the decorator back on the helper of two
# guest-gated test modules and show the module failing to load without the guest). NON-GOAL: no offensive capability. Full declaration: SCOPE-STATEMENT.md.
"""C9-MAINT-26 — A SKIP DECORATOR NEVER SITS ON A HELPER
(planning/exec/C9-MAINT-26-THE-TWO-GUEST-GATED-MODULES-SKIP-WITHOUT-THE-GUEST-INSTEAD-OF-FAILING-AT-IMPORT.md, plan sha256
6d55355cbe7a1482ad7823d9d0410c8fa00d733753cd59efaa790b496a1f1402; two standing reds of the first real sweep).

HOST ONLY. No boot, no src, no tool, no guest. Every run of a scratch module below goes through the module's OWN ssh and scp shim first on PATH (two scripts that print
nothing and exit 255, in a temporary folder this module removes); the module checks, before each run, that `ssh` and `scp` resolve to the shim. Every plant was run once on
the real loader before it was written down (planning/evidence/C9-MAINT-26-.../A3-plants-first-run.txt).

THE DEFECT: `@unittest.skipUnless(GUEST, ...)` sat directly above the module-level helper `_git_history_available` in test_c7_p3b_4c_interpreter_on_body and
test_c7_p3b_4g_gate_on_body (instead of above the first test class that follows it). Without the guest the first CALL of the helper (a module-level assignment) raises SkipTest
at import, outside any test, and the module fails to load (rc 1) instead of reporting its classes skipped.

  T1  the census over every tests/test_*.py finds no module-level non-test function carrying a skip decorator; the census is not vacuous (it scans every module and it sees
      the class-level skip decorators the estate does carry).
  T2  the two plants: each module's live source with the guest skip put back on the helper (the pre-edit file, rebuilt by text with each anchor asserted once) is hit by the
      census and fails to load behind the shim (rc 1, a SkipTest traceback, no 'Ran' line); beside it the live module, the green control, loads and exits 0 with skips.
  T3  the census can pass and can fail: a scratch module with a skip on a class and on test methods passes it; a scratch module with the skip on a helper called at import is
      hit by it and fails to load behind the shim.
  T4  the shim is the builder's own and is a refuser: it exits 255 for ssh and for scp, and this module takes no other route to the guest.
"""
import ast
import glob
import os
import shutil
import stat
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
MODULES = (("test_c7_p3b_4c_interpreter_on_body", "TestA1TheRealInterpreterRunsOnTheBody"),
           ("test_c7_p3b_4g_gate_on_body", "TestA1GateSignsAndOffBodyVerifies"))
SKIP_NAMES = ("skip", "skipIf", "skipUnless")
HELPER = "_git_history_available"


def _is_skip(dec):
    node = dec.func if isinstance(dec, ast.Call) else dec
    name = node.attr if isinstance(node, ast.Attribute) else (node.id if isinstance(node, ast.Name) else "")
    return name in SKIP_NAMES


def census_source(src):
    """names of the module-level functions (not test_ functions) of `src` that carry a skip decorator."""
    return [n.name for n in ast.parse(src).body
            if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)) and not n.name.startswith("test")
            and any(_is_skip(d) for d in n.decorator_list)]


def census_tree(tests_dir):
    """(modules scanned, class-level skip decorators seen, [(module, helper name)] hits) over tests/test_*.py."""
    scanned, class_skips, hits = 0, 0, []
    for p in sorted(glob.glob(os.path.join(tests_dir, "test_*.py"))):
        with open(p, encoding="utf-8") as f:
            src = f.read()
        scanned += 1
        tree = ast.parse(src, p)
        class_skips += sum(1 for n in tree.body if isinstance(n, ast.ClassDef) and any(_is_skip(d) for d in n.decorator_list))
        hits += [(os.path.basename(p)[:-3], name) for name in census_source(src)]
    return scanned, class_skips, hits


class Shim:
    """a temporary folder holding `ssh` and `scp` scripts that print nothing and exit 255; PATH with it first."""
    def __init__(self):
        self.dir = tempfile.mkdtemp(prefix="m26shim-")
        for t in ("ssh", "scp"):
            p = os.path.join(self.dir, t)
            with open(p, "w") as f:
                f.write("#!/bin/sh\nexit 255\n")
            os.chmod(p, os.stat(p).st_mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)
        self.path = self.dir + os.pathsep + os.environ.get("PATH", "")

    def assert_first(self):
        for t in ("ssh", "scp"):
            got = shutil.which(t, path=self.path)
            if got != os.path.join(self.dir, t):
                raise AssertionError("%s resolves to %r, not the shim: no scratch module may be run" % (t, got))

    def close(self):
        shutil.rmtree(self.dir, ignore_errors=True)


class Scratch:
    """a scratch repo shape: <dir>/tests/<name>.py and <dir>/src -> the real src, run behind the shim from <dir>/tests."""
    def __init__(self, shim):
        self.shim = shim
        self.dir = tempfile.mkdtemp(prefix="m26scr-")
        os.makedirs(os.path.join(self.dir, "tests"))
        os.symlink(os.path.join(REPO, "src"), os.path.join(self.dir, "src"))

    def run(self, name, src):
        self.shim.assert_first()
        with open(os.path.join(self.dir, "tests", name + ".py"), "w", encoding="utf-8") as f:
            f.write(src)
        env = dict(os.environ, PATH=self.shim.path, PYTHONPATH=HERE + os.pathsep + os.path.join(REPO, "src"), AWIGOS_GUEST_BLOCKED="1")
        r = subprocess.run(["python3", "-m", "unittest", name], cwd=os.path.join(self.dir, "tests"), env=env,
                           stdin=subprocess.DEVNULL, capture_output=True, text=True, timeout=120)
        return r.returncode, r.stdout + r.stderr

    def close(self):
        shutil.rmtree(self.dir, ignore_errors=True)


def plant_decorator_on_helper(live, cls):
    """the live module with the class's guest skip moved back above the helper: the pre-edit file. Each anchor must occur once."""
    lines = live.split("\n")
    ci = [i for i, l in enumerate(lines) if l.startswith("class " + cls + "(")]
    hi = [i for i, l in enumerate(lines) if l.startswith("def " + HELPER + "():")]
    if len(ci) != 1 or len(hi) != 1:
        raise AssertionError("anchors: class %r at %r, helper at %r (each must occur once)" % (cls, ci, hi))
    dec = lines[ci[0] - 1]
    if not dec.startswith("@unittest.skipUnless(GUEST,"):
        raise AssertionError("the line above %s is not the guest skip: %r" % (cls, dec))
    out = lines[:ci[0] - 1] + lines[ci[0]:]
    out.insert(hi[0], dec)
    return "\n".join(out)


S_CLASS_AND_METHODS = (
    "import unittest\nGUEST = False\n\n"
    "@unittest.skipUnless(GUEST, 'class skip')\nclass A(unittest.TestCase):\n    def test_a(self):\n        pass\n\n"
    "class B(unittest.TestCase):\n    @unittest.skip('method skip')\n    def test_b(self):\n        pass\n"
    "    @unittest.skipIf(not GUEST, 'method skipIf')\n    def test_c(self):\n        pass\n")
S_ON_A_HELPER = (
    "import unittest\nGUEST = False\n\n"
    "@unittest.skipUnless(GUEST, 'on a helper')\ndef _helper():\n    return 1\n\n_V = _helper()\n\n"
    "class A(unittest.TestCase):\n    def test_a(self):\n        pass\n")


class TestT1TheCensusOverTests(unittest.TestCase):
    def test_no_module_level_helper_carries_a_skip_decorator(self):
        scanned, class_skips, hits = census_tree(HERE)
        self.assertEqual(hits, [], "a skip decorator sits above a module-level helper (it raises at the helper's first call, at import): %r" % hits)
        self.assertEqual(scanned, len(glob.glob(os.path.join(HERE, "test_*.py"))), "the census scanned every test module")
        self.assertGreater(scanned, 300, "the census is not vacuous: it scanned the estate's modules")
        self.assertGreater(class_skips, 20, "the census sees class-level skip decorators (the form the cure uses), so it can read a skip decorator at all")

    def test_the_two_cured_modules_keep_the_guest_skip_on_their_first_class(self):
        for mod, cls in MODULES:
            with open(os.path.join(HERE, mod + ".py"), encoding="utf-8") as f:
                tree = ast.parse(f.read())
            node = [n for n in tree.body if isinstance(n, ast.ClassDef) and n.name == cls]
            self.assertEqual(len(node), 1, mod)
            self.assertTrue(any(_is_skip(d) for d in node[0].decorator_list), "%s: %s carries the guest skip" % (mod, cls))
            helper = [n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == HELPER]
            self.assertEqual(len(helper), 1, mod)
            self.assertEqual(helper[0].decorator_list, [], "%s: the helper carries no decorator" % mod)


class TestT2ThePlantsOnTheTwoModules(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.shim = Shim()
        cls.scr = Scratch(cls.shim)

    @classmethod
    def tearDownClass(cls):
        cls.scr.close()
        cls.shim.close()

    def _live(self, mod):
        with open(os.path.join(HERE, mod + ".py"), encoding="utf-8") as f:
            return f.read()

    def test_the_live_modules_load_behind_the_shim_and_exit_zero_with_skips(self):
        for mod, cls in MODULES:
            live = self._live(mod)
            self.assertEqual(census_source(live), [], mod)
            rc, out = self.scr.run("m26_control_" + mod[-8:], live)
            self.assertEqual(rc, 0, "%s control: rc %d\n%s" % (mod, rc, out[-600:]))
            self.assertRegex(out, r"(?m)^OK \(skipped=\d+\)$", mod)
            self.assertNotIn("SkipTest", out, mod)

    def test_the_decorator_put_back_on_the_helper_is_hit_by_the_census_and_fails_to_load(self):
        for mod, cls in MODULES:
            live = self._live(mod)
            plant = plant_decorator_on_helper(live, cls)
            self.assertNotEqual(plant, live, mod)
            self.assertEqual(census_source(plant), [HELPER], "%s: the census names the helper" % mod)
            rc, out = self.scr.run("m26_plant_" + mod[-8:], plant)
            self.assertEqual(rc, 1, "%s plant: rc %d\n%s" % (mod, rc, out[-600:]))
            self.assertIn("unittest.case.SkipTest: SKIP BODY-BOOT", out, mod)
            self.assertNotIn("\nRan ", out, "%s plant: the module never loaded, so no test ran" % mod)

    def test_the_plant_is_the_live_file_with_the_one_guest_skip_line_moved_above_the_helper(self):
        for mod, cls in MODULES:
            live = self._live(mod)
            plant = plant_decorator_on_helper(live, cls)
            a, b = live.split("\n"), plant.split("\n")
            self.assertEqual(sorted(a), sorted(b), "%s: the same lines, one of them moved" % mod)
            hi = [i for i, l in enumerate(b) if l.startswith("def " + HELPER + "():")]
            self.assertEqual(len(hi), 1, mod)
            self.assertTrue(b[hi[0] - 1].startswith("@unittest.skipUnless(GUEST,"), "%s: the guest skip is directly above the helper" % mod)
            ci = [i for i, l in enumerate(a) if l.startswith("class " + cls + "(")]
            self.assertTrue(a[ci[0] - 1].startswith("@unittest.skipUnless(GUEST,"), "%s: live has it directly above the class" % mod)


class TestT3TheCensusCanPassAndCanFail(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.shim = Shim()
        cls.scr = Scratch(cls.shim)

    @classmethod
    def tearDownClass(cls):
        cls.scr.close()
        cls.shim.close()

    def test_a_skip_on_a_class_and_on_test_methods_passes_the_census_and_loads(self):
        self.assertEqual(census_source(S_CLASS_AND_METHODS), [])
        rc, out = self.scr.run("m26_s_ok", S_CLASS_AND_METHODS)
        self.assertEqual(rc, 0, out[-400:])
        self.assertRegex(out, r"(?m)^OK \(skipped=3\)$")

    def test_a_skip_on_a_helper_called_at_import_is_hit_by_the_census_and_fails_to_load(self):
        self.assertEqual(census_source(S_ON_A_HELPER), ["_helper"])
        rc, out = self.scr.run("m26_s_bad", S_ON_A_HELPER)
        self.assertEqual(rc, 1, out[-400:])
        self.assertIn("unittest.case.SkipTest: on a helper", out)

    def test_the_census_reads_the_three_decorator_forms_and_an_async_helper(self):
        for form in ("@unittest.skip('r')", "@unittest.skipIf(True, 'r')", "@unittest.skipUnless(False, 'r')", "@skipUnless(False, 'r')"):
            self.assertEqual(census_source("%s\ndef _h():\n    pass\n" % form), ["_h"], form)
        self.assertEqual(census_source("import unittest\n@unittest.skip('r')\nasync def _h():\n    pass\n"), ["_h"])
        self.assertEqual(census_source("import unittest\n@unittest.skip('r')\ndef test_x():\n    pass\n"), [], "a module-level test_ function is out of the census")
        self.assertEqual(census_source("import functools\n@functools.cache\ndef _h():\n    pass\n"), [], "another decorator is not a skip")


class TestT4TheShimIsTheBuildersOwnRefuser(unittest.TestCase):
    def test_the_shim_exits_255_for_ssh_and_scp_and_comes_first(self):
        shim = Shim()
        try:
            shim.assert_first()
            for t in ("ssh", "scp"):
                r = subprocess.run([os.path.join(shim.dir, t), "-p", "2222", "x"], capture_output=True, timeout=20)   # the shim by its own path, never by lookup
                self.assertEqual((r.returncode, r.stdout, r.stderr), (255, b"", b""), t)
        finally:
            shim.close()
        self.assertFalse(os.path.exists(shim.dir), "the shim folder is removed")

    def test_assert_first_refuses_when_the_shim_is_not_first(self):
        shim = Shim()
        try:
            shim.path = os.environ.get("PATH", "") + os.pathsep + shim.dir
            real_ssh = shutil.which("ssh", path=shim.path)
            if real_ssh is None or real_ssh.startswith(shim.dir):
                self.skipTest("no ssh on PATH here, so the shim is the only candidate and the check cannot be shown to refuse")
            with self.assertRaises(AssertionError):
                shim.assert_first()
        finally:
            shim.close()


if __name__ == "__main__":
    unittest.main()
