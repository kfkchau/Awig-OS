# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: test · OS-architecture / storage-durability
# vocabulary (a freestanding kernel body's block driver reads the device's error bit at the end of every wait, so a
# flush the device reports as failed is never a durability barrier; its boot probe tells a present disk still busy
# past the time bound from an absent one; the disk header names the refusal the file primitives return, as in the
# storage literature and the seL4/gVisor/Fuchsia work). NON-GOAL: no offensive capability; this battery asserts that
# a failed flush is never answered as a barrier and that a busy disk is never reported absent. The plants make one
# status byte read differently (ready with the error bit, or busy) or put a pre-change line back, and every planted
# boot runs on a disposable nested-guest disk. Validated by building and reading a real booted body, never by attack
# (governance-work-method). Every kernel touch is the guest's nested qemu (L11 / EP-00 rule 9 / §A21).
# Full declaration: SCOPE-STATEMENT.md.
"""C7-MAINT-LOST-ROW-FOLLOW-ON-ERR-AND-PROBE — THE LOST-ROW REPAIR'S THREE LOOSE ENDS
(planning/exec/C7-MAINT-LOST-ROW-FOLLOW-ON-ERR-AND-PROBE.md, sha256 97df4b1f; archi :5088 countersign + rider).

  A1  TestA1ErrFlushIsNoBarrier  PLANT_LRF_FLUSH_ERR (every post-flush status read reports ready WITH the error bit,
      0x51) -> the wait states "ATA: ERROR op=flush wait=post ... error=0x..", ata_flush returns -1, the record append's
      data flush refuses by name and stage, CHECK RECORD-PEN: FAIL, the record on the disk keeps length 0, the served
      fdatasync and fsync answer -EIO. The clean boot: no ATA: ERROR, the flushes return 0, fsync answers 0.
      PLANT_LRF_ERR_UNREAD (the same status, the ERR read removed from the non-DRQ branch) -> the flushes read
      success -> A1's check reds.
  A2  TestA2BusyIsNotAbsent  PLANT_LRF_PROBE_BSY (the probe's wait reads the measured busy status 0xC0 until the
      bound) -> "DISK: BUSY (present, still busy past the <n> s bound; the record acts are skipped)" with <n> taken
      from ATA_BUSY_BOUND_S, never DISK: ABSENT; the busy disk is never mounted and no row is written from the verdict.
      A no-disk boot -> DISK: ABSENT within 1 s of the unmodified body's median (the repair's A3 form).
      PLANT_LRF_PROBE_TWO_WAY (the busy answer collapsed back into absent) -> the busy boot prints ABSENT -> reds.
  A3  TestA3Header  disk.h's return comment names BFS_REFUSED_IO for exactly the file primitives whose bodyfs.c body
      can return it (the set derived from bodyfs.c, not listed by hand), and for no other declaration.

The source census runs in main. The boot rows build and boot in the NESTED guest and skip when the pinned guest is
not reachable over SSH; one nested qemu at a time (every boot refuses to start while another runs). Kernels are
booted under names off the body.img pattern. Isolated scratch: /tmp/lostrow-followon on the guest.
"""

import json
import os
import re
import shutil
import statistics
import subprocess
import tempfile
import time
import unittest

import era_pin

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, os.pardir))
SRC = os.path.join(ROOT, "src")
BODY = os.path.join(SRC, "awigos", "body")

# the unmodified body this unit started from (HEAD before its first edit, src/awigos/body clean there): A2's "as fast as
# today" and the census controls read it from git.
BASE_COMMIT = "bfdc35c752281fdce2b9c8cd06c7468e79a991b6"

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


def _func(code, head):
    body = code[code.index(head):]
    return body[:body.index("\n}\n") + 3]


def bound_seconds(ata_src):
    """ATA_BUSY_BOUND_S as ata.c defines it (the rider: the BUSY line's seconds come from this constant)."""
    return int(re.search(r"#define ATA_BUSY_BOUND_S\s+(\d+)u", ata_src).group(1))


def non_drq_ready_branch(ata_src, defines=()):
    """ata_wait's non-DRQ branch (from its test to its 'return 0;'), as the compiler sees it."""
    wait = _func(_preprocess(ata_src, defines), "static int ata_wait(")
    i = wait.index("} else if (")
    return wait[i:wait.index("return 0;", i) + len("return 0;")]


