# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: test · OS-architecture vocabulary
# (a driver that runs each regression module in its own process under the estate's standing run laws and
# a runner that prints one line per run; a regression module with plants that make each check red).
# NON-GOAL: no offensive capability. HOST ONLY: no guest, no boot, no ssh; every sweep is made on a scratch
# tree in a scratch git repo with scratch lock files, never on the real tree and never on the real locks.
# Validated by running the module. Full declaration: SCOPE-STATEMENT.md.
"""C9-MAINT-23 acceptance A1-A7 - THE SWEEP DRIVER CARRIES OUR LAWS AND THE ONE-LINE TEST RUNNER
(planning/exec/C9-MAINT-23-THE-SWEEP-DRIVER-CARRIES-OUR-LAWS-AND-THE-ONE-LINE-TEST-RUNNER.md, plan sha256
ab9e3f9b3a0a0820ca2bc2508b8de283d2a4aa49d480a471c4b47cacd4c558f7).

tools/test/sweep.py and tools/test/run.py are driven as processes on SCRATCH trees of three to six tiny modules, each tree its own
git repo with a committed toll file and its own toll commit; the two lock files are scratch paths. Every expected line is written
BY HAND from the plan's section 3, none is read back from the tool. Each plant sits beside its green control and each control is a
run that could have failed (the same tree, the same flags, the one thing changed).

  A1  the console is one START, one END and one NONZERO per red, nothing per pass; each module in its own process; nice, timeout,
      the ssh and scp shim first on PATH, AWIGOS_GUEST_BLOCKED, PYTHONPATH, cwd, stdin; the shim folder removed; the two locks in order
  A2  the ceiling: twice the previous TOTAL, labelled; refused when there is none; ceiling-hit stops and ends; a stopped tsv is no base
  A3  the toll file is restored after a run, a ceiling-hit and an interrupt; a failed restore is loud
  A4  the classes from the data file; the flake re-run once with both results on the row; every unreadable line refused with file:line
  A5  --dry-run runs nothing and takes no lock; the memory floor refuses (and the law's defaults are pinned)
  A6  the runner: one line on a pass, id + file:line + assertion on a red, state under TMPDIR and never in the repo, no -W error,
      the estate's environment; the same output from three directories (driver and runner)
  A7  no __init__.py in tools/test (the stdlib `test` package is not shadowed when tools/ leads sys.path), no .cx in the repo
"""
import hashlib
import importlib.util
import fcntl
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

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
SWEEP = os.path.join(REPO, "tools", "test", "sweep.py")      # tools/test/sweep.py
RUN = os.path.join(REPO, "tools", "test", "run.py")
STANDING = os.path.join(REPO, "tools", "test", "standing.txt")
OUTSIDE_TESTKIT = "<HOME>/Documents/Cursor/tools/coding-auto/cx/testkit.py"
TOLL = "planning/evidence/TOLL.txt"
TOLL_BODY = "toll original\n"
GIT_ENV = {"GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@t.t", "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@t.t",
           "GIT_CONFIG_GLOBAL": "/dev/null", "GIT_CONFIG_SYSTEM": "/dev/null"}

OK_MOD = "import unittest\nclass T(unittest.TestCase):\n    def test_ok(self):\n        self.assertTrue(True)\n"
BAD_MOD = "import unittest\nclass T(unittest.TestCase):\n    def test_red(self):\n        self.assertEqual(1, 2)\n"
REWRITE_MOD = textwrap.dedent('''\
    import hashlib, os, unittest
    class T(unittest.TestCase):
        def test_rewrites_the_toll_file(self):
            p = os.path.join("planning", "evidence", "TOLL.txt")
            open(p, "w").write("REWRITTEN BY A MODULE\\n")
            open(os.environ["SIDE"], "w").write(hashlib.sha256(open(p, "rb").read()).hexdigest())
    ''')


def slurp(path):
    with open(path, encoding="utf-8") as fh:
        return fh.read()


def sha256_bytes(b):
    return hashlib.sha256(b).hexdigest()


