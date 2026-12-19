# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: test · OS-architecture / trusted-boot
# vocabulary (a freestanding kernel body takes the first boot module as the sealed image BY POSITION; a module
# whose own leading bytes name another kind of module, standing there, is refused by name before any governed
# act, on every image that would take it as the sealed image — a boot loader handing a freestanding kernel an
# ordered module list, as in the seL4/gVisor/Fuchsia literature). NON-GOAL: no offensive capability; this
# battery boots a REAL nested body with a module list in the wrong order and reads its real serial output,
# never a simulated boot. Validated by building and reading a real booted body, never by attack
# (governance-work-method). Every kernel touch is the guest's nested qemu (L11 / EP-00 rule 9 / §A21).
# Full declaration: SCOPE-STATEMENT.md.
"""C9-MAINT-8 acceptance A1-A3 — THE FIRST MODULE SLOT REFUSES A CONTENT MAGIC ON EVERY IMAGE
(planning/exec/C9-MAINT-8-THE-FIRST-MODULE-SLOT-REFUSES-A-CONTENT-MAGIC-ON-EVERY-IMAGE.md, re-mint 1, sha256
561c8797a7712b77485c515ee57f8111f27a2092dcb2d0a8d00d8cd704a79ff6; archi's ruling F1 (A) at :6455, countersign :6503).

C9-MAINT-4 guarded the module scan's one positional slot in the GRANT image only: on every other image a module
carrying a content magic first was taken as the sealed image by position, the boot ran past the scan into governed
acts, and two sealed-artifact rows were written to the record before the floor refused the seal (A0 (ii): measured
on the LEDGER image with a tree-magic module first). The same refusal text now stands on every image.

  A1  the worker (GOVWORK1), tree (GOVPROB1) and segment (GOVSEGM1) magics at slot 0 are each refused by name on
      the LEDGER image and on the plain image, before any governed act: the refusal line, BODY-REFUSED-HALT, no
      `MODULE: count=` line, no SEALED-ARTIFACT line, and the record disk byte-identical (no row written). The
      guest magic (GOVGUES1) at slot 0 is refused by the same text when a core module is also handed; a guest
      ALONE at slot 0 (the P3e and P3f shape) boots to its halt as it did. The GRANT image's own four refusals
      are held by C9-MAINT-4's tests, unedited, re-run on the guest at A3.
  A2  PLANT_SLOT0_UNGUARDED (the existing name, now removing the guard from every image) reds the LEDGER
      refusal and the hole reappears; PLANT_SLOT0_GUEST_ALONE_REFUSED widens the guest condition and reds the
      guest-alone predicate. Each plant has its unplanted control, green on the same boot.
  A3  the control boots print what they printed before the edit, and the static facts hold: no new src file,
      ATTESTED_MEMBERS 93, src/awigos/body 34 files.

THE TEXT HELD STATICALLY: the guard stands in the text a non-GRANT image compiles (outside every
`#ifdef WORKER_MODULE`), before mods[0] is taken; the two plants live only inside the marked guard regions.

Every boot is one nested TCG qemu under the guest's one-boot lock and under a ceiling DERIVED from this unit's own
control boot (planning/evidence/C9-MAINT-8-.../A0-ceilings.txt). The guest-driven classes skip when the pinned guest
is not reachable, including under the sweep's `nossh` shim and AWIGOS_GUEST_BLOCKED=1.

Usage (guest-driven, from the repo root):
    PYTHONPATH=src:tests python3 -m unittest tests.test_c9_maint8_the_first_module_slot_refuses_on_every_image -v
"""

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
EVID = os.path.join(ROOT, "planning", "evidence", "C9-MAINT-8-THE-FIRST-MODULE-SLOT-REFUSES-A-CONTENT-MAGIC-ON-EVERY-IMAGE")
if HERE not in sys.path:
    sys.path.append(HERE)
import body_boot_guard as _bbg  # noqa: E402  one nested body boot at a time (the guest lock), own-pid cleanup

_KEY = os.path.expanduser("<KEYPATH>")
_SSH = ["<SSH-INVOCATION>", "-i", _KEY, "-o", "StrictHostKeyChecking=no", "-o", "UserKnownHostsFile=/dev/null",
        "-o", "LogLevel=ERROR", "-o", "ConnectTimeout=15", "-o", "BatchMode=yes", "<GUEST>"]
_WD = "/tmp/c9m8-accept"          # this unit's OWN guest scratch folder, removed in tearDownModule
_QEMU = "qemu-system-x86_64 -cpu qemu64 -display none -no-reboot -m 256 -rtc base=utc"
_HALTS = ("BODY-HALT", "BODY-REFUSED-HALT")
GUEST_FIXTURE = os.path.join(HERE, "fixtures", "c9_p3c_guest", "build.sh")


def _guest_reachable():
    if os.environ.get("AWIGOS_GUEST_BLOCKED") == "1":
        return False
    try:
        r = subprocess.run(_SSH + ["uname -r; command -v qemu-system-x86_64 >/dev/null && echo QEMU; "
                                   "command -v gcc >/dev/null && echo GCC; command -v python3.12 >/dev/null && echo PY"],
                           capture_output=True, timeout=25)
    except Exception:
        return False
    out = r.stdout.decode(errors="replace")
    return r.returncode == 0 and "6.8.0-134-generic" in out and "QEMU" in out and "GCC" in out and "PY" in out


GUEST = _guest_reachable()
_SEEDED = {"done": False}
_BUILT = {}
_BOOTS = {}
_FILES = {}
_GRANT_USED = {"done": False}


def _ssh(cmd, timeout=120, data=None):
    return subprocess.run(_SSH + [cmd], input=data, capture_output=True, timeout=timeout)


def _seed():
    """Tar the LIVE src/ + tests/ onto the guest as <_WD>/tree (build.sh compiles from src/awigos/body; mkdisk reads src)."""
    if _SEEDED["done"]:
        return
    data = subprocess.run(["tar", "-czf", "-", "--exclude=__pycache__", "-C", ROOT, "src", "tests"],
                          capture_output=True, timeout=180, check=True).stdout
    r = _ssh("rm -rf %s && mkdir -p %s/tree && tar -xzf - -C %s/tree" % (_WD, _WD, _WD), timeout=240, data=data)
    assert r.returncode == 0, "guest seed failed: " + r.stderr.decode(errors="replace")
    _SEEDED["done"] = True


def _build(key, kind, fault=""):
    """A body build into <_WD>/out-<key> in the guest: kind 'plain' (no flag) or 'ledger' (LEDGER=1). `fault` is
    build.sh's one -D<FAULT> word (a plant). Cached per key."""
    if key in _BUILT:
        return _BUILT[key]
    _seed()
    out = "%s/out-%s" % (_WD, key)
    env = {"plain": "", "ledger": "LEDGER=1 "}[kind]
    r = _ssh("cd %s/tree/src/awigos && %sbash body/build.sh body %s '%s' > %s.log 2>&1" % (_WD, env, out, fault, out), timeout=900)
    if r.returncode != 0:
        tail = _ssh("tail -40 %s.log" % out, timeout=30).stdout.decode(errors="replace")
        raise AssertionError("guest %s build (%s) failed:\n%s" % (kind, key, tail))
    _BUILT[key] = out
    return out


def _mkdisk(tag):
    """A FRESH record disk laid by mkdisk.py in the guest (the default image, as test_o01 lays one)."""
    _seed()
    img = "%s/disk-%s.img" % (_WD, tag)
    r = _ssh("cd %s/tree && PYTHONPATH=src python3 src/awigos/body/mkdisk.py %s" % (_WD, img), timeout=180)
    if r.returncode != 0:
        raise AssertionError("guest mkdisk failed: " + r.stderr.decode(errors="replace"))
    return img


def _magic_file(magic):
    """A guest file of the 8 magic bytes + 4088 zero bytes: the scan reads only the leading 8 bytes, so magic
    plus padding stands in a module position (C9-MAINT-4's A3 (d) form)."""
    if magic in _FILES:
        return _FILES[magic]
    _ssh("mkdir -p %s" % _WD, timeout=30)
    path = "%s/magic-%s.bin" % (_WD, magic)
    r = _ssh("printf %s > %s && head -c 4088 /dev/zero >> %s" % (magic, path, path), timeout=30)
    assert r.returncode == 0, r.stderr.decode(errors="replace")
    _FILES[magic] = path
    return path


def _guest_module():
    """The P3c fixture's clock-only guest module (GOVGUES1 + a 28-byte program), assembled on the host and put on
    the guest. A guest at mods[0] is lawful alone (F1 (A)); it is refused only beside a core module."""
    if "guest" in _FILES:
        return _FILES["guest"]
    local = os.path.join(tempfile.mkdtemp(prefix="m8guest"), "guest.img")
    r = subprocess.run(["bash", GUEST_FIXTURE, local], capture_output=True)
    if r.returncode != 0:
        raise unittest.SkipTest("the guest fixture could not be assembled here: " + r.stderr.decode(errors="replace")[-300:])
    _ssh("mkdir -p %s" % _WD, timeout=30)
    with open(local, "rb") as f:
        w = _ssh("cat > %s/guest.img" % _WD, data=f.read(), timeout=60)
    assert w.returncode == 0, w.stderr.decode(errors="replace")
    shutil.rmtree(os.path.dirname(local), ignore_errors=True)
    _FILES["guest"] = "%s/guest.img" % _WD
    return _FILES["guest"]


