# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: test · OS-architecture / trusted-boot
# vocabulary (a freestanding kernel body recognises a multiboot module by its OWN leading content, never by
# its position in the loader's module list, and hashes it on serial — a measured-boot idiom, as in the
# seL4/gVisor/Fuchsia literature). NON-GOAL: no offensive capability; this battery boots a REAL nested body
# with no disk attached at all and reads its real serial output — never a simulated or fabricated boot. The
# one planted difference across the position check (A3) is a REAL alternate compiled build
# (-DPLANT_C9P1D_POSITION_CORE); the one planted difference across the byte check (A4) is a REAL flipped byte
# in a copied module file. Validated by building and reading a real booted body, never by attack
# (governance-work-method). Every kernel touch is the guest's nested qemu (L11 / EP-00 rule 9 / §A21).
# Full declaration: SCOPE-STATEMENT.md.
"""C9 P1d acceptance — THE TREE MODULE, CAPTURED (planning/exec/C9-P1d-THE-TREE-WITHOUT-A-DISK.md; archi
:5872/:5875; re-mint 48871990fae998f9583ec9726698ac380c0b0c9534d7ff665efb54ef2c0ceeac).

  A2  TestA2CapturedAndTheLawStillFires   sealed.img + core.img + probetree.img, no -drive: TREE-MODULE's
                                          serial sha256 equals the host-side sha256 of probetree.img (two
                                          independent sources); CORE-MODULE names core.img's length, not the
                                          tree's; the boot is BOOT-REFUSED: NO-RECORD / BODY-REFUSED-HALT with
                                          no ENCLOSURE-ACTS — exactly the law O01B already fires (unchanged).
  A3  TestA3ContentNotPosition            sealed.img, THEN probetree.img (the tree at mods[1]), THEN core.img,
                                          no disk: the same TREE-MODULE sha, CORE-MODULE naming core.img's
                                          length (not the tree's, despite standing at mods[1]), the same
                                          refusal. PLANT (L19): a build compiled with
                                          -DPLANT_C9P1D_POSITION_CORE (the OLD "mods[1] is always core" rule)
                                          reports CORE-MODULE with the TREE's length on this same boot — the
                                          position check reds.
  A4  TestA4TreeAloneIsInert              sealed.img + probetree.img ONLY, no disk, no core: no CORE-MODULE
                                          line, no O01B refusal (ENCLOSURE-ACTS: PASS), the interpreter still
                                          stops at the known FileNotFoundError on '/rec/runmod' (P1a
                                          serial-usb-bios.txt) — a tree module alone serves nothing yet.
                                          PLANT: a probetree.img with one byte flipped prints a DIFFERENT
                                          serial sha256 — the hash is of the bytes, not a label.

A2-A4 build+boot in the NESTED guest and skip when the pinned guest is not reachable over SSH — including
under the host per-module sweep's `nossh` shim (PATH-shadowed `ssh` that always exits 255) and the explicit
AWIGOS_GUEST_BLOCKED escape hatch, either enough on its own to skip cleanly.

Usage (guest-driven, from the repo root):
    PYTHONPATH=src:tests python3 -m unittest tests.test_c9_p1d_tree_module -v
"""

import os
import re
import subprocess
import sys
import time
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, os.pardir))
SRC = os.path.join(ROOT, "src")
sys.path.insert(0, SRC)
if HERE not in sys.path:
    sys.path.append(HERE)
import body_boot_guard as _bbg  # noqa: E402  the shared one-nested-body-boot-at-a-time guest lock + own-pid
                                 # cleanup [C7-MAINT-BODY-BOOT-SCOPED-CLEANUP] — every test file that starts a
                                 # nested qemu on the guest uses this, this one included.

_KEY = os.path.expanduser("<KEYPATH>")
_SSH = ["<SSH-INVOCATION>", "-i", _KEY, "-o", "StrictHostKeyChecking=no",
        "-o", "UserKnownHostsFile=/dev/null", "-o", "LogLevel=ERROR", "-o", "ConnectTimeout=15",
        "-o", "BatchMode=yes", "<GUEST>"]
_WD = "<HOME>/p1d-scratch"      # this unit's OWN guest scratch dir, removed at close (brief)
_QEMU = "qemu-system-x86_64 -cpu qemu64 -display none -no-reboot -m 256 -rtc base=utc"

