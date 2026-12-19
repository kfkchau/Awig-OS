# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: test · OS-architecture vocabulary
# (a driver that runs each regression module in its own process and writes a results file inside a
# version-controlled folder that the sync cycle rewrites while the driver runs; a regression module with plants
# that make each check red, each beside a reference copy of the driver as it stood before the change).
# NON-GOAL: no offensive capability. HOST ONLY: no guest, no boot, no ssh; every sweep is made on a scratch tree in
# a scratch git repo with scratch lock files, never on the real tree and never on the real locks.
# Validated by running the module. Full declaration: SCOPE-STATEMENT.md.
"""C9-MAINT-24 acceptance A2 and A3 - THE SWEEP DRIVER'S TSV SURVIVES THE AUTOSYNC CYCLE AND IS VERIFIED AT THE END
(planning/exec/C9-MAINT-24-THE-SWEEP-DRIVERS-TSV-SURVIVES-THE-AUTOSYNC-CYCLE-AND-IS-VERIFIED-AT-THE-END.md, plan sha256
22ff905722a5149e2136a2f786af376e6ecece39c10fafc2efe0f264b49c33f4).

tools/test/sweep.py is driven as a process on SCRATCH trees of three to five tiny modules, each tree its own git repo with a
committed toll file; the two lock files are scratch paths. EACH PLANT RUNS TWICE: on the NEW driver (the file in the tree) and on a
REFERENCE COPY of the OLD driver (tools/test/sweep.py as it stood at git 2c4b5e3d4, kept below as a compressed blob and pinned by
its sha256, written to a scratch folder and run from there). A plant is only a check if the old driver reds it, so every plant
asserts the OLD driver's damage by hand-written expectation and the NEW driver's whole file beside it; each plant has its green
control (the same tree, the same flags, the one thing changed). Every expected figure is written by hand from the plan's section 3.

  PLANT (i)    a module replaces the tsv by os.replace of a copy while the driver runs
  PLANT (ii)   a module commits the folder, a later module runs `git stash` and `git stash pop` (what a pull with autostash does)
  PLANT (iii)  a module deletes the tsv
  PLANT (iv)   an interrupt after three modules, and a ceiling-hit, each with the file replaced during the run (control: no replacement)
  PLANT (v)    the folder is made read-only before the end: TSV-INCOMPLETE naming both counts, the exit code of the run unchanged
  A3           the console of the old and new driver is equal line for line except for the one TSV line; the tsv of an undisturbed
               run is equal; the next run's ceiling is derivable from the new tsv and not from the old one
"""
import base64
import hashlib
import importlib.util
import os
import re
import shutil
import signal
import subprocess
import sys
import tempfile
import textwrap
import time
import unittest
import zlib

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
NEW_SWEEP = os.path.join(REPO, "tools", "test", "sweep.py")      # tools/test/sweep.py
if os.environ.get("MAINT24_DRIVER_UNDER_TEST"):                  # a mutant to run the plants against (the proof that they can fail)
    NEW_SWEEP = os.path.abspath(os.environ["MAINT24_DRIVER_UNDER_TEST"])
TOLL = "planning/evidence/TOLL.txt"
TOLL_BODY = "toll original\n"
GIT_ENV = {"GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@t.t", "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@t.t",
           "GIT_CONFIG_GLOBAL": "/dev/null", "GIT_CONFIG_SYSTEM": "/dev/null"}

OLD_SWEEP_SHA256 = "623eae27ad110bd97018829b971b29b325d184711ce04919a3c7c57518c3c6c9"
OLD_SWEEP_GIT = "2c4b5e3d41299e350fc7d45bbdeb18003a8e4ced:tools/test/sweep.py"
# The reference copy: tools/test/sweep.py before C9-MAINT-24, zlib + base64 (22414 bytes). Pinned by OLD_SWEEP_SHA256 and, where the
# git object exists, equal to `git show 2c4b5e3d41299e350fc7d45bbdeb18003a8e4ced:tools/test/sweep.py`.
OLD_SWEEP_BLOB = (
    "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"
    "xUS5TTIM71BIXR/00NX5P6SueLk="
)

