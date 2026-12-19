# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: engine-tests · OS-architecture vocabulary (a host-side shell tool that runs a list of test
# modules one after another through the one-line runner, keeps its working file outside the synced tree, copies it in once at the end, and counts pass lines
# against zero return codes so a lost line cannot pass unseen). HOST ONLY: stub runners stand in for modules, scratch git repos in a temp folder stand in for
# the tree; no guest, no boot, no ssh, no estate test is run, no real lock is taken.
# NON-GOAL: no offensive capability. Full declaration: SCOPE-STATEMENT.md.
"""C9-MAINT-42 CURE A: tools/test/runhost.sh and planning/method/BATCH-LOG-LAW.md (plan
planning/exec/C9-MAINT-42-CURE-A-THE-HOST-BATCH-WRAPPER-COUNTS-PASS-LINES-AGAINST-ZERO-CODES-AND-KEEPS-ITS-FILE-OUT-OF-THE-SYNCED-TREE.md,
plan sha256 9813f09f34197e6c88bc51104c18c0e7bef2a33912c8301cf2609df142e021c2).

THE STASH CYCLE IN THE SCRATCH REPOS. A stub of kind b dirties a tracked file and runs `git stash` then `git stash pop` while it runs, which is what the sync
cycle's `git pull --rebase --autostash` does to a dirty tracked file: the path gets a new inode. A batch of 60 stubs is `a a b` twenty times, so 20 cycles land
INSIDE a module run. Kind g stashes and does not pop, kind h pops (a stash held across the tool's append, the long autostash gap). Every expected figure is
written by hand from the plan's section 3; every plant was run once on the real tool before it was written down (planning/evidence/C9-MAINT-42-CURE-A-*/A2-plants.txt).

  T1  the file: executable, `bash -n`, the provenance header, no lock path, no run.py edit needed (the default call shape runs `tools/test/run.py` with stdin at EOF).
  T2  A2 (i): 3 repetitions of 60 through the real tool under 20 stash cycles each lose no pass line; the out-file equals the working file byte for byte.
  T3  A2 (ii): MATCH on an undisturbed batch; a silent stub exiting 0 prints MISMATCH lost=1 and the tool exits non-zero; NOTHING TO RE-RUN counts; a FAIL block (rc=1) is not counted.
  T4  A2 (iii): the working file is made outside the root, never inside; removed after the copy; a TMPDIR inside the root falls back to /tmp.
  T5  A2 (iv): the out-file is written by ONE copy; an interrupted batch leaves no out-file and no half-written sibling; a failed copy exits 3 and keeps the working file.
  T6  A2 (v): PLANT 1 (held-descriptor loop in the tree) loses 20 under the same cycle and the count says MISMATCH; PLANT 2 (every 7th output dropped) reads MISMATCH
      lost=8 over 60; PLANT 3 (a counter that ignores the rc lines) reads MATCH on that lossy batch, which the real counter refuses; PLANT 4 (the working file in the
      tree) loses lines under the stash held across an append.
  T6b board :7666, the RECORDS check: a wrapper that drops BOTH lines of one module reds it while the pass-against-codes count still reads MATCH (control: the real tool
      reads MATCH on both); a records check that cannot fail (PLANT 6) reads MATCH on that batch; a repeated module name is named once.
  T7  the call shape: a bad call exits 2; blank lines are skipped; a last module with no newline runs.
  T8  the census entry and the law file.
"""
import os
import re
import shutil
import signal
import stat
import subprocess
import sys
import tempfile
import time
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
TOOL = os.path.join(REPO, "tools", "test", "runhost.sh")
LAW = os.path.join(REPO, "planning", "method", "BATCH-LOG-LAW.md")
SUITE = os.path.join(HERE, "suite_classes.py")
THIS = os.path.abspath(__file__)

# the stub runner: kinds by the module's first letter. It prints the line the real runner prints on a pass.
STUB = r'''#!/bin/bash
m="$1"
sleep "${STUB_SLEEP:-0.05}"
case "$m" in
  b*) echo x >> dirt.txt; git stash -q; git stash pop -q ;;
  g*) echo x >> dirt.txt; git stash -q ;;
  h*) git stash pop -q 2>/dev/null ;;
  s*) exit 0 ;;
  n*) echo "NOTHING TO RE-RUN: the last run had no failures"; exit 0 ;;
  f*) echo "FAIL 1 of 3 [$m]"; echo "  tests.x.T.test_y  tests/x.py:1  AssertionError"; exit 1 ;;
  w*) sleep "${STUB_HOLD:-0.8}" ;;
esac
echo "PASS 1 tests 0.05s [$m]"
exit 0
'''

