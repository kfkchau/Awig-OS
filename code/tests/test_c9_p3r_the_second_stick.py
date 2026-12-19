# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: test · OS-architecture vocabulary (a boot-stick image
# made from one commit by the one command, carried to the host, and booted in the pinned lab guest's nested emulator under
# a set of emulated machine shapes: the end-of-boot block the screen shows, including the message-capability, translation-unit
# and USB legacy-support rows the scan has gained since the first stick of this family, checked against the emulator's own reads,
# then the declared 40-cell machine-shape matrix of C9-P2a). Builds nothing of its own: the image is an input. It opens no
# block device and runs no writer. NON-GOAL: no offensive capability. Validate by building and reading. Full declaration: SCOPE-STATEMENT.md.
"""C9-P3r acceptance — THE SECOND STICK IS MADE FROM THIS TREE AND ITS NEW ROWS ARE CHECKED ON THE SCREEN OF THAT VERY IMAGE
(planning/exec/C9-P3r-THE-SECOND-STICK-IS-MADE-FROM-THIS-TREE-AND-ITS-NEW-ROWS-ARE-CHECKED-ON-THE-SCREEN-OF-THAT-VERY-IMAGE.md,
sha256 b85de823b647d574783e3188b5b49dd2e48e5306945ce5d30361f7be9f5ff3f0).

The image under test is a FILE made by tools/probe/make-stick.sh at one pinned commit and kept OUTSIDE the repository; its sha256
is filed in the evidence folder (IMAGE-SHA256.txt). Nothing here rebuilds it: this module carries the host's copy into the lab guest
(checking the sha256 on both sides), boots THAT file, and checks what the boots print.

THE METHOD IS C9-P3n's, EXTENDED. tests/test_c9_p3n_the_stick_matrix.py cannot be re-run on a second image (its guest classes skip
unless the image booted equals the sha256 filed in P3n's own folder, and P3n is never edited), so this module IMPORTS the P3n helpers
that take every path as an argument and COPIES, with a mark, the ones that read P3n's own module globals. The rows this image adds
are checked by the checkers their own units wrote, imported unchanged: check_msi_cell (C9-P3g0f), check_cell (C9-P3g0g; it reads the
emulator's monitor reads of the translation unit's registers and of each xHCI's BAR0, captured by C9-P3g0g's _mmio_capture).

CLASSES
  TestSourceShape        host: this module opens no block device and runs no writer; the files the plan forbids are byte-equal between
                         the dispatch base and this unit's landing commit; the P2a space it walks is the 40-cell space P2a filed.
  TestFiledScreenCells   host: the five screen cells FILED in the evidence folder: the image booted is the image made (sha256 in each
                         cell's header); the xHCI, NVMe and storage rows and the message-capability, translation-unit and legacy-support
                         rows and summary lines equal the emulator's own `info pci`, its own configuration read and its own register
                         reads; the summary block is the last thing before BODY-HALT, within 24 lines and 150 columns. Plants red each.
  TestFiledMatrix        host: the 40-cell table FILED here: complete (P2a's own count check), the same declared space as P2a's, compared
                         cell by cell with C9-P3n's TABLE.tsv and with C9-P2a's, no regression.
  TestGuestScreenCells   guest (opt-in: P3R_IMAGE names the image): fresh boots of the five screen cells; writes the cells folder.
  TestGuestMatrix        guest (opt-in): fresh boots of every RUN cell of C9-P2a's CELLS on the image; writes CELLS.tsv, TABLE.tsv.
The guest classes skip unless AWIGOS_GUEST_BLOCKED is unset, the guest answers, both host locks are held and P3R_IMAGE names a file whose
sha256 equals the filed one, so a sweep that runs this module never starts a boot. Boots go through the P2a helpers (which hold the guest
lock and their own pidfile, tests/body_boot_guard.py); this module names no emulator binary of its own.

Usage (host checks): python3 tools/test/run.py tests/test_c9_p3r_the_second_stick.py
Usage (guest, both locks, sweep first):
  flock /tmp/awigos-sweep.lock flock /tmp/awigos-body-boot.lock env -u AWIGOS_GUEST_BLOCKED P3R_IMAGE=<image> PYTHONPATH=src:tests \\
      python3 -m unittest tests.test_c9_p3r_the_second_stick.TestGuestScreenCells tests.test_c9_p3r_the_second_stick.TestGuestMatrix -v
"""
import atexit
import contextlib
import csv
import os
import re
import subprocess
import sys
import tempfile
import time
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, os.pardir))
if HERE not in sys.path:
    sys.path.append(HERE)
import body_boot_guard as bbg  # noqa: E402
import evidence_out  # noqa: E402  -- C9-MAINT-66: where a run's own files go (tests/evidence_out.py)
import test_c9_p2a_machine_shapes as p2a  # noqa: E402  -- imported, never edited (plan s5)
import test_c9_p3g0c_the_real_machines_own_answers as g0c  # noqa: E402
import test_c9_p3g0d_the_real_machines_disk_answers as g0d  # noqa: E402
import test_c9_p3g0e_the_real_machines_other_storage_answers as g0e  # noqa: E402
import test_c9_p3g0f_the_real_machines_msi_registers as g0f  # noqa: E402
import test_c9_p3g0g_the_real_machines_dmar_and_usb_legacy_status as g0g  # noqa: E402
import test_c9_p3n_the_stick_matrix as p3n  # noqa: E402  -- imported, never edited (plan s5)

UNIT_NAME = "C9-P3r-THE-SECOND-STICK-IS-MADE-FROM-THIS-TREE-AND-ITS-NEW-ROWS-ARE-CHECKED-ON-THE-SCREEN-OF-THAT-VERY-IMAGE"
EVID_NAME = UNIT_NAME
EVID = os.path.join(ROOT, "planning", "evidence", EVID_NAME)     # this unit's FILED evidence folder: a read-only input (the image receipt, the filed tables)
# Where the guest classes WRITE the cells and tables of a run (C9-MAINT-66). Default: a fresh scratch folder named for this unit
# (tests/evidence_out.py out_dir; $AWIGOS_EVIDENCE_OUT/<unit> when that variable is set), so a run never rewrites the filed evidence it is
# judged by. A reviewer who wants the files in a folder of their own sets P3R_OUT_DIR, which still wins. The host classes READ a file of
# this module's through _in(): this run's copy under OUT if the run wrote one, else the filed copy (a host-only run writes nothing).
OUT = os.environ.get("P3R_OUT_DIR") or evidence_out.out_dir(UNIT_NAME)
CELLS_DIR = os.path.join(OUT, "cells")
SERIALS_DIR = os.path.join(OUT, "serials")
CELLS_TSV = os.path.join(OUT, "CELLS.tsv")
TABLE_TSV = os.path.join(OUT, "TABLE.tsv")
IMAGE_FILE = os.path.join(EVID, "IMAGE-SHA256.txt")     # the filed image receipt; always the evidence folder's
P2A_EVID = p2a.EVID                       # read only: C9-P2a's closed evidence folder
P2A_TABLE = os.path.join(P2A_EVID, "TABLE.tsv")
P2A_CELLS = os.path.join(P2A_EVID, "CELLS.tsv")
P3N_EVID = p3n.EVID                       # read only: C9-P3n's closed evidence folder (the previous image's table)
P3N_TABLE = os.path.join(P3N_EVID, "TABLE.tsv")


