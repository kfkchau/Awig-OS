# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: engine-tests · OS-architecture vocabulary
# (the estate's one library that reads a repository path as it stood at a named commit finds the same file under
# either of two folder layouts). NON-GOAL: no offensive capability. Full declaration: SCOPE-STATEMENT.md.
"""AWIG-RENAME-U1 — THE ERA READS ACCEPT BOTH LAYOUTS. HOST ONLY: a scratch git repository built by this module,
no lock, no guest, nothing booted. Plan: planning/exec/AWIG-RENAME-U1-THE-ERA-READS-ACCEPT-BOTH-LAYOUTS.md.

WHAT IS CHECKED. `tests/era_pin.py` carries one marked block (tag AWIG-RENAME-U1). It keeps the base `blob_at` under
the name `_blob_at_base` and redefines `blob_at` to read the GIVEN path first, then the same file under the OTHER
layout (`src/<name>/rest` and `src/awigos/<name>/rest`, the seven names only), then, on a miss in both, the base
function once more with the caller's policy and the given path. `text_at` and `pack_at` reach it by global name.

  A  the scratch repository: C1 holds the flat layout, C2 the packaged layout, C3 holds a file in BOTH layouts
  B  a miss in both layouts reads exactly as the base function, under each of the three policies
  C  the real repository at the pin commit: every read returns the base function's bytes
  D  the block's shape and the base text outside it
  E  FIVE PLANTS, each a mutated copy of the live block run against the same cases; every plant must red its case
"""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import types
import unittest
from unittest import mock

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import era_pin  # noqa: E402 -- tests/era_pin.py

REAL_REPO = era_pin.REPO
ERA_PIN_FILE = os.path.join(HERE, "era_pin.py")
TAG = "AWIG-RENAME-U1"
#: the commit that holds src/kernel/boot.py, src/bridge/kernel_port.py and the pack in the flat layout (plan A2 (iii))
PIN = "ebe698e9c6eaf9d61ec3a543c9a1e6b6c12c926d"
#: the sha256 of tests/era_pin.py with every marked block excised (the constant four earlier tests pin); re-pinned for
#: the rename: the one line outside the blocks that changed is PACK_PATH (the old digest was 19ebf106bcdd82753d46b5eb34146ee31c04e909dd9458b376e0271a4236eb87)
OLD_ERA_PIN_SHA = "2d0b732f2e5c1ca9b647d4ce1698c4d8a5f8c1f3d5a5dd16e0b7bc4b5eb7fd78"
#: the single line of the pre-unit era_pin.py text that the rename rewrote (outside both blocks), flat spelling -> packaged
_PACK_PATH_FLAT = b'PACK_PATH = "src/founding/founding-pack.json"'
_PACK_PATH_PACKAGED = b'PACK_PATH = "src/awigos/founding/founding-pack.json"'
POLICIES = ("raise", "skip", "assert")
#: the pack's FLAT spelling: the only one the pin commit holds, so the base read at the pin names it (era_pin.PACK_PATH is the packaged one)
PACK_PATH_FLAT = "src/founding/founding-pack.json"

K1 = b"kernel = 1\r\nprint('c1')\r\n"                     # C1, flat layout, WITH carriage returns
K2 = b"kernel = 2\nprint('c2')\n"                          # C2, packaged layout, bytes differ from C1
P1 = b'{"founding_version": "1.0.0"}\n'
P2 = b'{"founding_version": "2.0.0"}\n'
T1, T2 = b"t = 1\n", b"t = 2\n"
O1, O2 = b"other = 1\n", b"other = 2\n"
Y_FLAT, Y_PKG = b"y = 'flat'\n", b"y = 'packaged'\n"       # C3: the same file in BOTH layouts, different bytes


