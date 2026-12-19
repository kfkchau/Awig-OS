# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: engine-tests · OS-architecture vocabulary (the estate's one-line test runner ends with a non-zero
# code when its verdict line cannot be printed, and the shared wait for free host memory before a boot prints the real seconds it waited, which the memory hygiene
# script's --waited field consumes). HOST ONLY: scratch roots in a temp folder stand in for the tree, a patched clock and a patched meminfo reader stand in for the
# host; no guest, no boot, no ssh, no lock, no sweep.
# NON-GOAL: no offensive capability. Full declaration: SCOPE-STATEMENT.md.
"""C9-MAINT-42 CURE B: tools/test/run.py (stdout closed) and the shared host memory wait in tests/test_c9_p3l_the_stock_kernel_binds_the_driver.py (plan
planning/exec/C9-MAINT-42-CURE-B-THE-RUNNER-EXITS-NON-ZERO-ON-A-CLOSED-STDOUT-AND-THE-SHARED-MEMORY-WAIT-PRINTS-ITS-CLOCK.md, plan sha256
47073d2cb906b16123b95036a5629a0d389d2e1801a38cacf2ea7e6677ac6349).

Every expected figure is written by hand from the plan's section 3; every plant was run once on the real function before it was written down
(planning/evidence/C9-MAINT-42-CURE-B-*/A2-plants.txt). The two files under test can be pointed at a COPY by an environment variable (AWIGOS_MAINT42_RUN, AWIGOS_MAINT42_P3L),
which is how a plant is shown to red without touching the tree; unset, the real files are read.

  T1  A2 (i): run.py with stdout closed ends with code 4 and the verdict on stderr (a pass, a fail, a skip); with stdout open the pass line, the fail block and the
      skipped suffix are the lines they were, codes 0 and 1; a full device still ends 120; the usage and the no-such-module paths keep code 3; the docstring says 4.
  T2  A2 (ii): the wait prints `MEMWAIT <seconds> s floor=<kB> kB reading=<kB>` to stderr and returns the reading: above the floor at once (0.0), under for two polls
      (the clock seconds, which differ from the sleep count), over the limit (the same AssertionError, no line).
  T3  the callers: the six modules that call the wait read its return as MemAvailable in kB, and each still names it.
  T4  the census entry.
"""
import contextlib
import importlib.util
import io
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
import unittest
from unittest import mock

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
RUN_PY = os.environ.get("AWIGOS_MAINT42_RUN") or os.path.join(REPO, "tools", "test", "run.py")
P3L_PY = os.environ.get("AWIGOS_MAINT42_P3L") or os.path.join(HERE, "test_c9_p3l_the_stock_kernel_binds_the_driver.py")
SUITE = os.path.join(HERE, "suite_classes.py")
THIS = os.path.abspath(__file__)
FLOOR = 1572864
CALLERS = {                      # module -> the text of its call, the six that read the shared wait
    "test_c9_p3l_the_stock_kernel_binds_the_driver.py": "_host_mem_wait()",
    "test_c9_p3m1_the_box_presents_the_controller_and_the_disk.py": "p3l._host_mem_wait()",
    "test_c9_p3m3_the_box_gives_the_disk_its_own_window.py": "p3l._host_mem_wait()",
    "test_c9_p3m4b_the_box_takes_a_message_with_no_wired_line.py": "p3l._host_mem_wait()",
    "test_c9_p3m4c_the_guest_is_served_its_apic_base_view.py": "p3l._host_mem_wait()",
    "test_c9_p3m4d_a_device_is_switched_over_and_put_back.py": "p3l._host_mem_wait()",
}

PASS_T = "import unittest\nclass T(unittest.TestCase):\n    def test_a(self): self.assertTrue(True)\n    def test_b(self): self.assertTrue(True)\n"
FAIL_T = "import unittest\nclass T(unittest.TestCase):\n    def test_a(self): self.assertTrue(True)\n    def test_b(self): self.assertEqual(1, 2)\n"
SKIP_T = "import unittest\nclass T(unittest.TestCase):\n    def test_a(self): self.assertTrue(True)\n    @unittest.skip('x')\n    def test_b(self): pass\n"


def _load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    saved = sys.dont_write_bytecode
    sys.dont_write_bytecode = True
    try:
        spec.loader.exec_module(mod)
    finally:
        sys.dont_write_bytecode = saved
    return mod


def _scratch_root():
    """A scratch repo root with three tiny modules: a pass, a fail, a skip. Its own state files go to a TMPDIR of its own."""
    d = tempfile.mkdtemp(prefix="awigos-maint42-")
    os.makedirs(os.path.join(d, "tests"))
    for name, text in (("test_pass", PASS_T), ("test_fail", FAIL_T), ("test_skip", SKIP_T)):
        with open(os.path.join(d, "tests", name + ".py"), "w") as fh:
            fh.write(text)
    return d


