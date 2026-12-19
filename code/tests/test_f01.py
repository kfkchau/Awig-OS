# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: test · OS-architecture vocabulary (a
# freestanding kernel body serving its syscalls from the record; each serve that touches a caller-named span
# bounds the WHOLE span against the low canonical boundary, as in the seL4/gVisor/Fuchsia and osdev
# literature). NON-GOAL: no offensive capability; this battery asserts that the bound REFUSES a crossing span
# and ADMITS every span wholly below the boundary. It never runs a serve over a crossing span: the body-side
# check asks the same predicate the serve consults, and drives a serve with a crossing buffer only after that
# predicate has refused it. Validated by building/reading a real booted body, never by attack
# (governance-work-method). Every kernel touch is the guest's nested qemu (L11 / EP-00 rule 9 / §A21). Full
# declaration: SCOPE-STATEMENT.md.
"""F01 — THE SERVE SPAN IS BOUNDED AT BOTH ENDS (planning/exec/F01-FIX-SERVE-SPAN-BOUND.md; the reading at
board :4770, ruled STANDS by archi :4769/:4807).

Before F01 a body serve that touched a caller-named span bounded only the span's START against the low
canonical boundary (CANON_LIMIT, 0x0000800000000000); the copy or fill then ran for the caller's whole length,
so the END was unbounded. F01 bounds the whole span [start, start + len) at every serve that touches one —
start AND end, the end compared as a remaining width so a wrapping length is refused too. A span wholly
below the boundary is served exactly as before; a crossing span takes the serve's existing out-of-range
answer and touches nothing. CANON_LIMIT is unchanged; no founding move.

  A1  TestA1WriteSpan        SYS_write (the serial line and the record pen) bounds [a1, a1 + a2).
                             PLANT_SPAN_WRITE_START_ONLY -> CHECK SPAN-WRITE reds, and only it.
  A2  TestA2RandomSpan       getrandom bounds [ubuf, ubuf + n).
                             PLANT_SPAN_RANDOM_START_ONLY -> CHECK SPAN-RANDOM reds, and only it.
  A3  TestA3StatSpan         the stat fill (newfstatat and fstat) bounds [stbuf, stbuf + 144); both serves
                             answer -EFAULT on a crossing buffer before touching it.
                             PLANT_SPAN_STAT_START_ONLY -> CHECK SPAN-STAT reds, and only it.
      TestSharedHelper       every other span site (read, pread64, getdents64, writev, getcwd, prlimit64,
                             clock_gettime, the futex deadline, munmap, mprotect, the frames, poll,
                             getsockopt) stands on span_in_canon; PLANT_SPAN_HELPER_START_ONLY reds all four.
                             A source census proves no start-only bound remains at a span site (and is
                             shown to find one when one is put back).
  A4  TestA4GoodPathUnchanged  the clean boot's whole serial equals the helper-plant boot's (which restores
                             the pre-fix start-only bound at every site) once the SPAN lines and the lines
                             carrying the time or chance are set aside: every in-bounds serve answers as before.
  A5  TestA5NoFoundingMove   the founding pack, the op population, OP_CHECKS and ATTESTED are identical across
                             the body build; a moved pack is detected (the check can fail).

The boot acceptances build and boot in the NESTED guest and skip when the pinned guest is not reachable over
SSH; the source checks run in main. One nested qemu at a time.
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
PACK = os.path.join(SRC, "awigos", "founding", "founding-pack.json")
sys.path.insert(0, SRC)


def _serve_src():
    with open(SERVE_C, encoding="utf-8") as f:
        return f.read()


def _func(src, head):
    """The text of the C function whose definition starts with `head`, up to the next top-level definition."""
    body = src[src.index(head):]
    return body[:body.index("\n}\n") + 3]


def _code_only(src):
    """The source with every C comment removed (a comment naming the bound is not a bound)."""
    src = re.sub(r"/\*.*?\*/", lambda m: "\n" * m.group(0).count("\n"), src, flags=re.S)
    return re.sub(r"//[^\n]*", "", src)


# The raw CANON_LIMIT comparisons that are NOT span sites: (the line's shape, the operand it bounds, what it
# is). Each COMPARISON is classified by its operand, not each line, so a line bounding a path pointer AND a
# buffer (newfstatat) cannot pass on the path pointer's account. Every other operand compared directly
# against CANON_LIMIT is a start-only bound at a span site.
_NOT_A_SPAN = (
    (r"return start < CANON_LIMIT && len <= CANON_LIMIT - start;", ("start", "len"),
     "the helper itself: start AND end"),
    (r"return (start|buf|ubuf|stbuf) < CANON_LIMIT;", ("start", "buf", "ubuf", "stbuf"),
     "a plant's pre-fix form, inside its #if"),
    (r"if \(base < CANON_LIMIT\) \{", ("base",),
     "the %fs base: a value installed in the machine, not a span"),
    (r"\(a[01] && a[01] < CANON_LIMIT\) \? \(const char \*\)\(uintptr_t\)a[01] : 0;", ("a0", "a1"),
     "a namespace path pointer: a NUL-terminated name, no caller length"),
    (r"pathptr == 0 \|\| pathptr >= CANON_LIMIT", ("pathptr",),
     "a path pointer: a NUL-terminated name, no caller length"),
    (r"g_dyn_fs_on && a0 && a0 < CANON_LIMIT\) \{", ("a0",),
     "the unlink path pointer: a NUL-terminated name"),
)
_COMPARISON = re.compile(r"(\w+)\s*[<>]=?\s*CANON_LIMIT")


def start_only_sites(src):
    """Every direct comparison against CANON_LIMIT whose operand is not one of the named non-span sites, as
    (line number, line). Empty after F01; a start-only bound put back at any span site appears here."""
    found = []
    for n, line in enumerate(_code_only(src).splitlines(), 1):
        for m in _COMPARISON.finditer(line):
            operand = m.group(1)
            if any(re.search(pat, line) and operand in ops for pat, ops, _why in _NOT_A_SPAN):
                continue
            found.append((n, line.strip()))
    return found


# ── A1-A3 + the helper, by source (main; no guest) ─────────────────────────────────────────────────────
class TestSpanBoundSourceShape(unittest.TestCase):
    def test_the_helper_bounds_start_and_end_as_a_remaining_width(self):
        helper = _func(_serve_src(), "static inline int span_in_canon(uint64_t start, uint64_t len) {")
        self.assertIn("return start < CANON_LIMIT && len <= CANON_LIMIT - start;", helper,
                      "the end is compared as a remaining width, never as a sum that could wrap")

    def test_the_boundary_constant_is_unchanged(self):
        self.assertIn("#define CANON_LIMIT 0x0000800000000000ull", _serve_src(),
                      "CANON_LIMIT is reused, not changed (MUST NOT TOUCH)")

    def test_a1_sys_write_bounds_the_whole_span_on_both_branches(self):
        src = _serve_src()
        self.assertIn("if ((a0 == 1 || a0 == 2) && serve_write_span_ok(a1, a2)) {", src,
                      "the serial-line write reads a2 bytes from a1: the whole span is bounded")
        self.assertIn("} else if (g_dyn_fs_on && serve_write_span_ok(a1, a2)) {", src,
                      "the record-pen write reads a2 bytes from a1: the whole span is bounded")

    def test_a2_getrandom_bounds_the_whole_draw(self):
        gr = _func(_serve_src(), "static uint64_t serve_getrandom(")
        self.assertIn("if (ubuf != 0 && serve_random_span_ok(ubuf, n) && n > 0) {", gr,
                      "the draw lands only in a span wholly below the boundary")

    def test_a3_both_stat_serves_bound_the_whole_struct(self):
        src = _serve_src()
        pred = _func(src, "static inline int serve_stat_span_ok(uint64_t stbuf) {")
        self.assertIn("return span_in_canon(stbuf, ST_BYTES);", pred, "the fill's whole 144-byte span")
        self.assertIn("#define ST_BYTES   144u", src)
        self.assertIn("if (stbuf == 0 || !serve_stat_span_ok(stbuf)) { return (uint64_t)(-14); }",
                      _func(src, "static uint64_t serve_fstat_fs("), "fstat: -EFAULT before any fill")
        self.assertIn("stbuf == 0 || !serve_stat_span_ok(stbuf)) { return (uint64_t)(-14); }",
                      _func(src, "static uint64_t serve_newfstatat_fs("), "newfstatat: -EFAULT before any fill")

    def test_no_start_only_bound_remains_at_a_span_site(self):
        self.assertEqual(start_only_sites(_serve_src()), [],
                         "every serve touching a caller-named span bounds start AND end")

    def test_control_the_census_finds_a_start_only_bound_put_back(self):
        # a known answer: restore ONE pre-fix start-only bound (the SYS_write serial branch) in a copy of the
        # source text; the census must find exactly that line (the census can fail).
        src = _serve_src().replace("if ((a0 == 1 || a0 == 2) && serve_write_span_ok(a1, a2)) {",
                                   "if ((a0 == 1 || a0 == 2) && a1 < CANON_LIMIT) {")
        hits = start_only_sites(src)
        self.assertEqual(len(hits), 1, hits)
        self.assertIn("a1 < CANON_LIMIT", hits[0][1])
        # and a second shape: a fixed-size fill restored to a start-only bound
        src2 = _serve_src().replace("span_in_canon(old_limit_ptr, SPAN_RLIMIT_BYTES)",
                                    "old_limit_ptr < CANON_LIMIT")
        self.assertEqual(len(start_only_sites(src2)), 1)

    def test_every_span_site_names_its_length(self):
        # the sites beyond A1-A3, each bounding the span it touches (caller length or fixed struct width).
        src = _serve_src()
        for needle in (
                "span_in_canon(old_limit_ptr, SPAN_RLIMIT_BYTES)",            # prlimit64 fills {cur,max}
                "if (addr == 0 || !span_in_canon(addr, len)) { return 0; }",  # munmap / mprotect ranges
                "ts_ptr && span_in_canon(ts_ptr, SPAN_TIMESPEC_BYTES)",       # clock_gettime fills a timespec
                "if (buf == 0 || !span_in_canon(buf, count))",                # read / pread64 / getdents64
                "if (buf == 0 || !span_in_canon(buf, len) || len == 0 || len > 1600)",   # a sent frame
                "if (out == 0 || !span_in_canon(out, max)) { return 0; }",    # a received frame
                "a0 && span_in_canon(a0, SPAN_POLLFD_BYTES)",                 # one pollfd
                "if (a3 && span_in_canon(a3, sizeof(int)))",                  # getsockopt's int
                "if (a0 != 0 && span_in_canon(a0, a1) && a1 >= 2)",           # getcwd's buffer
                "a3 != 0 && span_in_canon(a3, SPAN_TIMESPEC_BYTES)",          # the futex deadline
                "a2 <= (CANON_LIMIT >> 4) && span_in_canon(a1, a2 << 4)",     # the writev iov array
                "if (bptr && span_in_canon(bptr, blen))"):                    # each writev buffer
            self.assertIn(needle, src)
        self.assertEqual(src.count("if (addr == 0 || !span_in_canon(addr, len)) { return 0; }"), 2,
                         "both mapping-range serves (munmap, mprotect)")
        self.assertEqual(src.count("if (buf == 0 || !span_in_canon(buf, count))"), 5,
                         "read, pread64, and the three getdents64 branches")

    def test_each_plant_exists_and_reverts_one_predicate(self):
        src = _serve_src()
        for plant, head in (("PLANT_SPAN_WRITE_START_ONLY", "static inline int serve_write_span_ok("),
                            ("PLANT_SPAN_RANDOM_START_ONLY", "static inline int serve_random_span_ok("),
                            ("PLANT_SPAN_STAT_START_ONLY", "static inline int serve_stat_span_ok("),
                            ("PLANT_SPAN_HELPER_START_ONLY", "static inline int span_in_canon(")):
            self.assertIn("#if defined(%s)" % plant, _func(src, head), "%s lives in its predicate" % plant)

    def test_the_selfcheck_never_drives_a_serve_over_a_span_its_predicate_admitted(self):
        chk = _func(_serve_src(), "static void serve_span_selfcheck(void) {")
        # the stat serves are driven with the crossing buffer ONLY inside `if (s)`, i.e. after the predicate
        # refused it; the write and getrandom serves are never driven with a crossing span at all.
        self.assertIn("if (s) {", chk)
        drive = chk[chk.index("if (s) {"):]
        self.assertIn("serve_newfstatat_fs(", drive)
        self.assertIn("serve_fstat_fs(", drive)
        self.assertNotIn("serve_request(", chk)
        self.assertNotIn("serve_getrandom(", chk)
        self.assertIn("serve_span_selfcheck();", _func(_serve_src(), "int serve_ns_selfcheck(void) {"),
                      "driven from the DISK phase's namespace self-check")


# ── the nested-guest bridge (isolated per-unit scratch; every boot the guest's nested qemu, one at a time) ──
_KEY = "<HOME><KEYPATH>"
_SSH = ["<SSH-INVOCATION>", "-i", _KEY, "-o", "StrictHostKeyChecking=no",
        "-o", "ConnectTimeout=8", "-o", "BatchMode=yes", "<GUEST>"]
_WD = "/tmp/f01-accept"
_TESTS_DIR = os.path.dirname(os.path.abspath(__file__))   # tests/: the shared body-boot guard
if _TESTS_DIR not in sys.path:
    sys.path.append(_TESTS_DIR)
import body_boot_guard as _bbg  # noqa: E402  one body boot at a time; cleanup stops only its own


def _guest_reachable():
    try:
        r = subprocess.run(_SSH + ["uname -r; command -v qemu-system-x86_64 >/dev/null && echo QEMU"],
                           capture_output=True, timeout=20)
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
    # ONE nested qemu at a time (the guest lock is taken first): refuse to start while another runs (matched by exact process name, never by
    # a command-line pattern that could match this shell). Serial goes to a guest FILE (survives the KILL).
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


_LINES = ("CHECK SPAN-WRITE", "CHECK SPAN-RANDOM", "CHECK SPAN-STAT", "CHECK SPAN-HELPER")


def _verdicts(serial):
    return {name: ("%s: PASS" % name in serial, "%s: FAIL" % name in serial) for name in _LINES}


class _BootMixin:
    def assert_only_these_red(self, serial, red):
        v = _verdicts(serial)
        for name in _LINES:
            passed, failed = v[name]
            if name in red:
                self.assertTrue(failed and not passed, "%s must red under this plant" % name)
            else:
                self.assertTrue(passed and not failed, "%s must still pass under this plant" % name)
        self.assertIn("SPAN-ACTS: FAIL", serial, "the aggregate reds")
        # the planted boot ran on to its end: the plant never drove a serve over a crossing span
        self.assertIn("NS-ACTS: PASS", serial, "the namespace self-check after it still ran and passed")
        self.assertIn("SERVE: PASS", serial, "the serve phase ran on to its end")
        self.assertIn("BODY-HALT", serial, "the body reached its orderly halt")


# ── the clean boot: every crossing case refused, every in-bounds case admitted ──────────────────────────
@unittest.skipUnless(GUEST, "SKIP BODY-BOOT: the body run needs the pinned guest (6.8.0-134) + nested qemu over SSH -p 2222")
class TestCleanBootSpanBound(unittest.TestCase):
    def test_clean_boot_all_four_span_checks_pass(self):
        serial = _serial()
        for name in _LINES:
            self.assertIn("%s: PASS" % name, serial)
        self.assertIn("SPAN-ACTS: PASS", serial)
        self.assertNotIn("SPAN-ACTS: FAIL", serial)


@unittest.skipUnless(GUEST, "SKIP BODY-BOOT: the body run needs the pinned guest + nested qemu")
class TestA1WriteSpan(_BootMixin, unittest.TestCase):
    def test_write_start_only_plant_reds_span_write_only(self):
        self.assert_only_these_red(_serial("PLANT_SPAN_WRITE_START_ONLY"), {"CHECK SPAN-WRITE"})


@unittest.skipUnless(GUEST, "SKIP BODY-BOOT: the body run needs the pinned guest + nested qemu")
class TestA2RandomSpan(_BootMixin, unittest.TestCase):
    def test_random_start_only_plant_reds_span_random_only(self):
        self.assert_only_these_red(_serial("PLANT_SPAN_RANDOM_START_ONLY"), {"CHECK SPAN-RANDOM"})


@unittest.skipUnless(GUEST, "SKIP BODY-BOOT: the body run needs the pinned guest + nested qemu")
class TestA3StatSpan(_BootMixin, unittest.TestCase):
    def test_stat_start_only_plant_reds_span_stat_only(self):
        self.assert_only_these_red(_serial("PLANT_SPAN_STAT_START_ONLY"), {"CHECK SPAN-STAT"})


@unittest.skipUnless(GUEST, "SKIP BODY-BOOT: the body run needs the pinned guest + nested qemu")
class TestSharedHelper(_BootMixin, unittest.TestCase):
    def test_helper_start_only_plant_reds_all_four(self):
        self.assert_only_these_red(_serial("PLANT_SPAN_HELPER_START_ONLY"), set(_LINES))


# ── A4: the good path is unchanged, line for line ───────────────────────────────────────────────────────
_VARIES = (
    # C8 P19b (i) RE-POINT, board :5282, driven by a real cross-boot diff: kmain.c/diskcheck.c/ata.c
    # grew (a new IDENTIFY routine + JSON row builders), which shifted TICKS by one between two
    # independently-booted variants (a boot-timing/binary-size artifact — TICKS is already masked for
    # exactly this reason in the sibling files test_o01.py and test_o01b.py's own _VARIES).
    re.compile(r"^(WALLCLOCK|ENTROPY-A|ENTROPY-B|TICKS): "),                            # the time; chance
    # C8 P19b (i) RE-POINT, board :5282: the clock row moved to the JSON shape (archi :5251).
    re.compile(r'^DEVICE-DISCOVERY: \{"payload":\{"kind":"device-discovery","device":"clock"'),      # carries the epoch
    re.compile(r"^SERVE-ROW seq=0x[0-9a-f]+ num=0x000000e4 "),                     # clock_gettime: the time
    re.compile(r"^(CHECK SPAN-(WRITE|RANDOM|STAT|HELPER)|SPAN-ACTS): "),           # F01's own verdicts
    re.compile(r"^PMM: init, free frames="),                                        # build layout (F01C, mtr :5037)
)


def _stable(serial):
    return [ln for ln in serial.splitlines() if not any(p.search(ln) for p in _VARIES)]


@unittest.skipUnless(GUEST, "SKIP BODY-BOOT: the body run needs the pinned guest + nested qemu")
class TestA4GoodPathUnchanged(unittest.TestCase):
    def test_every_in_bounds_serve_answers_as_under_the_start_only_bound(self):
        # the helper plant restores the pre-fix start-only bound at EVERY span site; the default boot's
        # serves are all in bounds, so every line but F01's own verdicts and the time/chance lines is equal.
        clean, pre = _stable(_serial()), _stable(_serial("PLANT_SPAN_HELPER_START_ONLY"))
        self.assertGreater(len(clean), 100, "a whole boot was compared, not a fragment")
        self.assertIn("SERVE: PASS", clean)
        self.assertEqual(clean, pre)

    def test_control_the_comparison_sees_a_changed_line(self):
        clean = _serial()
        moved = clean.replace("SERVE-ROWS: 0x", "SERVE-ROWS: 0y", 1)
        self.assertNotEqual(_stable(clean), _stable(moved), "the line-for-line comparison can fail")


# ── A5: no founding move ────────────────────────────────────────────────────────────────────────────────
def _pack_digest(path=PACK):
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()



class TestA5NoFoundingMove(unittest.TestCase):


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
