# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: test · OS-architecture vocabulary (a freestanding
# body, at bring-up, reading the status registers of the machine's DMA-translation units and the legacy-support capability of its USB
# controllers through the uncached device reach it already has, with loads only, and recording what it read as observation rows through
# the emitter that already records the other scan rows; the two readings replace two lines the scan printed as owed). The code never
# stores to a device. Builds and boots the body in the pinned lab guest's nested emulator only, never on real hardware.
# NON-GOAL: no offensive capability. Validate by building and reading. Full declaration: SCOPE-STATEMENT.md.
"""C9-P3g0g acceptance — THE REAL MACHINE'S TRANSLATION-UNIT STATUS AND USB LEGACY OWNERSHIP ARE READ AND PRINTED ON THE SCREEN
(planning/exec/C9-P3g0g-THE-REAL-MACHINES-TRANSLATION-UNIT-STATUS-AND-USB-LEGACY-OWNERSHIP-ARE-READ-AND-PRINTED-ON-THE-SCREEN.md,
sha256 95e49c5a600a254a89029a6ab658adc8f5a05c8632b64be2f0a4c0dcbf346f3a).

The scan used to print two items as owed. It now reads them, by LOADS ONLY through C9-P3i's uncached reach: for each translation unit the DMAR
table named (at most four) VER 0x00, CAP 0x08, ECAP 0x10, GSTS 0x1C, RTADDR 0x20 and IRTA 0xB8 of the unit's one page, as a pair of rows (`fw-dmar-status`: unit, regbase, reach, ver, cap, ecap; `fw-dmar-gsts`: unit, gsts, rtaddr, irta); for
each xHCI (at most four) HCCPARAMS1 (BAR0 + 0x10) and the extended-capability headers it points to (at most 16, inside at most 0x4000 bytes), as a
`pci-xhci-legsup` row that carries USBLEGSUP when a header has id 1. Two summary lines (`dmar units=...` or `dmar: none`; ONE line `legsup <bdf>=...` holding the first two xHCIs, or `legsup: none`, and a second line `legsup: <n> more not listed`
only when more exist) stand where the two owed lines stood; the two owed rows of those items are gone, the other two stand.

CLASSES
  TestSourceShape   host: the edit lives in the marked region; kmain.c, vmm.c, idt.c and the files the plan forbids are byte-equal to BASE_COMMIT (vmx.c is another
                    unit's: see the note at VMX); the new code stores to no device (every volatile access is a load); the registers read are exactly F1's list (no FSTS,
                    no USBLEGCTLSTS); the rows' field names repeat no head key; the plants exist.
  TestPureWalker    host: the PG-PURE span compiled with the host's compiler and driven over crafted bytes through a recording reader: a BIOS-owned semaphore, the
                    16-header bound, a next pointer that leaves the window, a list that cannot loop, an all-ones controller, the exact set of offsets asked for, and the
                    plants (GSTS from the wrong offset, the list walked in bytes) each making a case read differently.
  TestFiledCells    host: the checker on the cell serials FILED in the evidence folder: every printed register equals the emulator's own read through its monitor.
  TestGuestCells    guest: the same checkers on fresh boots.
Usage: PYTHONPATH=src:tests python3 -m unittest tests.test_c9_p3g0g_the_real_machines_dmar_and_usb_legacy_status -v
"""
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
if HERE not in sys.path:
    sys.path.append(HERE)
import era_base  # noqa: E402  (AWIG-RENAME-R1: the base-commit read, tests/era_base.py)
import rebase_pin  # noqa: E402  (AWIG-RENAME-BULK: the commit the renamed tree began from, tests/rebase_pin.py)
import body_boot_guard as bbg  # noqa: E402,F401
import test_c9_p3g0c_the_real_machines_own_answers as g0c  # noqa: E402
import test_c9_p3g0d_the_real_machines_disk_answers as g0d  # noqa: E402
import test_c9_p3g0e_the_real_machines_other_storage_answers as g0e  # noqa: E402
import test_c9_p3g0f_the_real_machines_msi_registers as g0f  # noqa: E402

EVID = os.path.join(ROOT, "planning", "evidence",
                    "C9-P3g0g-THE-REAL-MACHINES-TRANSLATION-UNIT-STATUS-AND-USB-LEGACY-OWNERSHIP-ARE-READ-AND-PRINTED-ON-THE-SCREEN")
CELLS = os.path.join(EVID, "cells")
BASE_CELLS = os.path.join(EVID, "cells-base")      # the tree before this unit's first edit, booted
OLD_CELLS = g0f.CELLS                              # the C9-P3g0f cells: the before side for every shape that folder booted
DISKCHECK_C = g0c.DISKCHECK_C
KMAIN_C = g0c.KMAIN_C

# the tree the renamed source began from (equality pin, re-pointed by AWIG-RENAME-BULK); it was the tree before this unit's first edit
# (HEAD printed before the first edit; src/awigos/body/diskcheck.c at it is byte-equal to the one the dispatch named): "2d3787a1ffe2ab167e02d17cfd66761c90997dc2"
BASE_COMMIT = rebase_pin.REBASE_COMMIT
# VMX: src/awigos/body/vmx.c is C9-P3m3's file in this window (another builder edits it beside this unit); this unit never touches it. Its own hash is printed in the evidence
# (BASE.txt) and the plan's A6 asks that THIS UNIT leave it unchanged, which is a diff between two fixed commits (method rule 27), not a pin on the file's current bytes.
FILES_THAT_MUST_NOT_MOVE = tuple(f for f in g0c.FILES_THAT_MUST_NOT_MOVE if not f.endswith("vmx.c")) + ("src/awigos/body/kmain.c",)

DMAR_KIND, GSTS_KIND, LEG_KIND = "fw-dmar-status", "fw-dmar-gsts", "pci-xhci-legsup"
DMAR_FIELDS = ["source", "unit", "regbase", "reach", "ver", "cap", "ecap"]      # RE-MINT 1: the signed nine-field row is split in two so the decisive row is never dropped
GSTS_FIELDS = ["source", "unit", "gsts", "rtaddr", "irta"]
LEG_FIELDS = ["source", "bdf", "reach", "hccparams1", "extcaps", "walk", "usblegsup"]
HEAD_KEYS = ("kind", "device", "present", "source")
DMAR_OFFSETS = {"ver": (0x00, 4), "cap": (0x08, 8), "ecap": (0x10, 8), "gsts": (0x1C, 4), "rtaddr": (0x20, 8), "irta": (0xB8, 8)}
SUMMARY_PREFIX = g0c.SUMMARY_PREFIX
ROW_BOUND = g0c.ROW_BOUND
OWED_GONE = ("translation-enabled", "firmware-ownership-of-controller")
OWED_STAY = ("interrupt-routing-method", "msix-table-and-pending-bits")


def _read(path):
    with open(path, encoding="utf-8") as f:
        return f.read()


def _git_show(rel):
    """AWIG-RENAME-R1: rel at BASE_COMMIT through the era reader (either layout); None only when the base commit is absent (no history); a path absent at a present commit FAILS (tests/era_base.py)."""
    return era_base.base_text(BASE_COMMIT, rel) if era_base.commit_present(BASE_COMMIT) else None


_GIT_OK = era_base.commit_present(BASE_COMMIT)


# ============================================================================================
# THE SERIAL AND THE EMULATOR'S OWN READ OF DEVICE MEMORY (the checkers; each is run on a filed cell and on a fresh boot)
# ============================================================================================
def rows_of(serial, kind):
    return [d for d, _t in g0c.scan_rows(serial) if d["device"] == kind]


def dmar_rows(serial):
    return rows_of(serial, DMAR_KIND)


def gsts_rows(serial):
    return rows_of(serial, GSTS_KIND)


def leg_rows(serial):
    return rows_of(serial, LEG_KIND)


def parse_mmio(text):
    """the cell tool's capture of the emulator's own reads: ({regbase: {off: (v1, v2)}}, {bdf: [(off, value)]}). A `dmar` line holds two reads of one register (a register that
    cleared on read would differ); an `xhci` line holds one read of BAR0 + off (the first is HCCPARAMS1 at 0x10, the rest the extended-capability headers by the emulator's walk)."""
    dm, xh = {}, {}
    for ln in text.splitlines():
        f = ln.split()
        if f[:1] == ["dmar"]:
            dm.setdefault(int(f[1], 16), {})[int(f[2], 16)] = (int(f[4], 16), int(f[5], 16))
        elif f[:1] == ["xhci"]:
            xh.setdefault(f[1], []).append((int(f[3], 16), int(f[4], 16)))
    return dm, xh


def expected_xhci(entries):
    """from the emulator's reads of one xHCI: (hccparams1, [(id, offset)], walk, usblegsup or None). An independent walker: the monitor tool read the headers by their
    dword pointers; this parses them again from the raw dwords (id bits 7:0, next in dwords bits 15:8), with the plan's bounds (16 headers, 0x4000 bytes)."""
    hcc = entries[0][1]
    caps, legsup, walk = [], None, "complete"
    for off, v in entries[1:]:
        caps.append((v & 0xFF, off))
        if (v & 0xFF) == 1 and legsup is None:
            legsup = v
    if len(caps) >= 16 and entries[-1][1] >> 8 & 0xFF:
        walk = "truncated"
    return hcc, caps, walk, legsup


