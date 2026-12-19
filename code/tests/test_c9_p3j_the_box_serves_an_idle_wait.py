# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: test · OS-architecture and hardware
# virtualisation vocabulary as in the Qubes/Xen/seL4 literature (a hardware-virtualised guest under a freestanding
# body that halts the processor to wait for an interrupt, the body's virtual 8254 interval timer whose next edge is
# the wake source, a guest clock that is the host's cycle counter less the measured time the body held the guest
# stopped, a halt with interrupts off that is the guest's own shutdown, a tiny measuring guest that programs a
# one-shot and reads its own cycle counter). NON-GOAL: no offensive capability. Built and booted in the lab guest's
# nested qemu only, never on real hardware, never a host kernel load. The planted differences are REAL alternate
# compiled builds (-DPLANT_BOX_IDLE_*). Validated by building and reading a real booted body
# (governance-work-method). Full declaration: SCOPE-STATEMENT.md.
"""C9-P3j-THE-BOX-SERVES-AN-IDLE-WAIT-AS-GUEST-TIME (planning/exec/C9-P3j-THE-BOX-SERVES-AN-IDLE-WAIT-AS-GUEST-TIME.md,
plan sha256 9d637383a4eebcc227ca6b6157176f3c8a14923b0acaecbbed2d86e44335ec48 RE-MINT 2; archi :6746, mtr :6749).

  A1  THE WAIT COMPLETES AND COSTS GUEST TIME. The tiny measuring guest (tests/fixtures/c9_p3j_guest, `var=O`: program
      channel 0 as a one-shot of n counts, read the cycle counter (T1), `sti; hlt`, read it again in the interrupt stub
      (T2)) is booted on the unit's build: g = T2 - T1 must agree with E = n x (the box's measured TSC Hz) / 1,193,182
      within BOUND percent, and the guest must have been IDLE for nearly all of g (idle-ticks of the end report over g),
      which is what lets this reader tell an excluded wait from a charged one. The stock kernel with a sleep
      (`p3j_wait=1000` in the init's environment) completes, prints both TSC lines and the end report with
      `idle-waits=<n>` above zero and the class sum still equal to `exits=`; its ending is C9-P3f's A3 shape.
  A2  THE HALT WITH INTERRUPTS OFF STAYS THE END, AND A HALT NOTHING CAN WAKE ENDS BY ITS OWN TEXT. var=U (the timer's
      channel never loaded) and var=M (the one-shot loaded, line 0 masked) halt with interrupts on and end as `HLT with
      interrupts on and nothing that can wake the guest`. PLANT_BOX_IDLE_IGNORES_IF (every halt served as idle) reds the
      guest's own halt on the tiny guest and the stock kernel's first-light ending (the guest never ends by `HLT`).
  A3  THE IDLE LOOP IS BOUNDED AND ITS ACCOUNTING IS VISIBLE. var=S (a periodic timer whose line is never ended) halts
      with interrupts on and nothing deliverable; the box ends it by the window of virtual time. PLANT_BOX_IDLE_UNBOUNDED
      removes the loop's own bound and the guest is ended only by the driver's ceiling. PLANT_BOX_IDLE_CHARGED (the
      span left in the ledger) is the A0 plant kept as a test on the tiny guest: g falls far under E.
  A4  COUNTS AND NOTHING ELSE MOVES: no new src file (34 in src/awigos/body), ATTESTED_MEMBERS 93, the re-pointed claims of the
      P3e module keep their property and still red. (The link margins are filed in the evidence folder and printed by
      the P3e module's image test.)

WHERE THE FIGURES COME FROM (A0 (iii), planning/evidence/C9-P3j-THE-BOX-SERVES-AN-IDLE-WAIT-AS-GUEST-TIME/A0-census-P3jb.txt):
the tiny guest on the unit's FINAL build booted three times: d = 0.635868, 1.212905, 0.306679 percent; BOUND = the largest d x 2,
rounded up to the next 0.1 percent = 2.5. The plant (PLANT_BOX_IDLE_CHARGED) booted once: d = 98.941530 percent, 39.6 x the
bound, idle-ticks 0. Three further repeats (1.35, 0.58, 0.53) were taken to look at host scatter and are NOT in the bound. (The
first triple, on the drive build before the exit-count fix, gave 1.03, 0.76, 0.45 and a bound of 2.1: raw-b-*, history.)
HONEST CAP: the tiny guest's d is the delivery latency of the one-shot's edge (inferred, not driven); C9-P3j0 saw it as
high as 2.43 percent on this host. The first red of A1's check on a later close is read as host scatter before it is read
as a regression; the bound is re-derived by the rule, never widened by hand.
THE STOCK KERNEL'S SLEEP is a CONSISTENCY LINE only: a kernel that ticks periodically is idle for a tiny share of a sleep,
so it cannot tell an excluded wait from a charged one (the first cut's finding); g, H - L, idle-waits and idle-ticks are
PRINTED, never checked against each other.

The boots are guest-gated and skip when the pinned guest is not reachable over SSH, including under the host per-module
sweep's `nossh` shim and AWIGOS_GUEST_BLOCKED=1. The boot driver is a fourth copy of the P3e module's own (its own work
folder), so no two modules share a scratch folder: one nested boot at a time under the shared lock (body_boot_guard).
src/awigos/body/vmx.c is the file under test.

Usage (guest-driven, from the repo root):
    PYTHONPATH=src:tests python3 -m unittest tests.test_c9_p3j_the_box_serves_an_idle_wait -v
    (AWIGOS_P3J_KEEP=1 keeps every boot's serial as evidence S-<tag>.txt)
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

import test_c9_p3e_a_linux_kernel_runs_in_the_box as p3e  # noqa: E402  the driver (a separate copy is loaded below), the row/class readers
import test_c9_p3f_the_box_delivers_a_timer_tick as p3f  # noqa: E402  product_text / strip_comments / the stock-kernel readers
import test_c9_p3j0_the_8254_is_stamped_on_the_guests_clock as p3j0  # noqa: E402  the one-shot reader (pure)

EVID_DIR = os.path.join(ROOT, "planning", "evidence", "C9-P3j-THE-BOX-SERVES-AN-IDLE-WAIT-AS-GUEST-TIME")
EVID = os.environ.get("AWIGOS_P3J_EVID") or EVID_DIR
VMX_C = os.path.join(ROOT, "src", "awigos", "body", "vmx.c")
INIT_C = os.path.join(HERE, "fixtures", "c9_p3e_linux", "init.c")
BODY_DIR = os.path.join(ROOT, "src", "awigos", "body")
KEPT_PREFIX = "raw-c-"           # this unit's held serials, taken on the FINAL build (raw-b-*, the drive build before the exit-count fix, and the stopped runs' raw-r*, raw-d* are history)

PLANT_CHARGED = "PLANT_BOX_IDLE_CHARGED"
PLANT_IGNORES_IF = "PLANT_BOX_IDLE_IGNORES_IF"
PLANT_UNBOUNDED = "PLANT_BOX_IDLE_UNBOUNDED"
PLANTS = (PLANT_CHARGED, PLANT_IGNORES_IF, PLANT_UNBOUNDED)
GUEST_RAM_MIB = 16
VACUITY_FACTOR = 3               # the plant's disagreement must clear this many times the derived bound
# A0 (iii), taken on this unit's builds (A0-census-P3jb.txt): the three repeats' d (percent), and the plant's
A0_REPEAT_D_PCT = (0.635868, 1.212905, 0.306679)
A0_PLANT_D_PCT = 98.941530
IDLE_SHARE_FLOOR = 0.9           # a design margin: the guest is idle for at least this share of g (observed 98.07 to 99.25 percent)
# the tiny guest's per-boot ceiling: the watched first boot (5.68 s, under the labelled provisional 37 s) x 2, next 10 s
BOOT_CEILING_S = 20
# var=S ends by the window of virtual time (BOX_STOP_WINDOW_S = 20): the pre-look took 25.48 s; that x 2, next 10 s
WINDOW_BOOT_CEILING_S = 60
# the stock kernel with a sleep: the watched run (A0 (iii), 104.08 s under the labelled provisional 316 s) x 2, next 10 s
STOCK_WAIT_CEILING_S = 210
WAIT_MS = 1000
CMDLINE_WAIT = p3e.CMDLINE + " p3j_wait=%d" % WAIT_MS

STOP_NO_WAKE = "HLT with interrupts on and nothing that can wake the guest"
STOP_OWN_HALT = "BOX: guest stopped (HLT)"
STOP_WINDOW = "BOX: guest stopped (no guest exit for %d s)" % p3e.W

IDLE_TAIL_RE = re.compile(r"^BOX-END: exits=(\d+) served=(\d+) refused=(\d+) idle-waits=(\d+) idle-ticks=(\d+)$", re.M)


def derive_bound(ds):
    """The largest d x 2, rounded up to the next 0.1 percent (never under 0.1)."""
    return max(0.1, math.ceil(round(max(ds) * 2 * 10, 9)) / 10.0)


def vacuity_ok(d, bound):
    """The disagreement is at least VACUITY_FACTOR times the bound, or the check cannot fail."""
    return d >= VACUITY_FACTOR * bound - 1e-9


BOUND = derive_bound(A0_REPEAT_D_PCT)


# ── the checkers (pure: they read text, so each can be planted) ─────────────────────────────────────
def one_shot_verdict(serial, bound=BOUND):
    """The one-shot the guest programmed came due when it said, ACROSS A HALT: g agrees with E within `bound` percent."""
    m, why = p3j0.one_shot_measure(serial)
    if m is None:
        return False, why
    if m["d_pct"] > bound:
        return False, "d = %.6f percent, over the bound %.1f (g=%d, E=%.0f)" % (m["d_pct"], bound, m["g"], m["E"])
    return True, "ok (d = %.6f percent, bound %.1f)" % (m["d_pct"], bound)


def idle_report(serial):
    """(waits, ticks) from the end report's tail, or None when the end report carries no tail (a plain box, a probe guest)."""
    m = IDLE_TAIL_RE.search(serial)
    return (int(m.group(4)), int(m.group(5))) if m else None


