# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: engine-tests · OS-architecture vocabulary (a host-side test-gate tool that holds the sweep lock and
# the body-boot lock once for a list of test modules gains a selection mode: it prints, for every module of the full list, whether the selection ran or skipped it
# and the recorded reason, refuses a skip that has no row or names a module that must always run, and compares a selection with a full run's own table).
# HOST ONLY: scratch trees of tiny modules, scratch locks, a stub probe; no guest, no ssh, no boot. NON-GOAL: no offensive capability. Full declaration: SCOPE-STATEMENT.md.
"""C9-MAINT-56 - THE GATE PRINTS WHAT A SELECTION RAN AND SKIPPED AND WHY, AND REFUSES A SKIP WITH NO ROW: tools/test/gate.py selection mode and tools/test/gate-always.txt.
(planning/exec/C9-MAINT-56-THE-GATE-PRINTS-WHAT-A-SELECTION-RAN-AND-SKIPPED-AND-WHY-AND-REFUSES-A-SKIP-WITH-NO-ROW.md, plan sha256
e81e2bd7baaf6227485cf1f6d98386c7e61db69be8020e33430d7b811245f037. Archi's principles: board :7631, :7644, :7647, :7682.) The binding read for tests/suite_classes.py is
the tool's path: tools/test/gate.py.

The tool is driven as a PROCESS on a scratch root of crafted modules with scratch lock files; the real locks are never named, the probe is a stub shell command, and the
hygiene call is off. Every expected value is written by hand (rule 16). Every plant is the LIVE tool's own source with ONE term changed (the term is asserted to occur
exactly once, so a plant cannot silently be a no-op), run beside copies of run.py and sweep.py in a scratch folder, and each is run once on the real check before it is
believed (planning/evidence/C9-MAINT-56-*/A2-plants-first-run.txt).

  T0  static: the always-run file is exactly the keep list's five, each a tests/ file named in the keep-list note; this module and the tool spell no real lock or booting literal.
  T1  THE OLD ARGUMENTS: output and exit code of the tool equal the pre-edit tool's on a pass, a fail and a skipped class (the clock-dependent fields masked).
  T2  THE REFUSALS: nine selection files, one per refusal and one with two faults, each exit 3, each naming its line, each taking no lock (both scratch locks are HELD while the
      gate is asked, and it returns at once); the extra refusals (a repeated line, an unknown verb, a malformed token, no module run, an absent or empty always-run list).
  T3  THE CLEAN SELECTION runs, prints one row per module of the FULL list, the SKIPPED rows carry the line's tokens verbatim, an absent line is RUN-BY-DEFAULT, a module
      whose class skipped reads PASS (guest skipped), and a skipped red module is not run and does not turn the exit red.
  T4  --dry-run prints the table, takes no lock, runs nothing.
  T5  --replay-of: a skipped module PASS in the full run prints no MISS and exits 0; the same FAIL (or absent) prints MISS and exits 4; a log it cannot read exactly is refused.
  T6  --founding.
  T7  THE PLANTS, each run once on the real check.
"""
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
import unittest

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GATE = os.path.join(REPO, "tools", "test", "gate.py")
RUN_PY = os.path.join(REPO, "tools", "test", "run.py")
SWEEP_PY = os.path.join(REPO, "tools", "test", "sweep.py")
ALWAYS = os.path.join(REPO, "tools", "test", "gate-always.txt")
KEEP_LIST = os.path.join(REPO, "planning", "method", "GUEST-GATE-KEEP-LIST-AND-CANDIDATES-2026-10-18.md")
EVIDENCE = os.path.join(REPO, "planning", "evidence")

# the real lock paths and the booting literal are ASSEMBLED, never written whole: this module is read by whole-tree scans
REAL_SWEEP_LOCK = "/tmp/awigos-" + "sweep.lock"
REAL_BOOT_LOCK = "/tmp/awigos-" + "body-boot.lock"
BOOTING = "qemu-system-" + "x86_64"

# the keep list's five, written by hand from the keep-list note section 2 and board :7631 / :7682 (short name -> the tests/ module)
FIVE = {
    "p3m1": "test_c9_p3m1_the_box_presents_the_controller_and_the_disk",
    "p8b": "test_c9_p8b_linux_entry",
    "p3k": "test_c9_p3k_the_box_presents_the_controller",
    "p3m4b": "test_c9_p3m4b_the_box_takes_a_message_with_no_wired_line",
    "maint8": "test_c9_maint8_the_first_module_slot_refuses_on_every_image",
}

HOLDER = ("import fcntl, os, sys, time\n"
          "fd = os.open(sys.argv[1], os.O_RDWR | os.O_CREAT, 0o666)\n"
          "fcntl.flock(fd, fcntl.LOCK_EX)\n"
          "open(sys.argv[2], 'w').write('held')\n"
          "time.sleep(float(sys.argv[3]))\n")

MODULE = ("import os, unittest\n"
          "def setUpModule():\n    open(os.path.join(%(marks)r, '%(name)s.start'), 'w').write('ran')\n"
          "class T(unittest.TestCase):\n%(body)s")
BODIES = {                                  # five crafted modules: a pass, a fail, a pass with one skipped test, two passes
    "test_m_a": "    def test_a(self):\n        self.assertTrue(True)\n",
    "test_m_b": "    def test_a(self):\n        self.assertEqual(1, 2)\n",
    "test_m_c": "    def test_a(self):\n        self.assertTrue(True)\n    def test_b(self):\n        self.skipTest('the crafted guest class')\n",
    "test_m_d": "    def test_a(self):\n        self.assertTrue(True)\n",
    "test_m_e": "    def test_a(self):\n        self.assertTrue(True)\n",
}
FULL = "".join(m + "\n" for m in BODIES)                    # the crafted full list: a b c d e
ALWAYS_TXT = "# the crafted always-run list\ntest_m_a\tthe crafted box tip\ntest_m_d\tthe crafted catcher\n"
SKIP_B = "SKIP test_m_b print:planning/x.txt:12 tree:abc1234 plants:test_m_a"
SKIP_E = "SKIP test_m_e print:t.txt:3 tree:0123456789abcdef0123456789abcdef01234567 plants:none"
CLEAN = "# the clean selection\nRUN test_m_a\n%s\nRUN test_m_d\n%s\n" % (SKIP_B, SKIP_E)          # test_m_c has no line: RUN-BY-DEFAULT