def _rmdir_if_empty(path):
    try:
        os.rmdir(path)
    except OSError:
        pass            # not empty (a guest run's files are there; the guest proof reads them) or already gone


if not os.environ.get("P3R_OUT_DIR") and not os.environ.get(evidence_out.ENV):
    atexit.register(_rmdir_if_empty, OUT)       # out_dir made OUT fresh at import: a host run that wrote nothing leaves no empty folder behind


def _in(name):
    """the path of a file the guest classes of this module write, for READING: this run's copy under OUT if there is one, else the filed copy"""
    return evidence_out.resolve(OUT, EVID, name)


PLAN_SHA256 = "b85de823b647d574783e3188b5b49dd2e48e5306945ce5d30361f7be9f5ff3f0"
# `git rev-parse HEAD` printed before the first edit, equal to the commit the dispatch pinned and the image was cut at.
BASE_COMMIT = "54b159703787efc506f75e7b4848c2b978554b5c"
PINNED_KERNEL = p3n.PINNED_KERNEL
FLOOR_MIB = p3n.FLOOR_MIB                # the host's MemAvailable floor before every boot (1.5 GiB)
SCREEN_CELLS = p3n.SCREEN_CELLS          # default+IDE, q35+translation unit+AHCI, q35+USB+NVMe, bridge+NVMe, three NVMe
EXPECTED_COUNTS = p3n.EXPECTED_P2A_COUNTS   # 34 PASS, 4 REFUSED by rule, 1 NAMED-EMULATOR, 1 NAMED-LAB

_WD = "<HOME>/p3r-scratch"         # this unit's OWN guest scratch folder (never P2a's, P3n's or P1k's)


def _read(path):
    with open(path, encoding="utf-8") as f:
        return f.read()


def filed_image():
    """{"image","commit","size","sha256","segment-sha256"} from IMAGE-SHA256.txt, or None when not filed."""
    if not os.path.exists(IMAGE_FILE):
        return None
    out = {}
    for ln in _read(IMAGE_FILE).splitlines():
        if ln and " " in ln and not ln.startswith("#"):
            k, v = ln.split(" ", 1)
            out[k] = v.strip()
    return out


# ============================================================================================
# THE CHECKS OF ONE BOOT: the P3n three families plus the three families this image adds
# ============================================================================================
def new_row_problems(serial, cfgs, mmio_text):
    """The rows this image adds, against the emulator's own reads: `pci-msi` rows and `msi` lines (C9-P3g0f's check_msi_cell, against the
    configuration dumps), `fw-dmar-status` / `fw-dmar-gsts` / `pci-xhci-legsup` rows and the `dmar` and `legsup` lines (C9-P3g0g's check_cell,
    against the monitor's register reads). Empty means they equal those reads."""
    return g0f.check_msi_cell(serial, cfgs) + g0g.check_cell(serial, mmio_text)


def cell_problems(serial, infopci, cfgs, mmio_text):
    """every problem of one boot: the P3n families (xHCI, NVMe, other storage) and the new rows"""
    return p3n.all_problems(serial, infopci, cfgs) + new_row_problems(serial, cfgs, mmio_text)


def mutate_json_row(serial, device, field, new, **match):
    """a copy of `serial` in which the named field of every `device` row whose other fields equal MATCH (strings) holds `new` (a plant)."""
    out, hit = [], 0
    for ln in serial.split("\n"):
        if ('"device":"%s"' % device) in ln and all(('"%s":"%s"' % (k, v)) in ln or ('"%s":%s' % (k, v)) in ln for k, v in match.items()):
            ln, k = re.subn(r'("%s":")[^"]*(")' % re.escape(field), r"\g<1>%s\g<2>" % new, ln)
            hit += k
        out.append(ln)
    if not hit:
        raise ValueError("no %s row matching %r with a %s field" % (device, match, field))
    return "\n".join(out)


def drop_rows(serial, device):
    """a copy of `serial` without any row of `device` (the body printed none: a plant)"""
    return "\n".join(ln for ln in serial.split("\n") if ('"device":"%s"' % device) not in ln)


def _flip_last_digit(hexstr):
    """one digit off: the last hex digit of `0x00ff` changed (0x00fe), never the same string"""
    d = hexstr[-1]
    return hexstr[:-1] + ("0" if d != "0" else "1")


# ============================================================================================
# HOST: THE SOURCE
# ============================================================================================
def _git_diff_quiet(base, *paths, to=None):
    # to=None compares base to the working tree; to=<commit> compares two fixed commits
    r = subprocess.run(["git", "-C", ROOT, "diff", "--quiet", base] + ([to] if to else []) + ["--"] + list(paths),
                       capture_output=True, timeout=120)
    return r.returncode == 0


def _git_ok(rev):
    r = subprocess.run(["git", "-C", ROOT, "cat-file", "-e", rev + "^{commit}"], capture_output=True, timeout=60)
    return r.returncode == 0


def landing_commit():
    """The commit where this unit landed: the first commit holding this module (`git log --diff-filter=A`), or None before it is committed.
    'The unit touched none of the pinned paths' is a fact about the pair (BASE_COMMIT, landing), both fixed; it is never a claim about the
    working tree or HEAD (C9-MAINT-38, rule 27)."""
    r = subprocess.run(["git", "-C", ROOT, "log", "--diff-filter=A", "--format=%H", "--", "tests/test_c9_p3r_the_second_stick.py"],
                       capture_output=True, timeout=120)
    shas = r.stdout.decode().split()
    return shas[-1] if (r.returncode == 0 and shas) else None


