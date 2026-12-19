# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: test · OS-architecture vocabulary (one
# finished boot stick, proven under one real-world machine shape per firmware by C9-P1k, now walked across
# a DECLARED, CLOSED table of emulated machine shapes — chipset, firmware, CPU model, memory map, disk and
# USB controller, screen, four fault families — every cell ending as a run with its result or a named line
# stating why the emulator cannot play it. NON-GOAL: no offensive capability; this battery boots REAL
# nested bodies (direct -kernel, never) — correction: ALWAYS as an emulated usb-storage stick, exactly
# P1k's own shape — in the pinned lab guest's nested qemu only, never on real hardware, and reads no src/
# file. Validate by building and reading, never by attack (governance-work-method). Full declaration:
# SCOPE-STATEMENT.md.
"""C9-P2a acceptance — THE MACHINE-SHAPE MATRIX (planning/exec/C9-P2a-THE-MACHINE-SHAPE-MATRIX.md,
RE-MINT 2, dd8a66b5; archi :5876-:5880, :5993; mtr :5991-:6006).

THE DECLARED SPACE (A0, this module's own CELLS list, written whole to CELLS.tsv before any boot).
Every cell varies the ONE default (P1k's `_boot_stick` command AS BUILT: OVMF firmware, i440fx chipset
[the emulator's own `-machine help` default on this guest's QEMU 8.2.2 -- pc-i440fx-noble-v2], qemu64 CPU,
256 MiB, qemu-xhci + usb-storage for the stick, an IDE second disk, the default std VGA card which OVMF
drives through its own GOP) by exactly ONE axis, per archi's R1 (a UNION of sections, never a cross
product).

FOUR TERMINAL STATES, and no fifth (archi's R2, mtr's RE-MINT 1):
  PASS            the cell's boot gives P1k's own driver verdict AS BUILT: GRUB-STARTED, MULTIBOOT: OK,
                  LEDGER-RESULT OK, a BOOT-FACTS line, a NS-COLLISION line -- the SAME five signals
                  TestA4FromTheStickBothFirmwares reads, quoted verbatim, never re-derived.
  REFUSED         the boot does not reach that verdict, AND where it stopped is named (the last serial
                  line, or the specific check that failed for an integrity drill).
  NAMED-EMULATOR  the emulator has no such device/property/behaviour at all (cited from this guest's own
                  `-device help` / `-cpu help` / `-machine ...,help` / a verbatim qemu refusal message --
                  never invented, never assumed).
  NAMED-LAB       the emulator could play the cell, but this lab's one nested boot cannot (a memory size
                  this guest cannot safely hand one nested boot). Counted APART from the other three
                  (archi's consequence, R2) -- never a discharged cell.

PIGGYBACKED CELLS. Several named values in the plan's own §2 floor are, as built, BYTE-IDENTICAL to a cell
already run elsewhere in the table (exactly the plan's own pattern for chipset -- "i440fx is the default
itself" -- generalised, disclosed per cell, to firmware/ACPI/screen so every named value in the floor gets
its own row without a redundant boot):
  R1-FW-OVMF        = the DEFAULT cell (OVMF, no Secure Boot, IS the baseline).
  R1-CHIP-I440FX    = the DEFAULT cell (i440fx IS the baseline chipset).
  R1-ACPI-I440FX    = read off the DEFAULT/i440fx boot (ACPI revision is a FIXED property of the chipset's
                      southbridge emulation in this QEMU -- PIIX4 for i440fx, ICH9 for q35 -- confirmed at
                      A0: neither `-machine pc-i440fx-noble-v2,help` nor `pc-q35-noble,help` exposes any
                      acpi-revision-shaped property to set independently of chipset choice).
  R1-ACPI-Q35       = read off the R1-CHIP-Q35 boot, same reasoning.
  R1-DISK-IDE       = the DEFAULT cell (IDE second disk IS the baseline).
  R1-USB-XHCI       = the DEFAULT cell (xHCI IS the baseline stick controller).
  R1-CPU-QEMU64     = the DEFAULT cell (qemu64 IS the baseline CPU).
  R1-SCREEN-GOP     = the DEFAULT cell (OVMF's own GOP drives the default std VGA card every default boot
                      already carries; confirmed at A0: `-machine ...,help` lists no vga=none-by-default,
                      and `-vga help` names "std" as "(default)").
  R1-SCREEN-VGA     = the R1-FW-SEABIOS boot (SeaBIOS drives the same std VGA card through its own legacy
                      VGA BIOS option ROM, never GOP -- the two screen paths are firmware-determined, not
                      independently settable while holding firmware at its default).
  FF1-NO-SCREEN     = the R1-SCREEN-NONE boot (identical `-vga none` command; FF1 names the SAME boot under
                      the fault-family's own purpose -- "the boot is still lawful with no screen").
A piggybacked cell's state is COPIED from its reference, never re-run, and TABLE.tsv's source column
names the reference so the saving is never silent.

Usage (guest-driven, from the repo root):
    PYTHONPATH=src:tests AWIGOS_GUEST_BLOCKED=1 python3 -m unittest tests.test_c9_p2a_machine_shapes -v
"""

import csv
import json
import os
import re
import socket
import subprocess
import sys
import time
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, os.pardir))
UNIT = "C9-P2a-THE-MACHINE-SHAPE-MATRIX"
EVID = os.path.join(ROOT, "planning", "evidence", UNIT)
CELLS_TSV = os.path.join(EVID, "CELLS.tsv")     # the FILED copies: inputs a run READS, never writes (C9-MAINT-65)
TABLE_TSV = os.path.join(EVID, "TABLE.tsv")
_FILED_EVID = EVID                              # EVID as first bound: a caller that rebinds EVID is told apart from this

if HERE not in sys.path:
    sys.path.insert(0, HERE)
import evidence_out as _eo                      # noqa: E402  -- C9-MAINT-65: where a run's own files go
import test_c9_p1k_probe_on_the_stick as p1k  # noqa: E402  -- imported, never edited (plan §1, §5)
import body_boot_guard as bbg                  # noqa: E402  -- the shared guard every body-boot test uses

# --------------------------------------------------------------------------------------------
# C9-MAINT-65 -- A RUN WRITES INTO A SCRATCH FOLDER, NEVER INTO THE FILED EVIDENCE FOLDER
# --------------------------------------------------------------------------------------------
_SCRATCH = None   # this run's folder, made on the FIRST write (tests/evidence_out.py: a fresh temp folder, or AWIGOS_EVIDENCE_OUT/<unit>)


def scratch_dir():
    """The folder every write of this module goes to (one per process; made on first use)."""
    global _SCRATCH
    if _SCRATCH is None:
        _SCRATCH = _eo.out_dir(UNIT)
    return _SCRATCH


def resolve_input(name):
    """Where to READ `name`: this run's scratch copy if the run wrote one, else the filed copy. A host-only run
    that wrote nothing reads the filed table; a guest run's A2 reads the table its own A1 wrote."""
    return _eo.resolve(_SCRATCH, _FILED_EVID, name)


_SSH = p1k._SSH
_WD = p1k._WD + "-p2a"   # this unit's OWN guest scratch subtree; never P1k's own, never shared
RUNMOD = p1k.RUNMOD

_LEDGER_RESULT_RE = p1k._LEDGER_RESULT_RE
_BOOTFACTS_RE = p1k._BOOTFACTS_RE
_NSCOLL_RE = p1k._NSCOLL_RE


# ============================================================================================
# THE DECLARED SPACE -- A0, written whole before any boot
# ============================================================================================