def mask(text):
    """The clock-dependent fields of the tool's output masked: UTC stamps, decimal seconds and the padding the seconds' width sets. Nothing else."""
    t = re.sub(r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}Z", "<UTC>", text)
    t = re.sub(r"[0-9]{2}:[0-9]{2}:[0-9]{2}Z", "<hms>", t)
    t = re.sub(r"[0-9]+\.[0-9]+", "<n>", t)
    return re.sub(r" {2,}", "  ", t)


class Rig:
    """One scratch world: root with crafted modules, marks, locks and a tools folder holding a gate.py, run.py and sweep.py."""

    def __init__(self):
        self.tmp = tempfile.mkdtemp(prefix="awigos-m56-test-")
        self.root, self.marks = os.path.join(self.tmp, "root"), os.path.join(self.tmp, "marks")
        os.makedirs(os.path.join(self.root, "tests"))
        os.makedirs(self.marks)
        for name, body in BODIES.items():
            self.put(os.path.join(self.root, "tests", name + ".py"), MODULE % {"marks": self.marks, "name": name, "body": body})
        self.sl, self.bl = os.path.join(self.tmp, "sweep.lock"), os.path.join(self.tmp, "boot.lock")
        self.mem = os.path.join(self.tmp, "meminfo")
        self.put(self.mem, "MemTotal:       8000000 kB\nMemAvailable:   %d kB\n" % (8 * 1048576))
        self.full = self.put(os.path.join(self.tmp, "full.txt"), FULL)
        self.always = self.put(os.path.join(self.tmp, "always.txt"), ALWAYS_TXT)
        self.n = 0
        self.held = False
        self.procs = []
        self.env = dict(os.environ)
        self.env.pop("AWIGOS_GUEST_BLOCKED", None)
        self.env["PATH"] = os.pathsep.join(d for d in self.env.get("PATH", "").split(os.pathsep) if "awigos-nossh-" not in d)

    @staticmethod
    def put(path, text):
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(text)
        return path

    def close(self):
        for p in self.procs:
            if p.poll() is None:
                p.kill()
            p.wait()
        shutil.rmtree(self.tmp, ignore_errors=True)

    def tool(self, gate_src=None, name="tool"):
        """A scratch tools/test folder holding run.py, sweep.py and a gate.py (the live one, or `gate_src`'s text); returns the gate.py path."""
        d = os.path.join(self.tmp, name, "tools", "test")
        os.makedirs(d, exist_ok=True)
        shutil.copy(RUN_PY, os.path.join(d, "run.py"))
        shutil.copy(SWEEP_PY, os.path.join(d, "sweep.py"))
        g = os.path.join(d, "gate.py")
        if gate_src is None:
            shutil.copy(GATE, g)
        else:
            self.put(g, gate_src)
        return g

    def sel(self, text):
        self.n += 1
        return self.put(os.path.join(self.tmp, "sel-%d.txt" % self.n), text)

    def log(self):
        self.n += 1
        return os.path.join(self.tmp, "gate-%d.log" % self.n)

    def clear_marks(self):
        for f in os.listdir(self.marks):
            os.remove(os.path.join(self.marks, f))

    def ran(self):
        return sorted(f[:-6] for f in os.listdir(self.marks) if f.endswith(".start"))

    def run(self, gate_py, args, timeout=60):
        """The gate as a process; (exit code, stdout, stderr). Every run carries a stub probe, no hygiene call, the scratch locks and the scratch meminfo."""
        base = ["--root", self.root, "--sweep-lock", self.sl, "--boot-lock", self.bl, "--meminfo", self.mem, "--probe", "echo probe-ok", "--no-hygiene",
                "--floor-poll", "0.2"]
        p = subprocess.run([sys.executable, gate_py] + base + list(args), capture_output=True, text=True, timeout=timeout, env=self.env, stdin=subprocess.DEVNULL)
        return p.returncode, p.stdout, p.stderr

    def select(self, gate_py, sel_text, extra=(), always=None, full=None):
        return self.run(gate_py, ["--full-list", full or self.full, "--select", self.sel(sel_text), "--always-list", always or self.always] + list(extra))

    def hold_both_locks(self, seconds=120):
        """Another seat holds BOTH scratch locks: a gate that tried to take either would wait. Returns once both are held."""
        if self.held:
            return
        for lock in (self.sl, self.bl):
            mark = lock + ".held"
            p = subprocess.Popen([sys.executable, "-c", HOLDER, lock, mark, str(seconds)])
            self.procs.append(p)
            for _ in range(500):
                if os.path.exists(mark):
                    break
                time.sleep(0.02)
            else:
                raise AssertionError("the holder never held " + lock)
        self.held = True


class Base(unittest.TestCase):
    def setUp(self):
        self.rig = Rig()
        self.addCleanup(self.rig.close)
        self.gate = self.rig.tool()


# ------------------------------------------------------------------------------------------------------------------ plants
# each plant: (term in the live tool, exactly once, replacement). The plant tool is the live source with only that term changed.
PLANTS = {
    1: ("        if mod in always:\n", "        if False:\n"),                                                                # the always-run check removed
    2: ('        elif sel.get(pm, {"state": "RUN"})["state"] != "RUN":\n', "        elif False:\n"),                          # the plants-held-by check removed
    3: ('sel[m]["state"] if m in sel else "RUN-BY-DEFAULT"', 'sel[m]["state"] if m in sel else "SKIP"'),                      # the absent-module rule changed to skip
    4: ("        v = full_run.get(m)\n", '        v = full_run.get(plan[0]["module"])\n'),                                      # the replay reads the wrong module's verdict
    5: ("        if founding:\n", "        if False:\n"),                                                                    # --founding ignored
}


def live_source():
    with open(GATE, encoding="utf-8") as fh:
        return fh.read()


def plant_source(n):
    src = live_source()
    term, new = PLANTS[n]
    assert src.count(term) == 1, "plant %d term occurs %d times in the live tool" % (n, src.count(term))
    return src.replace(term, new)


# ------------------------------------------------------------------------------------------------------------------ the checks
# Each check drives a gate.py (the live one, or a plant) in a fresh scenario and returns a list of failure sentences; [] = it holds.

def check_always_run_skip_refused(rig, gate_py):
    bad = []
    rig.hold_both_locks()
    rc, out, err = rig.select(gate_py, "SKIP test_m_a print:p.txt:1 tree:abc1234 plants:none\nRUN test_m_d\n", extra=["--dry-run"])
    if rc != 3 or "[test_m_a] is on the always-run list (the crafted box tip)" not in err:
        bad.append("a SKIP of an always-run module was not refused: exit %d, stderr %r" % (rc, err))
    return bad