class TestSourceShape(unittest.TestCase):
    def test_the_plan_file_is_the_plan_this_module_answers(self):
        plan = os.path.join(ROOT, "planning", "exec", EVID_NAME + ".md")
        self.assertTrue(os.path.exists(plan))
        self.assertEqual(p3n._sha256_file(plan), PLAN_SHA256)

    def test_this_module_opens_no_block_device_and_runs_no_writer(self):
        self.assertEqual(p3n.block_device_or_writer_uses(_read(__file__)), [])

    def test_control_the_scan_reds_a_planted_device_open_and_a_planted_writer_run(self):
        # PLANT: each form the plan's stop (e) forbids, written whole, must be found; near-misses are spared
        dev, writer = "/dev" + "/", "tools/probe/write-" + "stick.sh"      # assembled here so this module's own scan does not find its plants
        for planted in ('open("' + dev + 'sdb", "wb")', 'subprocess.run(["dd", "of=' + dev + 'nvme0n1"])',
                        'subprocess.run(["bash", "' + writer + '", img, d])', "os.system('./" + writer + " x y')"):
            self.assertEqual(len(p3n.block_device_or_writer_uses('"""d"""\n' + planted + "\n")), 1, planted)
        for spared in ("# " + writer + " is never run", "x = '" + dev + "null'", "x = '/devices'"):
            self.assertEqual(p3n.block_device_or_writer_uses('"""d"""\n' + spared + "\n"), [], spared)

    def test_the_files_the_plan_forbids_are_the_dispatch_base_at_the_landing_commit(self):
        land = landing_commit()
        if not (_git_ok(BASE_COMMIT) and land and _git_ok(land)):
            self.skipTest("SKIP NO-GIT: base commit %s or this unit's landing commit (%s) not present" % (BASE_COMMIT, land))
        for rel in ("src", "tools", "planning/contracts", "tests/test_c9_p2a_machine_shapes.py", "tests/body_boot_guard.py",
                    "tests/test_c9_p3g0c_the_real_machines_own_answers.py", "tests/test_c9_p3g0d_the_real_machines_disk_answers.py",
                    "tests/test_c9_p3g0e_the_real_machines_other_storage_answers.py", "tests/test_c9_p3g0f_the_real_machines_msi_registers.py",
                    "tests/test_c9_p3g0g_the_real_machines_dmar_and_usb_legacy_status.py", "tests/test_c9_p3n_the_stick_matrix.py",
                    "tests/test_c7_maint_body_boot_guard.py", "planning/evidence/C9-P2a-THE-MACHINE-SHAPE-MATRIX"):
            self.assertTrue(_git_diff_quiet(BASE_COMMIT, rel, to=land),
                            rel + " moved between the dispatch base " + BASE_COMMIT + " and the landing commit " + land)

    def test_control_the_base_check_reds_a_path_that_did_move(self):
        if not (_git_ok(BASE_COMMIT) and _git_ok("c6749272a927318a748bfcc190012fb5eb45901e")):
            self.skipTest("SKIP NO-GIT")
        # PLANT: diskcheck.c was edited between the P3g0e base and the dispatch base, so the same check reds it there. Both commits are OLD
        # (flat folder layout): AWIG-RENAME-BULK keeps the flat spelling of the path for a diff between two old commits.
        self.assertFalse(_git_diff_quiet("c6749272a927318a748bfcc190012fb5eb45901e", "src/body/diskcheck.c", to=BASE_COMMIT))

    def test_the_space_walked_is_p2as_declared_40_cells_and_the_baselines_are_the_filed_tables(self):
        self.assertEqual(len(p2a.CELLS), 40)
        self.assertEqual(p3n.state_counts(p3n._rows(P2A_TABLE)), EXPECTED_COUNTS)
        self.assertEqual(p3n.state_counts(p3n._rows(P3N_TABLE)), EXPECTED_COUNTS)
        self.assertEqual(len(p2a.FRESH_BOOT_CELLS), 26)
        self.assertEqual(sorted(r["id"] for r in p3n._rows(P3N_TABLE)), sorted(p2a.CELL_BY_ID))

    def test_the_module_boots_only_through_the_p2a_helpers_and_names_no_emulator_binary(self):
        src = _read(__file__)
        self.assertNotIn("qemu" + "-system", src)
        self.assertIn("import body_boot_guard", src)

    def test_the_new_rows_are_checked_by_the_checkers_of_their_own_units_not_by_copies(self):
        src = _read(__file__)
        self.assertIn("g0f.check_msi_cell(", src)
        self.assertIn("g0g.check_cell(", src)
        self.assertNotIn("def " + "check_msi_cell", src)   # assembled so this line does not find itself
        self.assertNotIn("def " + "check_cell", src)


# ============================================================================================
# HOST: THE FILED SCREEN CELLS (A3) AND THE CONTROLS THAT CAN FAIL
# ============================================================================================
def _cell(name):
    p = _in(os.path.join("cells", name))
    return _read(p) if os.path.exists(p) else None


def _cells_dir(stem):
    """the cells folder to READ for one cell: this run's if the run wrote that cell's serial there, else the filed one"""
    return CELLS_DIR if os.path.exists(os.path.join(CELLS_DIR, "serial-%s.txt" % stem)) else os.path.join(EVID, "cells")


def _cellset(tc, shape):
    """(serial, info pci, {bdf: configuration dump}, monitor register reads) of one filed screen cell, or skip when not filed"""
    stem = "pen-" + shape
    s, i, m = _cell("serial-%s.txt" % stem), _cell("infopci-%s.txt" % stem), _cell("mmio-%s.txt" % stem)
    if s is None or i is None or m is None:
        tc.skipTest("SKIP NO-CELLS: %s not filed in %s" % (stem, os.path.join(EVID, "cells")))
    return s, i, g0e._cfgs(stem, _cells_dir(stem)), m


