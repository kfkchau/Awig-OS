# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: test · OS-architecture vocabulary (the release render tool, its words, its usage, a write to its output folder). NON-GOAL: no offensive capability. Validate by running this module. Full declaration: SCOPE-STATEMENT.md.
"""AWIG-SH1-K28 - THE RENDER TOOL CHECKS ITS WORDS BEFORE ANY WRITE.

The claim: `render.py --help` writes nothing. A scratch copy of the tool runs in a scratch git tree whose default
output folder lies inside the scratch (the copy computes its REPO from its own place), beside a copy of
tools/release/placeholder-map.json. Each case names its words and the exit code it must give; the scratch tree's file
listing is taken before and after and must be equal.

  A1  '--help' exits 0 and prints the usage (all four words named) on standard output; nothing is written
  A2  '-h' exits 0, the same
  A3  an unknown word exits 2 and names it on standard error; nothing is written
  A4  '--out' alone (no value) exits 2; nothing is written
  A5  the control: with the check taken out of a scratch copy, '--help' writes files, so A1 can fail
"""
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RENDER_PATH = os.path.join(ROOT, "tools", "release", "render.py")
MAP_PATH = os.path.join(ROOT, "tools", "release", "placeholder-map.json")
CALL = "    rc = _check_words(argv)\n"
FOUR = ("--out", "--commit", "--extras-commit", "--with-tests-tools")


def _listing(top):
    found = []
    for root, dirs, names in os.walk(top):
        dirs[:] = [d for d in dirs if d != ".git"]
        for n in names:
            found.append(os.path.relpath(os.path.join(root, n), top))
    return sorted(found)


class RenderChecksItsWords(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base = tempfile.mkdtemp(prefix="k28-")

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.base, ignore_errors=True)

    def _scratch(self, name, text=None):
        """A scratch git tree with a one-file src and a copy of the tool (the real text, or `text`)."""
        repo = os.path.join(self.base, name)
        os.makedirs(os.path.join(repo, "tools", "release"))
        os.makedirs(os.path.join(repo, "src"))
        with open(os.path.join(repo, "src", "a.py"), "w", encoding="utf-8") as fh:
            fh.write("X = 1\n")
        if text is None:
            with open(RENDER_PATH, encoding="utf-8") as fh:
                text = fh.read()
        with open(os.path.join(repo, "tools", "release", "render.py"), "w", encoding="utf-8") as fh:
            fh.write(text)
        shutil.copy(MAP_PATH, os.path.join(repo, "tools", "release"))
        env = dict(os.environ, GIT_AUTHOR_NAME="t", GIT_AUTHOR_EMAIL="t@example.invalid",
                   GIT_COMMITTER_NAME="t", GIT_COMMITTER_EMAIL="t@example.invalid")
        subprocess.check_call(["git", "init", "-q"], cwd=repo, env=env)
        subprocess.check_call(["git", "add", "-A"], cwd=repo, env=env)
        subprocess.check_call(["git", "commit", "-q", "-m", "scratch"], cwd=repo, env=env)
        return repo

    def _run(self, repo, *words):
        before = _listing(repo)
        proc = subprocess.run([sys.executable, "-I", os.path.join(repo, "tools", "release", "render.py")] + list(words),
                              cwd=repo, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, timeout=120)
        return proc, before, _listing(repo)

    def test_a1_help_prints_the_usage_and_writes_nothing(self):
        repo = self._scratch("a1")
        proc, before, after = self._run(repo, "--help")
        self.assertEqual(proc.returncode, 0, proc.stderr[-800:])
        for word in FOUR:
            self.assertIn(word, proc.stdout)
        self.assertEqual(before, after)

    def test_a2_h_prints_the_usage_and_writes_nothing(self):
        repo = self._scratch("a2")
        proc, before, after = self._run(repo, "-h")
        self.assertEqual(proc.returncode, 0, proc.stderr[-800:])
        for word in FOUR:
            self.assertIn(word, proc.stdout)
        self.assertEqual(before, after)

    def test_a3_an_unknown_word_is_named_and_writes_nothing(self):
        repo = self._scratch("a3")
        proc, before, after = self._run(repo, "--nonsense")
        self.assertEqual(proc.returncode, 2)
        self.assertIn("--nonsense", proc.stderr)
        self.assertEqual(before, after)

    def test_a4_a_flag_without_its_value_is_named_and_writes_nothing(self):
        repo = self._scratch("a4")
        proc, before, after = self._run(repo, "--out")
        self.assertEqual(proc.returncode, 2)
        self.assertIn("--out", proc.stderr)
        self.assertEqual(before, after)

    def test_a5_control_without_the_check_help_writes_files(self):
        with open(RENDER_PATH, encoding="utf-8") as fh:
            text = fh.read()
        self.assertEqual(text.count(CALL), 1)
        planted = text.replace(CALL, "    rc = None\n")
        repo = self._scratch("a5", planted)
        proc, before, after = self._run(repo, "--help")
        self.assertGreater(len(after), len(before), "the plant did not make the tool write")


if __name__ == "__main__":
    unittest.main()