def check_plants_module_must_run(rig, gate_py):
    bad = []
    rc, out, err = rig.select(gate_py, "SKIP test_m_b print:p.txt:1 tree:abc1234 plants:test_m_e\nSKIP test_m_e print:p.txt:2 tree:abc1234 plants:none\nRUN test_m_a\nRUN test_m_d\n",
                              extra=["--dry-run"])
    if rc != 3 or "[test_m_b] plants: names [test_m_e], which is SKIPPED in this selection" not in err:
        bad.append("a SKIP whose plants module is also skipped was not refused: exit %d, stderr %r" % (rc, err))
    return bad


def check_absent_module_runs(rig, gate_py):
    bad = []
    rig.clear_marks()
    rc, out, err = rig.select(gate_py, "RUN test_m_a\nRUN test_m_d\n", extra=["--stop-at-first-red"])
    if "test_m_b" not in rig.ran():
        bad.append("test_m_b has no line and was not run (ran: %s)" % rig.ran())
    if not re.search(r"^test_m_b +RUN-BY-DEFAULT ", out, re.M):
        bad.append("test_m_b is not printed as RUN-BY-DEFAULT")
    return bad


def check_replay_reads_the_skipped_modules_verdict(rig, gate_py):
    bad = []
    log = rig.put(os.path.join(rig.tmp, "full-run.log"), FULL_RUN_LOG)           # test_m_b FAIL, everything else PASS
    rc, out, err = rig.select(gate_py, "RUN test_m_a\n%s\nRUN test_m_d\n" % SKIP_B, extra=["--replay-of", log])
    if rc != 4 or "MISS test_m_b" not in out:
        bad.append("a skipped module that FAILED in the full run did not print MISS and exit 4: exit %d, out %r" % (rc, out))
    return bad


def check_founding_refuses_a_skip(rig, gate_py):
    bad = []
    rc, out, err = rig.select(gate_py, CLEAN, extra=["--founding", "--dry-run"])
    if rc != 3 or err.count("is SKIPPED under --founding") != 2:
        bad.append("--founding did not refuse both SKIP lines: exit %d, stderr %r" % (rc, err))
    return bad


# a full run's gate log as the tool writes it: five rows, test_m_b FAIL (the table is the old one, so the verdict is the last cell)
FULL_RUN_LOG = ("GATE HOLD START 2026-10-19T01:00:00Z modules=5 floor=1.5 GiB floor-wait=1800.0 s sweep-lock=/x boot-lock=/y\n"
                "GATE TABLE (seconds; times UTC; clock = floor clear to after-probe, setup = clock - unittest, waited = the floor wait)\n"
                "module    start      end        clock_s  unittest_s  setup_s  waited_s  verdict\n"
                "test_m_a  01:00:00Z  01:00:10Z  10.0     9.5         0.5      0.0       PASS\n"
                "test_m_b  01:00:10Z  01:00:20Z  10.0     9.5         0.5      0.0       FAIL\n"
                "test_m_c  01:00:20Z  01:00:30Z  10.0     9.5         0.5      0.0       PASS\n"
                "test_m_d  01:00:30Z  01:00:40Z  10.0     9.5         0.5      0.0       PASS\n"
                "test_m_e  01:00:40Z  01:00:50Z  10.0     9.5         0.5      0.0       PASS\n"
                "WAITED total 0.0 s = locks 0.0 s + floors 0.0 s\n"
                "GATE EXIT 1\n")


# ------------------------------------------------------------------------------------------------------------------ T0
class TestT0Static(unittest.TestCase):
    def test_the_always_run_file_is_exactly_the_keep_lists_five_each_with_a_reason(self):
        with open(ALWAYS, encoding="utf-8") as fh:
            rows = [ln.rstrip("\n").split("\t") for ln in fh if ln.strip() and not ln.lstrip().startswith("#")]
        self.assertEqual(sorted(r[0] for r in rows), sorted(FIVE.values()))
        for r in rows:
            self.assertEqual(len(r), 2, r)
            self.assertTrue(r[1].strip(), "no reason on " + r[0])

    def test_each_of_the_five_is_a_tests_file_and_is_named_in_the_keep_list_note(self):
        with open(KEEP_LIST, encoding="utf-8") as fh:
            note = fh.read()
        for short, full in FIVE.items():
            self.assertTrue(os.path.isfile(os.path.join(REPO, "tests", full + ".py")), full)
            self.assertIn(short, note, "the keep-list note does not name " + short)

    def test_the_keep_lists_three_guest_only_red_catchers_are_in_the_file_by_the_notes_own_words(self):
        with open(KEEP_LIST, encoding="utf-8") as fh:
            note = fh.read()
        line = next(ln for ln in note.splitlines() if ln.startswith("- The three GUEST-ONLY reds"))
        for short in ("p3k", "p3m4b", "maint8"):
            self.assertIn(short, line)

    def test_neither_this_module_nor_the_tool_spells_a_real_lock_or_the_booting_literal(self):
        for path in (__file__, GATE, ALWAYS):
            with open(path, encoding="utf-8") as fh:
                text = fh.read()
            for lit in (REAL_SWEEP_LOCK, REAL_BOOT_LOCK, BOOTING):
                self.assertEqual(text.count(lit), 0, "%s spells %s whole" % (os.path.basename(path), lit))

    def test_the_plant_terms_each_occur_once_in_the_live_tool(self):
        src = live_source()
        for n, (term, new) in PLANTS.items():
            self.assertEqual(src.count(term), 1, "plant %d" % n)
            self.assertNotEqual(term, new)

    def test_the_always_run_file_is_read_at_use_not_copied_into_the_tool(self):
        src = live_source()
        self.assertIn('DEFAULT_ALWAYS = os.path.join(HERE, "gate-always.txt")', src)
        for short, full in FIVE.items():
            self.assertNotIn(full, src, "the tool spells %s: the list is the file's, read at use" % short)


# ------------------------------------------------------------------------------------------------------------------ T1
OLD_TOOL = None


def find_old_tool():
    for d in sorted(os.listdir(EVIDENCE)):
        if d.startswith("C9-MAINT-56-"):
            p = os.path.join(EVIDENCE, d, "A2-gate-BASE-pre-edit.py.txt")
            if os.path.isfile(p):
                return p
    return None


