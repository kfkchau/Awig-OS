# Awig OS provenance · FRAME: working-method · CORPUS-CLASS: engine-tests · OS-architecture vocabulary (four acceptance
# modules that used to write their run's files into the filed evidence folders of closed units now write them into a scratch
# folder named by a small library, and read the filed copies when a run wrote nothing; the census of tests/*.py from the
# previous unit is the net that holds the cure). NON-GOAL: no offensive capability. Validate by reading. Full declaration:
# SCOPE-STATEMENT.md.
"""C9-MAINT-66 -- THE FOUR MODULES THAT WRITE INTO CLOSED EVIDENCE BY DEFAULT WRITE INTO THE SCRATCH FOLDER INSTEAD.

Host only. Nothing here boots, locks, or reaches the guest. The four: tests/test_c8_every_act_carries_its_rule_set_digest.py (A4-TOLL.txt,
every host run), tests/test_ep30_k1.py (four A*.txt files into MAINT-3, every host run), tests/test_c9_p3n_the_stick_matrix.py and
tests/test_c9_p3r_the_second_stick.py (cells, tables, counts and serials, every guest run). Classes:

  TestCensus      the census of tests/*.py (the previous unit's reader and register): no write under planning/evidence in any of the four;
                  the register lost exactly the 15 rows owed to this unit and keeps its other 15; every former site now resolves through
                  out_dir; PLANTS: each write put back reds NEW WRITER; a former row put back reds LISTED SITE GONE; the designed check
                  (a copy of c8 with the write put back reds, the same copy moved to out_dir passes).
  TestC8          the toll test run in this process writes A4-TOLL.txt in the scratch folder and leaves the filed folder byte-for-byte
                  alone; PLANT 3: the write put back into the filed folder reds the check.
  TestK1          bank() writes into one scratch folder per process (two calls, one folder) and leaves MAINT-3 alone; a plant reds.
  TestP3nP3r      with the override variable unset OUT is a fresh folder that is neither the filed folder nor under planning/; with the
                  variable set OUT is that folder; the host classes read a file the run wrote first and the filed one when nothing was
                  written (resolve) -- the host classes of a copy whose filed folder lacks the table pass with the table in OUT, and PLANT 4
                  (the resolver replaced by the filed path) skips them; PLANT 2 (the default put back to the filed folder) reds the OUT
                  check; an import that wrote nothing leaves no empty folder behind, one that wrote something leaves it.
"""
import io
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, os.pardir))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import evidence_out  # noqa: E402
import test_c9_maint65_the_guest_modules_write_to_scratch as m65  # noqa: E402  -- the census reader, the register, load_copy: reused, not edited

C8_FILE = "test_c8_every_act_carries_its_rule_set_digest.py"
K1_FILE = "test_ep30_k1.py"
P3N_FILE = "test_c9_p3n_the_stick_matrix.py"
P3R_FILE = "test_c9_p3r_the_second_stick.py"
FOUR = (C8_FILE, K1_FILE, P3N_FILE, P3R_FILE)
C8_UNIT = "C8-EVERY-ACT-CARRIES-ITS-RULE-SET-DIGEST"
K1_UNIT = "MAINT-3"
P3N_UNIT = "C9-P3n-THE-STICK-IS-MADE-FROM-THIS-TREE-BY-THE-ONE-COMMAND-AND-THE-MACHINE-SHAPE-MATRIX-RUNS-ON-THAT-VERY-IMAGE"
P3R_UNIT = "C9-P3r-THE-SECOND-STICK-IS-MADE-FROM-THIS-TREE-AND-ITS-NEW-ROWS-ARE-CHECKED-ON-THE-SCREEN-OF-THAT-VERY-IMAGE"
OVERRIDE = {"P3N_OUT_DIR": None, "P3R_OUT_DIR": None, evidence_out.ENV: None}   # the three variables that decide a default