def non_drq_reads_err(ata_src, defines=()):
    """A1's census: the non-DRQ branch tests the ERR bit (0x01u) before it answers ready."""
    return "& 0x01u" in non_drq_ready_branch(ata_src, defines)


# ── A3's derivation: which bodyfs.c primitives can return BFS_REFUSED_IO ─────────────────────────────────────────
_REFUSERS = ("fs_refuse_io", "persist_entry", "persist_super")


def _c_functions(code):
    """{name: body} for every top-level function definition in preprocessed C."""
    out = {}
    for m in re.finditer(r"^(?:static\s+)?(?:int|uint32_t|struct bfs_entry \*)\s*(\w+)\s*\([^;{]*\)\s*\{", code, re.M):
        start = m.end() - 1
        depth, i = 0, start
        while i < len(code):
            if code[i] == "{":
                depth += 1
            elif code[i] == "}":
                depth -= 1
                if depth == 0:
                    break
            i += 1
        out[m.group(1)] = code[start:i + 1]
    return out


def refused_io_primitives(bodyfs_src):
    """The public bodyfs.c functions whose body can return BFS_REFUSED_IO: it calls fs_refuse_io / persist_entry /
    persist_super, or another function that can (to a fixpoint)."""
    funcs = _c_functions(_preprocess(bodyfs_src))
    can = set(_REFUSERS)
    changed = True
    while changed:
        changed = False
        for name, body in funcs.items():
            if name in can:
                continue
            if any(re.search(r"\b%s\s*\(" % c, body) for c in can):
                can.add(name)
                changed = True
    public = {n for n in funcs if not re.search(r"^static\s[^;{]*\b%s\s*\(" % n, _preprocess(bodyfs_src), re.M)}
    return sorted((can - set(_REFUSERS)) & public)


def declaration_comment(disk_src, name):
    """The comment that documents `name` in disk.h: the comment lines right above its declaration (up to a blank or
    code line) plus the declaration line and its trailing comment continuation."""
    lines = disk_src.splitlines()
    idx = [i for i, l in enumerate(lines)
           if re.match(r"^(?:int|uint32_t|struct bfs_entry \*)\s*\*?\s*%s\s*\(" % name, l.strip())]
    if not idx:
        return None
    i = idx[0]
    block = [lines[i]]
    j = i - 1
    while j >= 0 and lines[j].lstrip().startswith(("/*", "*")):   # comment lines only; a code line ends the block
        block.insert(0, lines[j])
        j -= 1
    k = i + 1
    while k < len(lines) and lines[k].lstrip().startswith("*"):
        block.append(lines[k])
        k += 1
    return "\n".join(block)


def header_names_refusal(disk_src, bodyfs_src):
    """A3: {declared primitive: whether its disk.h comment names BFS_REFUSED_IO} over every bodyfs.c public function
    declared in disk.h, and the derived set of those that can return it."""
    funcs = _c_functions(_preprocess(bodyfs_src))
    names = {}
    for n in funcs:
        c = declaration_comment(disk_src, n)
        if c is not None:
            names[n] = "BFS_REFUSED_IO" in c
    return names, refused_io_primitives(bodyfs_src)


def header_truthful(disk_src, bodyfs_src):
    names, can = header_names_refusal(disk_src, bodyfs_src)
    if not can:
        return False
    return all(names.get(n) for n in can) and not any(v for n, v in names.items() if n not in can)


