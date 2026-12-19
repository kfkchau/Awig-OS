# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: test · OS-architecture / trusted-boot
# vocabulary (at bring-up a freestanding kernel body names each sealed released artifact it runs on by hash in
# a row of its own append-only record, and at every later boot re-hashes each against that row; a disagreement
# refuses the start before any governed act, as in the measured-boot literature and the seL4/gVisor/Fuchsia
# work). NON-GOAL: no offensive capability; this battery asserts that the boot REFUSES a handed artifact its
# record does not confirm, and that a fresh record, a matching record and an absent artifact start exactly as
# before. The one planted change is a REAL flipped byte in a copied module file, the standing
# PLANT_WORKER_IMAGE_TAMPER class, proving the refusal; it never crafts a way past it. Validated by building
# and reading a real booted body, never by attack (governance-work-method). Every kernel touch is the guest's
# nested qemu (L11 / EP-00 rule 9 / §A21). Full declaration: SCOPE-STATEMENT.md.
"""O01 — THE BOOT REFUSES BEFORE ANY GOVERNED ACT ON A SEALED-ARTIFACT MISMATCH
(planning/exec/O01-FIX-BOOT-REFUSE-BEFORE-ACTS.md; the reading at board :4778, archi's ruling :4808).

Before O01, when both sealed released artifacts were handed as modules (the core image and the sealed
interpreter), the body re-hashed each against its own record row and PRINTED the verdict; on FAIL the boot
went on into the enclosure, the served acts and the interpreter floor. O01 joins that verdict to the standing
waking law (the running kernel is checked against its definition rows at every waking "or the first act is
refused", founding text since 1.55.0; kernel/boot.py check_kernel_against_rows): on the handed path a FAIL
verdict refuses the start. kmain prints the named refusal and halts with interrupts off, before
enclosure_run() and everything after it. The reference is still the record's own row; a fresh record's first
boot still records it and proceeds; a boot with the artifacts absent never measures and never refuses.

  A1  TestA1MismatchRefuses          a real flipped byte in the CORE module, and separately in the INTERPRETER
                                     module, on a re-boot of a record that holds both rows: the verdict FAIL
                                     is followed by BOOT-REFUSED and BODY-REFUSED-HALT and by NOTHING else (no
                                     enclosure line, no served act, no interpreter floor, no digest); the body
                                     stays halted (qemu alive, the serial unchanged over a settle window).
                                     PLANT_O01_ATTEST_CONTINUES (the pre-fix print-and-continue) -> the tampered
                                     re-boot runs ENCLOSURE-ACTS and SERVE-ACTS -> A1's check reds.
  A2  TestA2GenesisRecordsAndProceeds  a fresh record's first boot with both artifacts writes the two rows (each
                                     the artifact's sha256 as hashed from outside) and runs to BODY-HALT.
                                     PLANT_O01_REFUSE_FIRST_USE (first use treated as a mismatch) -> refused.
  A3  TestA3CleanRebootUnchanged     a re-boot whose two re-hashes match their rows runs to BODY-HALT, line for
                                     line the pre-fix body's re-boot once the time/chance and the build-layout
                                     lines are set aside. PLANT_O01_REFUSE_MATCH (a matching re-boot refused)
                                     -> refused.
  A4  TestA4AbsentArtifactsInert     a one-module boot (the interpreter only) and a zero-module boot never
                                     measure and never refuse; each equals the pre-fix body's boot line for line
                                     under the same set-asides. PLANT_O01_REFUSE_ABSENT -> refused.
  A5  TestA5ReferenceIsTheRecordRow  the compared value is the row the record holds: a tampered re-boot's FAIL
                                     line quotes the genesis row, and a record whose first boot was handed a
                                     DIFFERENT core keeps that core as its reference (the released core is then
                                     refused against it). No compiled-in digest stands in the boot verdict (a
                                     source census, shown to find one when one is put in). The founding pack,
                                     its version, the op population, OP_CHECKS and ATTESTED do not move.

The boot acceptances build and boot in the NESTED guest and skip when the pinned guest is not reachable over
SSH; the source checks run in main. One nested qemu at a time; every boot refuses to start while another runs.
"""

import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, os.pardir))
SRC = os.path.join(ROOT, "src")
BODY = os.path.join(SRC, "awigos", "body")
KMAIN_C = os.path.join(BODY, "kmain.c")
DISKCHECK_C = os.path.join(BODY, "diskcheck.c")
PACK = os.path.join(SRC, "awigos", "founding", "founding-pack.json")
sys.path.insert(0, SRC)

REFUSED_LINE = "BOOT-REFUSED: SEALED-ARTIFACT"
REFUSED_HALT = "BODY-REFUSED-HALT"
# the governed sequence's lines: enclosure_run()'s first line onward, and every verdict kmain prints after it.
GOVERNED = re.compile(r"^(ENCLOSURE|WORKER-IMG|LOAD:|SERVE|FLOOR|MAPS|NET-WORKER|BRIDGE|SOCKET-ACT|"
                      r"ROWS-DIGEST|ROWS-COUNT|BODY-HALT)")