OK_MOD = "import unittest\nclass T(unittest.TestCase):\n    def test_ok(self):\n        self.assertTrue(True)\n"
BAD_MOD = "import unittest\nclass T(unittest.TestCase):\n    def test_red(self):\n        self.assertEqual(1, 2)\n"
REPLACE_MOD = textwrap.dedent('''\
    import os, shutil, unittest
    class T(unittest.TestCase):
        def test_replace_the_tsv_by_os_replace_of_a_copy(self):
            p = os.path.join(os.environ["OUTDIR"], "sweep.tsv")
            shutil.copyfile(p, p + ".copy")
            os.replace(p + ".copy", p)
    ''')
SLOW_REPLACE_MOD = REPLACE_MOD + "        import time\n        time.sleep(2)\n"
COMMIT_MOD = textwrap.dedent('''\
    import subprocess, unittest
    class T(unittest.TestCase):
        def test_commit_the_folder(self):
            subprocess.run(["git", "add", "-A"], check=True, capture_output=True)
            subprocess.run(["git", "commit", "-q", "-m", "sync"], check=True, capture_output=True)
    ''')
STASH_MOD = textwrap.dedent('''\
    import subprocess, unittest
    class T(unittest.TestCase):
        def test_stash_and_pop(self):
            subprocess.run(["git", "stash", "-q"], check=True, capture_output=True)
            subprocess.run(["git", "stash", "pop", "-q"], check=True, capture_output=True)
    ''')
DELETE_MOD = textwrap.dedent('''\
    import os, unittest
    class T(unittest.TestCase):
        def test_delete_the_tsv(self):
            os.unlink(os.path.join(os.environ["OUTDIR"], "sweep.tsv"))
    ''')
READONLY_MOD = textwrap.dedent('''\
    import os, unittest
    class T(unittest.TestCase):
        def test_the_folder_goes_read_only(self):
            os.chmod(os.environ["OUTDIR"], 0o555)
    ''')
HANG_MOD = textwrap.dedent('''\
    import os, time, unittest
    class T(unittest.TestCase):
        def test_hang(self):
            open(os.environ["STARTED"], "w").write("1")
            time.sleep(60)
    ''')


def old_sweep_bytes():
    return zlib.decompress(base64.b64decode("".join(OLD_SWEEP_BLOB.split())))


def read_tsv(path):
    """(list of lines or None when there is no file at the path)."""
    if not os.path.exists(path):
        return None
    with open(path, encoding="utf-8") as fh:
        return fh.read().split("\n")[:-1]


def module_rows(lines):
    return [ln.split("\t")[0] for ln in lines if ln.startswith("test_")]


def totals(lines):
    return [ln for ln in lines if ln.startswith("TOTAL\t")]