def _boot(out, modules, disk, tag, wait_s):
    """One nested TCG boot of <out>/body.img under the guest's one-boot lock, with its own -pidfile, `modules` as
    one -initrd, an optional IDE record `disk`. Polls for BODY-HALT or BODY-REFUSED-HALT; `wait_s` is the DERIVED
    ceiling (control elapsed x 2, next 10 s; A0-ceilings.txt). Returns {serial, elapsed, hit}; elapsed counts the
    launch (its 1 s settle). Stops only its own qemu."""
    if tag in _BOOTS:
        return _BOOTS[tag]
    ser = "%s/serial-%s.txt" % (_WD, tag)
    pidf = "%s/qemu-%s.pid" % (_WD, tag)
    initrd = ("-initrd \"%s\" " % ",".join(modules)) if modules else ""
    drive = ("-drive file=%s,format=raw,if=ide,index=0 " % disk) if disk else ""
    launch = (_bbg.LOCK_SHELL + "pgrep -x qemu-system-x86 >/dev/null && { echo BUSY; exit 3; }; rm -f %s %s; "
              "setsid timeout --signal=KILL %d %s -serial file:%s -kernel %s/body.img %s%s-pidfile %s "
              "</dev/null >/dev/null 2>&1 & sleep 1; echo launched"
              % (ser, pidf, wait_s + 60, _QEMU, ser, out, initrd, drive, pidf))
    t0 = time.time()
    r = _ssh(launch, timeout=60 + _bbg.LOCK_WAIT_S)
    if b"BUSY" in r.stdout or b"launched" not in r.stdout:
        raise AssertionError("the boot did not launch: %r" % (r.stdout + r.stderr))
    alt = "|".join(_HALTS)
    hit = False
    while time.time() - t0 < wait_s:
        rr = _ssh("grep -qE '%s' %s 2>/dev/null && echo HIT; [ -f %s ] && kill -0 $(cat %s) 2>/dev/null && echo RUNNING; true"
                  % (alt, ser, pidf, pidf), timeout=40)
        if b"HIT" in rr.stdout:
            hit = True
            break
        if b"RUNNING" not in rr.stdout:
            break
        time.sleep(1)
    elapsed = round(time.time() - t0, 1)
    time.sleep(2)
    rk = _ssh("cat %s 2>/dev/null; %s" % (ser, _bbg.kill_own(pidf)), timeout=60)
    serial = rk.stdout.decode(errors="replace").replace("\r", "")
    _BOOTS[tag] = {"serial": serial, "elapsed": elapsed, "hit": hit}
    sys.stderr.write("M8-BOOT %s elapsed %.1fs ceiling %ds hit=%s\n" % (tag, elapsed, wait_s, hit))
    return _BOOTS[tag]


def tearDownModule():
    if GUEST and (_SEEDED["done"] or _FILES or _BUILT):
        _ssh(_bbg.remove_own(_WD), timeout=120)
    gm = sys.modules.get("test_c7_p3b_6c_iii_a1_grant_first")      # the GRANT class (A3) borrows that module's helpers
    if gm is not None and getattr(gm, "GUEST", False) and gm._SEEDED.get("done") and _GRANT_USED["done"]:
        gm.tearDownModule()


# ═══════════════════════════════════════════════════════════════════════════════════════════════════════
# the DERIVED ceilings (A0 (v): the unit's own unedited control boot elapsed x 2, next 10 s; the source is
# planning/evidence/C9-MAINT-8-.../A0-ceilings.txt and the serials-before/ headers). A boot over its ceiling is a
# STOP, never a retry.
# ═══════════════════════════════════════════════════════════════════════════════════════════════════════
CEIL_PLAIN = 10          # control c1-plain 2.3 s
CEIL_LEDGER = 30         # control c2-ledger 12.1 s
CEIL_GUEST_ALONE = 10    # control c4-guest-alone 2.5 s
CEIL_SEALED_GUEST = 20   # control c5-sealed-guest 8.0 s
CEIL_PAST_SCAN = 20      # control hole-ledger-tree-first 6.7 s (a boot that runs past the scan to its halt)
CEIL_REFUSAL = 10        # the GRANT image's four refusal controls, max 3.0 s
CEIL_GRANT = 200         # control gcontrol (the GRANT image granted) 96.0 s

MAGICS = ("GOVWORK1", "GOVGUES1", "GOVPROB1", "GOVSEGM1")
TREE_SEG_WORK = ("GOVWORK1", "GOVPROB1", "GOVSEGM1")


def slot0_refusal(magic):
    """the exact serial line the refusal prints (kmain.c BOOT_REFUSE_SLOT0; C9-MAINT-4's text, unchanged)."""
    return ("BOOT-REFUSED: MODULE-SLOT-0 (a %s module sits where the sealed image belongs; "
            "the start is refused before any governed act)" % magic)


def is_refused_at_slot0(serial, magic):
    """THE A1 PREDICATE for a refusal: the named line, the refused halt, the module never taken as the sealed
    image (no MODULE: line), no governed act reached (no SEALED-ARTIFACT line, no enclosure line, no BODY-HALT)."""
    lines = [ln for ln in serial.splitlines() if ln.strip()]
    return (slot0_refusal(magic) in serial and bool(lines) and lines[-1] == "BODY-REFUSED-HALT"
            and "MODULE: count=" not in serial and "SEALED-ARTIFACT" not in serial
            and "ENCLOSURE" not in serial and "BODY-HALT\n" not in serial.replace("BODY-REFUSED-HALT", ""))


def boots_through(serial):
    """THE A1 PREDICATE for a boot that must NOT refuse: it reaches BODY-HALT and names no slot-0 refusal."""
    return "BODY-HALT" in serial and "BODY-REFUSED-HALT" not in serial and "MODULE-SLOT-0" not in serial


def reached_governed_acts(serial):
    """the hole's own signature (A0 (ii)): the misplaced module was taken as the sealed image and the record rows
    were written."""
    return "MODULE: count=" in serial and serial.count("SEALED-ARTIFACT WROTE") == 2


# ═══════════════════════════════════════════════════════════════════════════════════════════════════════
# HOST-ONLY: the guard's text, read. Runs everywhere (no guest).
# ═══════════════════════════════════════════════════════════════════════════════════════════════════════
def _read(name):
    with open(os.path.join(BODY, name), encoding="utf-8") as f:
        return f.read()


def strip_worker_module_regions(text):
    """the text a NON-GRANT image compiles: every `#ifdef WORKER_MODULE` region dropped (its `#else` side kept;
    nested conditionals tracked by depth) — the same reading C9-MAINT-4's gating test makes."""
    out, depth, keep = [], 0, True
    for line in text.splitlines(keepends=True):
        d = line.strip()
        if depth == 0:
            if re.match(r"#\s*ifdef\s+WORKER_MODULE\b", d):
                depth, keep = 1, False
                continue
            out.append(line)
            continue
        if re.match(r"#\s*(if|ifdef|ifndef)\b", d):
            depth += 1
        elif re.match(r"#\s*endif\b", d):
            depth -= 1
            if depth == 0:
                keep = True
                continue
        elif re.match(r"#\s*else\b", d) and depth == 1:
            keep = True
            continue
        if keep:
            out.append(line)
    if depth:
        raise ValueError("an unterminated WORKER_MODULE region")
    return "".join(out)


def guard_on_every_image(kmain_text):
    """THE STATIC CHECK THE LIFT MUST PASS: in the text a non-GRANT image compiles, the slot-0 guard stands
    (all four refusals named), it stands BEFORE mods[0] is taken as the sealed image, and it is not inside any
    WORKER_MODULE region. Returns the list of what is missing (empty = holds)."""
    bad = []
    src = strip_worker_module_regions(kmain_text)
    take = src.find("g_sealed_module_phys = mods[0].mod_start;")
    if take < 0:
        return ["the take of mods[0] as the sealed image was not found"]
    for magic in MAGICS:
        needle = 'boot_refuse_start(BOOT_REFUSE_SLOT0("%s"))' % magic
        at = src.find(needle)
        if at < 0:
            bad.append("%s refusal absent from the non-GRANT text" % magic)
        elif at > take:
            bad.append("%s refusal stands AFTER mods[0] is taken as the sealed image" % magic)
    if "#define BOOT_REFUSE_SLOT0(m)" not in src:
        bad.append("the refusal macro is absent from the non-GRANT text")
    return bad