SHIM = r'''#!/bin/bash
# logs each call of the tool it stands in for, then runs the real one
echo "$*" >> "$SHIM_LOG_DIR/$(basename "$0").log"
exec /usr/bin/%s "$@"
'''


def rec(n):
    """the records line of a batch of n modules with every record present"""
    return "RECORDS records=%d modules=%d -> MATCH" % (n, n)


def sixty():
    out = []
    for i in range(1, 21):
        out += ["a%d" % i, "a%dx" % i, "b%d" % i]
    return out


def mutate(text, old, new):
    """A plant: the tool's text with ONE term replaced; the term must occur exactly once, so a plant cannot silently be a no-op."""
    assert text.count(old) == 1, "the plant term is not in the tool exactly once: %r (%d)" % (old, text.count(old))
    return text.replace(old, new)


def tool_text():
    with open(TOOL, encoding="utf-8") as fh:
        return fh.read()


class Scratch(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="c9m42-")
        self.addCleanup(self._rm)
        self.stub = os.path.join(self.tmp, "stub.sh")
        self._w(self.stub, STUB)
        self.base = os.path.join(self.tmp, "tmpbase")          # the TMPDIR given to the tool: outside every repo
        os.makedirs(self.base)

    def _rm(self):
        for dp, dn, fn in os.walk(self.tmp):
            for d in dn:
                try:
                    os.chmod(os.path.join(dp, d), 0o755)
                except OSError:
                    pass
        shutil.rmtree(self.tmp, ignore_errors=True)

    def _w(self, path, text, mode=0o755):
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(text)
        os.chmod(path, mode)
        return path

    def git(self, repo, *a):
        return subprocess.run(["git", "-C", repo] + list(a), capture_output=True, text=True)

    def repo(self, name="repo"):
        """A scratch git repo with a committed out.txt and dirt.txt (what the tracked batch log and a dirty file are)."""
        d = os.path.join(self.tmp, name)
        os.makedirs(d)
        self.git(d, "init", "-q", "-b", "main")
        self.git(d, "config", "user.email", "a@b")
        self.git(d, "config", "user.name", "t")
        for f in ("out.txt", "dirt.txt"):
            with open(os.path.join(d, f), "w") as fh:
                fh.write("seed\n")
        self.git(d, "add", "-A")
        self.git(d, "commit", "-q", "-m", "seed")
        return d

    def mods(self, names, name="mods.txt", trailing_newline=True):
        p = os.path.join(self.tmp, name)
        with open(p, "w") as fh:
            fh.write("\n".join(names) + ("\n" if trailing_newline else ""))
        return p

    def shims(self):
        d = os.path.join(self.tmp, "shims")
        os.makedirs(d, exist_ok=True)
        log = os.path.join(self.tmp, "shimlogs")
        os.makedirs(log, exist_ok=True)
        for t in ("cp", "mktemp"):
            self._w(os.path.join(d, t), SHIM % t)
        return d, log

    def run_tool(self, script, repo, mods, out, env_extra=None, shims=None, timeout=300):
        env = dict(os.environ)
        env["AWIGOS_RUNHOST_ROOT"] = repo
        env["AWIGOS_RUNHOST_RUN"] = "bash " + self.stub
        env["TMPDIR"] = self.base
        env.pop("STUB_SLEEP", None)
        if shims:
            env["PATH"] = shims[0] + os.pathsep + env["PATH"]
            env["SHIM_LOG_DIR"] = shims[1]
        env.update(env_extra or {})
        return subprocess.run(["bash", script, mods, out], capture_output=True, text=True, env=env, stdin=subprocess.DEVNULL, timeout=timeout)

    def variant(self, name, text):
        return self._w(os.path.join(self.tmp, name), text)

    @staticmethod
    def lines(path):
        with open(path, encoding="utf-8") as fh:
            return fh.read().split("\n")[:-1]


