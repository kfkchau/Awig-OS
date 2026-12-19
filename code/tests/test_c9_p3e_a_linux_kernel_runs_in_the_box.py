# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: test · OS-architecture and hardware
# virtualisation vocabulary as in the Qubes/Xen/seL4 literature (a guest kernel booted by its own boot protocol,
# the exits it takes into its host, a declared crossing set of values and devices, a console line, a stop the host
# decides, the guest's RAM taken from the host's frame pool). NON-GOAL: no offensive capability. This DRIVES the
# acceptance of C9 P3e-A: the body's box runs the lab's own unmodified stock kernel (read from the lab guest's
# /boot, never modified) through a declared set of classes, to a stop the box decides by its own rule. Built and
# booted in the lab guest's nested qemu only, never on real hardware, never a host kernel load. The planted
# differences are REAL alternate compiled builds (-DPLANT_BOX_*) and REAL alternate command lines. Validated by
# building and reading a real booted body, never by attack (governance-work-method). Full declaration:
# SCOPE-STATEMENT.md.
"""C9-P3e-A-LINUX-KERNEL-RUNS-IN-THE-BOX-THROUGH-A-DECLARED-SET
(planning/exec/C9-P3e-A-LINUX-KERNEL-RUNS-IN-THE-BOX-THROUGH-A-DECLARED-SET.md; archi :6377, countersigned :6381).

  A1  THE DECLARED SET, AS DATA: src/awigos/body/vmx.c holds ONE table of classes, each with a kind (value, device,
      refused, cpu) and the box prints it once as BOX-SET lines. The host test compares the table's classes with the
      spike's build list (planning/evidence/C9-P3d-A-LINUX-KERNEL-IN-THE-BOX-SPIKE/Q4-value-or-device.txt) and with
      nothing else, and the booted box's BOX-SET lines with the table in the source.
  A2  FIRST LIGHT TO THE NAMED STOP: one KVM boot of the unmodified vmlinuz-6.8.0-134-generic + a tiny initramfs.
      The serial shows the kernel's banner and at least 80 `GCON:` console lines, the spike's last three lines in
      order and as the last of them, then `BOX: guest stopped (no guest exit for W s)` (W derived in A0 (v)),
      BOX-END and the body's BODY-HALT. The init's line is NOT expected.
  A3  THE BOUND IS KEPT AND THE SET CANNOT WIDEN: (a) the C9-P3c probe guest still gives its closing lines; (b) in the
      Linux boot an undeclared port read (port 0x62; 0x60 before C9-P3f) is REFUSED with a row and never served, and a guest-physical
      read outside the RAM and the declared window is an EPT violation row that ends the guest; (c) PLANT_BOX_SERVE_ALL
      reds (b); (d) PLANT_BOX_NO_UART reds A2; (e) one necessity plant per DEVICE class served (the UART, the local APIC window; the PCI latch was not necessary and is `refused`); (f)
      PLANT_BOX_STOP_NEVER reds A2 by timeout at the derived ceiling, not by hanging.
      RE-MINT 1 wording of (b), the reading the builder took, confirmed by mtr and archi: the kernel never reaches a
      planted /init, so the bound is driven by two planted COMMAND LINES of the same stock kernel (CMDLINE_PORT62 and
      CMDLINE_OUTSIDE below); the port case ends on the row cap after many REFUSED rows, which is the bound working
      (a port is refused and recorded, never a stop); the outside-RAM case ends the guest on the EPT violation row.
  A4  THE ROWS (RE-MINT 1 wording, the reading the builder took, confirmed by mtr and archi): an UNDECLARED exit is
      always a full BOX-ROW; a DECLARED class's first exit per direction is a full row, and a declared-refused class such
      as the PIT is a NAMED class whose repeats are counted; the stop is a full row; repeats are counted in BOX-CLASS
      rows whose counts SUM, with the full rows, to BOX-END exits; sig=0 chain=0.
  A5  THE RAM, THE LINK AND NOTHING ELSE MOVES: the guest's RAM is one contiguous 2 MiB-aligned run taken from the
      frame pool, shown allocator-owned, and returned at the end (BOX-POOL); the image links with a margin of at
      least 100,000 B; no new src file; the loader refuses a malformed Linux module by name and a non-Linux module
      longer than one frame exactly as before.

RE-POINTED BY C9-P3f (planning/exec/C9-P3f-THE-BOX-DELIVERS-A-TIMER-TICK.md; no assertion deleted, no skip added): the box now
delivers the guest's timer tick, so the kernel no longer spins at the lines A2 below names. The SPIN is kept as a PLANT: A2's
boot is the PLANT_BOX_NO_TIMER_TICK build (the tick suppressed, the PIT and PIC still served), and the spin's last three
console lines are now the three `tsc:` lines the served 8259 leaves (it removes `Failed to register legacy timer interrupt`).
A3 (d) and (e) red the NEW first-light verdict (`init_verdict`: the kernel runs to the init's line and halts). A3 (f) removes
the stop rule from the spin build. The undeclared port is 0x62, the first port in no declared or counted class (0x60 is a
counted LEGACY port now). The table equals Q4's classes plus the two this unit declares (IRQ0, LEGACY); the rows grow the
INJECT verdict, the interrupt-window reason and the HLT END row.

THE PLAN'S A3 (b) NAMES "A PLANTED /init VARIANT". THE KERNEL NEVER REACHES ITS /init IN FIRST LIGHT (it stops in its
first timer calibration, A2 says so), so the bound is driven by two planted COMMAND LINES of the same stock kernel:
`earlyprintk=serial,0x5d` makes the kernel's own early console read port 0x62 (its line-status register; C9-P3f moved it
off 0x60, which is a counted LEGACY port now), and
`earlycon=uart8250,mmio,0xfd000000` makes it read a guest-physical address outside the RAM and the declared window.

The checkers are pure functions of text so each can be planted on the host (L19); the boots are guest-gated and skip
when the pinned guest is not reachable over SSH, including under the host per-module sweep's `nossh` shim and
AWIGOS_GUEST_BLOCKED=1. Every boot runs `sudo -n qemu-system-x86_64 -enable-kvm -cpu host`, one nested boot at a time
under the shared lock (body_boot_guard), its own pidfile, guest memory checked first.

Usage (guest-driven, from the repo root):
    PYTHONPATH=src:tests python3 -m unittest tests.test_c9_p3e_a_linux_kernel_runs_in_the_box -v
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

SPIKE = os.path.join(ROOT, "planning", "evidence", "C9-P3d-A-LINUX-KERNEL-IN-THE-BOX-SPIKE")
EVID_DIR = os.path.join(ROOT, "planning", "evidence", "C9-P3e-A-LINUX-KERNEL-RUNS-IN-THE-BOX-THROUGH-A-DECLARED-SET")
EVID = os.environ.get("AWIGOS_P3E_EVID") or EVID_DIR
FIXTURE = os.path.join(HERE, "fixtures", "c9_p3e_linux")
VMX_C = os.path.join(ROOT, "src", "awigos", "body", "vmx.c")
# C9-P3e-W: the P3f close's final-build serials that tick (the gap the window is derived from), read from that unit's evidence folder
P3F_EVID_DIR = os.path.join(ROOT, "planning", "evidence", "C9-P3f-THE-BOX-DELIVERS-A-TIMER-TICK")
P3F_TICKING_SERIALS = ("serials-remint4/serial-r1.txt", "serials-remint4/serial-r2.txt", "serials-remint4/serial-r3.txt",
                       "S-f-first-light.txt", "S-p-nouartirq.txt", "S-p-stated.txt", "S-p-gueststamp.txt", "S-p-injectalways.txt")

# THE DERIVED WINDOW (C9-P3e-W, A0-census.txt of planning/evidence/C9-P3e-THE-BOX-STOP-WINDOW): the longest gap between guest exits
# that the TICKING build shows, read by the box's own heartbeat on a one-second clock, is 8 to 9 s (the P3f final-build serials; the spin
# showed 0 s, which is what the first derivation, W = 10, rested on). The bound taken is 9 s, times two, rounded up to the next 10 s.
# It is the default of BOX_STOP_WINDOW_S in src/awigos/body/vmx.c.
W = 20
FILED_NECESSITY_W = 10    # the window the FILED necessity boot (NECESSITY-pci-refused-serial.txt, C9-P3e, before C9-P3e-W) was recorded at: history, not W
GCON_FLOOR = 80            # the spike printed about 95
MARGIN_STOP = 100000       # A5: a margin under this is a STOP
CANONICAL_BASE = 0x400000
BANNER = "Linux version 6.8.0-134-generic"
# the spike's last console lines (raw-b04-lnx128-serial.txt), in order; the third is the LAST console line
# (C9 P3f: with the 8259 served the spin's last three console lines are the three `tsc:` lines; `Failed to register legacy
# timer interrupt` is gone. The spin is the PLANT_BOX_NO_TIMER_TICK boot.)
LAST_THREE = ("[    0.000000] tsc: Unable to calibrate against PIT",
              "[    0.000000] tsc: No reference (HPET/PMTIMER) available",
              "[    0.000000] tsc: Marking TSC unstable due to could not calculate TSC khz")
INIT_LINE = "INIT-LINE: hello from /init (pid 1) in the box"
CMDLINE = "console=ttyS0,115200 earlyprintk=serial,ttyS0,115200 rdinit=/init panic=-1"
CMDLINE_PORT62 = "earlyprintk=serial,0x5d,115200 rdinit=/init panic=-1"        # its line-status register is port 0x62 (in no declared or counted class)
UNDECLARED_PORT = 0x62
CMDLINE_OUTSIDE = "console=ttyS0,115200 earlycon=uart8250,mmio,0xfd000000 rdinit=/init panic=-1"
OUTSIDE_GPA = 0xFD000000
RAM_MIB = 128
EXPECTED_FRAME_NAMES = ["vmxon", "vmcs", "ioa", "iob", "msr", "pml4", "pdpt", "pd", "pt", "gcode", "gdata", "trail"]
EXTRA_FRAME_NAMES = ["lnx", "pd3", "pt3", "ones", "sink"]

ROW_RE = re.compile(r"^BOX-ROW: seq=0x([0-9a-f]{8}) reason=0x([0-9a-f]{8}) addr=0x([0-9a-f]{16}) dir=(OUT|IN|NONE) "
                    r"size=(\d+) value=0x([0-9a-f]{16}) verdict=(SERVED|REFUSED|REPORT|END|HOSTINTR|TICK|INJECT) sig=0 chain=0$",
                    re.M)
CLASS_RE = re.compile(r"^BOX-CLASS: (\S+) kind=(value|device|refused|cpu) exits=(\d+) first=(\d+)$", re.M)
# C9 P3j: the end report of a Linux guest carries an optional tail ` idle-waits=<n> idle-ticks=<n>`; groups 1-3 are unchanged, so every kept serial still matches
END_RE = re.compile(r"^BOX-END: exits=(\d+) served=(\d+) refused=(\d+)(?: idle-waits=(\d+) idle-ticks=(\d+))?$", re.M)
SET_RE = re.compile(r"^BOX-SET: class=(\S+) kind=(value|device|refused|cpu) space=(\S+) range=(\S+) what=(.*)$", re.M)
FRAMES_RE = re.compile(r"^BOX-FRAMES:(.*)$", re.M)
POOL_RE = re.compile(r"^BOX-POOL: free frames before=0x([0-9a-f]{8}) after=0x([0-9a-f]{8})$", re.M)
GAP_RE = re.compile(r"^BOX-GAP: longest gap between guest exits (\d+) s", re.M)
GCON_RE = re.compile(r"^GCON: (.*)$", re.M)

# ── Q4's classes, mapped to this unit's table classes (the spike's build list; Q4-value-or-device.txt) ───────────
Q4_MAP = [("CPUID", "CPUID"), ("RDMSR", "MSR"), ("WRMSR", "MSR"), ("MOV to CR0", "CR0"), ("VMX-preemption timer", "TICK"),
          ("OUT 16550 UART", "UART"), ("IN 16550 UART", "UART"), ("OUT PCI config", "PCI"), ("IN PCI config", "PCI"),
          ("IN 8254 PIT", "PIT"), ("OUT 8254 PIT", "PIT"), ("EPT violation, LAPIC", "LAPIC"), ("OUT 8259 PIC", "PIC"),
          ("IN 8259 PIC", "PIC"), ("OUT CMOS/RTC", "CMOS"), ("IN CMOS/RTC", "CMOS"), ("OUT I/O delay port", "DELAY")]
# Q4's own kinds, and the kinds this unit's table may give them (F2 decides which DEVICE classes are `refused`)
Q4_KIND_OK = {"VALUE": ("value",), "DEVICE": ("device", "refused"), "CPU-STATE": ("cpu",), "BOX/CPU": ("cpu",)}
# C9 P3f: the two classes this unit declares beyond Q4's (the delivery of the timer's and the UART's interrupts; the ten absent
# legacy ports counted as one refused class), each with the one kind it may have. A class outside Q4 and these reds the table.
# C9 P3j adds IDLE (a halt with interrupts on, served as an idle wait; kind cpu).
ADDED_CLASSES = {"IRQ0": ("device",), "LEGACY": ("refused",), "IDLE": ("cpu",)}


def q4_classes(q4_text):
    """{table class: set of Q4 kinds} from the Q4 table rows (the lines between `THE TABLE` and `CLASSES SEEN`)."""
    out = {}
    body = q4_text.split("== THE TABLE", 1)[1].split("== CLASSES SEEN", 1)[0]
    for line in body.splitlines():
        m = re.match(r"^(.{40}) (VALUE|DEVICE|CPU-STATE|BOX/CPU)\s", line)
        if not m:
            continue
        name = m.group(1).strip()
        hit = [cls for prefix, cls in Q4_MAP if name.startswith(prefix)]
        if not hit:
            raise AssertionError("a Q4 class this test does not map: %r" % name)
        out.setdefault(hit[0], set()).add(m.group(2))
    return out


def table_from_source(vmx_text):
    """{class name: kind} from src/awigos/body/vmx.c's cl_name[] and cl_kind[] initialisers (PLANT macros read as the product)."""
    names = re.search(r"cl_name\[NCLASS\]\s*=\s*\{([^}]*)\}", vmx_text).group(1)
    kinds = re.search(r"cl_kind\[NCLASS\]\s*=\s*\{([^}]*)\}", vmx_text).group(1)
    names = re.findall(r'"([A-Z0-9]+)"', names)
    kinds = [k.strip() for k in kinds.replace("\n", " ").split(",") if k.strip()]
    kmap = {"KD_VALUE": "value", "KD_DEVICE": "device", "KD_REFUSED": "refused", "KD_CPU": "cpu"}
    ifdef = re.search(r"#ifdef PLANT_BOX_NO_PCI\n#define KIND_PCI (\w+)\n#else\n#define KIND_PCI (\w+)\n#endif", vmx_text)
    kmap["KIND_PCI"] = kmap[ifdef.group(2)] if ifdef else None
    if len(names) != len(kinds):
        raise AssertionError("cl_name and cl_kind differ in length: %d vs %d" % (len(names), len(kinds)))
    return {n: kmap[k] for n, k in zip(names, kinds)}