def parse_extcaps(text):
    """[(id, offset)] of a row's `extcaps` string (`02@20 02@30 ...`); a trailing `...` marks a cut list (second element of the returned pair)."""
    if text == "none":
        return [], False
    cut = text.endswith("...")
    return [(int(a, 16), int(b, 16)) for a, b in (t.split("@") for t in text.replace("...", "").split())], cut


def summary_line(serial, head):
    return [ln for ln in g0c.summary_block(serial) if ln.startswith(SUMMARY_PREFIX + head)]


_DMAR_SUM = re.compile(re.escape(SUMMARY_PREFIX) + r"dmar units=(\d+) gsts=([0-9a-f,-]+) cap=([0-9a-f,-]+) ecap=([0-9a-f,-]+)$")
_LEG_SUM = re.compile(re.escape(SUMMARY_PREFIX) + r"legsup((?: [0-9a-f]{2}:[0-9a-f]{2}\.\d=[0-9a-z]+)+)$")
_LEG_MORE = re.compile(re.escape(SUMMARY_PREFIX) + r"legsup: (\d+) more not listed$")


def check_cell(serial, mmio_text):
    """Every `fw-dmar-status` and `pci-xhci-legsup` row and the two summary lines of one boot against the emulator's own read of the same registers. Returns a list of problems; an
    empty list means they equal that read. A plant (GSTS from the wrong offset, the wrong page, the list walked in bytes) must make the list non-empty: the check can fail."""
    bad = []
    dm, xh = parse_mmio(mmio_text)
    unit_rows = dmar_rows(serial)
    unit_table = [d for d, _ in g0c.scan_rows(serial) if d["device"] == "fw-dmar-unit"]
    if len(unit_rows) != min(len(unit_table), 4):
        bad.append("%d fw-dmar-status rows for %d fw-dmar-unit rows (at most 4)" % (len(unit_rows), len(unit_table)))
    gs = {d["unit"]: d for d in gsts_rows(serial)}
    for d in unit_rows:
        keys = [k for k in d if k not in ("kind", "device", "present")]
        base = int(d["regbase"], 16)
        regs = dm.get(base)
        if regs is None:
            bad.append("unit %s at %s: the emulator's own read is not filed" % (d.get("unit"), d["regbase"]))
            continue
        if d["reach"] not in ("device", "direct"):
            bad.append("unit %s reach is %r" % (d["unit"], d["reach"]))
            continue
        if keys != DMAR_FIELDS:
            bad.append("fw-dmar-status field order %s != %s" % (keys, DMAR_FIELDS))
        g = gs.get(d["unit"])
        if g is None:
            bad.append("unit %s has a fw-dmar-status row and no fw-dmar-gsts row: the decisive row is missing" % d["unit"])
            continue
        gkeys = [k for k in g if k not in ("kind", "device", "present")]
        if gkeys != GSTS_FIELDS:
            bad.append("fw-dmar-gsts field order %s != %s" % (gkeys, GSTS_FIELDS))
        for name, (off, w) in DMAR_OFFSETS.items():
            v1, v2 = regs[off]
            if v1 != v2:
                bad.append("%s at %#x changed between two reads of the emulator (%#x, %#x): a read that has an effect" % (name, off, v1, v2))
            row = g if name in ("gsts", "rtaddr", "irta") else d
            if int(row[name], 16) != v1:
                bad.append("unit %s %s printed %s != the emulator's read %#x" % (d["unit"], name, row[name], v1))
    if set(gs) - {d["unit"] for d in unit_rows}:
        bad.append("a fw-dmar-gsts row for a unit with no fw-dmar-status row")
    # summary: dmar
    sl = summary_line(serial, "dmar units=") + summary_line(serial, "dmar: ")
    if len(sl) != 1:
        bad.append("the summary holds %d dmar lines, expected exactly one: %r" % (len(sl), sl))
    elif not unit_table:
        if sl[0] != SUMMARY_PREFIX + "dmar: none":
            bad.append("no translation unit, the line is %r" % sl[0])
    else:
        m = _DMAR_SUM.match(sl[0])
        if not m:
            bad.append("the dmar summary line did not parse: %r" % sl[0])
        else:
            n = int(m.group(1))
            if n != len(unit_table):
                bad.append("dmar units=%d != %d fw-dmar-unit rows" % (n, len(unit_table)))
            for key, grp, lim in (("gsts", 2, 4), ("cap", 3, 2), ("ecap", 4, 2)):
                got = m.group(grp).split(",")
                off = DMAR_OFFSETS[key][0]
                want = []
                for u in unit_table[:lim]:
                    regs = dm.get(int(u["regbase"], 16))
                    want.append("%x" % regs[off][0] if regs else "-")
                if got != want:
                    bad.append("summary %s=%s != the emulator's read %s" % (key, got, want))
    # xHCI rows
    xrows = leg_rows(serial)
    xbdfs = [d["bdf"] for d, _ in g0c.scan_rows(serial) if d["device"] == "pci-xhci"]
    if [d["bdf"] for d in xrows] != xbdfs[:4]:
        bad.append("pci-xhci-legsup rows for %s != the described xHCIs %s" % ([d["bdf"] for d in xrows], xbdfs[:4]))
    seen = {}
    for d in xrows:
        keys = [k for k in d if k not in ("kind", "device", "present")]
        ent = xh.get(d["bdf"])
        if ent is None:
            bad.append("xHCI %s: the emulator's own read is not filed" % d["bdf"])
            continue
        if not d["reach"].startswith(("device", "direct")):
            bad.append("xHCI %s reach is %r" % (d["bdf"], d["reach"]))
            continue
        hcc, caps, walk, legsup = expected_xhci(ent)
        if keys != LEG_FIELDS[:keys.index("walk") + 1] + (["usblegsup"] if "usblegsup" in keys else []):
            bad.append("pci-xhci-legsup field order %s" % (keys,))
        if int(d["hccparams1"], 16) != hcc:
            bad.append("xHCI %s hccparams1 printed %s != the emulator's read %#x" % (d["bdf"], d["hccparams1"], hcc))
        got, cut = parse_extcaps(d["extcaps"])
        if got != caps[:len(got)] or (not cut and got != caps):
            bad.append("xHCI %s extcaps printed %r != the emulator's walk %r" % (d["bdf"], got, caps))
        if d["walk"] != walk:
            bad.append("xHCI %s walk printed %s != %s" % (d["bdf"], d["walk"], walk))
        if (legsup is None) != ("usblegsup" not in d) or (legsup is not None and int(d["usblegsup"], 16) != legsup):
            bad.append("xHCI %s usblegsup printed %r != the emulator's %r" % (d["bdf"], d.get("usblegsup"), legsup))
        seen[d["bdf"]] = legsup
    sl = [ln for ln in summary_line(serial, "legsup") if not _LEG_MORE.match(ln) and ln != SUMMARY_PREFIX + "legsup: none"]
    more_lines = [ln for ln in summary_line(serial, "legsup: ") if _LEG_MORE.match(ln)]
    none_lines = [ln for ln in summary_line(serial, "legsup: ") if ln == SUMMARY_PREFIX + "legsup: none"]
    if not xbdfs:
        if none_lines != [SUMMARY_PREFIX + "legsup: none"] or sl or more_lines:
            bad.append("no xHCI, the legsup lines are %r" % (summary_line(serial, "legsup"),))
    elif len(sl) != 1 or none_lines:
        bad.append("the summary holds %d legsup lines, expected exactly one: %r" % (len(sl), summary_line(serial, "legsup")))
    else:
        m = _LEG_SUM.match(sl[0])
        if not m:
            bad.append("the legsup summary line did not parse: %r" % sl[0])
        else:
            pairs = [p.split("=") for p in m.group(1).split()]
            if [p[0] for p in pairs] != xbdfs[:2]:
                bad.append("legsup lists %s, expected the first two xHCIs %s" % ([p[0] for p in pairs], xbdfs[:2]))
            for b2, v in pairs:
                if b2 in seen:
                    want = "absent" if seen[b2] is None else "0x%08x" % seen[b2]
                    if v != want and not (seen[b2] is None and v == "truncated"):
                        bad.append("legsup %s=%s != %s" % (b2, v, want))
            want_more = max(len(xbdfs) - 2, 0)
            got_more = int(_LEG_MORE.match(more_lines[0]).group(1)) if more_lines else 0
            if len(more_lines) > 1 or got_more != want_more:
                bad.append("legsup says %d more not listed in %d lines, %d are" % (got_more, len(more_lines), want_more))
    return bad