# ── the census (main; no guest) ─────────────────────────────────────────────────────────────────────────────────
class TestSourceCensus(unittest.TestCase):
    def test_the_non_drq_wait_reads_err_before_answering_ready(self):
        self.assertTrue(non_drq_reads_err(_read(os.path.join(BODY, "ata.c"))),
                        "a wait that ends ready with the error bit set is a failure, not a completed command")

    @unittest.skipUnless(_GIT_OK, "SKIP NO-GIT: the census control reads the unmodified body from git")
    def test_control_the_unmodified_wait_did_not_read_err(self):
        self.assertFalse(non_drq_reads_err(_base_file("ata.c")))

    def test_plant_err_unread_removes_the_read(self):
        self.assertFalse(non_drq_reads_err(_read(os.path.join(BODY, "ata.c")), ("PLANT_LRF_ERR_UNREAD",)),
                         "the census reds on the plant (a check that can fail)")

    def test_the_err_ending_is_stated_with_the_error_register(self):
        src = _read(os.path.join(BODY, "ata.c"))
        state = _func(src, "static void ata_state_error(")
        self.assertIn("inb(ATA_REG_ERROR)", state, "the device's error register is read and printed")
        self.assertIn('"ATA: ERROR op="', state)
        branch = non_drq_ready_branch(src)
        self.assertIn("ata_state_error(", branch, "the non-DRQ ERR ending is stated")
        wait = _func(_preprocess(src), "static int ata_wait(")
        drq = wait[wait.index("if (want_drq) {"):wait.index("} else if (")]
        self.assertIn("ata_state_error(", drq, "the DRQ ERR ending is stated too")

    def test_the_probe_answers_three_ways(self):
        disk = _read(os.path.join(BODY, "disk.h"))
        for line in (r"#define ATA_ABSENT\s+0\b", r"#define ATA_PRESENT\s+1\b", r"#define ATA_BUSY\s+2\b"):
            self.assertRegex(disk, line)
        self.assertRegex(disk, r"\nint\s+ata_probe\(void\);")
        src = _read(os.path.join(BODY, "ata.c"))
        present = _func(src, "int ata_present(void) {")
        self.assertIn("ATA_BUSY", present, "an expired probe wait on a present device records BUSY")
        pp = _func(_preprocess(src), "int ata_present(void) {")
        self.assertLess(pp.index("return 0;"), pp.index("ata_wait("),
                        "a floating or empty bus still answers absent before the time bound is ever spent")
        self.assertIn("g_ata_probe_answer = (w == 0) ? 1 : (w == (-2)) ? 2 : 0;", pp)
        self.assertIn("return (w == 0) ? 1 : 0;", pp, "ata_present keeps its two-way answer for serve.c's lazy mount")
        probe = _func(_preprocess(src), "int ata_probe(void) {")
        self.assertIn("return g_ata_probe_answer;", probe)

    def test_plant_two_way_collapses_the_answer(self):
        src = _read(os.path.join(BODY, "ata.c"))
        clean = _func(_preprocess(src), "int ata_present(void) {")
        planted = _func(_preprocess(src, ("PLANT_LRF_PROBE_TWO_WAY",)), "int ata_present(void) {")
        self.assertIn("? 2 : 0;", clean)
        self.assertNotIn("? 2 :", planted)

    def test_the_busy_line_takes_its_seconds_from_the_constant(self):
        km = _read(os.path.join(BODY, "kmain.c"))
        self.assertIn('"DISK: BUSY (present, still busy past the "', km)
        self.assertIn('" s bound; the record acts are skipped)\\n"', km)
        self.assertIn("ata_busy_bound_s", km, "the seconds are the exported constant's value")
        self.assertNotRegex(km, r"past the 1?0 s bound", "never a literal seconds figure in the print (rider :5088)")
        ata = _read(os.path.join(BODY, "ata.c"))
        self.assertRegex(ata, r"const uint32_t ata_busy_bound_s\s*=\s*ATA_BUSY_BOUND_S;")
        self.assertRegex(_read(os.path.join(BODY, "disk.h")), r"extern const uint32_t ata_busy_bound_s;")

    def test_a_busy_disk_is_never_mounted(self):
        km = _preprocess(_read(os.path.join(BODY, "kmain.c")))
        i = km.index("int disk_probe = ata_probe();")
        verdict = km[i:km.index("int clk = clock_selfcheck();", i)]
        self.assertLess(verdict.index("disk_probe == 2"), verdict.index("fs_mount()"),
                        "the busy answer is decided before any mount")
        self.assertIn("int disk_here = (disk_probe == 1);", verdict)
        self.assertEqual(verdict.count("disk_mounted = 1;"), 1)

    def test_the_bound_and_the_record_format_do_not_move(self):
        self.assertEqual(bound_seconds(_read(os.path.join(BODY, "ata.c"))), 10)
        disk = _read(os.path.join(BODY, "disk.h"))
        for line in ('#define BFS_MAGIC       "BODYFS02"', "#define BFS_VERSION     2u",
                     "#define BFS_ENTRY_SIZE  256u", "#define BFS_DIR_SECTORS 1024u",
                     "#define RECK_MAGIC 0x5245434Bu"):
            self.assertIn(line, disk)

    def test_every_plant_exists(self):
        ata = _read(os.path.join(BODY, "ata.c"))
        for plant in ("PLANT_LRF_FLUSH_ERR", "PLANT_LRF_ERR_UNREAD", "PLANT_LRF_PROBE_BSY", "PLANT_LRF_PROBE_TWO_WAY"):
            self.assertIn(plant, ata, plant)


