# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: test · OS-architecture vocabulary (a freestanding
# body, at bring-up, reading the firmware's table of parts and the PCI configuration space by port I/O and recording what
# it read as observation rows in the emitter that already records the block, network and clock discovery rows; a summary
# block printed last). The code is read-only toward the machine. Builds and boots the body in the pinned lab guest's
# nested emulator only, never on real hardware. NON-GOAL: no offensive capability. Validate by building and reading.
# Full declaration: SCOPE-STATEMENT.md.
"""C9-P3g0c acceptance — THE REAL MACHINE'S OWN ANSWERS (planning/exec/C9-P3g0c-THE-REAL-MACHINES-OWN-ANSWERS.md,
RE-MINT 2, sha ca5f49e9; archi :7080, mtr :7082).

The body scans, at bring-up, what the firmware left: the root table pointer and the tables it lists, the
address-translation unit's table, the interrupt table, the PCI tree across bridges and the xHCI's configuration header
and capability ids. Each finding is one observation row in the emitter's own shape (written to the record when a record
disk is mounted, printed otherwise), and a summary block of at most 24 lines of at most 150 columns is the last text
printed before BODY-HALT. The code is a marked region inside the discovery-emitter span of src/awigos/body/diskcheck.c plus
THREE lines of src/awigos/body/kmain.c.

CLASSES
  TestSourceShape      host: the region is marked and inside the emitter span; diskcheck.c beside the region and
                       the call, and kmain.c beside its three lines, are byte-equal to BASE_COMMIT; the files the plan
                       forbids are byte-equal; the region writes no device (its one `outl` is the PCI address port);
                       the row kinds are the documented set; the macro that switches the diskless scan is one line.
                       Each check has a plant that reds it (L19).
  TestFiledCells       host: the checkers run on the cell serials FILED in the evidence folder (the lab cells and
                       the plants), including the controls that can fail: the cell with no translation unit reads
                       it absent, the bus-0-only walk misses a function, the phantom unit disagrees with the tables,
                       the struck macro prints nothing.
  TestGuestCells       guest: the same checkers on fresh boots of the cells (pen branch and record disk).
This module starts no nested emulator of its own: its boots go through the P2a and O01B helpers, which hold the guest
lock and their own pidfile (tests/body_boot_guard.py).
Usage: PYTHONPATH=src:tests python3 -m unittest tests.test_c9_p3g0c_the_real_machines_own_answers -v
"""
import json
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
import rebase_pin  # noqa: E402  (AWIG-RENAME-BULK: the commit the renamed tree began from)
import era_base  # noqa: E402  (AWIG-RENAME-R1: the base-commit read, tests/era_base.py)
import pin_family  # noqa: E402  (C9-MAINT-44: the family pin's one cut)
import body_boot_guard as bbg  # noqa: E402

EVID = os.path.join(ROOT, "planning", "evidence", "C9-P3g0c-THE-REAL-MACHINES-OWN-ANSWERS")
CELLS = os.path.join(EVID, "cells")
DISKCHECK_C = os.path.join(ROOT, "src", "awigos", "body", "diskcheck.c")
KMAIN_C = os.path.join(ROOT, "src", "awigos", "body", "kmain.c")

# the tree before this unit's first edit (src/awigos/body is byte-equal to the plan's pinned HEAD f6c86fd95)
# AWIG-RENAME-BULK: the base is now the rebase commit (the same tree as the unit began from, but for the rename's words and paths, plus the
# marked units that landed since); it was b1727424c5490c9b492bb21f83ba17bcd2275a21. Beside every marked region and line, nothing moved since it.
BASE_COMMIT = rebase_pin.REBASE_COMMIT

REGION_BEGIN = "/* ── C9-P3g0c BEGIN"
REGION_END = "/* ── C9-P3g0c END ── */"
_DD_EMITTER_START = "/* ── C7 P7b — THE DEVICE-DISCOVERY EMITTER"
_SA_ROWS_START = "/* ── C7 P5 — THE SEALED-ARTIFACT ROWS"
CALL_LINES = ("    pg_record = 1;\n", "    p3g0c_scan();   /* C9-P3g0c: the firmware's tables and the PCI tree as observation rows, beside the three above */\n")

# F3c: every row KIND the scan writes (the device name in the row)
# C9-P3g0d RE-POINT (documented flip, A0-named): the scan now also writes an NVMe controller's three rows (pci-nvme, pci-nvme-bar,
# pci-nvme-caps), so the documented set is 24 kinds, not 21; the filed C9-P3g0c cells carry none of the three.
# C9-P3g0e RE-POINT (documented flip, A0-named): the scan now also writes the OTHER mass-storage controllers' two rows (pci-stor,
# pci-stor-caps), so the documented set is 26 kinds; the filed C9-P3g0c and C9-P3g0d cells carry neither.
# C9-P3g0f RE-POINT (documented flip, A0-named): the scan now also writes one `pci-msi` row per message-signalled capability a described
# function lists, so the documented set is 27 kinds; the filed C9-P3g0c, C9-P3g0d and C9-P3g0e cells carry none.
# C9-P3g0g RE-POINT (documented flip, A0-named): the scan now also writes `fw-dmar-status` and `fw-dmar-gsts` rows per translation unit the table names and one
# `pci-xhci-legsup` row per xHCI, so the documented set is 30 kinds; the filed C9-P3g0c to C9-P3g0f cells carry none of the three.
ROW_KINDS = ("fw-map", "fw-map-range", "fw-root", "fw-root-table", "fw-table", "fw-dsdt", "fw-dmar", "fw-dmar-unit",
             "fw-dmar-scope", "fw-dmar-rmrr", "fw-madt", "fw-madt-count", "fw-ioapic", "fw-iso", "pci-fn", "pci-pirq",
             "pci-walk", "pci-xhci", "pci-xhci-bar", "pci-xhci-caps", "pci-nvme", "pci-nvme-bar", "pci-nvme-caps",
             "pci-stor", "pci-stor-caps", "pci-msi", "fw-dmar-status", "fw-dmar-gsts", "pci-xhci-legsup", "owed")