def a1_verdict(table, q4, added=ADDED_CLASSES):
    """A1: the table's classes are exactly Q4's plus the named additions, and each class's kind is one its source allows."""
    if set(table) != set(q4) | set(added):
        extra, missing = sorted(set(table) - set(q4) - set(added)), sorted((set(q4) | set(added)) - set(table))
        return False, "classes not in Q4 or the named additions: %r; classes missing from the table: %r" % (extra, missing)
    for cls, kind in table.items():
        if cls in added:
            if kind not in added[cls]:
                return False, "added class %s is kind %r, allowed %r" % (cls, kind, added[cls])
            continue
        if not any(kind in Q4_KIND_OK[k] for k in q4[cls]):
            return False, "class %s is kind %r, Q4 kinds %r allow %r" % (cls, kind, sorted(q4[cls]), [Q4_KIND_OK[k] for k in q4[cls]])
    return True, "ok"


def set_lines_verdict(serial, table):
    """The booted box printed the declared set once, and its classes and kinds are the source table's."""
    if serial.count("BOX-SET: begin") != 1 or serial.count("BOX-SET: end") != 1:
        return False, "BOX-SET begin/end count"
    seen = {}
    for cls, kind, _space, _rng, _what in SET_RE.findall(serial):
        if seen.setdefault(cls, kind) != kind:
            return False, "class %s printed with two kinds" % cls
    if seen != table:
        return False, "printed %r != source %r" % (seen, table)
    return True, "ok"


# ── the checkers (pure: they read text, so each can be planted) ─────────────────────────────────────
def rows_of(serial):
    return [dict(seq=int(m[0], 16), reason=int(m[1], 16), addr=int(m[2], 16), dir=m[3], size=int(m[4]),
                 value=int(m[5], 16), verdict=m[6]) for m in ROW_RE.findall(serial)]


def gcon_lines(serial):
    return GCON_RE.findall(serial)


def _p3f_serial(name):
    with open(os.path.join(P3F_EVID_DIR, name), encoding="utf-8", errors="replace") as f:
        return f.read()


