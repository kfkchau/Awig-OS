# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: test · OS-architecture / storage-durability
# vocabulary (a freestanding kernel body's block driver waits for a busy disk on a time bound, its filesystem
# returns every write and flush result to its callers, a failed durability barrier is answered as an error, and a
# re-mount that disagrees with the mounted state refuses and says so, as in the storage literature and the
# seL4/gVisor/Fuchsia work). NON-GOAL: no offensive capability; this battery asserts that a row is never answered
# as recorded when the disk does not hold it. The plants make a disk look busy (a held status byte) or put a
# pre-repair line back, and every planted boot runs on a disposable nested-guest disk. Validated by building and
# reading a real booted body, never by attack (governance-work-method). Every kernel touch is the guest's nested
# qemu (L11 / EP-00 rule 9 / §A21). Full declaration: SCOPE-STATEMENT.md.
"""C7-MAINT-LOST-RECORD-ROW-REPAIR — THE LOST RECORD ROW, REPAIRED
(planning/exec/C7-MAINT-LOST-RECORD-ROW-REPAIR.md, sha256 6e0f6645; archi :5006 ruling, :5009 countersign).

Measured cause (planning/evidence/C7-MAINT-LOST-RECORD-ROW-MEASURE/FINDINGS.md): a disk busy past two poll-count
spin bounds after a row's data write made the flush's wait expire and the directory write never issue; bodyfs.c
discarded both results, the append answered success from memory, the second mount read the old length and the next
append overwrote the row. The repair, four arms:

  (1) persist_entry / persist_super return the write's AND the flush's result; every caller propagates; an append
      that the disk's directory does not hold REFUSES and states the entry and the stage.
  (2) every ata_flush result is checked; the served fsync / fdatasync answers -EIO when the flush did not complete.
  (3) the ATA wait fails AT ONCE on a floating bus (absent) and waits for a present busy device on a TIME bound
      (10 s, the recording clock), never a poll count; past the bound the expiry is a stated failure.
  (4) the second mount compares the re-read directory with the mounted state; a disagreement refuses and states,
      adopting neither side.

  A1  TestA1AnalyzerKnownAnswer / TestA1NoSilentLoss  the measurement's repro (fresh disk, boot at once, the disk
      read back; loads none and dd alternating) over 56 boots of the repaired body with the observer (the
      measurement's instrument re-seated, planning/evidence/C7-MAINT-LOST-RECORD-ROW-REPAIR/observer.patch):
      zero rows answered as recorded and then missing; every boot busy past the OLD bound either completed or
      refused and said so. The analyzer is first shown to find the six known losses in the measurement's own
      archive. PLANT_LRR_PERSIST_DISCARDED (persist_entry's results discarded again, a held-busy directory
      write) -> the row answered as recorded is missing -> A1's check reds.
  A2  TestA2FsyncTellsTheTruth  PLANT_LRR_FSYNC_FLUSH_FAILS (the served barrier's flush meets a device held busy
      past the bound) -> the program receives -EIO from fdatasync and fsync; the clean boot -> 0.
      PLANT_LRR_FSYNC_ZERO (fsync answering 0 regardless) -> A2's check reds.
  A3  TestA3BusyVsAbsent  no disk -> DISK: ABSENT as fast as the unmodified body; PLANT_LRR_BSY_HELD (the record
      append's data flush held busy) -> the expiry stated after the 10 s bound, the stage named, the append
      refused. PLANT_LRR_POLL_BOUND (the poll-count bound restored) and PLANT_LRR_ABSENT_WAITS (the absent device
      waited for) -> A3's checks red.
  A4  TestA4SecondMountStates  PLANT_LRR_DIR_DISAGREES (the on-disk record entry set one sector behind the mounted
      state before the re-mount) -> the re-mount refuses and states both lengths; the disk keeps its value and no
      later write takes either side. A clean boot's re-mount is silent and the clean serial equals the unmodified
      body's line for line. PLANT_LRR_REMOUNT_ADOPTS (the pre-repair silent re-read) -> A4's check reds.
  A5  (the ledger: test_f01 / test_o01 / test_f01b and the body modules that write the record, run serially by
      the builder) — here: a re-boot on the same disk keeps every row, the three device-discovery rows appended
      and read back, and its re-mount agrees.

The source census runs in main. The boot rows build and boot in the NESTED guest and skip when the pinned guest is
not reachable over SSH; one nested qemu at a time (every boot refuses to start while another runs). The kernel is
booted under a name off the body.img pattern.
"""

import json
import os
import re
import shutil
import statistics
import subprocess
import sys
import tarfile
import tempfile
import time
import unittest

import era_pin
import rebase_pin  # noqa: E402  (REBASE_COMMIT, AWIG-RENAME-BULK)

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, os.pardir))
SRC = os.path.join(ROOT, "src")
BODY = os.path.join(SRC, "awigos", "body")
EVID = os.path.join(ROOT, "planning", "evidence", "C7-MAINT-LOST-RECORD-ROW-REPAIR")
MEASURE = os.path.join(ROOT, "planning", "evidence", "C7-MAINT-LOST-RECORD-ROW-MEASURE")
# C9-MAINT-1 A3: the measurement's instrument, re-cut for this tree. It differs from the original
# (os.path.join(EVID, "observer.patch"), byte-unchanged) ONLY in serial.c hunk 3's trailing context, which
# now reads the C9 P2b screen mirror after the COM1 write; every + line, so what it measures, is the same.
OBSERVER_PATCH = os.path.join(ROOT, "tests", "fixtures", "c7_maint_lost_record_observer_rebased.patch")
ARCHIVE = os.path.join(MEASURE, "scratch", "guest-runs-and-test-trails.tgz")

# the unmodified body this unit started from (HEAD before its first edit): A3's "as fast as today", A4's
# "silent as today", and the census controls read it from git.
BASE_COMMIT = "1a2877efd9c23e225b55d85a40e76c77400f2d09"
AS_TODAY_COMMIT = rebase_pin.REBASE_COMMIT   # AWIG-RENAME-BULK (class E): the guest boots that compare with 'the unmodified body' use the rebase commit

TSC_HZ = 1992.002e6          # the pinned guest's TSC (dmesg "tsc: Detected 1992.002 MHz"); the nested TCG rdtsc reads it
OLD_BOUND_POLLS = 2000000    # the pre-repair ATA_SPIN (ata.c:42 at BASE_COMMIT): a poll count
BOUND_S = 10                 # the repair's time bound (plan §1, mtr's headroom; archi :5009)
EIO = 0xFFFFFFFFFFFFFFFB     # -EIO as the served answer (a 64-bit two's complement)


def _read(path):
    with open(path, encoding="utf-8") as f:
        return f.read()


def _git_ok():
    try:
        r = subprocess.run(["git", "-C", ROOT, "cat-file", "-e", BASE_COMMIT + "^{commit}"],
                           capture_output=True, timeout=20)
        return r.returncode == 0
    except Exception:
        return False


_GIT_OK = _git_ok()


def _base_file(rel):
    return era_pin.text_at(BASE_COMMIT, "src/awigos/body/%s" % rel)   # BASE_COMMIT is flat-era: era_pin finds either layout


