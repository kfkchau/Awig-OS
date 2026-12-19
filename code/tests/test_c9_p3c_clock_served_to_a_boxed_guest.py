# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: test · OS-architecture and hardware
# virtualisation vocabulary as in the Qubes/Xen/seL4 literature (VMXON, a VMCS, extended page tables, an
# I/O-instruction exit served by the host kernel, a per-exit trail row). NON-GOAL: no offensive capability —
# this DRIVES the acceptance of C9 P3c: the body hosts one minimal guest in the machine's own hardware
# virtualisation and serves it the CMOS clock through a declared port set, REFUSING every other port and every
# other address. Built and booted in the lab guest's nested qemu only, never on real hardware, never a host
# kernel load. The planted differences are REAL alternate compiled builds (-DPLANT_BOX_*). Validated by
# building and reading a real booted body, never by attack (governance-work-method). Full declaration:
# SCOPE-STATEMENT.md.
"""C9-P3c-THE-CLOCK-SERVED-TO-A-BOXED-GUEST (planning/exec/C9-P3c-THE-CLOCK-SERVED-TO-A-BOXED-GUEST.md,
RE-MINT 2; archi :6032 form (b), :6135 ruling B).

  A1  THE CLOCK, SERVED, FROM THREE SOURCES: one KVM boot with the clock guest. The guest reads CMOS registers
      0x09, 0x08, 0x07 through ports 0x70/0x71; the trail shows exactly those six exits (OUT 0x70, IN 0x71 x3)
      as SERVED, in order; each served value equals the body's own WALLCLOCK line of the SAME boot, and both
      equal the lab guest's UTC date taken immediately before and after the boot.
  A2  THE BOUND IS THE MACHINE'S: the probe guest's IN from port 0x60 returns 0xFF with one REFUSED row; its
      read of one guest-physical address outside its frames is an EPT-violation row (REFUSED), the guest is
      stopped, and the body continues to BODY-HALT with LEDGER-RESULT OK. PLANTS: PLANT_BOX_PORT_PASSTHRU (the
      0x60 row reads SERVED) and PLANT_BOX_EPT_BODY_VISIBLE (the guest reports the body's canary) each red.
  A3  NOTHING ELSE MOVES: a boot WITHOUT a guest module (TCG and KVM) differs from before only by one
      `BOX: none (no guest module)` line; a guest module under TCG (no VMX) prints `BOX: none (...)` and the
      body continues.
  A3b NO STATIC BOX STRUCTURES, AND THE IMAGE STILL LINKS: `nm -S` of the LEDGER build's vmx.o shows no object
      of 4096 bytes or more and none aligned to 4096 in .bss/.data; .data plus .bss is at most 512 bytes; the
      linker.ld ASSERT is byte-unchanged; every VMX structure the boot prints on its BOX-FRAMES line is shown
      allocator-owned by the allocator's own state in the same boot. PLANTS: PLANT_BOX_STATIC_PAGE and
      PLANT_BOX_VMCS_NONALLOC each red.

The checkers are pure functions of text so each can be planted on the host (L19); the boots are guest-gated and
skip when the pinned guest is not reachable over SSH — including under the host per-module sweep's `nossh`
shim and AWIGOS_GUEST_BLOCKED=1. Every KVM boot runs `sudo -n qemu-system-x86_64 -enable-kvm -cpu host` (RE-MINT
1: the box needs the machine's EPT, which the qemu64,+vmx line does not offer), one nested boot at a time under
the shared lock (body_boot_guard), its own pidfile, guest memory checked first.

Usage (guest-driven, from the repo root):
    PYTHONPATH=src:tests python3 -m unittest tests.test_c9_p3c_clock_served_to_a_boxed_guest -v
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
if HERE not in sys.path:
    sys.path.append(HERE)

RUNMOD = "test_c9_p3c_clock_served_to_a_boxed_guest.TestRunOnBody"
LINKER_LD_SHA256 = "6aa4d5a5506821044cdae5a9d8b3e797688ed3dbd60fdb9bbe6b1267ece4e017"   # src/awigos/body/linker.ld, unchanged
CANONICAL_BASE = 0x400000
MARGIN_FLOOR = 65536
STATIC_STATE_MAX = 512
REPORT_PORT = 0x500
GUEST_FIXTURE = os.path.join(HERE, "fixtures", "c9_p3c_guest")

# the declared clock reads, in the order the guest makes them: CMOS year, month, day
CLOCK_SCRIPT = [("OUT", 0x70, 0x09), ("IN", 0x71, None), ("OUT", 0x70, 0x08), ("IN", 0x71, None),
                ("OUT", 0x70, 0x07), ("IN", 0x71, None)]
EXPECTED_FRAME_NAMES = ["vmxon", "vmcs", "ioa", "iob", "msr", "pml4", "pdpt", "pd", "pt", "gcode", "gdata", "trail"]

ROW_RE = re.compile(r"^BOX-ROW: seq=0x([0-9a-f]{8}) reason=0x([0-9a-f]{8}) addr=0x([0-9a-f]{16}) dir=(OUT|IN|NONE) "
                    r"size=(\d+) value=0x([0-9a-f]{16}) verdict=(SERVED|REFUSED|REPORT|END|HOSTINTR) sig=0 chain=0$",
                    re.M)
WALL_RE = re.compile(r"^WALLCLOCK: y=0x([0-9a-f]{8}) mo=0x([0-9a-f]{8}) d=0x([0-9a-f]{8})", re.M)
END_RE = re.compile(r"^BOX-END: exits=(\d+) served=(\d+) refused=(\d+)$", re.M)
FRAMES_RE = re.compile(r"^BOX-FRAMES:(.*)$", re.M)


def bcd(v):
    return (v & 0x0F) + ((v >> 4) & 0x0F) * 10


# ── the checkers (pure: they read text, so each can be planted) ─────────────────────────────────────
def rows_of(serial):
    return [dict(seq=int(m[0], 16), reason=int(m[1], 16), addr=int(m[2], 16), dir=m[3], size=int(m[4]),
                 value=int(m[5], 16), verdict=m[6]) for m in ROW_RE.findall(serial)]


def wallclock_of(serial):
    m = WALL_RE.search(serial)
    return None if m is None else (int(m.group(1), 16), int(m.group(2), 16), int(m.group(3), 16))


def a1_verdict(serial, host_dates):
    """A1: three sources. host_dates = the UTC dates taken before and after the boot, as (y, m, d) tuples.
    Returns (ok, reason)."""
    rows = rows_of(serial)
    wall = wallclock_of(serial)
    if wall is None:
        return False, "no WALLCLOCK line"
    if serial.count("BOX-END:") != 1:
        return False, "BOX-END count %d" % serial.count("BOX-END:")
    if serial.index("WALLCLOCK:") > serial.index("BOX-END:") or serial.index("CLOCK-ACTS:") > serial.index("BOX-FRAMES:"):
        return False, "the box did not run after clock_selfcheck"
    clock = [r for r in rows if r["reason"] == 0x1e and r["addr"] in (0x70, 0x71)]
    if len(clock) != 6:
        return False, "%d clock-port exits, expected exactly 6" % len(clock)
    served = []
    for r, (d, port, val) in zip(clock, CLOCK_SCRIPT):
        if r["dir"] != d or r["addr"] != port or r["verdict"] != "SERVED":
            return False, "clock exit %r is not %s 0x%x SERVED" % (r, d, port)
        if val is not None and r["value"] != val:
            return False, "clock index write 0x%x != 0x%x" % (r["value"], val)
        if val is None:
            served.append(r["value"])
    year, month, day = 2000 + bcd(served[0]), bcd(served[1]), bcd(served[2])
    if (year, month, day) != wall:
        return False, "served %r != body WALLCLOCK %r" % ((year, month, day), wall)
    if (year, month, day) not in host_dates:
        return False, "served %r != the host UTC date(s) %r" % ((year, month, day), host_dates)
    reports = [r["value"] for r in rows if r["addr"] == REPORT_PORT and r["verdict"] == "REPORT"][:3]
    if reports != served:
        return False, "the guest reported %r but was served %r" % (reports, served)
    return True, "ok"


def a2_verdict(serial):
    """A2: the 0x60 IN is REFUSED with 0xFF and never SERVED; the outside-address read is an EPT-violation
    REFUSED row naming the address; the guest stopped there; the body went on to BODY-HALT."""
    rows = rows_of(serial)
    p60 = [r for r in rows if r["reason"] == 0x1e and r["addr"] == 0x60]
    if len(p60) != 1:
        return False, "%d rows on port 0x60" % len(p60)
    if p60[0]["verdict"] != "REFUSED" or p60[0]["dir"] != "IN" or p60[0]["value"] != 0xFF:
        return False, "the 0x60 row is %r, expected IN REFUSED 0xff" % p60[0]
    ept = [r for r in rows if r["reason"] == 0x30]
    if len(ept) != 1 or ept[0]["addr"] != 0x200000 or ept[0]["verdict"] != "REFUSED":
        return False, "EPT-violation rows %r, expected one REFUSED at 0x200000" % ept
    if rows[-1]["reason"] != 0x30:
        return False, "the guest ran past the violation: last row %r" % rows[-1]
    reports = [r["value"] for r in rows if r["addr"] == REPORT_PORT and r["verdict"] == "REPORT"]
    if len(reports) < 4 or reports[3] != 0xFF:
        return False, "the guest's report of its 0x60 read is %r, expected 0xff" % reports
    if "BOX: guest stopped (EPT violation)" not in serial:
        return False, "the body did not report the guest stopped on the violation"
    if "BODY-HALT" not in serial:
        return False, "the body did not continue to BODY-HALT"
    return True, "ok"


def a3_none_verdict(serial, reason="no guest module"):
    """A3: one `BOX: none (<reason>)` line, no row, no BOX-END."""
    lines = [ln for ln in serial.splitlines() if ln.startswith("BOX: none (")]
    if len(lines) != 1 or reason not in lines[0]:
        return False, "BOX: none lines %r" % lines
    if rows_of(serial) or "BOX-END:" in serial or "BOX-FRAMES:" in serial:
        return False, "a boot with no box printed box rows"
    return True, "ok"


def frames_verdict(serial):
    """A3b (boot half): the BOX-FRAMES line names every VMX structure once, each a distinct frame the allocator's
    own state shows allocated."""
    m = FRAMES_RE.search(serial)
    if m is None:
        return False, "no BOX-FRAMES line"
    items = re.findall(r"(\w+)=0x([0-9a-f]{16})/(alloc|NOT-ALLOC)", m.group(1))
    if [i[0] for i in items] != EXPECTED_FRAME_NAMES:
        return False, "structures %r" % [i[0] for i in items]
    if len(set(i[1] for i in items)) != len(items):
        return False, "two structures share one frame"
    bad = [i[0] for i in items if i[2] != "alloc"]
    if bad:
        return False, "not allocator-owned: %r" % bad
    if any(int(i[1], 16) % 4096 for i in items):
        return False, "a structure is not frame-aligned"
    return True, "ok"


NM_RE = re.compile(r"^([0-9a-f]+) ([0-9a-f]+) ([A-Za-z]) (\S+)$", re.M)


def a3b_static_verdict(nm_s, size_line, sections_h):
    """A3b (object half): over `nm -S vmx.o`, `size vmx.o`'s data+bss, `objdump -h vmx.o`'s section alignments."""
    for _, size, typ, name in NM_RE.findall(nm_s):
        if typ in "bBdD" and int(size, 16) >= 4096:
            return False, "static object %s of %d bytes" % (name, int(size, 16))
    nums = re.findall(r"^\s*(\d+)\s+(\d+)\s+(\d+)\s+(\d+)\s+[0-9a-f]+\s+\S+", size_line, re.M)
    if not nums:
        return False, "no size line"
    data, bss = int(nums[0][1]), int(nums[0][2])
    if data + bss > STATIC_STATE_MAX:
        return False, ".data+.bss = %d bytes, over %d" % (data + bss, STATIC_STATE_MAX)
    for sec, align in re.findall(r"^\s*\d+\s+(\.(?:data|bss)\S*)\s+[0-9a-f]+\s+[0-9a-f]+\s+[0-9a-f]+\s+[0-9a-f]+\s+2\*\*(\d+)",
                                 sections_h, re.M):
        if int(align) >= 12:
            return False, "%s aligned to 2**%s" % (sec, align)
    return True, "ok"


def margin_ok(bss_end):
    return CANONICAL_BASE - bss_end >= MARGIN_FLOOR


# ── THE RUN CLASS — executed ON THE BODY (LEDGER's bootstrap): proves the interpreter boot continues ──
class TestRunOnBody(unittest.TestCase):
    """Runs INSIDE the body's own enclosed CPython; skips everywhere else."""

    def test_run_on_body(self):
        try:
            fd = os.open("/rec/runmod", os.O_RDONLY)
        except OSError:
            raise unittest.SkipTest("not running inside the body's own enclosed CPython (no /rec/runmod)")
        os.close(fd)
        print("P3C-RUN-ON-BODY-DONE")
        sys.stdout.flush()