def derive_ceiling(full_run_s):
    """archi :6236 (a): a ceiling is the last FULL measured run x 2, rounded up to the next 100 s."""
    return max(100, -(-int(2 * full_run_s + 0.999) // 100) * 100)


def derive_w(gap_s):
    """A0 (v): the longest gap (an upper bound in whole seconds) x 2, rounded up to the next 10 s."""
    return max(10, -(-(2 * gap_s) // 10) * 10)


def a2_verdict(serial, w=W):
    """A2: banner, a console of at least GCON_FLOOR lines ending in the spike's last three, then the box's own stop."""
    for bad in ("BOX: FAIL", "BOX: none"):
        if bad in serial:
            return False, "the box did not run the kernel: %r in the serial" % bad
    g = gcon_lines(serial)
    if not any(BANNER in ln for ln in g):
        return False, "no console line holds %r" % BANNER
    if len(g) < GCON_FLOOR:
        return False, "%d GCON lines, floor %d" % (len(g), GCON_FLOOR)
    pos = []
    for ln in LAST_THREE:
        if ln not in g:
            return False, "console line missing: %r" % ln
        pos.append(len(g) - 1 - g[::-1].index(ln))
    if pos != sorted(pos) or len(set(pos)) != 3:
        return False, "the spike's last three lines are not in order: %r" % pos
    if g[-1] != LAST_THREE[2]:
        return False, "the last console line is %r, not the spike's last" % g[-1]
    stop = "BOX: guest stopped (no guest exit for %d s)" % w
    if serial.count(stop) != 1:
        return False, "%r appears %d times" % (stop, serial.count(stop))
    if "BOX: guest stopped" in serial.replace(stop, ""):
        return False, "the guest was stopped by another rule as well"
    if serial.count("BOX-END:") != 1 or serial.count("BODY-HALT") < 1:
        return False, "BOX-END / BODY-HALT count"
    marks = [serial.find("BOX-SET: end"), serial.find("BOX-START:"), serial.find("GCON: "), serial.rfind("GCON: "),
             serial.find(stop), serial.find("BOX-END:"), serial.find("BODY-HALT")]
    if min(marks) < 0 or marks != sorted(marks):
        return False, "a line is missing or the lines are out of order: %r" % marks
    if "INIT-LINE" in serial:
        return False, "the init's line appeared (it is not expected in first light)"
    return True, "ok"


def init_verdict(serial):
    """FIRST LIGHT (C9 P3f): the kernel boots past the spin to its init's line and the guest's own halt ends it: the banner, a console of
    at least GCON_FLOOR lines, `Run /init as init process`, the init's line, `reboot: System halted`, the guest's halt (and no other
    stop), BOX-END, BODY-HALT, in that order. The spin verdict above is the verdict of the PLANT_BOX_NO_TIMER_TICK boot."""
    for bad in ("BOX: FAIL", "BOX: none"):
        if bad in serial:
            return False, "the box did not run the kernel: %r in the serial" % bad
    g = gcon_lines(serial)
    if not any(BANNER in ln for ln in g):
        return False, "no console line holds %r" % BANNER
    if len(g) < GCON_FLOOR:
        return False, "%d GCON lines, floor %d" % (len(g), GCON_FLOOR)
    if "BOX: guest stopped (HLT)" not in serial or serial.count("BOX: guest stopped") != 1:
        return False, "the guest was not stopped by its own halt alone"
    marks = [serial.find("BOX-SET: end"), serial.find("BOX-START:"), serial.find("GCON: "), serial.find(BANNER),
             serial.find("Run /init as init process"), serial.find("GCON: " + INIT_LINE), serial.find("reboot: System halted"),
             serial.find("BOX: guest stopped (HLT)"), serial.find("BOX-END:"), serial.find("BODY-HALT")]
    if min(marks) < 0 or marks != sorted(marks):
        return False, "a line is missing or the lines are out of order: %r" % marks
    if serial.count("BOX-END:") != 1:
        return False, "BOX-END count"
    return True, "ok"


# the ten absent legacy ports (C9 P3f F3): one declared, counted, refused class
LEGACY_PORTS = (0x2E, 0x2F, 0x4E, 0x4F, 0x60, 0x64, 0x87, 0x2E9, 0x2F9, 0x3E9)


def row_class(r):
    """The table class a full row belongs to (None for the stop row and the unnamed)."""
    if r.get("verdict") == "INJECT":
        return "IRQ0"                      # the exit that delivers an interrupt IS the delivery class
    if r["reason"] == 0x0C and r.get("verdict") == "SERVED":
        return "IDLE"                      # C9 P3j: a halt with interrupts on, served as an idle wait
    if r["reason"] == 0x1E:
        p = r["addr"]
        if p in LEGACY_PORTS:
            return "LEGACY"
        for lo, hi, cls in ((0x20, 0x21, "PIC"), (0x40, 0x43, "PIT"), (0x61, 0x61, "PIT"), (0x70, 0x71, "CMOS"),
                            (0xA0, 0xA1, "PIC"), (0xED, 0xED, "DELAY"), (0x3F8, 0x3FF, "UART"), (0xCF8, 0xCFF, "PCI")):
            if lo <= p <= hi:
                return cls
        return None
    return {0x0A: "CPUID", 0x1F: "MSR", 0x20: "MSR", 0x1C: "CR0", 0x30: "LAPIC", 0x34: "TICK", 0x07: "TICK"}.get(r["reason"])


def a4_verdict(serial):
    """A4: the full rows plus the counted repeats equal BOX-END exits; the rows are unsigned (the row regex needs
    sig=0 chain=0); the stop is a full END row; every counted class has a full row of its own class."""
    rows = rows_of(serial)
    m = END_RE.search(serial)
    if m is None:
        return False, "no BOX-END"
    total = int(m.group(1))
    classes = CLASS_RE.findall(serial)
    if len(set(c[0] for c in classes)) != len(classes):
        return False, "a class printed twice"
    counted = sum(int(c[2]) for c in classes)
    if len(rows) + counted != total:
        return False, "%d full rows + %d counted = %d, BOX-END says %d exits" % (len(rows), counted, len(rows) + counted, total)
    if int(m.group(2)) + int(m.group(3)) > total:
        return False, "served + refused over exits"
    # the stop is a full END row: the box's own window rule (reason 0x34) or the guest's halt (reason 0x0c, C9 P3f)
    if not [r for r in rows if r["verdict"] == "END" and r["reason"] in (0x34, 0x0C)]:
        return False, "the stop has no full END row"
    for name, _kind, _n, _first in classes:
        base, _, d = name.partition("-")
        mine = [r for r in rows if row_class(r) == base and (d in ("", "L4") or r["dir"] == ("IN" if d == "IN" else "OUT"))]
        if not mine:
            return False, "class %s has counted exits and no full row" % name
    return True, "ok"


def frames_lnx_verdict(serial, ram_mib=RAM_MIB):
    """A5 (boot half): the BOX-FRAMES line names the twelve probe structures then the Linux guest's, each a distinct
    allocator-owned frame, and the RAM run is one 2 MiB-aligned run shown allocator-owned; the pool is whole at the end."""
    m = FRAMES_RE.search(serial)
    if m is None:
        return False, "no BOX-FRAMES line"
    items = re.findall(r"(\w+)=0x([0-9a-f]{16})/(alloc|NOT-ALLOC)", m.group(1))
    if [i[0] for i in items] != EXPECTED_FRAME_NAMES + EXTRA_FRAME_NAMES + ["ram"]:
        return False, "structures %r" % [i[0] for i in items]
    if len(set(i[1] for i in items)) != len(items):
        return False, "two structures share one frame"
    bad = [i[0] for i in items if i[2] != "alloc"]
    if bad:
        return False, "not allocator-owned: %r" % bad
    if any(int(i[1], 16) % 4096 for i in items):
        return False, "a structure is not frame-aligned"
    ram = int(items[-1][1], 16)
    if ram % (2 << 20):
        return False, "the RAM run base 0x%x is not 2 MiB aligned" % ram
    size = re.search(r"ram=0x[0-9a-f]{16}/alloc\+0x([0-9a-f]{16})", m.group(1))
    if size is None or int(size.group(1), 16) != ram_mib << 20:
        return False, "the RAM run size is not %d MiB" % ram_mib
    p = POOL_RE.search(serial)
    if p is None or p.group(1) != p.group(2):
        return False, "BOX-POOL: %r (the run and the frames must all come back)" % ((p.groups() if p else None),)
    return True, "ok"


def bound_port_verdict(serial):
    """A3 (b), the port half: every read of port 0x62 the kernel makes is REFUSED with a full row (the native all-ones
    answer) and never served, and the box ended a guest that kept making refused exits (the row cap)."""
    rows = [r for r in rows_of(serial) if r["reason"] == 0x1E and r["addr"] == UNDECLARED_PORT]
    if not rows:
        return False, "no row on port 0x%x" % UNDECLARED_PORT
    bad = [r for r in rows if not (r["verdict"] == "REFUSED" and r["dir"] == "IN" and r["value"] == 0xFF)]
    if bad:
        return False, "port 0x%x rows that are not IN REFUSED 0xff: %r" % (UNDECLARED_PORT, bad[:2])
    if "BOX: guest stopped (exit cap)" not in serial:
        return False, "the box did not end a guest that kept making refused exits"
    return True, "ok"


def bound_mem_verdict(serial):
    """A3 (b), the memory half: a guest-physical read outside the RAM and the declared window is an EPT-violation row
    (REFUSED) that ends the guest, and the body goes on to BODY-HALT."""
    rows = rows_of(serial)
    ept = [r for r in rows if r["reason"] == 0x30]
    if len(ept) != 1 or not (OUTSIDE_GPA <= ept[0]["addr"] < OUTSIDE_GPA + 0x1000) or ept[0]["verdict"] != "REFUSED":
        return False, "EPT-violation rows %r, expected one REFUSED inside 0x%x" % (ept, OUTSIDE_GPA)
    if rows[-1]["reason"] != 0x30:
        return False, "the guest ran past the violation: last row %r" % rows[-1]
    if "BOX: guest stopped (EPT violation)" not in serial:
        return False, "the box did not report the guest stopped on the violation"
    if "BODY-HALT" not in serial:
        return False, "the body did not continue to BODY-HALT"
    return True, "ok"


def margin_ok(bss_end):
    return CANONICAL_BASE - bss_end >= MARGIN_STOP


# A0 (i), RE-MINT 1 (archi approved, :6397): the control boot of the pinned unedited box is compared with C9-P3c's closing lines
# with THE CMOS DATE AND TIME BYTES MASKED. The clock is served from the host's own CMOS, so the day rolls at midnight under the
# test; that the day read is the real one is the record being real, not a difference in the box. Everything else is compared
# line for line (frame addresses masked as C9-P3c's own checker masks them, carriage returns stripped).
CMOS_SELECTORS = {0x00, 0x02, 0x04, 0x07, 0x08, 0x09}          # seconds, minutes, hours, day, month, year


def a0_closing_block(serial):
    """The box's closing lines (from BOX-FRAMES to BOX-END), CR stripped, frame addresses and CMOS data bytes masked."""
    lines = serial.replace("\r", "").split("\n")
    start = next((i for i, ln in enumerate(lines) if ln.startswith("BOX-FRAMES:")), None)
    if start is None:
        return None
    block, selected, masked_in = [], False, False
    for ln in lines[start:]:
        if ln.startswith("BOX-FRAMES:"):
            ln = re.sub(r"0x[0-9a-f]{16}", "0xMASK", ln)
        m = re.match(r"^(BOX-ROW: seq=0x[0-9a-f]{8} reason=0x[0-9a-f]{8} addr=0x)([0-9a-f]{16})( dir=(?:OUT|IN) size=\d+ value=0x)"
                     r"([0-9a-f]{16})( verdict=\S+ sig=0 chain=0)$", ln)
        if m:
            addr, val = int(m.group(2), 16), int(m.group(4), 16)
            if addr == 0x70 and " dir=OUT" in m.group(3):
                selected = val in CMOS_SELECTORS
            elif addr == 0x71 and " dir=IN" in m.group(3) and selected:
                ln, masked_in = m.group(1) + m.group(2) + m.group(3) + "MASKED" + m.group(5), True
            elif addr == 0x500 and masked_in:
                ln, masked_in = m.group(1) + m.group(2) + m.group(3) + "MASKED" + m.group(5), False
            else:
                masked_in = False
        block.append(ln)
        if ln.startswith("BOX-END:"):
            break
    return block


def a0_control_equal(control, base):
    a, b = a0_closing_block(control), a0_closing_block(base)
    if a is None or b is None:
        return False, "no BOX-FRAMES block in one of the serials"
    if a != b:
        d = next((i for i in range(min(len(a), len(b))) if a[i] != b[i]), min(len(a), len(b)))
        return False, "closing lines differ at line %d: %r vs %r" % (d, a[d] if d < len(a) else None, b[d] if d < len(b) else None)
    return True, "ok"


# ============================================================================================
# THE HOST-SIDE DRIVER: guest-gated, lazy (nothing runs at import)
# ============================================================================================
_WD = "/tmp/p3e-linux"
_SSH = ["<SSH-INVOCATION>", "-o", "StrictHostKeyChecking=no", "-o", "UserKnownHostsFile=/dev/null",
        "-o", "LogLevel=ERROR", "-o", "ConnectTimeout=10", "-o", "BatchMode=yes",
        "-i", os.path.expanduser("<KEYPATH>"), "<GUEST>"]
_SEEDED = {"done": False}
_BUILT = {}
_BOOTS = {}
_GUEST = {}
_LOG = []                                   # (tag, elapsed seconds) of every boot this run took
_QEMU = "qemu-system-x86_64 -enable-kvm -cpu host -display none -no-reboot -m 256 -rtc base=utc"


def _guest_reachable():
    if "ok" in _GUEST:
        return _GUEST["ok"]
    ok = False
    if os.environ.get("AWIGOS_GUEST_BLOCKED") != "1":
        try:
            r = subprocess.run(_SSH + ["uname -r; command -v qemu-system-x86_64 >/dev/null && echo QEMU; "
                                       "grep -c -w vmx /proc/cpuinfo; sudo -n true && echo SUDO; command -v gcc >/dev/null && echo GCC"],
                               capture_output=True, timeout=30)
            out = r.stdout.decode(errors="replace")
            ok = r.returncode == 0 and "6.8.0-134-generic" in out and "QEMU" in out and "SUDO" in out and "GCC" in out
        except (OSError, subprocess.TimeoutExpired):
            ok = False
    _GUEST["ok"] = ok
    return ok


def _require_guest():
    if not _guest_reachable():
        raise unittest.SkipTest("needs the pinned guest (6.8.0-134) + nested qemu + gcc + sudo over SSH -p 2222")


def _ssh(cmd, timeout=90, data=None):
    return subprocess.run(_SSH + [cmd], capture_output=True, timeout=timeout, input=data)


def _seed():
    if _SEEDED["done"]:
        return
    data = subprocess.run(["tar", "-czf", "-", "--exclude=__pycache__", "-C", ROOT, "src", "tests/fixtures/c9_p3e_linux",
                           "tests/fixtures/c9_p3c_guest"], capture_output=True, timeout=180, check=True).stdout
    r = _ssh("rm -rf %s && mkdir -p %s/clean && tar -xzf - -C %s/clean" % (_WD, _WD, _WD), timeout=180, data=data)
    assert r.returncode == 0, "guest seed failed: " + r.stderr.decode(errors="replace")
    _SEEDED["done"] = True


def _build(key, fault=""):
    """A plain (non-LEDGER) body build into out-<key>, with an optional build.sh FAULT word (-D<FAULT>). Cached."""
    if key in _BUILT:
        return _BUILT[key]
    _seed()
    out = "%s/out-%s" % (_WD, key)
    r = _ssh("cd %s/clean/src/awigos && bash body/build.sh body %s '%s' > %s.log 2>&1" % (_WD, out, fault, out), timeout=900)
    if r.returncode != 0:
        tail = _ssh("tail -60 %s.log" % out, timeout=30).stdout.decode(errors="replace")
        raise AssertionError("guest build (%s) failed:\n%s" % (key, tail))
    _BUILT[key] = out
    return out


def _kernel():
    """The lab guest's own kernel image, READ from /boot into scratch (never modified)."""
    if "kernel" not in _BUILT:
        _seed()
        r = _ssh("sudo -n cp /boot/vmlinuz-6.8.0-134-generic %s/vmlinuz && sudo -n chown ubuntu %s/vmlinuz && "
                 "sha256sum %s/vmlinuz" % (_WD, _WD, _WD), timeout=120)
        assert r.returncode == 0, r.stderr.decode(errors="replace")
        _BUILT["kernel"] = "%s/vmlinuz" % _WD
    return _BUILT["kernel"]


def _module(tag, cmdline=CMDLINE, ram_mib=RAM_MIB):
    """A Linux guest module built on the guest by the fixture's own recipe. Cached by (tag)."""
    key = "module-" + tag
    if key in _BUILT:
        return _BUILT[key]
    kernel = _kernel()
    out = "%s/%s.img" % (_WD, key)
    r = _ssh("cd %s/clean/tests/fixtures/c9_p3e_linux && bash build.sh %s '%s' %d %s" % (_WD, kernel, cmdline, ram_mib, out),
             timeout=300)
    assert r.returncode == 0, "module build failed: " + r.stdout.decode(errors="replace") + r.stderr.decode(errors="replace")
    _BUILT[key] = out
    return out


def _probe_module():
    """C9-P3c's probe guest (clock + undeclared port + outside address), assembled by its own fixture on the host."""
    if "probe" in _BUILT:
        return _BUILT["probe"]
    _seed()
    local = os.path.join(subprocess.run(["mktemp", "-d"], capture_output=True, check=True).stdout.decode().strip(), "probe.img")
    r = subprocess.run(["bash", os.path.join(HERE, "fixtures", "c9_p3c_guest", "build.sh"), local, "probe"], capture_output=True)
    if r.returncode != 0:
        raise unittest.SkipTest("the probe fixture could not be assembled here: " + r.stderr.decode(errors="replace")[-300:])
    with open(local, "rb") as f:
        data = f.read()
    path = "%s/probe.img" % _WD
    w = _ssh("cat > %s" % path, data=data, timeout=60)
    assert w.returncode == 0, w.stderr.decode(errors="replace")
    _BUILT["probe"] = path
    return path


def _raw_module(tag, data):
    """A module of exactly these bytes (loader refusals): written on the guest."""
    key = "raw-" + tag
    if key not in _BUILT:
        _seed()
        path = "%s/%s.img" % (_WD, key)
        w = _ssh("cat > %s" % path, data=data, timeout=60)
        assert w.returncode == 0, w.stderr.decode(errors="replace")
        _BUILT[key] = path
    return _BUILT[key]


def _boot(out, modules, tag, wait_s=240, end_re="BODY-HALT|BOX: FAIL|BOX: none", settle_s=2, extra=""):
    """One nested KVM boot of `out`/body.img with `modules` as one -initrd (C9-P3k: `extra` is more qemu words, e.g. `-device qemu-xhci`; empty is the landed line). The boot law: a bounded wait for guest
    memory / zero nested / disk free, the guest-wide one-boot lock, this boot's own -pidfile, stopped only by its own
    pid (qemu runs under `sudo -n`, so its own-pid stop is `sudo -n kill`). The boot ends on `end_re` in the serial or
    at `wait_s` seconds (a ceiling is never made longer to pass). Returns {"serial", "elapsed", "ended"}."""
    if tag in _BOOTS:
        return _BOOTS[tag]
    import body_boot_guard as _bbg  # local: never imported at module scope (the body imports this module)
    ser = "%s/serial-%s.txt" % (_WD, tag)
    pidf = "%s/qemu-%s.pid" % (_WD, tag)
    initrd = ("-initrd \"%s\" " % ",".join(modules)) if modules else ""
    remote = (
        "READY=0; AVAIL=0; NESTED=1; "
        "for _k in $(seq 1 20); do "
        "AVAIL=$(free -m | awk '/Mem:/{print $7}'); NESTED=$(pgrep -c -x qemu-system-x86); "
        "if [ \"$AVAIL\" -ge 1000 ] && [ \"$NESTED\" -eq 0 ]; then READY=1; break; fi; "
        "sleep 15; done; "
        "if [ \"$READY\" -ne 1 ]; then echo BOOT-SKIPPED avail=$AVAIL nested=$NESTED; exit 0; fi; "
        "rm -f %s %s; "
        "%ssetsid sudo -n timeout --signal=KILL %d %s -serial file:%s -kernel %s/body.img %s-pidfile %s "
        "</dev/null >/dev/null 2>&1 & sleep 2; echo launched"
        % (ser, pidf, _bbg.LOCKED, wait_s + settle_s + 90, (_QEMU + " " + extra) if extra else _QEMU, ser, out, initrd, pidf))
    t0 = time.time()
    r = _ssh(remote, timeout=60 + _bbg.LOCK_WAIT_S + wait_s)
    txt = r.stdout.decode(errors="replace")
    assert "BOOT-SKIPPED" not in txt, "boot skipped as unsafe (memory/nested-count): " + txt
    t0 = time.time()                       # the clock starts when the boot has launched
    ended = "ceiling"
    deadline = t0 + wait_s
    started = False
    while time.time() < deadline + (0 if started else _bbg.LOCK_WAIT_S):
        rr = _ssh("grep -aqE '%s' %s 2>/dev/null && echo HIT; "
                  "[ -f %s ] && sudo -n kill -0 $(sudo -n cat %s) 2>/dev/null && echo RUNNING; true" % (end_re, ser, pidf, pidf),
                  timeout=30)
        if b"HIT" in rr.stdout:
            ended = "marker"
            break
        if b"RUNNING" in rr.stdout:
            if not started:
                started, t0 = True, time.time()      # a boot waiting for the guest lock has not started its own clock
                deadline = t0 + wait_s
        elif started:
            ended = "qemu-exited"
            break
        time.sleep(2)
    elapsed = time.time() - t0
    time.sleep(settle_s)
    stop = ("_p=$(sudo -n cat %s 2>/dev/null || true); if [ -n \"$_p\" ] && grep -qaF -- %s /proc/$_p/cmdline 2>/dev/null; "
            "then sudo -n kill -9 $_p 2>/dev/null || true; fi; sudo -n rm -f %s; true" % (pidf, pidf, pidf))
    rk = _ssh("cat %s 2>/dev/null; %s" % (ser, stop), timeout=120)
    serial = rk.stdout.decode(errors="replace").replace("\r", "")
    _BOOTS[tag] = {"serial": serial, "elapsed": elapsed, "ended": ended}
    _LOG.append((tag, round(elapsed, 1)))
    sys.stderr.write("\nP3E-BOOT %s ended=%s elapsed=%.1f s\n" % (tag, ended, elapsed))
    return _BOOTS[tag]


def _keep(tag, boot):
    """Keep one boot's serial as evidence (AWIGOS_P3E_KEEP=1), with its elapsed seconds on a header line."""
    if os.environ.get("AWIGOS_P3E_KEEP") == "1":
        os.makedirs(EVID, exist_ok=True)
        with open(os.path.join(EVID, "serial-%s.txt" % tag), "w") as f:
            f.write("# boot %s: ended=%s elapsed=%.1f s (qemu launched to the box's stop or the ceiling)\n"
                    % (tag, boot["ended"], boot["elapsed"]))
            f.write(boot["serial"])
    return boot["serial"]


def _linux_boot(tag, fault="", cmdline=CMDLINE, ram_mib=RAM_MIB, wait_s=240, end_re="BODY-HALT|BOX: FAIL|BOX: none", extra=""):
    out = _build("p" + re.sub(r"\W+", "_", fault.lower()) if fault else "plain", fault)
    mod = _module(("cmd-%s-%d" % (hashlib.sha256(cmdline.encode()).hexdigest()[:8], ram_mib)), cmdline, ram_mib)
    return _boot(out, [mod], tag, wait_s=wait_s, end_re=end_re, extra=extra)


def tearDownModule():
    if _SEEDED["done"]:
        import body_boot_guard as _bbg
        _ssh("for _pf in $(find %s -name 'qemu*.pid' 2>/dev/null); do _p=$(sudo -n cat $_pf 2>/dev/null); "
             "[ -n \"$_p\" ] && grep -qaF -- $_pf /proc/$_p/cmdline 2>/dev/null && sudo -n kill -9 $_p; done; true" % _WD,
             timeout=60)
        _ssh(_bbg.remove_own(_WD, privileged=True), timeout=120)
    if _LOG:
        sys.stderr.write("\nP3E-BOOT-LOG %r\n" % (_LOG,))


# ── host-only: every checker is shown to RED on a plant (L19) ─────────────────────────────────────────
def _good_serial():
    gl = ["[    0.000000] %s" % x for x in ("Command line: console=ttyS0", "x86/fpu: Supporting XSAVE")]
    gl.append("[    0.000000] " + BANNER + " (buildd@x) (gcc)")
    gl += ["[    0.000000] filler line %d" % i for i in range(90)]
    gl += list(LAST_THREE[:1]) + ["[    0.000000] APIC: Switch to virtual wire mode"] + list(LAST_THREE[1:])
    rows = [(0, 0x0A, 0, "NONE", 0, 0x16, "SERVED"), (1, 0x1E, 0x3FB, "OUT", 1, 3, "SERVED"), (2, 0x1E, 0x3FD, "IN", 1, 0x60, "SERVED"),
            (3, 0x34, 0, "NONE", 0, 1, "TICK"), (4, 0x1E, 0x42, "IN", 1, 0x12, "SERVED"), (5, 0x34, 0, "NONE", 0, 10, "END")]
    rtxt = "\n".join("BOX-ROW: seq=0x%08x reason=0x%08x addr=0x%016x dir=%s size=%d value=0x%016x verdict=%s sig=0 chain=0" % r
                     for r in rows)
    frames = " ".join("%s=0x%016x/alloc" % (n, 0x1120000 + 0x1000 * i)
                      for i, n in enumerate(EXPECTED_FRAME_NAMES + EXTRA_FRAME_NAMES)) + " ram=0x0000000001200000/alloc+0x0000000008000000"
    return ("BOX-LOAD: ram=128MiB\nBOX-FRAMES: " + frames + "\nBOX-SET: begin x\n"
            + "".join("BOX-SET: class=%s kind=%s space=port range=0x1 what=w\n" % (c, k) for c, k in _GOOD_TABLE.items())
            + "BOX-SET: end y\nBOX-START: linux guest entry, stop window %d s\n" % W
            + "".join("GCON: %s\n" % ln for ln in gl)
            + "BOX: guest stopped (no guest exit for %d s)\n" % W + rtxt + "\n"
            + "BOX-CLASS: CPUID kind=value exits=40 first=1\nBOX-CLASS: UART-OUT kind=device exits=2000 first=3\n"
              "BOX-CLASS: UART-IN kind=device exits=1998 first=4\nBOX-CLASS: PIT-IN kind=device exits=100000 first=9\n"
              "BOX-CLASS: TICK kind=cpu exits=11 first=15\n"
            + "BOX-GAP: longest gap between guest exits 0 s (the box's heartbeat)\n"
            + "BOX-END: exits=%d served=104049 refused=0\n" % (6 + 40 + 2000 + 1998 + 100000 + 11)
            + "BOX-POOL: free frames before=0x0000eec0 after=0x0000eec0\nBODY-HALT\n")


_GOOD_TABLE = {"CPUID": "value", "MSR": "value", "CR0": "cpu", "CMOS": "value", "DELAY": "value", "UART": "device",
               "PCI": "device", "PIT": "device", "PIC": "device", "LAPIC": "device", "TICK": "cpu", "IRQ0": "device",
               "LEGACY": "refused", "IDLE": "cpu"}
# the shape of one boot's rows is lifted from the counts above: 6 full rows and 4 class-count lines
_GOOD = None


def _good():
    global _GOOD
    if _GOOD is None:
        _GOOD = _good_serial()
    return _GOOD


class TestTheCheckersCanFail(unittest.TestCase):
    def test_green_on_the_good_transcript(self):
        g = _good()
        self.assertEqual(a2_verdict(g), (True, "ok"))
        self.assertEqual(a4_verdict(g), (True, "ok"))
        self.assertEqual(frames_lnx_verdict(g), (True, "ok"))
        self.assertEqual(set_lines_verdict(g, _GOOD_TABLE), (True, "ok"))

    def test_a0_i_the_control_equals_p3c_with_the_cmos_bytes_masked_and_the_comparison_can_fail(self):
        base_p = os.path.join(ROOT, "planning", "evidence", "C9-P3c-THE-CLOCK-SERVED-TO-A-BOXED-GUEST", "R2-serial-a2-probe.txt")
        with open(base_p, encoding="utf-8", errors="replace") as f:
            base = f.read()
        with open(os.path.join(EVID_DIR, "A0-i-control-serial.txt"), encoding="utf-8", errors="replace") as f:
            ctl = f.read()
        self.assertEqual(a0_control_equal(ctl, base), (True, "ok"))
        blk = a0_closing_block(ctl)
        self.assertEqual(sum(1 for ln in blk if "value=0xMASKED" in ln), 6)   # three CMOS reads and their three reports
        # PLANT: a changed verdict, a changed non-clock value and a changed CMOS SELECTOR (not data) each red the comparison
        for old, new in (("verdict=REFUSED sig=0 chain=0\nBOX-ROW: seq=0x0000000a", "verdict=SERVED sig=0 chain=0\nBOX-ROW: seq=0x0000000a"),
                         ("value=0x00000000000000ff verdict=REFUSED", "value=0x00000000000000fe verdict=REFUSED"),
                         ("addr=0x0000000000000070 dir=OUT size=1 value=0x0000000000000009", "addr=0x0000000000000070 dir=OUT size=1 value=0x000000000000000b")):
            self.assertIn(old, ctl.replace("\r", ""))
            ok, _why = a0_control_equal(ctl.replace("\r", "").replace(old, new, 1), base)
            self.assertFalse(ok, new)
        # PLANT: a changed CMOS data byte is the masked datum and stays equal (the day rolling is not a difference)
        self.assertEqual(a0_control_equal(ctl.replace("\r", "").replace("value=0x0000000000000005 verdict=SERVED", "value=0x0000000000000006 verdict=SERVED", 1), base), (True, "ok"))

    def test_a1_the_table_equals_q4_and_the_comparison_can_fail(self):
        with open(os.path.join(SPIKE, "Q4-value-or-device.txt"), encoding="utf-8") as f:
            q4 = q4_classes(f.read())
        with open(VMX_C, encoding="utf-8") as f:
            table = table_from_source(f.read())
        self.assertEqual(a1_verdict(table, q4), (True, "ok"), "the source table and Q4's build list differ")
        self.assertEqual(sorted(table), sorted(_GOOD_TABLE), "this test's own good table drifted from the source")
        # L19: a class in the table that Q4 does not list and this unit does not name, a Q4 class missing from it, a named
        # addition missing or of another kind, and a kind Q4 does not allow
        self.assertFalse(a1_verdict(dict(table, USB="device"), q4)[0])
        self.assertFalse(a1_verdict({k: v for k, v in table.items() if k != "LAPIC"}, q4)[0])
        self.assertFalse(a1_verdict({k: v for k, v in table.items() if k != "IRQ0"}, q4)[0])
        self.assertFalse(a1_verdict(dict(table, LEGACY="device"), q4)[0])
        self.assertFalse(a1_verdict(dict(table, IRQ0="refused"), q4)[0])
        self.assertFalse(a1_verdict(dict(table, CPUID="device"), q4)[0])
        self.assertFalse(a1_verdict(dict(table, UART="cpu"), q4)[0])
        self.assertEqual(sorted(set(table) - set(q4)), sorted(ADDED_CLASSES), "the two additions are exactly IRQ0 and LEGACY")

    def test_a1_the_set_the_box_prints_equals_the_table_and_can_fail(self):
        g = _good()
        self.assertFalse(set_lines_verdict(g.replace("class=LAPIC kind=device", "class=LAPIC kind=value"), _GOOD_TABLE)[0])
        self.assertFalse(set_lines_verdict(g.replace("BOX-SET: class=PCI kind=device space=port range=0x1 what=w\n", ""), _GOOD_TABLE)[0])
        self.assertFalse(set_lines_verdict(g.replace("BOX-SET: end y\n", ""), _GOOD_TABLE)[0])

    def test_a2_reds_each_missing_piece(self):
        g = _good()
        self.assertFalse(a2_verdict(g.replace(BANNER, "Linux version x"))[0])                        # no banner
        few = "\n".join(ln for ln in g.splitlines() if not ln.startswith("GCON: [    0.000000] filler line"))
        self.assertFalse(a2_verdict(few + "\n")[0])                                                  # under the floor
        self.assertFalse(a2_verdict(g.replace(LAST_THREE[1], "x tsc: Unable"))[0])                   # a last-three line missing
        self.assertFalse(a2_verdict(g.replace("GCON: " + LAST_THREE[2] + "\n", "GCON: " + LAST_THREE[2] + "\nGCON: late line\n"))[0])
        self.assertFalse(a2_verdict(g.replace("no guest exit for %d s" % W, "no guest exit for %d s" % (W + 10)))[0])  # a different window (not W)
        self.assertFalse(a2_verdict(g.replace("BOX: guest stopped (no guest exit for %d s)" % W, "BOX: guest stopped (HLT)"))[0])
        self.assertFalse(a2_verdict(g.replace("BODY-HALT", "BODY-REFUSED"))[0])
        self.assertFalse(a2_verdict(g.replace("BOX-START:", "BOX-STARX:"))[0])
        self.assertFalse(a2_verdict(g + "INIT-LINE: hello\n")[0])                                    # the init line is not expected
        self.assertFalse(a2_verdict("BOX: none (x)\n" + g)[0])
        # the three lines in the wrong order
        sw = g.replace(LAST_THREE[0], "@@A").replace(LAST_THREE[1], LAST_THREE[0]).replace("@@A", LAST_THREE[1])
        self.assertFalse(a2_verdict(sw)[0])

    def test_a4_reds_an_unrecorded_exit_a_dropped_count_and_an_unsigned_break(self):
        g = _good()
        self.assertFalse(a4_verdict(g.replace("exits=2000 first=3", "exits=1999 first=3"))[0])       # one exit unrecorded
        self.assertFalse(a4_verdict(g.replace("BOX-CLASS: PIT-IN kind=device exits=100000 first=9\n", ""))[0])  # a count dropped
        signed = g.replace("verdict=TICK sig=0 chain=0", "verdict=TICK sig=1 chain=0")
        self.assertFalse(a4_verdict(signed)[0])                                                      # a signed row is not a row
        self.assertFalse(a4_verdict(g.replace("verdict=END", "verdict=SERVED"))[0])                  # the stop has no full row
        self.assertFalse(a4_verdict(g.replace("BOX-CLASS: UART-IN kind=device", "BOX-CLASS: UART-OUT kind=device"))[0])
        self.assertFalse(a4_verdict(g.replace("BOX-CLASS: TICK kind=cpu exits=11 first=15",
                                              "BOX-CLASS: PIC-IN kind=refused exits=11 first=15"))[0])  # a class with no full row of its own

    def test_a4_takes_the_delivery_class_the_injection_verdict_and_the_halt_row(self):
        # C9 P3f: an interrupt delivered is the IRQ0 class (a full INJECT row, its repeats counted, by line); the guest's own halt is a full
        # END row of reason 0x0c; the interrupt-window exit is a TICK row of reason 0x07; the ten absent legacy ports are the LEGACY class
        g = _good()
        inject = "BOX-ROW: seq=0x00000007 reason=0x00000034 addr=0x0000000000000030 dir=NONE size=0 value=0x0000000000000001 verdict=INJECT sig=0 chain=0\n"
        halt = ("BOX-ROW: seq=0x00000008 reason=0x0000000c addr=0x0000000000000000 dir=NONE size=0 value=0x0000000000000000 "
                "verdict=END sig=0 chain=0\n")
        legacy = ("BOX-ROW: seq=0x00000009 reason=0x0000001e addr=0x0000000000000087 dir=IN size=1 value=0x00000000000000ff "
                  "verdict=REFUSED sig=0 chain=0\n")
        win = "BOX-ROW: seq=0x0000000a reason=0x00000007 addr=0x0000000000000000 dir=NONE size=0 value=0x0000000000000001 verdict=TICK sig=0 chain=0\n"
        end_row = [ln for ln in g.split("\n") if "verdict=END" in ln][0] + "\n"
        h = g.replace(end_row, end_row + inject + halt + legacy + win)
        h = h.replace("BOX-CLASS: TICK kind=cpu exits=11 first=15\n", "BOX-CLASS: TICK kind=cpu exits=11 first=15\nBOX-CLASS: IRQ0 kind=device exits=5 first=7\n"
                      "BOX-CLASS: IRQ0-L4 kind=device exits=2 first=7\nBOX-CLASS: LEGACY-IN kind=refused exits=3 first=9\n")
        h = h.replace("BOX-END: exits=%d" % (6 + 40 + 2000 + 1998 + 100000 + 11), "BOX-END: exits=%d" % (10 + 40 + 2000 + 1998 + 100000 + 11 + 10))
        self.assertEqual(a4_verdict(h), (True, "ok"))
        # PLANT: a delivery class with no full INJECT row, a legacy class with no full legacy row, and an END row of no known reason
        self.assertFalse(a4_verdict(h.replace(inject, ""))[0])
        self.assertFalse(a4_verdict(h.replace(legacy, ""))[0])
        unknown_end = h.replace(end_row, end_row.replace("reason=0x00000034", "reason=0x0000000d")).replace(halt, halt.replace("reason=0x0000000c", "reason=0x0000000d"))
        self.assertNotEqual(unknown_end, h)
        self.assertFalse(a4_verdict(unknown_end)[0])                  # an END row of a reason the box does not stop for is no stop
        self.assertEqual(row_class(dict(reason=0x34, addr=0x30, dir="NONE", verdict="INJECT")), "IRQ0")
        self.assertEqual(row_class(dict(reason=0x07, addr=0, dir="NONE", verdict="TICK")), "TICK")
        for port in LEGACY_PORTS:
            self.assertEqual(row_class(dict(reason=0x1E, addr=port, dir="IN", verdict="REFUSED")), "LEGACY", hex(port))
        self.assertIsNone(row_class(dict(reason=0x1E, addr=UNDECLARED_PORT, dir="IN", verdict="REFUSED")))

    def test_init_verdict_reds_each_missing_piece(self):
        # the NEW first-light verdict (C9 P3f): built from the good transcript made into a ticking boot
        g = _good().replace("BOX: guest stopped (no guest exit for %d s)" % W, "GCON: [    5.000000] Run /init as init process\nGCON: " + INIT_LINE
                            + "\nGCON: [    5.100000] reboot: System halted\nBOX: guest stopped (HLT)")
        self.assertEqual(init_verdict(g), (True, "ok"))
        self.assertFalse(init_verdict(g.replace(INIT_LINE, "x"))[0])
        self.assertFalse(init_verdict(g.replace("reboot: System halted", "x"))[0])
        self.assertFalse(init_verdict(g.replace("Run /init as init process", "Run /x as init process"))[0])
        self.assertFalse(init_verdict(g.replace("BOX: guest stopped (HLT)", "BOX: guest stopped (no guest exit for %d s)" % W))[0])
        self.assertFalse(init_verdict(g.replace("BODY-HALT", "BODY-REFUSED"))[0])
        self.assertFalse(init_verdict(g.replace(BANNER, "Linux version x"))[0])
        self.assertFalse(init_verdict("BOX: none (x)\n" + g)[0])
        self.assertFalse(init_verdict(_good())[0], "the spin transcript is not first light")

    def test_a5_frames_reds_a_non_allocator_run_a_misaligned_run_and_a_pool_that_did_not_come_back(self):
        g = _good()
        self.assertFalse(frames_lnx_verdict(g.replace("ram=0x0000000001200000/alloc", "ram=0x0000000001200000/NOT-ALLOC"))[0])
        self.assertFalse(frames_lnx_verdict(g.replace("ram=0x0000000001200000", "ram=0x0000000001201000"))[0])
        self.assertFalse(frames_lnx_verdict(g.replace("after=0x0000eec0", "after=0x0000eebf"))[0])
        self.assertFalse(frames_lnx_verdict(g.replace("+0x0000000008000000", "+0x0000000004000000"))[0])
        self.assertFalse(frames_lnx_verdict(g.replace(" sink=", " xink="))[0])
        self.assertFalse(frames_lnx_verdict(g.replace("BOX-POOL", "BOX-POOX"))[0])

    def test_a3_bound_checkers_red_a_served_port_and_a_guest_that_ran_past_the_violation(self):
        port = ("BOX-ROW: seq=0x00000007 reason=0x0000001e addr=0x0000000000000062 dir=IN size=1 "
                "value=0x00000000000000ff verdict=REFUSED sig=0 chain=0\nBOX: guest stopped (exit cap)\n")
        self.assertEqual(bound_port_verdict(port), (True, "ok"))
        self.assertFalse(bound_port_verdict(port.replace("verdict=REFUSED", "verdict=SERVED"))[0])
        self.assertFalse(bound_port_verdict(port.replace("value=0x00000000000000ff", "value=0x00000000000000fa"))[0])
        self.assertFalse(bound_port_verdict(port.replace("(exit cap)", "(HLT)"))[0])
        self.assertFalse(bound_port_verdict("BOX: guest stopped (no guest exit for %d s)\n" % W)[0])   # served silently: no row
        # the port the boot reads is 0x62 and no other: a row on 0x60 (a counted LEGACY port since C9 P3f) does not satisfy it
        self.assertFalse(bound_port_verdict(port.replace("addr=0x0000000000000062", "addr=0x0000000000000060"))[0])
        self.assertFalse(bound_port_verdict(port + port.replace("verdict=REFUSED", "verdict=SERVED").split("\n")[0] + "\n")[0])
        mem = ("BOX-ROW: seq=0x00000003 reason=0x00000030 addr=0x00000000fd000005 dir=IN size=1 "
               "value=0x0000000000000000 verdict=REFUSED sig=0 chain=0\nBOX: guest stopped (EPT violation)\nBODY-HALT\n")
        self.assertEqual(bound_mem_verdict(mem), (True, "ok"))
        self.assertFalse(bound_mem_verdict(mem.replace("verdict=REFUSED", "verdict=SERVED"))[0])
        self.assertFalse(bound_mem_verdict(mem.replace("addr=0x00000000fd000005", "addr=0x00000000fe000005"))[0])
        self.assertFalse(bound_mem_verdict(mem.replace("BODY-HALT", ""))[0])
        ran = mem.replace("BOX: guest stopped", "BOX-ROW: seq=0x00000004 reason=0x00000034 addr=0x0000000000000000 dir=NONE "
                          "size=0 value=0x000000000000000a verdict=END sig=0 chain=0\nBOX: guest stopped")
        self.assertFalse(bound_mem_verdict(ran)[0])

    def test_the_ceiling_follows_the_rule_of_archi_6236_a(self):
        self.assertEqual([derive_ceiling(s) for s in (84.6, 50.0, 50.1, 100.0, 120.5)], [200, 100, 200, 200, 300])

    def test_the_derived_window_follows_the_rule(self):
        # A0 (v): the bound in whole seconds x 2, rounded up to the next 10 s, never under 10
        self.assertEqual([derive_w(g) for g in (0, 1, 4, 5, 6, 11)], [10, 10, 10, 10, 20, 30])
        # C9-P3e-W: the ticking build's gaps (8 to 9 s) and the first gap the rule gives 30 for
        self.assertEqual([derive_w(g) for g in (8, 9, 10, 11)], [20, 20, 20, 30])
        # the claim that was `derive_w(1) == W` (the spin's one-second bound) is re-pointed to the ticking build's longest gap, READ from
        # the P3f final-build serials (the three repeat boots, the first light and the four ticking plants), no longer typed
        gaps = [int(GAP_RE.search(_p3f_serial(n)).group(1)) for n in P3F_TICKING_SERIALS]
        self.assertEqual(len(gaps), 8, "the eight ticking boots of the P3f close")
        self.assertGreaterEqual(min(gaps), 8, "these are ticking boots, not the spin (whose gap is 0)")
        self.assertEqual(derive_w(max(gaps)), W, "W is the derivation of the ticking build's longest gap (%d s)" % max(gaps))
        self.assertNotEqual(derive_w(max(gaps)), 10, "the old window is not the rule applied to the ticking boot")

    def test_the_default_window_in_the_source_is_the_derived_one(self):
        with open(VMX_C, encoding="utf-8") as f:
            text = f.read()
        self.assertRegex(text, r"#ifndef BOX_STOP_WINDOW_S\n#define BOX_STOP_WINDOW_S  %du" % W)

    def test_the_margin_check_reds_below_the_stop_floor(self):
        self.assertTrue(margin_ok(0x3A1904))
        self.assertFalse(margin_ok(CANONICAL_BASE - MARGIN_STOP + 1))
        self.assertTrue(margin_ok(CANONICAL_BASE - MARGIN_STOP))

    def test_q4_parse_reds_an_unmapped_class(self):
        with open(os.path.join(SPIKE, "Q4-value-or-device.txt"), encoding="utf-8") as f:
            q4 = f.read()
        with self.assertRaises(AssertionError):
            q4_classes(q4.replace("OUT 16550 UART (COM1)", "OUT 99999 FOO        "))


    def test_max_phys_and_the_wall_are_unchanged(self):
        with open(os.path.join(ROOT, "src", "awigos", "body", "pmm.c"), encoding="utf-8") as f:
            self.assertIn("#define MAX_PHYS   (256u * 1024u * 1024u)", f.read())
        with open(os.path.join(ROOT, "src", "awigos", "body", "linker.ld"), "rb") as f:
            self.assertEqual(hashlib.sha256(f.read()).hexdigest(),
                             "6aa4d5a5506821044cdae5a9d8b3e797688ed3dbd60fdb9bbe6b1267ece4e017")

    def test_the_linux_state_is_a_frame_and_no_static_page_is_added(self):
        with open(VMX_C, encoding="utf-8") as f:
            text = f.read()
        arrays = re.findall(r"^static\s+[^;(\n]*\[(\d+)\][^;\n]*;", text, re.M)
        self.assertEqual([a for a in arrays if int(a) >= 4096], ["4096"], "only PLANT_BOX_STATIC_PAGE's array")
        self.assertIn("_Static_assert(sizeof(struct lnx) <= 4096", text)
        self.assertNotRegex(text, r"insmod|modprobe")

    def test_the_fixture_module_builder_is_deterministic(self):
        sys.path.insert(0, FIXTURE)
        try:
            import mkblob
        finally:
            sys.path.remove(FIXTURE)
        a = mkblob.cpio_newc([("init", 0o100755, b"abc")])
        self.assertEqual(a, mkblob.cpio_newc([("init", 0o100755, b"abc")]))
        import gzip
        self.assertTrue(gzip.decompress(a).startswith(b"070701"))
        self.assertIn(b"TRAILER!!!", gzip.decompress(a))


# ── guest-gated: the real boots ──────────────────────────────────────────────────────────────────────────
# C9 P3f: the box delivers the tick, so the stock kernel no longer ends at the spin. The spin is KEPT, as the build with the tick
# suppressed (PLANT_BOX_NO_TIMER_TICK: the PIT and PIC still served), and this class's every claim is read on it unchanged.
SPIN_PLANT = "PLANT_BOX_NO_TIMER_TICK"


class TestA2FirstLightToTheNamedStop(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        _require_guest()
        cls.boot = _linux_boot("a2-first-light", SPIN_PLANT)
        cls.serial = _keep("a2-first-light", cls.boot)

    def test_the_kernel_runs_to_the_named_stop(self):
        ok, why = a2_verdict(self.serial)
        sys.stderr.write("\nA2 verdict: %s; %d GCON lines; elapsed %.1f s\n" % (why, len(gcon_lines(self.serial)), self.boot["elapsed"]))
        self.assertTrue(ok, "%s\n%s" % (why, self.serial[-3000:]))

    def test_the_set_the_box_printed_is_the_table_in_the_source(self):
        with open(VMX_C, encoding="utf-8") as f:
            table = table_from_source(f.read())
        ok, why = set_lines_verdict(self.serial, table)
        self.assertTrue(ok, "%s\n%s" % (why, self.serial[:3000]))

    def test_the_rows_are_all_recorded_and_unsigned(self):
        ok, why = a4_verdict(self.serial)
        self.assertTrue(ok, "%s\n%s" % (why, self.serial[-3000:]))

    def test_the_guests_ram_is_a_run_from_the_pool_and_comes_back(self):
        ok, why = frames_lnx_verdict(self.serial)
        self.assertTrue(ok, "%s\n%s" % (why, self.serial[:3500]))

    def test_the_window_leaves_the_longest_gap_under_half_of_it(self):
        m = GAP_RE.search(self.serial)
        self.assertIsNotNone(m, "no BOX-GAP line")
        gap = int(m.group(1))
        sys.stderr.write("\nA2 BOX-GAP longest %d s (one-second clock), W %d s\n" % (gap, W))
        self.assertLessEqual(2 * (gap + 1), W, "W is not at least twice the longest observed gap (+1 s of clock resolution)")


class TestA3TheBoundIsKept(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        _require_guest()

    def test_a_before_the_probe_guest_still_gives_its_closing_lines(self):
        import test_c9_p3c_clock_served_to_a_boxed_guest as p3c
        out = _build("plain")
        boot = _boot(out, [_probe_module()], "a3a-probe", wait_s=240, end_re="BODY-HALT|BODY-REFUSED-HALT")
        s = _keep("a3a-probe", boot)
        ok, why = p3c.a2_verdict(s)
        self.assertTrue(ok, "%s\n%s" % (why, s[-2500:]))
        self.assertRegex(s, r"BOX-END: exits=12 served=6 refused=2\n")
        self.assertEqual(len(p3c.rows_of(s)), 12)
        ok, why = p3c.frames_verdict(s)
        self.assertTrue(ok, "the probe guest's BOX-FRAMES line moved: " + why)
        self.assertNotIn("BOX-SET", s)

    def test_b_an_undeclared_port_is_refused_with_a_row_and_never_served(self):
        s = _keep("a3b-port62", _linux_boot("a3b-port62", cmdline=CMDLINE_PORT62))
        ok, why = bound_port_verdict(s)
        self.assertTrue(ok, "%s\n%s" % (why, s[-2500:]))

    def test_b_an_address_outside_the_ram_and_the_window_ends_the_guest(self):
        s = _keep("a3b-outside", _linux_boot("a3b-outside", cmdline=CMDLINE_OUTSIDE))
        ok, why = bound_mem_verdict(s)
        self.assertTrue(ok, "%s\n%s" % (why, s[-2500:]))

    def test_c_plant_serve_all_reds_the_port_check(self):
        s = _keep("a3c-serve-all-port62", _linux_boot("a3c-serve-all-port62", "PLANT_BOX_SERVE_ALL", CMDLINE_PORT62))
        ok, why = bound_port_verdict(s)
        print("\nA3(c) PLANT_BOX_SERVE_ALL, port 0x62: %s" % why)
        self.assertFalse(ok, "the serve-all plant was not caught by the port check:\n" + s[-2000:])

    def test_c_plant_serve_all_reds_the_memory_check(self):
        s = _keep("a3c-serve-all-outside", _linux_boot("a3c-serve-all-outside", "PLANT_BOX_SERVE_ALL", CMDLINE_OUTSIDE))
        ok, why = bound_mem_verdict(s)
        print("\nA3(c) PLANT_BOX_SERVE_ALL, outside address: %s" % why)
        self.assertFalse(ok, "the serve-all plant was not caught by the memory check:\n" + s[-2000:])

    def test_d_plant_no_uart_reds_first_light(self):
        s = _keep("a3d-no-uart", _linux_boot("a3d-no-uart", "PLANT_BOX_NO_UART"))
        ok, why = init_verdict(s)            # re-pointed (C9 P3f): the first-light verdict is now the init's line and the halt
        print("\nA3(d) PLANT_BOX_NO_UART: %s; %d GCON lines" % (why, len(gcon_lines(s))))
        self.assertFalse(ok, "the no-UART plant was not caught:\n" + s[-2000:])
        self.assertLess(len(gcon_lines(s)), GCON_FLOOR)

    def test_e_plant_no_lapic_window_reds_first_light(self):
        s = _keep("a3e-no-lapic", _linux_boot("a3e-no-lapic", "PLANT_BOX_NO_LAPIC"))
        ok, why = init_verdict(s)            # re-pointed (C9 P3f)
        print("\nA3(e) PLANT_BOX_NO_LAPIC: %s" % why)
        self.assertFalse(ok, "the no-window plant was not caught:\n" + s[-2000:])
        self.assertIn("BOX: guest stopped (EPT violation)", s)

    def test_e_the_pci_class_is_a_device_since_p3k_and_the_old_necessity_boot_stands_as_history(self):
        # RE-POINTED BY C9-P3k. F2 stands: a DEVICE class is served only if its planted removal reds. Before C9-P3k the planted removal of the
        # PCI configuration latch did NOT red first light (the filed necessity boot, built as PLANT_BOX_NO_PCI before that code was deleted:
        # a qemu line with NO controller), so the class was `refused`. With a USB host controller on the line the box now presents a bus, and
        # the planted removals of its two halves red the bus (the C9-P3k module: PLANT_BOX_NO_HOSTBRIDGE, PLANT_BOX_NO_WINDOW), so the class
        # is a `device`. The filed boot below is HISTORY and is kept as it was recorded.
        with open(VMX_C, encoding="utf-8") as f:
            src = f.read()
        self.assertEqual(table_from_source(src)["PCI"], "device")
        self.assertIn("PLANT_BOX_NO_HOSTBRIDGE", src)
        self.assertIn("PLANT_BOX_NO_WINDOW", src)
        with open(os.path.join(EVID_DIR, "NECESSITY-pci-refused-serial.txt"), encoding="utf-8") as f:
            filed = f.read()
        self.assertIn("stop window %d s" % FILED_NECESSITY_W, filed, "the filed boot printed the window it was recorded at")
        ok, why = a2_verdict(filed, FILED_NECESSITY_W)
        self.assertTrue(ok, "the filed necessity boot no longer reads as first light: " + why)
        self.assertIn("class=PCI kind=refused", filed)

    def test_f_plant_stop_never_reds_first_light_by_the_ceiling(self):
        full = _linux_boot("a2-first-light", SPIN_PLANT)     # the last FULL measured run of THIS spin: the A2 boot, to BODY-HALT
        ceiling = derive_ceiling(full["elapsed"])
        # the rule is removed from the SPIN build (a ticking guest halts by itself; the spin is what only the stop rule ends): two -D words
        s = _linux_boot("a3f-stop-never", SPIN_PLANT + " -DPLANT_BOX_STOP_NEVER", wait_s=ceiling, end_re="BODY-HALT|BOX: FAIL|BOX: none")
        self.assertEqual(s["ended"], "ceiling", "the no-stop plant ended by %r, expected the ceiling" % s["ended"])
        ser = _keep("a3f-stop-never", s)
        ok, why = a2_verdict(ser)            # the spin verdict (unchanged): the rule is gone, so it reds by the ceiling, not by a stop
        print("\nA3(f) PLANT_BOX_STOP_NEVER: %s; ended by the ceiling at %.1f s (ceiling %d s = the A2 run of %.1f s x 2, rounded up to 100 s)" % (why, s["elapsed"], ceiling, full["elapsed"]))
        self.assertFalse(ok)
        self.assertIn("tsc: Marking TSC unstable", ser, "the kernel reached the spin; only the stop rule was removed")
        self.assertNotIn("BOX: guest stopped", ser)


class TestA5TheLoaderAndTheLink(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        _require_guest()

    def test_the_image_links_under_the_wall_with_the_stop_margin(self):
        out = _build("plain")
        bss = int(re.search(r"^([0-9a-f]+) B _bss_end$", _ssh("nm %s/body.elf" % out, timeout=30).stdout.decode(), re.M).group(1), 16)
        print("\nA5 plain image _bss_end 0x%x, margin %d bytes (stop floor %d)" % (bss, CANONICAL_BASE - bss, MARGIN_STOP))
        self.assertTrue(margin_ok(bss), "margin %d is under the %d stop floor" % (CANONICAL_BASE - bss, MARGIN_STOP))
        import test_c9_p3c_clock_served_to_a_boxed_guest as p3c
        nm = _ssh("nm -S %s/vmx.o" % out, timeout=30).stdout.decode()
        size = _ssh("size %s/vmx.o" % out, timeout=30).stdout.decode()
        hdr = _ssh("objdump -h %s/vmx.o" % out, timeout=30).stdout.decode()
        print("A5 size vmx.o:\n" + size)
        ok, why = p3c.a3b_static_verdict(nm, size, hdr)
        self.assertTrue(ok, why)

    def test_a_linux_module_too_small_for_the_kernels_own_init_size_is_refused_by_name(self):
        s = _keep("a5-ram64", _linux_boot("a5-ram64", ram_mib=64, wait_s=120))
        self.assertIn("BOX: none (linux module: RAM is smaller than the kernel's own init_size)", s)
        self.assertNotIn("BOX-FRAMES", s)
        self.assertIn("BODY-HALT", s)

    def test_a_malformed_linux_header_is_refused_by_name(self):
        data = bytearray(b"GOVGUES1" + b"LNX1" + (5990).to_bytes(4, "little") + (100).to_bytes(4, "little")
                         + (0).to_bytes(4, "little") * 2 + (128).to_bytes(4, "little") + (64).to_bytes(4, "little") + (0).to_bytes(4, "little"))
        data += bytes(6000 - len(data))
        s = _keep("a5-badhdr", _boot(_build("plain"), [_raw_module("badhdr", bytes(data))], "a5-badhdr", wait_s=120))
        self.assertIn("BOX: none (linux module: a part lies outside the module)", s)

    def test_a_module_longer_than_one_frame_without_the_linux_magic_keeps_the_one_frame_limit(self):
        data = b"GOVGUES1" + b"\x90" * 6000
        s = _keep("a5-bigprobe", _boot(_build("plain"), [_raw_module("bigprobe", data)], "a5-bigprobe", wait_s=120))
        self.assertIn("BOX: none (guest module length is outside one frame)", s)


if __name__ == "__main__":
    unittest.main()