# ── A3 ──────────────────────────────────────────────────────────────────────────────────────────────────────────
class TestA3Header(unittest.TestCase):
    def test_the_derived_set_is_the_mutating_primitives(self):
        can = refused_io_primitives(_read(os.path.join(BODY, "bodyfs.c")))
        for n in ("fs_record_write_at", "fs_record_append", "fs_nrec_append", "fs_durable_write", "fs_swap_rename",
                  "fs_blob_write_once", "fs_remove", "fs_rename", "fs_mkdir", "fs_marker_write"):
            self.assertIn(n, can)
        for n in ("fs_mount", "fs_find", "fs_record_read", "fs_read_entry", "fs_walk", "fs_founding_pack_read"):
            self.assertNotIn(n, can, "%s never returns BFS_REFUSED_IO" % n)

    def test_the_header_names_the_refusal_exactly_where_it_is_returned(self):
        disk, bfs = _read(os.path.join(BODY, "disk.h")), _read(os.path.join(BODY, "bodyfs.c"))
        names, can = header_names_refusal(disk, bfs)
        missing = [n for n in can if not names.get(n)]
        extra = [n for n, v in names.items() if v and n not in can]
        self.assertEqual((missing, extra), ([], []))
        self.assertTrue(header_truthful(disk, bfs))

    @unittest.skipUnless(_GIT_OK, "SKIP NO-GIT: the control reads the unmodified header from git")
    def test_control_the_unmodified_header_named_only_minus_one(self):
        self.assertFalse(header_truthful(_base_file("disk.h"), _read(os.path.join(BODY, "bodyfs.c"))))

    def test_control_a_claim_on_a_primitive_that_never_returns_it_reds(self):
        disk, bfs = _read(os.path.join(BODY, "disk.h")), _read(os.path.join(BODY, "bodyfs.c"))
        wrong = disk.replace("read super+dir; 0 ok, -1 bad/no disk", "read super+dir; 0 ok, BFS_REFUSED_IO", 1)
        self.assertNotEqual(wrong, disk)
        self.assertFalse(header_truthful(wrong, bfs))


# ── the nested-guest bridge (isolated per-unit scratch; every boot the guest's nested qemu, one at a time) ────────
_KEY = "<HOME><KEYPATH>"
_SSH = ["<SSH-INVOCATION>", "-i", _KEY, "-o", "StrictHostKeyChecking=no", "-o", "UserKnownHostsFile=/dev/null",
        "-o", "ConnectTimeout=15", "-o", "BatchMode=yes", "-o", "LogLevel=ERROR", "<GUEST>"]
_WD = "/tmp/lostrow-followon"
import sys  # noqa: E402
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
# one nested boot on a fresh record disk (the test_f01 recipe) or no disk; COM1 to a file; the disk read back as data;
# the kernel under a name off the body.img pattern.   usage: lrf_boot.sh <outdir> <tag> <disk:disk|nodisk>
G=/tmp/lostrow-followon
OUT=$1; T=$2; DISK=${3:-disk}
cd $G || exit 9
mkdir -p runs
__BODY_BOOT_LOCK__
pgrep -x qemu-system-x86 >/dev/null && { echo BUSY; exit 3; }
K=$G/runs/$T.kern
cp "$OUT/body.img" "$K" || exit 5
D=$G/runs/$T.disk
DRV=""
if [ "$DISK" = "disk" ]; then
  PYTHONPATH=$G/src python3 $G/src/awigos/body/mkdisk.py $D >/dev/null || { echo MKFAIL; exit 4; }
  DRV="-drive file=$D,format=raw,if=ide,index=0"
fi
C1=runs/$T.com1; P=$G/runs/$T.pid
rm -f $C1 $P
T0=$(date +%s.%N)
setsid timeout --signal=KILL 200 qemu-system-x86_64 -kernel $K $DRV -serial file:$C1 \
  -display none -no-reboot -m 256 -pidfile $P </dev/null >/dev/null 2>&1 &
QP=$!
HALT=0
for i in $(seq 1 1900); do
  sleep 0.1
  if grep -q 'BODY-HALT' $C1 2>/dev/null; then HALT=1; break; fi
  kill -0 $QP 2>/dev/null || break
