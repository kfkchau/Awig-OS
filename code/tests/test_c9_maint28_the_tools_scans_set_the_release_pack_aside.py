# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: engine-tests · OS-architecture
# vocabulary (two existing tests each walk src, tests and tools and judge the files they find; since a published snapshot of src and tests was
# placed under tools/probe/ each found the snapshot's copies; this module holds the two walks to setting that folder aside by name and by
# relative path, and to still finding a copy of an offender anywhere else). NON-GOAL: no offensive capability. Full declaration: SCOPE-STATEMENT.md.
"""C9-MAINT-28 — THE TWO SCANS OVER tools/ SET ASIDE THE RELEASE PACK'S COPIES
(planning/exec/C9-MAINT-28-THE-TWO-SCANS-OVER-TOOLS-SET-ASIDE-THE-RELEASE-PACKS-COPIES.md, plan sha256
7544526e3a23089f6e935cb3c930981ed75d50ed7711fa464b6d61475a1e7609).

HOST ONLY. No boot, no guest, no ssh, no qemu, no src, no tool. The two walks are the ones in two existing test modules:
`_scan_literal_non_system_invokers` of tests/test_c9_maint6_write_activity_is_the_systems_pen.py (a literal non-SYSTEM invoker of WRITE-ACTIVITY under
src, tests and tools) and `TestA0TheReach._grep_hits` of tests/test_c8_p19b_fingerprint_ii_a.py (the record-row header magic under tests and tools).
Each is driven on a SCRATCH tree in a temporary folder (the module-level ROOT of the module under test is patched to it and restored); the real tree is
only READ, and the release-pack folder is never written. Every expected value is written by hand (rule 16), every plant was run once on the real walk
before it was written down (planning/evidence/C9-MAINT-28-.../A2-plants.txt), and the OLD walk is not a second copy of the text: it is the LIVE walk's own
source re-cut with the prune term removed (the term is asserted to occur exactly once, so a plant cannot silently be a no-op).

  T1  the two constants are one string and each live walk names its constant; the old walk is the live walk minus the one prune term.
  T2  controls: a clean scratch tree finds nothing; a copy of an offender directly under tools/ is found by each walk.
  T3  a copy under tools/probe/release-pack-round-9/code/... is set aside by each live walk and found by each old walk (the cure is what sets it aside).
  T4  a copy anywhere else is still found by each live walk: tools/probe/other/, tools/ directly, tools/release-pack-round-9/ (the pack name not under
      probe), tools/probe/other/release-pack-round-9/ (the pack name not directly under probe), tests/.
  T5  a cure too wide (the whole of tools/probe set aside) loses the T4 copies under tools/probe/other/: the T4 check can fail.
  T6  a later round's folder (round-10, round-123) is set aside by the same constant.
  T7  the real tree: no live hit lies under the release-pack folder, and while that folder is present the old walks find offenders there.
"""
import inspect
import os
import shutil
import sys
import tempfile
import textwrap
import unittest
from unittest import mock

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import test_c9_maint6_write_activity_is_the_systems_pen as M6  # noqa: E402
import test_c8_p19b_fingerprint_ii_a as FP  # noqa: E402

PREFIX = "tools/probe/release-pack-"
PACK_FOLDER = os.path.join(REPO, "tools", "probe", "release-pack-round-6")

# the one offender each walk looks for, written by hand
OFFENDER_M6 = 'x.execute("WRITE-ACTIVITY", "owner", {})\n'          # a literal non-SYSTEM invoker of the op
# the record-row header magic literal, ASSEMBLED AT RUNTIME and never written whole: spelled whole it would be found in THIS file by the very walk
# this module drives (a searcher firing on itself), and that walk's own census would then name this file as an offender
OFFENDER_FP = "MAGIC = 0x5245" + "434B\n"
NAME = "offender_copy.py"

# the prune term each live walk carries, as it stands in the two modules (asserted to occur once in the live source)
TERM_M6 = ' and not os.path.relpath(os.path.join(dp, d), ROOT).replace(os.sep, "/").startswith(_RELEASE_PACK_PREFIX)]'
TERM_FP = ' and not os.path.relpath(os.path.join(dirpath, d), ROOT).replace(os.sep, "/").startswith(cls._RELEASE_PACK_PREFIX)]'

_FP_FUNC = FP.TestA0TheReach.__dict__["_grep_hits"].__func__


class _FakeCls:
    """The `cls` of the re-cut fingerprint walk: its constant and its own file name, nothing else."""
    _MAGIC_LITERALS = FP.TestA0TheReach._MAGIC_LITERALS
    _SELF_NAME = FP.TestA0TheReach._SELF_NAME

    def __init__(self, prefix):
        self._RELEASE_PACK_PREFIX = prefix


