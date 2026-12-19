# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: engine-tests · OS-architecture
# vocabulary (two existing test modules each hold a pure function that reads one boot's serial text for five pass conditions; the held
# serial files carry, between the boot's own lines, the harness's progress lines, each beginning with a hash and a space; this module
# holds the two functions to the boot's lines and not the harness's). NON-GOAL: no offensive capability. Full declaration: SCOPE-STATEMENT.md.
"""C9-MAINT-19 — THE TWO RATED MODULES' REFEREE VERDICTS READ THE BOOT'S LINES AND NOT THE HARNESS'S
(planning/exec/C9-MAINT-19-THE-TWO-RATED-MODULES-REFEREE-VERDICTS-READ-THE-BOOTS-LINES-AND-NOT-THE-HARNESSS.md, plan sha256
b839eca23dcc7e849da7f06000b0a7fcee2e465e35fc65947473b51185c03194; the C9-MAINT-16 class in two more readers).

HOST ONLY. No boot, no src, no tool, no qemu, no ssh. Every expected value below is written BY HAND from the held serials and from the
before-and-after verdict table of the unit's evidence folder (rule 16: a check that reads its own answer cannot fail), and every plant was
run once on the real functions before it was written down. The OLD functions are not kept as a second copy of their text: each is the
LIVE function re-cut with its one filter line swapped back to the pre-edit line (the anchor is asserted to occur once, so a plant cannot
silently be a no-op), which is the pre-edit function exactly.

  T1  the filter is the join's own: both modules hold `is_harness_line` as the same object as tools/contract/join.py's, and neither
      carries a definition of its own.
  T2  the IP6b control: its two attach lines are the first BOOT lines of the held A5 serial that hold the strings (lines 515 and 545);
      the rule it replaced took the harness's line 53 for the second.
  T3  IP6b, a harness line cannot satisfy a condition: the attach lines (a) on harness lines (both, the second alone, and the harness's
      own quotation of line 53 of the held A5 serial) read FALSE on the new function and TRUE on the old; the stop line (c, d), the
      reboot line (d) and the init line (d) likewise; each beside its green control; a boot line that begins `#` without the space is read.
  T4  IP6a, the same: the init line (a), the reboot and stop lines (b) and the two usable e820 ranges (c).
  T5  the verdicts over every held serial the two modules read are the same letters before and after the edit (the unit's table).
  T6  the check can fail: each plant is red on a function with the filter removed, and the `#`-without-space cases are red on a filter
      that is too wide (any line that begins `#`).
"""
import inspect
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(REPO, "tools"))
sys.path.insert(0, HERE)
from contract import join as J  # noqa: E402
import test_c9_ip6a_the_layout_module as A  # noqa: E402
import test_c9_ip6b_the_interrupt_module as B  # noqa: E402

EV = "planning/evidence/"
Q6 = os.path.join(REPO, EV, "C9-P3j-THE-BOX-SERVES-AN-IDLE-WAIT-AS-GUEST-TIME", "raw-c-a5-q6-serial.txt")

NEW_LINE = '    text = "\\n".join(ln for ln in serial.replace("\\r", "").split("\\n") if not is_harness_line(ln))'
OLD_LINE = '    text = serial.replace("\\r", "")'                       # the line before this unit, in both functions
WIDE_LINE = NEW_LINE.replace("is_harness_line(ln)", 'ln[:1] == "#"')    # a filter too wide: any line that begins `#`

_CLONES = {}


def _clone(mod, line):
    """The live referee_verdict of `mod` with its one filter line swapped for `line`, run in the module's own namespace."""
    key = (mod.__name__, line)
    if key not in _CLONES:
        src = inspect.getsource(mod.referee_verdict)
        assert src.count(NEW_LINE) == 1, "the filter line must occur exactly once in %s.referee_verdict" % mod.__name__
        ns = dict(mod.__dict__)
        exec(compile(src.replace(NEW_LINE, line), "<maint19 %s>" % mod.__name__, "exec"), ns)
        _CLONES[key] = ns["referee_verdict"]
    return _CLONES[key]


def old(mod):
    return _clone(mod, OLD_LINE)


def wide(mod):
    return _clone(mod, WIDE_LINE)


