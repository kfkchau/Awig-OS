# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: test · OS-architecture vocabulary (a
# freestanding kernel body serving its syscalls; a timed futex wait reads a caller-named deadline, and a
# thread-creation call reads a caller-named argument struct; each out-of-range pointer is answered the way the
# system-call contract answers it, as in the seL4/gVisor/Fuchsia and osdev literature). NON-GOAL: no offensive
# capability; this battery asserts that a bad deadline pointer FAILS the wait with -EFAULT and that a null
# clone3 argument pointer is REFUSED before anything is read, while every in-range call is served as before.
# The body-side check asks the same predicate the site consults and drives a site only after that predicate
# has refused, with a null futex word so the drive can never block. Validated by building/reading a real booted
# body, never by attack (governance-work-method). Every kernel touch is the guest's nested qemu (L11 / EP-00
# rule 9 / §A21). Full declaration: SCOPE-STATEMENT.md.
"""F01C — A BAD FUTEX DEADLINE FAILS, A NULL CLONE3 ARGUMENT IS NOT READ
(planning/exec/F01C-FUTEX-DEADLINE-AND-CLONE3-NULL.md; F01B builder raises R3 + R4; mgr :4949).

Before F01C a FUTEX_WAIT_BITSET whose non-null deadline pointer failed the span check simply did not read the
deadline, so the wait blocked with NO deadline (Linux answers -EFAULT); and SYS_clone3 with a0 == 0 passed the
flags-word span check (a span at 0 is below the boundary) and read the flags word AT ADDRESS 0 before
sched_clone3's own null refusal.

  A1  TestA1DeadlineSource / TestCleanBoot / TestPlantUntimed
      sched_deadline_faults(cmd, timeout_ptr) is the one predicate: a NON-NULL bitset deadline whose 16-byte
      span fails sched_span_ok faults. sched_futex consults it FIRST in the wait branch and answers -EFAULT
      (-14) before the futex word is read, before any wait state is set, before the block. A null deadline
      still means "no deadline"; an in-range deadline is still read into a timed wait (the read branch is
      unchanged). The body check (sched_deadline_selfcheck) asks the predicate the crossing / null / in-range
      cases, then, only after it refused, drives sched_futex with a crossing deadline and a NULL futex word:
      -EFAULT proves the answer comes before the word check (the word check would answer -EAGAIN) and before
      the block. PLANT_F01C_UNTIMED restores the fall-through -> CHECK F01C-DEADLINE reds, and only it.
      Under F01B's PLANT_SPAN_SCHED_START_ONLY the same line reds too: it stands on the site's own predicate.
  A2  TestA2Clone3Source / TestCleanBoot / TestPlantClone3Null
      serve_clone3_args_present(a0) guards SYS_clone3 after F01B's span guard and before the flags word is
      read; a0 == 0 answers the site's existing -EAGAIN. The body check asks the guard (never dereferences).
      PLANT_F01C_CLONE3_NULL removes the guard -> CHECK F01C-CLONE3-NULL reds, and only it.
  A3  (the builder's ledger) test_f01 20 OK, test_f01b 30 OK, the thread/futex body modules OK serially; here:
      F01's and F01B's lines keep passing under both F01C plants, and the founding facts do not move.

Boot rows build and boot in the NESTED guest and skip when the pinned guest is not reachable over SSH; the
source rows run in main. One nested qemu at a time (a boot refuses to start while another runs).
"""

import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, os.pardir))
SRC = os.path.join(ROOT, "src")
BODY = os.path.join(SRC, "awigos", "body")
SERVE_C = os.path.join(BODY, "serve.c")
ENCL_C = os.path.join(BODY, "enclosure.c")
PACK = os.path.join(SRC, "awigos", "founding", "founding-pack.json")
sys.path.insert(0, SRC)

