# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: test · OS-architecture / trusted-boot
# vocabulary (a freestanding kernel body names each sealed released artifact it runs on by hash in a row of its
# own append-only record and re-hashes each against that row at every later boot; the start is refused before
# any governed act when the verdict fails, as in the measured-boot literature and the seL4/gVisor/Fuchsia work).
# NON-GOAL: no offensive capability; this battery asserts that NOTHING is run or written before that verdict: a
# boot handed both artifacts with no mounted record refuses the start, and the device-discovery rows are appended
# only after the verdict passes. The one planted change in a boot is a REAL flipped byte in a copied module file
# (the standing PLANT_WORKER_IMAGE_TAMPER class). Validated by building and reading a real booted body, never by
# attack (governance-work-method). Every kernel touch is the guest's nested qemu (L11 / EP-00 rule 9 / §A21).
# Full declaration: SCOPE-STATEMENT.md.
"""O01B — NOTHING IS WRITTEN OR RUN BEFORE THE START VERDICT
(planning/exec/O01B-NO-ACT-BEFORE-THE-VERDICT.md; archi :4899 R2 + R4; the law as restated at R1: "no governed
act before the record can hold it").

  A1  TestA1NoRecordRefuses       a boot handed BOTH sealed artifacts with NO record disk, and one whose disk
                                  carries no BODYFS, prints O01's refusal with the no-record reason and halts:
                                  no ENCLOSURE-ACTS, no SERVE-ACTS, nothing after the refusal. A zero-module and
                                  a one-module diskless boot equal the unmodified body's line for line.
                                  PLANT_O01B_NO_RECORD_SKIPS (the skip restored) -> the two-artifact diskless boot
                                  reaches ENCLOSURE-ACTS -> A1's check reds.
  A2  TestA2ReaderCensus          every reader of the discovery rows or of the record's row order, measured before
                                  the move (planning/evidence/O01B-NO-ACT-BEFORE-THE-VERDICT/a2-reader-census.txt);
                                  here: the census's two load-bearing facts, re-read from the source.
  A3  TestA3AppendAfterVerdict    a refused re-boot (a real flipped byte in the core) leaves the record's entry
                                  count unchanged; a passing first boot records the two sealed-artifact rows and
                                  THEN the three discovery rows; a passing re-boot appends the three discovery
                                  rows after the re-check; the payloads equal the unmodified body's; a mounted
                                  record with no pair appends the three rows as today.
                                  PLANT_O01B_DISCOVERY_FIRST (the early append restored) -> the refused re-boot's
                                  record grows by three -> A3's check reds.
  A4  (run beside)                tests.test_o01, tests.test_f01, the device-discovery module and the diskless body
                                  modules, unchanged.

The boot acceptances build and boot in the NESTED guest and skip when the pinned guest is not reachable; the
source checks run in main. One nested qemu at a time; every boot refuses to start while any other runs. The
kernel is booted from a per-build copy named o01b-kernel.bin, so no other module's clean-up pattern reaches it.
"""

import json
import os
import re
import subprocess
import tarfile
import io
import time
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, os.pardir))
SRC = os.path.join(ROOT, "src")
BODY = os.path.join(SRC, "awigos", "body")
KMAIN_C = os.path.join(BODY, "kmain.c")
DISKCHECK_C = os.path.join(BODY, "diskcheck.c")

# AWIG-RENAME-BULK: two commits. HIST_COMMIT is the unmodified body this unit started from (HEAD at dispatch, before the first edit), a FLAT-layout
# commit: "as today" boots and the unmodified-kmain control read it. BASE_COMMIT is the tree the renamed source began from: the host equality pins compare with it.
HIST_COMMIT = "ca2950066f406cb00c196b3e8d65a3c890f1c3de"
# (BASE_COMMIT is set below, after tests/ is on sys.path and rebase_pin is imported)

NO_RECORD_LINE = "BOOT-REFUSED: NO-RECORD"
SEALED_LINE = "BOOT-REFUSED: SEALED-ARTIFACT"
REFUSED_HALT = "BODY-REFUSED-HALT"
GOVERNED = re.compile(r"^(ENCLOSURE|WORKER-IMG|LOAD:|SERVE|FLOOR|MAPS|NET-WORKER|BRIDGE|SOCKET-ACT|"
                      r"ROWS-DIGEST|ROWS-COUNT|BODY-HALT)")
KMAIN_HEAD = "void kmain(uint32_t magic, const struct mb_info *mbi) {"
# the discovery append site in kmain: the helper call (this unit) or the direct emitter call (the unmodified body).
DD_CALL = re.compile(r"\bboot_append_discovery\(disk_here|\bdisk_record_device_discovery\(disk_here")


def _read(path):
    with open(path, encoding="utf-8") as f:
        return f.read()


import sys  # noqa: E402
if HERE not in sys.path:
    sys.path.append(HERE)
import era_base  # noqa: E402  (AWIG-RENAME-R1: the base-commit read, tests/era_base.py)
import rebase_pin  # noqa: E402  (AWIG-RENAME-BULK: the commit the renamed tree began from, tests/rebase_pin.py)
BASE_COMMIT = rebase_pin.REBASE_COMMIT


def _git_show(rel):
    """AWIG-RENAME-R1: rel at BASE_COMMIT through the era reader (either layout); None only when the base commit is absent (no history); a path absent at a present commit FAILS (tests/era_base.py)."""
    return era_base.base_text(BASE_COMMIT, rel) if era_base.commit_present(BASE_COMMIT) else None


_GIT_OK = era_base.commit_present(BASE_COMMIT)
_HIST_OK = era_base.commit_present(HIST_COMMIT)      # the pre-unit commit (a historical sample: the unmodified kmain control, the 'as today' guest boots)

# C8 P19b (i) RE-POINT, board :5282. The device-discovery emitter's own contiguous span in
# diskcheck.c — DD_HEX through the end of disk_record_device_discovery — is the ONE region C8 P19b
# owns; both markers are the exact comment lines that open the emitter's block and the block right
# after it (the sealed-artifact rows), present byte-for-byte in BOTH this tree and O01B's BASE_COMMIT
# (driven: grepped both, offsets differ, text identical).
_DD_EMITTER_START = "/* ── C7 P7b — THE DEVICE-DISCOVERY EMITTER"
_SA_ROWS_START = "/* ── C7 P5 — THE SEALED-ARTIFACT ROWS"


def _without_discovery_emitter(src):
    """diskcheck.c with the device-discovery emitter's own span cut out — a pin that guards a
    PROPERTY (everything BESIDE the emitter, L14), not a location. Raises (never compares past the
    wrong span silently) if either marker is missing from `src`."""
    i = src.index(_DD_EMITTER_START)
    j = src.index(_SA_ROWS_START, i)
    return src[:i] + src[j:]


def _code_only(src):
    src = re.sub(r"/\*.*?\*/", lambda m: "\n" * m.group(0).count("\n"), src, flags=re.S)
    return re.sub(r"//[^\n]*", "", src)


def _func(src, head):
    body = src[src.index(head):]
    return body[:body.index("\n}\n") + 3]


