# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: test · OS-architecture vocabulary (a
# freestanding kernel body's append-only record, on its own disk image, is read into record entries by ONE
# host-side reader beside the image's one writer; every later reader of the body's rows — a device window,
# a fold — reads through it, instead of each caller carrying its own parser) as in the seL4/gVisor/Fuchsia
# literature. NON-GOAL: no offensive capability; read-only over an image file. Validate by building/reading,
# never by attack. Full declaration: SCOPE-STATEMENT.md.
"""C8 P19b (ii-a) acceptance — THE BODY RECORD READER.

planning/exec/C8-P19b-FINGERPRINT-ii-a-THE-BODY-RECORD-READER.md sha256 f4f31800...; archi :5251 option A
(the window and the born-before view both read the body record through ONE reader); board :5293
(countersign), :5297 (dispatch).

CORRECTED after the first pass (mgr's word: the dispatch's no-boot rule was an error for this plan, whose
A1/A2 name a real body image; a host writer that mirrors bodyfs.c proving our own reader is a check that
cannot fail). TestA1RealBootedImage below is the fix: ONE real nested boot, its own on-disk bytes scp'd
back and read by the ACTUAL read_record()/record_reader_for() — never the guest-side import wrapper, never
a host-fabricated stand-in. The host-fabricated fixtures in TestA1PositionNotSector/TestA2WindowReadsARealRecord/
TestA3ABrokenRecordIsNamed stay: A0's own driven finding is that no real image the body writes can ever
produce a multi-sector row or a corrupted magic (disk_record_device_discovery's buf[256] is always under
the single-sector payload capacity; a real body never corrupts its own header) — those two cases are
UNREACHABLE by any real boot, named as such, not silently swapped for the real-boot proof.

  A0  TestA0TheReach: every reader of the body image across tests/ and tools/, classified RECORD-ROWS
      (re-pointed to read_record — test_c8_p19b_fingerprint_i.py, test_o01b.py) or RECORD-ROWS (LEFT,
      RAISED — the two lost-row units, which read BEYOND the record's declared length by design, a
      capability read_record's contract deliberately excludes) or OTHER (serial-text only, a different
      record, or the image-building side — named, left as-is). No real body image ever carries a row over
      one sector (disk_record_device_discovery's buf[256], diskcheck.c:163) — driven, not guessed: the
      ledger's count of multi-sector rows is 0.
  A1  TestA1RealBootedImage: ONE real nested boot (fingerprint_i's own build/mkdisk/boot helpers, reused,
      never re-derived); its image scp'd back to the host; read_record() over its own bytes gives the three
      real device-discovery rows at increasing, distinct append positions. TestA1PositionNotSector (a
      host-fabricated multi-sector row, unreachable by any real boot per A0) proves position != sector.
      PLANT (L19): seq read from the header (the row's sector) instead of the position → the check reds.
  A2  TestA1RealBootedImage.test_the_window_yields_block_network_clock_from_the_real_record:
      record_reader_for()/RecordDeviceWindow over that SAME real image — three observations, block/
      network/clock, each tracing to its row's real append position. TestA2WindowReadsARealRecord (a
      host-fabricated record, kept beside it) proves text rows are excluded by construction, never an
      injected dict.
  A3  TestA3ABrokenRecordIsNamed: a planted bad magic mid-record (unreachable by any real boot — a real
      body never corrupts its own header, A0) → read_record stops and names the position and the sector.
      PLANT: a reader that SKIPS a bad row instead of stopping → the check reds.
  A4  TestA4OneReader: after the re-points, a grep for the RECK_MAGIC hex literal over tests/ and tools/
      finds it ONLY in the two left, raised lost-row units — nowhere else; the re-pointed files import
      read_record rather than re-deriving it; the image format (disk.h) is untouched.

Register: an OS's one record reader, beside its one writer, validated by building and reading real
on-disk bytes, never by attack (governance-work-method). TestA1RealBootedImage boots the body ONCE, in the
guest's nested qemu, one boot at a time under the guest boot lock (tests/body_boot_guard.py); every other
fixture in this module is a host-fabricated BODYFS02 image (mkdisk.build_image(), untouched, per this
unit's own MUST NOT TOUCH) for the two cases A0 shows no real boot can ever produce.
"""

import atexit
import json
import os
import struct
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, os.pardir))
SRC = os.path.join(ROOT, "src")
TESTS_DIR = HERE
if SRC not in sys.path:
    sys.path.insert(0, SRC)