class TestTheGuardIsOnEveryImage(unittest.TestCase):
    def test_the_non_grant_text_carries_the_guard_before_mods0_is_taken(self):
        self.assertEqual(guard_on_every_image(_read("kmain.c")), [])

    def test_the_check_can_fail_the_c9_maint4_shape_is_found_wanting(self):
        # L19: the shape before this unit (the whole guard inside `#ifdef WORKER_MODULE`) must red this check.
        old_shape = ("#ifdef WORKER_MODULE\n#define BOOT_REFUSE_SLOT0(m) \"x\"\n#endif\nvoid f(void) {\n"
                     "#ifdef WORKER_MODULE\n    boot_refuse_start(BOOT_REFUSE_SLOT0(\"GOVWORK1\"));\n"
                     "    boot_refuse_start(BOOT_REFUSE_SLOT0(\"GOVGUES1\"));\n"
                     "    boot_refuse_start(BOOT_REFUSE_SLOT0(\"GOVPROB1\"));\n"
                     "    boot_refuse_start(BOOT_REFUSE_SLOT0(\"GOVSEGM1\"));\n#endif\n"
                     "    g_sealed_module_phys = mods[0].mod_start;\n}\n")
        self.assertEqual(len(guard_on_every_image(old_shape)), 5, guard_on_every_image(old_shape))
        # and a guard that stands AFTER the take reds too (the order is the property)
        late = old_shape.replace("#ifdef WORKER_MODULE\n    boot_refuse", "    boot_refuse").replace("));\n#endif\n    g_sealed",
                                                                                                   "));\n    g_sealed")
        self.assertTrue(any("AFTER" in b or "absent" in b for b in guard_on_every_image(late)))

    def test_the_guest_refusal_waits_for_a_core_module_unless_the_plant_widens_it(self):
        k = _read("kmain.c")
        self.assertIn("#ifdef PLANT_SLOT0_GUEST_ALONE_REFUSED", k)
        i = k.index("#ifdef PLANT_SLOT0_GUEST_ALONE_REFUSED")
        j = k.index("#endif", i)
        plant, normal = k[i:k.index("#else", i)], k[k.index("#else", i):j]
        self.assertNotIn("slot0_core_handed", plant, "the plant side refuses a guest at slot 0 whatever follows")
        self.assertIn("slot0_core_handed(mods, mbi->mods_count)", normal, "the lawful side asks for a core module")

    def test_both_plants_live_only_inside_the_marked_guard_regions(self):
        k = _read("kmain.c")
        begins = [m.start() for m in re.finditer(r"/\* SLOT0-GUARD:BEGIN", k)]
        ends = [m.start() for m in re.finditer(r"/\* SLOT0-GUARD:END \*/", k)]
        self.assertEqual((len(begins), len(ends)), (2, 2), "the macro region and the guard block region")
        spans = list(zip(begins, ends))
        for plant in ("PLANT_SLOT0_UNGUARDED", "PLANT_SLOT0_GUEST_ALONE_REFUSED"):
            for m in re.finditer(plant, k):
                self.assertTrue(any(b < m.start() < e for b, e in spans), "%s outside the marked regions" % plant)
        # exactly one #ifndef PLANT_SLOT0_UNGUARDED guards the block
        self.assertEqual(len(re.findall(r"#ifndef PLANT_SLOT0_UNGUARDED", k)), 1)

    def test_the_worker_magic_the_guard_names_equals_bodyh_byte_for_byte(self):
        body_h = _read("body.h")
        m = re.search(r"#define WORKER_MODULE_MAGIC_BYTES ((?:'.', )*'.')", body_h)
        self.assertTrue(m, "body.h's worker magic bytes not found")
        want = [c for c in re.findall(r"'(.)'", m.group(1))]
        k = _read("kmain.c")
        m2 = re.search(r"static const uint8_t SLOT0_WORKER_MAGIC\[8\] = \{ ((?:'.', )*'.') \};", k)
        self.assertTrue(m2, "kmain.c's slot-0 worker magic literal not found")
        self.assertEqual(re.findall(r"'(.)'", m2.group(1)), want)
        self.assertEqual("".join(want), "GOVWORK1")

    def test_the_four_magics_the_guard_compares_are_the_four_the_scan_recognises(self):
        k = _read("kmain.c")
        self.assertIn("{ 'G', 'O', 'V', 'P', 'R', 'O', 'B', '1' }", k)      # TREE_MODULE_MAGIC
        self.assertIn("{ 'G', 'O', 'V', 'S', 'E', 'G', 'M', '1' }", k)      # SEGMENT_MODULE_MAGIC
        self.assertIn("'G', 'O', 'V', 'G', 'U', 'E', 'S', '1'", _read("body.h"))   # GUEST_MODULE_MAGIC_BYTES



# ═══════════════════════════════════════════════════════════════════════════════════════════════════════
# THE BOOTS (guest-gated). One nested boot at a time (the guest lock), each under its DERIVED ceiling.
# ═══════════════════════════════════════════════════════════════════════════════════════════════════════
def _sha(path):
    r = _ssh("sha256sum %s" % path, timeout=60)
    assert r.returncode == 0, r.stderr.decode(errors="replace")
    return r.stdout.decode().split()[0]


def _refusal_boot(tag, kind, magic, with_core, plant=""):
    """a LEDGER (with_core: [magic file, sealed.img] + a record disk) or plain ([magic file] alone) boot with
    `magic` at slot 0. Returns (boot, disk_sha_before, disk_sha_after) -- the record disk is the evidence that
    NO ROW was written (None for the plain boot, which carries no disk)."""
    out = _build(kind + plant, kind, plant)
    mods = [_magic_file(magic)] + (["%s/sealed.img" % out] if with_core else [])
    disk = _mkdisk(tag) if with_core else None
    before = _sha(disk) if disk else None
    b = _boot(out, mods, disk, tag, CEIL_REFUSAL if not plant else CEIL_PAST_SCAN)
    return b, before, (_sha(disk) if disk else None)


@unittest.skipUnless(GUEST, "SKIP BODY-BOOT: needs the pinned guest (6.8.0-134) + nested qemu over SSH -p 2222")
class TestA1TheRefusalOnEveryImage(unittest.TestCase):
    """A1: the worker, tree and segment magics at slot 0 are refused by name on the LEDGER image and on the plain
    image; the guest magic is refused when a core module is handed; a guest alone boots as it did."""

    @classmethod
    def setUpClass(cls):
        cls.ledger = {m: _refusal_boot("a1-ledger-" + m, "ledger", m, True) for m in TREE_SEG_WORK}
        cls.plain = {m: _refusal_boot("a1-plain-" + m, "plain", m, False) for m in TREE_SEG_WORK}
        cls.ledger_guest = _refusal_boot("a1-ledger-GOVGUES1", "ledger", "GOVGUES1", True)

    def test_each_of_the_three_magics_is_refused_by_name_on_the_ledger_image_and_no_row_is_written(self):
        for m, (b, before, after) in self.ledger.items():
            with self.subTest(magic=m):
                self.assertTrue(is_refused_at_slot0(b["serial"], m), b["serial"][-1500:])
                self.assertTrue(b["hit"])
                self.assertEqual(before, after, "the record disk is byte-identical: no sealed-artifact row was written")

    def test_each_of_the_three_magics_is_refused_by_name_on_the_plain_image(self):
        for m, (b, _, _) in self.plain.items():
            with self.subTest(magic=m):
                self.assertTrue(is_refused_at_slot0(b["serial"], m), b["serial"][-1500:])
                self.assertTrue(b["hit"])

    def test_a_guest_magic_at_slot_0_is_refused_when_a_core_module_is_handed(self):
        b, before, after = self.ledger_guest
        self.assertTrue(is_refused_at_slot0(b["serial"], "GOVGUES1"), b["serial"][-1500:])
        self.assertEqual(before, after, "no row written")

    def test_the_refusals_are_the_same_text_on_both_images(self):
        # the one macro: the line on the LEDGER and plain images is byte-equal for the same magic.
        for m in TREE_SEG_WORK:
            a = [ln for ln in self.ledger[m][0]["serial"].splitlines() if "MODULE-SLOT-0" in ln]
            p = [ln for ln in self.plain[m][0]["serial"].splitlines() if "MODULE-SLOT-0" in ln]
            self.assertEqual(a, p)
            self.assertEqual(a, [slot0_refusal(m)])


@unittest.skipUnless(GUEST, "SKIP BODY-BOOT: needs the pinned guest (6.8.0-134) + nested qemu over SSH -p 2222")
class TestA1GuestAloneStaysLawful(unittest.TestCase):
    """F1 (A): a guest magic at slot 0 is not refused when no core module is handed (the P3e and P3f shape), and
    the 'core handed' reading is the scan's own (the SECOND tree module is the core)."""

    @classmethod
    def setUpClass(cls):
        out = _build("plain", "plain")
        g = _guest_module()
        cls.alone = _boot(out, [g], None, "a1-guest-alone", CEIL_GUEST_ALONE)
        cls.with_tree = _boot(out, [g, _magic_file("GOVPROB1")], None, "a1-guest-tree", CEIL_GUEST_ALONE)
        cls.with_two_trees = _boot(out, [g, _magic_file("GOVPROB1"), _magic_file("GOVPROB1")], None,
                                   "a1-guest-two-trees", CEIL_REFUSAL)

    def test_a_guest_alone_at_slot_0_boots_to_its_halt(self):
        s = self.alone["serial"]
        self.assertTrue(boots_through(s), s[-1500:])
        self.assertIn("GUEST-MODULE: len=0x", s)
        self.assertIn("BOX: none", s)            # TCG: no VMX offered; the module scan still ran

    def test_a_guest_then_one_tree_module_is_still_no_core_and_boots(self):
        s = self.with_tree["serial"]
        self.assertTrue(boots_through(s), s[-1500:])
        self.assertNotIn("CORE-MODULE:", s, "the first tree module is set aside by content: no core handed")

    def test_a_guest_then_two_tree_modules_hands_the_second_as_the_core_and_is_refused(self):
        self.assertTrue(is_refused_at_slot0(self.with_two_trees["serial"], "GOVGUES1"), self.with_two_trees["serial"][-1500:])