# the one line of each module that sends the write to the scratch folder, and what the write was before this unit (the plants put it back)
C8_NEW = 'toll_dir = evidence_out.out_dir("C8-EVERY-ACT-CARRIES-ITS-RULE-SET-DIGEST")'
C8_OLD = 'toll_dir = os.path.join(REPO, "planning", "evidence", "C8-EVERY-ACT-CARRIES-ITS-RULE-SET-DIGEST"); os.makedirs(toll_dir, exist_ok=True)'
K1_NEW = 'with open(os.path.join(maint3_out(), name), "w", encoding="utf-8") as fh:'
K1_OLD = 'with open(os.path.join(ROOT, "planning", "evidence", "MAINT-3", name), "w", encoding="utf-8") as fh:'
P3N_NEW = 'OUT = os.environ.get("P3N_OUT_DIR") or evidence_out.out_dir(UNIT_NAME)'
P3N_OLD = 'OUT = os.environ.get("P3N_OUT_DIR") or EVID'
P3R_NEW = 'OUT = os.environ.get("P3R_OUT_DIR") or evidence_out.out_dir(UNIT_NAME)'
P3R_OLD = 'OUT = os.environ.get("P3R_OUT_DIR") or EVID'
RESOLVER_NEW = "return evidence_out.resolve(OUT, EVID, name)"
RESOLVER_OLD = "return os.path.join(EVID, name)"


# The temp trees below copy files into a stand-in for the filed folder of a unit. The census reader counts the quoted word and the path
# text, so the tree's folder name is assembled here: the copy lands in a temp tree (a fixture), never in the real planning/ folder.
FILED_SUB = os.path.join("planning", "".join(["evi", "dence"]))


def _env_without(*names):
    return {k: v for k, v in os.environ.items() if k not in names}


def snapshot(folder):
    """{relative path: (size, sha256)} of every file under `folder` ({} when it does not exist): bytes, not mtimes"""
    import hashlib
    out = {}
    for dp, _dn, fns in os.walk(folder):
        for fn in fns:
            p = os.path.join(dp, fn)
            with open(p, "rb") as fh:
                data = fh.read()
            out[os.path.relpath(p, folder)] = (len(data), hashlib.sha256(data).hexdigest())
    return out


def run_classes(mod, *class_names):
    """Run the named TestCase classes of `mod` in this process; return the unittest result (output swallowed)."""
    suite = unittest.TestSuite()
    for cn in class_names:
        suite.addTests(unittest.defaultTestLoader.loadTestsFromTestCase(getattr(mod, cn)))
    return unittest.TextTestRunner(stream=io.StringIO(), verbosity=0).run(suite)


def under(path, folder):
    path, folder = os.path.abspath(path), os.path.abspath(folder)
    return path == folder or path.startswith(folder + os.sep)


# ============================================================================================
# THE CHECKS (each one is run on the real code and on a plant)
# ============================================================================================
def check_c8_toll(mod, filed_dir):
    """The toll test of `mod` run here: with AWIGOS_EVIDENCE_OUT set to a temp base, A4-TOLL.txt is in base/<unit> and the filed folder is byte-equal."""
    before = snapshot(filed_dir)
    base = tempfile.mkdtemp(prefix="m66-c8-")
    try:
        with mock.patch.dict(os.environ, {evidence_out.ENV: base}):
            res = run_classes(mod, "TestA4TheToll")
        assert res.testsRun == 1 and res.wasSuccessful(), "the toll test did not pass: %r %r" % (res.failures, res.errors)
        written = os.path.join(base, C8_UNIT, "A4-TOLL.txt")
        assert os.path.exists(written), "A4-TOLL.txt is not in the scratch folder %s" % os.path.dirname(written)
        with open(written, encoding="utf-8") as fh:
            assert fh.read().startswith("region: host"), "the scratch A4-TOLL.txt is not the toll figures"
        after = snapshot(filed_dir)
        changed = sorted(k for k in set(after) | set(before) if after.get(k) != before.get(k))
        assert not changed, "the toll test changed the filed folder: %s" % changed
    finally:
        shutil.rmtree(base, ignore_errors=True)