def _preprocess(text, defines=()):
    """The C source as the compiler sees it with these macros (comments gone, plant blocks resolved)."""
    d = tempfile.mkdtemp()
    try:
        p = os.path.join(d, "unit.c")
        with open(p, "w", encoding="utf-8") as f:
            f.write(text)
        cmd = ["gcc", "-E", "-P", "-I", BODY, "-DWORKER_IMG_SHA256HEX=\"00\""] + ["-D" + m for m in defines] + [p]
        return subprocess.run(cmd, capture_output=True, text=True, timeout=60, check=True).stdout
    finally:
        shutil.rmtree(d, ignore_errors=True)


BODYFS_CALLS = ("ata_flush", "ata_write_sector", "persist_entry", "persist_super")
SERVE_CALLS = ("ata_flush", "fs_record_append", "fs_record_write_at", "fs_nrec_append", "fs_durable_write",
               "fs_swap_rename", "fs_blob_write_once", "fs_remove", "fs_mkdir", "fs_rename", "fs_marker_write")


def discarded_calls(code, names):
    """Every call to one of `names` whose result is thrown away: the call is a whole statement (after ; { } or
    an if(...)/else with no braces) or is cast to void. A call used in a condition, an assignment or a return is
    checked. Returns [(name, the line)]."""
    found = []
    for m in re.finditer(r"\b(%s)\s*\(" % "|".join(names), code):
        before = code[:m.start()].rstrip()
        if before.endswith("(void)"):
            found.append((m.group(1), code[code.rfind("\n", 0, m.start()) + 1:code.find("\n", m.start())].strip()))
            continue
        prev = before[-1:] if before else ";"
        word = re.search(r"(\w+)$", before)
        label = prev == ":" and re.search(r"(\bcase\b[^:?;{}]*|\bdefault\s*)\:$", before)   # not a ternary's ':'
        if prev in ";{})" or label or (word and word.group(1) == "else"):
            if word and word.group(1) in ("int", "void", "static", "uint32_t", "uint64_t"):
                continue                        # a declaration or definition, not a call
            found.append((m.group(1), code[code.rfind("\n", 0, m.start()) + 1:code.find("\n", m.start())].strip()))
    return found


def _func(code, head):
    body = code[code.index(head):]
    return body[:body.index("\n}\n") + 3]


# ── the census: no disk result is thrown away (main; no guest) ──────────────────────────────────────────────────
class TestSourceCensus(unittest.TestCase):
    def test_bodyfs_throws_away_no_write_or_flush_result(self):
        code = _preprocess(_read(os.path.join(BODY, "bodyfs.c")))
        self.assertEqual(discarded_calls(code, BODYFS_CALLS), [],
                         "every directory/superblock/data write and flush result is checked (arms 1, 2)")

    @unittest.skipUnless(_GIT_OK, "SKIP NO-GIT: the census control reads the unmodified body from git")
    def test_control_the_census_finds_the_discards_the_repair_removed(self):
        old = discarded_calls(_preprocess(_base_file("bodyfs.c")), BODYFS_CALLS)
        names = [n for n, _l in old]
        self.assertGreaterEqual(names.count("ata_flush"), 7, "the seven measured flush sites + the two persists")
        self.assertGreaterEqual(names.count("persist_entry"), 8, "every persist_entry call was a bare statement")

    def test_serve_throws_away_no_fs_or_flush_result(self):
        src = _read(os.path.join(BODY, "serve.c"))
        for defines in ((), ("GATE_ON_BODY",)):
            self.assertEqual(discarded_calls(_preprocess(src, defines), SERVE_CALLS), [],
                             "no serve.c caller discards an fs primitive or flush result (%s)" % (defines,))

    @unittest.skipUnless(_GIT_OK, "SKIP NO-GIT: the census control reads the unmodified body from git")
    def test_control_the_serve_census_finds_the_old_sites(self):
        base = _base_file("serve.c")
        plain = [n for n, _l in discarded_calls(_preprocess(base), SERVE_CALLS)]
        for n in ("fs_record_append", "fs_blob_write_once", "ata_flush", "fs_remove"):
            self.assertIn(n, plain, "the P3b-4b file act discarded %s" % n)
        gated = [n for n, _l in discarded_calls(_preprocess(base, ("GATE_ON_BODY",)), SERVE_CALLS)]
        self.assertGreaterEqual(gated.count("fs_blob_write_once"), 2, "the /rec/trail snapshot too")
        self.assertGreaterEqual(gated.count("fs_remove"), 2, "the O_TRUNC staging reset too")

    def test_the_record_pen_write_answers_its_refusal(self):
        code = _read(os.path.join(BODY, "serve.c"))       # the raw source: SI_FD_REC is a macro name
        i = code.index("g_fds[wi].kind == SI_FD_REC)")
        branch = code[i:code.index("SI_FD_NREC", i)]
        self.assertIn("serve_fs_refusal(rrc)", branch, "a refused /rec/record append answers an error, not the length")

    def test_fsync_answers_eio_when_the_flush_did_not_complete(self):
        code = _preprocess(_read(os.path.join(BODY, "serve.c")))
        act = _func(code, "static uint64_t serve_file_act(")
        self.assertIn("return (fl == 0) ? 0 : ((uint64_t)(-5));", act.replace("SERVE_EIO", "((uint64_t)(-5))"))
        self.assertNotIn("ata_flush(); return 0;", act)

    def test_one_refusal_value_in_both_files(self):
        self.assertIn("#define BFS_REFUSED_IO (-5)", _read(os.path.join(BODY, "bodyfs.c")))
        sv = _read(os.path.join(BODY, "serve.c"))
        self.assertRegex(sv, r"#define BFS_REFUSED_IO\s+\(-5\)")
        self.assertRegex(sv, r"#define SERVE_EIO\s+\(\(uint64_t\)\(-5\)\)")

    def test_the_wait_is_bounded_by_time_not_by_polls(self):
        src = _read(os.path.join(BODY, "ata.c"))
        self.assertRegex(src, r"#define ATA_BUSY_BOUND_S\s+10u")
        wait = _func(_preprocess(src), "static int ata_wait(")
        self.assertIn("ata_clock_s()", wait, "the wait reads the recording clock")
        self.assertIsNone(re.search(r"<\s*\d{5,}", wait), "no loop bounded by a poll-count literal")
        self.assertIn("rtc_read(&w)", _func(_preprocess(src), "static uint64_t ata_clock_s("))

    @unittest.skipUnless(_GIT_OK, "SKIP NO-GIT: the control reads the unmodified body from git")
    def test_control_the_old_wait_was_a_poll_count(self):
        old = _preprocess(_base_file("ata.c"))
        self.assertRegex(_func(old, "static int ata_wait_ready("), r"<\s*2000000u")

    def test_the_absent_answer_comes_before_any_wait(self):
        present = _func(_preprocess(_read(os.path.join(BODY, "ata.c"))), "int ata_present(void) {")
        self.assertLess(present.index("return 0;"), present.index("ata_wait("),
                        "a floating or empty bus answers absent before the time bound is ever spent")

    def test_the_second_mount_compares_and_never_adopts(self):
        code = _preprocess(_read(os.path.join(BODY, "bodyfs.c")))
        mount = _func(code, "int fs_mount(void) {")
        self.assertIn("if (g_mounted) { return fs_remount_compare(); }", mount)
        cmp_ = _func(code, "static int fs_remount_compare(void) {")
        self.assertNotIn("&g_super", cmp_.split("memcmp")[0], "the re-read never lands in the mounted superblock")
        self.assertNotRegex(cmp_, r"ata_read_sector\([^;]*g_dir", "the re-read never lands in the mounted directory")
        self.assertIn("g_diverged = 1;", cmp_)

    def test_the_record_format_does_not_move(self):
        disk = _read(os.path.join(BODY, "disk.h"))
        for line in ('#define BFS_MAGIC       "BODYFS02"', "#define BFS_VERSION     2u",
                     "#define BFS_ENTRY_SIZE  256u", "#define BFS_DIR_SECTORS 1024u",
                     "#define RECK_MAGIC 0x5245434Bu"):
            self.assertIn(line, disk)

    def test_every_plant_exists(self):
        ata, bfs, sv = (_read(os.path.join(BODY, f)) for f in ("ata.c", "bodyfs.c", "serve.c"))
        for plant, where in (("PLANT_LRR_POLL_BOUND", ata), ("PLANT_LRR_ABSENT_WAITS", ata),
                             ("PLANT_LRR_BSY_HELD", bfs), ("PLANT_LRR_PERSIST_DISCARDED", bfs),
                             ("PLANT_LRR_DIR_DISAGREES", bfs), ("PLANT_LRR_REMOUNT_ADOPTS", bfs),
                             ("PLANT_LRR_FSYNC_FLUSH_FAILS", sv), ("PLANT_LRR_FSYNC_ZERO", sv)):
            self.assertIn(plant, where, plant)