def idle_share(serial):
    """idle-ticks over g: the share of the guest's own cycles the box spent waiting for its timer (None when unreadable)."""
    m, _why = p3j0.one_shot_measure(serial)
    rep = idle_report(serial)
    if m is None or rep is None:
        return None
    return rep[1] / float(m["g"])


def idle_end_verdict(serial):
    """A1: the end report carries `idle-waits=<n> idle-ticks=<n>` with n above zero and the span left out of the ledger
    visible (ticks above zero), and every full row plus every counted repeat still equals `exits=` (C9-P3f's class sum)."""
    rep = idle_report(serial)
    if rep is None:
        return False, "BOX-END carries no idle-waits/idle-ticks tail"
    if rep[0] <= 0:
        return False, "idle-waits=%d, not above zero" % rep[0]
    if rep[1] <= 0:
        return False, "idle-ticks=%d: the wait's span is not visible" % rep[1]
    ok, why = p3e.a4_verdict(serial)
    if not ok:
        return False, "the class sum: " + why
    return True, "ok (idle-waits=%d idle-ticks=%d)" % rep


def separates_verdict(serial, floor=IDLE_SHARE_FLOOR):
    """The reader separates: the guest was idle for at least `floor` of its own g (a charged span leaves idle-ticks at zero)."""
    sh = idle_share(serial)
    if sh is None:
        return False, "no idle share (no readings or no end-report tail)"
    if sh < floor:
        return False, "idle-ticks are %.4f of g, under the floor %.2f" % (sh, floor)
    return True, "ok (idle-ticks are %.4f of g)" % sh