def _run_shell(root, tmp, target, close_stdout=True, extra=""):
    """Run run.py by a bash form: stdout closed by `>&-` (or kept, captured), stderr captured. Returns (code, stdout, stderr)."""
    redir = ">&-" if close_stdout else ""
    cmd = 'python3 "%s" %s --root "%s" %s %s' % (RUN_PY, target, root, extra, redir)
    r = subprocess.run(["bash", "-c", cmd], capture_output=True, text=True, env=dict(os.environ, TMPDIR=tmp), cwd=tmp, stdin=subprocess.DEVNULL)
    return r.returncode, r.stdout, r.stderr


class RunnerClosedStdout(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.root = _scratch_root()
        cls.tmp = tempfile.mkdtemp(prefix="awigos-maint42-tmp-")

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.root, ignore_errors=True)
        shutil.rmtree(cls.tmp, ignore_errors=True)

    def test_closed_stdout_pass_ends_4_with_the_line_on_stderr(self):
        code, out, err = _run_shell(self.root, self.tmp, "test_pass")
        self.assertEqual(code, 4, "closed stdout must end with code 4, not %d (stderr %r)" % (code, err))
        self.assertEqual(out, "")
        self.assertRegex(err, r"\APASS 2 tests [0-9.]+s \[test_pass\]\n\Z")

    def test_closed_stdout_fail_ends_4_with_the_block_on_stderr(self):
        code, out, err = _run_shell(self.root, self.tmp, "test_fail")
        self.assertEqual(code, 4)
        self.assertEqual(out, "")
        self.assertIn("FAIL 1 of 2 [test_fail]\n", err)
        self.assertIn("tests/test_fail.py:4  AssertionError: 1 != 2", err)

    def test_closed_stdout_skip_ends_4_with_the_suffix_on_stderr(self):
        code, out, err = _run_shell(self.root, self.tmp, "test_skip")
        self.assertEqual(code, 4)
        self.assertRegex(err, r"\[test_skip\] skipped=1\n\Z")

    def test_open_stdout_lines_and_codes_are_what_they_were(self):
        code, out, err = _run_shell(self.root, self.tmp, "test_pass", close_stdout=False)
        self.assertEqual((code, err), (0, ""))
        self.assertRegex(out, r"\APASS 2 tests [0-9.]+s \[test_pass\]\n\Z")
        code, out, err = _run_shell(self.root, self.tmp, "test_fail", close_stdout=False)
        self.assertEqual((code, err), (1, ""))
        self.assertEqual(out.split("\n")[0], "FAIL 1 of 2 [test_fail]")
        self.assertEqual(out.split("\n")[1], "  tests.test_fail.T.test_b  tests/test_fail.py:4  AssertionError: 1 != 2")
        code, out, err = _run_shell(self.root, self.tmp, "test_skip", close_stdout=False)
        self.assertEqual((code, err), (0, ""))
        self.assertRegex(out, r"\APASS 2 tests [0-9.]+s \[test_skip\] skipped=1\n\Z")

    def test_other_codes_are_unchanged_with_stdout_open(self):
        usage = "usage: run.py TARGET [--root DIR]"
        code, out, _ = _run_shell(self.root, self.tmp, "--nope", close_stdout=False)
        self.assertEqual(code, 3)
        self.assertTrue(out.startswith(usage))
        code, out, _ = _run_shell(self.root, self.tmp, "nosuch", close_stdout=False)
        self.assertEqual(code, 3)
        self.assertTrue(out.startswith("NO SUCH TEST MODULE [nosuch]"))
        code, out, _ = _run_shell(self.root, self.tmp, "test_pass", close_stdout=False,
                                  extra="--guest --sweep-lock %s/lk1 --boot-lock %s/lk2 --min-mem-gib 99999" % (self.tmp, self.tmp))
        self.assertEqual(code, 2)
        self.assertRegex(out, r"\AREFUSED MemAvailable [0-9.]+ GiB is under the 99999 GiB floor; nothing was run\n\Z")

    def test_a_full_device_still_ends_120(self):
        cmd = 'python3 "%s" test_pass --root "%s" >/dev/full' % (RUN_PY, self.root)
        r = subprocess.run(["bash", "-c", cmd], capture_output=True, text=True, env=dict(os.environ, TMPDIR=self.tmp), cwd=self.tmp, stdin=subprocess.DEVNULL)
        self.assertEqual(r.returncode, 120)

    def test_main_in_process_with_stdout_none(self):
        run = _load(RUN_PY, "awigos_maint42_run_inproc")
        err = io.StringIO()
        with mock.patch.object(sys, "stdout", None), contextlib.redirect_stderr(err):
            code = run.main(["test_pass", "--root", self.root])
        self.assertEqual(code, 4)
        self.assertRegex(err.getvalue(), r"\APASS 2 tests [0-9.]+s \[test_pass\]\n\Z")
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = run.main(["test_pass", "--root", self.root])
        self.assertEqual(code, 0)
        self.assertRegex(out.getvalue(), r"\APASS 2 tests [0-9.]+s \[test_pass\]\n\Z")

    def test_main_with_both_streams_none_still_ends_4(self):
        run = _load(RUN_PY, "awigos_maint42_run_inproc2")
        with mock.patch.object(sys, "stdout", None), mock.patch.object(sys, "stderr", None):
            self.assertEqual(run.main(["test_pass", "--root", self.root]), 4)

    def test_the_docstring_names_code_4(self):
        run = _load(RUN_PY, "awigos_maint42_run_doc")
        self.assertIn("4 the verdict line could not be printed, stdout is closed", run.__doc__)
        self.assertIn("EXIT   0 pass   1 a failure   2 could not run", run.__doc__)