# ====================================================================================================================== T1
class TestT1TheFile(Scratch):
    def test_the_file_is_executable_parses_and_carries_the_header(self):
        self.assertTrue(os.stat(TOOL).st_mode & stat.S_IXUSR)
        r = subprocess.run(["bash", "-n", TOOL], capture_output=True, text=True)
        self.assertEqual((r.returncode, r.stderr), (0, ""))
        lines = tool_text().split("\n")
        self.assertEqual(lines[0], "#!/usr/bin/env bash")
        self.assertTrue(lines[1].startswith("# Awig OS provenance · FRAME: systems-architecture"), lines[1])
        self.assertIn("NON-GOAL: no offensive capability. Full declaration: SCOPE-STATEMENT.md.", lines[2])

    def test_the_tool_takes_no_lock_and_names_no_real_lock_file(self):
        text = tool_text()
        for real in ("awigos-" + "sweep.lock", "awigos-body-" + "boot.lock"):
            self.assertNotIn(real, text)
        self.assertNotIn("flock", text)
        self.assertNotIn("ssh", text)

    def test_the_default_call_is_the_real_runner_by_its_path_with_stdin_at_end_of_file(self):
        text = tool_text()
        self.assertEqual(text.count("python3 tools/test/run.py"), 2)    # the header's description and the default
        self.assertIn('${AWIGOS_RUNHOST_RUN:-python3 tools/test/run.py}', text)
        self.assertEqual(text.count('2>&1 < /dev/null'), 1)
        # a root holding a fake tools/test/run.py: the tool, given no override, calls it from the root and its stdin is at end of file
        root = self.repo("fakeroot")
        os.makedirs(os.path.join(root, "tools", "test"))
        self._w(os.path.join(root, "tools", "test", "run.py"),
                "import sys, os\nprint('PASS stdin=%d cwd=%s [%s]' % (len(sys.stdin.read()), os.path.basename(os.getcwd()), sys.argv[1]))\n", 0o644)
        out = os.path.join(self.tmp, "o.txt")
        env = {k: v for k, v in os.environ.items() if not k.startswith("AWIGOS_RUNHOST")}
        env.update({"AWIGOS_RUNHOST_ROOT": root, "TMPDIR": self.base})
        r = subprocess.run(["bash", TOOL, self.mods(["m1"]), out], capture_output=True, text=True, env=env, stdin=subprocess.DEVNULL)
        self.assertEqual((r.returncode, r.stdout), (0, "COUNT pass_lines=1 rc0_lines=1 -> MATCH\n" + rec(1) + "\n"), r.stderr)
        self.assertEqual(self.lines(out)[0], "PASS stdin=0 cwd=fakeroot [m1]")


# ====================================================================================================================== T2
class TestT2TheStashCycleLosesNothing(Scratch):
    def test_three_repetitions_of_sixty_lose_no_pass_line_and_the_out_file_equals_the_working_file(self):
        sh = self.shims()
        for rep in (1, 2, 3):
            repo = self.repo("rep%d" % rep)
            out = os.path.join(repo, "out.txt")                                   # a TRACKED file the stash cycle will touch
            r = self.run_tool(TOOL, repo, self.mods(sixty()), out, shims=sh)
            self.assertEqual((r.returncode, r.stdout, r.stderr), (0, "COUNT pass_lines=60 rc0_lines=60 -> MATCH\n" + rec(60) + "\n", ""), "rep %d" % rep)
            got = self.lines(out)
            self.assertEqual(sum(1 for x in got if x.startswith("PASS ")), 60)
            self.assertEqual(sum(1 for x in got if x.startswith("rc=0 ")), 60)
            self.assertEqual(len(got), 60 + 60 + 3)                               # + ALL-DONE + the COUNT line + the RECORDS line
            self.assertEqual(got[-3:], ["ALL-DONE", "COUNT pass_lines=60 rc0_lines=60 -> MATCH", rec(60)])
            # the cycle was real: 20 stash cycles ran inside module runs (dirt.txt grew by 20 lines) and none is left over
            self.assertEqual(self.lines(os.path.join(repo, "dirt.txt")), ["seed"] + ["x"] * 20)
            self.assertEqual(self.git(repo, "stash", "list").stdout, "")
        # byte for byte: the one copy's source is the working file; its bytes equal the out-file's (the shim logged the copy's two paths)
        cplog = self.lines(os.path.join(sh[1], "cp.log"))
        self.assertEqual(len(cplog), 3)                                           # one copy per batch, nothing else

    def test_the_out_file_is_the_working_file_byte_for_byte(self):
        sh = self.shims()
        keep = os.path.join(self.tmp, "keep-working-copy")
        # a cp shim that keeps a byte copy of the source it is handed, before the real copy runs
        self._w(os.path.join(sh[0], "cp"), '#!/bin/bash\n/usr/bin/cp -- "$1" %s\nexec /usr/bin/cp "$@"\n' % keep)
        repo = self.repo()
        out = os.path.join(repo, "out.txt")
        r = self.run_tool(TOOL, repo, self.mods(sixty()), out, shims=sh)
        self.assertEqual(r.returncode, 0, r.stderr)
        with open(keep, "rb") as a, open(out, "rb") as b:
            self.assertEqual(a.read(), b.read())