def _git(repo, *args):
    env = dict(os.environ, GIT_AUTHOR_NAME="t", GIT_AUTHOR_EMAIL="t@example.invalid", GIT_COMMITTER_NAME="t",
               GIT_COMMITTER_EMAIL="t@example.invalid", GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1")
    out = subprocess.run(["git", "-c", "core.autocrlf=false", "-c", "commit.gpgsign=false", "-C", repo] + list(args),
                         capture_output=True, env=env)
    assert out.returncode == 0, (args, out.stderr.decode("utf-8", "replace"))
    return out.stdout.decode("utf-8").strip()


def _commit(repo, files, remove, msg):
    for rel in remove:
        os.remove(os.path.join(repo, rel))
    for rel, data in files.items():
        full = os.path.join(repo, rel)
        os.makedirs(os.path.dirname(full), exist_ok=True)
        with open(full, "wb") as fh:
            fh.write(data)
    _git(repo, "add", "-A")
    _git(repo, "commit", "-q", "-m", msg)
    return _git(repo, "rev-parse", "HEAD")


def build_scratch_repo(path):
    """C1 flat, C2 packaged, C3 both layouts of one file. Returns (c1, c2, c3)."""
    _git(path, "init", "-q")
    c1 = _commit(path, {"src/kernel/x.py": K1, "src/founding/founding-pack.json": P1, "tests/t.py": T1,
                        "src/other/x.py": O1}, [], "c1 flat layout")
    c2 = _commit(path, {"src/awigos/kernel/x.py": K2, "src/awigos/founding/founding-pack.json": P2,
                        "src/awigos/other/x.py": O2, "tests/t.py": T2},
                 ["src/kernel/x.py", "src/founding/founding-pack.json", "src/other/x.py"], "c2 packaged layout")
    c3 = _commit(path, {"src/kernel/y.py": Y_FLAT, "src/awigos/kernel/y.py": Y_PKG}, [], "c3 both layouts of y.py")
    return c1, c2, c3


def _outcome(fn):
    """What a call does, as a comparable value: its result, or the exception's type and every field a caller can read."""
    try:
        return ("ok", fn())
    except subprocess.CalledProcessError as e:
        return ("CalledProcessError", e.returncode, tuple(e.cmd), e.output, e.stderr)
    except unittest.SkipTest as e:
        return ("SkipTest", str(e))
    except AssertionError as e:
        return ("AssertionError", str(e))
    except ValueError as e:
        return ("ValueError", str(e))


def run_cases(mod, c1, c2, c3):
    """Every check on the scratch repository, run against `mod` (the live module or a mutated copy of it). Returns
    the names of the cases that FAILED. `mod.REPO` must already point at the scratch repository."""
    bad = []

    def case(name, fn):
        try:
            if fn() is False:
                bad.append(name)
        except Exception:                                          # noqa: BLE001 -- any failure is a red case
            bad.append(name)

    def eq(a, b):
        assert a == b, (a, b)

    case("new_at_old", lambda: eq(mod.blob_at(c1, "src/awigos/kernel/x.py"), K1))
    case("old_at_new", lambda: eq(mod.blob_at(c2, "src/kernel/x.py"), K2))
    case("own_spelling_old", lambda: eq(mod.blob_at(c1, "src/kernel/x.py"), K1))
    case("own_spelling_new", lambda: eq(mod.blob_at(c2, "src/awigos/kernel/x.py"), K2))
    case("text_keeps_carriage_returns", lambda: eq(mod.text_at(c1, "src/awigos/kernel/x.py"), K1.decode("utf-8")))
    case("pack_at_both_commits", lambda: eq((mod.pack_at(c1)["founding_version"], mod.pack_at(c2)["founding_version"]),
                                            ("1.0.0", "2.0.0")))
    case("outside_paths_resolve_as_today", lambda: eq((mod.blob_at(c1, "tests/t.py"), mod.blob_at(c2, "tests/t.py")),
                                                      (T1, T2)))

    def must_miss(rev, path):
        assert _outcome(lambda: mod.blob_at(rev, path))[0] == "CalledProcessError", (rev, path)
    case("not_mapped_packaged_other", lambda: must_miss(c1, "src/awigos/other/x.py"))   # c1 holds src/other/x.py only
    case("not_mapped_flat_other", lambda: must_miss(c2, "src/other/x.py"))              # c2 holds src/awigos/other/x.py only
    case("both_layouts_given_spelling_wins", lambda: eq((mod.blob_at(c3, "src/kernel/y.py"),
                                                         mod.blob_at(c3, "src/awigos/kernel/y.py")), (Y_FLAT, Y_PKG)))
    for policy in POLICIES:
        for label, rev, path in (("mapped_flat", c1, "src/kernel/nope.py"), ("mapped_packaged", c2, "src/awigos/kernel/nope.py"),
                                 ("unmapped", c1, "tests/nope.py"), ("bad_rev", "0" * 40, "src/kernel/x.py")):
            case("miss_in_both_%s_%s" % (policy, label),
                 lambda rev=rev, path=path, policy=policy: eq(_outcome(lambda: mod.blob_at(rev, path, missing=policy)),
                                                              _outcome(lambda: mod._blob_at_base(rev, path, policy))))
    return bad


class _Scratch(unittest.TestCase):
    """Builds the scratch repository once and rebinds `era_pin.REPO` to it for the class, restoring it after."""

    @classmethod
    def setUpClass(cls):
        cls._saved_repo = era_pin.REPO
        cls.tmp = tempfile.mkdtemp(prefix="awigosu1-")
        cls.repo = os.path.join(cls.tmp, "r")
        os.makedirs(cls.repo)
        cls.c1, cls.c2, cls.c3 = build_scratch_repo(cls.repo)
        era_pin.REPO = cls.repo

    @classmethod
    def tearDownClass(cls):
        era_pin.REPO = cls._saved_repo
        shutil.rmtree(cls.tmp, ignore_errors=True)


class A_TheScratchRepository(_Scratch):
    def test_the_scratch_repository_is_what_the_cases_assume(self):
        self.assertEqual(len({self.c1, self.c2, self.c3}), 3)
        self.assertIn(b"\r", K1)
        self.assertNotEqual(K1, K2)
        self.assertEqual(era_pin.REPO, self.repo)
        # c1 holds only the flat spelling, c2 only the packaged one, c3 both of y.py: read with the BASE function
        self.assertEqual(era_pin._blob_at_base(self.c1, "src/kernel/x.py", "raise"), K1)
        self.assertEqual(_outcome(lambda: era_pin._blob_at_base(self.c1, "src/awigos/kernel/x.py", "raise"))[0], "CalledProcessError")
        self.assertEqual(_outcome(lambda: era_pin._blob_at_base(self.c2, "src/kernel/x.py", "raise"))[0], "CalledProcessError")
        self.assertEqual((era_pin._blob_at_base(self.c3, "src/kernel/y.py", "raise"),
                          era_pin._blob_at_base(self.c3, "src/awigos/kernel/y.py", "raise")), (Y_FLAT, Y_PKG))

    def test_the_new_spelling_at_the_flat_commit_returns_that_commits_bytes(self):
        self.assertEqual(era_pin.blob_at(self.c1, "src/awigos/kernel/x.py"), K1)

    def test_the_old_spelling_at_the_packaged_commit_returns_that_commits_bytes(self):
        self.assertEqual(era_pin.blob_at(self.c2, "src/kernel/x.py"), K2)

    def test_each_spelling_at_its_own_commit_returns_that_commits_bytes(self):
        self.assertEqual(era_pin.blob_at(self.c1, "src/kernel/x.py"), K1)
        self.assertEqual(era_pin.blob_at(self.c2, "src/awigos/kernel/x.py"), K2)

    def test_text_at_and_pack_at_find_the_file_at_both_commits(self):
        self.assertEqual(era_pin.text_at(self.c1, "src/awigos/kernel/x.py"), K1.decode("utf-8"))
        self.assertIn("\r", era_pin.text_at(self.c1, "src/kernel/x.py"))
        self.assertEqual(era_pin.pack_at(self.c1)["founding_version"], "1.0.0")
        self.assertEqual(era_pin.pack_at(self.c2)["founding_version"], "2.0.0")

    def test_a_path_under_neither_layout_resolves_as_today_and_is_never_mapped(self):
        self.assertEqual((era_pin.blob_at(self.c1, "tests/t.py"), era_pin.blob_at(self.c2, "tests/t.py")), (T1, T2))
        self.assertEqual(_outcome(lambda: era_pin.blob_at(self.c1, "src/awigos/other/x.py"))[0], "CalledProcessError")
        self.assertEqual(_outcome(lambda: era_pin.blob_at(self.c2, "src/other/x.py"))[0], "CalledProcessError")
        self.assertEqual(era_pin.blob_at(self.c1, "src/other/x.py"), O1)
        self.assertEqual(era_pin.blob_at(self.c2, "src/awigos/other/x.py"), O2)

    def test_a_file_in_both_layouts_of_one_commit_returns_the_given_spellings_bytes(self):
        self.assertEqual(era_pin.blob_at(self.c3, "src/kernel/y.py"), Y_FLAT)
        self.assertEqual(era_pin.blob_at(self.c3, "src/awigos/kernel/y.py"), Y_PKG)

    def test_the_whole_case_set_is_green_on_the_live_block(self):
        self.assertEqual(run_cases(era_pin, self.c1, self.c2, self.c3), [])

    def test_a_resolving_path_is_read_once_a_miss_in_both_is_read_three_times(self):
        real_run = subprocess.run
        calls = []

        def counting(argv, *a, **k):
            if isinstance(argv, list) and argv[:2] == ["git", "show"]:
                calls.append(argv[2])
            return real_run(argv, *a, **k)
        with mock.patch.object(subprocess, "run", counting):
            era_pin.blob_at(self.c1, "src/kernel/x.py")
            once = list(calls)
            del calls[:]
            era_pin.blob_at(self.c1, "tests/t.py")
            outside = list(calls)
            del calls[:]
            era_pin.blob_at(self.c1, "src/awigos/kernel/x.py")
            fallback = list(calls)
            del calls[:]
            _outcome(lambda: era_pin.blob_at(self.c1, "src/kernel/nope.py", missing="skip"))
            miss = list(calls)
        self.assertEqual(once, ["%s:src/kernel/x.py" % self.c1])
        self.assertEqual(outside, ["%s:tests/t.py" % self.c1])
        self.assertEqual(fallback, ["%s:src/awigos/kernel/x.py" % self.c1, "%s:src/kernel/x.py" % self.c1])
        self.assertEqual(miss, ["%s:src/kernel/nope.py" % self.c1, "%s:src/awigos/kernel/nope.py" % self.c1,
                                "%s:src/kernel/nope.py" % self.c1])


class B_AMissInBothLayoutsReadsAsTheBaseFunctionReads(_Scratch):
    def test_each_policy_gives_the_base_functions_exception_and_text(self):
        for policy in POLICIES:
            for rev, path in ((self.c1, "src/kernel/nope.py"), (self.c2, "src/awigos/kernel/nope.py"),
                              (self.c1, "tests/nope.py"), ("0" * 40, "src/kernel/x.py")):
                got = _outcome(lambda: era_pin.blob_at(rev, path, missing=policy))
                want = _outcome(lambda: era_pin._blob_at_base(rev, path, policy))
                self.assertEqual(got, want, (policy, path))
                self.assertNotEqual(got[0], "ok", (policy, path))
        # the three kinds are distinct, so the comparison above can tell a swapped policy from a kept one
        kinds = {_outcome(lambda p=p: era_pin.blob_at(self.c1, "src/kernel/nope.py", missing=p))[0] for p in POLICIES}
        self.assertEqual(kinds, {"CalledProcessError", "SkipTest", "AssertionError"})

    def test_the_message_names_the_given_path_not_the_other_layouts(self):
        got = _outcome(lambda: era_pin.blob_at(self.c1, "src/awigos/kernel/nope.py", missing="assert"))
        self.assertEqual(got[0], "AssertionError")
        self.assertIn("src/awigos/kernel/nope.py at %s does not resolve" % self.c1, got[1])

    def test_a_policy_the_base_refuses_is_refused_with_the_base_text_even_for_a_resolving_path(self):
        for path in ("src/kernel/x.py", "src/awigos/kernel/x.py", "tests/t.py", "src/kernel/nope.py"):
            got = _outcome(lambda: era_pin.blob_at(self.c1, path, missing="bogus"))
            self.assertEqual(got, _outcome(lambda: era_pin._blob_at_base(self.c1, path, "bogus")))
            self.assertEqual(got[0], "ValueError")


class C_TheRealRepositoryAtThePin(unittest.TestCase):
    PATHS = ("src/kernel/boot.py", "src/bridge/kernel_port.py", PACK_PATH_FLAT)

    def _base(self, path):
        return era_pin._blob_at_base(PIN, path, "skip")                 # a clone without the pin skips, not reds

    def test_blob_at_text_at_and_pack_at_equal_the_base_functions_at_the_pin(self):
        self.assertEqual(era_pin.REPO, REAL_REPO)
        for path in self.PATHS:
            base = self._base(path)
            self.assertTrue(len(base) > 100, path)
            self.assertEqual(era_pin.blob_at(PIN, path), base, path)
            self.assertEqual(era_pin.blob_at(PIN, path, missing="assert"), base, path)
            self.assertEqual(era_pin.text_at(PIN, path), base.decode("utf-8"), path)
        self.assertEqual(era_pin.pack_at(PIN), json.loads(self._base(PACK_PATH_FLAT).decode("utf-8")))

    def test_the_packaged_spelling_of_a_pinned_flat_file_returns_the_same_bytes(self):
        for path in self.PATHS:
            base = self._base(path)
            packaged = "src/awigos/" + path[len("src/"):]
            self.assertEqual(era_pin.blob_at(PIN, packaged), base, packaged)

    def test_a_miss_in_both_layouts_on_the_real_repository_reads_as_the_base_reads(self):
        self._base("src/kernel/boot.py")
        for policy in POLICIES:
            for path in ("src/kernel/no_such_file_u1.py", "src/awigos/kernel/no_such_file_u1.py"):
                self.assertEqual(_outcome(lambda: era_pin.blob_at(PIN, path, missing=policy)),
                                 _outcome(lambda: era_pin._blob_at_base(PIN, path, policy)), (policy, path))


class D_TheBlockAndTheBaseTextOutsideIt(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with open(ERA_PIN_FILE, "rb") as fh:
            cls.text = fh.read().decode("utf-8")

    def test_one_marked_block_after_the_earlier_one_and_nothing_else_added(self):
        lines = self.text.splitlines()
        begins = [i for i, l in enumerate(lines) if l.startswith("# ---- %s BEGIN" % TAG)]
        ends = [i for i, l in enumerate(lines) if l == "# ---- %s END" % TAG]
        self.assertEqual((len(begins), len(ends)), (1, 1))
        self.assertLess(begins[0], ends[0])
        self.assertGreater(begins[0], lines.index("# ---- C9-P9a END"))
        self.assertEqual(ends[0], len(lines) - 1, "the block is the end of the file")
        self.assertTrue(self.text.endswith("# ---- %s END\n" % TAG))

    def test_the_base_text_outside_both_blocks_is_the_pre_unit_text_of_the_whole_file(self):
        outside = era_pin.excise_marked(self.text, TAG, expected=1)
        both = era_pin.excise_marked(outside, "C9-P9a", expected=1)
        import hashlib
        self.assertEqual(hashlib.sha256(both.encode("utf-8")).hexdigest(), OLD_ERA_PIN_SHA)
        pre_unit = era_pin._blob_at_base("15b469bb6", "tests/era_pin.py", "skip")
        self.assertEqual(pre_unit.count(_PACK_PATH_FLAT), 1)
        self.assertEqual(both.encode("utf-8"), pre_unit.replace(_PACK_PATH_FLAT, _PACK_PATH_PACKAGED))

    def test_the_block_defines_exactly_the_four_names_and_spawns_nothing(self):
        import ast
        block = self.text[self.text.index("# ---- %s BEGIN" % TAG):]
        tree = ast.parse(block)
        names = []
        for node in tree.body:
            if isinstance(node, (ast.FunctionDef,)):
                names.append(node.name)
            elif isinstance(node, ast.Assign):
                names.extend(t.id for t in node.targets)
        self.assertEqual(names, ["_FLAT_NAMES", "_other_layout", "_blob_at_base", "blob_at"])
        self.assertEqual(era_pin._FLAT_NAMES, ("body", "bridge", "founding", "hosting", "kernel", "observe", "subsystems"))
        # the block holds no git spawn of its own: the home still holds exactly one blob-read site (test_ep28z)
        for node in ast.walk(tree):
            if isinstance(node, ast.Attribute) and node.attr in ("run", "check_output", "Popen", "call", "check_call"):
                self.fail("the block spawns a process: line %d" % node.lineno)
        self.assertNotIn("C9-P9b", block)

    def test_the_tag_is_read_exactly_and_never_as_a_prefix_of_a_longer_tag(self):
        text = ("pre\n# ---- AWIG-RENAME-U1B BEGIN\nkeep\n# ---- AWIG-RENAME-U1B END\n"
                "# ---- AWIG-RENAME-U1 BEGIN (x)\ngone\n# ---- AWIG-RENAME-U1 END\npost\n")
        self.assertEqual(era_pin.excise_marked(text, TAG, expected=1),
                         "pre\n# ---- AWIG-RENAME-U1B BEGIN\nkeep\n# ---- AWIG-RENAME-U1B END\npost\n")

    def test_the_other_layout_table(self):
        f = era_pin._other_layout
        for name in era_pin._FLAT_NAMES:
            self.assertEqual(f("src/%s/a/b.py" % name), "src/awigos/%s/a/b.py" % name)
            self.assertEqual(f("src/awigos/%s/a/b.py" % name), "src/%s/a/b.py" % name)
        for path in ("tests/t.py", "planning/x.md", "src/other/x.py", "src/awigos/other/x.py", "src/kernelx/a.py",
                     "src/awigos/kernelx/a.py", "src/kernel", "src/kernel/", "src/awigos/kernel", "src/awigos/kernel/",
                     "src", "src/", "", "Src/kernel/a.py", "src/Kernel/a.py", "x/src/kernel/a.py",
                     "src/awigos/awigos/kernel/a.py", None, 7):
            self.assertIsNone(f(path), repr(path))
        self.assertEqual(f(f("src/kernel/a.py")), "src/kernel/a.py")

    def test_text_at_and_pack_at_reach_blob_at_through_the_module_global(self):
        calls = []
        original = era_pin.blob_at
        era_pin.blob_at = lambda rev, path, missing="raise": (calls.append((rev, path, missing)), b'{"v": 1}')[1]
        try:
            self.assertEqual(era_pin.text_at("R", "p", missing="skip"), '{"v": 1}')
            self.assertEqual(era_pin.pack_at("R", missing="assert"), {"v": 1})
        finally:
            era_pin.blob_at = original
        self.assertEqual(calls, [("R", "p", "skip"), ("R", era_pin.PACK_PATH, "assert")])
        self.assertIs(era_pin.blob_at, original)

    def test_the_four_hash_pins_and_the_block_test_excise_this_tag_as_well(self):
        for name in ("test_ep36", "test_ep39", "test_ep41b", "test_ep43"):
            with open(os.path.join(HERE, name + ".py"), encoding="utf-8") as fh:
                src = fh.read()
            self.assertEqual(src.count('"%s", expected=1' % TAG), 1, name)
            self.assertEqual(src.count(OLD_ERA_PIN_SHA), 1, name)
            self.assertIn('excise_marked(fh.read().decode("utf-8"), "C9-P9a", expected=1)', src, name)


def load_variant(mutate, repo):
    """The live era_pin.py with `mutate` applied to the text of THIS UNIT'S BLOCK only, executed as a fresh module
    whose REPO is `repo`. Refuses a mutation that changes nothing, so a plant cannot pass by being a no-op."""
    with open(ERA_PIN_FILE, "rb") as fh:
        text = fh.read().decode("utf-8")
    cut = text.index("# ---- %s BEGIN" % TAG)
    head, block = text[:cut], text[cut:]
    changed = mutate(block)
    assert changed != block, "the plant changed nothing"
    mod = types.ModuleType("era_pin_plant")
    mod.__file__ = ERA_PIN_FILE
    exec(compile(head + changed, ERA_PIN_FILE, "exec"), mod.__dict__)
    mod.REPO = repo
    return mod


def _replace_once(block, old, new):
    assert block.count(old) == 1, (block.count(old), old)
    return block.replace(old, new)


FALLBACK_TRY = '''    try:
        return _blob_at_base(rev, other, "raise")
    except subprocess.CalledProcessError:
        pass
'''


class E_FivePlantsEachRedsItsCase(_Scratch):
    def _plant(self, mutate):
        return run_cases(load_variant(mutate, self.repo), self.c1, self.c2, self.c3)

    def test_the_unmutated_copy_is_green_so_a_red_below_is_the_plants(self):
        mod = load_variant(lambda b: b + "\n_PLANT_CONTROL = 1\n", self.repo)
        self.assertEqual(run_cases(mod, self.c1, self.c2, self.c3), [])

    def test_plant_1_the_fallback_removed_reds_the_new_at_old_and_old_at_new_cases(self):
        bad = self._plant(lambda b: _replace_once(b, FALLBACK_TRY, ""))
        self.assertIn("new_at_old", bad)
        self.assertIn("old_at_new", bad)
        self.assertNotIn("own_spelling_old", bad)
        self.assertNotIn("own_spelling_new", bad)

    def test_plant_2_one_direction_only_old_to_new_reds_the_new_at_old_case(self):
        bad = self._plant(lambda b: _replace_once(b, 'if len(parts) >= 4 and parts[0] == "src" and parts[1] == "awigos"',
                                                  'if False and len(parts) >= 4 and parts[0] == "src" and parts[1] == "awigos"'))
        self.assertIn("new_at_old", bad)
        self.assertNotIn("old_at_new", bad)

    def test_plant_3_a_swallowed_miss_reds_every_miss_in_both_case(self):
        bad = self._plant(lambda b: _replace_once(b, "        pass\n    return _blob_at_base(rev, path, missing)\n",
                                                  "        pass\n    return b''\n"))
        mapped = [n for n in bad if n.startswith("miss_in_both_") and n.endswith(("mapped_flat", "mapped_packaged"))]
        self.assertEqual(len(mapped), 3 * 2, bad)                         # three policies, both mapped spellings
        self.assertNotIn("new_at_old", bad)                               # the resolving cases are untouched

    def test_plant_4_the_other_layout_tried_first_reds_the_both_layouts_case(self):
        def swap(b):
            b = _replace_once(b, 'return _blob_at_base(rev, path, "raise")', 'return _blob_at_base(rev, \x00, "raise")')
            b = _replace_once(b, 'return _blob_at_base(rev, other, "raise")', 'return _blob_at_base(rev, path, "raise")')
            return b.replace("\x00", "other")
        bad = self._plant(swap)
        self.assertIn("both_layouts_given_spelling_wins", bad)
        self.assertNotIn("new_at_old", bad)

    def test_plant_5_the_seven_names_widened_to_any_word_reds_the_outside_path_cases(self):
        widen = 'class _Any(tuple):\n    def __contains__(self, item):\n        return True\n\n\n_FLAT_NAMES = _Any()\n'
        start = 'FLAT_NAMES = ("body", "bridge", "founding", "hosting", "kernel", "observe", "subsystems")\n'
        bad = self._plant(lambda b: _replace_once(b, "_" + start, widen))
        self.assertIn("not_mapped_packaged_other", bad)
        self.assertIn("not_mapped_flat_other", bad)
        self.assertNotIn("new_at_old", bad)


if __name__ == "__main__":
    unittest.main()