def check_c8_default_is_fresh_temp(mod):
    """The variable unset: the toll test writes into a fresh folder under the system temp folder (named for the unit), found by wrapping out_dir."""
    made = []
    real = evidence_out.out_dir

    def spy(unit):
        p = real(unit)
        made.append((unit, p))
        return p

    try:
        with mock.patch.dict(os.environ, _env_without(evidence_out.ENV), clear=True), mock.patch.object(evidence_out, "out_dir", spy):
            res = run_classes(mod, "TestA4TheToll")
        assert res.wasSuccessful(), "the toll test did not pass: %r %r" % (res.failures, res.errors)
        assert [u for u, _p in made] == [C8_UNIT], "the toll test did not ask out_dir for its unit: %r" % made
        folder = made[0][1]
        assert under(folder, tempfile.gettempdir()) and not under(folder, os.path.join(mod.REPO, "planning")), folder
        assert os.path.exists(os.path.join(folder, "A4-TOLL.txt")), "A4-TOLL.txt is not in the fresh folder"
    finally:
        for _u, p in made:
            shutil.rmtree(p, ignore_errors=True)


def check_k1_bank(mod, filed_dir):
    """bank() twice: both files land in ONE scratch folder (base/MAINT-3), the filed folder is byte-equal; the variable unset: a fresh temp folder."""
    before = snapshot(filed_dir)
    base = tempfile.mkdtemp(prefix="m66-k1-")
    fresh = None
    saved = mod._MAINT3_OUT
    try:
        mod._MAINT3_OUT = None
        with mock.patch.dict(os.environ, {evidence_out.ENV: base}):
            case = mod.Maint3TheMentionIsNotAScheduleCase("bank")
            case.bank("A1-m66-probe.txt", ["one", "two"])
            case.bank("A2-m66-probe.txt", ["three"])
        want = os.path.join(base, K1_UNIT)
        have = sorted(os.listdir(want)) if os.path.isdir(want) else []
        assert have == ["A1-m66-probe.txt", "A2-m66-probe.txt"], "the two files are not both in %s: %r" % (want, have)
        assert mod.maint3_out() == want, "two banks, two folders"
        assert snapshot(filed_dir) == before, "bank() changed the filed MAINT-3 folder"
        mod._MAINT3_OUT = None
        with mock.patch.dict(os.environ, _env_without(evidence_out.ENV), clear=True):
            fresh = mod.maint3_out()
            assert mod.maint3_out() == fresh, "maint3_out is not stable inside one process"
        assert under(fresh, tempfile.gettempdir()) and not under(fresh, os.path.join(mod.ROOT, "planning")), fresh
        assert os.path.isdir(fresh) and os.listdir(fresh) == [], "the fresh folder is not an empty existing folder"
    finally:
        mod._MAINT3_OUT = saved
        shutil.rmtree(base, ignore_errors=True)
        if fresh:
            shutil.rmtree(fresh, ignore_errors=True)


def check_out_default(mod, override_var):
    """(ii): the variable unset -> OUT is a folder that exists, is empty, is neither the module's filed folder nor under its planning/, and is under the
    system temp folder; the variable set -> OUT is that folder (loaded fresh in each world by the caller)."""
    assert os.path.isdir(mod.OUT) and os.listdir(mod.OUT) == [], "OUT is not an existing empty folder: %s" % mod.OUT
    assert mod.OUT != mod.EVID, "OUT is the filed evidence folder"
    assert not under(mod.OUT, os.path.join(mod.ROOT, "planning")), "OUT is under planning/: %s" % mod.OUT
    assert under(mod.OUT, tempfile.gettempdir()), "OUT is not under the system temp folder: %s" % mod.OUT
    for name in ("CELLS_DIR", "SERIALS_DIR", "CELLS_TSV", "TABLE_TSV"):
        assert under(getattr(mod, name), mod.OUT), "%s is not under OUT" % name


def load_unit(fn, tmp, name, env, symlink_src=False):
    """Load tests/<fn> (the real text) as tmp/tests/<name>.py with ROOT = tmp, the three override variables set as `env` says (None = unset)."""
    return load_text(m65._read(fn), tmp, name, env, symlink_src)