ROW_BOUND = 256
SUMMARY_PREFIX = "P3G0C-SUMMARY: "
SUMMARY_LINES, SUMMARY_COLS = 24, 150

FILES_THAT_MUST_NOT_MOVE = ("src/awigos/body/build.sh", "src/awigos/body/boot.S", "src/awigos/body/pmm.c", "src/awigos/body/vmm.c", "src/awigos/body/vmx.c",
                            "src/awigos/body/idt.c", "src/awigos/body/console.c", "src/awigos/kernel/attestation.py")


# C9-P3m1 RE-POINT (documented flip, A0-named): src/awigos/body/vmx.c is no longer byte-equal to BASE_COMMIT: the C9-P3m1 unit presents a second PCI function inside the
# C9-P3k presentation region and on the lines that carry the C9-P3k / C9-P3m1 mark. The guard's PROPERTY (the box's code outside the presentation does not move) is kept:
# vmx.c is compared to the base with every C9-P3k BEGIN..END region cut out and every line that carries a presentation mark dropped, on both sides.
VMX_REL = "src/awigos/body/vmx.c"
_P3K_REGION = re.compile(r"/\* C9-P3k BEGIN.*?/\* C9-P3k END \*/", re.S)


# C9-P3m4b RE-POINT (documented flip, A0-named; the form above): idt.c and vmx.c carry the C9-P3m4b unit (message vector and its end-of-interrupt, the exit and the idle served with no
# wired line). The guard's PROPERTY (the box's code outside the unit does not move) is kept: both files are compared to the base with every C9-P3m4b BEGIN..END region (and the blank line
# after it) cut out and every line that carries the C9-P3m4b mark dropped, on both sides. The unit's hooks are pure additions, each on a line that carries the mark.


# C9-P3m4c RE-POINT (documented flip, A0-named; the same form): vmx.c also carries the C9-P3m4c unit. Its regions (and the blank line after each) are cut and every line that carries the C9-P3m4c mark is
# dropped, on both sides; the two lines the unit REPLACES (the 0x1B row and the printed-directions array) are dropped from the base side too. The property (the box's code outside the units does not move) is kept.
_P3M4C_REPLACED = ("    { 0x00000176u, H_NONE, H_VMCS }, { 0x000001A0u, H_HOST, H_NONE }, { 0x0000001Bu, H_HOST, H_NONE },",
                   '        static const char *const how[4] = { "not-named", "vmcs", "host", "zero" };')


# C9-P3m4d RE-POINT (archi :7561 point 4, the family mark; mgr's choice at :7565): the shared cut takes the WHOLE FAMILY'S mark in one expression, EXACTLY the four marks C9-P3m4b, C9-P3m4c, C9-P3m4d and C9-P3m4e
# and no wider class (`[bcde]`, never `[a-z]`): a region of any of the four (and the blank line after it) is cut and every line that carries one of the four marks is dropped, on both sides. The tooth stays: a line that
# carries none of the four marks is compared whatever its text claims. The unit C9-P3m4d REPLACES no base line; the two lines of C9-P3m4c are still dropped from the base side.


def beside_p3m4b(src):
    """a source without the C9-P3m4b, -c, -d and -e regions, without any line that carries one of the four marks, and without the two lines the C9-P3m4c unit replaces."""
    return pin_family.beside(src, "C9-P3m4b", replaced=_P3M4C_REPLACED)      # C9-MAINT-44: the cut lives once, in tests/pin_family.py (FAMILY, its registry)


def vmx_beside_presentation(src):
    """vmx.c without the C9-P3k regions and without any line that carries a C9-P3k or C9-P3m1 mark (the single-line edits at the presentation's call sites); C9-P3m4b: and without that unit's."""
    cut = _P3K_REGION.sub("", beside_p3m4b(src))
    return "\n".join(ln for ln in cut.split("\n") if "C9-P3k" not in ln and "C9-P3m1" not in ln)


def _read(path):
    with open(path, encoding="utf-8") as f:
        return f.read()


def _git_show(rel):
    """AWIG-RENAME-R1: rel at BASE_COMMIT through the era reader (either layout); None only when the base commit is absent (no history); a path absent at a present commit FAILS (tests/era_base.py)."""
    return era_base.base_text(BASE_COMMIT, rel) if era_base.commit_present(BASE_COMMIT) else None


_GIT_OK = era_base.commit_present(BASE_COMMIT)


# ============================================================================================
# THE SOURCE, READ
# ============================================================================================
def region_of(src):
    """(before, region, after): the marked region cut out of diskcheck.c; raises ValueError if a marker is missing or doubled."""
    if src.count(REGION_BEGIN) != 1 or src.count(REGION_END) != 1:
        raise ValueError("the region markers are not each present exactly once")
    i = src.index(REGION_BEGIN)
    j = src.index(REGION_END) + len(REGION_END)
    if src[j:j + 2] == "\n\n":
        j += 2   # the line end and the blank line the region carries after its end marker belong to it
    if j <= i:
        raise ValueError("the region markers are out of order")
    return src[:i], src[i:j], src[j:]


def diskcheck_beside(src):
    """diskcheck.c with the region and the emitter's call (two lines) taken out: what must equal the base."""
    before, _region, after = region_of(src)
    out = before + after
    for ln in CALL_LINES:
        if out.count(ln) != 1:
            raise ValueError("the emitter's call line is not present exactly once: %r" % ln)
        out = out.replace(ln, "")
    return out


def kmain_p3g0c_lines(src):
    return [ln for ln in src.splitlines(True) if "p3g0c_" in ln]


