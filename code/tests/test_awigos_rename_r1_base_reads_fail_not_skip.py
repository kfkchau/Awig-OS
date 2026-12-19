# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: engine-tests · OS-architecture vocabulary
# (a test helper that reads a file as it stood at the commit a unit began from finds it under either folder layout, skips only
# when the commit itself is absent, and fails by name when the commit is present and the path is not). NON-GOAL: no offensive
# capability. Full declaration: SCOPE-STATEMENT.md.
"""AWIG-RENAME-R1 — THE BASE-COMMIT READS GO THROUGH THE ERA READER AND A MISSING PATH FAILS, NOT SKIPS. HOST ONLY: a scratch git
repository and a depth-1 clone of it built by this module, no lock, no guest, nothing booted. Plan:
planning/exec/AWIG-RENAME-R1-THE-BASE-COMMIT-READS-GO-THROUGH-THE-ERA-READER-AND-A-MISSING-PATH-FAILS-NOT-SKIPS.md.

WHAT IS CHECKED. `tests/era_base.py` has two functions. `commit_present(rev)` is True when the checkout holds the commit.
`base_text(rev, path)` reads the file through `era_pin.text_at`, so the flat spelling (src/body/x.c) and the packaged spelling
(src/awigos/body/x.c) both resolve at whichever layout the commit holds; it raises SkipTest("SKIP NO-GIT: ...") only when the commit
is absent, and AssertionError carrying git's own text when the commit is present and the path is absent under both layouts.

  A  the scratch repository (C1 flat, C2 packaged, C3 both, and a depth-1 clone holding only C3): the three outcomes
  B  a crafted module with the SAME guard shape as the thirteen (helper `_git_show`, `_GIT_OK`, `skipUnless`) run as its own process
     in the full repository and in the depth-1 clone: it READS, it FAILS by name, it SKIPS with the NO-GIT reason
  C  the thirteen modules carry the new guard and the new helper, and none keeps the old guard line or the old raw read
  D  PLANTS 1 to 4, each a mutated copy of era_base.py run against the same cases; every plant must red its case
"""
import os
import re
import shutil
import subprocess
import sys
import tempfile
import types
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import era_pin  # noqa: E402 -- tests/era_pin.py
import era_base  # noqa: E402 -- tests/era_base.py

ERA_BASE_FILE = os.path.join(HERE, "era_base.py")
THIRTEEN = (
    "test_c9_p3g0c_the_real_machines_own_answers", "test_c9_p3g0d_the_real_machines_disk_answers",
    "test_c9_p3g0e_the_real_machines_other_storage_answers", "test_c9_p3g0f_the_real_machines_msi_registers",
    "test_c9_p3g0g_the_real_machines_dmar_and_usb_legacy_status", "test_c9_p3m1_the_box_presents_the_controller_and_the_disk",
    "test_c9_p3m3_the_box_gives_the_disk_its_own_window", "test_c9_p3m4b_the_box_takes_a_message_with_no_wired_line",
    "test_c9_p3m4c_the_guest_is_served_its_apic_base_view", "test_c9_p3m4d1_switched_means_the_enable_took",
    "test_c9_p3m4d_a_device_is_switched_over_and_put_back", "test_c9_p3m4e_the_guest_is_shown_a_line_for_every_message", "test_o01b")
#: the ten that carry the module guard `_GIT_OK` (the other three read through a helper without one)
REBASED_GUARDS = ("test_c9_p3g0e_the_real_machines_other_storage_answers", "test_c9_p3g0f_the_real_machines_msi_registers")
GUARDED = tuple(m for m in THIRTEEN if m not in ("test_c9_p3m1_the_box_presents_the_controller_and_the_disk",
                                                 "test_c9_p3m3_the_box_gives_the_disk_its_own_window",
                                                 "test_c9_p3m4d1_switched_means_the_enable_took"))

K1 = "int kmain(void) { return 1; }\n"          # C1, flat layout
K2 = "int kmain(void) { return 2; }\n"          # C2, packaged layout
Y_FLAT, Y_PKG = "int y = 1; /* flat */\n", "int y = 2; /* packaged */\n"   # C3: one file in BOTH layouts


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
    for rel, text in files.items():
        full = os.path.join(repo, rel)
        os.makedirs(os.path.dirname(full), exist_ok=True)
        with open(full, "wb") as fh:
            fh.write(text.encode("utf-8"))
    _git(repo, "add", "-A")
    _git(repo, "commit", "-q", "-m", msg)
    return _git(repo, "rev-parse", "HEAD")