NO_RECORD_LINE = "BOOT-REFUSED: NO-RECORD"
REFUSED_HALT = "BODY-REFUSED-HALT"
RUNMOD_NOT_FOUND = "FileNotFoundError: [Errno 2] No such file or directory: '/rec/runmod'"
_TREE_RE = re.compile(r"^TREE-MODULE: len=0x([0-9a-f]+) sha256=([0-9a-f]{64})$", re.M)
_CORE_RE = re.compile(r"^CORE-MODULE: phys=0x[0-9a-f]+ len=0x([0-9a-f]+)$", re.M)
_MODULE_COUNT_RE = re.compile(r"^MODULE: count=0x([0-9a-f]+) ", re.M)


def _guest_reachable():
    try:
        r = subprocess.run(_SSH + ["uname -r; command -v qemu-system-x86_64 >/dev/null && echo QEMU"],
                           capture_output=True, timeout=25)
    except Exception:
        return False
    out = r.stdout.decode(errors="replace")
    return r.returncode == 0 and "6.8.0-134-generic" in out and "QEMU" in out


GUEST = _guest_reachable() and not os.environ.get("AWIGOS_GUEST_BLOCKED")
_SEEDED = {"done": False}
_BUILT = {}
_PROBE = {}
_BOOTS = {}


def _ssh(cmd, timeout=60, check=False, data=None):
    return subprocess.run(_SSH + [cmd], input=data, capture_output=True, timeout=timeout, check=check)


def _seed():
    """Tar the LIVE src/ + tests/ (both needed: build.sh compiles from src/awigos/body, and mkdisk.py's tree-walk
    reads src/ AND tests/ as siblings) into <_WD>/tree/{src,tests} on the guest, once."""
    if _SEEDED["done"]:
        return
    data = subprocess.run(["tar", "-czf", "-", "--exclude=__pycache__", "-C", ROOT, "src", "tests"],
                          capture_output=True, timeout=180, check=True).stdout
    r = _ssh("rm -rf %s && mkdir -p %s/tree && tar -xzf - -C %s/tree" % (_WD, _WD, _WD),
             timeout=180, data=data)
    assert r.returncode == 0, "guest seed failed: " + r.stderr.decode(errors="replace")
    _SEEDED["done"] = True


def _build(fault=""):
    """LEDGER=1 build (the SAME single-flag config test_c9_p1b_probe_image.py's _build_ledger uses): stages
    sealed.img (the real interpreter attempting /rec/runmod, A4) AND core.img (the unconditional verbatim
    copy of body.img, build.sh:521) in one pass. `fault`, when set, is the ONE extra -D flag build.sh's
    generic FAULT wiring (build.sh:478-479) passes straight to the compiler — PLANT_C9P1D_POSITION_CORE
    (A3's real alternate build), never a simulated difference."""
    key = fault or "clean"
    if key in _BUILT:
        return _BUILT[key]
    _seed()
    out = "%s/out-%s" % (_WD, key)
    r = _ssh("cd %s/tree/src/awigos && LEDGER=1 bash body/build.sh body %s %s > %s.log 2>&1"
             % (_WD, out, fault, out), timeout=600)
    if r.returncode != 0:
        tail = _ssh("tail -40 %s.log" % out, timeout=30).stdout.decode(errors="replace")
        raise AssertionError("guest LEDGER build (%s) failed:\n%s" % (key, tail))
    _BUILT[key] = out
    return out


def _probe_tree(out, runmod="test_ep14b"):
    """Build probetree.img ONCE into a build's own out dir (its bytes never depend on kmain.c's PLANT flag,
    so every boot — clean or position-plant — reuses this SAME file)."""
    if "img" in _PROBE:
        return _PROBE["img"]
    _seed()
    r = _ssh("cd %s/tree && AWIGOS_PROBETREE=1 AWIGOS_RUNMOD=%s PYTHONPATH=src python3 src/awigos/body/mkdisk.py %s/probetree.img"
             % (_WD, runmod, out), timeout=120)
    assert r.returncode == 0, "guest probetree.img build failed: " + r.stdout.decode(errors="replace") \
        + r.stderr.decode(errors="replace")
    _PROBE["img"] = "%s/probetree.img" % out
    return _PROBE["img"]


def _flip_one_byte(src_path, tag):
    """A SEPARATE copy of `src_path` with ONE byte flipped (A4's plant) — never the original."""
    dst = "%s/probetree-plant-%s.img" % (_WD, tag)
    _ssh("cp %s %s && python3 -c \"b=bytearray(open('%s','rb').read()); b[len(b)//2]^=0xff; "
         "open('%s','wb').write(bytes(b))\"" % (src_path, dst, dst, dst), timeout=60, check=True)
    return dst