def common_checks(tc, serial):
    f = g0c.facts(serial)
    tc.assertEqual(f["too_long"], 0, "a row passed the emitter's buffer")
    tc.assertLessEqual(f["max_row"], ROW_BOUND)
    ok, why = g0c.summary_is_last(serial)
    tc.assertTrue(ok, why)
    tc.assertEqual(sorted(set(f["kinds"]) - set(g0c.ROW_KINDS)), [])
    block = g0c.summary_block(serial)
    tc.assertLessEqual(len(block), 24)
    tc.assertLessEqual(max(len(ln) for ln in block), 150)
    return f


def beside_p3g0g(serial):
    """the scan's printed lines with this unit's additions and the two removals taken out: every row of the two new kinds, the two owed rows and the two owed summary lines of the
    items it reads, the `dmar` and `legsup` summary lines, and the two lines that count rows and lines (`begin ... rows=<n> ok=<n>`, `end lines=<n>`). What is left must equal the
    before cell of the same shape, line for line."""
    out = []
    for ln in serial.splitlines():
        if ln.startswith("# "):
            continue
        m = g0c._ROW_RE.match(ln)
        if not (ln.startswith(SUMMARY_PREFIX) or (m and json.loads(m.group(1))["payload"].get("device") in g0c.ROW_KINDS)):
            continue
        if '"device":"%s"' % DMAR_KIND in ln or '"device":"%s"' % GSTS_KIND in ln or '"device":"%s"' % LEG_KIND in ln:
            continue
        if '"device":"owed"' in ln and any('"item":"%s"' % i in ln for i in OWED_GONE):
            continue
        if ln.startswith(SUMMARY_PREFIX + "owed translation-enabled") or ln.startswith(SUMMARY_PREFIX + "owed firmware-ownership"):
            continue
        if ln.startswith((SUMMARY_PREFIX + "dmar units=", SUMMARY_PREFIX + "dmar: ", SUMMARY_PREFIX + "legsup")):
            continue
        if ln.startswith(SUMMARY_PREFIX + "begin ") or ln.startswith(SUMMARY_PREFIX + "end "):
            continue
        out.append(ln)
    return out


def counts_line(serial, head):
    return [ln for ln in g0c.summary_block(serial) if ln.startswith(SUMMARY_PREFIX + head)][0]