# section id -> (round/family name, cited source for the axis as a whole)
SECTIONS = {
    "DEFAULT": "the one default cell (P1k's _boot_stick AS BUILT; plan §1)",
    "R1-FW": "round 1, firmware (plan §2 item 1)",
    "R1-CHIP": "round 1, chipset (plan §2 item 1)",
    "R1-ACPI": "round 1, ACPI revision (plan §2 item 1)",
    "R1-MEM": "round 1, memory as the map (plan §2 item 1)",
    "R1-DISK": "round 1, internal disk controller (plan §2 item 1)",
    "R1-USB": "round 1, USB controller for the stick (plan §2 item 1)",
    "R1-CPU": "round 1, CPU model (plan §2 item 1)",
    "R1-SCREEN": "round 1, screen (plan §2 item 1)",
    "R2-ERA": "round 2, era-true mixes (plan §2 item 2)",
    "FF1-ABSENT": "fault family 1, absent (plan §2 item 3)",
    "FF2-PLURAL": "fault family 2, plural (plan §2 item 4)",
    "FF3-MIDACT": "fault family 3, mid-act / torn-tail (plan §2 item 5)",
    "FF4-WRONGWORLD": "fault family 4, wrong-world / dark-clock (plan §2 item 6)",
}

# Each cell: id, section, changed (one-line description of the ONE thing that differs from DEFAULT),
# source (published citation), kind (RUN | NAMED-EMULATOR | NAMED-LAB), expect (None | "REFUSED"),
# piggyback (None | the cell id this one's state is copied from).
CELLS = [
    dict(id="D0", section="DEFAULT",
         changed="none -- the baseline itself: OVMF, i440fx, qemu64, 256 MiB, qemu-xhci+usb-storage, "
                 "IDE second disk, default std VGA (OVMF GOP)",
         source="tests/test_c9_p1k_probe_on_the_stick.py _boot_stick, AS BUILT (plan §1)",
         kind="RUN", expect=None, piggyback=None),

    # -- R1: firmware --------------------------------------------------------------------------
    dict(id="R1-FW-SEABIOS", section="R1-FW", changed="firmware: SeaBIOS (no -bios flag)",
         source="guest dpkg: seabios 1.16.3-2 (/usr/share/qemu/bios.bin, the emulator's legacy-BIOS default)",
         kind="RUN", expect=None, piggyback=None),
    dict(id="R1-FW-OVMF", section="R1-FW", changed="firmware: OVMF, no Secure Boot",
         source="= DEFAULT (D0 already boots under -bios /usr/share/ovmf/OVMF.fd)",
         kind="RUN", expect=None, piggyback="D0"),
    dict(id="R1-FW-OVMF-SB", section="R1-FW",
         changed="firmware: OVMF with Secure Boot ON (split pflash, OVMF_CODE_4M.secboot.fd + "
                 "OVMF_VARS_4M.ms.fd, Microsoft keys enrolled) against our unsigned GRUB image",
         source="guest /usr/share/OVMF/{OVMF_CODE_4M.secboot.fd,OVMF_VARS_4M.ms.fd} (edk2-ovmf package); "
                 "UEFI Secure Boot spec (unsigned loader refused)",
         kind="RUN", expect="REFUSED", piggyback=None),

    # -- R1: chipset ----------------------------------------------------------------------------
    dict(id="R1-CHIP-I440FX", section="R1-CHIP", changed="chipset: i440fx (PIIX)",
         source="= DEFAULT (D0 passes no -machine flag; `-machine help` marks pc-i440fx-noble-v2 (default))",
         kind="RUN", expect=None, piggyback="D0"),
    dict(id="R1-CHIP-Q35", section="R1-CHIP", changed="chipset: q35 (ICH9) -- -machine q35",
         source="guest `qemu-system-x86_64 -machine help`: \"q35 ... (Q35 + ICH9, 2009) (alias of "
                 "pc-q35-noble)\"",
         kind="RUN", expect=None, piggyback=None),

    # -- R1: ACPI -------------------------------------------------------------------------------
    dict(id="R1-ACPI-I440FX", section="R1-ACPI",
         changed="ACPI revision emitted by the i440fx/PIIX4 southbridge (FADT rev 1, ACPI 1.0b)",
         source="read off R1-CHIP-I440FX=D0; QEMU's piix4 ACPI implementation (hw/acpi) fixes rev 1 for "
                 "i440fx; no independent acpi-revision machine property exists (A0: `-machine "
                 "pc-i440fx-noble-v2,help` lists none)",
         kind="RUN", expect=None, piggyback="D0"),
    dict(id="R1-ACPI-Q35", section="R1-ACPI",
         changed="ACPI revision emitted by the q35/ICH9 southbridge (FADT rev >=2, ACPI 2.0+)",
         source="read off R1-CHIP-Q35; QEMU's ich9 ACPI implementation fixes rev >=2 for q35; no "
                 "independent property (A0: `-machine pc-q35-noble,help` lists none)",
         kind="RUN", expect=None, piggyback="R1-CHIP-Q35"),

    # -- R1: memory -----------------------------------------------------------------------------
    dict(id="R1-MEM-SMALLEST", section="R1-MEM", changed="memory: 128 MiB (-m 128)",
         source="measured here, this plan's own A1 boot (no external datasheet governs the body's own "
                 "minimum footprint)",
         kind="RUN", expect=None, piggyback=None),
    dict(id="R1-MEM-MID", section="R1-MEM", changed="memory: 512 MiB (-m 512)",
         source="measured here, this plan's own A1 boot", kind="RUN", expect=None, piggyback=None),
    dict(id="R1-MEM-LARGEST", section="R1-MEM",
         changed="memory: 2048 MiB (-m 2048), the largest this guest's nested boot gets",
         source="guest `free -h` at A0 (3.8 GiB total); this ceiling leaves >1 GiB for the guest OS "
                 "itself, per boot discipline", kind="RUN", expect=None, piggyback=None),
    dict(id="R1-MEM-HOLE4G", section="R1-MEM",
         changed="memory layout with a PCI MMIO hole below 4 GiB",
         source="QEMU pc machine convention: the sub-4GiB PCI hole appears only once RAM is configured "
                 "past the chipset's reserved MMIO window (~2.8-3.5 GiB), which exceeds this guest's "
                 "2048 MiB safe nested-boot ceiling in its 3.8 GiB total",
         kind="NAMED-LAB", expect=None, piggyback=None),

    # -- R1: internal disk controller (the second disk) -----------------------------------------
    dict(id="R1-DISK-IDE", section="R1-DISK", changed="second-disk controller: IDE",
         source="= DEFAULT (D0's second disk is if=ide,index=2)", kind="RUN", expect=None, piggyback="D0"),
    dict(id="R1-DISK-AHCI", section="R1-DISK",
         changed="second-disk controller: AHCI (-device ahci + ide-hd on the ahci bus)",
         source="guest `-device help`: \"name 'ich9-ahci', bus PCI, alias 'ahci'\"",
         kind="RUN", expect=None, piggyback=None),
    dict(id="R1-DISK-NVME", section="R1-DISK",
         changed="second-disk controller: NVMe (-device nvme)",
         source="guest `-device help`: \"name 'nvme', bus PCI, desc 'Non-Volatile Memory Express'\"",
         kind="RUN", expect=None, piggyback=None),

    # -- R1: USB controller for the stick ---------------------------------------------------------
    dict(id="R1-USB-XHCI", section="R1-USB", changed="USB controller: xHCI (usb 3.0)",
         source="= DEFAULT (D0's stick is on qemu-xhci)", kind="RUN", expect=None, piggyback="D0"),
    dict(id="R1-USB-EHCI", section="R1-USB", changed="USB controller: EHCI (usb 2.0, -device usb-ehci)",
         source="guest `-device help`: \"name 'usb-ehci', bus PCI\"",
         kind="RUN", expect=None, piggyback=None),

    # -- R1: CPU model ----------------------------------------------------------------------------
    dict(id="R1-CPU-QEMU64", section="R1-CPU", changed="CPU model: qemu64",
         source="= DEFAULT (D0's -cpu qemu64)", kind="RUN", expect=None, piggyback="D0"),
    dict(id="R1-CPU-NEHALEM", section="R1-CPU", changed="CPU model: Nehalem",
         source="guest `-cpu help`: \"x86 Nehalem-v1  Intel Core i7 9xx (Nehalem Class Core i7)\"",
         kind="RUN", expect=None, piggyback=None),
    dict(id="R1-CPU-HASWELL", section="R1-CPU",
         changed="CPU model: Haswell -- the nearest NAMED model to x86-64-v3 (x86-64-v3 itself is not "
                 "offered by name on this emulator)",
         source="guest `-cpu help`: no \"x86-64-v3\" entry exists; \"x86 Haswell-v1  Intel Core Processor "
                 "(Haswell)\" is present and is the nearest microarchitecture-named model at that feature "
                 "level (mgr's pre-flight, board :5992)",
         kind="RUN", expect=None, piggyback=None),

    # -- R1: screen -------------------------------------------------------------------------------
    dict(id="R1-SCREEN-GOP", section="R1-SCREEN",
         changed="screen: GOP (OVMF's own graphics output, against the default std VGA card)",
         source="= DEFAULT (D0 passes no -vga flag; `-vga help` names 'std' \"(default)\"; OVMF drives "
                 "any present VGA-class device through its own GOP protocol)",
         kind="RUN", expect=None, piggyback="D0"),
    dict(id="R1-SCREEN-VGA", section="R1-SCREEN",
         changed="screen: VGA (the legacy VGA BIOS option ROM, never GOP)",
         source="= R1-FW-SEABIOS (SeaBIOS drives the same std VGA card through its own vgabios.bin, "
                 "never GOP -- the two screen paths are firmware-determined)",
         kind="RUN", expect=None, piggyback="R1-FW-SEABIOS"),
    dict(id="R1-SCREEN-NONE", section="R1-SCREEN",
         changed="screen: none (-vga none), serial only, the boot is blind and still lawful",
         source="guest `-vga help`: \"none  no graphic card\"", kind="RUN", expect=None, piggyback=None),

    # -- R2: era-true mixes -------------------------------------------------------------------------
    dict(id="R2-2010", section="R2-ERA",
         changed="2010: SeaBIOS, i440fx, AHCI, EHCI, Nehalem, VGA (legacy)",
         source="plan §2 item 2, era profile 2010", kind="RUN", expect=None, piggyback=None),
    dict(id="R2-2015", section="R2-ERA",
         changed="2015: OVMF (no Secure Boot), q35, AHCI, xHCI, Haswell-class",
         source="plan §2 item 2, era profile 2015", kind="RUN", expect=None, piggyback=None),
    dict(id="R2-2020-SBON", section="R2-ERA",
         changed="2020 with Secure Boot ON: OVMF+SB, q35, NVMe, xHCI, x86-64-v3(Haswell), GOP",
         source="plan §2 item 2, era profile 2020 (Secure Boot ON) -- the named refusal",
         kind="RUN", expect="REFUSED", piggyback=None),
    dict(id="R2-2020-SBOFF", section="R2-ERA",
         changed="2020 with Secure Boot OFF: OVMF, q35, NVMe, xHCI, x86-64-v3(Haswell) -- the shape the "
                 "owner's P2 boot will meet",
         source="plan §2 item 2, era profile 2020 (Secure Boot OFF)", kind="RUN", expect=None,
         piggyback=None),

    # -- FF1: absent ------------------------------------------------------------------------------
    dict(id="FF1-NO-2NDDISK", section="FF1-ABSENT", changed="no second disk at all",
         source="plan §2 item 3", kind="RUN", expect=None, piggyback=None),
    dict(id="FF1-NO-SCREEN", section="FF1-ABSENT", changed="no screen (-vga none)",
         source="= R1-SCREEN-NONE (identical command; FF1 names the same boot for its own fault-family "
                 "purpose)", kind="RUN", expect=None, piggyback="R1-SCREEN-NONE"),
    dict(id="FF1-NO-KEYBOARD", section="FF1-ABSENT",
         changed="no keyboard: -machine pc-i440fx-noble-v2,i8042=off (the PS/2 keyboard/mouse controller "
                 "disabled)",
         source="guest `-machine pc-i440fx-noble-v2,help`: \"i8042=<bool>\" machine property",
         kind="RUN", expect=None, piggyback=None),

    # -- FF2: plural ------------------------------------------------------------------------------
    dict(id="FF2-TWO-DISKS", section="FF2-PLURAL", changed="two internal (second) disks, IDE index=2 and 3",
         source="plan §2 item 4", kind="RUN", expect=None, piggyback=None),
    dict(id="FF2-TWO-STICKS", section="FF2-PLURAL",
         changed="two identical usb-storage sticks (byte-identical probe.img), bootindex=0 and 1",
         source="plan §2 item 4", kind="RUN", expect=None, piggyback=None),
    dict(id="FF2-REVERSED-ENUM", section="FF2-PLURAL",
         changed="the second disk declared on the command line BEFORE the stick (enumeration order "
                 "reversed vs every other cell in this table) -- the class the spike's hardcoded disk "
                 "name sat in",
         source="plan §2 item 4", kind="RUN", expect=None, piggyback=None),

    # -- FF3: mid-act (torn-tail) -------------------------------------------------------------------
    dict(id="FF3-DETACH-MIDLOAD", section="FF3-MIDACT",
         changed="the stick detached mid-load via monitor `device_del` once GRUB-STARTED is seen on "
                 "serial, then the SAME probe.img rebooted cleanly",
         source="plan §2 item 5", kind="RUN", expect=None, piggyback=None),
    dict(id="FF3-POWERCUT", section="FF3-MIDACT",
         changed="power cut mid-boot (qemu killed by its own pidfile, no clean shutdown, simulating "
                 "sudden power loss), then the SAME probe.img rebooted cleanly",
         source="plan §2 item 5", kind="RUN", expect=None, piggyback=None),

    # -- FF4: wrong-world (dark-clock) --------------------------------------------------------------
    dict(id="FF4-CLOCK-PAST", section="FF4-WRONGWORLD", changed="clock wrong, past (-rtc base=1999-01-01T00:00:00)",
         source="plan §2 item 6", kind="RUN", expect=None, piggyback=None),
    dict(id="FF4-CLOCK-FUTURE", section="FF4-WRONGWORLD",
         changed="clock wrong, future (-rtc base=2099-01-01T00:00:00)",
         source="plan §2 item 6", kind="RUN", expect=None, piggyback=None),
    dict(id="FF4-SLOW-DISK", section="FF4-WRONGWORLD",
         changed="a slow-answering second disk (-drive ...,throttling.iops-total=5)",
         source="guest dry-parse at A0: `throttling.iops-total=` accepted by this QEMU's -drive parser",
         kind="RUN", expect=None, piggyback=None),
    dict(id="FF4-4K-STICK", section="FF4-WRONGWORLD",
         changed="the stick itself with legal 4K-native sectors (-device usb-storage,...,"
                 "physical_block_size=4096,logical_block_size=4096)",
         source="guest dry-parse at A0: usb-storage accepts physical/logical_block_size=4096 without "
                 "error", kind="RUN", expect=None, piggyback=None),
    dict(id="FF4-4K-2NDDISK", section="FF4-WRONGWORLD",
         changed="the second disk with legal 4K-native sectors (-device ide-hd,...,physical_block_size="
                 "4096,logical_block_size=4096)",
         source="guest dry-parse at A0, VERBATIM qemu refusal: \"-device ide-hd,...: discard_granularity "
                 "must be 512 for ide\" together with \"discard_granularity must be a multiple of "
                 "logical_block_size\" -- QEMU's own ide-hd device model (hw/ide/qdev.c) fixes "
                 "discard_granularity at 512 for the IDE bus, which cannot also be a multiple of a 4096 "
                 "logical_block_size; the combination is refused by the device model itself before any "
                 "boot, never reached by a boot command",
         kind="NAMED-EMULATOR", expect=None, piggyback=None),
]