class TestT1TheOldArguments(Base):
    def test_the_pre_edit_tool_is_the_one_in_the_evidence_folder(self):
        old = find_old_tool()
        self.assertIsNotNone(old, "the pre-edit tool copy is not in planning/evidence/C9-MAINT-56-*/")
        import hashlib
        with open(old, "rb") as fh:
            self.assertEqual(hashlib.sha256(fh.read()).hexdigest(), "525cc3290c1598cbcd40158be83ad693755ba9fb323c3db6dcc853a2fd8099e0")

    def test_old_arguments_give_the_same_output_and_exit_code_as_the_pre_edit_tool(self):
        old = find_old_tool()
        with open(old, encoding="utf-8") as fh:
            old_gate = self.rig.tool(fh.read(), "old")
        new_gate = self.rig.tool(None, "new")
        for mods, extra in ((["test_m_a", "test_m_b", "test_m_c"], []), (["test_m_a", "test_m_b", "test_m_c", "test_m_d"], ["--stop-at-first-red"]),
                            (["test_m_c"], []), (["test_m_a", "test_m_d"], [])):
            self.rig.clear_marks()
            o = self.rig.run(old_gate, mods + extra)
            self.rig.clear_marks()
            n = self.rig.run(new_gate, mods + extra)
            self.assertEqual(n[0], o[0], "exit code, %s" % mods)
            self.assertEqual(mask(n[1]), mask(o[1]), "stdout, %s" % mods)
            self.assertEqual(n[2], o[2], "stderr, %s" % mods)
        # the refusals of the old tool are the new tool's too
        for args in ([], ["test_m_nosuch"], ["test_m_a", "test_m_a"]):
            o, n = self.rig.run(old_gate, args), self.rig.run(new_gate, args)
            self.assertEqual((n[0], mask(n[1]), n[2]), (o[0], mask(o[1]), o[2]), args)

    def test_the_old_table_has_no_selection_column_and_a_skipped_class_is_plain_pass(self):
        rc, out, err = self.rig.run(self.gate, ["test_m_c"])
        self.assertEqual(rc, 0)
        self.assertRegex(out, r"(?m)^test_m_c +[0-9:Z]+ +[0-9:Z]+ +[0-9.]+ +[0-9.]+ +[0-9.]+ +[0-9.]+ +PASS$")
        self.assertIn("skipped=1 GUEST", out)

    def test_the_selection_flags_without_select_and_modules_beside_select_are_exit_3(self):
        for args in (["test_m_a", "--dry-run"], ["--dry-run"], ["--founding", "test_m_a"], ["--replay-of", "x"], ["--always-list", self.rig.always, "test_m_a"],
                     ["--full-list", self.rig.full, "test_m_a"]):
            rc, out, err = self.rig.run(self.gate, args)
            self.assertEqual(rc, 3, args)
            self.assertIn("no lock was taken", err, args)
        rc, out, err = self.rig.run(self.gate, ["test_m_a", "--select", self.rig.sel(CLEAN), "--full-list", self.rig.full, "--always-list", self.rig.always])
        self.assertEqual(rc, 3)
        self.assertIn("modules are given beside --select", err)
        rc, out, err = self.rig.run(self.gate, ["--select", self.rig.sel(CLEAN)])
        self.assertEqual((rc, "--select needs --full-list" in err), (3, True))
        rc, out, err = self.rig.run(self.gate, ["--full-list", self.rig.full, "--select", self.rig.sel(CLEAN), "--always-list", self.rig.always, "--dry-run", "--replay-of", "x"])
        self.assertEqual((rc, "two different acts" in err), (3, True))


# ------------------------------------------------------------------------------------------------------------------ T2
# (selection text, the line number the fault names, the fragment of its sentence), written by hand
REFUSALS = [
    ("1 module not in the full list", "RUN test_m_a\nRUN test_m_zzz\nRUN test_m_d\n", [(2, "[test_m_zzz] is not in the full list")]),
    ("2 SKIP without its print token", "RUN test_m_a\nSKIP test_m_b tree:abc1234 plants:test_m_a\nRUN test_m_d\n", [(2, "[test_m_b] SKIP is refused, print: is missing")]),
    ("3 SKIP without its tree token", "RUN test_m_a\nSKIP test_m_b print:p.txt:1 plants:test_m_a\nRUN test_m_d\n", [(2, "[test_m_b] SKIP is refused, tree: is missing")]),
    ("4 SKIP without its plants token", "RUN test_m_a\nSKIP test_m_b print:p.txt:1 tree:abc1234\nRUN test_m_d\n", [(2, "[test_m_b] SKIP is refused, plants: is missing")]),
    ("5 SKIP of an always-run module", "SKIP test_m_a print:p.txt:1 tree:abc1234 plants:none\nRUN test_m_d\n",
     [(1, "[test_m_a] is on the always-run list (the crafted box tip) and may never be skipped")]),
    ("6 SKIP whose plants module is also skipped", "RUN test_m_a\nSKIP test_m_b print:p.txt:1 tree:abc1234 plants:test_m_e\nRUN test_m_d\nSKIP test_m_e print:p.txt:2 tree:abc1234 plants:none\n",
     [(2, "[test_m_b] plants: names [test_m_e], which is SKIPPED in this selection (the plants survive)")]),
    ("7 SKIP whose plants module is not in the full list", "RUN test_m_a\nSKIP test_m_b print:p.txt:1 tree:abc1234 plants:test_m_zzz\nRUN test_m_d\n",
     [(2, "[test_m_b] plants: names [test_m_zzz], which is not in the full list")]),
    ("9 two faults in one file", "SKIP test_m_a print:p.txt:1 tree:abc1234 plants:none\nSKIP test_m_b print:p.txt:2 plants:test_m_d\nRUN test_m_d\n",
     [(1, "[test_m_a] is on the always-run list"), (2, "[test_m_b] SKIP is refused, tree: is missing")]),
]
EXTRA_REFUSALS = [
    ("a module with two lines", "RUN test_m_a\nRUN test_m_a\nRUN test_m_d\n", [(2, "[test_m_a] has a second line (the first is line 1)")]),
    ("an unknown verb", "RUN test_m_a\nDROP test_m_b\nRUN test_m_d\n", [(2, "a selection line starts RUN <module> or SKIP <module>")]),
    ("a print token that is not path:line", "RUN test_m_a\nSKIP test_m_b print:planning/x.txt tree:abc1234 plants:test_m_a\nRUN test_m_d\n",
     [(2, "print: must be <path>:<line>")]),
    ("a tree token that is not a commit", "RUN test_m_a\nSKIP test_m_b print:p.txt:1 tree:HEAD plants:test_m_a\nRUN test_m_d\n", [(2, "tree: must be a commit")]),
    ("an empty plants value", "RUN test_m_a\nSKIP test_m_b print:p.txt:1 tree:abc1234 plants:\nRUN test_m_d\n", [(2, "plants: has no value")]),
    ("an unknown token on a SKIP", "RUN test_m_a\nSKIP test_m_b print:p.txt:1 tree:abc1234 plants:test_m_a why:slow\nRUN test_m_d\n", [(2, "carries an unknown token `why:slow`")]),
    ("a RUN line with more on it", "RUN test_m_a extra\nRUN test_m_d\n", [(1, "a RUN line is `RUN <module>` and nothing else")]),
]


