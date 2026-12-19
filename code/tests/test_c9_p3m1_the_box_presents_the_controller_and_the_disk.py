# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: test · OS-architecture and hardware
# virtualisation vocabulary as in the Qubes/Xen/seL4 literature (a hardware-virtualised stock Linux guest under a
# freestanding body; the PCI bus the body presents to the guest, grown from one function, the USB host controller, to two, the
# USB host controller and an NVM Express storage controller, both delivering their interrupt on the one legacy line the body
# already wires; a static /init that loads the kernel's driver modules from a cpio, waits for the device nodes and reads their
# first sectors). NON-GOAL: no offensive capability. Built and booted in the lab guest's nested qemu only, never on real
# hardware, never a host kernel load; the controllers, the stick and the disk are the lab's EMULATED devices, both images
# mounted read only. The planted differences are REAL alternate compiled builds (-DPLANT_BOX_*), scratch copies of text and
# mutations of kept serials. Validated by building and reading a real booted body (governance-work-method). Full
# declaration: SCOPE-STATEMENT.md.
"""C9-P3m1-THE-BOX-PRESENTS-THE-USB-CONTROLLER-AND-THE-DISK-TOGETHER-ON-ONE-WIRED-LINE-AND-THE-STOCK-KERNEL-READS-BOTH
(planning/exec/C9-P3m1-THE-BOX-PRESENTS-THE-USB-CONTROLLER-AND-THE-DISK-TOGETHER-ON-ONE-WIRED-LINE-AND-THE-STOCK-KERNEL-READS-BOTH.md,
plan sha256 53105e48b74ba7c250ea180bb10d9976cc3ddf64af6e570344b03b0049e9034c; archi :7221 binding ruling; the findings of C9-P3m0).

  THE CONDITIONS (pre-registered in the plan, section 3 A2, fixed at the first boot, never loosened). The stage is the stock kernel on the finished box with
  `-device qemu-xhci -device usb-storage,drive=stick` and `-device nvme,drive=nvme0,serial=...,addr=0x8` (the disk on the slot that routes to line 11):
      D-a  the console holds `usb 2-1: new SuperSpeed`, `[sda] Attached SCSI disk`, `nvme nvme0: pci function`, `1/0/0 default/read/poll queues`,
           `/dev/sda found` and `/dev/nvme0n1 found`, then BOTH sector lines with read=512 and a first32 that is the hex of the stick's text and of GOVOS-P3M0
      D-b  the box's report line `BOX-IRQ-DEV: line=11 ...` equal and nonzero, and the guest's interrupt row for line 11 names both `xhci-hcd:usb1` and
           `nvme0q0` (two H3-IRQ rows, the second not below the first)
      D-c  the one stop is the guest's own HLT, no undeclared access, `BOX-END ... refused=` equal to the figure the product box's xHCI-only boots give (100),
           and `BOX-PCI:` and `BOX-PCI-IRQ:` twice each
      D-d  elapsed under the stage's ceiling, PROVISIONAL at 200 s for the first run, then DERIVED by the repeat rule (the watched run's elapsed x 2, next 10 s)
  THE RULED CHOICE (archi :7221, binding): a second function whose REAL interrupt-line byte differs from the wired line is NOT PRESENTED, the box's report names
  the mismatch; never presented-but-unwired. The lab shape where the disk's real line is 10 (its default slot, no addr=) reads: the stick stage passes, the
  disk's lines are absent, the report says `not presented`. A PLANT build (-DPLANT_BOX_SECOND_UNWIRED) restores presented-but-unwired and the same boot reads
  RED at the disk's lines with the serial ending at the ceiling (the spike's Q4 shape, which the spike's own kept serial raw-q4-serial.txt also shows).

  THE ANCHORS are regexes over the kernel's and the init's lines WITHOUT the init's `H3-` tag: the UART interleaves two writers, so a held line can be cut
  mid-token. They are run on the HELD serials first (TestTheAnchorsOnTheHeldSerials). A harness header line begins `# ` and is never a boot line.

  The pure parts (the anchors on the held and kept serials, the source checks of vmx.c, the fixture recovery, the images, the mutations of kept serials) run on
  the host; the boots are guest-gated and skip when the pinned guest is not reachable over SSH, including under the host per-module sweep's `nossh` shim and
  AWIGOS_GUEST_BLOCKED=1. The boots reuse the P3e module's driver (a separate copy, its own work folder): its lock, own pidfile and own-pid stop, one nested boot
  at a time under the shared guard (body_boot_guard); this module spells no qemu command of its own.

Usage (guest-driven, from the repo root; one boot class at a time under both host locks):
    AWIGOS_P3M1_KEEP=1 PYTHONPATH=src:tests python3 -m unittest tests.test_c9_p3m1_the_box_presents_the_controller_and_the_disk.TestA2BothStage -v
    (AWIGOS_P3M1_KEEP=1 keeps the boot's serial as evidence S-<tag>.txt)
"""
import glob
import hashlib
import importlib.util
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
if HERE not in sys.path:
    sys.path.append(HERE)
import rebase_pin  # noqa: E402  (AWIG-RENAME-BULK: the commit the renamed tree began from)
import era_base  # noqa: E402  (AWIG-RENAME-R1: the base-commit read, tests/era_base.py)

import test_c9_p3e_a_linux_kernel_runs_in_the_box as p3e  # noqa: E402  the driver (a separate copy is loaded below), the row readers
import test_c9_p3k_the_box_presents_the_controller as p3k  # noqa: E402  the pure span and the struct, to compile and drive
import test_c9_p3l_the_stock_kernel_binds_the_driver as p3l  # noqa: E402  the anchors, the stick image and the report reader this unit shares
import pin_family  # noqa: E402  the family's one cut of a unit's marked regions (C9-MAINT-44, C9-MAINT-55)

EVID_DIR = os.path.join(ROOT, "planning", "evidence",
                        "C9-P3m1-THE-BOX-PRESENTS-THE-USB-CONTROLLER-AND-THE-DISK-TOGETHER-ON-ONE-WIRED-LINE-AND-THE-STOCK-KERNEL-READS-BOTH")
EVID = os.environ.get("AWIGOS_P3M1_EVID") or EVID_DIR
FIXTURE = os.path.join(HERE, "fixtures", "c9_p3m1_linux")
P3L_FIXTURE = os.path.join(HERE, "fixtures", "c9_p3l_linux")
VMX_C = os.path.join(ROOT, "src", "awigos", "body", "vmx.c")
BODY_DIR = os.path.join(ROOT, "src", "awigos", "body")
P3M0 = os.path.join(ROOT, "planning", "evidence", "C9-P3m0-WHAT-THE-STOCK-KERNEL-DOES-FIRST-TO-AN-NVME-DISK-ON-THE-FINISHED-BOX-ON-THE-OLD-WIRE-SPIKE")
HELD_Q1 = os.path.join(P3M0, "raw-q1-serial.txt")     # the unmodified box, the disk not presented (the spike's Q1)
HELD_Q4 = os.path.join(P3M0, "raw-q4-serial.txt")     # both presented, the disk's real line 10 and only line 11 wired: the stop at the ceiling (the spike's Q4)
HELD_Q4B = os.path.join(P3M0, "raw-q4b-serial.txt")   # both presented, both on line 11 (the lab's addr=0x8): both complete (the spike's Q4b)
P3M0_Q4B_SCRIPT = os.path.join(P3M0, "clone-q4b-script-only.diff.txt")
P3L_EVID = p3l.EVID_DIR

WD = "/tmp/p3m1-linux"                 # the guest's scratch folder of this module (removed at tearDownModule)
REFUSED_EXPECT = 100                   # D-c: the product box's xHCI-only boots end `BOX-END ... refused=100` (every held boot: A0 (ii))
PROVISIONAL_S = 200                    # D-d: the first run, LABELLED an estimate (the spike's Q4b took 50.51 s on its clone, a different box)
BOTH_ELAPSED_S = 49.7                  # the watched run's measured elapsed (S-both.txt, 20:01 to 20:02: ended=marker); the repeat ceiling derives from it: 100 s
NVME_IMAGE_SHA256 = "48688da8e9227a67d7dddf7f55478a85ae7cf5432f74fbaab36657e326825dad"      # the spike's image (2048 sectors), regenerated here and equal
NVME_SECTOR0_SHA256 = "b9d99377b674391c4e15820cd7f4c83879ca9ed71be050359330f09ba66c4ba4"
NVME_SERIAL = "P3M1"

derive10 = p3l.derive10
boot_lines = p3l.boot_lines
first_after = p3l.first_after
drop_line = p3l.drop_line
report_counts = p3l.report_counts
stick_image = p3l.stick_image


def ceiling():
    return PROVISIONAL_S if BOTH_ELAPSED_S is None else derive10(BOTH_ELAPSED_S)


def _read(path):
    with open(path, encoding="utf-8", errors="replace") as f:
        return f.read()


def _w(path, data, mode="w"):
    with open(path, mode) as f:
        f.write(data)


def _r(path):
    with open(path, "rb") as f:
        return f.read()


def kept(name):
    return _read(os.path.join(EVID, name))


def nvme_image():
    """The 2048-sector disk image of the C9-P3m0 spike: sector 0 the text GOVOS-P3M0 zero-padded; sector n 'GOVOS-P3M0-SECTOR<nnnn>' zero-padded; no 0x55 0xAA."""
    out = bytearray()
    for n in range(2048):
        s = bytearray(512)
        t = b"GOVOS-P3M0" if n == 0 else b"GOVOS-P3M0-SECTOR%04d" % n
        s[:len(t)] = t
        out += s
    return bytes(out)


# ═══════════════════════════ the conditions over a serial: each printed MET or NOT MET with its line numbers ═══════════════════════════
SEC_RE = r"-SECTOR /dev/%s read=512 first32=([0-9a-f]{64})"
IRQ_ROW_RE = re.compile(r"\b11: +(\d+) +XT-PIC +(\S.*)$")
BOXPCI_PRESENTED_RE = re.compile(r"^BOX-PCI: host-bridge=", re.M)
BOXPCI_NOT_RE = re.compile(r"^BOX-PCI: not presented: (.*)$", re.M)
BOXPCI_IRQ_RE = re.compile(r"^BOX-PCI-IRQ: slot=00:(\d+)\.(\d+) shadow interrupt-line byte=(\d+) pin=(\d+)$", re.M)
WIRE_RE = re.compile(r"^BOX-IRQ-WIRE: line=(\d+) ", re.M)


STAMP_RE = re.compile(r"\[ *\d+\.\d{6}\]")


def healed_lines(serial):
    """[(1-based file line number, text)] of the boot lines with the init's lines MENDED where the UART's two writers cut one. The box prefixes every console line with `GCON: `
    and the kernel's whole lines can land in the middle of the init's one-burst line (a kept boot of this unit holds `GCON: H3-WAIT /dev/sda fo[    3.675578]  sda:`, a kernel line,
    then `GCON: und after 1200 ms`). A box line that is not a kernel line (it does not begin with the kernel's `[<seconds>]` stamp) and carries a stamp later is an init HEAD: the text
    before the stamp is kept, the kernel text after it stays a line of its own; the next box line that has no stamp and does not begin a whole init line continues it. The mended line
    carries the head's line number. A head with no continuation, a continuation with no head, and every line that was whole are left as they were."""
    out, pending = [], None
    for n, ln in boot_lines(serial):
        if not ln.startswith("GCON: "):
            if pending:
                out.append((pending[0], "GCON: " + pending[1]))
                pending = None
            out.append((n, ln))
            continue
        body = ln[6:]
        m = STAMP_RE.search(body)
        if body.startswith("["):
            out.append((n, ln))
        elif m:
            pending = (pending[0] if pending else n, (pending[1] if pending else "") + body[:m.start()])
            out.append((n, "GCON: " + body[m.start():]))
        elif pending and not body.startswith(("H3-", "INIT-LINE")):
            out.append((pending[0], "GCON: " + pending[1] + body))
            pending = None
        else:
            if pending:
                out.append((pending[0], "GCON: " + pending[1]))
                pending = None
            out.append((n, ln))
    if pending:
        out.append((pending[0], "GCON: " + pending[1]))
    return out


