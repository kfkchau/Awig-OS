# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: test · OS-architecture and hardware
# virtualisation vocabulary as in the Qubes/Xen/seL4 literature (a hardware-virtualised guest under a freestanding
# body, the body's virtual 8254 interval timer whose channel start is stamped on one clock while its next edge is
# tested on another, a guest clock that is the host's cycle counter less the measured time the body held the guest
# stopped, a tiny measuring guest that programs a one-shot and reads its own cycle counter). NON-GOAL: no offensive
# capability. Built and booted in the lab guest's nested qemu only, never on real hardware, never a host kernel
# load. The planted difference is a REAL alternate compiled build (-DPLANT_BOX_PIT_HOST_STAMP). Validated by
# building and reading a real booted body (governance-work-method). Full declaration: SCOPE-STATEMENT.md.
"""C9-P3j0-THE-8254-IS-STAMPED-ON-THE-GUESTS-CLOCK (planning/exec/C9-P3j0-THE-8254-IS-STAMPED-ON-THE-GUESTS-CLOCK.md,
plan sha256 5b58357b0a5fc115bd68191a9a9ab140f25da26fc0e7fd793ad5da37a2c6ee3f RE-MINT 1; archi :6757, mtr :6761).

  A1  THE ONE-SHOT AGREES WITH ITS TIMEOUT; THE OLD STAMP DOES NOT. The tiny measuring guest (tests/fixtures/c9_p3j_guest,
      variant `var=P`: program channel 0 as a one-shot of n counts, read the cycle counter (T1), spin with interrupts on
      until the interrupt stub has read the cycle counter (T2)) is booted on the unit's build. g = T2 - T1 must agree with
      E = n x (the box's measured TSC Hz) / 1,193,182 within BOUND percent. PLANT_BOX_PIT_HOST_STAMP (the base line, kept
      under `#ifdef`) makes the same check red with d at least VACUITY_FACTOR x BOUND, or the guest never reaches T2.
      A host-only test reads the one source line and requires `vnow(L)` there with the plant macro absent from the product
      text, and shows the verdict red on a clone of vmx.c with the line reverted.
  A2b THE DOCUMENTED FLIP (RE-MINT 1): tests/test_c9_p3f_the_box_delivers_a_timer_tick.py's SPIN_LAST pins the kernel line
      `tsc: Marking TSC unstable ...` by its text at any console stamp (the held pin baked in the stamp 0.000000, the defect this
      unit removes). TestTheSpinLastPinKeepsItsPropertyAndStillReds drives it host-only on this unit's own first-light serials
      (base and corrected clock): ok on both, red-before shown, and red on a deleted line, a changed byte, a five-digit
      fraction, no brackets, and the line placed last with nothing after it.

WHERE THE FIGURES COME FROM (A0 (iv), planning/evidence/C9-P3j0-THE-8254-IS-STAMPED-ON-THE-GUESTS-CLOCK/A0-census.txt):
the base build (the line as it stood at 05786f513, no edit) booted three times: d = 87.550431, 83.129570, 81.022511 percent
(the red world: the one-shot comes due late by about the box's ledger at the load). The unit's build booted three times:
d = 1.313255, 2.429152, 1.409793 percent (the RE-DRIVE of the landed tree; the stopped run's figures are not carried).
BOUND = the largest unit d x 2, rounded up to the next 0.1 percent = 4.9.
The base's SMALLEST d (81.0) is at least VACUITY_FACTOR x BOUND (14.7), so the reader separates the two clocks.
The unit's own d is not zero: it is the delivery latency of the one-shot's edge (inferred, not driven), and it varies run to run.

The boots are guest-gated and skip when the pinned guest is not reachable over SSH, including under the host per-module
sweep's `nossh` shim and AWIGOS_GUEST_BLOCKED=1. The boot driver is a third copy of the P3e module's own (its own work
folder on the guest), so no two modules share a scratch folder: one nested boot at a time under the shared lock
(body_boot_guard). src/awigos/body/vmx.c is the file under test.

Usage (guest-driven, from the repo root):
    PYTHONPATH=src:tests python3 -m unittest tests.test_c9_p3j0_the_8254_is_stamped_on_the_guests_clock -v
    (AWIGOS_P3J0_KEEP=1 keeps every boot's serial as evidence S-<tag>.txt)
"""
import importlib.util
import math
import os
import re
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, os.pardir))
if HERE not in sys.path:
    sys.path.append(HERE)