@unittest.skipUnless(GUEST, "SKIP BODY-BOOT: needs the pinned guest (6.8.0-134) + nested qemu over SSH -p 2222")
class TestA2TheRefusalCanFail(unittest.TestCase):
    """A2 (L19): PLANT_SLOT0_UNGUARDED removes the guard from every image and reds A1's LEDGER predicate (the
    refusal line absent, the record rows written); PLANT_SLOT0_GUEST_ALONE_REFUSED widens the guest condition and
    reds the guest-alone predicate. Each plant's control (the unplanted build, same boot) is green."""

    @classmethod
    def setUpClass(cls):
        cls.unguarded, _, _ = _refusal_boot("a2-unguarded", "ledger", "GOVPROB1", True, plant="PLANT_SLOT0_UNGUARDED")
        cls.control, _, _ = _refusal_boot("a2-control", "ledger", "GOVPROB1", True)
        out = _build("plain-widened", "plain", "PLANT_SLOT0_GUEST_ALONE_REFUSED")
        cls.widened = _boot(out, [_guest_module()], None, "a2-widened", CEIL_REFUSAL)
        cls.widened_control = _boot(_build("plain", "plain"), [_guest_module()], None, "a2-widened-control", CEIL_GUEST_ALONE)

    def test_the_unguarded_plant_reds_the_ledger_refusal_and_the_hole_reappears(self):
        s = self.unguarded["serial"]
        self.assertFalse(is_refused_at_slot0(s, "GOVPROB1"), "the plant removed the refusal")
        self.assertNotIn("MODULE-SLOT-0", s)
        self.assertTrue(reached_governed_acts(s), "the misplaced module was taken as the sealed image and two rows were written:\n" + s[-2500:])

    def test_the_unplanted_control_is_refused_on_the_same_boot(self):
        self.assertTrue(is_refused_at_slot0(self.control["serial"], "GOVPROB1"))
        self.assertFalse(reached_governed_acts(self.control["serial"]))

    def test_the_widened_plant_reds_the_guest_alone_predicate(self):
        s = self.widened["serial"]
        self.assertFalse(boots_through(s), "the widened plant refuses a guest alone")
        self.assertTrue(is_refused_at_slot0(s, "GOVGUES1"), s[-1500:])

    def test_the_widened_control_boots_through(self):
        self.assertTrue(boots_through(self.widened_control["serial"]))


# ── A3: the control boots, every line the same as before the edit (the serials taken from the UNEDITED tree are
#    kept under serials-before/). The plan masks the CMOS clock bytes; the masks below are that and the lines that
#    differ on EVERY boot of ONE image whatever the tree is (shown by two boots of the same edited tree, A3-masks.txt),
#    plus the one line this edit moves by construction. Each mask names its reason and masks ONLY its own field: the
#    L19 tests below show a changed line elsewhere is NOT masked.
#
# C9-MAINT-25 (the serials are RE-TAKEN on the current tree, serials-before-32baa453e/, and eight more size- or
# pool-derived kinds are declared, each anchored at the line start and masking ONLY its own field). The kinds were
# measured by two boots of each control (A1) and by the first dispatch's A0 (ii) against the MAINT-8 serials. The
# loader places the modules after a body that has grown, the pack's bytes change with every tree edit, the core image
# is a verbatim copy of the body image, and the C9-P3g0c scan records 28 rows that move the record's own position:
#   PMM free frames           the free-frame count falls as the body grows (a function of the body's size)
#   MODULE phys=              where the loader places the module after a bigger body (len= STAYS compared)
#   CORE-MODULE phys= len=    the core image is a copy of the body image, so its place and its length move with the body
#   PACK len= crc=            the founding pack's bytes change with every tree edit
#   FRAME-POOL-FREE-AT-EXIT / -LOWWATER   frame-pool counts, the same family as the free-frame count
#   SERVE-ROW num 0x101 cat 0x3 arg 0x80441 ans=   the append-open's answer is the record's own position, which the scan's rows move
#                             (test_o01b and test_c7_maint_lost_record_row_repair set the same field of the same shape aside)
#   SOCKET-ACT-POOL free0= first= last= low=   frame-pool counts read from pmm_free_count() (sends= and drain= STAY compared)
# The A3 plants below show that every OTHER line, field and row shape stays compared.
_MASKS = (
    (re.compile(r"^WALLCLOCK: .*$"), "WALLCLOCK: <masked>", "the CMOS clock reading (the plan's own mask)"),
    (re.compile(r"^(ENTROPY-[AB]): [0-9a-f]+$"), r"\1: <masked>", "per-boot entropy: different on every boot of one image"),
    (re.compile(r"^TICKS: 0x[0-9a-f]+$"), "TICKS: <masked>", "timer ticks counted before the line prints: 0x4 in the UNEDITED c2-ledger control, 0x2 in every other boot of either tree (a load-dependent count)"),
    (re.compile(r"^(SERVE-ROW seq=\S+ num=0x000000e4 cat=\S+ arg=\S+) ans=0x[0-9a-f]+ (sig=.*)$"), r"\1 ans=<masked> \2",
     "the answer of the clock-class (num 0xe4) serve rows is a time reading: different on every boot"),
    (re.compile(r"^SOCKET-ACT-TSC-PER-MS: 0x[0-9a-f]+$"), "SOCKET-ACT-TSC-PER-MS: <masked>",
     "the guest's own TSC calibration (GRANT image): a function of the host's load and clock"),
    (re.compile(r"^SA-TRAIL-ROWS: 0x[0-9a-f]+$"), "SA-TRAIL-ROWS: <masked>",
     "the GRANT boot's trail-row count: it includes the frame rows of the SLIRP exchange, which differ between two boots of one tree"),
    (re.compile(r"^(SA-TRAIL-SOCK-ROWS: 0x[0-9a-f]+ FRAME-ROWS:) 0x[0-9a-f]+$"), r"\1 <masked>",
     "the frame-row count of the SLIRP exchange with the echo peer (the socket-row count beside it stays compared)"),
    (re.compile(r"^(SOCKET-ACT-FRAMES-SENT:) 0x[0-9a-f]+ RECV: 0x[0-9a-f]+ ROWS: 0x[0-9a-f]+$"), r"\1 <masked>",
     "frames sent and received on the SLIRP exchange: two boots of one tree differ by one frame each"),
    (re.compile(r'^(DEVICE-DISCOVERY: .*"epoch":")0x[0-9a-f]+(".*)$'), r"\1<masked>\2", "the CMOS epoch the clock device reads"),
    (re.compile(r"^(SEALED-ARTIFACT WROTE: sealed-artifact artifact=core sha256=)[0-9a-f]{64}( .*)$"), r"\1<masked>\2",
     "the record row for the CORE image: core.img is a verbatim copy of body.img, whose bytes this edit changes"),
    # ---- C9-MAINT-25: the eight size- or pool-derived kinds (each its own field only) ----
    (re.compile(r"^(PMM: init, free frames=)0x[0-9a-f]+$"), r"\1<masked>",
     "the free-frame count falls as the body grows: a function of the body's size"),
    (re.compile(r"^(MODULE: count=0x[0-9a-f]+ )phys=0x[0-9a-f]+( len=0x[0-9a-f]+)$"), r"\1phys=<masked>\2",
     "where the loader places the first module after a bigger body; count= and len= stay compared"),
    (re.compile(r"^CORE-MODULE: phys=0x[0-9a-f]+ len=0x[0-9a-f]+$"), "CORE-MODULE: phys=<masked> len=<masked>",
     "the core image is a verbatim copy of the body image: its place and its length move with the body (the line itself stays compared, and a second one is an added line)"),
    (re.compile(r"^(PACK: )len=0x[0-9a-f]+ crc=0x[0-9a-f]+$"), r"\1len=<masked> crc=<masked>",
     "the founding pack's bytes change with every tree edit"),
    (re.compile(r"^(FRAME-POOL-FREE-AT-EXIT: )0x[0-9a-f]+$"), r"\1<masked>",
     "a frame-pool count at exit: the same family as the free-frame count"),
    (re.compile(r"^(FRAME-POOL-FREE-LOWWATER: )0x[0-9a-f]+$"), r"\1<masked>",
     "the frame-pool low-water count: the same family as the free-frame count"),
    (re.compile(r"^(SERVE-ROW seq=\S+ num=0x00000101 cat=0x00000003 arg=0x0000000000080441) ans=0x[0-9a-f]+ (sig=.*)$"), r"\1 ans=<masked> \2",
     "the append-open's answer is the record's own position, which the C9-P3g0c scan's 28 rows move; exactly this row shape (num, cat, arg), and every other field and shape of the row stays compared"),
    (re.compile(r"^SOCKET-ACT-POOL free0=0x[0-9a-f]+ (sends=0x[0-9a-f]+) first=0x[0-9a-f]+ last=0x[0-9a-f]+ (drain=0x[0-9a-f]+) low=0x[0-9a-f]+$"),
     r"SOCKET-ACT-POOL free0=<masked> \1 first=<masked> last=<masked> \2 low=<masked>",
     "frame-pool counts read from pmm_free_count(); sends= and drain= stay compared"),
)


