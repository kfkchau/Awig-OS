#!/usr/bin/env python3
# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: test · OS-architecture vocabulary (a release
# render, an exemption tuple, an allowed-name list, a counting row). NON-GOAL: no offensive capability: it checks that
# the release's own check agrees with its render, by running the check over a scratch render and reading its rows.
# Full declaration: SCOPE-STATEMENT.md.
"""AWIG-SH1 R2 - THE RELEASE'S OWN CHECK IS GREEN OVER A RENDER OF THE CURRENT COMMIT.

THE ONE ACCEPTANCE: tools/release/check.py, run with --out over a scratch render of one commit, prints every row PASS
and ends 'GREEN: 0 check(s) failed'. The render is made in a scratch folder outside this repository; the stored render
and the kit's repository are never written.

  A1  exit 0, the last line GREEN, the two rows that were red ('C2 no internal name ...' and 'CTT no private-literal
      class ...') each PASS by their full printed names, and the counting row of C2 PASS.
  A2  NO WIDENING: the render's loopback tuple names the one file; the allowed-name set of check.py differs from the
      set at the part's start commit by exactly the ruled strings (read from the evidence folder's A0-premises.txt,
      never typed here); the ruled strings are the render's NEVER_TOUCH entries from the third on, and the pins equal
      the counts of the A0 read; no check row was dropped.
  A3  the check reads the exemption from the render's one tuple: no second typed copy of the basename in check.py.

THE PLANTS (each in a scratch COPY of the render; a check is only shown by watching it refuse something):
  P1  a rendered src file gains a line with a new internal name that is in no ruled string: C2 reds by name.
  P2  a rendered tests file other than the exempt one gains a loopback literal with a port: the CTT row reds.
  P3  the exempt file gains a private email literal: the CTT row reds (the exemption is one class, not the file).
  P4  a second occurrence of a ruled string (all of them, then one pack line alone): the counting row reds, while the
      line stays excused by name (the old row alone would have passed).

Every private form is ASSEMBLED at runtime from fragments, so this source carries none contiguous. It skips by name
where git, the evidence folder or the render's tool is absent (the shipped tree has none of them).
"""
import ast
import importlib.util
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CHECK_PATH = os.path.join(ROOT, "tools", "release", "check.py")
RENDER_PATH = os.path.join(ROOT, "tools", "release", "render.py")
EVIDENCE = os.path.join(ROOT, "planning", "evidence",
                        "AWIG-SH1-R2-THE-RELEASE-CHECK-IS-GREEN-OVER-THE-BASE-RENDER-V1")
PREMISES = os.path.join(EVIDENCE, "A0-premises.txt")
START = os.path.join(EVIDENCE, "START-COMMIT.txt")
SCRATCH_BASE = "/tmp/claude-1000/r2"

ROW_C2 = "C2 no internal name in the rendered tree (beyond the named never-touch set)"
ROW_CTT = "CTT no private-literal class survives in shipped tests/ or tools/"
ROW_COUNT = "C2 each ruled name stands at its pinned count"
LAST_LINE = "GREEN: 0 check(s) failed"


def _have_all():
    return (shutil.which("git") is not None and os.path.isfile(PREMISES) and os.path.isfile(START)
            and os.path.isfile(CHECK_PATH) and os.path.isfile(RENDER_PATH))


def _read(path):
    with open(path, encoding="utf-8") as fh:
        return fh.read()


def _git(*args):
    return subprocess.check_output(["git", "-C", ROOT] + list(args), text=True)


def _load(path, name):
    sys.path.insert(0, os.path.dirname(path))
    try:
        spec = importlib.util.spec_from_file_location(name, path)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        return mod
    finally:
        sys.path.pop(0)


def _ruled_from_premises():
    """[(count, bytes)] from the 'RULED <count> <repr>' lines of the A0 read."""
    out = []
    with open(PREMISES, encoding="utf-8") as fh:
        for line in fh:
            m = re.match(r"RULED (\d+) (b.*)$", line.rstrip("\n"))
            if m:
                out.append((int(m.group(1)), ast.literal_eval(m.group(2))))
    return out