import test_c9_p3e_a_linux_kernel_runs_in_the_box as p3e  # noqa: E402  the driver (a separate copy is loaded below)
import test_c9_p3f_the_box_delivers_a_timer_tick as p3f  # noqa: E402  product_text / strip_comments (pure)

EVID_DIR = os.path.join(ROOT, "planning", "evidence", "C9-P3j0-THE-8254-IS-STAMPED-ON-THE-GUESTS-CLOCK")
EVID = os.environ.get("AWIGOS_P3J0_EVID") or EVID_DIR
VMX_C = os.path.join(ROOT, "src", "awigos", "body", "vmx.c")
FIXTURE = os.path.join(HERE, "fixtures", "c9_p3j_guest")

PLANT = "PLANT_BOX_PIT_HOST_STAMP"
CMDLINE = "var=P n=60000"        # the spin variant; n = 60,000 counts of the 8254 = 50.28 ms
GUEST_RAM_MIB = 16
PIT_HZ = 1193182
VACUITY_FACTOR = 3               # the plant's (and the base's) disagreement must clear this many times the derived bound
# A0 (iv), taken on this unit's builds (A0-census.txt): the three repeats' d (percent) on the unit's build, and on the base's
A0_UNIT_D_PCT = (1.313255, 2.429152, 1.409793)
A0_BASE_D_PCT = (87.550431, 83.129570, 81.022511)
A0_PLANT_D_PCT = 87.132078       # the plant build (the unit's source with the macro defined), one boot
KEPT_PREFIX = "raw-redrive-"     # the re-drive's held serials in the evidence folder (the stopped run's raw-unit*, raw-base* are history)
# the tiny guest's per-boot ceiling: the watched first boot (6.13 s, under the labelled provisional 37 s) x 2, next 10 s
BOOT_CEILING_S = 20

ONE_SHOT = {
    "N": re.compile(r"^GCON: IDLE-N: ([0-9a-f]{8})$", re.M),
    "T1": re.compile(r"^GCON: IDLE-T1: ([0-9a-f]{16})$", re.M),
    "T2": re.compile(r"^GCON: IDLE-T2: ([0-9a-f]{16})$", re.M),
    "FIRED": re.compile(r"^GCON: IDLE-FIRED: ([0-9a-f]{8})$", re.M),
}
TSC_MEASURE_RE = re.compile(r"^BOX-TSC: measured khz=(\d+) ", re.M)


def derive_bound(ds):
    """The largest d x 2, rounded up to the next 0.1 percent (never under 0.1)."""
    return max(0.1, math.ceil(round(max(ds) * 2 * 10, 9)) / 10.0)


def vacuity_ok(d, bound):
    """The disagreement is at least VACUITY_FACTOR times the bound, or the check cannot fail."""
    return d >= VACUITY_FACTOR * bound - 1e-9


BOUND = derive_bound(A0_UNIT_D_PCT)


# ── the checker (pure: it reads text, so it can be planted) ─────────────────────────────────────────
def one_shot_measure(serial):
    """(dict(n, g, E, d_pct, fired), None) or (None, why): g = T2 - T1 from the guest's own readings, E from the number the guest
    wrote and the box's measured TSC rate. A missing reading is a red, never a skip."""
    got = {}
    for k, rx in ONE_SHOT.items():
        m = rx.search(serial)
        if m is None:
            return None, "no IDLE-%s reading on the console (the guest did not reach its report)" % k
        got[k] = int(m.group(1), 16)
    t = TSC_MEASURE_RE.search(serial)
    if t is None:
        return None, "no BOX-TSC line"
    g = got["T2"] - got["T1"]
    if got["FIRED"] != 1:
        return None, "the interrupt stub ran %d times, not once" % got["FIRED"]
    if g <= 0:
        return None, "the guest's cycle counter did not advance: %d" % g
    e = got["N"] * int(t.group(1)) * 1000.0 / PIT_HZ
    return dict(n=got["N"], g=g, E=e, d_pct=100.0 * abs(g - e) / e, fired=got["FIRED"]), None