class TestT2TheRefusals(Base):
    def refused(self, text, faults, extra=()):
        self.rig.hold_both_locks()                      # any attempt to take a lock would wait: the gate must return at once
        rc, out, err = self.rig.select(self.gate, text, extra=extra)
        self.assertEqual(rc, 3, err)
        self.assertNotIn("GATE HOLD START", out)
        self.assertNotIn("WAITING", out + err)
        self.assertIn("no lock was taken", err)
        self.assertEqual(self.rig.ran(), [], "a module ran")
        for no, frag in faults:
            self.assertTrue(any(ln.startswith("gate.py: SELECTION REFUSED ") and (" line %d: " % no) in ln and frag in ln for ln in err.splitlines()),
                            "no refusal names line %d with %r in:\n%s" % (no, frag, err))
        self.assertIn("gate.py: %d fault(s); no lock was taken" % len(faults), err)

    def test_the_eight_refusals_and_the_two_faults_file_each_exit_3_name_their_line_and_take_no_lock(self):
        self.assertEqual(len(REFUSALS), 8)
        for label, text, faults in REFUSALS:
            with self.subTest(label):
                self.refused(text, faults)

    def test_nine_files_with_the_founding_refusal(self):
        # the ninth refusal: the clean selection under --founding is refused for BOTH its SKIP lines, nothing else
        self.refused(CLEAN, [(3, "[test_m_b] is SKIPPED under --founding"), (5, "[test_m_e] is SKIPPED under --founding")], extra=["--founding"])

    def test_the_extra_refusals(self):
        for label, text, faults in EXTRA_REFUSALS:
            with self.subTest(label):
                self.refused(text, faults)

    def test_an_absent_line_is_not_a_refusal_even_with_every_other_module_skipped_but_one(self):
        rc, out, err = self.rig.select(self.gate, "SKIP test_m_b print:p.txt:1 tree:abc1234 plants:test_m_a\nSKIP test_m_c print:p.txt:2 tree:abc1234 plants:test_m_a\n"
                                       "SKIP test_m_e print:p.txt:3 tree:abc1234 plants:none\n", extra=["--dry-run"])
        self.assertEqual(rc, 0, err)                    # test_m_a and test_m_d have no line: both RUN-BY-DEFAULT, which also satisfies the plants and the always-run list
        self.assertRegex(out, r"(?m)^test_m_a +RUN-BY-DEFAULT ")
        self.assertRegex(out, r"(?m)^test_m_d +RUN-BY-DEFAULT ")

    def test_a_selection_that_runs_no_module_is_refused(self):
        rig = self.rig
        always = rig.put(os.path.join(rig.tmp, "always-b.txt"), "test_m_a\tthe crafted box tip\n")
        rc, out, err = rig.select(self.gate, "SKIP test_m_b print:p.txt:1 tree:abc1234 plants:none\n", always=always, full=rig.put(os.path.join(rig.tmp, "full-b.txt"), "test_m_b\n"))
        self.assertEqual(rc, 3)
        self.assertIn("the selection runs no module", err)

    def test_the_always_run_list_fails_closed(self):
        rig = self.rig
        clean_skip = "RUN test_m_a\n" + SKIP_B + "\n"
        for label, content, frag in (("empty", "", "the always-run list names no module"), ("only comments", "# nothing\n", "the always-run list names no module"),
                                     ("no tab", "test_m_a no tab here\n", "an always-run line is `module<TAB>reason`"),
                                     ("no reason", "test_m_a\t\n", "an always-run line is `module<TAB>reason`")):
            with self.subTest(label):
                a = rig.put(os.path.join(rig.tmp, "always-x.txt"), content)
                rc, out, err = rig.select(self.gate, clean_skip, always=a, extra=["--dry-run"])
                self.assertEqual(rc, 3)
                self.assertIn(frag, err)
        rc, out, err = rig.select(self.gate, clean_skip, always=os.path.join(rig.tmp, "no-such-file.txt"), extra=["--dry-run"])
        self.assertEqual(rc, 3)
        self.assertIn("cannot read the always-run list", err)

    def test_a_full_list_with_a_module_that_has_no_tests_file_is_refused(self):
        rig = self.rig
        full = rig.put(os.path.join(rig.tmp, "full-x.txt"), FULL + "test_m_nosuch\n")
        rc, out, err = rig.select(self.gate, CLEAN, full=full, extra=["--dry-run"])
        self.assertEqual(rc, 3)
        self.assertIn("FULL LIST REFUSED", err)
        self.assertIn("line 6: no tests/<module>.py under", err)

    def test_the_default_always_run_file_refuses_a_skip_of_each_of_the_five_by_its_real_name(self):
        # the committed file, read at use, with real module names: --dry-run takes no lock and runs nothing
        full = self.rig.put(os.path.join(self.rig.tmp, "full-real.txt"), "".join(m + "\n" for m in FIVE.values()) + "test_c9_p3j0_the_8254_is_stamped_on_the_guests_clock\n")
        for short, mod in FIVE.items():
            with self.subTest(short):
                lines = "".join("RUN %s\n" % m for m in FIVE.values() if m != mod)
                text = lines + "RUN test_c9_p3j0_the_8254_is_stamped_on_the_guests_clock\nSKIP %s print:p.txt:1 tree:abc1234 plants:none\n" % mod
                p = subprocess.run([sys.executable, GATE, "--root", REPO, "--full-list", full, "--select", self.rig.sel(text), "--dry-run"],
                                   capture_output=True, text=True, timeout=60, env=self.rig.env, stdin=subprocess.DEVNULL)
                self.assertEqual(p.returncode, 3, p.stderr)
                self.assertIn("[%s] is on the always-run list" % mod, p.stderr)
        # and a skip of a module that is NOT on the list is not refused by it
        text = "".join("RUN %s\n" % m for m in FIVE.values()) + "SKIP test_c9_p3j0_the_8254_is_stamped_on_the_guests_clock print:p.txt:1 tree:abc1234 plants:none\n"
        p = subprocess.run([sys.executable, GATE, "--root", REPO, "--full-list", full, "--select", self.rig.sel(text), "--dry-run"],
                           capture_output=True, text=True, timeout=60, env=self.rig.env, stdin=subprocess.DEVNULL)
        self.assertEqual(p.returncode, 0, p.stderr)