# ── the A1 analyzer: one boot's trail + its disk read back ──────────────────────────────────────────────────────
_AL = re.compile(r"^@L A (\w) #(\w+) lba=(\w+) rc=(-?\d) stage=(\w+) why=(\w+) s1=(\w+) s2=(\w+) st=(\w+) cy=(\w+)")
_RA = re.compile(r"^@L RA off=(\w+) start=(\w+) (?:span=\w+ )?seq=(\w+) n=(\w+)(?: data_fl=\S+)?(?: rc=(-?\d))?")
_PE = re.compile(r"^@L PE idx=(\w+) sec=\w+ name=(\S*) type=\w+ present=(\w+) len=(\w+) wr=(-?\d) fl=(-?\d|n)")
_PS = re.compile(r"^@L PS next_free=(\w+) wr=(-?\d) fl=(-?\d|n)")


def rec_from_measurement_text(text):
    """The measurement's read_record.py text -> this module's record shape (record start/len, rows within the
    directory length, rows beyond it). Only the fixed record is carried; the archive lists no slot indexes."""
    out = {"rows": [], "beyond": [], "slots": None}
    m = re.search(r"^entry record\s+type=\d+ start=(\d+) len=(\d+) cap=(\d+)", text, re.M)
    if not m:
        return out
    start, length = int(m.group(1)), int(m.group(2))
    out["record"] = {"start": start, "len": length, "cap": int(m.group(3))}
    for r in re.finditer(r"^rec\[\d+\] sector=(\d+) seq=(\d+) len=(\d+)", text, re.M):
        row = {"sector": int(r.group(1)), "seq": int(r.group(2)), "n": int(r.group(3))}
        (out["rows"] if row["sector"] < start + length // 512 else out["beyond"]).append(row)
    return out


def analyze(trail, rec):
    """One boot. LOST = an append answered as recorded (rc=0, or the old instrument's unconditional line) whose row
    is not in the record the disk defines at the end: overwritten (another row at its sector, or a later append
    answered at the same offset) or beyond the directory length. DIR-TRUTH = a slot whose last persist succeeded
    disagrees with the disk. Also: the waits past the OLD poll bound and their outcome, and every expiry stated."""
    lines = trail.replace("\r", "").splitlines()
    ops = [m for m in (_AL.match(l) for l in lines) if m]
    old_bound = [m for m in ops if int(m.group(7), 16) > OLD_BOUND_POLLS or int(m.group(8), 16) > OLD_BOUND_POLLS]
    failed = [m for m in ops if m.group(4) == "-1"]
    expiries = sum(1 for l in lines if l.startswith("@L EXPIRE"))
    stated = sum(1 for l in lines if l.startswith("ATA: EXPIRED"))
    refusals = [l for l in lines if l.startswith("BODYFS: REFUSED") or l.startswith("BODYFS: REMOUNT")]
    appends = []
    for l in lines:
        m = _RA.match(l)
        if m and (m.group(5) is None or m.group(5) == "0"):
            appends.append({"off": int(m.group(1), 16), "sector": int(m.group(2), 16),
                            "seq": int(m.group(3), 16), "n": int(m.group(4), 16)})
    lost = []
    record = rec.get("record")
    rows = {r["sector"]: r for r in rec.get("rows", [])}
    for i, a in enumerate(appends):
        if any(b["off"] == a["off"] for b in appends[i + 1:]):
            lost.append(("overwritten-by-a-later-append", a)); continue
        r = rows.get(a["sector"])
        if record is None or a["sector"] >= record["start"] + record["len"] // 512:
            lost.append(("beyond-the-length", a)); continue
        if r is None or r["seq"] != a["seq"] or r["n"] != a["n"]:
            lost.append(("overwritten", a))
    truth = []
    if rec.get("slots") is not None:
        slots = {s["idx"]: s for s in rec["slots"]}
        last = {}
        for l in lines:
            m = _PE.match(l)
            if m:
                last[int(m.group(1), 16)] = (m.group(2), int(m.group(3), 16), int(m.group(4), 16),
                                             m.group(5) == "0" and m.group(6) == "0")
        for idx, (name, present, length, ok) in last.items():
            if not ok:
                continue
            s = slots.get(idx)
            if present and (s is None or s["len"] != length or s["name"][:39] != name):
                truth.append(("slot", idx, name, length, s))
            if not present and s is not None:
                truth.append(("slot-freed", idx, name, s))
        ps = [m for m in (_PS.match(l) for l in lines) if m]
        if ps and ps[-1].group(2) == "0" and ps[-1].group(3) == "0" and int(ps[-1].group(1), 16) != rec["next_free"]:
            truth.append(("next_free", int(ps[-1].group(1), 16), rec["next_free"]))
    max_polls = max([max(int(m.group(7), 16), int(m.group(8), 16)) for m in ops] or [0])
    max_s = max([int(m.group(10), 16) / TSC_HZ for m in ops] or [0.0])
    rp = [l.split(": ", 1)[1] for l in lines if l.startswith("CHECK RECORD-PEN:")]
    return {
        "ops": len(ops), "failed": len(failed), "expiries": expiries, "stated": stated,
        "old_bound": len(old_bound), "old_bound_failed": sum(1 for m in old_bound if m.group(4) == "-1"),
        "max_polls": max_polls, "max_op_s": round(max_s, 2), "appends": len(appends), "lost": lost,
        "truth": truth, "refusals": refusals, "recordpen": rp[0] if rp else "NONE",
        "halt": any(l.strip() == "BODY-HALT" for l in lines),
    }


def a1_violations(res):
    """The A1 check over one analyzed boot: [] when the boot is sound."""
    v = []
    if res["lost"]:
        v.append("row answered as recorded then missing: %s" % res["lost"])
    if res["truth"]:
        v.append("a confirmed persist disagrees with the disk: %s" % res["truth"])
    if res["stated"] < res["expiries"]:
        v.append("an expiry not stated (%d stated of %d)" % (res["stated"], res["expiries"]))
    if res["old_bound_failed"] and not res["refusals"] and res["stated"] == 0:
        v.append("a wait past the old bound failed with nothing said")
    if not res["halt"]:
        v.append("the boot did not reach BODY-HALT")
    return v


# the six losses the measurement names (FINDINGS A2 table: five rows lost at rec[0]; A3's second shape L1-002-dd)
KNOWN_LOST = {"L1-003-dd", "L1-010-dd", "L2-002-dd", "L2-003-dd", "L2-010-none", "L1-002-dd"}


class TestA1AnalyzerKnownAnswer(unittest.TestCase):
    """The A1 check is shown to find what the measurement found, on the measurement's own 56 instrumented boots."""

    @unittest.skipUnless(os.path.exists(ARCHIVE), "SKIP NO-ARCHIVE: the measurement's boot trails are not present")
    def test_the_analyzer_finds_exactly_the_six_measured_losses(self):
        d = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, d, ignore_errors=True)
        with tarfile.open(ARCHIVE) as t:
            t.extractall(d, members=[m for m in t.getmembers()
                                     if re.match(r"^runs/L[12]-\d+-(none|dd)\.(com2|rec)$", m.name)],
                         filter="data")
        tags = sorted({os.path.basename(p).rsplit(".", 1)[0] for p in os.listdir(os.path.join(d, "runs"))})
        self.assertEqual(len(tags), 56, "the 56 instrumented loop boots")
        lost = set()
        for tag in tags:
            trail = _read(os.path.join(d, "runs", tag + ".com2"))
            rec = rec_from_measurement_text(_read(os.path.join(d, "runs", tag + ".rec")))
            if analyze(trail, rec)["lost"]:
                lost.add(tag)
        self.assertEqual(lost, KNOWN_LOST)