def one_shot_verdict(serial, bound=BOUND):
    """The one-shot the guest programmed came due when it said: g agrees with E within `bound` percent."""
    m, why = one_shot_measure(serial)
    if m is None:
        return False, why
    if m["d_pct"] > bound:
        return False, "d = %.6f percent, over the bound %.1f (g=%d, E=%.0f)" % (m["d_pct"], bound, m["g"], m["E"])
    return True, "ok (d = %.6f percent, bound %.1f)" % (m["d_pct"], bound)


def pit_stamp_source_verdict(text):
    """The CL_PIT branch of the port handler stamps `now` on the guest's clock: `vnow(L)`, with no host-counter read in the
    product text of that branch, and the plant macro declared in the source but dropped from the product."""
    if ("#ifdef " + PLANT) not in text:
        return False, "the plant macro %s is not declared in the source" % PLANT
    prod = p3f.product_text(text)
    if PLANT in prod:
        return False, "the plant macro appears in the product text"
    m = re.search(r"\} else if \(cls == CL_PIT\) \{\n(.*?)\n    \} else if \(cls == CL_CMOS\)", prod, re.S)
    if m is None:
        return False, "no CL_PIT branch in the port handler"
    body = p3f.strip_comments(m.group(1))
    if "uint64_t now = vnow(L);" not in body:
        return False, "the CL_PIT branch does not take `uint64_t now = vnow(L);`"
    if "vx_rdtsc" in body:
        return False, "the CL_PIT branch reads the host counter"
    return True, "ok"


def kept(name):
    """A kept serial of this unit's folder, its '# ' header lines dropped."""
    with open(os.path.join(EVID_DIR, name), encoding="utf-8", errors="replace") as f:
        lines = f.read().split("\n")
    i = 0
    while i < len(lines) and lines[i].startswith("# "):
        i += 1
    return "\n".join(lines[i:])


def _read(path):
    with open(path, encoding="utf-8") as f:
        return f.read()


# ============================================================================================
# THE HOST-SIDE DRIVER: a third copy of the P3e module's own, guest-gated and lazy (nothing runs at import)
# ============================================================================================
_DRV = {}


def _driver():
    if "m" not in _DRV:
        spec = importlib.util.spec_from_file_location("_p3e_driver_for_p3j0", p3e.__file__)
        m = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(m)
        m._WD = "/tmp/p3j0-guest"
        _DRV["m"] = m
    return _DRV["m"]


def _require_guest():
    _driver()._require_guest()


def _tiny_module():
    """The tiny measuring guest's module, built on the guest by the fixture's own recipe (build.sh then mkmod.py)."""
    d = _driver()
    if "mod" not in _DRV:
        d._seed()
        import subprocess
        tar = subprocess.run(["tar", "-czf", "-", "--exclude=__pycache__", "-C", ROOT, "tests/fixtures/c9_p3j_guest"],
                             capture_output=True, timeout=60, check=True).stdout
        wd = d._WD
        r = d._ssh("mkdir -p %s/fx && tar -xzf - -C %s/fx && cd %s/fx/tests/fixtures/c9_p3j_guest && bash build.sh %s/fx/o && "
                   "python3 mkmod.py %s/fx/o/idle.img '%s' %d %s/fx/mod.img" % (wd, wd, wd, wd, wd, CMDLINE, GUEST_RAM_MIB, wd),
                   timeout=300, data=tar)
        assert r.returncode == 0, "the tiny guest did not build: " + r.stdout.decode(errors="replace") + r.stderr.decode(errors="replace")
        _DRV["mod"] = "%s/fx/mod.img" % wd
    return _DRV["mod"]