_FUTEX_HEAD = "uint64_t sched_futex(uint64_t uaddr, uint64_t op, uint64_t val, uint64_t timeout_ptr) {"
_PRED_HEAD = "static inline int sched_deadline_faults(uint32_t cmd, uint64_t timeout_ptr) {"
_CHK_HEAD = "int sched_deadline_selfcheck(void) {"
_NULL_HEAD = "static inline int serve_clone3_args_present(uint64_t args) {"
_SERVE_CHK_HEAD = "static void serve_f01c_selfcheck(void) {"


def _read(path):
    with open(path, encoding="utf-8") as f:
        return f.read()


def _func(src, head):
    """The text of the C function whose definition starts with `head`, up to the next top-level close."""
    body = src[src.index(head):]
    return body[:body.index("\n}\n") + 3]


def _branches(fn_text):
    """(plant branch, clean branch) of a predicate written `#if defined(PLANT_…) … #else … #endif`."""
    head, rest = fn_text.split("#else", 1)
    return head, rest.split("#endif", 1)[0]


def _clean_futex(src):
    """sched_futex's clean branch (the part after its PLANT_FUTEX_NO_QUEUE #else)."""
    fx = _func(src, _FUTEX_HEAD)
    return fx[fx.index("#else"):]


def _clone3_case(src):
    case = src[src.index("    case SYS_clone3: {"):]
    return case[:case.index("    case SYS_madvise:")]


# ── A1: the deadline (source; main, no guest) ─────────────────────────────────────────────────────────
class TestA1DeadlineSource(unittest.TestCase):
    def test_the_predicate_faults_only_a_non_null_crossing_bitset_deadline(self):
        pred = _func(_read(ENCL_C), _PRED_HEAD)
        plant, clean = _branches(pred)
        self.assertIn("#if defined(PLANT_F01C_UNTIMED)", plant, "the plant lives in the predicate")
        self.assertIn("return 0;", plant, "the plant: nothing faults, the pre-F01C fall-through")
        self.assertIn("return cmd == FUTEX_WAIT_BITSET_C && timeout_ptr != 0\n"
                      "        && !sched_span_ok(timeout_ptr, SCHED_DEADLINE_BYTES);", clean,
                      "a non-null bitset deadline whose span fails the SITE's predicate (sched_span_ok)")

    def test_the_wait_answers_efault_before_the_word_the_wait_state_and_the_block(self):
        enc = _read(ENCL_C)
        self.assertIn("#define SCHED_EFAULT      14u", enc)
        fx = _clean_futex(enc)
        guard = "if (sched_deadline_faults(cmd, timeout_ptr)) {"
        self.assertIn(guard, fx)
        at = fx.index(guard)
        block = fx[at:fx.index("}", at) + 1]
        self.assertIn("return (uint64_t)(-(int64_t)SCHED_EFAULT);", block, "-EFAULT (-14)")
        self.assertGreater(at, fx.index("if (cmd == FUTEX_WAIT_C || cmd == FUTEX_WAIT_BITSET_C) {"),
                           "inside the wait branch (a wake never reads a deadline)")
        for later in ("if (uaddr == 0 || !sched_span_ok(uaddr, SCHED_FUTEX_WORD_BYTES)) {",
                      "*(volatile uint32_t *)(uintptr_t)uaddr",
                      "g_cur->wait_uaddr = uaddr;",
                      "volatile uint64_t *ts = (volatile uint64_t *)(uintptr_t)timeout_ptr;",
                      "g_cur->state = T_BLOCKED;",
                      "sched_block();"):
            self.assertLess(at, fx.index(later), "the fault is answered before: %s" % later)

    def test_the_null_meaning_and_the_timed_read_are_unchanged(self):
        fx = _clean_futex(_read(ENCL_C))
        # the read branch is F01B's, byte for byte: a null pointer skips it (no deadline); an in-range one is read
        self.assertIn("if (cmd == FUTEX_WAIT_BITSET_C && timeout_ptr && sched_span_ok(timeout_ptr, "
                      "SCHED_DEADLINE_BYTES)) {", fx)
        self.assertIn("g_cur->wait_deadline = ts[0] * 1000000000ull + ts[1];", fx)
        self.assertIn("g_cur->wait_has_deadline = 1;", fx)
        self.assertIn("g_cur->wait_uaddr = uaddr; g_cur->wait_has_deadline = 0; g_cur->wake_result = 0;", fx)

    def test_control_a_guard_moved_after_the_block_is_seen(self):
        enc = _read(ENCL_C)
        fx = _clean_futex(enc)
        guard = "        if (sched_deadline_faults(cmd, timeout_ptr)) {"
        g_at = fx.index(guard)
        g_txt = fx[g_at:fx.index("}\n", g_at) + 2]
        moved = fx.replace(g_txt, "").replace("        sched_block();\n", "        sched_block();\n" + g_txt)
        self.assertNotEqual(moved, fx, "the control really moved the guard")
        self.assertGreater(moved.index("if (sched_deadline_faults("), moved.index("sched_block();"),
                           "the ordering check can fail")

    def test_the_body_check_drives_the_wait_only_after_the_predicate_refused_with_a_null_word(self):
        chk = _func(_read(ENCL_C), _CHK_HEAD)
        self.assertIn("if (good) {", chk)
        self.assertLess(chk.index("if (good) {"), chk.index("sched_futex("))
        self.assertEqual(chk.count("sched_futex("), 1)
        self.assertIn("sched_futex(0ull, FUTEX_WAIT_BITSET_C, 0ull, cross)", chk,
                      "a NULL futex word: the drive can never read a word or block, even if the fault moved")
        self.assertIn("!= (uint64_t)(-(int64_t)SCHED_EFAULT)", chk)
        for case in ("SCHED_CANON_LIMIT - SCHED_DEADLINE_BYTES + 1ull",   # the END crosses
                     "sched_deadline_faults(FUTEX_WAIT_BITSET_C, SCHED_CANON_LIMIT)",   # START at the boundary
                     "~0ull - 7ull",                                      # far above; the end wraps
                     "sched_deadline_faults(FUTEX_WAIT_BITSET_C, 0ull)",  # null: no deadline
                     "SCHED_CANON_LIMIT - SCHED_DEADLINE_BYTES)",         # ends exactly AT it: read
                     "0x30000000ull"):                                    # an ordinary low deadline: read
            self.assertIn(case, chk)

    def test_f01bs_scheduler_proof_is_untouched(self):
        # F01B's proof asserts the futex sites through its predicate alone; F01C's drive lives in its own check.
        chk = _func(_read(ENCL_C), "int sched_span_selfcheck(void) {")
        self.assertNotIn("sched_futex(", chk)
        self.assertNotIn("sched_deadline_faults", chk)


