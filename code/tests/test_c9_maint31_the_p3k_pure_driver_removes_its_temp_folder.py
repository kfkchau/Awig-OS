# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: engine-tests · OS-architecture
# vocabulary (a test helper compiles a pure span of the body's source with the host's compiler in a temporary folder and runs it;
# this module holds that helper to removing its folder on every return and on an exception). NON-GOAL: no offensive capability.
# Full declaration: SCOPE-STATEMENT.md.
"""C9-MAINT-31 — THE P3K PURE DRIVER REMOVES ITS TEMP FOLDER ON EVERY RETURN
(planning/exec/C9-MAINT-31-THE-P3K-PURE-DRIVER-REMOVES-ITS-TEMP-FOLDER-ON-EVERY-RETURN.md, plan sha256
cac7042f10b095d97776ca65b75c47863a42e82949371d18784a3286a91f57e7; mgr :7239 disclosure 7, archi :7241).

HOST ONLY. No boot, no src, no tool, no ssh. The helper under test is `run_driver` of the P3k module; the OLD helper is kept here as a
reference copy (`old_run_driver`, the body of base commit 6c2d441f72ecd2741af48fbe492089c99be423f3 verbatim, compared to that commit's text by
the carried hash BASE_RUN_DRIVER_SHA256; the module spawns no git) so every check below reds on it: each case is counted by one function, `leaked(helper, case)`, that is run on the
real helper (expects 0) and on the old copy (expects the number of calls). Every scratch folder lives under one temporary folder that each
test removes (tempfile.tempdir is pointed at it for the call, as the P3m1 module's wrapper does), so no folder of the real temp area is made.

  T1  a green call: 0 folders left; (rc, text) equals the old helper's; the old copy leaves 1.
  T2  a compile failure (text prefixed to a function head): rc 2 and a text beginning `COMPILE:`, 0 left; the old copy returns the same and leaves 1.
  T3  an exception from the run (the compiled program replaced by one that sleeps past a patched-short timeout): the exception is raised, 0 left;
      the old copy raises and leaves 1.
  T4  the loop shape of the P3k module (N mutants in turn): N calls leave 0; the old copy leaves N; the verdicts are equal.
  T5  the reference copy is the old helper (equal to the base commit's text) and the live helper differs from it by the cure and nothing else.
"""
import inspect
import os
import re
import subprocess
import sys
import tempfile
import textwrap
import unittest
from unittest import mock

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import test_c9_p3k_the_box_presents_the_controller as p3k  # noqa: E402  the helper under test, and the pure span, struct and driver text it compiles

BASE = "6c2d441f72ecd2741af48fbe492089c99be423f3"
P3K_PATH = "tests/test_c9_p3k_the_box_presents_the_controller.py"
OLD_MUTANT = ("if (off > 255u) { return 0xFF; }", "if (off > 255u) { return 0x00; }")                    # a driver case catches it (rc 1)
BREAK = ("if (off > 255u) { return 0xFF; }", "@@@ if (off > 255u) { return 0xFF; }")                   # text before a statement: gcc exits non-zero
LOOP_MUTANTS = [
    ("the footprint forgets the doorbells", ("return f3 > f ? f3 : f;", "return f;")),
    ("the status register is writable", ("|| off == 0x3Cu; }", "|| off == 0x3Cu || off == 0x06u; }")),
    ("the capability pointer is not cleared", ("    x->cx[0x34] = 0;\n", "")),
    ("a read past 255 is zero", OLD_MUTANT),
]


def old_run_driver(text, mutate=None):
    """THE OLD HELPER, kept as the reference copy: the body of base 6c2d441f7, byte for byte (it never removes its folder)."""
    span = p3k.pure_span(text)
    if mutate is not None:
        a, b = mutate
        if span.count(a) != 1:
            raise AssertionError("mutant anchor %r appears %d times" % (a[:50], span.count(a)))
        span = span.replace(a, b)
    src = p3k._DRIVER_C % {"STRUCT": p3k.struct_pcx(text), "SPAN": span}
    d = tempfile.mkdtemp(prefix="p3k-pure-")
    c, exe = os.path.join(d, "d.c"), os.path.join(d, "d")
    with open(c, "w") as f:
        f.write(src)
    r = subprocess.run(["gcc", "-O1", "-Wall", "-o", exe, c], capture_output=True, text=True, timeout=120)
    if r.returncode != 0:
        return 2, "COMPILE: " + r.stderr[-800:]
    r = subprocess.run([exe], capture_output=True, text=True, timeout=30)
    return r.returncode, r.stdout