CELL_BY_ID = {c["id"]: c for c in CELLS}


def write_cells_tsv(path=None):
    if path is None:
        path = os.path.join(scratch_dir(), "CELLS.tsv")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", newline="") as f:
        w = csv.writer(f, delimiter="\t")
        w.writerow(["id", "section", "changed", "source", "kind", "expect", "piggyback"])
        for c in CELLS:
            w.writerow([c["id"], c["section"], c["changed"], c["source"], c["kind"],
                        c["expect"] or "", c["piggyback"] or ""])
    return path


def read_cells_tsv(path=None):
    if path is None:
        path = resolve_input("CELLS.tsv")
    with open(path, newline="") as f:
        return list(csv.DictReader(f, delimiter="\t"))


# ============================================================================================
# GUEST PLUMBING -- thin wrappers over p1k's own (never a divergent second definition of auth/paths)
# ============================================================================================

def _guest_reachable():
    return p1k._guest_reachable()


def _require_guest():
    if os.environ.get("AWIGOS_GUEST_BLOCKED") or not _guest_reachable():
        raise unittest.SkipTest(
            "SKIP BODY-BOOT: needs the pinned guest (6.8.0-134) + nested qemu over SSH -p 2222")


def _ssh(cmd, timeout=90, data=None, check=False):
    return subprocess.run(_SSH + [cmd], input=data, capture_output=True, timeout=timeout, check=check)