def _read(path):
    with open(path, encoding="utf-8") as f:
        return f.read()


def _code_only(src):
    """The source with every C comment removed (a comment naming a refusal is not a refusal)."""
    src = re.sub(r"/\*.*?\*/", lambda m: "\n" * m.group(0).count("\n"), src, flags=re.S)
    return re.sub(r"//[^\n]*", "", src)


def _func(src, head):
    """The text of the C function whose definition starts with `head`, up to the next top-level close."""
    body = src[src.index(head):]
    return body[:body.index("\n}\n") + 3]


KMAIN_HEAD = "void kmain(uint32_t magic, const struct mb_info *mbi) {"
REFUSE_HEAD = "static void boot_refuse_start(const char *why) {"


def refusal_precedes_governed_acts(kmain_src):
    """True iff, in kmain's code, the handed-path verdict is followed by `if (!sa)` calling boot_refuse_start,
    and all of that sits before `enclosure_run()`. A refusal moved after the governed acts answers False."""
    km = _func(_code_only(kmain_src), KMAIN_HEAD)
    try:
        i_handed = km.index("if (g_core_module_phys != 0) {")
        i_verdict = km.index("int sa = disk_record_sealed_artifacts(", i_handed)
        i_if = km.index("if (!sa) {", i_verdict)
        i_call = km.index("boot_refuse_start(", i_if)
        i_enc = km.index("int enc = enclosure_run();")
    except ValueError:
        return False
    return i_handed < i_verdict < i_if < i_call < i_enc


_HEX64 = re.compile(r"\b[0-9a-fA-F]{64}\b")
_SHA_MACRO = re.compile(r"\b[A-Z0-9_]*SHA256HEX\b")


def compiled_in_references(src):
    """Every 64-hex literal and every *SHA256HEX macro in the source's code (comments removed), as
    (line number, text). The boot verdict compares against the record's row, so this is empty in kmain.c and
    diskcheck.c; a compiled-in expected digest put into either appears here."""
    found = []
    for n, line in enumerate(_code_only(src).splitlines(), 1):
        for m in list(_HEX64.finditer(line)) + list(_SHA_MACRO.finditer(line)):
            found.append((n, m.group(0)))
    return found


# ── the refusal's shape, by source (main; no guest) ────────────────────────────────────────────────────
class TestRefusalSourceShape(unittest.TestCase):
    def test_the_refusal_stands_on_the_handed_path_before_the_governed_acts(self):
        self.assertTrue(refusal_precedes_governed_acts(_read(KMAIN_C)),
                        "a FAIL verdict on the handed path calls boot_refuse_start before enclosure_run()")

    def test_control_the_ordering_check_sees_a_refusal_placed_after_the_governed_acts(self):
        src = _read(KMAIN_C)
        # a known answer: the same kmain with enclosure_run() lifted ABOVE the handed-path block.
        moved = src.replace("    int enc = enclosure_run();\n", "", 1).replace(
            "    if (disk_mounted) {\n", "    int enc = enclosure_run();\n    if (disk_mounted) {\n", 1)
        self.assertNotEqual(moved, src)
        self.assertFalse(refusal_precedes_governed_acts(moved), "the ordering check can fail")

    def test_the_refusal_halts_with_interrupts_off_and_performs_nothing_else(self):
        code = _code_only(_read(KMAIN_C))
        self.assertIn("static void boot_refuse_start(const char *why) __attribute__((noreturn, unused));", code)
        f = _func(code, REFUSE_HEAD)
        self.assertIn('serial_puts("BOOT-REFUSED: ");', f)
        self.assertIn('serial_puts("BODY-REFUSED-HALT\\n");', f)
        self.assertIn("for (;;) {", f)
        self.assertIn('__asm__ volatile("cli; hlt");', f)
        calls = set(re.findall(r"\b([a-z_][a-z0-9_]*)\s*\(", f)) - {"boot_refuse_start", "for", "volatile",
                                                                    "__asm__"}
        self.assertEqual(calls, {"serial_puts"}, "the refusal prints and halts; it performs no act")
        self.assertIn('#define BOOT_REFUSE_SEALED "SEALED-ARTIFACT', code, "the named refusal")

    def test_only_the_named_plant_compiles_the_refusal_out(self):
        km = _func(_code_only(_read(KMAIN_C)), KMAIN_HEAD)
        start = km.index("#ifndef PLANT_O01_ATTEST_CONTINUES")
        block = km[start:km.index("#endif", start)]
        self.assertIn("if (!sa) {", block)
        self.assertIn("boot_refuse_start(BOOT_REFUSE_SEALED);", block)
        self.assertEqual(km.count("if (!sa) {"), 1, "one refusal site")
        # the refusal is not nested in any other conditional: the line before the #ifndef is the verdict print.
        before = km[:start].rstrip().splitlines()[-1].strip()
        self.assertTrue(before.startswith('serial_puts(sa ? "SEALED-ARTIFACT-ACTS: PASS\\n"'), before)

    def test_each_plant_lives_where_it_models_its_wrong_answer(self):
        k, d = _read(KMAIN_C), _read(DISKCHECK_C)
        self.assertIn("#ifdef PLANT_O01_REFUSE_ABSENT", _func(k, KMAIN_HEAD), "A4: the absent path refused")
        sa = _func(d, "int disk_record_sealed_artifacts(")
        genesis = sa[sa.index("if (!have) {"):sa.index("} else {", sa.index("if (!have) {"))]
        recheck = sa[sa.index("} else {", sa.index("if (!have) {")):]
        self.assertIn("#ifdef PLANT_O01_REFUSE_FIRST_USE", genesis, "A2: first use treated as a mismatch")
        self.assertIn("#ifdef PLANT_O01_REFUSE_MATCH", recheck, "A3: a matching re-boot treated as one")
        self.assertIn("#ifndef PLANT_O01_ATTEST_CONTINUES", _func(k, KMAIN_HEAD), "A1: the refusal reverted")