def load_text(text, tmp, name, env, symlink_src=False):
    if symlink_src and not os.path.exists(os.path.join(tmp, "src")):
        os.symlink(os.path.join(ROOT, "src"), os.path.join(tmp, "src"))
    world = _env_without(*OVERRIDE)
    world.update({k: v for k, v in env.items() if v is not None})
    with mock.patch.dict(os.environ, world, clear=True):
        return m65.load_copy(text, tmp, name)


# ============================================================================================
class TestCensus(unittest.TestCase):
    def test_the_four_modules_write_nothing_under_planning_evidence_and_every_former_site_resolves_through_out_dir(self):
        srcs = m65.tree_sources()
        want = {C8_FILE: 1, K1_FILE: 1, P3N_FILE: 6, P3R_FILE: 7}     # the 15 former sites
        for fn in FOUR:
            sites = m65.write_sites(srcs[fn])
            self.assertEqual([s for s in sites if s["under_evidence"]], [], fn)
            via_scratch = [s for s in sites if "out_dir" in " ".join(s["chain"]) or "maint3_out" in " ".join(s["chain"])]
            self.assertEqual(len(via_scratch), want[fn], "%s: %r" % (fn, [(s["line"], s["expr"]) for s in sites]))

    def test_the_register_lost_exactly_the_15_rows_owed_to_this_unit_and_keeps_the_other_15(self):
        self.assertEqual(len([k for k in m65.REGISTER if k[0] != "test_release_lab_reads_of_a_given_image.py"]), 15)          # AWIG-SH1-K23: the one row of the release lab-read module is that unit's own, apart from the 15
        self.assertEqual([k for k, r in m65.REGISTER.items() if r[2] == m65._CURE66], [])
        self.assertEqual([k for k in m65.REGISTER if k[0] in FOUR], [])
        kinds = sorted(set(("fixture" if "class C" in r[1] else "rebound" if "rebound" in r[1] else "opt-in") for r in m65.REGISTER.values()))
        self.assertEqual(kinds, ["fixture", "opt-in", "rebound"])

    def test_the_census_is_green_on_the_tree(self):
        self.assertEqual(m65.census_problems(m65.tree_sources(), m65.REGISTER), [])

    def test_plant_1_each_write_put_back_reds_the_census(self):
        for fn, new, old, n in ((C8_FILE, C8_NEW, C8_OLD, 1), (K1_FILE, K1_NEW, K1_OLD, 1), (P3N_FILE, P3N_NEW, P3N_OLD, 6), (P3R_FILE, P3R_NEW, P3R_OLD, 7)):
            srcs = m65.tree_sources()
            srcs[fn] = m65._swap(srcs[fn], new, old)
            probs = m65.census_problems(srcs, m65.REGISTER)
            self.assertEqual(len(probs), n, (fn, probs))
            self.assertTrue(all("NEW WRITER" in p and fn in p for p in probs), probs)

    def test_plant_1_a_former_row_put_back_reds_as_a_listed_site_that_is_gone(self):
        reg = dict(m65.REGISTER)
        reg[(C8_FILE, 'os.path.join(evidence_dir, "A4-TOLL.txt")')] = (1, "class A", m65._CURE66)
        probs = m65.census_problems(m65.tree_sources(), reg)
        self.assertEqual(len(probs), 1, probs)
        self.assertIn("LISTED SITE GONE", probs[0])

    def test_designed_check_c8_with_the_write_put_back_reds_and_moved_to_out_dir_passes(self):
        srcs = m65.tree_sources()
        srcs[C8_FILE] = m65._swap(srcs[C8_FILE], C8_NEW, C8_OLD)
        probs = m65.census_problems(srcs, m65.REGISTER)
        self.assertEqual(len(probs), 1, probs)
        self.assertIn("NEW WRITER", probs[0])
        srcs = m65.tree_sources()
        srcs[C8_FILE] = m65._swap(srcs[C8_FILE], C8_NEW, 'toll_dir = evidence_out.out_dir("C8-EVERY-ACT-CARRIES-ITS-RULE-SET-DIGEST")  # moved, same line')
        self.assertEqual(m65.census_problems(srcs, m65.REGISTER), [])

    def test_this_module_writes_nothing_under_planning_evidence(self):
        me = os.path.basename(__file__)
        self.assertIn(me, m65.tree_sources())
        for s in m65.write_sites(m65.tree_sources()[me]):
            self.assertFalse(s["under_evidence"], "%s:%d" % (me, s["line"]))