def reads(fn, text, letter, elapsed):
    """The letter's verdict (True/False) of one referee_verdict over one text."""
    return {l: ok for l, ok, _t in fn(text, elapsed)}[letter]


def letters(fn, text, elapsed):
    return "".join(("%s%s" % (l, "P" if ok else "F")) for l, ok, _t in fn(text, elapsed))


def _q6_lines():
    """The held A5 serial's lines, numbered as grep -n numbers them (index 0 is line 1)."""
    t = B._read(Q6).replace("\r", "").split("\n")
    if t and t[-1] == "":
        t.pop()
    return t


def _ip6b_control():
    t = B.TestTheRefereesFiveConditions("test_control_the_held_serial_with_the_attach_lines_and_a_report_meets_all_five")
    t.setUp()
    return t


def _only_line(text, key):
    ls = [ln for ln in text.split("\n") if key in ln]
    assert len(ls) == 1, "%r must be on exactly one line, found %d" % (key, len(ls))
    return ls[0]


REPORT = "BOX-IRQ-DEV: line=11 host-received=57 injected=57 handled=57"


# ═══════════════════════════════════════════════════════ T1: the filter is the join's own ═══════════════════════════════════════════════════════
class TestTheFilterIsTheJoins(unittest.TestCase):
    def test_both_modules_hold_the_joins_function_itself(self):
        self.assertIs(B.is_harness_line, J.is_harness_line)
        self.assertIs(A.is_harness_line, J.is_harness_line)

    def test_neither_module_defines_a_filter_of_its_own(self):
        for mod in (A, B):
            src = inspect.getsource(mod)
            self.assertEqual(src.count("from contract.join import is_harness_line"), 1, mod.__name__)
            self.assertNotIn("def is_harness_line", src, mod.__name__)

    def test_the_predicate_the_modules_inherit(self):
        self.assertTrue(J.is_harness_line("# T+242 lines=484"))
        self.assertTrue(J.is_harness_line("# "))
        self.assertFalse(J.is_harness_line("#tag a boot line"))
        self.assertFalse(J.is_harness_line("GCON: [    0.1] boot"))
        self.assertFalse(J.is_harness_line(""))


# ═══════════════════════════════════════════════════════ T2: the IP6b control ═══════════════════════════════════════════════════════
class TestTheIP6bControlTakesTheBootsAttachLines(unittest.TestCase):
    def test_the_two_attach_lines_are_the_boots_lines_515_and_545_of_the_held_a5_serial(self):
        q = _q6_lines()
        t = _ip6b_control()
        self.assertEqual(q[514], "GCON: H3-MARK 3 guest-clock-m[   13.862376] usb 2-1: new SuperSpeed USB device number 2 using xhci_hcd")
        self.assertEqual(q[544], "GCON: H[   35.921023] sd 0:0:0:0: [sda] Attached SCSI disk")
        self.assertIn(q[514] + "\n" + q[544] + "\n" + REPORT + "\nBOX-VT:", t.good)
        self.assertEqual(sum(1 for ln in t.good.split("\n") if ln.startswith("# ")), 1, "only the held A1 serial's own first (harness) line")
        self.assertFalse([ln for ln in t.good.split("\n") if ln.startswith("# ") and ("Attached SCSI disk" in ln or "usb 2-1" in ln)])

    def test_the_rule_it_replaced_took_the_harnesss_line_53_for_the_second_string(self):
        q = _q6_lines()
        first = [i + 1 for i, ln in enumerate(q) if "[sda] Attached SCSI disk" in ln]
        self.assertEqual(first, [53, 545])
        self.assertTrue(q[52].startswith("# T+242 "), q[52][:40])
        self.assertEqual([i + 1 for i, ln in enumerate(q) if "usb 2-1: new SuperSpeed" in ln], [515])
        self.assertEqual(sum(1 for ln in q if ln.startswith("# ")), 61)

    def test_the_control_meets_all_five_on_both_the_new_function_and_the_old_one(self):
        t = _ip6b_control()
        self.assertEqual(letters(B.referee_verdict, t.good, 120.3), "aPbPcPdPeP")
        self.assertEqual(letters(old(B), t.good, 120.3), "aPbPcPdPeP")