class TestA5ReferenceSource(unittest.TestCase):
    def test_the_recheck_compares_the_fresh_digest_to_the_row_read_from_the_record(self):
        d = _read(DISKCHECK_C)
        find = _func(d, "static int sa_find_row(const char *prefix, char out_hex[64]) {")
        self.assertIn('struct bfs_entry *e = fs_find("record");', find, "the rows are read off the record")
        self.assertIn("fs_record_read(sec, buf, sizeof(buf), &blen)", find)
        rc = _func(d, "static int sa_recheck_row(const char *name, const char *prefix, const uint8_t digest[32]) {")
        self.assertIn("if (!sa_find_row(prefix, stored)) {", rc)
        self.assertIn("int match = mem_eq(fresh, stored, 64);", rc, "the fresh digest against the stored row")
        self.assertIn("extern int disk_record_sealed_artifacts(uint64_t core_phys, uint64_t core_len,",
                      _read(KMAIN_C), "the verdict's shape is unchanged")

    def test_no_compiled_in_reference_stands_in_the_boot_verdict(self):
        self.assertEqual(compiled_in_references(_read(KMAIN_C)), [])
        self.assertEqual(compiled_in_references(_read(DISKCHECK_C)), [])

    def test_control_the_census_finds_a_compiled_in_reference(self):
        d = _read(DISKCHECK_C).replace(
            "int match = mem_eq(fresh, stored, 64);",
            'int match = mem_eq(fresh, "' + "ab" * 32 + '", 64);', 1)
        self.assertEqual(len(compiled_in_references(d)), 1, "a compiled-in expected digest is found")
        k = _read(KMAIN_C).replace("int sa = disk_record_sealed_artifacts(",
                                   "int sa = CORE_IMG_SHA256HEX[0] && disk_record_sealed_artifacts(", 1)
        self.assertEqual(len(compiled_in_references(k)), 1, "a build-time expected digest macro is found")


# ── the nested-guest bridge (isolated per-unit scratch; every boot the guest's nested qemu, one at a time) ──
_KEY = "<HOME><KEYPATH>"
_SSH = ["<SSH-INVOCATION>", "-i", _KEY, "-o", "StrictHostKeyChecking=no",
        "-o", "UserKnownHostsFile=/dev/null", "-o", "ConnectTimeout=15", "-o", "BatchMode=yes",
        "-o", "LogLevel=ERROR", "<GUEST>"]
_WD = "/tmp/o01-accept"
_TESTS_DIR = os.path.dirname(os.path.abspath(__file__))   # tests/: the shared body-boot guard
if _TESTS_DIR not in sys.path:
    sys.path.append(_TESTS_DIR)
import body_boot_guard as _bbg  # noqa: E402  one body boot at a time; cleanup stops only its own
# -cpu qemu64 (SSE2, no AVX — the body keeps CR4.OSXSAVE clear); -m 256 == the PMM cap (the P5 recipe).
_QEMU = "qemu-system-x86_64 -cpu qemu64 -display none -no-reboot -m 256 -rtc base=utc"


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
_BUILT = {}
_BOOTS = {}
_DISKS = {}


def _ssh(cmd, timeout=60, check=False, data=None):
    return subprocess.run(_SSH + [cmd], input=data, capture_output=True, timeout=timeout, check=check)


def _seed():
    if _SEEDED["done"]:
        return
    tar = subprocess.run(["tar", "-czf", "-", "--exclude=__pycache__", "-C", SRC, "awigos/body", "awigos/bridge", "awigos/founding"],
                         capture_output=True, timeout=180, check=True)
    _ssh("rm -rf %s && mkdir -p %s/src" % (_WD, _WD), timeout=60, check=True)
    _ssh("tar -xzf - -C %s/src" % _WD, timeout=180, check=True, data=tar.stdout)
    _SEEDED["done"] = True


