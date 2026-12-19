# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: engine-tests · OS-architecture
# vocabulary (a read-only script that reads two small modules' close files, the order of their runs and the one stock-kernel serial each
# was refereed by, and prints a count with its scope). NON-GOAL: no offensive capability. The instrument reads and never gates.
# Full declaration: SCOPE-STATEMENT.md.
"""C9-IP6 — THE PROCESS IS RATED BY TWO SMALL MODULES BUILT AGAINST THE PLAYER, WITH THE REAL KERNEL AS REFEREE: the rating script's module.
(planning/exec/C9-IP6-THE-PROCESS-IS-RATED-BY-TWO-SMALL-MODULES-BUILT-AGAINST-THE-PLAYER-WITH-THE-REAL-KERNEL-AS-REFEREE.md, plan sha256
7e45f3c1a2f8fd1d0f8e7c8705af6dbdcbfb54d80106dec5c690748aee12d80d; archi :6796, mtr :6802; the ruling on the count at board :6986.)

Every expected value below is written BY HAND from the plan's section 3, the two modules' filed closes and the board (rule 16: a check that
reads its own answer cannot fail); each plant sits beside a green control and was run once on the real script, on a scratch copy, before it
was written down (planning/evidence/C9-IP6-.../A0-census.txt, the section appended after A1).

HOST ONLY (no boot, no guest, no ssh, no qemu; these run everywhere, including under the per-module sweep's `nossh` shim and
AWIGOS_GUEST_BLOCKED=1):
  CONTROL  the two filed closes rate as the board recorded them: module 2 (C9-IP6a) PASS UNCHANGED, module 1 (C9-IP6b) FAIL at (a) and (b).
  CONDITIONS  the plan's section 3 conditions (a) to (e) of each module, as a pure function of one serial: green on a control, each red on
           its plant. Module 1's control is the held C9-P3k A1 serial with the two REAL attach lines of the held A5 serial and a report line.
  PLANTS   the three of A1: a serial missing module 2's condition (c) prints FAIL naming (c); a MODULE event dated after the referee's
           boot (and one between the green run and the referee) prints PASS AFTER AN EDIT; a close that lists a stock-kernel boot BEFORE
           the referee prints a FINDING that the builder was not blind. Beside them: a negated mention is no boot, and stop (d) (the order
           cannot be told) refuses to rate.
  FILE     the script writes only the file it is told to, refuses a file it reads, and a read-only run leaves every close file byte-equal.
  VERDICT  the verdict line is F5's form: a count with its scope; the ruling is quoted verbatim from the board line or the run is refused.
  FILED    RATING.txt in the evidence folder is what the script prints today, byte for byte, from the filed closes.
"""
import hashlib
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(REPO, "tools"))
sys.path.insert(0, HERE)
from contract import rate as R  # noqa: E402

EV = os.path.join(REPO, "planning", "evidence")     # planning/evidence: the census literal (tests/suite_classes.py)
A = os.path.join(EV, "C9-IP6a-THE-GUESTS-RAM-SITS-AT-ITS-OWN-HOST-ADDRESS-AND-THE-FIRST-MEBIBYTE-IS-ANSWERED")
B = os.path.join(EV, "C9-IP6b-THE-CONTROLLERS-INTERRUPT-LINE-REACHES-THE-GUEST-LEVEL-TRIGGERED-WITH-THE-CASCADE-WIRED")
OUT = os.path.join(EV, "C9-IP6-THE-PROCESS-IS-RATED-BY-TWO-SMALL-MODULES-BUILT-AGAINST-THE-PLAYER-WITH-THE-REAL-KERNEL-AS-REFEREE")
P3J = os.path.join(EV, "C9-P3j-THE-BOX-SERVES-AN-IDLE-WAIT-AS-GUEST-TIME")
P3K = os.path.join(EV, "C9-P3k-THE-BOX-PRESENTS-THE-ONE-CONTROLLER-ON-A-PC-SHAPED-BUS-AND-MAPS-ITS-WINDOW")
PLAN = os.path.join(REPO, "planning", "exec",
                    "C9-IP6-THE-PROCESS-IS-RATED-BY-TWO-SMALL-MODULES-BUILT-AGAINST-THE-PLAYER-WITH-THE-REAL-KERNEL-AS-REFEREE.md")
FAM2 = os.path.join(REPO, "planning", "contracts", "linux-6.8-mem.jsonl")
FAM1 = os.path.join(REPO, "planning", "contracts", "linux-6.8-devirq.jsonl")
BOARD = os.path.join(REPO, "planning", "build", "BOARD-EVENTS.log")
VMX_C = os.path.join(REPO, "src", "awigos", "body", "vmx.c")
RATE_PY = os.path.join(REPO, "tools", "contract", "rate.py")
CLOSE_FILES = ("ORDER.txt", "referee-serial.txt", "module-diff.txt", "hours.txt")

# the two spans of archi's ruling at board :6986 that the verdict line carries (archi, RULED): the conclusion and the line's own spec
Q1 = ("THE RATING RECORDS ONE PASS OF TWO", "the referee caught it once, as designed.")
Q2 = ("The rate.py verdict line at the pair's end carries exactly this:", "before signing).")


def _read(path):
    with open(path, encoding="utf-8", errors="replace") as f:
        return f.read()


def _sha(path):
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def _copy_close(src, dst, gap=False):
    os.makedirs(dst)
    for f in CLOSE_FILES + (("GAP.txt",) if gap else ()):
        if os.path.isfile(os.path.join(src, f)):
            shutil.copy(os.path.join(src, f), os.path.join(dst, f))