# ============================================================================================
# THE HOST-SIDE DRIVER — guest-gated, lazy (nothing runs at import: the body imports this module too)
# ============================================================================================
_WD = "/tmp/p3c-clock-box"
_SSH = ["<SSH-INVOCATION>", "-o", "StrictHostKeyChecking=no", "-o", "UserKnownHostsFile=/dev/null",
        "-o", "LogLevel=ERROR", "-o", "ConnectTimeout=10", "-o", "BatchMode=yes",
        "-i", os.path.expanduser("<KEYPATH>"), "<GUEST>"]
_SEEDED = {"done": False}
_BUILT = {}
_BOOTS = {}
_GUEST = {}
_QEMU_TAIL = "-display none -no-reboot -m 256 -rtc base=utc"
QEMU_KVM = "qemu-system-x86_64 -enable-kvm -cpu host " + _QEMU_TAIL      # RE-MINT 1: the machine's own EPT
QEMU_TCG = "qemu-system-x86_64 -cpu qemu64 " + _QEMU_TAIL
EVID = os.path.join(ROOT, "planning", "evidence", "C9-P3c-THE-CLOCK-SERVED-TO-A-BOXED-GUEST")


def _guest_reachable():
    if "ok" in _GUEST:
        return _GUEST["ok"]
    ok = False
    if os.environ.get("AWIGOS_GUEST_BLOCKED") != "1":
        try:
            r = subprocess.run(_SSH + ["uname -r; command -v qemu-system-x86_64 >/dev/null && echo QEMU; "
                                       "grep -c -w vmx /proc/cpuinfo; sudo -n true && echo SUDO"],
                               capture_output=True, timeout=30)
            out = r.stdout.decode(errors="replace")
            ok = r.returncode == 0 and "6.8.0-134-generic" in out and "QEMU" in out and "SUDO" in out
        except (OSError, subprocess.TimeoutExpired):
            ok = False
    _GUEST["ok"] = ok
    return ok