def _live(src):
    """kmain's code as the default build compiles it: comments removed, and the text inside every
    `#ifdef PLANT_*` ... `#endif` dropped and every `#ifndef PLANT_*` / its `#endif` line dropped (the plants are
    off in the default build). Nesting inside a plant block is not used in kmain."""
    out, skip = [], False
    for ln in _code_only(src).splitlines():
        s = ln.strip()
        if re.match(r"#ifdef PLANT_\w+", s):
            skip = True
            continue
        if re.match(r"#ifndef PLANT_\w+", s):
            out.append("")
            continue
        if s == "#endif" and skip:
            skip = False
            continue
        out.append("" if skip else ln)
    return "\n".join(out) + "\n"


def no_record_refusal_before_enclosure(kmain_src):
    """R2 by source: in the default build, the `if (disk_mounted)` block is followed by an `else if
    (g_core_module_phys != 0)` that calls boot_refuse_start(BOOT_REFUSE_NO_RECORD), and all of it stands before
    `enclosure_run()`."""
    km = _func(_live(kmain_src), KMAIN_HEAD)
    m = re.search(r"\}\s*else\s+if\s*\(\s*g_core_module_phys\s*!=\s*0\s*\)\s*\{\s*"
                  r"boot_refuse_start\(BOOT_REFUSE_NO_RECORD\);", km)
    try:
        i_mounted = km.index("if (disk_mounted) {")
        i_enc = km.index("int enc = enclosure_run();")
    except ValueError:
        return False
    return bool(m) and i_mounted < m.start() < i_enc


def discovery_follows_the_verdict(kmain_src):
    """R4 by source: in the default build, the one discovery append stands AFTER the handed-path verdict's
    refusal (so a refused boot never reaches it) and before enclosure_run()."""
    km = _func(_live(kmain_src), KMAIN_HEAD)
    sites = [m.start() for m in DD_CALL.finditer(km)]
    if len(sites) != 1:
        return False
    try:
        i_refuse = km.index("boot_refuse_start(BOOT_REFUSE_SEALED);")
        i_dd = sites[0]
        i_enc = km.index("int enc = enclosure_run();")
    except ValueError:
        return False
    return i_refuse < i_dd < i_enc


# ── the source shape (main; no guest) ────────────────────────────────────────────────────────────────────
class TestSourceShape(unittest.TestCase):
    def test_a_handed_pair_with_no_record_is_refused_before_the_enclosure(self):
        self.assertTrue(no_record_refusal_before_enclosure(_read(KMAIN_C)))

    def test_control_the_no_record_check_sees_the_skip(self):
        src = _read(KMAIN_C)
        skipped = src.replace("boot_refuse_start(BOOT_REFUSE_NO_RECORD);", ";", 1)
        self.assertNotEqual(skipped, src, "the no-record refusal call is present to remove")
        self.assertFalse(no_record_refusal_before_enclosure(skipped), "the R2 source check can fail")

    def test_the_no_record_reason_names_the_missing_record(self):
        code = _code_only(_read(KMAIN_C))
        m = re.search(r'#define BOOT_REFUSE_NO_RECORD "NO-RECORD ([^"]*)"(?:\s*\\\s*"([^"]*)")*', code)
        self.assertIsNotNone(m, "the named no-record refusal")
        self.assertIn("no record to hold the acts", code)

    def test_the_discovery_append_follows_the_verdict(self):
        self.assertTrue(discovery_follows_the_verdict(_read(KMAIN_C)))

    def test_control_the_order_check_sees_the_early_append(self):
        if not _HIST_OK:
            self.skipTest("SKIP NO-GIT: the control reads the unmodified kmain from git")
        self.assertFalse(discovery_follows_the_verdict(era_base.base_text(HIST_COMMIT, "src/awigos/body/kmain.c")),      # AWIG-RENAME-BULK: the pre-unit kmain, read through the era reader
                         "the unmodified kmain appends before the verdict: the order check can fail")

    def test_the_verdict_and_the_discovery_payloads_are_unchanged(self):
        # C8 P19b (i) RE-POINT, board :5282 (MECHANICAL, mgr's own authority — "the pin guards a
        # property, not a location", L14): the whole-file byte identity narrowed to the VERDICT and
        # SA-row regions (everything BESIDE the device-discovery emitter's own span). The emitter's
        # shape was re-ruled by archi :5251 and is C8 P19b's unit to assert — see
        # test_c8_p19b_fingerprint_i.py. No assertion is dropped: the excluded span is the emitter
        # ONLY (DD_HEX through the end of disk_record_device_discovery); check_record_pen above it and
        # the sealed-artifact verdict + its helpers below it still compare byte-for-byte, so an edit to
        # EITHER still reds this row (test_control_the_verdict_edit_still_reds_this_row, below).
        if not _GIT_OK:
            self.skipTest("SKIP NO-GIT: compares against the unmodified diskcheck.c from git")
        now = _without_discovery_emitter(_read(DISKCHECK_C))
        base = _without_discovery_emitter(_git_show("src/awigos/body/diskcheck.c"))
        self.assertEqual(now, base,
                         "diskcheck.c beside the device-discovery emitter's own span (the verdict, "
                         "the SA row format, check_record_pen, write-once/remove/body-read/"
                         "founding-pack) is untouched")

    def test_control_the_verdict_edit_still_reds_this_row(self):
        # THE PLANT (able to fail): a verdict edit (OUTSIDE the excluded emitter span) must still red
        # the re-pointed row above — proving the narrowed span did not, by accident, swallow the
        # verdict it exists to protect.
        if not _GIT_OK:
            self.skipTest("SKIP NO-GIT: compares against the unmodified diskcheck.c from git")
        src = _read(DISKCHECK_C)
        tampered = src.replace("int match = mem_eq(fresh, stored, 64);", "int match = 1;", 1)
        self.assertNotEqual(tampered, src, "the verdict line is present to tamper")
        base = _git_show("src/awigos/body/diskcheck.c")
        self.assertNotEqual(_without_discovery_emitter(tampered), _without_discovery_emitter(base),
                            "a verdict edit outside the excluded span must still red the O01B row")

    def test_each_plant_lives_where_it_models_its_wrong_answer(self):
        km = _func(_read(KMAIN_C), KMAIN_HEAD)
        i_first = km.index("#ifdef PLANT_O01B_DISCOVERY_FIRST")
        self.assertLess(i_first, km.index("int sa = disk_record_sealed_artifacts("),
                        "the early-append plant stands before the verdict")
        self.assertIn("#ifndef PLANT_O01B_NO_RECORD_SKIPS", km, "the skip plant guards the no-record refusal")