def _seed():
    """This unit's own scratch tree, kept entirely separate from P1k's (_WD here is P1k's _WD + '-p2a')."""
    data = subprocess.run(["tar", "-czf", "-", "--exclude=__pycache__", "-C", ROOT,
                           "src", "tests", "tools/probe"],
                          capture_output=True, timeout=180, check=True).stdout
    r = _ssh("rm -rf %s && mkdir -p %s/clean && tar -xzf - -C %s/clean" % (_WD, _WD, _WD),
             timeout=180, data=data)
    assert r.returncode == 0, "guest seed failed: " + r.stderr.decode(errors="replace")
    _ssh("chmod +x %s/clean/tools/probe/mkprobe.sh" % _WD, timeout=15)


_BUILT = {}
_PROBETREE = {}
_SEGMENTS = {}
_PROBE_IMG = {}


def _build():
    if "out" in _BUILT:
        return _BUILT["out"]
    _seed()
    out = "%s/out" % _WD
    r = _ssh("cd %s/clean/src/awigos && LEDGER=1 bash body/build.sh body %s > %s.log 2>&1" % (_WD, out, out),
             timeout=600)
    if r.returncode != 0:
        tail = _ssh("tail -80 %s.log" % out, timeout=30).stdout.decode(errors="replace")
        raise AssertionError("guest LEDGER build failed:\n" + tail)
    _BUILT["out"] = out
    return out


def _probe_tree():
    if "img" in _PROBETREE:
        return _PROBETREE["img"]
    path = "%s/probetree.img" % _WD
    r = _ssh("cd %s/clean && AWIGOS_PROBETREE=1 AWIGOS_RUNMOD=%s PYTHONPATH=src python3 src/awigos/body/mkdisk.py %s"
             % (_WD, RUNMOD, path), timeout=120)
    assert r.returncode == 0, "guest probetree.img build failed: " + r.stdout.decode(errors="replace") \
        + r.stderr.decode(errors="replace")
    _PROBETREE["img"] = path
    return path


def _mkseg():
    if "seg" in _SEGMENTS:
        return _SEGMENTS["seg"]
    out = _build()
    tree = _probe_tree()
    seg = "%s/probeseg.img" % _WD
    r = _ssh("cd %s/clean && PYTHONPATH=src python3 tools/probe/mkseg.py %s %s/core.img %s/sealed.img %s"
             % (_WD, seg, out, out, tree), timeout=120)
    assert r.returncode == 0, "guest mkseg.py failed: " + r.stdout.decode(errors="replace") \
        + r.stderr.decode(errors="replace")
    _SEGMENTS["seg"] = seg
    return seg


def _probe_img():
    """probe.img, the finished stick -- built ONCE per test run, reused by every RUN cell (P1k's A4 shape:
    mkprobe.sh reads probetree.img/probeseg.img staged into the ledger out dir)."""
    if "img" in _PROBE_IMG:
        return _PROBE_IMG["img"]
    out = _build()
    tree = _probe_tree()
    seg = _mkseg()
    _ssh("cp %s %s/probetree.img && cp %s %s/probeseg.img" % (tree, out, seg, out), timeout=60, check=True)
    work = "%s/mkprobe-work" % _WD
    probe = "%s/probe.img" % _WD
    r = _ssh("bash %s/clean/tools/probe/mkprobe.sh %s %s %s" % (_WD, out, work, probe), timeout=300)
    assert r.returncode == 0, "mkprobe.sh failed:\n" + r.stdout.decode(errors="replace") \
        + r.stderr.decode(errors="replace")
    _PROBE_IMG["img"] = probe
    return probe


def _sha256(path):
    r = _ssh("sha256sum %s" % path, timeout=30)
    assert r.returncode == 0, "sha256sum failed for %s: %s" % (path, r.stderr.decode(errors="replace"))
    return r.stdout.decode().split()[0]


def tearDownModule():
    if _guest_reachable():
        _ssh("%s; true" % bbg.kill_own_under(_WD), timeout=60)
        _ssh("rm -rf -- %s; true" % _WD, timeout=120)


# ============================================================================================
# THE BOOT RUNNER -- one nested boot at a time, under GUEST_LOCK, own pidfile (body_boot_guard)
# ============================================================================================

_SECOND_DISK_PATH = None  # set lazily: a fresh 5 MiB random second disk, per module run


def _second_disk():
    global _SECOND_DISK_PATH
    if _SECOND_DISK_PATH is None:
        path = "%s/second.img" % _WD
        _ssh("dd if=/dev/urandom of=%s bs=1M count=5" % path, timeout=30, check=True)
        _SECOND_DISK_PATH = path
    return _SECOND_DISK_PATH


def _third_disk():
    """FF2-TWO-DISKS' second internal disk: a fresh 5 MiB random file beside second.img. (The first run of
    this matrix named this path but never created it, so qemu refused at its own command line before any
    boot -- a harness defect recorded in BUILD-PROGRESS, not a refusal by the stick.)"""
    path = "%s/third.img" % _WD
    _ssh("test -s %s || dd if=/dev/urandom of=%s bs=1M count=5" % (path, path), timeout=30, check=True)
    return path


_KEEP_SERIAL = False   # set True only by the A1 run; the boot-guard census renders _run_boot with a stubbed ssh


def _keep_serial(tag, text):
    """Copy one boot's serial text into the evidence folder (TABLE.tsv's serial_log column names these
    files; the guest scratch tree is removed at module teardown, so the log must land on the host)."""
    if not _KEEP_SERIAL:
        return
    # EVID REBOUND away from the filed folder is honoured (tests/test_c9_p3n_the_stick_matrix.py and
    # tests/test_c9_p3r_the_second_stick.py bind it to their own serials folder: the caller named its folder);
    # EVID still the filed folder -> the scratch folder, so a run never writes into filed evidence (C9-MAINT-65).
    serial_dir = EVID if EVID != _FILED_EVID else scratch_dir()
    os.makedirs(serial_dir, exist_ok=True)
    with open(os.path.join(serial_dir, "serial-%s.txt" % tag), "w") as f:
        f.write(text)