def _recut_m6(drop_term=True, prefix=None):
    src = textwrap.dedent(inspect.getsource(M6._scan_literal_non_system_invokers))
    assert src.count(TERM_M6) == 1, "the prune term of the maint6 walk is not found exactly once"
    ns = dict(M6.__dict__)
    if prefix is not None:
        ns["_RELEASE_PACK_PREFIX"] = prefix
    exec(src.replace(TERM_M6, "]") if drop_term else src, ns)
    return ns


def _recut_fp():
    src = textwrap.dedent(inspect.getsource(_FP_FUNC))
    assert src.count(TERM_FP) == 1, "the prune term of the fingerprint walk is not found exactly once"
    ns = dict(FP.__dict__)
    exec(src.replace(TERM_FP, "]").replace("@classmethod\n", ""), ns)
    return ns


class _Scratch(unittest.TestCase):
    """A scratch tree with the three roots the walks read, one offender copy placed at `rel` (or none)."""

    def setUp(self):
        self.d = tempfile.mkdtemp(prefix="maint28-")
        self.addCleanup(shutil.rmtree, self.d, True)
        for top in ("src", "tests", "tools"):
            os.makedirs(os.path.join(self.d, top))

    def place(self, rel, text):
        p = os.path.join(self.d, rel)
        os.makedirs(os.path.dirname(p), exist_ok=True)
        with open(p, "w", encoding="utf-8") as fh:
            fh.write(text)

    # the four walks, each run on the scratch tree. Each returns the list or set of hits (empty when none).
    def live_m6(self):
        with mock.patch.object(M6, "ROOT", self.d):
            return M6._scan_literal_non_system_invokers()

    def live_fp(self):
        with mock.patch.object(FP, "ROOT", self.d):
            return FP.TestA0TheReach._grep_hits()

    def old_m6(self):
        ns = _recut_m6()
        ns["ROOT"] = self.d
        return ns["_scan_literal_non_system_invokers"]()

    def old_fp(self):
        ns = _recut_fp()
        ns["ROOT"] = self.d
        return ns["_grep_hits"](FP.TestA0TheReach)

    def wide_m6(self):
        ns = _recut_m6(drop_term=False, prefix="tools/probe")
        ns["ROOT"] = self.d
        return ns["_scan_literal_non_system_invokers"]()

    def wide_fp(self):
        src = textwrap.dedent(inspect.getsource(_FP_FUNC))
        ns = dict(FP.__dict__)
        exec(src.replace("@classmethod\n", ""), ns)
        ns["ROOT"] = self.d
        return ns["_grep_hits"](_FakeCls("tools/probe"))

    def clear_tree(self):
        for top in ("src", "tests", "tools"):
            shutil.rmtree(os.path.join(self.d, top))
            os.makedirs(os.path.join(self.d, top))

    # run one placement through one named walk pair and return (m6 hits, fp hits)
    def run_pair(self, rel, m6_walk, fp_walk):
        self.place(rel, OFFENDER_M6)
        a = m6_walk()
        self.clear_tree()
        self.place(rel, OFFENDER_FP)
        b = fp_walk()
        return a, b


class T1TheConstantAndTheRecut(unittest.TestCase):
    def test_the_two_constants_are_one_string_and_each_live_walk_names_its_constant(self):
        self.assertEqual(M6._RELEASE_PACK_PREFIX, PREFIX)
        self.assertEqual(FP.TestA0TheReach._RELEASE_PACK_PREFIX, PREFIX)
        self.assertIn("_RELEASE_PACK_PREFIX", inspect.getsource(M6._scan_literal_non_system_invokers))
        self.assertIn("_RELEASE_PACK_PREFIX", inspect.getsource(_FP_FUNC))

    def test_the_old_walk_is_the_live_walk_minus_the_one_prune_term(self):
        for live, term in ((inspect.getsource(M6._scan_literal_non_system_invokers), TERM_M6), (inspect.getsource(_FP_FUNC), TERM_FP)):
            self.assertEqual(live.count(term), 1)
            old = live.replace(term, "]")
            self.assertEqual(old.count("_RELEASE_PACK_PREFIX"), 0)
            self.assertEqual(len(old.split("\n")), len(live.split("\n")))      # one line edited in place, none added or removed


class T2Controls(_Scratch):
    def test_a_clean_scratch_tree_finds_nothing_in_either_live_walk(self):
        self.assertEqual(self.live_m6(), [])
        self.assertEqual(self.live_fp(), set())

    def test_a_clean_scratch_tree_finds_nothing_in_either_old_walk(self):
        self.assertEqual(self.old_m6(), [])
        self.assertEqual(self.old_fp(), set())

    def test_a_copy_directly_under_tools_is_found_by_each_live_walk(self):
        a, b = self.run_pair("tools/" + NAME, self.live_m6, self.live_fp)
        self.assertEqual(a, ["tools/%s:1 (owner)" % NAME])
        self.assertEqual(b, {"tools/" + NAME})