# ── A2: the reader census, re-read (the full census is the evidence file) ────────────────────────────────
class TestA2ReaderCensus(unittest.TestCase):

    def test_no_test_pins_discovery_before_the_sealed_artifact_rows(self):
        pins = []
        for name in sorted(os.listdir(HERE)):
            if not name.endswith(".py") or name == os.path.basename(__file__):
                continue
            t = _read(os.path.join(HERE, name))
            if "sealed-artifact" not in t.lower() or "device-discovery" not in t.lower():
                continue
            for n, ln in enumerate(t.splitlines(), 1):
                if re.search(r"index\([^)]*DEVICE-DISCOVERY[^)]*\)\s*<|assertLess\([^)]*DISCOVERY", ln):
                    pins.append("%s:%d" % (name, n))
        self.assertEqual(pins, [], "a test pins the discovery rows ahead of the sealed-artifact rows")


# ── the nested-guest bridge (isolated scratch /tmp/o01b; one nested qemu at a time) ─────────────────────
_KEY = os.path.expanduser("<KEYPATH>")
_SSH = ["<SSH-INVOCATION>", "-i", _KEY, "-o", "StrictHostKeyChecking=no",
        "-o", "UserKnownHostsFile=/dev/null", "-o", "ConnectTimeout=15", "-o", "BatchMode=yes",
        "-o", "LogLevel=ERROR", "<GUEST>"]
_WD = "/tmp/o01b"
import sys  # noqa: E402
_TESTS_DIR = os.path.dirname(os.path.abspath(__file__))   # tests/: the shared body-boot guard
if _TESTS_DIR not in sys.path:
    sys.path.append(_TESTS_DIR)
import body_boot_guard as _bbg  # noqa: E402  one body boot at a time; cleanup stops only its own
_QEMU = "qemu-system-x86_64 -cpu qemu64 -display none -no-reboot -m 256 -rtc base=utc"
_KERN = "o01b-kernel.bin"

# C8 P19b-ii-a RE-POINT (board :5293/:5297): the on-disk record parser is now THE ONE READER,
# src/awigos/body/mkdisk.py read_record() — imported and run on the guest (never re-derived here). The private
# struct.unpack "<4I" header parse this module carried is RETIRED; the uploaded script is a thin
# import wrapper, not a parser (it also calls mkdisk's own directory-entry lookup for {"start","len"} —
# never bfs_rechdr/RECK_MAGIC, so it is not a second record-row reader).
_READ_RECORD_PY = r'''import sys, json
sys.path.insert(0, sys.argv[2])
from awigos.body.mkdisk import read_record, _record_entry_from_dir
from awigos.bridge.host_seam import host
out = {"rows": read_record(sys.argv[1])}
with host().open_read_binary(sys.argv[1]) as f:
    img = f.read()
found = _record_entry_from_dir(img)
if found is not None:
    start, length, _cap = found
    out["record"] = {"start": start, "len": length}
print(json.dumps(out))
'''


def _guest_reachable():
    try:
        r = subprocess.run(_SSH + ["uname -r; command -v qemu-system-x86_64 >/dev/null && echo QEMU"],
                           capture_output=True, timeout=25)
    except Exception:
        return False
    out = r.stdout.decode(errors="replace")
    return r.returncode == 0 and "6.8.0-134-generic" in out and "QEMU" in out


GUEST = _guest_reachable()
_SEEDED = {}
_BUILT = {}
_BOOTS = {}
_SCEN = {}


def _ssh(cmd, timeout=60, check=False, data=None):
    return subprocess.run(_SSH + [cmd], input=data, capture_output=True, timeout=timeout, check=check)


def _tar_current():
    return subprocess.run(["tar", "-czf", "-", "--exclude=__pycache__", "-C", SRC, "awigos/body", "awigos/bridge", "awigos/founding"],
                          capture_output=True, timeout=180, check=True).stdout


def _tar_base():
    # AWIG-RENAME-BULK (BASE-PIN class E, ruled): the guest 'as today' base is the REBASE commit (BASE_COMMIT here), packaged and printing the new banner; HIST_COMMIT
    # (the flat era, old banner) stays only for the unmodified-kmain control above
    arch = subprocess.run(["git", "-C", ROOT, "archive", "--format=tar", BASE_COMMIT,
                           "src/awigos/body", "src/awigos/bridge", "src/awigos/founding"], capture_output=True, timeout=180, check=True)
    buf = io.BytesIO()
    with tarfile.open(fileobj=io.BytesIO(arch.stdout)) as tin, tarfile.open(fileobj=buf, mode="w:gz") as tout:
        for m in tin.getmembers():
            if not m.name.startswith("src/"):
                continue
            f = tin.extractfile(m) if m.isfile() else None
            m.name = m.name[len("src/"):]
            if m.name:
                tout.addfile(m, f)
    return buf.getvalue()


def _seed(tree):
    if _SEEDED.get(tree):
        return
    if not _SEEDED:
        _ssh("mkdir -p %s && cat > %s/read_record_via_reader.py" % (_WD, _WD), timeout=30, check=True,
            data=_READ_RECORD_PY.encode())
    data = _tar_current() if tree == "src" else _tar_base()
    _ssh("rm -rf %s/%s && mkdir -p %s/%s/src && tar -xzf - -C %s/%s/src" % (_WD, tree, _WD, tree, _WD, tree),
         timeout=180, check=True, data=data)
    _SEEDED[tree] = True


def _build(tree, fault="", interp=True):
    """Build the body of `tree` ('src' this body, 'base' the unmodified body) on the guest. interp=True is the
    released two-module configuration (sealed.img + core.img); interp=False the plain worker body."""
    key = (tree, fault, interp)
    if key in _BUILT:
        return _BUILT[key]
    _seed(tree)
    out = "%s/out-%s-%s-%s" % (_WD, tree, fault or "clean", "interp" if interp else "plain")
    env = "INTERP=1 " if interp else ""
    bd = "awigos/body"      # AWIG-RENAME-BULK: both bodies are staged packaged: this tree, and the unmodified body (the REBASE commit)
    b = _ssh("cd %s/%s/src && %sbash %s/build.sh %s %s %s > %s.log 2>&1 && cp %s/body.img %s/%s"
             % (_WD, tree, env, bd, bd, out, fault, out, out, out, _KERN), timeout=900)
    if b.returncode != 0:
        tail = _ssh("tail -30 %s.log" % out, timeout=30).stdout.decode(errors="replace")
        raise AssertionError("guest build %s failed: %s" % (key, tail))
    _BUILT[key] = out
    return out


def _mkdisk(tag):
    img = "%s/disk-%s.raw" % (_WD, tag)
    m = _ssh("cd %s/src && PYTHONPATH=src python3 src/awigos/body/mkdisk.py %s" % (_WD, img), timeout=120)
    if m.returncode != 0:
        raise AssertionError("guest mkdisk failed: " + m.stderr.decode(errors="replace"))
    return img


def _blank_disk(tag):
    """A block device carrying NO BODYFS (all zeros): ata_present finds it, fs_mount refuses it."""
    img = "%s/disk-%s.raw" % (_WD, tag)
    _ssh("rm -f %s && truncate -s 64M %s" % (img, img), timeout=30, check=True)
    return img


def _copy_disk(src_img, tag):
    img = "%s/disk-%s.raw" % (_WD, tag)
    _ssh("cp %s %s" % (src_img, img), timeout=120, check=True)
    return img