# ── the nested-guest bridge (isolated per-unit scratch; every boot the guest's nested qemu, one at a time) ────────
_KEY = "<HOME><KEYPATH>"
_SSH = ["<SSH-INVOCATION>", "-i", _KEY, "-o", "StrictHostKeyChecking=no", "-o", "UserKnownHostsFile=/dev/null",
        "-o", "ConnectTimeout=15", "-o", "BatchMode=yes", "-o", "LogLevel=ERROR", "<GUEST>"]
_WD = "/tmp/lostrow-repair"
_TESTS_DIR = os.path.dirname(os.path.abspath(__file__))   # tests/: the shared body-boot guard
if _TESTS_DIR not in sys.path:
    sys.path.append(_TESTS_DIR)
import body_boot_guard as _bbg  # noqa: E402  one body boot at a time; cleanup stops only its own


def _guest_reachable():
    try:
        r = subprocess.run(_SSH + ["uname -r; command -v qemu-system-x86_64 >/dev/null && echo QEMU"],
                           capture_output=True, timeout=25)
    except Exception:
        return False
    out = r.stdout.decode(errors="replace")
    return r.returncode == 0 and "6.8.0-134-generic" in out and "QEMU" in out


GUEST = _guest_reachable()

_BOOT_SH = r"""#!/bin/bash
# one nested boot on a fresh record disk (the test_f01 recipe), a kept/reused disk, or no disk; COM1 (+ COM2 for the
# observer) to files; the disk read back as data; the kernel under a name off the body.img pattern.
# usage: lrr_boot.sh <outdir> <tag> <load:none|dd> <disk:disk|nodisk|keep|reuse> <com2:0|1>
G=/tmp/lostrow-repair
OUT=$1; T=$2; LOAD=${3:-none}; DISK=${4:-disk}; C2ON=${5:-0}
cd $G || exit 9
mkdir -p runs
__BODY_BOOT_LOCK__
pgrep -x qemu-system-x86 >/dev/null && { echo BUSY; exit 3; }
K=$G/runs/$T.kern
cp "$OUT/body.img" "$K" || exit 5
D=$G/runs/$T.disk; [ "$DISK" = "keep" ] || [ "$DISK" = "reuse" ] && D=$G/runs/kept.disk
LP=""
if [ "$LOAD" = "dd" ]; then
  ( while true; do dd if=/dev/zero of=$G/load.bin bs=1M count=192 conv=notrunc,fsync status=none; done ) 9>&- &
  LP=$!
  sleep 3
fi
DRV=""
if [ "$DISK" = "disk" ] || [ "$DISK" = "keep" ]; then
  PYTHONPATH=$G/src python3 $G/src/awigos/body/mkdisk.py $D >/dev/null || { echo MKFAIL; [ -n "$LP" ] && kill $LP; exit 4; }
fi
[ "$DISK" != "nodisk" ] && DRV="-drive file=$D,format=raw,if=ide,index=0"
C1=runs/$T.com1; C2=runs/$T.com2; P=$G/runs/$T.pid
rm -f $C1 $C2 $P
S2=""; [ "$C2ON" = "1" ] && S2="-serial file:$C2"
T0=$(date +%s.%N)
setsid timeout --signal=KILL 170 qemu-system-x86_64 -kernel $K $DRV -serial file:$C1 $S2 \
  -display none -no-reboot -m 256 -pidfile $P </dev/null >/dev/null 2>&1 &
QP=$!
HALT=0
for i in $(seq 1 1600); do
  sleep 0.1
  if grep -q 'BODY-HALT' $C1 2>/dev/null; then HALT=1; break; fi
  kill -0 $QP 2>/dev/null || break
done
T1=$(date +%s.%N)
sleep 0.5
__KILL_OWN_P__
wait $QP 2>/dev/null
[ -n "$LP" ] && { kill $LP 2>/dev/null; pkill -P $LP 2>/dev/null; wait $LP 2>/dev/null; rm -f $G/load.bin; }
echo "wall=$(echo "$T1 - $T0" | bc) halt=$HALT" > runs/$T.meta
if [ "$DISK" != "nodisk" ]; then python3 $G/lrr_read.py $D > runs/$T.rec 2>&1; else echo '{}' > runs/$T.rec; fi
[ "$DISK" = "disk" ] && rm -f $D
rm -f $K
echo DONE
""".replace(
    "__BODY_BOOT_LOCK__", _bbg.LOCK_SHELL.strip()).replace(   # one body boot at a time (the guest lock)
    "__KILL_OWN_P__", _bbg.kill_own("$P"))                      # stop only THIS boot's qemu, by its pidfile