class T3ThePackCopyIsSetAside(_Scratch):
    REL = "tools/probe/release-pack-round-9/code/tests/" + NAME

    def test_each_live_walk_sets_the_copy_aside(self):
        a, b = self.run_pair(self.REL, self.live_m6, self.live_fp)
        self.assertEqual(a, [])
        self.assertEqual(b, set())

    def test_each_old_walk_finds_the_same_copy(self):
        a, b = self.run_pair(self.REL, self.old_m6, self.old_fp)
        self.assertEqual(a, ["tools/probe/release-pack-round-9/code/tests/%s:1 (owner)" % NAME])
        self.assertEqual(b, {self.REL})


class T4AnyOtherCopyIsStillFound(_Scratch):
    def _each(self, rel):
        a, b = self.run_pair(rel, self.live_m6, self.live_fp)
        self.assertEqual(a, ["%s:1 (owner)" % rel], "maint6 walk")
        self.assertEqual(b, {rel}, "fingerprint walk")

    def test_under_tools_probe_other(self):
        self._each("tools/probe/other/" + NAME)

    def test_under_tools_directly(self):
        self._each("tools/" + NAME)

    def test_under_a_pack_named_folder_that_is_not_under_probe(self):
        self._each("tools/release-pack-round-9/" + NAME)

    def test_under_a_pack_named_folder_that_is_not_directly_under_probe(self):
        self._each("tools/probe/other/release-pack-round-9/" + NAME)

    def test_under_the_scanned_tests_folder(self):
        self._each("tests/" + NAME)

    def test_under_a_probe_folder_whose_name_only_begins_like_the_pack(self):
        self._each("tools/probe/release-pack/" + NAME)             # no dash after 'pack': not the constant's prefix, so not set aside


class T5TheCheckCanFail(_Scratch):
    def test_a_cure_too_wide_loses_the_copies_under_other_probe_folders(self):
        for rel in ("tools/probe/other/" + NAME, "tools/probe/other/release-pack-round-9/" + NAME):
            a, b = self.run_pair(rel, self.wide_m6, self.wide_fp)
            self.assertEqual(a, [], rel)           # the wide prune set aside what T4 requires to be found
            self.assertEqual(b, set(), rel)
        a, b = self.run_pair("tools/" + NAME, self.wide_m6, self.wide_fp)       # and still finds a copy outside probe, as a wide prune must
        self.assertEqual(a, ["tools/%s:1 (owner)" % NAME])
        self.assertEqual(b, {"tools/" + NAME})

    def test_the_wide_walk_and_the_live_walk_differ_on_exactly_the_t4_copies(self):
        rel = "tools/probe/other/" + NAME
        live = self.run_pair(rel, self.live_m6, self.live_fp)
        wide = self.run_pair(rel, self.wide_m6, self.wide_fp)
        self.assertNotEqual(live, wide)


class T6LaterRoundsAreSetAsideByTheSameConstant(_Scratch):
    def test_round_10_and_round_123(self):
        for rnd in ("round-10", "round-123", "x"):
            a, b = self.run_pair("tools/probe/release-pack-%s/code/src/%s" % (rnd, NAME), self.live_m6, self.live_fp)
            self.assertEqual((a, b), ([], set()), rnd)


class T7TheRealTree(unittest.TestCase):
    def test_no_live_hit_lies_under_the_release_pack_folder(self):
        for hit in M6._scan_literal_non_system_invokers():
            self.assertFalse(hit.startswith(PREFIX), hit)
        for hit in FP.TestA0TheReach._grep_hits():
            self.assertFalse(hit.startswith(PREFIX), hit)

    @unittest.skipUnless(os.path.isdir(PACK_FOLDER), "the release-pack folder is absent: nothing to be set aside")
    def test_while_the_pack_folder_is_present_the_old_walks_find_offenders_in_it(self):
        old_m6 = _recut_m6()["_scan_literal_non_system_invokers"]()
        self.assertTrue([h for h in old_m6 if h.startswith(PREFIX)], "the old maint6 walk finds nothing in the pack folder")
        ns = _recut_fp()
        old_fp = ns["_grep_hits"](FP.TestA0TheReach)
        self.assertTrue([h for h in old_fp if h.startswith(PREFIX)], "the old fingerprint walk finds nothing in the pack folder")


if __name__ == "__main__":
    unittest.main()