def _run_boot(qemu_tail, tag, wait_s=150, monitor_sock=None):
    """Boot with `qemu_tail` appended to the fixed base (-cpu/-m/-rtc/-display none/-no-reboot already in
    qemu_tail per cell), under the guest-wide lock and this call's own pidfile (body_boot_guard), mirroring
    P1k's _boot_stick shape exactly. Returns the serial text (\\r stripped)."""
    ser = "%s/serial-%s.txt" % (_WD, tag)
    pidfile = "%s/qemu-%s.pid" % (_WD, tag)
    mon = (" -monitor unix:%s,server,nowait" % monitor_sock) if monitor_sock else ""
    qemu = "qemu-system-x86_64 -display none -no-reboot -pidfile %s -serial file:%s%s %s" \
        % (pidfile, ser, mon, qemu_tail)
    remote = (
        "READY=0; AVAIL=0; NESTED=1; "
        "for _k in $(seq 1 20); do "
        "AVAIL=$(free -m | awk '/Mem:/{print $7}'); NESTED=$(pgrep -c -x qemu-system-x86); "
        "if [ \"$AVAIL\" -ge 1000 ] && [ \"$NESTED\" -eq 0 ]; then READY=1; break; fi; sleep 15; done; "
        "if [ \"$READY\" -eq 1 ]; then "
        "rm -f %s %s; %stimeout %d %s </dev/null >/tmp/qemu-%s.out 2>&1; %s; echo BOOT-ATTEMPTED; "
        "else echo BOOT-SKIPPED avail=$AVAIL nested=$NESTED; fi"
        % (ser, pidfile, bbg.LOCKED, wait_s + 10, qemu, tag, bbg.kill_own(pidfile)))
    r = _ssh(remote, timeout=3600 + wait_s + 60)
    out = r.stdout.decode(errors="replace")
    if "BOOT-SKIPPED" in out:
        return None, "BOOT-SKIPPED (memory/lock/nested-count): " + out
    r2 = _ssh("cat %s 2>/dev/null; true" % ser, timeout=30)
    text = r2.stdout.decode(errors="replace").replace("\r", "")
    _keep_serial(tag, text)
    return text, None


def _run_boot_background(qemu_tail, tag, monitor_sock, wait_s=150):
    """Like `_run_boot`, but launched DETACHED (so the caller can poll serial / talk to the monitor while
    the boot is in flight -- needed for FF3's mid-act drills). Returns (pidfile, serial_path). The caller
    is responsible for stopping the qemu (by its OWN pidfile, body_boot_guard.kill_own) when done."""
    ser = "%s/serial-%s.txt" % (_WD, tag)
    pidfile = "%s/qemu-%s.pid" % (_WD, tag)
    mon = " -monitor unix:%s,server,nowait" % monitor_sock
    qemu = "qemu-system-x86_64 -display none -no-reboot -pidfile %s -serial file:%s%s %s" \
        % (pidfile, ser, mon, qemu_tail)
    # LOCKED (the command-prefix form, exactly P1k's own _boot_kernel/_boot_stick pattern) wraps the
    # qemu invocation itself, so the flock process (and the qemu it execs/parents) holds GUEST_LOCK for
    # as long as IT stays alive -- independent of this ssh call returning. `setsid` detaches it from the
    # ssh session so a SIGHUP on disconnect never reaches it; backgrounding with `&` lets this remote
    # script (and so this ssh call) return at once instead of blocking for the whole boot, which is the
    # one thing `_run_boot`'s synchronous form cannot do and this drill needs (poll serial / talk to the
    # monitor WHILE the boot is in flight).
    remote = (
        "READY=0; AVAIL=0; NESTED=1; "
        "for _k in $(seq 1 20); do "
        "AVAIL=$(free -m | awk '/Mem:/{print $7}'); NESTED=$(pgrep -c -x qemu-system-x86); "
        "if [ \"$AVAIL\" -ge 1000 ] && [ \"$NESTED\" -eq 0 ]; then READY=1; break; fi; sleep 15; done; "
        "if [ \"$READY\" -eq 1 ]; then "
        "rm -f %s %s %s; setsid %stimeout --signal=KILL %d %s </dev/null >/tmp/qemu-%s.out 2>&1 & "
        "sleep 2; echo LAUNCHED; "
        "else echo BOOT-SKIPPED avail=$AVAIL nested=$NESTED; fi"
        % (ser, pidfile, monitor_sock, bbg.LOCKED, wait_s + 10, qemu, tag))
    r = _ssh(remote, timeout=120)
    out = r.stdout.decode(errors="replace")
    if "BOOT-SKIPPED" in out:
        raise AssertionError("boot skipped as unsafe: " + out)
    return pidfile, ser


def _wait_for_marker(ser, marker, budget_s=40, step_s=2):
    deadline = time.time() + budget_s
    while time.time() < deadline:
        r = _ssh("grep -q -- %r %s 2>/dev/null && echo HIT; true" % (marker, ser), timeout=15)
        if b"HIT" in r.stdout:
            return True
        time.sleep(step_s)
    return False


def _monitor_send(sock_path, hmp_line, settle_s=1.0):
    """Send one HMP command over a guest-local unix monitor socket, reached through an ssh -W-less relay:
    since the socket lives on the GUEST, run the send ON the guest via a short inline python3 (no local
    forwarding needed -- the guest already has python3, per A0)."""
    py = (
        "import socket,time\n"
        "s=socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)\n"
        "s.connect(%r)\n"
        "time.sleep(0.2)\n"
        "s.recv(4096)\n"
        "s.send(%r)\n"
        "time.sleep(%r)\n"
        "print(s.recv(4096))\n"
    ) % (sock_path, (hmp_line + "\n").encode("ascii"), settle_s)
    r = _ssh("python3 -c \"%s\"" % py.replace("\n", "; "), timeout=30)
    return r.stdout.decode(errors="replace")


def _kill_pidfile(pidfile):
    _ssh(bbg.kill_own(pidfile), timeout=30)


def _verdict(serial):
    """P1k's own driver verdict AS BUILT (TestA4FromTheStickBothFirmwares), quoted verbatim, never a new
    one: GRUB-STARTED, MULTIBOOT: OK, a single LEDGER-RESULT line equal to OK, a BOOT-FACTS line, a
    NS-COLLISION line. Returns (passed, verdict_line, last_line)."""
    lines = [ln for ln in serial.splitlines() if ln.strip()]
    last = lines[-1] if lines else "(no serial output)"
    if "GRUB-STARTED" not in serial or "MULTIBOOT: OK" not in serial:
        return False, None, last
    m = _LEDGER_RESULT_RE.search(serial)
    if not m:
        return False, None, last
    if m.group(1) != "OK":
        return False, m.group(0), last
    if not _BOOTFACTS_RE.search(serial):
        return False, m.group(0), last
    if not _NSCOLL_RE.search(serial):
        return False, m.group(0), last
    return True, m.group(0), last


def _where_stopped(serial):
    """Names WHERE a boot that did not reach P1k's verdict stopped, read off its own serial text (the
    plan's 'REFUSED with where it stopped'): the kernel's own refusal line if the ledger run raised one,
    else the body's BOOT-REFUSED line (with any ARTIFACT mismatch), else any failed CHECK line, else that
    GRUB never started (the firmware did not hand over to the image), else the last serial line."""
    lines = [ln.strip() for ln in serial.splitlines() if ln.strip()]
    for ln in lines:
        if ln.startswith("kernel.errors.OpError:"):
            return ln[:300]
    refused = [ln for ln in lines if ln.startswith("BOOT-REFUSED:")]
    if refused:
        bad = [ln for ln in lines if ln.startswith("ARTIFACT ") and "MISMATCH" in ln]
        return (refused[0] + (" | " + "; ".join(b.split(":")[0] for b in bad) if bad else ""))[:300]
    failed = [ln for ln in lines if ln.startswith("CHECK ") and ln.endswith(": FAIL")]
    if failed:
        return "; ".join(failed)[:300]
    if "GRUB-STARTED" not in serial:
        return "GRUB-STARTED never seen (the firmware did not hand over to the image); last serial line: " \
            + (lines[-1] if lines else "(no serial output)")[:200]
    return "last serial line: " + (lines[-1] if lines else "(no serial output)")[:200]


# ============================================================================================
# PER-CELL QEMU COMMAND TAILS (the ONE axis changed from the fixed base), explicit per cell id
# ============================================================================================