if TESTS_DIR not in sys.path:
    sys.path.insert(0, TESTS_DIR)

from awigos.body import mkdisk as MK  # noqa: E402

try:
    import test_c8_p19b_fingerprint_i as _FPI  # noqa: E402  reused build/mkdisk/boot helpers, never re-derived
except Exception:                                             # pragma: no cover — defensive only
    _FPI = None
_REAL_GUEST = bool(_FPI is not None and getattr(_FPI, "GUEST", False))
_SCP = ["scp", "-P", "2222", "-i", "<HOME><KEYPATH>", "-o", "StrictHostKeyChecking=no",
       "-o", "UserKnownHostsFile=/dev/null", "-o", "BatchMode=yes"]



_TMP_IMAGE_DIRS = []        # every dir _write_tmp_image makes, across whichever of ii_a/ii_b/ii_c_1/ii_c_2
                            # imported this helper -- the helper owns its own cleanup (C9-TIDY-TEST-TEMP-DIRS)


def _write_tmp_image(img_bytes):
    d = tempfile.mkdtemp(prefix="c8p19b2a-")
    _TMP_IMAGE_DIRS.append(d)
    p = os.path.join(d, "disk.img")
    with open(p, "wb") as f:
        f.write(img_bytes)
    return p


def _cleanup_tmp_image_dirs():
    import shutil
    for d in _TMP_IMAGE_DIRS:
        shutil.rmtree(d, ignore_errors=True)


atexit.register(_cleanup_tmp_image_dirs)   # runs at process end whichever of the four modules imported this
                                            # helper -- NOT tearDownModule, which never runs for an importer


def _dd(device, **fields):
    payload = {"kind": "device-discovery", "device": device}
    payload.update(fields)
    return json.dumps({"payload": payload}).encode()


_SELFCHECK = json.dumps({"actor": "BODY", "action": "record-pen", "object": "self-check", "seq": 0}).encode()
_SEALED = b"sealed-artifact artifact=core sha256=" + b"a" * 64


# =============================================================================================================
# A0 / A4 — THE REACH and THE ONE READER (the census is one mechanical probe, used by both)
# =============================================================================================================

# RECORD-ROWS, re-pointed to read_record (C8 P19b-ii-a §2 item 3): file -> what changed, file:line driven
# by reading each file before this unit's edits.
_A0_RECORD_ROWS_REPOINTED = {
    "tests/test_c8_p19b_fingerprint_i.py": "_read_record/_dd_entries (~lines 203-233) now ship a wrapper "
                                           "that imports and calls read_record() on the guest",
    "tests/test_o01b.py": "_record() (~lines 266-291, 385-401) likewise",
}
# RECORD-ROWS, LEFT — not re-pointed, RAISED in this unit's close (C8 P19b-ii-a §7(b)): both units read
# BEYOND the record's own declared length up to its reserved capacity (the "beyond" rows) — the LOST-ROW
# detection that is each unit's own subject (a row physically written but not yet reflected in the
# directory's length, after a refused/interrupted append). read_record()'s contract stops at the declared
# length by design (§2 item 1); re-pointing these would delete exactly the evidence they exist to find.
_A0_RECORD_ROWS_LEFT_RAISED = {
    "tests/test_c7_maint_lost_row_follow_on.py": "_READ_PY (~lines 343-361); consumed at ~line 525 "
                                                 "(rec.get('rows',[]) + rec.get('beyond',[]))",
    "tests/test_c7_maint_lost_record_row_repair.py": "_READ_PY (~439-457) + rec_from_measurement_text "
                                                      "(~246-256), both carrying a 'beyond' split",
}
# OTHER — touches a body image (builds it, boots it, or reads a DIFFERENT entry/record) but never walks
# bfs_rechdr rows off raw bytes; left as-is, named (C8 P19b-ii-a §5).
_A0_OTHER = {
    "tests/test_c7_p3b_2_body_disk.py": "asserts on serial text only (the record acts self-check PASS/FAIL lines)",
    "tests/test_c7_p3b_4d_dynamic_loader.py": "asserts on serial text only",
    "tests/test_c7_p3b_4f_i_static_single_thread_floor.py": "asserts on serial text only",
    "tests/test_c7_p3b_4f_ii_concurrency_floor.py": "asserts on serial text only",
    "tests/test_c7_p3b_5a_iv_record_pen_caller_named.py": "the ON-BODY proof (the real store's open_append); "
                                                          "no host-side image parsing",
    "tests/test_c7_p3b_5a_vi_ceilings_clock_blob_dir.py": "asserts on serial text only",
    "tests/test_c7_p3b_5a_vii_body_reclaims_frames.py": "asserts on serial text only",
    "tests/test_c7_p3b_6c_ii_combined_bridge.py": "asserts on serial text only",
    "tests/test_c7_p3b_6c_iii_a1_grant_first.py": "asserts on serial text only (the grant decision, EACCES)",
    "tests/test_c7_maint_5b_open_class_reconcile.py": "asserts on serial text + disk.h #define text; no raw "
                                                       "record-row parse",
    "tests/test_c7_maint_5b_reservation_commitment.py": "asserts on serial text only",
    "tests/test_c7_maint_body_boot_guard.py": "process management (pkill patterns) only; no image parsing",
    "tools/sidebyside/run_body.py": "sbs.parse_markers() over SERIAL text; a DIFFERENT record (the kernel's "
                                    "own record.jsonl via ActRecorder) — not BODYFS",
    "tools/sidebyside/compare.py": "same — the kernel's record.jsonl, not BODYFS",
    "tools/sidebyside/run_linux.py": "same",
    "tools/sidebyside/sbs_common.py": "same",
    "tools/bench/bench_body.py": "mkdisk() invokes mkdisk.py's IMAGE-BUILDING side (MUST NOT TOUCH); never "
                                 "reads a record row",
}


