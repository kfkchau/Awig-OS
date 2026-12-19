# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: test · OS-architecture vocabulary (a
# freestanding kernel body serving its syscalls from the record; its scheduler and its socket relays read or
# write spans a caller names, and each such span is bounded at both ends against the low canonical boundary,
# as in the seL4/gVisor/Fuchsia and osdev literature). NON-GOAL: no offensive capability; this battery asserts
# that the bound REFUSES a crossing span and ADMITS every span wholly below the boundary. It never runs a site
# over a crossing span: the body-side check asks the same predicate the site consults, and drives a site with a
# crossing pointer only after that predicate has refused it. Validated by building/reading a real booted body,
# never by attack (governance-work-method). Every kernel touch is the guest's nested qemu (L11 / EP-00 rule 9 /
# §A21). Full declaration: SCOPE-STATEMENT.md.
"""F01B — EVERY CALLER-NAMED SPAN THE BODY TOUCHES IS BOUNDED AT BOTH ENDS
(planning/exec/F01B-SPAN-BOUND-ENCLOSURE-AND-RELAYS.md; archi :4885 R1+R2, :4886 unit one).

F01 bounded serve.c's length-bearing serves at start AND end. The same property was still start-only at
enclosure.c's scheduler sites and absent at serve.c's socket relays, the clone3 flags read and the MAP_FIXED
address. F01B bounds each span at both ends through ONE predicate (body_span_in_canon, the identical-form twin
of F01's span_in_canon) and answers a crossing span with the site's EXISTING out-of-range answer.

  A1  TestA1SchedulerSites     the clone_args read (64), the parent/child tid words and clear_child_tid (4),
                               the futex word (4) and deadline (16) consult sched_span_ok; a census finds no
                               start-only bound left at a scheduler site (and finds one put back).
                               PLANT_SPAN_SCHED_START_ONLY -> CHECK SPAN-SCHED reds, and only it.
  A2  TestA2RelaySites         connect / sendto / recvfrom are refused -EFAULT before bridge_relay_sock is
                               called; the clone3 flags read is refused -EAGAIN before a0 is read; a MAP_FIXED
                               range is refused -ENOMEM before anything is mapped.
                               PLANT_SPAN_RELAY_UNBOUNDED / _CLONE3_UNBOUNDED / _MAPFIXED_UNBOUNDED -> each
                               reds exactly its own line.
  A3  (the ledger)             test_f01 20 OK and the scheduler/relay body modules, run serially (the builder's
                               ledger); here: F01's own lines keep passing under every F01B plant, and F01B's
                               lines keep passing under F01's helper plant (the two families are independent).
  A4  TestA4OnePredicate       the twin's expression is span_in_canon's, over the same constant; every F01B
                               site stands on it; the cross-file declarations match their definitions.
                               PLANT_SPAN_TWIN_START_ONLY -> all five F01B lines red (they stand on the twin).
  A5  TestA5CombinedBridge     the combined interpreter/lwIP bridge boot after F01B reproduces the outcome
                               measured on the pre-F01B tree (HEAD 792d19a8): BRIDGE: PASS, no interpreter
                               fault, no fault at O02's address 0x11ce6a0465 / instruction 0x55b79f. O02 is a
                               reading of a pinned outside checkout; on this tree it did not reproduce BEFORE
                               this unit's edits, so this row pins "unchanged by F01B", not O02 itself.
  A6  TestA6NoFoundingMove     the founding pack, the op population, OP_CHECKS and ATTESTED are identical.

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


def _read(path):
    with open(path, encoding="utf-8") as f:
        return f.read()


def _func(src, head):
    """The text of the C function whose definition starts with `head`, up to the next top-level close."""
    body = src[src.index(head):]
    return body[:body.index("\n}\n") + 3]


def _code_only(src):
    """The source with every C comment removed (a comment naming the bound is not a bound)."""
    src = re.sub(r"/\*.*?\*/", lambda m: "\n" * m.group(0).count("\n"), src, flags=re.S)
    return re.sub(r"//[^\n]*", "", src)


def _branches(fn_text):
    """(plant branch, clean branch) of a predicate written `#if defined(PLANT_…) … #else … #endif`."""
    head, rest = fn_text.split("#else", 1)
    return head, rest.split("#endif", 1)[0]


# ── the scheduler census: every direct comparison against SCHED_CANON_LIMIT outside the named non-sites ──
_SCHED_CMP = re.compile(r"(\w+)\s*[<>]=?\s*SCHED_CANON_LIMIT")
_SCHED_NOT_A_SITE = ((r"return start < SCHED_CANON_LIMIT;", ("start",),
                      "the scheduler plant's pre-F01B start-only form, inside its #if"),)


def sched_start_only_sites(src):
    found = []
    for n, line in enumerate(_code_only(src).splitlines(), 1):
        for m in _SCHED_CMP.finditer(line):
            if any(re.search(p, line) and m.group(1) in ops for p, ops, _w in _SCHED_NOT_A_SITE):
                continue
            found.append((n, line.strip()))
    return found


# ── A4: ONE predicate (source; main, no guest) ────────────────────────────────────────────────────────
class TestA4OnePredicate(unittest.TestCase):
    _FORM = "return start < CANON_LIMIT && len <= CANON_LIMIT - start;"

    def test_the_twin_is_span_in_canons_expression_over_the_same_constant(self):
        src = _read(SERVE_C)
        helper = _func(src, "static inline int span_in_canon(uint64_t start, uint64_t len) {")
        twin = _func(src, "int body_span_in_canon(uint64_t start, uint64_t len) {")
        self.assertIn(self._FORM, _branches(helper)[1], "F01's helper, clean branch")
        self.assertIn(self._FORM, _branches(twin)[1], "the twin, clean branch: the same expression")
        self.assertIn("#if defined(PLANT_SPAN_TWIN_START_ONLY)", twin)
        self.assertIn("#define CANON_LIMIT 0x0000800000000000ull", src, "the one constant both compare against")
        # the twin is a separate definition: F01's helper plant cannot reach it (and so cannot move F01B's lines).
        self.assertNotIn("span_in_canon(", twin.replace("int body_span_in_canon(", ""))

    def test_control_the_identity_check_sees_a_changed_form(self):
        orig = _read(SERVE_C)
        src = orig.replace("return start < CANON_LIMIT && len <= CANON_LIMIT - start;    /* start AND end, no wrap (span_in_canon's form) */",
                           "return start < CANON_LIMIT && len < CANON_LIMIT - start;")
        self.assertNotEqual(src, orig, "the control really changed the twin")
        twin = _func(src, "int body_span_in_canon(uint64_t start, uint64_t len) {")
        self.assertNotIn(self._FORM, _branches(twin)[1], "the identity check can fail")

    def test_every_f01b_site_predicate_stands_on_the_twin(self):
        src, enc = _read(SERVE_C), _read(ENCL_C)
        for head, call in (("static inline int serve_relay_span_ok(", "return body_span_in_canon(buf, len);"),
                           ("static inline int serve_clone3_span_ok(",
                            "return body_span_in_canon(args, SPAN_CLONE3_FLAGS_BYTES);"),
                           ("static inline int serve_mapfixed_span_ok(", "return body_span_in_canon(addr, len);")):
            self.assertIn(call, _branches(_func(src, head))[1], head)
        self.assertIn("return body_span_in_canon(start, len);",
                      _branches(_func(enc, "static inline int sched_span_ok(uint64_t start, uint64_t len) {"))[1])

    def test_no_f01b_site_re_derives_the_comparison(self):
        # the only CANON_LIMIT comparisons in serve.c are F01's (test_f01's census) plus the twin's own two forms;
        # the only SCHED_CANON_LIMIT comparison in enclosure.c is the scheduler plant's (census below).
        code = _code_only(_read(SERVE_C))
        self.assertEqual(code.count("return start < CANON_LIMIT && len <= CANON_LIMIT - start;"), 2,
                         "exactly two definitions of the form: F01's helper and the twin")
        self.assertEqual(sched_start_only_sites(_read(ENCL_C)), [])

    def test_the_cross_file_declarations_match_their_definitions(self):
        src, enc = _read(SERVE_C), _read(ENCL_C)
        self.assertIn("int body_span_in_canon(uint64_t start, uint64_t len);", enc,
                      "enclosure.c declares the twin with the definition's exact signature")
        self.assertIn("int body_span_in_canon(uint64_t start, uint64_t len) {", src)
        self.assertIn("int sched_span_selfcheck(void);", src,
                      "serve.c declares the scheduler proof with the definition's exact signature")
        self.assertIn("int sched_span_selfcheck(void) {", enc)
        self.assertNotIn("static int body_span_in_canon", src)
        self.assertNotIn("static inline int body_span_in_canon", src)


# ── A1: the scheduler sites (source) ─────────────────────────────────────────────────────────────────
class TestA1SchedulerSites(unittest.TestCase):
    def test_each_scheduler_site_bounds_its_whole_span(self):
        enc = _read(ENCL_C)
        clone = _func(enc, "uint64_t sched_clone3(uint64_t cl_args_ptr, uint64_t ret_rip, uint64_t func, uint64_t arg) {")
        self.assertIn("if (cl_args_ptr == 0 || !sched_span_ok(cl_args_ptr, SCHED_CLONE_ARGS_BYTES)) {", clone)
        self.assertLess(clone.index("sched_span_ok(cl_args_ptr, SCHED_CLONE_ARGS_BYTES)"), clone.index("ca[2]"),
                        "the struct is bounded before its first read")
        self.assertEqual(clone.count("if (parent_tid && sched_span_ok(parent_tid, SCHED_TID_BYTES))"), 2,
                         "both branches (the fake-tid plant and the real clone) bound the parent tid word")
        self.assertEqual(clone.count("child_tid  && sched_span_ok(child_tid,  SCHED_TID_BYTES)"), 2)
        self.assertIn("if (t->clear_child_tid && sched_span_ok(t->clear_child_tid, SCHED_TID_BYTES)) {",
                      _func(enc, "void sched_thread_exit(void) {"))
        fx = _func(enc, "uint64_t sched_futex(uint64_t uaddr, uint64_t op, uint64_t val, uint64_t timeout_ptr) {")
        self.assertIn("if (uaddr == 0 || !sched_span_ok(uaddr, SCHED_FUTEX_WORD_BYTES)) {", fx)
        self.assertIn("timeout_ptr && sched_span_ok(timeout_ptr, SCHED_DEADLINE_BYTES)) {", fx)

    def test_the_extents_are_the_spans_the_sites_touch(self):
        enc = _read(ENCL_C)
        self.assertIn("#define SCHED_CLONE_ARGS_BYTES 64u", enc)   # ca[7] is the last word read: [ptr, ptr+64)
        self.assertIn("uint64_t tls        = ca[7];", enc)
        self.assertNotIn("ca[8]", enc)
        self.assertIn("#define SCHED_TID_BYTES         4u", enc)  # the tid words are written as uint32_t
        self.assertIn("#define SCHED_FUTEX_WORD_BYTES  4u", enc)  # the futex word is read as uint32_t
        self.assertIn("#define SCHED_DEADLINE_BYTES   16u", enc)  # ts[0], ts[1]: two 64-bit words

    def test_the_boundary_constant_is_unchanged(self):
        self.assertIn("#define SCHED_CANON_LIMIT 0x0000800000000000ull", _read(ENCL_C))

    def test_no_start_only_bound_remains_at_a_scheduler_site(self):
        self.assertEqual(sched_start_only_sites(_read(ENCL_C)), [])

    def test_control_the_census_finds_a_start_only_bound_put_back(self):
        enc = _read(ENCL_C).replace("if (uaddr == 0 || !sched_span_ok(uaddr, SCHED_FUTEX_WORD_BYTES)) {",
                                    "if (uaddr == 0 || uaddr >= SCHED_CANON_LIMIT) {")
        hits = sched_start_only_sites(enc)
        self.assertEqual(len(hits), 1, hits)
        self.assertIn("uaddr >= SCHED_CANON_LIMIT", hits[0][1])

    def test_the_plant_lives_in_the_predicate(self):
        self.assertIn("#if defined(PLANT_SPAN_SCHED_START_ONLY)",
                      _func(_read(ENCL_C), "static inline int sched_span_ok(uint64_t start, uint64_t len) {"))

    def test_the_scheduler_proof_drives_clone3_only_after_its_predicate_refused(self):
        chk = _func(_read(ENCL_C), "int sched_span_selfcheck(void) {")
        self.assertIn("if (good) {", chk)
        self.assertLess(chk.index("if (good) {"), chk.index("sched_clone3("))
        self.assertNotIn("sched_futex(", chk, "the futex sites are asserted through the predicate alone")
        for w in ("SCHED_CLONE_ARGS_BYTES", "SCHED_TID_BYTES", "SCHED_FUTEX_WORD_BYTES", "SCHED_DEADLINE_BYTES"):
            self.assertIn(w, chk, "the proof asks each site's own extent")


# ── A2: the relays, the clone3 flags read, the MAP_FIXED range (source) ─────────────────────────────────
class TestA2RelaySites(unittest.TestCase):
    def test_the_socket_relays_refuse_a_crossing_buffer_before_the_relay_copies(self):
        src = _read(SERVE_C)
        guard = ("if ((num == SYS_connect || num == SYS_sendto || num == SYS_recvfrom)\n"
                 "                && !serve_relay_span_ok(a1, (uint32_t)a2)) {")
        self.assertIn(guard, src)
        at = src.index(guard)
        block = src[at:src.index("}", at + len(guard)) + 1]
        self.assertIn("return (uint64_t)(-14);", block, "-EFAULT")
        self.assertNotIn("bridge_relay_sock(", block, "refused BEFORE the relay is called")
        self.assertNotIn("sa_trail_append(", block, "no relay ran, so no act-witness trail row")
        # the guard precedes every relay call that carries a caller buffer
        for op in ("SA_OP_CONNECT", "SA_OP_SEND", "SA_OP_RECV"):
            self.assertLess(at, src.index("bridge_relay_sock(%s" % op))
        # the length bounded is the length the relay is handed, (uint32_t)a2, exactly as each call passes it
        self.assertEqual(src.count("(const void *)(uintptr_t)a1, (uint32_t)a2, 0, 0);"), 2)
        self.assertEqual(src.count("0, 0, (void *)(uintptr_t)a1, (uint32_t)a2);"), 1)

    def test_the_clone3_flags_word_is_bounded_before_it_is_read(self):
        src = _read(SERVE_C)
        case = src[src.index("    case SYS_clone3: {"):]
        case = case[:case.index("    case SYS_madvise:")]
        self.assertIn("if (!serve_clone3_span_ok(a0)) {", case)
        self.assertLess(case.index("serve_clone3_span_ok(a0)"), case.index("*(volatile uint64_t *)(uintptr_t)a0"))
        refusal = case[case.index("if (!serve_clone3_span_ok(a0)) {"):case.index("break;") + 6]
        self.assertIn("ans = (uint64_t)(-11);", refusal, "-EAGAIN, sched_clone3's existing out-of-range answer")
        self.assertIn("#define SPAN_CLONE3_FLAGS_BYTES 8u", src)

    def test_a_crossing_map_fixed_range_takes_the_maps_existing_refusal_before_any_mapping(self):
        mm = _func(_read(SERVE_C), "static uint64_t serve_mmap(")
        guard = "if (fixed && !serve_mapfixed_span_ok(addr, len)) { return (uint64_t)(-12); }"
        self.assertIn(guard, mm)
        at = mm.index(guard)
        self.assertLess(mm.index("int fixed = g_dyn_fs_on && (flags & SI_MAP_FIXED) && addr != 0;"), at)
        for later in ("lwip_heap_grant(", "pmm_alloc()", "vmm_map_user(", "g_mmap_next = rbase"):
            self.assertLess(at, mm.index(later), "refused before %s" % later)
        self.assertIn("return (uint64_t)(-12);", mm[at + len(guard):], "-ENOMEM is the map's existing refusal")

    def test_each_plant_lives_in_its_predicate(self):
        src = _read(SERVE_C)
        for plant, head in (("PLANT_SPAN_RELAY_UNBOUNDED", "static inline int serve_relay_span_ok("),
                            ("PLANT_SPAN_CLONE3_UNBOUNDED", "static inline int serve_clone3_span_ok("),
                            ("PLANT_SPAN_MAPFIXED_UNBOUNDED", "static inline int serve_mapfixed_span_ok("),
                            ("PLANT_SPAN_TWIN_START_ONLY", "int body_span_in_canon(uint64_t start, uint64_t len) {")):
            self.assertIn("#if defined(%s)" % plant, _func(src, head), "%s lives in its predicate" % plant)

    def test_the_proof_never_drives_a_serve(self):
        chk = _func(_read(SERVE_C), "static void serve_span_b_selfcheck(void) {")
        for call in ("serve_request(", "serve_mmap(", "bridge_relay_sock("):
            self.assertNotIn(call, chk)
        self.assertIn("serve_span_b_selfcheck();", _func(_read(SERVE_C), "int serve_ns_selfcheck(void) {"))

    def test_the_bridges_copy_logic_is_not_touched(self):
        # MUST NOT TOUCH: the relay's own copy loops stay as they were; the bound lands at the call sites.
        relay = _func(_read(ENCL_C), "uint64_t bridge_relay_sock(uint64_t op, uint64_t a0, uint64_t a1, uint64_t a2,")
        self.assertIn("if (in_len > SA_BUF_MAX) { in_len = SA_BUF_MAX; }", relay)
        self.assertIn("if (n > out_max) { n = out_max; }", relay)
        self.assertNotIn("span_ok", relay)
        self.assertNotIn("span_in_canon", relay)


# ── the nested-guest bridge (isolated scratch; every boot the guest's nested qemu, one at a time) ─────────
_KEY = "<HOME><KEYPATH>"
_SSH = ["<SSH-INVOCATION>", "-i", _KEY, "-o", "StrictHostKeyChecking=no", "-o", "ConnectTimeout=10",
        "-o", "BatchMode=yes", "-o", "UserKnownHostsFile=/dev/null", "-o", "LogLevel=ERROR", "<GUEST>"]
_WD = "/tmp/f01b-accept"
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
    # ONE nested qemu at a time (the guest lock is taken first): refuse to start while another runs (matched by exact process name). Serial
    # goes to a guest FILE (survives the KILL).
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
        subprocess.run(_SSH + [_bbg.kill_own_under(_WD) + "; " + _bbg.kill_own_under(_BWD)],
                       capture_output=True, timeout=20)
        # remove this module's OWN scratch folder, by its exact path, its boots stopped first [C7-MAINT-BODY-TEST-REMOVES-ITS-SCRATCH]
        subprocess.run(_SSH + [_bbg.remove_own(_WD)], capture_output=True, timeout=120)
        # remove this module's OWN scratch folder, by its exact path, its boots stopped first [C7-MAINT-BODY-TEST-REMOVES-ITS-SCRATCH]
        subprocess.run(_SSH + [_bbg.remove_own(_BWD)], capture_output=True, timeout=120)
        # remove this module's OWN loose guest files, by exact name [C7-MAINT-EP29-REMOVES-ITS-GUEST-SCRATCH]
        subprocess.run(_SSH + ["rm -f -- /tmp/aptsrc-f01b.log; true"], capture_output=True, timeout=60)


_B_LINES = ("CHECK SPAN-SCHED", "CHECK SPAN-RELAY", "CHECK SPAN-CLONE3", "CHECK SPAN-MAPFIXED", "CHECK SPAN-TWIN")
_F01_LINES = ("CHECK SPAN-WRITE", "CHECK SPAN-RANDOM", "CHECK SPAN-STAT", "CHECK SPAN-HELPER")


def _verdict(serial, name):
    return ("%s: PASS" % name in serial, "%s: FAIL" % name in serial)


class _BootMixin:
    def assert_only_these_red(self, serial, red):
        for name in _B_LINES:
            passed, failed = _verdict(serial, name)
            if name in red:
                self.assertTrue(failed and not passed, "%s must red under this plant" % name)
            else:
                self.assertTrue(passed and not failed, "%s must still pass under this plant" % name)
        self.assertIn("SPANB-ACTS: FAIL", serial, "the F01B aggregate reds")
        # A3: F01's own lines are independent of every F01B plant
        for name in _F01_LINES:
            self.assertIn("%s: PASS" % name, serial, "%s keeps passing under an F01B plant" % name)
        self.assertIn("SPAN-ACTS: PASS", serial)
        # the planted boot ran on to its end: the plant never drove a site over a crossing span
        self.assertIn("NS-ACTS: PASS", serial, "the namespace self-check after it still ran and passed")
        self.assertIn("SERVE: PASS", serial, "the serve phase ran on to its end")
        self.assertIn("BODY-HALT", serial, "the body reached its orderly halt")


@unittest.skipUnless(GUEST, "SKIP BODY-BOOT: the body run needs the pinned guest (6.8.0-134) + nested qemu over SSH -p 2222")
class TestCleanBootSpanBoundB(unittest.TestCase):
    def test_clean_boot_all_five_f01b_checks_pass(self):
        serial = _serial()
        for name in _B_LINES + _F01_LINES:
            self.assertIn("%s: PASS" % name, serial)
            self.assertNotIn("%s: FAIL" % name, serial)
        self.assertIn("SPANB-ACTS: PASS", serial)
        self.assertIn("SPAN-ACTS: PASS", serial)
        # the F01B lines print right after F01's, in the DISK phase, before the namespace acts
        self.assertLess(serial.index("SPAN-ACTS: PASS"), serial.index("CHECK SPAN-SCHED: PASS"))
        self.assertLess(serial.index("SPANB-ACTS: PASS"), serial.index("NS-ACTS: PASS"))


@unittest.skipUnless(GUEST, "SKIP BODY-BOOT: the body run needs the pinned guest + nested qemu")
class TestA1SchedulerPlant(_BootMixin, unittest.TestCase):
    def test_sched_start_only_plant_reds_span_sched_only(self):
        self.assert_only_these_red(_serial("PLANT_SPAN_SCHED_START_ONLY"), {"CHECK SPAN-SCHED"})


@unittest.skipUnless(GUEST, "SKIP BODY-BOOT: the body run needs the pinned guest + nested qemu")
class TestA2RelayPlants(_BootMixin, unittest.TestCase):
    def test_relay_unbounded_plant_reds_span_relay_only(self):
        self.assert_only_these_red(_serial("PLANT_SPAN_RELAY_UNBOUNDED"), {"CHECK SPAN-RELAY"})

    def test_clone3_unbounded_plant_reds_span_clone3_only(self):
        self.assert_only_these_red(_serial("PLANT_SPAN_CLONE3_UNBOUNDED"), {"CHECK SPAN-CLONE3"})

    def test_mapfixed_unbounded_plant_reds_span_mapfixed_only(self):
        self.assert_only_these_red(_serial("PLANT_SPAN_MAPFIXED_UNBOUNDED"), {"CHECK SPAN-MAPFIXED"})


@unittest.skipUnless(GUEST, "SKIP BODY-BOOT: the body run needs the pinned guest + nested qemu")
class TestA4TwinPlant(_BootMixin, unittest.TestCase):
    def test_twin_start_only_plant_reds_all_five(self):
        self.assert_only_these_red(_serial("PLANT_SPAN_TWIN_START_ONLY"), set(_B_LINES))


@unittest.skipUnless(GUEST, "SKIP BODY-BOOT: the body run needs the pinned guest + nested qemu")
class TestA3FamiliesIndependent(unittest.TestCase):
    def test_f01b_lines_keep_passing_under_f01s_helper_plant(self):
        # F01's helper plant reverts F01's own sites; the F01B lines stand on the twin and do not move, so
        # F01's line-for-line guard (test_f01 A4) still compares equal lines for them.
        serial = _serial("PLANT_SPAN_HELPER_START_ONLY")
        for name in _B_LINES:
            self.assertIn("%s: PASS" % name, serial)
        self.assertIn("SPANB-ACTS: PASS", serial)
        self.assertIn("CHECK SPAN-HELPER: FAIL", serial, "F01's own line reds under its own plant")


# ── A5: the combined interpreter/lwIP bridge, recorded against the pre-F01B tree ────────────────────────
# Measured at HEAD 792d19a89663380e3e994978d06b741ec12e4284 BEFORE any F01B edit (the recipe of
# tests/test_c7_p3b_6c_ii_combined_bridge.py::_build_and_boot; serial kept at
# planning/evidence/F01B-SPAN-BOUND-ENCLOSURE-AND-RELAYS/a5-bridge-serial-pre-f01b.txt). These verdict lines, in
# this order, were the whole outcome; no interpreter fault; no fault at O02's address or instruction.
_BRIDGE_PRE_F01B = (
    "BRIDGE-SEAL: OK (the interpreter image digest matches the seal)",
    "CHECK BRIDGE-BOTH-RESIDENT: PASS",
    "BRIDGE-WORKER-RAN",
    "BRIDGE-WORKER-DONE",
    "PYSOCK-DONE",
    "CHECK BRIDGE-WITNESSED: PASS",
    "CHECK BRIDGE-ROUNDTRIP: PASS",
    "CHECK BRIDGE-INTERP-CONTINUED: PASS",
    "CHECK BRIDGE-KERNEL-HALF: PASS",
    "CHECK BRIDGE-STATES-INTACT: PASS",
    "BRIDGE: PASS",
    "BRIDGE-ACTS: PASS",
    "BODY-HALT",
)
_O02_MARKS = ("BRIDGE-INTERP-FAULT", "BRIDGE: FAIL", "BRIDGE-ACTS: FAIL")
_O02_ADDRS = (re.compile(r"0x0*11ce6a0465\b"), re.compile(r"0x0*55b79f\b"))   # O02's fault address, instruction
_BWD = "/tmp/f01b-bridge-accept"
_BRIDGE = {}
_DSC_SHA = "7c2a3c003375653b24e7f59ea2192a445b3d68c5a61c989ad8eca0a693752b97"
_ORIG_SHA = "3a56474c26be8efe05c6b626a256c67bd9ee3739084e2844a4c989be031e7786"


def _bridge_serial():
    """Build the combined bridge body (BRIDGE=1) from THIS tree and boot it once (one nested qemu at a time)."""
    if "serial" in _BRIDGE:
        return _BRIDGE["serial"]
    tar = subprocess.run(["tar", "-czf", "-", "--exclude=__pycache__", "-C", SRC, "awigos/body"],
                         capture_output=True, timeout=60, check=True)
    subprocess.run(_SSH + ["rm -rf %s && mkdir -p %s/port/arch && tar -xzf - -C %s" % (_BWD, _BWD, _BWD)],
                   input=tar.stdout, capture_output=True, timeout=60, check=True)
    for src_path, dst in ((os.path.join(HERE, "c7_p3b_6c_ii_bridge_worker_glue.c"), _BWD + "/port/bridge_glue.c"),
                          (os.path.join(HERE, "c7_p3b_6b_lwipopts.h"), _BWD + "/port/lwipopts.h")):
        with open(src_path, "rb") as f:
            subprocess.run(_SSH + ["cat > %s" % dst], input=f.read(), capture_output=True, timeout=30, check=True)
    cc_h = (b"#ifndef LWIP_ARCH_CC_H\n#define LWIP_ARCH_CC_H\n#include <stdio.h>\n#include <stdlib.h>\n"
            b"#include <endian.h>\n#define LWIP_PLATFORM_DIAG(x)   do { } while (0)\n"
            b"#define LWIP_PLATFORM_ASSERT(x) do { } while (0)\n#endif\n")
    subprocess.run(_SSH + ["cat > %s/port/arch/cc.h" % _BWD], input=cc_h, capture_output=True, timeout=30, check=True)
    fetch = ("set -e; mkdir -p %s/lwipsrc; cd %s/lwipsrc; apt-get source liblwip-dev >/tmp/aptsrc-f01b.log 2>&1; "
             "sha256sum *.dsc *.orig.tar.* ; ls -d lwip-*/" % (_BWD, _BWD))
    r = subprocess.run(_SSH + [fetch], capture_output=True, timeout=240)
    out = r.stdout.decode(errors="replace")
    assert _DSC_SHA in out and _ORIG_SHA in out, "lwIP source provenance mismatch:\n" + out
    lwip = "%s/lwipsrc/%s" % (_BWD, re.search(r"(lwip-\S+)/", out).group(1))
    script = ("BRIDGE=1 LWIP_SRC=%s GLUE_SRC=%s/port/bridge_glue.c LWIP_PORT=%s/port bash %s/awigos/body/build.sh %s/awigos/body "
              "%s/out >%s/build.log 2>&1 || { echo BUILD-FAILED; tail -12 %s/build.log; exit 0; }\n"
              "%s\n"   # the guest lock (this shell and the qemu it starts hold it), then the one-boot check
              "if pgrep -x qemu-system-x86 >/dev/null; then echo NESTED-BUSY; exit 3; fi\n"
              "timeout --signal=TERM 300 qemu-system-x86_64 -cpu qemu64 -serial stdio -display none -no-reboot "
              "-m 256 -rtc base=utc -kernel %s/out/body.img -initrd %s/out/sealed.img -pidfile %s/out/qemu.pid "
              "</dev/null 2>/dev/null || true\n"
              "%s\n"
              % (lwip, _BWD, _BWD, _BWD, _BWD, _BWD, _BWD, _BWD, _bbg.LOCK_SHELL, _BWD, _BWD, _BWD,
                 _bbg.kill_own(_BWD + "/out/qemu.pid")))
    boot = subprocess.run(_SSH + ["bash -s"], input=script.encode(), capture_output=True,
                          timeout=720 + _bbg.LOCK_WAIT_S)
    if boot.returncode == 3:
        raise AssertionError("another nested qemu is running on the guest; one boot at a time")
    text = boot.stdout.decode(errors="replace").replace("\r", "")
    assert "BUILD-FAILED" not in text, "combined bridge build failed:\n" + text
    _BRIDGE["serial"] = text
    return text


@unittest.skipUnless(GUEST, "SKIP BODY-BOOT: the combined bridge needs the pinned guest + nested qemu")
class TestA5CombinedBridge(unittest.TestCase):
    def test_the_combined_bridge_outcome_is_the_pre_f01b_outcome(self):
        serial = _bridge_serial()
        pos = -1
        for line in _BRIDGE_PRE_F01B:
            self.assertIn(line, serial, "the pre-F01B verdict line is still there: %s" % line)
            at = serial.index(line)
            self.assertGreater(at, pos, "in the same order: %s" % line)
            pos = at
        for mark in _O02_MARKS:
            self.assertNotIn(mark, serial, "no interpreter fault and no bridge fail: %s" % mark)
        for addr in _O02_ADDRS:
            self.assertIsNone(addr.search(serial), "no fault at O02's address or instruction")

    def test_control_the_comparison_sees_a_moved_outcome(self):
        moved = "BRIDGE-INTERP-FAULT vec=0x0e cr2=0x00000011ce6a0465 rip=0x000000000055b79f\nBRIDGE: FAIL\n"
        self.assertTrue(any(m in moved for m in _O02_MARKS), "the recorded O02 shape would be seen")
        self.assertTrue(all(a.search(moved) for a in _O02_ADDRS), "O02's address and instruction would be seen")
        self.assertIsNone(_O02_ADDRS[1].search("rip=0x000000000055b79f0"), "a longer number is not O02's")


# ── A6: no founding move ────────────────────────────────────────────────────────────────────────────────
def _pack_digest(path=PACK):
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()



class TestA6NoFoundingMove(unittest.TestCase):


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