done
T1=$(date +%s.%N)
sleep 0.5
__KILL_OWN_P__
wait $QP 2>/dev/null
echo "wall=$(echo "$T1 - $T0" | bc) halt=$HALT" > runs/$T.meta
if [ "$DISK" = "disk" ]; then python3 $G/lrf_read.py $D > runs/$T.rec 2>&1; rm -f $D; else echo '{}' > runs/$T.rec; fi
rm -f $K
echo DONE
""".replace(
    "__BODY_BOOT_LOCK__", _bbg.LOCK_SHELL.strip()).replace(   # one body boot at a time (the guest lock)
    "__KILL_OWN_P__", _bbg.kill_own("$P"))                      # stop only THIS boot's qemu, by its pidfile

_READ_PY = r'''import json, struct, sys
SEC = 512
img = open(sys.argv[1], "rb").read()
ver, bs, dstart, dsecs, datastart, nextfree, total, dcount = struct.unpack_from("<8I", img, 8)
out = {"magic": img[0:8].decode(errors="replace"), "next_free": nextfree, "rows": [], "beyond": []}
rec = None
for i in range(dsecs * 2):
    off = dstart * SEC + i * 256
    name = img[off:off + 128].split(b"\0", 1)[0].decode(errors="replace")
    typ, present, start, length, cap, crc, ao, _r = struct.unpack_from("<8I", img, off + 128)
    if present and name == "record":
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
    rc, _o, e = _ssh("rm -rf %s && mkdir -p %s/src %s/base %s/runs" % ((_WD,) * 4))
    assert rc == 0, e
    tar = subprocess.run(["tar", "-czf", "-", "--exclude=__pycache__", "-C", SRC, "awigos/body", "awigos/bridge", "awigos/founding"],
                         capture_output=True, timeout=60, check=True).stdout
    rc, _o, e = _ssh("tar -xzf - -C %s/src" % _WD, inp=tar)
    assert rc == 0, e
    if _GIT_OK:
        arch = subprocess.run(["git", "-C", ROOT, "archive", "--format=tar", BASE_COMMIT,
                               "src/body", "src/bridge", "src/founding"], capture_output=True, timeout=60,   # BASE_COMMIT is flat-era
                              check=True).stdout
        rc, _o, e = _ssh("tar -xf - -C %s/base" % _WD, inp=arch)
        assert rc == 0, e
    rc, _o, e = _ssh("cat > %s/lrf_boot.sh && chmod +x %s/lrf_boot.sh" % (_WD, _WD), inp=_BOOT_SH.encode())
    assert rc == 0, e
    rc, _o, e = _ssh("cat > %s/lrf_read.py" % _WD, inp=_READ_PY.encode())
    assert rc == 0, e
    _SEEDED["done"] = True


def _build(tree, fault=""):
    """tree: 'src' (this body) or 'base' (the unmodified body). Returns the guest outdir."""
    _seed()
    key = (tree, fault)
    if key not in _BUILT:
        t = "." if tree == "src" else tree
        out = "%s/out-%s-%s" % (_WD, tree, fault or "clean")
        bdir = "src/body" if tree == "base" else "src/awigos/body"   # the base tree is the flat era
        rc, _o, e = _ssh("bash %s/%s/%s/build.sh %s/%s/%s %s %s > %s.log 2>&1 || { tail -20 %s.log >&2; exit 1; }"
                         % (_WD, t, bdir, _WD, t, bdir, out, fault, out, out), timeout=300)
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


def _boot(out, tag, disk="disk"):
    if tag in _BOOTS:
        return _BOOTS[tag]
    _host_mem_ok()
    rc, o, e = _ssh("%s/lrf_boot.sh %s %s %s" % (_WD, out, tag, disk), timeout=480 + _bbg.LOCK_WAIT_S)
    if "BUSY" in o:
        raise AssertionError("another nested qemu is running on the guest; one boot at a time")
    if rc != 0 or "DONE" not in o:
        raise AssertionError("boot %s failed rc=%d %s %s" % (tag, rc, o[-300:], e[-300:]))
    _rc, com1, _e = _ssh("cat %s/runs/%s.com1" % (_WD, tag), timeout=60)
    _rc, recj, _e = _ssh("cat %s/runs/%s.rec" % (_WD, tag), timeout=60)
    _rc, meta, _e = _ssh("cat %s/runs/%s.meta" % (_WD, tag), timeout=60)
    wall = float(re.search(r"wall=([\d.]+)", meta).group(1))
    res = {"com1": com1.replace("\r", ""), "rec": json.loads(recj or "{}"), "wall": wall, "halt": "halt=1" in meta}
    _BOOTS[tag] = res
    return res


def tearDownModule():
    if GUEST:
        subprocess.run(_SSH + [_bbg.kill_own_under(_WD + "/runs", "*.pid") + "; "
                               "rm -f %s/runs/*.disk %s/runs/*.kern; true" % (_WD, _WD)],
                       capture_output=True, timeout=30)
        # remove this module's OWN scratch folder, by its exact path, its boots stopped first [C7-MAINT-BODY-TEST-SCRATCH-FOLLOW-ON]
        subprocess.run(_SSH + [_bbg.remove_own(_WD)], capture_output=True, timeout=120)


# ── the checks each acceptance applies to a boot (each shown to red under its plant) ────────────────────────────
def _serve_answers(serial, num):
    return [int(m.group(1), 16) for m in re.finditer(r"^SERVE-ROW seq=0x\w+ num=0x%08x cat=0x\w+ arg=0x\w+ ans=0x(\w+)"
                                                     % num, serial, re.M)]


_ERR_LINE = re.compile(r"^ATA: ERROR op=flush wait=post lba=0x\w+ status=0x(\w+) error=0x(\w+) -- the device reports "
                       r"the command failed; the op fails and says so$", re.M)


def err_flush_refused(boot):
    """A1: the ERR-completed flush is stated (ready status with ERR, not busy), ata_flush's -1 makes the record append's
    data flush refuse by name and stage, the self-check's record-pen FAILs, the disk's record keeps length 0 with no row
    inside it (nothing answered as recorded; a refused append's data sectors may stand past the length, outside the
    record, exactly as a refused append leaves them), the served fdatasync and fsync answer -EIO, and the boot runs on
    to its end."""
    s, rec = boot["com1"], boot["rec"]
    errs = [int(m.group(1), 16) for m in _ERR_LINE.finditer(s)]
    if not errs or not all((st & 0x01) and not (st & 0x80) and (st & 0x40) for st in errs):
        return False
    return ("BODYFS: REFUSED entry=record stage=data-flush" in s and "CHECK RECORD-PEN: FAIL" in s
            and rec.get("record", {}).get("len") == 0 and rec.get("rows") == []
            and _serve_answers(s, 0x4b) == [EIO] and _serve_answers(s, 0x4a) == [EIO]
            and "BODY-HALT" in s)


def flush_clean(boot):
    """A1 (no plant): no ERR ending anywhere, nothing refused, the record-pen PASSes, fdatasync and fsync answer 0."""
    s = boot["com1"]
    return ("ATA: ERROR" not in s and "BODYFS: REFUSED" not in s and "CHECK RECORD-PEN: PASS" in s
            and _serve_answers(s, 0x4b) == [0] and _serve_answers(s, 0x4a) == [0] and "BODY-HALT" in s)


def busy_probe_stated(boot, bound):
    """A2 (busy): the probe's expiry stated past the bound, DISK: BUSY naming the bound's seconds, never DISK: ABSENT;
    the busy disk is never mounted (no DISK: OK / FS-FAIL, no self-check, no discovery row) and no record row on the
    disk carries a device-discovery payload."""
    s, rec = boot["com1"], boot["rec"]
    m = re.search(r"^DISK: BUSY \(present, still busy past the (\d+) s bound; the record acts are skipped\)$", s, re.M)
    if not m or int(m.group(1)) != bound:
        return False
    if not re.search(r"^ATA: EXPIRED op=probe wait=pre ", s, re.M) or boot["wall"] < bound:
        return False
    # C9-P3g0c (F3d, RE-MINT 3): `DEVICE-DISCOVERY` is read line-anchored, and a line is exempt only when it is a scan row (a
    # payload head naming a device `fw-*`, `pci-*` or `owed`); a block, network or clock row, the COUNT and ACTS lines and the
    # append-FAIL line still red it, and a harness line (`# `) cannot match.
    if (re.search(r"^DISK: (ABSENT|OK|FS-FAIL)", s, re.M)
            or re.search(r'^DEVICE-DISCOVERY(?!: \{"payload":\{"kind":"device-discovery","device":"(?:fw-|pci-|owed"))', s, re.M)
            or re.search(r"^ACTS: ", s, re.M)):
        return False
    # C8 P19b (i) RE-POINT, board :5282: the row prints as JSON now (archi :5251); "head" is the row's
    # first 48 raw bytes (_READ_PY), and the kind marker sits well within that window.
    return not any('"kind":"device-discovery"' in r["head"] for r in rec.get("rows", []) + rec.get("beyond", []))


def absent_fast(boots, base_boots, bound):
    """A2 (absent): every no-disk boot says DISK: ABSENT and none waits: within 1 s of the unmodified body's median."""
    if not all("DISK: ABSENT" in b["com1"] and "ATA: EXPIRED" not in b["com1"] and "DISK: BUSY" not in b["com1"]
               for b in boots):
        return False
    return statistics.median(b["wall"] for b in boots) <= statistics.median(b["wall"] for b in base_boots) + 1.0 \
        and max(b["wall"] for b in boots) < bound