def heard(serial, rx):
    """True when a mended boot line matches rx."""
    return any(re.search(rx, ln) for _, ln in healed_lines(serial))


def _sector(lines, dev):
    for n, ln in lines:
        m = re.search(SEC_RE % dev, ln)
        if m:
            return n, m.group(1)
    return 0, None


def pieces(serial):
    """Every line D-a names, by its line number (0 = absent), the two sector lines' first32 beside them. Read over the MENDED lines (healed_lines)."""
    lines = healed_lines(serial)
    p = {
        "usb": first_after(lines, r"usb 2-1: new SuperSpeed"),
        "wait_sda": first_after(lines, r"/dev/sda found after \d+ ms"),
        "sda": first_after(lines, r"\[sda\] Attached SCSI disk"),
        "nvme": first_after(lines, r"nvme nvme0: pci function"),
        "queues": first_after(lines, r"nvme nvme0: 1/0/0 default/read/poll queues"),
        "wait_nvme": first_after(lines, r"/dev/nvme0n1 found after \d+ ms"),
    }
    p["sec_sda"], p["first32_sda"] = _sector(lines, "sda")
    p["sec_nvme"], p["first32_nvme"] = _sector(lines, "nvme0n1")
    return p


STICK_PIECES = ("usb", "wait_sda", "sda", "sec_sda")
DISK_PIECES = ("nvme", "queues", "wait_nvme", "sec_nvme")


def first_missing_disk_piece(p):
    for k in DISK_PIECES:
        if not p[k]:
            return k
    return None


def cond_a(serial, tag="D-a"):
    p = pieces(serial)
    stick_ok = p["first32_sda"] is not None and p["first32_sda"] == stick_image()[:32].hex() and p["first32_sda"].startswith(b"GOVOS-P3H3".hex())
    disk_ok = p["first32_nvme"] is not None and p["first32_nvme"] == nvme_image()[:32].hex() and p["first32_nvme"].startswith(b"GOVOS-P3M0".hex())
    ordered = bool(p["sec_sda"] and p["sec_nvme"] and p["wait_sda"] and p["wait_nvme"] and p["sec_sda"] > p["wait_sda"] and p["sec_sda"] > p["wait_nvme"]
                   and p["sec_nvme"] > p["wait_sda"] and p["sec_nvme"] > p["wait_nvme"])         # both sector lines after both waits
    ok = all(p[k] for k in ("usb", "wait_sda", "sda", "nvme", "queues", "wait_nvme", "sec_sda", "sec_nvme")) and stick_ok and disk_ok and ordered
    why = ("usb 2-1 :%d, sda found :%d, [sda] attached :%d, nvme pci function :%d, queues :%d, nvme0n1 found :%d, sda sector :%d (first32 %s), nvme sector :%d (first32 %s), "
           "both sectors after both waits %s (0 = absent)" % (
               p["usb"], p["wait_sda"], p["sda"], p["nvme"], p["queues"], p["wait_nvme"], p["sec_sda"],
               "= the stick's" if stick_ok else "absent or not the stick's", p["sec_nvme"], "= GOVOS-P3M0, the disk's" if disk_ok else "absent or not the disk's",
               "yes" if ordered else "NO"))
    return (tag, ok, why)


def irq_rows(serial):
    """[(line number, count, names)] of the guest's interrupt rows for line 11."""
    out = []
    for n, ln in healed_lines(serial):
        m = IRQ_ROW_RE.search(ln)
        if m:
            out.append((n, int(m.group(1)), m.group(2)))
    return out


def cond_b(serial, tag="D-b"):
    rc = report_counts(serial)
    rows = irq_rows(serial)
    if rc is None:
        return (tag, False, "no single `BOX-IRQ-DEV: line=11 host-received=<n> injected=<n> handled=<n>` line")
    n, h, i, e = rc
    rep_ok = h == i == e and h > 0
    both = bool(rows) and all("xhci-hcd:usb1" in names and "nvme0q0" in names for _, _, names in rows)
    two = len(rows) == 2
    mono = two and rows[1][1] >= rows[0][1]
    ok = rep_ok and both and two and mono
    why = "report line %d: host-received=%d injected=%d handled=%d (%s); %d interrupt rows for line 11 %s, each naming both xhci-hcd:usb1 and nvme0q0: %s, second not below first: %s" % (
        n, h, i, e, "equal and nonzero" if rep_ok else "NOT equal and nonzero", len(rows), [(r[0], r[1]) for r in rows], "yes" if both else "NO", "yes" if mono else "NO")
    return (tag, ok, why)


def pci_irq_lines(serial):
    return [tuple(int(x) for x in m.groups()) for m in BOXPCI_IRQ_RE.finditer(serial)]


def cond_c(serial, tag="D-c"):
    lines = boot_lines(serial)
    stops = re.findall(r"^BOX: guest stopped \(([^)]*)\)$", serial, re.M)
    undeclared = [r for r in p3e.rows_of(serial) if (r["reason"] == 0x1E and r["verdict"] == "REFUSED" and p3e.row_class(r) is None)
                  or (r["reason"] == 0x30 and r["verdict"] == "REFUSED")]
    m = p3e.END_RE.search(serial)
    refused = int(m.group(3)) if m else None
    presented = len(BOXPCI_PRESENTED_RE.findall(serial))
    irq = pci_irq_lines(serial)
    notp = BOXPCI_NOT_RE.findall(serial)
    pool = p3e.POOL_RE.search(serial)
    pool_ok = pool is not None and pool.group(1) == pool.group(2)
    ok = stops == ["HLT"] and not undeclared and refused == REFUSED_EXPECT and presented == 2 and len(irq) == 2 and not notp and pool_ok
    why = "stops=%r (line %d); undeclared rows=%s; BOX-END refused=%s (expected %d); `BOX-PCI:` presented %d times, `BOX-PCI-IRQ:` %d times %s, `not presented` lines %d; BOX-POOL whole %s" % (
        stops, first_after(lines, r"^BOX: guest stopped \("), ["port/addr 0x%x" % r["addr"] for r in undeclared], refused, REFUSED_EXPECT,
        presented, len(irq), irq, len(notp), pool_ok)
    return (tag, ok, why)


def both_conditions(serial):
    return [cond_a(serial), cond_b(serial), cond_c(serial)]


def line_bytes_agree(serial):
    """The two presented functions carry the SAME shadow interrupt-line byte, and it is the line the box wired (BOX-IRQ-WIRE: line=N)."""
    irq = pci_irq_lines(serial)
    w = WIRE_RE.search(serial)
    return len(irq) == 2 and w is not None and irq[0][2] == irq[1][2] == int(w.group(1))


# ═══════════════════════════ the two chain-identity lines of the both-devices boot (C9-MAINT-53; archi :7682 ruling 1; RE-CUT 2) ══════════════════
# The kept lines are READ, at the time of the test, from the filed S-both.txt of this unit's evidence folder; neither line is spelled in this module.
ROW_0X1B_RE = re.compile(r"^BOX-SET: .*\brange=0x0*1b(?: |$)")        # the box's printed row for the APIC base register, found by its range
SUMMARY_PCI_RE = re.compile(r"^P3G0C-SUMMARY: pci functions=")         # the lab's printed PCI summary line, found by its head
STOR_FIELD_RE = re.compile(r" stor=[0-9]+")                            # the ONE field a later unit appends to the summary line (src/awigos/body/diskcheck.c), and nothing else
TOLERATED_WRITE_WORDS = ("not-named", "shadow")                        # the word after `write:` on the 0x1B row: before C9-P3m4c, after it; no other word
KEPT_BOTH = "S-both.txt"


def _lines_like(serial, rx):
    """[(1-based file line number, text)] of the boot lines (never a `# ` header) that match rx."""
    return [(n, ln) for n, ln in boot_lines(serial) if rx.search(ln)]


def box_set_0x1b_problems(serial, kept, words=TOLERATED_WRITE_WORDS):
    """The faults of the serial's 0x1B BOX-SET row against the kept serial's: the row present exactly once, and equal to the kept row except the ONE word after
    `write:`, which must be one of `words` and nothing else. [] when there is none; otherwise one text per fault, each naming the line."""
    want = _lines_like(kept, ROW_0X1B_RE)
    if len(want) != 1 or "write:" not in want[0][1]:
        return ["the kept serial does not hold exactly one 0x1B BOX-SET row with a write: word (%d rows)" % len(want)]
    got = _lines_like(serial, ROW_0X1B_RE)
    if len(got) != 1:
        return ["the 0x1B BOX-SET row is present %d times, expected once%s" % (len(got), "" if not got else " (lines %s)" % ", ".join(str(n) for n, _ in got))]
    n, ln = got[0]
    head, sep, word = ln.partition("write:")
    if not sep:
        return ["line %d: the 0x1B BOX-SET row has no write: word: %r" % (n, ln)]
    out = []
    if head != want[0][1].partition("write:")[0]:
        out.append("line %d: the 0x1B BOX-SET row differs from the kept row before write: (got %r, kept %r)" % (n, head, want[0][1].partition("write:")[0]))
    if word not in words:
        out.append("line %d: the word after write: on the 0x1B BOX-SET row is %r, tolerated %s" % (n, word, " or ".join(repr(w) for w in words)))
    return out


def pci_summary_problems(serial, kept):
    """The faults of the serial's `P3G0C-SUMMARY: pci functions=` line against the kept serial's: present exactly once, and equal to the kept line, or to the kept line followed
    by exactly one ` stor=<digits>` field and nothing after it. [] when there is none; otherwise one text per fault, each naming the line."""
    want = _lines_like(kept, SUMMARY_PCI_RE)
    if len(want) != 1:
        return ["the kept serial does not hold exactly one PCI summary line (%d lines)" % len(want)]
    got = _lines_like(serial, SUMMARY_PCI_RE)
    if len(got) != 1:
        return ["the PCI summary line is present %d times, expected once%s" % (len(got), "" if not got else " (lines %s)" % ", ".join(str(n) for n, _ in got))]
    n, ln = got[0]
    kl = want[0][1]
    if ln == kl or (ln.startswith(kl) and STOR_FIELD_RE.fullmatch(ln[len(kl):])):
        return []
    return ["line %d: the PCI summary line differs from the kept line (got %r, kept %r; tolerated: the kept line alone or followed by one ' stor=<digits>' field)" % (n, ln, kl)]


def header_of(serial):
    """(ended, elapsed, ceiling) read off a kept serial's `# boot` header line, or None. Tolerates the spike's longer parenthesis."""
    m = re.match(r"# boot (\S+): ended=(\S+) elapsed=([0-9.]+) s \(ceiling (\d+) s[;)]", serial)
    return None if m is None else (m.group(2), float(m.group(3)), int(m.group(4)))


def unwired_shape(serial):
    """The spike's Q4 shape, read RED: both functions presented, their shadow interrupt-line bytes DIFFER, the disk's driver starts and never finishes its probe
    (its `pci function` line, no queues line, no node, no sector), the serial ends at the ceiling. True when the serial shows THAT failure (so a plant reds D-a by the right cause)."""
    irq = pci_irq_lines(serial)
    p = pieces(serial)
    h = header_of(serial)
    why = []
    if len(BOXPCI_PRESENTED_RE.findall(serial)) != 2 or len(irq) != 2:
        why.append("the box did not present both functions")
    elif irq[0][2] == irq[1][2]:
        why.append("the two shadow interrupt-line bytes are equal (%d): the line is wired for both" % irq[0][2])
    if not p["nvme"] or p["queues"] or p["wait_nvme"] or p["sec_nvme"]:
        why.append("the disk's lines are not `pci function` alone (nvme :%d, queues :%d, node :%d, sector :%d)" % (p["nvme"], p["queues"], p["wait_nvme"], p["sec_nvme"]))
    if not (p["usb"] and p["sda"]):                                     # the init is held in the disk's module load, so only the kernel's own stick lines are there
        why.append("the stick did not come up (it is the control: the controller works)")
    if h is None or h[0] != "ceiling":
        why.append("the serial does not end at the ceiling (header %r)" % (h,))
    if why:
        return False, "; ".join(why)
    return True, "both presented, line bytes %d and %d, the disk's probe never finished, ended at the ceiling %.1f s" % (irq[0][2], irq[1][2], h[1])


