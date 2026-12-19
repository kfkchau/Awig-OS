# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: test · OS-architecture and hardware
# virtualisation vocabulary as in the Qubes/Xen/seL4 literature (a hardware-virtualised stock Linux guest under a
# freestanding body, the PCI configuration mechanism #1 ports the guest uses to find devices, a host bridge, a shadow header
# for one real function whose writes never reach the device, a second-level page-table leaf that maps one device register
# window into the guest as uncacheable). NON-GOAL: no offensive capability. Built and booted in the lab guest's nested qemu
# only, never on real hardware, never a host kernel load; the controller is the lab's EMULATED one. The planted differences
# are REAL alternate compiled builds (-DPLANT_BOX_*) and, for the source check, a planted line of text. Validated by building
# and reading a real booted body (governance-work-method). Full declaration: SCOPE-STATEMENT.md.
"""C9-P3k-THE-BOX-PRESENTS-THE-ONE-CONTROLLER-ON-A-PC-SHAPED-BUS-AND-MAPS-ITS-WINDOW
(planning/exec/C9-P3k-THE-BOX-PRESENTS-THE-ONE-CONTROLLER-ON-A-PC-SHAPED-BUS-AND-MAPS-ITS-WINDOW.md, plan sha256
d34c8c45b3ff33c43827df4376d006f18460bc800f6816dfcbe7bfc29dadf527; archi :6723, mtr :6726).

  A1  THE BUS AND THE WINDOW ON THE PRODUCT BUILD. A boot with the controller on the line (`-device qemu-xhci`): the kernel prints
      `PCI: Using configuration type 1 for base access`, a host bridge at 00:00.0 and the controller at its real slot (ids and classes
      equal to the box's own BOX-PCI line, which read them from the real configuration space), keeps BAR0 where it was (the kernel's
      BAR line equals BOX-PCI-WINDOW's address and derived size), takes ZERO refused rows at port 0xc000 and above, leaves the
      undeclared-port list EMPTY, reaches the init's line and the box's own end; the end report's register dump shows the kernel's own
      hand-over left the controller halted (USBCMD low bit clear, USBSTS halted) with the REAL device's command and BAR0 unchanged;
      no exit in the window range.
  A2  NOTHING REACHES THE REAL DEVICE, AND THE LANDED SHAPES STAND. A source check over the marked regions: the only port write is the
      0xCF8 address latch of the box's own reads and no write to 0xCFC-0xCFF exists (a planted write reds the check); a boot with NO
      controller reads as the A0 control (the landed shape): no BOX-PCI line, the same set (the PCI class's kind aside), the same
      classes, the same stop, the PCI exits refused with the landed verdict. The P3e and P3f modules run whole beside this one.
  A3  THE CHECKS CAN FAIL. PLANT_BOX_NO_HOSTBRIDGE reds A1 by the kernel's fall to the mechanism-#2 ports (refused rows at 0xc000 and
      above); PLANT_BOX_NO_WINDOW reds A1 by an exit in the window range that ends the guest at the first touch; each beside the green
      A1 control.
  A4  THE LINK, THE COUNTS: no new src file (34 in src/awigos/body), ATTESTED_MEMBERS 93; the image links with the stop margin (printed by the
      P3e module's image test; the figures before and after are filed in the evidence folder).

THE CEILINGS (the kind clause): the controller-present boots are a NEW kind. Its first boot (A1) is the WATCHED RUN under a PROVISIONAL
ceiling (WATCHED_PROVISIONAL_S, LABELLED an estimate: 3 x C9-P3h2 Q2 elapsed, 101.80 s). Its measured elapsed x 2, next 100 s derives
the ceiling for every repeat (DERIVED_CEILING_S, filed in A0-census.txt / A1-A4-outputs.txt). The no-controller boot keeps the landed
modules' 270 s.

The pure parts (the pure integer span of the box's PCI code, compiled by the host's compiler and driven; the source checks; the
transcript checkers on the unit's kept real serials) run on the host; the boots are guest-gated and skip when the pinned guest is not
reachable over SSH, including under the host per-module sweep's `nossh` shim and AWIGOS_GUEST_BLOCKED=1. The boot driver is a copy of the
P3e module's own (its own work folder), one nested boot at a time under the shared guard (body_boot_guard).

Usage (guest-driven, from the repo root):
    PYTHONPATH=src:tests python3 -m unittest tests.test_c9_p3k_the_box_presents_the_controller -v
    (AWIGOS_P3K_KEEP=1 keeps every boot's serial as evidence S-<tag>.txt)
"""
import importlib.util
import os
import re
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, os.pardir))
if HERE not in sys.path:
    sys.path.append(HERE)

import test_c9_p3e_a_linux_kernel_runs_in_the_box as p3e  # noqa: E402  the driver (a separate copy is loaded below), the row/class readers
import test_c9_p3f_the_box_delivers_a_timer_tick as p3f  # noqa: E402  strip_comments, refused_reconcile

EVID_DIR = os.path.join(ROOT, "planning", "evidence", "C9-P3k-THE-BOX-PRESENTS-THE-ONE-CONTROLLER-ON-A-PC-SHAPED-BUS-AND-MAPS-ITS-WINDOW")
EVID = os.environ.get("AWIGOS_P3K_EVID") or EVID_DIR
VMX_C = os.path.join(ROOT, "src", "awigos", "body", "vmx.c")
BODY_DIR = os.path.join(ROOT, "src", "awigos", "body")

STICK = "/tmp/p3k-linux/stick.img"     # a 1 MiB read-only zero image in the driver's own work folder (made in _boot)
# the controller on the lab's line (the lab's own EMULATED device) WITH a read-only stick on it, as the walks' Q2 shape: SeaBIOS starts a
# USB controller only to look for a boot device, so a controller alone is never RUNNING and the kernel's hand-over would have nothing to halt
EXTRA = "-drive if=none,id=stick,file=%s,format=raw,readonly=on -device qemu-xhci -device usb-storage,drive=stick" % STICK
PLANT_NO_HOSTBRIDGE = "PLANT_BOX_NO_HOSTBRIDGE"
PLANT_NO_WINDOW = "PLANT_BOX_NO_WINDOW"
# the kind clause: the first controller-present boot (A1) is a WATCHED RUN under this PROVISIONAL ceiling, LABELLED an estimate
# (3 x C9-P3h2's Q2 elapsed 101.80 s = 305.4, rounded up)
WATCHED_PROVISIONAL_S = 306
# its measured elapsed x 2, next 100 s: the WATCHED RUN was the controller-alone boot, 98.4 s (S-a1-controller-alone-not-started-WATCHED-RUN.txt)
WATCHED_ELAPSED_S = 98.4
DERIVED_CEILING_S = 200
LANDED_CEILING_S = 270                 # the landed modules' ceiling, kept for the no-controller boot

MARKER_BEGIN = "C9-P3k BEGIN"
MARKER_END = "C9-P3k END"
PURE_BEGIN = "/* PCX-PURE:BEGIN"
PURE_END = "/* PCX-PURE:END */"


# ═══════════════════════════ the source checks (pure: they read text, so each can be planted) ═══════════════════════════
def regions(text):
    """The text of every C9-P3k BEGIN .. C9-P3k END span, in order; raises when the markers do not pair."""
    out, pos = [], 0
    while True:
        i = text.find(MARKER_BEGIN, pos)
        if i < 0:
            break
        j = text.find(MARKER_END, i)
        if j < 0:
            raise AssertionError("a C9-P3k BEGIN marker has no END")
        nxt = text.find(MARKER_BEGIN, i + 1)
        if 0 <= nxt < j:
            raise AssertionError("a C9-P3k BEGIN marker opens inside another")
        out.append(text[i:j + len(MARKER_END)])
        pos = j + len(MARKER_END)
    if text.count(MARKER_END) != len(out):
        raise AssertionError("C9-P3k END markers (%d) and BEGIN markers (%d) differ" % (text.count(MARKER_END), len(out)))
    return out


def port_write_verdict(text):
    """A2's source check: in the marked regions the only port write is the 0xCF8 address latch of the box's own reads; no write to
    0xCFC-0xCFF (or any other port) exists. Reads the product (comments stripped, plant-guarded text included, which is stricter)."""
    code = p3f.strip_comments("\n".join(regions(text)))
    calls = [c for c in re.findall(r"\b(pcx_out[bwl]|vx_out[bwl]|outb|outw|outl)\s*\(\s*([^,)]+)\s*,", code) if "uint" not in c[1]]   # a definition's parameters are not a call
    # the one definition's own asm is `outl %0, %1` inside pcx_outl's body: that body is the only place an out instruction is spelled
    asm = re.findall(r'"out[bwl]\s', code)
    if len(asm) != 1:
        return False, "%d out instructions spelled in the marked regions, expected the one inside pcx_outl" % len(asm)
    latch = [c for c in calls if c[1].strip().upper() == "0XCF8"]
    others = [c for c in calls if c not in latch]
    if others:
        return False, "port write(s) other than the 0xCF8 latch: %r" % (others[:3],)
    if len(latch) != 1:
        return False, "%d writes of the 0xCF8 latch, expected exactly one (in pcx_cr)" % len(latch)
    return True, "ok"


def single_line_edits_carry_the_marker(text):
    """Every product edit outside the BEGIN/END spans names the unit on its own line or the one above it (the field, the table row, the call sites).
    C9-P3m1 RE-POINT (A0-named): the reach call now names its class, and the second function adds its own field, reach state, copy and present call, each marked C9-P3m1."""
    lines = text.split("\n")
    need = ("struct pcx pcx;", "KD_DEVICE, KD_DEVICE, KD_DEVICE,", "&L->pcx.pdpt", "pcx_present(L, pml4, pdpt);", "pcx_report(LNX());", "pcx_final(L);",
            "pcx_reach(&pre, PCX_CLS_XHCI); ", "bcopy((uint8_t *)&L->pcx",
            "struct pcx pcn;", "struct pcx pre2;", "bcopy((uint8_t *)&L->pcn", "pcx_present_second(L);", "((uint8_t *)&pre2)[i] = 0;")
    for n in need:
        hits = [i for i, ln in enumerate(lines) if n in ln]
        if len(hits) != 1:
            return False, "%r appears %d times" % (n, len(hits))
        i = hits[0]
        marked = lambda ln: "C9-P3k" in ln or "C9-P3m1" in ln
        if not marked(lines[i]) and (i == 0 or not marked(lines[i - 1])):
            return False, "%r carries no C9-P3k or C9-P3m1 mark" % n
    return True, "ok"


def pure_span(text):
    i = text.index(PURE_BEGIN)
    j = text.index(PURE_END) + len(PURE_END)
    return text[i:j]


def struct_pcx(text):
    i = text.index("struct pcx {")
    j = text.index("};", i) + 2
    return text[i:j]