# ── A1 ──────────────────────────────────────────────────────────────────────────────────────────────────────────
@unittest.skipUnless(GUEST, "SKIP BODY-BOOT: needs the pinned guest (6.8.0-134) + nested qemu over SSH -p 2222")
class TestA1ErrFlushIsNoBarrier(unittest.TestCase):
    def test_a_clean_boot_flush_returns_zero(self):
        b = _boot(_build("src"), "a1-clean")
        self.assertTrue(flush_clean(b), [l for l in b["com1"].splitlines()
                                         if "ATA:" in l or "BODYFS" in l or "RECORD-PEN" in l])

    def test_an_error_completed_flush_is_refused_and_answers_eio(self):
        b = _boot(_build("src", "PLANT_LRF_FLUSH_ERR"), "a1-flusherr")
        self.assertTrue(err_flush_refused(b), ([l for l in b["com1"].splitlines()
                                                if "ATA:" in l or "BODYFS" in l or "RECORD-PEN" in l][:12],
                                               b["rec"].get("record"), _serve_answers(b["com1"], 0x4b),
                                               _serve_answers(b["com1"], 0x4a)))

    def test_plant_err_unread_reds(self):
        b = _boot(_build("src", "PLANT_LRF_ERR_UNREAD"), "a1-errunread")
        self.assertNotIn("ATA: ERROR", b["com1"], "the ERR read is gone: the planted flush reads success")
        self.assertFalse(err_flush_refused(b), "A1's check reds when the non-DRQ wait does not read ERR")


