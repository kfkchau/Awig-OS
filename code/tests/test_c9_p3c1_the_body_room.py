# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: test · OS-architecture vocabulary (the
# body's one static record-read buffer sized to the largest entry it lawfully serves plus stated slack, a
# named refusal for any entry larger than the buffer, and the loaded image's end measured against the
# linker's 0x400000 limit). NON-GOAL: no offensive capability; every boot here is a REAL nested body boot in
# the pinned lab guest's nested qemu only. Validate by building and reading (governance-work-method). Full
# declaration: SCOPE-STATEMENT.md.
"""C9-P3c1 acceptance — THE BODY'S ROOM BEFORE THE BOX (planning/exec/C9-P3c1-THE-BODY-ROOM-BEFORE-THE-BOX.md;
archi :6135 ruling B, four binds; countersigned :6138).

THIS FILE HOLDS TWO THINGS, deliberately in one module (the C9-P1k pattern):

  TestRunRoomOnBody   THE RUN CLASS the body itself runs as `runmod` (RUNMOD below, read off the record disk
                      or the RAM tree module and imported by the LEDGER bootstrap). It opens each /rec/ name
                      the boot carries with os.open/os.read (no buffered layer between the program and the
                      served act) and prints one `P3C1-OPEN` line per name: the length and sha256 it read
                      back, or the errno it was refused with. On a disk boot it also drives the record pen:
                      appends one row of exactly the buffer's size and one of size+1, reading each back
                      (`P3C1-RECPEN`). It SKIPS itself whenever /rec/runmod is absent (every context other
                      than the body's own LEDGER run, the host sweep included).

  TestA1Margin / TestA2BoundOnDisk / TestA2A3BoundOnThePen
                      THE HOST-SIDE DRIVER, guest-gated. Builds the LEDGER body from a seed of the working
                      tree, lays the record disk through src/awigos/body/mkdisk.py's own build_image, boots the REAL
                      nested body and reads its serial.

  A1  two clean LEDGER builds give equal body.elf; 0x400000 - _bss_end >= 65536; src/awigos/body/linker.ld's sha256
      equals its pinned value. PLANT (L19): PLANT_P3C1_BUF_1MIB (the pre-P3c1 1 MiB size) reds the margin.
  A2  disk boot: an entry of exactly sizeof(g_recsrc_buf) bytes ("syskey") is served whole and byte-equal;
      sizeof+1 is refused with errno 27 (EFBIG) at the whole-load open ("keys.py"), at the trail snapshot's
      open ("trail", pre-laid), and at the record pen's read-back. PLANTS, one per site: the bound removed
      at that site -> the empty read appears there.
      pen boot (RAM copy site): with the buffer set to the probe-segment's own length S the segment is served
      whole; with S-1 it is refused by name (A3's below-the-segment plant is this same boot); PLANT: the bound
      removed with S-1 -> the truncated read (S-1 bytes) appears.
  The stick boot (A3's first half) is test_c9_p1k_probe_on_the_stick, run unchanged.

Usage (guest-driven, from the repo root):
    PYTHONPATH=src:tests python3 -m unittest tests.test_c9_p3c1_the_body_room -v
"""

import hashlib
import os
import re
import subprocess
import sys
import time
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, os.pardir))

RUNMOD = "test_c9_p3c1_the_body_room.TestRunRoomOnBody"
EFBIG = 27
MARGIN_FLOOR = 65536                       # archi :6135 bind 3, strict ">= 64 KiB"
CANONICAL_BASE = 0x400000                  # linker.ld:62 ASSERT(_bss_end < 0x400000), body.h CANONICAL_BASE
LINKER_LD_SHA256 = "6aa4d5a5506821044cdae5a9d8b3e797688ed3dbd60fdb9bbe6b1267ece4e017"   # src/awigos/body/linker.ld, pre-P3c1, re-hashed after the rename (AWIG-RENAME-BULK D2: the pass applied to the old text, 2f5d3fc9..., gives this digest; the two header comments only)