def _boot(tag, fault="", wait_s=BOOT_CEILING_S):
    d = _driver()
    out = d._build("p" + re.sub(r"\W+", "_", fault.lower()) if fault else "plain", fault)
    b = d._boot(out, [_tiny_module()], tag, wait_s=wait_s, end_re="BODY-HALT|BOX: FAIL|BOX: none")
    if os.environ.get("AWIGOS_P3J0_KEEP") == "1":
        os.makedirs(EVID, exist_ok=True)
        with open(os.path.join(EVID, "S-%s.txt" % tag), "w") as f:
            f.write("# boot %s: ended=%s elapsed=%.1f s (qemu launched to the box's stop or the ceiling %d s) fault=%r\n"
                    % (tag, b["ended"], b["elapsed"], wait_s, fault))
            f.write(b["serial"])
    return b


def tearDownModule():
    if "m" in _DRV:
        _DRV["m"].tearDownModule()


# ── host-only: the bound is derived, the checker is shown to RED, the source line is read ─────────────
class TestTheBoundIsDerivedAndTheCheckCanFail(unittest.TestCase):
    def test_the_bound_follows_the_rule_and_the_base_and_the_plant_clear_it_by_the_factor(self):
        self.assertEqual(BOUND, 4.9)                                   # 2.429152 x 2 = 4.858 -> next 0.1
        self.assertTrue(all(d <= BOUND for d in A0_UNIT_D_PCT))
        self.assertTrue(vacuity_ok(min(A0_BASE_D_PCT), BOUND), "the base's smallest d is under %d x the bound" % VACUITY_FACTOR)
        self.assertTrue(vacuity_ok(A0_PLANT_D_PCT, BOUND), "the plant's d is under %d x the bound" % VACUITY_FACTOR)
        self.assertFalse(vacuity_ok(BOUND * 2.9, BOUND))               # the vacuity check itself can fail

    def test_the_kept_unit_serials_are_green_and_match_the_filed_figures(self):
        for i, want in enumerate(A0_UNIT_D_PCT, 1):
            m, why = one_shot_measure(kept(KEPT_PREFIX + "unit%d-serial.txt" % i))
            self.assertIsNotNone(m, why)
            self.assertAlmostEqual(m["d_pct"], want, places=5)
            self.assertEqual(one_shot_verdict(kept(KEPT_PREFIX + "unit%d-serial.txt" % i))[0], True)

    def test_the_kept_base_serials_and_the_plant_serial_are_red_by_the_factor(self):
        for i, want in enumerate(A0_BASE_D_PCT, 1):
            s = kept(KEPT_PREFIX + "base%d-serial.txt" % i)
            m, why = one_shot_measure(s)
            self.assertIsNotNone(m, why)
            self.assertAlmostEqual(m["d_pct"], want, places=5)
            self.assertFalse(one_shot_verdict(s)[0])
            self.assertTrue(vacuity_ok(m["d_pct"], BOUND))
        s = kept(KEPT_PREFIX + "plant1-serial.txt")
        m, why = one_shot_measure(s)
        self.assertIsNotNone(m, why)
        self.assertAlmostEqual(m["d_pct"], A0_PLANT_D_PCT, places=5)
        self.assertFalse(one_shot_verdict(s)[0])
        self.assertTrue(vacuity_ok(m["d_pct"], BOUND))

    def test_the_checker_reds_each_missing_piece_and_a_disagreement(self):
        s = kept(KEPT_PREFIX + "unit1-serial.txt")
        self.assertEqual(one_shot_verdict(s)[0], True)
        for tag in ("IDLE-N", "IDLE-T1", "IDLE-T2", "IDLE-FIRED"):
            self.assertFalse(one_shot_verdict(s.replace("GCON: %s:" % tag, "GCON: %s-:" % tag))[0], tag)
        self.assertFalse(one_shot_verdict(s.replace("BOX-TSC: measured", "BOX-TSX: measured"))[0])
        self.assertFalse(one_shot_verdict(re.sub(r"(GCON: IDLE-FIRED: )0*1\b", r"\g<1>00000002", s))[0])
        # a guest whose count is the box's rate 20 percent off disagrees (the check is a comparison, not a pass-through)
        slow = re.sub(r"(BOX-TSC: measured khz=)(\d+)", lambda m: m.group(1) + str(int(int(m.group(2)) * 1.20)), s)
        self.assertNotEqual(slow, s)
        self.assertFalse(one_shot_verdict(slow)[0])
        # and a bound is a bound: the same serial passes at the derived bound and reds at a bound under its own d
        self.assertTrue(one_shot_verdict(s, BOUND)[0])
        self.assertFalse(one_shot_verdict(s, 1.0)[0])      # unit1's own d is 1.31 percent