def build_scratch_repo(path):
    """C1 flat layout, C2 packaged layout, C3 adds a file present in BOTH layouts. Returns (c1, c2, c3)."""
    _git(path, "init", "-q")
    # AWIG-RENAME-BULK: the scratch repository is DELIBERATELY flat here (src/body/...); only live-tree paths take the packaged spelling.
    c1 = _commit(path, {"src/body/kmain.c": K1, "src/body/idt.c": "idt 1\n", "tests/t.py": "t = 1\n"}, [], "c1 flat layout")
    c2 = _commit(path, {"src/awigos/body/kmain.c": K2, "src/awigos/body/idt.c": "idt 2\n"},
                 ["src/body/kmain.c", "src/body/idt.c"], "c2 packaged layout")
    c3 = _commit(path, {"src/body/y.c": Y_FLAT, "src/awigos/body/y.c": Y_PKG}, [], "c3 both layouts of y.c")
    return c1, c2, c3


def _outcome(fn):
    try:
        return ("ok", fn())
    except unittest.SkipTest as e:
        return ("SkipTest", str(e))
    except AssertionError as e:
        return ("AssertionError", str(e))


def run_cases(mod, c1, c2, c3, shallow_repo, full_repo):
    """Every check, run against `mod` (the live era_base or a mutated copy). `era_pin.REPO` is rebound here to the full or the
    depth-1 repository for the cases that need it and restored. Returns the names of the cases that FAILED."""
    bad = []

    def case(name, fn):
        try:
            if fn() is False:
                bad.append(name)
        except Exception:                                          # noqa: BLE001 -- any failure is a red case
            bad.append(name)

    def eq(a, b):
        assert a == b, (a, b)

    def in_repo(repo, fn):
        era_pin.REPO = repo
        try:
            return fn()
        finally:
            era_pin.REPO = full_repo

    case("commit_present_true_for_a_held_commit", lambda: eq(mod.commit_present(c1), True))
    case("commit_present_false_for_an_unknown_commit", lambda: eq(mod.commit_present("0" * 40), False))
    case("commit_present_false_for_a_commit_the_shallow_clone_cut_off",
         lambda: eq(in_repo(shallow_repo, lambda: (mod.commit_present(c1), mod.commit_present(c3))), (False, True)))
    case("packaged_spelling_at_the_flat_commit_is_read", lambda: eq(mod.base_text(c1, "src/awigos/body/kmain.c"), K1))
    # AWIG-RENAME-BULK: the scratch repository is DELIBERATELY flat here (src/body/...); only live-tree paths take the packaged spelling.
    case("flat_spelling_at_the_packaged_commit_is_read", lambda: eq(mod.base_text(c2, "src/body/kmain.c"), K2))
    case("each_spelling_at_its_own_commit_is_read", lambda: eq((mod.base_text(c1, "src/body/kmain.c"), mod.base_text(c2, "src/awigos/body/kmain.c")), (K1, K2)))
    case("both_layouts_at_one_commit_the_given_spelling_wins",
         lambda: eq((mod.base_text(c3, "src/body/y.c"), mod.base_text(c3, "src/awigos/body/y.c")), (Y_FLAT, Y_PKG)))

    def absent_fails(rev, path):
        kind, text = _outcome(lambda: mod.base_text(rev, path))
        assert kind == "AssertionError", (kind, text)
        assert path in text and rev in text and "NO-GIT" not in text, text
        assert "fatal" in text or "does not exist" in text or "exists on disk" in text, text    # git's own text rides along
    case("a_path_absent_under_both_layouts_at_a_present_commit_fails_by_name", lambda: absent_fails(c1, "src/body/nope.c"))
    case("a_packaged_spelling_absent_under_both_layouts_at_a_present_commit_fails", lambda: absent_fails(c2, "src/awigos/body/nope.c"))
    case("an_unmapped_path_absent_at_a_present_commit_fails", lambda: absent_fails(c1, "tests/nope.py"))

    def commit_absent_skips():
        kind, text = in_repo(shallow_repo, lambda: _outcome(lambda: mod.base_text(c1, "src/awigos/body/kmain.c")))
        assert kind == "SkipTest" and text.startswith("SKIP NO-GIT") and c1 in text, (kind, text)
    case("a_commit_the_checkout_does_not_hold_skips_with_the_no_git_reason", commit_absent_skips)
    case("an_unknown_commit_skips_with_the_no_git_reason",
         lambda: eq(_outcome(lambda: mod.base_text("0" * 40, "src/body/kmain.c"))[0], "SkipTest"))
    return bad