def _build(tag, fault="", interp=True):
    """Build the body on the guest into <WD>/out-<tag>. interp=True is the RELEASED two-module configuration:
    build.sh stages the sealed interpreter (sealed.img) and the core (core.img, a verbatim copy of body.img).
    interp=False is the plain worker body the zero-module boots run. Returns (out, sha256 by artifact)."""
    if tag in _BUILT:
        return _BUILT[tag]
    _seed()
    out = "%s/out-%s" % (_WD, tag)
    env = "INTERP=1 " if interp else ""
    b = _ssh("cd %s/src/awigos && %sbash body/build.sh body %s %s" % (_WD, env, out, fault), timeout=900)
    if b.returncode != 0:
        raise AssertionError("guest build %s failed: %s" % (tag, b.stderr.decode(errors="replace")[-3000:]))
    names = ["body.img", "core.img"] + (["sealed.img"] if interp else [])
    h = _ssh("cd %s && sha256sum %s" % (out, " ".join(names)), timeout=60, check=True)
    sha = {}
    for line in h.stdout.decode().splitlines():
        digest, name = line.split()
        sha[name] = digest
    _BUILT[tag] = (out, sha)
    return _BUILT[tag]


def _mkdisk(tag):
    img = "%s/disk-%s.img" % (_WD, tag)
    m = _ssh("cd %s && PYTHONPATH=%s/src python3 src/awigos/body/mkdisk.py %s" % (_WD, _WD, img), timeout=120)
    if m.returncode != 0:
        raise AssertionError("guest mkdisk failed: " + m.stderr.decode(errors="replace"))
    _DISKS[tag] = img
    return img


def _copy_disk(src_img, tag):
    img = "%s/disk-%s.img" % (_WD, tag)
    _ssh("cp %s %s" % (src_img, img), timeout=120, check=True)
    _DISKS[tag] = img
    return img


def _tamper(out, src_name, dst_name, off):
    """Copy <out>/<src_name> to <out>/<dst_name> with ONE byte flipped: a real changed byte in the module file
    (the PLANT_WORKER_IMAGE_TAMPER class, L19). The -kernel body.img is untouched, so the body boots and its
    re-check meets the changed MODULE. Returns the sha256 of the changed file, taken from outside."""
    _ssh("cd %s && python3 -c \"b=bytearray(open('%s','rb').read()); b[%d]^=0xff; open('%s','wb').write(bytes(b))\""
         % (out, src_name, off, dst_name), timeout=60, check=True)
    h = _ssh("sha256sum %s/%s" % (out, dst_name), timeout=30, check=True)
    return h.stdout.decode().split()[0]


def _boot(out, img, modules, tag, markers, wait_s, settle_s=0, drop_disk=True):
    """Boot the body in a NESTED qemu inside the guest: -kernel <out>/body.img, the module files as one
    comma-joined -initrd (none for a zero-module boot), `img` as the IDE disk, serial to a guest FILE. Poll
    until any of `markers` appears or qemu exits; then wait `settle_s` more seconds (a halted body writes
    nothing further). Returns {serial_at_marker, serial, alive}: `alive` is qemu still running after the settle
    (a body halted in place, not one that crashed out under -no-reboot). One nested qemu at a time. The disk
    is removed after the read unless a later re-boot copies it (drop_disk=False, the genesis disks)."""
    if tag in _BOOTS:
        return _BOOTS[tag]
    ser = "%s/serial-%s.txt" % (_WD, tag)
    pidf = "%s/qemu-%s.pid" % (_WD, tag)
    initrd = ("-initrd \"%s\" " % ",".join("%s/%s" % (out, m) for m in modules)) if modules else ""
    # the guest lock first (a locked boot of another session is WAITED for); then the one-boot check, now
    # made under the lock, refuses only an unlocked nested qemu; the qemu inherits the lock
    busy = _ssh(_bbg.LOCK_SHELL + "pgrep -x qemu-system-x86 >/dev/null && { echo BUSY; exit 3; }; "
         "rm -f %s %s; setsid timeout --signal=KILL %d %s -serial file:%s -kernel %s/body.img %s"
         "-drive file=%s,format=raw,if=ide,index=0 -pidfile %s </dev/null >/dev/null 2>&1 & "
         "sleep 2; echo launched" % (ser, pidf, wait_s + settle_s + 90, _QEMU, ser, out, initrd, img, pidf),
         timeout=60 + _bbg.LOCK_WAIT_S)
    if b"BUSY" in busy.stdout:
        raise AssertionError("another nested qemu is running on the guest; one boot at a time")
    alt = "|".join(markers)                          # plain words and dashes: no escaping needed in an ERE
    deadline = time.time() + wait_s
    while time.time() < deadline:
        r = _ssh("grep -qE '%s' %s 2>/dev/null && echo HIT; "
                 "[ -f %s ] && kill -0 $(cat %s) 2>/dev/null && echo RUNNING; true" % (alt, ser, pidf, pidf),
                 timeout=30)
        if b"HIT" in r.stdout or b"RUNNING" not in r.stdout:
            break
        time.sleep(2)
    first = _ssh("cat %s 2>/dev/null" % ser, timeout=30).stdout.decode(errors="replace").replace("\r", "")
    if settle_s:
        time.sleep(settle_s)
    r = _ssh("[ -f %s ] && kill -0 $(cat %s) 2>/dev/null && echo ALIVE; cat %s 2>/dev/null; "
             "%s" % (pidf, pidf, ser, _bbg.kill_own(pidf)), timeout=30)
    if drop_disk:
        _ssh("sleep 1; rm -f %s" % img, timeout=30)
    text = r.stdout.decode(errors="replace").replace("\r", "")
    alive = text.startswith("ALIVE\n")
    serial = text[len("ALIVE\n"):] if alive else text
    _BOOTS[tag] = {"serial_at_marker": first, "serial": serial, "alive": alive}
    return _BOOTS[tag]