# the host-compiled driver of the pure span: the numbers are the unit's A0 reading (the lab's emulated controller) and the rules of the shadow
_DRIVER_C = r'''
#include <stdint.h>
#include <stdio.h>
#include <string.h>
%(STRUCT)s
%(SPAN)s
static int bad;
#define CHK(c) do { if (!(c)) { printf("FAIL line %%d: %%s\n", __LINE__, #c); bad = 1; } } while (0)
int main(void) {
    struct pcx x;
    /* the size of a BAR, derived from the capability registers (the lab's controller: CAPLENGTH 0x40, HCSPARAMS1 0x08001040, DBOFF 0x2000, RTSOFF 0x1000) */
    CHK(pcx_footprint(0x40, 0x08001040u, 0x2000, 0x1000) == 0x2104ull);
    CHK(pcx_size_of(0x2104ull) == 0x4000ull);
    CHK(pcx_size_of(0x1000ull) == 0x1000ull);
    CHK(pcx_size_of(0x1001ull) == 0x2000ull);
    CHK(pcx_footprint(0x20, 0x00000001u, 0x1000, 0x800) == 0x1008ull);
    /* the capability list is hidden once, after the snapshot */
    memset(&x, 0, sizeof x);
    x.cx[0x34] = 0x90; x.cx[0x06] = 0x10 | 0x80;
    pcx_shape(&x);
    CHK(x.cx[0x34] == 0); CHK(x.cx[0x06] == 0x80);
    /* the shadow: BAR0 (64-bit, type bits 4) at 0xfebb0000, size 0x4000 */
    memset(&x, 0, sizeof x);
    x.size = 0x4000; x.typebits = 4;
    x.cx[0x10] = 0x04; x.cx[0x11] = 0x00; x.cx[0x12] = 0xbb; x.cx[0x13] = 0xfe;
    x.cx[0x04] = 0x07; x.cx[0x05] = 0x01; x.cx[0x06] = 0x00; x.cx[0x07] = 0x00;
    CHK(pcx_ct_byte(&x, 0x12) == 0xbb && pcx_ct_byte(&x, 0x13) == 0xfe);
    CHK(pcx_ct_byte(&x, 256) == 0xFF && pcx_ct_byte(&x, 1000) == 0xFF);
    pcx_cfg_write(&x, 0x10, 4, 0xFFFFFFFFu);                         /* the sizing write: BAR0 low */
    CHK(x.sz_lat[0] == 1);
    CHK(pcx_ct_byte(&x, 0x10) == 0x04 && pcx_ct_byte(&x, 0x11) == 0xC0 && pcx_ct_byte(&x, 0x12) == 0xFF && pcx_ct_byte(&x, 0x13) == 0xFF);
    pcx_cfg_write(&x, 0x14, 4, 0xFFFFFFFFu);                         /* BAR1 (the high half of a 64-bit BAR) */
    CHK(pcx_ct_byte(&x, 0x14) == 0xFF && pcx_ct_byte(&x, 0x17) == 0xFF);
    pcx_cfg_write(&x, 0x10, 4, 0xfebb0004u);                         /* the original written back ends the sizing */
    CHK(x.sz_lat[0] == 0);
    CHK(pcx_ct_byte(&x, 0x12) == 0xbb && pcx_ct_byte(&x, 0x13) == 0xfe);
    pcx_cfg_write(&x, 0x10, 4, 0x12345679u);                         /* the type bits of a BAR are read only */
    CHK(x.cx[0x10] == (uint8_t)((0x79 & 0xF0) | 4));
    /* what a write may change: command, cache line, BAR0/BAR1, the interrupt line; everything else is dropped */
    memset(&x, 0, sizeof x);
    x.size = 0x4000; x.typebits = 4;
    pcx_cfg_write(&x, 0x04, 2, 0x0006);                              CHK(x.cx[0x04] == 0x06);
    pcx_cfg_write(&x, 0x06, 2, 0xFFFF);                              CHK(x.cx[0x06] == 0 && x.cx[0x07] == 0);   /* status: write-one-to-clear, dropped */
    pcx_cfg_write(&x, 0x00, 4, 0xdeadbeefu);                         CHK(x.cx[0x00] == 0 && x.cx[0x03] == 0);   /* the id is read only */
    pcx_cfg_write(&x, 0x08, 4, 0x11223344u);                         CHK(x.cx[0x08] == 0);                      /* class and revision */
    pcx_cfg_write(&x, 0x18, 4, 0x55667788u);                         CHK(x.cx[0x18] == 0);                      /* BAR2: not implemented */
    pcx_cfg_write(&x, 0x3C, 1, 0x0b);                                CHK(x.cx[0x3C] == 0x0b);
    pcx_cfg_write(&x, 0x34, 1, 0x40);                                CHK(x.cx[0x34] == 0);                      /* the capability pointer */
    pcx_cfg_write(&x, 0x40, 4, 0x01020304u);                         CHK(x.cx[0x40] == 0);                      /* the capability region */
    pcx_cfg_write(&x, 0xFC, 4, 0xFFFFFFFFu);                         CHK(x.cx[0xFC] == 0);
    pcx_cfg_write(&x, 0xFE, 4, 0x11223344u);                         CHK(x.cx[0xFE] == 0 && x.cx[0xFF] == 0);   /* a write that runs past the 256 bytes: nothing outside lands */
    /* C9-P3m1: the footprint BY CLASS. The xHCI form is the one above, reached through the class selector; the NVM Express form is the 0x1000-byte register block plus the
     * doorbells of the admin and one I/O queue pair (four, each 4 << DSTRD bytes), from CAP's high dword. The lab's NVMe: CAP 0x004018200f0107ff (high 0x00401820, DSTRD 0). */
    CHK(PCX_CLS_XHCI == 0x0C0330u && PCX_CLS_NVME == 0x010802u);
    CHK(pcx_caplen_of(PCX_CLS_XHCI, 0x01000040u) == 0x40u);                                                 /* the xHCI's registers start after CAPLENGTH */
    CHK(pcx_caplen_of(PCX_CLS_NVME, 0x0f0107ffu) == 0u);                                                    /* the NVMe's start at offset 0 */
    CHK(pcx_caplen_of(PCX_CLS_NVME, 0x0f010740u) == 0u);                                                    /* whatever its low byte says */
    CHK(pcx_foot_of(PCX_CLS_XHCI, 0x01000040u, 0x08001040u, 0x2000, 0x1000) == 0x2104ull);                  /* the xHCI case: as pcx_footprint, through the selector */
    CHK(pcx_foot_of(PCX_CLS_XHCI, 0x01000020u, 0x00000001u, 0x1000, 0x800) == 0x1008ull);
    CHK(pcx_foot_of(PCX_CLS_NVME, 0x0f0107ffu, 0x00401820u, 0, 0) == 0x1010ull);                            /* the NVMe case, the lab's: DSTRD 0 */
    CHK(pcx_size_of(pcx_foot_of(PCX_CLS_NVME, 0x0f0107ffu, 0x00401820u, 0, 0)) == 0x2000ull);                /* rounded to 0x2000, the window the box showed */
    CHK(pcx_foot_of(PCX_CLS_NVME, 0, 0x00000002u, 0, 0) == 0x1040ull);                                      /* DSTRD 2: four doorbells of 16 bytes */
    CHK(pcx_foot_of(PCX_CLS_NVME, 0, 0x0000000Fu, 0, 0) == 0x81000ull && pcx_size_of(0x81000ull) == 0x100000ull);   /* DSTRD 15: 128 KiB apart, a 1 MiB window, inside one 2 MiB */
    CHK(pcx_foot_of(PCX_CLS_NVME, 0, 0x00401830u, 0, 0) == 0x1010ull);                                      /* only DSTRD (bits 3:0) is read; the other bits of CAP's high dword are not */
    /* C9-P3m1, THE RULED CHOICE: a second function is presented only when the one wired line is its own */
    CHK(pcx_second_why(1, 11, 11, 1) == 0);                                                                 /* its line is the wired line: presented */
    CHK(pcx_second_why(1, 11, 10, 1) != 0);                                                                 /* the lab's default slot: line 10, wired 11: NOT presented */
    CHK(pcx_second_why(1, 11, 0xFF, 1) != 0);                                                               /* no routing */
    CHK(pcx_second_why(1, 9, 11, 1) != 0);                                                                  /* either way round */
    CHK(pcx_second_why(0, 0, 11, 1) != 0);                                                                  /* no line wired for the first function: nothing can carry its interrupt */
    CHK(pcx_second_why(0, 11, 11, 1) != 0);                                                                 /* wired is the flag, not the number */
    CHK(pcx_second_why(1, 11, 11, 0) != 0 && pcx_second_why(1, 11, 11, 5) != 0);                            /* a pin the guest cannot take */
    CHK(pcx_second_why(1, 11, 11, 4) == 0);
    printf(bad ? "RED\n" : "GREEN\n");
    return bad;
}
'''


def run_driver(text, mutate=None):
    """Compile the pure span (optionally mutated) with the host compiler against the driver and run it. Returns (rc, output)."""
    span = pure_span(text)
    if mutate is not None:
        a, b = mutate
        if span.count(a) != 1:
            raise AssertionError("mutant anchor %r appears %d times" % (a[:50], span.count(a)))
        span = span.replace(a, b)
    src = _DRIVER_C % {"STRUCT": struct_pcx(text), "SPAN": span}
    import shutil                                                                                       # C9-MAINT-31: local, so the hunk stays inside this function
    d = tempfile.mkdtemp(prefix="p3k-pure-")
    try:                                                                                                # C9-MAINT-31: every return and any exception removes the folder
        c, exe = os.path.join(d, "d.c"), os.path.join(d, "d")
        with open(c, "w") as f:
            f.write(src)
        r = subprocess.run(["gcc", "-O1", "-Wall", "-o", exe, c], capture_output=True, text=True, timeout=120)
        if r.returncode != 0:
            return 2, "COMPILE: " + r.stderr[-800:]
        r = subprocess.run([exe], capture_output=True, text=True, timeout=30)
        return r.returncode, r.stdout
    finally:
        shutil.rmtree(d, ignore_errors=True)


# ═══════════════════════════ the transcript checkers (pure: they read the serial text) ═══════════════════════════
BOXPCI_RE = re.compile(r"^BOX-PCI: host-bridge=(\S+) id=0x([0-9a-f]{16}) class=0x([0-9a-f]{16}) controller=00:(\d+)\.(\d+) "
                       r"id=0x([0-9a-f]{16}) class=0x([0-9a-f]{16}) capabilities=hidden \(pointer 0, status bit 4 clear\) writes=shadow-only$", re.M)
WINDOW_RE = re.compile(r"^BOX-PCI-WINDOW: BAR0=0x([0-9a-f]{16}) size=0x([0-9a-f]{16}) \(derived: capability registers' footprint 0x([0-9a-f]{16}) "
                       r"rounded up to a power of two; a lower bound\) leaves=(\d+) of 4 KiB, read\+write, memory type 0 \(uncacheable\), "
                       r"guest-physical = host-physical; pml4\[(\d+)\] pdpt\[(\d+)\] pd\[(\d+)\] tables=(.*)$", re.M)
REGS_RE = re.compile(r"^BOX-PCI-REGS: when=(before-guest|after-guest) real-command=0x([0-9a-f]{16}) real-BAR0=0x([0-9a-f]{16}) "
                     r"USBCMD=0x([0-9a-f]{16}) USBSTS=0x([0-9a-f]{16})$", re.M)
PCIEND_RE = re.compile(r"^BOX-PCI-END: config-reads\(controller\)=(\d+) config-writes\(controller, into the shadow\)=(\d+) bridge-reads=(\d+) "
                       r"bridge-writes\(dropped\)=(\d+) other-reads\(all-ones\)=(\d+) other-writes\(dropped\)=(\d+) shadow-BAR0=0x([0-9a-f]{16}) "
                       r"shadow-command=0x([0-9a-f]{16})$", re.M)
KERNEL_BAR_RE = re.compile(r"pci 0000:00:([0-9a-f]{2})\.(\d): BAR 0 \[mem 0x([0-9a-f]+)-0x([0-9a-f]+) 64bit\]")


def _gcon(serial):
    return p3e.gcon_lines(serial)


def _rows(serial):
    return p3e.rows_of(serial)


def refused_high_port_rows(serial, include_pci_ports=False):
    """Full rows REFUSED at a port from 0xc000 up (the kernel's second configuration mechanism lives there). The PCI class's own ports
    (0xCF8-0xCFF) are in the range; they are left out unless asked, because a boot with no controller refuses them by design."""
    out = []
    for r in _rows(serial):
        if r["reason"] == 0x1E and r["verdict"] == "REFUSED" and r["addr"] >= 0xC000:
            if include_pci_ports or not (0xCF8 <= r["addr"] <= 0xCFF):
                out.append(r)
    return out


def undeclared_port_rows(serial):
    """Full rows for an I/O port in no declared or counted class: the undeclared-port list."""
    return [r for r in _rows(serial) if r["reason"] == 0x1E and p3e.row_class(r) is None]


def window_range_exits(serial, bar, size):
    return [r for r in _rows(serial) if r["reason"] == 0x30 and bar <= r["addr"] < bar + size]


def parse_box(serial):
    """The box's own BOX-PCI lines as numbers, or (None, reason)."""
    m, w = BOXPCI_RE.search(serial), WINDOW_RE.search(serial)
    if m is None:
        return None, "no BOX-PCI line (or it is not the presented form)"
    if w is None:
        return None, "no BOX-PCI-WINDOW line"
    regs = {k: v for k, *v in REGS_RE.findall(serial)}
    e = PCIEND_RE.search(serial)
    return dict(bridge=m.group(1), id_hb=int(m.group(2), 16), cls_hb=int(m.group(3), 16), dev=int(m.group(4)), fn=int(m.group(5)),
                id_ct=int(m.group(6), 16), cls_ct=int(m.group(7), 16), bar=int(w.group(1), 16), size=int(w.group(2), 16),
                foot=int(w.group(3), 16), leaves=int(w.group(4)), pml4=int(w.group(5)), pdpt=int(w.group(6)), pd=int(w.group(7)),
                before=({"cmd": int(regs["before-guest"][0], 16), "bar0": int(regs["before-guest"][1], 16), "usbcmd": int(regs["before-guest"][2], 16),
                         "usbsts": int(regs["before-guest"][3], 16)} if "before-guest" in regs else None),
                after=({"cmd": int(regs["after-guest"][0], 16), "bar0": int(regs["after-guest"][1], 16), "usbcmd": int(regs["after-guest"][2], 16),
                        "usbsts": int(regs["after-guest"][3], 16)} if "after-guest" in regs else None),
                shadow_bar0=(int(e.group(7), 16) if e else None)), "ok"