_READ_PY = r'''import json, struct, sys
SEC = 512
img = open(sys.argv[1], "rb").read()
ver, bs, dstart, dsecs, datastart, nextfree, total, dcount = struct.unpack_from("<8I", img, 8)
out = {"magic": img[0:8].decode(errors="replace"), "next_free": nextfree, "slots": [], "rows": [], "beyond": []}
rec = None
for i in range(dsecs * 2):
    off = dstart * SEC + i * 256
    name = img[off:off + 128].split(b"\0", 1)[0].decode(errors="replace")
    typ, present, start, length, cap, crc, ao, _r = struct.unpack_from("<8I", img, off + 128)
    if present:
        out["slots"].append({"idx": i, "name": name, "type": typ, "len": length, "start": start, "cap": cap})
        if name == "record":
            rec = (start, length, cap)
if rec:
    start, length, cap = rec
    out["record"] = {"start": start, "len": length, "cap": cap}
    sec, end, inlen = start, start + cap, start + length // SEC
    while sec < end:
        m, n, seq, _r = struct.unpack_from("<4I", img, sec * SEC)
        if m != 0x5245434B:
            break
        payload = img[sec * SEC + 16: sec * SEC + 16 + n]
        row = {"sector": sec, "seq": seq, "n": n, "head": payload[:48].decode(errors="replace")}
        (out["rows"] if sec < inlen else out["beyond"]).append(row)
        sec += (16 + n + SEC - 1) // SEC
print(json.dumps(out))
'''

_SEEDED = {"done": False}
_BUILT = {}
_BOOTS = {}


def _ssh(cmd, timeout=300, inp=None):
    r = subprocess.run(_SSH + [cmd], capture_output=True, timeout=timeout, input=inp)
    return r.returncode, r.stdout.decode(errors="replace"), r.stderr.decode(errors="replace")


def _seed():
    if _SEEDED["done"]:
        return
    rc, _o, e = _ssh("rm -rf %s && mkdir -p %s/src %s/base %s/obs/src %s/runs" % ((_WD,) * 5))
    assert rc == 0, e
    tar = subprocess.run(["tar", "-czf", "-", "--exclude=__pycache__", "-C", SRC, "awigos/body", "awigos/bridge", "awigos/founding"],
                         capture_output=True, timeout=60, check=True).stdout
    rc, _o, e = _ssh("tar -xzf - -C %s/src" % _WD, inp=tar)
    assert rc == 0, e
    if _GIT_OK:
        # AWIG-RENAME-BULK (BASE-PIN class E, ruled): the guest 'as today' base is the REBASE commit (the tree from which the renamed tree began), which
        # prints the new banner and holds the packaged folders; BASE_COMMIT (the flat era, old banner) stays only for the census controls above
        arch = subprocess.run(["git", "-C", ROOT, "archive", "--format=tar", AS_TODAY_COMMIT,
                               "src/awigos/body", "src/awigos/bridge", "src/awigos/founding"], capture_output=True, timeout=60,
                              check=True).stdout
        rc, _o, e = _ssh("tar -xf - -C %s/base" % _WD, inp=arch)
        assert rc == 0, e
    rc, _o, e = _ssh("cat > %s/lrr_boot.sh && chmod +x %s/lrr_boot.sh" % (_WD, _WD), inp=_BOOT_SH.encode())
    assert rc == 0, e
    rc, _o, e = _ssh("cat > %s/lrr_read.py" % _WD, inp=_READ_PY.encode())
    assert rc == 0, e
    _SEEDED["done"] = True


def _seed_observer():
    """The observer: this tree with the measurement's instrument re-seated (applied host-side, never merged)."""
    if _SEEDED.get("obs"):
        return
    _seed()
    d = tempfile.mkdtemp()
    try:
        shutil.copytree(os.path.join(SRC, "awigos", "body"), os.path.join(d, "src", "awigos", "body"),
                        ignore=shutil.ignore_patterns("__pycache__"))
        p = subprocess.run(["patch", "-p0", "-s", "-d", d, "-i", OBSERVER_PATCH], capture_output=True, text=True)
        assert p.returncode == 0, "the observer patch no longer applies to this tree: " + p.stdout + p.stderr
        for sub in ("bridge", "founding"):
            shutil.copytree(os.path.join(SRC, "awigos", sub), os.path.join(d, "src", "awigos", sub),
                            ignore=shutil.ignore_patterns("__pycache__"))
        tar = subprocess.run(["tar", "-czf", "-", "-C", os.path.join(d, "src"), "awigos/body", "awigos/bridge", "awigos/founding"],
                             capture_output=True, timeout=60, check=True).stdout
    finally:
        shutil.rmtree(d, ignore_errors=True)
    rc, _o, e = _ssh("tar -xzf - -C %s/obs/src" % _WD, inp=tar)
    assert rc == 0, e
    _SEEDED["obs"] = True


def _build(tree, fault=""):
    """tree: 'src' (this body), 'base' (the unmodified body) or 'obs' (the observer). Returns the guest outdir."""
    _seed()
    if tree == "obs":
        _seed_observer()
    key = (tree, fault)
    if key not in _BUILT:
        out = "%s/out-%s-%s" % (_WD, tree, fault or "clean")
        bdir = "src/awigos/body"   # the 'base' tree is the REBASE commit (packaged), AWIG-RENAME-BULK class E
        rc, _o, e = _ssh("bash %s/%s/%s/build.sh %s/%s/%s %s %s > %s.log 2>&1 || { tail -20 %s.log >&2; exit 1; }"
                         % (_WD, tree if tree != "src" else ".", bdir, _WD, tree if tree != "src" else ".", bdir, out, fault,
                            out, out), timeout=300)
        if rc != 0:
            raise AssertionError("guest build failed (%s %s): %s" % (tree, fault, e))
        _BUILT[key] = out
    return _BUILT[key]


def _host_mem_ok():
    for _ in range(40):
        with open("/proc/meminfo") as f:
            av = [int(l.split()[1]) for l in f if l.startswith("MemAvailable:")][0]
        if av >= 1500000:
            return
        time.sleep(15)
    raise AssertionError("host MemAvailable stayed below 1.5 GiB; not starting a nested boot")


def _boot(out, tag, load="none", disk="disk", com2=False):
    if tag in _BOOTS:
        return _BOOTS[tag]
    _host_mem_ok()
    rc, o, e = _ssh("%s/lrr_boot.sh %s %s %s %s %d" % (_WD, out, tag, load, disk, 1 if com2 else 0), timeout=420 + _bbg.LOCK_WAIT_S)
    if "BUSY" in o:
        raise AssertionError("another nested qemu is running on the guest; one boot at a time")
    if rc != 0 or "DONE" not in o:
        raise AssertionError("boot %s failed rc=%d %s %s" % (tag, rc, o[-300:], e[-300:]))
    _rc, com1, _e = _ssh("cat %s/runs/%s.com1" % (_WD, tag), timeout=60)
    _rc, com2t, _e = _ssh("cat %s/runs/%s.com2 2>/dev/null" % (_WD, tag), timeout=60)
    _rc, recj, _e = _ssh("cat %s/runs/%s.rec" % (_WD, tag), timeout=60)
    _rc, meta, _e = _ssh("cat %s/runs/%s.meta" % (_WD, tag), timeout=60)
    wall = float(re.search(r"wall=([\d.]+)", meta).group(1))
    res = {"com1": com1.replace("\r", ""), "com2": com2t.replace("\r", ""), "rec": json.loads(recj or "{}"),
           "wall": wall, "halt": "halt=1" in meta}
    _BOOTS[tag] = res
    return res


def tearDownModule():
    if GUEST:
        subprocess.run(_SSH + [_bbg.kill_own_under(_WD + "/runs", "*.pid") + "; "
                               "rm -f %s/runs/*.disk %s/runs/*.kern %s/load.bin; true" % (_WD, _WD, _WD)],
                       capture_output=True, timeout=30)
        # remove this module's OWN scratch folder, by its exact path, its boots stopped first [C7-MAINT-BODY-TEST-SCRATCH-FOLLOW-ON]
        subprocess.run(_SSH + [_bbg.remove_own(_WD)], capture_output=True, timeout=120)