# ═══════════════════════════════════════════════════════ T3: IP6b, a harness line satisfies nothing ═══════════════════════════════════════════════════════
def ip6b_cases():
    """[(name, text, letters_that_read_false_on_the_new_function)] — each text is the control with ONE boot line moved onto a harness line."""
    t = _ip6b_control()
    g, q = t.good, _q6_lines()
    l515, l545, h53 = q[514], q[544], q[52]
    a1 = B._read(t.A1).replace("\r", "")
    stop, rb, init = _only_line(g, "BOX: guest stopped (HLT)"), _only_line(g, "reboot: System halted"), _only_line(g, "INIT-LINE")
    return [
        ("both attach lines on harness lines", g.replace(l515 + "\n" + l545, "# " + l515 + "\n# " + l545), "a"),
        ("the second attach line alone on a harness line", g.replace(l545, "# " + l545), "a"),
        ("the first attach line alone on a harness line", g.replace(l515, "# " + l515), "a"),
        ("the harness's own quotation (line 53 of the held A5 serial) in place of the second attach line",
         a1.replace("BOX-VT:", l515 + "\n" + h53 + "\n" + REPORT + "\nBOX-VT:", 1), "a"),
        ("the stop line only on a harness line", g.replace(stop, "# " + stop), "cd"),
        ("the reboot line only on a harness line", g.replace(rb, "# " + rb), "d"),
        ("the init line only on a harness line", g.replace(init, "# " + init), "d"),
    ]


def ip6b_hash_cases():
    """The same boot lines, each beginning `#` with NO space after it: the boot's own lines, read."""
    t = _ip6b_control()
    g, q = t.good, _q6_lines()
    l545 = q[544]
    stop, rb, init = _only_line(g, "BOX: guest stopped (HLT)"), _only_line(g, "reboot: System halted"), _only_line(g, "INIT-LINE")
    return [
        ("the second attach line begins `#`", g.replace(l545, "#" + l545), "a"),
        ("the stop line begins `#`", g.replace(stop, "#" + stop), "cd"),
        ("the reboot line begins `#`", g.replace(rb, "#" + rb), "d"),
        ("the init line begins `#`", g.replace(init, "#" + init), "d"),
    ]


class TestIP6bAHarnessLineSatisfiesNoCondition(unittest.TestCase):
    def test_control_the_boot_lines_read_true_on_the_new_function(self):
        self.assertEqual(letters(B.referee_verdict, _ip6b_control().good, 120.3), "aPbPcPdPeP")

    def test_plants_the_old_function_reads_the_harness_line_and_the_new_one_does_not(self):
        for name, text, must in ip6b_cases():
            for l in must:
                self.assertTrue(reads(old(B), text, l, 120.3), "OLD must read (%s) TRUE on: %s" % (l, name))
                self.assertFalse(reads(B.referee_verdict, text, l, 120.3), "NEW must read (%s) FALSE on: %s" % (l, name))
            for l in "abcde":
                if l not in must:
                    self.assertTrue(reads(B.referee_verdict, text, l, 120.3), "NEW must not move (%s) on: %s" % (l, name))

    def test_a_boot_line_that_begins_a_hash_without_the_space_is_still_read(self):
        for name, text, must in ip6b_hash_cases():
            self.assertEqual(letters(B.referee_verdict, text, 120.3), "aPbPcPdPeP", name)
            for l in must:
                self.assertFalse(reads(wide(B), text, l, 120.3), "a too-wide filter must lose (%s) on: %s" % (l, name))


# ═══════════════════════════════════════════════════════ T4: IP6a, a harness line satisfies nothing ═══════════════════════════════════════════════════════
def ip6a_text():
    return A._read(A.TestTheRefereesFiveConditions.V3).replace("\r", "")


def ip6a_cases():
    v3 = ip6a_text()
    init, rb, stop = _only_line(v3, "INIT-LINE"), _only_line(v3, "reboot: System halted"), _only_line(v3, "BOX: guest stopped (HLT)")
    usable = [ln for ln in v3.split("\n") if "BIOS-e820:" in ln and "usable" in ln]
    assert len(usable) == 2
    return [
        ("the init line only on a harness line", v3.replace(init, "# " + init), "a"),
        ("the reboot line only on a harness line", v3.replace(rb, "# " + rb), "b"),
        ("the stop line only on a harness line", v3.replace(stop, "# " + stop), "b"),
        ("both usable e820 ranges only on harness lines", "\n".join("# " + ln if ln in usable else ln for ln in v3.split("\n")), "c"),
    ]