def load_variant(mutate):
    """The live era_base.py with `mutate` applied to its text, executed as a fresh module (importing the live era_pin). Refuses a
    mutation that changes nothing, so a plant cannot pass by being a no-op."""
    with open(ERA_BASE_FILE, "rb") as fh:
        text = fh.read().decode("utf-8")
    changed = mutate(text)
    assert changed != text, "the plant changed nothing"
    mod = types.ModuleType("era_base_plant")
    mod.__file__ = ERA_BASE_FILE
    exec(compile(changed, ERA_BASE_FILE, "exec"), mod.__dict__)
    return mod


def _replace_once(text, old, new):
    assert text.count(old) == 1, (text.count(old), old)
    return text.replace(old, new)


class _Scratch(unittest.TestCase):
    """Builds the scratch repository and its depth-1 clone once and rebinds `era_pin.REPO` to the full one for the class."""

    @classmethod
    def setUpClass(cls):
        cls._saved_repo = era_pin.REPO
        cls.tmp = tempfile.mkdtemp(prefix="awigosr1-")
        cls.repo = os.path.join(cls.tmp, "full")
        os.makedirs(cls.repo)
        cls.c1, cls.c2, cls.c3 = build_scratch_repo(cls.repo)
        cls.shallow = os.path.join(cls.tmp, "shallow")
        _git(cls.tmp, "clone", "-q", "--depth", "1", "file://" + cls.repo, cls.shallow)
        era_pin.REPO = cls.repo

    @classmethod
    def tearDownClass(cls):
        era_pin.REPO = cls._saved_repo
        shutil.rmtree(cls.tmp, ignore_errors=True)

    def cases(self, mod):
        return run_cases(mod, self.c1, self.c2, self.c3, self.shallow, self.repo)


class A_TheThreeOutcomes(_Scratch):
    def test_the_scratch_repository_is_what_the_cases_assume(self):
        self.assertEqual(len({self.c1, self.c2, self.c3}), 3)
        self.assertEqual(era_pin.REPO, self.repo)
        # AWIG-RENAME-BULK: the scratch repository is DELIBERATELY flat here (src/body/...); only live-tree paths take the packaged spelling.
        self.assertEqual(era_pin._blob_at_base(self.c1, "src/body/kmain.c", "raise").decode(), K1)
        self.assertEqual(_outcome(lambda: era_pin._blob_at_base(self.c1, "src/awigos/body/kmain.c", "assert"))[0], "AssertionError")
        self.assertEqual(_outcome(lambda: era_pin._blob_at_base(self.c2, "src/body/kmain.c", "assert"))[0], "AssertionError")
        self.assertEqual(_git(self.shallow, "rev-list", "--count", "HEAD"), "1")          # the clone holds C3 only
        self.assertEqual(era_pin.REPO, self.repo)

    def test_the_whole_case_set_is_green_on_the_live_module(self):
        self.assertEqual(self.cases(era_base), [])

    def test_the_repository_binding_is_restored_after_the_cases(self):
        self.cases(era_base)
        self.assertEqual(era_pin.REPO, self.repo)

    def test_a_present_commit_with_an_absent_path_never_skips(self):
        with self.assertRaises(AssertionError) as cm:
            # AWIG-RENAME-BULK: the scratch repository is DELIBERATELY flat here (src/body/...); only live-tree paths take the packaged spelling.
            era_base.base_text(self.c1, "src/body/nope.c")
        self.assertNotIsInstance(cm.exception, unittest.SkipTest)
        self.assertIn("src/body/nope.c", str(cm.exception))