# ── the checks each acceptance applies to a boot (each shown to red under its plant) ────────────────────────────
def _serve_answers(serial, num):
    return [int(m.group(1), 16) for m in re.finditer(r"^SERVE-ROW seq=0x\w+ num=0x%08x cat=0x\w+ arg=0x\w+ ans=0x(\w+)"
                                                     % num, serial, re.M)]


def fsync_truthful(serial):
    """A2: the served fdatasync (0x4b) and fsync (0x4a) answer -EIO when their flush expired, 0 when it completed."""
    flush_expired = len(re.findall(r"^ATA: EXPIRED op=flush", serial, re.M))
    want = EIO if flush_expired >= 2 else 0
    got = _serve_answers(serial, 0x4b) + _serve_answers(serial, 0x4a)
    return len(got) == 2 and all(a == want for a in got)


def _waited_s(serial, op):
    m = re.search(r"^ATA: EXPIRED op=%s wait=\w+ lba=0x\w+ status=0x\w+ waited=0x(\w+)s" % op, serial, re.M)
    return int(m.group(1), 16) if m else None


def busy_bound_honoured(boot):
    """A3 (busy): the held device is waited for PAST the time bound (the body's clock AND the host's wall), the
    expiry is stated, the stage named, the append refused."""
    s = boot["com1"]
    w = _waited_s(s, "flush")
    return (w is not None and w >= BOUND_S and boot["wall"] >= BOUND_S
            and "BODYFS: REFUSED entry=record stage=data-flush" in s
            and "CHECK RECORD-PEN: FAIL" in s and "ACTS: FAIL" in s)


def absent_fast(boots, base_boots):
    """A3 (absent): every no-disk boot says DISK: ABSENT and none waits: within 1 s of the unmodified body's median."""
    if not all("DISK: ABSENT" in b["com1"] and "ATA: EXPIRED" not in b["com1"] for b in boots):
        return False
    return statistics.median(b["wall"] for b in boots) <= statistics.median(b["wall"] for b in base_boots) + 1.0 \
        and max(b["wall"] for b in boots) < BOUND_S


def remount_stated(boot):
    """A4: the re-mount states the record entry's disagreement (both lengths) and refuses; the disk keeps its own
    value (nothing written back); no later write takes either side."""
    s, rec = boot["com1"], boot["rec"]
    m = re.search(r"^BODYFS: REMOUNT DISAGREES slot=0x\w+ entry=record mounted\.present=0x\w+ mounted\.len=0x(\w+) "
                  r"disk\.present=0x\w+ disk\.len=0x(\w+) -- refused, neither side adopted$", s, re.M)
    if not m or m.group(1) == m.group(2) or "BODYFS: REMOUNT REFUSED" not in s:
        return False
    if rec.get("record", {}).get("len") != int(m.group(2), 16):
        return False                                     # the disk's value is what the disk still holds
    return ("DEVICE-DISCOVERY: [append-FAIL]" in s
            and "BODYFS: REFUSED entry=record stage=remount-disagreed" in s)


# C9-P3g0e RE-POINT (documented flip, A0-named): the scan also writes the OTHER mass-storage controllers' two rows (pci-stor, pci-stor-caps); every boot
# here has a disk on the IDE bus, so each now writes them and they are set aside with the scan's other kinds (the NVMe kinds are not here: no boot here has one).
_P3G0C_KINDS = ("fw-map", "fw-map-range", "fw-root", "fw-root-table", "fw-table", "fw-dsdt", "fw-dmar", "fw-dmar-unit",
                "fw-dmar-scope", "fw-dmar-rmrr", "fw-madt", "fw-madt-count", "fw-ioapic", "fw-iso", "pci-fn", "pci-pirq",
                "pci-walk", "pci-xhci", "pci-xhci-bar", "pci-xhci-caps", "pci-stor", "pci-stor-caps", "owed")


def _scan_rows_read_back(serial):
    """how many of the firmware-table scan's rows (C9-P3g0c) the serial prints as appended and read back."""
    return len(re.findall(r'^DEVICE-DISCOVERY: \{"payload":\{"kind":"device-discovery","device":"(?:' + "|".join(_P3G0C_KINDS)
                          + r')".*\[readback=ok\]$', serial, re.M))


_VARIES = (
    re.compile(r"^(WALLCLOCK|ENTROPY-A|ENTROPY-B): "),
    # C8 P19b (i) RE-POINT, board :5282: all three discovery rows print the new JSON shape (archi
    # :5251), which BASE_COMMIT's frozen tree never produces (test_the_clean_serial_equals... below
    # compares src against base) — set all three aside here, exactly as test_o01b.py now does.
    # matches EITHER shape: the new JSON row (this tree) or the old bare-text row (BASE_COMMIT, which
    # emits it forever) — both must be set aside for a cross-tree comparison to see identical line sets
    # (the same fix as test_o01b.py's own _VARIES, board :5282).
    re.compile(r'^DEVICE-DISCOVERY: (\{"payload":\{"kind":"device-discovery","device":"(block|network|clock)"'
               r'|device-discovery device=(block|network|clock))'),
    re.compile(r"^SERVE-ROW seq=0x[0-9a-f]+ num=0x000000e4 "),
    re.compile(r"^PMM: init, free frames="),
    # C9-P3g0c RE-POINT (documented flip, A0-named): the firmware-table scan's printed rows and its summary block, a block
    # the frozen base predates and whose addresses are the boot's own (two boots of one image need not agree on them);
    # set aside only for the scan's own row kinds and the summary prefix, as test_o01b.py does.
    re.compile(r'^(P3G0C-SUMMARY: |DEVICE-DISCOVERY: \{"payload":\{"kind":"device-discovery","device":"(' + "|".join(_P3G0C_KINDS) + r')")'),
)


# C9-P3g0c RE-POINT (documented flip): the answer of the served append-open of the record file (num 0x101, flags 0x80441) is
# the record's own position, which grows by the rows the firmware-table scan appends; only that field of that one row shape is
# set aside (as test_o01b.py does), so a changed row elsewhere still reds.
_RECORD_POSITION = re.compile(r"^(SERVE-ROW seq=0x[0-9a-f]+ num=0x00000101 cat=0x00000003 arg=0x0000000000080441 ans=)0x[0-9a-f]+( .*)$")


def _stable(serial):
    return [_RECORD_POSITION.sub(r"\1<record-position>\2", ln) for ln in serial.splitlines()
            if not any(p.search(ln) for p in _VARIES)]


