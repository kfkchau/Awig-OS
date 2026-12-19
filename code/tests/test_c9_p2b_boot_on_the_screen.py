# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: test · OS-architecture vocabulary (a
# multiboot1 video request, the framebuffer description the loader hands the kernel, VGA text memory, a
# console that mirrors the serial byte stream to the screen). Builds and boots the body and the stick in the
# pinned lab guest's nested qemu only, never on real hardware. NON-GOAL: no offensive capability. Validate by
# building and reading. Full declaration: SCOPE-STATEMENT.md.
"""C9-P2b acceptance — THE BOOT ON THE SCREEN (planning/exec/C9-P2b-THE-BOOT-ON-THE-SCREEN.md, RE-MINT 1,
sha 79b1b5c6; archi :6045, ruled :6060 (1A, 2A); fence amended mgr :6068/:6069).

The body mirrors its COM1 byte stream onto the screen the loader describes (src/awigos/body/console.c, called from
serial_putc AFTER the COM1 write); the stick's GRUB branches on $grub_platform (pc: console serial; efi:
serial). The law of the unit: the COM1 stream is unchanged except NAMED lines.

CLASSES (the spike first, as ruled):
  TestSpikeGrubSerialUnderOvmf  the A0 spike, re-run: under OVMF GRUB's WARNING line goes when the kernel
                                asks for video (V1), and `console serial` doubles GRUB's lines (V3).
  TestGlyphTable / TestDecode / TestSerialComparator / TestStaticShape   host-only: the authored glyph
                                table, the screen decoder, the A1 comparator and the source shape, each with
                                a plant that reds (L19).
  TestA1SerialUnchanged         three boots (-kernel, stick under OVMF, stick under SeaBIOS) pre-edit
                                (PRE_EDIT_REF) and post-edit, compared line by line; the ECHO plant reds.
  TestA2ScreenShapes            R1-SCREEN-GOP / -VGA / -NONE (C9-P2a's own command lines, verbatim), the
                                screen read back from the guest's memory through the qemu monitor alone and
                                decoded with the SAME glyph table; the DROP plant reds.
  TestA4StickRebuilt            probe.img byte-identical over two build directories.

A LATER UNIT that changes the body's COM1 lines by design re-points PRE_EDIT_REF (the C9-P1k re-point form).
AWIG-RENAME-BULK (mtr ruling, board :7901): with pre at the rebase commit the A1 expectation is GRUB's WARNING 0 and 0 and the scan block set aside from both sides (compare_serial born_clean=True); the P2b-era 1-and-0 comparison stays evidenced in P2b's own filed folder.

Usage (guest-driven, from the repo root):
    PYTHONPATH=src:tests python3 -m unittest tests.test_c9_p2b_boot_on_the_screen -v
"""
import base64
import gzip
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
import body_boot_guard as bbg  # noqa: E402  one nested boot at a time, own pidfile, never a name kill
import test_c9_p2a_machine_shapes as p2a  # noqa: E402  the cells' command lines, verbatim

EVID = os.path.join(ROOT, "planning", "evidence", "C9-P2b-THE-BOOT-ON-THE-SCREEN")
SPIKE_DIR = os.path.join(EVID, "spike-grub-serial")
CONSOLE_C = os.path.join(ROOT, "src", "awigos", "body", "console.c")
SERIAL_C = os.path.join(ROOT, "src", "awigos", "body", "serial.c")
BOOT_S = os.path.join(ROOT, "src", "awigos", "body", "boot.S")
MKPROBE = os.path.join(ROOT, "tools", "probe", "mkprobe.sh")

import rebase_pin  # noqa: E402  (REBASE_COMMIT, AWIG-RENAME-BULK)
PRE_EDIT_REF = rebase_pin.REBASE_COMMIT   # AWIG-RENAME-BULK (BASE-PIN class E, ruled): the pre-edit tree is the tree the renamed source began from (was ec086e6ab, a flat-era commit that prints the old banner); with pre here the A1 expectation is 0 and 0 (born_clean), the P2b-era 1-and-0 stays evidenced in P2b's own filed folder
_SSH = p2a._SSH
_WD = "<HOME>/p2b-scratch"    # this unit's OWN guest scratch tree; never another unit's
RUNMOD = p2a.RUNMOD

GRUB_WARNING = "WARNING: no console will be available to OS"
BODY_FIRST = "Awig OS body: memory bring-up"
HALT = "BODY-HALT"

# Evidence copies are written only when the evidence run asks (AWIGOS_P2B_EVIDENCE=1); a plain run reads none.
_KEEP = bool(os.environ.get("AWIGOS_P2B_EVIDENCE"))


def _keep(name, data):
    if not _KEEP:
        return
    os.makedirs(EVID, exist_ok=True)
    mode = "wb" if isinstance(data, bytes) else "w"
    with open(os.path.join(EVID, name), mode) as f:
        f.write(data)


# ============================================================================================
# THE GLYPH TABLE — parsed from console.c itself, so the drawing and the reading share one table
# ============================================================================================

CELL_W, CELL_H, GLYPH_W, GLYPH_H = 8, 16, 5, 7
_GLYPH_LINE = re.compile(r"/\* 0x([0-9A-F]{2}) .{3} \*/ \{([^}]*)\}")


def glyph_table(text=None):
    """{char: (7 row strings of '.'/'#')} for 0x20..0x7E, parsed from console.c's GLYPHS initializer (each row a
    5-bit binary literal, bit 4 the leftmost dot)."""
    if text is None:
        with open(CONSOLE_C, encoding="utf-8") as f:
            text = f.read()
    table = {}
    for code, body in _GLYPH_LINE.findall(text):
        rows = tuple(b.replace("0", ".").replace("1", "#") for b in re.findall(r"0b([01]{5})\b", body))
        table[chr(int(code, 16))] = rows
    return table


def glyph_defects(table):
    """Every reason the table cannot be decoded unambiguously (empty list == sound)."""
    bad = []
    want = [chr(c) for c in range(0x20, 0x7F)]
    if sorted(table) != want:
        bad.append("not exactly 0x20..0x7E: missing %r extra %r"
                   % (sorted(set(want) - set(table)), sorted(set(table) - set(want))))
    for ch, rows in table.items():
        if len(rows) != GLYPH_H or any(len(r) != GLYPH_W for r in rows):
            bad.append("glyph %r is not %dx%d" % (ch, GLYPH_W, GLYPH_H))
    seen = {}
    for ch, rows in sorted(table.items()):
        if rows in seen:
            bad.append("glyphs %r and %r are identical" % (seen[rows], ch))
        seen[rows] = ch
    if table.get(" ") and any("#" in r for r in table[" "]):
        bad.append("space is not blank")
    return bad


# ============================================================================================
# THE CONSOLE MODEL (the expected screen, from the serial bytes) and THE DECODERS (the read screen)
# ============================================================================================

def model_screen(data, cols, rows, drop_prefix=None, start_row=0):
    """The screen console.c leaves after `data` (the body's bytes): CR -> column 0; LF -> next line, column
    0; TAB -> next multiple of 8; 0x20..0x7E drawn; other bytes not drawn; wrap at `cols`; at the last row a
    jump scroll up by rows // 2.
    Returns (grid rows as strings, number of lines the body produced)."""
    grid = [[" "] * cols for _ in range(rows)]
    r, c = start_row, 0
    produced = 1

    def newline():
        nonlocal r, c, produced
        c = 0
        produced += 1
        if r + 1 < rows:
            r += 1
        else:                                   # console.c's jump scroll: up by half the rows (>= 1)
            j = rows // 2 or 1
            del grid[:j]
            grid.extend([" "] * cols for _ in range(j))
            r = rows - j

    def put(ch):
        nonlocal c
        if c >= cols:
            newline()
        grid[r][c] = ch
        c += 1

    lines = data.split("\n")
    for i, line in enumerate(lines):
        if drop_prefix is not None and line.startswith(drop_prefix):
            continue
        for ch in line:
            o = ord(ch)
            if ch == "\r":
                c = 0
            elif ch == "\t":
                put(" ")
                while c % 8 and c < cols:
                    put(" ")
            elif 0x20 <= o <= 0x7E:
                put(ch)
        if i < len(lines) - 1:
            newline()
    return ["".join(row) for row in grid], produced