def guest_halt_verdict(serial):
    """A2: the guest's own halt (interrupts off) ended it: the stop line `BOX: guest stopped (HLT)` once, no other stop, and the
    last full row is an END row of the halt exit (reason 0x0c)."""
    if serial.count("BOX: guest stopped") != 1 or serial.count(STOP_OWN_HALT) != 1:
        return False, "the guest was not stopped by its own halt alone"
    end = [r for r in p3e.rows_of(serial) if r["verdict"] == "END"]
    if len(end) != 1 or end[0]["reason"] != 0x0C:
        return False, "no single END row of the halt exit"
    return True, "ok"


def no_wake_verdict(serial):
    """A2: a halt with interrupts on that nothing can wake ends by its own stop text, once, and the guest never read T2."""
    if serial.count("BOX: guest stopped") != 1 or serial.count("BOX: guest stopped (%s)" % STOP_NO_WAKE) != 1:
        return False, "the guest was not stopped by the no-wake text alone"
    if "IDLE-T2" in serial:
        return False, "the guest reached its report: it was woken"
    end = [r for r in p3e.rows_of(serial) if r["verdict"] == "END"]
    if len(end) != 1 or end[0]["reason"] != 0x0C:
        return False, "no single END row of the halt exit"
    return True, "ok"


def window_end_verdict(serial):
    """A3: the idle loop's bound ended it: the window rule's stop text once, the guest was never woken after its first edge."""
    if serial.count("BOX: guest stopped") != 1 or serial.count(STOP_WINDOW) != 1:
        return False, "the guest was not stopped by the window rule alone"
    if "IDLE-S: UNEXPECTED wake" in serial:
        return False, "the second halt was woken"
    if "IDLE-S: the first edge was delivered" not in serial:
        return False, "the guest never saw its first edge"
    return True, "ok"


# ── the source checks (pure: they read src/awigos/body/vmx.c with every -D plant branch removed, as the product) ───────────
def _product(text):
    return p3f.strip_comments(p3f.product_text(text))


def _between(prod, start, end):
    i = prod.find(start)
    if i < 0:
        return None
    j = prod.find(end, i)
    return prod[i:j] if j >= 0 else prod[i:]


def idle_source_verdict(text):
    """The serve in the source, as the product reads it: a halt with interrupts OFF ends the guest as `HLT` and nothing else; a halt with
    interrupts ON is counted as the IDLE class and served by lnx_idle; lnx_idle waits on the VIRTUAL clock, ends a halt nothing can wake
    by its own text, bounds itself by the window of virtual time, and leaves the span OUT of the ledger by moving the exit's start on
    by exactly that span; the three plants are declared in the source and absent from the product text."""
    for p in PLANTS:
        if ("#ifdef " + p) not in text and ("#ifndef " + p) not in text:
            return False, "the plant macro %s is not declared in the source" % p
    prod = _product(text)
    if any(p in prod for p in PLANTS):
        return False, "a plant macro appears in the product text"
    hlt = _between(prod, "case R_HLT:", "default:")
    if hlt is None:
        return False, "no R_HLT case"
    iff = hlt.find("(vx_vmread(F_GUEST_RFLAGS) & 0x200ull) == 0")
    stop = hlt.find('L->stopmsg = "HLT";')
    note = hlt.find("lnx_note(CL_IDLE")
    serve = hlt.find("lnx_idle(L)")
    skip = hlt.find("lnx_skip();")
    if min(iff, stop, note, serve, skip) < 0 or not (iff < stop < serve < note < skip):
        return False, "the R_HLT case does not read: IF off ends as HLT, then lnx_idle (an END there is the exit's one row), then the IDLE note, then lnx_skip (%r)" % ((iff, stop, serve, note, skip),)
    fn = _between(prod, "static int lnx_idle(struct lnx *L) {", "\n}\n")
    if fn is None:
        return False, "no lnx_idle"
    for need, why in (("uint64_t now = vnow(L);\n        ch0_poll(L, now);", "waits on the guest's virtual clock"),
                      ("ch0_poll(L, now);", "raises the timer's edge from the loop"),
                      ("pic_pick(L) >= 0", "wakes on any deliverable request"),
                      ("ch0_next(L, now) == 0 || (L->pic[0].imr & 1u)", "ends a halt nothing can wake"),
                      ('"HLT with interrupts on and nothing that can wake the guest"', "names it"),
                      ("tspan(now, t0) > L->tsc_hz * (uint64_t)BOX_STOP_WINDOW_S", "bounds itself by the window of virtual time"),
                      ('"no guest exit for window"', "ends by the window rule's text"),
                      ("L->idle_ticks += span;", "counts the span"),
                      ("L->t_b += span;", "leaves the span out of the ledger")):
        if need not in fn:
            return False, "lnx_idle does not %s (%r missing)" % (why, need)
    return True, "ok"


# ── the counts (A4) ───────────────────────────────────────────────────────────────────────────────
def src_body_file_count():
    return len([f for f in os.listdir(BODY_DIR) if os.path.isfile(os.path.join(BODY_DIR, f))])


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
# THE HOST-SIDE DRIVER: a fourth copy of the P3e module's own, guest-gated and lazy (nothing runs at import)
# ============================================================================================
_DRV = {}


def _driver():
    if "m" not in _DRV:
        spec = importlib.util.spec_from_file_location("_p3e_driver_for_p3j", p3e.__file__)
        m = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(m)
        m._WD = "/tmp/p3j-guest"
        _DRV["m"] = m
    return _DRV["m"]


def _require_guest():
    _driver()._require_guest()


