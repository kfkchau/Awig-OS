#!/usr/bin/env python3
# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: test · OS-architecture vocabulary (a release
# render, a shipped check, a package layout, an exact-byte rewrite). NON-GOAL: no offensive capability: it renders a
# commit into a scratch folder, runs the shipped seed check there and reads its lines. Full declaration: SCOPE-STATEMENT.md.
"""AWIG-SH1 R3 - THE STAGED SEED CHECK'S TEST 8 IS GREEN OVER A RENDER OF THE CURRENT COMMIT.

THE ONE ACCEPTANCE: the staged seed check (awig-deploy/seed-stage/public/seed/check.py), shipped by the render as
check.py, run as a subprocess in the scratch render, exits 0; test 8 and the seven others of its battery and the eight
injected rows each print 'ok'. The render is made under /tmp/claude-1000/r3, never in this repository.

  A1  exit 0; every test method found in the shipped file prints its line ending ' ... ok' (a docstring's whole text
      where it has one, else the method's id); the count of ok lines is the count of methods found.
  A2  NO LOOSENING: the staged file equals git's copy; test 8's method text is equal in the staged and the shipped file;
      the lines the shipped file lost are exactly the lines that hold a ruled anchor (or the two injection lines).
  A3  the shipped demo differs from the staged one in the ruled anchors alone, and over the render it exits 0 and writes
      the cache folders its sentence names.

THE PLANTS (a check is only shown by watching it refuse something):
  P1  the staged bytes as they are (the old import): the run exits non-zero and test 8 prints no ok.
  P2  a scratch repository whose staged program lacks one anchor, then holds one twice: the render refuses (exit 2) and
      names the anchor; the same repository unharmed renders.
  P3  a FREEZE.txt that names a founding version the pack does not carry: test 8 FAILS, the others stay ok.
  P4  a render whose src holds no awigos package: the rewrite refuses.
"""
import ast
import difflib
import importlib.util
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RENDER_PATH = os.path.join(ROOT, "tools", "release", "render.py")
SEED_REL = "awig-deploy/seed-stage/public/seed"
STAGED = os.path.join(ROOT, *SEED_REL.split("/"))
SCRATCH_BASE = "/tmp/claude-1000/r3"
TEST_8_NAME = "test_8_the_freeze_line_names_the_founding_this_folder_actually_carries"


def _read(path, mode="r"):
    with open(path, mode) as fh:
        return fh.read()


def _git(*args):
    return subprocess.check_output(["git", "-C", ROOT] + list(args))


def _have_all():
    return (shutil.which("git") is not None and os.path.isfile(RENDER_PATH)
            and os.path.isfile(os.path.join(STAGED, "check.py")) and os.path.isfile(os.path.join(STAGED, "seed_demo.py")))


def _load_render():
    sys.path.insert(0, os.path.dirname(RENDER_PATH))
    try:
        spec = importlib.util.spec_from_file_location("r3_render_under_test", RENDER_PATH)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        return mod
    finally:
        sys.path.pop(0)


def _expected_lines(path):
    """The line each test method of the file at `path` prints when it passes, with its method name: the whole
    docstring on one line where it has one (the runner's own rule), else '<name> (__main__.<Class>.<name>)'."""
    tree = ast.parse(_read(path))
    out = []
    for cls in [n for n in tree.body if isinstance(n, ast.ClassDef)]:
        for fn in cls.body:
            if isinstance(fn, ast.FunctionDef) and fn.name.startswith("test"):
                doc = ast.get_docstring(fn, clean=False)
                shown = " ".join(doc.split()) if doc else "%s (__main__.%s.%s)" % (fn.name, cls.name, fn.name)
                out.append((fn.name, shown + " ... ok"))
    return out


def _method_text(path, name):
    src = _read(path)
    for n in ast.walk(ast.parse(src)):
        if isinstance(n, ast.FunctionDef) and n.name == name:
            return ast.get_source_segment(src, n)
    raise AssertionError("no method %s in %s" % (name, path))