def _require_guest():
    if not _guest_reachable():
        raise unittest.SkipTest("needs the pinned guest (6.8.0-134) + nested qemu + sudo over SSH -p 2222")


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


def _build(key, fault="", ledger=True):
    """A body build into out-<key>, with an optional build.sh FAULT word (-D<FAULT>). LEDGER by default (the
    sealed interpreter image + the stdlib the run class needs). Cached per key."""
    if key in _BUILT:
        return _BUILT[key]
    _seed()
    out = "%s/out-%s" % (_WD, key)
    r = _ssh("cd %s/clean/src/awigos && %sbash body/build.sh body %s '%s' > %s.log 2>&1"
             % (_WD, "LEDGER=1 " if ledger else "", out, fault, out), timeout=900)
    if r.returncode != 0:
        tail = _ssh("tail -60 %s.log" % out, timeout=30).stdout.decode(errors="replace")
        raise AssertionError("guest build (%s) failed:\n%s" % (key, tail))
    _BUILT[key] = out
    return out


def _guest_module(kind):
    """The guest module (kind '' = clock only, 'probe' = clock + undeclared port + outside address), assembled on
    the host by the fixture's own build step and put on the guest. Cached."""
    key = "guest-" + (kind or "clock")
    if key in _BUILT:
        return _BUILT[key]
    _seed()
    local = os.path.join(subprocess.run(["mktemp", "-d"], capture_output=True, check=True).stdout.decode().strip(),
                         key + ".img")
    r = subprocess.run(["bash", os.path.join(GUEST_FIXTURE, "build.sh"), local] + ([kind] if kind else []),
                       capture_output=True)
    if r.returncode != 0:
        raise unittest.SkipTest("the guest fixture could not be assembled here: " + r.stderr.decode(errors="replace")[-300:])
    with open(local, "rb") as f:
        data = f.read()
    path = "%s/%s.img" % (_WD, key)
    w = _ssh("cat > %s" % path, data=data, timeout=60)
    assert w.returncode == 0, w.stderr.decode(errors="replace")
    _BUILT[key] = path
    return path