def _sha256(path):
    r = _ssh("sha256sum %s" % path, timeout=30)
    assert r.returncode == 0, "sha256sum failed for %s: %s" % (path, r.stderr.decode(errors="replace"))
    return r.stdout.decode().split()[0]


def _boot(out_or_paths, modules, tag, markers, wait_s, settle_s=5):
    """Boot -kernel <out>/body.img in a NESTED qemu, `modules` as one comma-joined -initrd (NO disk at all —
    every A2-A4 boot here is diskless). `out_or_paths` is either a build's `out` dir (modules are its own
    files) or an explicit list of full module paths when a module (a plant copy) lives elsewhere — a dict
    with "out" and optional per-module overrides keeps this one function for both shapes.

    BOOT LAW (brief): a bounded wait-and-retry (20 tries, 15s apart) for guest free memory >= 1000 MiB, guest
    `df /` free >= 500M, and ZERO nested qemu BY PROCESS NAME (`pgrep -c -x qemu-system-x86`, never by full
    command line — an `-f` match on "qemu-system-x86_64" would also match this very shell's own argv, which
    contains that text later as the boot command). THEN the guest-wide one-boot-at-a-time lock
    [C7-MAINT-BODY-BOOT-SCOPED-CLEANUP] (body_boot_guard.LOCKED, a real `flock`), the boot's OWN -pidfile, and
    `kill_own` (never a name-pattern kill) to stop it. Returns {"serial": str, "alive": bool}."""
    if tag in _BOOTS:
        return _BOOTS[tag]
    out = out_or_paths["out"]
    paths = [out_or_paths.get(m, "%s/%s" % (out, m)) for m in modules]
    ser = "%s/serial-%s.txt" % (_WD, tag)
    pidf = "%s/qemu-%s.pid" % (_WD, tag)
    initrd = "-initrd \"%s\" " % ",".join(paths)
    remote = (
        "READY=0; AVAIL=0; NESTED=1; DFREE=0; "
        "for _k in $(seq 1 20); do "
        "AVAIL=$(free -m | awk '/Mem:/{print $7}'); NESTED=$(pgrep -c -x qemu-system-x86); "
        "DFREE=$(df -m / | awk 'NR==2{print $4}'); "
        "if [ \"$AVAIL\" -ge 1000 ] && [ \"$NESTED\" -eq 0 ] && [ \"$DFREE\" -ge 500 ]; then READY=1; break; fi; "
        "sleep 15; done; "
        "if [ \"$READY\" -ne 1 ]; then echo BOOT-SKIPPED avail=$AVAIL nested=$NESTED dfree=$DFREE; exit 0; fi; "
        "rm -f %s %s; %ssetsid timeout --signal=KILL %d %s -serial file:%s -kernel %s/body.img %s-pidfile %s "
        "</dev/null >/dev/null 2>&1 & sleep 2; echo launched"
        % (ser, pidf, _bbg.LOCKED, wait_s + settle_s + 90, _QEMU, ser, out, initrd, pidf))
    r = _ssh(remote, timeout=60 + _bbg.LOCK_WAIT_S + wait_s + settle_s)
    out_txt = r.stdout.decode(errors="replace")
    if "BOOT-SKIPPED" in out_txt:
        raise AssertionError("boot skipped as unsafe (memory/disk/nested-count): " + out_txt)
    alt = "|".join(markers)
    deadline = time.time() + wait_s
    while time.time() < deadline:
        rr = _ssh("grep -qE '%s' %s 2>/dev/null && echo HIT; "
                  "[ -f %s ] && kill -0 $(cat %s) 2>/dev/null && echo RUNNING; true" % (alt, ser, pidf, pidf),
                  timeout=30)
        if b"HIT" in rr.stdout or b"RUNNING" not in rr.stdout:
            break
        time.sleep(2)
    first = _ssh("cat %s 2>/dev/null" % ser, timeout=30).stdout.decode(errors="replace").replace("\r", "")
    if settle_s:
        time.sleep(settle_s)
    rk = _ssh("[ -f %s ] && kill -0 $(cat %s) 2>/dev/null && echo ALIVE; cat %s 2>/dev/null; "
              "%s; sleep 1; true" % (pidf, pidf, ser, _bbg.kill_own(pidf)), timeout=30)
    text = rk.stdout.decode(errors="replace").replace("\r", "")
    alive = text.startswith("ALIVE\n")
    serial = text[len("ALIVE\n"):] if alive else text
    _BOOTS[tag] = {"serial_at_marker": first, "serial": serial, "alive": alive}
    return _BOOTS[tag]