class Scratch:
    """One temporary folder as the temp area for the call (tempfile.tempdir), removed after; counts the p3k-pure-* folders in it."""
    def __enter__(self):
        self.tmp = tempfile.TemporaryDirectory(prefix="m31-")
        self.old = tempfile.tempdir
        tempfile.tempdir = self.tmp.name
        return self

    def count(self):
        return len([n for n in os.listdir(self.tmp.name) if n.startswith("p3k-pure-")])

    def __exit__(self, *a):
        tempfile.tempdir = self.old
        self.tmp.cleanup()
        return False


def _masked(text):
    """The compiler's stderr tail with the random folder name masked and its first (tail-cut) line dropped."""
    return re.sub(r"\S*p3k-pure-[A-Za-z0-9_]+/", "<D>/", text).split("\n", 1)[1]


def _slow_run():
    """subprocess.run as the helper sees it, with the compiled program replaced by one that sleeps past a patched-short timeout (gcc passes through)."""
    real = subprocess.run

    def fake(cmd, *a, **kw):
        if cmd and cmd[0] != "gcc":
            return real(["sleep", "5"], *a, **dict(kw, timeout=0.3))
        return real(cmd, *a, **kw)
    return fake


# each case: (helper) -> (result, folders left); the SAME function runs on the real helper and on the old copy
def leaked_green(helper):
    with Scratch() as s:
        r = helper(p3k._read(p3k.VMX_C))
        return r, s.count()


def leaked_compile_failure(helper):
    with Scratch() as s:
        r = helper(p3k._read(p3k.VMX_C), mutate=BREAK)
        return r, s.count()


def leaked_exception(helper):
    with Scratch() as s:
        try:
            with mock.patch.object(subprocess, "run", _slow_run()):
                helper(p3k._read(p3k.VMX_C))
        except subprocess.TimeoutExpired as e:
            return type(e).__name__, s.count()
        return "no exception", s.count()


def leaked_loop(helper, mutants=LOOP_MUTANTS):
    with Scratch() as s:
        text = p3k._read(p3k.VMX_C)
        res = [helper(text, mutate=m) for _, m in mutants]
        return res, s.count()


class TestTheHelperRemovesItsFolder(unittest.TestCase):
    def test_t1_a_green_call_leaves_nothing_and_returns_what_the_old_helper_returned(self):
        new, n_new = leaked_green(p3k.run_driver)
        old, n_old = leaked_green(old_run_driver)
        self.assertEqual(new, (0, "GREEN\n"))
        self.assertEqual(new, old)
        self.assertEqual(n_new, 0)
        self.assertEqual(n_old, 1, "the old copy must leave its folder, or this check cannot fail")

    def test_t2_a_compile_failure_leaves_nothing(self):
        new, n_new = leaked_compile_failure(p3k.run_driver)
        old, n_old = leaked_compile_failure(old_run_driver)
        self.assertEqual(new[0], 2)
        self.assertTrue(new[1].startswith("COMPILE:"), new[1][:80])
        self.assertEqual(old[0], 2)
        self.assertEqual(_masked(new[1]), _masked(old[1]))                  # the compiler text names the random folder; the rest is equal
        self.assertEqual(n_new, 0)
        self.assertEqual(n_old, 1, "the old copy must leave its folder on the compile-failure return")

    def test_t3_an_exception_from_the_run_leaves_nothing(self):
        new, n_new = leaked_exception(p3k.run_driver)
        old, n_old = leaked_exception(old_run_driver)
        self.assertEqual(new, "TimeoutExpired")
        self.assertEqual(old, "TimeoutExpired")
        self.assertEqual(n_new, 0)
        self.assertEqual(n_old, 1, "the old copy must leave its folder when the run raises")

    def test_t4_the_loop_shape_of_n_calls_leaves_nothing(self):
        new, n_new = leaked_loop(p3k.run_driver)
        old, n_old = leaked_loop(old_run_driver)
        self.assertEqual(new, old)
        self.assertEqual([r[0] for r in new], [1] * len(LOOP_MUTANTS))               # each mutant reds a driver case (rc 1), as the P3k module requires
        self.assertTrue(all("FAIL line" in r[1] for r in new))
        self.assertEqual(n_new, 0)
        self.assertEqual(n_old, len(LOOP_MUTANTS), "the old copy must leave one folder per call")

    def test_t4b_the_cleanup_does_not_swallow_a_mutant_anchor_error(self):
        """an anchor that does not occur once raises before the folder is made, with the same message, and leaves nothing."""
        with Scratch() as s:
            with self.assertRaises(AssertionError) as e:
                p3k.run_driver(p3k._read(p3k.VMX_C), mutate=("no such anchor text xyzzy", "x"))
            self.assertIn("appears 0 times", str(e.exception))
            self.assertEqual(s.count(), 0)