class TestFiledScreenCells(unittest.TestCase):
    def test_the_five_cells_are_filed_and_each_booted_the_image_that_was_made(self):
        img = filed_image()
        if img is None:
            self.skipTest("SKIP NO-IMAGE-FILE: IMAGE-SHA256.txt not filed")
        for shape in SCREEN_CELLS:
            s, _i, _c, _m = _cellset(self, shape)
            self.assertEqual(p3n.header_image_sha(s), img["sha256"], shape)

    def test_every_cell_equals_the_emulators_own_reads_for_all_six_families(self):
        for shape in SCREEN_CELLS:
            s, i, cfg, mm = _cellset(self, shape)
            self.assertGreaterEqual(len(cfg), 2, shape + ": the emulator's own configuration read is filed (xHCI and storage)")
            self.assertEqual(cell_problems(s, i, cfg, mm), [], shape)
            self.assertTrue(p3n.body_halt_last(s), shape + ": BODY-HALT is the last line")
            g0g.common_checks(self, s)    # no row past the buffer, rows <= 256, summary last, <= 24 lines, <= 150 columns
            self.assertEqual(g0c.summary_block(s)[-1], g0c.SUMMARY_PREFIX + "end lines=%d dropped=0" % len(g0c.summary_block(s)))
            self.assertIn("mode=print", g0c.summary_block(s)[0])

    def test_the_new_rows_are_on_every_screen(self):
        # the rows this image adds exist on each shape's screen (a checker that sees no rows and no reads would pass an image that prints none)
        for shape in SCREEN_CELLS:
            s, _i, _c, _m = _cellset(self, shape)
            self.assertTrue(g0f.msi_rows(s), shape + ": no pci-msi row")
            self.assertTrue(g0f.summary_msi_lines(s), shape + ": no msi summary line")
            self.assertEqual(len(g0g.summary_line(s, "dmar units=") + g0g.summary_line(s, "dmar: ")), 1, shape)
            self.assertTrue([ln for ln in g0g.summary_line(s, "legsup") if not g0g._LEG_MORE.match(ln)], shape + ": no legsup summary line")
            self.assertTrue(g0g.leg_rows(s), shape + ": no pci-xhci-legsup row")

    def test_the_shapes_are_the_shapes_the_plan_names(self):
        s, i, _, _ = _cellset(self, "d0")
        self.assertEqual([f["desc"] for f in g0e.stor_in_info_pci(i).values()], ["IDE controller"])
        self.assertEqual((g0d.summary_nvme_count(s), g0e.summary_stor_count(s), p3n.summary_xhci_count(s)), (0, 1, 1))
        self.assertEqual(g0g.summary_line(s, "dmar units=") + g0g.summary_line(s, "dmar: "), [g0c.SUMMARY_PREFIX + "dmar: none"])
        self.assertEqual(g0g.dmar_rows(s), [])
        s, i, _, _ = _cellset(self, "q35i")
        self.assertEqual([f["desc"] for f in g0e.stor_in_info_pci(i).values()], ["SATA controller"])
        self.assertEqual(g0e.stor_rows(s)["pci-stor-caps"][0]["dmar"], "drhd0 ", "the translation unit's scope names the AHCI function")
        self.assertEqual(len(g0g.dmar_rows(s)), 1, "the one lab shape with a translation unit prints its status row")
        self.assertEqual(len(g0g.gsts_rows(s)), 1)
        self.assertTrue(g0g.summary_line(s, "dmar units=1 "))
        s, i, _, _ = _cellset(self, "nq35")
        self.assertEqual((g0d.summary_nvme_count(s), g0e.summary_stor_count(s)), (1, 1))
        self.assertEqual(len(p3n.xhci_in_info_pci(i)), 1, "a USB controller")
        s, i, _, _ = _cellset(self, "nbr")
        self.assertEqual([b for b in g0d.nvme_in_info_pci(i)], ["01:02.0"], "the NVMe is behind the bridge")
        self.assertEqual(p3n.summary_xhci_count(s), 2)
        s, i, _, _ = _cellset(self, "n3")
        self.assertEqual((len(g0d.nvme_in_info_pci(i)), g0d.summary_nvme_count(s)), (3, 3))

    # ---- controls that can fail: the checkers' own plants, reproduced on THIS image's serials, each red beside the green cell ----
    def test_control_a_control_word_one_digit_off_reds_the_message_capability_check(self):
        s, i, cfg, mm = _cellset(self, "nq35")
        self.assertEqual(g0f.check_msi_cell(s, cfg), [], "the green cell")
        row = g0f.msi_rows(s)[0]
        # PLANT 1: the control word of one row, one digit off
        bad = g0f.check_msi_cell(mutate_json_row(s, "pci-msi", "control", _flip_last_digit(row["control"]), bdf=row["bdf"], capid=row["capid"]), cfg)
        self.assertTrue(bad, "a control word one digit off was not found")
        # PLANT 2: the summary line's word, one digit off
        line = g0f.summary_msi_lines(s)[0]
        m = re.search(r"(msix?)=(0x[0-9a-f]{4})", line)
        bad = g0f.check_msi_cell(p3n.mutate_summary(s, "msi ", m.group(0), "%s=%s" % (m.group(1), _flip_last_digit(m.group(2)))), cfg)
        self.assertTrue(bad, "a summary control word one digit off was not found")
        # PLANT 3: the rows dropped (the body printed none) while the emulator's configuration lists them
        self.assertTrue(g0f.check_msi_cell(drop_rows(s, "pci-msi"), cfg))
        # PLANT 4: the emulator's own configuration read not filed
        self.assertTrue(g0f.check_msi_cell(s, {}))

    def test_control_a_translation_unit_register_altered_reds_the_dmar_check(self):
        s, i, cfg, mm = _cellset(self, "q35i")
        self.assertEqual(g0g.check_cell(s, mm), [], "the green cell")
        u = g0g.dmar_rows(s)[0]
        # PLANT 1: CAP of the unit, one digit off, in its status row
        self.assertTrue(g0g.check_cell(mutate_json_row(s, "fw-dmar-status", "cap", _flip_last_digit(u["cap"]), unit=u["unit"]), mm))
        # PLANT 2: the global status register altered in its own row (the decisive row)
        g = g0g.gsts_rows(s)[0]
        self.assertTrue(g0g.check_cell(mutate_json_row(s, "fw-dmar-gsts", "gsts", "0x80000000", unit=g["unit"]), mm))
        # PLANT 3: the summary's gsts altered
        self.assertTrue(g0g.check_cell(p3n.mutate_summary(s, "dmar units=", "gsts=0", "gsts=1"), mm))
        # PLANT 4: the decisive row dropped while its sibling stays
        self.assertTrue(g0g.check_cell(drop_rows(s, "fw-dmar-gsts"), mm))
        # PLANT 5: the emulator's read not filed
        self.assertTrue(g0g.check_cell(s, ""))

    def test_control_an_extended_capability_id_dropped_reds_the_legacy_support_check(self):
        s, i, cfg, mm = _cellset(self, "d0")
        self.assertEqual(g0g.check_cell(s, mm), [], "the green cell")
        x = g0g.leg_rows(s)[0]
        ext = x["extcaps"]
        self.assertNotEqual(ext, "none")
        # PLANT 1: the first extended-capability entry dropped from the row
        self.assertTrue(g0g.check_cell(mutate_json_row(s, "pci-xhci-legsup", "extcaps", ext.split(" ", 1)[1] if " " in ext.strip() else "none", bdf=x["bdf"]), mm))
        # PLANT 2: an id changed
        self.assertTrue(g0g.check_cell(mutate_json_row(s, "pci-xhci-legsup", "extcaps", ext.replace("02@", "03@", 1), bdf=x["bdf"]), mm))
        # PLANT 3: HCCPARAMS1 one digit off
        self.assertTrue(g0g.check_cell(mutate_json_row(s, "pci-xhci-legsup", "hccparams1", _flip_last_digit(x["hccparams1"]), bdf=x["bdf"]), mm))
        # PLANT 4: the rows dropped while the emulator lists the controller
        self.assertTrue(g0g.check_cell(drop_rows(s, "pci-xhci-legsup"), mm))

    def test_control_a_changed_interrupt_pin_in_each_old_family_reds_its_cell(self):
        s, i, cfg, mm = _cellset(self, "nq35")
        self.assertEqual(cell_problems(s, i, cfg, mm), [])
        x = next(iter(p3n.xhci_in_info_pci(i)))
        n = next(iter(g0d.nvme_in_info_pci(i)))
        st = next(iter(g0e.stor_in_info_pci(i)))
        for device, bdf, field, new in (("pci-xhci", x, "int_pin", "0x03"), ("pci-nvme", n, "int_pin", "0x00"), ("pci-stor", st, "int_pin", "0x02"),
                                        ("pci-xhci-caps", x, "caps", "none")):
            self.assertTrue(cell_problems(p3n.mutate_row(s, device, bdf, field, new), i, cfg, mm), "%s %s=%s was not found" % (device, field, new))

    def test_control_a_serial_that_overruns_the_screen_reds(self):
        s, i, cfg, mm = _cellset(self, "q35i")
        wide = p3n.mutate_summary(s, "xhci ", "caps=", "caps=" + "x" * 150)
        self.assertFalse(g0c.summary_is_last(wide)[0])
        extra = s.replace("P3G0C-SUMMARY: end", "".join("P3G0C-SUMMARY: pad\n" for _ in range(12)) + "P3G0C-SUMMARY: end", 1)
        self.assertFalse(g0c.summary_is_last(extra)[0])
        late = s.replace("\nBODY-HALT", "\nafter-the-block\nBODY-HALT")
        self.assertFalse(g0c.summary_is_last(late)[0])
        self.assertFalse(p3n.body_halt_last(s + "\nafter\n"))

    def test_control_a_cell_booted_from_another_image_is_not_the_image_that_was_made(self):
        s, _i, _c, _m = _cellset(self, "d0")
        img = filed_image()
        if img is None:
            self.skipTest("SKIP NO-IMAGE-FILE")
        other = s.replace("image-sha256=" + img["sha256"], "image-sha256=" + "0" * 64, 1)
        self.assertNotEqual(p3n.header_image_sha(other), img["sha256"])
        self.assertIsNone(p3n.header_image_sha("# boot with no sha recorded\n"))