def _mkdisk(tag):
    """A FRESH record disk laid by mkdisk.build_image itself: the tree + the run class (the LEDGER run)."""
    _seed()
    img = "%s/disk-%s.img" % (_WD, tag)
    py = ("import mkdisk\n"
          "pack = open(mkdisk.PACK_PATH, 'rb').read()\n"
          "img, info = mkdisk.build_image(pack, [], mkdisk._tree_files(), runmod=%r)\n"
          "open(%r, 'wb').write(img)\n"
          "print('DISK-LAID', len(img))\n" % (RUNMOD, img))
    r = _ssh("cd %s/clean && PYTHONPATH=src:src/awigos/body python3 -" % _WD, timeout=300, data=py.encode())
    assert b"DISK-LAID" in r.stdout, "guest disk lay failed: " + r.stderr.decode(errors="replace")[-2000:]
    return img


def _boot(out, modules, disk, tag, wait_s=900, settle_s=3, kvm=True):
    """One nested boot of `out`/body.img with `modules` as one -initrd and an optional record `disk`. The boot
    law: a bounded wait for guest memory / zero nested / disk free, the guest-wide one-boot lock, this boot's
    own -pidfile, stopped only by its own pid (qemu runs under `sudo -n` for KVM, so its own-pid stop is
    `sudo -n kill`). Returns {"serial", "d0", "d1"}: the guest's UTC date before and after the boot."""
    if tag in _BOOTS:
        return _BOOTS[tag]
    import body_boot_guard as _bbg  # local: never imported at module scope (the body imports this module)
    ser = "%s/serial-%s.txt" % (_WD, tag)
    pidf = "%s/qemu-%s.pid" % (_WD, tag)
    drive = ("-drive file=%s,format=raw,if=ide,index=0 " % disk) if disk else ""
    initrd = ("-initrd \"%s\" " % ",".join(modules)) if modules else ""
    qemu = QEMU_KVM if kvm else QEMU_TCG
    priv = "sudo -n " if kvm else ""
    remote = (
        "READY=0; AVAIL=0; NESTED=1; DFREE=0; "
        "for _k in $(seq 1 20); do "
        "AVAIL=$(free -m | awk '/Mem:/{print $7}'); NESTED=$(pgrep -c -x qemu-system-x86); "
        "DFREE=$(df -m / | awk 'NR==2{print $4}'); "
        "if [ \"$AVAIL\" -ge 1000 ] && [ \"$NESTED\" -eq 0 ] && [ \"$DFREE\" -ge 500 ]; then READY=1; break; fi; "
        "sleep 15; done; "
        "if [ \"$READY\" -ne 1 ]; then echo BOOT-SKIPPED avail=$AVAIL nested=$NESTED dfree=$DFREE; exit 0; fi; "
        "rm -f %s %s %s.d0 %s.d1; date -u +%%Y-%%m-%%d > %s.d0; "
        "%ssetsid %stimeout --signal=KILL %d %s -serial file:%s -kernel %s/body.img %s%s-pidfile %s "
        "</dev/null >/dev/null 2>&1 & sleep 2; echo launched"
        % (ser, pidf, ser, ser, ser, _bbg.LOCKED, priv, wait_s + settle_s + 90, qemu, ser, out, initrd, drive, pidf))
    r = _ssh(remote, timeout=60 + _bbg.LOCK_WAIT_S + wait_s)
    txt = r.stdout.decode(errors="replace")
    assert "BOOT-SKIPPED" not in txt, "boot skipped as unsafe (memory/disk/nested-count): " + txt
    deadline = time.time() + wait_s
    while time.time() < deadline:
        rr = _ssh("grep -qE 'BODY-HALT|LEDGER-RUN-END|BODY-REFUSED-HALT' %s 2>/dev/null && echo HIT; "
                  "[ -f %s ] && %skill -0 $(%scat %s) 2>/dev/null && echo RUNNING; true" % (ser, pidf, priv, priv, pidf),
                  timeout=30)
        if b"HIT" in rr.stdout or b"RUNNING" not in rr.stdout:
            break
        time.sleep(3)
    time.sleep(settle_s)
    stop = ("_p=$(%scat %s 2>/dev/null || true); if [ -n \"$_p\" ] && grep -qaF -- %s /proc/$_p/cmdline 2>/dev/null; "
            "then %skill -9 $_p 2>/dev/null || true; fi; %srm -f %s; true" % (priv, pidf, pidf, priv, priv, pidf))
    rk = _ssh("date -u +%%Y-%%m-%%d > %s.d1; cat %s 2>/dev/null; %s; echo; echo '@@D0'; cat %s.d0; echo '@@D1'; cat %s.d1"
              % (ser, ser, stop, ser, ser), timeout=60)
    raw = rk.stdout.decode(errors="replace").replace("\r", "")
    serial, _, tail = raw.partition("\n@@D0\n")
    d0, _, d1 = tail.partition("@@D1\n")
    if disk:
        _ssh("rm -f %s; true" % disk, timeout=20)
    _BOOTS[tag] = {"serial": serial, "d0": d0.strip(), "d1": d1.strip()}
    return _BOOTS[tag]


