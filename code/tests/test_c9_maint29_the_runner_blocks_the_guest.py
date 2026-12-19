# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: test · OS-architecture vocabulary
# (a one-line test runner that runs a regression module in its own process with an ssh-and-scp shim folder first
# on PATH so the lab guest is not reached, or, when asked, takes the estate's two run locks and a memory floor first;
# a regression module with plants that make each check red). NON-GOAL: no offensive capability. HOST ONLY: no guest,
# no boot, no real ssh; every run is the runner as a process on a scratch tree, with SCRATCH lock files and a SCRATCH
# ssh script first on PATH, never the real lock files. Validated by running the module. Full declaration: SCOPE-STATEMENT.md.
"""C9-MAINT-29 acceptance A2 - THE ONE-LINE RUNNER BLOCKS THE GUEST LIKE THE SWEEP DRIVER AND TAKES THE LOCKS WHEN ASKED
(planning/exec/C9-MAINT-29-THE-ONE-LINE-RUNNER-BLOCKS-THE-GUEST-LIKE-THE-SWEEP-DRIVER-AND-TAKES-THE-LOCKS-WHEN-ASKED.md, plan sha256
7dd230d32bb28c99c6fe7feb011dc0f162a93c4724a8ce085b1a24a9f6d0a6cb).

tools/test/run.py is driven as a process on a scratch tree of a few tiny modules. The probe module calls `ssh` and `scp` and records the exit codes,
the first PATH entry and AWIGOS_GUEST_BLOCKED. A scratch folder holding an `ssh` and an `scp` that exit 7 is put FIRST on the caller's PATH, so the real
ssh is never reachable: under the default run the runner's own shim (exit 255) is in front of it and the probe sees 255; under --guest the probe sees
the scratch scripts (7). The lock files are scratch paths; the real /tmp lock files are never named. Every expected line is written by hand from the
plan's section 3, none is read back from the tool.

Each check is a function of the runner's path: the live runner must pass it, and a MUTANT of the live runner (one string of its source replaced, the
replacement asserted to occur exactly the stated number of times, so a refactor cannot leave the mutant equal to the original) must fail it. A check
that no mutant can turn red is not written.

  A2 (i)   default run: probe sees 255, the shim folder first on PATH is gone after the run (also after a red), AWIGOS_GUEST_BLOCKED kept; with --guest the
           probe sees the scratch scripts and no variable, the pass line ends GUEST
  A2 (ii)  --guest, a scratch lock held: the runner waits and names it (each lock), takes the sweep lock first, and does not wait with no holder
  A2 (iii) --guest, a floor above MemAvailable: REFUSED, nothing run, both locks free after; a floor under it runs
  A2 (iv)  the default pass line, fail line and --again are byte-equal to the pre-edit runner's; bad arguments are refused with the usage line
  A2 (v)   the same output from the root, from tests/ and from /tmp, both modes
  A1       the shim is IMPORTED from tools/test/sweep.py by a path from __file__, never copied; the docstring and the usage line say the variable alone
           is not a block; tools/test holds run.py, standing.txt and sweep.py (a file added beside them by another unit is not this module's)
"""
import fcntl
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
RUN = os.path.join(REPO, "tools", "test", "run.py")           # tools/test/run.py
SWEEP = os.path.join(REPO, "tools", "test", "sweep.py")

PROBE = ('import os, subprocess, unittest\n'
         'class T(unittest.TestCase):\n'
         '    def test_probe(self):\n'
         '        rc = subprocess.run(["ssh", "somewhere"], capture_output=True).returncode\n'
         '        rc2 = subprocess.run(["scp", "a", "b"], capture_output=True).returncode\n'
         '        with open(os.environ["PROBE_OUT"], "w") as fh:\n'
         '            fh.write("ssh_rc=%d scp_rc=%d path0=%s ggb=%s\\n" % (rc, rc2, os.environ["PATH"].split(os.pathsep)[0], '
         'os.environ.get("AWIGOS_GUEST_BLOCKED", "<absent>")))\n')