def bus_verdict(serial):
    """A1: the bus and the window on the product build with the controller on the line."""
    for bad in ("BOX: FAIL", "BOX: none", "BOX-PCI: not presented"):
        if bad in serial:
            return False, "the box did not present the bus: %r in the serial" % bad
    b, why = parse_box(serial)
    if b is None:
        return False, why
    if b["bridge"] != "00:00.0":
        return False, "host bridge presented as %r" % b["bridge"]
    g = _gcon(serial)
    if sum("PCI: Using configuration type 1 for base access" in ln for ln in g) != 1:
        return False, "the kernel did not print `PCI: Using configuration type 1 for base access` exactly once"
    hb = [ln for ln in g if re.search(r"pci 0000:00:00\.0: \[[0-9a-f]{4}:[0-9a-f]{4}\] type 00 class 0x060000", ln)]
    ct_re = r"pci 0000:00:%02x\.%d: \[([0-9a-f]{4}):([0-9a-f]{4})\] type 00 class 0x0c0330" % (b["dev"], b["fn"])
    ct = [ln for ln in g if re.search(ct_re, ln)]
    if len(hb) != 1 or len(ct) != 1:
        return False, "the kernel's host bridge line (%d) or controller line (%d) is not there once" % (len(hb), len(ct))
    for ln, want in ((hb[0], b["id_hb"]), (ct[0], b["id_ct"])):
        m = re.search(r"\[([0-9a-f]{4}):([0-9a-f]{4})\]", ln)
        got = (int(m.group(2), 16) << 16) | int(m.group(1), 16)
        if got != want & 0xFFFFFFFF:
            return False, "the kernel's ids %08x differ from the box's own read of the real space %08x" % (got, want & 0xFFFFFFFF)
    kb = [KERNEL_BAR_RE.search(ln) for ln in g]
    kb = [m for m in kb if m and int(m.group(1), 16) == b["dev"] and int(m.group(2)) == b["fn"]]
    if len(kb) != 1:
        return False, "the kernel's BAR 0 line for the controller is not there once"
    if int(kb[0].group(3), 16) != b["bar"] or int(kb[0].group(4), 16) != b["bar"] + b["size"] - 1:
        return False, "the kernel keeps BAR 0 at 0x%s-0x%s, the box presented 0x%x+0x%x" % (kb[0].group(3), kb[0].group(4), b["bar"], b["size"])
    if b["leaves"] * 0x1000 != b["size"]:
        return False, "%d leaves of 4 KiB do not cover the %#x bytes of the window" % (b["leaves"], b["size"])
    if refused_high_port_rows(serial, include_pci_ports=True):
        return False, "refused rows at port 0xc000 and above: %r" % refused_high_port_rows(serial, True)[:2]
    if undeclared_port_rows(serial):
        return False, "the undeclared-port list is not empty: %r" % undeclared_port_rows(serial)[:2]
    if window_range_exits(serial, b["bar"], b["size"]):
        return False, "a box exit in the window range: %r" % window_range_exits(serial, b["bar"], b["size"])[:2]
    if p3e.INIT_LINE not in serial or "BOX: guest stopped (HLT)" not in serial or serial.count("BOX: guest stopped") != 1:
        return False, "the init's line, or the guest's own halt as the one stop, is missing"
    if serial.count("BOX-END:") != 1 or "BODY-HALT" not in serial:
        return False, "BOX-END / BODY-HALT count"
    if b["before"] is None or b["after"] is None:
        return False, "the end report carries no before/after register dump"
    if b["after"]["usbcmd"] & 1 or not (b["after"]["usbsts"] & 1):
        return False, "after the guest USBCMD=%#x USBSTS=%#x: the controller is not halted" % (b["after"]["usbcmd"], b["after"]["usbsts"])
    if not (b["before"]["usbcmd"] & 1):
        return False, "the controller was not running before the guest (USBCMD=%#x): the hand-over has nothing to halt" % b["before"]["usbcmd"]
    if b["before"]["cmd"] != b["after"]["cmd"] or b["before"]["bar0"] != b["after"]["bar0"]:
        return False, "the REAL device's command or BAR0 changed across the boot: %r -> %r" % (b["before"], b["after"])
    if b["shadow_bar0"] is None or (b["shadow_bar0"] & ~0xF) != (b["after"]["bar0"] & ~0xF):
        return False, "the shadow's BAR0 %#x is not the real BAR0 %#x" % (b["shadow_bar0"], b["after"]["bar0"])
    return True, "ok"


def nohostbridge_red(serial):
    """A3 plant 1: the host bridge is not presented. True when the serial shows THAT failure (so the plant reds A1 by the right cause)."""
    b = BOXPCI_RE.search(serial)
    if b is None or b.group(1) != "NONE":
        return False, "the box did not report the bridge as NONE"
    if any("PCI: Using configuration type 1 for base access" in ln for ln in _gcon(serial)):
        return False, "the kernel accepted mechanism #1 without a bridge"
    n = len(refused_high_port_rows(serial))
    if n == 0:
        return False, "no refused row at a port from 0xc000 up: the kernel did not fall to the second mechanism"
    return True, "ok (%d refused rows at 0xc000 and above)" % n


def nowindow_red(serial):
    """A3 plant 2: the leaves are not mapped. True when the serial shows THAT failure: an exit in the window range ends the guest."""
    w = WINDOW_RE.search(serial)
    if w is None or int(w.group(4)) != 0:
        return False, "the box did not report a window of zero leaves"
    bar, size = int(w.group(1), 16), int(w.group(2), 16)
    ex = window_range_exits(serial, bar, size)
    if len(ex) != 1 or ex[0]["verdict"] != "REFUSED":
        return False, "expected one REFUSED EPT-violation row in the window range, got %r" % ex
    if "BOX: guest stopped (EPT violation)" not in serial:
        return False, "the guest was not ended by the violation"
    if p3e.INIT_LINE in serial:
        return False, "the init's line appeared"
    return True, "ok (the first touch at %#x ended the guest)" % ex[0]["addr"]


def _set_lines(serial):
    return [ln for ln in serial.split("\n") if ln.startswith("BOX-SET: class=")]


def landed_shape_verdict(control, run):
    """A2: a boot with NO controller reads as the A0 control (the landed shape): no BOX-PCI line, the set equal but for the PCI class's kind
    and text, the same ordered classes, the same stop, the PCI exits REFUSED with the landed answer (all-ones read), the pool whole."""
    if "BOX-PCI" in run:
        return False, "a BOX-PCI line in a boot with no controller"
    if "BOX-PCI" in control:
        return False, "the control is not a landed boot"
    cs = [ln for ln in _set_lines(control) if not ln.startswith("BOX-SET: class=PCI ")]
    rs = [ln for ln in _set_lines(run) if not ln.startswith("BOX-SET: class=PCI ")]
    # C9-P3m4c RE-POINT (documented flip): the control is a landed boot, which prints `write:not-named` for MSR 0x1B; the edited tree's one printed word for that row is `write:shadow` (F3). That ONE word on
    # THAT row is normalised on the run side; every other word of every other line still has to be equal.
    rs = [ln.replace(" write:shadow", " write:not-named") if "range=0x000000000000001b " in ln else ln for ln in rs]
    if cs != rs:
        d = next((i for i in range(min(len(cs), len(rs))) if cs[i] != rs[i]), min(len(cs), len(rs)))
        return False, "the declared set differs at line %d (the PCI class aside)" % d
    if [c[0] for c in p3e.CLASS_RE.findall(control)] != [c[0] for c in p3e.CLASS_RE.findall(run)]:
        return False, "the counted classes differ"
    for s in (control, run):
        if p3e.init_verdict(s)[0] is not True:
            return False, "a boot does not read as first light: %s" % p3e.init_verdict(s)[1]
        pr = [r for r in _rows(s) if r["reason"] == 0x1E and 0xCF8 <= r["addr"] <= 0xCFF]
        ins = [r for r in pr if r["dir"] == "IN"]
        if not pr or any(r["verdict"] != "REFUSED" for r in pr) or not ins or any(r["value"] != (1 << (8 * r["size"])) - 1 for r in ins):
            return False, "the PCI class's full rows are not the landed refused all-ones answer"
        pm = p3e.POOL_RE.search(s)
        if pm is None or pm.group(1) != pm.group(2):
            return False, "BOX-POOL is not whole"
    sc, sr = re.findall(r"BOX: guest stopped \(([^)]*)\)", control), re.findall(r"BOX: guest stopped \(([^)]*)\)", run)
    if sc != sr:
        return False, "the stop differs: %r vs %r" % (sc, sr)
    return True, "ok"


# ═══════════════════════════ the host-side driver: a copy of the P3e module's own, guest-gated and lazy ═══════════════════════════
_DRV = {}
_LOG = []


def _driver():
    if "m" not in _DRV:
        spec = importlib.util.spec_from_file_location("_p3e_driver_for_p3k", p3e.__file__)
        m = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(m)
        m._WD = "/tmp/p3k-linux"
        _DRV["m"] = m
    return _DRV["m"]


def _require_guest():
    _driver()._require_guest()


def _boot(tag, fault="", extra=EXTRA, wait_s=DERIVED_CEILING_S):
    d = _driver()
    d._seed()
    d._ssh("test -f %s || truncate -s 1M %s" % (STICK, STICK), timeout=30)
    b = d._linux_boot(tag, fault, p3e.CMDLINE, p3e.RAM_MIB, wait_s=wait_s, extra=extra)
    _LOG.append((tag, round(b["elapsed"], 1), wait_s))
    if os.environ.get("AWIGOS_P3K_KEEP") == "1":
        os.makedirs(EVID, exist_ok=True)
        with open(os.path.join(EVID, "S-%s.txt" % tag), "w") as f:
            f.write("# boot %s: ended=%s elapsed=%.1f s (qemu launched to the box's stop or the ceiling %d s) fault=%r extra=%r\n"
                    % (tag, b["ended"], b["elapsed"], wait_s, fault, extra))
            f.write(b["serial"])
    return b


def tearDownModule():
    d = _DRV.get("m")
    if d is not None and d._SEEDED["done"]:
        import body_boot_guard as _bbg
        d._ssh("for _pf in $(find %s -name 'qemu*.pid' 2>/dev/null); do _p=$(sudo -n cat $_pf 2>/dev/null); "
               "[ -n \"$_p\" ] && grep -qaF -- $_pf /proc/$_p/cmdline 2>/dev/null && sudo -n kill -9 $_p; done; true" % d._WD, timeout=60)
        d._ssh(_bbg.remove_own(d._WD, privileged=True), timeout=120)
    if _LOG:
        sys.stderr.write("\nP3K-BOOT-LOG (tag, elapsed s, ceiling s) %r\n" % (_LOG,))


def _read(path):
    with open(path, encoding="utf-8", errors="replace") as f:
        return f.read()


def kept(name):
    return _read(os.path.join(EVID, name))


# ═══════════════════════════ host-only: every check is shown to RED on a plant (L19) ═══════════════════════════
class TestTheSourceChecks(unittest.TestCase):
    def test_the_marked_regions_pair_and_the_edits_outside_them_carry_the_mark(self):
        text = _read(VMX_C)
        rs = regions(text)
        self.assertGreaterEqual(len(rs), 3)
        self.assertEqual(single_line_edits_carry_the_marker(text), (True, "ok"))
        with self.assertRaises(AssertionError):
            regions(text + "\n/* C9-P3k BEGIN */\n")                       # an unpaired BEGIN
        with self.assertRaises(AssertionError):
            regions(text.replace(MARKER_END, "C9-P3k FIN", 1))              # a lost END
        self.assertFalse(single_line_edits_carry_the_marker(text.replace("pcx_final(L);", "pcx_final(L);\n        pcx_final(L);", 1))[0])

    def test_the_only_port_write_is_the_address_latch_of_the_boxs_own_reads(self):
        text = _read(VMX_C)
        self.assertEqual(port_write_verdict(text), (True, "ok"))
        # L19: a planted write to a data port, the latch moved to a data port, a second latch write, a vx_ helper write each red it
        first_fn = "static uint32_t pcx_cr(uint32_t d, uint32_t f, uint32_t off) {"
        self.assertIn(first_fn, text)
        self.assertFalse(port_write_verdict(text.replace(first_fn, first_fn + "\n    pcx_outl(0xCFC, 0);", 1))[0])
        self.assertFalse(port_write_verdict(text.replace("pcx_outl(0xCF8, 0x80000000u", "pcx_outl(0xCFC, 0x80000000u", 1))[0])
        self.assertFalse(port_write_verdict(text.replace(first_fn, first_fn + "\n    pcx_outl(0xCF8, 0);", 1))[0])
        self.assertFalse(port_write_verdict(text.replace(first_fn, first_fn + "\n    vx_outb(0xCFE, 0);", 1))[0])
        self.assertFalse(port_write_verdict(text.replace("static uint32_t pcx_cr(", "static inline void pcx_outw(uint16_t p, uint16_t v) { __asm__ volatile(\"outw %0, %1\" : : \"a\"(v), \"Nd\"(p)); }\nstatic uint32_t pcx_cr(", 1))[0])

    def test_pci_is_a_device_class_with_a_bus_behind_it(self):
        text = _read(VMX_C)
        self.assertEqual(p3e.table_from_source(text)["PCI"], "device")
        m = re.search(r'\{ 0x0CF8, 0x0CFF, CL_PCI,\s+"([^"]*)" \}', text)
        self.assertIsNotNone(m)
        self.assertIn("host bridge", m.group(1))
        self.assertIn("no write leaves", m.group(1))
        self.assertIn("with no controller the answer is all-ones read, write dropped", m.group(1))
        self.assertIn(PLANT_NO_HOSTBRIDGE, text)
        self.assertIn(PLANT_NO_WINDOW, text)