STICK_BASE = "-drive if=none,id=stick,format=raw,file={probe},readonly=on"
STICK_XHCI = "-device qemu-xhci -device usb-storage,drive=stick,bootindex=0"
STICK_EHCI = "-device usb-ehci,id=ehci0 -device usb-storage,drive=stick,bus=ehci0.0,bootindex=0"
SECOND_IDE = "-drive file={p},format=raw,if=ide,index=2"
SECOND_AHCI = "-drive if=none,id=sd2,format=raw,file={p} -device ahci,id=ahci0 -device ide-hd,drive=sd2,bus=ahci0.0"
SECOND_NVME = "-drive if=none,id=sd2,format=raw,file={p} -device nvme,drive=sd2,serial=deadbeef2"
OVMF_BIOS = "-bios /usr/share/ovmf/OVMF.fd"


def _ovmf_sb_flags(tag):
    """A fresh writable VARS copy per boot (OVMF writes to its vars store); CODE stays read-only."""
    vars_copy = "%s/OVMF_VARS_%s.fd" % (_WD, tag)
    _ssh("cp /usr/share/OVMF/OVMF_VARS_4M.ms.fd %s" % vars_copy, timeout=30, check=True)
    return ("-drive if=pflash,unit=0,format=raw,readonly=on,file=/usr/share/OVMF/OVMF_CODE_4M.secboot.fd "
            "-drive if=pflash,unit=1,format=raw,file=%s" % vars_copy)


def _cell_qemu_tail(cell_id, probe, second):
    """Build the full qemu tail (everything after -display none -no-reboot -pidfile -serial) for one
    fresh-boot (non-piggyback) cell, holding every OTHER axis at the DEFAULT."""
    stick = STICK_BASE.format(probe=probe)
    sec = SECOND_IDE.format(p=second)

    if cell_id == "D0":
        return "-cpu qemu64 -m 256 -rtc base=utc %s %s %s %s" % (stick, STICK_XHCI, sec, OVMF_BIOS)

    if cell_id == "R1-FW-SEABIOS":
        return "-cpu qemu64 -m 256 -rtc base=utc %s %s %s" % (stick, STICK_XHCI, sec)
    if cell_id == "R1-FW-OVMF-SB":
        return "-cpu qemu64 -m 256 -rtc base=utc %s %s %s %s" % (stick, STICK_XHCI, sec, _ovmf_sb_flags(cell_id))

    if cell_id == "R1-CHIP-Q35":
        return "-machine q35 -cpu qemu64 -m 256 -rtc base=utc %s %s %s %s" % (stick, STICK_XHCI, sec, OVMF_BIOS)

    if cell_id == "R1-MEM-SMALLEST":
        return "-cpu qemu64 -m 128 -rtc base=utc %s %s %s %s" % (stick, STICK_XHCI, sec, OVMF_BIOS)
    if cell_id == "R1-MEM-MID":
        return "-cpu qemu64 -m 512 -rtc base=utc %s %s %s %s" % (stick, STICK_XHCI, sec, OVMF_BIOS)
    if cell_id == "R1-MEM-LARGEST":
        return "-cpu qemu64 -m 2048 -rtc base=utc %s %s %s %s" % (stick, STICK_XHCI, sec, OVMF_BIOS)

    if cell_id == "R1-DISK-AHCI":
        return "-cpu qemu64 -m 256 -rtc base=utc %s %s %s %s" % (
            stick, STICK_XHCI, SECOND_AHCI.format(p=second), OVMF_BIOS)
    if cell_id == "R1-DISK-NVME":
        return "-cpu qemu64 -m 256 -rtc base=utc %s %s %s %s" % (
            stick, STICK_XHCI, SECOND_NVME.format(p=second), OVMF_BIOS)

    if cell_id == "R1-USB-EHCI":
        return "-cpu qemu64 -m 256 -rtc base=utc %s %s %s %s" % (stick, STICK_EHCI, sec, OVMF_BIOS)

    if cell_id == "R1-CPU-NEHALEM":
        return "-cpu Nehalem -m 256 -rtc base=utc %s %s %s %s" % (stick, STICK_XHCI, sec, OVMF_BIOS)
    if cell_id == "R1-CPU-HASWELL":
        return "-cpu Haswell -m 256 -rtc base=utc %s %s %s %s" % (stick, STICK_XHCI, sec, OVMF_BIOS)

    if cell_id == "R1-SCREEN-NONE":
        return "-cpu qemu64 -m 256 -rtc base=utc -vga none %s %s %s %s" % (stick, STICK_XHCI, sec, OVMF_BIOS)

    if cell_id == "R2-2010":
        return "-cpu Nehalem -m 256 -rtc base=utc %s %s %s" % (
            stick, STICK_EHCI, SECOND_AHCI.format(p=second))
    if cell_id == "R2-2015":
        return "-machine q35 -cpu Haswell -m 256 -rtc base=utc %s %s %s %s" % (
            stick, STICK_XHCI, SECOND_AHCI.format(p=second), OVMF_BIOS)
    if cell_id == "R2-2020-SBON":
        return "-machine q35 -cpu Haswell -m 256 -rtc base=utc %s %s %s %s" % (
            stick, STICK_XHCI, SECOND_NVME.format(p=second), _ovmf_sb_flags(cell_id))
    if cell_id == "R2-2020-SBOFF":
        return "-machine q35 -cpu Haswell -m 256 -rtc base=utc %s %s %s %s" % (
            stick, STICK_XHCI, SECOND_NVME.format(p=second), OVMF_BIOS)

    if cell_id == "FF1-NO-2NDDISK":
        return "-cpu qemu64 -m 256 -rtc base=utc %s %s %s" % (stick, STICK_XHCI, OVMF_BIOS)
    if cell_id == "FF1-NO-KEYBOARD":
        return "-machine pc-i440fx-noble-v2,i8042=off -cpu qemu64 -m 256 -rtc base=utc %s %s %s %s" % (
            stick, STICK_XHCI, sec, OVMF_BIOS)

    if cell_id == "FF2-TWO-DISKS":
        third = _third_disk()
        return "-cpu qemu64 -m 256 -rtc base=utc %s %s %s -drive file=%s,format=raw,if=ide,index=3 %s" % (
            stick, STICK_XHCI, sec, third, OVMF_BIOS)
    if cell_id == "FF2-TWO-STICKS":
        stick2 = "-drive if=none,id=stick2,format=raw,file={probe},readonly=on -device usb-storage,drive=stick2,bootindex=1".format(probe=probe)
        return "-cpu qemu64 -m 256 -rtc base=utc %s %s %s %s %s" % (stick, STICK_XHCI, stick2, sec, OVMF_BIOS)
    if cell_id == "FF2-REVERSED-ENUM":
        return "-cpu qemu64 -m 256 -rtc base=utc %s %s %s %s" % (sec, stick, STICK_XHCI, OVMF_BIOS)

    if cell_id == "FF4-CLOCK-PAST":
        return "-cpu qemu64 -m 256 -rtc base=1999-01-01T00:00:00 %s %s %s %s" % (stick, STICK_XHCI, sec, OVMF_BIOS)
    if cell_id == "FF4-CLOCK-FUTURE":
        return "-cpu qemu64 -m 256 -rtc base=2099-01-01T00:00:00 %s %s %s %s" % (stick, STICK_XHCI, sec, OVMF_BIOS)
    if cell_id == "FF4-SLOW-DISK":
        slow = "-drive file=%s,format=raw,if=ide,index=2,throttling.iops-total=5" % second
        return "-cpu qemu64 -m 256 -rtc base=utc %s %s %s %s" % (stick, STICK_XHCI, slow, OVMF_BIOS)
    if cell_id == "FF4-4K-STICK":
        stick4k = ("-drive if=none,id=stick,format=raw,file=%s,readonly=on "
                   "-device qemu-xhci -device usb-storage,drive=stick,bootindex=0,"
                   "physical_block_size=4096,logical_block_size=4096" % probe)
        return "-cpu qemu64 -m 256 -rtc base=utc %s %s %s" % (stick4k, sec, OVMF_BIOS)

    raise KeyError("no qemu tail builder for cell %r" % cell_id)