class WaitPrintsItsClock(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.p3l = _load(P3L_PY, "awigos_maint42_p3l")

    def _wait(self, readings, mono=(1000.0, 1000.0), tvals=None, **kw):
        """Run the real wait with a scripted meminfo reader, a sleep that only counts, a scripted monotonic clock and (optionally) a scripted wall clock.
        Returns (return value or exception, stderr text, number of sleeps)."""
        rd = iter(readings)
        sleeps = []
        calls = []

        def mono_clock():
            calls.append(1)
            return mono[0] if len(calls) == 1 else mono[1]

        err = io.StringIO()
        wall = (lambda: 0.0) if tvals is None else (lambda it=iter(tvals): next(it))
        with mock.patch.object(self.p3l, "_host_mem_kb", lambda: next(rd)), \
                mock.patch.object(self.p3l.time, "sleep", lambda s: sleeps.append(s)), \
                mock.patch.object(self.p3l.time, "monotonic", mono_clock), \
                mock.patch.object(self.p3l.time, "time", wall), \
                contextlib.redirect_stderr(err):
            try:
                got = self.p3l._host_mem_wait(**kw)
            except AssertionError as e:
                got = e
        return got, err.getvalue(), len(sleeps)

    def test_above_the_floor_prints_zero_and_returns_the_reading(self):
        got, err, n = self._wait([2000000])
        self.assertEqual(got, 2000000)
        self.assertEqual(n, 0)
        self.assertEqual(err, "MEMWAIT 0.0 s floor=%d kB reading=2000000\n" % FLOOR)

    def test_under_for_two_polls_prints_the_clock_not_the_sleeps(self):
        # two polls under, the third at the floor: two sleeps of 20 s would sum to 40; the patched monotonic clock says 41.5
        got, err, n = self._wait([100, 200, FLOOR], mono=(1000.0, 1041.5))
        self.assertEqual(got, FLOOR, "the return is the later reading in kB, not the seconds")
        self.assertEqual(n, 2)
        self.assertEqual(err, "MEMWAIT 41.5 s floor=%d kB reading=%d\n" % (FLOOR, FLOOR))

    def test_the_reading_is_what_the_callers_use(self):
        # a caller-shaped use: MemAvailable in kB, turned into MiB
        got, err, _ = self._wait([3 * 1024 * 1024])
        self.assertIsInstance(got, int)
        self.assertEqual(got // 1024, 3072)
        self.assertGreaterEqual(got, FLOOR)

    def test_over_the_limit_raises_as_before_and_prints_no_line(self):
        got, err, n = self._wait([100, 100], tvals=[0.0, 1.0, 10.0], limit_s=5)
        self.assertIsInstance(got, AssertionError)
        self.assertEqual(str(got), "host MemAvailable 100 kB stayed under %d kB for 5 s" % FLOOR)
        self.assertEqual(err, "")
        self.assertEqual(n, 1)

    def test_a_floor_other_than_the_default_is_printed(self):
        got, err, _ = self._wait([900], min_kb=800)
        self.assertEqual(got, 900)
        self.assertEqual(err, "MEMWAIT 0.0 s floor=800 kB reading=900\n")


class CallersAndCensus(unittest.TestCase):
    def test_the_six_callers_still_call_the_wait_and_read_its_return(self):
        for name, call in CALLERS.items():
            with open(os.path.join(HERE, name), encoding="utf-8") as fh:
                src = fh.read()
            self.assertIn(call, src, "%s no longer calls the shared wait as %r" % (name, call))
        with open(os.path.join(HERE, "test_c9_p3m4d_a_device_is_switched_over_and_put_back.py"), encoding="utf-8") as fh:
            src = fh.read()
        self.assertEqual(len(re.findall(r"mem = p3m1\.p3l\._host_mem_wait\(\)", src)), 2)

    def test_the_wait_text_prints_one_line_to_stderr_only(self):
        with open(P3L_PY, encoding="utf-8") as fh:
            src = fh.read()
        body = src[src.index("def _host_mem_wait("):src.index("def _facts(")]
        self.assertEqual(len(re.findall(r"MEMWAIT", body)), 1)
        self.assertNotIn("print(", body)
        self.assertIn("sys.stderr", body)

    def test_the_census_entry(self):
        with open(SUITE, encoding="utf-8") as fh:
            text = fh.read()
        self.assertRegex(text, r'"test_c9_maint42_the_runner_stdout_and_the_wait_clock": \(TREE_BOUND, \'tools/test/run\.py\'\),')
        with open(THIS, encoding="utf-8") as fh:
            self.assertIn("tools/test/run.py", fh.read())


if __name__ == "__main__":
    unittest.main()