def ruled_choice(serial, real_line=10, wired=11):
    """THE RULED CHOICE on the lab shape where the disk's real line is `real_line` and the wired line is `wired`: the controller alone presented, the report names the
    mismatch (slot, class, both lines), the stick stage passes, the disk's lines absent, the one stop the guest's HLT. True when the serial shows exactly that."""
    p = pieces(serial)
    nots = BOXPCI_NOT_RE.findall(serial)
    why = []
    if len(BOXPCI_PRESENTED_RE.findall(serial)) != 1:
        why.append("`BOX-PCI:` presented %d times, expected once (the controller)" % len(BOXPCI_PRESENTED_RE.findall(serial)))
    if len(nots) != 1:
        why.append("`BOX-PCI: not presented` lines: %d, expected one" % len(nots))
    else:
        want = r"real interrupt-line byte differs from the wired line.* function=00:\d+\.\d+ class=0x0*10802 real-interrupt-line=%d wired-line=%d$" % (real_line, wired)
        if not re.search(want, nots[0]):
            why.append("the report line does not name the mismatch: %r" % nots[0])
    if len(pci_irq_lines(serial)) != 1:
        why.append("`BOX-PCI-IRQ:` lines: %d, expected one (the controller's)" % len(pci_irq_lines(serial)))
    if not all(p[k] for k in STICK_PIECES) or p["first32_sda"] != stick_image()[:32].hex():
        why.append("the stick stage did not pass (%r)" % {k: p[k] for k in STICK_PIECES})
    if p["nvme"] or p["queues"] or p["wait_nvme"] or p["sec_nvme"]:
        why.append("a disk line is present although the disk was not presented (%r)" % {k: p[k] for k in DISK_PIECES})
    if not heard(serial, r"/dev/nvme0n1 NOT found within 8000 ms"):
        why.append("the init did not say the disk node was not found")
    rc = report_counts(serial)
    if rc is None or not (rc[1] == rc[2] == rc[3] and rc[1] > 0):
        why.append("the report line is not equal and nonzero: %r" % (rc,))
    if re.findall(r"^BOX: guest stopped \(([^)]*)\)$", serial, re.M) != ["HLT"]:
        why.append("the one stop is not the guest's HLT")
    if cond_a(serial)[1]:
        why.append("D-a is MET: the disk's lines are there")
    return (not why), ("; ".join(why) if why else "the controller alone presented, the mismatch named (real line %d, wired line %d), the stick passes, the disk's lines absent" % (real_line, wired))


# ═══════════════════════════ the host-side driver: a copy of the P3e module's own, guest-gated and lazy ═══════════════════════════
_DRV = {}
_LOG = []


def _driver():
    if "m" not in _DRV:
        spec = importlib.util.spec_from_file_location("_p3e_driver_for_p3m1", p3e.__file__)
        m = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(m)
        m._WD = WD
        _DRV["m"] = m
    return _DRV["m"]


def _require_guest():
    _driver()._require_guest()