OK_MOD = "import unittest\nclass T(unittest.TestCase):\n    def test_ok(self):\n        self.assertTrue(True)\n"
BAD_MOD = "import unittest\nclass T(unittest.TestCase):\n    def test_red(self):\n        self.assertEqual(1, 2)\n"
RED_LINE = "FAIL 1 of 1 [test_bad]\n  tests.test_bad.T.test_red  tests/test_bad.py:4  AssertionError: 1 != 2\n"


def mask(s):
    return re.sub(r"\d+\.\d\ds", "Ns", s)


class Scene:
    """One scratch scene: a tree of tiny modules, the scratch ssh folder, scratch locks, a TMPDIR; the runner under test is a parameter."""

    def __init__(self, d, runner):
        self.d, self.runner = d, runner
        self.tmp = os.path.join(d, "tmp")
        self.bin = os.path.join(d, "scratch-bin")
        self.tree = os.path.join(d, "tree")
        self.out = os.path.join(d, "probe.out")
        self.sl, self.bl = os.path.join(d, "sweep.lock"), os.path.join(d, "boot.lock")
        os.makedirs(self.tmp)
        os.makedirs(self.bin)
        os.makedirs(os.path.join(self.tree, "tests"))
        for n in ("ssh", "scp"):
            with open(os.path.join(self.bin, n), "w") as fh:
                fh.write("#!/bin/sh\nexit 7\n")
            os.chmod(os.path.join(self.bin, n), 0o755)
        for n, src in (("test_probe", PROBE), ("test_ok", OK_MOD), ("test_bad", BAD_MOD)):
            with open(os.path.join(self.tree, "tests", n + ".py"), "w") as fh:
                fh.write(src)

    def env(self, **over):
        e = dict(os.environ)
        e["PATH"] = self.bin + os.pathsep + e.get("PATH", "")      # the scratch ssh is ALWAYS in front of any real one
        e["TMPDIR"] = self.tmp
        e["PROBE_OUT"] = self.out
        e.pop("AWIGOS_GUEST_BLOCKED", None)
        e.update(over)
        return e

    def guest_flags(self, floor="0.01"):
        return ["--guest", "--sweep-lock", self.sl, "--boot-lock", self.bl, "--min-mem-gib", floor]

    def run(self, *args, cwd="/", env=None, timeout=120):
        return subprocess.run([sys.executable, self.runner] + list(args), cwd=cwd, env=env or self.env(), capture_output=True, text=True,
                              stdin=subprocess.DEVNULL, timeout=timeout)

    def probe(self, *args, env=None):
        if os.path.exists(self.out):
            os.unlink(self.out)
        r = self.run("test_probe", "--root", self.tree, *args, env=env)
        return r, self.read_out()

    def read_out(self):
        if not os.path.exists(self.out):
            return "(the module did not run)"
        with open(self.out) as fh:
            return fh.read()

    def shims(self):
        return sorted(x for x in os.listdir(self.tmp) if x.startswith("awigos-nossh-"))

    def holder(self, path, secs):
        code = ("import fcntl, os, time\nfd = os.open(%r, os.O_RDWR | os.O_CREAT, 0o666)\nfcntl.flock(fd, fcntl.LOCK_EX)\n"
                "print('held', flush=True)\ntime.sleep(%s)\n" % (path, secs))
        p = subprocess.Popen([sys.executable, "-c", code], stdout=subprocess.PIPE, text=True)
        assert p.stdout.readline().strip() == "held"
        p.stdout.close()                       # it writes nothing more
        return p

    def lock_is_free(self, path):
        fd = os.open(path, os.O_RDWR | os.O_CREAT)
        try:
            fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
            return True
        except BlockingIOError:
            return False
        finally:
            os.close(fd)


# ------------------------------------------------------------------------------------------------------------------ the checks
# Each returns (ok, what was seen). The live runner must give ok; each mutant of it must not.
def chk_default_run_is_shimmed(s):
    r, seen = s.probe()
    ok = ("ssh_rc=255 scp_rc=255" in seen and ("path0=" + s.tmp + os.sep + "awigos-nossh-") in seen and seen.rstrip().endswith("ggb=1")
          and re.match(r"PASS 1 tests \d+\.\d\ds \[test_probe\]\n$", r.stdout) is not None and s.shims() == [])
    return ok, "%s | %r | shim folders left %r" % (seen.strip(), r.stdout, s.shims())