def load_tool(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


class Scratch(unittest.TestCase):
    """A scratch directory per test; trees, locks, standing files and the TMPDIR the tools see all live inside it."""

    def setUp(self):
        self.d = os.path.realpath(tempfile.mkdtemp(prefix="maint23-"))
        self.addCleanup(shutil.rmtree, self.d, ignore_errors=True)
        self.tmp = os.path.join(self.d, "tmp")
        os.makedirs(self.tmp)
        self.empty_standing = os.path.join(self.d, "standing-empty.txt")
        with open(self.empty_standing, "w") as fh:
            fh.write("ROOT /nonexistent/the-real-root\n# no classes\n")
        self.sweep_lock = os.path.join(self.d, "sweep.lock")
        self.boot_lock = os.path.join(self.d, "boot.lock")
        self.n = 0

    def git(self, root, *args):
        return subprocess.run(["git", "-C", root] + list(args), capture_output=True, text=True, env=dict(os.environ, **GIT_ENV))

    def tree(self, modules, name=None):
        """A scratch repo with tests/<module>.py for each {name: source}, the committed toll file, and its own toll commit."""
        self.n += 1
        root = os.path.join(self.d, name or "tree%d" % self.n)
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

    def opts(self, root, commit, out, **over):
        o = {"--root": root, "--out": out, "--toll-commit": commit, "--toll-path": TOLL, "--sweep-lock": self.sweep_lock,
             "--boot-lock": self.boot_lock, "--min-mem-gib": "0.01", "--standing": self.empty_standing, "--ceiling": "600"}
        for k, v in over.items():
            o["--" + k.replace("_", "-")] = v
        argv = []
        for k, v in o.items():
            if v is None:
                continue
            argv += [k] if v is True else [k, str(v)]
        return argv

    def env(self, **extra):
        e = dict(os.environ, TMPDIR=self.tmp, **GIT_ENV)
        e.update(extra)
        return e

    def drive(self, root, commit, out=None, cwd=None, env=None, extra=(), **over):
        out = out or os.path.join(self.d, "out%d" % self.n)
        self.n += 1
        r = subprocess.run([sys.executable, SWEEP] + self.opts(root, commit, out, **over) + list(extra), cwd=cwd or REPO,
                           env=env or self.env(), capture_output=True, text=True, timeout=180)
        self.assertEqual(r.stderr, "", "the driver wrote to stderr: %r" % r.stderr[:300])
        return r, out

    @staticmethod
    def lines(r):
        return r.stdout.splitlines()

    def toll_sha(self, root):
        with open(os.path.join(root, TOLL), "rb") as fh:
            return sha256_bytes(fh.read())


# ====================================================================================================================== A1
class TestA1TheConsoleAndTheLaws(Scratch):
    def test_the_console_is_one_start_one_end_one_nonzero_per_red_and_nothing_per_pass(self):
        # hand-written: 3 modules, one red -> START modules=3, one NONZERO for test_b_bad (rc 1, class new), END modules_run=3 nonzero=1 new=1
        root, c = self.tree({"test_a_ok": OK_MOD, "test_b_bad": BAD_MOD, "test_c_ok": OK_MOD})
        r, out = self.drive(root, c)
        L = self.lines(r)
        self.assertEqual(r.returncode, 1)
        starts = [l for l in L if l.startswith("DRIVER START")]
        ends = [l for l in L if l.startswith("DRIVER END")]
        self.assertEqual(len(starts), 1)
        self.assertEqual(len(ends), 1)
        self.assertRegex(starts[0], r"^DRIVER START modules=3 ceiling=600s MemAvailable=\d+\.\d\d GiB root=%s clone=yes \| ceiling given by --ceiling$" % re.escape(root))
        self.assertRegex(ends[0], r"^DRIVER END modules_run=3 nonzero=1 new=1 total_seconds=\d+\.\d$")
        nz = [l for l in L if l.startswith("NONZERO")]
        self.assertEqual(len(nz), 1)
        self.assertRegex(nz[0], r"^NONZERO test_b_bad 1 \d+\.\d new$")
        self.assertEqual(L[-1], ends[0])                      # the last line is DRIVER END
        for l in L:                                           # nothing per passing module
            self.assertNotIn("test_a_ok", l)
            self.assertNotIn("test_c_ok", l)
        # the tsv is a file: one row per module with module, rc, seconds, class; logs only for the non-zero module
        with open(os.path.join(out, "sweep.tsv")) as fh:
            rows = [l.rstrip("\n").split("\t") for l in fh if not l.startswith("#")]
        data = {x[0]: x for x in rows if x[0].startswith("test_")}
        self.assertEqual(sorted(data), ["test_a_ok", "test_b_bad", "test_c_ok"])
        self.assertEqual([data[m][1] for m in sorted(data)], ["0", "1", "0"])
        self.assertEqual([data[m][3] for m in sorted(data)], ["pass", "new", "pass"])
        self.assertEqual(sorted(os.listdir(os.path.join(out, "logs"))), ["test_b_bad.log"])
        with open(os.path.join(out, "logs", "test_b_bad.log")) as fh:
            self.assertIn("AssertionError", fh.read())

    def test_control_an_all_green_tree_prints_no_nonzero_and_exits_zero(self):
        root, c = self.tree({"test_a_ok": OK_MOD, "test_c_ok": OK_MOD})
        r, out = self.drive(root, c)
        self.assertEqual(r.returncode, 0)
        self.assertEqual([l for l in self.lines(r) if l.startswith("NONZERO")], [])
        self.assertRegex(self.lines(r)[-1], r"^DRIVER END modules_run=2 nonzero=0 new=0 total_seconds=\d+\.\d$")
        self.assertEqual(os.listdir(os.path.join(out, "logs")), [])

    def test_the_run_laws_reach_the_module_and_the_shim_folder_is_removed(self):
        env_mod = textwrap.dedent('''\
            import os, subprocess, sys, unittest
            class T(unittest.TestCase):
                def test_laws(self):
                    self.assertEqual(os.environ.get("AWIGOS_GUEST_BLOCKED"), "1")
                    self.assertEqual(os.environ.get("PYTHONPATH"), "src:tests")
                    self.assertEqual(os.getcwd(), os.environ["EXPECT_ROOT"])
                    self.assertEqual(os.nice(0), int(os.environ["EXPECT_NICE"]))
                    shim = os.environ["PATH"].split(os.pathsep)[0]
                    self.assertTrue(os.path.basename(shim).startswith("awigos-nossh-"), shim)
                    for tool in ("ssh", "scp"):
                        self.assertEqual(subprocess.run([tool], capture_output=True).returncode, 255, tool)
                    self.assertEqual(sys.stdin.read(), "")
            ''')
        root, c = self.tree({"test_env": env_mod})
        expect_nice = min(19, os.nice(0) + 10)               # `nice -n 10` on top of this process's niceness, capped at 19
        e = self.env(EXPECT_ROOT=root, EXPECT_NICE=str(expect_nice), AWIGOS_GUEST_BLOCKED="0", PYTHONPATH="somewhere-else")
        # CONTROL A: the same module run directly, without the driver, is red: the checks inside it can fail
        direct = subprocess.run([sys.executable, "-m", "unittest", "tests.test_env"], cwd=root, env=e, capture_output=True, text=True,
                                stdin=subprocess.DEVNULL)
        self.assertNotEqual(direct.returncode, 0)
        # THE PLANT-FREE RUN: under the driver the module is green although the caller's AWIGOS_GUEST_BLOCKED was 0
        r, out = self.drive(root, c, env=e)
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertEqual([l for l in self.lines(r) if l.startswith("NONZERO")], [])
        self.assertEqual([x for x in os.listdir(self.tmp) if x.startswith("awigos-nossh-")], [], "the shim folder was not removed")

    def test_each_module_runs_in_its_own_process(self):
        pid_mod = ("import os, unittest\nclass T(unittest.TestCase):\n    def test_pid(self):\n"
                   "        open(os.path.join(os.environ['PIDDIR'], __name__), 'w').write(str(os.getpid()))\n")
        piddir = os.path.join(self.d, "pids")
        os.makedirs(piddir)
        root, c = self.tree({"test_p1": pid_mod, "test_p2": pid_mod, "test_p3": pid_mod})
        r, _ = self.drive(root, c, env=self.env(PIDDIR=piddir))
        self.assertEqual(r.returncode, 0, r.stdout)
        pids = {slurp(os.path.join(piddir, f)) for f in os.listdir(piddir)}
        self.assertEqual(len(os.listdir(piddir)), 3)
        self.assertEqual(len(pids), 3)

    def test_a_held_sweep_lock_makes_it_wait_and_name_that_lock_and_the_boot_lock_comes_second(self):
        root, c = self.tree({"test_a_ok": OK_MOD})
        fd = os.open(self.sweep_lock, os.O_RDWR | os.O_CREAT, 0o666)
        fcntl.flock(fd, fcntl.LOCK_EX)
        p = subprocess.Popen([sys.executable, SWEEP] + self.opts(root, c, os.path.join(self.d, "oL")), stdout=subprocess.PIPE,
                             stderr=subprocess.PIPE, text=True, env=self.env(), cwd=REPO)
        try:
            first = p.stdout.readline().rstrip()
            self.assertEqual(first, "WAITING for the sweep lock: %s is held by another process" % self.sweep_lock)
            time.sleep(0.7)
            self.assertIsNone(p.poll(), "the driver ran on past a held sweep lock")
            self.assertFalse(os.path.exists(os.path.join(self.d, "oL", "sweep.tsv")), "a tsv was written while waiting")
        finally:
            fcntl.flock(fd, fcntl.LOCK_UN)
            os.close(fd)
        rest, err = p.communicate(timeout=60)
        self.assertEqual(p.returncode, 0, rest + err)
        self.assertRegex(rest.splitlines()[0], r"^WAITED \d+(\.\d)? s for the sweep lock: ")
        self.assertIn("DRIVER END modules_run=1 nonzero=0 new=0", rest)

    def test_the_boot_lock_is_taken_second_while_the_sweep_lock_is_already_held(self):
        root, c = self.tree({"test_a_ok": OK_MOD})
        fd = os.open(self.boot_lock, os.O_RDWR | os.O_CREAT, 0o666)
        fcntl.flock(fd, fcntl.LOCK_EX)
        p = subprocess.Popen([sys.executable, SWEEP] + self.opts(root, c, os.path.join(self.d, "oB")), stdout=subprocess.PIPE,
                             stderr=subprocess.PIPE, text=True, env=self.env(), cwd=REPO)
        try:
            first = p.stdout.readline().rstrip()
            self.assertEqual(first, "WAITING for the body-boot lock: %s is held by another process" % self.boot_lock)
            probe = os.open(self.sweep_lock, os.O_RDWR | os.O_CREAT, 0o666)
            with self.assertRaises(BlockingIOError):         # the driver already holds the sweep lock: it takes them in that order
                fcntl.flock(probe, fcntl.LOCK_EX | fcntl.LOCK_NB)
            os.close(probe)
        finally:
            fcntl.flock(fd, fcntl.LOCK_UN)
            os.close(fd)
        rest, err = p.communicate(timeout=60)
        self.assertEqual(p.returncode, 0, rest + err)

    def test_control_no_holder_means_no_waiting_line(self):
        root, c = self.tree({"test_a_ok": OK_MOD})
        r, _ = self.drive(root, c)
        self.assertEqual([l for l in self.lines(r) if l.startswith("WAIT")], [])


# ====================================================================================================================== A1 timeout
class TestA1TheTimeout(Scratch):
    SLEEP = "import time, unittest\nclass T(unittest.TestCase):\n    def test_sleep(self):\n        time.sleep(3)\n"

    def test_a_module_that_sleeps_past_the_timeout_is_recorded_with_rc_124(self):
        root, c = self.tree({"test_a_ok": OK_MOD, "test_s_sleep": self.SLEEP})
        r, out = self.drive(root, c, timeout="1")
        nz = [l for l in self.lines(r) if l.startswith("NONZERO")]
        self.assertEqual(len(nz), 1)
        m = re.match(r"^NONZERO test_s_sleep 124 (\d+(?:\.\d)?) new$", nz[0])      # the property: rc 124 and a time of AT LEAST the timeout, read as a number
        self.assertIsNotNone(m, nz[0])
        self.assertGreaterEqual(float(m.group(1)), 1.0, nz[0])
        with open(os.path.join(out, "sweep.tsv")) as fh:
            self.assertIn("test_s_sleep\t124\t", fh.read())

    def test_control_the_same_module_under_a_long_timeout_passes(self):
        root, c = self.tree({"test_a_ok": OK_MOD, "test_s_sleep": self.SLEEP})
        r, _ = self.drive(root, c, timeout="60")
        self.assertEqual([l for l in self.lines(r) if l.startswith("NONZERO")], [])
        self.assertEqual(r.returncode, 0)


# ====================================================================================================================== A2
class TestA2TheCeiling(Scratch):
    SLOW2 = textwrap.dedent('''\
        import time, unittest
        class T(unittest.TestCase):
            def test_slow(self):
                time.sleep(2)
        ''')

    def test_a_tiny_ceiling_prints_ceiling_hit_and_ends_and_the_generous_control_runs_all(self):
        tree = {"test_a_slow": self.SLOW2, "test_b_ok": OK_MOD, "test_c_ok": OK_MOD}
        root, c = self.tree(tree)
        r, out = self.drive(root, c, ceiling="1")
        L = self.lines(r)
        self.assertEqual(r.returncode, 3)
        hit = [l for l in L if l.startswith("ceiling-hit")]
        self.assertEqual(len(hit), 1)
        # the property: the module it stopped before, an elapsed time of AT LEAST the ceiling (a number, in the printer's own two forms: a whole number or one decimal, tools/test/sweep.py fmt_s), the count not run
        m = re.match(r"^ceiling-hit: stopped before test_b_ok at (\d+(?:\.\d)?)s of a ceiling of 1s; 2 modules were not run$", hit[0])
        self.assertIsNotNone(m, hit[0])
        self.assertGreaterEqual(float(m.group(1)), 1.0, hit[0])
        m = re.match(r"^DRIVER END modules_run=1 nonzero=0 new=0 total_seconds=(\d+(?:\.\d)?) ceiling-hit$", L[-1])
        self.assertIsNotNone(m, L[-1])
        self.assertGreaterEqual(float(m.group(1)), 1.0, L[-1])
        with open(os.path.join(out, "sweep.tsv")) as fh:
            txt = fh.read()
        self.assertNotIn("test_b_ok\t", txt)
        self.assertNotIn("test_c_ok\t", txt)
        # CONTROL: the same tree under a ceiling of 600 runs all three and ends clean
        root2, c2 = self.tree(tree)
        r2, _ = self.drive(root2, c2, ceiling="600")
        self.assertEqual(r2.returncode, 0)
        self.assertRegex(self.lines(r2)[-1], r"^DRIVER END modules_run=3 nonzero=0 new=0 total_seconds=\d+\.\d$")
        self.assertEqual([l for l in self.lines(r2) if l.startswith("ceiling-hit")], [])

    def test_the_ceiling_is_twice_the_previous_total_and_says_where_it_came_from(self):
        root, c = self.tree({"test_a_ok": OK_MOD, "test_b_ok": OK_MOD})
        out = os.path.join(self.d, "oD")
        r1, _ = self.drive(root, c, out=out)
        with open(os.path.join(out, "sweep.tsv")) as fh:
            total = [float(l.split("\t")[1]) for l in fh if l.startswith("TOTAL\t")]
        self.assertEqual(len(total), 1)
        r2, _ = self.drive(root, c, out=out, ceiling=None)
        start = [l for l in self.lines(r2) if l.startswith("DRIVER START")][0]
        m = re.match(r"^DRIVER START modules=2 ceiling=([0-9.]+)s MemAvailable=\d+\.\d\d GiB root=\S+ clone=yes \| ceiling derived from (\S+): TOTAL ([0-9.]+) s x 2$", start)
        self.assertIsNotNone(m, start)
        self.assertEqual(m.group(2), os.path.join(out, "sweep.tsv"))
        self.assertAlmostEqual(float(m.group(1)), 2 * total[0], delta=0.06)
        self.assertTrue(os.path.isfile(os.path.join(out, "sweep.prev.tsv")), "the old tsv was not kept")

    def test_with_no_ceiling_derivable_and_none_given_the_run_refuses_and_takes_no_lock(self):
        root, c = self.tree({"test_a_ok": OK_MOD})
        r, out = self.drive(root, c, ceiling=None)
        self.assertEqual(r.returncode, 2)
        self.assertRegex(r.stdout, r"^REFUSED no ceiling: .*does not exist.*\(give --ceiling or a previous tsv with --prev\)$")
        self.assertFalse(os.path.exists(self.sweep_lock), "a lock file was made by a refused run")
        self.assertFalse(os.path.exists(out))

    def test_a_previous_tsv_that_stopped_is_no_base_for_a_ceiling(self):
        root, c = self.tree({"test_a_slow": self.SLOW2, "test_b_ok": OK_MOD})
        out = os.path.join(self.d, "oS")
        r1, _ = self.drive(root, c, out=out, ceiling="1")
        self.assertEqual(r1.returncode, 3)
        r2, _ = self.drive(root, c, out=out, ceiling=None)
        self.assertEqual(r2.returncode, 2)
        self.assertIn("stopped before the end", r2.stdout)

    def test_the_older_tsv_form_with_an_end_line_is_read_by_prev(self):
        root, c = self.tree({"test_a_ok": OK_MOD})
        old = os.path.join(self.d, "old.tsv")
        with open(old, "w") as fh:
            fh.write("# tree=x modules=2 ceiling=9s\ntest_a\t0\t1.0\n# end modules_run=2 nonzero=0 total_seconds=100.0\n")
        r, _ = self.drive(root, c, ceiling=None, prev=old, extra=["--dry-run"])
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertIn("ceiling     200s  (derived from %s: TOTAL 100 s x 2)" % old, r.stdout)
        # CONTROL: a file with no total at all is refused
        bare = os.path.join(self.d, "bare.tsv")
        with open(bare, "w") as fh:
            fh.write("test_a\t0\t1.0\n")
        r2, _ = self.drive(root, c, ceiling=None, prev=bare, extra=["--dry-run"])
        self.assertEqual(r2.returncode, 2)
        self.assertIn("has no TOTAL line", r2.stdout)


# ====================================================================================================================== A3
class TestA3TheToll(Scratch):
    def _tree(self):
        return self.tree({"test_a_rewrite": REWRITE_MOD, "test_b_ok": OK_MOD})

    def test_the_toll_file_the_run_rewrote_is_equal_to_its_commit_after_the_run(self):
        root, c = self._tree()
        side = os.path.join(self.d, "side.txt")
        want = sha256_bytes(TOLL_BODY.encode())
        # the plant's premise, driven: the module alone leaves the file rewritten and the tree dirty
        subprocess.run([sys.executable, "-m", "unittest", "tests.test_a_rewrite"], cwd=root, env=self.env(SIDE=side), capture_output=True,
                       stdin=subprocess.DEVNULL, check=True)
        self.assertNotEqual(self.toll_sha(root), want)
        self.assertIn(TOLL, self.git(root, "status", "--porcelain").stdout)
        # the driver run restores it and unstages it
        r, _ = self.drive(root, c, env=self.env(SIDE=side))
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertNotEqual(slurp(side), want, "the module did not rewrite the file during the run")
        self.assertEqual(self.toll_sha(root), want)
        self.assertEqual(self.git(root, "status", "--porcelain").stdout, "")
        self.assertEqual(self.git(root, "diff", "--cached", "--stat").stdout, "")
        toll_line = [l for l in self.lines(r) if l.startswith("TOLL")]
        self.assertEqual(toll_line, ["TOLL restored %s from %s and unstaged it; sha256 %s" % (TOLL, c, want)])
        self.assertLess([i for i, l in enumerate(self.lines(r)) if l.startswith("TOLL")][0],
                        [i for i, l in enumerate(self.lines(r)) if l.startswith("DRIVER END")][0])

    def test_the_toll_file_is_restored_after_a_ceiling_hit_too(self):
        slow = REWRITE_MOD.replace("open(os.environ", "__import__('time').sleep(2); open(os.environ")
        root, c = self.tree({"test_a_rewrite": slow, "test_b_ok": OK_MOD})
        r, _ = self.drive(root, c, env=self.env(SIDE=os.path.join(self.d, "side2.txt")), ceiling="1")
        self.assertEqual(r.returncode, 3)
        self.assertIn("ceiling-hit", r.stdout)
        self.assertEqual(self.toll_sha(root), sha256_bytes(TOLL_BODY.encode()))
        self.assertEqual(self.git(root, "status", "--porcelain").stdout, "")

    def test_an_interrupt_restores_the_toll_file_ends_the_run_and_leaves_no_child(self):
        name = "test_zz_hang_%d" % os.getpid()
        started = os.path.join(self.d, "started")
        hang = textwrap.dedent('''\
            import os, time, unittest
            class T(unittest.TestCase):
                def test_hang(self):
                    open(os.path.join("planning", "evidence", "TOLL.txt"), "w").write("REWRITTEN BY A MODULE\\n")
                    open(os.environ["STARTED"], "w").write("1")
                    time.sleep(60)
            ''')
        root, c = self.tree({"test_a_ok": OK_MOD, name: hang})
        p = subprocess.Popen([sys.executable, SWEEP] + self.opts(root, c, os.path.join(self.d, "oI")), stdout=subprocess.PIPE,
                             stderr=subprocess.PIPE, text=True, env=self.env(STARTED=started), cwd=REPO)
        deadline = time.time() + 30
        while not os.path.exists(started) and time.time() < deadline:
            time.sleep(0.1)
        self.assertTrue(os.path.exists(started), "the hanging module never started")
        self.assertNotEqual(self.toll_sha(root), sha256_bytes(TOLL_BODY.encode()))      # it is dirty mid-run
        p.send_signal(signal.SIGINT)
        out, err = p.communicate(timeout=60)
        self.assertEqual(p.returncode, 130, out + err)
        self.assertRegex(out.splitlines()[-1], r"^DRIVER END modules_run=1 nonzero=0 new=0 total_seconds=\d+\.\d interrupted$")
        self.assertEqual(self.toll_sha(root), sha256_bytes(TOLL_BODY.encode()))
        self.assertEqual(self.git(root, "status", "--porcelain").stdout, "")
        left = ""
        for _ in range(30):
            left = subprocess.run(["ps", "-eo", "args"], capture_output=True, text=True).stdout
            if "tests." + name not in left:
                break
            time.sleep(0.1)
        self.assertNotIn("tests." + name, left, "the interrupted module's process is still alive")

    def test_a_restore_that_cannot_be_made_is_loud_and_exits_4(self):
        root, c = self.tree({"test_a_ok": OK_MOD})
        r, _ = self.drive(root, c, toll_commit="0123456789abcdef0123456789abcdef01234567")
        self.assertEqual(r.returncode, 4)
        self.assertEqual(len([l for l in self.lines(r) if l.startswith("TOLL restore FAILED")]), 1)
        self.assertRegex(self.lines(r)[-1], r"^DRIVER END modules_run=1 nonzero=0 new=0 ")


# ====================================================================================================================== A4
class TestA4TheClasses(Scratch):
    def _modules(self):
        counted = lambda tag, first_red: textwrap.dedent('''\
            import os, unittest
            LOG = os.path.join(os.environ["RUNLOG"], "%s")
            class T(unittest.TestCase):
                def test_it(self):
                    n = len(open(LOG).read().split()) if os.path.exists(LOG) else 0
                    open(LOG, "a").write("x ")
                    if %s:
                        self.fail("red on run %%d" %% (n + 1))
            ''' % (tag, first_red))
        return {
            "test_f_flaky": counted("flaky", "n == 0"),
            "test_g_alwaysred": counted("always", "True"),
            "test_h_unlisted": counted("unlisted", "n == 0"),
            "test_i_standing": counted("standing", "True"),
            "test_j_cloneonly": counted("clone", "True"),
            "test_k_green": counted("green", "False"),
        }

    def _standing(self):
        p = os.path.join(self.d, "standing-scratch.txt")
        with open(p, "w") as fh:
            fh.write("ROOT /nonexistent/the-real-root\n"
                     "# scratch classes\n"
                     "FLAKE test_f_flaky | red once | plant\n"
                     "FLAKE test_g_alwaysred | flake-listed and always red | plant\n"
                     "STANDING test_i_standing | standing red | plant\n"
                     "CLONE-ONLY test_j_cloneonly | red only on a clone | plant\n")
        return p

    def _runs(self, tag):
        p = os.path.join(self.d, "runlog")
        return len(slurp(os.path.join(p, tag)).split()) if os.path.exists(os.path.join(p, tag)) else 0

    def test_each_red_prints_its_class_and_a_flake_is_rerun_alone_once_with_both_results_on_its_row(self):
        os.makedirs(os.path.join(self.d, "runlog"))
        root, c = self.tree(self._modules())
        r, out = self.drive(root, c, standing=self._standing(), env=self.env(RUNLOG=os.path.join(self.d, "runlog")))
        nz = [l for l in self.lines(r) if l.startswith("NONZERO")]
        pat = [r"^NONZERO test_f_flaky 1 \d+\.\d flake rc1=1 rc2=0$",
               r"^NONZERO test_g_alwaysred 1 \d+\.\d new rc1=1 rc2=1 flake-listed-and-red-on-the-re-run-too$",
               r"^NONZERO test_h_unlisted 1 \d+\.\d new$",
               r"^NONZERO test_i_standing 1 \d+\.\d standing$",
               r"^NONZERO test_j_cloneonly 1 \d+\.\d clone-only$"]
        self.assertEqual(len(nz), 5, nz)
        for line, rx in zip(nz, pat):
            self.assertRegex(line, rx)
        self.assertRegex(self.lines(r)[-1], r"^DRIVER END modules_run=6 nonzero=5 new=2 total_seconds=\d+\.\d$")
        self.assertEqual(r.returncode, 1)
        # re-run ONCE and ALONE: the flake-listed modules ran twice, every other module once
        self.assertEqual([self._runs(t) for t in ("flaky", "always", "unlisted", "standing", "clone", "green")], [2, 2, 1, 1, 1, 1])
        with open(os.path.join(out, "sweep.tsv")) as fh:
            rows = {l.split("\t")[0]: l.rstrip("\n").split("\t") for l in fh if l.startswith("test_")}
        self.assertEqual(rows["test_f_flaky"][1], "1")                    # rc1 is kept, never replaced by the green re-run
        self.assertTrue(rows["test_f_flaky"][4].startswith("0/"))
        self.assertEqual(rows["test_h_unlisted"][4], "-")
        self.assertTrue(os.path.isfile(os.path.join(out, "logs", "test_f_flaky.rerun.log")))
        self.assertFalse(os.path.isfile(os.path.join(out, "logs", "test_h_unlisted.rerun.log")))

    def test_a_clone_only_red_is_new_when_clone_no_and_clone_only_when_clone_yes(self):
        root, c = self.tree(self._modules())
        logs = []
        for i in (1, 2):                                      # a fresh run log per driver run: the flaky modules red once per run
            logs.append(os.path.join(self.d, "runlog%d" % i))
            os.makedirs(logs[-1])
        r, _ = self.drive(root, c, standing=self._standing(), env=self.env(RUNLOG=logs[0]))
        self.assertRegex(self.lines(r)[0], r" root=%s clone=yes \| " % re.escape(root))
        self.assertRegex([l for l in self.lines(r) if l.startswith("NONZERO test_j")][0], r"^NONZERO test_j_cloneonly 1 \d+\.\d clone-only$")
        r2, _ = self.drive(root, c, standing=self._standing(), env=self.env(RUNLOG=logs[1]), real_root=root)
        self.assertRegex(self.lines(r2)[0], r" root=%s clone=no \| " % re.escape(root))
        self.assertEqual([l for l in self.lines(r2) if l.startswith("NOTE")], [])
        self.assertRegex([l for l in self.lines(r2) if l.startswith("NONZERO test_j")][0], r"^NONZERO test_j_cloneonly 1 \d+\.\d new$")
        self.assertRegex(self.lines(r2)[-1], r"nonzero=5 new=3 ")

    def test_clone_is_decided_by_the_root_line_of_the_data_file_and_real_root_overrides_it(self):
        root, c = self.tree({"test_a_ok": OK_MOD})
        p = os.path.join(self.d, "standing-root.txt")
        with open(p, "w") as fh:
            fh.write("ROOT %s\n" % root)                          # the file says THIS tree is the real root
        r, _ = self.drive(root, c, standing=p)
        self.assertRegex(self.lines(r)[0], r" clone=no \| ")
        r2, _ = self.drive(root, c, standing=p, real_root="/nonexistent/elsewhere")
        self.assertRegex(self.lines(r2)[0], r" clone=yes \| ")
        self.assertEqual(self.drive(root, c, standing=p, extra=["--dry-run"])[0].stdout.count("clone=no"), 1)

    def test_every_unreadable_line_of_the_data_file_is_refused_naming_file_and_line(self):
        root, c = self.tree({"test_a_ok": OK_MOD})
        cases = [
            ("FLAKE test_x | a reason\n", 3, "want `CLASS module | reason | source`"),
            ("MAYBE test_x | r | s\n", 3, "class must be one of STANDING/FLAKE/CLONE-ONLY"),
            ("FLAKE not_a_test | r | s\n", 3, "is not a test module name"),
            ("FLAKE test_x | r |  \n", 3, "want `CLASS module | reason | source`"),
            ("FLAKE test_x | r | s\nSTANDING test_x | r | s\n", 4, "is already on line 3"),
            ("FLAKE test_x extra | r | s\n", 3, "class must be one of"),
            ("ROOT /somewhere/else\n", 3, "a second ROOT line (the first is on line 2)"),
            ("ROOT relative/path\n", 3, "a second ROOT line"),
        ]
        for text, line, why in cases:
            p = os.path.join(self.d, "bad.txt")
            with open(p, "w") as fh:
                fh.write("# header\nROOT /nonexistent/the-real-root\n" + text)
            r, _ = self.drive(root, c, standing=p)
            self.assertEqual(r.returncode, 2, text)
            self.assertIn("%s:%d" % (p, line), r.stdout, text)
            self.assertIn(why, r.stdout, text)
        # a ROOT line that is not absolute, and a file with no ROOT line at all, are refused too
        p = os.path.join(self.d, "bad-root.txt")
        with open(p, "w") as fh:
            fh.write("# header\nROOT relative/path\n")
        r, _ = self.drive(root, c, standing=p)
        self.assertEqual(r.returncode, 2)
        self.assertIn("%s:2" % p, r.stdout)
        self.assertIn("ROOT wants an absolute path", r.stdout)
        p = os.path.join(self.d, "no-root.txt")
        with open(p, "w") as fh:
            fh.write("# header\nFLAKE test_x | r | s\n")
        r, _ = self.drive(root, c, standing=p)
        self.assertEqual(r.returncode, 2)
        self.assertIn("has no ROOT line", r.stdout)
        # CONTROL: the same header with one good line parses and the run goes ahead
        p = os.path.join(self.d, "good.txt")
        with open(p, "w") as fh:
            fh.write("# header\nROOT /nonexistent/the-real-root\nFLAKE test_x | r | s\n")
        r, _ = self.drive(root, c, standing=p)
        self.assertEqual(r.returncode, 0, r.stdout)

    def test_with_the_shipped_file_a_red_of_the_former_standing_fingerprint_module_prints_new_and_a_clone_only_name_still_reads_its_class(self):
        # C9-MAINT-30: the five former STANDING lines left the shipped file (all rc 0 in the sweep of board 7226), so a red of
        # test_c8_p19b_fingerprint_ii_a prints `new`, as does its look-alike
        root, c = self.tree({"test_c8_p19b_fingerprint_ii_a": BAD_MOD, "test_c8_p19b_fingerprint_ii_b": BAD_MOD, "test_ok": OK_MOD})
        r, _ = self.drive(root, c, standing=STANDING)
        nz = [l for l in self.lines(r) if l.startswith("NONZERO")]
        self.assertEqual(len(nz), 2, nz)
        self.assertRegex(nz[0], r"^NONZERO test_c8_p19b_fingerprint_ii_a 1 \d+\.\d new$")
        self.assertRegex(nz[1], r"^NONZERO test_c8_p19b_fingerprint_ii_b 1 \d+\.\d new$")
        self.assertRegex(self.lines(r)[-1], r"nonzero=2 new=2 ")
        # POSITIVE CONTROL: the same driver and the same shipped file read a class out of it (a red of a CLONE-ONLY name prints
        # `clone-only` on a scratch tree), so the test cannot pass on an empty or unread file
        root, c = self.tree({"test_instr_public_claims": BAD_MOD, "test_ok": OK_MOD})
        r, _ = self.drive(root, c, standing=STANDING)
        nz = [l for l in self.lines(r) if l.startswith("NONZERO")]
        self.assertEqual(len(nz), 1, nz)
        self.assertRegex(nz[0], r"^NONZERO test_instr_public_claims 1 \d+\.\d clone-only$")
        self.assertRegex(self.lines(r)[-1], r"nonzero=1 new=0 ")

    def test_the_shipped_data_file_parses_counts_what_was_written_and_names_only_modules_that_exist(self):
        mod = load_tool(SWEEP, "maint23_sweep")
        root_line, entries = mod.parse_standing(STANDING)
        self.assertTrue(os.path.isabs(root_line))
        self.assertEqual(slurp(STANDING).split("\n")[0], "ROOT " + root_line)          # the ROOT line is the file's first line
        for name, (cls, reason, source, line) in entries.items():
            self.assertTrue(os.path.isfile(os.path.join(HERE, name + ".py")), "%s names a module that does not exist" % name)
            self.assertTrue(reason and source, name)
        by = {c: sorted(n for n, e in entries.items() if e[0] == c) for c in ("STANDING", "CLONE-ONLY", "FLAKE")}
        # what the manager ruled (board 7108; 7226 for the five that left STANDING), counted by hand: 0 + 2 + 4
        self.assertEqual(by["STANDING"], [])
        self.assertEqual(by["CLONE-ONLY"], ["test_instr_public_claims", "test_p4b_cell_census"])
        self.assertEqual(by["FLAKE"], ["test_c7_maint_body_boot_guard", "test_c8_p0a_iii_identity_token", "test_c9_p9c_the_needs_measured",
                                       "test_ep28c_w8"])
        self.assertEqual(len(entries), 6)


# ====================================================================================================================== A5
class TestA5TheDryRunAndTheFloor(Scratch):
    def test_the_dry_run_prints_the_plan_takes_no_lock_runs_nothing_and_writes_nothing(self):
        side = os.path.join(self.d, "side.txt")
        root, c = self.tree({"test_a_rewrite": REWRITE_MOD, "test_b_ok": OK_MOD})
        out = os.path.join(self.d, "oDry")
        held = []
        for path in (self.sweep_lock, self.boot_lock):        # both locks held by the test: a driver that took one would hang here
            fd = os.open(path, os.O_RDWR | os.O_CREAT, 0o666)
            fcntl.flock(fd, fcntl.LOCK_EX)
            held.append(fd)
        try:
            r, _ = self.drive(root, c, out=out, env=self.env(SIDE=side), extra=["--dry-run"])
        finally:
            for fd in held:
                os.close(fd)
        self.assertEqual(r.returncode, 0, r.stdout)
        t = r.stdout
        self.assertIn("modules     2  (", t)
        self.assertIn("ceiling     600s  (given by --ceiling)", t)
        self.assertIn("locks       1 %s  then  2 %s" % (self.sweep_lock, self.boot_lock), t)
        self.assertIn("awigos-nossh-XXXXXX (ssh and scp exit 255)", t)
        self.assertIn("git checkout %s -- %s; git restore --staged" % (c, TOLL), t)
        self.assertIn("nice -n 10 timeout 900 python3 -m unittest tests.<module>", t)
        self.assertRegex(t, r"floor       MemAvailable \d+\.\d\d GiB against the 0\.01 GiB floor: ok")
        self.assertFalse(os.path.exists(out), "the dry run made the out folder")
        self.assertFalse(os.path.exists(side), "the dry run ran a module")
        self.assertEqual(self.toll_sha(root), sha256_bytes(TOLL_BODY.encode()))
        self.assertEqual([x for x in os.listdir(self.tmp)], [], "the dry run left something in TMPDIR")
        # CONTROL: the same arguments without --dry-run run the modules (the check can see a run)
        r2, out2 = self.drive(root, c, out=out, env=self.env(SIDE=side))
        self.assertTrue(os.path.exists(side))
        self.assertTrue(os.path.isfile(os.path.join(out, "sweep.tsv")))

    def test_the_driver_refuses_under_the_memory_floor_and_says_so_and_runs_nothing(self):
        side = os.path.join(self.d, "side.txt")
        root, c = self.tree({"test_a_rewrite": REWRITE_MOD})
        out = os.path.join(self.d, "oFloor")
        r, _ = self.drive(root, c, out=out, env=self.env(SIDE=side), min_mem_gib="100000")
        self.assertEqual(r.returncode, 2)
        self.assertRegex(r.stdout.strip(), r"^REFUSED MemAvailable \d+\.\d\d GiB is under the 100000 GiB floor; nothing was run$")
        self.assertFalse(os.path.exists(side))
        self.assertFalse(os.path.exists(out))
        # CONTROL: a floor the host meets runs
        r2, _ = self.drive(root, c, out=out, env=self.env(SIDE=side), min_mem_gib="0.01")
        self.assertEqual(r2.returncode, 0, r2.stdout)
        self.assertTrue(os.path.exists(side))
        # the dry run on a host under the floor reports it and is still a dry run
        r3, _ = self.drive(root, c, env=self.env(SIDE=side), min_mem_gib="100000", extra=["--dry-run"])
        self.assertEqual(r3.returncode, 0)
        self.assertIn("a run started now would be REFUSED", r3.stdout)

    def test_the_laws_defaults_are_pinned_from_the_plan_not_read_back(self):
        mod = load_tool(SWEEP, "maint23_sweep_defaults")
        self.assertEqual(mod.DEFAULT_FLOOR_GIB, 1.5)
        self.assertEqual(mod.DEFAULT_TIMEOUT_S, 900)
        self.assertEqual(mod.DEFAULT_SWEEP_LOCK, "/tmp/awigos-sweep.lock")
        self.assertEqual(mod.DEFAULT_BOOT_LOCK, "/tmp/awigos-body-boot.lock")
        self.assertEqual(mod.DEFAULT_TOLL_COMMIT, "b07603b3")
        self.assertEqual(mod.DEFAULT_TOLL_PATH, "planning/evidence/C8-EVERY-ACT-CARRIES-ITS-RULE-SET-DIGEST/A4-TOLL.txt")
        self.assertEqual(mod.DEFAULT_STANDING, STANDING)
        a = mod.parser().parse_args(["--root", "r", "--out", "o"])
        self.assertEqual((a.min_mem_gib, a.timeout, a.sweep_lock, a.boot_lock, a.toll_commit), (1.5, 900, "/tmp/awigos-sweep.lock",
                         "/tmp/awigos-body-boot.lock", "b07603b3"))


# ====================================================================================================================== A6 the runner
class TestA6TheRunner(Scratch):
    TWO_TESTS = textwrap.dedent('''\
        import unittest
        class T(unittest.TestCase):
            def test_fine(self):
                self.assertTrue(True)
            def test_wrong(self):
                self.assertEqual("left", "right")
        ''')

    def run_tool(self, root, *args, cwd=None, env=None):
        r = subprocess.run([sys.executable, RUN] + list(args), cwd=cwd or REPO, env=env or self.env(), capture_output=True, text=True,
                           timeout=120)
        self.assertEqual(r.stderr, "", r.stderr[:300])
        return r

    def test_a_pass_is_one_line_and_a_red_names_the_id_the_line_to_open_and_the_assertion(self):
        root, _ = self.tree({"test_ok": OK_MOD, "test_two": self.TWO_TESTS})
        ok = self.run_tool(root, "test_ok", "--root", root)
        self.assertEqual(ok.returncode, 0)
        self.assertEqual(len(ok.stdout.splitlines()), 1)
        self.assertRegex(ok.stdout, r"^PASS 1 tests \d+\.\d\ds \[test_ok\]\n$")
        bad = self.run_tool(root, "test_two", "--root", root)
        self.assertEqual(bad.returncode, 1)
        L = bad.stdout.splitlines()
        self.assertEqual(len(L), 2)
        self.assertEqual(L[0], "FAIL 1 of 2 [test_two]")
        self.assertEqual(L[1], "  tests.test_two.T.test_wrong  tests/test_two.py:6  AssertionError: 'left' != 'right'")

    def test_the_state_file_is_under_tmpdir_and_never_in_the_repo_and_again_re_runs_only_the_failed_test(self):
        root, _ = self.tree({"test_two": self.TWO_TESTS})
        self.run_tool(root, "test_two", "--root", root)
        made = [x for x in os.listdir(self.tmp) if x.startswith("awigos-test-last-fail-")]
        self.assertEqual(len(made), 1)
        self.assertEqual(sorted(os.listdir(root)), [".git", "planning", "tests"])               # no .cx and no state file in the tree
        self.assertFalse(os.path.exists(os.path.join(REPO, ".cx")))
        again = self.run_tool(root, "--again", "--root", root)
        self.assertEqual(again.stdout.splitlines()[0], "FAIL 1 of 1 [test_two]")                # one test re-run, not both
        # a fixed test: --again passes with one line
        with open(os.path.join(root, "tests", "test_two.py"), "w") as fh:
            fh.write(self.TWO_TESTS.replace('"left", "right"', '"same", "same"'))
        fixed = self.run_tool(root, "--again", "--root", root)
        self.assertRegex(fixed.stdout, r"^PASS 1 tests \d+\.\d\ds \[test_two\]\n$")
        # CONTROL (the guard can fail): a TMPDIR inside the repo is not used, the state still lands outside it
        inside = os.path.join(root, "planning", "evidence")
        mod = load_tool(RUN, "maint23_run_state")
        saved = os.environ.get("TMPDIR")
        os.environ["TMPDIR"] = inside
        try:
            fallback = mod.state_path(root)
        finally:
            if saved is None:
                del os.environ["TMPDIR"]
            else:
                os.environ["TMPDIR"] = saved
        self.addCleanup(lambda: os.path.exists(fallback) and os.unlink(fallback))
        self.assertEqual(os.path.dirname(fallback), "/tmp")
        self.run_tool(root, "test_two", "--root", root, env=self.env(TMPDIR=inside))
        self.assertEqual(os.listdir(inside), ["TOLL.txt"])
        self.assertTrue(os.path.exists(fallback))

    def test_the_estate_environment_is_wired_in_and_minus_w_error_is_not_passed(self):
        env_mod = textwrap.dedent('''\
            import os, unittest, warnings
            class T(unittest.TestCase):
                def test_env(self):
                    self.assertEqual(os.environ.get("AWIGOS_GUEST_BLOCKED"), os.environ["EXPECT_GGB"])
                    self.assertEqual(os.environ.get("PYTHONPATH"), "src:tests")
                    self.assertEqual(os.getcwd(), os.environ["EXPECT_ROOT"])
                def test_a_deprecation_warning_is_not_an_error(self):
                    warnings.warn("old", DeprecationWarning)
            ''')
        root, _ = self.tree({"test_env": env_mod})
        base = {k: v for k, v in os.environ.items() if k != "AWIGOS_GUEST_BLOCKED"}
        e1 = dict(base, TMPDIR=self.tmp, EXPECT_ROOT=root, EXPECT_GGB="1")
        r1 = self.run_tool(root, "test_env", "--root", root, cwd="/tmp", env=e1)               # unset by the caller -> 1
        self.assertEqual(r1.returncode, 0, r1.stdout)
        e2 = dict(e1, AWIGOS_GUEST_BLOCKED="0", EXPECT_GGB="0", PYTHONPATH="somewhere")           # set by the caller -> kept
        r2 = self.run_tool(root, "test_env", "--root", root, cwd="/tmp", env=e2)
        self.assertEqual(r2.returncode, 0, r2.stdout)
        # CONTROL: the same module under `-W error`, which the runner does not pass, is red
        w = subprocess.run([sys.executable, "-W", "error", "-m", "unittest", "tests.test_env"], cwd=root,
                           env=dict(e1, PYTHONPATH="src:tests", AWIGOS_GUEST_BLOCKED="1"), capture_output=True, text=True,
                           stdin=subprocess.DEVNULL)
        self.assertNotEqual(w.returncode, 0)

    def test_the_target_forms_resolve_to_one_module_and_an_unknown_target_is_refused(self):
        root, _ = self.tree({"test_ok": OK_MOD})
        seen = set()
        for target in ("test_ok", "tests.test_ok", "test_ok.py", "tests/test_ok.py", os.path.join(root, "tests", "test_ok.py")):
            r = self.run_tool(root, target, "--root", root, cwd="/tmp")
            self.assertEqual(r.returncode, 0, (target, r.stdout))
            seen.add(re.sub(r"\d+\.\d\ds", "Ns", r.stdout))
        self.assertEqual(seen, {"PASS 1 tests Ns [test_ok]\n"})
        r = self.run_tool(root, "test_nosuch", "--root", root)
        self.assertEqual(r.returncode, 3)
        self.assertTrue(r.stdout.startswith("NO SUCH TEST MODULE [test_nosuch]"))
        self.assertEqual(self.run_tool(root).returncode, 3)

    def test_the_runner_and_the_driver_give_the_same_output_from_the_root_from_tests_and_from_tmp(self):
        root, c = self.tree({"test_ok": OK_MOD, "test_two": self.TWO_TESTS})
        mask = lambda s: re.sub(r"\d+\.\d+", "N", s)
        # THE RUNNER, a pass and a red, from three directories with the target spelled differently
        cases = [(root, "test_ok"), (os.path.join(root, "tests"), "tests/test_ok.py"), ("/tmp", "tests.test_ok")]
        outs = {mask(self.run_tool(root, t, "--root", root if d == "/tmp" else ("." if d == root else ".."), cwd=d).stdout) for d, t in cases}
        self.assertEqual(outs, {"PASS 1 tests Ns [test_ok]\n"})
        reds = {self.run_tool(root, "test_two", "--root", root if d == "/tmp" else ("." if d == root else ".."), cwd=d).stdout
                for d in (root, os.path.join(root, "tests"), "/tmp")}
        self.assertEqual(len(reds), 1, reds)
        # THE DRIVER, from the same three directories, root given as `.`, `..` and an absolute path
        outputs = []
        for d, rt in ((root, "."), (os.path.join(root, "tests"), ".."), ("/tmp", root)):
            out = os.path.join(self.d, "o3d%d" % len(outputs))
            r = subprocess.run([sys.executable, SWEEP, "--root", rt, "--out", out, "--ceiling", "600", "--toll-commit", c, "--toll-path", TOLL,
                                "--sweep-lock", self.sweep_lock, "--boot-lock", self.boot_lock, "--min-mem-gib", "0.01",
                                "--standing", self.empty_standing], cwd=d, env=self.env(), capture_output=True, text=True, timeout=120)
            self.assertEqual(r.stderr, "")
            outputs.append(mask(r.stdout))
        self.assertEqual(len(set(outputs)), 1, outputs)
        self.assertIn("NONZERO test_two 1 N new", outputs[0])

    def test_run_py_is_a_marked_copy_whose_kept_function_is_verbatim_and_the_outside_file_is_unchanged(self):
        with open(RUN, encoding="utf-8") as fh:
            text = fh.read()
        for needle in ("<HOME>/Documents/Cursor/tools/coding-auto/cx/testkit.py",
                       "ae29cae56178f2fcfd42f6033c66bacece7a3232ee129baeed43aa5fef9bc41d", "CHANGES, NAMED", "(a) THE STATE FILE",
                       "(b) THE ESTATE'S ENVIRONMENT", "(c) `-W error` IS NOT PASSED"):
            self.assertIn(needle, text)
        self.assertNotIn('"-W", "error"', text)
        self.assertNotIn(".cx", text.split('"""', 2)[2])           # no state folder in the code (the docstring above names the old one)
        if not os.path.isfile(OUTSIDE_TESTKIT):
            self.skipTest("the outside tree is not on this machine; the copy's verbatim function cannot be compared")
        with open(OUTSIDE_TESTKIT, "rb") as fh:
            self.assertEqual(sha256_bytes(fh.read()), "ae29cae56178f2fcfd42f6033c66bacece7a3232ee129baeed43aa5fef9bc41d")
        import ast

        def body(path, fn):
            src = slurp(path)
            for node in ast.parse(src).body:
                if isinstance(node, ast.FunctionDef) and node.name == fn:
                    return ast.get_source_segment(src, node)
            self.fail("%s has no %s" % (path, fn))
        self.assertEqual(body(RUN, "parse_unittest"), body(OUTSIDE_TESTKIT, "parse_unittest"))


# ====================================================================================================================== A7
class TestA7NothingElseMoves(Scratch):
    def test_tools_test_has_no_package_marker_and_holds_the_files_its_unit_put_there(self):
        names = set(os.listdir(os.path.join(REPO, "tools", "test")))
        self.assertNotIn("__init__.py", names)
        self.assertLessEqual({"gate-always.txt", "gate.py", "run.py", "runhost.sh", "standing.txt", "sweep.py"}, names)

    def test_a_tools_folder_leading_sys_path_does_not_shadow_the_stdlib_test_package(self):
        code = "import sys; sys.path.insert(0, %r); import test; print(test.__file__)" % os.path.join(REPO, "tools")
        r = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, cwd="/tmp")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertNotIn(os.path.join(REPO, "tools"), r.stdout)
        # CONTROL: with a package marker the folder WOULD shadow it (so the absence of the marker is what keeps it clean)
        shadow = os.path.join(self.d, "tools")
        os.makedirs(os.path.join(shadow, "test"))
        open(os.path.join(shadow, "test", "__init__.py"), "w").close()
        r2 = subprocess.run([sys.executable, "-c", "import sys; sys.path.insert(0, %r); import test; print(test.__file__)" % shadow],
                            capture_output=True, text=True, cwd="/tmp")
        self.assertIn(shadow, r2.stdout)

    def test_no_state_folder_was_made_in_the_repo(self):
        self.assertFalse(os.path.exists(os.path.join(REPO, ".cx")))


if __name__ == "__main__":
    unittest.main()