# C9-MAINT-1 (planning/exec/C9-MAINT-1-THE-FROZEN-BASE-COMPARISONS-LEARN-THE-LATER-LINES.md A1): THE EXPECTED
# DIFFERENCES between this tree's boot and BASE_COMMIT's frozen body. Each is a line a LATER unit added to every
# boot on purpose: (anchored full line, the cause, the evidence that attributed it). Applied by _frozen_base_pair
# ONLY at the frozen-base comparison (test_the_clean_serial_equals_the_unmodified_bodys_line_for_line), NEVER
# inside _stable, because _stable also serves the same-tree observer comparisons and the control, where an
# extra line is a real difference.
_MAINT1_DIFFS = "planning/evidence/C9-MAINT-1-THE-FROZEN-BASE-COMPARISONS-LEARN-THE-LATER-LINES/DIFFS.txt"
FROZEN_BASE_EXPECTED = (
    (r"^VMX: cpuid=0 featctl=none$", "C9-P3b-THE-BODY-SEES-VMX, commit c38cc6fe6", _MAINT1_DIFFS),
    (r"^BOX: none \(no guest module\)$", "C9-P3c-THE-CLOCK-SERVED-TO-A-BOXED-GUEST, commit c1b7bf425", _MAINT1_DIFFS),
)


def _frozen_base_pair(tree, frozen, expected=FROZEN_BASE_EXPECTED):
    """(tree, frozen) as two line lists, with each EXPECTED line removed from the TREE side once, and only when
    the FROZEN side holds no such line. Nothing is ever removed from the frozen side; a second copy on the tree
    side, the line with any other text, or the line present on the frozen side as well all stay and red."""
    tree, frozen = list(tree), list(frozen)
    for pattern, _cause, _evidence in expected:
        if any(re.fullmatch(pattern, ln) for ln in frozen):
            continue
        for i, ln in enumerate(tree):
            if re.fullmatch(pattern, ln):
                del tree[i]
                break
    return tree, frozen


# ── A2 ──────────────────────────────────────────────────────────────────────────────────────────────────────────
@unittest.skipUnless(GUEST, "SKIP BODY-BOOT: needs the pinned guest (6.8.0-134) + nested qemu over SSH -p 2222")
class TestA2FsyncTellsTheTruth(unittest.TestCase):
    def test_a_completed_flush_answers_zero(self):
        s = _boot(_build("src"), "a2-clean")["com1"]
        self.assertEqual(_serve_answers(s, 0x4b), [0])
        self.assertEqual(_serve_answers(s, 0x4a), [0])
        self.assertTrue(fsync_truthful(s))

    def test_a_flush_that_did_not_complete_answers_eio(self):
        s = _boot(_build("src", "PLANT_LRR_FSYNC_FLUSH_FAILS"), "a2-flushfails")["com1"]
        self.assertEqual(len(re.findall(r"^ATA: EXPIRED op=flush", s, re.M)), 2, "both barriers' flushes expired")
        self.assertEqual(_serve_answers(s, 0x4b), [EIO], "fdatasync -> -EIO")
        self.assertEqual(_serve_answers(s, 0x4a), [EIO], "fsync -> -EIO")
        self.assertTrue(fsync_truthful(s))
        self.assertIn("BODY-HALT", s)

    def test_plant_fsync_answering_zero_regardless_reds(self):
        s = _boot(_build("src", "PLANT_LRR_FSYNC_ZERO"), "a2-zero")["com1"]
        self.assertEqual(len(re.findall(r"^ATA: EXPIRED op=flush", s, re.M)), 2)
        self.assertFalse(fsync_truthful(s), "A2's check reds when fsync answers 0 over a failed flush")


# ── A3 ──────────────────────────────────────────────────────────────────────────────────────────────────────────
@unittest.skipUnless(GUEST, "SKIP BODY-BOOT: needs the pinned guest + nested qemu")
class TestA3BusyVsAbsent(unittest.TestCase):
    def _absent(self, tree, fault, n, prefix):
        out = _build(tree, fault)
        return [_boot(out, "%s-%d" % (prefix, i), disk="nodisk") for i in range(n)]

    @unittest.skipUnless(_GIT_OK, "SKIP NO-GIT: 'as fast as today' boots the unmodified body from git")
    def test_no_disk_is_absent_as_fast_as_the_unmodified_body(self):
        mine = self._absent("src", "", 3, "a3-nodisk")
        base = self._absent("base", "", 3, "a3-nodisk-base")
        self.assertTrue(absent_fast(mine, base), [b["wall"] for b in mine] + [b["wall"] for b in base])

    @unittest.skipUnless(_GIT_OK, "SKIP NO-GIT: the comparison boots the unmodified body from git")
    def test_plant_absent_waits_reds(self):
        base = self._absent("base", "", 3, "a3-nodisk-base")
        planted = self._absent("src", "PLANT_LRR_ABSENT_WAITS", 1, "a3-absentwaits")
        self.assertGreaterEqual(planted[0]["wall"], BOUND_S)
        self.assertFalse(absent_fast(planted, base), "A3's absent check reds when the absent device is waited for")

    def test_a_device_busy_past_the_bound_is_a_stated_refused_failure(self):
        b = _boot(_build("src", "PLANT_LRR_BSY_HELD"), "a3-bsyheld")
        self.assertTrue(busy_bound_honoured(b), (b["wall"], [l for l in b["com1"].splitlines()
                                                              if "EXPIRED" in l or "REFUSED" in l]))
        self.assertIn("BODY-HALT", b["com1"], "the refused append propagates; the boot runs on to its end")

    def test_plant_poll_count_bound_reds(self):
        b = _boot(_build("src", "PLANT_LRR_POLL_BOUND"), "a3-pollbound")
        self.assertIsNotNone(_waited_s(b["com1"], "flush"), "the planted expiry is stated")
        self.assertFalse(busy_bound_honoured(b), "A3's busy check reds when the bound is a poll count")


# ── A4 ──────────────────────────────────────────────────────────────────────────────────────────────────────────
@unittest.skipUnless(GUEST, "SKIP BODY-BOOT: needs the pinned guest + nested qemu")
class TestA4SecondMountStates(unittest.TestCase):
    def test_a_disagreeing_re_mount_refuses_and_states_adopting_neither(self):
        b = _boot(_build("src", "PLANT_LRR_DIR_DISAGREES"), "a4-disagree")
        self.assertTrue(remount_stated(b), [l for l in b["com1"].splitlines() if "BODYFS" in l])
        self.assertIn("BODY-HALT", b["com1"])

    def test_plant_the_silent_re_read_reds(self):
        b = _boot(_build("src", "PLANT_LRR_REMOUNT_ADOPTS"), "a4-adopts")
        self.assertNotIn("BODYFS: REMOUNT", b["com1"])
        self.assertFalse(remount_stated(b), "A4's check reds when the re-mount silently adopts the disk")

    def test_an_agreeing_re_mount_is_silent(self):
        s = _boot(_build("src"), "a2-clean")["com1"]
        self.assertNotIn("BODYFS:", s)
        self.assertNotIn("ATA: EXPIRED", s)
        self.assertIn("NS-ACTS: PASS", s)

    @unittest.skipUnless(_GIT_OK, "SKIP NO-GIT: 'as today' boots the unmodified body from git")
    def test_the_clean_serial_equals_the_unmodified_bodys_line_for_line(self):
        mine = _stable(_boot(_build("src"), "a2-clean")["com1"])
        base = _stable(_boot(_build("base"), "a4-clean-base")["com1"])
        self.assertGreater(len(mine), 100, "a whole boot was compared")
        self.assertEqual(*_frozen_base_pair(mine, base))

    def test_control_the_comparison_sees_a_changed_line(self):
        s = _boot(_build("src"), "a2-clean")["com1"]
        self.assertNotEqual(_stable(s), _stable(s.replace("NS-ACTS: PASS", "NS-ACTS: PASZ", 1)))