def _args(m2, m1, out=None, quotes=True):
    a = [sys.executable, RATE_PY, "--module2", m2, "--module1", m1, "--family2", FAM2, "--family1", FAM1]
    if quotes:
        a += ["--quote", "6986", Q1[0], Q1[1], "--quote", "6986", Q2[0], Q2[1]]
    if out:
        a += ["--out", out]
    return a


def _run(args):
    return subprocess.run(args, cwd=REPO, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, timeout=120)


class Scratch(unittest.TestCase):
    """A scratch directory with copies of both closes (module 2 at a/, module 1 at b/); the real closes are never written."""

    def setUp(self):
        self.d = tempfile.mkdtemp(prefix="c9ip6-")
        self.a, self.b = os.path.join(self.d, "a"), os.path.join(self.d, "b")
        _copy_close(A, self.a)
        _copy_close(B, self.b, gap=True)
        self.addCleanup(shutil.rmtree, self.d, True)

    def edit(self, path, fn):
        with open(path, encoding="utf-8") as f:
            t = f.read()
        new = fn(t)
        self.assertNotEqual(t, new, "the plant changed nothing")
        with open(path, "w", encoding="utf-8") as f:
            f.write(new)

    @staticmethod
    def insert_before_referee(t, line):
        ls = t.split("\n")
        i = [n for n, l in enumerate(ls) if "| REFEREE" in l][0]
        ls.insert(i, line)
        return "\n".join(ls)

    def rate2(self):
        return R.rate_module(2, self.a, _CLASSES)

    def rate1(self):
        return R.rate_module(1, self.b, _CLASSES)


def _classes():
    return sorted(R._p3e().table_from_source(_read(VMX_C)))


_CLASSES = _classes()


# ═══════════════════════════════════════════════════════ THE CONTROL: the filed closes, rated as the board recorded them ═══════════════════════════════════════════════════════
class TestTheControl(unittest.TestCase):
    def test_module_2_passes_unchanged_and_module_1_fails_at_a_and_b(self):
        m2, m1 = R.rate_module(2, A, _CLASSES), R.rate_module(1, B, _CLASSES)
        self.assertEqual(m2["verdict"], "PASS UNCHANGED", m2["conds"])
        self.assertEqual([(l, ok) for l, ok, _t in m2["conds"]], [(l, True) for l in "abcde"])
        self.assertEqual(m1["verdict"], "FAIL (a, b)", m1["conds"])
        self.assertEqual([(l, ok) for l, ok, _t in m1["conds"]], [("a", False), ("b", False), ("c", True), ("d", True), ("e", True)])
        self.assertEqual(m2["findings"], [])
        self.assertEqual(m1["findings"], [])

    def test_the_order_facts_are_what_the_closes_say(self):
        m2, m1 = R.rate_module(2, A, _CLASSES), R.rate_module(1, B, _CLASSES)
        self.assertFalse(m2["facts"]["edited"])
        self.assertEqual((m2["facts"]["module_time"], m2["facts"]["green_time"], m2["facts"]["referee_time"]),
                         ("2026-10-10 16:01:02", "2026-10-10 16:01:41", "2026-10-10 16:02:19"))
        self.assertEqual((m1["facts"]["module_time"], m1["facts"]["green_time"], m1["facts"]["referee_time"]),
                         ("2026-10-10 23:00:07", "2026-10-10 23:01:05", "2026-10-10 23:02:00"))
        self.assertEqual((m2["facts"]["referee_boots"], m1["facts"]["referee_boots"]), (1, 1))
        self.assertEqual((m2["elapsed"], m1["elapsed"]), (164.73, 89.86))
        self.assertEqual((m2["kernel"], m1["kernel"]), ("6.8.0-134-generic", "6.8.0-134-generic"))
        self.assertEqual((m2["diff"][0], m2["diff"][1], m2["diff"][2]), (["src/body/vmx.c"], 43, 12))
        self.assertEqual((m1["diff"][0], m1["diff"][1], m1["diff"][2]), (["src/body/idt.c", "src/body/vmx.c"], 217, 12))

    def test_the_cli_prints_the_count_and_exits_zero(self):
        r = _run(_args(A, B))
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("VERDICT MODULE 2: PASS UNCHANGED", r.stdout)
        self.assertIn("VERDICT MODULE 1: FAIL (a, b)", r.stdout)
        self.assertTrue(r.stdout.rstrip("\n").split("\n")[-1].startswith("RATING: 1 of 2 passed unchanged"), r.stdout[-400:])