def _record(img):
    """Read the record's rows, via the guest, through THE ONE READER (src/awigos/body/mkdisk.py read_record())
    — never a re-derivation here. `_seed("src")` guarantees the reader's own module is present on the
    guest at a known path; the BODYFS02 format is unchanged across trees ("the record format does not
    move", TestA3Header et al.), so the CURRENT ("src") tree's read_record() reads ANY image, whichever
    tree built it. Reshaped to this module's PRE-EXISTING row shape ({"seq":, "sector":, "payload": <the
    row's exact text, a str>}) so every helper below (_dd_identity/_row_key/_masked/_sa_rows/_dd_rows/
    refused_boot_wrote_nothing) is UNCHANGED: `payload` here is the row's exact text — the disk's own
    bytes verbatim for a row read_record names `raw` (self-check, sealed-artifact — unaffected), or a
    re-serialization of read_record's own extracted payload dict for a device-discovery row (every
    reader below extracts only device/class/mac/present from it, never its exact on-disk byte layout,
    C8 P19b-ii-a A0). `seq` is read_record's own 1-based APPEND POSITION, not the header's sector-index
    field (the C8 P19b-ii-a re-point) — no assertion in this file reads seq's VALUE, only row order and
    count, so this is a rename with no behavior change here."""
    _seed("src")
    r = _ssh("python3 %s/read_record_via_reader.py %s %s/src/src" % (_WD, img, _WD), timeout=60, check=True)
    out = json.loads(r.stdout.decode())
    rows = [{"sector": row["sector"], "seq": row["seq"],
            "payload": row["raw"] if "raw" in row else json.dumps({"payload": row["payload"]})}
           for row in out["rows"]]
    result = {"rows": rows}
    if "record" in out:
        result["record"] = out["record"]
    return result


def _tamper(out, src_name, dst_name, off):
    _ssh("cd %s && python3 -c \"b=bytearray(open('%s','rb').read()); b[%d]^=0xff; open('%s','wb').write(bytes(b))\""
         % (out, src_name, off, dst_name), timeout=60, check=True)


def _boot(out, img, modules, tag, markers, wait_s, settle_s=0):
    """Boot -kernel <out>/o01b-kernel.bin in a NESTED qemu; modules as one comma-joined -initrd; `img` the IDE
    disk (None: no disk at all). Poll until a marker appears or qemu exits; settle; read; kill. Returns
    {serial_at_marker, serial, alive}. Refuses to start while ANY nested qemu runs on the guest."""
    if tag in _BOOTS:
        return _BOOTS[tag]
    ser = "%s/serial-%s.txt" % (_WD, tag)
    pidf = "%s/qemu-%s.pid" % (_WD, tag)
    initrd = ("-initrd \"%s\" " % ",".join("%s/%s" % (out, m) for m in modules)) if modules else ""
    drive = ("-drive file=%s,format=raw,if=ide,index=0 " % img) if img else ""
    # the guest lock first (a locked boot of another session is WAITED for); then the one-boot check, now
    # made under the lock, refuses only an unlocked nested qemu; the qemu inherits the lock
    busy = _ssh(_bbg.LOCK_SHELL + "pgrep -x qemu-system-x86 >/dev/null && { echo BUSY; exit 3; }; "
         "rm -f %s %s; setsid timeout --signal=KILL %d %s -serial file:%s -kernel %s/%s %s%s-pidfile %s "
         "</dev/null >/dev/null 2>&1 & sleep 2; echo launched"
         % (ser, pidf, wait_s + settle_s + 90, _QEMU, ser, out, _KERN, initrd, drive, pidf),
         timeout=60 + _bbg.LOCK_WAIT_S)
    if b"BUSY" in busy.stdout:
        raise AssertionError("another nested qemu is running on the guest; one boot at a time")
    alt = "|".join(markers)
    deadline = time.time() + wait_s
    while time.time() < deadline:
        r = _ssh("grep -qE '%s' %s 2>/dev/null && echo HIT; "
                 "[ -f %s ] && kill -0 $(cat %s) 2>/dev/null && echo RUNNING; true" % (alt, ser, pidf, pidf),
                 timeout=30)
        if b"HIT" in r.stdout or b"RUNNING" not in r.stdout:
            break
        time.sleep(2)
    first = _ssh("cat %s 2>/dev/null" % ser, timeout=30).stdout.decode(errors="replace").replace("\r", "")
    if settle_s:
        time.sleep(settle_s)
    r = _ssh("[ -f %s ] && kill -0 $(cat %s) 2>/dev/null && echo ALIVE; cat %s 2>/dev/null; "
             "%s; sleep 1; true" % (pidf, pidf, ser, _bbg.kill_own(pidf)), timeout=30)
    text = r.stdout.decode(errors="replace").replace("\r", "")
    alive = text.startswith("ALIVE\n")
    serial = text[len("ALIVE\n"):] if alive else text
    _BOOTS[tag] = {"serial_at_marker": first, "serial": serial, "alive": alive}
    return _BOOTS[tag]


def _once(key, fn):
    if key not in _SCEN:
        _SCEN[key] = fn()
    return _SCEN[key]


def tearDownModule():
    if GUEST and _SEEDED:
        _ssh("%s; rm -f %s/disk-*.raw; true" % (_bbg.kill_own_under(_WD), _WD), timeout=60)
        # remove this module's OWN scratch folder, by its exact path, its boots stopped first [C7-MAINT-BODY-TEST-SCRATCH-FOLLOW-ON]
        _ssh(_bbg.remove_own(_WD), timeout=120)


# ── the serial and the record, read ─────────────────────────────────────────────────────────────────────
def refused_for_no_record(serial):
    """A1's predicate: the no-record refusal, then the refused halt, and NOTHING after it; no line of the
    governed sequence anywhere in the boot; no discovery row and no sealed-artifact verdict (no record)."""
    lines = [ln for ln in serial.splitlines() if ln.strip()]
    if len(lines) < 2 or lines[-1] != REFUSED_HALT or not lines[-2].startswith(NO_RECORD_LINE):
        return False
    if any(GOVERNED.match(ln) for ln in lines):
        return False
    return not any(ln.startswith(("DEVICE-DISCOVERY", "SEALED-ARTIFACT")) for ln in lines)


def refused_boot_wrote_nothing(before, after, serial):
    """A3's predicate: the start was refused on the sealed-artifact verdict and the record holds exactly the
    rows it held before the boot (the same count, the same payloads)."""
    return (SEALED_LINE in serial and REFUSED_HALT in serial
            and [r["payload"] for r in after["rows"]] == [r["payload"] for r in before["rows"]])