CRAFTED = '''import os, sys, unittest
sys.path.insert(0, os.environ["R1_TESTS"])
import era_pin
import era_base
era_pin.REPO = os.environ["R1_REPO"]
BASE_COMMIT = os.environ["R1_BASE"]


def _git_show(rel):
    return era_base.base_text(BASE_COMMIT, rel) if era_base.commit_present(BASE_COMMIT) else None


_GIT_OK = era_base.commit_present(BASE_COMMIT)


class Crafted(unittest.TestCase):
    @unittest.skipUnless(_GIT_OK, "SKIP NO-GIT: compares against the base commit")
    def test_a_the_packaged_spelling_at_the_old_commit_is_read(self):
        self.assertEqual(_git_show("src/awigos/body/kmain.c"), os.environ["R1_WANT"])

    @unittest.skipUnless(_GIT_OK, "SKIP NO-GIT: compares against the base commit")
    def test_b_a_path_absent_under_both_layouts_at_a_present_commit_fails(self):
        # AWIG-RENAME-BULK: the scratch repository is DELIBERATELY flat here (src/body/...); only live-tree paths take the packaged spelling.
        _git_show("src/body/nope.c")

    def test_c_in_test_skip_shape(self):
        base = _git_show("src/body/kmain.c")
        if base is None:
            self.skipTest("SKIP NO-GIT: the base commit is not in this checkout")
        self.assertEqual(base, os.environ["R1_WANT"])
'''


class B_ACraftedModuleOfTheThirteensShape(_Scratch):
    def _run(self, repo):
        d = tempfile.mkdtemp(prefix="crafted-", dir=self.tmp)
        with open(os.path.join(d, "test_crafted_r1.py"), "w", encoding="utf-8") as fh:
            fh.write(CRAFTED)
        env = dict(os.environ, R1_TESTS=HERE, R1_REPO=repo, R1_BASE=self.c1, R1_WANT=K1, PYTHONDONTWRITEBYTECODE="1")
        out = subprocess.run([sys.executable, "-m", "unittest", "-v", "test_crafted_r1"], cwd=d, env=env, capture_output=True)
        lines = out.stderr.decode("utf-8", "replace").splitlines()
        res = {}
        for ln in lines:
            m = re.match(r"(test_\w+) \(.*?\) \.\.\. (.*)$", ln)
            if m:
                res[m.group(1)] = m.group(2)
        return res, out.stderr.decode("utf-8", "replace")

    def test_in_the_full_repository_it_reads_it_fails_by_name_and_the_in_test_shape_reads(self):
        res, text = self._run(self.repo)
        self.assertEqual(res["test_a_the_packaged_spelling_at_the_old_commit_is_read"], "ok", text)
        self.assertEqual(res["test_b_a_path_absent_under_both_layouts_at_a_present_commit_fails"], "FAIL", text)
        self.assertEqual(res["test_c_in_test_skip_shape"], "ok", text)
        # AWIG-RENAME-BULK: the scratch repository is DELIBERATELY flat here (src/body/...); only live-tree paths take the packaged spelling.
        self.assertIn("src/body/nope.c", text)                    # the failure names the path

    def test_in_the_depth_one_clone_every_one_skips_with_the_no_git_reason(self):
        res, text = self._run(self.shallow)
        self.assertEqual(len(res), 3, text)
        for name, status in res.items():
            self.assertTrue(status.startswith("skipped 'SKIP NO-GIT"), (name, status))