# C9-MAINT-34 (the scan block is set aside as ONE placeholder, so the scan may grow without a re-take of any stored serial).
# The body's boot-time scan of the machine (C9-P3g0c, grown by P3g0d and P3g0e, and by every later unit that adds a row kind)
# prints a block of lines the stored control serials carry whole; a comparison line for line reds at every growth of the scan
# (the five control comparisons below failed on the base tree when P3g0d added ` nvme=0`). The block is two shapes, each
# anchored at the line start: a `DEVICE-DISCOVERY:` line whose `"device":` is `fw-*`, `pci-*` or `owed`, and every
# `P3G0C-SUMMARY: ` line. Every such line is replaced, after the masks, by ONE placeholder line at the place of the FIRST such
# line, in the stored and in the fresh serial alike. WHAT STAYS COMPARED: every other line (the original discovery kinds
# `block`, `clock` and `network`, `DEVICE-DISCOVERY-COUNT:`, `ROWS-COUNT:`, the governed acts, the halt), and the placeholder
# itself, so a control boot that LOSES the scan block, or moves its first line, still reds. The scan's own content is guarded
# where it is owned, by the C9-P3g0c, P3g0d and P3g0e modules' cell checks.
#
# C9-MAINT-36 (the placeholder is ONE PER MAXIMAL CONTIGUOUS RUN OF A KIND, not one per serial). The C9-MAINT-34 form above
# set ONE placeholder at the place of the first family line wherever the rest sat, so on every image that holds a scan the
# twelve `P3G0C-SUMMARY:` lines removed, moved to the end, or one more appended compared as UNCHANGED (driven at mtr's hand on
# the stored serials; the form is kept below as `_collapse_scan_maint34_reference`, and the plants of `a3_scan_cases` show its
# blindness beside the new form's red). The family has two KINDS, D (a `DEVICE-DISCOVERY:` line whose device is `fw-*`, `pci-*`
# or `owed`) and S (a `P3G0C-SUMMARY: ` line). A run is the maximal stretch of consecutive lines of ONE kind; each run is
# replaced by ONE placeholder line named for its kind, at the place of the run's first line; every other line stays compared.
# A scan that GROWS inside a run (a row or a summary line more, as C9-P3g0e grew it) compares empty; a run that is lost, moved,
# or added reds. NAMED LIMIT: a loss or a gain of lines INSIDE a run stays unseen, the scan's content being guarded by the
# P3g0c, P3g0d, P3g0e and P3g0f modules' cell checks. A unit that adds a NEW KIND of scan line must add its family to
# `_SCAN_KINDS`; until it does the line is compared line for line (a red, never a blindness).
_SCAN_PLACEHOLDER = "<P3G0C-SCAN-BLOCK>"      # the C9-MAINT-34 placeholder: read only by the reference form below
_SCAN_KIND_D = re.compile(r'^DEVICE-DISCOVERY: \{"payload":\{"kind":"device-discovery","device":"(?:fw-[^"]*|pci-[^"]*|owed)"')
_SCAN_KIND_S = re.compile(r'^P3G0C-SUMMARY: ')
_SCAN_KINDS = (("D", _SCAN_KIND_D), ("S", _SCAN_KIND_S))
_SCAN_PLACEHOLDERS = {"D": "<P3G0C-SCAN-D>", "S": "<P3G0C-SCAN-S>"}
# the family is the union of the kinds (the C9-MAINT-34 pattern, character for character)
_SCAN_FAMILY = re.compile("^(?:" + "|".join(rx.pattern[1:] for _k, rx in _SCAN_KINDS) + ")")


def _scan_kind(ln):
    """the kind letter of a scan-family line ('D' or 'S'), None for every other line."""
    for k, rx in _SCAN_KINDS:
        if rx.match(ln):
            return k
    return None


def _collapse_scan(lines):
    """C9-MAINT-36: each maximal contiguous run of ONE scan kind replaced by ONE placeholder (named for the kind) at the place of
    the run's first line; a line of another kind, or of no kind, ends the run."""
    out, prev = [], None
    for ln in lines:
        k = _scan_kind(ln)
        if k is None:
            out.append(ln)
        elif k != prev:
            out.append(_SCAN_PLACEHOLDERS[k])
        prev = k
    return out


def _collapse_scan_maint34_reference(lines):
    """THE REFERENCE (C9-MAINT-34, kept as it stood, not used by the comparison): every scan-family line replaced by ONE
    placeholder at the place of the first (the rest are dropped). It cannot see a run lost, moved or added once any family line
    remains; the plants of `a3_scan_cases` marked so show that."""
    out, placed = [], False
    for ln in lines:
        if _SCAN_FAMILY.match(ln):
            if not placed:
                out.append(_SCAN_PLACEHOLDER)
                placed = True
            continue
        out.append(ln)
    return out


def _norm_masks_only(serial):
    """the serial as a list of lines, the declared masks applied (header comment lines and the PEER tail dropped). This is the
    comparison as it stood before C9-MAINT-34; it is kept as the REFERENCE the plants below red on (the old comparison)."""
    out = []
    for ln in serial.partition("=====PEER=====")[0].splitlines():
        if ln.startswith("# "):
            continue
        for rx, rep, _why in _MASKS:
            if rx.match(ln):
                ln = rx.sub(rep, ln)
                break
        out.append(ln)
    return out


def _norm(serial):
    """the serial as a list of lines, the declared masks applied and then the scan set aside, one placeholder per run and kind
    (C9-MAINT-34, per run and kind by C9-MAINT-36)."""
    return _collapse_scan(_norm_masks_only(serial))


def _norm_maint34_reference(serial):
    """the comparison as C9-MAINT-34 left it (the one-placeholder collapse): the REFERENCE the C9-MAINT-36 plants show blind."""
    return _collapse_scan_maint34_reference(_norm_masks_only(serial))


def serial_diff(before, after):
    """the lines that differ between two serials once the declared masks are applied (empty = unchanged)."""
    import difflib
    return [d for d in difflib.unified_diff(_norm(before), _norm(after), "before", "after", lineterm="", n=0)]


# C9-MAINT-25: the stored serials are the ones RE-TAKEN on the tree of commit 32baa453e (two boots of each control; the second
# boots stand in second-boot/). The MAINT-8 folder (EVID/serials-before) is history and is no longer read.
_M25_UNIT = os.path.join(ROOT, "planning", "evidence",
                         "C9-MAINT-25-THE-FIRST-MODULE-SLOT-MODULES-CONTROL-SERIALS-ARE-RE-TAKEN-AND-THE-SIZE-DERIVED-LINES-ARE-MASKED")
SERIALS_BEFORE = os.path.join(_M25_UNIT, "serials-before-32baa453e")


def _before(tag):
    with open(os.path.join(SERIALS_BEFORE, "serial-%s.txt" % tag), encoding="utf-8", errors="replace") as f:
        return f.read()


# AWIG-RENAME-BULK (SCREEN class, ruled): the body prints `Awig OS body: ...` where the filed serials above, taken on the tree before the
# rename, carry the old banner words; those files are closed evidence and are never edited. The GUEST comparisons below (a fresh boot beside
# a filed control) therefore read each control one of two ways, chosen per cell by what the rename moved in the printed text:
#   DERIVED (cure ii)   c1-plain, c4-guest-alone and the four GRANT slot-0 refusals: the only difference between the filed serial and a
#                       boot of the renamed tree is the printed words, so the expected text is the filed serial with `_PRINTED_WORDS`
#                       applied (substring rules on the printed lines, nothing broader; a host test below shows exactly which lines move).
#   RE-TAKEN (cure i)   c2-ledger, c5-sealed-guest and gcontrol: a renamed-tree boot also moves a digest the declared masks do not set aside
#                       (the sealed image the ledger boots carry, the GRANT worker image), so the control is a boot of the renamed tree
#                       (REBASE_COMMIT) filed in a NEW sibling folder by the lab (retake_fragment_r2.py -> planning/evidence/<unit>-renamed/).
# The host tests that read two FILED cells (the plant tests) keep reading the old folder through `_before`.
SERIALS_RENAMED = os.path.join(_M25_UNIT + "-renamed", "serials-before-32baa453e")
_RETAKEN_TAGS = ("c2-ledger", "c5-sealed-guest", "gcontrol")
_PRINTED_WORDS = (("gov-" "os body:", "Awig OS body:"), ("gov-" "os ns ", "Awig OS ns "), ("gov-" "os's", "Awig OS's"))


def _printed_words(text):
    """the filed text with the old printed words replaced by the new (substring rules; applied to a serial, whose every line is printed text)."""
    for old, new in _PRINTED_WORDS:
        text = text.replace(old, new)
    return text


def _control_for_boot(tag):
    """the control a fresh boot of the renamed tree is compared with: the re-taken serial for a re-taken cell, else the filed serial with the printed words derived."""
    if tag in _RETAKEN_TAGS:
        with open(os.path.join(SERIALS_RENAMED, "serial-%s.txt" % tag), encoding="utf-8", errors="replace") as f:
            return f.read()
    return _printed_words(_before(tag))


_HAVE_BEFORE = os.path.isdir(SERIALS_BEFORE)


def _sub1(text, pattern, repl, count=1):
    """re.sub on whole lines that must change something (a plant that changes nothing is no plant)."""
    out = re.sub(pattern, repl, text, count=count, flags=re.M)
    assert out != text, "the plant changed nothing: " + pattern
    return out


def _move_masked(text):
    """the serial with every size- or pool-derived field the declared masks set aside moved to another value and nothing
    else touched: the GREEN CONTROL of each C9-MAINT-25 plant (it compares empty under the masks)."""
    t = text
    t = _sub1(t, r"^(PMM: init, free frames=)0x[0-9a-f]+$", r"\g<1>0x0000beef")
    t = _sub1(t, r"^(MODULE: count=0x[0-9a-f]+ )phys=0x[0-9a-f]+", r"\g<1>phys=0x0000000000001000")
    t = _sub1(t, r"^(PACK: )len=0x[0-9a-f]+ crc=0x[0-9a-f]+$", r"\g<1>len=0x00000001 crc=0x00000002")
    t = _sub1(t, r"^(FRAME-POOL-FREE-AT-EXIT: )0x[0-9a-f]+$", r"\g<1>0x00000001")
    t = _sub1(t, r"^(FRAME-POOL-FREE-LOWWATER: )0x[0-9a-f]+$", r"\g<1>0x00000002")
    t = _sub1(t, r"^(SERVE-ROW seq=\S+ num=0x00000101 cat=0x00000003 arg=0x0000000000080441 ans=)0x[0-9a-f]+", r"\g<1>0x0000000000000fff")
    if "CORE-MODULE:" in t:
        t = _sub1(t, r"^CORE-MODULE: phys=0x[0-9a-f]+ len=0x[0-9a-f]+$", "CORE-MODULE: phys=0x0000000000010000 len=0x0000000000000099")
    if "SOCKET-ACT-POOL" in t:
        t = _sub1(t, r"^SOCKET-ACT-POOL free0=0x[0-9a-f]+ (sends=0x[0-9a-f]+) first=0x[0-9a-f]+ last=0x[0-9a-f]+ (drain=0x[0-9a-f]+) low=0x[0-9a-f]+$",
                  r"SOCKET-ACT-POOL free0=0x00000001 \1 first=0x00000002 last=0x00000003 \2 low=0x00000004")
    return t