def tearDownModule():
    if GUEST:
        # stop any qemu this module started (by its own pidfiles), then remove the disk copies (64 MiB each);
        _ssh("%s; rm -f %s/disk-*.img; true" % (_bbg.kill_own_under(_WD), _WD), timeout=60)
        # remove this module's OWN scratch folder, by its exact path, its boots stopped first [C7-MAINT-BODY-TEST-REMOVES-ITS-SCRATCH]
        _ssh(_bbg.remove_own(_WD), timeout=120)


# ── the serial, read ────────────────────────────────────────────────────────────────────────────────────
_FULL = ("BODY-HALT", REFUSED_HALT)                  # a boot run to its end, or to the refusal
_GOVERNED_STARTED = ("SERVE-ACTS", REFUSED_HALT)     # enough to show the governed sequence ran (or was refused)


def refused_before_governed_acts(serial):
    """The A1 predicate: the handed-path verdict FAIL, then the named refusal, then the refused halt, and
    NOTHING after it; no line of the governed sequence anywhere in the boot."""
    lines = [ln for ln in serial.splitlines() if ln.strip()]
    if len(lines) < 3 or lines[-1] != REFUSED_HALT or not lines[-2].startswith(REFUSED_LINE):
        return False
    if lines[-3] != "SEALED-ARTIFACT-ACTS: FAIL":
        return False
    return not any(GOVERNED.match(ln) for ln in lines)


def refused(serial):
    """Any refusal of the start, wherever it stands (what a wrong-refusal plant produces)."""
    return REFUSED_LINE in serial and REFUSED_HALT in serial


def proceeded(serial):
    """The governed sequence ran: the enclosure and the served acts passed, and no refusal was printed."""
    return ("ENCLOSURE-ACTS: PASS" in serial and "SERVE-ACTS: PASS" in serial
            and not refused(serial))


def ran_to_its_end(serial):
    return proceeded(serial) and "FLOOR3C-ACTS: PASS" in serial and "BODY-HALT" in serial.splitlines()


def genesis_rows(serial):
    """{artifact: sha256 hex} from the bring-up 'SEALED-ARTIFACT WROTE:' lines (as read back off the record)."""
    return {m.group(1): m.group(2) for m in re.finditer(
        r"SEALED-ARTIFACT WROTE: sealed-artifact artifact=(\w+) sha256=([0-9a-f]{64}) \[readback=ok\]", serial)}


def recheck(serial, name):
    """('PASS'|'FAIL', row_hex, got_hex) for a re-check line, or (None, None, None)."""
    mp = re.search(r"SEALED-ARTIFACT %s: PASS \(sha256=([0-9a-f]{64}) matches its row\)" % name, serial)
    if mp:
        return "PASS", mp.group(1), mp.group(1)
    mf = re.search(r"SEALED-ARTIFACT %s: FAIL \(row=([0-9a-f]{64}) got=([0-9a-f]{64})\)" % name, serial)
    if mf:
        return "FAIL", mf.group(1), mf.group(2)
    return None, None, None


# Lines set aside by the line-for-line comparisons: only those that carry the time or chance (measured: the
# wall clock, the two entropy draws, the clock row's epoch, the two clock_gettime answers; the tick count is a
# timing fact too). A sealed-artifact line keeps its verdict word and loses only the hash, because the core
# module IS each build's own body.img, so its hash differs between the fixed build and the pre-fix plant.
# Nothing else is set aside: the module lines, the free-frame counts and every verdict are compared as they are.
_VARIES = (
    re.compile(r"^(WALLCLOCK|ENTROPY-A|ENTROPY-B|TICKS): "),                        # the time; chance
    # C8 P19b (i) RE-POINT, board :5282: the clock row moved to the JSON shape (archi :5251); block/
    # network are unaffected here (same tree, same identity, only the clock epoch varies between boots).
    re.compile(r'^DEVICE-DISCOVERY: \{"payload":\{"kind":"device-discovery","device":"clock"'),      # carries the epoch
    re.compile(r"^SERVE-ROW seq=0x[0-9a-f]+ num=0x000000e4 "),                      # clock_gettime: the time
    re.compile(r"^PMM: init, free frames="),                                        # build layout (F01C, mtr :5037)
)