def pattern(n):
    """The deterministic content of every sized entry and pen row (fast on the body and the host alike)."""
    return (bytes(range(256)) * (n // 256 + 1))[:n]


# ============================================================================================
# THE RUN CLASS — executed ON THE BODY (LEDGER's bootstrap, via loadTestsFromName(RUNMOD))
# ============================================================================================

def _read_all(fd):
    out = bytearray()
    while True:
        b = os.read(fd, 1 << 20)
        if not b:
            return bytes(out)
        out += b


def _report_open(name):
    try:
        fd = os.open("/rec/" + name, os.O_RDONLY)
    except OSError as ex:
        print("P3C1-OPEN name=%s errno=%d" % (name, ex.errno))
        return None
    try:
        data = _read_all(fd)
    except OSError as ex:
        print("P3C1-OPEN name=%s read-errno=%d" % (name, ex.errno))
        return None
    finally:
        os.close(fd)
    print("P3C1-OPEN name=%s len=%d sha256=%s" % (name, len(data), hashlib.sha256(data).hexdigest()))
    return data


def _report_recpen(n):
    row = pattern(n)
    fd = os.open("/rec/record", os.O_WRONLY | os.O_APPEND)
    try:
        wrote = os.write(fd, row)
    finally:
        os.close(fd)
    fd = os.open("/rec/record", os.O_RDONLY)
    try:
        data = _read_all(fd)
    except OSError as ex:
        print("P3C1-RECPEN size=%d wrote=%d errno=%d" % (n, wrote, ex.errno))
        return
    finally:
        os.close(fd)
    print("P3C1-RECPEN size=%d wrote=%d len=%d sha256=%s"
          % (n, wrote, len(data), hashlib.sha256(data).hexdigest()))


class TestRunRoomOnBody(unittest.TestCase):
    """Runs INSIDE the body's own enclosed CPython; skips everywhere else."""

    def test_run_room_on_body(self):
        try:
            fd = os.open("/rec/runmod", os.O_RDONLY)
        except OSError:
            raise unittest.SkipTest("not running inside the body's own enclosed CPython (no /rec/runmod)")
        os.close(fd)
        eq = _report_open("syskey")                # disk boots: the sizeof-byte entry
        if eq is not None:
            _report_open("keys.py")                 # sizeof+1, the whole-load open
            _report_open("trail")                   # sizeof+1, pre-laid, the trail snapshot's open
            _report_recpen(len(eq))                 # the record pen read-back, sizeof
            _report_recpen(len(eq) + 1)             # and sizeof+1
        else:
            _report_open("probe-segment")           # pen boots: the RAM copy
        print("P3C1-DONE")
        sys.stdout.flush()


# ============================================================================================
# THE HOST-SIDE DRIVER — guest-gated, lazy (nothing runs at import: the body imports this module too)
# ============================================================================================

_WD = "/tmp/p3c1-body-room"
_SSH = ["<SSH-INVOCATION>", "-o", "StrictHostKeyChecking=no", "-o", "UserKnownHostsFile=/dev/null",
        "-o", "LogLevel=ERROR", "-o", "ConnectTimeout=10", "-o", "BatchMode=yes",
        "-i", os.path.expanduser("<KEYPATH>"), "<GUEST>"]
_SEEDED = {"done": False}
_BUILT = {}
_BOOTS = {}
_GUEST = {}
EVID = os.path.join(ROOT, "planning", "evidence", "C9-P3c1-THE-BODY-ROOM-BEFORE-THE-BOX")


def _guest_reachable():
    if "ok" in _GUEST:
        return _GUEST["ok"]
    ok = False
    if os.environ.get("AWIGOS_GUEST_BLOCKED") != "1":
        try:
            r = subprocess.run(_SSH + ["uname -r; command -v qemu-system-x86_64 >/dev/null && echo QEMU"],
                               capture_output=True, timeout=30)
            out = r.stdout.decode(errors="replace")
            ok = r.returncode == 0 and "6.8.0-134-generic" in out and "QEMU" in out
        except (OSError, subprocess.TimeoutExpired):
            ok = False
    _GUEST["ok"] = ok
    return ok


def _require_guest():
    if not _guest_reachable():
        raise unittest.SkipTest("needs the pinned guest (6.8.0-134) + nested qemu over SSH -p 2222")


def _ssh(cmd, timeout=90, data=None):
    return subprocess.run(_SSH + [cmd], capture_output=True, timeout=timeout, input=data)


def _seed():
    if _SEEDED["done"]:
        return
    data = subprocess.run(["tar", "-czf", "-", "--exclude=__pycache__", "-C", ROOT, "src", "tests", "tools/probe"],
                          capture_output=True, timeout=180, check=True).stdout
    r = _ssh("rm -rf %s && mkdir -p %s/clean && tar -xzf - -C %s/clean" % (_WD, _WD, _WD), timeout=180, data=data)
    assert r.returncode == 0, "guest seed failed: " + r.stderr.decode(errors="replace")
    _SEEDED["done"] = True


def _build(key, fault=""):
    """LEDGER build into out-<key>, with an optional build.sh FAULT word (-D<FAULT>). Cached per key."""
    if key in _BUILT:
        return _BUILT[key]
    _seed()
    out = "%s/out-%s" % (_WD, key)
    r = _ssh("cd %s/clean/src/awigos && LEDGER=1 bash body/build.sh body %s '%s' > %s.log 2>&1"
             % (_WD, out, fault, out), timeout=600)
    if r.returncode != 0:
        tail = _ssh("tail -60 %s.log" % out, timeout=30).stdout.decode(errors="replace")
        raise AssertionError("guest LEDGER build (%s) failed:\n%s" % (key, tail))
    _BUILT[key] = out
    return out


_PLANTS = {}


def _build_plant(key, fault):
    """A LEDGER build the caller expects may be REFUSED by the linker's wall (C9 P3c amendment, archi :6247):
    returns {"linked": bool, "out": dir, "log": tail of the build log}. Cached per key."""
    if key in _PLANTS:
        return _PLANTS[key]
    _seed()
    out = "%s/out-%s" % (_WD, key)
    r = _ssh("cd %s/clean/src/awigos && LEDGER=1 bash body/build.sh body %s '%s' > %s.log 2>&1"
             % (_WD, out, fault, out), timeout=600)
    tail = _ssh("tail -60 %s.log" % out, timeout=30).stdout.decode(errors="replace")
    _PLANTS[key] = {"linked": r.returncode == 0, "out": out, "log": tail}
    return _PLANTS[key]


def _nm(out):
    """(_bss_end, sizeof(g_recsrc_buf)) read off the built body.elf by nm."""
    r = _ssh("nm %s/body.elf | grep -E ' _bss_end$'; nm -S %s/body.elf | grep -E ' g_recsrc_buf$'" % (out, out),
             timeout=30)
    txt = r.stdout.decode()
    bss = int(re.search(r"^([0-9a-f]+) B _bss_end$", txt, re.M).group(1), 16)
    size = int(re.search(r"^[0-9a-f]+ ([0-9a-f]+) b g_recsrc_buf$", txt, re.M).group(1), 16)
    return bss, size


def margin_ok(bss_end):
    """The A1 check: the image ends at least MARGIN_FLOOR bytes under the canonical base."""
    return CANONICAL_BASE - bss_end >= MARGIN_FLOOR


LINKER_REFUSAL = "crosses the 4 MiB canonical base"   # the words linker.ld's own ASSERT prints


def plant_red(linked, bss_end, ld_text):
    """The 1 MiB plant's red (C9 P3c amendment, archi :6247): EITHER the linker's own refusal naming the 4 MiB
    canonical base (the wall refuses the build, one gate before the margin check), OR a clean link with
    margin_ok False. It does NOT red if the plant links with margin_ok True, and a link failure for any other
    cause is not this red."""
    if not linked:
        return LINKER_REFUSAL in ld_text
    return not margin_ok(bss_end)


def _sha256(path):
    r = _ssh("sha256sum %s" % path, timeout=30)
    assert r.returncode == 0, r.stderr.decode(errors="replace")
    return r.stdout.decode().split()[0]


def _size(path):
    return int(_ssh("stat -c %%s %s" % path, timeout=30).stdout.decode().strip())


def _mkdisk(tag, size):
    """A FRESH record disk laid by mkdisk.build_image itself: the tree + runmod (the LEDGER run), and three
    sized blobs — "syskey" of exactly `size` bytes, "keys.py" and a pre-laid "trail" of size+1."""
    _seed()
    img = "%s/disk-%s.img" % (_WD, tag)
    py = ("import sys\n"
          "import mkdisk\n"
          "n = %d\n"
          "pat = lambda k: (bytes(range(256)) * (k // 256 + 1))[:k]\n"
          "pack = open(mkdisk.PACK_PATH, 'rb').read()\n"
          "extra = [('syskey', pat(n)), ('keys.py', pat(n + 1)), ('trail', pat(n + 1))]\n"
          "img, info = mkdisk.build_image(pack, extra, mkdisk._tree_files(), runmod=%r)\n"
          "open(%r, 'wb').write(img)\n"
          "print('DISK-LAID', len(img))\n" % (size, RUNMOD, img))
    r = _ssh("cd %s/clean && PYTHONPATH=src:src/awigos/body python3 -" % _WD, timeout=300, data=py.encode())
    assert b"DISK-LAID" in r.stdout, "guest disk lay failed: " + r.stderr.decode(errors="replace")[-2000:]
    return img


def _probe_tree():
    if "img" in _BUILT:
        return _BUILT["img"]
    _seed()
    path = "%s/probetree.img" % _WD
    r = _ssh("cd %s/clean && AWIGOS_PROBETREE=1 AWIGOS_RUNMOD=%s PYTHONPATH=src python3 src/awigos/body/mkdisk.py %s"
             % (_WD, RUNMOD, path), timeout=180)
    assert r.returncode == 0, "probetree build failed: " + r.stderr.decode(errors="replace")
    _BUILT["img"] = path
    return path


def _mkseg(out, tree):
    seg = "%s/probeseg.img" % out
    r = _ssh("cd %s/clean && PYTHONPATH=src python3 tools/probe/mkseg.py %s %s/core.img %s/sealed.img %s"
             % (_WD, seg, out, out, tree), timeout=180)
    assert r.returncode == 0, "mkseg failed: " + r.stderr.decode(errors="replace")
    return seg


def _boot(out, modules, disk, tag, wait_s=900, settle_s=3):
    """One nested boot of `out`/body.img with `modules` as one -initrd and an optional record `disk`. The
    C9-P1k boot law: bounded wait for guest memory / zero nested / disk free, the guest-wide one-boot lock,
    this boot's own -pidfile, stopped only by kill_own."""
    if tag in _BOOTS:
        return _BOOTS[tag]
    import body_boot_guard as _bbg  # local: never imported at module scope (the body imports this module)
    ser = "%s/serial-%s.txt" % (_WD, tag)
    pidf = "%s/qemu-%s.pid" % (_WD, tag)
    drive = ("-drive file=%s,format=raw,if=ide,index=0 " % disk) if disk else ""
    qemu = "qemu-system-x86_64 -cpu qemu64 -display none -no-reboot -m 256 -rtc base=utc"
    remote = (
        "READY=0; AVAIL=0; NESTED=1; DFREE=0; "
        "for _k in $(seq 1 20); do "
        "AVAIL=$(free -m | awk '/Mem:/{print $7}'); NESTED=$(pgrep -c -x qemu-system-x86); "
        "DFREE=$(df -m / | awk 'NR==2{print $4}'); "
        "if [ \"$AVAIL\" -ge 1000 ] && [ \"$NESTED\" -eq 0 ] && [ \"$DFREE\" -ge 500 ]; then READY=1; break; fi; "
        "sleep 15; done; "
        "if [ \"$READY\" -ne 1 ]; then echo BOOT-SKIPPED avail=$AVAIL nested=$NESTED dfree=$DFREE; exit 0; fi; "
        "rm -f %s %s; %ssetsid timeout --signal=KILL %d %s -serial file:%s -kernel %s/body.img -initrd \"%s\" "
        "%s-pidfile %s </dev/null >/dev/null 2>&1 & sleep 2; echo launched"
        % (ser, pidf, _bbg.LOCKED, wait_s + settle_s + 90, qemu, ser, out, ",".join(modules), drive, pidf))
    r = _ssh(remote, timeout=60 + _bbg.LOCK_WAIT_S + wait_s)
    txt = r.stdout.decode(errors="replace")
    assert "BOOT-SKIPPED" not in txt, "boot skipped as unsafe (memory/disk/nested-count): " + txt
    deadline = time.time() + wait_s
    while time.time() < deadline:
        rr = _ssh("grep -qE 'BODY-HALT|LEDGER-RUN-END|BODY-REFUSED-HALT' %s 2>/dev/null && echo HIT; "
                  "[ -f %s ] && kill -0 $(cat %s) 2>/dev/null && echo RUNNING; true" % (ser, pidf, pidf), timeout=30)
        if b"HIT" in rr.stdout or b"RUNNING" not in rr.stdout:
            break
        time.sleep(3)
    time.sleep(settle_s)
    rk = _ssh("cat %s 2>/dev/null; %s; true" % (ser, _bbg.kill_own(pidf)), timeout=30)
    serial = rk.stdout.decode(errors="replace").replace("\r", "")
    if disk:
        _ssh("rm -f %s; true" % disk, timeout=20)
    _BOOTS[tag] = serial
    return serial


def _keep(tag, serial):
    """Keep one boot's serial as evidence (called by the test classes, never by _boot itself)."""
    if os.environ.get("AWIGOS_P3C1_KEEP") == "1":
        os.makedirs(EVID, exist_ok=True)
        with open(os.path.join(EVID, "serial-%s.txt" % tag), "w") as f:
            f.write(serial)
    return serial


def tearDownModule():
    if _SEEDED["done"]:
        import body_boot_guard as _bbg
        _ssh(_bbg.remove_own(_WD), timeout=120)


# ── the readings, one per site (each a check that CAN fail: a plant reds exactly its own site) ──

def opened(serial, name):
    """{'len': n, 'sha256': h} or {'errno': e} for the last P3C1-OPEN line naming `name`, or None."""
    # not anchored at ^: the first line the run class prints shares its line with unittest's verbose
    # "test_run_room_on_body (...) ... " prefix on the serial.
    hits = re.findall(r"(?:^|\s)P3C1-OPEN name=%s (.*)$" % re.escape(name), serial, re.M)
    if not hits:
        return None
    return dict((k, (int(v) if k != "sha256" else v)) for k, v in re.findall(r"([a-z0-9-]+)=(\S+)", hits[-1]))


def recpen(serial, size):
    hits = re.findall(r"(?:^|\s)P3C1-RECPEN size=%d (.*)$" % size, serial, re.M)
    if not hits:
        return None
    return dict((k, (int(v) if k != "sha256" else v)) for k, v in re.findall(r"([a-z0-9-]+)=(\S+)", hits[-1]))


def served_whole(reading, n):
    return reading is not None and reading.get("len") == n \
        and reading.get("sha256") == hashlib.sha256(pattern(n)).hexdigest()


def refused_by_name(reading):
    return reading is not None and reading.get("errno") == EFBIG and "len" not in reading


# ============================================================================================

class TestA1Margin(unittest.TestCase):
    """A1 — the margin, measured twice on equal builds; linker.ld byte-unchanged; the 1 MiB plant reds."""

    @classmethod
    def setUpClass(cls):
        _require_guest()
        cls.a = _build("a")
        cls.b = _build("b")
        cls.plant = _build_plant("buf-1mib", "PLANT_P3C1_BUF_1MIB")

    def test_two_clean_builds_are_equal_and_the_margin_is_at_least_64KiB(self):
        self.assertEqual(_sha256("%s/body.elf" % self.a), _sha256("%s/body.elf" % self.b))
        bss_a, size_a = _nm(self.a)
        bss_b, _ = _nm(self.b)
        self.assertEqual(bss_a, bss_b)
        print("A1: _bss_end=0x%x margin=0x400000-0x%x=%d (floor %d) sizeof(g_recsrc_buf)=%d"
              % (bss_a, bss_a, CANONICAL_BASE - bss_a, MARGIN_FLOOR, size_a))
        self.assertTrue(margin_ok(bss_a), "margin %d < %d" % (CANONICAL_BASE - bss_a, MARGIN_FLOOR))
        self.assertEqual(size_a, 655360, "the size is round_up_64KiB(496807 * 5 / 4), measured at A0")

    def test_linker_ld_is_byte_unchanged(self):
        with open(os.path.join(ROOT, "src", "awigos", "body", "linker.ld"), "rb") as f:
            self.assertEqual(hashlib.sha256(f.read()).hexdigest(), LINKER_LD_SHA256)
        self.assertEqual(_sha256("%s/clean/src/awigos/body/linker.ld" % _WD), LINKER_LD_SHA256)

    def test_PLANT_the_old_1MiB_buffer_reds(self):
        # C9 P3c amendment (archi :6247): the old 1 MiB buffer is refused EITHER at the link by linker.ld's own wall
        # (which is what happens once the box's code has spent the plant's 2076 bytes of slack) OR by the margin check
        # on a clean link; it reds either way and never when the plant links with the margin green.
        pl = self.plant
        if pl["linked"]:
            bss, size = _nm(pl["out"])
            print("A1 PLANT: linked, sizeof=%d _bss_end=0x%x margin=%d" % (size, bss, CANONICAL_BASE - bss))
            self.assertEqual(size, 1048576)
            self.assertTrue(plant_red(True, bss, pl["log"]), "the restored 1 MiB buffer must red the margin check")
        else:
            print("A1 PLANT: refused at the link: %s" % [ln for ln in pl["log"].splitlines() if LINKER_REFUSAL in ln][:1])
            self.assertTrue(plant_red(False, 0, pl["log"]), "the link failed for a cause other than the wall:\n" + pl["log"])

    def test_the_real_build_still_links_with_the_margin_green(self):
        bss, _ = _nm(self.a)
        self.assertTrue(margin_ok(bss))


class TestPlantRedCanFail(unittest.TestCase):
    """L19 for the amended plant check (host-only): each shape the plant may wear reds, and the ones it must not
    wear do not. The clean 640 KiB build offered as the plant must FAIL the plant check."""

    def test_the_two_lawful_refusals_red(self):
        self.assertTrue(plant_red(False, 0, "ld: body image end-of-data crosses the 4 MiB canonical base (body.h)"))
        self.assertTrue(plant_red(True, CANONICAL_BASE - MARGIN_FLOOR + 1, ""))

    def test_a_clean_build_offered_as_the_plant_does_not_red(self):
        self.assertFalse(plant_red(True, 0x3a18e4, ""))          # links, margin 386844 >= 65536: not a red
        self.assertFalse(plant_red(True, CANONICAL_BASE - MARGIN_FLOOR, ""))

    def test_a_link_failure_for_another_cause_is_not_this_red(self):
        self.assertFalse(plant_red(False, 0, "ld: undefined reference to `g_guest_module_len'"))



class TestA2BoundOnDisk(unittest.TestCase):
    """A2 — the three disk-backed sites (whole-load open, trail snapshot open, record pen read-back)."""

    @classmethod
    def setUpClass(cls):
        _require_guest()
        cls.out = _build("a")
        _, cls.size = _nm(cls.out)
        cls.serial = _keep("disk-clean", _boot(cls.out, ["%s/sealed.img" % cls.out], _mkdisk("clean", cls.size),
                                               "disk-clean"))

    def _plant(self, flag):
        out = _build(flag.lower(), flag)
        _, size = _nm(out)
        self.assertEqual(size, self.size)
        return _keep("disk-" + flag.lower(),
                     _boot(out, ["%s/sealed.img" % out], _mkdisk(flag.lower(), size), "disk-" + flag.lower()))

    def test_the_run_completed(self):
        self.assertIn("P3C1-DONE", self.serial, self.serial[-3000:])
        self.assertRegex(self.serial, r"LEDGER-RESULT OK ran=1 failures=0 errors=0 skipped=0")

    def test_an_entry_of_exactly_sizeof_is_served_whole(self):
        self.assertTrue(served_whole(opened(self.serial, "syskey"), self.size), opened(self.serial, "syskey"))

    def test_sizeof_plus_one_refused_by_name_at_the_whole_load_open(self):
        self.assertTrue(refused_by_name(opened(self.serial, "keys.py")), opened(self.serial, "keys.py"))

    def test_sizeof_plus_one_refused_by_name_at_the_trail_open(self):
        self.assertTrue(refused_by_name(opened(self.serial, "trail")), opened(self.serial, "trail"))

    def test_the_record_pen_reads_back_sizeof_whole_and_refuses_sizeof_plus_one_by_name(self):
        self.assertTrue(served_whole(recpen(self.serial, self.size), self.size), recpen(self.serial, self.size))
        over = recpen(self.serial, self.size + 1)
        self.assertTrue(refused_by_name(over) and over.get("wrote") == self.size + 1, over)

    def test_the_only_disk_self_check_red_is_the_prelaid_trail(self):
        # "trail" is not one of the names mkdisk.py stages (diskcheck.c body_read_is_staged_content), so
        # laying it before the boot reds CHECK BODY-READ by design; every other check line passes.
        fails = sorted(set(re.findall(r"^(?:SERVE )?CHECK ([A-Z0-9-]+): FAIL", self.serial, re.M)))
        self.assertEqual(fails, ["BODY-READ"], fails)

    def test_PLANT_whole_load_unbounded_reads_back_empty(self):
        s = self._plant("PLANT_P3C1_WHOLELOAD_UNBOUNDED")
        r = opened(s, "keys.py")
        self.assertFalse(refused_by_name(r), r)
        self.assertEqual(r.get("len"), 0, r)
        self.assertTrue(refused_by_name(opened(s, "trail")))

    def test_PLANT_trail_unbounded_reads_back_empty(self):
        s = self._plant("PLANT_P3C1_TRAIL_UNBOUNDED")
        r = opened(s, "trail")
        self.assertFalse(refused_by_name(r), r)
        self.assertEqual(r.get("len"), 0, r)
        self.assertTrue(refused_by_name(opened(s, "keys.py")))

    def test_PLANT_record_pen_unbounded_reads_back_empty(self):
        s = self._plant("PLANT_P3C1_RECPEN_UNBOUNDED")
        r = recpen(s, self.size + 1)
        self.assertFalse(refused_by_name(r), r)
        self.assertEqual(r.get("len"), 0, r)
        self.assertTrue(served_whole(recpen(s, self.size), self.size))


class TestA2A3BoundOnThePen(unittest.TestCase):
    """A2's RAM copy site and A3's below-the-segment plant: pen boots (no disk) with the buffer set by -D to
    the probe-segment's own length S (served whole) and to S-1 (refused by name); the plant removes the bound."""

    @classmethod
    def setUpClass(cls):
        _require_guest()
        cls.tree = _probe_tree()
        clean = _build("a")
        cls.seglen = _size(_mkseg(clean, cls.tree))

    def _pen(self, key, nbytes, extra=""):
        fault = "RECSRC_BUF_BYTES=%d%s" % (nbytes, (" -D" + extra) if extra else "")
        out = _build(key, fault)
        _, size = _nm(out)
        self.assertEqual(size, nbytes)
        seg = _mkseg(out, self.tree)
        self.assertEqual(_size(seg), self.seglen, "the segment's length is fixed across builds")
        s = _keep("pen-" + key, _boot(out, ["%s/sealed.img" % out, "%s/core.img" % out, self.tree, seg], None,
                                      "pen-" + key))
        self.assertIn("P3C1-DONE", s, s[-3000:])
        return s, _sha256(seg)

    def test_a_segment_of_exactly_sizeof_is_served_whole(self):
        s, sha = self._pen("seg-eq", self.seglen)
        r = opened(s, "probe-segment")
        self.assertEqual((r or {}).get("len"), self.seglen, r)
        self.assertEqual(r.get("sha256"), sha, r)

    def test_a_segment_of_sizeof_plus_one_is_refused_by_name(self):
        s, _ = self._pen("seg-over", self.seglen - 1)
        self.assertTrue(refused_by_name(opened(s, "probe-segment")), opened(s, "probe-segment"))

    def test_PLANT_ram_copy_unbounded_truncates(self):
        s, _ = self._pen("seg-over-plant", self.seglen - 1, "PLANT_P3C1_RAMCOPY_UNBOUNDED")
        r = opened(s, "probe-segment")
        self.assertFalse(refused_by_name(r), r)
        self.assertEqual(r.get("len"), self.seglen - 1, r)


if __name__ == "__main__":
    unittest.main()
