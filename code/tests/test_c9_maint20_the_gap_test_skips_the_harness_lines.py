# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: engine-tests · OS-architecture
# vocabulary (one test in an existing test module reads two filed boot serials as whole text to assert what the boot did and did not print;
# the held serial files carry, between the boot's own lines, the harness's progress lines, each beginning with a hash and a space; this
# module holds that test to the boot's lines and not the harness's). NON-GOAL: no offensive capability. Full declaration: SCOPE-STATEMENT.md.
"""C9-MAINT-20 — THE IP6b GAP TEST READS THE FILED SERIALS' BOOT LINES ONLY
(planning/exec/C9-MAINT-20-THE-IP6B-GAP-TEST-READS-THE-FILED-SERIALS-BOOT-LINES-ONLY.md, plan sha256
2550269172df5ce552dfd13a32b5dbfdf4221b82dcaec1673a7b3595865248ac; the C9-MAINT-19 class in the last whole-text reader it named and did not edit).

HOST ONLY. No boot, no src, no tool, no qemu, no ssh. Every expected value below is written BY HAND from the filed referee serial and the held A5 serial
(rule 16: a check that reads its own answer cannot fail), and every plant was run once on the real test before it was written down. The OLD test is not
kept as a second copy of its text: it is the LIVE test method re-cut with its two filter lines swapped back to the pre-edit lines (each anchor is asserted
to occur exactly once, so a plant cannot silently be a no-op), which is the pre-edit test exactly. The scratch copies of the serials live in a temporary
folder that the test removes; the real test is pointed at it through its own two path constants (EVID and P3J).

  T1  the filter is the join's own and the two filter lines are in the live test; the pre-edit lines are not.
  T2  control: the unmodified filed serials pass the live test and the old one alike.
  T3  a boot line present only on a harness line cannot satisfy a positive assertion: the wiring line (referee) and the driver-load line (held A5) on a
      harness line fail the live test at that assertion and pass the old one.
  T4  a string present only on a harness line cannot break a negative assertion: `xhci_hcd` and `usb 2-1` on a harness line pass the live test and fail
      the old one at that assertion.
  T5  a boot line that begins `#` without the space is still read: the wiring line so written passes the live test; an `xhci_hcd` boot line so written
      fails it at the negative assertion; a filter too wide (any line that begins `#`) loses both.
  T6  the check can fail: the old test reds every plant of T3 and T4 (the filter removed), and the clone machinery is not a no-op.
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
sys.path.insert(0, os.path.join(REPO, "tools"))
sys.path.insert(0, HERE)
from contract import join as J  # noqa: E402
import test_c9_ip6b_the_interrupt_module as B  # noqa: E402

CLS = B.TestTheRefereesFiveConditions
NAME = "test_the_filed_referee_serial_reads_as_the_rating_recorded_it_and_the_gap_is_in_the_serial"
REF_NAME, HELD_NAME = "referee-serial.txt", "raw-c-a5-q6-serial.txt"

# the two filter lines of the live test, and the lines they replaced
NEW_A = '        text = "\\n".join(ln for ln in text.split("\\n") if not is_harness_line(ln))     # the boot\'s lines only, from here on (C9-MAINT-20)\n'
NEW_B = '        held = "\\n".join(ln for ln in _read(os.path.join(P3J, "raw-c-a5-q6-serial.txt")).split("\\n") if not is_harness_line(ln))\n'
OLD_B = '        held = _read(os.path.join(P3J, "raw-c-a5-q6-serial.txt"))\n'
WIDE = ("is_harness_line(ln)", 'ln[:1] == "#"')                                                # a filter too wide: any line that begins `#`

WIRE = "BOX-IRQ-WIRE: line=11 "
LOAD = "H3-LOAD /m/xhci-pci-renesas.ko finit_module rc=0 OK"
# the harness's own progress lines: each quotes the boot's last console line, as the held serial's line 53 does
H_XHCI = "# T+60 lines=90 ... last=  GCON: [   12.103456] xhci_hcd 0000:00:04.0: xHCI Host Controller"
H_USB = "# T+61 lines=91 ... last=  GCON: [   13.862376] usb 2-1: new SuperSpeed USB device number 2 using xhci_hcd"

_CLONES = {}


def _method_source():
    return textwrap.dedent(inspect.getsource(CLS.__dict__[NAME]))


def _clone(kind):
    """The live test method re-cut as `kind` ('old': both filter lines swapped back; 'wide': both filters too wide), run in the module's own namespace."""
    if kind not in _CLONES:
        src = _method_source()
        a, b = NEW_A.strip(), NEW_B.strip()
        assert src.count(a) == 1 and src.count(b) == 1, "each filter line must occur exactly once in the live test"
        if kind == "old":
            src = src.replace(a, "pass").replace(b, OLD_B.strip())
        else:
            src = src.replace(a, a.replace(*WIDE)).replace(b, b.replace(*WIDE))
        ns = dict(B.__dict__)
        exec(compile(src, "<maint20 %s>" % kind, "exec"), ns)
        _CLONES[kind] = ns[NAME]
    return _CLONES[kind]