class TestThePureSpanIsCompiledAndDriven(unittest.TestCase):
    def test_green_on_the_product(self):
        rc, out = run_driver(_read(VMX_C))
        self.assertEqual((rc, out.strip()), (0, "GREEN"), out)

    def test_each_mutant_of_the_span_reds_the_driver(self):
        text = _read(VMX_C)
        mutants = [
            ("the size never grows (every BAR a page)", ("while (s < foot && s < 0x80000000ull) { s <<= 1; }", "")),
            ("the footprint forgets the doorbells", ("return f3 > f ? f3 : f;", "return f;")),
            ("the status register is writable", ("|| off == 0x3Cu; }", "|| off == 0x3Cu || off == 0x06u; }")),
            ("the capability pointer is not cleared", ("    x->cx[0x34] = 0;\n", "")),
            ("status bit 4 is not cleared", ("(uint8_t)(x->cx[0x06] & ~0x10u)", "x->cx[0x06]")),
            ("the type bits are not preserved in the sizing answer", ("& ~0xFu) | x->typebits;", "& ~0xFu);")),
            ("the sizing write does not latch", ("{ x->sz_lat[i] = 1; return; }", "{ return; }")),
            ("the original written back does not end the sizing", ("            x->sz_lat[i] = 0;\n        } else if (i < 2u)", "        } else if (i < 2u)")),
            ("a read past 255 is zero", ("if (off > 255u) { return 0xFF; }", "if (off > 255u) { return 0x00; }")),
            # C9-P3m1: the class-parameterised footprint and the ruled choice
            ("the NVM Express footprint forgets the doorbells", ("return 0x1000ull + 4ull * (4ull << (cap_hi & 0xFu));", "return 0x1000ull;")),
            ("the NVM Express footprint ignores DSTRD", ("(4ull << (cap_hi & 0xFu))", "(4ull << 0)")),
            ("the NVM Express footprint reads more than DSTRD", ("(cap_hi & 0xFu)", "(cap_hi & 0xFFu)")),
            ("the selector takes the xHCI form for the disk", ("return cls == PCX_CLS_NVME ? pcx_footprint_nvme(r1) :", "return 0 ? pcx_footprint_nvme(r1) :")),
            ("the selector takes the disk form for the xHCI", ("return cls == PCX_CLS_NVME ? pcx_footprint_nvme(r1) :", "return 1 ? pcx_footprint_nvme(r1) :")),
            ("the disk's registers start after a CAPLENGTH", ("return cls == PCX_CLS_NVME ? 0u : (c0 & 0xFFu);", "return c0 & 0xFFu;")),
            ("the line check is dropped (presented-but-unwired)", ("    if (rline != wline) { return", "    if (0) { return")),
            ("the line check is inverted", ("    if (rline != wline) { return", "    if (rline == wline) { return")),
            ("the wired flag is not read", ("    if (!wired) { return", "    if (0) { return")),
            ("the pin is not read", ("    if (pin < 1u || pin > 4u) { return", "    if (0) { return")),
        ]
        for name, m in mutants:
            rc, out = run_driver(text, mutate=m)
            self.assertNotEqual(rc, 0, "mutant not caught: " + name)
            self.assertEqual(rc, 1, "mutant %r reds by a compile or run failure, not by a driver case: %s" % (name, out[-200:]))      # C9-P3m1: red for the right cause
            self.assertIn("FAIL line", out, name)


class TestTheTranscriptCheckersReadTheKeptRealSerials(unittest.TestCase):
    """The unit's own boots, kept: S-a1-bus-and-window.txt (controller on the line), S-a3-nohostbridge.txt, S-a3-nowindow.txt (the plants),
    S-a2-nocontroller.txt (no controller) and A0-iii-control-serial.txt (the landed control)."""

    def test_a1_is_green_on_the_kept_boot_and_each_piece_can_red(self):
        s = kept("S-a1-bus-and-window.txt")
        self.assertEqual(bus_verdict(s), (True, "ok"))
        reds = [
            ("no mechanism #1 line", s.replace("PCI: Using configuration type 1 for base access", "PCI: Fatal")),
            ("no bridge line", re.sub(r"pci 0000:00:00\.0: \[[0-9a-f]{4}:[0-9a-f]{4}\] type 00 class 0x060000", "pci x", s)),
            ("the kernel moved BAR 0", re.sub(r"(BAR 0 \[mem 0x)([0-9a-f]+)", r"\g<1>1", s, count=1)),
            ("no init line", s.replace(p3e.INIT_LINE, "x")),
            ("a stop that is not the guest's halt", s.replace("BOX: guest stopped (HLT)", "BOX: guest stopped (exit cap)")),
            ("the box says it did not present", s.replace("BOX-PCI: host-bridge=", "BOX-PCI: not presented: x (")),
            ("the bridge not presented", s.replace("host-bridge=00:00.0", "host-bridge=NONE")),
            ("the controller still running after the guest", re.sub(r"(when=after-guest real-command=0x[0-9a-f]{16} real-BAR0=0x[0-9a-f]{16} USBCMD=0x)[0-9a-f]{16}", r"\g<1>0000000000000001", s)),
            ("the real BAR0 moved", re.sub(r"(when=after-guest real-command=0x[0-9a-f]{16} real-BAR0=0x)([0-9a-f]{16})", r"\g<1>0000000000000000", s)),
            ("the real command moved", re.sub(r"(when=after-guest real-command=0x)([0-9a-f]{16})", r"\g<1>0000000000000000", s)),
            ("no leaves", re.sub(r"leaves=\d+ of 4 KiB", "leaves=0 of 4 KiB", s)),
        ]
        for name, bad in reds:
            self.assertNotEqual(bad, s, name)
            self.assertFalse(bus_verdict(bad)[0], "not red: " + name)
        # a refused row at a port from 0xc000 up, an undeclared port, an exit in the window range
        b, _ = parse_box(s)
        row = "BOX-ROW: seq=0x%08x reason=0x%08x addr=0x%016x dir=IN size=1 value=0x00000000000000ff verdict=REFUSED sig=0 chain=0\n"
        self.assertFalse(bus_verdict(s.replace("BOX-CLASS:", (row % (900, 0x1E, 0xC050)) + "BOX-CLASS:", 1))[0])
        self.assertFalse(bus_verdict(s.replace("BOX-CLASS:", (row % (900, 0x1E, 0x62)) + "BOX-CLASS:", 1))[0])
        self.assertFalse(bus_verdict(s.replace("BOX-CLASS:", (row % (900, 0x30, b["bar"] + 0x10)) + "BOX-CLASS:", 1))[0])

    def test_the_p3f_refused_reconcile_follows_the_pci_class_and_can_still_fail(self):
        # RE-POINTED in the P3f module by C9-P3k: PCI is a device class; with no bus presented its repeats are refused-verdict repeats
        nobus, bus = kept("S-a2-nocontroller.txt"), kept("S-a1-bus-and-window.txt")
        self.assertIn("BOX-CLASS: PCI-IN kind=device", nobus)
        self.assertEqual(p3f.refused_reconcile(nobus)[0], True)                          # the PCI repeats count as refused here
        self.assertEqual(p3f.refused_reconcile(bus)[0], True)                            # and as served here
        self.assertEqual(p3f.refused_reconcile(kept("A0-iii-control-serial.txt"))[0], True)   # the landed control (PCI was a refused-kind class) still reconciles
        m = re.search(r"^BOX-END: exits=(\d+) served=(\d+) refused=(\d+)", nobus, re.M)
        wrong = nobus.replace(m.group(0), "BOX-END: exits=%s served=%s refused=%d" % (m.group(1), m.group(2), int(m.group(3)) - 1))
        self.assertFalse(p3f.refused_reconcile(wrong)[0])
        self.assertFalse(p3f.refused_reconcile(nobus + "BOX-PCI: x\n")[0])               # a bus presented: the PCI repeats are served, the sum no longer holds
        mb = re.search(r"^BOX-END: exits=(\d+) served=(\d+) refused=(\d+)", bus, re.M)
        self.assertFalse(p3f.refused_reconcile(bus.replace(mb.group(0), "BOX-END: exits=%s served=%s refused=%d" % (mb.group(1), mb.group(2), int(mb.group(3)) + 139)))[0])

    def test_the_hostbridge_plant_reds_a1_by_the_second_mechanism_and_its_control_does_not(self):
        s = kept("S-a3-nohostbridge.txt")
        self.assertFalse(bus_verdict(s)[0])
        ok, why = nohostbridge_red(s)
        self.assertTrue(ok, why)
        control = kept("S-a1-bus-and-window.txt")
        self.assertFalse(nohostbridge_red(control)[0])                         # the green control shows none of it
        self.assertEqual(len(refused_high_port_rows(control, include_pci_ports=True)), 0)
        self.assertFalse(nohostbridge_red(s.replace("host-bridge=NONE", "host-bridge=00:00.0"))[0])
        self.assertFalse(nohostbridge_red(s + "GCON: [    1.0] PCI: Using configuration type 1 for base access\n")[0])

    def test_the_window_plant_reds_a1_by_the_first_touch_and_its_control_does_not(self):
        s = kept("S-a3-nowindow.txt")
        self.assertFalse(bus_verdict(s)[0])
        ok, why = nowindow_red(s)
        self.assertTrue(ok, why)
        control = kept("S-a1-bus-and-window.txt")
        self.assertFalse(nowindow_red(control)[0])
        self.assertFalse(nowindow_red(s.replace("BOX: guest stopped (EPT violation)", "BOX: guest stopped (HLT)"))[0])
        self.assertFalse(nowindow_red(re.sub(r"leaves=0 of", "leaves=4 of", s, count=1))[0])

    def test_a_boot_with_no_controller_reads_as_the_landed_control_and_the_comparison_can_fail(self):
        control, run = kept("A0-iii-control-serial.txt"), kept("S-a2-nocontroller.txt")
        self.assertEqual(landed_shape_verdict(control, run), (True, "ok"))
        self.assertEqual(landed_shape_verdict(control, control), (True, "ok"))
        self.assertFalse(landed_shape_verdict(control, run + "BOX-PCI: x\n")[0])                       # a BOX-PCI line
        self.assertFalse(landed_shape_verdict(control, run.replace("class=UART kind=device", "class=UART kind=value", 1))[0])   # a set line moved
        self.assertFalse(landed_shape_verdict(control, run.replace("BOX-CLASS: LEGACY-IN", "BOX-CLASS: LEGACY-ZZ", 1))[0])          # a class moved
        self.assertFalse(landed_shape_verdict(control, run.replace("BOX: guest stopped (HLT)", "BOX: guest stopped (exit cap)"))[0])  # another stop
        # C9-P3m4c RE-POINT: the edited tree's one printed word for the 0x1B row is accepted, and ONLY that word on that row (a changed OTHER word still reds)
        shadow = run.replace("range=0x000000000000001b what=read:host write:not-named", "range=0x000000000000001b what=read:host write:shadow", 1)
        self.assertNotEqual(shadow, run)
        self.assertEqual(landed_shape_verdict(control, shadow), (True, "ok"))
        self.assertFalse(landed_shape_verdict(control, shadow.replace("what=read:host write:shadow", "what=read:zero write:shadow", 1))[0])      # another word of the same row
        self.assertFalse(landed_shape_verdict(control, shadow.replace("range=0x0000000000000017 what=read:zero write:not-named", "range=0x0000000000000017 what=read:zero write:shadow", 1))[0])   # the same word on another row
        self.assertFalse(landed_shape_verdict(control, re.sub(r"(addr=0x0000000000000cf8 dir=OUT size=4 value=0x[0-9a-f]{16}) verdict=REFUSED", r"\1 verdict=SERVED", run, count=1))[0])
        # the PCI class's set line may differ in kind and text, and only there
        self.assertIn("class=PCI kind=device", run)
        self.assertIn("class=PCI kind=refused", control)