def a3_plant_cases(ledger, grant, refusal):
    """(name, base serial, green control, plant) for each C9-MAINT-25 plant, each beside its control. The control moves only
    masked fields (or is the base itself); the plant changes a line, field or row shape the masks must NOT hide."""
    led_c, gr_c = _move_masked(ledger), _move_masked(grant)
    ref_c = _sub1(refusal, r"^(PMM: init, free frames=)0x[0-9a-f]+$", r"\g<1>0x0000beef")      # a refusal moves the free-frame count and nothing else
    return [
        ("a changed MODULE count", ledger, led_c, _sub1(ledger, r"^MODULE: count=0x00000002", "MODULE: count=0x00000003")),
        ("a changed MODULE len", ledger, led_c, _sub1(ledger, r"^(MODULE: count=0x[0-9a-f]+ phys=0x[0-9a-f]+ len=)0x[0-9a-f]+$", r"\g<1>0x00000000034f6356")),
        ("PMM: init replaced by another line kind", ledger, led_c, _sub1(ledger, r"^PMM: init, free frames=", "PMM: reinit, free frames=")),
        ("an added governed act line", ledger, ledger,
         ledger.replace("SEALED-ARTIFACT-COUNT:", "SEALED-ARTIFACT WROTE: sealed-artifact artifact=extra sha256=" + "0" * 64 + " [readback=ok]\nSEALED-ARTIFACT-COUNT:", 1)),
        ("a changed BOOT-REFUSED text", refusal, ref_c, _sub1(refusal, r"before any governed act\)$", "after any governed act)")),
        ("a PACK line with another prefix", ledger, led_c, _sub1(ledger, r"^PACK: len=", "X-PACK: len=")),
        ("a removed frame-pool line", ledger, led_c, _sub1(ledger, r"^FRAME-POOL-FREE-LOWWATER: .*\n", "")),
        ("the append-open SERVE-ROW with another arg=", ledger, led_c,
         _sub1(ledger, r"^(SERVE-ROW seq=\S+ num=0x00000101 cat=0x00000003 arg=)0x0000000000080441", r"\g<1>0x0000000000080442")),
        ("the append-open SERVE-ROW with another sig=", ledger, led_c,
         _sub1(ledger, r"^(SERVE-ROW seq=\S+ num=0x00000101 cat=0x00000003 arg=0x0000000000080441 ans=0x[0-9a-f]+ sig=)0x00000000", r"\g<1>0x00000001")),
        ("another num-0x101 SERVE-ROW shape (the refused row) with another ans=", ledger, led_c,
         _sub1(ledger, r"^(SERVE-ROW seq=\S+ num=0x00000101 cat=0x00000004 arg=\S+ ans=)0x[0-9a-f]+", r"\g<1>0x0000000000000000")),
        ("a SOCKET-ACT-POOL with a changed sends=", grant, gr_c, _sub1(grant, r"^(SOCKET-ACT-POOL free0=\S+ sends=)0x[0-9a-f]+", r"\g<1>0x0000000d")),
        ("a SOCKET-ACT-POOL with a changed drain=", grant, gr_c, _sub1(grant, r"^(SOCKET-ACT-POOL free0=\S+ sends=\S+ first=\S+ last=\S+ drain=)0x[0-9a-f]+", r"\g<1>0x00000001")),
        ("a second CORE-MODULE line", ledger, led_c, _sub1(ledger, r"^(CORE-MODULE: .*)$", r"\1\n\1")),
    ]


def _scan_runs(text):
    """the serial's lines (ends kept) and the maximal contiguous runs of scan-family lines in them, as [first, last] indexes."""
    lines = text.splitlines(True)
    runs = []
    for i, ln in enumerate(lines):
        if _SCAN_FAMILY.match(ln):
            if runs and runs[-1][1] == i - 1:
                runs[-1][1] = i
            else:
                runs.append([i, i])
    return lines, runs


def _grow_as_p3g0e(text):
    """the serial with the scan grown the way C9-P3g0e grows it (the builder's own diff, planning/evidence/C9-P3g0e-*/a4-reds/
    maint8-guest-diff.log): two added `pci-stor` rows after the last `pci-` row, `rows=28 ok=28` -> `rows=30 ok=30`, the functions
    line gaining ` nvme=0 stor=1`, one added `stor` summary line after it, `end lines=12` -> `13`. Nine changed lines in all."""
    lines = text.splitlines(True)
    last_pci = max(i for i, ln in enumerate(lines) if ln.startswith('DEVICE-DISCOVERY: {"payload":{"kind":"device-discovery","device":"pci-'))
    rows = ['DEVICE-DISCOVERY: {"payload":{"kind":"device-discovery","device":"pci-stor","present":true,"source":"pci-config","bdf":"00:01.1","class":"0x010180","command":"0x0103","status":"0x0280","int_line":"0x00","int_pin":"0x00"}} [readback=ok]\n',
            'DEVICE-DISCOVERY: {"payload":{"kind":"device-discovery","device":"pci-stor-caps","present":true,"source":"pci-config","bdf":"00:01.1","caps":"none","dmar":"none"}} [readback=ok]\n']
    lines[last_pci + 1:last_pci + 1] = rows
    out = "".join(lines)
    out = _sub1(out, r"^(P3G0C-SUMMARY: begin mode=\S+ )rows=28 ok=28", r"\g<1>rows=30 ok=30")
    out = _sub1(out, r"^(P3G0C-SUMMARY: pci functions=\d+ buses=\d+ bridges=\d+ xhci=\d+)$", r"\1 nvme=0 stor=1\nP3G0C-SUMMARY: stor 00:01.1 class=010180 command=0x103 line=0x0 pin=0 caps=none")
    return _sub1(out, r"^(P3G0C-SUMMARY: end lines=)12 ", r"\g<1>13 ")


def a3_scan_cases(c1plain, ledger, more=()):
    """C9-MAINT-34 / C9-MAINT-36: (name, base, plant, hidden, blind34) for each plant of the collapse. `hidden` True = the scan's own
    growth, which the collapse must set aside (compares empty); False = a change the collapse must NOT hide (compares non-empty).
    `blind34` True = the C9-MAINT-34 collapse (the reference, `_norm_maint34_reference`) compares the plant as UNCHANGED (the growth,
    lawfully; the three C9-MAINT-36 plants of a lost, moved or added summary, its blindness); None = not asserted. Every one is also
    compared by the comparison as it stood before C9-MAINT-34 (`_norm_masks_only`), in which the growth reds (the reference) and the
    others red the same. `more` = ((tag, text), ...) further stored serials that hold a scan (the C9-MAINT-36 plants run on each)."""
    def drop_scan(t):
        lines, runs = _scan_runs(t)
        return "".join(ln for i, ln in enumerate(lines) if not any(a <= i <= b for a, b in runs))

    def move_first_run_to_end(t):
        lines, runs = _scan_runs(t)
        a, b = runs[0]
        moved = lines[a:b + 1]
        rest = lines[:a] + lines[b + 1:]
        if rest and not rest[-1].endswith("\n"):
            rest[-1] += "\n"
        return "".join(rest + moved)

    # C9-MAINT-36. The summary plants work on the COMPARED part of the serial (the text before the PEER marker; the tail is cut
    # by `_norm_masks_only`), so a line put "at the end" lands after the last compared line and not past the cut.
    def _head_tail(t):
        head, sep, tail = t.partition("=====PEER=====")
        return head.splitlines(True), sep + tail

    def _nl(lines):
        if lines and not lines[-1].endswith("\n"):
            lines[-1] += "\n"
        return lines

    def drop_summary(t):
        lines, tail = _head_tail(t)
        return "".join(ln for ln in lines if _scan_kind(ln) != "S") + tail

    def move_summary_to_end(t):
        lines, tail = _head_tail(t)
        rest = _nl([ln for ln in lines if _scan_kind(ln) != "S"])
        return "".join(rest + [ln for ln in lines if _scan_kind(ln) == "S"]) + tail

    def append_summary(t):
        lines, tail = _head_tail(t)
        return "".join(_nl(lines) + ["P3G0C-SUMMARY: stor 00:01.1 class=010180 command=0x103 line=0x0 pin=0 caps=none\n"]) + tail

    def drop_discovery(t):
        lines, tail = _head_tail(t)
        return "".join(ln for ln in lines if _scan_kind(ln) != "D") + tail

    images = [("the plain image", c1plain), ("the recorded image", ledger)] + [("the %s image" % tag, txt) for tag, txt in more]
    scan_c36 = []
    for label, txt in images:
        scan_c36 += [
            ("the twelve summary lines removed (%s)" % label, txt, drop_summary(txt), False, True),
            ("the summary lines moved after the last line (%s)" % label, txt, move_summary_to_end(txt), False, True),
            ("one more summary line appended after the last line (%s)" % label, txt, append_summary(txt), False, True),
            ("all the discovery rows removed, the first run on a two-run image (%s)" % label, txt, drop_discovery(txt), False, None),
        ]

    return [
        ("the scan grown as P3g0e grows it (the recorded image)", ledger, _grow_as_p3g0e(ledger), True, True),
        ("the scan grown as P3g0e grows it (the plain image)", c1plain, _grow_as_p3g0e(c1plain), True, True),
        ("a changed ROWS-COUNT line (not a scan line)", ledger, _sub1(ledger, r"^ROWS-COUNT: 0000000c$", "ROWS-COUNT: 0000000d"), False, None),
        ("the scan block removed entirely (the recorded image)", ledger, drop_scan(ledger), False, None),
        ("the scan block removed entirely (the plain image)", c1plain, drop_scan(c1plain), False, None),
        ("the scan block moved after the last line (the plain image)", c1plain, move_first_run_to_end(c1plain), False, None),
        ("the scan block's first run moved after the last line (the recorded image)", ledger, move_first_run_to_end(ledger), False, None),
        ("a changed `clock` discovery line", ledger, _sub1(ledger, r'^(DEVICE-DISCOVERY: \{"payload":\{"kind":"device-discovery","device":"clock","present":)true', r"\g<1>false"), False, None),
        ("a changed `network` discovery line", ledger, _sub1(ledger, r'^(DEVICE-DISCOVERY: \{"payload":\{"kind":"device-discovery","device":"network","present":)false', r"\g<1>true"), False, None),
        ("a changed `block` discovery line", ledger, _sub1(ledger, r'("device":"block","present":true,"model":"QEMU HARDDISK","serial":"QM00001","sectors":)132097', r"\g<1>132098"), False, None),
        ("a changed DEVICE-DISCOVERY-COUNT line", ledger, _sub1(ledger, r"^DEVICE-DISCOVERY-COUNT: 0x00000003$", "DEVICE-DISCOVERY-COUNT: 0x00000004"), False, None),
        ("a summary line with another prefix is not set aside", ledger, _sub1(ledger, r"^(P3G0C-SUMMARY: dmar=)", r"X-\g<1>"), False, None),
        ("a P3G0C-SUMMARY line with no colon-space is not set aside", ledger, _sub1(ledger, r"^P3G0C-SUMMARY: dmar=", "P3G0C-SUMMARY-X dmar="), False, None),
        ("an added block-kind discovery line that names a pci device later is not set aside", ledger,
         _sub1(ledger, r"^DEVICE-DISCOVERY-COUNT: ", 'DEVICE-DISCOVERY: {"payload":{"kind":"device-discovery","device":"block","note":{"device":"pci-fn"}}} [readback=ok]\nDEVICE-DISCOVERY-COUNT: '), False, None),
        ("a second placeholder line (the placeholder is compared, so two reds)", ledger, _sub1(ledger, r"^(BODY-HALT)$", _SCAN_PLACEHOLDERS["S"] + "\n" + "BODY-HALT"), False, None),
    ] + scan_c36