def ip6a_hash_cases():
    v3 = ip6a_text()
    init, rb, stop = _only_line(v3, "INIT-LINE"), _only_line(v3, "reboot: System halted"), _only_line(v3, "BOX: guest stopped (HLT)")
    return [
        ("the init line begins `#`", v3.replace(init, "#" + init), "a"),
        ("the reboot line begins `#`", v3.replace(rb, "#" + rb), "b"),
        ("the stop line begins `#`", v3.replace(stop, "#" + stop), "b"),
    ]


class TestIP6aAHarnessLineSatisfiesNoCondition(unittest.TestCase):
    def test_control_the_held_v3_serial_reads_true_on_the_new_function_and_the_old_one(self):
        self.assertEqual(letters(A.referee_verdict, ip6a_text(), 96.0), "aPbPcPdPeP")
        self.assertEqual(letters(old(A), ip6a_text(), 96.0), "aPbPcPdPeP")

    def test_plants_the_old_function_reads_the_harness_line_and_the_new_one_does_not(self):
        for name, text, must in ip6a_cases():
            for l in must:
                self.assertTrue(reads(old(A), text, l, 96.0), "OLD must read (%s) TRUE on: %s" % (l, name))
                self.assertFalse(reads(A.referee_verdict, text, l, 96.0), "NEW must read (%s) FALSE on: %s" % (l, name))
            for l in "abcde":
                if l not in must:
                    self.assertTrue(reads(A.referee_verdict, text, l, 96.0), "NEW must not move (%s) on: %s" % (l, name))

    def test_a_boot_line_that_begins_a_hash_without_the_space_is_still_read(self):
        for name, text, must in ip6a_hash_cases():
            self.assertEqual(letters(A.referee_verdict, text, 96.0), "aPbPcPdPeP", name)
            for l in must:
                self.assertFalse(reads(wide(A), text, l, 96.0), "a too-wide filter must lose (%s) on: %s" % (l, name))


# ═══════════════════════════════════════════════════════ T5: the verdicts over the held serials, before and after ═══════════════════════════════════════════════════════
P3K = "C9-P3k-THE-BOX-PRESENTS-THE-ONE-CONTROLLER-ON-A-PC-SHAPED-BUS-AND-MAPS-ITS-WINDOW/S-a1-bus-and-window.txt"
P3J = "C9-P3j-THE-BOX-SERVES-AN-IDLE-WAIT-AS-GUEST-TIME/raw-c-a5-q6-serial.txt"
SPK = "C9-P3g0a-WHERE-A-DEVICES-DMA-LANDS-SPIKE/"
IP6B_REF = "C9-IP6b-THE-CONTROLLERS-INTERRUPT-LINE-REACHES-THE-GUEST-LEVEL-TRIGGERED-WITH-THE-CASCADE-WIRED/referee-serial.txt"
IP6A_REF = "C9-IP6a-THE-GUESTS-RAM-SITS-AT-ITS-OWN-HOST-ADDRESS-AND-THE-FIRST-MEBIBYTE-IS-ANSWERED/referee-serial.txt"
# BY HAND from the unit's A2 table (evidence folder, verdicts-before.txt = verdicts-after.txt on every row):
# (path, elapsed s, harness lines in the file, IP6b referee_verdict, IP6a referee_verdict)
TABLE = (
    (P3K,               120.3,  1, "aFbFcPdPeP", "aPbPcFdPeP"),
    (P3J,               276.7, 61, "aPbFcPdPeF", "aPbPcPdFeF"),
    (SPK + "raw-q1-v3-serial.txt", 96.0, 1, "aFbFcPdPeP", "aPbPcPdPeP"),
    (SPK + "raw-q1-v1-serial.txt",  5.0, 1, "aFbFcFdFeP", "aFbFcFdPeP"),
    (IP6B_REF,          89.86,  1, "aFbFcPdPeP", "aPbPcPdPeP"),
    (IP6A_REF,         164.73,  1, "aFbFcPdPeP", "aPbPcPdPeP"),
)