def chk_default_keeps_the_callers_variable(s):
    r, seen = s.probe(env=s.env(AWIGOS_GUEST_BLOCKED="0"))
    return seen.rstrip().endswith("ggb=0") and "ssh_rc=255" in seen, seen.strip()


def chk_shim_gone_after_a_red(s):
    r = s.run("test_bad", "--root", s.tree)
    return r.returncode == 1 and r.stdout.startswith("FAIL 1 of 1 [test_bad]") and s.shims() == [], "%r | left %r" % (r.stdout, s.shims())


def chk_guest_run_reaches_the_callers_path_and_no_variable(s):
    r, seen = s.probe(*s.guest_flags(), env=s.env(AWIGOS_GUEST_BLOCKED="1"))
    ok = ("ssh_rc=7 scp_rc=7" in seen and ("path0=" + s.bin) in seen and seen.rstrip().endswith("ggb=<absent>")
          and re.match(r"PASS 1 tests \d+\.\d\ds \[test_probe\] GUEST\n$", r.stdout) is not None and s.shims() == [])
    return ok, "%s | %r" % (seen.strip(), r.stdout)


def chk_guest_red_line_ends_guest(s):
    r = s.run("test_bad", "--root", s.tree, *s.guest_flags())
    return r.returncode == 1 and r.stdout == RED_LINE.replace("[test_bad]", "[test_bad] GUEST", 1), r.stdout


def chk_default_lines_are_the_old_lines(s):
    p, f = s.run("test_ok", "--root", s.tree), s.run("test_bad", "--root", s.tree)
    a = s.run("--again", "--root", s.tree)
    ok = (mask(p.stdout) == "PASS 1 tests Ns [test_ok]\n" and p.returncode == 0 and f.stdout == RED_LINE and f.returncode == 1
          and a.stdout == RED_LINE and a.returncode == 1)
    return ok, "%r %r %r" % (p.stdout, f.stdout, a.stdout)


def chk_waits_and_names_each_held_lock(s):
    seen = []
    for label, path in (("sweep lock", s.sl), ("body-boot lock", s.bl)):
        h = s.holder(path, 1.5)
        t = time.time()
        r = s.run("test_ok", "--root", s.tree, *s.guest_flags())
        dt = time.time() - t
        h.wait()
        want = "WAITING for the %s: %s is held by another process" % (label, path)
        seen.append((label, round(dt, 1), r.stdout.splitlines()[:1]))
        if not (r.stdout.startswith(want + "\n") and "WAITED" in r.stdout and dt >= 1.0 and r.stdout.rstrip().endswith("GUEST")):
            return False, repr(seen)
    return True, repr(seen)


def chk_no_holder_no_wait(s):
    t = time.time()
    r = s.run("test_ok", "--root", s.tree, *s.guest_flags())
    return "WAITING" not in r.stdout and re.match(r"PASS 1 tests \d+\.\d\ds \[test_ok\] GUEST\n$", r.stdout) is not None, "%r %.1fs" % (r.stdout, time.time() - t)


def chk_sweep_lock_is_taken_before_the_boot_lock(s):
    h = s.holder(s.bl, 1.5)
    p = subprocess.Popen([sys.executable, s.runner, "test_ok", "--root", s.tree] + s.guest_flags(), env=s.env(), stdout=subprocess.PIPE, text=True,
                         stdin=subprocess.DEVNULL, cwd="/")
    first = p.stdout.readline()
    sweep_free = s.lock_is_free(s.sl) if first.startswith("WAITING") else None
    p.communicate()
    h.wait()
    return first.startswith("WAITING for the body-boot lock") and sweep_free is False, "first line %r; sweep lock free while waiting: %r" % (first, sweep_free)


def chk_floor_above_memory_refuses_and_runs_nothing(s):
    if os.path.exists(s.out):
        os.unlink(s.out)
    r = s.run("test_probe", "--root", s.tree, *s.guest_flags(floor="100000"))
    ok = (r.returncode == 2 and re.match(r"REFUSED MemAvailable \d+\.\d\d GiB is under the 100000 GiB floor; nothing was run\n$", r.stdout) is not None
          and not os.path.exists(s.out))
    return ok, "rc=%d module-ran=%s | %r" % (r.returncode, os.path.exists(s.out), r.stdout)