# ── A2: the null clone3 argument (source) ──────────────────────────────────────────────────────────────
class TestA2Clone3Source(unittest.TestCase):
    def test_the_guard_is_the_null_test_and_carries_the_plant(self):
        plant, clean = _branches(_func(_read(SERVE_C), _NULL_HEAD))
        self.assertIn("#if defined(PLANT_F01C_CLONE3_NULL)", plant)
        self.assertIn("return 1;", plant, "the plant: no null guard, the pre-F01C site")
        self.assertIn("return args != 0;", clean)

    def test_a_null_a0_is_refused_eagain_before_the_flags_word_is_read(self):
        case = _clone3_case(_read(SERVE_C))
        guard = "if (!serve_clone3_args_present(a0)) {"
        self.assertIn(guard, case)
        at = case.index(guard)
        refusal = case[at:case.index("break;", at) + 6]
        self.assertIn("ans = (uint64_t)(-11);", refusal, "-EAGAIN: the answer sched_clone3 gives a null pointer")
        self.assertIn("arg = 0;", refusal)
        self.assertLess(at, case.index("*(volatile uint64_t *)(uintptr_t)a0"), "refused before the read")
        self.assertLess(at, case.index("sched_clone3(a0"), "refused before sched_clone3 is reached")
        # F01B's span guard stays first and unchanged (test_f01b slices its refusal to the FIRST break)
        self.assertLess(case.index("if (!serve_clone3_span_ok(a0)) {"), at)
        self.assertEqual(case.index("break;"),
                         case.index("break;", case.index("if (!serve_clone3_span_ok(a0)) {")))

    def test_sched_clone3s_own_null_refusal_is_the_same_answer(self):
        clone = _func(_read(ENCL_C),
                      "uint64_t sched_clone3(uint64_t cl_args_ptr, uint64_t ret_rip, uint64_t func, uint64_t arg) {")
        self.assertIn("if (cl_args_ptr == 0 || !sched_span_ok(cl_args_ptr, SCHED_CLONE_ARGS_BYTES)) {", clone)
        self.assertIn("return (uint64_t)(-(int64_t)SCHED_EAGAIN);", clone)
        self.assertIn("#define SCHED_EAGAIN      11u", _read(ENCL_C))

    def test_control_a_removed_guard_is_seen(self):
        src = _read(SERVE_C)
        case = _clone3_case(src)
        at = case.index("        if (!serve_clone3_args_present(a0)) {")
        gone = case[:at] + case[case.index("break;", at) + len("break;\n        }\n"):]
        self.assertNotIn("serve_clone3_args_present(a0)", gone, "the control really removed the guard")

    def test_the_body_check_asks_the_guard_and_never_dereferences(self):
        chk = _func(_read(SERVE_C), _SERVE_CHK_HEAD)
        self.assertIn("serve_clone3_args_present(0ull)", chk)
        self.assertIn("serve_clone3_args_present(0x30000000ull)", chk)
        self.assertIn("serve_clone3_args_present(CANON_LIMIT - SPAN_CLONE3_FLAGS_BYTES)", chk)
        self.assertNotIn("*(volatile", chk)
        for call in ("serve_request(", "sched_clone3("):
            self.assertNotIn(call, chk)
        self.assertIn("sched_deadline_selfcheck()", chk)
        self.assertIn("serve_f01c_selfcheck();", _func(_read(SERVE_C), "int serve_ns_selfcheck(void) {"))
        self.assertIn("int sched_deadline_selfcheck(void);", _read(SERVE_C),
                      "serve.c declares the scheduler check with the definition's exact signature")