# C8 P19b (i) RE-POINT, board :5282 (mechanical, A0(d)): the discovery row's on-disk shape moved from
# bare text (`device-discovery device=<dev> ...`) to a JSON record entry (`{"payload":{"kind":
# "device-discovery",...}}`, archi :5251) — the ONE declared reader observe/windows.py.RecordDeviceWindow
# reads. `base` (HIST_COMMIT, O01B's own frozen tree) still emits the OLD text shape forever; `_dd_identity`
# reads EITHER shape and answers the device + the PRE-P19b identity fields alone (present / class+mac) —
# never the new fields (model/serial/sectors/wwn) BASE's frozen tree cannot produce, since asserting those
# is C8 P19b's own unit (test_c8_p19b_fingerprint_i.py), not O01B's "same as today".
# C9-P3g0c RE-POINT (documented flip, A0-named): the body now also records the FIRMWARE-TABLE SCAN's rows beside the three
# discovery rows, under their own device names. They are a second family of discovery rows (a property of the scan, asserted
# by test_c9_p3g0c_the_real_machines_own_answers.py), so the three-row, identity and growth assertions below are about the
# THREE rows of this unit's own family: a scan row has no identity here, is set aside from the line-for-line serial
# comparison (_VARIES) and from the row-count and row-for-row comparisons (_non_scan). The kinds are the scan's own row kinds.
# C9-P3g0e RE-POINT (documented flip, A0-named): the scan also writes the OTHER mass-storage controllers' two rows (pci-stor, pci-stor-caps); every boot
# here has a disk on the IDE bus, so each now writes them and they are set aside with the scan's other kinds (the NVMe kinds are not here: no boot here has one).
_P3G0C_KINDS = ("fw-map", "fw-map-range", "fw-root", "fw-root-table", "fw-table", "fw-dsdt", "fw-dmar", "fw-dmar-unit",
                "fw-dmar-scope", "fw-dmar-rmrr", "fw-madt", "fw-madt-count", "fw-ioapic", "fw-iso", "pci-fn", "pci-pirq",
                "pci-walk", "pci-xhci", "pci-xhci-bar", "pci-xhci-caps", "pci-stor", "pci-stor-caps", "owed")


def _is_p3g0c_payload(payload):
    if not payload.lstrip().startswith("{"):
        return False
    try:
        p = json.loads(payload).get("payload") or {}
    except ValueError:
        return False
    return isinstance(p, dict) and p.get("kind") == "device-discovery" and p.get("device") in _P3G0C_KINDS


def _non_scan(rows):
    """the record's rows with the firmware-table scan's rows set aside (the rows this unit's own assertions are about)."""
    return [r for r in rows if not _is_p3g0c_payload(r["payload"])]


def _dd_identity(payload):
    if payload.lstrip().startswith("{"):
        try:
            p = json.loads(payload).get("payload") or {}
        except ValueError:
            return None
        if not isinstance(p, dict) or p.get("kind") != "device-discovery":
            return None
        dev = p.get("device")
        if dev in _P3G0C_KINDS:
            return None
        if dev == "network":
            return (dev, p.get("class"), p.get("mac"))
        return (dev, bool(p.get("present")))
    if not payload.startswith("device-discovery device="):
        return None
    m = re.search(r"device=(\w+)", payload)
    dev = m.group(1) if m else None
    if dev == "network":
        c = re.search(r"class=(\w+)", payload)
        mac = re.search(r"mac=([0-9a-f:]+)", payload)
        return (dev, c.group(1) if c else None, mac.group(1) if mac else None)
    p = re.search(r"present=0x([0-9a-f]+)", payload)
    return (dev, bool(int(p.group(1), 16))) if p else (dev, None)


def _is_dd_payload(payload):
    return _dd_identity(payload) is not None


def _dd_rows(rec):
    return [(i, r["payload"]) for i, r in enumerate(rec["rows"]) if _is_dd_payload(r["payload"])]


def _sa_rows(rec):
    return [(i, r["payload"]) for i, r in enumerate(rec["rows"]) if r["payload"].startswith("sealed-artifact")]


def _row_key(payload):
    """A row's payload for the row-for-row "same as today" comparisons, as a STRING (so a sorted() list
    mixing discovery and non-discovery rows stays comparable — a bare tuple beside a str is unorderable
    in Python 3, the plant this key's own shape must not re-introduce): a discovery row's PRE-P19b
    identity tuple, JSON-dumped deterministically (both shapes read the same way, _dd_identity above);
    the payload unchanged for every other row (self-check, sealed-artifact — untouched, still
    byte-for-byte)."""
    ident = _dd_identity(payload)
    return "dd:" + json.dumps(ident, sort_keys=True) if ident is not None else payload


_EPOCH = re.compile(r'"epoch":"0x[0-9a-f]{16}"')


def _masked(payloads):
    """The payloads with the clock epoch (the time) and every 64-hex digest set aside — the core module IS each
    build's own body.img, so its sealed-artifact row's hash differs between two builds of different trees.
    The epoch substitution keeps valid JSON (quoted on both sides) so a discovery row still parses."""
    return [re.sub(r"\b[0-9a-f]{64}\b", "<sha256>", _EPOCH.sub('"epoch":"<t>"', p)) for p in payloads]


def _sorted_keys(rows):
    """AWIG-RENAME-BULK (mtr :7924, a symmetry fix): the record's rows as sorted `_row_key` strings with the firmware-table scan's rows set aside
    (`_non_scan`, the module's own predicate, unchanged). Used on the CURRENT record and on the BASE record alike: the base is now the rebase commit,
    which writes the scan rows too."""
    return sorted(_row_key(p) for p in _masked(r["payload"] for r in _non_scan(rows)))


def _ordered_keys(rows):
    """As _sorted_keys, in record order (the row-for-row compare)."""
    return [_row_key(p) for p in _masked(r["payload"] for r in _non_scan(rows))]


def _serial_order(serial, first, then):
    """True iff the first line starting with `then` stands after the last line starting with `first`."""
    lines = serial.splitlines()
    fi = [i for i, ln in enumerate(lines) if ln.startswith(first)]
    ti = [i for i, ln in enumerate(lines) if ln.startswith(then)]
    return bool(fi) and bool(ti) and max(fi) < min(ti)