# ============================================================================================
# HOST: THE FILED MATRIX (A4) AND THE CONTROLS THAT CAN FAIL
# ============================================================================================
def _need_table(tc):
    if not (os.path.exists(_in("CELLS.tsv")) and os.path.exists(_in("TABLE.tsv"))):
        tc.skipTest("SKIP NO-TABLE: CELLS.tsv/TABLE.tsv not filed in %s" % EVID)


class TestFiledMatrix(unittest.TestCase):
    def test_the_declared_space_is_byte_equal_to_p2as_and_p3ns(self):
        _need_table(self)
        self.assertEqual(_read(_in("CELLS.tsv")), _read(P2A_CELLS))
        self.assertEqual(_read(_in("CELLS.tsv")), _read(os.path.join(P3N_EVID, "CELLS.tsv")))

    def test_every_cell_ends_in_a_state_and_the_count_check_holds(self):
        _need_table(self)
        ok, errors, discharged, lab, total = p2a._count_check(cells_path=_in("CELLS.tsv"), table_path=_in("TABLE.tsv"))
        self.assertTrue(ok, "\n".join(errors))
        self.assertEqual((total, discharged + lab), (40, 40))

    def test_no_cell_that_passed_before_regressed_and_every_difference_is_listed(self):
        _need_table(self)
        for label, base_path in (("P3N", P3N_TABLE), ("P2A", P2A_TABLE)):
            diffs = p3n.compare_tables(p3n._rows(base_path), p3n._rows(_in("TABLE.tsv")))
            self.assertEqual([d for d in diffs if d[1] in ("REGRESSION", "MISSING")], [], "a cell that passed in %s does not pass here" % label)
            filed = _in("A4-DIFF-VS-%s.txt" % label)
            self.assertTrue(os.path.exists(filed), "the cell-by-cell comparison with %s is filed beside the table" % label)
            self.assertEqual(_read(filed).count("\nFINDING\t"), len([d for d in diffs if d[1] == "FINDING"]),
                             "every differing cell is named in the filed comparison with " + label)

    def test_the_counts_are_the_previous_tables_or_every_difference_is_a_named_finding(self):
        _need_table(self)
        now = p3n.state_counts(p3n._rows(_in("TABLE.tsv")))
        diffs = p3n.compare_tables(p3n._rows(P3N_TABLE), p3n._rows(_in("TABLE.tsv")))
        if now != EXPECTED_COUNTS:
            self.assertTrue(diffs, "the counts differ from P3n's with no differing cell named: %r" % now)
        else:
            self.assertEqual([d for d in diffs if d[1] != "FINDING"], [])

    def test_control_p2as_plants_red_this_tables_count_check(self):
        _need_table(self)
        rows = p3n._rows(_in("TABLE.tsv"))
        with tempfile.TemporaryDirectory() as d:
            for name, mutated in (("blank", [dict(r, state="") if k == 0 else r for k, r in enumerate(rows)]),
                                  ("extra", rows + [dict(rows[0], id="PLANT-EXTRA-CELL")]),
                                  ("removed", rows[1:])):
                path = os.path.join(d, name + ".tsv")
                p3n._write_table(mutated, path)
                ok, errors, *_ = p2a._count_check(cells_path=_in("CELLS.tsv"), table_path=path)
                self.assertFalse(ok, name)
                self.assertTrue(errors, name)

    def test_control_a_cell_given_a_wrong_expected_state_reds(self):
        _need_table(self)
        base = p3n._rows(P3N_TABLE)
        self.assertEqual([d for d in p3n.compare_tables(base, p3n._rows(_in("TABLE.tsv"))) if d[0] == "R1-CHIP-Q35"], [])
        wrong = [dict(r, state="REFUSED") if r["id"] == "R1-CHIP-Q35" else r for r in base]
        bad = [d for d in p3n.compare_tables(wrong, p3n._rows(_in("TABLE.tsv"))) if d[0] == "R1-CHIP-Q35"]
        self.assertEqual(len(bad), 1)

    def test_control_a_planted_regression_is_a_regression_and_a_declared_refusal_is_not(self):
        base = p3n._rows(P3N_TABLE)
        # PLANT 1: a cell that PASSED in P3n ends REFUSED here
        planted = [dict(r, state="REFUSED", last_serial_line="BODY-REFUSED-HALT") if r["id"] == "R1-DISK-NVME" else r for r in base]
        self.assertEqual([d[1] for d in p3n.compare_tables(base, planted) if d[0] == "R1-DISK-NVME"], ["REGRESSION"])
        # PLANT 2: a cell that PASSED in P3n has no row at all
        self.assertEqual([d[1] for d in p3n.compare_tables(base, [r for r in base if r["id"] != "D0"])], ["MISSING"])
        # PLANT 3: the cell that is declared to be refused (Secure Boot) ends PASS here: a finding, not a regression
        passed = [dict(r, state="PASS") if r["id"] == "R1-FW-OVMF-SB" else r for r in base]
        self.assertEqual([d[1] for d in p3n.compare_tables(base, passed)], ["FINDING"])
        # PLANT 4: a refused boot that stops somewhere else is a finding
        moved = [dict(r, last_serial_line="somewhere else") if r["id"] == "R2-2020-SBON" else r for r in base]
        self.assertEqual([d[1] for d in p3n.compare_tables(base, moved)], ["FINDING"])
        # the table against itself is empty
        self.assertEqual(p3n.compare_tables(base, base), [])