def chk_locks_are_released_by_the_function_itself(s):
    """The runner's run() called IN THIS PROCESS (a library use): after a refusal and after a pass both scratch locks are free again, so the
    release does not depend on the process ending. TMPDIR is pointed at the scene so no state file lands in /tmp."""
    import importlib.util
    spec = importlib.util.spec_from_file_location("maint29_run_%d" % time.monotonic_ns(), s.runner)
    mod = importlib.util.module_from_spec(spec)
    saved = os.environ.get("TMPDIR")
    sys.dont_write_bytecode, wb = True, sys.dont_write_bytecode
    try:
        spec.loader.exec_module(mod)
        os.environ["TMPDIR"] = s.tmp
        refused = mod.run("test_ok", s.tree, guest=True, sweep_lock=s.sl, boot_lock=s.bl, min_mem_gib=100000)
        free_after_refusal = s.lock_is_free(s.sl) and s.lock_is_free(s.bl)
        sl2, bl2 = s.sl + "2", s.bl + "2"        # FRESH lock paths: a runner that leaked the first pair must read RED here, not wait on its own lock
        passed = mod.run("test_ok", s.tree, guest=True, sweep_lock=sl2, boot_lock=bl2, min_mem_gib=0.01)
        free_after_pass = s.lock_is_free(sl2) and s.lock_is_free(bl2)
    finally:
        sys.dont_write_bytecode = wb
        if saved is None:
            os.environ.pop("TMPDIR", None)
        else:
            os.environ["TMPDIR"] = saved
    ok = refused[0] == 2 and passed[0] == 0 and passed[1].endswith("[test_ok] GUEST") and free_after_refusal and free_after_pass
    return ok, "refused %r free=%s | passed %r free=%s" % (refused[:2], free_after_refusal, passed[:2], free_after_pass)


def chk_floor_under_memory_runs(s):
    r, seen = s.probe(*s.guest_flags(floor="0.01"))
    return r.returncode == 0 and "ssh_rc=7" in seen, "rc=%d %s" % (r.returncode, seen.strip())


def chk_same_output_from_three_directories(s):
    outs, gouts = set(), set()
    for d, rt in ((s.tree, "."), (os.path.join(s.tree, "tests"), ".."), ("/tmp", s.tree)):
        outs.add(mask(s.run("test_ok", "--root", rt, cwd=d).stdout))
        gouts.add(mask(s.run("test_ok", "--root", rt, *s.guest_flags(), cwd=d).stdout))
    return outs == {"PASS 1 tests Ns [test_ok]\n"} and gouts == {"PASS 1 tests Ns [test_ok] GUEST\n"}, repr((outs, gouts))


def chk_bad_arguments_are_refused_with_the_usage_line(s):
    seen = []
    for args in (["test_ok", "--sweep-lock", s.sl], ["test_ok", "--boot-lock", s.bl], ["test_ok", "--min-mem-gib", "1"],
                 ["test_ok", "--min-mem-gib", "x", "--guest"], ["test_ok", "--nosuch"], ["--guest"], ["test_ok", "test_bad"],
                 ["test_ok", "--guest", "--sweep-lock"]):
        r = s.run(*args, "--root", s.tree)
        seen.append((args[1:], r.returncode))
        if not (r.returncode == 3 and r.stdout.startswith("usage: run.py TARGET [--root DIR] [--guest") and "[--min-mem-gib G]" in r.stdout):
            return False, repr(seen)
    r = s.run("test_nosuch", "--root", s.tree, *s.guest_flags())      # an unknown target is refused BEFORE any lock is taken
    h = s.holder(s.sl, 1.5)
    t = time.time()
    r2 = s.run("test_nosuch", "--root", s.tree, *s.guest_flags())
    dt = time.time() - t
    h.wait()
    return (r.returncode == 3 and r.stdout.startswith("NO SUCH TEST MODULE [test_nosuch]") and r2.returncode == 3 and dt < 1.0
            and "WAITING" not in r2.stdout), "%r | refused in %.1fs while the sweep lock was held" % (r.stdout, dt)


def mutant(live_text, edits):
    for old, new, count in edits:
        assert live_text.count(old) == count, ("the live run.py no longer holds %r exactly %d times (holds %d): the mutant would equal the original"
                                               % (old, count, live_text.count(old)))
        live_text = live_text.replace(old, new)
    return live_text