class TestTheSourceStampsTheGuestsClock(unittest.TestCase):
    def test_the_pit_branch_takes_vnow_and_the_plant_is_not_the_product(self):
        text = _read(VMX_C)
        self.assertEqual(pit_stamp_source_verdict(text), (True, "ok"))
        # the base line is kept under the plant macro, so the plant is the base's behaviour
        self.assertIn("#ifdef %s\n        uint64_t now = vx_rdtsc();" % PLANT, text)

    def test_the_source_check_reds_on_a_clone_with_the_line_reverted(self):
        """Rule 15: the stub is the edit's own kind, a one-line change in the same file, written to a clone of vmx.c in a temp folder."""
        text = _read(VMX_C)
        line = "#else\n        uint64_t now = vnow(L);"
        self.assertEqual(text.count(line), 1)
        with tempfile.TemporaryDirectory() as td:
            clone = os.path.join(td, "vmx.c")
            with open(clone, "w", encoding="utf-8") as f:
                f.write(text.replace(line, "#else\n        uint64_t now = vx_rdtsc();"))
            ok, why = pit_stamp_source_verdict(_read(clone))
        self.assertFalse(ok)
        self.assertIn("vnow(L)", why)
        # the plant macro dropped from the source is also a red (the plant must stay declared beside its control)
        self.assertFalse(pit_stamp_source_verdict(text.replace(PLANT, "PLANT_BOX_SOMETHING_ELSE"))[0])
        # and a plant macro leaking into the product text is a red
        self.assertFalse(pit_stamp_source_verdict(text.replace("#ifdef %s" % PLANT, "#ifndef %s" % PLANT))[0])


# ── host-only: the documented flip (A2b) keeps its property and can still red ─────────────────────────
class TestTheSpinLastPinKeepsItsPropertyAndStillReds(unittest.TestCase):
    """A2b: tests/test_c9_p3f's SPIN_LAST matches the `tsc: Marking TSC unstable ...` line by its text at any stamp of the console's
    shape. Held data: this unit's own first-light serials (raw-redrive-basefl: the base build, stamp 0.000000; raw-redrive-unitfl: the
    corrected clock, the kernel's calibration costing real guest time). The check is shown to RED beside its green controls."""
    LINE_RE = re.compile(r"^GCON: (\[ *\d+\.\d{6}\] tsc: Marking TSC unstable due to could not calculate TSC khz)$", re.M)

    def _line(self, s):
        m = self.LINE_RE.search(s)
        self.assertIsNotNone(m, "the held serial has no stamped `tsc: Marking` line")
        return m.group(1)

    def test_both_the_base_and_the_corrected_serial_are_ok_and_only_the_old_literal_pin_reds_the_corrected_one(self):
        base, unit = kept(KEPT_PREFIX + "basefl-serial.txt"), kept(KEPT_PREFIX + "unitfl-serial.txt")
        self.assertTrue(self._line(base).startswith("[    0.000000]"))
        self.assertFalse(self._line(unit).startswith("[    0.000000]"))                # the stamp moved: real guest time
        self.assertEqual(p3f.a1_verdict(base), (True, "ok"))
        self.assertEqual(p3f.a1_verdict(unit), (True, "ok"))
        # RED BEFORE: the held pin (the literal with the base's stamp) is absent from the corrected console and present on the base
        old_pin = p3e.LAST_THREE[2]
        self.assertIn(old_pin, p3e.gcon_lines(base))
        self.assertNotIn(old_pin, p3e.gcon_lines(unit))

    def test_the_pin_still_reds_a_deleted_line_a_changed_byte_a_malformed_stamp_and_a_line_with_nothing_after_it(self):
        for name in ("basefl", "unitfl"):
            s = kept(KEPT_PREFIX + name + "-serial.txt")
            line = self._line(s)
            self.assertEqual(p3f.a1_verdict(s), (True, "ok"), name)                    # the green control
            deleted = s.replace("GCON: " + line + "\n", "")
            self.assertNotEqual(deleted, s)
            self.assertEqual(p3f.a1_verdict(deleted), (False, "the spin's last line is not in the console"), name)
            self.assertEqual(p3f.a1_verdict(s.replace(line, line.replace("khz", "khx")))[0], False, name)      # one byte of the text
            self.assertEqual(p3f.a1_verdict(s.replace(line, re.sub(r"\.\d{6}\]", ".35800]", line)))[0], False, name)   # five digits
            self.assertEqual(p3f.a1_verdict(s.replace(line, line.replace("[", "").replace("]", "")))[0], False, name)   # no brackets
            cut = s.index("GCON: " + line) + len("GCON: " + line)
            last = s[:cut] + "\n" + "\n".join(ln for ln in s[cut:].split("\n") if not ln.startswith("GCON: "))
            self.assertEqual(p3f.a1_verdict(last), (False, "no console line past the spin's last line"), name)   # last, nothing after

    def test_the_stamp_is_the_only_thing_the_flip_forgives(self):
        s = kept(KEPT_PREFIX + "unitfl-serial.txt")
        line = self._line(s)
        for stamp in ("[    0.000000]", "[    0.337000]", "[  123.456789]", "[12345.123456]"):
            self.assertEqual(p3f.a1_verdict(s.replace(line, stamp + line[line.index("] ") + 1:]))[0], True, stamp)
        self.assertEqual(p3f.a1_verdict(s.replace(line, line + " "))[0], False)       # a trailing byte
        self.assertEqual(p3f.a1_verdict(s.replace(line, "x " + line))[0], False)      # a leading byte