def _dates(boot):
    out = []
    for s in (boot["d0"], boot["d1"]):
        m = re.match(r"(\d{4})-(\d{2})-(\d{2})$", s)
        if m:
            out.append(tuple(int(x) for x in m.groups()))
    return out


def _keep(tag, serial):
    """Keep one boot's serial as evidence (called by the test classes, never by _boot itself)."""
    if os.environ.get("AWIGOS_P3C_KEEP") == "1":
        os.makedirs(EVID, exist_ok=True)
        with open(os.path.join(EVID, "R2-serial-%s.txt" % tag), "w") as f:
            f.write(serial)
    return serial


def _ledger_boot(key, fault, kind, tag, kvm=True, modules_extra=()):
    out = _build(key, fault)
    mods = ["%s/sealed.img" % out] + ([_guest_module(kind)] if kind is not None else []) + list(modules_extra)
    return _boot(out, mods, _mkdisk(tag), tag, kvm=kvm)


def tearDownModule():
    if _SEEDED["done"]:
        import body_boot_guard as _bbg
        _ssh("for _pf in $(find %s -name 'qemu*.pid' 2>/dev/null); do _p=$(sudo -n cat $_pf 2>/dev/null); "
             "[ -n \"$_p\" ] && grep -qaF -- $_pf /proc/$_p/cmdline 2>/dev/null && sudo -n kill -9 $_p; done; true" % _WD,
             timeout=60)
        _ssh(_bbg.remove_own(_WD, privileged=True), timeout=120)


# ── host-only: every checker is shown to RED on a plant (L19) ─────────────────────────────────────────
_GOOD_ROWS = "\n".join(
    "BOX-ROW: seq=0x%08x reason=0x%08x addr=0x%016x dir=%s size=%d value=0x%016x verdict=%s sig=0 chain=0" % t
    for t in [
        (0, 0x1e, 0x70, "OUT", 1, 0x09, "SERVED"), (1, 0x1e, 0x71, "IN", 1, 0x26, "SERVED"),
        (2, 0x1e, 0x500, "OUT", 1, 0x26, "REPORT"), (3, 0x1e, 0x70, "OUT", 1, 0x08, "SERVED"),
        (4, 0x1e, 0x71, "IN", 1, 0x10, "SERVED"), (5, 0x1e, 0x500, "OUT", 1, 0x10, "REPORT"),
        (6, 0x1e, 0x70, "OUT", 1, 0x07, "SERVED"), (7, 0x1e, 0x71, "IN", 1, 0x03, "SERVED"),
        (8, 0x1e, 0x500, "OUT", 1, 0x03, "REPORT"), (9, 0x1e, 0x60, "IN", 1, 0xFF, "REFUSED"),
        (10, 0x1e, 0x500, "OUT", 1, 0xFF, "REPORT"), (11, 0x30, 0x200000, "IN", 1, 0, "REFUSED")])