def _stable(serial):
    out = []
    for ln in serial.splitlines():
        if any(p.search(ln) for p in _VARIES):
            continue
        if ln.startswith("SEALED-ARTIFACT"):
            ln = _HEX64.sub("<sha256>", ln)                                         # the build's own hash
        out.append(ln)
    return out


# ── the scenarios (each built and booted ONCE per run and memoised, so a genesis disk is formatted once and
# every re-boot copies the record that genesis wrote) ─────────────────────────────────────────────────────
_SCEN = {}


def _once(key, fn):
    if key not in _SCEN:
        _SCEN[key] = fn()
    return _SCEN[key]


def _released(tag, fault=""):
    return _build(tag, fault, interp=True)


def _genesis(build_tag, fault="", markers=_FULL, wait_s=420):
    """A fresh record's first boot with BOTH sealed artifacts (the released two-module invocation). The disk
    is kept: every re-boot of this build copies the record this boot wrote."""
    def run():
        out, sha = _released(build_tag, fault)
        img = _mkdisk("genesis-" + build_tag)
        b = _boot(out, img, ["sealed.img", "core.img"], "genesis-" + build_tag, markers, wait_s,
                  drop_disk=False)
        return out, sha, img, b
    return _once(("genesis", build_tag), run)


def _reboot(build_tag, genesis_img, modules, tag, markers, wait_s=420, settle_s=0):
    def run():
        out, _sha = _BUILT[build_tag]
        img = _copy_disk(genesis_img, tag)
        return _boot(out, img, modules, tag, markers, wait_s, settle_s)
    return _once(("reboot", tag), run)


def _clean_genesis():
    return _genesis("clean")


def _tampered_reboot(which):
    def run():
        out, sha, g_img, g = _clean_genesis()
        if which == "core":
            _tamper(out, "core.img", "core-tampered.img", 3000)
            modules = ["sealed.img", "core-tampered.img"]
        else:
            _tamper(out, "sealed.img", "sealed-tampered.img", 4000)
            modules = ["sealed-tampered.img", "core.img"]
        return _reboot("clean", g_img, modules, "tamper-%s-clean" % which,
                       ("BODY-REFUSED-HALT", "ENCLOSURE-ACTS"), wait_s=240, settle_s=15)
    return _once(("tamper", which), run)


_SKIP = "SKIP BODY-BOOT: the body run needs the pinned guest (6.8.0-134) + nested qemu over SSH -p 2222"


# ── A1: a handed artifact its record does not confirm refuses the start before any governed act ──────────
@unittest.skipUnless(GUEST, _SKIP)
class TestA1MismatchRefuses(unittest.TestCase):
    def _assert_refused(self, name, other, boot):
        s = boot["serial"]
        state, row, got = recheck(s, name)
        self.assertEqual(state, "FAIL", "the tampered %s's re-check reds:\n%s" % (name, s[-1500:]))
        self.assertNotEqual(row, got)
        self.assertEqual(recheck(s, other)[0], "PASS", "the other artifact still matches its row")
        self.assertTrue(refused_before_governed_acts(s),
                        "FAIL, then BOOT-REFUSED, then BODY-REFUSED-HALT, and nothing after:\n" + s[-1500:])
        self.assertNotIn("ENCLOSURE-ACTS", s)
        self.assertNotIn("SERVE-ACTS", s)
        self.assertNotIn("FLOOR3C", s)
        self.assertNotIn("ROWS-DIGEST", s)
        # the body is halted in place: qemu still running after the settle, and the serial did not grow.
        self.assertTrue(boot["alive"], "the refused body halts in place (qemu alive), it does not crash out")
        self.assertEqual(boot["serial_at_marker"], s, "nothing was written during the settle window")

    def test_a_tampered_core_refuses_the_start_before_any_governed_act(self):
        self._assert_refused("CORE", "INTERP", _tampered_reboot("core"))

    def test_a_tampered_interpreter_refuses_the_start_before_any_governed_act(self):
        self._assert_refused("INTERP", "CORE", _tampered_reboot("interp"))

    def test_plant_print_and_continue_runs_the_governed_acts_on_a_tampered_reboot(self):
        # PLANT_O01_ATTEST_CONTINUES restores the pre-fix print-and-continue. Its own genesis, then the same
        # real flipped byte in its core: the verdict FAILs and the boot runs on into the governed acts.
        out, sha, g_img, g = _genesis("continues", "PLANT_O01_ATTEST_CONTINUES")
        self.assertTrue(ran_to_its_end(g["serial"]), "the plant's genesis runs to its end")
        _once(("tamper-file", "continues"), lambda: _tamper(out, "core.img", "core-tampered.img", 3000))
        b = _reboot("continues", g_img, ["sealed.img", "core-tampered.img"], "tamper-core-continues",
                    ("BODY-REFUSED-HALT", "SERVE-ACTS"), wait_s=240)
        s = b["serial"]
        self.assertEqual(recheck(s, "CORE")[0], "FAIL")
        self.assertIn("SEALED-ARTIFACT-ACTS: FAIL", s)
        self.assertIn("ENCLOSURE-ACTS: PASS", s, "the tampered boot proceeds into the governed acts")
        self.assertFalse(refused_before_governed_acts(s), "A1's check reds under the plant")