@unittest.skipUnless(_HAVE_BEFORE, "the A0 control serials are not in this tree")
class TestTheA3ComparisonCanFail(unittest.TestCase):
    """L19 for A3's comparison, host-only: the comparison is empty for the same serial and for a serial that
    differs only in a declared mask, and it is NOT empty for a changed line the masks must not hide."""

    def setUp(self):
        self.ledger = _before("c2-ledger")
        self.c1plain = _before("c1-plain")

    def test_the_same_serial_and_a_masked_difference_compare_empty(self):
        self.assertEqual(serial_diff(self.ledger, self.ledger), [])
        moved = re.sub(r"ENTROPY-A: [0-9a-f]+", "ENTROPY-A: 00000000000000000000000000000000", self.ledger)
        moved = re.sub(r"(WALLCLOCK: .*s=)0x[0-9a-f]+", r"\g<1>0x00000001", moved)
        moved = re.sub(r"(artifact=core sha256=)[0-9a-f]{64}", r"\g<1>" + "0" * 64, moved)
        moved = re.sub(r"(num=0x000000e4 cat=\S+ arg=\S+ ans=)0x[0-9a-f]+", r"\g<1>0x1", moved)
        self.assertNotEqual(moved, self.ledger)
        self.assertEqual(serial_diff(self.ledger, moved), [])

    def test_a_changed_module_line_is_not_hidden(self):
        moved = self.ledger.replace("MODULE: count=0x00000002", "MODULE: count=0x00000003", 1)
        self.assertNotEqual(moved, self.ledger)
        self.assertNotEqual(serial_diff(self.ledger, moved), [])

    def test_the_interpreter_row_is_not_masked_only_the_core_row_is(self):
        moved = re.sub(r"(artifact=interpreter sha256=)[0-9a-f]{64}", r"\g<1>" + "0" * 64, self.ledger)
        self.assertNotEqual(moved, self.ledger)
        self.assertNotEqual(serial_diff(self.ledger, moved), [])

    def test_a_serve_row_other_field_is_not_masked(self):
        moved = re.sub(r"(num=0x000000e4 cat=\S+ arg=)0x[0-9a-f]+", r"\g<1>0x00000000000000ff", self.ledger, count=1)
        self.assertNotEqual(moved, self.ledger)
        self.assertNotEqual(serial_diff(self.ledger, moved), [])

    def test_the_grant_frame_counts_are_masked_but_the_socket_row_count_is_not(self):
        grant = _before("gcontrol")
        moved = re.sub(r"(SOCKET-ACT-FRAMES-SENT:) 0x[0-9a-f]+ RECV: 0x[0-9a-f]+", r"\g<1> 0x00000001 RECV: 0x00000001", grant)
        moved = re.sub(r"(FRAME-ROWS:) 0x[0-9a-f]+", r"\g<1> 0x00000001", moved)
        moved = re.sub(r"(SA-TRAIL-ROWS:) 0x[0-9a-f]+", r"\g<1> 0x00000001", moved)
        self.assertNotEqual(moved, grant)
        self.assertEqual(serial_diff(grant, moved), [])
        row = re.sub(r"(SA-TRAIL-SOCK-ROWS:) 0x[0-9a-f]+", r"\g<1> 0x0000002b", grant)
        self.assertNotEqual(row, grant)
        self.assertNotEqual(serial_diff(grant, row), [], "the socket-row count is compared, not masked")

    def test_an_added_governed_act_line_is_not_hidden(self):
        moved = self.ledger.replace("SEALED-ARTIFACT-COUNT:", "SEALED-ARTIFACT WROTE: sealed-artifact artifact=extra sha256=" + "0" * 64
                                    + " [readback=ok]\nSEALED-ARTIFACT-COUNT:", 1)
        self.assertNotEqual(moved, self.ledger)
        self.assertNotEqual(serial_diff(self.ledger, moved), [])

    def test_a_serial_differing_only_in_the_eight_masked_kinds_compares_empty(self):
        # C9-MAINT-25 (A3): the green control of every plant below. Each kind alone, then all together, on the ledger serial
        # (and on the granted serial, which also carries SOCKET-ACT-POOL).
        grant = _before("gcontrol")
        for name, base, pat, repl in (
                ("PMM free frames", self.ledger, r"^(PMM: init, free frames=)0x[0-9a-f]+$", r"\g<1>0x0000beef"),
                ("MODULE phys", self.ledger, r"^(MODULE: count=0x[0-9a-f]+ )phys=0x[0-9a-f]+", r"\g<1>phys=0x0000000000001000"),
                ("CORE-MODULE phys and len", self.ledger, r"^CORE-MODULE: phys=0x[0-9a-f]+ len=0x[0-9a-f]+$", "CORE-MODULE: phys=0x1 len=0x2"),
                ("PACK len and crc", self.ledger, r"^(PACK: )len=0x[0-9a-f]+ crc=0x[0-9a-f]+$", r"\g<1>len=0x1 crc=0x2"),
                ("FRAME-POOL-FREE-AT-EXIT", self.ledger, r"^(FRAME-POOL-FREE-AT-EXIT: )0x[0-9a-f]+$", r"\g<1>0x1"),
                ("FRAME-POOL-FREE-LOWWATER", self.ledger, r"^(FRAME-POOL-FREE-LOWWATER: )0x[0-9a-f]+$", r"\g<1>0x2"),
                ("the append-open SERVE-ROW ans", self.ledger, r"^(SERVE-ROW seq=\S+ num=0x00000101 cat=0x00000003 arg=0x0000000000080441 ans=)0x[0-9a-f]+", r"\g<1>0xfff"),
                ("SOCKET-ACT-POOL free0 first last low", grant,
                 r"^SOCKET-ACT-POOL free0=0x[0-9a-f]+ (sends=0x[0-9a-f]+) first=0x[0-9a-f]+ last=0x[0-9a-f]+ (drain=0x[0-9a-f]+) low=0x[0-9a-f]+$",
                 r"SOCKET-ACT-POOL free0=0x1 \1 first=0x2 last=0x3 \2 low=0x4")):
            with self.subTest(kind=name):
                moved = _sub1(base, pat, repl)
                self.assertNotEqual(moved, base)
                self.assertEqual(serial_diff(base, moved), [])
        self.assertEqual(serial_diff(self.ledger, _move_masked(self.ledger)), [])
        self.assertEqual(serial_diff(grant, _move_masked(grant)), [])
        self.assertNotEqual(_move_masked(self.ledger), self.ledger)

    def test_each_c9_maint25_plant_is_not_hidden_beside_its_green_control(self):
        # rule 16 / L19: each plant changes a line, a field or a row shape the eight masks must NOT hide, and the control
        # beside it (only masked fields moved, or the base itself) compares empty on the same compare.
        cases = a3_plant_cases(self.ledger, _before("gcontrol"), _before("gslot0-GOVWORK1").partition("=====PEER=====")[0])
        self.assertEqual(len(cases), 13)
        for name, base, control, plant in cases:
            with self.subTest(plant=name):
                self.assertNotEqual(plant, base)
                self.assertEqual(serial_diff(base, control), [], "the control beside this plant is not empty")
                self.assertNotEqual(serial_diff(base, plant), [], "the plant is hidden by a mask: " + name)
        # C9-MAINT-34 (the same method, so the module's test count does not move): the scan is set aside, one placeholder per run
        # and kind (C9-MAINT-36). `hidden` plants are the scan's own growth: empty under the collapse and NOT empty under the
        # comparison before C9-MAINT-34 (the reference); the others are changes the collapse must not hide: non-empty under both.
        # `blind34` True: the C9-MAINT-34 one-placeholder collapse reads the plant as UNCHANGED (the growth, lawfully; a lost, moved
        # or added summary, its blindness, which is what C9-MAINT-36 closes).
        import difflib
        more = [(t, _before(t)) for t in ("c4-guest-alone", "c5-sealed-guest", "gcontrol")]
        scan_cases = a3_scan_cases(self.c1plain, self.ledger, more)
        self.assertEqual(len(scan_cases), 15 + 4 * 5)
        for name, base, plant, hidden, blind34 in scan_cases:
            with self.subTest(scan_plant=name):
                self.assertNotEqual(plant, base)
                self.assertEqual(serial_diff(base, base), [])
                old_diff = list(difflib.unified_diff(_norm_masks_only(base), _norm_masks_only(plant), "before", "after", lineterm="", n=0))
                self.assertNotEqual(old_diff, [], "the OLD comparison does not red this case (no reference): " + name)
                if hidden:
                    self.assertEqual(serial_diff(base, plant), [], "the scan's growth is not set aside: " + name)
                    self.assertEqual(len([d for d in old_diff if d[:1] in "+-" and not d.startswith(("+++", "---"))]), 9, name)
                else:
                    self.assertNotEqual(serial_diff(base, plant), [], "the plant is hidden by the collapse: " + name)
                if blind34 is not None:
                    ref = list(difflib.unified_diff(_norm_maint34_reference(base), _norm_maint34_reference(plant), "before", "after", lineterm="", n=0))
                    self.assertEqual(ref == [], blind34, "the C9-MAINT-34 collapse reads this plant %s: %s" % ("unchanged" if ref == [] else "as changed", name))

    # AWIG-RENAME-BULK (SCREEN class): the printed-words derivation of the filed controls, shown on the host.
    def test_the_printed_words_derivation_moves_only_the_printed_banner_lines_and_they_read_as_the_body_prints_them(self):
        tags = ("c1-plain", "c2-ledger", "c4-guest-alone", "c5-sealed-guest", "gcontrol",
                "gslot0-GOVGUES1", "gslot0-GOVPROB1", "gslot0-GOVSEGM1", "gslot0-GOVWORK1")
        kmain, enclosure = _read("kmain.c"), _read("enclosure.c")
        self.assertIn('serial_puts("Awig OS body: memory bring-up (nested guest, no Linux beneath)\\n");', kmain)
        self.assertIn("drives Awig OS's ", enclosure)
        # the derived socket-act line is, byte for byte, the string enclosure.c prints (its adjacent C literals joined)
        i = enclosure.index('serial_puts("SOCKET-ACT: the socket act on the body')
        printed = "".join(re.findall(r'"((?:[^"\\]|\\.)*)"', enclosure[i:enclosure.index(");", i)])).replace("\\n", "")
        self.assertIn(printed, _printed_words(_before("gcontrol")).splitlines())
        for tag in tags:
            with self.subTest(tag=tag):
                old = _before(tag)
                new = _printed_words(old)
                ol, nl = old.splitlines(), new.splitlines()
                self.assertEqual(len(ol), len(nl), "a line was added or lost")
                moved = [(a, b) for a, b in zip(ol, nl) if a != b]
                self.assertTrue(moved, "the derivation moved nothing")
                for a, b in moved:
                    self.assertIn("gov-" "os", a)
                    self.assertNotIn("gov-" "os", b)
                    self.assertTrue(a.startswith("gov-" "os body: memory bring-up") or a.startswith("SOCKET-ACT: the socket act on the body"), a)
                    self.assertEqual(a.replace("gov-" "os body:", "Awig OS body:").replace("gov-" "os's", "Awig OS's"), b)
                self.assertEqual(nl[1], "Awig OS body: memory bring-up (nested guest, no Linux beneath)")
                self.assertNotIn("gov-" "os", new)
                self.assertEqual(len(moved), 2 if tag == "gcontrol" else 1, "only the banner (and, on the granted control, the socket act's `drives` line) is printed with the old name")
                # the derived control is the filed one with those lines moved: it differs from the filed serial under the declared masks
                # (the banner is not masked), and it equals itself.
                self.assertNotEqual(serial_diff(old, new), [])
                self.assertEqual(serial_diff(new, new), [])

    def test_the_printed_words_derivation_cannot_hide_any_other_change(self):
        # L19: a boot that differs from the derived control anywhere but the printed words reds; a boot that still prints the old banner reds.
        new = _printed_words(_before("c1-plain"))
        self.assertEqual(serial_diff(new, new.replace("MULTIBOOT: OK", "MULTIBOOT: NO", 1)) != [], True)
        self.assertNotEqual(serial_diff(new, new.replace("Awig OS body:", "gov-" "os body:", 1)), [])
        self.assertNotEqual(serial_diff(new, new.replace("Awig OS body:", "Awig OS  body:", 1)), [])
        led = _printed_words(_before("gslot0-GOVWORK1")).partition("=====PEER=====")[0]
        self.assertNotEqual(serial_diff(led, led.replace("MODULE-SLOT-0 (a GOVWORK1 module", "MODULE-SLOT-0 (a GOVWORK2 module", 1)), [])