# Set aside by the line-for-line comparisons: the time and chance (as test_o01), and the build-layout facts that
# move when kmain's code grows (the free-frame count, the module load addresses, the core's own length — the core
# IS each build's body.img — and the core's hash). Every verdict line is compared as it is.
_VARIES = (
    re.compile(r"^(WALLCLOCK|ENTROPY-A|ENTROPY-B|TICKS): "),
    # C8 P19b (i) RE-POINT, board :5282: all three discovery rows now print the new JSON shape (archi
    # :5251), which HIST_COMMIT's frozen tree never produces (it prints the old bare-text form) — so a
    # line-for-line _stable() comparison can no longer see any of the three as equal by TEXT. Their
    # PRE-P19b identity (device + present/class+mac) is compared separately and precisely by
    # _dd_identity/_row_key (test_a_mounted_record_with_no_pair_appends_the_three_rows_as_today); here
    # they are simply set aside, exactly as WALLCLOCK/ENTROPY/TICKS already are for their own reasons.
    # matches EITHER shape: the new JSON row (this tree) or the old bare-text row (HIST_COMMIT, which
    # emits it forever) — both must be set aside for a cross-tree comparison to see identical line sets.
    re.compile(r'^DEVICE-DISCOVERY: (\{"payload":\{"kind":"device-discovery","device":"(block|network|clock)"'
               r'|device-discovery device=(block|network|clock))'),
    re.compile(r"^SERVE-ROW seq=0x[0-9a-f]+ num=0x000000e4 "),
    # C9-P3g0c RE-POINT (documented flip): the firmware-table scan's printed rows and its summary block, a block the frozen
    # base predates; set aside on both sides, only for the scan's own row kinds and the summary prefix (an extra line of
    # any other shape still reds: test_c9_p3g0c_the_scan_block_is_set_aside_and_nothing_else).
    re.compile(r'^(P3G0C-SUMMARY: |DEVICE-DISCOVERY: \{"payload":\{"kind":"device-discovery","device":"(' + "|".join(_P3G0C_KINDS) + r')")'),
    re.compile(r"^PMM: init, free frames="),
    # C8 P19b (i) RE-POINT, board :5282, driven by a real cross-tree diff: kmain.c/diskcheck.c/ata.c
    # grew (a new function + JSON row builders), which is exactly the "build-layout facts that move
    # when kmain's code grows" this comment block already names — it moved the free-frame count AT
    # EXIT by one frame on a one-module diskless boot (a binary-size/paging artifact, never exercised
    # by this plan's own code path: ata_identify is called only when disk_mounted, and a diskless boot
    # never mounts a disk). Set aside beside the already-masked "PMM: init, free frames=".
    re.compile(r"^FRAME-POOL-FREE-(AT-EXIT|LOWWATER): "),
)
_HEX64 = re.compile(r"\b[0-9a-f]{64}\b")


# C9-P3g0c RE-POINT (documented flip): the answer of the served append-open of the record file (num 0x101, flags 0x80441) is
# the record's own position, which grows by the rows the firmware-table scan appends (the line is otherwise identical to
# the frozen base's); only that field of that one row shape is set aside, so a changed row elsewhere still reds.
_RECORD_POSITION = re.compile(r"^(SERVE-ROW seq=0x[0-9a-f]+ num=0x00000101 cat=0x00000003 arg=0x0000000000080441 ans=)0x[0-9a-f]+( .*)$")


def _stable(serial):
    out = []
    for ln in serial.splitlines():
        if any(p.search(ln) for p in _VARIES):
            continue
        ln = _RECORD_POSITION.sub(r"\1<record-position>\2", ln)
        if ln.startswith(("MODULE: ", "CORE-MODULE: ")):
            ln = re.sub(r"phys=0x[0-9a-f]+", "phys=<addr>", ln)
            if ln.startswith("CORE-MODULE: "):
                ln = re.sub(r"len=0x[0-9a-f]+", "len=<core>", ln)
        if ln.startswith("SEALED-ARTIFACT"):
            ln = _HEX64.sub("<sha256>", ln)
        out.append(ln)
    return out


# C9-MAINT-1 (planning/exec/C9-MAINT-1-THE-FROZEN-BASE-COMPARISONS-LEARN-THE-LATER-LINES.md A1): THE EXPECTED
# DIFFERENCES between this tree's boot and HIST_COMMIT's frozen body. Each is a line a LATER unit added to every
# boot on purpose: (anchored full line, the cause, the evidence that attributed it). Applied by _frozen_base_pair
# ONLY at the three frozen-base comparison sites, NEVER inside _stable, because _stable also serves the control
# below (test_control_the_comparison_sees_a_changed_line), where an extra line is a real difference.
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


_SKIP = "SKIP BODY-BOOT: the body run needs the pinned guest (6.8.0-134) + nested qemu over SSH -p 2222"
_FULL = ("BODY-HALT", REFUSED_HALT)
_PAIR = ["sealed.img", "core.img"]


# ── A1: a handed pair with no record to hold the acts refuses the start ─────────────────────────────────
def _pair_diskless(fault=""):
    def run():
        out = _build("src", fault)
        tag = "pair-nodisk-%s" % (fault or "clean")
        return _boot(out, None, _PAIR, tag, ("BODY-REFUSED-HALT", "ENCLOSURE-ACTS"), 240, settle_s=10)
    return _once(("pair-nodisk", fault), run)


@unittest.skipUnless(GUEST, _SKIP)
class TestA1NoRecordRefuses(unittest.TestCase):
    def _assert_refused(self, b, disk_line):
        s = b["serial"]
        self.assertIn(disk_line, s)
        self.assertRegex(s, r"(?m)^MODULE: count=0x0*2 ", "both sealed artifacts handed")
        self.assertTrue(refused_for_no_record(s), "the no-record refusal, and nothing after:\n" + s[-1500:])
        self.assertNotIn("ENCLOSURE-ACTS", s)
        self.assertNotIn("SERVE-ACTS", s)
        self.assertTrue(b["alive"], "the refused body halts in place (qemu alive)")
        self.assertEqual(b["serial_at_marker"], s, "nothing was written during the settle window")

    def test_a_pair_with_no_record_disk_is_refused(self):
        self._assert_refused(_pair_diskless(), "DISK: ABSENT")

    def test_a_pair_whose_disk_carries_no_bodyfs_is_refused(self):
        def run():
            out = _build("src")
            return _boot(out, _blank_disk("blank"), _PAIR, "pair-blankdisk",
                         ("BODY-REFUSED-HALT", "ENCLOSURE-ACTS"), 240, settle_s=10)
        self._assert_refused(_once(("pair-blank",), run), "DISK: FS-FAIL")

    def test_plant_the_skip_restored_reaches_the_enclosure(self):
        s = _pair_diskless("PLANT_O01B_NO_RECORD_SKIPS")["serial"]
        self.assertIn("DISK: ABSENT", s)
        self.assertIn("ENCLOSURE-ACTS", s, "under the plant the worker runs with no record")
        self.assertFalse(refused_for_no_record(s), "A1's check reds under the plant")

    @unittest.skipUnless(_GIT_OK, "SKIP NO-GIT: 'as today' boots the unmodified body from git")
    def test_a_zero_module_diskless_boot_equals_the_unmodified_body(self):
        def run(tree):
            out = _build(tree, interp=False)
            return _boot(out, None, [], "zero-nodisk-%s" % tree, _FULL, 180)
        now, base = _once(("zero", "src"), lambda: run("src")), _once(("zero", "base"), lambda: run("base"))
        self.assertIn("DISK: ABSENT", now["serial"])
        self.assertNotIn("BOOT-REFUSED", now["serial"])
        self.assertIn("BODY-HALT", now["serial"].splitlines())
        self.assertGreater(len(_stable(now["serial"])), 60)
        self.assertEqual(*_frozen_base_pair(_stable(now["serial"]), _stable(base["serial"])))

    @unittest.skipUnless(_GIT_OK, "SKIP NO-GIT: 'as today' boots the unmodified body from git")
    def test_a_one_module_diskless_boot_equals_the_unmodified_body(self):
        def run(tree):
            out = _build(tree)
            return _boot(out, None, ["sealed.img"], "one-nodisk-%s" % tree, _FULL, 420)
        now, base = _once(("one", "src"), lambda: run("src")), _once(("one", "base"), lambda: run("base"))
        self.assertIn("DISK: ABSENT", now["serial"])
        self.assertRegex(now["serial"], r"(?m)^MODULE: count=0x0*1 ")
        self.assertNotIn("BOOT-REFUSED", now["serial"])
        self.assertGreater(len(_stable(now["serial"])), 60)
        self.assertEqual(*_frozen_base_pair(_stable(now["serial"]), _stable(base["serial"])))

    def test_control_the_comparison_sees_a_changed_line(self):
        s = "DISK: ABSENT\nENCLOSURE-ACTS: PASS\n"
        self.assertNotEqual(_stable(s), _stable(s.replace("ENCLOSURE-ACTS: PASS", "ENCLOSURE-ACTS: PASX")))

    def test_c9_p3g0c_the_scan_block_is_set_aside_and_nothing_else(self):
        # the scan's printed rows and summary are set aside by _stable, and by nothing wider: a discovery row of another
        # device, or any other extra line, still reds; and the record-side helpers see the scan rows as the scan's only.
        row = ('DEVICE-DISCOVERY: {"payload":{"kind":"device-discovery","device":"fw-table","present":true,"sig":"FACP"}} [record=none]')
        base = "DISK: ABSENT\nENCLOSURE-ACTS: PASS\n"
        with_scan = base + row + "\nP3G0C-SUMMARY: begin mode=print\n"
        self.assertEqual(_stable(with_scan), _stable(base))
        self.assertNotEqual(_stable(base + row.replace("fw-table", "gpu") + "\n"), _stable(base))
        self.assertNotEqual(_stable(base + "P3G0C: row too long\n"), _stable(base))
        pos = "SERVE-ROW seq=0x00000019 num=0x00000101 cat=0x00000003 arg=0x0000000000080441 ans=0x0000000000000424 sig=0x00000000 chain=0x00000000 SERVED"
        self.assertEqual(_stable(pos), _stable(pos.replace("0x0000000000000424", "0x0000000000000406")), "the record position is set aside")
        self.assertNotEqual(_stable(pos), _stable(pos.replace("arg=0x0000000000080441", "arg=0x0000000000080442")), "another row shape is not")
        self.assertNotEqual(_stable(pos), _stable(pos.replace("sig=0x00000000", "sig=0x00000001")), "another field of the row is not")
        payload = '{"payload":{"kind":"device-discovery","device":"fw-table","present":true,"sig":"FACP"}}'
        three = '{"payload":{"kind":"device-discovery","device":"block","present":true}}'
        self.assertTrue(_is_p3g0c_payload(payload))
        self.assertFalse(_is_p3g0c_payload(three))
        self.assertIsNone(_dd_identity(payload))
        self.assertEqual(_dd_identity(three), ("block", True))
        self.assertEqual(_non_scan([{"payload": payload}, {"payload": three}]), [{"payload": three}])