# ------------------------------------------------------------------------------------------------------------------ T3
def parse_sel_table(out):
    """{module: [plan, start, end, clock, unittest, setup, waited, guest, verdict]} from the printed selection table, by hand-written column positions."""
    lines = out.splitlines()
    i = next(k for k, ln in enumerate(lines) if ln.startswith("GATE TABLE"))
    head = lines[i + 1].split()
    assert head == ["module", "plan", "start", "end", "clock_s", "unittest_s", "setup_s", "waited_s", "guest_skipped", "verdict"], head
    rows, j = {}, i + 2
    while j < len(lines) and not lines[j].startswith("WAITED total") and not lines[j].startswith("DRY RUN"):
        f = lines[j].split(None, 9)
        rows[f[0]] = f[1:]
        j += 1
    return rows


class TestT3TheCleanSelection(Base):
    def setUp(self):
        super().setUp()
        self.log = self.rig.log()
        self.rc, self.out, self.err = self.rig.select(self.gate, CLEAN, extra=["--log", self.log])
        self.rows = parse_sel_table(self.out)

    def test_exit_0_and_only_the_run_modules_ran(self):
        self.assertEqual(self.rc, 0, self.out + self.err)
        self.assertEqual(self.rig.ran(), ["test_m_a", "test_m_c", "test_m_d"])          # b and e were skipped; c had no line

    def test_one_row_per_module_of_the_full_list_in_its_order(self):
        self.assertEqual(list(self.rows), ["test_m_a", "test_m_b", "test_m_c", "test_m_d", "test_m_e"])

    def test_the_plan_column_by_hand(self):
        self.assertEqual({m: r[0] for m, r in self.rows.items()},
                         {"test_m_a": "RUN", "test_m_b": "SKIP", "test_m_c": "RUN-BY-DEFAULT", "test_m_d": "RUN", "test_m_e": "SKIP"})

    def test_the_skipped_rows_carry_the_lines_tokens_verbatim(self):
        self.assertEqual(self.rows["test_m_b"][8], "SKIPPED print:planning/x.txt:12 tree:abc1234 plants:test_m_a")
        self.assertEqual(self.rows["test_m_e"][8], "SKIPPED print:t.txt:3 tree:0123456789abcdef0123456789abcdef01234567 plants:none")
        for m in ("test_m_b", "test_m_e"):
            self.assertEqual(self.rows[m][1:8], ["-"] * 7)

    def test_a_ran_row_has_times_and_seconds_and_the_verdict(self):
        for m in ("test_m_a", "test_m_d"):
            r = self.rows[m]
            self.assertRegex(r[1], r"^[0-9]{2}:[0-9]{2}:[0-9]{2}Z$")
            for k in (3, 4, 5, 6):
                self.assertRegex(r[k], r"^[0-9]+\.[0-9]$")
            self.assertEqual((r[7], r[8]), ("guest-skipped=0", "PASS"))

    def test_a_module_that_passes_with_a_skipped_class_reads_pass_guest_skipped_never_plain_pass(self):
        r = self.rows["test_m_c"]
        self.assertEqual((r[7], r[8]), ("guest-skipped=1", "PASS (guest skipped)"))
        self.assertIn("skipped=1 GUEST", self.out)                                       # run.py's own count, in run.py's own line

    def test_the_selection_line_and_the_log(self):
        self.assertRegex(self.out, r"(?m)^SELECTION full=5 run=3 skipped=2 run-by-default=1 founding=no select=")
        with open(self.log, encoding="utf-8") as fh:
            logged = fh.read()
        self.assertEqual(logged, self.out)                                               # everything printed is in the log, by path

    def test_a_skipped_red_module_is_not_run_and_does_not_turn_the_exit_red(self):
        self.assertNotIn("FAIL", self.out)                                               # test_m_b is the crafted red: skipped, never run
        rc, out, err = self.rig.select(self.gate, "RUN test_m_a\nRUN test_m_b\nRUN test_m_d\n" + "SKIP test_m_e print:t.txt:3 tree:abc1234 plants:test_m_a\n")
        self.assertEqual(rc, 1)                                                          # run, it is red
        self.assertEqual(parse_sel_table(out)["test_m_b"][8], "FAIL")

    def test_stop_at_first_red_names_what_was_not_run_and_skipped_rows_stay_skipped(self):
        self.rig.clear_marks()
        rc, out, err = self.rig.select(self.gate, "RUN test_m_a\nRUN test_m_b\nRUN test_m_d\n" + "SKIP test_m_e print:t.txt:3 tree:abc1234 plants:test_m_a\n",
                                       extra=["--stop-at-first-red"])
        rows = parse_sel_table(out)
        self.assertEqual(rc, 1)
        self.assertEqual((rows["test_m_b"][8], rows["test_m_c"][8], rows["test_m_d"][8], rows["test_m_e"][8].split()[0]), ("FAIL", "NOT-RUN", "NOT-RUN", "SKIPPED"))
        self.assertIn("NOT RUN: test_m_c, test_m_d", out)

    def test_the_run_is_one_hold_with_the_locks_taken_once(self):
        self.assertEqual(self.out.count("LOCKS TAKEN"), 1)
        self.assertEqual(self.out.count("GATE HOLD START"), 1)
        self.assertRegex(self.out, r"GATE HOLD START .* modules=3 ")


# ------------------------------------------------------------------------------------------------------------------ T4
class TestT4DryRun(Base):
    def test_dry_run_prints_the_table_takes_no_lock_and_runs_nothing(self):
        self.rig.hold_both_locks()
        rc, out, err = self.rig.select(self.gate, CLEAN, extra=["--dry-run"])
        self.assertEqual(rc, 0, err)
        self.assertEqual(self.rig.ran(), [])
        self.assertNotIn("GATE HOLD START", out)
        rows = parse_sel_table(out)
        self.assertEqual(list(rows), ["test_m_a", "test_m_b", "test_m_c", "test_m_d", "test_m_e"])
        self.assertEqual({m: r[8].split()[0] for m, r in rows.items()},
                         {"test_m_a": "WOULD-RUN", "test_m_b": "SKIPPED", "test_m_c": "WOULD-RUN", "test_m_d": "WOULD-RUN", "test_m_e": "SKIPPED"})
        self.assertIn("DRY RUN: no lock was taken and nothing was run", out)
        self.assertEqual(rows["test_m_b"][8], "SKIPPED print:planning/x.txt:12 tree:abc1234 plants:test_m_a")

    def test_dry_run_writes_the_log_when_asked(self):
        log = self.rig.log()
        rc, out, err = self.rig.select(self.gate, CLEAN, extra=["--dry-run", "--log", log])
        with open(log, encoding="utf-8") as fh:
            self.assertEqual(fh.read(), out)