# every mutant: (name, [(string, replacement, how many times the string occurs in the live source)], the checks that must go red)
MUTANTS = [
    ("no-shim", [("env=estate_env(shim, guest)", "env=estate_env(None, guest)", 1)], [chk_default_run_is_shimmed]),
    ("shim-left-behind", [("shutil.rmtree(shim, ignore_errors=True)", "pass", 1)], [chk_default_run_is_shimmed, chk_shim_gone_after_a_red]),
    ("guest-keeps-the-shim", [("        else:\n            shim = drv.make_shim()\n", "        shim = drv.make_shim()\n", 1)],
     [chk_guest_run_reaches_the_callers_path_and_no_variable]),
    ("guest-keeps-the-variable", [('env.pop("AWIGOS_GUEST_BLOCKED", None)', 'env.setdefault("AWIGOS_GUEST_BLOCKED", "1")', 1)],
     [chk_guest_run_reaches_the_callers_path_and_no_variable]),
    ("default-drops-the-variable", [('env.setdefault("AWIGOS_GUEST_BLOCKED", "1")', "pass", 1)], [chk_default_run_is_shimmed]),
    ("default-overwrites-the-callers-variable", [('env.setdefault("AWIGOS_GUEST_BLOCKED", "1")', 'env["AWIGOS_GUEST_BLOCKED"] = "1"', 1)],
     [chk_default_keeps_the_callers_variable]),
    ("no-guest-tag", [('tag = " GUEST" if guest else ""', 'tag = ""', 1)],
     [chk_guest_run_reaches_the_callers_path_and_no_variable, chk_guest_red_line_ends_guest]),
    ("guest-tag-always", [('tag = " GUEST" if guest else ""', 'tag = " GUEST"', 1)], [chk_default_lines_are_the_old_lines, chk_default_run_is_shimmed]),
    ("no-locks", [("drv.take_lock(", "(lambda *a: os.open(os.devnull, os.O_RDONLY))(", 2)], [chk_waits_and_names_each_held_lock]),
    ("locks-in-the-wrong-order",
     [('fds.append(drv.take_lock(sweep_lock or drv.DEFAULT_SWEEP_LOCK, "sweep lock"))\n'
       '                fds.append(drv.take_lock(boot_lock or drv.DEFAULT_BOOT_LOCK, "body-boot lock"))',
       'fds.append(drv.take_lock(boot_lock or drv.DEFAULT_BOOT_LOCK, "body-boot lock"))\n'
       '                fds.append(drv.take_lock(sweep_lock or drv.DEFAULT_SWEEP_LOCK, "sweep lock"))', 1)],
     [chk_sweep_lock_is_taken_before_the_boot_lock]),
    ("no-floor", [("if mem < floor:", "if False:", 1)], [chk_floor_above_memory_refuses_and_runs_nothing]),
    ("locks-not-released", [("            os.close(fd)\n", "            pass\n", 1)], [chk_locks_are_released_by_the_function_itself]),
    ("unknown-target-checked-after-the-locks",
     [('    if mod is None and not only_ids:\n        return 3, "NO SUCH TEST MODULE [%s]: give a module name or a tests/ file path under %s" % (target, root), []\n', "", 1),
      ('["tests." + mod]', '["tests." + str(mod)]', 1),
      ("        t0 = time.time()\n", '        if mod is None and not only_ids:\n            return 3, "NO SUCH TEST MODULE [%s]: late" % target, []\n        t0 = time.time()\n', 1)],
     [chk_bad_arguments_are_refused_with_the_usage_line]),
    ("flags-without-guest-accepted", [(" or (opts and not guest)", "", 1)], [chk_bad_arguments_are_refused_with_the_usage_line]),
]


class Base(unittest.TestCase):
    def scene(self, runner=RUN):
        d = os.path.realpath(tempfile.mkdtemp(prefix="maint29-"))
        self.addCleanup(shutil.rmtree, d, ignore_errors=True)
        return Scene(d, runner)

    def check(self, fn, runner=RUN):
        ok, seen = fn(self.scene(runner))
        return ok, seen