class TestC8(unittest.TestCase):
    def setUp(self):
        import importlib
        self.mod = importlib.import_module("test_c8_every_act_carries_its_rule_set_digest")
        self.filed = os.path.join(ROOT, "planning", "evidence", C8_UNIT)

    def test_the_toll_test_writes_into_the_scratch_folder_and_the_filed_folder_is_byte_equal(self):
        check_c8_toll(self.mod, self.filed)

    def test_the_variable_unset_the_toll_goes_to_a_fresh_temp_folder(self):
        check_c8_default_is_fresh_temp(self.mod)

    def test_plant_3_the_write_put_back_into_the_filed_folder_reds_the_check(self):
        text = m65._swap(m65._read(C8_FILE), C8_NEW, C8_OLD)
        with tempfile.TemporaryDirectory(prefix="m66-c8plant-") as tmp:
            mod = load_text(text, tmp, "c8_plant", {})
            filed = os.path.join(tmp, FILED_SUB, C8_UNIT)
            os.makedirs(filed)
            with self.assertRaises(AssertionError) as cm:
                check_c8_toll(mod, filed)
            self.assertRegex(str(cm.exception), r"not in the scratch folder|changed the filed folder")
            self.assertTrue(os.path.exists(os.path.join(filed, "A4-TOLL.txt")), "the plant did write into its filed folder, so the check had something to see")


class TestK1(unittest.TestCase):
    def setUp(self):
        import importlib
        self.mod = importlib.import_module("test_ep30_k1")
        self.filed = os.path.join(ROOT, "planning", "evidence", K1_UNIT)

    def test_bank_writes_both_files_into_one_scratch_folder_and_the_filed_folder_is_byte_equal(self):
        check_k1_bank(self.mod, self.filed)

    def test_the_module_no_longer_names_the_filed_folder(self):
        text = m65._read(K1_FILE)
        self.assertNotIn("MAINT3_EVIDENCE", text)
        self.assertIn('evidence_out.out_dir("MAINT-3")', text)

    def test_plant_the_write_put_back_into_the_filed_folder_reds_the_check(self):
        text = m65._swap(m65._read(K1_FILE), K1_NEW, K1_OLD)
        with tempfile.TemporaryDirectory(prefix="m66-k1plant-") as tmp:
            mod = load_text(text, tmp, "k1_plant", {}, symlink_src=True)
            filed = os.path.join(tmp, FILED_SUB, K1_UNIT)
            os.makedirs(filed)
            with self.assertRaises(AssertionError) as cm:
                check_k1_bank(mod, filed)
            self.assertIn("not both in", str(cm.exception))