def decode_rgb(buf, width, height, pitch, bypp, table=None):
    """Read the console's 8x16 cells back out of an RGB framebuffer: a dot is lit when any byte of the pixel
    at (1 + column, 1 + 2 * row) inside the cell is non-zero; the 35 dots are looked up in the glyph table.
    A cell that matches no glyph decodes as '\\x7f' (never a guess)."""
    table = table or glyph_table()
    inverse = {rows: ch for ch, rows in table.items()}
    out = []
    for cr in range(height // CELL_H):
        line = []
        for cc in range(width // CELL_W):
            dots = []
            for gy in range(GLYPH_H):
                y = cr * CELL_H + 1 + 2 * gy
                row = []
                for gx in range(GLYPH_W):
                    x = cc * CELL_W + 1 + gx
                    off = y * pitch + x * bypp
                    row.append("#" if any(buf[off:off + bypp]) else ".")
                dots.append("".join(row))
            line.append(inverse.get(tuple(dots), "\x7f"))
        out.append("".join(line))
    return out


def render_rgb(screen_rows, width, height, pitch, bypp, table=None):
    """The host-side twin of console.c draw_cell, used only by the host-only decoder test."""
    table = table or glyph_table()
    buf = bytearray(pitch * height)
    for cr, text in enumerate(screen_rows):
        for cc, ch in enumerate(text):
            g = table.get(ch, table[" "])
            for gy in range(GLYPH_H):
                for gx in range(GLYPH_W):
                    if g[gy][gx] == "#":
                        for dy in (0, 1):
                            off = (cr * CELL_H + 1 + 2 * gy + dy) * pitch + (cc * CELL_W + 1 + gx) * bypp
                            buf[off:off + bypp] = b"\xff" * bypp
    return bytes(buf)


def decode_ega(buf, cols, rows):
    return ["".join(chr(buf[(r * cols + c) * 2]) for c in range(cols)) for r in range(rows)]


def screen_matches(decoded, expected):
    """Row-for-row equality, trailing blanks ignored (the console clears with spaces)."""
    d = [x.rstrip() for x in decoded]
    e = [x.rstrip() for x in expected]
    return d == e, [(i, a, b) for i, (a, b) in enumerate(zip(d, e)) if a != b][:5]


# ============================================================================================
# THE A1 COMPARATOR — line by line; named lines by fixed prefix and length; nothing else may move
# ============================================================================================

# NAMED LINES (A0, R1-A0-confirm.txt §5). Each is a line whose content is a function of something that
# differs between two boots or two builds BY DESIGN, never of the console: (class, the line's fixed start,
# the fields allowed to move). Every other byte of the line must be equal and its length must hold.
#   per-boot  differs between two boots of the SAME image (measured, R1-A0-noise.txt): the timer ticks, the
#             wall clock, the entropy draws, the clock act's answer (num 0xe4, `ans` is the time read), the
#             record rows' times, the clock device's epoch trait and the hashes that chain the rows, the
#             boot-facts digest (it folds the clock), and the on-body test run's own timing.
#   per-build the image and the carried tree this unit changes: the free-frame counts (the PMM reserves the
#             image and the modules), each module's placement, length and digest, and each digest of an
#             artifact that carries the body or the tree.
_H8, _H16, _H64 = "[0-9a-f]{8}", "[0-9a-f]{16}", "[0-9a-f]{64}"
# the record rows' per-boot fields (times, hashes, the clock epoch): the per-boot SERIAL-ROW entry below, and the
# C9-MAINT-1 per-build SERIAL-ROW entry, which masks these AND the pen's record numbers (compare_serial accepts a
# line only when ONE entry's mask makes it equal, so that entry must carry the per-boot fields too).
_ROW_PER_BOOT = r"\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d\.\d{6}\+00:00|(?<=sha256:)%s|(?<=\"epoch\":\"0x)%s" % (_H64, _H16)
NAMED_LINES = (
    ("per-boot", r"TICKS: 0x", r"(?<=0x)" + _H8),
    ("per-boot", r"WALLCLOCK: y=", r"(?<=0x)" + _H8),
    ("per-boot", r"ENTROPY-[AB]: ", r"[0-9a-f]{32}"),
    ("per-boot", r"SERVE-ROW seq=0x%s num=0x000000e4 " % _H8, r"(?<=ans=0x)" + _H16),
    ("per-boot", r"SERIAL-ROW: \{", _ROW_PER_BOOT),
    ("per-boot", r"BOOT-FACTS: sha256=", r"(?<=sha256=)" + _H64),
    ("per-boot", r"Ran \d+ tests? in \d+\.\d{3}s$", r"\d+\.\d{3}(?=s$)"),
    ("per-build", r"PMM: init, free frames=0x", r"(?<=0x)" + _H8),
    ("per-build", r"FRAME-POOL-FREE-(AT-EXIT|LOWWATER): 0x", r"(?<=0x)" + _H8),
    ("per-build", r"MODULE: count=0x", r"(?<=phys=0x)%s|(?<=len=0x)%s" % (_H16, _H16)),
    ("per-build", r"(TREE|SEGMENT)-MODULE: len=0x", r"(?<=len=0x)%s|(?<=sha256=)%s" % (_H16, _H64)),
    ("per-build", r"CORE-MODULE: phys=0x", r"(?<=0x)" + _H16),
    ("per-build", r"SEGMENT-DIGEST: %s OK$" % _H64, _H64),
    ("per-build", r"ARTIFACT (core|tree): %s MATCH$" % _H64, _H64),
    # C9-MAINT-1 (A1 (iii); planning/evidence/C9-MAINT-1-THE-FROZEN-BASE-COMPARISONS-LEARN-THE-LATER-LINES/
    # DIFFS.txt): the pen's rows carry the founding's own record numbers, so the digits after "record_id":
    # "region_rec_ and after "seq": move with the founding's record count (two records since PRE_EDIT_REF:
    # 0b2108b83 C9-P5a step 26, ac22a66ce C9-P5b step 27). Only those two digit runs are newly masked; every
    # other field of the row is compared, at the same length and line count.
    ("per-build", r"SERIAL-ROW: \{",
     _ROW_PER_BOOT + r'|(?<="record_id":"region_rec_)\d+|(?<="seq":)\d+'),
)


def _masked(entry, line):
    _cls, start, field = entry
    if not re.match(start, line):
        return None
    return re.sub(field, lambda m: "\x00" * len(m.group()), line)


# C9-MAINT-10 (planning/exec/C9-MAINT-10-THE-RAN-LINE-OF-A-BOOT-MAY-CHANGE-WIDTH.md A1): two per-boot fields whose PRINTED
# WIDTH lawfully moves. The mask keeps the length of what it masks, and compare_serial keeps the length of the line, so a
# field that prints in more or fewer bytes than the boot before it can never be equal under any mask. Each waiver below is
# one helper: it runs only when the named set carries the entry that governs the line, replaces the moving field by one
# fixed token on each side BEFORE the length rule and before the entries' masks, and touches nothing else of the line.
#   the Ran line   the seconds of `Ran N tests in S.SSSs` print one byte wider when a boot crosses ten seconds
#   a row stamp    Python's isoformat prints the six-digit fraction only when the microsecond is not 0
# A field of any other shape (a two-decimal or four-decimal seconds, a five-digit fraction, another offset, a missing
# stamp) is not matched, is not tokenised, and the line compares as written.
_RAN_START = r"Ran \d+ tests? in \d+\.\d{3}s$"
_ROW_START = r"SERIAL-ROW: \{"
_RAN_LINE = re.compile(r"(Ran \d+ tests? in )\d+\.\d{3}(s)")
_ROW_STAMP = re.compile(r"\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d(?:\.\d{6})?\+00:00")
_WIDTH_TOKEN = "\x01"


def _waive_ran_seconds(line, named):
    """The Ran line's seconds field replaced by one token, when the set names the Ran entry; the test count, the words,
    the three decimals' shape and the final `s` stay in the line."""
    if any(e[1] == _RAN_START for e in named):
        m = _RAN_LINE.fullmatch(line)
        if m:
            return m.group(1) + _WIDTH_TOKEN + m.group(2)
    return line


def _waive_row_stamps(line, named):
    """Each row stamp (with or without its six-digit fraction) replaced by one token, when the set names the SERIAL-ROW
    entry and the line is a row; the entries' masks then act on every other per-boot and per-build field of the row."""
    if any(e[1] == _ROW_START for e in named) and re.match(_ROW_START, line):
        return _ROW_STAMP.sub(_WIDTH_TOKEN, line)
    return line


# C9-P3g0c (documented flip, A0-named): a body boot now ends with the firmware-table scan: its rows (the DEVICE-DISCOVERY lines
# of the scan's own row kinds, printed with `[record=none]` on a boot with no record disk) and its summary block
# (`P3G0C-SUMMARY: ` lines). They are a block the pre-edit image predates, so exactly the lines of those two shapes are set
# aside from post; a line of any other shape, and a DEVICE-DISCOVERY line of another device, still red. The cut is a
# parameter (`p3g0c_cut=False` is the plant that removes it).
# C9-P3g0e RE-POINT (documented flip, A0-named): the scan also writes the OTHER mass-storage controllers' two rows (pci-stor, pci-stor-caps); every boot
# here has a disk on the IDE bus, so each now writes them and they are set aside with the scan's other kinds (the NVMe kinds are not here: no boot here has one).
# C9-P3g0f RE-POINT (documented flip, A0-named): the scan also writes one `pci-msi` row per message-signalled capability a described function lists; the stick boots here
# carry `-device qemu-xhci`, whose function lists MSI-X, so each now writes one and it is set aside with the scan's other kinds.
# C9-P3g0g RE-POINT (documented flip, A0-named): the scan also writes one `pci-xhci-legsup` row per xHCI (its legacy-support ownership, read by loads); the same stick boots carry
# `-device qemu-xhci`, so each now writes one and it is set aside with the scan's other kinds. No boot here has a translation unit, so `fw-dmar-status` is not named.
_P3G0C_KINDS = ("fw-map", "fw-map-range", "fw-root", "fw-root-table", "fw-table", "fw-dsdt", "fw-dmar", "fw-dmar-unit",
                "fw-dmar-scope", "fw-dmar-rmrr", "fw-madt", "fw-madt-count", "fw-ioapic", "fw-iso", "pci-fn", "pci-pirq",
                "pci-walk", "pci-xhci", "pci-xhci-bar", "pci-xhci-caps", "pci-stor", "pci-stor-caps", "pci-msi", "pci-xhci-legsup", "owed")
_P3G0C_ROW = re.compile(r'DEVICE-DISCOVERY: \{"payload":\{"kind":"device-discovery","device":"([a-z0-9-]+)"')


def _is_p3g0c_line(line):
    line = line.rstrip("\r")
    if line.startswith("P3G0C-SUMMARY: "):
        return True
    m = _P3G0C_ROW.match(line)
    return bool(m) and m.group(1) in _P3G0C_KINDS


def compare_serial(pre, post, ovmf_grub, named=None, p3g0c_cut=True, born_clean=False):
    """(ok, reasons). `pre`/`post` are whole serial captures (CR kept). Equal byte for byte except: on an
    OVMF stick boot GRUB's WARNING line is absent post-edit (1A, by name), and each NAMED line moves only
    its named field, at the same length. Line ORDER and COUNT are otherwise exact.
    born_clean (default False; AWIG-RENAME-BULK, mtr ruling board :7901): True ONLY where `pre` is the rebase commit's boot,
    a tree born with this unit's flips. Then the WARNING expectation is 0 and 0, and the scan block (`_is_p3g0c_line`,
    unchanged) is set aside from BOTH sides; a line of any other shape on either side still reds."""
    named = NAMED_LINES if named is None else named
    reasons = []
    a = pre.split("\n")
    b = post.split("\n")
    if ovmf_grub:
        wa = [i for i, ln in enumerate(a) if ln.strip("\r") == GRUB_WARNING]
        wb = [i for i, ln in enumerate(b) if ln.strip("\r") == GRUB_WARNING]
        if born_clean:
            if wa or wb:
                reasons.append("GRUB WARNING: pre has %d, post has %d (expect 0 and 0, pre being the rebase commit)"
                               % (len(wa), len(wb)))
        elif len(wa) != 1 or wb:
            reasons.append("GRUB WARNING: pre has %d, post has %d (expect 1 and 0)" % (len(wa), len(wb)))
        a = [ln for ln in a if ln.strip("\r") != GRUB_WARNING]
    # C9 P3c (documented flip, A0-named): every body boot now prints ONE `BOX: none (no guest module)` line after
    # CLOCK-ACTS (src/awigos/body/vmx.c box_run). The pre-edit image predates it, so exactly that one line is set aside
    # from post, once; any other added, dropped or moved line still reds.
    BOX_NONE = "BOX: none (no guest module)"
    wb = [i for i, ln in enumerate(b) if ln.strip("\r") == BOX_NONE]
    if len(wb) == 1 and BOX_NONE not in [ln.strip("\r") for ln in a]:
        b = b[:wb[0]] + b[wb[0] + 1:]
    if p3g0c_cut:
        b = [ln for ln in b if not _is_p3g0c_line(ln)]
        if born_clean:
            a = [ln for ln in a if not _is_p3g0c_line(ln)]
    if len(a) != len(b):
        reasons.append("line count %d pre vs %d post" % (len(a), len(b)))
    for i, (x, y) in enumerate(zip(a, b)):
        if x == y:
            continue
        xs, ys = x.rstrip("\r"), y.rstrip("\r")
        # C9-MAINT-10: the two named width waivers, before the length rule and the masks (see the helpers above)
        xs, ys = _waive_ran_seconds(xs, named), _waive_ran_seconds(ys, named)
        xs, ys = _waive_row_stamps(xs, named), _waive_row_stamps(ys, named)
        # a Ran line whose tokenised halves are equal is the Ran entry's own verdict (its start no longer matches the token)
        if x.endswith("\r") == y.endswith("\r") and (xs == ys or (len(xs) == len(ys) and any(
                _masked(e, xs) is not None and _masked(e, xs) == _masked(e, ys) for e in named))):
            continue
        reasons.append("line %d differs: %r -> %r" % (i, x[:130], y[:130]))
        if len(reasons) > 8:
            break
    return not reasons, reasons


# ============================================================================================
# THE GUEST — seed, builds, boots (one nested boot at a time, under the guest lock, own pidfile)
# ============================================================================================

def _guest_reachable():
    return p2a._guest_reachable()


def _require_guest():
    if os.environ.get("AWIGOS_GUEST_BLOCKED") or not _guest_reachable():
        raise unittest.SkipTest(
            "SKIP BODY-BOOT: needs the pinned guest (6.8.0-134) + nested qemu over SSH -p 2222")


def _ssh(cmd, timeout=120, data=None, check=False):
    return subprocess.run(_SSH + [cmd], input=data, capture_output=True, timeout=timeout, check=check)


_DONE = {}


def _seed():
    """post/ = this working tree; pre/ = PRE_EDIT_REF (git archive). src, tests, tools/probe each."""
    if "seed" in _DONE:
        return
    post = subprocess.run(["tar", "-czf", "-", "--exclude=__pycache__", "-C", ROOT, "src", "tests", "tools/probe"],
                          capture_output=True, timeout=180, check=True).stdout
    pre = subprocess.run(["git", "-C", ROOT, "archive", "--format=tar.gz", PRE_EDIT_REF, "src", "tests",
                          "tools/probe"], capture_output=True, timeout=180, check=True).stdout
    r = _ssh("%s; rm -rf %s && mkdir -p %s/post %s/pre && tar -xzf - -C %s/post"
             % (bbg.kill_own_under(_WD), _WD, _WD, _WD, _WD), timeout=300, data=post)
    assert r.returncode == 0, "guest seed (post) failed: " + r.stderr.decode(errors="replace")
    r = _ssh("tar -xzf - -C %s/pre" % _WD, timeout=300, data=pre)
    assert r.returncode == 0, "guest seed (pre) failed: " + r.stderr.decode(errors="replace")
    _DONE["seed"] = True


def _pkgdir(tree):
    """The package folder inside a staged tree: both pre/ (a git archive of PRE_EDIT_REF, the rebase commit) and post/ (this working tree) hold their folders under src/awigos."""
    return "src/awigos"


def _build(tree, kind, fault=""):
    """kind 'plain' -> the default -kernel body; kind 'ledger' -> the stick's body (LEDGER=1, as C9-P2a)."""
    key = (tree, kind, fault)
    if key in _DONE:
        return _DONE[key]
    _seed()
    out = "%s/%s/out-%s%s" % (_WD, tree, kind, ("-" + fault) if fault else "")
    env = "LEDGER=1 " if kind.startswith("ledger") else ""
    r = _ssh("cd %s/%s/%s && %sbash body/build.sh body %s %s > %s.log 2>&1"
             % (_WD, tree, _pkgdir(tree), env, out, fault, out), timeout=900)
    if r.returncode != 0:
        tail = _ssh("tail -40 %s.log" % out, timeout=30).stdout.decode(errors="replace")
        raise AssertionError("guest %s build (%s %s) failed:\n%s" % (kind, tree, fault, tail))
    _DONE[key] = out
    return out


def _stick(tree, fault="", tag="a"):
    """probe.img for one tree (C9-P2a's _probe_img pipeline): the ledger body, the probe tree, the carried
    segment, then mkprobe.sh in its own work directory."""
    key = ("stick", tree, fault, tag)
    if key in _DONE:
        return _DONE[key]
    out = _build(tree, "ledger", fault)
    t = "%s/%s" % (_WD, tree)
    tree_img = "%s/probetree-%s.img" % (out, tag)
    seg = "%s/probeseg-%s.img" % (out, tag)
    r = _ssh(("cd %s && AWIGOS_PROBETREE=1 AWIGOS_RUNMOD=%s PYTHONPATH=src python3 %s/body/mkdisk.py %s && "
              "PYTHONPATH=src python3 tools/probe/mkseg.py %s %s/core.img %s/sealed.img %s && "
              "cp %s %s/probetree.img && cp %s %s/probeseg.img")
             % (t, RUNMOD, _pkgdir(tree), tree_img, seg, out, out, tree_img, tree_img, out, seg, out), timeout=600)
    assert r.returncode == 0, "probetree/mkseg failed (%s): %s" % (tree, (r.stdout + r.stderr).decode(
        errors="replace")[-2000:])
    probe = "%s/probe-%s%s-%s.img" % (_WD, tree, ("-" + fault) if fault else "", tag)
    r = _ssh("bash %s/tools/probe/mkprobe.sh %s %s/mkprobe-work-%s-%s %s"
             % (t, out, _WD, tree + fault, tag, probe), timeout=600)
    assert r.returncode == 0, "mkprobe.sh failed (%s):\n%s" % (tree, (r.stdout + r.stderr).decode(
        errors="replace")[-3000:])
    _DONE[key] = probe
    return probe


def _sha256(path):
    r = _ssh("sha256sum %s" % path, timeout=60)
    assert r.returncode == 0, "sha256sum failed for %s" % path
    return r.stdout.decode().split()[0]


def _second():
    path = "%s/second.img" % _WD
    _ssh("test -s %s || dd if=/dev/urandom of=%s bs=1M count=5 2>/dev/null" % (path, path), timeout=60, check=True)
    return path


# The guest-side driver: waits for the boot's own pidfile, times it from that moment to the marker, can pause
# the guest at a mid-boot marker to read memory through the monitor, and answers one JSON line.
_DRIVER = r'''
import json, os, socket, sys, time
cfg = json.loads(sys.argv[1])
def text():
    try:
        return open(cfg["serial"], "rb").read()
    except OSError:
        return b""
def alive():
    try:
        os.kill(int(open(cfg["pidfile"]).read().strip()), 0)
        return True
    except Exception:
        return False
def hmp(cmds):
    s = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
    s.settimeout(60)
    s.connect(cfg["monitor"])
    buf = b""
    def prompt():
        nonlocal buf
        while not buf.rstrip().endswith(b"(qemu)"):
            d = s.recv(65536)
            if not d:
                break
            buf += d
        o, buf = buf, b""
        return o.decode("latin-1")
    prompt()
    res = []
    for c in cmds:
        s.sendall(c.encode() + b"\n")
        res.append(prompt())
    s.close()
    return res
out = {}
t = time.time()
while not os.path.exists(cfg["pidfile"]):
    if time.time() - t > cfg["lock_wait"]:
        print(json.dumps({"error": "no pidfile"})); sys.exit(0)
    time.sleep(0.1)
t0 = time.time()
paused = 0.0
mid = cfg.get("mid")
if mid:
    while mid["marker"].encode() not in text() and time.time() - t0 < cfg["budget"] and alive():
        time.sleep(0.02)
    if mid["marker"].encode() in text():
        tp = time.time()
        out["mid_replies"] = hmp(["stop"] + mid["cmds"] + ["cont"])
        paused = time.time() - tp
        out["mid"] = "read"
while cfg["marker"].encode() not in text() and time.time() - t0 < cfg["budget"] and alive():
    time.sleep(0.1)
out["found"] = cfg["marker"].encode() in text()
# qemu's own start (its pidfile's mtime) to the serial file's last write (the marker line; nothing is written
# after it) -- exact for a boot that halts before this driver attaches, too
time.sleep(0.5)
start = os.stat(cfg["pidfile"]).st_mtime if os.path.exists(cfg["pidfile"]) else t0
out["elapsed_s"] = round((os.stat(cfg["serial"]).st_mtime if out["found"] else time.time()) - start - paused, 2)
out["paused_s"] = round(paused, 2)
if out["found"] and cfg.get("final"):
    time.sleep(1.0)
    out["final"] = hmp(cfg["final"])
print(json.dumps(out))
'''


def _qemu_line(tag, tail, monitor=True):
    ser = "%s/serial-%s.txt" % (_WD, tag)
    pidfile = "%s/qemu-%s.pid" % (_WD, tag)
    mon = "%s/mon-%s.sock" % (_WD, tag)
    m = (" -monitor unix:%s,server,nowait" % mon) if monitor else ""
    q = "qemu-system-x86_64 -display none -no-reboot -pidfile %s -serial file:%s%s %s" % (pidfile, ser, m, tail)
    return q, ser, pidfile, mon


HOST_MIN_AVAIL_KIB = 1024 * 1024    # the host itself (7.5G, zram) must hold 1 GiB free before a nested boot


def _await_host_memory(polls=40, step_s=15):
    """The HOST's MemAvailable checked before every boot (mgr, after the 2026-10-02 host reboot): below 1 GiB
    the boot WAITS and rechecks, never starts."""
    for _ in range(polls):
        with open("/proc/meminfo") as f:
            avail = next((int(ln.split()[1]) for ln in f if ln.startswith("MemAvailable:")), 0)
        if avail >= HOST_MIN_AVAIL_KIB:
            return avail
        time.sleep(step_s)
    raise AssertionError("host MemAvailable %d KiB < 1 GiB after %d polls; no boot started" % (avail, polls))


def _boot(tag, tail, marker=HALT, budget_s=300, mid=None, final=None, keep=False):
    """ONE nested boot: memory and the nested count checked first (stop (g): wait, never stack), the qemu
    under the guest lock with its own pidfile, the driver above timing it, then the boot stopped by its own
    pidfile (or, with keep=True, left halted for the caller's monitor reads; the caller stops it with
    _stop(tag)). Returns (serial bytes, driver result)."""
    _await_host_memory()
    q, ser, pidfile, mon = _qemu_line(tag, tail)
    remote = (
        "READY=0; for _k in $(seq 1 40); do AVAIL=$(free -m | awk '/Mem:/{print $7}'); "
        "NESTED=$(pgrep -c -x qemu-system-x86); "
        "if [ \"$AVAIL\" -ge 1000 ] && [ \"$NESTED\" -eq 0 ]; then READY=1; break; fi; sleep 15; done; "
        "[ \"$READY\" -eq 1 ] || { echo BOOT-SKIPPED; exit 0; }; "
        "rm -f %s %s %s; setsid %stimeout --signal=KILL %d %s </dev/null >%s/qemu-%s.out 2>&1 & "
        "echo LAUNCHED" % (ser, pidfile, mon, bbg.LOCKED, budget_s + 60, q, _WD, tag))
    r = _ssh(remote, timeout=900)
    if b"LAUNCHED" not in r.stdout:
        raise AssertionError("boot %s not launched: %s" % (tag, r.stdout.decode(errors="replace")))
    cfg = dict(serial=ser, pidfile=pidfile, monitor=mon, marker=marker, budget=budget_s,
               lock_wait=bbg.LOCK_WAIT_S, mid=mid, final=final)
    res = {}
    try:
        d = _ssh("python3 - %s" % _shq(json.dumps(cfg)), timeout=bbg.LOCK_WAIT_S + budget_s + 120,
                 data=_DRIVER.encode())
        try:
            res = json.loads(d.stdout.decode(errors="replace").strip().splitlines()[-1])
        except (ValueError, IndexError):
            res = {"error": (d.stdout + d.stderr).decode(errors="replace")[-800:]}
    finally:
        if not (keep and res.get("found")):
            _ssh(bbg.kill_own(pidfile), timeout=60)
    s = _ssh("cat %s 2>/dev/null; true" % ser, timeout=60).stdout
    return s, res


def _stop(tag):
    _ssh(bbg.kill_own("%s/qemu-%s.pid" % (_WD, tag)), timeout=60)


_HMP = r'''
import json, socket, sys
cfg = json.loads(sys.argv[1])
s = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
s.settimeout(120)
s.connect(cfg["monitor"])
buf = b""
def prompt():
    global buf
    while not buf.rstrip().endswith(b"(qemu)"):
        d = s.recv(65536)
        if not d:
            break
        buf += d
    o, buf = buf, b""
    return o.decode("latin-1")
prompt()
res = []
for c in cfg["cmds"]:
    s.sendall(c.encode() + b"\n")
    res.append(prompt())
print(json.dumps(res))
'''


def _hmp(tag, cmds):
    """Monitor commands to a boot left halted by _boot(keep=True); the screen is read from memory only."""
    cfg = dict(monitor="%s/mon-%s.sock" % (_WD, tag), cmds=cmds)
    r = _ssh("python3 - %s" % _shq(json.dumps(cfg)), timeout=300, data=_HMP.encode())
    out = json.loads(r.stdout.decode(errors="replace").strip().splitlines()[-1])
    for c, o in zip(cmds, out):
        _hmp_ok(c, o)
    return out


def _hmp_ok(cmd, reply):
    """A monitor reply carrying qemu's own error text is a failed read, never a silent empty one."""
    assert not re.search(r"invalid char|Try \"help|Could not|unknown command|Error", reply), \
        "monitor refused %r: %r" % (cmd, reply[-300:])


def _shq(s):
    return "'" + s.replace("'", "'\\''") + "'"


def _fetch(path):
    r = _ssh("gzip -c %s | base64 -w0" % path, timeout=300)
    assert r.returncode == 0, "fetch %s failed" % path
    return gzip.decompress(base64.b64decode(r.stdout))


# the three A1 shapes: the default -kernel boot and the stick under each firmware (C9-P2a's own lines)
def _kernel_tail(out):
    return "-cpu qemu64 -m 256 -rtc base=utc -kernel %s/body.img" % out


def _cell_tail(cell, probe):
    return p2a._cell_qemu_tail(cell, probe, _second())


# ============================================================================================
# THE SPIKE (A0, mgr :6056) — the first class: what GRUB itself does to COM1 under OVMF
# ============================================================================================

class TestSpikeGrubSerialUnderOvmf(unittest.TestCase):
    """A 319-byte multiboot1 kernel (spike-grub-serial/k.S) under the stick's GRUB, OVMF + usb-storage:
    V0 today's header + serial; V1 the video request + serial; V3 today's header + console serial."""

    @classmethod
    def setUpClass(cls):
        _require_guest()
        _seed()
        with open(os.path.join(SPIKE_DIR, "k.S"), "rb") as f:
            ks = f.read()
        g = "%s/spike" % _WD
        r = _ssh("mkdir -p %s && cat > %s/k.S" % (g, g), data=ks, timeout=60)
        assert r.returncode == 0
        script = r'''set -e
G=%s; cd $G
for v in novideo video; do D=""; [ $v = video ] && D="-DVIDEO"
  gcc -m32 -c $D k.S -o k-$v.o && objcopy -O binary -j .text k-$v.o k-$v.bin; done
printf 'search --no-floppy --file --set=root /boot/grub/grub.cfg\nset prefix=($root)/boot/grub\n' > early.cfg
grub-mkimage -O x86_64-efi -o BOOTX64.EFI -c early.cfg -p /boot/grub -d /usr/lib/grub/x86_64-efi \
  fat part_gpt part_msdos multiboot normal boot echo halt reboot configfile ls cat serial terminal \
  search search_fs_uuid search_fs_file efi_gop efi_uga
for c in V0:novideo:serial V1:video:serial V3:novideo:console_serial; do
  IFS=: read n k t <<<"$c"; T=serial; [ $t = console_serial ] && T="console serial"
  rm -rf esp-$n; mkdir -p esp-$n/EFI/BOOT esp-$n/boot/grub
  cp BOOTX64.EFI esp-$n/EFI/BOOT/; cp k-$k.bin esp-$n/body.img
  printf 'serial --unit=0 --speed=115200\nterminal_output %%s\necho GRUB-STARTED\nmultiboot ($root)/body.img\necho GRUB-LOADED-KERNEL\nboot\n' "$T" > esp-$n/boot/grub/grub.cfg
done; echo SPIKE-READY''' % g
        r = _ssh("bash -s", data=script.encode(), timeout=300)
        assert b"SPIKE-READY" in r.stdout, (r.stdout + r.stderr).decode(errors="replace")[-2000:]
        cls.ser = {}
        for n in ("V0", "V1", "V3"):
            tail = ("-cpu qemu64 -m 256 -rtc base=utc -bios /usr/share/ovmf/OVMF.fd -drive if=none,id=stick,"
                    "format=raw,readonly=on,file=fat:%s/esp-%s -device qemu-xhci -device usb-storage,drive=stick,"
                    "bootindex=0" % (g, n))
            s, res = _boot("spike-" + n.lower(), tail, marker="SPIKE-HALT", budget_s=150)
            cls.ser[n] = s.decode("latin-1").replace("\r", "")
            _keep("R1-spike-serial-%s.txt" % n, cls.ser[n])

    def _after_bds(self, n):
        t = self.ser[n]
        i = t.find("BdsDxe: starting")
        return t[t.find("\n", i) + 1:] if i >= 0 else t

    def test_v0_today_carries_the_warning_once(self):
        self.assertEqual(self._after_bds("V0").count(GRUB_WARNING), 1)
        self.assertIn("SPIKE-HALT", self.ser["V0"])

    def test_v1_video_request_removes_the_warning(self):
        t = self._after_bds("V1")
        self.assertIn("SPIKE-HALT", t)
        self.assertEqual(t.count(GRUB_WARNING), 0)
        self.assertEqual(t.count("GRUB-STARTED"), 1)

    def test_v1_and_v0_the_loader_hands_an_rgb_framebuffer(self):
        for n in ("V0", "V1"):
            self.assertRegex(self.ser[n], r"fbtype=0x00000001 fbaddr=0x[0-9a-f]{8}")

    def test_v3_console_serial_doubles_every_grub_line(self):
        t = self._after_bds("V3")
        self.assertEqual(t.count("GRUB-LOADED-KERNEL"), 2, t[:400])


# ============================================================================================
# HOST-ONLY — the glyph table, the decoder, the comparator, the source shape (each with its plant)
# ============================================================================================

class TestGlyphTable(unittest.TestCase):
    def test_95_glyphs_complete_sound_and_unique(self):
        t = glyph_table()
        self.assertEqual(len(t), 95)
        self.assertEqual(glyph_defects(t), [])

    def test_plant_a_duplicated_glyph_reds(self):
        t = dict(glyph_table())
        t["l"] = t["1"]
        self.assertTrue(any("identical" in d for d in glyph_defects(t)))

    def test_authored_in_the_tree_no_font_file(self):
        with open(CONSOLE_C, encoding="utf-8") as f:
            src = f.read()
        self.assertEqual(re.findall(r'#include\s*[<"]([^>"]+)', src), ["body.h"])
        self.assertNotRegex(src, r"(?i)\.(psf|ttf|otf|bdf|pcf|fnt)\b|incbin")


class TestDecode(unittest.TestCase):
    TEXT = ["Awig OS body: memory bring-up", "ROWS-COUNT: 0x0000000c", "BODY-HALT ~{|}`", ""]

    def test_rgb_round_trip_and_ega(self):
        rows = [r.ljust(10)[:10] for r in self.TEXT] + [" " * 10]
        buf = render_rgb(rows, 80, 80, 80 * 4, 4)
        self.assertEqual([x.rstrip() for x in decode_rgb(buf, 80, 80, 320, 4)], [x.rstrip() for x in rows])
        ega = b"".join(bytes([ord(ch), 7]) for r in rows for ch in r)
        self.assertEqual(decode_ega(ega, 10, 5), rows)

    def test_model_wraps_scrolls_and_folds_crlf(self):
        grid, n = model_screen("ab\r\ncd\r\nefghijklmnop\r\nq\r\n", 5, 3)
        self.assertEqual([g.rstrip() for g in grid], ["op", "q", ""])   # 3 rows: the jump is one row
        grid, _ = model_screen("ab\r\ncd\r\nef\r\ngh\r\nij\r\n", 5, 4)
        self.assertEqual([g.rstrip() for g in grid], ["ef", "gh", "ij", ""])   # 4 rows: a jump of two
        self.assertGreater(n, 3)

    def test_plant_a_dropped_line_reds(self):
        data = "A1\r\nROWS-DIGEST: x\r\nROWS-COUNT: 0x1\r\nBODY-HALT\r\n"
        good, _ = model_screen(data, 20, 4)
        dropped, _ = model_screen(data, 20, 4, drop_prefix="ROWS-COUNT")
        self.assertTrue(screen_matches(good, good)[0])
        self.assertFalse(screen_matches(dropped, good)[0])


class TestSerialComparator(unittest.TestCase):
    PRE = ("BdsDxe: x\r\nGRUB-STARTED\r\n" + GRUB_WARNING + "\r\nGRUB-LOADED-KERNEL\r\n" + BODY_FIRST +
           "\r\nPMM: init, free frames=0x0000b3b4\r\nENTROPY-A: " + "0" * 32 + "\r\nBODY-HALT\r\n")

    def _post(self):
        return self.PRE.replace(GRUB_WARNING + "\r\n", "").replace("b3b4", "b3a1").replace("A: " + "0" * 32, "A: " + "7f" * 16)

    def test_named_lines_and_the_warning_pass(self):
        ok, why = compare_serial(self.PRE, self._post(), ovmf_grub=True)
        self.assertTrue(ok, why)

    def test_plant_one_extra_byte_reds(self):
        post = self._post().replace(BODY_FIRST, "g" + BODY_FIRST, 1)
        self.assertFalse(compare_serial(self.PRE, post, ovmf_grub=True)[0])

    def test_plant_a_named_line_changing_length_reds(self):
        post = self._post().replace("free frames=0x0000b3a1", "free frames=0x000b3a1")
        self.assertFalse(compare_serial(self.PRE, post, ovmf_grub=True)[0])

    def test_warning_absence_is_named_for_ovmf_only(self):
        self.assertFalse(compare_serial(self.PRE, self._post(), ovmf_grub=False)[0])

    def test_c9_p3c_the_one_box_none_line_is_set_aside_once_and_nothing_else(self):
        # C9 P3c (documented flip): post gains exactly one `BOX: none (no guest module)` line; that passes, a second
        # one, a different BOX line, or a pre that has it while post lacks it does not.
        box = "BOX: none (no guest module)\r\n"
        post = self._post().replace("PMM: init", box + "PMM: init", 1)
        self.assertTrue(compare_serial(self.PRE, post, ovmf_grub=True)[0])
        self.assertFalse(compare_serial(self.PRE, post.replace("PMM: init", box + "PMM: init", 1), ovmf_grub=True)[0])
        self.assertFalse(compare_serial(self.PRE, post.replace("no guest module", "VMX is not offered"), ovmf_grub=True)[0])
        self.assertFalse(compare_serial(self.PRE.replace("PMM: init", box + "PMM: init", 1), self._post(), ovmf_grub=True)[0])


    def test_c9_p3g0c_the_scan_block_is_set_aside_and_nothing_else(self):
        # C9-P3g0c (documented flip): post gains the scan's rows and summary block; they pass under the cut. The cut is
        # a real cut (the plant that removes it reds), and a line of another shape, or another device's discovery
        # row, is not set aside.
        row = ('DEVICE-DISCOVERY: {"payload":{"kind":"device-discovery","device":"fw-table","present":true,"source":"RSDT",'
               '"index":0,"at":"0xf77a000","sig":"FACP","reached":"yes","len":116,"cksum":1}} [record=none]\r\n')
        summ = "P3G0C-SUMMARY: begin mode=print rows=1\r\nP3G0C-SUMMARY: end lines=2 dropped=0\r\n"
        post = self._post().replace("BODY-HALT", row + summ + "BODY-HALT", 1)
        self.assertTrue(compare_serial(self.PRE, post, ovmf_grub=True)[0])
        self.assertFalse(compare_serial(self.PRE, post, ovmf_grub=True, p3g0c_cut=False)[0], "the cut is what lets it pass")
        other = row.replace('"device":"fw-table"', '"device":"block"')
        self.assertFalse(compare_serial(self.PRE, self._post().replace("BODY-HALT", other + "BODY-HALT", 1), ovmf_grub=True)[0])
        self.assertFalse(compare_serial(self.PRE, post.replace("BODY-HALT", "EXTRA\r\nBODY-HALT", 1), ovmf_grub=True)[0])


class TestBornCleanComparator(unittest.TestCase):
    """AWIG-RENAME-BULK (mtr ruling, board :7901) — compare_serial(born_clean=True), the A1 form where `pre` is the rebase commit's
    own boot: GRUB's WARNING 0 and 0, the scan block (`_is_p3g0c_line`, unchanged) set aside from BOTH sides, every other line exact.
    An ADDITION: the default form (born_clean False) and its tests above are untouched. Each plant below reds."""
    ROW = ('DEVICE-DISCOVERY: {"payload":{"kind":"device-discovery","device":"fw-map","present":true,"source":"loader-memory-map",'
           '"valid":1}} [record=none]\r\n')
    SUMM = "P3G0C-SUMMARY: begin mode=print rows=1\r\nP3G0C-SUMMARY: end lines=2 dropped=0\r\n"
    EXTRA = "EXTRA-LINE: not a scan shape\r\n"

    def _pre(self, scan=True):
        base = TestSerialComparator.PRE.replace(GRUB_WARNING + "\r\n", "")      # the rebase commit's boot asks for the screen: no WARNING
        return base.replace("BODY-HALT", (self.ROW + self.SUMM if scan else "") + "BODY-HALT", 1)

    def _post(self, scan=True):
        return self._pre(scan).replace("b3b4", "b3a1").replace("A: " + "0" * 32, "A: " + "7f" * 16)

    def test_the_rebase_pre_and_the_current_post_pass_0_and_0_with_the_scan_set_aside_on_both_sides(self):
        for ovmf in (True, False):
            ok, why = compare_serial(self._pre(), self._post(), ovmf_grub=ovmf, born_clean=True)
            self.assertTrue(ok, why)

    def test_the_default_form_is_unchanged_a_pre_holding_the_scan_still_reds(self):
        self.assertFalse(compare_serial(self._pre(), self._post(), ovmf_grub=False)[0])   # the frozen-base form sets aside post only

    def test_PLANT_a_the_predicate_dropped_from_the_pre_side_reds(self):
        ok, why = compare_serial(self._pre(), self._post(), ovmf_grub=False, born_clean=False)   # no pre-side cut
        self.assertFalse(ok)
        self.assertTrue(any("line count" in w or "differs" in w for w in why), why)

    def test_PLANT_b_the_warning_rule_restored_to_1_and_0_reds(self):
        self.assertTrue(compare_serial(self._pre(False), self._post(False), ovmf_grub=True, born_clean=True)[0])
        ok, why = compare_serial(self._pre(False), self._post(False), ovmf_grub=True, born_clean=False)
        self.assertFalse(ok)
        self.assertTrue(any("expect 1 and 0" in w for w in why), why)

    def test_PLANT_b2_a_warning_on_either_side_reds_under_0_and_0(self):
        warned = TestSerialComparator.PRE.replace("BODY-HALT", self.ROW + self.SUMM + "BODY-HALT", 1)   # still carries GRUB's WARNING
        self.assertFalse(compare_serial(warned, self._post(), ovmf_grub=True, born_clean=True)[0])
        self.assertFalse(compare_serial(self._pre(), warned, ovmf_grub=True, born_clean=True)[0])

    def test_PLANT_c_a_non_scan_line_added_to_the_pre_side_only_reds(self):
        pre = self._pre().replace("BODY-HALT", self.EXTRA + "BODY-HALT", 1)
        self.assertFalse(compare_serial(pre, self._post(), ovmf_grub=False, born_clean=True)[0])

    def test_PLANT_d_the_same_line_added_to_the_post_side_only_reds(self):
        post = self._post().replace("BODY-HALT", self.EXTRA + "BODY-HALT", 1)
        self.assertFalse(compare_serial(self._pre(), post, ovmf_grub=False, born_clean=True)[0])

    def test_PLANT_e_the_echo_plant_a_serial_line_repeated_still_reds(self):
        post = self._post().replace(BODY_FIRST + "\r\n", BODY_FIRST + "\r\n" + BODY_FIRST + "\r\n", 1)
        self.assertNotEqual(post, self._post())
        self.assertFalse(compare_serial(self._pre(), post, ovmf_grub=False, born_clean=True)[0])

    def test_another_devices_discovery_row_on_either_side_is_not_set_aside(self):
        other = self.ROW.replace('"device":"fw-map"', '"device":"block"')
        for pre, post in ((self._pre().replace(self.ROW, other), self._post()), (self._pre(), self._post().replace(self.ROW, other))):
            self.assertFalse(compare_serial(pre, post, ovmf_grub=False, born_clean=True)[0])


class TestStaticShape(unittest.TestCase):
    def test_header_asks_for_video(self):
        with open(BOOT_S, encoding="utf-8") as f:
            s = f.read()
        self.assertRegex(s, r"\.set MB_VIDEO,\s+1 << 2")
        self.assertRegex(s, r"\.set MB_FLAGS,\s+MB_ALIGN \| MB_MEMINFO \| MB_VIDEO \| MB_AOUT")

    def test_mirror_follows_the_com1_write(self):
        with open(SERIAL_C, encoding="utf-8") as f:
            s = f.read()
        body = s[s.index("void serial_putc(char c) {"):]
        body = body[:body.index("\n}\n")]
        self.assertLess(body.index("outb(COM1, (uint8_t)c);"), body.index("console_putc(c);"))

    def test_grub_branches_on_firmware(self):
        with open(MKPROBE, encoding="utf-8") as f:
            s = f.read()
        self.assertIn('if [ \\"\\$grub_platform\\" = pc ]; then terminal_output console serial; '
                      'else terminal_output serial; fi', s)
        self.assertEqual(len(re.findall(r"search search_fs_uuid(?: efi_gop efi_uga)? test\n", s)), 2)


# ============================================================================================
# A1 — SERIAL UNCHANGED, TWO SOURCES (pre-edit vs post-edit), and the ECHO plant
# ============================================================================================

_SERIALS = {}


def _a1_serial(tree, shape, fault="", again=False):
    """One A1 boot's serial (CR kept) and the driver's result. again=True boots the SAME image a second time
    (the per-boot measure)."""
    key = (tree, shape, fault, again)
    if key in _SERIALS:
        return _SERIALS[key]
    if shape == "kernel":
        tail = _kernel_tail(_build(tree, "plain", fault))
        budget = 120
    else:
        cell = {"ovmf": "D0", "seabios": "R1-FW-SEABIOS"}[shape]
        tail = _cell_tail(cell, _stick(tree, fault))
        budget = 400
    name = "%s-%s%s%s" % (tree, shape, ("-" + fault) if fault else "", "-again" if again else "")
    s, res = _boot("a1-" + name.lower(), tail, budget_s=budget)
    _SERIALS[key] = (s.decode("latin-1"), res)
    _keep("R1-A1-serial-%s.txt" % name, s)
    _TIMES[name] = res.get("elapsed_s")
    _keep("R1-A1-times.json", json.dumps(_TIMES, indent=1, sort_keys=True) + "\n")
    return _SERIALS[key]


_TIMES = {}
PER_BOOT = tuple(e for e in NAMED_LINES if e[0] == "per-boot")


class TestA1SerialUnchanged(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        _require_guest()

    def _check(self, shape):
        pre, rpre = _a1_serial("pre", shape)
        post, rpost = _a1_serial("post", shape)
        self.assertTrue(rpre.get("found") and rpost.get("found"), (rpre, rpost))
        ok, why = compare_serial(pre, post, ovmf_grub=(shape == "ovmf"), born_clean=True)   # pre = the rebase commit's boot
        self.assertTrue(ok, "\n".join(why))

    def _per_boot(self, shape):
        a, ra = _a1_serial("pre", shape)
        b, rb = _a1_serial("pre", shape, again=True)
        self.assertTrue(ra.get("found") and rb.get("found"), (ra, rb))
        ok, why = compare_serial(a, b, ovmf_grub=False, named=PER_BOOT, born_clean=True)   # a, b = two boots of the rebase commit's image
        self.assertTrue(ok, "a line moved between two boots of ONE image and is not named per-boot:\n"
                        + "\n".join(why))

    def test_a0_per_boot_lines_are_named_kernel(self):
        self._per_boot("kernel")

    def test_a0_per_boot_lines_are_named_ovmf(self):
        self._per_boot("ovmf")

    def test_a0_per_boot_lines_are_named_seabios(self):
        self._per_boot("seabios")

    def test_a1_kernel_boot(self):
        self._check("kernel")

    def test_a1_stick_ovmf(self):
        self._check("ovmf")

    def test_a1_stick_seabios(self):
        self._check("seabios")

    def test_a1_plant_echo_to_serial_reds(self):
        pre, _ = _a1_serial("pre", "kernel")
        planted, res = _a1_serial("post", "kernel", "PLANT_SCREEN_ECHO_TO_SERIAL")
        self.assertTrue(res.get("found"), res)
        self.assertFalse(compare_serial(pre, planted, ovmf_grub=False, born_clean=True)[0])   # pre = the rebase commit's boot


# ============================================================================================
# A2 — THE THREE SCREEN SHAPES, READ FROM THE SCREEN'S OWN MEMORY (monitor only, never a serial line)
# ============================================================================================

_BAR_RE = re.compile(r"BAR(\d): (?:32|64) bit (?:prefetchable )?memory at (0x[0-9a-f]+) \[(0x[0-9a-f]+)\]")


def vga_bars(info_pci):
    """{bar index: (start, end)} of the one 'VGA controller' in `info pci`, from the monitor alone."""
    blocks = re.split(r"\n\s*Bus\s+\d+,", info_pci)
    vga = [b for b in blocks if "VGA controller" in b]
    assert len(vga) == 1, "expected one VGA controller in info pci, found %d" % len(vga)
    return {int(i): (int(a, 16), int(b, 16)) for i, a, b in _BAR_RE.findall(vga[0])}


def dispi_mode(xp_text):
    """The std VGA card's own mode registers (BAR2 + 0x500: id, xres, yres, bpp, enable, bank, virt_width,
    virt_height), from one `xp /8hx` read."""
    vals = [int(v, 16) for v in re.findall(r"0x([0-9a-f]{4})\b", xp_text.split(":", 1)[-1])]
    assert len(vals) >= 8, "dispi read short: %r" % xp_text[-200:]
    return dict(xres=vals[1], yres=vals[2], bpp=vals[3], enable=vals[4], virt_width=vals[6])


def _body_bytes(serial):
    i = serial.find(BODY_FIRST)
    assert i >= 0, "the body never printed"
    return serial[i:]


LOADER_LINES = ("GRUB-STARTED", "GRUB-LOADED-KERNEL", "GRUB-LOADED-MODULE")


def loader_start_row(grub_rows, serial):
    """The row the body's first line lands on, derived from the loader lines the mid-boot read holds.
    The read's non-blank rows from the GRUB-STARTED row on are aligned, in order, as a prefix of the serial's
    loader lines (the serial's lines before BODY_FIRST that are a loader line, CRs removed; any other serial
    line is skipped); the last row may be cut. k = the loader lines the read holds; after = the serial's
    newlines from the end of the k-th loader line to BODY_FIRST; start = the last loader row + 1 + after.
    Returns (start row or None, figures dict); figures["problem"] names why there is no row."""
    fig = {"rows": [], "k": 0, "last": None, "after": None, "start": None, "problem": None}
    ser = serial.replace("\r", "")
    if not any(x for x in grub_rows):
        fig["problem"] = "the mid-boot read is empty (the stop did not read the screen)"
        return None, fig
    if BODY_FIRST not in ser:
        fig["problem"] = "the serial holds no body first line"
        return None, fig
    head = ser[:ser.index(BODY_FIRST)]
    loader, pos = [], 0                    # (line, offset just after its newline) for each loader line
    for line in head.split("\n"):
        end = pos + len(line) + 1
        if line in LOADER_LINES:
            loader.append((line, end))
        pos = end
    if not loader:
        fig["problem"] = "the serial holds no loader line before the body"
        return None, fig
    first = next((i for i, x in enumerate(grub_rows) if x and loader[0][0].startswith(x)), None)
    if first is None:
        fig["problem"] = "no row of the read is the first loader line %r (or a cut of it)" % loader[0][0]
        return None, fig
    held = [(i, x) for i, x in enumerate(grub_rows) if i >= first and x]
    fig["rows"] = [i for i, _ in held]
    if len(held) > len(loader):
        fig["problem"] = "the read holds %d rows from the first loader row, the serial %d loader lines" % (len(held), len(loader))
        return None, fig
    for n, (i, x) in enumerate(held):
        want = loader[n][0]
        if x != want and not (n == len(held) - 1 and want.startswith(x)):
            fig["problem"] = "row %d %r is not loader line %d %r (nor a cut of it, for the last row)" % (i, x, n, want)
            return None, fig
    k = len(held)
    fig["k"], fig["last"] = k, held[-1][0]
    fig["after"] = ser[loader[k - 1][1]:ser.index(BODY_FIRST)].count("\n")
    fig["start"] = fig["last"] + 1 + fig["after"]
    return fig["start"], fig


_SCREENS = {}


def _a2_boot(shape, fault=""):
    key = (shape, fault)
    if key in _SCREENS:
        return _SCREENS[key]
    cell = {"gop": "D0", "vga": "R1-FW-SEABIOS", "none": "R1-SCREEN-NONE"}[shape]
    tag = "a2-%s%s" % (shape, ("-" + fault.lower()) if fault else "")
    probe = _stick("post", fault)
    dump = "%s/screen-%s.bin" % (_WD, tag)
    mid = None
    final = None
    if shape == "vga":
        mid = {"marker": "GRUB-LOADED-MODULE", "cmds": ["pmemsave 0xb8000 4000 \"%s.grub\"" % dump]}
        final = ["pmemsave 0xb8000 4000 \"%s\"" % dump]
    elif shape == "gop":
        final = ["info pci"]
    s, res = _boot(tag, _cell_tail(cell, probe), budget_s=400, mid=mid, final=final, keep=(shape == "gop"))
    out = dict(serial=s.decode("latin-1"), res=res)
    for c, o in zip((mid or {}).get("cmds", []), res.get("mid_replies", [])[1:]):
        _hmp_ok(c, o)
    for c, o in zip(final or [], res.get("final", [])):
        _hmp_ok(c, o)
    if shape == "gop" and res.get("found"):
        try:
            # the framebuffer is found from the monitor's own device and memory reports, never from serial
            bars = vga_bars(_hmp(tag, ["info pci"])[0])
            bar0, bar2 = bars[0][0], bars[2][0]
            mode = dispi_mode(_hmp(tag, ["xp /8hx 0x%x" % (bar2 + 0x500)])[0])
            pitch = mode["virt_width"] * ((mode["bpp"] + 7) // 8)
            _hmp(tag, ["pmemsave 0x%x %d \"%s\"" % (bar0, pitch * mode["yres"], dump)])
        finally:
            _stop(tag)
        out.update(bars=bars, mode=mode, pitch=pitch, bar0=bar0, fb=_fetch(dump))
    elif shape == "vga" and res.get("found"):
        out["text"] = _fetch(dump)
        out["grubtext"] = _fetch(dump + ".grub") if res.get("mid") == "read" else b""
    _keep("R1-A2-serial-%s.txt" % tag, out["serial"])
    _SCREENS[key] = out
    return out


class TestA2ScreenShapes(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        _require_guest()

    def _gop_screen(self, fault=""):
        o = _a2_boot("gop", fault)
        self.assertTrue(o["res"].get("found"), o["res"])
        m = o["mode"]
        dec = decode_rgb(o["fb"], m["xres"], m["yres"], o["pitch"], (m["bpp"] + 7) // 8)
        exp, n = model_screen(_body_bytes(o["serial"]), m["xres"] // CELL_W, m["yres"] // CELL_H,
                              drop_prefix=None)
        return o, dec, exp, n

    def test_a2_gop_decoded_screen_equals_serial_tail(self):
        o, dec, exp, n = self._gop_screen()
        _keep("R1-A2-gop-decoded.txt", "\n".join(x.rstrip() for x in dec) + "\n")
        self.assertGreater(n, len(exp), "the body's lines must fill the screen for a whole-screen compare")
        ok, diffs = screen_matches(dec, exp)
        self.assertTrue(ok, diffs)
        self.assertTrue(any(x.rstrip() == HALT for x in dec))

    def test_a2_vga_text_buffer_equals_serial_tail(self):
        o = _a2_boot("vga")
        self.assertTrue(o["res"].get("found"), o["res"])
        dec = decode_ega(o["text"], 80, 25)
        _keep("R1-A2-vga-decoded.txt", "\n".join(x.rstrip() for x in dec) + "\n")
        # the body continues at the cursor GRUB left: the last loader row the mid-GRUB read holds, plus the
        # GRUB lines COM1 carries after that loader line and before the body's first line (all on screen too)
        if not o["grubtext"]:
            _keep("R1-A2-vga-start-row.txt", "the mid-boot screen read is empty: the stop at the marker read nothing\n")
        self.assertTrue(o["grubtext"], "the mid-boot screen read is empty: the stop at the marker read nothing")
        grub = [x.rstrip() for x in decode_ega(o["grubtext"], 80, 25)]
        start, fig = loader_start_row(grub, o["serial"])
        _keep("R1-A2-vga-start-row.txt", "the mid-boot read, 25 rows:\n" + "\n".join("%2d|%s" % r for r in enumerate(grub))
              + "\nloader rows %s; k=%s; last row=%s; after=%s; start row=%s; problem=%s\n"
              % (fig["rows"], fig["k"], fig["last"], fig["after"], fig["start"], fig["problem"]))
        print("START-ROW loader rows %s k=%s last=%s after=%s start=%s problem=%s"
              % (fig["rows"], fig["k"], fig["last"], fig["after"], fig["start"], fig["problem"]))
        self.assertIsNotNone(start, fig["problem"])
        exp, n = model_screen(_body_bytes(o["serial"]), 80, 25, start_row=start)
        self.assertGreater(n, 25)
        ok, diffs = screen_matches(dec, exp)
        self.assertTrue(ok, diffs)
        self.assertTrue(any(x.rstrip() == HALT for x in dec))

    def test_a2_vga_grub_lines_reached_the_screen(self):
        o = _a2_boot("vga")
        self.assertEqual(o["res"].get("mid"), "read", o["res"])
        g = "\n".join(decode_ega(o["grubtext"], 80, 25))
        _keep("R1-A2-vga-grub-decoded.txt", "\n".join(x.rstrip() for x in g.split("\n")) + "\n")
        self.assertIn("GRUB-STARTED", g)
        self.assertIn("GRUB-LOADED-KERNEL", g)

    def test_a2_none_passes_as_c9_p2a_did(self):
        o = _a2_boot("none")
        self.assertTrue(o["res"].get("found"), o["res"])
        passed, verdict, last = p2a._verdict(o["serial"].replace("\r", ""))
        self.assertTrue(passed, (verdict, last))
        self.assertNotRegex(o["serial"], r"(?m)^(FAULT|TRAP|PANIC|BODY-REFUSED)")

    def test_a2_plant_drop_line_reds(self):
        o, dec, exp, n = self._gop_screen("PLANT_SCREEN_DROP_LINE")
        self.assertIn("ROWS-COUNT", o["serial"], "COM1 still carries the line")
        self.assertFalse(screen_matches(dec, exp)[0])


# ============================================================================================
# A4 — THE STICK, REBUILT: byte-identical over two build directories (C9-P1b's A2)
# ============================================================================================

class TestA4StickRebuilt(unittest.TestCase):
    """C9-P1b's A2 form, verbatim in shape: the stick built from two ledger builds in two directories (no
    carried tree/segment staged -- the carried segment is minted in a fresh kernel world whose rows are
    timed, so it moves per build by design, as C9-P2a found) is byte-identical. The P1k/P2a stick's own sha
    (with the segment) is recorded beside it, not compared."""

    @classmethod
    def setUpClass(cls):
        _require_guest()

    def _plain_stick(self, tree, tag):
        out = _build(tree, "ledger-a4")
        probe = "%s/probe-a4-%s.img" % (_WD, tag)
        r = _ssh("bash %s/%s/tools/probe/mkprobe.sh %s %s/mkprobe-a4-%s %s" % (_WD, tree, out, _WD, tag, probe),
                 timeout=600)
        self.assertEqual(r.returncode, 0, (r.stdout + r.stderr).decode(errors="replace")[-2000:])
        self.assertNotIn(b"probetree.img", _ssh("ls %s" % out, timeout=30).stdout)
        return probe

    def test_a4_probe_img_byte_identical_over_two_directories(self):
        _seed()
        _ssh("rm -rf %s/post2 && mkdir -p %s/post2 && cp -a %s/post/src %s/post/tests %s/post/tools %s/post2/"
             % ((_WD,) * 6), timeout=300, check=True)
        sa, sb = _sha256(self._plain_stick("post", "a")), _sha256(self._plain_stick("post2", "b"))
        carried = _sha256(_stick("post"))
        _keep("R1-A4-probe-sha.txt", "probe.img (C9-P1b A2 form) dir A %s\nprobe.img (C9-P1b A2 form) dir B %s\n"
              "probe.img with the carried tree+segment (P1k/P2a stick; moves per build) %s\n" % (sa, sb, carried))
        self.assertEqual(sa, sb)


def tearDownModule():
    if not os.environ.get("AWIGOS_GUEST_BLOCKED") and _DONE and _guest_reachable():
        _ssh("%s; true" % bbg.kill_own_under(_WD), timeout=60)
        if not os.environ.get("AWIGOS_P2B_KEEP_SCRATCH"):
            _ssh("rm -rf -- %s; true" % _WD, timeout=300)


if __name__ == "__main__":
    unittest.main()