def _case(fn):
    """A TestCase whose one test is `fn` (the live method or a clone), carrying the class's own RECORDED table."""
    return type("Case", (unittest.TestCase,), {"RECORDED": CLS.RECORDED, "runTest": fn})()


def _run(kind, ref_lines, held_lines=None):
    """(passed, message) of one reading of the gap test over scratch copies of the two serials. kind: 'live' | 'old' | 'wide'."""
    held_real = B._read(os.path.join(B.P3J, HELD_NAME)).split("\n")
    tmp = tempfile.mkdtemp(prefix="maint20-")
    try:
        evid, p3j = os.path.join(tmp, "evid"), os.path.join(tmp, "p3j")
        os.makedirs(evid)
        os.makedirs(p3j)
        with open(os.path.join(evid, REF_NAME), "w", encoding="utf-8", newline="") as fh:
            fh.write("\n".join(ref_lines))
        with open(os.path.join(p3j, HELD_NAME), "w", encoding="utf-8", newline="") as fh:
            fh.write("\n".join(held_real if held_lines is None else held_lines))
        fn = CLS.__dict__[NAME] if kind == "live" else _clone(kind)
        res = unittest.TestResult()
        with mock.patch.object(B, "EVID", evid), mock.patch.object(B, "P3J", p3j):
            if kind == "live":
                unittest.TestSuite([CLS(NAME)]).run(res)
            else:
                with mock.patch.dict(fn.__globals__, {"EVID": evid, "P3J": p3j}):
                    unittest.TestSuite([_case(fn)]).run(res)
        assert not res.skipped, res.skipped
        assert not res.errors, res.errors
        if res.failures:
            return False, [ln for ln in res.failures[0][1].split("\n") if ln.startswith("AssertionError")][0]
        return True, "ok"
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def _ref():
    return B._read(os.path.join(B.EVID, REF_NAME)).split("\n")


def _held():
    return B._read(os.path.join(B.P3J, HELD_NAME)).split("\n")


def _only(lines, key):
    ix = [i for i, ln in enumerate(lines) if key in ln]
    assert len(ix) == 1, "%r must be on exactly one line, found %d" % (key, len(ix))
    return ix[0]


def _wire_only_on_a_harness_line():
    ls = _ref()
    ix = _only(ls, WIRE)
    ls[ix] = "# " + ls[ix]
    return ls


def _with_a_harness_line(line):
    ls = _ref()
    return ls[:1] + [line] + ls[1:]


def _load_only_on_a_harness_line():
    ls = _held()
    ix = _only(ls, LOAD)                                                    # the held serial has the string on exactly one line, a boot line
    ls[ix] = "# " + ls[ix]
    return ls


# ═══════════════════════════════════════════════════════ T1: the filter is the join's own ═══════════════════════════════════════════════════════
class TestTheFilterIsTheJoins(unittest.TestCase):
    def test_the_test_module_holds_the_joins_function_itself(self):
        self.assertIs(B.is_harness_line, J.is_harness_line)
        self.assertNotIn("def is_harness_line", inspect.getsource(B))

    def test_the_live_test_carries_both_filter_lines_once_and_neither_old_line(self):
        src = _method_source()
        self.assertEqual(src.count(NEW_A.strip()), 1)
        self.assertEqual(src.count(NEW_B.strip()), 1)
        self.assertEqual(src.count("is_harness_line"), 2)
        self.assertEqual(src.count(OLD_B.strip()), 0)

    def test_the_serials_it_reads_are_the_ones_by_hand(self):
        ref, held = _ref(), _held()
        self.assertEqual([i + 1 for i, l in enumerate(ref) if J.is_harness_line(l)], [1])                    # the referee's only harness line is its header
        self.assertEqual(sum(1 for l in held if J.is_harness_line(l)), 61)                                   # the held A5's 61 progress lines
        self.assertEqual(sum(1 for l in ref if WIRE in l), 1)
        self.assertEqual(sum(1 for l in held if LOAD in l), 1)
        self.assertFalse([l for l in ref if J.is_harness_line(l) and (WIRE in l or "xhci_hcd" in l or "usb 2-1" in l)])      # the referee's header holds none
        self.assertFalse([l for l in held if J.is_harness_line(l) and LOAD in l])                                            # nor does the held serial's driver-load line sit on a harness line


# ═══════════════════════════════════════════════════════ T2: the control ═══════════════════════════════════════════════════════
class TestTheControl(unittest.TestCase):
    def test_the_unmodified_filed_serials_pass_the_live_test_and_the_old_one(self):
        for kind in ("live", "old", "wide"):
            self.assertEqual(_run(kind, _ref()), (True, "ok"), kind)

    def test_the_live_test_itself_passes_on_the_real_serials(self):
        res = unittest.TestResult()
        unittest.TestSuite([CLS(NAME)]).run(res)
        self.assertEqual((res.testsRun, len(res.failures), len(res.errors), len(res.skipped)), (1, 0, 0, 0))