class C_TheThirteenCarryTheNewGuardAndHelper(unittest.TestCase):
    def _src(self, name):
        with open(os.path.join(HERE, name + ".py"), encoding="utf-8") as fh:
            return fh.read()

    def test_each_of_the_thirteen_imports_era_base_and_calls_it(self):
        for name in THIRTEEN:
            src = self._src(name)
            self.assertEqual(len(re.findall(r"^import era_base\b", src, re.M)), 1, name)
            self.assertIn("era_base.base_text(", src, name)

    def test_the_ten_guards_ask_whether_the_commit_is_present_not_whether_one_path_reads(self):
        for name in GUARDED:
            src = self._src(name)
            accepted = ["_GIT_OK = era_base.commit_present(BASE_COMMIT)\n"]
            if name in REBASED_GUARDS:                       # AWIG-RENAME-BULK (BASE-PIN, ruled): these two compare with the rebase commit, so their guard asks whether THAT commit is present
                accepted.append("_GIT_OK = era_base.commit_present(REBASE)\n")
            self.assertEqual(sum(src.count(form) for form in accepted), 1, name)
            self.assertNotIn('_GIT_OK = _git_show("src/awigos/body/kmain.c") is not None', src, name)

    def test_none_keeps_the_old_raw_base_commit_read_in_its_helper(self):
        old = re.compile(r'subprocess\.run\(\["git", "-C", ROOT, "show", "%s:%s" % \(BASE_COMMIT, rel\)\]')
        old_vmx = '"show", "%s:src/awigos/body/vmx.c" % BASE_COMMIT'
        for name in THIRTEEN:
            src = self._src(name)
            self.assertIsNone(old.search(src), name)
            self.assertNotIn(old_vmx, src, name)

    def test_the_two_in_test_skips_became_the_same_call(self):
        m4b = self._src("test_c9_p3m4b_the_box_takes_a_message_with_no_wired_line")
        self.assertIn('era_base.base_text(HIST_COMMIT, "src/awigos/body/vmx.c")', m4b)       # AWIG-RENAME-BULK (BASE-PIN, ruled): the hybrid pin at p3m4b :281 reads the unit's old commit through HIST_COMMIT
        self.assertNotIn("the base commit is not in this checkout\")\n        body = lambda", m4b)
        m1 = self._src("test_c9_p3m1_the_box_presents_the_controller_and_the_disk")
        self.assertIn('era_base.base_text(rebase_pin.REBASE_COMMIT, "src/awigos/body/idt.c")', m1)       # AWIG-RENAME-BULK (BASE-PIN): p3m1's idt.c base read now names the rebase commit (its :998)
        self.assertNotIn("git cannot show the base commit's idt.c", m1)


class D_FourPlantsEachRedsItsCase(_Scratch):
    def test_the_unmutated_copy_is_green_so_a_red_below_is_the_plants(self):
        self.assertEqual(self.cases(load_variant(lambda t: t + "\n_PLANT_CONTROL = 1\n")), [])

    def test_plant_1_the_era_routing_removed_the_raw_read_back_reds_the_other_layout_cases(self):
        bad = self.cases(load_variant(lambda t: _replace_once(
            t, 'era_pin.text_at(rev, path, missing="assert")', 'era_pin._blob_at_base(rev, path, "assert").decode("utf-8")')))
        self.assertIn("packaged_spelling_at_the_flat_commit_is_read", bad)
        self.assertIn("flat_spelling_at_the_packaged_commit_is_read", bad)
        self.assertNotIn("each_spelling_at_its_own_commit_is_read", bad)           # the same-layout reads still resolve

    def test_plant_2_commit_present_always_true_reds_the_shallow_clone_cases(self):
        bad = self.cases(load_variant(lambda t: _replace_once(t, "    return out.returncode == 0\n", "    return True\n")))
        self.assertIn("commit_present_false_for_an_unknown_commit", bad)
        self.assertIn("commit_present_false_for_a_commit_the_shallow_clone_cut_off", bad)
        self.assertIn("a_commit_the_checkout_does_not_hold_skips_with_the_no_git_reason", bad)
        self.assertNotIn("packaged_spelling_at_the_flat_commit_is_read", bad)

    def test_plant_3_base_text_swallowing_a_miss_reds_the_fails_by_name_cases(self):
        bad = self.cases(load_variant(lambda t: _replace_once(
            t, '        raise AssertionError("the base commit %s is present but %s is absent at it under both layouts: %s" % (rev, path, e))\n',
            "        return None\n")))
        self.assertIn("a_path_absent_under_both_layouts_at_a_present_commit_fails_by_name", bad)
        self.assertIn("an_unmapped_path_absent_at_a_present_commit_fails", bad)
        self.assertNotIn("packaged_spelling_at_the_flat_commit_is_read", bad)

    def test_plant_4_the_old_skip_on_a_present_commit_with_an_absent_path_reds_the_same_cases(self):
        bad = self.cases(load_variant(lambda t: _replace_once(
            t, '        raise AssertionError("the base commit %s is present but %s is absent at it under both layouts: %s" % (rev, path, e))\n',
            '        raise unittest.SkipTest("SKIP NO-GIT: the base path is not in this checkout")\n')))
        self.assertIn("a_path_absent_under_both_layouts_at_a_present_commit_fails_by_name", bad)
        self.assertIn("a_packaged_spelling_absent_under_both_layouts_at_a_present_commit_fails", bad)
        self.assertNotIn("a_commit_the_checkout_does_not_hold_skips_with_the_no_git_reason", bad)   # the designed skip is untouched


if __name__ == "__main__":
    unittest.main()