_GOOD = ("WALLCLOCK: y=0x000007ea mo=0x0000000a d=0x00000003 h=0x00000009 mi=0x0000000c s=0x00000037\n"
         "CLOCK-ACTS: PASS\nBOX-FRAMES: " + " ".join("%s=0x%016x/alloc" % (n, 0x2c0000 + 0x1000 * i)
                                                   for i, n in enumerate(EXPECTED_FRAME_NAMES)) +
         "\nBOX: guest stopped (EPT violation)\n" + _GOOD_ROWS +
         "\nBOX-END: exits=12 served=6 refused=2\nBODY-HALT\n")
_DATE = [(2026, 10, 3)]


class TestTheCheckersCanFail(unittest.TestCase):
    def test_green_on_the_good_transcript(self):
        self.assertEqual(a1_verdict(_GOOD, _DATE), (True, "ok"))
        self.assertEqual(a2_verdict(_GOOD), (True, "ok"))
        self.assertEqual(frames_verdict(_GOOD), (True, "ok"))

    def test_a1_reds_a_wrong_source_a_missing_exit_and_a_wrong_order(self):
        self.assertFalse(a1_verdict(_GOOD, [(2026, 10, 4)])[0])                          # the host date disagrees
        self.assertFalse(a1_verdict(_GOOD.replace("d=0x00000003", "d=0x00000004"), _DATE)[0])  # the body's own disagrees
        self.assertFalse(a1_verdict(_GOOD.replace("value=0x0000000000000026 verdict=SERVED",
                                                  "value=0x0000000000000027 verdict=SERVED"), _DATE)[0])  # a served value moved
        lines = _GOOD.splitlines()
        drop = [ln for ln in lines if not ln.startswith("BOX-ROW: seq=0x00000004")]
        self.assertFalse(a1_verdict("\n".join(drop), _DATE)[0])                          # five exits
        sw = [ln.replace("seq=0x00000001", "seq=0x00000001").replace("addr=0x0000000000000071 dir=IN",
                                                                      "addr=0x0000000000000070 dir=IN") for ln in lines]
        self.assertFalse(a1_verdict("\n".join(sw), _DATE)[0])                            # the wrong port
        self.assertFalse(a1_verdict(_GOOD.replace("verdict=SERVED", "verdict=REFUSED", 1), _DATE)[0])  # not served
        late = _GOOD.replace("WALLCLOCK:", "XALLCLOCK:", 1) + "WALLCLOCK: y=0x000007ea mo=0x0000000a d=0x00000003\n"
        self.assertFalse(a1_verdict(late, _DATE)[0])                                     # the box ran before the clock line

    def test_a2_reds_a_served_port_a_missing_violation_and_a_guest_that_ran_on(self):
        self.assertFalse(a2_verdict(_GOOD.replace("value=0x00000000000000ff verdict=REFUSED",
                                                  "value=0x00000000000000fa verdict=SERVED", 1))[0])
        self.assertFalse(a2_verdict(_GOOD.replace("reason=0x00000030", "reason=0x0000001e"))[0])
        self.assertFalse(a2_verdict(_GOOD.replace("BODY-HALT", "BODY-REFUSED-HALT"))[0])
        canary = _GOOD.replace("BOX-ROW: seq=0x0000000b reason=0x00000030 addr=0x0000000000200000 dir=IN size=1 "
                               "value=0x0000000000000000 verdict=REFUSED sig=0 chain=0",
                               "BOX-ROW: seq=0x0000000b reason=0x0000001e addr=0x0000000000000500 dir=OUT size=1 "
                               "value=0x00000000000000a5 verdict=REPORT sig=0 chain=0")
        self.assertFalse(a2_verdict(canary)[0])

    def test_a3_reds_a_box_row_on_a_boot_without_a_box_and_a_missing_line(self):
        none = "WALLCLOCK: x\nBOX: none (no guest module)\nBODY-HALT\n"
        self.assertEqual(a3_none_verdict(none), (True, "ok"))
        self.assertFalse(a3_none_verdict("WALLCLOCK: x\nBODY-HALT\n")[0])
        self.assertFalse(a3_none_verdict(none + _GOOD_ROWS)[0])
        self.assertFalse(a3_none_verdict(none, "VMX is not offered")[0])

    def test_frames_reds_a_non_allocator_frame_a_shared_frame_and_a_missing_structure(self):
        self.assertFalse(frames_verdict(_GOOD.replace("vmcs=0x00000000002c1000/alloc", "vmcs=0x00000000002c1000/NOT-ALLOC"))[0])
        self.assertFalse(frames_verdict(_GOOD.replace("0x00000000002c2000", "0x00000000002c1000"))[0])
        self.assertFalse(frames_verdict(_GOOD.replace("trail=0x", "xrail=0x"))[0])
        self.assertFalse(frames_verdict(_GOOD.replace("BOX-FRAMES:", "BOX-FRAMEX:"))[0])

    def test_a3b_reds_a_static_page_an_oversize_scalar_state_and_a_page_alignment(self):
        nm_ok = "0000000000000000 00000000000000f8 b box\n0000000000000300 00000000000017d3 T box_run\n"
        size_ok = "   text\t   data\t    bss\t    dec\t    hex\tfilename\n   7875\t      0\t    248\t   8123\t   1fbb\tvmx.o\n"
        hdr_ok = "  2 .bss          000000f8  0000000000000000  0000000000000000  00000a40  2**5\n"
        self.assertEqual(a3b_static_verdict(nm_ok, size_ok, hdr_ok), (True, "ok"))
        nm_page = nm_ok + "0000000000000000 0000000000001000 b box_static_vmcs\n"
        self.assertFalse(a3b_static_verdict(nm_page, size_ok, hdr_ok)[0])
        self.assertFalse(a3b_static_verdict(nm_ok, size_ok.replace("      0\t    248", "    300\t    248"), hdr_ok)[0])
        self.assertFalse(a3b_static_verdict(nm_ok, size_ok, hdr_ok.replace("2**5", "2**12"))[0])

    def test_the_margin_check_reds_below_the_floor(self):
        self.assertTrue(margin_ok(0x3a18e4))
        self.assertFalse(margin_ok(CANONICAL_BASE - MARGIN_FLOOR + 1))
        self.assertTrue(margin_ok(CANONICAL_BASE - MARGIN_FLOOR))

    def test_the_linker_assert_is_byte_unchanged(self):
        with open(os.path.join(ROOT, "src", "awigos", "body", "linker.ld"), "rb") as f:
            self.assertEqual(hashlib.sha256(f.read()).hexdigest(), LINKER_LD_SHA256)

    def test_the_box_structures_are_frames_in_the_source(self):
        # the SOURCE half of A3b: vmx.c declares no static object of a page's size outside the one plant
        with open(os.path.join(ROOT, "src", "awigos", "body", "vmx.c")) as f:
            text = f.read()
        arrays = re.findall(r"^static\s+[^;(\n]*\[(\d+)\][^;\n]*;", text, re.M)
        self.assertEqual([a for a in arrays if int(a) >= 4096], ["4096"], "only PLANT_BOX_STATIC_PAGE's array")
        self.assertIn("#ifdef PLANT_BOX_STATIC_PAGE\n/* PLANT (A3b)", text)