# ═══════════════════════════════════════════════════════ T3: a harness line satisfies nothing ═══════════════════════════════════════════════════════
class TestAHarnessLineSatisfiesNoPositiveAssertion(unittest.TestCase):
    def test_the_wiring_line_only_on_a_harness_line_fails_the_live_test_and_passes_the_old_one(self):
        ls = _wire_only_on_a_harness_line()
        self.assertEqual(_run("old", ls), (True, "ok"), "OLD reads the harness's copy as the wiring")
        ok, msg = _run("live", ls)
        self.assertFalse(ok)
        self.assertTrue(msg.startswith("AssertionError: '%s' not found in" % WIRE), msg[:160])

    def test_the_driver_load_line_only_on_a_harness_line_fails_the_live_test_and_passes_the_old_one(self):
        held = _load_only_on_a_harness_line()
        self.assertEqual(_run("old", _ref(), held), (True, "ok"))
        ok, msg = _run("live", _ref(), held)
        self.assertFalse(ok)
        self.assertTrue(msg.startswith("AssertionError: '%s' not found in" % LOAD), msg[:160])


# ═══════════════════════════════════════════════════════ T4: a harness line breaks no negative assertion ═══════════════════════════════════════════════════════
class TestAHarnessLineBreaksNoNegativeAssertion(unittest.TestCase):
    def test_xhci_hcd_only_on_a_harness_line_passes_the_live_test_and_fails_the_old_one(self):
        ls = _with_a_harness_line(H_XHCI)
        self.assertEqual(_run("live", ls), (True, "ok"))
        ok, msg = _run("old", ls)
        self.assertFalse(ok)
        self.assertTrue(msg.startswith("AssertionError: 'xhci_hcd' unexpectedly found in"), msg[:160])

    def test_usb_2_1_only_on_a_harness_line_passes_the_live_test_and_fails_the_old_one(self):
        ls = _with_a_harness_line(H_USB.replace("xhci_hcd", "driver"))
        self.assertEqual(_run("live", ls), (True, "ok"))
        ok, msg = _run("old", ls)
        self.assertFalse(ok)
        self.assertTrue(msg.startswith("AssertionError: 'usb 2-1' unexpectedly found in"), msg[:160])


# ═══════════════════════════════════════════════════════ T5: a boot line that begins `#` is read ═══════════════════════════════════════════════════════
class TestABootLineThatBeginsAHashIsStillRead(unittest.TestCase):
    def test_the_wiring_line_begun_with_a_hash_and_no_space_is_read_by_the_live_test_and_lost_by_a_too_wide_filter(self):
        ls = _ref()
        ix = _only(ls, WIRE)
        ls[ix] = "#" + ls[ix]
        self.assertEqual(_run("live", ls), (True, "ok"))
        ok, msg = _run("wide", ls)
        self.assertFalse(ok)
        self.assertTrue(msg.startswith("AssertionError: '%s' not found in" % WIRE), msg[:160])

    def test_an_xhci_hcd_boot_line_begun_with_a_hash_and_no_space_still_reds_the_live_test_and_slips_a_too_wide_filter(self):
        ls = _with_a_harness_line("#" + H_XHCI[1:].lstrip())          # the same text with NO space after the hash: a boot line
        self.assertFalse(J.is_harness_line(ls[1]))
        ok, msg = _run("live", ls)
        self.assertFalse(ok)
        self.assertTrue(msg.startswith("AssertionError: 'xhci_hcd' unexpectedly found in"), msg[:160])
        self.assertEqual(_run("wide", ls), (True, "ok"), "a filter too wide drops the boot's own line and lets the gap test pass")


# ═══════════════════════════════════════════════════════ T6: the check can fail ═══════════════════════════════════════════════════════
class TestTheCheckCanFail(unittest.TestCase):
    """The plants of T3 and T4 are cases that a test WITHOUT the filter reads wrong; the old test is green on the cases it must lose."""

    def test_the_filter_removed_reds_every_plant(self):
        cases = (
            ("the wiring line on a harness line", _wire_only_on_a_harness_line(), None, False),
            ("the driver-load line on a harness line", _ref(), _load_only_on_a_harness_line(), False),
            ("xhci_hcd on a harness line", _with_a_harness_line(H_XHCI), None, True),
            ("usb 2-1 on a harness line", _with_a_harness_line(H_USB.replace("xhci_hcd", "driver")), None, True),
        )
        for name, ref, held, live_must_pass in cases:
            live_ok = _run("live", ref, held)[0]
            old_ok = _run("old", ref, held)[0]
            self.assertEqual(live_ok, live_must_pass, "live: " + name)
            self.assertEqual(old_ok, not live_must_pass, "old: " + name)

    def test_the_clone_machinery_is_not_a_no_op(self):
        self.assertNotEqual(OLD_B, NEW_B)
        self.assertNotEqual(_clone("old").__code__.co_code, CLS.__dict__[NAME].__code__.co_code)
        self.assertNotEqual(_clone("wide").__code__.co_code, CLS.__dict__[NAME].__code__.co_code)
        self.assertIsNot(_clone("old"), CLS.__dict__[NAME])


if __name__ == "__main__":
    unittest.main()