class TestA2TheLiveRunner(Base):
    def test_i_default_run_sees_the_shim_255_keeps_the_variable_and_leaves_no_shim_folder_beside_its_guest_control(self):
        ok, seen = self.check(chk_default_run_is_shimmed)
        self.assertTrue(ok, seen)
        ok, seen = self.check(chk_guest_run_reaches_the_callers_path_and_no_variable)       # THE CONTROL: the same tree, one flag changed
        self.assertTrue(ok, seen)

    def test_i_the_callers_variable_is_kept_by_default_and_the_shim_goes_after_a_red_too(self):
        for fn in (chk_default_keeps_the_callers_variable, chk_shim_gone_after_a_red, chk_guest_red_line_ends_guest):
            ok, seen = self.check(fn)
            self.assertTrue(ok, (fn.__name__, seen))

    def test_ii_guest_waits_on_a_held_scratch_lock_and_names_it_and_does_not_wait_with_no_holder(self):
        ok, seen = self.check(chk_waits_and_names_each_held_lock)
        self.assertTrue(ok, seen)
        ok, seen = self.check(chk_no_holder_no_wait)                                        # THE CONTROL
        self.assertTrue(ok, seen)

    def test_ii_guest_takes_the_sweep_lock_before_the_boot_lock(self):
        ok, seen = self.check(chk_sweep_lock_is_taken_before_the_boot_lock)
        self.assertTrue(ok, seen)

    def test_iii_a_floor_above_memory_refuses_and_runs_nothing_and_a_floor_under_it_runs(self):
        ok, seen = self.check(chk_floor_above_memory_refuses_and_runs_nothing)
        self.assertTrue(ok, seen)
        ok, seen = self.check(chk_floor_under_memory_runs)                                  # THE CONTROL
        self.assertTrue(ok, seen)

    def test_iii_the_function_releases_both_locks_itself_after_a_refusal_and_after_a_pass(self):
        ok, seen = self.check(chk_locks_are_released_by_the_function_itself)
        self.assertTrue(ok, seen)

    def test_iv_the_default_pass_fail_and_again_lines_are_the_pre_edit_lines(self):
        ok, seen = self.check(chk_default_lines_are_the_old_lines)
        self.assertTrue(ok, seen)

    def test_iv_bad_arguments_are_refused_and_an_unknown_target_is_refused_before_any_lock(self):
        ok, seen = self.check(chk_bad_arguments_are_refused_with_the_usage_line)
        self.assertTrue(ok, seen)

    def test_v_the_same_output_from_the_root_from_tests_and_from_tmp_in_both_modes(self):
        ok, seen = self.check(chk_same_output_from_three_directories)
        self.assertTrue(ok, seen)


class TestA2ThePlantsCanFail(Base):
    """Every check above, run against a mutant of the live runner, must go red; each mutant is one named string of run.py replaced."""

    @classmethod
    def setUpClass(cls):
        with open(RUN, encoding="utf-8") as fh:
            cls.live = fh.read()

    def run_mutant(self, name, edits, checks):
        d = os.path.realpath(tempfile.mkdtemp(prefix="maint29-mut-"))
        self.addCleanup(shutil.rmtree, d, ignore_errors=True)
        folder = os.path.join(d, "mut")                    # the mutant sits beside a copy of sweep.py: it loads the driver by a path from ITS OWN __file__
        os.makedirs(folder)
        shutil.copy(SWEEP, os.path.join(folder, "sweep.py"))
        path = os.path.join(folder, "run.py")
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(mutant(self.live, edits))
        for fn in checks:
            ok, seen = fn(Scene(os.path.realpath(tempfile.mkdtemp(prefix="maint29-sc-", dir=d)), path))
            self.assertFalse(ok, "THE CHECK CANNOT FAIL: mutant %s passed %s (%s)" % (name, fn.__name__, seen))

    def test_a_scratch_copy_of_the_live_runner_with_its_sweep_beside_it_passes_the_checks_the_mutants_must_fail(self):
        d = os.path.realpath(tempfile.mkdtemp(prefix="maint29-copy-"))
        self.addCleanup(shutil.rmtree, d, ignore_errors=True)
        shutil.copy(SWEEP, os.path.join(d, "sweep.py"))
        path = os.path.join(d, "run.py")
        shutil.copy(RUN, path)
        for name, edits, checks in MUTANTS:
            for fn in checks:
                ok, seen = fn(Scene(os.path.realpath(tempfile.mkdtemp(prefix="maint29-sc-", dir=d)), path))
                self.assertTrue(ok, "the unmutated copy fails %s (%s): the mutant %s proves nothing" % (fn.__name__, seen, name))