class Scratch(unittest.TestCase):
    """A scratch directory per test: trees, locks, the reference driver, and the TMPDIR the tools see all live inside it."""

    def setUp(self):
        self.d = os.path.realpath(tempfile.mkdtemp(prefix="maint24-"))
        self.addCleanup(self._rm)
        self.tmp = os.path.join(self.d, "tmp")
        os.makedirs(self.tmp)
        self.standing = os.path.join(self.d, "standing-empty.txt")
        with open(self.standing, "w") as fh:
            fh.write("ROOT /nonexistent/the-real-root\n# no classes\n")
        self.sweep_lock = os.path.join(self.d, "sweep.lock")
        self.boot_lock = os.path.join(self.d, "boot.lock")
        self.old_sweep = os.path.join(self.d, "sweep_old.py")
        with open(self.old_sweep, "wb") as fh:
            fh.write(old_sweep_bytes())
        self.n = 0

    def _rm(self):
        for dp, dn, _fn in os.walk(self.d):                 # a plant leaves a folder read-only: make every folder writable first
            for x in dn:
                try:
                    os.chmod(os.path.join(dp, x), 0o755)
                except OSError:
                    pass
        shutil.rmtree(self.d, ignore_errors=True)

    def git(self, root, *args):
        return subprocess.run(["git", "-C", root] + list(args), capture_output=True, text=True, env=dict(os.environ, **GIT_ENV))

    def tree(self, modules):
        """A fresh scratch repo with tests/<module>.py for each {name: source}, the committed toll file and its own toll commit."""
        self.n += 1
        root = os.path.join(self.d, "tree%d" % self.n)
        os.makedirs(os.path.join(root, "tests"))
        os.makedirs(os.path.join(root, "planning", "evidence"))
        with open(os.path.join(root, TOLL), "w") as fh:
            fh.write(TOLL_BODY)
        for m, src in modules.items():
            with open(os.path.join(root, "tests", m + ".py"), "w") as fh:
                fh.write(src)
        self.git(root, "init", "-q", ".")
        self.git(root, "add", "-A")
        self.git(root, "commit", "-q", "-m", "scratch base with toll")
        commit = self.git(root, "rev-parse", "HEAD").stdout.strip()
        self.assertEqual(len(commit), 40)
        return root, commit

    def argv(self, driver, root, commit, out, ceiling="600", **over):
        o = {"--root": root, "--out": out, "--toll-commit": commit, "--toll-path": TOLL, "--sweep-lock": self.sweep_lock,
             "--boot-lock": self.boot_lock, "--min-mem-gib": "0.01", "--standing": self.standing}
        if ceiling is not None:
            o["--ceiling"] = ceiling
        for k, v in over.items():
            o["--" + k.replace("_", "-")] = v
        a = [sys.executable, driver]
        for k, v in o.items():
            a += [k, str(v)]
        return a

    def run_driver(self, which, modules, out_in_repo=False, interrupt=False, env_extra=None, ceiling="600", tree=None, out=None, **over):
        """Runs the driver `which` ('old' or 'new') once on a tree of its own (or the given tree). Returns a dict with rc, console
        lines, the tsv's lines at the path (None = no file) and the out folder."""
        root, commit = tree or self.tree(modules)
        out = out or (os.path.join(root, "out") if out_in_repo else os.path.join(self.d, "out-%s-%d" % (which, self.n)))
        self.n += 1
        started = os.path.join(self.d, "started-%s-%d" % (which, self.n))
        env = dict(os.environ, TMPDIR=self.tmp, OUTDIR=out, STARTED=started, **GIT_ENV)
        env.update(env_extra or {})
        driver = NEW_SWEEP if which == "new" else self.old_sweep
        p = subprocess.Popen(self.argv(driver, root, commit, out, ceiling=ceiling, **over), cwd=REPO, env=env,
                             stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        if interrupt:
            deadline = time.time() + 30
            while not os.path.exists(started) and time.time() < deadline:
                time.sleep(0.05)
            self.assertTrue(os.path.exists(started), "the hanging module never started")
            p.send_signal(signal.SIGINT)
        stdout, stderr = p.communicate(timeout=120)
        self.assertEqual(stderr, "", "the driver wrote to stderr: %r" % stderr[:300])
        if os.path.isdir(out):
            os.chmod(out, 0o755)
        return {"rc": p.returncode, "console": stdout.splitlines(), "tsv": read_tsv(os.path.join(out, "sweep.tsv")), "out": out,
                "root": root, "commit": commit}

    def both(self, modules, **kw):
        return self.run_driver("old", modules, **kw), self.run_driver("new", modules, **kw)

    def console_without_tsv_line(self, r):
        """The driver's console with its root and its tree's toll commit normalised, the TSV line and the seconds taken out."""
        lines = [ln for ln in r["console"] if not ln.startswith("TSV-")]
        out = []
        for ln in lines:
            ln = ln.replace(r["root"], "$ROOT").replace(r["commit"], "$C")
            ln = re.sub(r"MemAvailable=\d+\.\d\d GiB", "MemAvailable=X GiB", ln)
            ln = re.sub(r"^NONZERO (\S+) (\d+) \d+\.\d ", r"NONZERO \1 \2 S ", ln)
            ln = re.sub(r"total_seconds=\d+\.\d", "total_seconds=S", ln)
            ln = re.sub(r"(ceiling-hit: stopped before \S+ at )\d+\.\ds", r"\1Ss", ln)
            out.append(ln)
        return out

    def assert_tsv_line_once_between_toll_and_end(self, r):
        c = r["console"]
        idx = [i for i, ln in enumerate(c) if ln.startswith("TSV-")]
        self.assertEqual(len(idx), 1, c)
        toll = [i for i, ln in enumerate(c) if ln.startswith("TOLL")]
        end = [i for i, ln in enumerate(c) if ln.startswith("DRIVER END")]
        self.assertEqual((len(toll), len(end)), (1, 1))
        self.assertLess(toll[0], idx[0])
        self.assertLess(idx[0], end[0])
        self.assertEqual(c[-1], c[end[0]])
        return c[idx[0]]


# ============================================================================================================== the reference copy
class TestTheReferenceCopyIsTheOldDriver(unittest.TestCase):
    def test_the_blob_is_the_old_driver_by_hash_and_still_holds_the_one_handle(self):
        old = old_sweep_bytes()
        self.assertEqual(hashlib.sha256(old).hexdigest(), OLD_SWEEP_SHA256)
        self.assertEqual(len(old), 22414)
        text = old.decode()
        self.assertIn('tsv = open(tsv_path, "w", encoding="utf-8")', text)       # the defect: one handle for the whole run
        self.assertIn("tsv.flush()", text)
        self.assertNotIn("TSV-OK", text)

    def test_the_blob_equals_the_git_object_when_the_object_is_in_this_clone(self):
        r = subprocess.run(["git", "-C", REPO, "show", OLD_SWEEP_GIT], capture_output=True)
        if r.returncode != 0:
            self.skipTest("the git object %s is not in this clone" % OLD_SWEEP_GIT)
        self.assertEqual(r.stdout, old_sweep_bytes())

    def test_the_driver_in_the_tree_no_longer_holds_one_handle_for_the_run(self):
        with open(NEW_SWEEP, encoding="utf-8") as fh:
            text = fh.read()
        self.assertNotIn('tsv = open(tsv_path', text)
        self.assertNotIn("tsv.write(", text)
        self.assertNotIn("tsv.flush()", text)
        self.assertIn("os.replace(tmp, path)", text)
        self.assertIn('"TSV-OK rows=%d"', text)
        self.assertIn("TSV-INCOMPLETE rows=%d modules_run=%d", text)


# ============================================================================================================== the plants
class TestPlantsReplacedOrDeleted(Scratch):
    def test_control_an_undisturbed_run_leaves_the_same_whole_tsv_under_both_drivers_and_the_new_one_says_ok(self):
        mods = {"test_a_ok": OK_MOD, "test_b_ok": OK_MOD, "test_c_ok": OK_MOD, "test_d_ok": OK_MOD}
        old, new = self.both(mods)
        for r in (old, new):
            self.assertEqual(r["rc"], 0)
            self.assertEqual(module_rows(r["tsv"]), ["test_a_ok", "test_b_ok", "test_c_ok", "test_d_ok"])
            self.assertEqual(len(totals(r["tsv"])), 1)
            self.assertRegex(r["tsv"][-1], r"^# end modules_run=4 nonzero=0 new=0 total_seconds=\d+\.\d$")
        self.assertEqual(self.assert_tsv_line_once_between_toll_and_end(new), "TSV-OK rows=4")
        self.assertEqual([ln for ln in old["console"] if ln.startswith("TSV-")], [])
        self.assertEqual(sorted(os.listdir(new["out"])), ["logs", "sweep.tsv"], "a temp file was left in the out folder")

    def test_plant_i_a_module_replaces_the_tsv_by_os_replace_of_a_copy(self):
        mods = {"test_a_ok": OK_MOD, "test_b_replace": REPLACE_MOD, "test_c_ok": OK_MOD, "test_d_ok": OK_MOD}
        old, new = self.both(mods)
        # THE OLD DRIVER, by hand-written expectation: only the rows written before the replacement are on the path; no TOTAL
        self.assertEqual(module_rows(old["tsv"]), ["test_a_ok"])
        self.assertEqual(totals(old["tsv"]), [])
        self.assertRegex(old["console"][-1], r"^DRIVER END modules_run=4 nonzero=0 new=0 total_seconds=\d+\.\d$")   # and it said nothing
        # THE NEW DRIVER: all four rows in order, then TOTAL and the end line, and it says so once
        self.assertEqual(module_rows(new["tsv"]), ["test_a_ok", "test_b_replace", "test_c_ok", "test_d_ok"])
        self.assertEqual(len(totals(new["tsv"])), 1)
        self.assertRegex(totals(new["tsv"])[0], r"^TOTAL\t\d+\.\d\tmodules_run=4 nonzero=0 new=0$")
        self.assertRegex(new["tsv"][-1], r"^# end modules_run=4 nonzero=0 new=0 total_seconds=\d+\.\d$")
        self.assertEqual(self.assert_tsv_line_once_between_toll_and_end(new), "TSV-OK rows=4")
        self.assertEqual(old["rc"], new["rc"])

    def test_plant_ii_git_stash_and_pop_in_the_repo_that_holds_the_out_folder(self):
        mods = {"test_a_ok": OK_MOD, "test_b_commit": COMMIT_MOD, "test_c_stash": STASH_MOD, "test_d_ok": OK_MOD, "test_e_ok": OK_MOD}
        old, new = self.both(mods, out_in_repo=True)
        self.assertEqual(module_rows(old["tsv"]), ["test_a_ok", "test_b_commit"])     # the rows after the stash went to a deleted file
        self.assertEqual(totals(old["tsv"]), [])
        self.assertEqual(module_rows(new["tsv"]), ["test_a_ok", "test_b_commit", "test_c_stash", "test_d_ok", "test_e_ok"])
        self.assertEqual(len(totals(new["tsv"])), 1)
        self.assertEqual(self.assert_tsv_line_once_between_toll_and_end(new), "TSV-OK rows=5")
        self.assertEqual(old["rc"], new["rc"])
        # the plant's premise, driven: the out folder was tracked and the stash left it modified-or-clean, never stashed away
        self.assertEqual(self.git(new["root"], "stash", "list").stdout, "")

    def test_plant_iii_a_module_deletes_the_tsv(self):
        mods = {"test_a_ok": OK_MOD, "test_b_delete": DELETE_MOD, "test_c_ok": OK_MOD, "test_d_ok": OK_MOD}
        old, new = self.both(mods)
        self.assertIsNone(old["tsv"], "the old driver left a file at the path")
        self.assertEqual(module_rows(new["tsv"]), ["test_a_ok", "test_b_delete", "test_c_ok", "test_d_ok"])
        self.assertEqual(len(totals(new["tsv"])), 1)
        self.assertEqual(new["tsv"][1], "module\trc\tseconds\tclass\trerun")
        self.assertRegex(new["tsv"][0], r"^# sweep root=\S+ HEAD=[0-9a-f]{40} start=\S+ modules=4 ceiling=600s ")
        self.assertEqual(self.assert_tsv_line_once_between_toll_and_end(new), "TSV-OK rows=4")


class TestPlantInterruptAndCeiling(Scratch):
    def test_control_an_interrupt_after_three_modules_leaves_three_rows_and_TOTAL_interrupted_under_both(self):
        mods = {"test_a_ok": OK_MOD, "test_b_ok": OK_MOD, "test_c_ok": OK_MOD, "test_d_hang": HANG_MOD}
        old, new = self.both(mods, interrupt=True)
        for r in (old, new):
            self.assertEqual(r["rc"], 130)
            self.assertEqual(module_rows(r["tsv"]), ["test_a_ok", "test_b_ok", "test_c_ok"])
            self.assertRegex(totals(r["tsv"])[0], r"^TOTAL\t\d+\.\d\tmodules_run=3 nonzero=0 new=0 interrupted$")
        self.assertEqual(self.assert_tsv_line_once_between_toll_and_end(new), "TSV-OK rows=3")
        self.assertRegex(new["console"][-1], r"^DRIVER END modules_run=3 nonzero=0 new=0 total_seconds=\d+\.\d interrupted$")

    def test_plant_iv_the_tsv_replaced_then_an_interrupt_after_three_modules(self):
        mods = {"test_a_ok": OK_MOD, "test_b_replace": REPLACE_MOD, "test_c_ok": OK_MOD, "test_d_hang": HANG_MOD}
        old, new = self.both(mods, interrupt=True)
        self.assertEqual((old["rc"], new["rc"]), (130, 130))
        self.assertEqual(module_rows(old["tsv"]), ["test_a_ok"])                    # the old driver: one row, no TOTAL
        self.assertEqual(totals(old["tsv"]), [])
        self.assertEqual(module_rows(new["tsv"]), ["test_a_ok", "test_b_replace", "test_c_ok"])
        self.assertRegex(totals(new["tsv"])[0], r"^TOTAL\t\d+\.\d\tmodules_run=3 nonzero=0 new=0 interrupted$")
        self.assertRegex(new["tsv"][-1], r"^# end modules_run=3 nonzero=0 new=0 total_seconds=\d+\.\d interrupted$")
        self.assertEqual(self.assert_tsv_line_once_between_toll_and_end(new), "TSV-OK rows=3")

    def test_control_a_ceiling_hit_without_a_replacement_leaves_the_row_and_TOTAL_ceiling_hit_under_both(self):
        slow = "import time, unittest\nclass T(unittest.TestCase):\n    def test_slow(self):\n        time.sleep(2)\n"
        old, new = self.both({"test_a_slow": slow, "test_b_ok": OK_MOD, "test_c_ok": OK_MOD}, ceiling="1")
        for r in (old, new):
            self.assertEqual(r["rc"], 3)
            self.assertEqual(module_rows(r["tsv"]), ["test_a_slow"])
            self.assertRegex(totals(r["tsv"])[0], r"^TOTAL\t\d+\.\d\tmodules_run=1 nonzero=0 new=0 ceiling-hit$")
        self.assertEqual(self.assert_tsv_line_once_between_toll_and_end(new), "TSV-OK rows=1")

    def test_plant_iv_a_ceiling_hit_with_the_tsv_replaced_during_the_one_module_that_ran(self):
        old, new = self.both({"test_a_replace": SLOW_REPLACE_MOD, "test_b_ok": OK_MOD, "test_c_ok": OK_MOD}, ceiling="1")
        self.assertEqual((old["rc"], new["rc"]), (3, 3))
        self.assertEqual(module_rows(old["tsv"] or []), [])                         # the old driver: the row is not on the path
        self.assertEqual(totals(old["tsv"] or []), [])
        self.assertEqual(module_rows(new["tsv"]), ["test_a_replace"])
        self.assertRegex(totals(new["tsv"])[0], r"^TOTAL\t\d+\.\d\tmodules_run=1 nonzero=0 new=0 ceiling-hit$")
        self.assertRegex(new["tsv"][-1], r"^# end modules_run=1 nonzero=0 new=0 total_seconds=\d+\.\d ceiling-hit$")
        self.assertEqual(self.assert_tsv_line_once_between_toll_and_end(new), "TSV-OK rows=1")


class TestPlantTheTsvCannotBeMadeWhole(Scratch):
    def test_control_the_same_tree_without_the_chmod_says_ok(self):
        r = self.run_driver("new", {"test_a_ok": OK_MOD, "test_b_ok": OK_MOD, "test_c_ok": OK_MOD, "test_d_ok": OK_MOD})
        self.assertEqual(self.assert_tsv_line_once_between_toll_and_end(r), "TSV-OK rows=4")

    def test_plant_v_a_read_only_folder_prints_tsv_incomplete_with_both_counts_and_the_exit_code_is_unchanged(self):
        mods = {"test_a_ok": OK_MOD, "test_b_readonly": READONLY_MOD, "test_c_ok": OK_MOD, "test_d_ok": OK_MOD}
        old, new = self.both(mods)
        line = self.assert_tsv_line_once_between_toll_and_end(new)
        self.assertRegex(line, r"^TSV-INCOMPLETE rows=4 modules_run=4 \| final write failed: ")
        self.assertEqual((old["rc"], new["rc"]), (0, 0))                              # the exit code of the run is unchanged
        self.assertEqual(self.console_without_tsv_line(old), self.console_without_tsv_line(new))   # every other line is the old driver's
        # the file at the path is what the per-row appends left: header, four rows, no TOTAL, and no temp file beside it
        self.assertEqual(module_rows(new["tsv"]), ["test_a_ok", "test_b_readonly", "test_c_ok", "test_d_ok"])
        self.assertEqual(totals(new["tsv"]), [])
        self.assertEqual(sorted(os.listdir(new["out"])), ["logs", "sweep.tsv"])

    def test_a_row_count_that_differs_from_modules_run_is_named_with_both_counts(self):
        # a plant that truncates the final file is not reachable from a module (the final write is the last act), so the checker is
        # driven as a function on files made by hand: it reads the path and compares with modules_run
        spec = importlib.util.spec_from_file_location("sweep_new_for_check", NEW_SWEEP)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        d = tempfile.mkdtemp(prefix="maint24-chk-")
        self.addCleanup(shutil.rmtree, d, ignore_errors=True)
        p = os.path.join(d, "sweep.tsv")
        rows = "".join("test_m%d\t0\t0.1\tpass\t-\n" % i for i in range(3))
        with open(p, "w") as fh:
            fh.write("# h\nmodule\trc\tseconds\tclass\trerun\n" + rows + "TOTAL\t1.0\tmodules_run=3 nonzero=0 new=0\n")
        self.assertEqual(mod.tsv_check(p, 3), "TSV-OK rows=3")                                  # control
        self.assertEqual(mod.tsv_check(p, 4), "TSV-INCOMPLETE rows=3 modules_run=4 | the row count differs from modules_run")
        with open(p, "w") as fh:
            fh.write("# h\nmodule\trc\tseconds\tclass\trerun\n" + rows)
        self.assertEqual(mod.tsv_check(p, 3), "TSV-INCOMPLETE rows=3 modules_run=3 | no TOTAL line")
        os.unlink(p)
        self.assertEqual(mod.tsv_check(p, 3), "TSV-INCOMPLETE rows=0 modules_run=3 | cannot be re-read: No such file or directory")


# ============================================================================================================== A3
class TestA3NothingElseMoves(Scratch):
    def test_the_console_of_a_run_with_a_red_a_flake_and_a_ceiling_is_equal_line_for_line_but_for_the_one_tsv_line(self):
        counted = textwrap.dedent('''\
            import os, unittest
            LOG = os.path.join(os.environ["RUNLOG"], "%s")
            class T(unittest.TestCase):
                def test_it(self):
                    n = len(open(LOG).read().split()) if os.path.exists(LOG) else 0
                    open(LOG, "a").write("x ")
                    if n == 0:
                        self.fail("red on run 1")
            ''')
        st = os.path.join(self.d, "standing-flake.txt")
        with open(st, "w") as fh:
            fh.write("ROOT /nonexistent/the-real-root\nFLAKE test_f_flaky | red once | plant\n")
        mods = {"test_a_ok": OK_MOD, "test_b_bad": BAD_MOD, "test_f_flaky": counted % "flaky", "test_z_ok": OK_MOD}
        results = []
        for which in ("old", "new"):
            logs = os.path.join(self.d, "runlog-" + which)
            os.makedirs(logs)
            tree = self.tree(mods)
            results.append(self.run_driver(which, mods, tree=tree, standing=st, env_extra={"RUNLOG": logs}))
        old, new = results
        self.assertEqual(old["rc"], 1)
        self.assertEqual(new["rc"], 1)
        self.assertEqual(len([ln for ln in new["console"] if ln.startswith("NONZERO")]), 2)
        self.assertEqual(len(new["console"]), len(old["console"]) + 1)
        # the root and the toll commit differ per tree: each is normalised by its own tree's values
        self.assertEqual(self.console_without_tsv_line(old), self.console_without_tsv_line(new))
        self.assertEqual(self.assert_tsv_line_once_between_toll_and_end(new), "TSV-OK rows=4")

    def test_a_ceiling_hit_console_is_equal_but_for_the_tsv_line(self):
        slow = "import time, unittest\nclass T(unittest.TestCase):\n    def test_slow(self):\n        time.sleep(2)\n"
        mods = {"test_a_slow": slow, "test_b_ok": OK_MOD, "test_c_ok": OK_MOD}
        old, new = self.both(mods, ceiling="1")
        self.assertEqual(self.console_without_tsv_line(old), self.console_without_tsv_line(new))
        self.assertTrue(any(ln.startswith("ceiling-hit: stopped before test_b_ok") for ln in self.console_without_tsv_line(new)))

    def test_the_tsv_of_an_undisturbed_run_is_equal_to_the_old_drivers_but_for_times_and_the_toll_free_header_fields(self):
        mods = {"test_a_ok": OK_MOD, "test_b_bad": BAD_MOD, "test_c_ok": OK_MOD}
        old, new = self.both(mods)

        def fix(r):
            out = []
            for ln in r["tsv"]:
                ln = ln.replace(r["root"], "$ROOT")
                ln = re.sub(r"HEAD=[0-9a-f]{40}", "HEAD=H", ln)
                ln = re.sub(r"start=\S+", "start=T", ln)
                ln = re.sub(r"^(test_\w+\t\d+\t)\d+\.\d\t", r"\1S\t", ln)
                ln = re.sub(r"^TOTAL\t\d+\.\d\t", "TOTAL\tS\t", ln)
                ln = re.sub(r"total_seconds=\d+\.\d", "total_seconds=S", ln)
                out.append(ln)
            return out
        self.assertEqual(fix(old), fix(new))
        self.assertEqual(len(new["tsv"]), 7)

    def test_the_next_run_derives_its_ceiling_from_the_new_tsv_and_cannot_from_the_old_one_after_a_replacement(self):
        mods = {"test_a_ok": OK_MOD, "test_b_replace": REPLACE_MOD, "test_c_ok": OK_MOD}
        for which, derived in (("old", False), ("new", True)):
            first = self.run_driver(which, mods)
            second = self.run_driver(which, mods, tree=(first["root"], first["commit"]), out=first["out"], ceiling=None)
            if derived:
                self.assertEqual(second["rc"], 0, second["console"])
                self.assertRegex(second["console"][0], r"\| ceiling derived from \S+sweep\.tsv: TOTAL \d+(\.\d)? s x 2$")
                self.assertTrue(os.path.isfile(os.path.join(first["out"], "sweep.prev.tsv")), "the whole old tsv was not kept as prev")
            else:
                self.assertEqual(second["rc"], 2, second["console"])        # the old driver's tsv has no TOTAL: the next run refuses
                self.assertTrue(any("has no TOTAL line" in ln for ln in second["console"]), second["console"])


if __name__ == "__main__":
    unittest.main()