# ── the nested-guest boots (isolated scratch; one nested qemu at a time) ─────────────────────────────────
_KEY = "<HOME><KEYPATH>"
_SSH = ["<SSH-INVOCATION>", "-i", _KEY, "-o", "StrictHostKeyChecking=no", "-o", "ConnectTimeout=10",
        "-o", "BatchMode=yes", "-o", "UserKnownHostsFile=/dev/null", "-o", "LogLevel=ERROR", "<GUEST>"]
_WD = "/tmp/f01c-accept"
_TESTS_DIR = os.path.dirname(os.path.abspath(__file__))   # tests/: the shared body-boot guard
if _TESTS_DIR not in sys.path:
    sys.path.append(_TESTS_DIR)
import body_boot_guard as _bbg  # noqa: E402  one body boot at a time; cleanup stops only its own


def _guest_reachable():
    try:
        r = subprocess.run(_SSH + ["uname -r; command -v qemu-system-x86_64 >/dev/null && echo QEMU"],
                           capture_output=True, timeout=25)
    except Exception:
        return False
    out = r.stdout.decode(errors="replace")
    return r.returncode == 0 and "6.8.0-134-generic" in out and "QEMU" in out


GUEST = _guest_reachable()
_SEEDED = {"done": False}
_SERIAL_CACHE = {}


def _seed_guest():
    if _SEEDED["done"]:
        return
    tar = subprocess.run(["tar", "-czf", "-", "--exclude=__pycache__", "-C", SRC, "awigos/body", "awigos/bridge", "awigos/founding"],
                         capture_output=True, timeout=60)
    subprocess.run(_SSH + ["rm -rf %s && mkdir -p %s && tar -xzf - -C %s" % (_WD, _WD, _WD)],
                   input=tar.stdout, capture_output=True, timeout=60, check=True)
    _SEEDED["done"] = True