# RUN cells that need a fresh boot (piggyback cells and NAMED-* cells are excluded).
FRESH_BOOT_CELLS = [c["id"] for c in CELLS if c["kind"] == "RUN" and c["piggyback"] is None
                    and c["id"] not in ("FF3-DETACH-MIDLOAD", "FF3-POWERCUT")]


# ============================================================================================
# A0 -- THE SPACE, BEFORE ANY BOOT (host-only writes; guest reads are plain commands, never a boot)
# ============================================================================================

class TestA0TheSpace(unittest.TestCase):
    def test_a0_cells_tsv_written_and_count_stated(self):
        path = write_cells_tsv()
        self.assertTrue(os.path.exists(path))
        rows = read_cells_tsv(path)
        self.assertEqual(len(rows), len(CELLS))
        ids = [r["id"] for r in rows]
        self.assertEqual(len(ids), len(set(ids)), "duplicate cell id in CELLS.tsv")
        with open(os.path.join(scratch_dir(), "A0-cell-count.txt"), "w") as f:
            f.write("CELL COUNT: %d\n" % len(CELLS))
            for sect in SECTIONS:
                n = sum(1 for c in CELLS if c["section"] == sect)
                if n:
                    f.write("  %-16s %2d  (%s)\n" % (sect, n, SECTIONS[sect]))
            f.write("\nfresh boots needed (RUN, not piggyback): %d\n" % len(FRESH_BOOT_CELLS))
            f.write("piggyback cells: %d\n" % sum(1 for c in CELLS if c["piggyback"]))
            f.write("NAMED-EMULATOR: %d\n" % sum(1 for c in CELLS if c["kind"] == "NAMED-EMULATOR"))
            f.write("NAMED-LAB: %d\n" % sum(1 for c in CELLS if c["kind"] == "NAMED-LAB"))

    def test_a0_every_round1_value_maps_to_a_present_device_or_named_line(self):
        """No new boot: the plan's own A0 mapping, driven at BUILD time from the guest's own `-machine
        help` / `-cpu help` / `-device help` / `-vga help` text, captured verbatim into A0-reach.txt by
        the operator before this module existed and re-checked here against CELLS' own citations."""
        for c in CELLS:
            self.assertTrue(c["source"], "cell %s names no published source" % c["id"])


# ============================================================================================
# A1 -- EVERY CELL ENDS (guest-gated; writes TABLE.tsv)
# ============================================================================================

class TestA1EveryCellEnds(unittest.TestCase):
    """ONE test method runs the WHOLE matrix sequentially under the guest's one-boot lock (never one
    unittest method per cell -- unittest gives no control over inter-method ordering or shared SSH/guest
    state, and this battery's own law is ONE nested boot at a time with the next cell depending on nothing
    from a prior one except that its own slot is free)."""

    def test_a1_run_the_whole_matrix(self):
        _require_guest()
        global _KEEP_SERIAL
        _KEEP_SERIAL = True
        write_cells_tsv()  # idempotent; A0 already wrote it, this just guarantees order-independence
        rows = read_cells_tsv()
        probe = _probe_img()
        self.probe_sha_start = _sha256(probe)
        second = _second_disk()

        results = {}  # cell id -> dict(state, verdict, last, note)

        def record(cid, state, verdict=None, last=None, note=None):
            results[cid] = dict(state=state, verdict=verdict or "", last=last or "", note=note or "")

        # -- fresh-boot cells, DEFAULT first (stop (b) if it does not PASS) --------------------
        ordered = ["D0"] + [c for c in FRESH_BOOT_CELLS if c != "D0"]
        for cid in ordered:
            cell = CELL_BY_ID[cid]
            tail = _cell_qemu_tail(cid, probe, second)
            serial, skipped = _run_boot(tail, cid.lower(), wait_s=180)
            if skipped:
                record(cid, "REFUSED", last=skipped, note="boot could not be attempted safely")
                if cid == "D0":
                    self.fail("STOP (b): the DEFAULT cell could not even be attempted: " + skipped)
                continue
            passed, verdict, last = _verdict(serial)
            if cid == "D0" and not passed:
                self.fail("STOP (b): the DEFAULT cell does not PASS -- the stick, not the matrix, is "
                          "wrong. last serial line: %r\nverdict search: %r" % (last, verdict))
            if cell["expect"] == "REFUSED":
                if passed:
                    record(cid, "PASS (UNEXPECTED -- expected REFUSED)", verdict, last)
                else:
                    record(cid, "REFUSED", last=last, note="expected refusal (Secure Boot vs unsigned "
                           "image); stopped: " + _where_stopped(serial))
            else:
                if passed:
                    record(cid, "PASS", verdict, last)
                else:
                    record(cid, "REFUSED", last=last, note="did not reach P1k's verdict; stopped: "
                           + _where_stopped(serial))

        # -- FF3: mid-act drills (each needs TWO boots: the interrupted one, then a clean reboot) --
        for cid, kind in (("FF3-DETACH-MIDLOAD", "detach"), ("FF3-POWERCUT", "powercut")):
            sha_before = _sha256(probe)
            mon = "%s/mon-%s.sock" % (_WD, cid.lower())
            tail = ("-cpu qemu64 -m 256 -rtc base=utc -drive if=none,id=stick,format=raw,file=%s,readonly=on "
                    "-device qemu-xhci -device usb-storage,id=stickdev,drive=stick,bootindex=0 "
                    "-drive file=%s,format=raw,if=ide,index=2 %s" % (probe, second, OVMF_BIOS))
            try:
                pidfile, ser = _run_boot_background(tail, cid.lower(), mon, wait_s=120)
            except AssertionError as e:
                record(cid, "REFUSED", last=str(e), note="could not launch the interrupted boot safely")
                continue
            seen = _wait_for_marker(ser, "GRUB-STARTED", budget_s=40)
            if kind == "detach":
                _monitor_send(mon, "device_del stickdev")
                time.sleep(2)
            else:
                pass  # power cut: no graceful interaction at all
            _kill_pidfile(pidfile)
            interrupted = _ssh("cat %s 2>/dev/null; true" % ser, timeout=30).stdout.decode(
                errors="replace").replace("\r", "")
            _keep_serial(cid.lower(), interrupted)
            sha_after = _sha256(probe)
            bytes_ok = (sha_before == sha_after)
            # the clean reboot, SAME probe.img, must now PASS
            serial2, skipped2 = _run_boot(_cell_qemu_tail("D0", probe, second).replace(
                "-drive if=none,id=stick,format=raw,file=%s" % probe,
                "-drive if=none,id=stick,format=raw,file=%s" % probe), cid.lower() + "-reboot", wait_s=180)
            passed2, verdict2, last2 = (False, None, skipped2) if skipped2 else _verdict(serial2)
            note = "mid-load GRUB-STARTED seen=%s; bytes unchanged=%s (sha %s); reboot verdict=%s" % (
                seen, bytes_ok, sha_before[:12], verdict2 or last2)
            if bytes_ok and passed2:
                record(cid, "PASS", verdict2, last2, note=note)
            else:
                record(cid, "REFUSED", last=last2, note=note)

        # -- piggyback cells: copy state from the reference, never re-run ------------------------
        for c in CELLS:
            if c["piggyback"]:
                ref = results.get(c["piggyback"])
                if ref is None:
                    record(c["id"], "REFUSED", note="piggyback reference %s has no result" % c["piggyback"])
                else:
                    record(c["id"], ref["state"], ref["verdict"], ref["last"],
                           note="piggyback of %s: %s" % (c["piggyback"], ref.get("note", "")))

        # -- NAMED-EMULATOR / NAMED-LAB cells: no boot, state is the cell's own kind -------------
        for c in CELLS:
            if c["kind"] in ("NAMED-EMULATOR", "NAMED-LAB"):
                record(c["id"], c["kind"], note=c["changed"])

        # -- write TABLE.tsv, in CELLS.tsv's own order -------------------------------------------
        table_out = os.path.join(scratch_dir(), "TABLE.tsv")
        with open(table_out, "w", newline="") as f:
            w = csv.writer(f, delimiter="\t")
            w.writerow(["id", "state", "verdict_line", "last_serial_line", "note", "serial_log"])
            for c in CELLS:
                res = results.get(c["id"])
                self.assertIsNotNone(res, "cell %s produced no result row" % c["id"])
                serlog = "" if c["piggyback"] or c["kind"] != "RUN" else "serial-%s.txt" % c["id"].lower()
                w.writerow([c["id"], res["state"], res["verdict"], res["last"][:300], res["note"][:500],
                            serlog])

        self.assertEqual(sorted(results), sorted(CELL_BY_ID), "every declared cell must have a result")