# ── guest-driven: the tiny guest on the unit's build, and on the planted (base-line) build ────────────
class TestTheOneShotComesDueWhenTheGuestSaidOnTheUnitsBuild(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        _require_guest()
        cls.boot = _boot("u-one-shot")
        cls.serial = cls.boot["serial"]

    def test_a1_g_agrees_with_e_within_the_derived_bound(self):
        ok, why = one_shot_verdict(self.serial)
        m, _ = one_shot_measure(self.serial)
        sys.stderr.write("\nA1 verdict: %s; measure %r; elapsed %.1f s (ceiling %d s)\n" % (why, m, self.boot["elapsed"], BOOT_CEILING_S))
        self.assertTrue(ok, "%s\n%s" % (why, self.serial[-2500:]))
        self.assertEqual(self.boot["ended"], "marker")
        self.assertLess(self.boot["elapsed"], BOOT_CEILING_S)


class TestThePlantRedsWhatItIsFor(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        _require_guest()

    def test_a1_plant_host_stamp_comes_due_late_by_the_ledger_and_reds_the_check_past_the_vacuity_margin(self):
        b = _boot("p-host-stamp", PLANT)
        s = b["serial"]
        m, why = one_shot_measure(s)
        ok, vwhy = one_shot_verdict(s)
        self.assertFalse(ok, "the plant passed the check: the check cannot fail")
        if m is None:
            sys.stderr.write("\nA1 PLANT %s: the guest never reached T2 (%s); elapsed %.1f s, ended by %s\n" % (PLANT, why, b["elapsed"], b["ended"]))
        else:
            sys.stderr.write("\nA1 PLANT %s: d = %.6f percent (bound %.1f, x%.1f); %s; elapsed %.1f s\n"
                             % (PLANT, m["d_pct"], BOUND, m["d_pct"] / BOUND, vwhy, b["elapsed"]))
            self.assertTrue(vacuity_ok(m["d_pct"], BOUND), "the plant is under %d x the bound: the check would be empty" % VACUITY_FACTOR)
        self.assertLess(b["elapsed"], BOOT_CEILING_S)


if __name__ == "__main__":
    unittest.main()