# ============================================================================================
# GUEST: THE BOOTS (opt-in; every boot is a P2a helper's boot: the guest lock, its own pidfile)
# MARK: p2a_bound, _GuestBase, screen_tail, the screen-cell loop and the matrix loop below are C9-P3n's
# (tests/test_c9_p3n_the_stick_matrix.py, sha256 57ba889cf1be615ec02f5cd7067c58ea71fbba3a3c97711896e1812fd950d774) COPIED, because they read
# that module's own globals (its scratch folder, its output folders, its image receipt and its P3N_IMAGE variable); the changes are: the
# globals are this module's; the image variable is P3R_IMAGE and its receipt is this unit's; each screen cell also takes the emulator's own
# monitor reads of the translation unit's registers and of each xHCI's BAR0 (C9-P3g0g's _mmio_capture, imported) beside the configuration
# dumps; the matrix is compared with P3n's table and with P2a's. Everything that takes every path as an argument is imported, not copied.
# ============================================================================================
@contextlib.contextmanager
def p2a_bound(serial_dir=None):
    """C9-P2a's boot helpers read three module globals (its scratch folder, its evidence folder, its keep-serial switch). Rebind
    them to THIS unit's for the span, restore after: P2a is read, never edited."""
    saved = (p2a._WD, p2a.EVID, p2a._KEEP_SERIAL)
    p2a._WD, p2a.EVID, p2a._KEEP_SERIAL = _WD, serial_dir or SERIALS_DIR, serial_dir is not None
    try:
        yield
    finally:
        p2a._WD, p2a.EVID, p2a._KEEP_SERIAL = saved


logged_boot = p3n.logged_boot
write_boot_log = p3n.write_boot_log


class _GuestBase(unittest.TestCase):
    """Binds P2a's helpers to this unit's scratch, carries the image into the guest and checks its sha256 on both sides."""
    image_host = None
    image_guest = None
    image_sha = None

    @classmethod
    def setUpClass(cls):
        if os.environ.get("AWIGOS_GUEST_BLOCKED") or not p2a._guest_reachable():
            raise unittest.SkipTest("SKIP BODY-BOOT: needs the pinned guest (6.8.0-134) + nested emulator over SSH -p 2222")
        host = os.environ.get("P3R_IMAGE", "")
        filed = filed_image()
        if not host or not os.path.isfile(host) or filed is None:
            raise unittest.SkipTest("SKIP P3R: P3R_IMAGE must name the image and IMAGE-SHA256.txt must be filed")
        cls.image_sha = p3n._sha256_file(host)
        if cls.image_sha != filed["sha256"]:
            raise unittest.SkipTest("SKIP P3R: %s is not the filed image (sha256 %s)" % (host, cls.image_sha))
        if not p3n.locks_held():
            raise unittest.SkipTest("SKIP P3R: not run under both host locks (flock /tmp/awigos-sweep.lock flock /tmp/awigos-body-boot.lock ...)")
        cls.image_host = host
        cls._cm = p2a_bound(SERIALS_DIR)
        cls._cm.__enter__()
        try:
            cls.image_guest = "%s/stick.img" % _WD
            p2a._ssh("rm -rf %s && mkdir -p %s" % (_WD, _WD), timeout=60, check=True)
            p3n._scp_to_guest(host, cls.image_guest)
            gsha = p2a._sha256(cls.image_guest)
            if gsha != cls.image_sha:
                raise AssertionError("carried image sha256 %s != host %s" % (gsha, cls.image_sha))
            print("IMAGE carried: host sha256 %s == guest sha256 %s  %s" % (cls.image_sha, gsha, host), flush=True)
        except BaseException:
            cls.tearDownClass()
            raise

    @classmethod
    def tearDownClass(cls):
        cm = getattr(cls, "_cm", None)
        if cm is None:
            return
        try:
            p2a._ssh("%s; rm -rf -- %s; true" % (bbg.kill_own_under(_WD), _WD), timeout=180)
        except Exception as e:   # the scratch is removed or named in the close
            print("cleanup:", e)
        cm.__exit__(None, None, None)
        cls._cm = None

    def guest_image_sha_now(self):
        return p2a._sha256(self.image_guest)


def screen_tail(shape, image, second):
    """The qemu tail of one screen cell. MARK: P3n's screen_tail (itself the C9-P3g0e driver's main_pen shapes), COPIED with these changes: the
    NVMe serial reads p3r, and the guest scratch folder is this module's."""
    base = ("-cpu qemu64 -rtc base=utc -drive if=none,id=stick,format=raw,file=%s,readonly=on -device qemu-xhci "
            "-device usb-storage,drive=stick,bootindex=0 -drive file=%s,format=raw,if=ide,index=2 "
            "-bios /usr/share/ovmf/OVMF.fd" % (image, second))
    mach, extra = "", ""
    if shape in ("q35i", "nq35"):
        mach = "-machine q35"
    if shape == "q35i":
        extra = "-device intel-iommu"
    if shape == "nbr":
        extra = ("-device pci-bridge,id=br1,chassis_nr=1 -drive if=none,id=nv0,format=raw,file=%s/nv0.img "
                 "-device nvme,serial=p3r0,drive=nv0,bus=br1,addr=2 -device qemu-xhci,id=xhci2,bus=br1,addr=1" % _WD)
    k = {"n1": 1, "n3": 3, "nq35": 1}.get(shape, 0)
    if k:
        extra = " ".join("-drive if=none,id=nv%d,format=raw,file=%s/nv%d.img -device nvme,serial=p3r%d,drive=nv%d" % (j, _WD, j, j, j)
                         for j in range(k))
    return "%s -m 256 %s %s" % (mach, base, extra)