# ── A2: a fresh record's first boot records the reference and proceeds ───────────────────────────────────
@unittest.skipUnless(GUEST, _SKIP)
class TestA2GenesisRecordsAndProceeds(unittest.TestCase):
    def test_a_fresh_records_first_boot_records_both_rows_and_runs_to_its_end(self):
        out, sha, g_img, g = _clean_genesis()
        s = g["serial"]
        self.assertRegex(s, r"MODULE: count=0x0*2 ", "both sealed artifacts handed")
        self.assertEqual(genesis_rows(s), {"core": sha["core.img"], "interpreter": sha["sealed.img"]},
                         "each row is the artifact's sha256 as hashed from outside:\n" + s[-1500:])
        self.assertEqual(sha["core.img"], sha["body.img"], "the core is the released body image")
        self.assertIn("SEALED-ARTIFACT-COUNT: 0x00000002", s)
        self.assertIn("SEALED-ARTIFACT-ACTS: PASS", s)
        self.assertTrue(ran_to_its_end(s), "first use is not a mismatch: the boot runs to BODY-HALT")

    def test_plant_first_use_treated_as_a_mismatch_is_refused(self):
        out, sha, g_img, g = _genesis("refuse-first-use", "PLANT_O01_REFUSE_FIRST_USE")
        s = g["serial"]
        self.assertEqual(set(genesis_rows(s)), {"core", "interpreter"}, "the rows were written")
        self.assertTrue(refused(s), "under the plant the first use is refused")
        self.assertFalse(proceeded(s), "A2's check reds under the plant")


# ── A3: a re-boot whose re-hashes match their rows proceeds unchanged ────────────────────────────────────
def _clean_reboot(build_tag):
    if build_tag == "clean":
        out, sha, g_img, g = _clean_genesis()
    else:
        out, sha, g_img, g = _genesis("continues", "PLANT_O01_ATTEST_CONTINUES")
    return _reboot(build_tag, g_img, ["sealed.img", "core.img"], "reboot-" + build_tag, _FULL)


@unittest.skipUnless(GUEST, _SKIP)
class TestA3CleanRebootUnchanged(unittest.TestCase):
    def test_a_matching_reboot_runs_to_its_end(self):
        s = _clean_reboot("clean")["serial"]
        self.assertEqual(recheck(s, "CORE")[0], "PASS", s[-1500:])
        self.assertEqual(recheck(s, "INTERP")[0], "PASS")
        self.assertIn("SEALED-ARTIFACT-ACTS: PASS", s)
        self.assertTrue(ran_to_its_end(s))

    def test_a_matching_reboot_equals_the_pre_fix_reboot_line_for_line(self):
        now, pre = _stable(_clean_reboot("clean")["serial"]), _stable(_clean_reboot("continues")["serial"])
        self.assertGreater(len(now), 100, "a whole boot was compared, not a fragment")
        self.assertIn("FLOOR3C-ACTS: PASS", now)
        self.assertEqual(now, pre)

    def test_control_the_comparison_sees_a_changed_line(self):
        s = _clean_reboot("clean")["serial"]
        self.assertNotEqual(_stable(s), _stable(s.replace("SERVE-ACTS: PASS", "SERVE-ACTS: PASX", 1)))
        self.assertNotEqual(_stable(s), _stable(s.replace("SEALED-ARTIFACT CORE: PASS",
                                                          "SEALED-ARTIFACT CORE: FAIL", 1)),
                            "a set-aside hash never hides the verdict word beside it")

    def test_plant_a_matching_reboot_refused(self):
        out, sha, g_img, g = _genesis("refuse-match", "PLANT_O01_REFUSE_MATCH", markers=_GOVERNED_STARTED)
        self.assertTrue(proceeded(g["serial"]), "the plant leaves first use alone: its genesis proceeds")
        b = _reboot("refuse-match", g_img, ["sealed.img", "core.img"], "reboot-refuse-match", _FULL)
        s = b["serial"]
        self.assertEqual(recheck(s, "CORE")[0], "PASS")
        self.assertEqual(recheck(s, "INTERP")[0], "PASS")
        self.assertTrue(refused(s), "under the plant a matching re-boot is refused")
        self.assertFalse(proceeded(s), "A3's check reds under the plant")