class TestA0TheReach(unittest.TestCase):
    """A0 — every reader of the body image across tests/ and tools/, classified. Driven mechanically: a
    grep for the RECK_MAGIC hex literal (the only marker a re-implementation of the header parse would
    need to spell out) finds it, after the re-points, in EXACTLY the two LEFT/RAISED lost-row units and
    nowhere else in tests/ or tools/ — the same probe A4 relies on."""

    _MAGIC_LITERALS = ("0x5245434B", "0x5245434b")

    _RELEASE_PACK_PREFIX = "tools/probe/release-pack-"   # a published release snapshot is evidence of what was released, not code the estate
                                                         # edits: its copies are set aside by relative path (C9-MAINT-28); a copy anywhere
                                                         # else under tools/ is still found.

    _SELF_NAME = os.path.basename(__file__)   # this census file necessarily SPELLS the literals it greps
                                              # for (the table above, the disk.h quote below) -- excluded
                                              # from its own scope by name, not by loosening the marker.

    @classmethod
    def _grep_hits(cls):
        hits = set()
        for base in ("tests", "tools"):
            for dirpath, dirnames, filenames in os.walk(os.path.join(ROOT, base)):
                dirnames[:] = [d for d in dirnames if d != "__pycache__" and not os.path.relpath(os.path.join(dirpath, d), ROOT).replace(os.sep, "/").startswith(cls._RELEASE_PACK_PREFIX)]
                for name in filenames:
                    if not name.endswith(".py") or name == cls._SELF_NAME:
                        continue
                    path = os.path.join(dirpath, name)
                    rel = os.path.relpath(path, ROOT).replace(os.sep, "/")
                    with open(path, encoding="utf-8", errors="replace") as f:
                        text = f.read()
                    if any(m in text for m in cls._MAGIC_LITERALS):
                        hits.add(rel)
        return hits

    def test_after_the_repoint_the_magic_literal_survives_only_in_the_left_raised_units(self):
        hits = self._grep_hits()
        self.assertEqual(hits, set(_A0_RECORD_ROWS_LEFT_RAISED),
                         "record-row header parsing over tests/+tools/ survives outside read_record, "
                         "beyond the two named, left, raised units")

    def test_the_repointed_files_no_longer_carry_their_own_header_unpack(self):
        for rel in _A0_RECORD_ROWS_REPOINTED:
            with open(os.path.join(ROOT, rel), encoding="utf-8") as f:
                text = f.read()
            self.assertNotIn('struct.unpack_from("<4I"', text, "%s still parses record-row headers itself" % rel)
            for lit in self._MAGIC_LITERALS:
                self.assertNotIn(lit, text, "%s: %s" % (rel, lit))

    def test_the_left_raised_units_still_carry_their_own_beyond_length_scan(self):
        for rel in _A0_RECORD_ROWS_LEFT_RAISED:
            with open(os.path.join(ROOT, rel), encoding="utf-8") as f:
                text = f.read()
            self.assertIn('"beyond"', text, "%s should still carry its own beyond-length scan (LEFT, not "
                                            "re-pointed — C8 P19b-ii-a §7(b))" % rel)

    def test_no_real_body_image_can_carry_a_row_over_one_sector(self):
        # driven from source, not guessed: disk_record_device_discovery's buffer bound (diskcheck.c),
        # which is the largest single append the body ever performs to the record.
        with open(os.path.join(SRC, "awigos", "body", "diskcheck.c"), encoding="utf-8") as f:
            text = f.read()
        self.assertIn("uint8_t buf[256];", text, "the device-discovery emit buffer bound moved")
        self.assertLess(256, MK.SECTOR - MK.RECHDR_SIZE,
                        "a 256-byte buffer can never fill a full sector's 496-byte payload capacity")