def beside_sh1_p5i(src):
    """AWIG-SH1 P5I: the family's one cut for the part's own mark `sh1_p5i` (tests/pin_family.py), on both sides of a comparison, nothing else cut."""
    return pin_family.beside(src, "sh1_p5i")


def kmain_beside(src):
    """kmain.c with its three P3g0c lines taken out and the part B's mark `sh1_p5i` cut (AWIG-SH1 P5I): what must equal the base."""
    out = src
    for ln in kmain_p3g0c_lines(src):
        out = out.replace(ln, "", 1)
    return beside_sh1_p5i(out)


def code_only(text):
    text = re.sub(r"/\*.*?\*/", lambda m: "\n" * m.group(0).count("\n"), text, flags=re.S)
    return re.sub(r"//[^\n]*", "", text)


def device_writes_in(region):
    """the region's instructions that could write a device: every port-out, MSR write or volatile store."""
    code = code_only(region)
    bad = []
    for m in re.finditer(r"\b(outb|outw|outl|wrmsr|vmm_map\w*|fs_\w*write\w*)\b", code):
        bad.append(m.group(1))
    # the one allowed port write: `outl` with the PCI address port; any other out is a device write
    outs = re.findall(r'"outl %0, %1" : : "a"\(a\), "Nd"\(\(uint16_t\)(0x[0-9A-Fa-f]+)\)', code)
    # C9-P3g0g (archi :7401 ruling one, the named guard hunk): vmm_map_device is the body's uncached LOAD reach (archi :7376 point 1), not a write; it is counted as a CALL, at an
    # exact expected count the test below pins. The property this guard keeps, THE REGION STORES TO NO DEVICE, is stated now: the docstring above always promised that every volatile store
    # is counted, and the old regex never looked; every store through a volatile pointer is counted as a write.
    maps = re.findall(r"\bvmm_map_device\(", code)
    stores = re.findall(r"\*\s*\(\s*volatile[^)]*\)[^;=]*(?<![=!<>])=(?!=)", code)
    others = [b for b in bad if b not in ("outl", "fs_record_write_at", "vmm_map_device")] + ["volatile-store"] * len(stores)
    return {"outl_ports": outs, "other_writes": others, "outl_count": bad.count("outl"), "map_device_calls": len(maps)}


def row_kinds_in(region):
    return tuple(sorted(set(re.findall(r'pg_head\(&r, "([a-z0-9-]+)"\)', region))))


# ============================================================================================
# THE SERIAL, READ (the checkers; each is run on a filed serial and on a fresh boot)
# ============================================================================================
_ROW_RE = re.compile(r"^DEVICE-DISCOVERY: (\{.*\}) \[(record=none|readback=ok)\]$")


def _no_dup_keys(pairs):
    """a row is a JSON object whose keys are each written once: a repeated key (the first draft's pci-fn row wrote `device`
    twice, and a parser keeps the last) is a defect, not a value."""
    keys = [k for k, _ in pairs]
    if len(keys) != len(set(keys)):
        raise ValueError("a row writes a key twice: %r" % sorted(k for k in set(keys) if keys.count(k) > 1))
    return dict(pairs)


def scan_rows(serial):
    """[(payload dict, json text)] for the scan's rows (the three base rows, block/network/clock, are not the scan's)."""
    out = []
    for ln in serial.splitlines():
        m = _ROW_RE.match(ln)
        if not m:
            continue
        d = json.loads(m.group(1), object_pairs_hook=_no_dup_keys)["payload"]
        if d.get("device") in ROW_KINDS:
            out.append((d, m.group(1)))
    return out


def facts(serial):
    rows = scan_rows(serial)
    tables = [d["sig"] for d, _ in rows if d["device"] == "fw-table" and d.get("reached") == "yes"]
    fns = set((d["bdf"], d["vendor"][2:] + ":" + d["product"][2:]) for d, _ in rows if d["device"] == "pci-fn")
    return {
        "rows": rows,
        "tables": tables,
        "dmar": "DMAR" in tables,
        "fns": fns,
        "kinds": sorted(set(d["device"] for d, _ in rows)),
        "max_row": max([len(t) for _, t in rows] or [0]),
        "too_long": serial.count("row too long"),
        "unreached": [d for d, _ in rows if d.get("reached") == "no"],
        "ranges_unreached": [d for d, _ in rows if d["device"] == "fw-map-range" and d.get("reached") == "no"],
        "root": next((d for d, _ in rows if d["device"] == "fw-root"), None),
    }


def summary_block(serial):
    return [ln for ln in serial.splitlines() if ln.startswith(SUMMARY_PREFIX)]


def summary_is_last(serial):
    """the summary block is contiguous, ends with `end`, is within its line and column bounds, and the next
    non-blank line after it is BODY-HALT; returns (ok, why)."""
    lines = [ln for ln in serial.splitlines() if ln.strip()]
    idx = [i for i, ln in enumerate(lines) if ln.strip() == "BODY-HALT"]
    if not idx:
        return False, "no BODY-HALT"
    h = idx[-1]
    block = []
    k = h - 1
    while k >= 0 and lines[k].startswith(SUMMARY_PREFIX):
        block.insert(0, lines[k])
        k -= 1
    if not block:
        return False, "no summary block right before BODY-HALT"
    if len(block) != len(summary_block(serial)):
        return False, "summary lines elsewhere in the boot"
    if len(block) > SUMMARY_LINES:
        return False, "%d summary lines > %d" % (len(block), SUMMARY_LINES)
    wide = [ln for ln in block if len(ln) > SUMMARY_COLS]
    if wide:
        return False, "a summary line is wider than %d columns: %r" % (SUMMARY_COLS, wide[0])
    if not block[-1].startswith(SUMMARY_PREFIX + "end"):
        return False, "the block does not end with `end`"
    return True, ""