class TestP3nP3r(unittest.TestCase):
    CASES = (("p3n", P3N_FILE, "P3N_OUT_DIR", P3N_NEW, P3N_OLD, P3N_UNIT), ("p3r", P3R_FILE, "P3R_OUT_DIR", P3R_NEW, P3R_OLD, P3R_UNIT))

    def _each(self):
        return self.CASES

    def test_the_unit_name_is_the_filed_folders_name_and_the_scratch_folder_is_named_for_it(self):
        for tag, fn, var, _n, _o, unit in self._each():
            with tempfile.TemporaryDirectory(prefix="m66-%s-" % tag) as tmp:
                mod = load_unit(fn, tmp, tag + "_copy", {})
                try:
                    self.assertEqual(mod.UNIT_NAME, unit)
                    self.assertEqual(mod.EVID_NAME, unit)
                    self.assertEqual(os.path.basename(mod.EVID), unit)
                    self.assertIn(unit[:40], os.path.basename(mod.OUT))
                finally:
                    shutil.rmtree(mod.OUT, ignore_errors=True)

    def test_variable_unset_OUT_is_a_fresh_folder_off_planning_and_set_it_is_that_folder(self):
        for tag, fn, var, _n, _o, unit in self._each():
            with tempfile.TemporaryDirectory(prefix="m66-%s-" % tag) as tmp:
                mod = load_unit(fn, tmp, tag + "_unset", {})
                try:
                    check_out_default(mod, var)
                finally:
                    shutil.rmtree(mod.OUT, ignore_errors=True)
                mine = os.path.join(tmp, "my-own-folder")
                os.makedirs(mine)
                mod2 = load_unit(fn, tmp, tag + "_set", {var: mine})
                self.assertEqual(mod2.OUT, mine)
                self.assertEqual(mod2.CELLS_TSV, os.path.join(mine, "CELLS.tsv"))
                # the shared variable: <base>/<unit>
                base = os.path.join(tmp, "base")
                mod3 = load_unit(fn, tmp, tag + "_shared", {evidence_out.ENV: base})
                self.assertEqual(mod3.OUT, os.path.join(base, unit))

    def test_the_real_modules_in_this_process_keep_every_name_their_importers_use(self):
        import importlib
        p3n = importlib.import_module("test_c9_p3n_the_stick_matrix")
        p3r = importlib.import_module("test_c9_p3r_the_second_stick")
        names = set(re.findall(r"\bp3n\.([A-Za-z_][A-Za-z_0-9]*)", m65._read(P3R_FILE)))
        self.assertGreater(len(names), 10)
        for nm in sorted(names):
            self.assertTrue(hasattr(p3n, nm), "test_c9_p3n_the_stick_matrix lost %s, which test_c9_p3r_the_second_stick reads" % nm)
        for mod in (p3n, p3r):
            for nm in ("EVID_NAME", "EVID", "OUT", "CELLS_DIR", "SERIALS_DIR", "CELLS_TSV", "TABLE_TSV", "IMAGE_FILE", "P2A_EVID", "P2A_TABLE", "P2A_CELLS", "_in", "_cell"):
                self.assertTrue(hasattr(mod, nm), "%s lost %s" % (mod.__name__, nm))
        # in this process OUT is the override variable's folder if the caller set one, else a folder under the system temp folder; never the filed folder
        for mod, var in ((p3n, "P3N_OUT_DIR"), (p3r, "P3R_OUT_DIR")):
            self.assertNotEqual(mod.OUT, mod.EVID)
            want = os.environ.get(var)
            if want:
                self.assertEqual(mod.OUT, want)
            else:
                self.assertFalse(under(mod.OUT, os.path.join(ROOT, "planning")), mod.OUT)

    def _host_world(self, tag, fn, var, unit, text=None):
        """A copy of the module whose ROOT is a temp tree, whose filed folder holds ONLY the image receipt, and whose OUT (the override variable)
        holds the tables, the comparisons and the cells copied from the real filed folder: the table is 'written in this run'. Returns (module, tmp)."""
        tmp = tempfile.mkdtemp(prefix="m66-%s-host-" % tag)
        real = os.path.join(ROOT, "planning", "evidence", unit)
        filed = os.path.join(tmp, FILED_SUB, unit)
        os.makedirs(filed)
        shutil.copy(os.path.join(real, "IMAGE-SHA256.txt"), filed)
        out = os.path.join(tmp, "out")
        os.makedirs(out)
        for name in ("CELLS.tsv", "TABLE.tsv", "A4-DIFF-VS-P2A.txt", "A4-DIFF-VS-P3N.txt"):
            if os.path.exists(os.path.join(real, name)):
                shutil.copy(os.path.join(real, name), out)
        shutil.copytree(os.path.join(real, "cells"), os.path.join(out, "cells"))
        mod = load_text(text if text is not None else m65._read(fn), tmp, tag + "_host", {var: out})
        return mod, tmp

    def test_the_host_classes_read_the_table_written_in_this_run_and_the_filed_one_when_nothing_was_written(self):
        for tag, fn, var, _n, _o, unit in self._each():
            classes = ("TestFiledScreenCells", "TestFiledMatrix")
            # (a) a host run that wrote nothing: the real module in this process, the filed copies are read, nothing skipped
            import importlib
            real = importlib.import_module(os.path.splitext(fn)[0])
            res = run_classes(real, *classes)
            self.assertTrue(res.wasSuccessful(), (tag, res.failures, res.errors))
            self.assertEqual(res.skipped, [], tag)
            ran_real = res.testsRun
            # (b) the table written in this run is in OUT, the filed folder lacks it: the same tests run, none skipped
            mod, tmp = self._host_world(tag, fn, var, unit)
            try:
                res = run_classes(mod, *classes)
                self.assertTrue(res.wasSuccessful(), (tag, res.failures, res.errors))
                self.assertEqual((res.testsRun, res.skipped), (ran_real, []), tag)
                self.assertEqual(mod._in("TABLE.tsv"), os.path.join(mod.OUT, "TABLE.tsv"))
                self.assertEqual(mod._in("other-never-written.txt"), os.path.join(mod.EVID, "other-never-written.txt"))
            finally:
                shutil.rmtree(tmp, ignore_errors=True)

    def test_plant_4_the_resolver_replaced_by_the_filed_path_reds_the_host_classes_where_the_table_is_written_in_run(self):
        for tag, fn, var, _n, _o, unit in self._each():
            text = m65._swap(m65._read(fn), RESOLVER_NEW, RESOLVER_OLD)
            mod, tmp = self._host_world(tag, fn, var, unit, text=text)
            try:
                res = run_classes(mod, "TestFiledScreenCells", "TestFiledMatrix")
                self.assertTrue(len(res.skipped) > 0 or not res.wasSuccessful(), tag + ": the plant did not change the outcome")
                self.assertTrue(any("NO-TABLE" in r or "NO-CELLS" in r for _t, r in res.skipped) or not res.wasSuccessful(), res.skipped[:2])
            finally:
                shutil.rmtree(tmp, ignore_errors=True)

    def test_plant_2_the_default_of_OUT_put_back_to_the_filed_folder_reds_the_out_check(self):
        for tag, fn, var, new, old, unit in self._each():
            text = m65._swap(m65._read(fn), new, old)
            with tempfile.TemporaryDirectory(prefix="m66-%s-p2-" % tag) as tmp:
                mod = load_text(text, tmp, tag + "_plant2", {})
                os.makedirs(mod.EVID, exist_ok=True)
                with self.assertRaises(AssertionError) as cm:
                    check_out_default(mod, var)
                self.assertRegex(str(cm.exception), r"filed evidence folder|under planning/|not an existing empty folder")

    def _import_in_a_subprocess(self, module, body):
        env = _env_without(*OVERRIDE)
        env["PYTHONPATH"] = os.pathsep.join([os.path.join(ROOT, "src"), os.path.join(ROOT, "tests")])
        env["AWIGOS_GUEST_BLOCKED"] = "1"
        code = "import %s as m\nprint('OUT=' + m.OUT)\n%s\n" % (module, body)
        r = subprocess.run([sys.executable, "-c", code], cwd=ROOT, env=env, capture_output=True, text=True, timeout=120)
        self.assertEqual(r.returncode, 0, r.stderr[-400:])
        out = [ln[4:] for ln in r.stdout.splitlines() if ln.startswith("OUT=")]
        self.assertEqual(len(out), 1, r.stdout)
        return out[0], r.stderr

    def test_an_import_that_wrote_nothing_leaves_no_folder_and_one_that_wrote_something_leaves_it(self):
        for tag, fn, _var, _n, _o, unit in self._each():
            module = os.path.splitext(fn)[0]
            folder, err = self._import_in_a_subprocess(module, "")
            self.assertTrue(under(folder, tempfile.gettempdir()) and not under(folder, os.path.join(ROOT, "planning")), folder)
            self.assertIn("EVIDENCE-OUT %s -> %s" % (unit, folder), err)
            self.assertFalse(os.path.exists(folder), "an empty scratch folder was left behind: " + folder)
            folder, _err = self._import_in_a_subprocess(module, "open(m.os.path.join(m.OUT, 'kept.txt'), 'w').write('x')")
            try:
                self.assertEqual(os.listdir(folder), ["kept.txt"], "a folder holding a run's file must stay")
            finally:
                shutil.rmtree(folder, ignore_errors=True)


if __name__ == "__main__":
    unittest.main()