def _guest_build(outdir, fault=""):
    _seed_guest()
    b = subprocess.run(_SSH + ["bash %s/awigos/body/build.sh %s/awigos/body %s %s" % (_WD, _WD, outdir, fault)],
                       capture_output=True, timeout=180)
    if b.returncode != 0:
        raise AssertionError("guest build failed (%s): %s" % (fault, b.stderr.decode(errors="replace")))
    return outdir


def _guest_mkdisk(img):
    m = subprocess.run(_SSH + ["cd %s && PYTHONPATH=%s python3 awigos/body/mkdisk.py %s" % (_WD, _WD, img)],
                       capture_output=True, timeout=60)
    if m.returncode != 0:
        raise AssertionError("guest mkdisk failed: " + m.stderr.decode(errors="replace"))
    return img


def _guest_boot(outdir, img):
    ser = "%s/serial.txt" % outdir
    pidf = "%s/qemu.pid" % outdir
    r = subprocess.run(
        _SSH + [_bbg.LOCK_SHELL + "pgrep -x qemu-system-x86 >/dev/null && { echo BUSY; exit 3; }; "
                "rm -f %s %s; timeout --signal=KILL 30 qemu-system-x86_64 -kernel %s/body.img "
                "-drive file=%s,format=raw,if=ide,index=0 -serial file:%s -display none -no-reboot "
                "-m 256 -pidfile %s </dev/null >/dev/null 2>&1; "
                "%s"
                % (ser, pidf, outdir, img, ser, pidf, _bbg.kill_own(pidf))],
        capture_output=True, timeout=90 + _bbg.LOCK_WAIT_S)
    if r.returncode == 3:
        raise AssertionError("another nested qemu is running on the guest; one boot at a time")
    s = subprocess.run(_SSH + ["cat %s 2>/dev/null" % ser], capture_output=True, timeout=20)
    return s.stdout.decode(errors="replace").replace("\r", "")


def _serial(fault=""):
    """Build (with the fault), format a fresh disk, boot in nested qemu — cached per fault tag."""
    tag = fault or "clean"
    if tag not in _SERIAL_CACHE:
        out = _guest_build("%s/out-%s" % (_WD, tag), fault)
        img = _guest_mkdisk("%s/disk-%s.img" % (_WD, tag))
        _SERIAL_CACHE[tag] = _guest_boot(out, img)
    return _SERIAL_CACHE[tag]


def tearDownModule():
    if GUEST:
        subprocess.run(_SSH + [_bbg.kill_own_under(_WD)], capture_output=True, timeout=20)
        # remove this module's OWN scratch folder, by its exact path, its boots stopped first [C7-MAINT-BODY-TEST-REMOVES-ITS-SCRATCH]
        subprocess.run(_SSH + [_bbg.remove_own(_WD)], capture_output=True, timeout=120)


_C_LINES = ("CHECK F01C-DEADLINE", "CHECK F01C-CLONE3-NULL")
_PRIOR_LINES = ("CHECK SPAN-WRITE", "CHECK SPAN-RANDOM", "CHECK SPAN-STAT", "CHECK SPAN-HELPER",
                "CHECK SPAN-SCHED", "CHECK SPAN-RELAY", "CHECK SPAN-CLONE3", "CHECK SPAN-MAPFIXED",
                "CHECK SPAN-TWIN")


def _verdict(serial, name):
    return ("%s: PASS" % name in serial, "%s: FAIL" % name in serial)