# ====================================================================================================================== T3
class TestT3TheCount(Scratch):
    def go(self, names, script=TOOL):
        repo = self.repo()
        out = os.path.join(self.tmp, "o.txt")
        r = self.run_tool(script, repo, self.mods(names), out)
        return r, self.lines(out)

    def test_an_undisturbed_batch_matches(self):
        r, got = self.go(["a1", "a2", "a3"])
        self.assertEqual((r.returncode, r.stdout), (0, "COUNT pass_lines=3 rc0_lines=3 -> MATCH\n" + rec(3) + "\n"))
        self.assertEqual(got, ["PASS 1 tests 0.05s [a1]", "rc=0 a1", "PASS 1 tests 0.05s [a2]", "rc=0 a2", "PASS 1 tests 0.05s [a3]", "rc=0 a3",
                               "ALL-DONE", "COUNT pass_lines=3 rc0_lines=3 -> MATCH", rec(3)])

    def test_a_module_at_code_zero_with_no_line_prints_the_loss_names_it_and_fails_the_batch(self):
        r, got = self.go(["a1", "s1", "a2"])
        self.assertEqual(r.returncode, 1)
        self.assertEqual(r.stdout, "COUNT pass_lines=2 rc0_lines=3 -> MISMATCH lost=1\nLOST s1\n" + rec(3) + "\n")
        self.assertEqual(got[-3:], ["COUNT pass_lines=2 rc0_lines=3 -> MISMATCH lost=1", "LOST s1", rec(3)])
        self.assertIn("rc=0 s1", got)

    def test_nothing_to_re_run_is_counted_with_the_pass_lines(self):
        r, got = self.go(["a1", "n1"])
        self.assertEqual((r.returncode, r.stdout), (0, "COUNT pass_lines=2 rc0_lines=2 -> MATCH\n" + rec(2) + "\n"))
        self.assertIn("NOTHING TO RE-RUN: the last run had no failures", got)

    def test_a_fail_block_has_code_one_and_is_not_counted_as_a_loss(self):
        r, got = self.go(["a1", "f1", "a2"])
        self.assertEqual((r.returncode, r.stdout), (0, "COUNT pass_lines=2 rc0_lines=2 -> MATCH\n" + rec(3) + "\n"))
        self.assertIn("rc=1 f1", got)
        self.assertIn("FAIL 1 of 3 [f1]", got)

    def test_a_silent_module_among_failures_is_still_named(self):
        r, got = self.go(["f1", "s1", "s2", "a1"])
        self.assertEqual(r.returncode, 1)
        self.assertEqual(r.stdout, "COUNT pass_lines=1 rc0_lines=3 -> MISMATCH lost=2\nLOST s1\nLOST s2\n" + rec(4) + "\n")


# ====================================================================================================================== T4
class TestT4TheWorkingFileIsOutsideTheRoot(Scratch):
    def made(self, shims):
        """the templates the tool handed mktemp, from the shim's log"""
        return self.lines(os.path.join(shims[1], "mktemp.log"))

    def test_the_working_file_is_made_under_tmpdir_outside_the_root_and_is_removed_after_the_copy(self):
        sh = self.shims()
        repo = self.repo()
        out = os.path.join(repo, "out.txt")
        r = self.run_tool(TOOL, repo, self.mods(["a1", "a2"]), out, shims=sh)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(self.made(sh), [os.path.join(os.path.realpath(self.base), "awigos-runhost.XXXXXX")])
        self.assertEqual(os.listdir(self.base), [])                                # removed after the copy
        for dp, dn, fn in os.walk(repo):
            if ".git" in dp:
                continue
            self.assertEqual([f for f in fn if "runhost" in f], [], dp)            # nothing of the tool's lies in the tree, not even the sibling temp name

    def test_a_tmpdir_inside_the_root_falls_back_to_tmp(self):
        sh = self.shims()
        repo = self.repo()
        inside = os.path.join(repo, "sub")
        os.makedirs(inside)
        for given in (inside, repo):
            r = self.run_tool(TOOL, repo, self.mods(["a1"]), os.path.join(self.tmp, "o.txt"), env_extra={"TMPDIR": given}, shims=sh)
            self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(self.made(sh), ["/tmp/awigos-runhost.XXXXXX"] * 2)
        self.assertEqual(os.listdir(inside), [])

    def test_a_tmpdir_that_only_shares_a_name_prefix_with_the_root_is_not_inside_it(self):
        sh = self.shims()
        repo = self.repo()
        sibling = repo + "-sibling"
        os.makedirs(sibling)
        r = self.run_tool(TOOL, repo, self.mods(["a1"]), os.path.join(self.tmp, "o.txt"), env_extra={"TMPDIR": sibling}, shims=sh)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(self.made(sh), [os.path.join(os.path.realpath(sibling), "awigos-runhost.XXXXXX")])

    def test_the_working_file_is_present_during_the_run_and_not_in_the_tree(self):
        repo = self.repo()
        # a probe stub: lists the tool's working files under the TMPDIR while the tool is running, and inside the repo
        probe = os.path.join(self.tmp, "probe.sh")
        self._w(probe, '#!/bin/bash\nls "$PROBE_BASE" | grep -c "^awigos-runhost\\." > "$PROBE_OUT"\n'
                       'find . -name "awigos-runhost*" -not -path "./.git/*" | wc -l >> "$PROBE_OUT"\necho "PASS 1 tests 0.00s [$1]"\n')
        po = os.path.join(self.tmp, "probe.out")
        r = self.run_tool(TOOL, repo, self.mods(["p1"]), os.path.join(self.tmp, "o.txt"),
                          env_extra={"AWIGOS_RUNHOST_RUN": "bash " + probe, "PROBE_BASE": self.base, "PROBE_OUT": po})
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(self.lines(po), ["1", "0"])                               # one working file under the base, none in the repo