class TestTheReferenceCopyIsTheOldHelper(unittest.TestCase):
    # C9-MAINT-35: THE BASE TEXT IS A CARRIED FACT, NOT A LIVE READ OF HISTORY. test_ep28z allows a spawned `git show REV:path` in one home only
    # (tests/era_pin.py), and a test must hold a text its plants can red against, so the reference copy is compared by hash with ONE constant.
    # HOW IT WAS TAKEN (2026-10-16): `git show 6c2d441f7:tests/test_c9_p3k_the_box_presents_the_controller.py`; the function `run_driver` (from its
    # `def` line to the next unindented line, trailing blank lines dropped); every blank line dropped; the remaining 18 lines joined by "\n";
    # sha256 of that text. The module holds no spawned git call.
    BASE_RUN_DRIVER_SHA256 = "f89b343681e215db728932f47e77e287b5c0fc5e3331dcfe123cc559a3e9d0ef"

    def test_t5a_the_reference_copy_is_the_base_commits_helper(self):
        mine = inspect.getsource(old_run_driver).replace("def old_run_driver(", "def run_driver(")
        norm = lambda t: [ln for ln in t.split("\n") if ln.strip()]  # noqa: E731
        # the reference copy reads the module's helpers through the p3k name; the base text reads them bare
        mine = mine.replace("p3k.", "").replace('"""THE OLD HELPER, kept as the reference copy: the body of base 6c2d441f7, byte for byte (it never removes its folder)."""',
                            '"""Compile the pure span (optionally mutated) with the host compiler against the driver and run it. Returns (rc, output)."""')
        import hashlib  # here, so the module's import block is not edited (the fence is this one hunk)
        self.assertEqual(hashlib.sha256("\n".join(norm(mine)).encode()).hexdigest(), self.BASE_RUN_DRIVER_SHA256)

    def test_t5b_the_live_helper_is_the_old_one_inside_a_try_finally(self):
        live = textwrap.dedent(inspect.getsource(p3k.run_driver))
        self.assertIn("finally:", live)
        self.assertIn("shutil.rmtree(d, ignore_errors=True)", live)
        # strip the cure: what is left, dedented, is the old helper's statements in the same order
        body = live.split("    try:", 1)[1].split("    finally:", 1)[0]
        old = inspect.getsource(old_run_driver).split('    d = tempfile.mkdtemp(prefix="p3k-pure-")\n', 1)[1]
        strip = lambda t: [ln.strip() for ln in t.split("\n") if ln.strip() and not ln.strip().startswith("#")]  # noqa: E731
        self.assertEqual([ln.split("  #")[0].rstrip() for ln in strip(body)], strip(old))


if __name__ == "__main__":
    unittest.main()
