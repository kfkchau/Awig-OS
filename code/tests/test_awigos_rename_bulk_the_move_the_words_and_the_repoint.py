# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: test · machine register. Vocabulary is OS-architecture: a regression for the
# one mechanical unit that moved the seven source folders under one package folder, put the ruled forms of the system's name in the live
# tree outside a printed keep-list, and named the commit from which every base comparison now begins. NON-GOAL: no offensive capability.
# Validate by reading. Full declaration: SCOPE-STATEMENT.md.
"""tests/test_awigos_rename_bulk_the_move_the_words_and_the_repoint.py - AWIG-RENAME-BULK (planning/exec/AWIG-RENAME-BULK-THE-MOVE-THE-WORDS-AND-THE-REPOINT-IN-ONE-UNIT.md).

Every verification probe of the unit lands here, host-only, as a check that can fail:

  TestTheMove       the seven flat folders are gone from src/ and live under src/awigos/; the package is a namespace package (no __init__.py: the
                    attestation walk is rooted at the package folder and an extra ungoverned file there would red it); `import awigos.kernel.boot` works with
                    src on the path; no flat import statement is left in src, tests or tools (AST positions, not text).
  TestTheWords      the grep gate: the working words searched over CONTENTS and over TRACKED FILE NAMES, outside the keep-whole paths, give exactly the keep-list
                    printed in the unit's evidence folder (a line's number is ignored; its path, reason and text count); every line has a reason. PLANT: one
                    keep-list line removed reds the diff, and a stray hit planted in a copy of the answer reds it.
  TestTheRebase     REBASE_COMMIT (tests/rebase_pin.py) is the commit the unit's evidence file names; its src and tests trees are the hashes the scratch rehearsal
                    recorded twice; it holds the renamed tree; PLANT (plan D8, stop (d)): the commit before the pass does NOT hold it and the check says so.
"""
import ast
import os
import subprocess
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, os.pardir))
if HERE not in sys.path:
    sys.path.append(HERE)
import era_pin  # noqa: E402  (the estate's one home for history reads; era_pin.REPO is the repository root)
import rebase_pin  # noqa: E402  (REBASE_COMMIT, AWIG-RENAME-BULK)

EVID = os.path.join(ROOT, "planning", "evidence", "AWIG-RENAME-BULK-THE-MOVE-THE-WORDS-AND-THE-REPOINT-IN-ONE-UNIT")
FLAT = ("body", "bridge", "founding", "hosting", "kernel", "observe", "subsystems")
KEEPLIST = os.path.join(EVID, "KEEPLIST-gate-expected.txt")
D7 = os.path.join(EVID, "D7-REBASE-RECORD.txt")


def _gate():
    sys.path.insert(0, EVID)
    try:
        import a2_grep_gate
    finally:
        sys.path.pop(0)
    return a2_grep_gate


def _record():
    out = {}
    with open(D7, encoding="utf-8") as f:
        for ln in f:
            if "=" in ln and not ln.startswith("#"):
                k, v = ln.strip().split("=", 1)
                out[k] = v
    return out


def _git(*a):
    return subprocess.run(["git", "-C", ROOT] + list(a), capture_output=True, timeout=60)


def _has_history(rev):
    return _git("cat-file", "-e", rev + "^{commit}").returncode == 0


def holds_the_renamed_tree(rev):
    """the commit holds the packaged layout: a file of the kernel is found at src/awigos/kernel and no flat src/kernel folder is."""
    return _git("cat-file", "-e", rev + ":src/awigos/kernel/gate.py").returncode == 0 and _git("cat-file", "-e", rev + ":src/kernel/gate.py").returncode != 0


class TestTheMove(unittest.TestCase):
    def test_the_seven_folders_live_under_the_package_folder_and_not_beside_it(self):
        for n in FLAT:
            self.assertTrue(os.path.isdir(os.path.join(ROOT, "src", "awigos", n)), n)
            tracked_flat = _git("ls-files", "src/" + n)
            if tracked_flat.returncode == 0:
                self.assertEqual(tracked_flat.stdout.decode().strip(), "", "tracked files still under the flat folder src/" + n)

    def test_the_package_folder_is_a_namespace_package(self):
        self.assertFalse(os.path.exists(os.path.join(ROOT, "src", "awigos", "__init__.py")))

    def test_the_package_imports_with_src_on_the_path(self):
        env = dict(os.environ, PYTHONPATH=os.path.join(ROOT, "src"), PYTHONDONTWRITEBYTECODE="1")
        r = subprocess.run([sys.executable, "-c", "import awigos, awigos.kernel.boot, awigos.bridge.host_seam; print('ok')"], env=env, capture_output=True, text=True, timeout=120)
        self.assertEqual((r.returncode, r.stdout.strip()), (0, "ok"), r.stderr[-400:])

    def test_no_flat_import_statement_is_left_in_src_tests_or_tools(self):
        left = []
        listing = _git("ls-files", "src", "tests", "tools")
        if listing.returncode != 0:
            raise unittest.SkipTest("SKIP NO-GIT: no tracked file list in this checkout")
        for rel in listing.stdout.decode().split("\n"):
            if not rel.endswith(".py") or rel.startswith(("tests/archive/", "tools/transport/", "tools/probe/release-pack-")):
                continue
            try:
                tree = ast.parse(open(os.path.join(ROOT, rel), encoding="utf-8", errors="replace").read())
            except (OSError, SyntaxError):
                continue
            for n in ast.walk(tree):
                if isinstance(n, ast.ImportFrom) and n.level == 0 and n.module and n.module.split(".")[0] in FLAT:
                    left.append("%s:%d" % (rel, n.lineno))
                elif isinstance(n, ast.Import) and any(a.name.split(".")[0] in FLAT for a in n.names):
                    left.append("%s:%d" % (rel, n.lineno))
        self.assertEqual(left, [])