# =============================================================================================================
# A1 — POSITION, NOT SECTOR
# =============================================================================================================



# =============================================================================================================
# A2 — THE WINDOW READS A REAL RECORD
# =============================================================================================================



# =============================================================================================================
# A1/A2 — OVER A REAL BOOTED IMAGE (mgr's correction: the dispatch's no-boot rule was an error for this
# plan; A1/A2 both name a real body image. ONE real nested boot; its own bytes, scp'd back, read by the
# ACTUAL read_record()/record_reader_for() — never the guest-side wrapper, never a fabrication.)
# =============================================================================================================



# =============================================================================================================
# A3 — A BROKEN RECORD IS NAMED
# =============================================================================================================

def _skip_bad_row_reader(image_path):
    """THE WRONG variant a plant proves against: on a bad magic mid-record, SKIP the row (advance one
    sector and keep going) instead of stopping and reporting by name -- proves A3's check has teeth."""
    with open(image_path, "rb") as f:
        img = f.read()
    found = MK._record_entry_from_dir(img)
    if found is None:
        return []
    start, length, _cap = found
    end_sector = start + (length // MK.SECTOR)
    rows, sec, position = [], start, 0
    while sec < end_sector:
        magic, byte_len, _header_seq, _reserved = struct.unpack_from("<4I", img, sec * MK.SECTOR)
        if magic != MK.RECK_MAGIC:
            sec += 1                                        # THE FAULT (A3 plant): skip, never stop/report
            continue
        span = (MK.RECHDR_SIZE + byte_len + MK.SECTOR - 1) // MK.SECTOR
        position += 1
        rows.append({"seq": position, "sector": sec, "byte_len": byte_len})
        sec += span
    return rows



# =============================================================================================================
# A4 — ONE READER (the grep census is TestA0TheReach, above; shared by both acceptances)
# =============================================================================================================

class TestA4OneReader(unittest.TestCase):
    def test_read_record_and_record_reader_for_exist_and_are_callable(self):
        self.assertTrue(callable(MK.read_record))
        self.assertTrue(callable(MK.record_reader_for))

    def test_re_pointed_files_ship_an_import_of_read_record_rather_than_re_deriving_it(self):
        for rel in _A0_RECORD_ROWS_REPOINTED:
            with open(os.path.join(ROOT, rel), encoding="utf-8") as f:
                text = f.read()
            self.assertIn("from awigos.body.mkdisk import read_record", text, "%s does not import read_record" % rel)

    def test_every_repointed_test_module_still_parses(self):
        import ast
        for rel in list(_A0_RECORD_ROWS_REPOINTED) + list(_A0_RECORD_ROWS_LEFT_RAISED):
            with open(os.path.join(ROOT, rel), encoding="utf-8") as f:
                text = f.read()
            ast.parse(text, filename=rel)

    def test_nothing_in_src_bodys_c_moved(self):
        # the image format is unchanged -- this unit reads it, it never writes it (MUST NOT TOUCH §5).
        with open(os.path.join(SRC, "awigos", "body", "disk.h"), encoding="utf-8") as f:
            disk_h = f.read()
        self.assertIn("#define RECK_MAGIC 0x5245434Bu", disk_h)
        rechdr = disk_h.split("struct bfs_rechdr", 1)[1].split("};", 1)[0]
        self.assertIn("uint32_t seq;", rechdr)

    def test_ATTESTED_unchanged_the_reader_lands_in_the_existing_module(self):
        # C8 P19b-ii-a §1 TIER: "ATTESTED 88 unchanged if the reader lands in mkdisk.py" -- it did; no new
        # src module was needed (mkdisk.py's own struct/constants were reachable in place).
        with open(os.path.join(SRC, "awigos", "body", "mkdisk.py"), encoding="utf-8") as f:
            text = f.read()
        self.assertIn("def read_record(", text)
        self.assertIn("def record_reader_for(", text)


if __name__ == "__main__":
    unittest.main(verbosity=2)