# ═══════════════════════════ guest-gated: the boots ═══════════════════════════
class TestA1TheBusAndTheWindow(unittest.TestCase):
    """The controller on the line, with its stick. The unit's WATCHED RUN of this kind was taken without the stick (WATCHED_ELAPSED_S); this boot runs under the DERIVED ceiling."""
    @classmethod
    def setUpClass(cls):
        _require_guest()
        cls.boot = _boot("a1-bus-and-window", wait_s=DERIVED_CEILING_S)
        cls.serial = cls.boot["serial"]

    def test_the_bus_and_the_window(self):
        ok, why = bus_verdict(self.serial)
        sys.stderr.write("\nA1 verdict: %s; elapsed %.1f s (DERIVED ceiling %d s)\n"
                         % (why, self.boot["elapsed"], DERIVED_CEILING_S))
        self.assertTrue(ok, "%s\n%s" % (why, self.serial[-3000:]))
        self.assertLess(self.boot["elapsed"], DERIVED_CEILING_S)

    def test_the_box_keeps_its_other_records_whole(self):
        s = self.serial
        self.assertEqual(p3e.init_verdict(s), (True, "ok"))
        self.assertEqual(p3e.a4_verdict(s), (True, "ok"))
        self.assertEqual(p3e.frames_lnx_verdict(s), (True, "ok"))
        self.assertEqual(p3e.set_lines_verdict(s, p3e.table_from_source(_read(VMX_C))), (True, "ok"))
        self.assertTrue(p3f.refused_reconcile(s)[0], p3f.refused_reconcile(s)[1])

    def test_the_derived_ceiling_is_the_watched_runs_twice_next_hundred(self):
        self.assertEqual(max(100, -(-int(2 * WATCHED_ELAPSED_S + 0.999) // 100) * 100), DERIVED_CEILING_S)
        self.assertIn("elapsed=%.1f s" % WATCHED_ELAPSED_S, kept("S-a1-controller-alone-not-started-WATCHED-RUN.txt").split("\n")[0])


class TestA2NothingReachesTheDeviceAndTheLandedShapeStands(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        _require_guest()

    def test_a_boot_with_no_controller_reads_as_the_control(self):
        b = _boot("a2-nocontroller", extra="", wait_s=LANDED_CEILING_S)
        s = b["serial"]
        ok, why = landed_shape_verdict(kept("A0-iii-control-serial.txt"), s)
        sys.stderr.write("\nA2 verdict: %s; elapsed %.1f s (ceiling %d s)\n" % (why, b["elapsed"], LANDED_CEILING_S))
        self.assertTrue(ok, "%s\n%s" % (why, s[-2000:]))
        self.assertLess(b["elapsed"], LANDED_CEILING_S)


class TestA3TheChecksCanFail(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        _require_guest()

    def test_no_host_bridge_reds_a1_by_the_second_mechanism(self):
        b = _boot("a3-nohostbridge", PLANT_NO_HOSTBRIDGE)
        s = b["serial"]
        ok, why = nohostbridge_red(s)
        sys.stderr.write("\nA3 PLANT_BOX_NO_HOSTBRIDGE: %s; elapsed %.1f s (ceiling %d s)\n" % (why, b["elapsed"], DERIVED_CEILING_S))
        self.assertTrue(ok, "%s\n%s" % (why, s[-2000:]))
        self.assertFalse(bus_verdict(s)[0])
        self.assertLess(b["elapsed"], DERIVED_CEILING_S)

    def test_no_window_reds_a1_by_the_first_touch(self):
        b = _boot("a3-nowindow", PLANT_NO_WINDOW)
        s = b["serial"]
        ok, why = nowindow_red(s)
        sys.stderr.write("\nA3 PLANT_BOX_NO_WINDOW: %s; elapsed %.1f s (ceiling %d s)\n" % (why, b["elapsed"], DERIVED_CEILING_S))
        self.assertTrue(ok, "%s\n%s" % (why, s[-2000:]))
        self.assertFalse(bus_verdict(s)[0])
        self.assertLess(b["elapsed"], DERIVED_CEILING_S)


# ═══════════ AWIG-SH1 K8: THE BOX PRESENTS THE FIRST USB CONTROLLER THAT ANSWERS (host cases of the pick, the scan and the start line) ═══════════
# THE ONE ACCEPTANCE: the box presents the first USB controller that answers (its command register shows the memory decode on). The pick is one pure function of the matches' words; the scan that reads on is driven over a
# PLANTED configuration space (the stub below has no write: a scan that wrote would not link); the start line is the text the pure formatter makes. The laptop's rows are READ from the kept text, never typed.
LAPTOP_READ = os.path.join(ROOT, "planning", "evidence", "C9-P2l-THE-OWNERS-THIRD-BOOT", "HP-THIRD-BOOT-2026-10-17-READ.md")
K8_ROW_RE = re.compile(r"^P3G0C-SUMMARY: xhci 00:([0-9a-f]{2})\.([0-7]) id=([0-9a-f]{4}):([0-9a-f]{4}) cmd=0x([0-9a-f]+) ")
K8_WHY = "no USB controller answers: every one found is passed over, its memory decode off"
K8_N = 8                              # the matches the scan holds (PCX_K8_N): the ninth and later are counted only


def k8_laptop_rows():
    """the laptop's two kept controller rows, read from lines 39 and 40 of the kept text: [(device, function, vendor, device id, command)]."""
    lines = _read(LAPTOP_READ).split("\n")[38:40]
    rows = []
    for ln in lines:
        m = K8_ROW_RE.match(ln)
        assert m, "the kept row is not where the test reads it: %r" % ln
        rows.append((int(m.group(1), 16), int(m.group(2)), int(m.group(3), 16), int(m.group(4), 16), int(m.group(5), 16)))
    return rows


def k8_word(d, f, cmd):
    return (d << 24) | (f << 16) | cmd


_K8_PICK_C = r"""
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
%(STRUCT)s
%(SPAN)s
int main(int argc, char **argv) {
    uint32_t w[64]; uint32_t n = 0;
    if (argc > 1 && strcmp(argv[1], "say") == 0) { char b[224]; uint32_t len = pcx_k8_say(b, (uint32_t)strtoul(argv[2], 0, 16)); printf("%%u|%%s", len, b); return 0; }
    for (int i = 1; i < argc && n < 64; i++) { w[n++] = (uint32_t)strtoul(argv[i], 0, 16); }
    printf("%%d\n", pcx_k8_pick(w, n));
    return 0;
}
"""

_K8_SCAN_C = r"""
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
%(STRUCT)s
%(SPAN)s
struct plant { uint32_t d, f, id, cls, hdr, cmd; } pl[300]; static int npl;
/* the planted configuration space of bus 0: a function that is not planted reads all-ones. There is NO port write in this program: a scan that wrote would not link. */
static uint32_t pcx_cr(uint32_t d, uint32_t f, uint32_t off) {
    for (int i = 0; i < npl; i++) { if (pl[i].d == d && pl[i].f == f) { switch (off & 0xFCu) { case 0: return pl[i].id; case 4: return pl[i].cmd; case 8: return pl[i].cls << 8; case 0xC: return pl[i].hdr << 16; default: return 0; } } }
    return 0xFFFFFFFFu;
}
%(SCAN)s
int main(int argc, char **argv) {
    struct pcx x; memset(&x, 0, sizeof x);
    x.dev = (uint8_t)strtoul(argv[1], 0, 10); x.fn = (uint8_t)strtoul(argv[2], 0, 10);              /* the first match, taken by the scan's own loop */
    for (int i = 3; i < argc; i++) {                                                                /* d,f,id,class,hdr,cmd (hex) */
        unsigned a[6]; if (sscanf(argv[i], "%%x,%%x,%%x,%%x,%%x,%%x", &a[0], &a[1], &a[2], &a[3], &a[4], &a[5]) != 6) { return 9; }
        pl[npl].d = a[0]; pl[npl].f = a[1]; pl[npl].id = a[2]; pl[npl].cls = a[3]; pl[npl].hdr = a[4]; pl[npl].cmd = a[5]; npl++;
    }
    int r = pcx_k8_scan(&x);
    printf("RET=%%d DEV=%%u FN=%%u SEEN=%%u K8N=%%u MORE=%%u WHY=%%s W=", r, x.dev, x.fn, x.seen, x.k8n, x.k8more, x.why ? x.why : "-");
    for (unsigned i = 0; i < x.k8n; i++) { printf("%%08x,", x.k8w[i]); }
    printf("\n");
    return 0;
}
"""


def _k8_compile_run(csrc, args, tag):
    import shutil
    d = tempfile.mkdtemp(prefix="p3k-k8-")
    try:
        c, exe = os.path.join(d, tag + ".c"), os.path.join(d, tag)
        with open(c, "w") as f:
            f.write(csrc)
        r = subprocess.run(["gcc", "-O1", "-Wall", "-o", exe, c], capture_output=True, text=True, timeout=120)
        if r.returncode != 0:
            return 2, "COMPILE: " + r.stderr[-1200:]
        r = subprocess.run([exe] + [str(a) for a in args], capture_output=True, text=True, timeout=30)
        return r.returncode, r.stdout
    finally:
        shutil.rmtree(d, ignore_errors=True)


def k8_span(text, mutate=None):
    span = pure_span(text)
    if mutate is not None:
        a, b = mutate
        if span.count(a) != 1:
            raise AssertionError("mutant anchor %r appears %d times in the span" % (a[:60], span.count(a)))
        span = span.replace(a, b)
    return span


def k8_pick(text, words, mutate=None):
    """the pick of the pure span over the words (device order): the index taken, or -1."""
    rc, out = _k8_compile_run(_K8_PICK_C % {"STRUCT": struct_pcx(text), "SPAN": k8_span(text, mutate)}, ["%x" % w for w in words], "pick")
    assert rc == 0, out
    return int(out.strip())


def k8_say(text, word):
    rc, out = _k8_compile_run(_K8_PICK_C % {"STRUCT": struct_pcx(text), "SPAN": k8_span(text)}, ["say", "%x" % word], "say")
    assert rc == 0, out
    n, _, line = out.partition("|")
    return int(n), line


def k8_scan_text(text):
    i = text.index("static int pcx_k8_scan(")
    j = text.index("\n", text.index("\n}", i) + 1)      # the closing brace's own line, its mark comment with it
    return text[i:j] + "\n"


def k8_scan(text, first, planted, mutate=None):
    """the scan over a planted space: planted is [(d, f, id dword, class (24 bits), header type byte, command)]; returns the printed fields as a dict."""
    scan = k8_scan_text(text)
    span = k8_span(text, mutate)
    args = [first[0], first[1]] + ["%x,%x,%x,%x,%x,%x" % p for p in planted]
    rc, out = _k8_compile_run(_K8_SCAN_C % {"STRUCT": struct_pcx(text), "SPAN": span, "SCAN": scan}, args, "scan")
    assert rc == 0, out
    m = re.match(r"RET=(-?\d+) DEV=(\d+) FN=(\d+) SEEN=(\d+) K8N=(\d+) MORE=(\d+) WHY=(.*) W=(\S*)$", out.strip())
    assert m, out
    return {"ret": int(m.group(1)), "dev": int(m.group(2)), "fn": int(m.group(3)), "seen": int(m.group(4)), "k8n": int(m.group(5)), "more": int(m.group(6)), "why": m.group(7),
            "w": [int(x, 16) for x in m.group(8).split(",") if x]}


def k8_laptop_space():
    """the laptop's own places as the kept rows give them: a host bridge at 00:00.0 (class 0x060000) and the two controllers (class 0x0c0330, a single-function header) with the command each row kept."""
    rows = k8_laptop_rows()
    sp = [(0, 0, 0x12378086, 0x060000, 0x00, 0x6)]
    sp += [(d, f, (did << 16) | vid, 0x0C0330, 0x00, cmd) for d, f, vid, did, cmd in rows]
    return rows, sp


def k8_report_checks(text):
    """the start line's source checks: pcx_report names each controller passed over BEFORE the present line, through the formatter, and the formatter's loop runs over the ones held."""
    i = text.index("static void pcx_report(struct lnx *L) {")
    j = text.index("\n}\n", i)
    body = text[i:j]
    if "pcx_k8_report(&L->pcx);" not in body:
        return False, "pcx_report does not name the controllers passed over"
    if body.index("pcx_k8_report(&L->pcx);") > body.index("pcx_report_one(L, &L->pcx);"):
        return False, "the passed-over lines stand after the present line"
    k = text.index("static void pcx_k8_report(")
    kb = text[k:text.index("\n}", k)]
    if "pcx_k8_say(b, x->k8w[i])" not in kb or "serial_puts(b)" not in kb:
        return False, "the report does not print each passed-over word through the formatter"
    return True, "ok"


class TestSh1K8TheBoxPresentsTheFirstUsbControllerThatAnswers(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if not __import__("shutil").which("gcc"):
            raise unittest.SkipTest("SKIP NO-TOOLS: a host compiler is needed")
        cls.text = _read(VMX_C)

    def test_the_laptops_kept_rows_are_read_from_the_kept_text_and_are_the_two_places_of_the_claim(self):
        rows = k8_laptop_rows()
        self.assertEqual(len(rows), 2)
        self.assertEqual([r[4] for r in rows], [0, 6], "the command each kept row holds: 0x0 for the first controller, 0x6 for the second")
        self.assertLess(rows[0][0], rows[1][0], "the first controller's device number is the lower: the scan meets it first")
        self.assertEqual(rows[0][4] & 2, 0, "the first row's memory decode is off")
        self.assertEqual(rows[1][4] & 2, 2, "the second row's memory decode is on")

    def test_a1_the_pick_passes_over_the_laptops_first_controller_and_takes_the_second(self):
        rows = k8_laptop_rows()
        words = [k8_word(d, f, c) for d, f, _v, _i, c in rows]
        self.assertEqual(k8_pick(self.text, words), 1)

    def test_a2_where_two_controllers_answer_the_first_is_taken(self):
        self.assertEqual(k8_pick(self.text, [k8_word(13, 0, 0x6), k8_word(20, 0, 0x7)]), 0)
        self.assertEqual(k8_pick(self.text, [k8_word(13, 0, 0x2), k8_word(20, 0, 0x6)]), 0, "bit 1 alone is the memory decode")
        self.assertEqual(k8_pick(self.text, [k8_word(13, 0, 0x5), k8_word(20, 0, 0x6)]), 1, "the I/O decode (bit 0) and bus master (bit 2) without bit 1 do not answer")

    def test_a3_where_every_match_is_off_none_is_taken(self):
        self.assertEqual(k8_pick(self.text, [k8_word(13, 0, 0x0), k8_word(20, 0, 0x4)]), -1)
        self.assertEqual(k8_pick(self.text, []), -1)

    def test_a4_one_match_that_answers_is_taken_and_none_is_passed_over(self):
        self.assertEqual(k8_pick(self.text, [k8_word(4, 0, 0x7)]), 0)

    def test_the_pick_reads_the_command_alone_never_the_place(self):
        self.assertEqual(k8_pick(self.text, [k8_word(0xFF, 7, 0x0000)]), -1, "a high device and function number with the decode off does not answer")
        self.assertEqual(k8_pick(self.text, [k8_word(0, 0, 0x0002)]), 0)

    def test_the_scan_over_the_laptops_own_places_passes_over_the_first_and_takes_the_second_and_writes_nothing(self):
        rows, sp = k8_laptop_space()
        d0, f0 = rows[0][0], rows[0][1]
        r = k8_scan(self.text, (d0, f0), sp)
        self.assertEqual((r["ret"], r["dev"], r["fn"], r["k8n"], r["more"]), (0, rows[1][0], rows[1][1], 1, 0))
        self.assertEqual(r["w"], [k8_word(d0, f0, rows[0][4])])

    def test_the_scan_where_every_match_is_off_holds_the_reason_the_first_place_and_seen(self):
        rows, sp = k8_laptop_space()
        off = [(d, f, i, c, h, 0) for d, f, i, c, h, _cmd in sp]
        r = k8_scan(self.text, (rows[0][0], rows[0][1]), off)
        self.assertEqual((r["ret"], r["seen"], r["dev"], r["fn"], r["k8n"]), (1, 1, rows[0][0], rows[0][1], 2))
        self.assertEqual(r["why"], K8_WHY)
        self.assertEqual(r["w"], [k8_word(rows[0][0], rows[0][1], 0), k8_word(rows[1][0], rows[1][1], 0)])
        self.assertIn(K8_WHY, self.text)

    def test_the_scan_where_two_answer_takes_the_first_and_passes_over_none(self):
        _rows, sp = k8_laptop_space()
        two = [(d, f, i, c, h, 0x7) for d, f, i, c, h, _cmd in sp]
        r = k8_scan(self.text, (13, 0), two)
        self.assertEqual((r["ret"], r["dev"], r["fn"], r["k8n"], r["more"], r["seen"]), (0, 13, 0, 0, 0, 0), "the first answers: nothing is passed over, nothing changes")

    def test_the_scan_where_one_answers_is_today_s_scan(self):
        sp = [(0, 0, 0x12378086, 0x060000, 0x00, 0x6), (4, 0, 0x01941033, 0x0C0330, 0x00, 0x7), (5, 0, 0x28138086, 0x010802, 0x00, 0x7)]
        r = k8_scan(self.text, (4, 0), sp)
        self.assertEqual((r["ret"], r["dev"], r["fn"], r["k8n"], r["more"]), (0, 4, 0, 0, 0))

    def test_the_scan_reads_on_by_the_loops_own_rules_a_multifunction_device_a_gap_and_a_function_that_is_not_a_controller(self):
        mf = 0x80
        sp = [(0, 0, 0x12378086, 0x060000, 0x00, 0x6),
              (5, 0, 0x1111, 0x0C0330, mf, 0x0), (5, 1, 0x2222, 0x020000, 0x00, 0x7), (5, 3, 0x3333, 0x0C0330, 0x00, 0x6),       # device 5: function 0 off, function 1 is not a controller, function 3 answers
              (9, 0, 0x4444, 0x0C0330, 0x00, 0x7)]
        r = k8_scan(self.text, (5, 0), sp)
        self.assertEqual((r["ret"], r["dev"], r["fn"], r["k8n"]), (0, 5, 3, 1))
        # a single-function device's later functions are never read (the loop's own rule): a controller planted at function 2 of a device whose function 0 has no multifunction bit is not met
        sp2 = [(0, 0, 0x12378086, 0x060000, 0x00, 0x6), (5, 0, 0x1111, 0x0C0330, 0x00, 0x0), (5, 2, 0x3333, 0x0C0330, 0x00, 0x7), (9, 0, 0x4444, 0x0C0330, 0x00, 0x7)]
        r2 = k8_scan(self.text, (5, 0), sp2)
        self.assertEqual((r2["ret"], r2["dev"], r2["fn"], r2["k8n"]), (0, 9, 0, 1), "the scan reads on at the next device")

    def test_more_than_eight_matches_all_off_the_first_eight_are_held_and_the_rest_counted(self):
        sp = [(0, 0, 0x12378086, 0x060000, 0x00, 0x6)] + [(d, 0, 0x1000 + d, 0x0C0330, 0x00, 0x0) for d in range(2, 2 + K8_N + 3)]
        r = k8_scan(self.text, (2, 0), sp)
        self.assertEqual((r["ret"], r["k8n"], r["more"]), (1, K8_N, 3))
        self.assertEqual(r["w"], [k8_word(2 + i, 0, 0) for i in range(K8_N)])

    def test_the_start_line_is_the_one_text_for_a_controller_passed_over_in_the_decimal_form_of_the_present_line(self):
        rows = k8_laptop_rows()
        d, f, _v, _i, c = rows[0]
        n, line = k8_say(self.text, k8_word(d, f, c))
        self.assertEqual(line, "BOX-PCI: passed over: controller=00:%d.%d class=0x0c0330 command=0x%04x (its memory decode is off, so it cannot answer; the box reads on and never turns it on)\n" % (d, f, c))
        self.assertEqual(n, len(line))
        self.assertIn("controller=00:13.0", line, "the laptop's 00:0d.0 reads 00:13.0 in the present line's decimal form")

    def test_the_report_names_each_one_before_the_present_line_and_the_check_can_fail(self):
        self.assertEqual(k8_report_checks(self.text), (True, "ok"))
        gone = self.text.replace("    pcx_k8_report(&L->pcx);", "    (void)0;", 1)
        self.assertNotEqual(gone, self.text)
        self.assertFalse(k8_report_checks(gone)[0], "THE SABOTAGE: the passed-over line left out reds the start-line case")
        late = self.text.replace("    pcx_k8_report(&L->pcx);", "", 1).replace("    pcx_report_one(L, &L->pcx);\n", "    pcx_report_one(L, &L->pcx);\n    pcx_k8_report(&L->pcx);\n", 1)
        self.assertFalse(k8_report_checks(late)[0], "a line after the present line is red")

    def test_the_sabotage_the_pick_put_back_to_take_the_first_match_whatever_its_command_reds_the_laptop_case(self):
        rows = k8_laptop_rows()
        words = [k8_word(d, f, c) for d, f, _v, _i, c in rows]
        self.assertEqual(k8_pick(self.text, words), 1)
        for name, m in (("the first match whatever its command", ("if (w[i] & 2u) { return (int)i; }", "if (1) { return (int)i; }")),
                        ("the I/O decode bit read as the answer", ("if (w[i] & 2u) { return (int)i; }", "if (w[i] & 1u) { return (int)i; }")),
                        ("the last match instead of the first", ("for (uint32_t i = 0; i < n; i++) { if (w[i] & 2u)", "for (uint32_t i = n; i > 0; i--) { if (w[i - 1u] & 2u)"))):
            got = k8_pick(self.text, words, mutate=m)
            self.assertNotEqual(got, 1, "mutant not caught: " + name)
        _rows, sp = k8_laptop_space()
        r = k8_scan(self.text, (rows[0][0], rows[0][1]), sp, mutate=("if (w[i] & 2u) { return (int)i; }", "if (1) { return (int)i; }"))
        self.assertEqual((r["dev"], r["k8n"]), (rows[0][0], 0), "under the sabotage the scan takes the first match and passes none over: the claim reds")

    def test_the_scan_and_the_helper_are_the_part_s_marked_lines_and_the_product_text_holds_no_second_data_write(self):
        text = self.text
        scan = k8_scan_text(text)
        self.assertNotRegex(scan, r"\bpcx_out[bwl]\b", "the scan holds no port write")
        for ln in scan.split("\n"):
            if ln.strip() and not ln.lstrip().startswith("/*"):
                self.assertIn("sh1_k8", ln, "an unmarked line in the scan")
        self.assertEqual(text.count("#if defined(PLANT_SH1_K8_FIRST_DECODE_OFF)"), 2, "the helper and its one call site stand under the lab word")
        h = text.index("static void pcx_k8_first_decode_off(void) {")
        hs = text[:h]
        self.assertTrue(hs.rstrip().endswith("*/") and "#if defined(PLANT_SH1_K8_FIRST_DECODE_OFF)" in hs[hs.rindex("C9-P3k END"):], "the helper stands after the last C9-P3k block, outside every one")
        for blk in regions(text):
            self.assertNotIn("pcx_k8_first_decode_off", blk, "the lab helper is outside every C9-P3k block")
            self.assertNotIn("pcx_outl(0xCFC", blk)
        self.assertEqual(len(re.findall(r"pcx_outl\(0xCFC,", p3f.strip_comments(text))), 2, "the P3M4D service's one and the lab helper's one: the helper is under the lab word alone")


# ═══════════════ AWIG-SH1 K11: THE WINDOW HOLDS THE CONTROLLER'S WHOLE LIST OF FURTHER REGISTERS (the pure step, the fit, the line and the walk, driven on the host) ═══════════════
K11_PREFIX = "the list of further registers cannot be read: "
K11_WHY = {"ones": K11_PREFIX + "a header reads all-ones", "mib": K11_PREFIX + "next passes 2 MiB", "pages": K11_PREFIX + "more than five further pages",
           "map": K11_PREFIX + "a page cannot be mapped", "align": K11_PREFIX + "the BAR is not aligned to it"}
K11_VBASE = 0x10000000000       # the harness's address for the first page: a page's address in the harness is this plus its offset in the BAR

_K11_STEP_C = r"""
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
%(STRUCT)s
%(SPAN)s
/* NO PORT WRITE, NO WRITE OF A REGISTER: a pure program. step OFF W0 W2 END | fit SIZE END BAR FOOT | say FIRST N END | named FOOT END (all hex) */
int main(int argc, char **argv) {
    uint32_t a[4]; for (int i = 2; i < argc && i < 6; i++) { a[i - 2] = (uint32_t)strtoul(argv[i], 0, 16); }
    if (strcmp(argv[1], "step") == 0) { uint32_t nx = 0xAAAAu, end = a[3]; pcx_k11_step(a[0], a[1], a[2], &nx, &end); printf("NEXT=%%x END=%%x\n", nx, end); return 0; }
    if (strcmp(argv[1], "fit") == 0) {
        struct pcx x; memset(&x, 0, sizeof x); x.size = strtoull(argv[2], 0, 16); x.k11end = (uint32_t)strtoul(argv[3], 0, 16); x.bar = strtoull(argv[4], 0, 16); x.foot = strtoull(argv[5], 0, 16);
        const char *w = pcx_k11_fit(&x); printf("SIZE=%%llx W=%%u WHY=%%s\n", (unsigned long long)x.size, x.k11w, w ? w : "-"); return 0; }
    if (strcmp(argv[1], "say") == 0) { char b[160]; uint32_t n = pcx_k11_say(b, a[0], a[1], a[2]); printf("%%u|%%s", n, b); return 0; }
    if (strcmp(argv[1], "named") == 0) { printf("%%d\n", pcx_k11_named(strtoull(argv[2], 0, 16), (uint32_t)strtoul(argv[3], 0, 16))); return 0; }
    return 9;
}
"""

_K11_WALK_C = r"""
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
%(STRUCT)s
%(SPAN)s
#define VBASE 0x10000000000ull
static struct { uint32_t off, val; } pw[600]; static int npw;
static uint64_t refuse[8]; static int nref;
static uint64_t maps[16]; static int nmaps, badread, nrd;
static uint64_t g_bar;
/* the harness's BAR: the planted words (an unplanted word reads zero); a map takes one page by its own call and is recorded; there is NO write function in this program, so a walk that wrote would not link */
static uint64_t mp(uint64_t phys) {
    uint64_t pg = (phys - g_bar) >> 12;
    if ((phys - g_bar) & 0xFFFull) { badread++; }
    for (int i = 0; i < nref; i++) { if (refuse[i] == pg) { maps[nmaps++] = pg; return 0; } }
    maps[nmaps++] = pg; return VBASE + (pg << 12);
}
static uint32_t rd(uint64_t va, uint32_t off) {
    uint64_t pg = (va - VBASE) >> 12; int held = (pg == 0);
    for (int i = 0; i < nmaps; i++) { if (maps[i] == pg) { held = 1; } }
    if (!held || (va & 0xFFFull) || off > 0xFFCu) { badread++; return 0; }
    nrd++;
    uint32_t o = (uint32_t)((pg << 12) + off);
    for (int i = 0; i < npw; i++) { if (pw[i].off == o) { return pw[i].val; } }
    return 0;
}
%(WALK)s
int main(int argc, char **argv) {
    struct pcx x; memset(&x, 0, sizeof x);
    g_bar = strtoull(argv[1], 0, 16); uint32_t hcc = (uint32_t)strtoul(argv[2], 0, 16);
    x.bar = g_bar; x.va = VBASE; x.foot = strtoull(argv[3], 0, 16); x.size = pcx_size_of(x.foot);
    for (int i = 4; i < argc; i++) {
        unsigned long long a, b;
        if (argv[i][0] == 'w' && sscanf(argv[i] + 1, "%%llx:%%llx", &a, &b) == 2) { pw[npw].off = (uint32_t)a; pw[npw].val = (uint32_t)b; npw++; }
        else if (argv[i][0] == 'r' && sscanf(argv[i] + 1, "%%llx", &a) == 1) { refuse[nref++] = a; }
        else { return 9; }
    }
    const char *why = pcx_k11_walk(&x, hcc, mp, rd);
    printf("WHY=%%s FIRST=%%x END=%%x N=%%u BADREAD=%%d RDS=%%d MAPS=", why ? why : "-", x.k11first, x.k11end, x.k11n, badread, nrd);
    for (int i = 0; i < nmaps; i++) { printf("%%llx,", (unsigned long long)maps[i]); }
    printf("\n");
    return 0;
}
"""


def k11_run(csrc, args, tag):
    rc, out = _k8_compile_run(csrc, args, tag)
    assert rc == 0, out
    return out


def k11_span(text, mutate=None):
    return k8_span(text, mutate)


def k11_step(text, off, w0, w2=0, end=0, mutate=None):
    out = k11_run(_K11_STEP_C % {"STRUCT": struct_pcx(text), "SPAN": k11_span(text, mutate)}, ["step", "%x" % off, "%x" % w0, "%x" % w2, "%x" % end], "k11step")
    m = re.match(r"NEXT=([0-9a-f]+) END=([0-9a-f]+)$", out.strip())
    assert m, out
    return int(m.group(1), 16), int(m.group(2), 16)


def k11_fit(text, size, end, bar, foot=0, mutate=None):
    out = k11_run(_K11_STEP_C % {"STRUCT": struct_pcx(text), "SPAN": k11_span(text, mutate)}, ["fit", "%x" % size, "%x" % end, "%x" % bar, "%x" % foot], "k11fit")
    m = re.match(r"SIZE=([0-9a-f]+) W=(\d+) WHY=(.*)$", out.strip())
    assert m, out
    return {"size": int(m.group(1), 16), "widened": int(m.group(2)), "why": m.group(3)}


def k11_say(text, first, n, end):
    out = k11_run(_K11_STEP_C % {"STRUCT": struct_pcx(text), "SPAN": k11_span(text)}, ["say", "%x" % first, "%x" % n, "%x" % end], "k11say")
    ln, _, line = out.partition("|")
    return int(ln), line


def k11_named(text, foot, end):
    return int(k11_run(_K11_STEP_C % {"STRUCT": struct_pcx(text), "SPAN": k11_span(text)}, ["named", "%x" % foot, "%x" % end], "k11named").strip())


def k11_walk_text(text):
    i = text.index("static const char *pcx_k11_walk(")
    j = text.index("\n", text.index("\n}", i) + 1)
    return text[i:j] + "\n"


def k11_walk(text, bar, hcc, foot, words, refused=(), mutate=None, mutate_span=None):
    """the walk over a planted BAR: words is {byte offset: dword}, refused the pages the body cannot map; returns the printed fields."""
    walk = k11_walk_text(text)
    if mutate is not None:
        a, b = mutate
        if walk.count(a) != 1:
            raise AssertionError("walk mutant anchor %r appears %d times" % (a[:60], walk.count(a)))
        walk = walk.replace(a, b)
    args = ["%x" % bar, "%x" % hcc, "%x" % foot] + ["w%x:%x" % (o, v) for o, v in sorted(words.items())] + ["r%x" % p for p in refused]
    out = k11_run(_K11_WALK_C % {"STRUCT": struct_pcx(text), "SPAN": k11_span(text, mutate_span), "WALK": walk}, args, "k11walk")
    m = re.match(r"WHY=(.*) FIRST=([0-9a-f]+) END=([0-9a-f]+) N=(\d+) BADREAD=(\d+) RDS=(\d+) MAPS=(\S*)$", out.strip())
    assert m, out
    return {"why": m.group(1), "first": int(m.group(2), 16), "end": int(m.group(3), 16), "n": int(m.group(4)), "badread": int(m.group(5)), "rds": int(m.group(6)),
            "maps": [int(x, 16) for x in m.group(7).split(",") if x]}


def k11_laptop():
    """the laptop's kept word and place for 00:14.0, read from the kept text (line 26: hccparams1; line 40: bar0): (hccparams1, bar0)."""
    lines = _read(LAPTOP_READ).split("\n")
    m1 = re.search(r"pci-xhci-legsup` bdf 00:14\.0, reach device, hccparams1 0x([0-9a-f]+)", lines[25])
    m2 = re.search(r"^P3G0C-SUMMARY: xhci 00:14\.0 .* bar0=0x([0-9a-f]+) ", lines[39])
    assert m1 and m2, (lines[25], lines[39])
    return int(m1.group(1), 16), int(m2.group(1), 16)


def k11_keep_bound():
    """the keep of SH1-K9's screen line, read from the product (body.h's define), so no figure is typed here."""
    m = re.search(r"#define SH1_K9_WHY\s+(\d+)u", _read(os.path.join(BODY_DIR, "serve.c")))
    assert m
    return int(m.group(1))


def k11_hdr(id_, nxt_dwords, rest=0):
    return (rest << 16) | (nxt_dwords << 8) | id_


def k11_chain(first, count, step_dwords):
    """a list of `count` headers of a kind the walk reads by header alone (id 3), each `step_dwords` after the last, the last with next 0: {offset: word} and the offsets."""
    offs = [first + i * 4 * step_dwords for i in range(count)]
    return {o: k11_hdr(3, step_dwords if i + 1 < count else 0) for i, o in enumerate(offs)}, offs


def k11_laptop_list(first):
    """the laptop's list as a plant: a legacy capability at `first` (two words), then two supported-protocol capabilities, the second with three speed words; returns the words and the list's end."""
    a, b = first + 0x10, first + 0x30
    words = {first: k11_hdr(1, 4), a: k11_hdr(2, 8, 0x0300), a + 8: 0x00000401, b: k11_hdr(2, 0, 0x0200), b + 8: 0x30000401}
    return words, b + 16 + 12


class TestSh1K11TheWindowHoldsTheControllersWholeListOfFurtherRegisters(unittest.TestCase):
    """AWIG-SH1 K11, on the host: the pure step, the window's fit, the start line and the walk over planted lists (A2 (1) to (4)); each refusal and the sabotage plants able to red a case."""

    @classmethod
    def setUpClass(cls):
        if not __import__("shutil").which("gcc"):
            raise unittest.SkipTest("SKIP NO-TOOLS: a host compiler is needed")
        cls.text = _read(VMX_C)
        cls.hcc, cls.bar = k11_laptop()
        cls.first = (cls.hcc >> 16) << 2

    # ── the laptop's kept word ──
    def test_the_laptops_kept_word_names_its_list_at_the_byte_the_kept_text_says(self):
        self.assertEqual(self.first, 0x8000, "the kept read: xECP 0x2000 dwords is byte 0x8000 (the kept text, line 60)")
        self.assertEqual(self.bar & 0xFFFF, 0, "the laptop's BAR0 is aligned to 0x10000")

    def test_a2_1_the_window_covers_the_laptops_list_to_its_end_and_the_line_is_formed(self):
        words, end = k11_laptop_list(self.first)
        foot = 0x2104                                        # a planted footprint far below the list (the kept rows hold none of the laptop's other words)
        r = k11_walk(self.text, self.bar, self.hcc, foot, words)
        self.assertEqual((r["why"], r["first"], r["n"], r["end"]), ("-", self.first, 3, end))
        self.assertEqual(r["badread"], 0)
        self.assertEqual(r["maps"], [self.first >> 12], "the list lies in one page past the first: that page is mapped once, by its own call")
        size = k11_fit(self.text, 0x4000, r["end"], self.bar, foot)
        self.assertEqual((size["why"], size["widened"]), ("-", 1))
        self.assertGreaterEqual(size["size"], end, "the window covers the list's end")
        self.assertEqual(size["size"] & (size["size"] - 1), 0, "a power of two")
        self.assertLess(size["size"] // 2, end, "and the smallest that does")
        self.assertEqual(self.bar & (size["size"] - 1), 0, "the laptop's BAR is aligned to it")
        self.assertEqual(k11_named(self.text, foot, r["end"]), 1)
        n, line = k11_say(self.text, r["first"], r["n"], r["end"])
        self.assertEqual(line, "BOX-PCI-LIST: first=0x%x headers=%d end=0x%x (the window covers the controller's list of further registers, read to its end)\n" % (r["first"], r["n"], r["end"]))
        self.assertEqual(n, len(line))
        self.assertTrue(line.startswith("BOX-PCI-LIST: first=0x8000 headers=3 end=0x"), line)

    def test_the_list_line_is_not_a_form_of_any_other_start_line(self):
        _n, line = k11_say(self.text, 0x8000, 3, 0x803c)
        for rx in (BOXPCI_RE,):
            self.assertIsNone(rx.search(line))
        self.assertNotIn("BOX-PCI-WINDOW", line)
        self.assertEqual(re.match(r"^(BOX[A-Z0-9-]*):", line).group(1), "BOX-PCI-LIST", "its own kind")

    # ── the lab's word: the list inside the footprint, no change, no line ──
    def test_a2_3_the_labs_word_with_its_list_at_0x20_and_0x30_leaves_the_size_and_adds_no_line(self):
        foot = 0x2104                                        # the lab's kept footprint (pcx_footprint's own check above)
        words = {0x20: k11_hdr(2, 4, 0x0300), 0x28: 0x00000401, 0x30: k11_hdr(2, 0, 0x0200), 0x38: 0x00000401}
        r = k11_walk(self.text, 0xfebb4000, 0x00080001, foot, words)
        self.assertEqual((r["why"], r["first"], r["n"], r["end"], r["maps"], r["badread"]), ("-", 0x20, 2, 0x40, [], 0), "inside the first page: no further page is mapped")
        size = k11_fit(self.text, 0x4000, r["end"], 0xfebb4000, foot)
        self.assertEqual((size["size"], size["widened"], size["why"]), (0x4000, 0, "-"))
        self.assertEqual(k11_named(self.text, foot, r["end"]), 0, "no line where the list lies inside the footprint")

    def test_a_word_that_names_no_list_leaves_everything_as_it_was(self):
        r = k11_walk(self.text, self.bar, 0x00000001, 0x2104, {})
        self.assertEqual((r["why"], r["first"], r["n"], r["end"], r["maps"], r["rds"]), ("-", 0, 0, 0, [], 0), "no read, no map")
        self.assertEqual(k11_named(self.text, 0x2104, 0), 0)

    # ── the pure step ──
    def test_the_step_gives_the_next_header_and_the_end_each_kind_names(self):
        self.assertEqual(k11_step(self.text, 0x8000, k11_hdr(1, 4)), (0x8010, 0x8008), "a legacy-support capability: its two words")
        self.assertEqual(k11_step(self.text, 0x8010, k11_hdr(2, 8), 0x00000401), (0x8030, 0x8020), "a supported-protocol capability: its four words")
        self.assertEqual(k11_step(self.text, 0x8030, k11_hdr(2, 0), 0x30000401), (0, 0x8030 + 16 + 12), "and its speed words, three by bits 31:28 of word 2; next 0 ends the list")
        self.assertEqual(k11_step(self.text, 0x8030, k11_hdr(2, 0), 0xF0000401), (0, 0x8030 + 16 + 60), "fifteen speed words")
        self.assertEqual(k11_step(self.text, 0x8040, k11_hdr(10, 3)), (0x804C, 0x8040 + 0x24), "a debug capability: its control word, 0x20 bytes after its header (board :11385 (3))")
        self.assertEqual(k11_step(self.text, 0x8044, k11_hdr(3, 0)), (0, 0x8048), "a capability of another kind: its header alone")
        self.assertEqual(k11_step(self.text, 0x8000, k11_hdr(3, 1), 0, 0x9000), (0x8004, 0x9000), "the end is only raised, never lowered")

    def test_the_step_reads_word_2_only_for_a_supported_protocol_capability(self):
        self.assertEqual(k11_step(self.text, 0x8000, k11_hdr(1, 0), 0xF0000000), (0, 0x8008))
        self.assertEqual(k11_step(self.text, 0x8000, k11_hdr(3, 0), 0xF0000000), (0, 0x8004))

    # ── the fit ──
    def test_the_fit_widens_to_the_smallest_power_of_two_over_the_end_and_never_shrinks(self):
        self.assertEqual(k11_fit(self.text, 0x4000, 0x3000, 0xfebb4000)["size"], 0x4000)
        self.assertEqual(k11_fit(self.text, 0x4000, 0x4000, 0xfebb4000)["size"], 0x4000, "an end that is the size's own is covered")
        w = k11_fit(self.text, 0x4000, 0x4001, 0xfebb4000)
        self.assertEqual((w["size"], w["widened"]), (0x8000, 1))
        self.assertEqual(k11_fit(self.text, 0x4000, 0x803c, 0x6003220000)["size"], 0x10000)
        self.assertEqual(k11_fit(self.text, 0x10000, 0x803c, 0x6003220000)["widened"], 0)

    def test_a2_2_a_bar_not_aligned_to_the_widened_size_is_refused_with_its_reason_and_a_size_that_was_not_widened_is_left_to_the_old_check(self):
        r = k11_fit(self.text, 0x4000, 0x803c, 0x6003228000, 0x2104)
        self.assertEqual(r["why"], K11_WHY["align"])
        self.assertEqual(k11_fit(self.text, 0x4000, 0x20, 0xfebb4000 + 0x1000)["why"], "-", "not widened: the footprint's own alignment check (unmarked, after this one) keeps that reason")

    # ── the refusals ──
    def test_a2_2_a_header_that_reads_all_ones_refuses_and_names_it(self):
        words, _end = k11_laptop_list(self.first)
        words[self.first + 0x10] = 0xFFFFFFFF
        r = k11_walk(self.text, self.bar, self.hcc, 0x2104, words)
        self.assertEqual(r["why"], K11_WHY["ones"])
        w2 = k11_laptop_list(self.first)[0]
        w2[self.first + 0x10 + 8] = 0xFFFFFFFF                # word 2 of a supported-protocol capability that does not answer
        self.assertEqual(k11_walk(self.text, self.bar, self.hcc, 0x2104, w2)["why"], K11_WHY["ones"])
        self.assertEqual(k11_walk(self.text, self.bar, 0xFFFFFFFF, 0x2104, {})["why"], K11_WHY["ones"], "HCCPARAMS1 itself all-ones: the controller does not answer")

    def test_a2_2_a_next_that_would_pass_2_mib_refuses_the_ceiling_is_unreachable_by_value_so_the_case_is_driven_with_it_lowered(self):
        # BY VALUE the ceiling cannot be reached: the first header is at most 4 * 0xFFFF, each step at most 0x3FC, and the five pages refuse first. The guard is driven in a scratch copy with its literal lowered.
        words, offs = k11_chain(0x8000, 3, 4)                  # headers at 0x8000, 0x8010, 0x8020
        low = ("0x200000u", "0x8014u")
        r = k11_walk(self.text, self.bar, self.hcc, 0x2104, words, mutate=low)
        self.assertEqual(r["why"], K11_WHY["mib"])
        self.assertEqual(k11_walk(self.text, self.bar, self.hcc, 0x2104, words)["why"], "-", "with the real ceiling the same list is read")

    def test_a2_2_the_pages_are_the_bound_a_list_of_more_than_the_bodys_own_sixteen_headers_is_read_to_its_end_and_one_that_passes_five_further_pages_is_refused(self):
        sixteen = int(re.search(r"#define PG_XH_MAXHDR\s+(\d+)u", _read(os.path.join(BODY_DIR, "diskcheck.c"))).group(1))
        words, offs = k11_chain(0x8000, sixteen + 24, 1)       # more than the body's own bound, all in one page
        r = k11_walk(self.text, self.bar, self.hcc, 0x2104, words)
        self.assertEqual((r["why"], r["n"], r["end"], r["maps"]), ("-", sixteen + 24, offs[-1] + 4, [8]), "read to its end: no count of headers refuses")
        # a long hop list: each header 0xFF dwords (0x3FC bytes) after the last; the pages it touches are the bound
        pages = lambda offs_: sorted({o >> 12 for o in offs_})
        ok, bad = None, None
        for n in range(2, 80):
            _w, o = k11_chain(0x8000, n, 0xFF)
            if len(pages(o)) > 5 and bad is None:
                bad = n
                ok = n - 1
                break
        words_ok, offs_ok = k11_chain(0x8000, ok, 0xFF)
        words_bad, offs_bad = k11_chain(0x8000, bad, 0xFF)
        self.assertEqual(len(pages(offs_ok)), 5, "the longest list that stays in five further pages")
        r_ok = k11_walk(self.text, self.bar, self.hcc, 0x2104, words_ok)
        self.assertEqual((r_ok["why"], r_ok["n"], len(r_ok["maps"]), r_ok["badread"]), ("-", ok, 5, 0), "five further pages are read to the end")
        self.assertEqual(sorted(r_ok["maps"]), pages(offs_ok), "each page once, by its own call")
        r_bad = k11_walk(self.text, self.bar, self.hcc, 0x2104, words_bad)
        self.assertEqual(r_bad["why"], K11_WHY["pages"], "the sixth further page is the bound")

    def test_a2_2_a_page_the_body_cannot_map_refuses_and_a_list_in_the_first_page_needs_no_map(self):
        words, _offs = k11_chain(0x8000, 2, 0xFF)              # 0x8000, 0x83FC: page 8
        self.assertEqual(k11_walk(self.text, self.bar, self.hcc, 0x2104, words, refused=[8])["why"], K11_WHY["map"])
        words2, offs2 = k11_chain(0x0FF0, 3, 3)                # 0xFF0, 0xFFC, 0x1008: the third in page 1
        r = k11_walk(self.text, self.bar, 0x00000001 | ((0x0FF0 >> 2) << 16), 0x2104, words2, refused=[1])
        self.assertEqual((r["why"], r["maps"]), (K11_WHY["map"], [1]))
        r2 = k11_walk(self.text, self.bar, 0x00000001 | ((0x0FF0 >> 2) << 16), 0x2104, words2)
        self.assertEqual((r2["why"], r2["maps"], r2["n"]), ("-", [1], 3), "the first two headers stand in the first page (no map), the third in page 1 (one map)")

    def test_word_2_of_a_supported_protocol_capability_that_crosses_into_the_next_page_is_mapped_by_its_own_call(self):
        words = {0x0FF8: k11_hdr(2, 0, 0x0300), 0x1000: 0x00000401}      # the header in the first page, its word 2 (header + 8) in page 1
        r = k11_walk(self.text, self.bar, 0x00000001 | ((0x0FF8 >> 2) << 16), 0x2104, words)
        self.assertEqual((r["why"], r["maps"], r["end"], r["badread"]), ("-", [1], 0x0FF8 + 16, 0))

    def test_every_refusal_reason_is_under_the_keeps_bound(self):
        keep = k11_keep_bound()
        for k, why in K11_WHY.items():
            self.assertLessEqual(len(why.encode()), keep, k)
            self.assertIn('"%s"' % why, self.text, "the reason stands in the product text as one literal: " + k)

    # ── the walk reads only ──
    def test_the_walk_and_the_real_read_hold_no_write(self):
        w = k11_walk_text(self.text)
        self.assertNotRegex(w, r"\bpcx_out[bwl]\b|\bout[bwl]\b|vmm_unmap")
        self.assertNotRegex(w, r"\*\s*\(\s*volatile")
        i = self.text.index("static uint32_t pcx_k11_rd(")
        rd = self.text[i:self.text.index("\n", i)]
        self.assertEqual(re.findall(r"\*\(volatile uint32_t \*\)\(uintptr_t\)\(va \+ off\)", rd), ["*(volatile uint32_t *)(uintptr_t)(va + off)"])
        self.assertNotRegex(rd, r"\)\s*=[^=]", "a read, never a store")
        for ln in w.split("\n"):
            if ln.strip() and not ln.lstrip().startswith("/*") and not ln.lstrip().startswith("*"):
                self.assertIn("sh1_k11", ln, "an unmarked line in the walk")

    # ── the line's place and the call sites ──
    def test_the_report_puts_the_list_line_between_the_present_line_and_the_windows_and_only_where_the_end_lies_past_the_footprint(self):
        i = self.text.index("static void pcx_report_one(")
        body = self.text[i:self.text.index("\n}\n", i)]
        a, b, c = body.index('serial_puts("BOX-PCI: host-bridge=")'), body.index("pcx_k11_say("), body.index('serial_puts("BOX-PCI-WINDOW: BAR0=")')
        self.assertTrue(a < b < c)
        self.assertIn("if (pcx_k11_named(x->foot, x->k11end))", body)

    def test_the_reach_walks_before_the_size_and_fits_after_it_and_before_the_two_old_checks(self):
        i = self.text.index("static void pcx_reach(")
        body = self.text[i:self.text.index("\n}\n", i)]
        w, s, f = body.index("pcx_k11_walk(x, r[4], pcx_k11_map, pcx_k11_rd)"), body.index("x->size = pcx_size_of(x->foot);"), body.index("pcx_k11_fit(x)")
        big, al = body.index("the derived BAR size is over 2 MiB"), body.index("BAR0 is not aligned to its derived size")
        self.assertTrue(body.index("x->foot = pcx_foot_of(") < w < s < f < big < al)
        self.assertIn("if (cls == PCX_CLS_XHCI)", body[w - 60:w], "the xHCI class alone: the NVM Express form reads no list")

    # ── the sabotage plants: each leaves a case red ──
    def test_sabotage_the_walk_left_out_so_the_size_comes_from_the_footprint_alone_reds_case_1(self):
        words, end = k11_laptop_list(self.first)
        mut = ("x->k11first = first; x->k11end = end; x->k11n = nh;", "x->k11first = first; x->k11end = 0; x->k11n = nh;")
        r = k11_walk(self.text, self.bar, self.hcc, 0x2104, words, mutate=mut)
        self.assertNotEqual(r["end"], end, "case 1 reds: the list's end is not held")
        self.assertEqual(k11_fit(self.text, 0x4000, r["end"], self.bar, 0x2104)["size"], 0x4000, "and the window is the footprint's alone: it leaves the list outside")
        self.assertEqual(k11_walk(self.text, self.bar, self.hcc, 0x2104, words)["end"], end, "the restored walk is green")

    def test_sabotage_the_refusals_left_out_each_reds_its_case(self):
        words, _end = k11_laptop_list(self.first)
        words[self.first + 0x10] = 0xFFFFFFFF
        gone = ('if (w[got] == 0xFFFFFFFFu) { return "%s"; }' % K11_WHY["ones"], "if (0) { return 0; }")
        self.assertNotEqual(k11_walk(self.text, self.bar, self.hcc, 0x2104, words, mutate=gone)["why"], K11_WHY["ones"], "a size guessed: the all-ones header refuses nothing")
        wmap, _o = k11_chain(0x8000, 2, 0xFF)
        nomap = ('if (v == 0u) { return "%s"; }' % K11_WHY["map"], "if (0) { return 0; }")
        self.assertNotEqual(k11_walk(self.text, self.bar, self.hcc, 0x2104, wmap, refused=[8], mutate=nomap)["why"], K11_WHY["map"])
        self.assertEqual(k11_walk(self.text, self.bar, self.hcc, 0x2104, wmap, refused=[8])["why"], K11_WHY["map"], "restored: refused")
        lo = ("0x200000u", "0x8014u")
        wmib, _o = k11_chain(0x8000, 3, 4)
        self.assertEqual(k11_walk(self.text, self.bar, self.hcc, 0x2104, wmib, mutate=("o + 4u > 0x200000u", "o + 4u > 0x8014u"))["why"], K11_WHY["mib"])
        self.assertNotEqual(k11_walk(self.text, self.bar, self.hcc, 0x2104, wmib, mutate=("o + 4u > 0x200000u", "0"))["why"], K11_WHY["mib"], "the ceiling left out: no refusal")
        # the page bound: with the count lowered to four the longest five-page list is refused (a bound of five is what the case reds on)
        n4 = next(n for n in range(2, 80) if len({o >> 12 for o in k11_chain(0x8000, n, 0xFF)[1]}) == 4)      # a list that touches four further pages: inside the bound of five, past a bound lowered to three
        words_ok, _offs = k11_chain(0x8000, n4, 0xFF)
        low = k11_walk(self.text, self.bar, self.hcc, 0x2104, words_ok, mutate_span=("#define PCX_K11_PAGES 5u", "#define PCX_K11_PAGES 3u"))
        self.assertEqual(low["why"], K11_WHY["pages"])
        self.assertEqual(k11_walk(self.text, self.bar, self.hcc, 0x2104, words_ok)["why"], "-")
        # the alignment refusal left out
        self.assertEqual(k11_fit(self.text, 0x4000, 0x803c, 0x6003228000, mutate=("x->k11w && (x->bar & (x->size - 1ull))", "0"))["why"], "-", "left out: a misaligned BAR is accepted")


if __name__ == "__main__":
    unittest.main()