class TestTheWords(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if not _has_history("HEAD"):
            raise unittest.SkipTest("SKIP NO-GIT: the gate reads git grep over the tracked tree")
        cls.gate = _gate()
        cls.answer = cls.gate.answer(ROOT, tracked_only=True)
        with open(KEEPLIST, encoding="utf-8") as f:
            cls.want = [ln for ln in f.read().split("\n") if ln]

    def _key(self, line):
        k, loc, rest = line.split("\t", 2)
        return k + "\t" + (loc.rsplit(":", 1)[0] if k == "CONTENT" else loc) + "\t" + rest

    def _off(self, answer, want):
        from collections import Counter
        a, w = Counter(self._key(l) for l in answer), Counter(self._key(l) for l in want)
        return sorted((a - w).elements()) + sorted((w - a).elements())

    def test_every_hit_has_a_keep_reason(self):
        self.assertEqual([l for l in self.answer if "\tUNEXPLAINED\t" in l], [])

    def test_the_gate_answer_is_the_printed_keep_list_over_contents_and_tracked_names(self):
        tracked = set(_git("ls-files").stdout.decode().split("\n"))
        names = [l for l in self.answer if l.startswith("NAME")]
        self.assertTrue(names, "the file-name part of the gate found nothing: the stick artifacts keep their names")
        want_names = [l for l in self.want if l.startswith("NAME") and l.split("\t")[1] in tracked]    # an untracked file (the stick image) is on disk only
        self.assertEqual(self._off([l for l in self.answer if l.startswith("CONTENT")], [l for l in self.want if l.startswith("CONTENT")]), [])
        self.assertEqual(self._off(names, want_names), [])

    def test_plant_one_keep_list_line_removed_reds_the_diff(self):
        content = [l for l in self.want if l.startswith("CONTENT")]
        planted = content[:len(content) // 2] + content[len(content) // 2 + 1:]
        self.assertNotEqual(self._off([l for l in self.answer if l.startswith("CONTENT")], planted), [])

    def test_plant_a_stray_hit_in_the_answer_reds_the_diff(self):
        content = [l for l in self.answer if l.startswith("CONTENT")]
        stray = content + ["CONTENT\tsrc/awigos/kernel/stray.py:1\tUNEXPLAINED\tx = 1"]
        self.assertNotEqual(self._off(stray, [l for l in self.want if l.startswith("CONTENT")]), [])


class TestTheRebase(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rec = _record()
        if not _has_history(rebase_pin.REBASE_COMMIT):
            raise unittest.SkipTest("SKIP NO-GIT: REBASE_COMMIT is not in this checkout")

    def test_the_pin_is_the_commit_the_unit_recorded(self):
        self.assertEqual(rebase_pin.REBASE_COMMIT, self.rec["REBASE_COMMIT"])

    def test_its_src_and_tests_trees_are_the_hashes_the_scratch_rehearsal_recorded_twice(self):
        got = _git("rev-parse", rebase_pin.REBASE_COMMIT + ":src", rebase_pin.REBASE_COMMIT + ":tests").stdout.decode().split()
        self.assertEqual(got, [self.rec["SRC_TREE"], self.rec["TESTS_TREE"]])
        self.assertEqual(self.rec["RUN1_SRC_TREE"] + self.rec["RUN1_TESTS_TREE"], self.rec["RUN2_SRC_TREE"] + self.rec["RUN2_TESTS_TREE"])
        self.assertEqual(self.rec["RUN1_SRC_TREE"], self.rec["SRC_TREE"])
        self.assertEqual(self.rec["RUN1_TESTS_TREE"], self.rec["TESTS_TREE"])

    def test_it_holds_the_renamed_tree(self):
        self.assertTrue(holds_the_renamed_tree(rebase_pin.REBASE_COMMIT))

    def test_plant_the_last_commit_before_the_pass_does_not_hold_it_and_the_check_says_so(self):
        base = self.rec["BASE_COMMIT"]
        if not _has_history(base):
            self.skipTest("SKIP NO-GIT: the pre-pass commit is not in this checkout")
        self.assertFalse(holds_the_renamed_tree(base), "a base pin set to the last pre-transform commit must red the check")


if __name__ == "__main__":
    unittest.main()