def _tiny_module(var, n=60000):
    """The tiny measuring guest's module for one variant, built on the guest by the fixture's own recipe (build.sh then mkmod.py)."""
    d = _driver()
    key = "mod-%s-%d" % (var, n)
    if key not in _DRV:
        d._seed()
        import subprocess
        wd = d._WD
        if "img" not in _DRV:
            tar = subprocess.run(["tar", "-czf", "-", "--exclude=__pycache__", "-C", ROOT, "tests/fixtures/c9_p3j_guest"],
                                 capture_output=True, timeout=60, check=True).stdout
            r = d._ssh("mkdir -p %s/fx && tar -xzf - -C %s/fx && cd %s/fx/tests/fixtures/c9_p3j_guest && bash build.sh %s/fx/o"
                       % (wd, wd, wd, wd), timeout=300, data=tar)
            assert r.returncode == 0, "the tiny guest did not build: " + r.stdout.decode(errors="replace") + r.stderr.decode(errors="replace")
            _DRV["img"] = "%s/fx/o/idle.img" % wd
        out = "%s/fx/mod-%s-%d.img" % (wd, var, n)
        r = d._ssh("cd %s/fx/tests/fixtures/c9_p3j_guest && python3 mkmod.py %s 'var=%s n=%d' %d %s"
                   % (wd, _DRV["img"], var, n, GUEST_RAM_MIB, out), timeout=60)
        assert r.returncode == 0, "the tiny guest's module did not assemble: " + r.stdout.decode(errors="replace") + r.stderr.decode(errors="replace")
        _DRV[key] = out
    return _DRV[key]


def _keep(tag, b, fault, wait_s):
    if os.environ.get("AWIGOS_P3J_KEEP") == "1":
        os.makedirs(EVID, exist_ok=True)
        with open(os.path.join(EVID, "S-%s.txt" % tag), "w") as f:
            f.write("# boot %s: ended=%s elapsed=%.1f s (qemu launched to the box's stop or the ceiling %d s) fault=%r\n"
                    % (tag, b["ended"], b["elapsed"], wait_s, fault))
            f.write(b["serial"])


def _tiny_boot(tag, var="O", fault="", wait_s=BOOT_CEILING_S):
    d = _driver()
    out = d._build("p" + re.sub(r"\W+", "_", fault.lower()) if fault else "plain", fault)
    b = d._boot(out, [_tiny_module(var)], tag, wait_s=wait_s, end_re="BODY-HALT|BOX: FAIL|BOX: none")
    _keep(tag, b, fault, wait_s)
    return b


def _stock_boot(tag, fault="", wait_s=STOCK_WAIT_CEILING_S):
    d = _driver()
    b = d._linux_boot(tag, fault, CMDLINE_WAIT, p3e.RAM_MIB, wait_s=wait_s)
    _keep(tag, b, fault, wait_s)
    return b


def tearDownModule():
    if "m" in _DRV:
        _DRV["m"].tearDownModule()