def _allowed_set_of(text):
    for node in ast.walk(ast.parse(text)):
        if isinstance(node, ast.Assign) and any(getattr(t, "id", "") == "ALLOWED_OLD" for t in node.targets) \
                and isinstance(node.value, ast.Set):
            return {ast.literal_eval(e) for e in node.value.elts}
    raise AssertionError("no ALLOWED_OLD set literal")


def _count_check_calls(text):
    return sum(1 for n in ast.walk(ast.parse(text))
               if isinstance(n, ast.Call) and getattr(n.func, "id", "") == "check")


def _run_check(out):
    p = subprocess.run([sys.executable, "-I", CHECK_PATH, "--out", out], cwd=ROOT,
                       stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    return p.returncode, p.stdout


def _row(text, name):
    for line in text.splitlines():
        m = re.match(r"(PASS|FAIL)\s+(.*?)( — .*)?$", line)
        if m and m.group(2) == name:
            return m.group(1)
    return None


def _wait_for_clean_estate(limit_s=720):
    """C7 reads this tree's uncommitted diff of src, tests and tools (minus tools/release): the autosync commits
    my own edits within minutes. Wait for it; never mask it."""
    cmd = ["diff", "--stat", "--", "src", "tests", "tools", ":(exclude)tools/release"]
    t0 = time.time()
    while True:
        d = _git(*cmd).strip()
        if not d or time.time() - t0 > limit_s:
            return d
        time.sleep(15)


@unittest.skipUnless(_have_all(), "git, the evidence folder or the release tools are absent (the shipped tree)")
class ReleaseCheckOverRender(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        os.makedirs(SCRATCH_BASE, exist_ok=True)
        cls.scratch = tempfile.mkdtemp(prefix="run-", dir=SCRATCH_BASE)
        assert not os.path.abspath(cls.scratch).startswith(ROOT + os.sep)
        cls.dirty = _wait_for_clean_estate()
        cls.commit = _git("rev-parse", "HEAD").strip()
        cls.out = os.path.join(cls.scratch, "out")
        subprocess.check_output([sys.executable, "-I", RENDER_PATH, "--commit", cls.commit, "--with-tests-tools",
                                 "--out", cls.out], cwd=ROOT, stderr=subprocess.STDOUT)
        cls.rc, cls.text = _run_check(cls.out)
        cls.check = _load(CHECK_PATH, "r2_check_under_test")
        cls.render = sys.modules.get("render") or _load(RENDER_PATH, "r2_render_under_test")

    @classmethod
    def tearDownClass(cls):
        if os.path.abspath(cls.scratch).startswith(SCRATCH_BASE + os.sep):
            shutil.rmtree(cls.scratch, ignore_errors=True)

    # ---- A1 ----
    def test_a1_the_check_is_green_over_the_scratch_render(self):
        self.assertEqual(self.dirty, "", "C7 reads an uncommitted diff of src/tests/tools; autosync did not take it: %s" % self.dirty)
        self.assertEqual(self.rc, 0, self.text[-1500:])
        self.assertEqual(self.text.rstrip("\n").splitlines()[-1], LAST_LINE)
        self.assertNotIn("FAIL", [l[:4] for l in self.text.splitlines()])

    def test_a1_the_two_formerly_red_rows_pass_by_name(self):
        for name in (ROW_C2, ROW_CTT, ROW_COUNT):
            self.assertEqual(_row(self.text, name), "PASS", name)

    # ---- A2 ----
    def test_a2_no_widening(self):
        self.assertEqual(tuple(self.render.LOOPBACK_PORT_EXEMPT_BASENAMES), ("test_p17_honest_state.py",))
        start = _read(START).strip()
        old_text = _git("show", "%s:tools/release/check.py" % start)
        new_text = _read(CHECK_PATH)
        ruled = _ruled_from_premises()
        self.assertEqual(len(ruled), 9)
        want = {b.decode("utf-8") for _, b in ruled}
        # the allowed-name set as the check builds it (its literal plus the render's entries) against the start's literal
        gained = set(self.check.ALLOWED_OLD) - _allowed_set_of(old_text)
        self.assertEqual(gained, want)
        self.assertEqual(list(self.render.NEVER_TOUCH[self.check.RULED_FROM:]), [b for _, b in ruled])
        self.assertEqual(list(self.check.RULED_COUNTS), [n for n, _ in ruled])
        self.assertGreaterEqual(_count_check_calls(new_text), _count_check_calls(old_text) + 1)
        # the literal in check.py itself gained nothing: the ruled names come from the render's one list
        self.assertEqual(_allowed_set_of(new_text), _allowed_set_of(old_text))

    # ---- A3 ----
    def test_a3_the_exempt_name_is_read_not_typed(self):
        text = _read(CHECK_PATH)
        for name in self.render.LOOPBACK_PORT_EXEMPT_BASENAMES:
            self.assertNotIn(name, text)
        self.assertIn("render.LOOPBACK_PORT_EXEMPT_BASENAMES", text)

    # ---- plants ----
    def _planted(self, edit):
        """A scratch copy of the render, `edit(copy_root)` applied, the check run over it: (rc, text)."""
        d = os.path.join(self.scratch, "plant-%d" % len(os.listdir(self.scratch)))
        shutil.copytree(self.out, d)
        edit(d)
        return _run_check(d)

    def _first_py(self, d, sub, skip=()):
        for r, ds, ns in os.walk(os.path.join(d, sub)):
            ds[:] = sorted(x for x in ds if x != "__pycache__")
            for n in sorted(ns):
                if n.endswith(".py") and n not in skip:
                    return os.path.join(r, n)
        raise AssertionError("no .py under " + sub)

    @staticmethod
    def _append(path, data):
        with open(path, "ab") as fh:
            fh.write(data)

    def test_p1_a_new_internal_name_reds_c2(self):
        name = "gov" + "-os-" + "plant"
        rc, text = self._planted(lambda d: self._append(self._first_py(d, "src"), ("\n# %s\n" % name).encode()))
        self.assertEqual(rc, 1)
        self.assertEqual(_row(text, ROW_C2), "FAIL", text)

    def test_p2_a_loopback_literal_in_another_file_reds_ctt(self):
        lit = "127.0." + "0.1:" + "9"
        exempt = self.render.LOOPBACK_PORT_EXEMPT_BASENAMES
        rc, text = self._planted(lambda d: self._append(self._first_py(d, "tests", skip=exempt), ("\n# %s\n" % lit).encode()))
        self.assertEqual(rc, 1)
        self.assertEqual(_row(text, ROW_CTT), "FAIL", text)

    def test_p3_another_class_in_the_exempt_file_reds_ctt(self):
        lit = "someone" + "@gm" + "ail.com"
        exempt = self.render.LOOPBACK_PORT_EXEMPT_BASENAMES[0]
        self.assertTrue(os.path.isfile(os.path.join(self.out, "tests", exempt)))
        rc, text = self._planted(lambda d: self._append(os.path.join(d, "tests", exempt), ("\n# %s\n" % lit).encode()))
        self.assertEqual(rc, 1)
        self.assertEqual(_row(text, ROW_CTT), "FAIL", text)

    def test_p4_a_second_occurrence_of_a_ruled_string_reds_the_counting_row(self):
        ruled = _ruled_from_premises()
        # one pack line alone (a comment line that holds it stays excused by name: only the count can catch it)
        one = ruled[3][1]
        rc, text = self._planted(lambda d: self._append(self._first_py(d, "src"), b"\n# " + one + b"\n"))
        self.assertEqual(rc, 1)
        self.assertEqual(_row(text, ROW_COUNT), "FAIL", text)
        self.assertEqual(_row(text, ROW_C2), "PASS", "the line is excused by name; the count is what catches it")
        # every ruled string at once
        every = b"".join(b"\n# " + b + b"\n" for _, b in ruled)
        rc, text = self._planted(lambda d: self._append(self._first_py(d, "src"), every))
        self.assertEqual(rc, 1)
        self.assertEqual(_row(text, ROW_COUNT), "FAIL", text)


if __name__ == "__main__":
    unittest.main()