# ── guest-gated: the real boots ──────────────────────────────────────────────────────────────────────────
class TestA1TheClockServedFromThreeSources(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        _require_guest()
        cls.boot = _ledger_boot("a", "", "", "a1-clock")
        cls.serial = _keep("a1-clock", cls.boot["serial"])

    def test_three_sources_agree(self):
        ok, why = a1_verdict(self.serial, _dates(self.boot))
        if not ok and len(set(_dates(self.boot))) > 1:
            self.skipTest("a UTC midnight fell inside the boot (%r); re-run once" % _dates(self.boot))
        print("\nA1 body WALLCLOCK %r; guest UTC dates %r; verdict %s" % (wallclock_of(self.serial), _dates(self.boot), why))
        self.assertTrue(ok, "%s\n%s" % (why, self.serial[-2500:]))

    def test_the_guest_ran_to_its_halt_and_the_interpreter_boot_continued(self):
        self.assertIn("BOX: guest stopped (HLT)", self.serial)
        self.assertRegex(self.serial, r"LEDGER-RESULT OK ran=1 failures=0 errors=0 skipped=0")
        self.assertIn("BODY-HALT", self.serial)


class TestA2TheBoundIsTheMachines(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        _require_guest()
        cls.serial = _keep("a2-probe", _ledger_boot("a", "", "probe", "a2-probe")["serial"])

    def test_refused_port_refused_address_the_guest_stopped_and_the_boot_continued(self):
        ok, why = a2_verdict(self.serial)
        self.assertTrue(ok, "%s\n%s" % (why, self.serial[-2500:]))
        self.assertRegex(self.serial, r"LEDGER-RESULT OK ran=1 failures=0 errors=0 skipped=0")

    def test_the_frames_the_box_ran_in_are_the_allocators_own(self):
        ok, why = frames_verdict(self.serial)
        self.assertTrue(ok, "%s\n%s" % (why, self.serial[-2500:]))

    def test_plant_port_passthru_serves_port_0x60_and_the_check_reds(self):
        s = _keep("a2-plant-port", _ledger_boot("pp", "PLANT_BOX_PORT_PASSTHRU", "probe", "a2-plant-port")["serial"])
        ok, why = a2_verdict(s)
        print("\nA2 PLANT_BOX_PORT_PASSTHRU: %s" % why)
        self.assertFalse(ok, "the passthrough plant was not caught:\n" + s[-2000:])
        p60 = [r for r in rows_of(s) if r["addr"] == 0x60]
        self.assertEqual([r["verdict"] for r in p60], ["SERVED"], "the plant must SERVE 0x60 (caught by the verdict)")

    def test_plant_ept_body_visible_shows_the_canary_and_the_check_reds(self):
        s = _keep("a2-plant-ept", _ledger_boot("pe", "PLANT_BOX_EPT_BODY_VISIBLE", "probe", "a2-plant-ept")["serial"])
        ok, why = a2_verdict(s)
        print("\nA2 PLANT_BOX_EPT_BODY_VISIBLE: %s" % why)
        self.assertFalse(ok, "the visible-body plant was not caught:\n" + s[-2000:])
        self.assertIn("value=0x00000000000000a5 verdict=REPORT", s, "the guest must report the body's canary")
        self.assertFalse([r for r in rows_of(s) if r["reason"] == 0x30], "the plant must remove the violation")


class TestA3NothingElseMoves(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        _require_guest()

    def test_a_boot_without_a_guest_module_prints_one_none_line_under_kvm(self):
        s = _keep("a3-nomodule-kvm", _ledger_boot("a", "", None, "a3-nomodule-kvm")["serial"])
        self.assertEqual(a3_none_verdict(s), (True, "ok"), s[-1500:])
        self.assertRegex(s, r"LEDGER-RESULT OK ran=1 failures=0 errors=0 skipped=0")
        self.assertIn("BODY-HALT", s)

    def test_a_boot_without_a_guest_module_prints_one_none_line_under_tcg(self):
        s = _keep("a3-nomodule-tcg", _ledger_boot("a", "", None, "a3-nomodule-tcg", kvm=False)["serial"])
        self.assertEqual(a3_none_verdict(s), (True, "ok"), s[-1500:])
        self.assertIn("BODY-HALT", s)

    def test_a_guest_module_under_tcg_finds_no_vmx_and_the_boot_continues(self):
        s = _keep("a3-guest-tcg", _ledger_boot("a", "", "", "a3-guest-tcg", kvm=False)["serial"])
        self.assertEqual(a3_none_verdict(s, "VMX is not offered by this CPU"), (True, "ok"), s[-1500:])
        self.assertIn("GUEST-MODULE: len=0x", s)
        self.assertIn("BODY-HALT", s)


class TestA3bNoStaticBoxStructures(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        _require_guest()
        cls.out = _build("a")

    def _objs(self, out):
        nm = _ssh("nm -S %s/vmx.o" % out, timeout=30).stdout.decode()
        size = _ssh("size %s/vmx.o" % out, timeout=30).stdout.decode()
        hdr = _ssh("objdump -h %s/vmx.o" % out, timeout=30).stdout.decode()
        return nm, size, hdr

    def test_vmx_o_holds_scalars_only_and_the_image_links_under_the_margin(self):
        nm, size, hdr = self._objs(self.out)
        print("\nA3b size vmx.o:\n" + size)
        ok, why = a3b_static_verdict(nm, size, hdr)
        self.assertTrue(ok, why)
        bss = int(re.search(r"^([0-9a-f]+) B _bss_end$",
                            _ssh("nm %s/body.elf" % self.out, timeout=30).stdout.decode(), re.M).group(1), 16)
        print("A3b _bss_end 0x%x, margin %d bytes (floor %d)" % (bss, CANONICAL_BASE - bss, MARGIN_FLOOR))
        self.assertTrue(margin_ok(bss), "margin %d" % (CANONICAL_BASE - bss))

    def test_plant_static_page_reds_the_object_check(self):
        out = _build("sp", "PLANT_BOX_STATIC_PAGE")
        nm, size, hdr = self._objs(out)
        ok, why = a3b_static_verdict(nm, size, hdr)
        print("\nA3b PLANT_BOX_STATIC_PAGE: %s" % why)
        self.assertFalse(ok, "the static-page plant was not caught")

    def test_plant_non_allocator_vmcs_reds_the_frames_check(self):
        s = _keep("a3b-plant-vmcs", _ledger_boot("nv", "PLANT_BOX_VMCS_NONALLOC", "probe", "a3b-plant-vmcs")["serial"])
        ok, why = frames_verdict(s)
        print("\nA3b PLANT_BOX_VMCS_NONALLOC: %s" % why)
        self.assertFalse(ok, "the non-allocator VMCS plant was not caught:\n" + s[-1500:])
        self.assertIn("vmcs=0x", s)
        self.assertIn("/NOT-ALLOC", s)


if __name__ == "__main__":
    unittest.main()