# ── host-only: the bound is derived, the checkers are shown to RED, on the kept real serials ──────────
class TestTheBoundIsDerivedAndTheCheckCanFail(unittest.TestCase):
    def test_the_bound_follows_the_rule_and_the_plant_clears_it_by_the_factor(self):
        self.assertEqual(BOUND, 2.5)                                   # 1.212905 x 2 = 2.426 -> next 0.1
        self.assertTrue(all(d <= BOUND for d in A0_REPEAT_D_PCT))
        self.assertTrue(vacuity_ok(A0_PLANT_D_PCT, BOUND), "the plant's d is under %d x the bound" % VACUITY_FACTOR)
        self.assertFalse(vacuity_ok(BOUND * 2.9, BOUND))               # the vacuity check itself can fail

    def test_the_kept_repeat_serials_are_green_and_match_the_filed_figures(self):
        for i, want in enumerate(A0_REPEAT_D_PCT, 1):
            s = kept(KEPT_PREFIX + "r%d-serial.txt" % i)
            m, why = p3j0.one_shot_measure(s)
            self.assertIsNotNone(m, why)
            self.assertAlmostEqual(m["d_pct"], want, places=5)
            self.assertEqual(one_shot_verdict(s)[0], True)
            self.assertEqual(separates_verdict(s)[0], True)
            self.assertEqual(idle_end_verdict(s)[0], True)
        # the three further repeats taken to look at host scatter (not in the bound) are inside it as well
        for i in (4, 5, 6):
            self.assertEqual(one_shot_verdict(kept(KEPT_PREFIX + "r%d-serial.txt" % i))[0], True)

    def test_the_kept_plant_serial_is_red_by_the_factor_and_shows_no_idle_span(self):
        s = kept(KEPT_PREFIX + "rp-serial.txt")
        m, why = p3j0.one_shot_measure(s)
        self.assertIsNotNone(m, why)
        self.assertAlmostEqual(m["d_pct"], A0_PLANT_D_PCT, places=5)
        self.assertFalse(one_shot_verdict(s)[0])
        self.assertTrue(vacuity_ok(m["d_pct"], BOUND))
        self.assertEqual(idle_report(s)[1], 0)                          # the plant leaves the span in the ledger: nothing counted as excluded
        self.assertFalse(separates_verdict(s)[0])
        self.assertFalse(idle_end_verdict(s)[0])

    def test_the_checker_reds_each_missing_piece_and_a_disagreement(self):
        s = kept(KEPT_PREFIX + "r1-serial.txt")
        self.assertEqual(one_shot_verdict(s)[0], True)
        for tag in ("IDLE-N", "IDLE-T1", "IDLE-T2", "IDLE-FIRED"):
            self.assertFalse(one_shot_verdict(s.replace("GCON: %s:" % tag, "GCON: %s-:" % tag))[0], tag)
        self.assertFalse(one_shot_verdict(s.replace("BOX-TSC: measured", "BOX-TSX: measured"))[0])
        # a guest whose count is the box's rate 20 percent off disagrees (the check is a comparison, not a pass-through)
        slow = re.sub(r"(BOX-TSC: measured khz=)(\d+)", lambda m: m.group(1) + str(int(int(m.group(2)) * 1.20)), s)
        self.assertNotEqual(slow, s)
        self.assertFalse(one_shot_verdict(slow)[0])
        # and a bound is a bound: the same serial passes at the derived bound and reds at a bound under its own d
        self.assertTrue(one_shot_verdict(s, BOUND)[0])
        self.assertFalse(one_shot_verdict(s, 0.5)[0])                   # r1's own d is 0.64 percent

    def test_the_idle_share_check_reds_a_guest_that_was_not_idle(self):
        s = kept(KEPT_PREFIX + "r2-serial.txt")
        self.assertEqual(separates_verdict(s)[0], True)
        tail = IDLE_TAIL_RE.search(s)
        self.assertIsNotNone(tail)
        small = s.replace(tail.group(0), tail.group(0).replace("idle-ticks=%s" % tail.group(5), "idle-ticks=%d" % (int(tail.group(5)) // 100)))
        self.assertFalse(separates_verdict(small)[0])
        self.assertFalse(separates_verdict(s.replace(" idle-ticks=%s" % tail.group(5), ""))[0])      # no tail at all


class TestTheEndReportAndTheClassTableAreReadByTheOldModulesStillAndCanRed(unittest.TestCase):
    """A0 (iv): the re-points in the P3e module (ADDED_CLASSES, _GOOD_TABLE, END_RE, row_class) each keep their property and each still reds."""

    def test_a_serial_without_the_tail_still_matches_the_end_pattern_and_a_malformed_tail_does_not(self):
        plain = "BOX-END: exits=10 served=8 refused=2\n"
        m = p3e.END_RE.search(plain)
        self.assertIsNotNone(m)
        self.assertEqual((m.group(1), m.group(2), m.group(3), m.group(4), m.group(5)), ("10", "8", "2", None, None))
        tail = "BOX-END: exits=10 served=8 refused=2 idle-waits=3 idle-ticks=99\n"
        m = p3e.END_RE.search(tail)
        self.assertEqual((m.group(1), m.group(4), m.group(5)), ("10", "3", "99"))
        for bad in ("BOX-END: exits=10 served=8 refused=2 idle-waits=3\n", "BOX-END: exits=10 served=8 refused=2 idle-waits=x idle-ticks=99\n",
                    "BOX-END: exits=10 served=8 refused=2 idle-ticks=99 idle-waits=3\n", "BOX-END: exits=10 served=8 refused=2 idle-waits=3 idle-ticks=99 x\n"):
            self.assertIsNone(p3e.END_RE.search(bad), bad)

    def test_the_old_modules_readers_accept_the_units_real_end_report(self):
        for name in ("cons1", "r1", "xU"):
            s = kept(KEPT_PREFIX + name + "-serial.txt")
            self.assertEqual(p3e.a4_verdict(s)[0], True, name)
            self.assertEqual(p3f.refused_reconcile(s)[0], True, name)

    def test_the_class_sum_still_reds_a_wrong_count_and_a_dropped_class(self):
        s = kept(KEPT_PREFIX + "cons1-serial.txt")
        self.assertEqual(p3e.a4_verdict(s)[0], True)
        end = IDLE_TAIL_RE.search(s)
        self.assertIsNotNone(end)
        wrong = s.replace(end.group(0), end.group(0).replace("exits=%s " % end.group(1), "exits=%d " % (int(end.group(1)) + 1), 1))
        self.assertFalse(p3e.a4_verdict(wrong)[0])
        cls = [ln for ln in s.split("\n") if ln.startswith("BOX-CLASS: IDLE ")]
        self.assertEqual(len(cls), 1)
        self.assertFalse(p3e.a4_verdict(s.replace(cls[0] + "\n", ""))[0])             # the idle exits are no longer counted
        self.assertFalse(idle_end_verdict(s.replace(" idle-waits=%s" % end.group(4), " idle-waits=0"))[0])

    def test_idle_is_a_declared_cpu_class_and_the_comparison_can_still_fail(self):
        table = p3e.table_from_source(_read(VMX_C))
        self.assertEqual(table["IDLE"], "cpu")
        self.assertEqual(sorted(set(table)), sorted(p3e._GOOD_TABLE), "the P3e module's own good table drifted from the source")
        self.assertIn("IDLE", p3e.ADDED_CLASSES)
        with open(os.path.join(p3e.SPIKE, "Q4-value-or-device.txt"), encoding="utf-8") as f:
            q4 = p3e.q4_classes(f.read())
        self.assertEqual(p3e.a1_verdict(table, q4), (True, "ok"))
        self.assertFalse(p3e.a1_verdict(dict(table, IDLE="device"), q4)[0])           # of another kind
        self.assertFalse(p3e.a1_verdict({k: v for k, v in table.items() if k != "IDLE"}, q4)[0])   # a named addition missing
        self.assertFalse(p3e.a1_verdict(dict(table, IDLE2="cpu"), q4)[0])             # a class neither Q4's nor named
        # the box's own printed set follows the table in the source (the kept stock-kernel serial prints IDLE with its kind)
        s = kept(KEPT_PREFIX + "cons1-serial.txt")
        # RE-POINTED BY C9-P3k: the kept serial predates it, and C9-P3k made the PCI class a `device` (it was `refused` while no bus stood behind it):
        # the printed set of this kept serial equals the source table with that one class at the kind it then had
        self.assertEqual(table["PCI"], "device")
        then = dict(table, PCI="refused")
        self.assertEqual(p3e.set_lines_verdict(s, then), (True, "ok"))
        self.assertFalse(p3e.set_lines_verdict(s, table)[0])                              # against today's kind it reds, as it must
        self.assertFalse(p3e.set_lines_verdict(s.replace("class=IDLE kind=cpu", "class=IDLE kind=device"), then)[0])

    def test_a_served_halt_row_is_the_idle_class_and_the_stop_row_is_not(self):
        served = dict(reason=0x0C, verdict="SERVED", addr=0, dir="NONE", size=0, value=1, seq=2)
        end = dict(served, verdict="END")
        self.assertEqual(p3e.row_class(served), "IDLE")
        self.assertIsNone(p3e.row_class(end))
        self.assertEqual(p3e.row_class(dict(served, reason=0x0A)), "CPUID")             # the other classes are not disturbed
        self.assertEqual(p3e.row_class(dict(served, reason=0x1E, addr=0x3F8)), "UART")


# ── host-only: the end texts of the kept variant serials, shown to RED beside their green controls ────
class TestTheEndingsOfTheKeptVariantsAndTheirControls(unittest.TestCase):
    def test_the_own_halt_and_the_no_wake_texts_are_told_apart(self):
        o, u, m = (kept(KEPT_PREFIX + n + "-serial.txt") for n in ("r1", "xU", "xM"))
        self.assertEqual(guest_halt_verdict(o)[0], True)
        self.assertFalse(no_wake_verdict(o)[0])
        for s in (u, m):
            self.assertEqual(no_wake_verdict(s)[0], True)
            self.assertFalse(guest_halt_verdict(s)[0])
        # one changed word of the stop text, a second stop line, a missing END row
        self.assertFalse(no_wake_verdict(u.replace("nothing that can wake", "nothing that can wak"))[0])
        self.assertFalse(no_wake_verdict(u + "BOX: guest stopped (HLT)\n")[0])
        self.assertFalse(no_wake_verdict(re.sub(r"^BOX-ROW:.*verdict=END.*\n", "", u, flags=re.M))[0])
        self.assertFalse(guest_halt_verdict(o.replace(STOP_OWN_HALT, "BOX: guest stopped (HLTX)"))[0])
        self.assertFalse(guest_halt_verdict(o + STOP_OWN_HALT + "\n")[0])

    def test_the_window_ending_is_told_from_the_others(self):
        s = kept(KEPT_PREFIX + "xS-serial.txt")
        self.assertEqual(window_end_verdict(s)[0], True)
        self.assertFalse(window_end_verdict(s.replace(STOP_WINDOW, "BOX: guest stopped (HLT)"))[0])
        self.assertFalse(window_end_verdict(s.replace("IDLE-S: the first edge was delivered", "IDLE-S: UNEXPECTED wake"))[0])
        self.assertFalse(window_end_verdict(s.replace("BOX: guest stopped (no guest exit for %d s)" % p3e.W, "BOX: guest stopped (no guest exit for %d s)" % (p3e.W + 10)))[0])
        self.assertFalse(window_end_verdict(kept(KEPT_PREFIX + "r1-serial.txt"))[0])

    def test_the_stock_kernels_wait_boot_has_the_first_light_ending_and_prints_the_idle_line(self):
        s = kept(KEPT_PREFIX + "cons1-serial.txt")
        self.assertEqual(p3f.a3_verdict(s), (True, "ok"))                                # the P3f A3 shape, unedited
        self.assertEqual(idle_end_verdict(s)[0], True)
        self.assertGreater(idle_report(s)[0], 100)                                       # a stock kernel idles many times in a sleep
        self.assertEqual(len(re.findall(r"^GCON: TSC[12]: [0-9a-f]{16}$", s, re.M)), 2)
        self.assertFalse(p3f.a3_verdict(s.replace("reboot: System halted", "reboot: System haltxd"))[0])


# ── host-only: the source serve ─────────────────────────────────────────────────────────────────────
class TestTheSourceServesIdleOnlyWithInterruptsOnAndLeavesTheSpanOutOfTheLedger(unittest.TestCase):
    def test_the_serve_reads_as_planned(self):
        self.assertEqual(idle_source_verdict(_read(VMX_C)), (True, "ok"))

    def test_each_part_of_the_serve_is_a_red_when_removed_on_a_clone(self):
        """Rule 15: each stub is an edit of the same kind, one line of vmx.c, written to a clone in a temp folder."""
        text = _read(VMX_C)
        edits = (("the interrupt-flag test", "(vx_vmread(F_GUEST_RFLAGS) & 0x200ull) == 0) {  ", "(vx_vmread(F_GUEST_RFLAGS) & 0x200ull) != 0) {  "),
                 ("the ledger exclusion", "L->t_b += span;", "(void)span;"),
                 ("the span counter", "L->idle_ticks += span;", "(void)span;"),
                 ("the bound", "tspan(now, t0) > L->tsc_hz * (uint64_t)BOX_STOP_WINDOW_S", "0"),
                 ("the no-wake test", "ch0_next(L, now) == 0 || (L->pic[0].imr & 1u)", "0"),
                 ("the virtual clock", "uint64_t now = vnow(L);\n        ch0_poll(L, now);", "uint64_t now = vx_rdtsc();\n        ch0_poll(L, now);"),
                 ("the idle note", "lnx_note(CL_IDLE", "lnx_note(CL_TICK"),
                 ("the step past the halt", "        lnx_skip();\n        return 0;\n    default:", "        return 0;\n    default:"))
        # the order: an END from the idle serve is the exit's ONE row, so the served note comes AFTER it (a note before it counts the exit twice)
        m = re.search(r"^( *if \(lnx_idle\(L\)\) \{ return 1; \}[^\n]*\n)( *L->nidle\+\+;\n)( *lnx_note\(CL_IDLE[^\n]*\n)", text, re.M)
        self.assertIsNotNone(m)
        edits += (("the exit counted twice", m.group(0), m.group(2) + m.group(3) + m.group(1)),)
        for what, old, new in edits:
            self.assertEqual(text.count(old), 1, what)
            with tempfile.TemporaryDirectory() as td:
                clone = os.path.join(td, "vmx.c")
                with open(clone, "w", encoding="utf-8") as f:
                    f.write(text.replace(old, new))
                ok, why = idle_source_verdict(_read(clone))
            self.assertFalse(ok, "%s: the source check did not red on the clone" % what)

    def test_the_plants_are_declared_beside_their_controls_and_a_leak_into_the_product_is_a_red(self):
        text = _read(VMX_C)
        for p in PLANTS:
            self.assertFalse(idle_source_verdict(text.replace(p, "PLANT_BOX_SOMETHING_ELSE"))[0], p)
        self.assertFalse(idle_source_verdict(text.replace("#ifndef %s" % PLANT_CHARGED, "#ifdef %s" % PLANT_CHARGED))[0])
        self.assertFalse(idle_source_verdict(text.replace("#ifndef %s" % PLANT_UNBOUNDED, "#ifdef %s" % PLANT_UNBOUNDED))[0])
        self.assertFalse(idle_source_verdict(text.replace("#ifndef %s" % PLANT_IGNORES_IF, "#ifdef %s" % PLANT_IGNORES_IF))[0])

    def test_the_init_has_one_wait_option_and_the_spin_still_wins_when_both_are_given(self):
        text = _read(INIT_C)
        self.assertIn('"p3j_wait="', text)
        self.assertIn('"p3f_loop="', text)
        self.assertEqual(len(re.findall(r"sys5\(35,", text)), 1)                          # one nanosleep, in the wait branch
        self.assertIn("if (!loop)", text)                                                # p3f_loop wins when both are given
        ok, why = p3f.init_order_verdict(text)
        self.assertTrue(ok, why)


class TestTheCountsAndNothingElseMoves(unittest.TestCase):

    def test_the_stop_window_and_the_heartbeat_are_the_ones_the_unit_found(self):
        text = _product(_read(VMX_C))
        self.assertIn("#define BOX_STOP_WINDOW_S  20u", _read(VMX_C))
        self.assertEqual(len(re.findall(r'L->stopmsg = "no guest exit for window";', text)), 2)    # on_tick's own, and the idle loop's bound
        self.assertEqual(len(re.findall(r"static int on_tick\(struct lnx \*L\)", text)), 1)


# ── guest-driven: the tiny guest on the unit's build ────────────────────────────────────────────────
class TestA1TheTinyGuestWaitsAndTheWaitIsGuestTime(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        _require_guest()
        cls.boot = _tiny_boot("u-one-shot")
        cls.serial = cls.boot["serial"]

    def test_a1_g_agrees_with_e_within_the_derived_bound(self):
        ok, why = one_shot_verdict(self.serial)
        m, _ = p3j0.one_shot_measure(self.serial)
        sys.stderr.write("\nA1 verdict: %s; measure %r; idle %r; elapsed %.1f s (ceiling %d s)\n"
                         % (why, m, idle_report(self.serial), self.boot["elapsed"], BOOT_CEILING_S))
        self.assertTrue(ok, "%s\n%s" % (why, self.serial[-2500:]))
        self.assertEqual(self.boot["ended"], "marker")
        self.assertLess(self.boot["elapsed"], BOOT_CEILING_S)

    def test_a1_the_guest_was_idle_for_nearly_all_of_g_so_the_reader_can_tell_a_charged_wait_from_an_excluded_one(self):
        ok, why = separates_verdict(self.serial)
        self.assertTrue(ok, why)

    def test_a1_the_end_report_counts_the_wait_and_the_class_sum_holds(self):
        ok, why = idle_end_verdict(self.serial)
        self.assertTrue(ok, "%s\n%s" % (why, self.serial[-2500:]))
        self.assertEqual(idle_report(self.serial)[0], 1)                                  # one halt with interrupts on, served once
        self.assertEqual(guest_halt_verdict(self.serial)[0], True)                        # then the guest's own cli; hlt ends it


class TestA3ThePlantLeavingTheSpanInTheLedgerIsRedOnTheTinyGuest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        _require_guest()

    def test_a3_plant_idle_charged_falls_far_under_e_past_the_vacuity_margin(self):
        b = _tiny_boot("p-charged", "O", PLANT_CHARGED)
        s = b["serial"]
        m, why = p3j0.one_shot_measure(s)
        ok, vwhy = one_shot_verdict(s)
        self.assertFalse(ok, "the plant passed the check: the check cannot fail")
        if m is None:
            sys.stderr.write("\nA3 PLANT %s: the guest never reached T2 (%s); elapsed %.1f s, ended by %s\n" % (PLANT_CHARGED, why, b["elapsed"], b["ended"]))
        else:
            sys.stderr.write("\nA3 PLANT %s: d = %.6f percent (bound %.1f, x%.1f); %s; idle %r; elapsed %.1f s\n"
                             % (PLANT_CHARGED, m["d_pct"], BOUND, m["d_pct"] / BOUND, vwhy, idle_report(s), b["elapsed"]))
            self.assertTrue(vacuity_ok(m["d_pct"], BOUND), "the plant is under %d x the bound: the check would be empty" % VACUITY_FACTOR)
            self.assertEqual(idle_report(s)[1], 0)                                        # the span was left in the ledger: nothing excluded
            self.assertFalse(separates_verdict(s)[0])
        self.assertLess(b["elapsed"], BOOT_CEILING_S)


class TestA2AHaltNothingCanWakeEndsByItsOwnText(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        _require_guest()

    def test_a2_the_timer_never_loaded(self):
        b = _tiny_boot("a2-unloaded", "U")
        ok, why = no_wake_verdict(b["serial"])
        sys.stderr.write("\nA2 var=U (channel not loaded): %s; elapsed %.1f s\n" % (why, b["elapsed"]))
        self.assertTrue(ok, "%s\n%s" % (why, b["serial"][-2000:]))
        self.assertLess(b["elapsed"], BOOT_CEILING_S)
        self.assertEqual(idle_report(b["serial"])[0], 0)                                  # the halt ended the guest: it was not served as a wait
        self.assertEqual(p3e.a4_verdict(b["serial"])[0], True, "the exit is counted once")

    def test_a2_the_line_masked(self):
        b = _tiny_boot("a2-masked", "M")
        ok, why = no_wake_verdict(b["serial"])
        sys.stderr.write("\nA2 var=M (line 0 masked): %s; elapsed %.1f s\n" % (why, b["elapsed"]))
        self.assertTrue(ok, "%s\n%s" % (why, b["serial"][-2000:]))
        self.assertLess(b["elapsed"], BOOT_CEILING_S)

    def test_a2_plant_ignores_if_serves_the_guests_own_halt_as_idle_and_reds_it(self):
        b = _tiny_boot("p-ignores-if", "O", PLANT_IGNORES_IF)
        s = b["serial"]
        sys.stderr.write("\nA2 PLANT %s on the tiny guest: own-halt verdict %r; no-wake verdict %r; elapsed %.1f s\n"
                         % (PLANT_IGNORES_IF, guest_halt_verdict(s), no_wake_verdict(s)[1], b["elapsed"]))
        self.assertFalse(guest_halt_verdict(s)[0], "the plant left the guest's own halt as the end")
        self.assertIn("IDLE-T2", s)                                                       # the green control: the guest did its work, only the end moved
        self.assertTrue(guest_halt_verdict(_tiny_boot("u-one-shot")["serial"])[0])        # the control build's ending is the guest's own halt


class TestA3TheIdleLoopIsBounded(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        _require_guest()

    def test_a3_a_halt_with_nothing_deliverable_ends_by_the_window_of_virtual_time(self):
        b = _tiny_boot("a3-window", "S", wait_s=WINDOW_BOOT_CEILING_S)
        ok, why = window_end_verdict(b["serial"])
        sys.stderr.write("\nA3 var=S (periodic timer, line never ended): %s; idle %r; elapsed %.1f s (ceiling %d s)\n"
                         % (why, idle_report(b["serial"]), b["elapsed"], WINDOW_BOOT_CEILING_S))
        self.assertTrue(ok, "%s\n%s" % (why, b["serial"][-2000:]))
        self.assertEqual(b["ended"], "marker")
        self.assertLess(b["elapsed"], WINDOW_BOOT_CEILING_S)

    def test_a3_plant_idle_unbounded_is_ended_only_by_the_drivers_ceiling(self):
        b = _tiny_boot("p-unbounded", "S", PLANT_UNBOUNDED, wait_s=WINDOW_BOOT_CEILING_S)
        s = b["serial"]
        ok, why = window_end_verdict(s)
        sys.stderr.write("\nA3 PLANT %s: %s; ended by %s at %.1f s\n" % (PLANT_UNBOUNDED, why, b["ended"], b["elapsed"]))
        self.assertFalse(ok, "the unbounded plant was ended by the window rule")
        self.assertEqual(b["ended"], "ceiling")
        self.assertNotIn("BOX: guest stopped", s)


# ── guest-driven: the stock kernel with a sleep (A1's consistency line) and the first-light ending (A2) ──
class TestA1TheStockKernelSleepsAndTheBoxServesIt(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        _require_guest()
        cls.boot = _stock_boot("s-wait")
        cls.serial = cls.boot["serial"]

    def test_a1_the_sleep_completes_both_readings_appear_and_the_ending_is_the_first_light_shape(self):
        s = self.serial
        rd, st = p3f.readings_of(s), p3f.stamps_of(s)
        self.assertIn(1, rd)
        self.assertIn(2, rd)
        g = rd[2] - rd[1]
        h_minus_l = None
        if 3 in st and 4 in st:
            h_minus_l = (st[4]["tsc"] - st[3]["tsc"]) - (st[4]["ledger"] - st[3]["ledger"])
        sys.stderr.write("\nA1 CONSISTENCY LINE (printed, never checked): sleep %d ms; g = %d; H - L = %r; idle %r; elapsed %.1f s (ceiling %d s)\n"
                         % (WAIT_MS, g, h_minus_l, idle_report(s), self.boot["elapsed"], STOCK_WAIT_CEILING_S))
        self.assertGreater(g, 0)
        ok, why = p3f.a3_verdict(s)
        self.assertTrue(ok, "%s\n%s" % (why, s[-3000:]))
        self.assertEqual(self.boot["ended"], "marker")
        self.assertLess(self.boot["elapsed"], STOCK_WAIT_CEILING_S)

    def test_a1_the_end_report_counts_the_waits_and_the_class_sum_holds(self):
        ok, why = idle_end_verdict(self.serial)
        self.assertTrue(ok, "%s\n%s" % (why, self.serial[-3000:]))
        for fn in (p3e.a4_verdict, p3e.frames_lnx_verdict, p3f.refused_reconcile, p3f.injection_verdict):
            ok, why = fn(self.serial)
            self.assertTrue(ok, "%s: %s\n%s" % (fn.__name__, why, self.serial[-2500:]))

    def test_a1_the_set_the_box_printed_is_the_table_in_the_source(self):
        ok, why = p3e.set_lines_verdict(self.serial, p3e.table_from_source(_read(VMX_C)))
        self.assertTrue(ok, "%s\n%s" % (why, self.serial[:3000]))


class TestA2ThePlantThatServesEveryHaltNeverEndsTheStockKernel(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        _require_guest()

    def test_a2_plant_ignores_if_reds_the_first_light_ending(self):
        full = _stock_boot("s-wait")                                  # the control build's full run: the ending the plant must lose
        self.assertTrue(p3f.a3_verdict(full["serial"])[0])
        ceiling = p3e.derive_ceiling(full["elapsed"])                 # the last FULL measured run x 2, next 100 s (archi :6236), as P3e's a3f
        b = _stock_boot("p-ignores-if-stock", PLANT_IGNORES_IF, wait_s=ceiling)
        s = b["serial"]
        ok, why = p3f.a3_verdict(s)
        sys.stderr.write("\nA2 PLANT %s on the stock kernel: first light %s; ended by %s at %.1f s (ceiling %d s = the control's %.1f s x 2, next 100)\n"
                         % (PLANT_IGNORES_IF, why, b["ended"], b["elapsed"], ceiling, full["elapsed"]))
        self.assertFalse(ok)
        self.assertNotIn(STOP_OWN_HALT, s)                            # the guest never ends by `HLT`
        self.assertIn("reboot: System halted", s)                     # the kernel reached its own halt; only the box's end of it is gone
        # what the plant did instead (measured at the first run): the kernel's shutdown had stopped its timer, so the served halt found nothing
        # that could wake the guest and ended it by THAT text; were the timer still running it would have run on to the driver's ceiling
        self.assertTrue(b["ended"] == "ceiling" or ("BOX: guest stopped (%s)" % STOP_NO_WAKE) in s,
                        "the plant ended neither by the ceiling nor by the no-wake text: ended %r" % b["ended"])


if __name__ == "__main__":
    unittest.main()