# ── A2 ──────────────────────────────────────────────────────────────────────────────────────────────────────────
@unittest.skipUnless(GUEST, "SKIP BODY-BOOT: needs the pinned guest + nested qemu")
class TestA2BusyIsNotAbsent(unittest.TestCase):
    BOUND = bound_seconds(_read(os.path.join(BODY, "ata.c")))

    def _absent(self, tree, n, prefix):
        out = _build(tree)
        return [_boot(out, "%s-%d" % (prefix, i), disk="nodisk") for i in range(n)]

    def test_a_busy_probe_says_busy_naming_the_bound(self):
        b = _boot(_build("src", "PLANT_LRF_PROBE_BSY"), "a2-probebsy")
        self.assertTrue(busy_probe_stated(b, self.BOUND),
                        (b["wall"], [l for l in b["com1"].splitlines() if "DISK" in l or "ATA:" in l]))
        self.assertIn("BODY-HALT", b["com1"], "the boot runs on to its end with the record acts skipped")

    @unittest.skipUnless(_GIT_OK, "SKIP NO-GIT: 'as fast as today' boots the unmodified body from git")
    def test_no_disk_is_absent_as_fast_as_the_unmodified_body(self):
        mine = self._absent("src", 3, "a2-nodisk")
        base = self._absent("base", 3, "a2-nodisk-base")
        self.assertTrue(absent_fast(mine, base, self.BOUND), [b["wall"] for b in mine] + [b["wall"] for b in base])

    def test_plant_two_way_answer_reds(self):
        b = _boot(_build("src", "PLANT_LRF_PROBE_TWO_WAY"), "a2-twoway")
        self.assertIn("DISK: ABSENT", b["com1"], "the collapsed answer reports the busy disk absent")
        self.assertFalse(busy_probe_stated(b, self.BOUND), "A2's check reds when busy collapses into absent")


if __name__ == "__main__":
    unittest.main(verbosity=2)