# ── A4: a boot with the sealed artifacts absent never measures and never refuses ─────────────────────────
def _one_module(build_tag, fault=""):
    def run():
        out, sha = _released(build_tag, fault)
        img = _mkdisk("one-module-" + build_tag)
        return _boot(out, img, ["sealed.img"], "one-module-" + build_tag, _FULL, 420)
    return _once(("one-module", build_tag), run)


def _zero_module(build_tag, fault=""):
    def run():
        out, sha = _build(build_tag, fault, interp=False)
        img = _mkdisk("zero-module-" + build_tag)
        return _boot(out, img, [], "zero-module-" + build_tag, _FULL, 120)
    return _once(("zero-module", build_tag), run)


@unittest.skipUnless(GUEST, _SKIP)
class TestA4AbsentArtifactsInert(unittest.TestCase):
    def test_a_one_module_boot_is_inert_and_equals_the_pre_fix_boot(self):
        s = _one_module("clean")["serial"]
        self.assertRegex(s, r"(?m)^MODULE: count=0x0*1 ", "the sealed interpreter only, no core")
        self.assertNotRegex(s, r"(?m)^CORE-MODULE: ")
        self.assertNotIn("SEALED-ARTIFACT", s, "no measurement")
        self.assertFalse(refused(s), "no refusal")
        self.assertTrue(ran_to_its_end(s))
        pre = _one_module("continues", "PLANT_O01_ATTEST_CONTINUES")["serial"]
        self.assertEqual(_stable(s), _stable(pre), "line for line the pre-fix one-module boot")

    def test_a_zero_module_boot_is_inert_and_equals_the_pre_fix_boot(self):
        s = _zero_module("plain-clean")["serial"]
        # the module capture's own lines start the line ("SERVE CHECK REFUSAL-MODULE: PASS" is a served check).
        self.assertNotRegex(s, r"(?m)^(CORE-)?MODULE: ", "no module handed")
        self.assertNotIn("SEALED-ARTIFACT", s)
        self.assertFalse(refused(s))
        self.assertTrue(proceeded(s) and "BODY-HALT" in s.splitlines(), s[-1200:])
        pre = _zero_module("plain-continues", "PLANT_O01_ATTEST_CONTINUES")["serial"]
        self.assertGreater(len(_stable(s)), 100)
        self.assertEqual(_stable(s), _stable(pre), "line for line the pre-fix zero-module boot")

    def test_plant_an_absent_artifact_boot_refused(self):
        s = _zero_module("plain-refuse-absent", "PLANT_O01_REFUSE_ABSENT")["serial"]
        self.assertTrue(refused(s), "under the plant an absent-artifact boot is refused")
        self.assertFalse(proceeded(s), "A4's check reds under the plant")


# ── A5: the reference is the record's own row; no founding move ──────────────────────────────────────────
@unittest.skipUnless(GUEST, _SKIP)
class TestA5ReferenceIsTheRecordRow(unittest.TestCase):
    def test_the_refused_verdict_quotes_the_row_the_genesis_wrote(self):
        out, sha, g_img, g = _clean_genesis()
        s = _tampered_reboot("core")["serial"]
        state, row, got = recheck(s, "CORE")
        self.assertEqual(row, genesis_rows(g["serial"])["core"], "compared against the row on the record")
        self.assertEqual(row, sha["core.img"])
        self.assertNotEqual(got, row)

    def test_a_record_founded_on_another_core_keeps_that_core_as_its_reference(self):
        # the same released body, a FRESH record whose first boot is handed a core one byte off the released
        # image: first use records what it measured and proceeds (no external root is claimed; archi :4808).
        # Re-booting that record with the RELEASED core is then refused: the reference is the record's row,
        # not the released image's hash held anywhere else.
        out, sha = _released("clean")
        other = _once(("tamper-file", "other"), lambda: _tamper(out, "core.img", "core-other.img", 2000))
        img = _once(("disk", "genesis-other-core"), lambda: _mkdisk("genesis-other-core"))
        g = _boot(out, img, ["sealed.img", "core-other.img"], "genesis-other-core", _GOVERNED_STARTED, 240,
                  drop_disk=False)
        self.assertEqual(genesis_rows(g["serial"]).get("core"), other, g["serial"][-1500:])
        self.assertTrue(proceeded(g["serial"]), "first use is recorded and proceeds")
        b = _reboot("clean", img, ["sealed.img", "core.img"], "reboot-released-on-other",
                    ("BODY-REFUSED-HALT", "ENCLOSURE-ACTS"), wait_s=240, settle_s=10)
        state, row, got = recheck(b["serial"], "CORE")
        self.assertEqual((state, row, got), ("FAIL", other, sha["core.img"]))
        self.assertTrue(refused_before_governed_acts(b["serial"]), b["serial"][-1500:])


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