# ====================================================================================================================== T5
class TestT5TheCopyIsOneAndAtomic(Scratch):
    def test_the_out_file_is_written_by_one_copy_to_a_sibling_name_then_renamed(self):
        sh = self.shims()
        repo = self.repo()
        out = os.path.join(repo, "out.txt")
        r = self.run_tool(TOOL, repo, self.mods(sixty()[:9]), out, shims=sh)
        self.assertEqual(r.returncode, 0, r.stderr)
        cplog = self.lines(os.path.join(sh[1], "cp.log"))
        self.assertEqual(len(cplog), 1)
        src, dst = cplog[0].split(" ")
        self.assertTrue(os.path.basename(src).startswith("awigos-runhost."))
        self.assertTrue(re.fullmatch(re.escape(out) + r"\.runhost-\d+", dst), dst)    # never the out-file's own name: a half-written copy cannot be the out-file
        self.assertEqual([f for f in os.listdir(repo) if "runhost" in f], [])

    def test_an_interrupt_leaves_no_out_file_and_no_half_written_sibling_and_keeps_the_working_file(self):
        repo = self.repo()
        out = os.path.join(repo, "out.txt")
        with open(out) as fh:
            before = fh.read()
        env = dict(os.environ, AWIGOS_RUNHOST_ROOT=repo, AWIGOS_RUNHOST_RUN="bash " + self.stub, TMPDIR=self.base, STUB_HOLD="0.6")
        p = subprocess.Popen(["bash", TOOL, self.mods(["a1", "w1", "a2", "a3"]), out], env=env, stdin=subprocess.DEVNULL,
                             stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        time.sleep(0.35)                                                           # inside module w1
        p.send_signal(signal.SIGTERM)
        so, se = p.communicate(timeout=60)
        self.assertEqual(p.returncode, 130, se)
        self.assertEqual(so, "")
        m = re.fullmatch(r"INTERRUPTED after 2 module\(s\): no out-file written; the working file is kept at (\S+)\n", se)
        self.assertTrue(m, se)
        with open(out) as fh:
            self.assertEqual(fh.read(), before)                                    # the out-file is exactly as it was
        self.assertEqual([f for f in os.listdir(repo) if "runhost" in f], [])
        self.assertTrue(os.path.isfile(m.group(1)))
        self.assertTrue(m.group(1).startswith(os.path.realpath(self.base) + os.sep))
        self.assertEqual(self.lines(m.group(1))[:2], ["PASS 1 tests 0.05s [a1]", "rc=0 a1"])    # what was done is kept

    def test_a_failed_copy_exits_three_names_the_kept_working_file_and_leaves_no_sibling(self):
        repo = self.repo()
        outdir = os.path.join(repo, "ro")
        os.makedirs(outdir)
        out = os.path.join(outdir, "out.txt")
        os.chmod(outdir, 0o555)
        try:
            r = self.run_tool(TOOL, repo, self.mods(["a1"]), out)
        finally:
            os.chmod(outdir, 0o755)
        self.assertEqual(r.returncode, 3, r.stderr)
        self.assertEqual(r.stdout, "COUNT pass_lines=1 rc0_lines=1 -> MATCH\n" + rec(1) + "\n")
        m = re.search(r"COPY-FAILED to \S+; the working file is kept at (\S+)\n", r.stderr)
        self.assertTrue(m, r.stderr)
        self.assertTrue(os.path.isfile(m.group(1)))
        self.assertEqual(os.listdir(outdir), [])


# ====================================================================================================================== T6
class TestT6ThePlants(Scratch):
    """Each plant is the real tool's text with named terms replaced. Each is shown to change the outcome; each has its control (the real tool, the same batch)."""
    T_WORK = ('work=$(mktemp "$base/awigos-runhost.XXXXXX") || '
              '{ echo "runhost: cannot make the working file under $base" >&2; exit 2; }')
    T_CAP = 'captured=$("${runcmd[@]}" "$m" 2>&1 < /dev/null); rc=$?'
    T_APPEND = 'printf \'%s\\n\' "$rec" >> "$work"'
    T_COUNT = "c=$(grep -c '^rc=0 ' \"$work\")"

    def test_plant_1_the_held_descriptor_loop_in_the_tree_loses_one_line_per_stash_cycle_and_the_count_says_so(self):
        text = tool_text()
        # the loop the instances used: the working file is a tracked file of the tree and the runner's output is redirected onto it for the whole module
        plant = text
        plant = mutate(plant, self.T_WORK, 'work="$root/out.txt"')
        plant = mutate(plant, self.T_CAP, '"${runcmd[@]}" "$m" >> "$work" 2>&1 < /dev/null; rc=$?; captured=""')
        script = self.variant("plant1.sh", plant)
        repo = self.repo("p1")
        r = self.run_tool(script, repo, self.mods(sixty()), os.path.join(repo, "result.txt"))
        self.assertEqual(r.returncode, 1, r.stderr)
        self.assertEqual(r.stdout.split("\n")[0], "COUNT pass_lines=40 rc0_lines=60 -> MISMATCH lost=20")      # 20 cycles, one line each
        # the control: the real tool, the same repo shape, the same batch, the same cycle
        repo = self.repo("p1c")
        r = self.run_tool(TOOL, repo, self.mods(sixty()), os.path.join(repo, "result.txt"))
        self.assertEqual((r.returncode, r.stdout), (0, "COUNT pass_lines=60 rc0_lines=60 -> MATCH\n" + rec(60) + "\n"))

    def test_plant_2_a_wrapper_that_drops_every_seventh_output_reads_mismatch_lost_eight_over_sixty(self):
        plant = mutate(tool_text(), self.T_APPEND,
                       'if [ $((n % 7)) -eq 0 ]; then printf \'rc=%s %s\\n\' "$rc" "$m"; else printf \'%s\\n\' "$rec"; fi >> "$work"')
        script = self.variant("plant2.sh", plant)
        names = sixty()
        repo = self.repo()
        r = self.run_tool(script, repo, self.mods(names), os.path.join(self.tmp, "o.txt"))
        self.assertEqual(r.returncode, 1, r.stderr)
        want = (["COUNT pass_lines=52 rc0_lines=60 -> MISMATCH lost=8"] + ["LOST " + names[i - 1] for i in (7, 14, 21, 28, 35, 42, 49, 56)]
                + [rec(60)])                                                       # the rc lines are all there: the records check is MATCH
        self.assertEqual(r.stdout.split("\n")[:-1], want)

    def test_plant_3_a_counter_that_ignores_the_rc_lines_reads_match_on_the_lossy_batch_which_the_real_counter_refuses(self):
        lossy = mutate(tool_text(), self.T_APPEND,
                       'if [ $((n % 7)) -eq 0 ]; then printf \'rc=%s %s\\n\' "$rc" "$m"; else printf \'%s\\n\' "$rec"; fi >> "$work"')
        blind = mutate(lossy, self.T_COUNT, "c=$p")
        names = sixty()
        for label, text, verdict in (("lossy-real-counter", lossy, 1), ("lossy-blind-counter", blind, 0)):
            script = self.variant(label + ".sh", text)
            repo = self.repo(label)
            r = self.run_tool(script, repo, self.mods(names), os.path.join(self.tmp, label + ".out"))
            self.assertEqual(r.returncode, verdict, label)
            first = r.stdout.split("\n")[0]
            self.assertEqual(first, "COUNT pass_lines=52 rc0_lines=60 -> MISMATCH lost=8" if verdict else "COUNT pass_lines=52 rc0_lines=52 -> MATCH")

    def test_plant_4_the_working_file_in_the_tree_is_swapped_by_a_stash_held_across_an_append_and_loses_lines(self):
        batch = ["a1", "g1", "h1"]
        # control: the real tool. The stash lands (stub g), the tool appends to its out-of-tree file, the stash pops (stub h): all three lines kept.
        repo = self.repo("p4c")
        r = self.run_tool(TOOL, repo, self.mods(batch), os.path.join(repo, "result.txt"))
        self.assertEqual((r.returncode, r.stdout), (0, "COUNT pass_lines=3 rc0_lines=3 -> MATCH\n" + rec(3) + "\n"))
        self.assertEqual(self.git(repo, "stash", "list").stdout, "")
        # plant: the working file is the tracked out.txt. The append after g lands on the reverted file, the pop then refuses, the earlier lines stay in the stash.
        plant = mutate(tool_text(), self.T_WORK, 'work="$root/out.txt"')
        script = self.variant("plant4.sh", plant)
        repo = self.repo("p4")
        r = self.run_tool(script, repo, self.mods(batch), os.path.join(repo, "result.txt"))
        got = self.lines(os.path.join(repo, "result.txt"))
        self.assertNotIn("PASS 1 tests 0.05s [a1]", got)                          # a1's line is gone from the working file
        self.assertNotIn("rc=0 a1", got)
        self.assertEqual(sum(1 for x in got if x.startswith("PASS ")), 2)
        self.assertNotEqual(self.git(repo, "stash", "list").stdout, "")           # and it sits in a stash that never came back


# ====================================================================================================================== T6b
class TestT6bTheRecordsCheck(Scratch):
    """Board :7666: records counted against the modules file the tool was given. The class the pass-against-codes ratio cannot see: the pass line and the
    rc line of ONE module vanishing together, which leaves both sides of the ratio short by one."""
    T_APPEND = TestT6ThePlants.T_APPEND
    DROP_BOTH_OF_N = 'if [ "$n" -ne %d ]; then printf \'%%s\\n\' "$rec"; fi >> "$work"'
    T_RECORDS_TEST = 'if [ "$reccount" -eq "$modcount" ]; then'

    def test_a_wrapper_that_drops_both_lines_of_one_module_reds_the_records_check_while_the_old_count_still_reads_match(self):
        names = sixty()
        plant = mutate(tool_text(), self.T_APPEND, self.DROP_BOTH_OF_N % 7)
        repo = self.repo("p5")
        out = os.path.join(self.tmp, "o5.txt")
        r = self.run_tool(self.variant("plant5.sh", plant), repo, self.mods(names), out)
        want = ["COUNT pass_lines=59 rc0_lines=59 -> MATCH",                    # the old ratio is blind to it: both sides fell together
                "RECORDS records=59 modules=60 -> MISMATCH missing=1",
                "LOST " + names[6]]
        self.assertEqual(r.stdout.split("\n")[:-1], want)
        self.assertEqual(r.returncode, 1)
        self.assertEqual(self.lines(out)[-3:], want)                            # and the out-file carries it
        # the control: the real tool on the same batch reads both MATCH and exits 0
        repo = self.repo("p5c")
        r = self.run_tool(TOOL, repo, self.mods(names), os.path.join(self.tmp, "o5c.txt"))
        self.assertEqual((r.returncode, r.stdout.split("\n")[:-1]), (0, ["COUNT pass_lines=60 rc0_lines=60 -> MATCH", rec(60)]))

    def test_plant_6_a_records_check_that_cannot_fail_reads_match_on_the_same_lossy_batch_which_the_real_check_refuses(self):
        names = sixty()
        lossy = mutate(tool_text(), self.T_APPEND, self.DROP_BOTH_OF_N % 7)
        blind = mutate(lossy, self.T_RECORDS_TEST, "if true; then")
        repo = self.repo("p6")
        r = self.run_tool(self.variant("plant6.sh", blind), repo, self.mods(names), os.path.join(self.tmp, "o6.txt"))
        self.assertEqual((r.returncode, r.stdout.split("\n")[0:2]),
                         (0, ["COUNT pass_lines=59 rc0_lines=59 -> MATCH", "RECORDS records=59 modules=60 -> MATCH"]))

    def test_a_repeated_module_name_with_one_record_missing_is_named_once(self):
        plant = mutate(tool_text(), self.T_APPEND, self.DROP_BOTH_OF_N % 2)
        repo = self.repo("p7")
        r = self.run_tool(self.variant("plant7.sh", plant), repo, self.mods(["a1", "a1", "a1"]), os.path.join(self.tmp, "o7.txt"))
        self.assertEqual((r.returncode, r.stdout.split("\n")[:-1]),
                         (1, ["COUNT pass_lines=2 rc0_lines=2 -> MATCH", "RECORDS records=2 modules=3 -> MISMATCH missing=1", "LOST a1"]))
        repo = self.repo("p7c")
        r = self.run_tool(TOOL, repo, self.mods(["a1", "a1", "a1"]), os.path.join(self.tmp, "o7c.txt"))
        self.assertEqual((r.returncode, r.stdout.split("\n")[:-1]), (0, ["COUNT pass_lines=3 rc0_lines=3 -> MATCH", rec(3)]))

    def test_the_two_checks_both_fail_in_one_batch_and_the_exit_is_one(self):
        # a silent module (pass line missing, rc line present) and a module with no record at all, in one batch
        plant = mutate(tool_text(), self.T_APPEND, self.DROP_BOTH_OF_N % 3)
        repo = self.repo("p8")
        r = self.run_tool(self.variant("plant8.sh", plant), repo, self.mods(["a1", "s1", "a2", "a3"]), os.path.join(self.tmp, "o8.txt"))
        self.assertEqual((r.returncode, r.stdout.split("\n")[:-1]),
                         (1, ["COUNT pass_lines=2 rc0_lines=3 -> MISMATCH lost=1", "LOST s1", "RECORDS records=3 modules=4 -> MISMATCH missing=1", "LOST a2"]))


# ====================================================================================================================== T7
class TestT7TheCallShape(Scratch):
    def test_a_bad_call_exits_two(self):
        for argv in ([], ["only-one"], ["a", "b", "c"]):
            r = subprocess.run(["bash", TOOL] + argv, capture_output=True, text=True, stdin=subprocess.DEVNULL)
            self.assertEqual((r.returncode, r.stdout), (2, ""), argv)
        r = subprocess.run(["bash", TOOL, os.path.join(self.tmp, "nope.txt"), os.path.join(self.tmp, "o.txt")], capture_output=True, text=True)
        self.assertEqual(r.returncode, 2)
        r = subprocess.run(["bash", TOOL, self.mods(["a1"]), os.path.join(self.tmp, "nodir", "o.txt")], capture_output=True, text=True)
        self.assertEqual(r.returncode, 2)

    def test_blank_lines_are_skipped_and_a_last_module_without_a_newline_runs(self):
        repo = self.repo()
        p = os.path.join(self.tmp, "m.txt")
        with open(p, "w") as fh:
            fh.write("a1\n\n\na2\n\na3")
        out = os.path.join(self.tmp, "o.txt")
        r = self.run_tool(TOOL, repo, p, out)
        self.assertEqual((r.returncode, r.stdout), (0, "COUNT pass_lines=3 rc0_lines=3 -> MATCH\n" + rec(3) + "\n"))
        self.assertEqual([x for x in self.lines(out) if x.startswith("rc=")], ["rc=0 a1", "rc=0 a2", "rc=0 a3"])

    def test_relative_paths_are_taken_from_the_callers_folder(self):
        repo = self.repo()
        self.mods(["a1"], name="m.txt")
        env = dict(os.environ, AWIGOS_RUNHOST_ROOT=repo, AWIGOS_RUNHOST_RUN="bash " + self.stub, TMPDIR=self.base)
        r = subprocess.run(["bash", TOOL, "m.txt", "rel.out"], cwd=self.tmp, env=env, capture_output=True, text=True, stdin=subprocess.DEVNULL)
        self.assertEqual((r.returncode, r.stdout), (0, "COUNT pass_lines=1 rc0_lines=1 -> MATCH\n" + rec(1) + "\n"))
        self.assertTrue(os.path.isfile(os.path.join(self.tmp, "rel.out")))


# ====================================================================================================================== T8
class TestT8TheCensusAndTheLaw(unittest.TestCase):
    def test_the_census_entry_names_this_module_and_the_tool(self):
        sys.path.insert(0, HERE)
        import suite_classes as sc
        self.assertEqual(sc.SUITE_CLASSES["test_c9_maint42_the_host_batch_wrapper"], (sc.TREE_BOUND, "tools/test/runhost.sh"))
        with open(SUITE, encoding="utf-8") as fh:
            self.assertEqual(fh.read().count('"test_c9_maint42_the_host_batch_wrapper"'), 1)

    def test_this_module_does_not_spell_a_booting_literal_whole(self):
        with open(THIS, encoding="utf-8") as fh:
            text = fh.read()
        self.assertNotIn("qemu-system-" + "x86_64", text)

    def test_the_law_file_has_its_header_and_names_the_three_forms_and_the_tool(self):
        with open(LAW, encoding="utf-8") as fh:
            text = fh.read()
        lines = text.split("\n")
        self.assertTrue(lines[0].startswith("<!-- gov-" "os provenance"), lines[0])
        self.assertTrue(re.fullmatch(r"<!-- doc: class=CANON status=LIVE supersedes=- superseded-by=- verified=\d{4}-\d{2}-\d{2} -->", lines[1]), lines[1])
        self.assertEqual(lines[2], "# BATCH-LOG LAW")
        for need in ("out of tree then copy", "capture then one append by path", "a counter that fails on a mismatch", "tools/test/runhost.sh",
                     "claude-git-autosync.sh", "THE RESIDUAL"):
            self.assertIn(need, text)


if __name__ == "__main__":
    unittest.main()