def _facts(label):
    d = _driver()
    r = d._ssh("echo uname=$(uname -r) nested-qemu=$(ps -eo comm | grep -c '^qemu-system') guest-avail-mib=$(free -m | awk '/Mem:/{print $7}')", timeout=60)
    line = "P3M1-FACTS %s %s host-MemAvailable-MiB=%d %s" % (time.strftime("%H:%M:%S"), label, p3l._host_mem_kb() // 1024, r.stdout.decode(errors="replace").strip())
    sys.stderr.write(line + "\n")
    return line


def _upload_fixture(d):
    d._seed()
    data = subprocess.run(["tar", "-czf", "-", "--exclude=__pycache__", "-C", ROOT, "tests/fixtures/c9_p3m1_linux"], capture_output=True, timeout=60, check=True).stdout
    r = d._ssh("mkdir -p %s/clean && tar -xzf - -C %s/clean" % (WD, WD), timeout=120, data=data)
    assert r.returncode == 0, r.stderr.decode(errors="replace")


def build_module(tag):
    """Builds the stage's module on the guest by the fixture's own build.sh, TWICE, and requires the two blobs byte-identical. Returns (guest path, build output)."""
    d = _driver()
    _upload_fixture(d)
    kernel = d._kernel()
    outs = []
    for k in (1, 2):
        out = "%s/mod-%s-%d.img" % (WD, tag, k)
        r = d._ssh("cd %s/clean/tests/fixtures/c9_p3m1_linux && bash build.sh %s both %s" % (WD, kernel, out), timeout=300)
        assert r.returncode == 0, "module build failed: " + r.stdout.decode(errors="replace") + r.stderr.decode(errors="replace")
        outs.append(r.stdout.decode(errors="replace"))
    blobs = [re.search(r"^BLOB sha256 (\S+)", o, re.M).group(1) for o in outs]
    assert blobs[0] == blobs[1], "the two builds differ: %r" % (blobs,)
    return "%s/mod-%s-1.img" % (WD, tag), outs[0]


STICK_DRIVE = "-drive if=none,id=stick,file=%s/stick.img,format=raw,readonly=on -device qemu-xhci -device usb-storage,drive=stick" % WD
XHCI_ONLY = "-device qemu-xhci"
NVME_DRIVE = "-drive if=none,id=nvme0,file=%s/nvme.img,format=raw,readonly=on -device nvme,drive=nvme0,serial=%s" % (WD, NVME_SERIAL)
SHAPES = {
    "both": STICK_DRIVE + " " + NVME_DRIVE + ",addr=0x8",           # the disk on the slot that routes to line 11
    "nodisk": STICK_DRIVE,                                           # the control: no disk
    "nostick": XHCI_ONLY + " " + NVME_DRIVE + ",addr=0x8",           # the control: the controller with no stick
    "defslot": STICK_DRIVE + " " + NVME_DRIVE,                       # the disk on its default slot: its real line is 10, only line 11 is wired
}
PLANT_UNWIRED = "PLANT_BOX_SECOND_UNWIRED"


def boot_stage(tag, shape, wait_s, plant=""):
    """One boot of the product box (or of the planted build) with the stage's module and the devices of `shape`. Returns the boot dict plus its facts."""
    d = _driver()
    p3l._host_mem_wait()
    before = _facts("before " + tag)
    mod, build_out = build_module(tag)
    out = d._build("p" + re.sub(r"\W+", "_", plant.lower()), plant) if plant else d._build("plain")
    body = d._ssh("sha256sum %s/body.img" % out, timeout=30).stdout.decode(errors="replace").strip()
    for name, data in (("stick.img", stick_image()), ("nvme.img", nvme_image())):
        w = d._ssh("cat > %s/%s" % (WD, name), data=data, timeout=60)
        assert w.returncode == 0, w.stderr.decode(errors="replace")
    img_before = d._ssh("cd %s && sha256sum stick.img nvme.img" % WD, timeout=30).stdout.decode(errors="replace").strip()
    b = d._boot(out, [mod], tag, wait_s=wait_s, extra=SHAPES[shape])
    img_after = d._ssh("cd %s && sha256sum stick.img nvme.img" % WD, timeout=30).stdout.decode(errors="replace").strip()
    after = _facts("after " + tag)
    b = dict(b, body=body, build=build_out, before=before, after=after, extra=SHAPES[shape], wait_s=wait_s, img_before=img_before, img_after=img_after, plant=plant)
    _LOG.append((tag, round(b["elapsed"], 1), wait_s))
    if os.environ.get("AWIGOS_P3M1_KEEP") == "1":
        os.makedirs(EVID, exist_ok=True)
        with open(os.path.join(EVID, "S-%s.txt" % tag), "w") as f:
            f.write("# boot %s: ended=%s elapsed=%.1f s (ceiling %d s) shape=%s plant=%s (qemu launched to the box's stop or the ceiling; the clock starts at the pidfile)\n"
                    % (tag, b["ended"], b["elapsed"], wait_s, shape, plant or "none"))
            f.write("# %s\n# %s\n# body %s\n# extra %r\n# images before: %s\n# images after: %s\n" % (before, after, body, SHAPES[shape], img_before.replace("\n", " | "), img_after.replace("\n", " | ")))
            f.write("# build:\n" + "".join("# " + ln + "\n" for ln in build_out.strip().split("\n")))
            f.write(b["serial"])
    return b


def tearDownModule():
    d = _DRV.get("m")
    if d is not None and d._SEEDED["done"]:
        import body_boot_guard as _bbg
        d._ssh("for _pf in $(find %s -name 'qemu*.pid' 2>/dev/null); do _p=$(sudo -n cat $_pf 2>/dev/null); "
               "[ -n \"$_p\" ] && grep -qaF -- $_pf /proc/$_p/cmdline 2>/dev/null && sudo -n kill -9 $_p; done; true" % WD, timeout=60)
        d._ssh(_bbg.remove_own(WD, privileged=True), timeout=120)
    if _LOG:
        sys.stderr.write("\nP3M1-BOOT-LOG (tag, elapsed s, ceiling s) %r\n" % (_LOG,))


def _print_conditions(label, conds, boot=None):
    for cid, ok, why in conds:
        sys.stderr.write("P3M1 %s %s %s: %s\n" % (label, cid, "MET" if ok else "NOT MET", why))
    if boot is not None:
        sys.stderr.write("P3M1 %s elapsed %.1f s of the ceiling %d s (ended=%s)\n" % (label, boot["elapsed"], boot["wait_s"], boot["ended"]))


# ═══════════════════════════ host-only: the fixture, the images, the anchors, each check shown to RED on a plant (L19) ═══════════════════════════
def script_commands(text):
    return p3l.script_commands(text)


def spike_script_lines():
    """The non-comment, non-`say` lines of the spike's kept q4b stage script (the added file inside the kept diff)."""
    out = []
    for ln in _read(P3M0_Q4B_SCRIPT).split("\n"):
        if ln.startswith("+") and not ln.startswith("+++"):
            body = ln[1:]
            if body and not body.startswith("#") and not body.startswith("say "):
                out.append(body)
    return out


class TestTheFixture(unittest.TestCase):
    def test_the_init_and_the_packer_are_the_p3l_ones_byte_for_byte(self):
        self.assertEqual(_r(os.path.join(FIXTURE, "init.c")), _r(os.path.join(P3L_FIXTURE, "init.c")))
        self.assertEqual(_r(os.path.join(FIXTURE, "mkblob.py")), _r(os.path.join(P3L_FIXTURE, "mkblob.py")))
        self.assertEqual(hashlib.sha256(_r(os.path.join(FIXTURE, "init.c"))).hexdigest(), hashlib.sha256(_r(os.path.join(P3L_FIXTURE, "init.c"))).hexdigest())
        init = _read(os.path.join(FIXTURE, "init.c"))
        for step in ("readsec", "procirq", "wait_ms"):                       # the steps the stage script needs are already in the init
            self.assertIn('streq(w[0], "%s")' % step, init)
        with tempfile.TemporaryDirectory() as p:                             # the plant: one changed character of the init reds the comparison
            shutil.copytree(FIXTURE, os.path.join(p, "f"))
            f = os.path.join(p, "f")
            _w(os.path.join(f, "init.c"), _read(os.path.join(f, "init.c")).replace("uart-port-direct", "uart-port-direcT", 1), "w")
            self.assertNotEqual(_r(os.path.join(f, "init.c")), _r(os.path.join(P3L_FIXTURE, "init.c")))

    def test_the_build_compile_line_is_the_p3l_one(self):
        gcc = [ln for ln in _read(os.path.join(P3L_FIXTURE, "build.sh")).split("\n") if ln.startswith("gcc ")][0]
        mine = _read(os.path.join(FIXTURE, "build.sh"))
        self.assertIn(gcc, mine)
        self.assertIn("-fno-builtin", mine)
        self.assertNotIn(gcc.replace("-fno-builtin", "-fbuiltin"), mine)

    def test_the_stage_script_is_the_spikes_q4b_script_with_no_mark_lines(self):
        text = _read(os.path.join(FIXTURE, "conf-both.txt"))
        mine = [ln for ln in text.split("\n") if ln and not ln.startswith("#") and not ln.startswith("say ")]
        self.assertEqual(mine, spike_script_lines())
        self.assertEqual(len(mine), 22)
        self.assertEqual([c for c, _ in script_commands(text) if c == "mark"], [])
        # the plant: one changed step reds the comparison; so does a mark line
        self.assertNotEqual([ln.replace("wait_ms /dev/sda 8000", "wait_ms /dev/sda 9000") for ln in mine], spike_script_lines())
        self.assertNotEqual(mine + ["mark 4"], spike_script_lines())

    def test_the_load_order_is_the_graded_rows(self):
        loads = [a[0] for c, a in script_commands(_read(os.path.join(FIXTURE, "conf-both.txt"))) if c == "load"]
        # xhci-pci after its renesas helper (the P3l stick order), usb-storage; then nvme-auth (nvme-core's dependency), nvme-core, nvme
        self.assertEqual(loads, ["/m/xhci-pci-renesas.ko", "/m/xhci-pci.ko", "/m/usb-storage.ko", "/m/nvme-auth.ko", "/m/nvme-core.ko", "/m/nvme.ko"])
        self.assertFalse([x for x in loads if "xhci_hcd" in x or "xhci-hcd" in x])

    def test_the_script_waits_for_both_nodes_before_it_reads_either_sector(self):
        cmds = script_commands(_read(os.path.join(FIXTURE, "conf-both.txt")))
        names = [(c, a[0] if a else None) for c, a in cmds]
        i_w1, i_w2 = names.index(("wait_ms", "/dev/sda")), names.index(("wait_ms", "/dev/nvme0n1"))
        i_s1, i_s2 = names.index(("readsec", "/dev/sda")), names.index(("readsec", "/dev/nvme0n1"))
        self.assertLess(max(i_w1, i_w2), min(i_s1, i_s2))

    def test_the_images_are_the_spikes_and_the_stick_is_the_p3l_one(self):
        img = nvme_image()
        self.assertEqual((len(img), hashlib.sha256(img).hexdigest()), (1 << 20, NVME_IMAGE_SHA256))
        self.assertEqual(hashlib.sha256(img[:512]).hexdigest(), NVME_SECTOR0_SHA256)
        self.assertTrue(img[:32].hex().startswith(b"GOVOS-P3M0".hex()))
        self.assertNotEqual(hashlib.sha256(bytes([img[0] ^ 1]) + img[1:512]).hexdigest(), NVME_SECTOR0_SHA256)           # the plant: one byte
        st = stick_image()
        self.assertEqual((len(st), hashlib.sha256(st).hexdigest()), (1 << 20, p3l.STICK_IMAGE_SHA256))
        self.assertNotEqual(img[:32], st[:32])                                                              # the two sectors are told apart by their text


class TestTheAnchorsOnTheHeldSerials(unittest.TestCase):
    """Rule 18: every anchor is run on the HELD serial of the shape's own box first (the spike's Q4b), by the counts taken at the planning hand."""

    @classmethod
    def setUpClass(cls):
        cls.q4b = _read(HELD_Q4B)

    def test_the_counts_of_the_shape(self):
        s = self.q4b
        lines = boot_lines(s)

        def count(rx):
            return len([1 for _, ln in lines if re.search(rx, ln)])
        self.assertEqual(count(r"usb 2-1: new SuperSpeed"), 1)
        self.assertEqual(count(r"\[sda\] Attached SCSI disk"), 1)
        self.assertEqual(count(r"nvme nvme0: pci function"), 1)
        self.assertEqual(count(r"default/read/poll queues"), 1)
        self.assertEqual(count(r"/dev/sda found"), 1)
        self.assertEqual(count(r"/dev/nvme0n1 found"), 1)
        self.assertEqual(len(irq_rows(s)), 2)
        self.assertEqual(len(BOXPCI_PRESENTED_RE.findall(s)), 2)
        self.assertEqual(len(BOXPCI_IRQ_RE.findall(s)), 2)
        self.assertEqual(count(r"^BOX-IRQ-WIRE"), 1)
        self.assertEqual(count(r"^BOX-IRQ-DEV: line=11"), 1)
        self.assertEqual(count(r"^BOX-END"), 1)
        self.assertEqual(count(r"guest stopped \(HLT\)"), 1)
        self.assertEqual(count(r"^BOX-POOL"), 1)

    def test_the_conditions_on_the_held_q4b_serial_read_the_shapes_own_lines(self):
        a = cond_a(self.q4b)
        self.assertTrue(a[1], a[2])
        p = pieces(self.q4b)
        self.assertEqual((p["usb"], p["sda"], p["nvme"], p["queues"], p["wait_sda"], p["wait_nvme"], p["sec_sda"], p["sec_nvme"]), (469, 484, 464, 465, 482, 486, 501, 502))
        b = cond_b(self.q4b)
        self.assertTrue(b[1], b[2])
        self.assertEqual([r[1] for r in irq_rows(self.q4b)], [74, 78])
        self.assertEqual(report_counts(self.q4b), (561, 80, 80, 80))
        c = cond_c(self.q4b)
        self.assertTrue(c[1], c[2])
        self.assertTrue(line_bytes_agree(self.q4b))

    def test_the_refused_figure_is_the_product_boxs_xhci_only_figure(self):
        # A0 (ii): the box is part of the shape; the figure D-c names is the product box's own, taken on its xHCI-only boots (every held one), and equals the spike clone's
        for name in ("S-kbd.txt", "S-stick.txt"):
            s = _read(os.path.join(P3L_EVID, name))
            m = p3e.END_RE.search(s)
            self.assertEqual(int(m.group(3)), REFUSED_EXPECT, name)
        self.assertEqual(int(p3e.END_RE.search(self.q4b).group(3)), REFUSED_EXPECT)
        self.assertEqual(p3l.REFUSED_EXPECT, REFUSED_EXPECT)

    def test_the_real_red_serials_of_the_spike_read_red(self):
        # (i) the unmodified box, the disk not presented (Q1): D-a red (the disk's lines absent) and D-c red (one BOX-PCI, no BOX-PCI-IRQ)
        q1 = _read(HELD_Q1)
        a, c = cond_a(q1), cond_c(q1)
        self.assertFalse(a[1], a[2])
        self.assertFalse(c[1], c[2])
        p = pieces(q1)
        self.assertEqual([k for k in DISK_PIECES if not p[k]], list(DISK_PIECES))          # every disk line absent
        self.assertTrue(all(p[k] for k in STICK_PIECES))                                    # the stick stage is the control: it passed
        self.assertEqual(len(BOXPCI_PRESENTED_RE.findall(q1)), 1)
        # (ii) both presented, the disk's line unwired (Q4): D-a red at the disk's lines, the serial ending at the ceiling, the two line bytes differing
        q4 = _read(HELD_Q4)
        a4 = cond_a(q4)
        self.assertFalse(a4[1], a4[2])
        p4 = pieces(q4)
        self.assertEqual(first_missing_disk_piece(p4), "queues")                             # `pci function` is the last NVMe line the kernel printed
        self.assertGreater(p4["nvme"], 0)
        self.assertEqual(header_of(q4)[0], "ceiling")
        self.assertEqual([x[2] for x in pci_irq_lines(q4)], [11, 10])
        ok, why = unwired_shape(q4)
        self.assertTrue(ok, why)

    def test_the_unwired_shape_reader_can_fail(self):
        ok, _ = unwired_shape(self.q4b)                       # the green shape is not the unwired shape (the line bytes agree, the disk completes, no ceiling)
        self.assertFalse(ok)
        q4 = _read(HELD_Q4)
        self.assertFalse(unwired_shape(q4.replace("ended=ceiling", "ended=marker", 1))[0])
        self.assertFalse(unwired_shape(q4.replace("shadow interrupt-line byte=10", "shadow interrupt-line byte=11"))[0])
        self.assertFalse(unwired_shape(q4 + "\nGCON: [ 9.0] nvme nvme0: 1/0/0 default/read/poll queues\n")[0])
        self.assertFalse(unwired_shape(drop_line(q4, r"nvme nvme0: pci function"))[0])

    def test_the_uart_cut_is_mended_and_the_mending_can_fail(self):
        # the held spike serial: the init's `H3-STEP wait_ms ...` line cut around two kernel lines (GCON: H3-STE[ 3.231599]  sda: / GCON: P[ 3.236599] ... / GCON:  wait_ms ...)
        mended = dict((n, ln) for n, ln in healed_lines(self.q4b))
        self.assertTrue(any(ln == "GCON: H3-STEP wait_ms unit=ms value=8000 guest-clock-ms=3228" for ln in mended.values()))
        # the kept product boot (the repeat on the final source whose first anchor read red): `GCON: H3-WAIT /dev/sda fo[    3.675578]  sda:` ... `GCON: und after 1200 ms` is the init's `found after 1200 ms`
        s = kept("S-both-uart-cut.txt")
        self.assertRegex(s, r"GCON: H3-WAIT /dev/sda fo\[ +3\.\d+\]  sda:\n")
        self.assertEqual(first_after(boot_lines(s), r"/dev/sda found after \d+ ms"), 0)         # the intact anchor does NOT see it (the repeat's first red)
        self.assertEqual(pieces(s)["wait_sda"], 467)                                           # the mended one does, at the head's line
        self.assertTrue(cond_a(s)[1], cond_a(s)[2])
        lines = s.split("\n")
        self.assertEqual(lines[468], "GCON: und after 1200 ms")
        # the mending can fail: a head with no continuation, a continuation with no head, and a cut NOT-found line are never read as found
        no_tail = "\n".join(lines[:468] + lines[469:])
        self.assertEqual(pieces(no_tail)["wait_sda"], 0)
        self.assertFalse(cond_a(no_tail)[1])
        no_head = "\n".join(lines[:466] + ["GCON: H3-WAIT /dev/sda "] + lines[467:])
        self.assertEqual(pieces(no_head)["wait_sda"], 0)                                      # `H3-WAIT /dev/sda ` + `und after 1200 ms` is not the init's line text: no `fo`... it is a head
        cut_not = "\n".join(lines[:466] + ["GCON: H3-WAIT /dev/sda NO[    3.675578]  sda:"] + lines[467:468] + ["GCON: T found within 8000 ms"] + lines[469:])
        self.assertEqual(pieces(cut_not)["wait_sda"], 0)
        self.assertFalse(cond_a(cut_not)[1])
        # a whole init line after a head is not swallowed as its continuation
        whole = "\n".join(lines[:468] + ["GCON: H3-STEP wait_ms unit=ms value=8000 guest-clock-ms=1"] + lines[469:])
        self.assertEqual(pieces(whole)["wait_sda"], 0)
        # a continuation that does not finish the line text is still not found: the mended text must itself match
        wrong = "\n".join(lines[:468] + ["GCON: und after many ms"] + lines[469:])
        self.assertEqual(pieces(wrong)["wait_sda"], 0)

    def test_the_header_reader_tolerates_both_forms(self):
        self.assertEqual(header_of(_read(HELD_Q4)), ("ceiling", 200.06, 200))
        self.assertEqual(header_of(_read(HELD_Q4B)), ("marker", 50.51, 200))
        self.assertEqual(header_of("# boot x: ended=marker elapsed=1.5 s (ceiling 20 s)"), ("marker", 1.5, 20))
        self.assertIsNone(header_of("no header"))

    def test_the_derived_ceiling_is_the_repeat_rule(self):
        self.assertEqual(derive10(50.51), 110)
        self.assertEqual(derive10(100.0), 200)
        self.assertEqual(ceiling(), PROVISIONAL_S if BOTH_ELAPSED_S is None else derive10(BOTH_ELAPSED_S))


class TestTheConditionsCanFailOnTheKeptProductSerial(unittest.TestCase):
    """The product box's own stage serials (the finished box, both devices on line 11): S-both-watched-run.txt, the first boot of the unit (every console line whole), is the
    control the mutations are made on (a mutation that drops a line must find the line whole); S-both.txt is the repeat on the final source (one init line cut by the UART)."""

    @classmethod
    def setUpClass(cls):
        cls.s = kept("S-both-watched-run.txt")
        cls.final = kept("S-both.txt")

    def test_the_control_is_green(self):
        for s in (self.s, self.final):
            conds = both_conditions(s)
            self.assertTrue(all(ok for _, ok, _ in conds), conds)
            self.assertTrue(line_bytes_agree(s))

    def test_the_watched_run_was_the_provisional_one_and_the_repeat_ceiling_is_derived_from_it(self):
        w = kept("S-both-watched-run.txt")                                   # the first boot of the unit, under the PROVISIONAL 200 s (an estimate), on the product box
        self.assertEqual(header_of(w), ("marker", 49.7, PROVISIONAL_S))
        self.assertTrue(all(ok for _, ok, _ in both_conditions(w)), both_conditions(w))
        self.assertEqual(BOTH_ELAPSED_S, header_of(w)[1])                    # the module's constant is the watched run's measured elapsed
        self.assertEqual(ceiling(), derive10(49.7))                          # 49.7 x 2 = 99.4, next 10 s: 100
        self.assertEqual(ceiling(), 100)
        h = header_of(self.final)                                            # the repeat on the final source runs under the DERIVED ceiling
        self.assertEqual((h[0], h[2]), ("marker", ceiling()))
        self.assertLess(h[1], h[2])

    def _red(self, serial, cond):
        return dict((c, ok) for c, ok, _ in both_conditions(serial))[cond]

    def test_d_a_reds_on_each_missing_or_wrong_piece(self):
        s = self.s
        for name, bad in (
                ("the disk's sector line dropped", drop_line(s, r"-SECTOR /dev/nvme0n1")),
                ("the stick's sector line dropped", drop_line(s, r"-SECTOR /dev/sda")),
                ("the driver's pci function line dropped", drop_line(s, r"nvme nvme0: pci function")),
                ("the queues line dropped", drop_line(s, r"1/0/0 default/read/poll queues")),
                ("the disk node line dropped", drop_line(s, r"/dev/nvme0n1 found after")),
                ("the stick node line dropped", drop_line(s, r"/dev/sda found after")),
                ("the [sda] line dropped", drop_line(s, r"\[sda\] Attached SCSI disk")),
                ("the usb line dropped", drop_line(s, r"usb 2-1: new SuperSpeed")),
                ("the disk's sector is not GOVOS-P3M0", re.sub(r"(-SECTOR /dev/nvme0n1 read=512 first32=)[0-9a-f]{2}", r"\g<1>00", s, count=1)),
                ("the stick's sector is not the stick's", re.sub(r"(-SECTOR /dev/sda read=512 first32=)[0-9a-f]{2}", r"\g<1>00", s, count=1)),
                ("the disk's sector is the stick's text", re.sub(r"(-SECTOR /dev/nvme0n1 read=512 first32=)[0-9a-f]{64}", r"\g<1>" + stick_image()[:32].hex(), s, count=1)),
                ("a short read of the disk", s.replace("-SECTOR /dev/nvme0n1 read=512", "-SECTOR /dev/nvme0n1 read=511", 1))):
            self.assertNotEqual(bad, s, name)
            self.assertFalse(self._red(bad, "D-a"), "not red: " + name)

    def test_d_b_reds_on_the_report_and_on_each_interrupt_row(self):
        s = self.s
        rc = report_counts(s)
        orig = "BOX-IRQ-DEV: line=11 host-received=%d injected=%d handled=%d" % rc[1:]
        self.assertIn(orig, s)
        for name, bad in (
                ("injected below host-received", s.replace(orig, "BOX-IRQ-DEV: line=11 host-received=%d injected=%d handled=%d" % (rc[1], rc[2] - 1, rc[3]))),
                ("handled below injected", s.replace(orig, "BOX-IRQ-DEV: line=11 host-received=%d injected=%d handled=%d" % (rc[1], rc[2], rc[3] - 1))),
                ("a report of zeros", s.replace(orig, "BOX-IRQ-DEV: line=11 host-received=0 injected=0 handled=0")),
                ("no report line", drop_line(s, r"^BOX-IRQ-DEV: line=11")),
                ("a doubled report line", s.replace(orig, orig + "\n" + orig))):
            self.assertNotEqual(bad, s, name)
            self.assertFalse(self._red(bad, "D-b"), "not red: " + name)
        rows = irq_rows(s)
        self.assertEqual(len(rows), 2)
        for k, which in ((0, "first"), (1, "second")):                       # one H3-IRQ row naming only the controller
            lines = s.split("\n")
            ln = lines[rows[k][0] - 1]
            self.assertIn("nvme0q0", ln)
            lines[rows[k][0] - 1] = re.sub(r"xhci-hcd:usb1, nvme0q0, nvme0q1", "xhci-hcd:usb1", ln)
            bad = "\n".join(lines)
            self.assertNotEqual(bad, s)
            self.assertFalse(self._red(bad, "D-b"), "not red: the %s row names only the controller" % which)
        lines = s.split("\n")
        lines[rows[1][0] - 1] = re.sub(r"11: +\d+", "11:          1", lines[rows[1][0] - 1])
        self.assertFalse(self._red("\n".join(lines), "D-b"), "not red: the second row below the first")        # the count fell
        self.assertFalse(self._red(drop_line(s, r"nvme0q0, nvme0q1"), "D-b"), "not red: both rows gone")

    def test_d_c_reds_on_the_stop_the_figure_and_the_two_reports(self):
        s = self.s
        irq_line = [ln for ln in s.split("\n") if ln.startswith("BOX-PCI-IRQ:")][0]
        host_line = [ln for ln in s.split("\n") if ln.startswith("BOX-PCI: host-bridge=")][0]
        row = "BOX-ROW: seq=0x00000900 reason=0x0000001e addr=0x0000000000000500 dir=OUT size=4 value=0x0000000000000001 verdict=REFUSED sig=0 chain=0\n"
        m = p3e.END_RE.search(s)
        for name, bad in (
                ("a stop that is not the guest's halt", s.replace("BOX: guest stopped (HLT)", "BOX: guest stopped (EPT violation)")),
                ("a second stop", s.replace("BOX: guest stopped (HLT)", "BOX: guest stopped (HLT)\nBOX: guest stopped (HLT)")),
                ("a refused figure that is not the xHCI-only figure", s.replace("refused=%s " % m.group(3), "refused=106 ")),
                ("a refused row at the undeclared report port", s.replace("BOX-CLASS:", row + "BOX-CLASS:", 1)),
                ("one BOX-PCI-IRQ line", s.replace(irq_line + "\n", "", 1)),
                ("one BOX-PCI line", s.replace(host_line + "\n", "", 1)),
                ("a not-presented line where the second function should be", s.replace(host_line, "BOX-PCI: not presented: x (the answer is all-ones, as before)", 1)),
                ("the pool not whole", re.sub(r"(BOX-POOL: free frames before=0x[0-9a-f]+ after=0x)[0-9a-f]+", r"\g<1>0000ee6e", s))):
            self.assertNotEqual(bad, s, name)
            self.assertFalse(self._red(bad, "D-c"), "not red: " + name)

    def test_the_line_bytes_check_can_fail(self):
        s = self.s
        irq = [ln for ln in s.split("\n") if ln.startswith("BOX-PCI-IRQ:")]
        self.assertEqual(len(irq), 2)
        bad = s.replace(irq[1], re.sub(r"byte=\d+", "byte=10", irq[1]))
        self.assertNotEqual(bad, s)
        self.assertFalse(line_bytes_agree(bad))
        self.assertFalse(line_bytes_agree(s.replace(irq[0], "")))

    def test_the_kept_serial_is_a_complete_boot_under_its_ceiling(self):
        h = header_of(self.s)
        self.assertIsNotNone(h)
        self.assertEqual(h[0], "marker")
        self.assertLess(h[1], h[2])                                          # D-d on the watched run
        self.assertIn("BODY-HALT", self.s)
        self.assertRegex(self.s, r"# images before: [0-9a-f]{64}  stick.img \| [0-9a-f]{64}  nvme.img")
        m = re.search(r"# images before: (.*)", self.s)
        n = re.search(r"# images after: (.*)", self.s)
        self.assertEqual(m.group(1), n.group(1))                             # the images are read only: their sha256 are equal before and after
        self.assertIn(p3l.STICK_IMAGE_SHA256, m.group(1))
        self.assertIn(NVME_IMAGE_SHA256, m.group(1))

    def test_both_control_boots_red_the_device_conditions_by_their_missing_lines(self):
        nd, ns = kept("S-nodisk.txt"), kept("S-nostick.txt")
        for s in (nd, ns):
            self.assertEqual(re.findall(r"^BOX: guest stopped \(([^)]*)\)$", s, re.M), ["HLT"])
            self.assertFalse(cond_a(s)[1])
        pd, ps = pieces(nd), pieces(ns)
        self.assertTrue(all(pd[k] for k in STICK_PIECES))                    # no disk: the stick lines are all there, the disk's are not: the red is the disk's absence
        self.assertEqual([k for k in DISK_PIECES if pd[k]], [])
        self.assertRegex(nd, r"/dev/nvme0n1 NOT found within 8000 ms")
        self.assertNotIn("nvme nvme0: pci function", nd)
        self.assertEqual([k for k in STICK_PIECES if ps[k]], [])             # no stick: the disk's lines are all there, the stick's are not
        self.assertTrue(all(ps[k] for k in DISK_PIECES))
        self.assertRegex(ns, r"/dev/sda NOT found within 8000 ms")
        self.assertNotIn("[sda] Attached SCSI disk", ns)
        self.assertEqual(len(BOXPCI_PRESENTED_RE.findall(nd)), 1)            # one function seen on the line, one presented
        self.assertEqual(len(BOXPCI_PRESENTED_RE.findall(ns)), 2)            # the controller is there with no stick: both presented


class TestTheRuledChoiceOnTheKeptBoots(unittest.TestCase):
    """THE RULED CHOICE (archi :7221): the lab shape where the disk's real line is 10. S-defslot.txt is the product box (unplanted); S-plant-unwired.txt the same boot of the planted build."""

    def test_the_unplanted_box_presents_the_controller_only_and_names_the_mismatch(self):
        s = kept("S-defslot.txt")
        ok, why = ruled_choice(s)
        self.assertTrue(ok, why)
        h = header_of(s)
        self.assertEqual(h[0], "marker")
        self.assertLess(h[1], h[2])
        self.assertTrue(BOXPCI_NOT_RE.search(s))
        self.assertRegex(s, re.compile(r"^BOX-PCI: not presented: the second function's real interrupt-line byte differs from the wired line \(one line is wired: the first function's\) "
                                       r"\(the answer is all-ones, as before\) function=00:\d+\.\d+ class=0x0+10802 real-interrupt-line=10 wired-line=11$", re.M))

    def test_the_ruled_choice_reader_can_fail(self):
        s = kept("S-defslot.txt")
        for name, bad in (
                ("the box did present both", s.replace("BOX-PCI: not presented:", "BOX-PCI: host-bridge=", 1)),
                ("no mismatch named", re.sub(r"BOX-PCI: not presented: .*", "BOX-PCI: not presented: x (the answer is all-ones, as before)", s)),
                ("the wrong lines named", s.replace("real-interrupt-line=10 wired-line=11", "real-interrupt-line=11 wired-line=11")),
                ("a disk line present", s.replace("GCON: H3-WAIT /dev/nvme0n1 NOT found within 8000 ms", "GCON: H3-WAIT /dev/nvme0n1 found after 0 ms")),
                ("the stick lines gone", drop_line(s, r"\[sda\] Attached SCSI disk")),
                ("a stop that is not the halt", s.replace("BOX: guest stopped (HLT)", "BOX: guest stopped (no guest exit for 20 s)")),
                ("zero report", re.sub(r"BOX-IRQ-DEV: line=11 host-received=\d+ injected=\d+ handled=\d+", "BOX-IRQ-DEV: line=11 host-received=0 injected=0 handled=0", s))):
            self.assertNotEqual(bad, s, name)
            self.assertFalse(ruled_choice(bad)[0], "not red: " + name)
        self.assertFalse(ruled_choice(kept("S-both.txt"))[0])                 # the green shape is not the ruled-choice shape

    def test_the_plant_restores_presented_but_unwired_and_the_same_boot_reads_red(self):
        s = kept("S-plant-unwired.txt")
        a = cond_a(s)
        self.assertFalse(a[1], a[2])                                         # D-a RED at the disk's lines
        ok, why = unwired_shape(s)
        self.assertTrue(ok, why)                                             # and it is the spike's Q4 shape: both presented, bytes 10 and 11, the probe never finishes, the ceiling
        h = header_of(s)
        self.assertEqual(h[0], "ceiling")
        self.assertEqual(sorted(x[2] for x in pci_irq_lines(s)), [10, 11])
        self.assertEqual(first_missing_disk_piece(pieces(s)), "queues")
        self.assertEqual(len(BOXPCI_NOT_RE.findall(s)), 0)                   # the planted box did NOT refuse the second function
        # beside it, the unplanted boot of the same shape is NOT the unwired shape (the check can fail)
        self.assertFalse(unwired_shape(kept("S-defslot.txt"))[0])
        self.assertFalse(ruled_choice(s)[0])

    def test_the_two_boots_are_the_same_shape_and_the_planted_build_differs_by_the_flag_alone(self):
        a, b = kept("S-defslot.txt"), kept("S-plant-unwired.txt")
        ea = re.search(r"^# extra (.*)$", a, re.M).group(1)
        eb = re.search(r"^# extra (.*)$", b, re.M).group(1)
        self.assertEqual(ea, eb)
        self.assertNotIn("addr=0x8", ea)
        self.assertRegex(a, r"plant=none")
        self.assertRegex(b, r"plant=PLANT_BOX_SECOND_UNWIRED")
        self.assertNotEqual(re.search(r"^# body (\S+)", a, re.M).group(1), re.search(r"^# body (\S+)", b, re.M).group(1))


# ═══════════════════════════ the source of the box, read ═══════════════════════════
def run_pure_driver(text, mutate=None):
    """The P3k module's compile-and-drive of the pure span, with its scratch folders made inside one folder that this call removes (the P3k helper leaves its own behind)."""
    with tempfile.TemporaryDirectory(prefix="p3m1-pure-") as d:
        old = tempfile.tempdir
        tempfile.tempdir = d
        try:
            return p3k.run_driver(text, mutate=mutate)
        finally:
            tempfile.tempdir = old


def function_text(text, name):
    """The text of one C function (from its definition line to the closing brace at column 0)."""
    i = text.index(name)
    i = text.rfind("\n", 0, i) + 1
    j = text.index("\n}\n", i) + 3
    return text[i:j]


def second_function_verdict(text):
    """A6/A1 shape of the second function: it takes no frame DIRECTLY (C9-P3m3 RE-POINT: its frames, up to two, come only through the one rule pcx_build, which the C9-P3m3 module
    drives), makes no second device map, writes no port, takes its decision from pcx_second_why, and its one plant flag drops exactly that decision."""
    f = function_text(text, "static void pcx_present_second(struct lnx *L) {")
    code = p3k.p3f.strip_comments(f)
    if re.search(r"\bfr_new\s*\(", code):
        return False, "pcx_present_second takes a frame itself, outside the one rule"
    if code.count("pcx_build(&e, x, f)") != 1:
        return False, "pcx_present_second does not derive its window through the one rule pcx_build(&e, x, f)"
    if re.search(r"\bvmm_map_device\s*\(", code):
        return False, "pcx_present_second maps a device window"
    if re.search(r'\b(pcx_outl|vx_out[bwl]|outb|outw|outl)\b', code):
        return False, "pcx_present_second writes a port"
    if code.count("pcx_second_why(") != 2:
        return False, "pcx_present_second does not take its decision from pcx_second_why in both builds (%d calls)" % code.count("pcx_second_why(")
    if "#ifdef PLANT_BOX_SECOND_UNWIRED" not in f or "#else" not in f or "#endif" not in f:
        return False, "the plant flag does not guard the decision"
    plant_part = f[f.index("#ifdef PLANT_BOX_SECOND_UNWIRED"):f.index("#else")]
    if "return" in p3k.p3f.strip_comments(plant_part):
        return False, "the planted build still returns on the decision"
    if "L->dv.wired" not in code or "L->dv.line" not in code:
        return False, "the decision does not read the wired line the box decided"
    if text.count("PLANT_BOX_SECOND_UNWIRED") < 2:
        return False, "the plant flag is not named in the region comment and the code"
    return True, "ok"


def order_verdict(text):
    """The second function is presented AFTER dvx_wire has decided the line, and the first function before it."""
    i = text.index("pcx_present(L, pml4, pdpt);")
    j = text.index("dvx_wire(L);")
    k = text.index("pcx_present_second(L);")
    return (i < j < k), "pcx_present :%d < dvx_wire :%d < pcx_present_second :%d" % (i, j, k)


class TestTheSourceOfTheBox(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.text = _read(VMX_C)

    def test_the_second_function_takes_nothing_and_decides_by_the_gate(self):
        ok, why = second_function_verdict(self.text)
        self.assertTrue(ok, why)
        # the plants (rule 16): each reverted line reds the check that names it
        f = function_text(self.text, "static void pcx_present_second(struct lnx *L) {")
        for name, old, new in (
                ("a frame taken", "    pcx_shape(x);", "    (void)fr_new();\n    pcx_shape(x);"),
                ("a second device map", "    pcx_shape(x);", "    (void)vmm_map_device(x->bar, 0x1000ull, DEV_UC);\n    pcx_shape(x);"),
                ("a port write", "    pcx_shape(x);", "    pcx_outl(0xCFC, 0);\n    pcx_shape(x);"),
                ("the decision dropped in the product build", "    x->why = pcx_second_why(L->dv.wired, L->dv.line, x->rline, x->cx[0x3D]);\n    if (x->why) { return; }\n", ""),
                ("the planted build still returns", "(void)pcx_second_why(L->dv.wired, L->dv.line, x->rline, x->cx[0x3D]);", "if (x->rline != L->dv.line) { return; }")):
            self.assertEqual(f.count(old), 1, name)
            planted = self.text.replace(f, f.replace(old, new))
            self.assertNotEqual(planted, self.text)
            self.assertFalse(second_function_verdict(planted)[0], "not red: " + name)

    def test_the_second_function_is_presented_after_the_line_is_decided(self):
        ok, why = order_verdict(self.text)
        self.assertTrue(ok, why)
        swapped = self.text.replace("pcx_present_second(L);                   /* C9-P3m1", "/* C9-P3m1 moved */", 1).replace(
            "pcx_present(L, pml4, pdpt);              /* C9-P3k", "pcx_present_second(L);\n        pcx_present(L, pml4, pdpt);              /* C9-P3k", 1)
        self.assertNotEqual(swapped, self.text)
        self.assertFalse(order_verdict(swapped)[0])

    def test_the_idt_the_vmm_and_the_ip6b_span_are_untouched_by_this_unit(self):
        # idt.c and vmm.c keep the sha256 the plan names (the prefix is the plan's own figure); the C9-IP6b spans of vmx.c are byte-equal to the base (the P3g0c cut compares the rest)
        # C9-P3m4b RE-POINT (documented flip, A0-named): idt.c is no longer byte-equal to the plan's figure, so the pin moves to the FIXED OBJECT and to the property: the base commit's idt.c
        # (a68e35129, the tree before that unit's first edit) still hashes to the plan's figure, and beside the unit's marked regions and marked lines idt.c is that file. The same cut is
        # applied to the C9-IP6b spans (the unit adds three marked lines inside dvx_wire).
        # AWIG-RENAME-BULK: the old commit (a68e35129) is read ONLY for the fixed object's hash (its idt.c is the pre-rename text); every comparison with the head
        # reads the rebase commit (the same file but for the rename's words and paths, plus the marked units landed since). Both reads go through the era reader,
        # so a checkout with no history skips by name and a path absent at a present commit fails (the raw `git show` of the new spelling at the old commit returned
        # non-zero and the guarded block below it never ran).
        base_idt_old = era_base.base_text("a68e35129a80459d8cb450ca58c84807f80aa48a", "src/awigos/body/idt.c")
        self.assertTrue(hashlib.sha256(base_idt_old.encode("utf-8")).hexdigest().startswith("7146ff48"))
        base_idt = era_base.base_text(rebase_pin.REBASE_COMMIT, "src/awigos/body/idt.c")
        base_idt_cut = pin_family.beside(base_idt, "C9-P3m4b")
        self.assertEqual(pin_family.beside(_read(os.path.join(BODY_DIR, "idt.c")), "C9-P3m4b"), base_idt_cut)
        self.assertNotEqual(pin_family.beside(_read(os.path.join(BODY_DIR, "idt.c")).replace("g_ticks++;", "g_ticks += 2;", 1), "C9-P3m4b"), base_idt_cut)   # the cut keeps its teeth
        self.assertTrue(hashlib.sha256(_r(os.path.join(BODY_DIR, "vmm.c"))).hexdigest().startswith("7769910f"))   # AWIG-RENAME-BULK: re-hashed (was 26ad2713); the file differs from it by the rename only
        base_vmx = era_base.base_text(rebase_pin.REBASE_COMMIT, "src/awigos/body/vmx.c")
        ip6b = re.compile(r"/\* C9-IP6b BEGIN.*?/\* C9-IP6b END \*/", re.S)
        self.assertEqual([pin_family.beside(x, "C9-P3m4b") for x in ip6b.findall(self.text)], [pin_family.beside(x, "C9-P3m4b") for x in ip6b.findall(base_vmx)])   # the base is the rebase commit, which already holds the marked lines: cut on both sides
        self.assertGreaterEqual(len(ip6b.findall(self.text)), 3)

    # C9-MAINT-55: the pin above calls the family's one cut. These four tests drive it (A2 (i)): the later family marks are tolerated, a foreign mark and an altered mark are not (plants 1 and 2),
    # and the test method keeps no local copy of the cut.
    _P3M1_BASE_IDT = "a68e35129a80459d8cb450ca58c84807f80aa48a"

    def _base_idt_cut(self):
        base = era_base.base_text(rebase_pin.REBASE_COMMIT, "src/awigos/body/idt.c")      # AWIG-RENAME-R1: SkipTest NO-GIT only when the base commit is absent; a path absent at a present commit fails (AWIG-RENAME-BULK: read at the rebase commit)
        return pin_family.beside(base, "C9-P3m4b")

    def test_the_pin_tolerates_the_later_family_marks_in_idt_and_in_a_span(self):
        want = self._base_idt_cut()
        idt = _read(os.path.join(BODY_DIR, "idt.c"))
        self.assertEqual(pin_family.beside(idt, "C9-P3m4b"), want)
        for m in ("C9-P3m4c", "C9-P3m4d", "C9-P3m4e"):
            doctored = idt + "/* %s BEGIN x\n int z;\n/* %s END */\n\n" % (m, m) + "int hook; /* %s */\n" % m
            self.assertNotEqual(doctored, idt)
            self.assertEqual(pin_family.beside(doctored, "C9-P3m4b"), want, m)
        span = re.compile(r"/\* C9-IP6b BEGIN.*?/\* C9-IP6b END \*/", re.S).findall(self.text)[0]
        marked = span.replace("\n", "\n    int hook; /* C9-P3m4d */\n", 1)
        self.assertNotEqual(marked, span)
        self.assertEqual(pin_family.beside(marked, "C9-P3m4b"), pin_family.beside(span, "C9-P3m4b"))

    def test_plant_1_a_foreign_mark_region_left_in_idt_reds_the_compare(self):
        want = self._base_idt_cut()
        idt = _read(os.path.join(BODY_DIR, "idt.c"))
        planted = idt + "/* C9-P3k BEGIN x\n int z;\n/* C9-P3k END */\n\n"
        self.assertNotEqual(planted, idt)
        self.assertNotEqual(pin_family.beside(planted, "C9-P3m4b"), want)
        planted_line = idt + "int hook; /* C9-P3k */\n"
        self.assertNotEqual(pin_family.beside(planted_line, "C9-P3m4b"), want)

    def test_plant_2_a_p3m4b_marked_line_altered_by_one_character_stays_visible_and_reds_the_compare(self):
        want = self._base_idt_cut()
        idt = _read(os.path.join(BODY_DIR, "idt.c"))
        marked = "irq16);      /* C9-P3m4b: the message vector's gate */"
        self.assertEqual(idt.count(marked), 1)
        planted = idt.replace(marked, marked.replace("C9-P3m4b", "C9-P3m4bx"), 1)
        self.assertNotEqual(planted, idt)
        self.assertIn("C9-P3m4bx", pin_family.beside(planted, "C9-P3m4b"))
        self.assertNotEqual(pin_family.beside(planted, "C9-P3m4b"), want)

    def test_the_pin_test_keeps_no_local_copy_of_the_cut_and_calls_the_family_one(self):
        import ast

        def facts(source):
            meth = [n for n in ast.walk(ast.parse(source)) if isinstance(n, ast.FunctionDef)
                    and n.name == "test_the_idt_the_vmm_and_the_ip6b_span_are_untouched_by_this_unit"]
            self.assertEqual(len(meth), 1)
            nodes = list(ast.walk(meth[0]))
            local_defs = [n for n in nodes if isinstance(n, ast.FunctionDef) and n is not meth[0]]
            local_re = [n for n in nodes if isinstance(n, ast.Assign) and any(isinstance(t, ast.Name) and t.id == "p3m4b_region" for t in n.targets)]
            family = [n for n in nodes if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute) and n.func.attr == "beside"
                      and isinstance(n.func.value, ast.Name) and n.func.value.id == "pin_family"
                      and len(n.args) == 2 and isinstance(n.args[1], ast.Constant) and n.args[1].value == "C9-P3m4b"]
            bare = [n for n in nodes if isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and n.func.id == "beside"]
            return len(local_defs), len(local_re), len(family), len(bare)
        me = _read(os.path.abspath(__file__))
        self.assertEqual(facts(me), (0, 0, 5, 0))
        # the plant: the old local copy put back (a nested def and its regex, bare calls) is seen
        anchor = "        base_idt_old = era_base.base_text(\"a68e35129a80459d8cb450ca58c84807f80aa48a\", \"src/awigos/body/idt.c\")\n"
        back = me.replace(anchor, "        p3m4b_region = re.compile(r\"x\")\n\n        def beside(src):\n            return src\n" + anchor, 1)
        self.assertNotEqual(back, me)
        self.assertEqual(facts(back), (1, 1, 5, 0))

    def test_the_p3k_region_ends_on_a_closing_brace_line_the_filed_recorder_diff_anchors_on(self):
        """A0 probe finding, kept: the C9-IP5 recorder's filed diff (applied to a scratch copy by its own module) takes `}`, `/* C9-P3k END */`, a blank line as its context. The
        starting-point probe did not show it (its edit kept that shape); this unit's first draft folded the last function to one line and the IP5 module went red."""
        want = "\n}\n/* C9-P3k END */\n\n"
        self.assertEqual(self.text.count(want), 1)
        folded = self.text.replace("static void pcx_final(struct lnx *L) {\n    pcx_final_one(&L->pcx);\n    pcx_final_one(&L->pcn);\n}\n/* C9-P3k END */",
                                   "static void pcx_final(struct lnx *L) { pcx_final_one(&L->pcx); pcx_final_one(&L->pcn); }\n/* C9-P3k END */")
        self.assertNotEqual(folded, self.text)
        self.assertEqual(folded.count(want), 0)
        diff = os.path.join(ROOT, "planning", "evidence", "C9-IP5-THE-PLAYER-PLAYS-A-FAMILYS-ROWS-AGAINST-THE-BOX-AND-IS-TUNED-TO-THE-REAL-KERNELS-RECORDED-ACTS", "recorder-clone-diff.txt")
        with tempfile.TemporaryDirectory(prefix="p3m1-ip5-") as d:
            for name, text, expect in (("product", self.text, 0), ("folded", folded, 1)):
                # AWIG-RENAME-BULK: the filed recorder diff is a kept record that names the flat spelling (src/body/vmx.c); the stand-in tree is laid out as it names
                os.makedirs(os.path.join(d, name, "src", "body"))
                _w(os.path.join(d, name, "src", "body", "vmx.c"), text)
                r = subprocess.run(["git", "apply", "--check", "--directory=.", diff], cwd=os.path.join(d, name), capture_output=True, text=True)
                self.assertEqual(r.returncode, expect, "%s: %s" % (name, r.stderr[-200:]))

    def test_the_state_stays_one_frame_with_a_margin(self):
        """A0 (ii) STOP (d): the second function's state lives in the one frame of struct lnx. The host sizeof by a probe compile with the body's flags."""
        with tempfile.TemporaryDirectory(prefix="p3m1-size-") as d:
            def sizeof(text):
                c, o = os.path.join(d, "p.c"), os.path.join(d, "p.o")
                _w(c, text + "\nchar awigos_probe_lnx[sizeof(struct lnx)];\n")
                cf = ("-m64 -mno-red-zone -mno-mmx -mno-sse -mno-sse2 -ffreestanding -fno-pie -fno-stack-protector -fno-asynchronous-unwind-tables "
                      "-fno-unwind-tables -nostdlib -O2 -std=gnu11").split()
                r = subprocess.run(["gcc"] + cf + ["-I", BODY_DIR, "-c", c, "-o", o], capture_output=True, text=True, timeout=300)
                if r.returncode != 0:
                    return None, r.stderr[-300:]
                nm = subprocess.run(["nm", "-S", o], capture_output=True, text=True).stdout
                return int([ln.split()[1] for ln in nm.split("\n") if "awigos_probe_lnx" in ln][0], 16), ""
            n, err = sizeof(self.text)
            self.assertIsNotNone(n, err)
            sys.stderr.write("P3M1-SIZEOF struct lnx = %d of 4096 bytes (margin %d)\n" % (n, 4096 - n))
            self.assertLessEqual(n, 4096)
            self.assertGreater(4096 - n, 512)                                # the margin: room for the next unit's state
            # the plant: two more presented functions' worth of state would not fit (the assert is live)
            big = self.text.replace("    struct pcx pcn;", "    struct pcx pcn; struct pcx pcm[4];", 1)
            self.assertNotEqual(big, self.text)
            n2, err2 = sizeof(big)
            self.assertTrue(n2 is None or n2 > 4096, "the plant fits: %r %r" % (n2, err2))

    def test_the_first_functions_lines_are_what_the_p3k_boot_printed(self):
        # an xHCI-only boot's report is the P3k form plus one BOX-PCI-IRQ line; the P3k readers keep reading the first match (the xHCI)
        s = _read(os.path.join(P3L_EVID, "S-stick.txt"))
        self.assertEqual(len(BOXPCI_PRESENTED_RE.findall(s)), 1)
        b, why = p3k.parse_box(s)
        self.assertIsNotNone(b, why)
        b4, why4 = p3k.parse_box(_read(HELD_Q4B))                            # with two functions, the first match is still the xHCI
        self.assertIsNotNone(b4, why4)
        self.assertEqual((b4["dev"], b4["fn"], b4["cls_ct"]), (4, 0, 0x0C0330))


class TestThePureGateIsCompiledAndDriven(unittest.TestCase):
    """The ruled choice as a pure function of the span, compiled by the host's compiler: the same gate the box's second function calls."""

    def test_green_on_the_product(self):
        rc, out = run_pure_driver(_read(VMX_C))
        self.assertEqual((rc, out.strip()), (0, "GREEN"), out)

    def test_the_gate_reds_the_driver_when_it_is_weakened(self):
        text = _read(VMX_C)
        for name, m in (
                ("the line check dropped: presented-but-unwired", ("    if (rline != wline) { return", "    if (0) { return")),
                ("the line check inverted", ("    if (rline != wline) { return", "    if (rline == wline) { return")),
                ("the wired flag ignored", ("    if (!wired) { return", "    if (0) { return"))):
            rc, out = run_pure_driver(text, mutate=m)
            self.assertEqual(rc, 1, "%s: %s" % (name, out[-200:]))
            self.assertIn("FAIL line", out)


# ═══════════════════════════ guest-gated: the boots (one boot per class, so each can be run alone under both locks) ═══════════════════════════
class TestA1TheModuleBuildsDeterministically(unittest.TestCase):
    """A2's build: the blob built on the guest by the fixture's own build.sh, twice, byte-identical, each .ko's sha256 printed."""
    @classmethod
    def setUpClass(cls):
        _require_guest()

    def test_the_stage_builds_twice_to_the_same_blob(self):
        mod, out = build_module("a1")
        sys.stderr.write("\nP3M1-A1\n%s\n" % out)
        self.assertRegex(out, r"INIT-ELF sha256 9c5b6bc8103287297610080f9da62cd061defde53bdf21e0aad645d5f6d332ac")
        self.assertEqual(len(re.findall(r"^KO ", out, re.M)), 6)

class TestTheChainIdentityLinesCanFail(unittest.TestCase):
    """C9-MAINT-53 (archi :7682 ruling 1, RE-CUT 2): the 0x1B BOX-SET row and the PCI summary line of the both-devices boot, each compared with the kept line READ from the filed
    S-both.txt. The host tests show each function agree with the filed screens and RED on every doctored copy; the guest test (TestA2BothStage) applies both to the live boot."""

    @classmethod
    def setUpClass(cls):
        cls.k = kept(KEPT_BOTH)
        cls.row_n, cls.row = _lines_like(cls.k, ROW_0X1B_RE)[0]
        cls.sum_n, cls.sum = _lines_like(cls.k, SUMMARY_PCI_RE)[0]

    def _row_with(self, word):
        bad = self.k.replace(self.row, self.row.partition("write:")[0] + "write:" + word, 1)
        self.assertNotEqual(bad, self.k)
        return bad

    def _sum_with(self, new):
        bad = self.k.replace(self.sum, new, 1)
        self.assertNotEqual(bad, self.k)
        return bad

    def _without(self, line):
        bad = self.k.replace(line + "\n", "", 1)
        self.assertNotEqual(bad, self.k)
        return bad

    def _doubled(self, line):
        bad = self.k.replace(line + "\n", line + "\n" + line + "\n", 1)
        self.assertNotEqual(bad, self.k)
        return bad

    def _bump(self, key, by):
        return re.sub(r"(%s=)(\d+)" % key, lambda m: m.group(1) + str(int(m.group(2)) + by), self.sum, count=1)

    def test_the_kept_lines_are_one_each_in_the_filed_screen_and_neither_function_faults_on_it(self):
        self.assertEqual(len(_lines_like(self.k, ROW_0X1B_RE)), 1)
        self.assertEqual(len(_lines_like(self.k, SUMMARY_PCI_RE)), 1)
        self.assertEqual(self.row.partition("write:")[2], TOLERATED_WRITE_WORDS[0])
        self.assertEqual(box_set_0x1b_problems(self.k, self.k), [])
        self.assertEqual(pci_summary_problems(self.k, self.k), [])

    def test_neither_function_faults_on_the_later_units_both_shape_screens(self):
        base = os.path.join(ROOT, "planning", "evidence")
        for pattern, want_n in (("C9-P3m4c-*/cells/S-m4c-*both*.txt", 3), ("C9-P3m4d-*/cells/S-u-both*.txt", 2)):
            paths = sorted(glob.glob(os.path.join(base, pattern)))
            self.assertEqual(len(paths), want_n, pattern)
            for p in paths:
                s = _read(p)
                self.assertEqual(box_set_0x1b_problems(s, self.k), [], p)
                self.assertEqual(pci_summary_problems(s, self.k), [], p)
                self.assertEqual(_lines_like(s, ROW_0X1B_RE)[0][1].partition("write:")[2], TOLERATED_WRITE_WORDS[1], p)
                self.assertTrue(_lines_like(s, SUMMARY_PCI_RE)[0][1].endswith(" stor=1"), p)

    def test_the_tolerated_words_are_exactly_the_two_and_each_passes(self):
        self.assertEqual(TOLERATED_WRITE_WORDS, ("not-named", "shadow"))
        for w in TOLERATED_WRITE_WORDS:
            self.assertEqual(box_set_0x1b_problems(self._row_with(w) if w != self.row.partition("write:")[2] else self.k, self.k), [], w)

    def test_the_word_after_write_changed_reds_the_row_function_and_names_the_line(self):
        for w in ("zero", "", "Shadow", "shadow ", "not-named shadow", "shadow\twrite:zero", "ignored"):
            probs = box_set_0x1b_problems(self._row_with(w), self.k)
            self.assertEqual(len(probs), 1, (w, probs))
            self.assertIn("line %d" % self.row_n, probs[0])
            self.assertIn("write:", probs[0])

    def test_the_row_changed_before_write_reds_it_whatever_the_word(self):
        for old, new in (("what=read:host", "what=read:guest"), ("class=MSR", "class=IO"), ("space=msr", "space=io"), ("range=0x000000000000001b", "range=0x000000000000001b ")):
            self.assertIn(old, self.row)
            bad = self.k.replace(self.row, self.row.replace(old, new, 1), 1)
            self.assertNotEqual(bad, self.k)
            probs = box_set_0x1b_problems(bad, self.k)
            if old.startswith("range"):       # the range moved off the row's key: the row is then not found at all
                self.assertTrue(probs, (old, probs))
            else:
                self.assertTrue(any("differs from the kept row" in p for p in probs), (old, probs))
        # a second written word beyond the tolerated one is a fault even when the first word is tolerated
        self.assertTrue(box_set_0x1b_problems(self.k.replace(self.row, self.row + " extra", 1), self.k))

    def test_the_row_missing_or_doubled_reds_the_row_function(self):
        gone = box_set_0x1b_problems(self._without(self.row), self.k)
        self.assertEqual(len(gone), 1)
        self.assertIn("present 0 times", gone[0])
        twice = box_set_0x1b_problems(self._doubled(self.row), self.k)
        self.assertEqual(len(twice), 1)
        self.assertIn("present 2 times", twice[0])
        self.assertIn(str(self.row_n), twice[0])

    def test_the_summary_line_changed_reds_the_summary_function_and_names_the_line(self):
        for name, new in (("a function count changed", self._bump("functions", -1)), ("the bus count changed", self._bump("buses", 1)),
                          ("the bridge count changed", self._bump("bridges", 1)), ("the xhci count changed", self._bump("xhci", -1)),
                          ("the nvme count changed", self._bump("nvme", 1)),
                          ("the nvme count changed under a stor field", self._bump("nvme", 1) + " stor=1")):
            self.assertNotEqual(new, self.sum, name)
            probs = pci_summary_problems(self._sum_with(new), self.k)
            self.assertEqual(len(probs), 1, (name, probs))
            self.assertIn("line %d" % self.sum_n, probs[0], name)

    def test_the_summary_line_missing_or_doubled_reds_the_summary_function(self):
        gone = pci_summary_problems(self._without(self.sum), self.k)
        self.assertEqual(len(gone), 1)
        self.assertIn("present 0 times", gone[0])
        twice = pci_summary_problems(self._doubled(self.sum), self.k)
        self.assertEqual(len(twice), 1)
        self.assertIn("present 2 times", twice[0])

    def test_the_one_optional_stor_field_passes_and_nothing_else_does(self):
        for ok in (self.sum, self.sum + " stor=1", self.sum + " stor=0", self.sum + " stor=12"):
            self.assertEqual(pci_summary_problems(self.k.replace(self.sum, ok, 1), self.k), [], ok)
        for bad in (self.sum + " stor=1 stor=1", self.sum + " stor=x", self.sum + " stor=", self.sum + " stor=1 extra", self.sum + " extra", self.sum + " ",
                    self.sum + "  stor=1", self.sum + " stor=1 ", self.sum + " stor=-1", self.sum + " STOR=1", self.sum + " stor=1\tstor=2"):
            probs = pci_summary_problems(self._sum_with(bad), self.k)
            self.assertEqual(len(probs), 1, (bad, probs))

    def test_a_tolerance_widened_to_any_word_would_pass_the_zero_serial_and_the_real_one_refuses_it(self):
        zero = self._row_with("zero")
        widened = TOLERATED_WRITE_WORDS + ("zero",)
        self.assertEqual(box_set_0x1b_problems(zero, self.k, widened), [])      # the plant: the same function with its tolerance widened passes the doctored serial
        self.assertTrue(box_set_0x1b_problems(zero, self.k))                     # the real tolerance refuses it
        self.assertEqual(box_set_0x1b_problems(zero, self.k, TOLERATED_WRITE_WORDS), box_set_0x1b_problems(zero, self.k))

    def test_a_kept_serial_without_exactly_one_of_each_line_is_a_fault_not_a_pass(self):
        for kept_bad in (self._without(self.row), self._doubled(self.row)):
            self.assertTrue(box_set_0x1b_problems(self.k, kept_bad))
        for kept_bad in (self._without(self.sum), self._doubled(self.sum)):
            self.assertTrue(pci_summary_problems(self.k, kept_bad))
        self.assertTrue(box_set_0x1b_problems("", self.k))
        self.assertTrue(pci_summary_problems("", self.k))

    def _guest_test_verdict(self, serial, keep=None):
        """The BODY of TestA2BothStage's chain-identity test run on the host with `serial` standing in for the live boot (its setUpClass, which needs the guest, is not called)."""
        T, was = TestA2BothStage, os.environ.get("AWIGOS_P3M1_KEEP")
        try:
            if keep is None:
                os.environ.pop("AWIGOS_P3M1_KEEP", None)
            else:
                os.environ["AWIGOS_P3M1_KEEP"] = keep
            T.boot = {"serial": serial}
            res = unittest.TestResult()
            T("test_the_chain_identity_lines_equal_the_kept_ones")(res)
            return res.wasSuccessful()
        finally:
            del T.boot
            if was is None:
                os.environ.pop("AWIGOS_P3M1_KEEP", None)
            else:
                os.environ["AWIGOS_P3M1_KEEP"] = was

    def test_the_guest_tests_body_passes_on_a_filed_screen_and_reds_on_a_doctored_one(self):
        later = _read(sorted(glob.glob(os.path.join(ROOT, "planning", "evidence", "C9-P3m4c-*/cells/S-m4c-both.txt")))[0])
        self.assertTrue(self._guest_test_verdict(self.k))
        self.assertTrue(self._guest_test_verdict(later))
        self.assertFalse(self._guest_test_verdict(self._row_with("zero")))
        self.assertFalse(self._guest_test_verdict(self._without(self.row)))
        self.assertFalse(self._guest_test_verdict(self._sum_with(self._bump("buses", 1))))
        self.assertFalse(self._guest_test_verdict(self._without(self.sum)))
        self.assertFalse(self._guest_test_verdict(self.k, keep="1"))        # a keep-run rewrites the filed screen: refused

    def test_a_header_line_is_never_a_boot_line_for_either_function(self):
        s = "# " + self.row + "\n# " + self.sum + "\n" + self.k
        self.assertEqual(box_set_0x1b_problems(s, self.k), [])
        self.assertEqual(pci_summary_problems(s, self.k), [])


class _StageBoot(unittest.TestCase):
    TAG = SHAPE = PLANT = None
    boot = None

    @classmethod
    def setUpClass(cls):
        _require_guest()
        cls.boot = boot_stage(cls.TAG, cls.SHAPE, ceiling(), cls.PLANT or "")

    def _images_unchanged(self):
        self.assertEqual(self.boot["img_before"], self.boot["img_after"])
        self.assertIn(p3l.STICK_IMAGE_SHA256, self.boot["img_before"])
        self.assertIn(NVME_IMAGE_SHA256, self.boot["img_before"])

    def _uname_around(self):
        for k in ("before", "after"):
            self.assertIn("uname=6.8.0-134-generic", self.boot[k])


class TestA2BothStage(_StageBoot):
    TAG, SHAPE = "both", "both"

    def test_the_conditions(self):
        conds = both_conditions(self.boot["serial"])
        _print_conditions("BOTH", conds, self.boot)
        self.assertLess(self.boot["elapsed"], self.boot["wait_s"])      # D-d
        self.assertEqual(self.boot["ended"], "marker")
        for cid, ok, why in conds:
            self.assertTrue(ok, "%s NOT MET: %s" % (cid, why))
        self.assertTrue(line_bytes_agree(self.boot["serial"]))
        self._images_unchanged()
        self._uname_around()

    def test_the_chain_identity_lines_equal_the_kept_ones(self):
        """C9-MAINT-53: the live both-devices boot's 0x1B BOX-SET row and PCI summary line against the kept lines of the filed S-both.txt. A keep-run (AWIGOS_P3M1_KEEP=1)
        rewrites that file before this test reads it, so the kept lines would be the boot's own: refused."""
        self.assertNotEqual(os.environ.get("AWIGOS_P3M1_KEEP"), "1", "this run rewrites the filed %s, so its lines are not independent of the boot" % KEPT_BOTH)
        k = kept(KEPT_BOTH)
        probs = box_set_0x1b_problems(self.boot["serial"], k) + pci_summary_problems(self.boot["serial"], k)
        self.assertEqual(probs, [], "; ".join(probs))


class TestA3NoDiskControl(_StageBoot):
    TAG, SHAPE = "nodisk", "nodisk"

    def test_the_absent_disk_reds_d_a_by_its_missing_lines(self):
        conds = both_conditions(self.boot["serial"])
        _print_conditions("NODISK", conds, self.boot)
        self.assertFalse(dict((c, ok) for c, ok, _ in conds)["D-a"])
        p = pieces(self.boot["serial"])
        self.assertTrue(all(p[k] for k in STICK_PIECES))
        self.assertEqual([k for k in DISK_PIECES if p[k]], [])
        self.assertRegex(self.boot["serial"], r"/dev/nvme0n1 NOT found within 8000 ms")


class TestA3NoStickControl(_StageBoot):
    TAG, SHAPE = "nostick", "nostick"

    def test_the_absent_stick_reds_d_a_by_its_missing_lines(self):
        conds = both_conditions(self.boot["serial"])
        _print_conditions("NOSTICK", conds, self.boot)
        self.assertFalse(dict((c, ok) for c, ok, _ in conds)["D-a"])
        p = pieces(self.boot["serial"])
        self.assertEqual([k for k in STICK_PIECES if p[k]], [])
        self.assertTrue(all(p[k] for k in DISK_PIECES))
        self.assertRegex(self.boot["serial"], r"/dev/sda NOT found within 8000 ms")


class TestA3RuledChoiceTheDiskOnItsDefaultSlot(_StageBoot):
    TAG, SHAPE = "defslot", "defslot"

    def test_the_unplanted_box_presents_the_controller_only(self):
        ok, why = ruled_choice(self.boot["serial"])
        _print_conditions("DEFSLOT", [("ruled-choice", ok, why)], self.boot)
        self.assertTrue(ok, why)
        self.assertLess(self.boot["elapsed"], self.boot["wait_s"])
        self.assertEqual(self.boot["ended"], "marker")


class TestA3RuledChoicePlantedBoxPresentsItUnwired(_StageBoot):
    TAG, SHAPE, PLANT = "plant-unwired", "defslot", PLANT_UNWIRED

    def test_the_same_boot_reads_red_at_the_disks_lines_and_ends_at_the_ceiling(self):
        conds = both_conditions(self.boot["serial"])
        ok, why = unwired_shape(dict_serial_with_header(self.boot))
        _print_conditions("PLANT-UNWIRED", conds + [("unwired-shape", ok, why)], self.boot)
        self.assertFalse(dict((c, ok2) for c, ok2, _ in conds)["D-a"])
        self.assertTrue(ok, why)
        self.assertEqual(self.boot["ended"], "ceiling")


def dict_serial_with_header(boot):
    """The kept form of a boot's serial: the header line first, as the kept files carry it."""
    return "# boot x: ended=%s elapsed=%.1f s (ceiling %d s)\n%s" % (boot["ended"], boot["elapsed"], boot["wait_s"], boot["serial"])


if __name__ == "__main__":
    unittest.main()