# ── A5 (here: the re-boot keeps every row) ─────────────────────────────────────────────────────────────────────
@unittest.skipUnless(GUEST, "SKIP BODY-BOOT: needs the pinned guest + nested qemu")
class TestA5RebootKeepsTheRows(unittest.TestCase):
    def test_a_re_boot_keeps_every_row_and_appends_the_three_discovery_rows(self):
        out = _build("src")
        first = _boot(out, "a5-first", disk="keep")
        again = _boot(out, "a5-again", disk="reuse")
        s = again["com1"]
        self.assertIn("ACTS: PERSISTED", s)
        # C8 P19b (i) RE-POINT, board :5282: the row now prints as JSON (archi :5251) —
        # `{"payload":{"kind":"device-discovery","device":"<dev>",...}} [readback=ok]`.
        self.assertEqual(len(re.findall(
            r'^DEVICE-DISCOVERY: \{"payload":\{"kind":"device-discovery","device":"(?:block|network|clock)".*\[readback=ok\]$',
            s, re.M)), 3)
        self.assertNotIn("BODYFS:", s, "the re-boot's re-mount agrees and nothing was refused")
        self.assertNotIn("ATA: EXPIRED", s)
        n1 = len(first["rec"]["rows"])
        heads = [r["head"] for r in again["rec"]["rows"]]
        k1, k2 = _scan_rows_read_back(first["com1"]), _scan_rows_read_back(s)   # C9-P3g0c: the scan's rows are a second family
        self.assertGreater(k2, 0, "the re-boot's scan rows rode the record")
        self.assertEqual(len(again["rec"]["rows"]), n1 + 4 + k2, "the first boot's rows + three discovery rows + p3b4b + the scan's rows")
        self.assertEqual(again["rec"]["beyond"], [], "no row stands beyond the record's length")
        # "head" is the row's first 48 raw bytes (_READ_PY); the JSON shape's kind marker sits well
        # within that window regardless of which device the row names.
        self.assertEqual(sum(1 for h in heads if '"kind":"device-discovery"' in h), 6 + k1 + k2)


# ── A1 ──────────────────────────────────────────────────────────────────────────────────────────────────────────
A1_BOOTS = 56          # at least the measurement's 56 instrumented boots (plan A1)


@unittest.skipUnless(GUEST, "SKIP BODY-BOOT: needs the pinned guest + nested qemu")
class TestA1NoSilentLoss(unittest.TestCase):
    def test_the_observer_changes_no_outcome(self):
        plain = _stable(_boot(_build("src"), "a2-clean")["com1"])
        seen = _boot(_build("obs"), "a1-obs-clean", com2=True)
        self.assertEqual(_stable(seen["com1"]), plain, "COM1 of the observed boot equals the plain boot's")
        trail = [l for l in seen["com2"].splitlines() if not l.startswith("@L ")]
        self.assertEqual(_stable("\n".join(trail)), plain, "COM2 without its @L lines equals COM1")
        self.assertIn("@L CLK first-use epoch=", seen["com2"], "the recording clock was read at the disk's first use")

    def test_plant_persist_result_discarded_reds(self):
        b = _boot(_build("obs", "PLANT_LRR_PERSIST_DISCARDED"), "a1-plant-discarded", com2=True)
        res = analyze(b["com2"], b["rec"])
        self.assertEqual(res["recordpen"], "PASS", "the row was answered as recorded and read back")
        self.assertTrue(res["lost"], "the row answered as recorded is not in the record on the disk")
        self.assertTrue(a1_violations(res), "A1's check reds")

    def test_no_row_answered_as_recorded_goes_missing_over_56_boots(self):
        out = _build("obs")
        results, bad = [], []
        for i in range(A1_BOOTS // 2):
            for load in ("none", "dd"):
                tag = "a1-%03d-%s" % (i, load)
                b = _boot(out, tag, load=load, com2=True)
                res = analyze(b["com2"], b["rec"])
                res["tag"], res["wall"] = tag, b["wall"]
                results.append(res)
                v = a1_violations(res)
                if v:
                    bad.append((tag, v))
                print("A1 %s wall=%.1f ops=%d appends=%d old_bound=%d(failed %d) max_polls=%d max_op_s=%.2f "
                      "expiries=%d stated=%d refusals=%d lost=%d truth=%d recordpen=%s"
                      % (tag, b["wall"], res["ops"], res["appends"], res["old_bound"], res["old_bound_failed"],
                         res["max_polls"], res["max_op_s"], res["expiries"], res["stated"], len(res["refusals"]),
                         len(res["lost"]), len(res["truth"]), res["recordpen"]), flush=True)
        busy = [r for r in results if r["old_bound"]]
        completed = [r for r in busy if not r["old_bound_failed"] and not r["refusals"]]
        refused = [r for r in busy if r["old_bound_failed"] or r["refusals"]]
        print("A1 SUMMARY boots=%d busy_past_old_bound=%d completed=%d refused_and_stated=%d lost=%d"
              % (len(results), len(busy), len(completed), len(refused), sum(1 for r in results if r["lost"])),
              flush=True)
        self.assertEqual(len(results), A1_BOOTS)
        self.assertEqual(bad, [])
        self.assertEqual(len(completed) + len(refused), len(busy))



# ── C9-P3g0c RE-POINT (host only): the scan's block is set aside by _stable, and by nothing wider ───────────────────────
class TestP3g0cScanBlockIsSetAside(unittest.TestCase):
    ROW = ('DEVICE-DISCOVERY: {"payload":{"kind":"device-discovery","device":"fw-table","present":true,"sig":"FACP"}} [readback=ok]')

    def test_the_scan_rows_and_summary_are_set_aside_and_counted(self):
        base = "DISK: ABSENT\nENCLOSURE-ACTS: PASS\n"
        with_scan = base + self.ROW + "\nP3G0C-SUMMARY: end lines=1 dropped=0\n"
        self.assertEqual(_stable(with_scan), _stable(base))
        self.assertEqual(_scan_rows_read_back(with_scan), 1)

    def test_the_record_position_field_of_the_append_open_is_set_aside_and_nothing_wider(self):
        pos = "SERVE-ROW seq=0x00000019 num=0x00000101 cat=0x00000003 arg=0x0000000000080441 ans=0x0000000000000424 sig=0x00000000 chain=0x00000000 SERVED"
        self.assertEqual(_stable(pos), _stable(pos.replace("0x0000000000000424", "0x0000000000000406")))
        self.assertNotEqual(_stable(pos), _stable(pos.replace("arg=0x0000000000080441", "arg=0x0000000000080442")))
        self.assertNotEqual(_stable(pos), _stable(pos.replace("sig=0x00000000", "sig=0x00000001")))

    def test_plant_a_row_of_another_device_or_another_line_is_not_set_aside(self):
        base = "DISK: ABSENT\nENCLOSURE-ACTS: PASS\n"
        self.assertNotEqual(_stable(base + self.ROW.replace("fw-table", "gpu") + "\n"), _stable(base))
        self.assertNotEqual(_stable(base + "P3G0C: row too long\n"), _stable(base))
        self.assertEqual(_scan_rows_read_back(self.ROW.replace("fw-table", "block")), 0)

if __name__ == "__main__":
    unittest.main(verbosity=2)