def tearDownModule():
    if GUEST and _SEEDED["done"]:
        _ssh("%s; true" % _bbg.kill_own_under(_WD), timeout=60)
        # remove THIS module's own scratch folder, by its exact path, boots stopped first
        # [C7-MAINT-BODY-TEST-SCRATCH-FOLLOW-ON]. body_boot_guard.remove_own() only accepts a literal
        # /tmp/<name> path (every OTHER body-boot test's scratch lives there); the brief for this unit
        # names the guest scratch dir "~/p1d-scratch" (<HOME>/p1d-scratch), outside that helper's
        # accepted shape, and body_boot_guard.py is shared test infra outside this unit's fence — never
        # edited for one caller's path. `_WD` is a fixed Python string literal above (never built from
        # input), so the "one exact folder, never a pattern" property remove_own enforces for its /tmp
        # callers holds here by construction; this is the same `rm -rf --` form remove_own itself builds,
        # against this unit's own literal constant.
        _ssh("rm -rf -- %s; true" % _WD, timeout=120)


def _refused_no_record(serial):
    """A2/A3's refusal predicate: the no-record refusal, the refused halt, and no ENCLOSURE-ACTS anywhere —
    same shape as test_o01b.py's TestA1NoRecordRefuses, restated locally (test_o01b.py is MUST NOT TOUCH and
    not imported from, so this unit owns its own small copy of the one predicate it needs)."""
    lines = [ln for ln in serial.splitlines() if ln.strip()]
    if len(lines) < 2 or lines[-1] != REFUSED_HALT or not lines[-2].startswith(NO_RECORD_LINE):
        return False
    return "ENCLOSURE-ACTS" not in serial