class TestGuestScreenCells(_GuestBase):
    """A3. The five screen cells, ONE boot at a time, each ending in the files of the cells folder (serial, info pci, the configuration
    dumps and the monitor's register reads)."""

    def test_boot_the_five_screen_cells_on_the_image_and_check_each(self):
        os.makedirs(CELLS_DIR, exist_ok=True)
        os.makedirs(OUT, exist_ok=True)
        wd = _WD
        p2a._ssh("cat > %s/mon.py" % wd, data=p3n.MON_PY.encode(), timeout=30, check=True)
        p2a._ssh("for i in 0 1 2 3 4; do [ -s %s/nv$i.img ] || truncate -s 8M %s/nv$i.img; done" % (wd, wd), timeout=30, check=True)
        second = p2a._second_disk()
        ceiling = 100            # PROVISIONAL, for the first (watched) boot: P3n's screen cells booted in 25 to 37 s; derived below
        results = {}
        for n, shape in enumerate(SCREEN_CELLS):
            tail = screen_tail(shape, self.image_guest, second)
            tag = "pr-" + shape
            mon = "%s/mon-%s.sock" % (wd, tag)
            box = {}

            def one():
                box["img"] = self.guest_image_sha_now()      # the image about to be booted, hashed in the guest, right before
                t_launch = time.time()
                pidfile, ser = p2a._run_boot_background(tail, tag, mon, wait_s=ceiling)
                try:
                    box["hit"] = p2a._wait_for_marker(ser, "BODY-HALT", budget_s=ceiling, step_s=2)
                    box["boot_s"] = time.time() - t_launch      # launch to BODY-HALT; the monitor reads that follow are not the boot
                    info, cfgs, mmio = "", {}, ""
                    box["text"] = p2a._ssh("cat %s 2>/dev/null; true" % ser, timeout=60).stdout.decode(errors="replace").replace("\r", "")
                    if box["hit"]:
                        time.sleep(1)
                        info = p2a._ssh("python3 %s/mon.py %s 1.5 'info pci'" % (wd, mon), timeout=60).stdout.decode(errors="replace")
                        for bdf in p3n.functions_to_dump(info):
                            cfgs[bdf] = p2a._ssh("python3 %s/mon.py %s 2.0 %s" % (wd, mon, " ".join("'%s'" % c for c in p3n._dump_cmds(bdf))),
                                                 timeout=300).stdout.decode(errors="replace")
                        mmio = g0g._mmio_capture(p2a._ssh, wd, mon, info, box["text"])
                    box["info"], box["cfgs"], box["mmio"] = info, cfgs, mmio
                finally:
                    p2a._kill_pidfile(pidfile)

            logged_boot("screen-" + shape, "%d%s" % (ceiling, " provisional (watched first boot)" if n == 0 else ""), one)
            el = box.get("boot_s", float(ceiling))
            self.assertEqual(box["img"], self.image_sha, "the image booted is the image that was made")
            stem = "pen-" + shape
            head = ("# boot %s image-sha256=%s ceiling=%ds marker=%s elapsed=%.1f image=%s qemu-tail: %s\n"
                    % (shape, box["img"], ceiling, "BODY-HALT" if box["hit"] else "NOT-REACHED", el, os.path.basename(self.image_host), tail))
            with open(os.path.join(CELLS_DIR, "serial-%s.txt" % stem), "w") as f:
                f.write(head + box["text"])
            with open(os.path.join(CELLS_DIR, "infopci-%s.txt" % stem), "w") as f:
                f.write(box["info"])
            with open(os.path.join(CELLS_DIR, "mmio-%s.txt" % stem), "w") as f:
                f.write(box["mmio"])
            for bdf, t in box["cfgs"].items():
                with open(os.path.join(CELLS_DIR, "cfg-%s-%s.txt" % (stem, bdf.replace(":", "_"))), "w") as f:
                    f.write(t)
            self.assertTrue(box["hit"], "STOP: %s did not reach BODY-HALT inside its ceiling of %ds" % (shape, ceiling))
            if n == 0:
                ceiling = max(60, int(3 * el + 0.999))   # THE REPEAT RULE: three times the watched first boot, never under 60 s
                print("CEILING derived from the first boot (%.1fs): %ds for the rest" % (el, ceiling), flush=True)
            results[shape] = (head + box["text"], box["info"], box["cfgs"], box["mmio"])
        write_boot_log(os.path.join(OUT, "A3-boot-log.tsv"))
        for shape, (text, info, cfgs, mmio) in results.items():
            self.assertEqual(cell_problems(text, info, cfgs, mmio), [], shape)       # STOP (d) if a new row differs from the emulator's read
            self.assertTrue(g0c.summary_is_last(text)[0], shape)
            self.assertTrue(p3n.body_halt_last(text), shape)