@unittest.skipUnless(GUEST, "SKIP BODY-BOOT: needs the pinned guest (6.8.0-134) + nested qemu over SSH -p 2222")
class TestA3NothingElseMoves(unittest.TestCase):
    """A3: the four non-GRANT control boots of the boot clause, taken again on the EDITED tree, differ from the
    unedited controls by no line outside the declared masks."""

    @classmethod
    def setUpClass(cls):
        plain, ledger = _build("plain", "plain"), _build("ledger", "ledger")
        g = _guest_module()
        cls.after = {
            "c1-plain": _boot(plain, [], None, "a3-c1", CEIL_PLAIN),
            "c2-ledger": _boot(ledger, ["%s/sealed.img" % ledger, "%s/core.img" % ledger], _mkdisk("a3-c2"), "a3-c2", CEIL_LEDGER),
            "c4-guest-alone": _boot(plain, [g], None, "a3-c4", CEIL_GUEST_ALONE),
            "c5-sealed-guest": _boot(ledger, ["%s/sealed.img" % ledger, g], _mkdisk("a3-c5"), "a3-c5", CEIL_SEALED_GUEST),
        }

    def test_each_control_boot_ends_where_it_ended_before(self):
        for tag, b in self.after.items():
            with self.subTest(control=tag):
                self.assertTrue(b["hit"])
                self.assertTrue(boots_through(b["serial"]), b["serial"][-1500:])
                self.assertEqual(b["serial"].strip().splitlines()[-1], "BODY-HALT")

    def test_each_control_boot_prints_its_serial_unchanged_line_for_line(self):
        for tag, b in self.after.items():
            with self.subTest(control=tag):
                self.assertEqual(serial_diff(_control_for_boot(tag), b["serial"]), [])


@unittest.skipUnless(GUEST, "SKIP BODY-BOOT: needs the pinned guest (6.8.0-134) + nested qemu over SSH -p 2222")
class TestA3GrantControlsUnchanged(unittest.TestCase):
    """A3, the fifth control of the boot clause: the GRANT image's granted boot and its four slot-0 refusals, taken
    again on the EDITED tree by the GRANT module's own helpers (tests/test_c7_p3b_6c_iii_a1_grant_first.py), print
    what they printed before the edit: the control line for line under the same declared masks, the four refusals
    line for line under the same declared masks too (C9-MAINT-25: identical after the masks, which set aside the
    free-frame count of the PMM line and nothing else a refusal prints; the refusal text itself is compared whole)."""

    @classmethod
    def setUpClass(cls):
        import test_c7_p3b_6c_iii_a1_grant_first as g
        _GRANT_USED["done"] = True
        g._build("granted")
        g._mkdisk()
        cls.control = g._boot("m8-gcontrol", build_tag="granted")[0]
        cls.control_s = g._ELAPSED["m8-gcontrol"]
        cls.refused, cls.refused_s = {}, {}
        for m in MAGICS:
            cls.refused[m] = g._boot("m8-gslot0-" + m, build_tag="granted", initrd=(g._magic_file(m), "sealed.img"))[0]
            cls.refused_s[m] = g._ELAPSED["m8-gslot0-" + m]

    def test_the_granted_control_prints_its_serial_unchanged_line_for_line(self):
        self.assertLessEqual(self.control_s, CEIL_GRANT, "over its derived ceiling")
        self.assertTrue(self.control.strip().endswith("BODY-HALT"), self.control[-800:])
        self.assertEqual(serial_diff(_control_for_boot("gcontrol"), self.control), [])

    def test_the_four_grant_refusals_are_byte_identical_to_c9_maint4s(self):
        for m in MAGICS:
            with self.subTest(magic=m):
                self.assertLessEqual(self.refused_s[m], CEIL_REFUSAL, "over its derived ceiling")
                want = _control_for_boot("gslot0-" + m).partition("=====PEER=====")[0].split("\n", 1)[1]
                # identical AFTER THE DECLARED MASKS (C9-MAINT-25): the same _norm as the control compares; the free-frame
                # count on the PMM line is the one field a refusal moves with the body's size, every other line is equal
                self.assertEqual(_norm(self.refused[m]), _norm(want))


if __name__ == "__main__":
    unittest.main()