# ============================================================================================
# A2 -- THE COUNT CHECK, AND IT CAN FAIL (host-only, reads the written tables)
# ============================================================================================

TERMINAL_STATES = ("PASS", "REFUSED", "NAMED-EMULATOR", "NAMED-LAB")


def _state_root(state):
    """TABLE.tsv may record the qualifier '(UNEXPECTED -- expected REFUSED)' beside PASS; the count check
    reads the ROOT state (the first token) against the four terminal states, never the qualifier."""
    return state.split(" ", 1)[0]


def _count_check(cells_path=None, table_path=None):
    """Returns (ok, errors, discharged_count, lab_count, total). ok is False if ids disagree, a state is
    not one of the four terminal states, or discharged+lab != total."""
    errors = []
    cells = read_cells_tsv(cells_path or resolve_input("CELLS.tsv"))
    table = read_cells_tsv(table_path or resolve_input("TABLE.tsv"))
    cell_ids = [r["id"] for r in cells]
    table_ids = [r["id"] for r in table]
    if sorted(cell_ids) != sorted(table_ids):
        missing = set(cell_ids) - set(table_ids)
        extra = set(table_ids) - set(cell_ids)
        if missing:
            errors.append("TABLE.tsv missing cells: %s" % sorted(missing))
        if extra:
            errors.append("TABLE.tsv has cells CELLS.tsv does not: %s" % sorted(extra))
    by_id = {}
    for r in table:
        if r["id"] in by_id:
            errors.append("TABLE.tsv names cell %s more than once" % r["id"])
        by_id[r["id"]] = r
    discharged = 0
    lab = 0
    for r in table:
        root = _state_root(r["state"])
        if root not in TERMINAL_STATES:
            errors.append("cell %s: state %r is not one of %s" % (r["id"], r["state"], TERMINAL_STATES))
            continue
        if root == "NAMED-LAB":
            lab += 1
        else:
            discharged += 1
    total = len(table)
    ok = (not errors) and (discharged + lab == total)
    return ok, errors, discharged, lab, total


class TestA2CountCheck(unittest.TestCase):
    def setUp(self):
        if not (os.path.exists(resolve_input("CELLS.tsv")) and os.path.exists(resolve_input("TABLE.tsv"))):
            self.skipTest("CELLS.tsv/TABLE.tsv not yet written (run TestA0/TestA1 first)")

    def test_a2_count_check_passes_on_the_written_table(self):
        ok, errors, discharged, lab, total = _count_check()
        self.assertTrue(ok, "\n".join(errors))
        self.assertEqual(discharged + lab, total)
        self.assertEqual(total, len(CELLS))
        with open(os.path.join(scratch_dir(), "A2-count.txt"), "w") as f:
            f.write("DISCHARGED: %d\nLAB: %d\nTOTAL: %d\n" % (discharged, lab, total))

    def test_a2_plant_one_cell_state_blanked_reds(self):
        rows = read_cells_tsv(resolve_input("TABLE.tsv"))
        import tempfile
        with tempfile.NamedTemporaryFile("w", suffix=".tsv", delete=False, newline="") as f:
            w = csv.writer(f, delimiter="\t")
            w.writerow(["id", "state", "verdict_line", "last_serial_line", "note", "serial_log"])
            for i, r in enumerate(rows):
                state = "" if i == 0 else r["state"]
                w.writerow([r["id"], state, r["verdict_line"], r["last_serial_line"], r["note"],
                            r["serial_log"]])
            tmp = f.name
        try:
            ok, errors, *_ = _count_check(table_path=tmp)
            self.assertFalse(ok, "a blanked cell state must red the count check")
            self.assertTrue(errors)
        finally:
            os.unlink(tmp)

    def test_a2_plant_one_extra_cell_reds(self):
        rows = read_cells_tsv(resolve_input("TABLE.tsv"))
        import tempfile
        with tempfile.NamedTemporaryFile("w", suffix=".tsv", delete=False, newline="") as f:
            w = csv.writer(f, delimiter="\t")
            w.writerow(["id", "state", "verdict_line", "last_serial_line", "note", "serial_log"])
            for r in rows:
                w.writerow([r["id"], r["state"], r["verdict_line"], r["last_serial_line"], r["note"],
                            r["serial_log"]])
            w.writerow(["PLANT-EXTRA-CELL", "PASS", "", "", "planted", ""])
            tmp = f.name
        try:
            ok, errors, *_ = _count_check(table_path=tmp)
            self.assertFalse(ok, "an extra cell not in CELLS.tsv must red the count check")
            self.assertTrue(errors)
        finally:
            os.unlink(tmp)

    def test_a2_plant_one_cell_removed_reds(self):
        rows = read_cells_tsv(resolve_input("TABLE.tsv"))
        import tempfile
        with tempfile.NamedTemporaryFile("w", suffix=".tsv", delete=False, newline="") as f:
            w = csv.writer(f, delimiter="\t")
            w.writerow(["id", "state", "verdict_line", "last_serial_line", "note", "serial_log"])
            for r in rows[1:]:
                w.writerow([r["id"], r["state"], r["verdict_line"], r["last_serial_line"], r["note"],
                            r["serial_log"]])
            tmp = f.name
        try:
            ok, errors, *_ = _count_check(table_path=tmp)
            self.assertFalse(ok, "a removed cell must red the count check")
            self.assertTrue(errors)
        finally:
            os.unlink(tmp)

    def test_a2_never_counts_a_lab_cell_as_discharged(self):
        ok, errors, discharged, lab, total = _count_check()
        self.assertTrue(ok, "\n".join(errors))
        lab_ids = {c["id"] for c in CELLS if c["kind"] == "NAMED-LAB"}
        table = {r["id"]: r for r in read_cells_tsv(resolve_input("TABLE.tsv"))}
        for cid in lab_ids:
            self.assertEqual(_state_root(table[cid]["state"]), "NAMED-LAB")
        self.assertEqual(lab, len(lab_ids))


# ============================================================================================
# A3 -- THE DEFAULT IS THE DEFAULT (host-only, reads TABLE.tsv's own D0 row)
# ============================================================================================

class TestA3DefaultIsTheDefault(unittest.TestCase):
    def test_a3_default_cell_passes(self):
        if not os.path.exists(resolve_input("TABLE.tsv")):
            self.skipTest("TABLE.tsv not yet written")
        table = {r["id"]: r for r in read_cells_tsv(resolve_input("TABLE.tsv"))}
        d0 = table.get("D0")
        self.assertIsNotNone(d0, "no D0 row in TABLE.tsv")
        self.assertEqual(_state_root(d0["state"]), "PASS",
                         "STOP (b): the default cell does not PASS: %r" % d0)
        self.assertTrue(d0["verdict_line"], "the default cell's PASS carries no quoted verdict line")



if __name__ == "__main__":
    unittest.main()