# ============================================================================================
# GUEST: A4, THE MATRIX ON THIS IMAGE
# MARK: the loop below is C9-P3n's TestGuestMatrix.test_boot_every_run_cell_of_p2a_on_the_image (sha256 of that file above), itself C9-P2a's
# TestA1EveryCellEnds.test_a1_run_the_whole_matrix, COPIED with these changes only: the globals are this module's; and the table is compared with
# P3n's TABLE.tsv (the previous image's) and with P2a's, a lost PASS against either being STOP (d).
# ============================================================================================
class TestGuestMatrix(_GuestBase):
    def test_boot_every_run_cell_of_p2a_on_the_image(self):
        os.makedirs(SERIALS_DIR, exist_ok=True)
        p2a.write_cells_tsv(CELLS_TSV)
        probe = self.image_guest
        second = p2a._second_disk()
        results = {}
        state = {"d0_seconds": None}

        def record(cid, st, verdict=None, last=None, note=None):
            results[cid] = dict(state=st, verdict=verdict or "", last=last or "", note=note or "")

        def ceiling_for(cell):
            """THE REPEAT RULE. D0 is the WATCHED first boot under P2a's own ceiling of 180 s (provisional); every other cell
            that is expected to boot gets three times D0's seconds, kept between 150 s (FF4-SLOW-DISK is slow by design) and 180 s;
            a cell declared REFUSED runs to P2a's full 180 s (its firmware stops and waits, so it ends by the ceiling)."""
            if cell["id"] == "D0" or cell["expect"] == "REFUSED" or state["d0_seconds"] is None:
                return 180
            return max(150, min(180, int(3 * state["d0_seconds"] + 0.999)))

        def write_outputs():
            with open(TABLE_TSV, "w", newline="") as f:
                w = csv.writer(f, delimiter="\t")
                w.writerow(["id", "state", "verdict_line", "last_serial_line", "note", "serial_log"])
                for c in p2a.CELLS:
                    res = results.get(c["id"])
                    if res is None:
                        continue
                    serlog = "" if c["piggyback"] or c["kind"] != "RUN" else "serials/serial-%s.txt" % c["id"].lower()
                    w.writerow([c["id"], res["state"], res["verdict"], res["last"][:300], res["note"][:500], serlog])
            write_boot_log(os.path.join(OUT, "A4-boot-log.tsv"))

        ordered = ["D0"] + [c for c in p2a.FRESH_BOOT_CELLS if c != "D0"]
        for cid in ordered:
            cell = p2a.CELL_BY_ID[cid]
            tail = p2a._cell_qemu_tail(cid, probe, second)
            wait_s = ceiling_for(cell)
            box = {}
            t0 = time.time()
            logged_boot("matrix-" + cid, "%d%s" % (wait_s, " provisional (watched first boot)" if cid == "D0" else ""),
                        lambda: box.update(r=p2a._run_boot(tail, cid.lower(), wait_s=wait_s)))
            el = time.time() - t0
            serial, skipped = box["r"]
            if cid == "D0":
                state["d0_seconds"] = el
                print("D0 (the control boot) took %.1fs; the repeat rule gives the other RUN cells %ds" % (
                    el, max(150, min(180, int(3 * el + 0.999)))), flush=True)
            if skipped:
                record(cid, "REFUSED", last=skipped, note="boot could not be attempted safely")
                if cid == "D0":
                    write_outputs()
                    self.fail("STOP (d): the DEFAULT cell could not even be attempted: " + skipped)
                continue
            passed, verdict, last = p2a._verdict(serial)
            if cid == "D0" and not passed:
                record(cid, "REFUSED", last=last, note="did not reach P1k's verdict; stopped: " + p2a._where_stopped(serial))
                write_outputs()
                self.fail("STOP (d): the DEFAULT cell does not PASS on the made image. last serial line: %r\nverdict search: %r" % (last, verdict))
            if cell["expect"] == "REFUSED":
                if passed:
                    record(cid, "PASS (UNEXPECTED -- expected REFUSED)", verdict, last)
                else:
                    record(cid, "REFUSED", last=last, note="expected refusal (Secure Boot vs unsigned image); stopped: " + p2a._where_stopped(serial))
            elif passed:
                record(cid, "PASS", verdict, last)
            else:
                record(cid, "REFUSED", last=last, note="did not reach P1k's verdict; stopped: " + p2a._where_stopped(serial))

        # -- FF3: the mid-act drills (each needs two boots: the interrupted one, then a clean reboot of the SAME image) --
        for cid, kind in (("FF3-DETACH-MIDLOAD", "detach"), ("FF3-POWERCUT", "powercut")):
            sha_before = p2a._sha256(probe)
            mon = "%s/mon-%s.sock" % (_WD, cid.lower())
            tail = ("-cpu qemu64 -m 256 -rtc base=utc -drive if=none,id=stick,format=raw,file=%s,readonly=on "
                    "-device qemu-xhci -device usb-storage,id=stickdev,drive=stick,bootindex=0 "
                    "-drive file=%s,format=raw,if=ide,index=2 %s" % (probe, second, p2a.OVMF_BIOS))
            box = {}

            def interrupted():
                pidfile, ser = p2a._run_boot_background(tail, cid.lower(), mon, wait_s=120)
                box["seen"] = p2a._wait_for_marker(ser, "GRUB-STARTED", budget_s=40)
                if kind == "detach":
                    p2a._monitor_send(mon, "device_del stickdev")
                    time.sleep(2)
                p2a._kill_pidfile(pidfile)
                box["text"] = p2a._ssh("cat %s 2>/dev/null; true" % ser, timeout=30).stdout.decode(errors="replace").replace("\r", "")

            try:
                logged_boot("matrix-" + cid + "-interrupted", "120 (+40 marker wait)", interrupted)
            except AssertionError as e:
                if str(e).startswith("STOP"):
                    write_outputs()
                    raise
                record(cid, "REFUSED", last=str(e), note="could not launch the interrupted boot safely")
                continue
            p2a._keep_serial(cid.lower(), box.get("text", ""))
            bytes_ok = (sha_before == p2a._sha256(probe))
            box2 = {}
            reboot_tail = p2a._cell_qemu_tail("D0", probe, second)
            logged_boot("matrix-" + cid + "-reboot", "180", lambda: box2.update(r=p2a._run_boot(reboot_tail, cid.lower() + "-reboot", wait_s=180)))
            serial2, skipped2 = box2["r"]
            passed2, verdict2, last2 = (False, None, skipped2) if skipped2 else p2a._verdict(serial2)
            note = "mid-load GRUB-STARTED seen=%s; bytes unchanged=%s (sha %s); reboot verdict=%s" % (
                box["seen"], bytes_ok, sha_before[:12], verdict2 or last2)
            if bytes_ok and passed2:
                record(cid, "PASS", verdict2, last2, note=note)
            else:
                record(cid, "REFUSED", last=last2, note=note)

        # -- piggyback cells: copy state from the reference, never re-run -------------------------------------------
        for c in p2a.CELLS:
            if c["piggyback"]:
                ref = results.get(c["piggyback"])
                if ref is None:
                    record(c["id"], "REFUSED", note="piggyback reference %s has no result" % c["piggyback"])
                else:
                    record(c["id"], ref["state"], ref["verdict"], ref["last"], note="piggyback of %s: %s" % (c["piggyback"], ref.get("note", "")))
        # -- NAMED-EMULATOR / NAMED-LAB cells: no boot, the state is the cell's own kind --------------------------------
        for c in p2a.CELLS:
            if c["kind"] in ("NAMED-EMULATOR", "NAMED-LAB"):
                record(c["id"], c["kind"], note=c["changed"])
        write_outputs()
        self.assertEqual(sorted(results), sorted(p2a.CELL_BY_ID), "every declared cell must have a result")

        # -- the count check (P2a's own) and the cell-by-cell comparisons with P3n's table and with P2a's --------------
        ok, errors, discharged, lab, total = p2a._count_check(cells_path=CELLS_TSV, table_path=TABLE_TSV)
        with open(os.path.join(OUT, "A4-count.txt"), "w") as f:
            f.write("COUNT CHECK ok=%s\nDISCHARGED: %d\nLAB: %d\nTOTAL: %d\nerrors: %s\n" % (ok, discharged, lab, total, errors))
        self.assertTrue(ok, "\n".join(errors))
        new = p3n._rows(TABLE_TSV)
        regress = []
        for label, base_path in (("P3N", P3N_TABLE), ("P2A", P2A_TABLE)):
            base = p3n._rows(base_path)
            diffs = p3n.compare_tables(base, new)
            with open(os.path.join(OUT, "A4-DIFF-VS-%s.txt" % label), "w") as f:
                f.write("A4 against C9-%s TABLE.tsv, cell by cell\n%s counts: %r\nthis image : %r\nexpected   : %r\n"
                        % ({"P3N": "P3n", "P2A": "P2a"}[label], label, p3n.state_counts(base), p3n.state_counts(new), EXPECTED_COUNTS))
                f.write("differing cells: %d\n" % len(diffs))
                for d in diffs:
                    f.write("\n%s\t%s\t%s=%s\tnow=%s\t%s\n" % (d[1], d[0], label, d[2], d[3], d[4]))
            regress += [(label,) + d for d in diffs if d[1] in ("REGRESSION", "MISSING")]
        self.assertEqual(regress, [], "STOP (d): a cell that PASSED in P3n or P2a regressed: %r" % regress)


if __name__ == "__main__":
    unittest.main()