# ═══════════════════════════════════════════════════════ MODULE 2's FIVE CONDITIONS ═══════════════════════════════════════════════════════
class TestModuleTwosConditions(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.good = _read(os.path.join(A, "referee-serial.txt")).replace("\r", "")

    def verdict(self, text, elapsed=164.73):
        return {l: ok for l, ok, _t in R.layout_conditions(text, elapsed, _CLASSES)}

    def test_control_all_five_hold_on_the_filed_serial(self):
        self.assertEqual(self.verdict(self.good), {l: True for l in "abcde"})

    def test_plant_a_the_init_line(self):
        self.assertFalse(self.verdict(self.good.replace("INIT-LINE: hello from /init (pid 1) in the box", "INIT-LINE: hello"))["a"])
        # a harness line that merely quotes the init's line is no boot line (the line must be the boot's own GCON line)
        self.assertFalse(self.verdict(self.good.replace("GCON: INIT-LINE: hello from", "# INIT-LINE: hello from"))["a"])

    def test_plant_b_the_halt(self):
        self.assertFalse(self.verdict(self.good.replace("reboot: System halted", "reboot: Power down"))["b"])
        self.assertFalse(self.verdict(self.good.replace("BOX: guest stopped (HLT)", "BOX: guest stopped (exit cap)"))["b"])
        self.assertFalse(self.verdict(self.good + "BOX: guest stopped (HLT)\n")["b"])

    def test_plant_c_the_map(self):
        low = "BIOS-e820: [mem 0x0000000000000000-0x000000000001ffff] usable"
        main = "BIOS-e820: [mem 0x0000000001200000-0x00000000091fffff] usable"
        self.assertIn(low, self.good)
        self.assertIn(main, self.good)
        self.assertFalse(self.verdict(self.good.replace(low, low.replace("usable", "reserved")))["c"])
        self.assertFalse(self.verdict(self.good.replace(main, "BIOS-e820: [mem 0x0000000001400000-0x00000000093fffff] usable"))["c"])
        self.assertFalse(self.verdict(self.good.replace("BOX-LOAD: ram=128MiB base=0x0000000001200000", "BOX-LOAD: ram=128MiB base=0x0000000001400000"))["c"])
        self.assertFalse(self.verdict(self.good.replace("BOX-LOAD:", "BOX-LOAD-X:"))["c"])

    def test_plant_d_refused_undeclared_class_and_a_missing_end(self):
        self.assertIn("refused=241", self.good)
        self.assertTrue(self.verdict(self.good.replace("refused=241", "refused=240"))["d"])
        self.assertFalse(self.verdict(self.good.replace("refused=241", "refused=242"))["d"])
        cls = re.search(r"^BOX-CLASS: (\S+) kind=", self.good, re.M)
        self.assertIsNotNone(cls)
        self.assertFalse(self.verdict(self.good.replace("BOX-CLASS: %s kind=" % cls.group(1), "BOX-CLASS: ZZNEW kind=", 1))["d"])
        self.assertFalse(self.verdict(self.good.replace("BOX-END:", "BOX-END-X:"))["d"])

    def test_plant_e_the_ceiling(self):
        self.assertTrue(self.verdict(self.good, 179.9)["e"])
        self.assertFalse(self.verdict(self.good, 180.0)["e"])

    def test_the_first_unmet_letter_is_named_when_two_fail(self):
        bad = self.good.replace("refused=241", "refused=242").replace("reboot: System halted", "reboot: Power down")
        v = [l for l, ok, _t in R.layout_conditions(bad, 164.7, _CLASSES) if not ok]
        self.assertEqual(v, ["b", "d"])


# ═══════════════════════════════════════════════════════ MODULE 1's FIVE CONDITIONS ═══════════════════════════════════════════════════════
class TestModuleOnesConditions(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        a1 = _read(os.path.join(P3K, "S-a1-bus-and-window.txt")).replace("\r", "")
        att = _read(os.path.join(P3J, "raw-c-a5-q6-serial.txt")).replace("\r", "").split("\n")
        l515 = [ln for ln in att if ln.startswith("GCON:") and "usb 2-1: new SuperSpeed" in ln][0]       # the boot's own lines, not the harness's progress lines
        l545 = [ln for ln in att if ln.startswith("GCON:") and "[sda] Attached SCSI disk" in ln][0]
        cls.a1 = a1
        # the control: the held P3k A1 serial (the shape), with the two REAL attach lines of the held A5 serial and a report line
        cls.good = a1.replace("BOX-VT:", l515 + "\n" + l545 + "\nBOX-IRQ-DEV: line=11 host-received=57 injected=57 handled=57\nBOX-VT:", 1)

    def verdict(self, text, elapsed=120.3):
        return {l: ok for l, ok, _t in R.interrupt_conditions(text, elapsed)}

    def test_control_the_held_serial_with_the_attach_lines_and_a_report_meets_all_five(self):
        self.assertEqual(self.verdict(self.good), {l: True for l in "abcde"})

    def test_the_held_p3k_a1_serial_alone_fails_a_and_b_which_is_the_gap_the_rating_recorded(self):
        v = self.verdict(self.a1)
        self.assertFalse(v["a"])
        self.assertFalse(v["b"])
        self.assertTrue(v["c"] and v["d"] and v["e"])

    def test_plant_a_one_attach_line_missing_or_not_the_boots_own(self):
        self.assertFalse(self.verdict(self.good.replace("usb 2-1: new SuperSpeed", "usb 2-1: new Speed"))["a"])
        self.assertFalse(self.verdict(self.good.replace("[sda] Attached SCSI disk", "[sda] Attached SCSI"))["a"])
        # the two lines quoted by a harness line are no attach
        harness = self.a1.replace("BOX-VT:", "# usb 2-1: new SuperSpeed [sda] Attached SCSI disk\nBOX-VT:", 1)
        self.assertFalse(self.verdict(harness)["a"])

    def test_plant_b_the_three_counts(self):
        self.assertFalse(self.verdict(self.good.replace("injected=57", "injected=56"))["b"])
        self.assertFalse(self.verdict(self.good.replace("handled=57", "handled=56"))["b"])
        self.assertFalse(self.verdict(self.good.replace("host-received=57", "host-received=58"))["b"])
        self.assertFalse(self.verdict(self.good.replace("line=11 host-received=57 injected=57 handled=57", "line=11 host-received=0 injected=0 handled=0"))["b"])
        self.assertFalse(self.verdict(self.good.replace("BOX-IRQ-DEV:", "BOX-IRQ-DEX:"))["b"])
        self.assertFalse(self.verdict(self.good + "BOX-IRQ-DEV: line=11 host-received=1 injected=1 handled=1\n")["b"])

    def test_plant_c_the_stop_window_an_undeclared_access_and_another_stop(self):
        self.assertIn("BOX: guest stopped (HLT)", self.good)
        self.assertFalse(self.verdict(self.good.replace("BOX: guest stopped (HLT)", "BOX: guest stopped (no guest exit for 20 s)"))["c"])
        self.assertFalse(self.verdict(self.good.replace("BOX: guest stopped (HLT)", "BOX: guest stopped (EPT violation)"))["c"])
        row = ("BOX-ROW: seq=0x00000900 reason=0x0000001e addr=0x000000000000c150 dir=OUT size=1 value=0x0000000000000000 "
               "verdict=REFUSED sig=0 chain=0\n")
        self.assertFalse(self.verdict(self.good.replace("BOX-CLASS:", row + "BOX-CLASS:", 1))["c"])
        self.assertFalse(self.verdict(self.good + "BOX: FAIL (a plant)\n")["c"])

    def test_plant_d_module_twos_a_and_b(self):
        self.assertFalse(self.verdict(self.good.replace("INIT-LINE: hello from /init (pid 1) in the box", "INIT-LINE: hello"))["d"])
        self.assertFalse(self.verdict(self.good.replace("reboot: System halted", "reboot: Power down"))["d"])
        self.assertFalse(self.verdict(self.good + "BOX: guest stopped (HLT)\n")["d"])

    def test_plant_e_the_ceiling(self):
        self.assertTrue(self.verdict(self.good, 199.9)["e"])
        self.assertFalse(self.verdict(self.good, 200.0)["e"])


# ═══════════════════════════════════════════════════════ A1's THREE PLANTS, AND THE ORDER'S OTHER BREACHES ═══════════════════════════════════════════════════════
class TestThePlants(Scratch):
    def test_control_the_scratch_copies_rate_like_the_closes(self):
        self.assertEqual(self.rate2()["verdict"], "PASS UNCHANGED")
        self.assertEqual(self.rate1()["verdict"], "FAIL (a, b)")

    def test_plant_1_a_referee_serial_missing_condition_c_prints_fail_naming_c(self):
        self.edit(os.path.join(self.a, "referee-serial.txt"),
                  lambda t: t.replace("BIOS-e820: [mem 0x0000000000000000-0x000000000001ffff] usable",
                                      "BIOS-e820: [mem 0x0000000000000000-0x000000000001ffff] reserved"))
        m = self.rate2()
        self.assertEqual(m["verdict"], "FAIL (c)")
        self.assertEqual(m["unmet"], ["c"])
        r = _run(_args(self.a, self.b, quotes=False))
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("VERDICT MODULE 2: FAIL (c)", r.stdout)
        self.assertIn("(c) FAIL: no BIOS-e820 usable range below 1 MiB", r.stdout)
        self.assertTrue(r.stdout.rstrip("\n").split("\n")[-1].startswith("RATING: 0 of 2 passed unchanged"))

    def test_plant_2_a_module_event_dated_after_the_referee_prints_pass_after_an_edit(self):
        self.edit(os.path.join(self.a, "ORDER.txt"), lambda t: t.replace(
            "2026-10-10 16:12:44 | PROBE",
            "2026-10-10 16:08:30 | MODULE   | the module edited again after the referee (planted)\n2026-10-10 16:12:44 | PROBE"))
        m = self.rate2()
        self.assertEqual(m["verdict"], "PASS AFTER AN EDIT")
        self.assertTrue(m["facts"]["edited"])
        r = _run(_args(self.a, self.b, quotes=False))
        self.assertIn("VERDICT MODULE 2: PASS AFTER AN EDIT", r.stdout)
        self.assertTrue(r.stdout.rstrip("\n").split("\n")[-1].startswith("RATING: 0 of 2 passed unchanged"), "an edited pass does not count")

    def test_plant_2b_a_module_event_between_the_green_run_and_the_referee(self):
        self.edit(os.path.join(self.a, "ORDER.txt"),
                  lambda t: self.insert_before_referee(t, "2026-10-10 16:02:10 | MODULE   | one more hunk between the green run and the referee (planted)"))
        self.assertEqual(self.rate2()["verdict"], "PASS AFTER AN EDIT")

    def test_plant_2c_no_green_player_run_follows_the_module(self):
        self.edit(os.path.join(self.a, "ORDER.txt"), lambda t: t.replace("P-a, P-b, P-c all GREEN", "P-a, P-b, P-c all RED"))
        m = self.rate2()
        self.assertEqual(m["verdict"], "PASS AFTER AN EDIT")
        self.assertIn("no green player run", m["facts"]["why"])

    def test_plant_2c2_a_player_run_with_a_red_in_it_is_not_a_green_run(self):
        self.edit(os.path.join(self.a, "ORDER.txt"), lambda t: t.replace("P-a, P-b, P-c all GREEN", "P-a GREEN, P-b RED, P-c GREEN"))
        m = self.rate2()
        self.assertEqual(m["verdict"], "PASS AFTER AN EDIT")
        self.assertIn("no green player run", m["facts"]["why"])

    def test_the_verdict_names_a_folder_the_same_from_any_cwd(self):
        # MAINT-21: the test tries the directories its name claims (a relative path resolves against the cwd, by definition)
        want = os.path.relpath(A, REPO)
        start = os.getcwd()
        try:
            for cwd in (REPO, HERE, tempfile.gettempdir()):
                os.chdir(cwd)
                self.assertEqual(R._shown(A), want, "cwd=%s: the absolute form" % cwd)
                self.assertEqual(R._shown(os.path.relpath(A, cwd)), want, "cwd=%s: the form relative to that cwd" % cwd)
        finally:
            os.chdir(start)
        self.assertEqual(R._shown("/tmp"), "/tmp")

    def test_plant_the_old_single_try_form_reds_from_the_tests_folder_and_from_tmp_and_holds_at_the_root(self):
        # MAINT-21 A3: the OLD assertion (a repo-relative STRING handed to _shown) run in the same three directories.
        want = os.path.relpath(A, REPO)
        start = os.getcwd()
        old_holds = {}
        new_holds = {}
        try:
            for cwd in (REPO, HERE, tempfile.gettempdir()):
                os.chdir(cwd)
                old_holds[cwd] = R._shown(os.path.relpath(A, REPO)) == want
                new_holds[cwd] = R._shown(os.path.relpath(A, cwd)) == want and R._shown(A) == want
        finally:
            os.chdir(start)
        self.assertEqual(old_holds, {REPO: True, HERE: False, tempfile.gettempdir(): False})
        self.assertEqual(new_holds, {REPO: True, HERE: True, tempfile.gettempdir(): True})

    def test_plant_2d_an_edit_before_the_last_green_run_is_covered_by_that_run(self):
        # module applied twice, the second before the final green run: the final green run saw the module the referee ran
        self.edit(os.path.join(self.a, "ORDER.txt"),
                  lambda t: t.replace("2026-10-10 16:01:41 | PLAYER",
                                      "2026-10-10 16:01:30 | MODULE   | a second hunk, then the green run below (planted)\n2026-10-10 16:01:41 | PLAYER"))
        self.assertEqual(self.rate2()["verdict"], "PASS UNCHANGED")

    def test_plant_3_a_stock_kernel_boot_listed_before_the_referee_prints_a_finding_that_the_builder_was_not_blind(self):
        self.edit(os.path.join(self.a, "ORDER.txt"),
                  lambda t: self.insert_before_referee(t, "2026-10-10 16:02:15 | BOOT     | a stock kernel boot of the memory family (planted)"))
        m = self.rate2()
        self.assertEqual(m["verdict"], "NOT RATED (not blind)")
        self.assertTrue(any("not blind" in f for f in m["findings"]), m["findings"])
        r = _run(_args(self.a, self.b, quotes=False))
        self.assertRegex(r.stdout, r"FINDING: the builder was not blind: 2026-10-10 16:02:15 BOOT lists a stock-kernel boot before the referee")
        self.assertTrue(r.stdout.rstrip("\n").split("\n")[-1].startswith("RATING: 0 of 2 passed unchanged"))

    def test_plant_3b_a_player_line_that_says_the_stock_kernel_was_booted(self):
        self.edit(os.path.join(self.a, "ORDER.txt"),
                  lambda t: self.insert_before_referee(t, "2026-10-10 16:02:15 | PLAYER   | a3-player-2: GREEN, and the stock kernel was booted on the memory family to look"))
        self.assertEqual(self.rate2()["verdict"], "NOT RATED (not blind)")

    def test_plant_3c_a_negated_mention_is_no_boot(self):
        self.edit(os.path.join(self.a, "ORDER.txt"),
                  lambda t: self.insert_before_referee(t, "2026-10-10 16:02:15 | PLAYER   | a3-player-2: GREEN; no stock-kernel boot of the family yet"))
        m = self.rate2()
        self.assertEqual(m["verdict"], "PASS UNCHANGED")
        self.assertEqual(m["findings"], [])

    def test_a_mention_after_the_referee_began_is_not_before_it(self):
        # the filed IP6a order already carries one: its REFEREE line says 'no stock-kernel boot of the family before this line' and its PROBE line 'NOT the stock kernel'
        txt = _read(os.path.join(A, "ORDER.txt"))
        self.assertIn("NOT the stock kernel", txt)
        self.assertEqual(self.rate2()["findings"], [])

    def test_a_fail_with_a_blind_breach_still_prints_fail_and_the_finding(self):
        self.edit(os.path.join(self.b, "ORDER.txt"),
                  lambda t: self.insert_before_referee(t, "2026-10-10 23:01:30 | BOOT     | a stock kernel boot of the interrupt family (planted)"))
        m = self.rate1()
        self.assertEqual(m["verdict"], "FAIL (a, b)")
        self.assertTrue(any("not blind" in f for f in m["findings"]))

    def test_a_second_referee_boot_is_a_finding_not_a_verdict(self):
        self.edit(os.path.join(self.a, "ORDER.txt"), lambda t: t.replace(
            "2026-10-10 16:07:13 | REFEREE",
            "2026-10-10 16:05:00 | REFEREE  | the stock kernel, a second boot (planted)\n2026-10-10 16:07:13 | REFEREE"))
        m = self.rate2()
        self.assertTrue(any("booted 2 times" in f for f in m["findings"]), m["findings"])

    def test_the_diff_that_is_not_the_one_the_order_names_is_a_finding(self):
        self.edit(os.path.join(self.b, "module-diff.txt"), lambda t: t + "+an added line that the order does not know\n")
        m = self.rate1()
        self.assertTrue(any("is not the one the order names" in f for f in m["findings"]), m["findings"])

    def test_a_referee_run_under_another_ceiling_or_shape_is_a_finding(self):
        self.edit(os.path.join(self.a, "referee-serial.txt"), lambda t: t.replace("ceiling=180.0 stock kernel shape plain", "ceiling=999.0 stock kernel shape controller", 1))
        m = self.rate2()
        self.assertTrue(any("ceiling of 999" in f for f in m["findings"]) and any("shape is `controller`" in f for f in m["findings"]), m["findings"])


class TestStopD(Scratch):
    """Stop (d): the script cannot tell a unit that changed after its green player run from one that did not -> it refuses to rate."""

    def test_no_order_file(self):
        os.remove(os.path.join(self.a, "ORDER.txt"))
        with self.assertRaises(R.CannotRate):
            self.rate2()
        r = _run(_args(self.a, self.b, quotes=False))
        self.assertEqual(r.returncode, 2)
        self.assertEqual(r.stdout, "")
        self.assertIn("CANNOT RATE", r.stderr)

    def test_times_running_backwards_when_the_five_hold(self):
        def swap(t):
            ls = t.split("\n")
            ls[3], ls[4] = ls[4], ls[3]
            return "\n".join(ls)
        self.edit(os.path.join(self.a, "ORDER.txt"), swap)
        with self.assertRaises(R.CannotRate) as c:
            self.rate2()
        self.assertIn("run backwards", str(c.exception))

    def test_no_module_event_when_the_five_hold(self):
        self.edit(os.path.join(self.a, "ORDER.txt"), lambda t: "\n".join(l for l in t.split("\n") if "| MODULE" not in l))
        with self.assertRaises(R.CannotRate) as c:
            self.rate2()
        self.assertIn("no MODULE event", str(c.exception))

    def test_no_referee_event_when_the_five_hold(self):
        self.edit(os.path.join(self.a, "ORDER.txt"), lambda t: "\n".join(l for l in t.split("\n") if "| REFEREE" not in l))
        with self.assertRaises(R.CannotRate) as c:
            self.rate2()
        self.assertIn("no REFEREE event", str(c.exception))

    def test_an_unreadable_order_does_not_hide_a_failed_condition(self):
        # the module's referee failed: the verdict FAIL stands and the unreadable order is a finding (the order does not change a FAIL)
        self.edit(os.path.join(self.b, "ORDER.txt"), lambda t: "\n".join(l for l in t.split("\n") if "| MODULE" not in l))
        m = self.rate1()
        self.assertEqual(m["verdict"], "FAIL (a, b)")
        self.assertTrue(any("the order cannot be read" in f for f in m["findings"]))

    def test_missing_serial_diff_or_an_empty_diff(self):
        os.remove(os.path.join(self.a, "referee-serial.txt"))
        with self.assertRaises(R.CannotRate):
            self.rate2()
        shutil.copy(os.path.join(A, "referee-serial.txt"), os.path.join(self.a, "referee-serial.txt"))
        open(os.path.join(self.a, "module-diff.txt"), "w").close()
        with self.assertRaises(R.CannotRate):
            self.rate2()
        os.remove(os.path.join(self.a, "module-diff.txt"))
        with self.assertRaises(R.CannotRate):
            self.rate2()

    def test_a_serial_with_no_harness_header_cannot_be_timed(self):
        self.edit(os.path.join(self.a, "referee-serial.txt"), lambda t: t.split("\n", 1)[1])
        with self.assertRaises(R.CannotRate) as c:
            self.rate2()
        self.assertIn("harness header", str(c.exception))


# ═══════════════════════════════════════════════════════ THE HOURS, THE FAMILY, THE VERDICT LINE ═══════════════════════════════════════════════════════
class TestTheHoursAndTheVerdictLine(Scratch):
    def test_the_hours_are_the_builders_block_quoted_whole(self):
        blk, none = R.hours_block(A)
        self.assertIsNone(none)
        self.assertTrue(blk.startswith("HOURS BY PIECE"))
        self.assertIn("the player's tooling cost", blk)
        self.assertIn("about 14 min", blk)
        blk1, _ = R.hours_block(B)
        self.assertIn("the PLAYER's tooling cost", blk1)
        self.assertIn("17 min", blk1)
        self.assertTrue(blk1.endswith(_read(os.path.join(B, "hours.txt")).rstrip("\n").split("\n")[-1]))

    def test_a_close_with_no_hours_says_so(self):
        os.remove(os.path.join(self.a, "hours.txt"))
        r = _run(_args(self.a, self.b, quotes=False))
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("HOURS: no hours.txt in the close", r.stdout)

    def test_a_close_whose_hours_have_no_block_says_so(self):
        self.edit(os.path.join(self.a, "hours.txt"), lambda t: t.replace("HOURS BY PIECE", "PIECES"))
        r = _run(_args(self.a, self.b, quotes=False))
        self.assertIn("HOURS: hours.txt carries no HOURS BY PIECE block", r.stdout)

    def test_the_family_facts_are_read_from_the_store_file(self):
        f2, f1 = R.family_facts(FAM2), R.family_facts(FAM1)
        self.assertEqual((f2["family"], f2["rows"], f2["with_check"], f2["plays"], f2["grades"]), ("LX68-MEM", 5, 0, 0, {"CONFIRMED": 5}))
        self.assertEqual((f1["family"], f1["rows"], f1["with_check"], f1["plays"], f1["grades"]), ("LX68-DEVIRQ", 5, 0, 0, {"CONFIRMED": 5}))
        self.assertEqual(f1["run_tree"], "ubuntu-6.8.0-134-lab")

    def test_the_verdict_line_is_the_f5_form_with_the_ruling_quoted(self):
        r = _run(_args(A, B))
        self.assertEqual(r.returncode, 0, r.stderr)
        last = r.stdout.rstrip("\n").split("\n")[-1]
        for want in ("RATING: 1 of 2 passed unchanged", "NOT PASSED: module 1 FAIL (a, b)", "FAMILIES: module 2 LX68-MEM; module 1 LX68-DEVIRQ",
                     "KERNEL AND LAB: Linux 6.8.0-134-generic in the lab (ubuntu-6.8.0-134-lab)",
                     "RULED (archi, board :6986, quoted verbatim): \"" + Q1[0], "RULED (archi, board :6986, quoted verbatim): \"" + Q2[0],
                     "SCOPE: two modules show what the process did on these two, not what it will do on the next"):
            self.assertIn(want, last)
        self.assertNotIn("\n", last)
        # a count, never a rate
        self.assertNotRegex(last, r"\d+(\.\d+)? ?%")

    def test_the_quoted_spans_are_verbatim_in_the_board_line(self):
        ln = _read(BOARD).split("\n")[6985]
        r = _run(_args(A, B))
        for frm, to in (Q1, Q2):
            a = ln.find(frm)
            b = ln.find(to, a)
            self.assertTrue(0 <= a < b)
            span = ln[a:b + len(to)]
            self.assertIn(span, r.stdout)

    def test_a_quote_whose_anchor_is_absent_is_refused(self):
        for q in (["6986", "THIS TEXT IS NOT IN THE LINE", Q1[1]], ["6986", Q1[0], "THIS END IS NOT IN THE LINE"], ["99999", Q1[0], Q1[1]]):
            r = _run([sys.executable, RATE_PY, "--module2", self.a, "--module1", self.b, "--quote"] + q)
            self.assertEqual(r.returncode, 2, q)
            self.assertEqual(r.stdout, "")

    def test_with_no_quote_the_line_says_so_and_does_not_word_a_ruling(self):
        r = _run(_args(A, B, quotes=False))
        last = r.stdout.rstrip("\n").split("\n")[-1]
        self.assertIn("NO RULING QUOTED (--quote not given)", last)

    def test_a_pair_that_both_passed_has_no_gap_to_rule(self):
        # module 1 given a close whose referee serial meets all five of module 1's conditions (the control of TestModuleOnesConditions)
        b2 = os.path.join(self.d, "b2")
        shutil.copytree(self.a, b2)
        TestModuleOnesConditions.setUpClass()
        with open(os.path.join(b2, "referee-serial.txt"), "w", encoding="utf-8") as f:
            f.write("# boot referee: ended=marker elapsed=120.30 s (guest clock: planted) ceiling=200.0 stock kernel shape controller recorder=x\n"
                    + TestModuleOnesConditions.good)
        m = R.rate_module(1, b2, _CLASSES)
        self.assertEqual(m["verdict"], "PASS UNCHANGED", m["conds"])
        r = _run(_args(self.a, b2, quotes=False))
        self.assertEqual(r.returncode, 0, r.stderr)
        last = r.stdout.rstrip("\n").split("\n")[-1]
        self.assertTrue(last.startswith("RATING: 2 of 2 passed unchanged | NOT PASSED: none"), last[:200])
        self.assertIn("no gap to rule", last)


# ═══════════════════════════════════════════════════════ THE FILE IT WRITES ═══════════════════════════════════════════════════════
class TestTheFileItWrites(Scratch):
    def _snapshot(self):
        snap = {}
        for root in (self.a, self.b, A, B, os.path.join(REPO, "tools", "contract"), os.path.join(REPO, "planning", "contracts")):
            for dp, _dn, fns in os.walk(root):
                if "__pycache__" in dp:
                    continue
                for fn in fns:
                    p = os.path.join(dp, fn)
                    snap[p] = _sha(p)
        for p in (FAM1, FAM2, BOARD, VMX_C):
            snap[p] = _sha(p)
        return snap

    def test_a_run_with_out_writes_that_file_and_nothing_else(self):
        out = os.path.join(self.d, "verdict.txt")
        before = self._snapshot()
        r = _run(_args(self.a, self.b, out=out))
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(r.stdout, "")
        self.assertEqual(self._snapshot(), before)
        self.assertTrue(os.path.isfile(out))
        self.assertEqual(sorted(os.listdir(self.d)), ["a", "b", "verdict.txt"])
        self.assertIn("RATING: 1 of 2 passed unchanged", _read(out))

    def test_a_run_without_out_writes_nothing(self):
        before = self._snapshot()
        listing = sorted(os.listdir(self.d))
        r = _run(_args(self.a, self.b))
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(self._snapshot(), before)
        self.assertEqual(sorted(os.listdir(self.d)), listing)

    def test_out_naming_a_file_it_reads_is_refused_and_the_file_is_untouched(self):
        for victim in (os.path.join(self.a, "ORDER.txt"), os.path.join(self.b, "referee-serial.txt")):
            h = _sha(victim)
            r = _run(_args(self.a, self.b, out=victim))
            self.assertEqual(r.returncode, 2, victim)
            self.assertIn("refused", r.stderr)
            self.assertEqual(_sha(victim), h)

    def test_the_verdict_is_deterministic(self):
        a, b = _run(_args(A, B)), _run(_args(A, B))
        self.assertEqual(a.stdout, b.stdout)

    def test_the_source_opens_one_file_for_writing_and_starts_nothing(self):
        src = _read(RATE_PY)
        self.assertEqual(len(re.findall(r"open\([^)]*['\"]w['\"]", src)), 1)
        for banned in ("subprocess", "socket", "os.system", "os.remove", "os.unlink", "shutil", "os.rename", "urllib", "requests"):
            self.assertNotIn(banned, src, banned)


# ═══════════════════════════════════════════════════════ THE PRE-REGISTERED CONSTANTS, AND THE FILED RATING ═══════════════════════════════════════════════════════
class TestTheConstantsAreThePlans(unittest.TestCase):
    def test_the_plans_section_3_numbers_are_the_scripts_constants(self):
        plan = _read(PLAN)
        mod2 = [l for l in plan.split("\n") if l.startswith("- **MODULE 2")][0]
        mod1 = [l for l in plan.split("\n") if l.startswith("- **MODULE 1")][0]
        self.assertIn("(241, the C9-P3j0 base serial)", mod2)
        self.assertIn("2 x 87.3 s, next 10 s = 180 s", mod2)
        self.assertIn("120.3 s of a derived 200 s", mod1)
        self.assertEqual((R.LAYOUT_REFUSED_MAX, R.LAYOUT_CEILING_S, R.INTERRUPT_CEILING_S), (241, 180, 200))
        self.assertEqual(R.LAYOUT_CEILING_S, int(-(-(2 * 87.3) // 10) * 10), "2 x 87.3 s, next 10 s")
        self.assertEqual(R.SHAPE, {2: "plain", 1: "controller"})

    def test_the_plans_five_letters_are_the_five_the_script_judges(self):
        plan = _read(PLAN)
        for line in ([l for l in plan.split("\n") if l.startswith("- **MODULE 2")][0], [l for l in plan.split("\n") if l.startswith("- **MODULE 1")][0]):
            first = []
            for letter in re.findall(r"\(([a-e])\) ", line):      # the first mention of each letter, in order (module 1's (d) cites module 2's (a) and (b))
                if letter not in first:
                    first.append(letter)
            self.assertEqual(first, list("abcde"))
        self.assertEqual([c[0] for c in R.layout_conditions("", 0.0, [])], list("abcde"))
        self.assertEqual([c[0] for c in R.interrupt_conditions("", 0.0)], list("abcde"))

    def test_the_scope_sentence_is_the_f5_sentence(self):
        plan = _read(PLAN)
        f5 = [l for l in plan.split("\n") if l.lstrip().startswith("- F5")][0]
        self.assertIn("`k of 2 passed unchanged`", f5)
        self.assertIn("two modules show what the process did on these two, not what it will do on the next", f5)
        self.assertIn("two modules show what the process did on these two, not what it will do on the next", R.SCOPE)
        self.assertIn("the real kernel is the second rung and the physical machine the last referee, always (P5 (5))", R.SCOPE)
        self.assertIn("(P5 (5))", f5)


class TestTheFiledRating(unittest.TestCase):
    def test_rating_txt_is_what_the_script_prints_today_from_the_filed_closes(self):
        f = os.path.join(OUT, "RATING.txt")
        if not os.path.isfile(f):
            self.skipTest("RATING.txt is filed at A2, after the script")
        r = _run(_args(A, B))
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(_read(f), r.stdout)

    def test_the_filed_verdict_says_one_of_two_with_the_ruling_and_the_hours(self):
        f = os.path.join(OUT, "RATING.txt")
        if not os.path.isfile(f):
            self.skipTest("RATING.txt is filed at A2, after the script")
        t = _read(f)
        last = t.rstrip("\n").split("\n")[-1]
        self.assertTrue(last.startswith("RATING: 1 of 2 passed unchanged"))
        self.assertIn("board :6986", last)
        self.assertIn("HOURS BY PIECE", t)
        self.assertIn("THE GAP IN ONE SENTENCE", t)
        self.assertIn("the referee's kernel never binds a driver to the controller", t)

    def test_a0_census_is_filed_and_names_no_stop(self):
        f = os.path.join(OUT, "A0-census.txt")
        t = _read(f)
        self.assertIn("7e45f3c1a2f8fd1d0f8e7c8705af6dbdcbfb54d80106dec5c690748aee12d80d", t)
        self.assertIn("STOP (a): NOT FIRED", t)
        self.assertIn("STOP (d): NOT FIRED", t)

    def test_the_suite_class_entry_has_no_calls_line_because_nothing_boots(self):
        import suite_classes as SC
        self.assertEqual(SC.SUITE_CLASSES["test_c9_ip6_the_rating"], (SC.TREE_BOUND, "planning/evidence"))
        self.assertIn("planning/evidence", _read(os.path.abspath(__file__)))
        guard = _read(os.path.join(HERE, "test_c7_maint_body_boot_guard.py"))
        self.assertNotIn("test_c9_ip6_the_rating", guard)               # no CALLS line: this module starts no nested boot
        self.assertNotIn("qemu-system-" + "x86_64", _read(os.path.abspath(__file__)))


if __name__ == "__main__":
    unittest.main()