def _run(args, cwd, **kw):
    return subprocess.run(args, cwd=cwd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, **kw)


def _render(out, extra=()):
    return _run([sys.executable, "-I", RENDER_PATH, "--commit", "HEAD", "--out", out] + list(extra), ROOT)


@unittest.skipUnless(_have_all(), "git or the staged seed or the render tool is absent (the shipped tree)")
class StagedSeedCheckOverRender(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        os.makedirs(SCRATCH_BASE, exist_ok=True)
        cls.scratch = tempfile.mkdtemp(prefix="run-", dir=SCRATCH_BASE)
        assert not os.path.abspath(cls.scratch).startswith(ROOT + os.sep)
        cls.render = _load_render()
        cls.out = os.path.join(cls.scratch, "out")        # with tests and tools: the eight injected rows ride along
        r = _render(cls.out, ["--with-tests-tools"])
        assert r.returncode == 0, r.stdout[-1500:]
        cls.plain = os.path.join(cls.scratch, "plain")    # without them: the staged battery only, fast
        r = _render(cls.plain)
        assert r.returncode == 0, r.stdout[-1500:]
        cls.proc = _run([sys.executable, "-I", "check.py"], cls.out)
        cls.shipped = os.path.join(cls.out, "check.py")
        cls.staged = os.path.join(STAGED, "check.py")

    @classmethod
    def tearDownClass(cls):
        if os.path.abspath(cls.scratch).startswith(SCRATCH_BASE + os.sep):
            shutil.rmtree(cls.scratch, ignore_errors=True)

    # ---- A1 ----
    def test_a1_the_shipped_check_exits_zero_with_test_8_and_every_other_ok(self):
        self.assertEqual(self.proc.returncode, 0, self.proc.stdout[-2000:])
        lines = self.proc.stdout.splitlines()
        want = _expected_lines(self.shipped)
        self.assertEqual(len([n for n, _ in want]), len(set(n for n, _ in want)))
        for name, line in want:
            self.assertIn(line, lines, name)
        ok_lines = [l for l in lines if l.endswith(" ... ok")]
        self.assertEqual(len(ok_lines), len(want))
        t8 = [line for name, line in want if name == TEST_8_NAME]
        self.assertEqual(len(t8), 1)
        self.assertTrue(t8[0].startswith("8. FREEZE.txt names the founding version"))

    def test_a1_the_plain_render_runs_the_staged_battery_alone(self):
        p = _run([sys.executable, "-I", "check.py"], self.plain)
        self.assertEqual(p.returncode, 0, p.stdout[-2000:])
        want = [line for _, line in _expected_lines(self.staged)]
        for line in want:
            self.assertIn(line, p.stdout.splitlines())

    # ---- A2 ----
    def test_a2_no_staged_byte_moves_and_no_test_is_loosened(self):
        self.assertEqual(_read(self.staged, "rb"), _git("show", "HEAD:%s/check.py" % SEED_REL))
        self.assertEqual(_read(os.path.join(STAGED, "seed_demo.py"), "rb"),
                         _git("show", "HEAD:%s/seed_demo.py" % SEED_REL))
        self.assertEqual(_method_text(self.staged, TEST_8_NAME), _method_text(self.shipped, TEST_8_NAME))
        for name, _ in _expected_lines(self.staged):
            self.assertEqual(_method_text(self.staged, name), _method_text(self.shipped, name), name)

    def _diff_lines(self, staged_path, shipped_path):
        a = _read(staged_path).splitlines()
        b = _read(shipped_path).splitlines()
        removed, added = [], []
        for d in difflib.unified_diff(a, b, lineterm="", n=0):
            if d.startswith("---") or d.startswith("+++") or d.startswith("@@"):
                continue
            (removed if d[0] == "-" else added).append(d[1:])
        return removed, added

    def test_a2_the_shipped_check_differs_in_the_anchor_lines_and_the_injection_alone(self):
        table = self.render.SEED_LAYOUT_REWRITES["check.py"]
        removed, added = self._diff_lines(self.staged, self.shipped)
        injection_old = ("suite = unittest.defaultTestLoader.loadTestsFromTestCase(SeedCheck)", "Zero means all eight passed")
        for line in removed:
            self.assertTrue(any(old.decode() in line for old, _ in table) or any(s in line for s in injection_old), line)
        for old, _ in table:
            self.assertEqual(sum(old.decode() in l for l in removed), 1, old)
        # added lines: the replacements, then the injection (the battery block, the extended suite, the sentence)
        for _, new in table:
            self.assertEqual(sum(new.decode() in l for l in added), 1, new)
        block = self.shipped_block()
        outside = [l for l in added if l not in block]
        for line in outside:
            self.assertTrue(any(new.decode() in line for _, new in table)
                            or "suite.addTests" in line or "suite = unittest.TestSuite()" in line
                            or "Zero means all checks passed" in line, line)

    def shipped_block(self):
        text = _read(self.shipped)
        start = text.index("# --- EP-RELEASE-TESTS")
        end = text.index('\nif __name__ == "__main__":')
        return set(text[start:end].splitlines())

    def test_a2_the_rewrite_names_no_old_layout_in_the_shipped_check(self):
        text = _read(self.shipped)
        self.assertNotIn("from kernel.", text)
        self.assertNotIn('"src", "founding"', text)

    # ---- A3 ----
    def test_a3_the_shipped_demo_differs_by_its_anchors_and_its_sentence_is_true(self):
        table = self.render.SEED_LAYOUT_REWRITES["seed_demo.py"]
        staged = os.path.join(STAGED, "seed_demo.py")
        shipped = os.path.join(self.plain, "seed_demo.py")
        removed, added = self._diff_lines(staged, shipped)
        self.assertEqual(len(removed), len(table))
        self.assertEqual(len(added), len(table))
        for old, _ in table:
            self.assertEqual(sum(old.decode() in l for l in removed), 1, old)
        run = os.path.join(self.scratch, "demo")
        os.makedirs(run)
        shutil.copytree(os.path.join(self.plain, "src"), os.path.join(run, "src"))
        shutil.copy(shipped, os.path.join(run, "seed_demo.py"))
        shutil.copy(os.path.join(self.plain, "FREEZE.txt"), os.path.join(run, "FREEZE.txt"))
        p = _run([sys.executable, "-I", "seed_demo.py"], run)
        try:
            self.assertEqual(p.returncode, 0, p.stdout[-1500:])
            m = re.search(r"Everything this run recorded is under (\S+), and", p.stdout)
            self.assertTrue(m)
            written = m.group(1)
            caches = []
            for r, ds, _ in os.walk(os.path.join(run, "src")):
                caches += [os.path.relpath(os.path.join(r, d), run) for d in ds if d == "__pycache__"]
            self.assertTrue(caches)
            for c in caches:   # the sentence: one beside each of the three packages under src/awigos/
                self.assertTrue(c.startswith("src/awigos/"), c)
            self.assertEqual(len(caches), 3)
            self.assertIn("one beside each of the three packages under src/awigos/, which Python", p.stdout)
        finally:
            if "written" in dir() and written.startswith("/tmp/awig-seed-") and os.path.isdir(written):
                shutil.rmtree(written, ignore_errors=True)

    # ---- plants ----
    def _plant_dir(self, name, check_bytes):
        d = os.path.join(self.scratch, name)
        os.makedirs(d)
        shutil.copytree(os.path.join(self.plain, "src"), os.path.join(d, "src"))
        shutil.copy(os.path.join(self.plain, "FREEZE.txt"), os.path.join(d, "FREEZE.txt"))
        with open(os.path.join(d, "check.py"), "wb") as fh:
            fh.write(check_bytes)
        return d

    def test_p1_the_old_import_kept_reds_the_run_and_test_8_prints_no_ok(self):
        d = self._plant_dir("p1", _read(self.staged, "rb"))
        p = _run([sys.executable, "-I", "check.py"], d)
        self.assertNotEqual(p.returncode, 0)
        self.assertNotIn("8. FREEZE.txt names the founding version this folder actually carries. ... ok", p.stdout)

    def test_p3_a_freeze_naming_a_version_the_pack_lacks_fails_test_8_alone(self):
        d = self._plant_dir("p3", _read(os.path.join(self.plain, "check.py"), "rb"))
        freeze = _read(os.path.join(d, "FREEZE.txt"))
        m = re.search(r"founding (\S+?),", freeze)
        self.assertTrue(m)
        self.assertNotEqual(m.group(1), "0.0.1")
        with open(os.path.join(d, "FREEZE.txt"), "w") as fh:
            fh.write(freeze.replace("founding %s," % m.group(1), "founding 0.0.1,", 1))
        p = _run([sys.executable, "-I", "check.py"], d)
        self.assertNotEqual(p.returncode, 0)
        lines = p.stdout.splitlines()
        self.assertIn("8. FREEZE.txt names the founding version this folder actually carries. ... FAIL", lines)
        for _, line in _expected_lines(self.staged):
            if not line.startswith("8. "):
                self.assertIn(line, lines)

    def test_p4_a_render_src_without_awigos_refuses_the_rewrite(self):
        d = os.path.join(self.scratch, "p4src")
        os.makedirs(os.path.join(d, "kernel"))
        with self.assertRaises(SystemExit) as cm:
            self.render.adapt_seed_layout("check.py", _read(self.staged, "rb"), d)
        self.assertEqual(cm.exception.code, 2)

    # P2 renders a scratch repository: the extras are read from a pinned commit tree, so it needs a repository
    def _scratch_repo(self, name, edit):
        repo = os.path.join(self.scratch, name)
        os.makedirs(repo)
        arch = subprocess.Popen(["git", "-C", ROOT, "archive", "--format=tar", "HEAD", "src", "tools/release", SEED_REL],
                                stdout=subprocess.PIPE)
        subprocess.check_call(["tar", "-x", "-C", repo], stdin=arch.stdout)
        arch.stdout.close()
        arch.wait()
        edit(os.path.join(repo, *SEED_REL.split("/"), "check.py"))
        env = dict(os.environ, GIT_AUTHOR_NAME="t", GIT_AUTHOR_EMAIL="t@example.invalid",
                   GIT_COMMITTER_NAME="t", GIT_COMMITTER_EMAIL="t@example.invalid")
        subprocess.check_call(["git", "init", "-q"], cwd=repo, env=env)
        subprocess.check_call(["git", "add", "-A"], cwd=repo, env=env)
        subprocess.check_call(["git", "commit", "-q", "-m", "scratch"], cwd=repo, env=env)
        out = os.path.join(repo, "..", name + "-out")
        return _run([sys.executable, "-I", os.path.join(repo, "tools", "release", "render.py"),
                     "--commit", "HEAD", "--out", out], repo)

    def test_p2_a_missing_or_a_doubled_anchor_refuses_the_render_and_the_unharmed_one_renders(self):
        anchor = "from kernel.errors import OpError"

        def unharmed(path):
            pass

        def missing(path):
            t = _read(path)
            self.assertEqual(t.count(anchor), 1)
            with open(path, "w") as fh:
                fh.write(t.replace(anchor, "OpError = None"))

        def doubled(path):
            with open(path, "a") as fh:
                fh.write("\n" + anchor + "\n")

        ok = self._scratch_repo("p2-ok", unharmed)
        self.assertEqual(ok.returncode, 0, ok.stdout[-1500:])
        for name, edit in (("p2-missing", missing), ("p2-doubled", doubled)):
            r = self._scratch_repo(name, edit)
            self.assertEqual(r.returncode, 2, r.stdout[-1500:])
            self.assertIn("RENDER REFUSED", r.stdout)
            self.assertIn(anchor, r.stdout)


if __name__ == "__main__":
    unittest.main()