class _BootMixin:
    def assert_only_these_red(self, serial, red):
        for name in _C_LINES:
            passed, failed = _verdict(serial, name)
            if name in red:
                self.assertTrue(failed and not passed, "%s must red under this plant" % name)
            else:
                self.assertTrue(passed and not failed, "%s must still pass under this plant" % name)
        self.assertIn("F01C-ACTS: FAIL", serial, "the F01C aggregate reds")
        # A3: F01's and F01B's lines are independent of both F01C plants
        for name in _PRIOR_LINES:
            self.assertIn("%s: PASS" % name, serial, "%s keeps passing under an F01C plant" % name)
        self.assertIn("SPAN-ACTS: PASS", serial)
        self.assertIn("SPANB-ACTS: PASS", serial)
        # the planted boot ran on to its end
        self.assertIn("NS-ACTS: PASS", serial, "the namespace self-check after it still ran and passed")
        self.assertIn("SERVE: PASS", serial, "the serve phase ran on to its end")
        self.assertIn("BODY-HALT", serial, "the body reached its orderly halt")


@unittest.skipUnless(GUEST, "SKIP BODY-BOOT: the body run needs the pinned guest (6.8.0-134) + nested qemu over SSH -p 2222")
class TestCleanBoot(unittest.TestCase):
    def test_clean_boot_both_f01c_checks_pass(self):
        serial = _serial()
        for name in _C_LINES + _PRIOR_LINES:
            self.assertIn("%s: PASS" % name, serial)
            self.assertNotIn("%s: FAIL" % name, serial)
        self.assertIn("F01C-ACTS: PASS", serial)
        # the F01C lines print right after F01B's, in the DISK phase, before the namespace acts
        self.assertLess(serial.index("SPANB-ACTS: PASS"), serial.index("CHECK F01C-DEADLINE: PASS"))
        self.assertLess(serial.index("F01C-ACTS: PASS"), serial.index("NS-ACTS: PASS"))
        self.assertIn("SERVE: PASS", serial)
        self.assertIn("BODY-HALT", serial)


@unittest.skipUnless(GUEST, "SKIP BODY-BOOT: the body run needs the pinned guest + nested qemu")
class TestPlantUntimed(_BootMixin, unittest.TestCase):
    def test_untimed_plant_reds_f01c_deadline_only(self):
        self.assert_only_these_red(_serial("PLANT_F01C_UNTIMED"), {"CHECK F01C-DEADLINE"})


@unittest.skipUnless(GUEST, "SKIP BODY-BOOT: the body run needs the pinned guest + nested qemu")
class TestPlantClone3Null(_BootMixin, unittest.TestCase):
    def test_clone3_null_plant_reds_f01c_clone3_null_only(self):
        self.assert_only_these_red(_serial("PLANT_F01C_CLONE3_NULL"), {"CHECK F01C-CLONE3-NULL"})


@unittest.skipUnless(GUEST, "SKIP BODY-BOOT: the body run needs the pinned guest + nested qemu")
class TestSamePredicateAsTheSite(unittest.TestCase):
    def test_f01bs_scheduler_plant_also_reds_the_deadline_line(self):
        # the deadline check asks sched_span_ok, the predicate the futex site consults: when F01B's plant
        # weakens that predicate to start-only, an END-crossing deadline is admitted and the line reds.
        serial = _serial("PLANT_SPAN_SCHED_START_ONLY")
        self.assertIn("CHECK SPAN-SCHED: FAIL", serial)
        self.assertIn("CHECK F01C-DEADLINE: FAIL", serial)
        self.assertIn("CHECK F01C-CLONE3-NULL: PASS", serial, "the clone3 guard does not stand on it")
        self.assertIn("NS-ACTS: PASS", serial, "the drive was withheld: the boot ran on")
        self.assertIn("BODY-HALT", serial)


# ── A3: no founding move ────────────────────────────────────────────────────────────────────────────────
def _pack_digest(path=PACK):
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()



class TestA3NoFoundingMove(unittest.TestCase):


    def test_control_a_moved_pack_is_detected(self):
        d = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, d, ignore_errors=True)
        moved = os.path.join(d, "pack.json")
        shutil.copyfile(PACK, moved)
        self.assertEqual(_pack_digest(moved), _pack_digest())
        with open(moved, "ab") as f:
            f.write(b" ")
        self.assertNotEqual(_pack_digest(moved), _pack_digest(), "the pack-unchanged check can fail")


if __name__ == "__main__":
    unittest.main()