# AWIG-RENAME-BULK (mtr :7924): the PLANTS of the symmetry fix (an ADDITION, host-only, no guest). Each passes by asserting a red.
class TestBaseSideScanSymmetry(unittest.TestCase):
    SCAN = '{"payload":{"kind":"device-discovery","device":"fw-table","present":true,"sig":"FACP"}}'
    BLOCK = '{"payload":{"kind":"device-discovery","device":"block","present":true}}'
    NET = '{"payload":{"kind":"device-discovery","device":"network","present":true,"class":"nic","mac":"52:54:00:12:34:56"}}'
    SA = "sealed-artifact core"

    def _rows(self, *payloads):
        return [{"payload": p} for p in payloads]

    def _now(self):
        return self._rows("self-check", self.SA, self.BLOCK, self.NET)

    def _base(self):      # the rebase body's record: the same rows plus the scan block interleaved
        return self._rows("self-check", self.SCAN, self.SA, self.SCAN, self.BLOCK, self.NET, self.SCAN)

    def test_the_scan_block_is_set_aside_from_both_sides_at_both_sites(self):
        self.assertEqual(_sorted_keys(self._now()), _sorted_keys(self._base()))
        self.assertEqual(_ordered_keys(self._now()), _ordered_keys(self._base()))

    def test_PLANT_a_non_scan_row_added_to_the_base_side_only_reds_at_both_sites(self):
        base = self._base() + self._rows("an-extra-row")
        self.assertNotEqual(_sorted_keys(self._now()), _sorted_keys(base))
        self.assertNotEqual(_ordered_keys(self._now()), _ordered_keys(base))

    def test_PLANT_a_base_side_reorder_reds_at_the_ordered_site(self):
        base = self._rows("self-check", self.BLOCK, self.SA, self.NET)       # the same rows, the discovery row moved ahead of the SA row
        self.assertEqual(_sorted_keys(self._now()), _sorted_keys(base), "only re-ordered: the sorted site sees the same rows")
        self.assertNotEqual(_ordered_keys(self._now()), _ordered_keys(base))

    def test_PLANT_a_block_discovery_row_on_the_base_side_is_not_set_aside_and_reds(self):
        base = self._base() + self._rows(self.BLOCK)
        self.assertEqual(len(_non_scan(base)), len(_non_scan(self._base())) + 1)
        self.assertNotEqual(_sorted_keys(self._now()), _sorted_keys(base))
        self.assertNotEqual(_ordered_keys(self._now()), _ordered_keys(base))

    def test_PLANT_the_same_extra_row_on_the_current_side_only_reds(self):
        now = self._now() + self._rows("an-extra-row")
        self.assertNotEqual(_sorted_keys(now), _sorted_keys(self._base()))
        self.assertNotEqual(_ordered_keys(now), _ordered_keys(self._base()))


# ── A3: the discovery rows are appended only after the verdict passes ───────────────────────────────────
def _genesis(tree, fault=""):
    """A fresh record's first boot with both sealed artifacts; the disk is kept for the re-boots."""
    def run():
        out = _build(tree, fault)
        tag = "genesis-%s-%s" % (tree, fault or "clean")
        img = _mkdisk(tag)
        b = _boot(out, img, _PAIR, tag, _FULL, 420)
        return out, img, b, _record(img)
    return _once(("genesis", tree, fault), run)


def _tampered_reboot(tree, fault=""):
    def run():
        out, g_img, g, g_rec = _genesis(tree, fault)
        tag = "tamper-%s-%s" % (tree, fault or "clean")
        img = _copy_disk(g_img, tag)
        before = _record(img)
        _tamper(out, "core.img", "core-tampered.img", 3000)
        b = _boot(out, img, ["sealed.img", "core-tampered.img"], tag, ("BODY-REFUSED-HALT", "ENCLOSURE-ACTS"),
                  240, settle_s=5)
        after = _record(img)
        _ssh("rm -f %s" % img, timeout=30)
        return before, b, after
    return _once(("tamper", tree, fault), run)


def _clean_reboot():
    def run():
        out, g_img, g, g_rec = _genesis("src")
        img = _copy_disk(g_img, "reboot-src")
        b = _boot(out, img, _PAIR, "reboot-src", _FULL, 420)
        after = _record(img)
        _ssh("rm -f %s" % img, timeout=30)
        return g_rec, b, after
    return _once(("reboot",), run)