# ------------------------------------------------------------------------------------------------------------------ T5
class TestT5Replay(Base):
    def replay(self, sel_text, log_text, extra=()):
        self.rig.n += 1
        log = self.rig.put(os.path.join(self.rig.tmp, "full-%d.log" % self.rig.n), log_text)
        self.rig.hold_both_locks()                      # both scratch locks are held: a replay that took either would wait, and the harness would time out
        return self.rig.select(self.gate, sel_text, extra=["--replay-of", log] + list(extra))

    def test_a_skip_that_passed_in_the_full_run_prints_no_miss_and_exits_0(self):
        rc, out, err = self.replay("RUN test_m_a\nSKIP test_m_c print:p.txt:1 tree:abc1234 plants:test_m_a\nRUN test_m_d\n", FULL_RUN_LOG)
        self.assertEqual(rc, 0, err)
        self.assertNotIn("MISS", out)
        self.assertIn("REPLAY test_m_c full-run verdict: PASS", out)
        self.assertIn("REPLAY RESULT skipped=1 hits=1 misses=0", out)
        self.assertEqual(self.rig.ran(), [])                                             # a replay runs nothing

    def test_the_same_skip_with_the_module_FAIL_in_the_full_run_prints_miss_and_exits_4(self):
        rc, out, err = self.replay("RUN test_m_a\n%s\nRUN test_m_d\n" % SKIP_B, FULL_RUN_LOG)
        self.assertEqual(rc, 4, err)
        self.assertIn("REPLAY test_m_b full-run verdict: FAIL", out)
        self.assertRegex(out, r"(?m)^MISS test_m_b$")
        self.assertIn("REPLAY RESULT skipped=1 hits=0 misses=1", out)

    def test_only_the_skipped_modules_are_compared_a_red_module_that_is_run_is_not_a_miss(self):
        rc, out, err = self.replay("RUN test_m_a\nRUN test_m_b\nSKIP test_m_e print:p.txt:1 tree:abc1234 plants:test_m_a\n", FULL_RUN_LOG)
        self.assertEqual(rc, 0, out + err)
        self.assertNotIn("MISS", out)

    def test_two_skips_one_hit_and_one_miss(self):
        rc, out, err = self.replay("RUN test_m_a\n%s\nSKIP test_m_e print:p.txt:1 tree:abc1234 plants:test_m_a\nRUN test_m_d\n" % SKIP_B, FULL_RUN_LOG)
        self.assertEqual(rc, 4)
        self.assertIn("REPLAY RESULT skipped=2 hits=1 misses=1", out)
        self.assertEqual(re.findall(r"(?m)^MISS (\S+)$", out), ["test_m_b"])

    def test_a_skipped_module_absent_from_the_log_is_a_miss(self):
        short = FULL_RUN_LOG.replace("test_m_e  01:00:40Z  01:00:50Z  10.0     9.5         0.5      0.0       PASS\n", "")
        rc, out, err = self.replay("RUN test_m_a\nSKIP test_m_e print:p.txt:1 tree:abc1234 plants:test_m_a\nRUN test_m_d\n", short)
        self.assertEqual(rc, 4)
        self.assertIn("REPLAY test_m_e full-run verdict: ABSENT from the log", out)
        self.assertRegex(out, r"(?m)^MISS test_m_e$")

    def test_a_log_it_cannot_read_exactly_is_refused_never_guessed(self):
        sel = "RUN test_m_a\nSKIP test_m_c print:p.txt:1 tree:abc1234 plants:test_m_a\nRUN test_m_d\n"
        row_c = "test_m_c  01:00:20Z  01:00:30Z  10.0     9.5         0.5      0.0       PASS\n"
        cases = {
            "no table": "GATE HOLD START x\nGATE EXIT 0\n",
            "two tables": FULL_RUN_LOG + FULL_RUN_LOG,
            "an unknown header": FULL_RUN_LOG.replace("verdict\n", "result\n"),
            "a header with a column missing": FULL_RUN_LOG.replace("setup_s  ", ""),
            "a row with a cell missing": FULL_RUN_LOG.replace(row_c, "test_m_c  01:00:20Z  01:00:30Z  10.0     9.5         0.5      PASS\n"),
            "a time cell out of shape": FULL_RUN_LOG.replace("01:00:20Z", "1:00:20"),
            "a number cell out of shape": FULL_RUN_LOG.replace("10.0     9.5         0.5      0.0       PASS\ntest_m_d", "ten      9.5         0.5      0.0       PASS\ntest_m_d"),
            "a table never closed": FULL_RUN_LOG.replace("WAITED total 0.0 s = locks 0.0 s + floors 0.0 s\n", ""),
            "a repeated module row": FULL_RUN_LOG.replace(row_c, row_c + row_c),
        }
        for label, text in cases.items():
            with self.subTest(label):
                rc, out, err = self.replay(sel, text)
                self.assertEqual(rc, 3, "%s: %s" % (label, err))
                self.assertIn("gate.py: REPLAY REFUSED ", err)
                self.assertNotIn("MISS", out)
        rc, out, err = self.rig.select(self.gate, sel, extra=["--replay-of", os.path.join(self.rig.tmp, "no-such.log")])
        self.assertEqual(rc, 3)
        self.assertIn("REPLAY REFUSED", err)

    def test_the_replay_validates_the_selection_first(self):
        rc, out, err = self.replay("SKIP test_m_a print:p.txt:1 tree:abc1234 plants:none\nRUN test_m_d\n", FULL_RUN_LOG)
        self.assertEqual(rc, 3)
        self.assertIn("always-run list", err)

    def test_a_selection_runs_table_is_read_by_the_replay_and_pass_guest_skipped_is_a_miss(self):
        # a real selection run writes the log; the replay reads the selection table exactly (the second header)
        log = self.rig.log()
        rc, out, err = self.rig.select(self.gate, "RUN test_m_a\nRUN test_m_c\nRUN test_m_d\nRUN test_m_e\nSKIP test_m_b print:p.txt:1 tree:abc1234 plants:test_m_a\n",
                                       extra=["--log", log])
        self.assertEqual(rc, 0)
        sel2 = "RUN test_m_a\nSKIP test_m_c print:p.txt:1 tree:abc1234 plants:test_m_a\nSKIP test_m_e print:p.txt:2 tree:abc1234 plants:test_m_a\nRUN test_m_d\n"
        rc, out, err = self.rig.select(self.gate, sel2, extra=["--replay-of", log])
        self.assertEqual(rc, 4, out + err)
        self.assertEqual(re.findall(r"(?m)^MISS (\S+)$", out), ["test_m_c"])               # c passed with its class skipped; e is a plain PASS
        self.assertIn("REPLAY test_m_c full-run verdict: PASS (guest skipped)", out)
        self.assertIn("REPLAY test_m_e full-run verdict: PASS", out)

    def test_the_real_filed_gate_log_is_read_exactly(self):
        # the table block of a real full run, filed by the C9-MAINT-51 unit (18 modules, 134 lines); the rows of the first and the last, by hand
        logs = [os.path.join(EVIDENCE, d, "live-gate-2-final-tree-18-modules.txt") for d in sorted(os.listdir(EVIDENCE)) if d.startswith("C9-MAINT-51-")]
        log = next(p for p in logs if os.path.isfile(p))
        p3e = "test_c9_p3e_a_linux_kernel_runs_in_the_box"
        p3j0 = "test_c9_p3j0_the_8254_is_stamped_on_the_guests_clock"
        full = self.rig.put(os.path.join(self.rig.tmp, "full-real.txt"), "".join(m + "\n" for m in list(FIVE.values())[:3]) + p3e + "\n" + p3j0 + "\n")
        text = ("".join("RUN %s\n" % m for m in list(FIVE.values())[:3]) + "SKIP %s print:p.txt:1 tree:abc1234 plants:%s\n" % (p3e, FIVE["p3k"]) +
                "SKIP %s print:p.txt:2 tree:abc1234 plants:%s\n" % (p3j0, FIVE["p3k"]))
        p = subprocess.run([sys.executable, GATE, "--root", REPO, "--full-list", full, "--select", self.rig.sel(text), "--replay-of", log],
                           capture_output=True, text=True, timeout=60, env=self.rig.env, stdin=subprocess.DEVNULL)
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        self.assertIn("the full run's table has 18 rows", p.stdout)
        self.assertIn("REPLAY %s full-run verdict: PASS" % p3e, p.stdout)
        self.assertIn("REPLAY %s full-run verdict: PASS" % p3j0, p.stdout)
        self.assertNotIn("MISS", p.stdout)
        # a module the real full run did not contain is a miss
        p3n = "test_c9_p3n_the_stick_matrix"
        full2 = self.rig.put(os.path.join(self.rig.tmp, "full-real2.txt"), "".join(m + "\n" for m in list(FIVE.values())[:3]) + p3n + "\n")
        text2 = "".join("RUN %s\n" % m for m in list(FIVE.values())[:3]) + "SKIP %s print:p.txt:1 tree:abc1234 plants:%s\n" % (p3n, FIVE["p3k"])
        p = subprocess.run([sys.executable, GATE, "--root", REPO, "--full-list", full2, "--select", self.rig.sel(text2), "--replay-of", log],
                           capture_output=True, text=True, timeout=60, env=self.rig.env, stdin=subprocess.DEVNULL)
        self.assertEqual(p.returncode, 4, p.stdout + p.stderr)
        self.assertIn("MISS " + p3n, p.stdout)