@unittest.skipUnless(GUEST, "SKIP BODY-BOOT: needs the pinned guest (6.8.0-134) + nested qemu over SSH -p 2222")
class TestA2CapturedAndTheLawStillFires(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.out = _build()
        cls.probe = _probe_tree(cls.out)
        cls.probe_sha = _sha256(cls.probe)
        cls.core_len = int(_ssh("stat -c %%s %s/core.img" % cls.out, timeout=30).stdout.decode().strip())
        cls.b = _boot({"out": cls.out}, ["sealed.img", "core.img", "probetree.img"], "a2",
                      (REFUSED_HALT,), 90)

    def test_module_count_is_three(self):
        m = _MODULE_COUNT_RE.search(self.b["serial"])
        self.assertIsNotNone(m, self.b["serial"][-1000:])
        self.assertEqual(int(m.group(1), 16), 3)

    def test_tree_module_sha_matches_the_host_side_hash(self):
        m = _TREE_RE.search(self.b["serial"])
        self.assertIsNotNone(m, "no TREE-MODULE line:\n" + self.b["serial"][-1500:])
        self.assertEqual(m.group(2), self.probe_sha, "the body's own sha256 disagrees with sha256sum")

    def test_core_module_names_core_imgs_length_not_the_trees(self):
        m = _CORE_RE.search(self.b["serial"])
        self.assertIsNotNone(m, "no CORE-MODULE line:\n" + self.b["serial"][-1500:])
        reported = int(m.group(1), 16)
        self.assertEqual(reported, self.core_len)
        tm = _TREE_RE.search(self.b["serial"])
        self.assertNotEqual(reported, int(tm.group(1), 16), "CORE-MODULE must not equal the tree's length")

    def test_the_law_still_fires_exactly_as_today(self):
        self.assertTrue(_refused_no_record(self.b["serial"]),
                        "O01B's no-record refusal, and nothing after:\n" + self.b["serial"][-1500:])
        self.assertTrue(self.b["alive"], "the refused body halts in place (qemu alive)")
        self.assertEqual(self.b["serial_at_marker"], self.b["serial"],
                         "nothing was written during the settle window")


@unittest.skipUnless(GUEST, "SKIP BODY-BOOT: needs the pinned guest (6.8.0-134) + nested qemu over SSH -p 2222")
class TestA3ContentNotPosition(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.out = _build()
        cls.probe = _probe_tree(cls.out)
        cls.probe_sha = _sha256(cls.probe)
        cls.core_len = int(_ssh("stat -c %%s %s/core.img" % cls.out, timeout=30).stdout.decode().strip())
        # the tree at mods[1]; the real core AFTER it
        cls.b = _boot({"out": cls.out}, ["sealed.img", "probetree.img", "core.img"], "a3", (REFUSED_HALT,), 90)

    def test_tree_sha_the_same_regardless_of_position(self):
        m = _TREE_RE.search(self.b["serial"])
        self.assertIsNotNone(m, self.b["serial"][-1500:])
        self.assertEqual(m.group(2), self.probe_sha)

    def test_core_module_still_names_core_imgs_length(self):
        """THE CONTENT TEST: the tree stands at mods[1] (the position the OLD rule took unconditionally),
        and CORE-MODULE still names core.img's real length, not the tree's."""
        m = _CORE_RE.search(self.b["serial"])
        self.assertIsNotNone(m, self.b["serial"][-1500:])
        self.assertEqual(int(m.group(1), 16), self.core_len)

    def test_the_law_still_fires(self):
        self.assertTrue(_refused_no_record(self.b["serial"]), self.b["serial"][-1500:])

    def test_plant_position_based_recognition_reds_the_check(self):
        """PLANT (L19): a build compiled with -DPLANT_C9P1D_POSITION_CORE (kmain.c's OLD "mods[1] is always
        core" rule, real and compiled, never simulated) reports CORE-MODULE with the TREE's length on this
        SAME module order — proving test_core_module_still_names_core_imgs_length's check CAN fail."""
        plant_out = _build(fault="PLANT_C9P1D_POSITION_CORE")
        _copy_probe_into(plant_out, self.probe)   # same bytes, copied in rather than re-walked
        b = _boot({"out": plant_out}, ["sealed.img", "probetree.img", "core.img"], "a3-plant",
                  (REFUSED_HALT,), 90)
        core_m = _CORE_RE.search(b["serial"])
        tree_m = _TREE_RE.search(b["serial"])
        self.assertIsNotNone(core_m, b["serial"][-1500:])
        self.assertIsNotNone(tree_m, b["serial"][-1500:])
        reported_core_len = int(core_m.group(1), 16)
        reported_tree_len = int(tree_m.group(1), 16)
        # the plant's own proof: the position build reports the TREE's length as the core's
        self.assertEqual(reported_core_len, reported_tree_len,
                         "the position-based plant did not reproduce the wrong-core symptom")
        self.assertNotEqual(reported_core_len, self.core_len,
                            "the position plant must disagree with core.img's REAL length")


def _copy_probe_into(plant_out, clean_probe_path):
    """The position-plant build needs its OWN probetree.img PATH, but the bytes are identical to the clean
    build's (probetree.img depends only on mkdisk.py + the tree, never on kmain.c) — copy the already-built
    file across rather than re-walking the whole tree a second time. Returns the new path."""
    dst = "%s/probetree.img" % plant_out
    _ssh("cp %s %s" % (clean_probe_path, dst), timeout=60, check=True)
    return dst


@unittest.skipUnless(GUEST, "SKIP BODY-BOOT: needs the pinned guest (6.8.0-134) + nested qemu over SSH -p 2222")
class TestA4TreeAloneIsInert(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.out = _build()
        cls.probe = _probe_tree(cls.out)
        cls.probe_sha = _sha256(cls.probe)
        cls.b = _boot({"out": cls.out}, ["sealed.img", "probetree.img"], "a4",
                      (RUNMOD_NOT_FOUND, REFUSED_HALT), 90)

    def test_tree_module_still_recognised_and_hashed(self):
        m = _TREE_RE.search(self.b["serial"])
        self.assertIsNotNone(m, self.b["serial"][-1500:])
        self.assertEqual(m.group(2), self.probe_sha)

    def test_no_core_module_and_no_o01b_refusal(self):
        s = self.b["serial"]
        self.assertNotIn("CORE-MODULE", s)
        self.assertNotIn("BOOT-REFUSED", s)
        self.assertIn("ENCLOSURE-ACTS: PASS", s, "a tree-alone boot still proceeds like today's one-module boot")

    def test_runs_exactly_as_todays_one_module_boot(self):
        self.assertIn(RUNMOD_NOT_FOUND, self.b["serial"],
                     "the known today-failure (P1a serial-usb-bios.txt) did not reproduce:\n"
                     + self.b["serial"][-1500:])

    def test_plant_one_flipped_byte_prints_a_different_sha(self):
        """PLANT: the serial hash is of the BYTES, never a label — one flipped byte changes it."""
        plant = _flip_one_byte(self.probe, "a4")
        b = _boot({"out": self.out, "probetree.img": plant}, ["sealed.img", "probetree.img"], "a4-plant",
                  (RUNMOD_NOT_FOUND, REFUSED_HALT), 90)
        m = _TREE_RE.search(b["serial"])
        self.assertIsNotNone(m, b["serial"][-1500:])
        self.assertNotEqual(m.group(2), self.probe_sha, "a flipped byte did not change the reported sha256")


if __name__ == "__main__":
    unittest.main()