# ============================================================================================
# HOST: THE SOURCE
# ============================================================================================
class TestSourceShape(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.dc = _read(DISKCHECK_C)

    def _region(self):
        return g0c.region_of(self.dc)[1]

    def _pure(self):
        r = self._region()
        i = r.index("/* PG-PURE:BEGIN")
        j = r.index("/* PG-PURE:END */") + len("/* PG-PURE:END */")
        return r[i:j]

    def _fn(self, name):
        region = self._region()
        i = re.search(r"^static (?:void|int|uint64_t) %s\(" % re.escape(name), region, flags=re.M).start()
        return region[i:region.index("\n}\n", i)]

    @unittest.skipUnless(_GIT_OK, "SKIP NO-GIT: compares against the base commit")
    def test_diskcheck_beside_the_region_is_the_base(self):
        self.assertEqual(g0c.diskcheck_beside(self.dc), g0c.diskcheck_beside(_git_show("src/awigos/body/diskcheck.c")))

    @unittest.skipUnless(_GIT_OK, "SKIP NO-GIT: compares against the base commit")
    def test_plant_an_edit_beside_the_region_reds_the_comparison(self):
        tampered = self.dc.replace("int match = mem_eq(fresh, stored, 64);", "int match = 1;", 1)
        self.assertNotEqual(tampered, self.dc)
        self.assertNotEqual(g0c.diskcheck_beside(tampered), g0c.diskcheck_beside(_git_show("src/awigos/body/diskcheck.c")))

    @unittest.skipUnless(_GIT_OK, "SKIP NO-GIT: compares against the base commit")
    def test_kmain_vmm_idt_and_the_files_the_plan_forbids_are_the_base(self):
        for rel in FILES_THAT_MUST_NOT_MOVE:
            if rel == "src/awigos/body/idt.c":              # C9-P3m4b RE-POINT (the form in the C9-P3g0c module): beside the C9-P3m4b regions and marked lines, idt.c is the base
                self.assertEqual(g0c.beside_p3m4b(_read(os.path.join(ROOT, rel))), g0c.beside_p3m4b(_git_show(rel)), rel)
                continue
            if rel == "src/awigos/body/kmain.c":            # AWIG-SH1 P5I RE-POINT: beside the part's own mark `sh1_p5i` (regions and marked lines), kmain.c is the base
                self.assertEqual(g0c.beside_sh1_p5i(_read(os.path.join(ROOT, rel))), g0c.beside_sh1_p5i(_git_show(rel)), rel)
                continue
            if rel == "src/awigos/body/build.sh":                            # AWIG-SH1 S3B RE-POINT: beside the family's cut of sh1_s3b (the switch's two marked lines), build.sh is the base
                import pin_family as _pf
                self.assertEqual(_pf.beside(_read(os.path.join(ROOT, rel)), "sh1_s3b"), _git_show(rel), rel)
                continue
            if rel == "src/awigos/body/pmm.c":              # AWIG-SW6-T0 RE-POINT: beside the part's own mark `sh1_sw6t0` (one region and the blank line after it), pmm.c is the base
                import re as _re
                self.assertEqual(_re.sub(r"/\* sh1_sw6t0 BEGIN.*?/\* sh1_sw6t0 END \*/\n\n", "", _read(os.path.join(ROOT, rel)), flags=_re.S), _git_show(rel), rel)
                continue
            self.assertEqual(_read(os.path.join(ROOT, rel)), _git_show(rel), rel)

    def test_the_region_still_writes_only_the_one_port_and_no_store_to_a_device(self):
        region = self._region()
        code = g0c.code_only(region)
        outs = re.findall(r'"outl %0, %1" : : "a"\(a\), "Nd"\(\(uint16_t\)(0x[0-9A-Fa-f]+)\)', code)
        self.assertEqual(outs, ["0xCF8"], "the one port written is the PCI address register")
        self.assertEqual(len(re.findall(r"\b(outb|outw|outl|wrmsr)\b", code)), 1 + 0, "one out instruction in the region (the configuration address)")
        # every volatile access in the region is a LOAD: a dereference of a volatile pointer never stands on the left of an assignment
        self.assertEqual(re.findall(r"\*\s*\(\s*volatile[^)]*\)[^;=]*(?<![=!<>])=(?!=)", code), [], "a store through a volatile pointer")
        self.assertEqual(len(re.findall(r"volatile", re.sub(r'__asm__ volatile', "", code))), 2, "exactly the two loads of pg_mmio_rd carry volatile (the 8-byte and the 4-byte)")
        planted = code + "\n    *(volatile uint32_t *)(m->va + 0x34) = 0;\n"
        self.assertNotEqual(re.findall(r"\*\s*\(\s*volatile[^)]*\)[^;=]*(?<![=!<>])=(?!=)", planted), [], "PLANT: a volatile store reds the check")

    def test_the_mapping_call_is_the_one_reach_and_the_two_kinds_are_written_once(self):
        region = self._region()
        code = g0c.code_only(region)
        calls = re.findall(r"\bvmm_map\w*\(", code)
        self.assertEqual(calls, ["vmm_map_device(", "vmm_map_device("], "pg_mmio_reach, and the scenario's stand-in for the box (one #ifdef)")
        self.assertEqual(self._fn("pg_mmio_reach").count("vmm_map_device("), 1)
        self.assertIn("DEV_UC", self._fn("pg_mmio_reach"))
        self.assertEqual(len(re.findall(r"pg_head\(&r, \"%s\"\)" % DMAR_KIND, region)), 1)
        self.assertEqual(len(re.findall(r"pg_head\(&r, \"%s\"\)" % GSTS_KIND, region)), 1)
        self.assertEqual(len(re.findall(r"pg_head\(&r, \"%s\"\)" % LEG_KIND, region)), 1)
        self.assertIn(GSTS_KIND, g0c.row_kinds_in(region))
        self.assertIn(DMAR_KIND, g0c.row_kinds_in(region))
        self.assertIn(LEG_KIND, g0c.row_kinds_in(region))
        self.assertEqual(g0c.row_kinds_in(region), tuple(sorted(g0c.ROW_KINDS)))

    def test_the_registers_read_are_exactly_f1s_list_and_none_of_the_excluded(self):
        pure = self._pure()
        # the active (no plant) values: VER 0x00, CAP 0x08, ECAP 0x10, GSTS 0x1C, RTADDR 0x20, IRTA 0xB8
        active = re.search(r"#else\n#define PG_DM_GSTS\s+0x1Cu\n#endif", pure)
        self.assertIsNotNone(active, "GSTS is read from 0x1C when no plant is set")
        body = self._fn("pg_dmar_read")
        self.assertEqual(re.findall(r"rd\(ctx, (PG_DM_[A-Z]+), (\d)u\)", body),
                         [("PG_DM_VER", "4"), ("PG_DM_CAP", "8"), ("PG_DM_ECAP", "8"), ("PG_DM_GSTS", "4"), ("PG_DM_RTADDR", "8"), ("PG_DM_IRTA", "8")])
        for banned in ("0x34", "0x34u", "FSTS", "USBLEGCTLSTS", "0xBC", "0xC0"):
            self.assertNotIn(banned, re.sub(r"/\*.*?\*/", "", pure, flags=re.S).replace("0xBFu", ""), "an excluded register is named in the code")
        # the xHCI walk asks for 0x10 and the header dwords only; USBLEGSUP is the header dword itself, never the dword after it
        walk = self._fn("pg_xwalk")
        self.assertEqual(re.findall(r"rd\(ctx, ([^,]+), 4u\)", walk), ["PG_XH_HCC1", "off"])
        self.assertIn("if (off + 4u > len || off + 4u < off) { w->truncated = 1; return; }", walk, "a header dword is read only when it lies wholly inside the window")

    def test_the_two_bounds_are_the_plans(self):
        region = self._region()
        for line in ("#define PG_DM_BYTES    0x1000u", "#define PG_XH_BYTES    0x4000u", "#define PG_XH_MAXHDR   16u"):
            self.assertIn(line, region)
        self.assertIn("pg_mmio_reach(rbase, PG_DM_BYTES", region)
        self.assertEqual(len(re.findall(r"pg_mmio_reach\(base, len, &how, &va, &soft\)", region)), 2, "the 0x4000 window, then the 0x1000 fallback")
        self.assertIn("u < pg_ndrhd && u < 4u", region)
        self.assertIn("i < pg_nusb && i < PG_MAXUSB && i < 4u", region)

    def test_no_new_field_repeats_a_key_the_head_writes(self):
        for kind, fields in ((DMAR_KIND, DMAR_FIELDS), (GSTS_KIND, GSTS_FIELDS), (LEG_KIND, LEG_FIELDS)):
            names = [f for f in fields if f != "source"]
            self.assertEqual([n for n in names if n in HEAD_KEYS], [], kind)
        # and neither function names a head key through pg_k*
        for name in ("pg_dmar_status", "pg_legsup"):
            fn = self._fn(name)
            self.assertNotRegex(fn, r'pg_k[a-z]*\(&r, "(kind|device|present)"')
            self.assertEqual(len(re.findall(r'pg_ksrc\(&r,', fn)), 2 if name == "pg_dmar_status" else 1, "one source per row written (pg_dmar_status writes two rows)")

    def test_the_two_owed_rows_and_lines_are_gone_and_the_other_two_stand(self):
        region = g0c.code_only(self._region())
        for gone in ("pg_owed(\"translation-enabled\"", "pg_owed(\"firmware-ownership-of-controller\"", "owed translation-enabled", "owed firmware-ownership"):
            self.assertNotIn(gone, region)
        for stay in OWED_STAY:
            self.assertEqual(region.count('pg_owed("%s"' % stay), 1)
            self.assertEqual(region.count('sl_s("owed %s:' % stay), 1)

    def test_the_summary_replacements_sit_where_the_owed_lines_stood(self):
        region = self._region()
        i = region.index('sl_s("dmar units=")') if 'sl_s("dmar units=")' in region else region.index("dmar units=")
        j = region.index('sl_s("owed interrupt-routing-method')
        k = region.index('sl_s("owed msix-table-and-pending-bits')
        l = region.index('sl_s("legsup: none")')
        m = region.index('sl_s("end lines=")')
        self.assertTrue(i < j < k < l < m, "dmar, owed routing, owed msix, legsup, end: the order the four owed lines had, two of them replaced")
        self.assertIn("#define PG_SUMLINES 24", region)
        self.assertIn("#define PG_SUMCOLS  150", region)

    def test_the_plants_and_the_scenario_exist(self):
        region = self._region()
        for flag in ("PLANT_P3G0G_GSTS_FROM_20", "PLANT_P3G0G_GSTS_FROM_VER", "PLANT_P3G0G_WALK_IN_BYTES", "PLANT_P3G0G_UNIT_WRONG_BASE", "SCENARIO_P3G0G_BOX_HELD_FIRST_PAGE"):
            self.assertIn("#ifdef %s" % flag if flag != "PLANT_P3G0G_GSTS_FROM_VER" else "defined(%s)" % flag, region, flag)

    def test_the_row_kinds_listing_equals_the_source(self):
        p = os.path.join(EVID, "ROW-KINDS.txt")
        if not os.path.exists(p):
            self.skipTest("SKIP NO-CELLS: ROW-KINDS.txt is not filed in %s" % EVID)
        text = _read(p)
        listed = tuple(sorted(re.findall(r"^([a-z0-9-]+)\s+fields:", text, flags=re.M)))
        seen_not = re.search(r"KINDS NOT SEEN IN ANY FILED CELL: (\[.*\])", text)
        absent = eval(seen_not.group(1)) if seen_not else []   # a literal list the listing wrote itself
        self.assertEqual(tuple(sorted(set(listed) | set(absent))), tuple(sorted(g0c.ROW_KINDS)))
        for kind, fields in ((DMAR_KIND, DMAR_FIELDS), (GSTS_KIND, GSTS_FIELDS), (LEG_KIND, LEG_FIELDS)):
            line = re.search(r"^%s\s+fields: (.*)$" % kind, text, flags=re.M)
            self.assertIsNotNone(line, kind)
            self.assertEqual(line.group(1).split(", "), fields[:len(line.group(1).split(", "))], kind)


# ============================================================================================
# HOST: THE PURE SPAN, COMPILED AND DRIVEN OVER CRAFTED BYTES (the PCX-PURE precedent of C9-P3k)
# ============================================================================================
def pure_span():
    src = _read(DISKCHECK_C)
    region = g0c.region_of(src)[1]
    i = region.index("/* PG-PURE:BEGIN")
    j = region.index("/* PG-PURE:END */") + len("/* PG-PURE:END */")
    return region[i:j]


_DRIVER = r'''
#include <stdint.h>
#include <stdio.h>
#include <string.h>
%(SPAN)s
static uint8_t buf[0x4100];
static int reads;
static uint32_t asked[64]; static unsigned askedw[64];
static uint64_t rd(void *ctx, uint32_t off, unsigned width) {
    (void)ctx;
    if (reads < 64) { asked[reads] = off; askedw[reads] = width; }
    reads++;
    uint64_t v = 0;
    for (unsigned i = 0; i < width; i++) { v |= (uint64_t)(off + i < sizeof buf ? buf[off + i] : 0xFF) << (8 * i); }
    return v;
}
static void put32(uint32_t off, uint32_t v) { for (int i = 0; i < 4; i++) buf[off + i] = (uint8_t)(v >> (8 * i)); }
static void put64(uint32_t off, uint64_t v) { put32(off, (uint32_t)v); put32(off + 4, (uint32_t)(v >> 32)); }
static void dump(const char *tag, const struct pg_xw *w) {
    printf("%%s n=%%u trunc=%%u have=%%u allones=%%u legsup=%%08x hcc=%%08x ids=", tag, w->n, w->truncated, w->have, w->allones, w->legsup, w->hcc1);
    for (uint32_t k = 0; k < w->n; k++) printf("%%02x@%%x,", w->id[k], w->off[k]);
    printf(" asked=");
    for (int k = 0; k < reads && k < 64; k++) printf("%%x/%%u,", asked[k], askedw[k]);
    printf("\n");
}
int main(void) {
    struct pg_xw w; struct pg_dmst d;
    memset(buf, 0, sizeof buf);
    /* the translation unit: six registers, each a different value */
    put32(0x00, 0x10); put64(0x08, 0xd2008c22260206ull); put64(0x10, 0xf00f4aull); put32(0x1C, 0xC0000000u); put64(0x20, 0x1122334455667788ull); put64(0xB8, 0x99aabbccddeeff00ull);
    reads = 0; pg_dmar_read(rd, 0, &d);
    printf("DM ver=%%x cap=%%llx ecap=%%llx gsts=%%x rtaddr=%%llx irta=%%llx asked=", d.ver, (unsigned long long)d.cap, (unsigned long long)d.ecap, d.gsts, (unsigned long long)d.rtaddr, (unsigned long long)d.irta);
    for (int k = 0; k < reads; k++) printf("%%x/%%u,", asked[k], askedw[k]);
    printf("\n");
    /* A: a BIOS-owned semaphore: HCCPARAMS1 xECP = 8 dwords (0x20); header 1 at 0x20 (USB Legacy Support, bit 16 BIOS owned), next 4 dwords -> 0x30 (id 2), next 0 */
    memset(buf, 0, sizeof buf); put32(0x10, 0x00087001u); put32(0x20, 0x01010401u); put32(0x24, 0xDEAD0001u); put32(0x30, 0x02000002u);
    reads = 0; pg_xwalk(rd, 0, 0x4000u, &w); dump("A", &w);
    /* B: 16 headers, every next = 1 dword, the 16th still pointing on: stops at the bound with truncated */
    memset(buf, 0, sizeof buf); put32(0x10, 0x00087001u);
    for (int k = 0; k < 20; k++) put32(0x20 + 4 * k, 0x00000102u);
    reads = 0; pg_xwalk(rd, 0, 0x4000u, &w); dump("B", &w);
    /* B2: exactly 16 headers and the last ends the list: complete */
    memset(buf, 0, sizeof buf); put32(0x10, 0x00087001u);
    for (int k = 0; k < 15; k++) put32(0x20 + 4 * k, 0x00000102u);
    put32(0x20 + 4 * 15, 0x00000002u);
    reads = 0; pg_xwalk(rd, 0, 0x4000u, &w); dump("B2", &w);
    /* C: a next pointer that leaves the window (header 0x20 id 2, next 0xFF dwords -> 0x41C, window 0x400): truncated, the dword outside is never asked for */
    memset(buf, 0, sizeof buf); put32(0x10, 0x00087001u); put32(0x20, 0x0000FF02u); put32(0x41C, 0x01010001u);
    reads = 0; pg_xwalk(rd, 0, 0x400u, &w); dump("C", &w);
    /* C2: the walk's start is outside the window (xECP 0x2000 dwords = 0x8000): truncated, nothing but HCCPARAMS1 asked */
    memset(buf, 0, sizeof buf); put32(0x10, 0x200077c1u);
    reads = 0; pg_xwalk(rd, 0, 0x4000u, &w); dump("C2", &w);
    /* D: a header whose next is 0 ends the list (the one self-pointing shape a relative pointer has): complete, one header, no loop */
    memset(buf, 0, sizeof buf); put32(0x10, 0x00087001u); put32(0x20, 0x00000002u);
    reads = 0; pg_xwalk(rd, 0, 0x4000u, &w); dump("D", &w);
    /* E: a controller whose registers read all-ones */
    memset(buf, 0xFF, sizeof buf);
    reads = 0; pg_xwalk(rd, 0, 0x4000u, &w); dump("E", &w);
    /* F: no extended capabilities (xECP 0) */
    memset(buf, 0, sizeof buf); put32(0x10, 0x00000001u);
    reads = 0; pg_xwalk(rd, 0, 0x4000u, &w); dump("F", &w);
    /* G: legacy support is the LAST header and its USBLEGCTLSTS dword (offset+4) holds a value the walk must never ask for */
    memset(buf, 0, sizeof buf); put32(0x10, 0x00087001u); put32(0x20, 0x00000002u + (4u << 8)); put32(0x30, 0x01000001u); put32(0x34, 0xBADBADu);
    reads = 0; pg_xwalk(rd, 0, 0x4000u, &w); dump("G", &w);
    /* H: a window of 0x1000 and a list whose second header lies at 0x1000: not asked for */
    memset(buf, 0, sizeof buf); put32(0x10, 0x00040001u + (0u)); put32(0x10, 0x00040000u | 1u); put32(0x1000 - 8, 0x00007F02u); put32(0x1000 - 8 + 0x7F * 4, 0x01010001u);
    put32(0x10, ((0x1000u - 8u) / 4u) << 16 | 1u);
    reads = 0; pg_xwalk(rd, 0, 0x1000u, &w); dump("H", &w);
    /* the cut: how many whole pairs a row can carry, over a grid of start positions, list lengths, walk states and legacy-support found or not */
    { uint32_t offs[16];
      for (int k = 0; k < 16; k++) offs[k] = k < 4 ? 0x20u + 0x10u * k : (k < 8 ? 0x100u + 0x40u * k : 0x1000u + 0x100u * k);
      static const uint32_t poss[5] = {150, 170, 190, 210, 230}; static const uint32_t ns[4] = {0, 1, 5, 16};
      for (int a = 0; a < 5; a++) for (int b = 0; b < 4; b++) for (int t = 0; t < 2; t++) for (int h = 0; h < 2; h++)
        printf("CUT %%u %%u %%d %%d %%u\n", poss[a], ns[b], t, h, pg_cut_pairs(poss[a], offs, ns[b], t, h));
    }
    return 0;
}
'''


def _compile_and_run(flags=()):
    cc = shutil.which("gcc") or shutil.which("cc")
    if not cc:
        return None
    d = tempfile.mkdtemp(prefix="p3g0g-pure-")
    try:
        src = os.path.join(d, "t.c")
        with open(src, "w") as f:
            f.write(_DRIVER % {"SPAN": pure_span()})
        exe = os.path.join(d, "t")
        r = subprocess.run([cc, "-O1", "-Wall", "-Wextra", "-Werror", "-std=gnu11"] + list(flags) + [src, "-o", exe], capture_output=True, timeout=120)
        if r.returncode != 0:
            return "COMPILE-FAIL " + r.stderr.decode(errors="replace")
        out = subprocess.run([exe], capture_output=True, timeout=60)
        return out.stdout.decode()
    finally:
        shutil.rmtree(d, ignore_errors=True)


_CUT_OFFS = [0x20 + 0x10 * k if k < 4 else (0x100 + 0x40 * k if k < 8 else 0x1000 + 0x100 * k) for k in range(16)]


def _pair_len(off):
    return 2 + 1 + max(2, len("%x" % off)) + 1


def _parse_dump(text):
    out = {}
    for ln in text.splitlines():
        if ln.startswith("CUT "):
            continue
        tag = ln.split()[0]
        out[tag] = dict(kv.split("=", 1) for kv in ln.split()[1:] if "=" in kv)
    return out


class TestPureWalker(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.out = _compile_and_run()
        if cls.out is None:
            raise unittest.SkipTest("SKIP NO-COMPILER: no gcc or cc on this host")
        if cls.out.startswith("COMPILE-FAIL"):
            raise AssertionError(cls.out)
        cls.r = _parse_dump(cls.out)

    def test_the_translation_unit_reads_exactly_six_registers_at_their_offsets_and_widths(self):
        r = self.r["DM"]
        self.assertEqual((r["ver"], r["cap"], r["ecap"], r["gsts"], r["rtaddr"], r["irta"]),
                         ("10", "d2008c22260206", "f00f4a", "c0000000", "1122334455667788", "99aabbccddeeff00"))
        self.assertEqual(r["asked"], "0/4,8/8,10/8,1c/4,20/8,b8/8,", "FSTS (0x34), the fault-recording registers and everything after 0xBF are never asked for")

    def test_a_bios_owned_semaphore_is_read_from_the_header_dword(self):
        r = self.r["A"]
        self.assertEqual((r["n"], r["trunc"], r["have"], r["legsup"], r["hcc"]), ("2", "0", "1", "01010401", "00087001"))
        self.assertEqual(r["ids"], "01@20,02@30,")
        self.assertEqual(int(r["legsup"], 16) >> 16 & 1, 1, "bit 16, HC BIOS Owned Semaphore, is set in the crafted bytes and read back as printed")
        self.assertEqual(r["asked"], "10/4,20/4,30/4,", "HCCPARAMS1, then the two headers; USBLEGCTLSTS at 0x24 (holding 0xDEAD0001 here) is never asked for")

    def test_the_walk_stops_at_16_headers_and_says_truncated_but_a_list_that_ends_there_is_complete(self):
        r = self.r["B"]
        self.assertEqual((r["n"], r["trunc"]), ("16", "1"))
        self.assertEqual(len(r["asked"].split(",")) - 1, 17, "HCCPARAMS1 and sixteen headers, no seventeenth")
        r2 = self.r["B2"]
        self.assertEqual((r2["n"], r2["trunc"]), ("16", "0"))

    def test_a_pointer_that_leaves_the_window_is_not_followed_and_a_start_outside_it_asks_for_nothing_more(self):
        c = self.r["C"]
        self.assertEqual((c["n"], c["trunc"], c["have"]), ("1", "1", "0"))
        self.assertEqual(c["asked"], "10/4,20/4,", "the dword at 0x41C, outside the 0x400 window, is not asked for (it holds a legacy-support header in the crafted bytes)")
        c2 = self.r["C2"]
        self.assertEqual((c2["n"], c2["trunc"], c2["have"], c2["asked"]), ("0", "1", "0", "10/4,"))

    def test_a_list_cannot_loop_a_zero_next_ends_it_and_the_pointer_only_moves_forward(self):
        d = self.r["D"]
        self.assertEqual((d["n"], d["trunc"], d["ids"], d["asked"]), ("1", "0", "02@20,", "10/4,20/4,"))
        e = self.r["B"]
        offs = [int(t.split("@")[1], 16) for t in e["ids"].split(",") if t]
        self.assertEqual(offs, sorted(set(offs)), "every offset is strictly larger than the one before")

    def test_a_controller_reading_all_ones_is_named_and_walked_no_further(self):
        e = self.r["E"]
        self.assertEqual((e["allones"], e["n"], e["have"], e["asked"]), ("1", "0", "0", "10/4,"))
        f = self.r["F"]
        self.assertEqual((f["allones"], f["n"], f["trunc"], f["have"]), ("0", "0", "0", "0"), "xECP 0 is an empty, complete list")

    def test_usblegctlsts_is_never_read_even_when_legacy_support_is_the_last_header(self):
        g = self.r["G"]
        self.assertEqual((g["have"], g["legsup"]), ("1", "01000001"))
        self.assertNotIn("34/4", g["asked"])
        self.assertEqual(g["asked"], "10/4,20/4,30/4,")

    def test_a_header_that_would_straddle_the_window_end_is_not_asked_for(self):
        h = self.r["H"]
        self.assertEqual((h["trunc"], h["have"]), ("1", "0"))
        for tok in h["asked"].split(","):
            if tok:
                off, w = tok.split("/")
                self.assertLessEqual(int(off, 16) + int(w), 0x1000)

    def test_the_extcaps_list_is_cut_at_the_last_whole_pair_and_the_tail_is_never_cut(self):
        n_cases = 0
        for ln in self.out.splitlines():
            if not ln.startswith("CUT "):
                continue
            pos, n, trunc, have, fit = [int(x) for x in ln.split()[1:]]
            tail = 1 + (20 if trunc else 19) + (25 if have else 0) + 2
            if pos + tail > 256:
                continue          # a start so far in that not even an empty list leaves room for the tail: no real row starts there (the longest real prefix is 174)
            used = pos + sum(_pair_len(o) for o in _CUT_OFFS[:fit]) + (3 if fit < n else 0) + tail
            self.assertLessEqual(fit, n)
            self.assertLessEqual(used, 256, "a cut row is within the emitter's bound with walk and usblegsup whole: %r" % ln)
            if fit < n:
                more = pos + sum(_pair_len(o) for o in _CUT_OFFS[:fit + 1]) + (3 if fit + 1 < n else 0) + tail
                self.assertGreater(more, 256, "the next whole pair did not fit: the cut is at the LAST whole pair: %r" % ln)
            n_cases += 1
        self.assertGreaterEqual(n_cases, 60)
        self.assertIn("CUT 230 16 1 1 ", self.out)

    def test_a_list_that_fits_has_no_cut_marker_and_a_longer_list_is_cut(self):
        by = {tuple(int(x) for x in ln.split()[1:6]): None for ln in self.out.splitlines() if ln.startswith("CUT ")}
        cuts = {tuple(int(x) for x in ln.split()[1:5]): int(ln.split()[5]) for ln in self.out.splitlines() if ln.startswith("CUT ")}
        self.assertEqual(cuts[(150, 1, 0, 0)], 1)
        self.assertEqual(cuts[(150, 0, 0, 0)], 0)
        self.assertLess(cuts[(230, 16, 1, 1)], 16)
        self.assertGreater(len(by), 0)

    def test_plant_gsts_from_the_rtaddr_offset_reads_the_rtaddr_low_dword(self):
        out = _compile_and_run(["-DPLANT_P3G0G_GSTS_FROM_20"])
        self.assertEqual(_parse_dump(out)["DM"]["gsts"], "55667788", "the plan's named plant: where RTADDR differs from GSTS it reds; in the lab both read 0 (see the cell test)")
        self.assertNotEqual(_parse_dump(out)["DM"]["gsts"], self.r["DM"]["gsts"])

    def test_plant_gsts_from_the_ver_offset_reads_ver(self):
        out = _compile_and_run(["-DPLANT_P3G0G_GSTS_FROM_VER"])
        self.assertEqual(_parse_dump(out)["DM"]["gsts"], "10")

    def test_plant_the_list_walked_in_bytes_reads_the_wrong_header(self):
        out = _parse_dump(_compile_and_run(["-DPLANT_P3G0G_WALK_IN_BYTES"]))
        self.assertNotEqual(out["A"]["ids"], self.r["A"]["ids"])
        self.assertEqual(out["A"]["have"], "0", "the plant misses the legacy-support header the honest walk finds")

    def test_control_the_driver_can_fail_a_changed_expectation_is_a_different_string(self):
        self.assertNotEqual(self.r["A"]["legsup"], "01010001")


# ============================================================================================
# HOST: THE CHECKERS ON THE FILED CELLS (and the controls that can fail)
# ============================================================================================
def _cell(name, folder=None):
    p = os.path.join(folder or CELLS, name)
    return _read(p) if os.path.exists(p) else None


def _need(tc, *names, folder=None):
    got = [_cell(n, folder) for n in names]
    if any(g is None for g in got):
        tc.skipTest("SKIP NO-CELLS: %s not filed in %s" % (", ".join(n for n, g in zip(names, got) if g is None), folder or CELLS))
    return got


PEN_CELLS = ("pen-d0", "pen-q35i", "pen-nq35", "pen-br", "pen-nbr", "pen-n5", "pen-x4")
REC_CELLS = ("rec-d0", "rec-n1")
# the before cell of the same shape: this unit's own base boots (cells-base) where it booted the shape, else the C9-P3g0f cell of that shape
SAME_SHAPE = {"pen-d0": ("pen-d0", BASE_CELLS), "pen-q35i": ("pen-q35i", BASE_CELLS), "pen-nq35": ("pen-nq35", OLD_CELLS), "pen-br": ("pen-br", OLD_CELLS),
              "pen-nbr": ("pen-nbr", OLD_CELLS), "pen-n5": ("pen-n5", OLD_CELLS), "rec-d0": ("rec-d0", OLD_CELLS), "rec-n1": ("rec-n1", OLD_CELLS)}


class TestFiledCells(unittest.TestCase):
    def test_every_pen_cell_equals_the_emulators_own_read_of_the_same_registers(self):
        for stem in PEN_CELLS:
            s, m = _need(self, "serial-%s.txt" % stem, "mmio-%s.txt" % stem)
            self.assertEqual(check_cell(s, m), [], stem)
            common_checks(self, s)
            self.assertGreaterEqual(len(leg_rows(s)), 1, stem + ": every pen cell boots an xHCI")

    def test_the_q35i_cell_prints_the_one_unit_and_the_emulators_values(self):
        s, m = _need(self, "serial-pen-q35i.txt", "mmio-pen-q35i.txt")
        rows = dmar_rows(s)
        self.assertEqual(len(rows), 1)
        d = rows[0]
        g, = gsts_rows(s)
        self.assertEqual((d["unit"], d["regbase"], d["reach"], d["ver"]), (0, "0xfed90000", "device", "0x10"))
        self.assertEqual((g["unit"], g["gsts"], g["rtaddr"], g["irta"]), (0, "0x0", "0x0", "0x0"))
        self.assertEqual(d["cap"], "0xd2008c22260206")
        self.assertEqual(d["ecap"], "0xf00f4a")
        self.assertIn(SUMMARY_PREFIX + "dmar units=1 gsts=0 cap=d2008c22260206 ecap=f00f4a", g0c.summary_block(s))
        dm, _ = parse_mmio(m)
        self.assertTrue(all(a == b for a, b in dm[0xfed90000].values()), "no register changed between two reads of the emulator")

    def test_the_default_and_the_record_cells_print_dmar_none_and_no_row_of_the_unit_kind(self):
        for stem in ("pen-d0", "pen-nq35", "rec-d0", "rec-n1"):
            s, = _need(self, "serial-%s.txt" % stem)
            self.assertEqual(dmar_rows(s), [], stem)
            self.assertEqual(summary_line(s, "dmar units=") + summary_line(s, "dmar: "), [SUMMARY_PREFIX + "dmar: none"], stem)
        s, = _need(self, "serial-rec-d0.txt")
        self.assertEqual(leg_rows(s), [])
        self.assertEqual(summary_line(s, "legsup"), [SUMMARY_PREFIX + "legsup: none"])

    def test_the_lab_xhci_lists_no_legacy_support_and_prints_absent(self):
        s, m = _need(self, "serial-pen-d0.txt", "mmio-pen-d0.txt")
        rows = leg_rows(s)
        self.assertEqual(len(rows), 1)
        self.assertNotIn("usblegsup", rows[0])
        self.assertEqual((rows[0]["hccparams1"], rows[0]["extcaps"], rows[0]["walk"], rows[0]["reach"]), ("0x00087001", "02@20 02@30 ", "complete", "device"))
        self.assertTrue(summary_line(s, "legsup")[0].endswith("=absent"))

    def test_four_xhcis_print_four_rows_one_line_with_the_first_two_and_a_second_line_counting_the_rest(self):
        s, m = _need(self, "serial-pen-x4.txt", "mmio-pen-x4.txt")
        self.assertEqual(len(leg_rows(s)), 4)
        lines = summary_line(s, "legsup")
        self.assertEqual(len(lines), 2, lines)
        self.assertEqual(len(re.findall(r"=absent", lines[0])), 2)
        self.assertEqual(lines[1], SUMMARY_PREFIX + "legsup: 2 more not listed")
        self.assertEqual(check_cell(s, m), [])

    def test_two_xhcis_behind_a_bridge_print_two_rows_and_one_summary_line_with_both(self):
        s, m = _need(self, "serial-pen-br.txt", "mmio-pen-br.txt")
        self.assertEqual(len(leg_rows(s)), 2)
        self.assertEqual(len(re.findall(r"=absent", summary_line(s, "legsup")[0])), 2)
        self.assertEqual(check_cell(s, m), [])

    def test_control_the_check_can_fail_on_a_cell_that_has_a_unit_and_an_xhci(self):
        s, m = _need(self, "serial-pen-q35i.txt", "mmio-pen-q35i.txt")
        self.assertEqual(check_cell(s, m), [])
        dropped = "\n".join(ln for ln in s.split("\n") if '"device":"%s"' % DMAR_KIND not in ln)
        self.assertNotEqual(check_cell(dropped, m), [])
        no_gsts = "\n".join(ln for ln in s.split("\n") if '"device":"%s"' % GSTS_KIND not in ln)
        self.assertTrue(any("decisive row is missing" in b for b in check_cell(no_gsts, m)), "a unit with no fw-dmar-gsts row reds the cell")
        g = re.search(r'"gsts":"(0x[0-9a-f]+)"', s).group(1)
        self.assertNotEqual(check_cell(s.replace('"gsts":"%s"' % g, '"gsts":"0x1"', 1), m), [])
        e = re.search(r'"ecap":"(0x[0-9a-f]+)"', s).group(1)
        self.assertNotEqual(check_cell(s.replace('"ecap":"%s"' % e, '"ecap":"0xf00f4b"', 1), m), [])
        self.assertNotEqual(check_cell(s.replace("extcaps\":\"02@20 02@30 ", "extcaps\":\"02@20 ", 1), m), [])
        self.assertNotEqual(check_cell(s.replace("dmar units=1 gsts=0", "dmar units=1 gsts=1", 1), m), [])
        self.assertNotEqual(check_cell(s.replace("legsup 00:03.0=absent", "legsup 00:03.0=0x01010001", 1), m), [])

    def test_plant_gsts_from_the_ver_offset_reds_the_q35i_cell_by_a_differing_value(self):
        s, m = _need(self, "serial-plant-gstsver.txt", "mmio-plant-gstsver.txt")
        bad = check_cell(s, m)
        self.assertTrue(any("gsts printed 0x10" in b for b in bad), bad)
        self.assertTrue(any("summary gsts" in b for b in bad), bad)

    def test_plant_the_wrong_page_reds_the_q35i_cell(self):
        s, m = _need(self, "serial-plant-wrongbase.txt", "mmio-plant-wrongbase.txt")
        bad = check_cell(s, m)
        self.assertTrue(bad, "reading the page after the unit's reds the cell")
        honest, hm = _need(self, "serial-pen-q35i.txt", "mmio-pen-q35i.txt")
        self.assertEqual(check_cell(honest, hm), [])

    def test_plant_the_list_walked_in_bytes_reds_the_xhci_cell(self):
        s, m = _need(self, "serial-plant-bytes.txt", "mmio-plant-bytes.txt")
        bad = check_cell(s, m)
        self.assertTrue(any("extcaps" in b or "walk" in b or "hccparams1" in b for b in bad), bad)

    def test_the_box_held_scenario_falls_back_to_the_small_window_and_prints_the_devmap_line(self):
        s, m = _need(self, "serial-scenario-boxheld.txt", "mmio-scenario-boxheld.txt")
        rows = leg_rows(s)
        self.assertEqual([d["reach"] for d in rows], ["device-0x1000"])
        self.assertIn("DEVMAP: refused: range overlaps a different mapped range", s)
        self.assertEqual(check_cell(s, m), [])

    def test_the_real_box_boot_shows_the_overlap_and_the_fallback(self):
        # ONE REAL BOX BOOT (re-mint 1 point 5): the product box (a Linux guest in the box, the C9-P3m1 stage fixture) maps the xHCI's first page before the scan runs; the scan's 0x4000
        # request overlaps it, vmm_map_device prints its one refusal line, and the scan falls back to the 0x1000 window, an exact repeat of the box's own map
        s, = _need(self, "serial-box-both.txt")
        self.assertIn("BOX-PCI: host-bridge=", s, "the box presented the controller: this is a real box boot")
        refused = [ln for ln in s.splitlines() if ln.startswith("DEVMAP: refused:")]
        self.assertEqual(refused, ["DEVMAP: refused: range overlaps a different mapped range"])
        rows = leg_rows(s)
        self.assertEqual([d["reach"] for d in rows], ["device-0x1000"])
        self.assertEqual((rows[0]["hccparams1"], rows[0]["walk"]), ("0x00087001", "complete"))
        self.assertLess(s.index("DEVMAP: refused:"), s.index('"device":"%s"' % LEG_KIND), "the refusal precedes the row that says what the scan did about it")
        self.assertLess(s.index("BOX-PCI: host-bridge="), s.index("DEVMAP: refused:"), "the box mapped first, the scan came after")
        common_checks(self, s)
        self.assertEqual(len(summary_line(s, "legsup")), 1)

    def test_every_row_reads_to_the_same_fields_by_the_estates_reader_and_by_a_last_key_wins_parser(self):
        n = 0
        for stem in PEN_CELLS + REC_CELLS:
            s, = _need(self, "serial-%s.txt" % stem)
            for ln in s.splitlines():
                m = g0c._ROW_RE.match(ln)
                if m and any('"device":"%s"' % k in m.group(1) for k in (DMAR_KIND, GSTS_KIND, LEG_KIND)):
                    strict = json.loads(m.group(1), object_pairs_hook=g0c._no_dup_keys)
                    loose = json.loads(m.group(1))
                    self.assertEqual(strict, loose, stem)
                    self.assertEqual(loose["payload"]["kind"], "device-discovery", stem)
                    n += 1
        self.assertGreaterEqual(n, 8)

    def test_the_existing_rows_and_lines_are_byte_equal_to_the_before_cells_of_the_same_shape(self):
        nrows = 0
        for after_stem, (before_stem, folder) in SAME_SHAPE.items():
            after = _cell("serial-%s.txt" % after_stem)
            before = _cell("serial-%s.txt" % before_stem, folder)
            if after is None or before is None:
                self.skipTest("SKIP NO-CELLS: %s is not filed beside its before cell" % after_stem)
            a, b = beside_p3g0g(after), beside_p3g0g(before)
            self.assertEqual(a, b, "%s: every line but the unit's own additions and the two removals is the before cell's" % after_stem)
            nrows += len(a)
            # the counts: rows grow by the new rows less the two owed rows; the block keeps its length
            ra = int(re.search(r"rows=(\d+)", counts_line(after, "begin ")).group(1))
            rb = int(re.search(r"rows=(\d+)", counts_line(before, "begin ")).group(1))
            added = len(dmar_rows(after)) + len(gsts_rows(after)) + len(leg_rows(after))
            self.assertEqual(ra, rb + added - 2, after_stem)
            self.assertEqual(len(g0c.summary_block(after)), len(g0c.summary_block(before)), "%s: the block keeps its length" % after_stem)
        self.assertGreaterEqual(nrows, 300)

    def test_control_the_byte_equality_can_fail(self):
        after = _cell("serial-pen-nq35.txt")
        before = _cell("serial-pen-nq35.txt", OLD_CELLS)
        if after is None or before is None:
            self.skipTest("SKIP NO-CELLS: pen-nq35 is not filed beside both units")
        planted = after.replace('"int_pin":"0x01"', '"int_pin":"0x00"', 1)
        self.assertNotEqual(planted, after)
        self.assertNotEqual(beside_p3g0g(planted), beside_p3g0g(before))
        planted2 = after.replace("P3G0C-SUMMARY: stor 00:1f.2", "P3G0C-SUMMARY: stor 00:1f.3", 1)
        self.assertNotEqual(beside_p3g0g(planted2), beside_p3g0g(before))

    def test_the_owed_rows_and_lines_of_the_two_read_items_are_gone_and_the_other_two_stand(self):
        for stem in PEN_CELLS + REC_CELLS:
            s, = _need(self, "serial-%s.txt" % stem)
            for gone in OWED_GONE:
                self.assertEqual(s.count('"item":"%s"' % gone), 0, stem)
            for stay in OWED_STAY:
                self.assertEqual(s.count('"item":"%s"' % stay), 1, stem)
            self.assertEqual(len([l for l in s.splitlines() if l.startswith(SUMMARY_PREFIX + "owed ")]), 2, stem)

    def test_every_scan_row_is_within_the_buffer_bound_and_every_block_inside_its_bounds_in_every_cell(self):
        seen = 0
        for fn in sorted(os.listdir(CELLS)) if os.path.isdir(CELLS) else []:
            if fn.startswith("serial-"):
                s = _read(os.path.join(CELLS, fn))
                f = common_checks(self, s)
                block = g0c.summary_block(s)
                self.assertEqual(block[-1], SUMMARY_PREFIX + "end lines=%d dropped=0" % len(block), fn)
                seen += 1
        if not seen:
            self.skipTest("SKIP NO-CELLS: no serial is filed in %s" % CELLS)

    def test_the_worst_case_summary_line_lengths_hold_inside_150_columns(self):
        # four units (gsts four, cap and ecap two each) at the widest values the formats allow: the cut at 150 never bites
        line = SUMMARY_PREFIX + "dmar units=4 gsts=" + ",".join(["ffffffff"] * 4) + " cap=" + ",".join(["f" * 16] * 2) + " ecap=" + ",".join(["f" * 16] * 2)
        self.assertLessEqual(len(line), 150)
        leg = SUMMARY_PREFIX + "legsup" + "".join(" 00:00.0=0x%08x" % 0xffffffff for _ in range(2)) + " legsup: 6 more not listed"
        self.assertLessEqual(len(leg), 150)

    def test_the_rec_cells_read_back_the_rows_they_print(self):
        for stem in REC_CELLS:
            s, = _need(self, "serial-%s.txt" % stem)
            rec, = _need(self, "record-%s.json" % stem)
            ondisk = g0c.ondisk_rows(json.loads(rec))
            printed = [d for d, _ in g0c.facts(s)["rows"]]
            self.assertEqual(ondisk, printed, "the on-disk rows are the printed rows (%s)" % stem)


# ============================================================================================
# HOST: THE ONE TRANSCRIPT MODULE THAT BOOTS AN xHCI NAMES THE NEW ROW KIND (A4)
# ============================================================================================
class TestTranscriptModuleNamesTheNewKind(unittest.TestCase):
    """C9-P3g0g A4 re-point: tests/test_c9_p2b_boot_on_the_screen.py sets the scan's rows aside from its pre/post comparison by a tuple of kinds. Its stick boots carry `-device
    qemu-xhci`, so each now writes a `pci-xhci-legsup` row and the tuple must name it. No boot of its has a translation unit, so it does not name `fw-dmar-status` or `fw-dmar-gsts`. (test_o01b and
    the lost_record module boot an IDE disk with no xHCI and no unit: their tuples are not moved; rec-d0 is the same shape and prints neither kind.)"""
    REL = "tests/test_c9_p2b_boot_on_the_screen.py"

    def _tuple(self):
        src = _read(os.path.join(ROOT, self.REL))
        m = re.search(r"^_P3G0C_KINDS = \((.*?)\)\n", src, flags=re.M | re.S)
        self.assertIsNotNone(m)
        return tuple(re.findall(r'"([a-z0-9-]+)"', m.group(1)))

    def test_the_tuple_names_the_legsup_kind(self):
        self.assertIn(LEG_KIND, self._tuple())
        self.assertNotIn(DMAR_KIND, self._tuple())
        self.assertNotIn(GSTS_KIND, self._tuple())

    def test_control_the_pre_repoint_tuple_leaves_a_legsup_row_unmasked(self):
        row = ('DEVICE-DISCOVERY: {"payload":{"kind":"device-discovery","device":"pci-xhci-legsup","present":true,"source":"xhci",'
               '"bdf":"00:04.0","reach":"device","hccparams1":"0x00087001","extcaps":"02@20 02@30 ","walk":"complete"}} [record=none]')
        t = self._tuple()
        old = tuple(k for k in t if k != LEG_KIND)
        pat = lambda kinds: re.compile(r'^(P3G0C-SUMMARY: |DEVICE-DISCOVERY: \{"payload":\{"kind":"device-discovery","device":"(' + "|".join(kinds) + r')")')
        self.assertIsNone(pat(old).match(row))
        self.assertIsNotNone(pat(t).match(row))


# ============================================================================================
# GUEST: FRESH BOOTS (the P2a helpers hold the guest lock and their own pidfile)
# ============================================================================================
def _guest_ok():
    return g0c._guest_ok()


MON_PY = g0d.MON_PY


class TestGuestCells(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if not _guest_ok():   # LAZY: never at import (the body's own CPython has no fork/exec for ssh)
            raise unittest.SkipTest("SKIP BODY-BOOT: needs the pinned guest (6.8.0-134) + nested emulator over SSH -p 2222")
        import test_c9_p2a_machine_shapes as p2a
        cls.p2a = p2a
        cls.cache = {}

    @classmethod
    def tearDownClass(cls):
        try:
            cls.p2a.tearDownModule()
        except Exception:
            pass

    def _boot(self, tag, machine="", extra=""):
        """a pen boot of the stick; (serial, the emulator's own device-memory reads in the cell tool's text form)"""
        key = (tag, machine, extra)
        if key in self.cache:
            return self.cache[key]
        p2a = self.p2a
        probe = p2a._probe_img()
        wd = p2a._WD
        p2a._ssh("cat > %s/mon.py" % wd, data=MON_PY.encode(), timeout=30, check=True)
        tail = ("%s -m 256 -cpu qemu64 -rtc base=utc -drive if=none,id=stick,format=raw,file=%s,readonly=on -device qemu-xhci "
                "-device usb-storage,drive=stick,bootindex=0 -drive file=%s,format=raw,if=ide,index=2 -bios /usr/share/ovmf/OVMF.fd %s"
                % (machine, probe, p2a._second_disk(), extra))
        mon = "%s/mon-%s.sock" % (wd, tag)
        pidfile, ser = p2a._run_boot_background(tail, tag, mon, wait_s=100)
        try:
            hit = p2a._wait_for_marker(ser, "BODY-HALT", budget_s=100, step_s=2)
            mm, text = "", ""
            if hit:
                time.sleep(1)
                info = p2a._ssh("python3 %s/mon.py %s 1.5 'info pci'" % (wd, mon), timeout=60).stdout.decode(errors="replace")
                text = p2a._ssh("cat %s 2>/dev/null; true" % ser, timeout=60).stdout.decode(errors="replace").replace("\r", "")
                mm = _mmio_capture(p2a._ssh, wd, mon, info, text)
            else:
                text = p2a._ssh("cat %s 2>/dev/null; true" % ser, timeout=60).stdout.decode(errors="replace").replace("\r", "")
        finally:
            p2a._kill_pidfile(pidfile)
        self.assertTrue(hit, "the boot reached BODY-HALT inside its ceiling")
        self.cache[key] = (text, mm)
        return self.cache[key]

    def test_q35_cell_with_a_translation_unit_prints_its_registers_equal_to_the_emulators_own_read(self):
        s, m = self._boot("g-q35i", machine="-machine q35", extra="-device intel-iommu")
        self.assertEqual(check_cell(s, m), [])
        self.assertEqual(len(dmar_rows(s)), 1)
        common_checks(self, s)

    def test_default_cell_prints_dmar_none_and_the_xhcis_legacy_support_equal_to_the_emulators_own_read(self):
        s, m = self._boot("g-d0")
        self.assertEqual(check_cell(s, m), [])
        self.assertEqual(summary_line(s, "dmar units=") + summary_line(s, "dmar: "), [SUMMARY_PREFIX + "dmar: none"])
        self.assertEqual(dmar_rows(s), [])
        common_checks(self, s)


def _mmio_capture(ssh, wd, mon, info, serial_text):
    """the emulator's reads of device memory through its monitor, in the cell tool's text form (see planning/evidence/C9-P3g0g-.../cells.py mmio_capture)."""
    def xp(items):
        cmds = ["xp /1%sx 0x%x" % ("w" if w == 4 else "g", a) for a, w in items]
        r = ssh("python3 %s/mon.py %s 1.5 %s" % (wd, mon, " ".join("'%s'" % c for c in cmds)), timeout=300)
        vals = []
        for blk in r.stdout.decode(errors="replace").split("=== CMD ")[1:]:
            m = re.search(r":\s+0x([0-9a-f]+)", blk)
            vals.append(int(m.group(1), 16) if m else None)
        return vals
    out = []
    for m in re.finditer(r'"device":"fw-dmar-unit".*?"regbase":"(0x[0-9a-f]+)"', serial_text):
        base = int(m.group(1), 16)
        regs = [(0x00, 4), (0x08, 8), (0x10, 8), (0x1C, 4), (0x20, 8), (0xB8, 8)]
        a, b = xp([(base + o, w) for o, w in regs]), xp([(base + o, w) for o, w in regs])
        for (o, w), x, y in zip(regs, a, b):
            out.append("dmar 0x%x 0x%02x %d 0x%x 0x%x" % (base, o, w, x or 0, y or 0))
    for blk in re.split(r"\n(?=\s*Bus\s+\d+, device)", info):
        mm = re.match(r"\s*Bus\s+(\d+), device\s+(\d+), function\s+(\d+):", blk)
        if not mm or "USB controller" not in blk:
            continue
        bdf = "%02x:%02x.%d" % tuple(int(x) for x in mm.groups())
        bm = re.search(r"BAR0: (?:32|64) bit (?:prefetchable )?memory at (0x[0-9a-f]+)", blk)
        if not bm:
            continue
        bar = int(bm.group(1), 16)
        hcc = xp([(bar + 0x10, 4)])[0] or 0
        out.append("xhci %s 0x%x 0x10 0x%x" % (bdf, bar, hcc))
        off = (hcc >> 16) * 4
        for _ in range(16):
            if off == 0 or off + 4 > 0x4000:
                break
            v = xp([(bar + off, 4)])[0] or 0
            out.append("xhci %s 0x%x 0x%x 0x%x" % (bdf, bar, off, v))
            if not (v >> 8) & 0xFF:
                break
            off += ((v >> 8) & 0xFF) * 4
    return "\n".join(out) + "\n"


if __name__ == "__main__":
    unittest.main()