# ------------------------------------------------------------------------------------------------------------------ T6
class TestT6Founding(Base):
    def test_a_founding_selection_with_no_skip_runs(self):
        full = self.rig.put(os.path.join(self.rig.tmp, "full-nob.txt"), "test_m_a\ntest_m_c\ntest_m_d\ntest_m_e\n")       # test_m_b is the crafted red: not in this list
        rc, out, err = self.rig.select(self.gate, "RUN test_m_a\nRUN test_m_c\nRUN test_m_d\nRUN test_m_e\n", extra=["--founding"], full=full)
        self.assertEqual(rc, 0, out + err)
        self.assertIn("founding=yes", out)
        self.assertEqual(self.rig.ran(), ["test_m_a", "test_m_c", "test_m_d", "test_m_e"])

    def test_a_founding_selection_with_one_skip_is_refused_and_nothing_ran(self):
        self.assertEqual(check_founding_refuses_a_skip(self.rig, self.gate), [])
        self.assertEqual(self.rig.ran(), [])


# ------------------------------------------------------------------------------------------------------------------ T7
class TestT7ThePlants(Base):
    """Each control is run on the live tool (it holds) and on its plant (it reds). A plant that did not change the outcome would be a check that cannot fail."""

    def plant(self, n):
        return self.rig.tool(plant_source(n), "plant%d" % n)

    def test_plant_1_the_always_run_check_removed_lets_a_skip_of_an_always_run_module_through(self):
        self.assertEqual(check_always_run_skip_refused(self.rig, self.gate), [])
        bad = check_always_run_skip_refused(self.rig, self.plant(1))
        self.assertTrue(any("was not refused" in b for b in bad), bad)

    def test_plant_2_the_plants_held_by_check_removed_lets_a_skip_whose_plants_module_is_skipped_through(self):
        self.assertEqual(check_plants_module_must_run(self.rig, self.gate), [])
        bad = check_plants_module_must_run(self.rig, self.plant(2))
        self.assertTrue(any("was not refused" in b for b in bad), bad)

    def test_plant_3_the_absent_module_rule_changed_to_skip_skips_a_module_with_no_line(self):
        self.assertEqual(check_absent_module_runs(self.rig, self.gate), [])
        bad = check_absent_module_runs(self.rig, self.plant(3))
        self.assertTrue(any("was not run" in b for b in bad), bad)

    def test_plant_4_the_replay_reading_the_wrong_modules_verdict_misses_nothing(self):
        self.assertEqual(check_replay_reads_the_skipped_modules_verdict(self.rig, self.gate), [])
        bad = check_replay_reads_the_skipped_modules_verdict(self.rig, self.plant(4))
        self.assertTrue(any("did not print MISS" in b for b in bad), bad)

    def test_plant_5_founding_ignored_lets_the_skips_through(self):
        self.assertEqual(check_founding_refuses_a_skip(self.rig, self.gate), [])
        bad = check_founding_refuses_a_skip(self.rig, self.plant(5))
        self.assertTrue(any("did not refuse both SKIP lines" in b for b in bad), bad)


if __name__ == "__main__":
    unittest.main()