def _add(name, spec):
    def t(self):
        self.run_mutant(*spec)
    t.__name__ = "test_mutant_" + name.replace("-", "_")
    setattr(TestA2ThePlantsCanFail, t.__name__, t)


for _m in MUTANTS:
    _add(_m[0], _m)


class TestA1TheShimIsImportedAndTheWordsSayIt(unittest.TestCase):
    @staticmethod
    def copies_the_shim(text):
        """A runner that carries its OWN shim: the definition, the folder prefix or the exit line of sweep.py's make_shim."""
        return bool(re.search(r"def make_shim|awigos-nossh-|exit 255", text.split('"""', 2)[2]))      # the code, not the docstring that names the shim

    @staticmethod
    def imports_sweep_by_a_path_from_file(text):
        return ('os.path.dirname(os.path.abspath(__file__)), "sweep.py")' in text and "spec_from_file_location" in text and "drv.make_shim()" in text
                and "def make_shim" not in text)

    @staticmethod
    def says_it(text):
        doc = text.split('"""', 2)[1]
        return "THE VARIABLE ALONE IS NOT A BLOCK" in doc and "--guest" in doc and "FIRST ON PATH" in doc

    def test_the_runner_imports_sweeps_shim_and_never_copies_it_and_the_scan_can_fail(self):
        with open(RUN, encoding="utf-8") as fh:
            text = fh.read()
        with open(SWEEP, encoding="utf-8") as fh:
            sweep_text = fh.read()
        self.assertFalse(self.copies_the_shim(text))
        self.assertTrue(self.imports_sweep_by_a_path_from_file(text))
        self.assertTrue(self.copies_the_shim(sweep_text))                                   # CONTROL: the scan sees the real definition where it is
        self.assertTrue(self.copies_the_shim(text + "\ndef make_shim():\n    pass\n"))      # PLANT: a runner with its own copy is flagged
        self.assertFalse(self.imports_sweep_by_a_path_from_file(text.replace("spec_from_file_location", "spec_from_nowhere")))

    def test_the_docstring_and_the_usage_line_say_the_variable_alone_is_not_a_block_and_the_scan_can_fail(self):
        with open(RUN, encoding="utf-8") as fh:
            text = fh.read()
        self.assertTrue(self.says_it(text))
        self.assertFalse(self.says_it(text.replace("THE VARIABLE ALONE IS NOT A BLOCK", "the variable blocks")))      # PLANT
        old_doc = '"""run.py - the one-line test runner (C9-MAINT-23).\n\n    python3 tools/test/run.py TARGET [--root DIR]\n"""'
        self.assertFalse(self.says_it(old_doc))                                                                      # PLANT: the pre-edit shape
        r = subprocess.run([sys.executable, RUN], capture_output=True, text=True, stdin=subprocess.DEVNULL, cwd="/")
        self.assertEqual(r.returncode, 3)
        self.assertIn("--guest", r.stdout)

    def test_tools_test_holds_run_standing_and_sweep_and_importing_the_driver_by_path_runs_nothing(self):
        names = set(os.listdir(os.path.join(REPO, "tools", "test")))
        self.assertLessEqual({"run.py", "standing.txt", "sweep.py"}, names)
        code = ("import importlib.util, sys\n"
                "spec = importlib.util.spec_from_file_location('probe_sweep', sys.argv[1])\nm = importlib.util.module_from_spec(spec)\n"
                "spec.loader.exec_module(m)\nprint(callable(m.make_shim), callable(m.take_lock), m.DEFAULT_FLOOR_GIB)\n")
        r = subprocess.run([sys.executable, "-B", "-c", code, SWEEP], capture_output=True, text=True, stdin=subprocess.DEVNULL, cwd="/")
        self.assertEqual((r.returncode, r.stdout, r.stderr), (0, "True True 1.5\n", ""))


if __name__ == "__main__":
    unittest.main()