def dmar_consistent(serial):
    """the summary's `dmar=PRESENT|ABSENT` equals whether the table list holds a DMAR table (a phantom unit disagrees)."""
    f = facts(serial)
    said = [ln for ln in summary_block(serial) if ln.startswith(SUMMARY_PREFIX + "dmar=")]
    if len(said) != 1:
        return False
    return said[0].startswith(SUMMARY_PREFIX + "dmar=PRESENT") == f["dmar"]


def info_pci(text):
    """{(bdf, vendor:device)} from the emulator monitor's `info pci`."""
    out = set()
    cur = None
    for ln in text.splitlines():
        m = re.match(r"\s*Bus\s+(\d+), device\s+(\d+), function (\d+):", ln)
        if m:
            cur = "%02x:%02x.%d" % (int(m.group(1)), int(m.group(2)), int(m.group(3)))
            continue
        m = re.search(r"PCI device ([0-9a-f]{4}):([0-9a-f]{4})", ln)
        if m and cur:
            out.add((cur, m.group(1) + ":" + m.group(2)))
            cur = None
    return out


def walk_equals_monitor(serial, monitor_text):
    return facts(serial)["fns"] == info_pci(monitor_text)


def ondisk_rows(rec):
    """the scan's rows as the record's ONE reader (src/awigos/body/mkdisk.py read_record) returns them: each row's payload dict."""
    out = []
    for r in rec["rows"]:
        t = r["payload"]
        if isinstance(t, str) and t.startswith("{"):
            d = json.loads(t).get("payload", {})
            if isinstance(d, dict) and d.get("device") in ROW_KINDS:
                out.append(d)
    return out


def common_checks(tc, serial):
    f = facts(serial)
    tc.assertEqual(f["too_long"], 0, "a row passed the emitter's buffer")
    tc.assertLessEqual(f["max_row"], ROW_BOUND)
    ok, why = summary_is_last(serial)
    tc.assertTrue(ok, why)
    tc.assertEqual(sorted(set(f["kinds"]) - set(ROW_KINDS)), [])
    return f