def _one_module_disk(tree):
    def run():
        out = _build(tree)
        tag = "one-disk-%s" % tree
        img = _mkdisk(tag)
        b = _boot(out, img, ["sealed.img"], tag, _FULL, 420)
        rec = _record(img)
        _ssh("rm -f %s" % img, timeout=30)
        return b, rec
    return _once(("one-disk", tree), run)


@unittest.skipUnless(GUEST, _SKIP)
class TestA3AppendAfterVerdict(unittest.TestCase):
    def test_a_refused_reboot_appends_nothing_to_the_record(self):
        before, b, after = _tampered_reboot("src")
        s = b["serial"]
        self.assertIn("SEALED-ARTIFACT CORE: FAIL", s)
        self.assertGreater(len(before["rows"]), 5, "the genesis record was read")
        self.assertEqual(len(after["rows"]), len(before["rows"]), "the entry count before and after are equal")
        self.assertEqual(after["record"]["len"], before["record"]["len"], "the record's length did not move")
        self.assertTrue(refused_boot_wrote_nothing(before, after, s))
        self.assertNotIn("DEVICE-DISCOVERY", s, "no discovery row was appended or printed")
        self.assertTrue(b["alive"])

    def test_plant_the_early_append_grows_the_refused_record_by_three(self):
        before, b, after = _tampered_reboot("src", "PLANT_O01B_DISCOVERY_FIRST")
        s = b["serial"]
        self.assertIn("SEALED-ARTIFACT CORE: FAIL", s)
        self.assertIn(SEALED_LINE, s, "the plant still refuses the start")
        self.assertEqual(len(_non_scan(after["rows"])), len(_non_scan(before["rows"])) + 3, "the refused boot wrote three rows")
        self.assertFalse(refused_boot_wrote_nothing(before, after, s), "A3's check reds under the plant")

    def test_a_first_boot_records_the_sealed_artifact_rows_then_the_discovery_rows(self):
        out, img, b, rec = _genesis("src")
        s = b["serial"]
        self.assertIn("SEALED-ARTIFACT-ACTS: PASS", s)
        self.assertIn("BODY-HALT", s.splitlines())
        sa, dd = _sa_rows(rec), _dd_rows(rec)
        self.assertEqual(len(sa), 2)
        self.assertEqual(len(dd), 3)
        self.assertLess(max(i for i, _ in sa), min(i for i, _ in dd), "the discovery rows follow the SA rows")
        self.assertEqual([i for i, _ in dd], [sa[-1][0] + 1, sa[-1][0] + 2, sa[-1][0] + 3], "directly after")
        self.assertTrue(_serial_order(s, "SEALED-ARTIFACT-ACTS: PASS", "DEVICE-DISCOVERY"))

    @unittest.skipUnless(_GIT_OK, "SKIP NO-GIT: 'the same payloads as today' boots the unmodified body")
    def test_the_first_boots_rows_are_todays_rows_in_the_new_order(self):
        _o, _i, _b, now = _genesis("src")
        _o, _i, _b, base = _genesis("base")
        # C8 P19b (i) RE-POINT, board :5282: compared by PRE-P19b identity (device + present/class+mac),
        # the fields BOTH shapes carry — never the new model/serial/sectors/wwn fields BASE's frozen
        # tree cannot produce (C8 P19b's own growth, archi :5251, asserted by test_c8_p19b_fingerprint_i.py).
        self.assertEqual([_dd_identity(p) for _, p in _dd_rows(now)], [_dd_identity(p) for _, p in _dd_rows(base)],
                         "the same discovery identity exported, in the fields both shapes carry")
        self.assertEqual(_sorted_keys(now["rows"]), _sorted_keys(base["rows"]),      # AWIG-RENAME-BULK (mtr :7924): the scan set aside on BOTH sides
                         "the same rows, only re-ordered")
        # AWIG-RENAME-BULK (mtr :7924), a RESTATEMENT inside this test: the base is the rebase commit, whose body already appends the discovery rows after the
        # verdict, so the old control ("the unmodified body appended the discovery rows first") no longer holds of a booted base. The fact that the order check
        # CAN fail is held by test_control_the_order_check_sees_the_early_append (TestSourceShape), the control of record.
        self.assertGreater(min(i for i, _ in _dd_rows(base)), max(i for i, _ in _sa_rows(base)),
                           "control: the rebase body, like today's, appends the discovery rows after the SA rows")

    def test_a_passing_reboot_appends_the_three_discovery_rows_after_the_recheck(self):
        g_rec, b, after = _clean_reboot()
        s = b["serial"]
        self.assertIn("SEALED-ARTIFACT CORE: PASS", s)
        self.assertIn("SEALED-ARTIFACT-ACTS: PASS", s)
        self.assertTrue(_serial_order(s, "SEALED-ARTIFACT-ACTS: PASS", "DEVICE-DISCOVERY"))
        new = after["rows"][len(g_rec["rows"]):]
        self.assertEqual([r["payload"] for r in after["rows"][:len(g_rec["rows"])]],
                         [r["payload"] for r in g_rec["rows"]], "the genesis rows are kept")
        # C8 P19b (i) RE-POINT, board :5282: the device name read via _dd_identity (either shape),
        # never a space-split of the old bare-text row.
        self.assertEqual([_dd_identity(r["payload"])[0] for r in new[:3]],
                         ["block", "network", "clock"], "the three discovery rows come first")
        self.assertEqual(sum(1 for r in new if _is_dd_payload(r["payload"])), 3)

    @unittest.skipUnless(_GIT_OK, "SKIP NO-GIT: 'as today' boots the unmodified body from git")
    def test_a_mounted_record_with_no_pair_appends_the_three_rows_as_today(self):
        b_now, rec_now = _one_module_disk("src")
        b_base, rec_base = _one_module_disk("base")
        self.assertEqual(len(_dd_rows(rec_now)), 3)
        self.assertEqual(_sa_rows(rec_now), [])
        # C8 P19b (i) RE-POINT, board :5282: row-for-row by _row_key (a discovery row's PRE-P19b
        # identity tuple; every other row unchanged) — see test_the_first_boots_rows_are_todays_rows_in_the_new_order.
        self.assertEqual(_ordered_keys(rec_now["rows"]), _ordered_keys(rec_base["rows"]),      # AWIG-RENAME-BULK (mtr :7924): the scan set aside on BOTH sides
                         "the record, row for row, as today")
        self.assertEqual(*_frozen_base_pair(_stable(b_now["serial"]), _stable(b_base["serial"])),
                         "the serial, line for line, as today")

    def test_control_the_record_check_sees_a_grown_record(self):
        before = {"rows": [{"payload": "a"}]}
        grown = {"rows": [{"payload": "a"}, {"payload": "device-discovery device=block present=0x00000001"}]}
        s = SEALED_LINE + " (x)\n" + REFUSED_HALT + "\n"
        self.assertTrue(refused_boot_wrote_nothing(before, before, s))
        self.assertFalse(refused_boot_wrote_nothing(before, grown, s))


if __name__ == "__main__":
    unittest.main()