class TestTheVerdictsOverTheHeldSerialsDoNotMove(unittest.TestCase):
    def test_every_held_serial_reads_the_same_letters_on_the_new_functions_as_on_the_old_ones(self):
        for rel, el, nharness, want_b, want_a in TABLE:
            text = B._read(os.path.join(REPO, EV, rel)).replace("\r", "")
            self.assertEqual(sum(1 for ln in text.split("\n") if ln.startswith("# ")), nharness, rel)
            self.assertEqual(letters(B.referee_verdict, text, el), want_b, rel)
            self.assertEqual(letters(old(B), text, el), want_b, rel)
            self.assertEqual(letters(A.referee_verdict, text, el), want_a, rel)
            self.assertEqual(letters(old(A), text, el), want_a, rel)

    def test_the_held_a5_serials_harness_line_that_holds_the_second_attach_string_moved_no_letter(self):
        q = _q6_lines()
        self.assertEqual([i + 1 for i, ln in enumerate(q) if ln.startswith("# ") and "[sda] Attached SCSI disk" in ln], [53])
        text = "\n".join(q) + "\n"
        self.assertEqual(letters(B.referee_verdict, text, 276.7), letters(old(B), text, 276.7))
        self.assertTrue(reads(B.referee_verdict, text, "a", 276.7), "the boot's own line 545 meets (a)")

    def test_the_new_functions_are_pure_over_the_text_minus_its_harness_lines(self):
        for rel, el, _n, _b, _a in TABLE:
            text = B._read(os.path.join(REPO, EV, rel)).replace("\r", "")
            body = "\n".join(ln for ln in text.split("\n") if not J.is_harness_line(ln))
            self.assertEqual(letters(B.referee_verdict, text, el), letters(B.referee_verdict, body, el), rel)
            self.assertEqual(letters(A.referee_verdict, text, el), letters(A.referee_verdict, body, el), rel)


# ═══════════════════════════════════════════════════════ T6: the check can fail ═══════════════════════════════════════════════════════
class TestTheCheckCanFail(unittest.TestCase):
    """Each plant of T3 and T4 is a case that a function WITHOUT the filter reads wrong. The case functions below raise AssertionError on a function
    that reads a harness line; they are green on the live function and red on the clone with the filter removed."""

    @staticmethod
    def _case(mod, cases, elapsed, fn):
        for name, text, must in cases():
            for l in must:
                assert not reads(fn, text, l, elapsed), "reads (%s) TRUE on a harness line: %s" % (l, name)

    def test_the_filter_removed_from_ip6b_reds_every_ip6b_plant(self):
        self._case(B, ip6b_cases, 120.3, B.referee_verdict)
        for name, text, must in ip6b_cases():
            one = [(name, text, must)]
            self._case(B, lambda one=one: one, 120.3, B.referee_verdict)
            with self.assertRaises(AssertionError, msg=name):
                self._case(B, lambda one=one: one, 120.3, old(B))

    def test_the_filter_removed_from_ip6a_reds_every_ip6a_plant(self):
        self._case(A, ip6a_cases, 96.0, A.referee_verdict)
        for name, text, must in ip6a_cases():
            one = [(name, text, must)]
            self._case(A, lambda one=one: one, 96.0, A.referee_verdict)
            with self.assertRaises(AssertionError, msg=name):
                self._case(A, lambda one=one: one, 96.0, old(A))

    def test_a_filter_too_wide_reds_the_hash_without_space_cases_of_both(self):
        for mod, cases, el in ((B, ip6b_hash_cases, 120.3), (A, ip6a_hash_cases, 96.0)):
            for name, text, must in cases():
                for l in must:
                    self.assertTrue(reads(mod.referee_verdict, text, l, el), name)
                    self.assertFalse(reads(wide(mod), text, l, el), name)

    def test_the_clone_machinery_is_not_a_no_op(self):
        self.assertNotEqual(OLD_LINE, NEW_LINE)
        for mod, cases, el in ((B, ip6b_cases, 120.3), (A, ip6a_cases, 96.0)):
            self.assertIn("is_harness_line", inspect.getsource(mod.referee_verdict))
            self.assertEqual(inspect.getsource(mod.referee_verdict).count(NEW_LINE), 1)
            self.assertIsNot(old(mod), mod.referee_verdict)
            name, text, must = cases()[0]
            self.assertNotEqual(letters(old(mod), text, el), letters(mod.referee_verdict, text, el), name)


if __name__ == "__main__":
    unittest.main()