# ============================================================================================
# HOST: THE SOURCE
# ============================================================================================
class TestSourceShape(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.dc = _read(DISKCHECK_C)
        cls.km = _read(KMAIN_C)

    def test_the_region_is_marked_and_sits_inside_the_emitter_span(self):
        i = self.dc.index(_DD_EMITTER_START)
        j = self.dc.index(_SA_ROWS_START, i)
        before, region, _after = region_of(self.dc)
        self.assertTrue(i < len(before) and len(before) + len(region) < j, "the region is inside the emitter span")
        self.assertEqual(self.dc.count(_DD_EMITTER_START), 1)
        self.assertEqual(self.dc.count(_SA_ROWS_START), 1)

    def test_a_missing_or_doubled_marker_is_refused(self):
        with self.assertRaises(ValueError):
            region_of(self.dc.replace(REGION_END, "", 1))
        with self.assertRaises(ValueError):
            region_of(self.dc + "\n" + REGION_BEGIN)

    def test_the_two_entry_points_are_defined_once(self):
        _b, region, _a = region_of(self.dc)
        self.assertEqual(len(re.findall(r"^void p3g0c_note_map\(const struct mb_info \*mbi\) \{", region, flags=re.M)), 1)
        self.assertEqual(len(re.findall(r"^void p3g0c_finish\(void\) \{", region, flags=re.M)), 1)

    @unittest.skipUnless(_GIT_OK, "SKIP NO-GIT: compares against the base commit")
    def test_diskcheck_beside_the_region_and_the_call_is_the_base(self):
        self.assertEqual(diskcheck_beside(self.dc), diskcheck_beside(_git_show("src/awigos/body/diskcheck.c")))

    @unittest.skipUnless(_GIT_OK, "SKIP NO-GIT: compares against the base commit")
    def test_plant_an_edit_beside_the_region_reds_the_comparison(self):
        tampered = self.dc.replace("int match = mem_eq(fresh, stored, 64);", "int match = 1;", 1)
        self.assertNotEqual(tampered, self.dc)
        self.assertNotEqual(diskcheck_beside(tampered), diskcheck_beside(_git_show("src/awigos/body/diskcheck.c")))

    @unittest.skipUnless(_GIT_OK, "SKIP NO-GIT: compares against the base commit")
    def test_kmain_carries_exactly_three_lines_and_is_otherwise_the_base(self):
        lines = kmain_p3g0c_lines(self.km)
        self.assertEqual(len(lines), 3, lines)
        self.assertEqual(kmain_beside(self.km), kmain_beside(_git_show("src/awigos/body/kmain.c")))
        self.assertIn("extern void p3g0c_note_map(const struct mb_info *mbi); extern void p3g0c_finish(void);", lines[0])
        self.assertRegex(self.km, r"    pmm_init\(mbi\);\n    p3g0c_note_map\(mbi\);")
        self.assertRegex(self.km, r"    p3g0c_finish\(\);[^\n]*\n    serial_puts\(\"BODY-HALT\\n\"\);")

    @unittest.skipUnless(_GIT_OK, "SKIP NO-GIT: compares against the base commit")
    def test_plant_a_fourth_kmain_line_or_an_edit_beside_them_reds(self):
        self.assertNotEqual(kmain_beside(self.km + "\n// extra\n"), kmain_beside(_git_show("src/awigos/body/kmain.c")))
        four = self.km.replace("    serial_puts(\"BODY-HALT\\n\");", "    p3g0c_finish();\n    serial_puts(\"BODY-HALT\\n\");", 1)
        self.assertNotEqual(len(kmain_p3g0c_lines(four)), 3)

    @unittest.skipUnless(_GIT_OK, "SKIP NO-GIT: compares against the base commit")
    def test_the_files_the_plan_forbids_are_the_base(self):
        for rel in FILES_THAT_MUST_NOT_MOVE:
            if rel == VMX_REL:                                       # C9-P3m1 RE-POINT: beside the presentation, vmx.c is the base
                self.assertEqual(vmx_beside_presentation(_read(os.path.join(ROOT, rel))), vmx_beside_presentation(_git_show(rel)), rel)
                continue
            if rel == "src/awigos/body/idt.c":                              # C9-P3m4b RE-POINT: beside the C9-P3m4b regions and marked lines, idt.c is the base
                self.assertEqual(beside_p3m4b(_read(os.path.join(ROOT, rel))), beside_p3m4b(_git_show(rel)), rel)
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

    @unittest.skipUnless(_GIT_OK, "SKIP NO-GIT: compares against the base commit")
    def test_the_vmx_cut_can_fail_and_is_needed(self):
        now, base = _read(os.path.join(ROOT, VMX_REL)), _git_show(VMX_REL)
        self.assertEqual(vmx_beside_presentation(now), vmx_beside_presentation(base))
        # AWIG-RENAME-BULK: the base is the rebase commit, which already holds the presentation, so now == base and the old "flip is real" line cannot
        # stand (old text: assertNotEqual(now, base, "the cut is the whole re-point: with it removed the comparison is red, the flip being real")).
        # The tooth that keeps the cut from being vacuous: the cut takes marked material out of the file as it stands.
        self.assertNotEqual(vmx_beside_presentation(now), now, "the cut is the whole re-point: it takes the marked presentation out of vmx.c")
        planted = now.replace("static void on_cpuid(struct lnx *L) {", "static void on_cpuid(struct lnx *L) {\n    (void)0;", 1)
        self.assertNotEqual(planted, now)
        self.assertNotEqual(vmx_beside_presentation(planted), vmx_beside_presentation(base))          # an edit beside the presentation reds it
        in_ip6b = now.replace("static void dvx_poll(struct lnx *L) {", "static void dvx_poll(struct lnx *L) {\n    (void)0;", 1)
        self.assertNotEqual(in_ip6b, now)
        self.assertNotEqual(vmx_beside_presentation(in_ip6b), vmx_beside_presentation(base))          # so does an edit inside the C9-IP6b span
        marked = now.replace("static void on_cpuid(struct lnx *L) {", "static void on_cpuid(struct lnx *L) {\n    (void)0;   /* a line with no mark */", 1)
        self.assertNotEqual(vmx_beside_presentation(marked), vmx_beside_presentation(base))            # an unmarked added line reds it

    def test_the_region_writes_no_device(self):
        _b, region, _a = region_of(self.dc)
        w = device_writes_in(region)
        self.assertEqual(w["outl_ports"], ["0xCF8"], "the one port written is the PCI address register")
        self.assertEqual(w["outl_count"], 1)
        self.assertEqual(w["other_writes"], [])
        self.assertEqual(w["map_device_calls"], 2)   # C9-P3g0g: pg_mmio_reach and the lab scenario's stand-in for the box; a THIRD call reds

    def test_plant_a_second_port_write_reds_the_device_check(self):
        _b, region, _a = region_of(self.dc)
        planted = region + '\n    __asm__ volatile("outb %0, %1" : : "a"((uint8_t)1), "Nd"((uint16_t)0x80));\n'
        self.assertEqual(device_writes_in(planted)["other_writes"], ["outb"])
        stored = region + '\n    *(volatile uint32_t *)(m->va + 0x34) = 0;\n'
        self.assertEqual(device_writes_in(stored)["other_writes"], ["volatile-store"])   # C9-P3g0g: a store through a volatile pointer reds the check
        third = region + '\n    (void)vmm_map_device(0x100000000ull, 0x1000ull, DEV_UC);\n'
        self.assertEqual(device_writes_in(third)["map_device_calls"], 3)   # C9-P3g0g: a third call is counted, so the exact-2 assertion above reds it

    def test_the_row_kinds_are_the_documented_set(self):
        _b, region, _a = region_of(self.dc)
        self.assertEqual(row_kinds_in(region), tuple(sorted(ROW_KINDS)))

    def test_no_row_field_repeats_a_key_the_row_head_writes(self):
        # the first draft wrote `device` twice in the pci-fn row (the head's kind name, then the product id); a parser keeps
        # the last, so the row read as a device named by its product id. The head writes kind, device and present.
        _b, region, _a = region_of(self.dc)
        keys = re.findall(r'pg_k[sdx]w?\(&\w+, "([a-z0-9_]+)"', region) + re.findall(r'pg_key\(&\w+, "([a-z0-9_]+)"\)', region)
        self.assertEqual([k for k in keys if k in ("kind", "device", "present", "payload")], [])

    def test_plant_a_repeated_key_is_refused_by_the_row_reader(self):
        row = 'DEVICE-DISCOVERY: {"payload":{"kind":"device-discovery","device":"pci-fn","device":"0x100e"}} [record=none]'
        with self.assertRaises(ValueError):
            scan_rows(row)

    def test_the_row_builder_refuses_past_its_bound(self):
        _b, region, _a = region_of(self.dc)
        self.assertIn("struct pgb { uint8_t buf[256]; uint32_t pos; int over; };", region)
        self.assertIn("if (b->pos >= 256u) { b->over = 1; return; }", region)

    def test_the_diskless_scan_is_one_macro_with_one_line_to_strike(self):
        _b, region, _a = region_of(self.dc)
        self.assertEqual(len(re.findall(r"^#define P3G0C_PEN_SCAN 1\b", region, flags=re.M)), 1)
        self.assertIn("#ifndef P3G0C_PEN_SCAN", region)
        self.assertIn("#if P3G0C_PEN_SCAN", region)

    def test_the_summary_bounds_are_in_the_source(self):
        _b, region, _a = region_of(self.dc)
        self.assertIn("#define PG_SUMLINES 24", region)
        self.assertIn("#define PG_SUMCOLS  150", region)

    def test_the_two_plants_exist_in_the_source(self):
        _b, region, _a = region_of(self.dc)
        self.assertIn("#ifndef PLANT_P3G0C_BUS0_ONLY", region)
        self.assertIn("#ifdef PLANT_P3G0C_DMAR_PHANTOM", region)


# ============================================================================================
# HOST: THE CHECKERS ON THE FILED CELLS (and the controls that can fail)
# ============================================================================================
def _cell(name):
    p = os.path.join(CELLS, name)
    return _read(p) if os.path.exists(p) else None


def _need(tc, *names):
    got = [_cell(n) for n in names]
    if any(g is None for g in got):
        tc.skipTest("SKIP NO-CELLS: %s not filed in %s" % (", ".join(n for n, g in zip(names, got) if g is None), CELLS))
    return got


class TestFiledCells(unittest.TestCase):
    def test_the_table_list_per_cell_and_the_translation_unit_on_exactly_one(self):
        d0, q35, q35i = _need(self, "serial-pen-d0.txt", "serial-pen-q35.txt", "serial-pen-q35i.txt")
        fd, fq, fi = (common_checks(self, s) for s in (d0, q35, q35i))
        self.assertEqual((len(fd["tables"]), len(fq["tables"]), len(fi["tables"])), (5, 6, 7))
        self.assertEqual((fd["dmar"], fq["dmar"], fi["dmar"]), (False, False, True))
        self.assertTrue(all(dmar_consistent(s) for s in (d0, q35, q35i)))
        unit = [d for d, _ in fi["rows"] if d["device"] == "fw-dmar-unit"]
        self.assertEqual(len(unit), 1)
        self.assertEqual(unit[0]["regbase"], "0xfed90000")

    def test_the_walk_equals_the_emulators_own_listing_on_every_cell(self):
        for cell in ("d0", "q35", "q35i", "br"):
            s, m = _need(self, "serial-pen-%s.txt" % cell, "infopci-pen-%s.txt" % cell)
            self.assertTrue(walk_equals_monitor(s, m), cell)
        br, brm = _cell("serial-pen-br.txt"), _cell("infopci-pen-br.txt")
        self.assertEqual(len(facts(br)["fns"]), 9)

    def test_control_a_bus0_only_walk_misses_a_function(self):
        plant, mon = _need(self, "serial-plant-bus0.txt", "infopci-plant-bus0.txt")
        self.assertFalse(walk_equals_monitor(plant, mon), "the comparison can fail")
        self.assertEqual(len(info_pci(mon)) - len(facts(plant)["fns"]), 1)

    def test_control_a_phantom_unit_disagrees_with_the_table_list(self):
        honest, plant = _need(self, "serial-pen-q35.txt", "serial-plant-dmar.txt")
        self.assertTrue(dmar_consistent(honest))
        self.assertFalse(dmar_consistent(plant), "the summary names a unit the tables do not")

    def test_the_two_gib_boot_records_reached_no_with_an_address(self):
        s, = _need(self, "serial-pen-m2048.txt")
        f = common_checks(self, s)
        self.assertEqual(f["tables"], [])
        self.assertEqual(f["root"]["reached"], "no")
        self.assertGreaterEqual(len(f["ranges_unreached"]), 1)
        for r in f["ranges_unreached"]:
            self.assertRegex(r["base"], r"^0x[0-9a-f]+$")
        self.assertTrue(any(ln.startswith(SUMMARY_PREFIX + "reached=no range type=") for ln in summary_block(s)))

    def test_the_pen_branch_summary_is_the_last_text_before_the_halt(self):
        for cell in ("d0", "q35i", "br", "m2048"):
            s, = _need(self, "serial-pen-%s.txt" % cell)
            self.assertTrue(summary_is_last(s)[0], cell)
            self.assertIn("mode=print", summary_block(s)[0])

    def test_control_the_summary_check_reds_a_line_after_it_and_a_wide_line(self):
        s, = _need(self, "serial-pen-d0.txt")
        self.assertFalse(summary_is_last(s.replace("BODY-HALT", "XX\nBODY-HALT"))[0])
        self.assertFalse(summary_is_last(s.replace(SUMMARY_PREFIX + "end", SUMMARY_PREFIX + "end " + "x" * 160))[0])
        lines = s.splitlines()
        k = max(i for i, ln in enumerate(lines) if ln.startswith(SUMMARY_PREFIX))
        too_many = lines[:k] + [SUMMARY_PREFIX + "pad"] * 25 + lines[k:]
        self.assertFalse(summary_is_last("\n".join(too_many))[0])

    def test_the_struck_macro_prints_no_scan_at_all(self):
        s, = _need(self, "serial-pen-struck.txt")
        self.assertNotIn("P3G0C", s)
        self.assertEqual(scan_rows(s), [])
        lines = [ln for ln in s.splitlines() if ln.strip()]
        self.assertEqual(lines[-1].strip(), "BODY-HALT")
        self.assertTrue(lines[-2].startswith("ROWS-COUNT:"))

    def test_the_record_cells_read_back_equal_to_the_serial(self):
        # the record cells are the machines whose legacy IDE bus the body's disk driver reads: the default (pc) machine, the
        # bridge cell and the 2 GiB cell. A q35 machine has no legacy IDE bus, so the body mounts no record there and refuses a
        # handed pair; the translation unit's rows therefore ride the record only by the same code the pen cells print.
        for cell in ("d0", "br", "m2048"):
            s, rec = _need(self, "serial-rec-%s.txt" % cell, "record-rec-%s.json" % cell)
            f = common_checks(self, s)
            self.assertIn("mode=record", summary_block(s)[0])
            on_disk_dicts = ondisk_rows(json.loads(rec))
            serial_dicts = [d for d, _ in f["rows"]]
            self.assertEqual(on_disk_dicts, serial_dicts, cell)
            self.assertIn("DEVICE-DISCOVERY-COUNT: 0x00000003", s, "the three base rows are counted as before")
            self.assertEqual(len(f["rows"]) > 10, True)

    def test_control_a_record_row_that_differs_from_the_serial_is_seen(self):
        s, rec = _need(self, "serial-rec-d0.txt", "record-rec-d0.json")
        j = json.loads(rec)
        for r in j["rows"]:
            if re.search(r'"device":\s*"fw-table"', r["payload"]):
                r["payload"] = re.sub(r'("sig":\s*")', r"\1Z", r["payload"], count=1)
                break
        ondisk = ondisk_rows(j)
        self.assertNotEqual(ondisk, [d for d, _ in facts(s)["rows"]])


# ============================================================================================
# HOST: THE TWO EXPECTATION HUNKS OF F3d (RE-MINT 3), each with its plant run on the real function
# ============================================================================================
def _scan_names():
    """the scan's own row-name space as the two hunks read it: fw-*, pci-* and owed (every kind the source writes is in it)."""
    return tuple(ROW_KINDS)


class TestF3dHunks(unittest.TestCase):
    ROW = 'DEVICE-DISCOVERY: {"payload":{"kind":"device-discovery","device":"%s","present":true}} [readback=ok]\n'

    def test_every_kind_the_scan_writes_is_in_the_exempt_name_space(self):
        for k in ROW_KINDS:
            self.assertTrue(k.startswith(("fw-", "pci-")) or k == "owed", k)

    # (1) tests/test_c7_p7b_device_drivers.py _device_rows
    def test_hunk1_the_three_device_set_keeps_its_power(self):
        import test_c7_p7b_device_drivers as p7b
        base = "".join(self.ROW % d for d in ("block", "network", "clock"))
        scan = "".join(self.ROW % d for d in ("fw-madt", "pci-fn", "pci-xhci-caps", "owed", "fw-dmar-rmrr"))
        self.assertEqual(set(p7b._device_rows(base)), {"block", "network", "clock"})
        self.assertEqual(set(p7b._device_rows(base + scan)), {"block", "network", "clock"}, "the scan's names are exempt")
        self.assertEqual(set(p7b._device_rows(base + self.ROW % "gpu")), {"block", "network", "clock", "gpu"}, "PLANT: a name outside the space reds")
        for d in ("fwx", "pcie-fn", "owedx", "firmware"):
            self.assertIn(d, p7b._device_rows(base + self.ROW % d), d)

    def test_hunk1_on_a_filed_green_serial(self):
        import test_c7_p7b_device_drivers as p7b
        s, = _need(self, "serial-rec-d0.txt")
        self.assertEqual(set(p7b._device_rows(s)), {"block", "network", "clock"})
        self.assertTrue(p7b._traces_to_probes(s) in (True, False))   # it runs; the faithful-boot verdict is the guest test's

    # (2) tests/test_c7_maint_lost_row_follow_on.py busy_probe_stated
    def _busy(self, extra):
        s = ("DISK: BUSY (present, still busy past the 10 s bound; the record acts are skipped)\n"
             "ATA: EXPIRED op=probe wait=pre lba=0x00000000 status=0x000000c0 waited=0x0000000bs bound=0x0000000as -- x\n"
             "BODY-HALT\n" + extra)
        return {"com1": s, "rec": {"rows": [], "beyond": []}, "wall": 20.0}

    def test_hunk2_the_busy_check_keeps_its_power(self):
        import test_c7_maint_lost_row_follow_on as lrf
        self.assertTrue(lrf.busy_probe_stated(self._busy(""), 10))
        scan = "".join(self.ROW % d for d in ("fw-map", "pci-walk", "owed")).replace(" [readback=ok]", " [record=none]")
        self.assertTrue(lrf.busy_probe_stated(self._busy(scan + "P3G0C-SUMMARY: end lines=1 dropped=0\n"), 10), "the scan's lines are exempt")
        for d in ("block", "network", "clock"):
            self.assertFalse(lrf.busy_probe_stated(self._busy(self.ROW % d), 10), "PLANT: a %s row reds" % d)
        self.assertFalse(lrf.busy_probe_stated(self._busy("DEVICE-DISCOVERY-COUNT: 0x00000003\n"), 10), "PLANT: the COUNT line reds")
        self.assertFalse(lrf.busy_probe_stated(self._busy("DEVICE-DISCOVERY-ACTS: PASS\n"), 10), "PLANT: the ACTS line reds")
        self.assertFalse(lrf.busy_probe_stated(self._busy("DEVICE-DISCOVERY: [append-FAIL]\n"), 10), "PLANT: the append-FAIL line reds")
        self.assertFalse(lrf.busy_probe_stated(self._busy(self.ROW % "gpu"), 10), "PLANT: a name outside the space reds")
        # a harness line (first two bytes `# `) naming those rows does not red it
        harness = "".join("# " + (self.ROW % d) for d in ("block", "network", "clock")) + "# DEVICE-DISCOVERY-COUNT: 0x00000003\n"
        self.assertTrue(lrf.busy_probe_stated(self._busy(harness), 10))


# ============================================================================================
# GUEST: FRESH BOOTS (the P2a and O01B helpers hold the guest lock and their own pidfile)
# ============================================================================================
def _guest_ok():
    if os.environ.get("AWIGOS_GUEST_BLOCKED"):
        return False
    import test_c9_p2a_machine_shapes as p2a
    return p2a._guest_reachable()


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

    def _stick(self, tag, fault=""):
        """probe.img for the tree, built with `fault` (a -D flag) or clean, in the P2a helpers' own scratch."""
        p2a = self.p2a
        if not fault:
            return p2a._probe_img()
        key = ("stick", fault)
        if key in self.cache:
            return self.cache[key]
        p2a._build()   # seeds the guest scratch ONCE (a second seed would wipe the images already built there)
        wd = p2a._WD
        out = "%s/out-%s" % (wd, tag)
        r = p2a._ssh("cd %s/clean/src/awigos && LEDGER=1 bash body/build.sh body %s %s > %s.log 2>&1" % (wd, out, fault, out), timeout=600)
        self.assertEqual(r.returncode, 0, "guest build with %s failed" % fault)
        tree = p2a._probe_tree()
        seg = "%s/probeseg-%s.img" % (wd, tag)
        r = p2a._ssh("cd %s/clean && PYTHONPATH=src python3 tools/probe/mkseg.py %s %s/core.img %s/sealed.img %s" % (wd, seg, out, out, tree), timeout=120)
        self.assertEqual(r.returncode, 0, r.stderr.decode(errors="replace"))
        p2a._ssh("cp %s %s/probetree.img && cp %s %s/probeseg.img" % (tree, out, seg, out), timeout=60, check=True)
        probe = "%s/probe-%s.img" % (wd, tag)
        r = p2a._ssh("bash %s/clean/tools/probe/mkprobe.sh %s %s/mkprobe-work-%s %s" % (wd, out, wd, tag, probe), timeout=300)
        self.assertEqual(r.returncode, 0, r.stdout.decode(errors="replace"))
        self.cache[key] = probe
        return probe

    def _boot(self, tag, variant, fault=""):
        key = (tag, variant, fault)
        if key in self.cache:
            return self.cache[key]
        p2a = self.p2a
        probe = self._stick(tag, fault)
        sec = p2a._second_disk()
        mem = "-m 2048" if variant == "m2048" else "-m 256"
        mach = "-machine q35" if variant in ("q35", "q35i") else ""
        extra = {"q35i": "-device intel-iommu",
                 "br": "-device pci-bridge,id=br1,chassis_nr=1 -device qemu-xhci,id=xhci2,bus=br1,addr=1"}.get(variant, "")
        tail = ("%s %s -cpu qemu64 -rtc base=utc -drive if=none,id=stick,format=raw,file=%s,readonly=on -device qemu-xhci "
                "-device usb-storage,drive=stick,bootindex=0 -drive file=%s,format=raw,if=ide,index=2 "
                "-bios /usr/share/ovmf/OVMF.fd %s" % (mach, mem, probe, sec, extra))
        mon = "%s/mon-%s.sock" % (p2a._WD, tag)
        pidfile, ser = p2a._run_boot_background(tail, tag, mon, wait_s=100)
        try:
            hit = p2a._wait_for_marker(ser, "BODY-HALT", budget_s=100, step_s=2)
            pci = ""
            if hit:
                time.sleep(1)
                pci = p2a._monitor_send(mon, "info pci", settle_s=1.5).replace("\\r\\n", "\n").replace("\\n", "\n")
            text = p2a._ssh("cat %s 2>/dev/null; true" % ser, timeout=60).stdout.decode(errors="replace").replace("\r", "")
        finally:
            p2a._kill_pidfile(pidfile)
        self.assertTrue(hit, "the boot reached BODY-HALT inside its ceiling")
        self.cache[key] = (text, pci)
        return self.cache[key]

    def test_pen_default_cell(self):
        s, m = self._boot("g-d0", "d0")
        f = common_checks(self, s)
        self.assertEqual((len(f["tables"]), f["dmar"]), (5, False))
        self.assertTrue(walk_equals_monitor(s, m))
        self.assertIn("mode=print", summary_block(s)[0])

    def test_pen_q35_with_and_without_the_translation_unit(self):
        s, _ = self._boot("g-q35", "q35")
        si, _ = self._boot("g-q35i", "q35i")
        self.assertEqual((len(facts(s)["tables"]), facts(s)["dmar"]), (6, False))
        self.assertEqual((len(facts(si)["tables"]), facts(si)["dmar"]), (7, True))
        common_checks(self, s)
        common_checks(self, si)

    def test_pen_bridge_cell_walk_equals_the_monitor_and_the_bus0_plant_misses_one(self):
        s, m = self._boot("g-br", "br")
        common_checks(self, s)
        self.assertTrue(walk_equals_monitor(s, m))
        ps, pm = self._boot("g-br-bus0", "br", fault="PLANT_P3G0C_BUS0_ONLY")
        self.assertFalse(walk_equals_monitor(ps, pm))

    def test_pen_two_gib_cell_records_reached_no_with_an_address(self):
        s, _ = self._boot("g-m2048", "m2048")
        f = common_checks(self, s)
        self.assertEqual(f["root"]["reached"], "no")
        self.assertGreaterEqual(len(f["ranges_unreached"]), 1)

    def test_phantom_unit_plant_disagrees_and_the_struck_macro_prints_nothing(self):
        ps, _ = self._boot("g-q35-phantom", "q35", fault="PLANT_P3G0C_DMAR_PHANTOM")
        self.assertFalse(dmar_consistent(ps))
        ss, _ = self._boot("g-d0-struck", "d0", fault="P3G0C_PEN_SCAN=0")
        self.assertNotIn("P3G0C", ss)

    def test_record_cell_rows_read_back_equal_to_the_serial(self):
        import test_o01b as o
        old_wd, old_q = o._WD, o._QEMU
        try:
            out = o._build("src")
            img = o._mkdisk("p3g0c")
            b = o._boot(out, img, o._PAIR, "p3g0c-rec", o._FULL, 100)
            s = b["serial"]
            f = common_checks(self, s)
            self.assertIn("mode=record", summary_block(s)[0])
            rec = o._record(img)
            ondisk = ondisk_rows(rec)
            self.assertEqual(ondisk, [d for d, _ in f["rows"]])
        finally:
            o._WD, o._QEMU = old_wd, old_q
            o._ssh(o._bbg.remove_own(o._WD), timeout=120)


if __name__ == "__main__":
    unittest.main()
