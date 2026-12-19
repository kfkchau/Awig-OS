# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: test · OS-architecture and hardware
# virtualisation vocabulary as in the Qubes/Xen/seL4 literature (a hardware-virtualised stock Linux guest under a
# freestanding body; a static /init that loads the kernel's USB driver modules from a cpio, waits for a device node and reads
# it; the console lines the kernel prints when its xHCI driver binds a controller and enumerates a keyboard or a storage stick;
# the box's own report line of the device interrupt's received, injected and handled counts). NON-GOAL: no offensive
# capability. Built and booted in the lab guest's nested qemu only, never on real hardware, never a host kernel load; the
# controller, the keyboard and the stick are the lab's EMULATED devices. The planted differences are scratch copies of text and
# mutations of kept serials. Validated by building and reading a real booted body (governance-work-method). Full declaration:
# SCOPE-STATEMENT.md.
"""C9-P3l-THE-STOCK-KERNEL-BINDS-THE-CONTROLLERS-DRIVER-ON-THE-FINISHED-BOX-AND-THE-INTERRUPT-CARRIES-A-KEY-AND-THE-STICKS-FIRST-SECTOR
(planning/exec/C9-P3l-THE-STOCK-KERNEL-BINDS-THE-CONTROLLERS-DRIVER-ON-THE-FINISHED-BOX-AND-THE-INTERRUPT-CARRIES-A-KEY-AND-THE-STICKS-FIRST-SECTOR.md,
RE-MINT 1, plan sha256 d379c38e87f3e995c4119b562878521e58373ca36f23191712620264efb31615; archi :6999, mtr :7000).

  F2, THE CONDITIONS (pre-registered in the plan, fixed at the first boot, never loosened):
  KEYBOARD STAGE (`-device qemu-xhci -device usb-kbd`, one `sendkey a` on the init's READYKEY line)
      K-a  the console holds `input: QEMU QEMU USB Keyboard`, then `/dev/input/event0 found`, then the press (type 0001 code 001e value 1) and the
           release (value 0), in that order
      K-b  the box's report line `BOX-IRQ-DEV: line=11 ...` shows host-received = injected = handled, all nonzero
      K-c  the one stop is the guest's own HLT, no stop window, no undeclared access, `BOX-END ... refused=100`
      K-d  elapsed under the stage's ceiling
  STICK STAGE (`-device qemu-xhci -device usb-storage,drive=stick`, a 1 MiB read-only image)
      S-a  `usb 2-1: new SuperSpeed`, `/dev/sda found`, `[sda] Attached SCSI disk`, and the sector line with read=512 and first32 = the image's own
      S-b, S-c, S-d  as K-b, K-c, K-d
  THE ANCHORS are regexes over the kernel's and the init's lines WITHOUT the init's `H3-` tag: the UART interleaves two writers, so a held line can be cut
  mid-token (the held stick serial's sector line reads `GCON: 3-SECTOR /dev/sda read=512 ...`); they are run on the HELD serials first (TestTheAnchors).
  A harness header line begins `# ` and is never a boot line.

  RE-MINT 1, THE PORT CENSUS: the init's `mark` is an outl to port 0x500, which the finished box declares in no row of box_ports[] (src/awigos/body/vmx.c): the
  box REFUSES it with a full row. So the two stage scripts hold no `mark` line (the held conf-q5 and conf-q6 minus their six each), and two host tests
  guard it: 0x500 is in no box_ports[] row, and no script holds a `mark` line while it is not.

  THE CEILINGS: the first run of each stage is the WATCHED RUN under a PROVISIONAL ceiling of 600 s, LABELLED an estimate (about twice the scratch composite's
  313.51 s and 276.70 s, on a different box). Its measured elapsed x 2, next 10 s, derives the ceiling for every repeat (KBD_ELAPSED_S and STICK_ELAPSED_S
  once measured; None until then).

  The pure parts (the anchors on held and kept serials, the source checks of vmx.c, the recovery of the init from the two filed diffs, the stick image, the
  packer's determinism) run on the host; the boots are guest-gated and skip when the pinned guest is not reachable over SSH, including under the host
  per-module sweep's `nossh` shim and AWIGOS_GUEST_BLOCKED=1. The boots reuse the P3e module's driver (a separate copy, its own work folder): its lock, own
  pidfile and own-pid stop, one nested boot at a time under the shared guard (body_boot_guard); this module spells no qemu command of its own.

Usage (guest-driven, from the repo root; one boot class at a time under both host locks):
    AWIGOS_P3L_KEEP=1 PYTHONPATH=src:tests python3 -m unittest tests.test_c9_p3l_the_stock_kernel_binds_the_driver.TestA2KeyboardStage -v
    (AWIGOS_P3L_KEEP=1 keeps the boot's serial as evidence S-<tag>.txt)
"""
import hashlib
import importlib.util
import math
import os
import re
import shutil
import subprocess
import sys
import tempfile
import threading
import time
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, os.pardir))
if HERE not in sys.path:
    sys.path.append(HERE)

import test_c9_p3e_a_linux_kernel_runs_in_the_box as p3e  # noqa: E402  the driver (a separate copy is loaded below), the row readers

EVID_DIR = os.path.join(ROOT, "planning", "evidence",
                        "C9-P3l-THE-STOCK-KERNEL-BINDS-THE-CONTROLLERS-DRIVER-ON-THE-FINISHED-BOX-AND-THE-INTERRUPT-CARRIES-A-KEY-AND-THE-STICKS-FIRST-SECTOR")
EVID = os.environ.get("AWIGOS_P3L_EVID") or EVID_DIR
FIXTURE = os.path.join(HERE, "fixtures", "c9_p3l_linux")
VMX_C = os.path.join(ROOT, "src", "awigos", "body", "vmx.c")
P3H2 = os.path.join(ROOT, "planning", "evidence", "C9-P3h2-WHAT-THE-STOCK-KERNEL-DOES-FIRST-TO-A-DEVICE-ON-A-BUS-THAT-LOOKS-LIKE-A-PC-SPIKE")
P3H3 = os.path.join(ROOT, "planning", "evidence", "C9-P3h3-THE-SAME-WALK-FROM-THE-MODULE-STAGE-WITH-A-CEILING-THAT-BOUNDS-ITS-OWN-WORK-SPIKE")
P3J = os.path.join(ROOT, "planning", "evidence", "C9-P3j-THE-BOX-SERVES-AN-IDLE-WAIT-AS-GUEST-TIME")
IP6B = os.path.join(ROOT, "planning", "evidence", "C9-IP6b-THE-CONTROLLERS-INTERRUPT-LINE-REACHES-THE-GUEST-LEVEL-TRIGGERED-WITH-THE-CASCADE-WIRED")
HELD_Q5 = os.path.join(P3J, "raw-c-a5-q5-serial.txt")
HELD_Q6 = os.path.join(P3J, "raw-c-a5-q6-serial.txt")
HELD_REFEREE = os.path.join(IP6B, "referee-serial.txt")

WD = "/tmp/p3l-linux"                 # the guest's scratch folder of this module (removed at tearDownModule)
REFUSED_EXPECT = 100                  # F2 K-c: `BOX-END ... refused=100` as on every held product boot
PROVISIONAL_S = 600                   # F2: the first run of each stage; LABELLED an estimate (about 2 x 313.51 s and 276.70 s of the scratch composite)
KBD_ELAPSED_S = 236.7                 # the watched keyboard run's measured elapsed (S-kbd.txt, 07:13 to 07:17: ended=marker); the repeat ceiling derives from it: 480 s
STICK_ELAPSED_S = 183.7               # the watched stick run's measured elapsed (S-stick.txt, 07:41 to 07:44: ended=marker); the repeat ceiling derives from it: 370 s
STICK_SECTOR0_SHA256 = "487876b43c41133e650edbce6547a4efa1b6ef75cde3d20d48905c975185b5fb"   # the held Q6's own figure for the image's first sector
STICK_IMAGE_SHA256 = "addcbb382a87e3512ce9f1156a616f2f2d53c2d72d8f0e5f0ec293fd2693cb3f"

D1_NAME = "clone-edits-walk.diff.txt"
D2_NAME = "clone-edits-h3.diff.txt"


def derive10(elapsed_s):
    """The repeat rule: the watched run's elapsed x 2, rounded up to the next 10 s."""
    return int(math.ceil(2.0 * elapsed_s / 10.0)) * 10


def ceiling(stage):
    e = KBD_ELAPSED_S if stage == "kbd" else STICK_ELAPSED_S
    return PROVISIONAL_S if e is None else derive10(e)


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


# ═══════════════════════════ the source checks of the box's declared set (pure: they read text, so each can be planted) ═══════════════════════════
def box_ports(vmx_text):
    """[(lo, hi, class)] of the rows of box_ports[] in vmx.c, parsed from the text."""
    i = vmx_text.index("static const struct box_port box_ports[] = {")
    j = vmx_text.index("\n};", i)
    return [(int(a, 16), int(b, 16), c) for a, b, c in re.findall(r"\{\s*(0x[0-9A-Fa-f]+),\s*(0x[0-9A-Fa-f]+),\s*(CL_[A-Z0-9_]+),", vmx_text[i:j])]


def port_declared(ports, port):
    return any(lo <= port <= hi for lo, hi, _ in ports)


def report_port_undeclared(vmx_text):
    """A3 (RE-MINT 1), the first host test: port 0x500 is in no row of box_ports[]. Reds when a row for it enters."""
    ports = box_ports(vmx_text)
    if len(ports) < 10:
        return False, "only %d rows parsed from box_ports[]" % len(ports)
    if port_declared(ports, 0x500):
        return False, "box_ports[] holds a row that covers port 0x500"
    return True, "0x500 is in none of the %d rows" % len(ports)


def script_commands(text):
    """The (command, args) of every non-comment line of a stage script."""
    out = []
    for ln in text.split("\n"):
        w = ln.split()
        if w and not w[0].startswith("#"):
            out.append((w[0], w[1:]))
    return out


def marks_verdict(vmx_text, scripts):
    """A3 (RE-MINT 1), the second host test: no script holds a `mark` line while 0x500 is absent from box_ports[]. `scripts` is {name: text}."""
    ok, why = report_port_undeclared(vmx_text)
    if not ok:
        return True, "0x500 is declared (%s): a mark is lawful again" % why
    bad = ["%s line %d" % (n, i + 1) for n, t in sorted(scripts.items()) for i, ln in enumerate(t.split("\n")) if ln.split()[:1] == ["mark"]]
    if bad:
        return False, "a `mark` line (an outl to the undeclared port 0x500) in " + ", ".join(bad)
    return True, "no script holds a mark line and 0x500 is undeclared"


def init_ports(init_text):
    """Every I/O port the init's source names: the `outb` of the console path and the `outl(<port>, ...)` calls."""
    ports = set(int(p, 16) for p in re.findall(r'"Nd"\(\(unsigned short\)(0x[0-9a-fA-F]+)\)', init_text))
    ports |= set(int(p, 16) for p in re.findall(r"\boutl\((0x[0-9a-fA-F]+),", init_text))
    return ports


def port_census(init_text, scripts, vmx_text):
    """A0 (v): [(port, DECLARED|UNDECLARED, written_by_a_script)] for every port the init can write, against box_ports[]. A port UNDECLARED and still written by a script is
    the plan's STOP (c): the second element of the return is False then."""
    ports = box_ports(vmx_text)
    cmds = [c for t in scripts.values() for c, _ in script_commands(t)]
    rows = []
    for p in sorted(init_ports(init_text)):
        written = (p == 0x3F8 and bool(cmds)) or (p == 0x500 and "mark" in cmds)
        rows.append((p, "DECLARED" if port_declared(ports, p) else "UNDECLARED", written))
    return rows, not any(d == "UNDECLARED" and w for _, d, w in rows)


# ═══════════════════════════ the recovered fixture ═══════════════════════════
def _code_of_init(text):
    return text[text.index("typedef unsigned long ul;"):]


def _noncomment(text):
    return [ln for ln in text.split("\n") if not ln.startswith("#")]


def recover_from_diffs(workdir):
    """Applies the two filed spike diffs, in order, to an empty scratch repo (only the tests/fixtures hunks; the src hunk of the first is skipped):
    returns the directory holding the recovered c9_p3h3_linux fixture, or raises unittest.SkipTest when git is not available."""
    if shutil.which("git") is None:
        raise unittest.SkipTest("git is not available")
    subprocess.run(["git", "init", "-q", workdir], check=True, capture_output=True)
    for d in (os.path.join(P3H2, D1_NAME), os.path.join(P3H3, D2_NAME)):
        r = subprocess.run(["git", "apply", "--include=tests/fixtures/*", d], cwd=workdir, capture_output=True)
        if r.returncode != 0:
            raise AssertionError("the diff %s does not apply: %s" % (d, r.stderr.decode(errors="replace")))
    return os.path.join(workdir, "tests", "fixtures", "c9_p3h3_linux")


def recovery_verdict(rec_dir, fixture=FIXTURE):
    """The fixture's init is the recovered one in every line of code (its leading comment aside), its packer in every non-comment line, and its build compile line is the recovered one."""
    if _code_of_init(_read(os.path.join(rec_dir, "init.c"))) != _code_of_init(_read(os.path.join(fixture, "init.c"))):
        return False, "init.c code differs from the recovered one"
    if _noncomment(_read(os.path.join(rec_dir, "mkblob.py"))) != _noncomment(_read(os.path.join(fixture, "mkblob.py"))):
        return False, "mkblob.py differs from the recovered one outside its comments"
    gcc = [ln for ln in _read(os.path.join(rec_dir, "build.sh")).split("\n") if ln.startswith("gcc ")][0]
    flags = gcc.split(' -o ')[0]
    if flags not in _read(os.path.join(fixture, "build.sh")):
        return False, "the recovered compile flags are not in build.sh"
    return True, "ok"


def scripts_verdict(held_dir=P3H3, fixture=FIXTURE):
    """The stage scripts are the held conf-q5 and conf-q6 with the filed copy's first line (a header, not run) and the six `mark` lines removed and WAITMS = 8000, and nothing else changed."""
    for held, mine in (("conf-q5.conf.txt", "conf-kbd.txt"), ("conf-q6.conf.txt", "conf-stick.txt")):
        h = _read(os.path.join(held_dir, held)).split("\n")
        if not h[0].startswith("PINNED HEAD"):
            return False, "%s: the filed copy's first line is not the header this check expects" % held
        want = [ln.replace("WAITMS", "8000") for ln in h[1:] if not ln.startswith("mark ")]
        got = [ln for ln in _read(os.path.join(fixture, mine)).split("\n") if not ln.startswith("# ")]
        if [w for w in want if w] != [g for g in got if g]:
            return False, "%s is not %s without its marks" % (mine, held)
    return True, "ok"


def stick_image():
    """The 1 MiB stick: 2048 sectors; sector 0 'GOVOS-P3H3-STICK-SECTOR0' zero-padded with 0x55 0xAA at 510-511; sector n 'GOVOS-SECTOR<nnnn>' zero-padded (the image the held Q6 read)."""
    out = bytearray()
    for n in range(2048):
        s = bytearray(512)
        if n == 0:
            t = b"GOVOS-P3H3-STICK-SECTOR0"
            s[:len(t)] = t
            s[510], s[511] = 0x55, 0xAA
        else:
            t = b"GOVOS-SECTOR%04d" % n
            s[:len(t)] = t
        out += s
    return bytes(out)


# ═══════════════════════════ the anchors over a serial: each condition printed MET or NOT MET with its line number ═══════════════════════════
def boot_lines(serial):
    """[(1-based line number, text)] of every line that is not a harness header (`# `)."""
    return [(i + 1, ln) for i, ln in enumerate(serial.split("\n")) if not ln.startswith("# ")]


def first_after(lines, rx, after=0):
    r = re.compile(rx)
    for n, ln in lines:
        if n > after and r.search(ln):
            return n
    return 0


# ---- C9-MAINT-58 BEGIN (planning/exec/C9-MAINT-58-THE-STICK-STAGE-LINE-SDA-FOUND-IS-DIAGNOSED-FROM-A-KEPT-RED-SERIAL-AND-CURED.md, RE-CUT 2; board :7819, :7820)
# THE SECOND COPY OF THE MENDER. The box's disk-presentation module (test_c9_p3m1_the_box_presents_the_controller_and_the_disk.py) holds the first and reads its serial
# through it. The two lines below (STAMP_RE and healed_lines) are a COPY of that module's, byte for byte, and one test below (TestC9Maint58TheCopyIsTheSource) pins the copy to its
# source as text, so a change to either mender reds the other until it is re-copied. One shared home for the mender is a LATER unit, not this one. `stick_conditions` (its
# found line only) and K-a (its event0 found line only) read over healed_lines; every other line of every condition is read over boot_lines as before. The copy relies on boot_lines (above).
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
# ---- C9-MAINT-58 END


def report_counts(serial):
    """(line, host-received, injected, handled) of the box's one report line, or None when the line is absent or not single."""
    hits = [(n, re.match(r"^BOX-IRQ-DEV: line=11 host-received=(\d+) injected=(\d+) handled=(\d+)$", ln)) for n, ln in boot_lines(serial)]
    hits = [(n, m) for n, m in hits if m]
    if len(hits) != 1:
        return None
    n, m = hits[0]
    return n, int(m.group(1)), int(m.group(2)), int(m.group(3))


def cond_b(serial, tag):
    rc = report_counts(serial)
    if rc is None:
        return (tag, False, "no single `BOX-IRQ-DEV: line=11 host-received=<n> injected=<n> handled=<n>` line")
    n, h, i, e = rc
    ok = h == i == e and h > 0
    return (tag, ok, "line %d: host-received=%d injected=%d handled=%d (%s)" % (n, h, i, e, "equal and nonzero" if ok else "not equal and nonzero"))


def cond_c(serial, tag):
    lines = boot_lines(serial)
    stops = re.findall(r"^BOX: guest stopped \(([^)]*)\)$", serial, re.M)
    stop_line = first_after(lines, r"^BOX: guest stopped \(")
    undeclared = [r for r in p3e.rows_of(serial) if (r["reason"] == 0x1E and r["verdict"] == "REFUSED" and p3e.row_class(r) is None)
                  or (r["reason"] == 0x30 and r["verdict"] == "REFUSED")]
    m = p3e.END_RE.search(serial)
    end_line = first_after(lines, r"^BOX-END: ")
    refused = int(m.group(3)) if m else None
    ok = stops == ["HLT"] and not undeclared and refused == REFUSED_EXPECT
    why = "stops=%r (line %d); undeclared rows=%s; BOX-END refused=%s (line %d, expected %d)" % (
        stops, stop_line, ["port/addr 0x%x" % r["addr"] for r in undeclared], refused, end_line, REFUSED_EXPECT)
    return (tag, ok, why)


def kbd_conditions(serial):
    """K-a, K-b, K-c over a serial: [(id, met, detail)]."""
    lines = boot_lines(serial)
    l_in = first_after(lines, r"input: QEMU QEMU USB Keyboard")
    l_wait = first_after(healed_lines(serial), r"/dev/input/event0 found after \d+ ms", l_in) if l_in else 0     # C9-MAINT-58: the init's found line, read over the mended lines
    l_press = first_after(lines, r"event type=0001 code=001e value=1(?![0-9])", l_wait) if l_wait else 0
    l_rel = first_after(lines, r"event type=0001 code=001e value=0(?![0-9])", l_press) if l_press else 0
    a_ok = bool(l_in and l_wait and l_press and l_rel)
    a = ("K-a", a_ok, "input: QEMU QEMU USB Keyboard :%d, event0 found :%d, press :%d, release :%d (in that order, 0 = absent)" % (l_in, l_wait, l_press, l_rel))
    return [a, cond_b(serial, "K-b"), cond_c(serial, "K-c")]


def stick_image_first32_hex():
    return stick_image()[:32].hex()


def stick_conditions(serial):
    """S-a, S-b, S-c over a serial: [(id, met, detail)]."""
    lines = boot_lines(serial)
    l_usb = first_after(lines, r"usb 2-1: new SuperSpeed")
    l_wait = first_after(healed_lines(serial), r"/dev/sda found after \d+ ms")     # C9-MAINT-58: the init's found line, read over the mended lines
    l_sda = first_after(lines, r"\[sda\] Attached SCSI disk")
    l_sec, first32 = 0, None
    for n, ln in lines:
        m = re.search(r"-SECTOR /dev/sda read=512 first32=([0-9a-f]{64})", ln)
        if m:
            l_sec, first32 = n, m.group(1)
            break
    sec_ok = first32 is not None and first32 == stick_image_first32_hex() and first32.startswith(b"GOVOS-P3H3".hex())
    a_ok = bool(l_usb and l_wait and l_sda and l_sec and sec_ok)
    a = ("S-a", a_ok, "usb 2-1 new SuperSpeed :%d, sda found :%d, [sda] Attached SCSI disk :%d, sector line :%d (first32 %s)" % (
        l_usb, l_wait, l_sda, l_sec, "= the image's, begins the hex of GOVOS-P3H3" if sec_ok else "absent or not the image's"))
    return [a, cond_b(serial, "S-b"), cond_c(serial, "S-c")]


def header_of(serial):
    """(ended, elapsed, ceiling) read off a kept serial's `# boot` header line, or None."""
    m = re.match(r"# boot (\S+): ended=(\S+) elapsed=([0-9.]+) s \(ceiling (\d+) s\)", serial)
    return None if m is None else (m.group(2), float(m.group(3)), int(m.group(4)))


def drop_line(serial, rx):
    """The serial with EVERY boot line matching rx removed (a mutation)."""
    return "\n".join(ln for ln in serial.split("\n") if ln.startswith("# ") or not re.search(rx, ln))


# ═══════════════════════════ the host-side driver: a copy of the P3e module's own, guest-gated and lazy ═══════════════════════════
_DRV = {}
_LOG = []


def _driver():
    if "m" not in _DRV:
        spec = importlib.util.spec_from_file_location("_p3e_driver_for_p3l", p3e.__file__)
        m = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(m)
        m._WD = WD
        _DRV["m"] = m
    return _DRV["m"]


def _require_guest():
    _driver()._require_guest()


def _host_mem_kb():
    for ln in open("/proc/meminfo"):
        if ln.startswith("MemAvailable"):
            return int(ln.split()[1])
    return 0


def _host_mem_wait(min_kb=1572864, limit_s=3600):
    """The boot clause: host MemAvailable at or above 1.5 GiB at the moment of each boot (waits, never stacks)."""
    t0 = time.time()
    m0 = time.monotonic()                        # C9-MAINT-42 CURE B: the seconds printed are the monotonic clock's, t0 stays the bound's
    waited = False
    while True:
        a = _host_mem_kb()
        if a >= min_kb:
            if sys.stderr is not None:
                sys.stderr.write("MEMWAIT %.1f s floor=%d kB reading=%d\n" % (time.monotonic() - m0 if waited else 0.0, min_kb, a))
            return a
        if time.time() - t0 > limit_s:
            raise AssertionError("host MemAvailable %d kB stayed under %d kB for %d s" % (a, min_kb, limit_s))
        waited = True
        time.sleep(20)


def _facts(label):
    d = _driver()
    r = d._ssh("echo uname=$(uname -r) nested-qemu=$(ps -eo comm | grep -c '^qemu-system') guest-avail-mib=$(free -m | awk '/Mem:/{print $7}')", timeout=60)
    line = "P3L-FACTS %s %s host-MemAvailable-MiB=%d %s" % (time.strftime("%H:%M:%S"), label, _host_mem_kb() // 1024, r.stdout.decode(errors="replace").strip())
    sys.stderr.write(line + "\n")
    return line


def _upload_fixture(d):
    d._seed()
    data = subprocess.run(["tar", "-czf", "-", "--exclude=__pycache__", "-C", ROOT, "tests/fixtures/c9_p3l_linux"], capture_output=True, timeout=60, check=True).stdout
    r = d._ssh("mkdir -p %s/clean && tar -xzf - -C %s/clean" % (WD, WD), timeout=120, data=data)
    assert r.returncode == 0, r.stderr.decode(errors="replace")


def build_module(stage, tag):
    """Builds the stage's module on the guest by the fixture's own build.sh, TWICE, and requires the two blobs byte-identical. Returns (guest path, build output)."""
    d = _driver()
    _upload_fixture(d)
    kernel = d._kernel()
    outs = []
    for k in (1, 2):
        out = "%s/mod-%s-%d.img" % (WD, tag, k)
        r = d._ssh("cd %s/clean/tests/fixtures/c9_p3l_linux && bash build.sh %s %s %s" % (WD, kernel, stage, out), timeout=300)
        assert r.returncode == 0, "module build failed: " + r.stdout.decode(errors="replace") + r.stderr.decode(errors="replace")
        outs.append(r.stdout.decode(errors="replace"))
    blobs = [re.search(r"^BLOB sha256 (\S+)", o, re.M).group(1) for o in outs]
    assert blobs[0] == blobs[1], "the two builds differ: %r" % (blobs,)
    return "%s/mod-%s-1.img" % (WD, tag), outs[0]


SENDKEY_PY = """import socket, sys, time
s = socket.socket(socket.AF_UNIX)
s.connect(sys.argv[1])
time.sleep(0.3)
s.recv(4096)
s.send(b"sendkey a\\n")
time.sleep(0.5)
print("KEYSENT reply=%r" % s.recv(4096))
"""


def _send_key(d, serial_path, sock, state, limit_s):
    """Waits for the init's READYKEY line in the boot's serial, then (one second later) sends `sendkey a` through the qemu monitor, once."""
    t0 = time.time()
    while time.time() - t0 < limit_s and not state.get("stop"):
        try:
            r = d._ssh("grep -aq READYKEY %s 2>/dev/null && echo HIT; true" % serial_path, timeout=30)
        except Exception:
            time.sleep(2)
            continue
        if b"HIT" in r.stdout:
            time.sleep(1)
            try:
                rr = d._ssh("sudo -n python3 %s/sendkey.py %s" % (WD, sock), timeout=60)
                state["keysent"] = rr.stdout.decode(errors="replace").strip() or ("rc=%d %s" % (rr.returncode, rr.stderr.decode(errors="replace")[-200:]))
            except Exception as e:      # the boot's own result still stands; the missing key is what the conditions read
                state["keysent"] = "send failed: %r" % (e,)
            return
        time.sleep(1)


KBD_EXTRA = "-device qemu-xhci -device usb-kbd -monitor unix:%s/mon-%%s.sock,server,nowait" % WD
KBD_CONTROL_EXTRA = "-device qemu-xhci"
STICK_EXTRA = "-drive if=none,id=stick,file=%s/stick.img,format=raw,readonly=on -device qemu-xhci -device usb-storage,drive=stick" % WD
STICK_CONTROL_EXTRA = "-device qemu-xhci"


def boot_stage(tag, stage, device, wait_s):
    """One boot of the product box with the stage's module and the device (kbd, kbd-absent, stick, stick-absent) on the line. Returns the boot dict plus its facts."""
    d = _driver()
    _host_mem_wait()
    before = _facts("before " + tag)
    mod, build_out = build_module(stage, tag)
    out = d._build("plain")
    body = d._ssh("sha256sum %s/body.img" % out, timeout=30).stdout.decode(errors="replace").strip()
    if device == "stick":
        w = d._ssh("cat > %s/stick.img" % WD, data=stick_image(), timeout=60)
        assert w.returncode == 0, w.stderr.decode(errors="replace")
    extra = {"kbd": KBD_EXTRA % tag, "kbd-absent": KBD_CONTROL_EXTRA, "stick": STICK_EXTRA, "stick-absent": STICK_CONTROL_EXTRA}[device]
    state = {}
    th = None
    if device == "kbd":
        w = d._ssh("cat > %s/sendkey.py" % WD, data=SENDKEY_PY.encode(), timeout=60)
        assert w.returncode == 0, w.stderr.decode(errors="replace")
        th = threading.Thread(target=_send_key, args=(d, "%s/serial-%s.txt" % (WD, tag), "%s/mon-%s.sock" % (WD, tag), state, wait_s + 200), daemon=True)
        th.start()
    b = d._boot(out, [mod], tag, wait_s=wait_s, extra=extra)
    state["stop"] = True
    if th is not None:
        th.join(timeout=60)
    after = _facts("after " + tag)
    b = dict(b, body=body, build=build_out, before=before, after=after, keysent=state.get("keysent"), extra=extra, wait_s=wait_s)
    _LOG.append((tag, round(b["elapsed"], 1), wait_s))
    if os.environ.get("AWIGOS_P3L_KEEP") == "1":
        os.makedirs(EVID, exist_ok=True)
        with open(os.path.join(EVID, "S-%s.txt" % tag), "w") as f:
            f.write("# boot %s: ended=%s elapsed=%.1f s (ceiling %d s) stage=%s device=%s (qemu launched to the box's stop or the ceiling; the clock starts at the pidfile)\n"
                    % (tag, b["ended"], b["elapsed"], wait_s, stage, device))
            f.write("# %s\n# %s\n# body %s\n# extra %r\n# keysent %s\n" % (before, after, body, extra, b["keysent"]))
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
        sys.stderr.write("\nP3L-BOOT-LOG (tag, elapsed s, ceiling s) %r\n" % (_LOG,))


def _print_conditions(label, conds, boot=None):
    for cid, ok, why in conds:
        sys.stderr.write("P3L %s %s %s: %s\n" % (label, cid, "MET" if ok else "NOT MET", why))
    if boot is not None:
        sys.stderr.write("P3L %s elapsed %.1f s of the ceiling %d s (ended=%s)\n" % (label, boot["elapsed"], boot["wait_s"], boot["ended"]))


# ═══════════════════════════ host-only: the fixture, the port census, the anchors, each check shown to RED on a plant (L19) ═══════════════════════════
class TestTheFixtureIsTheRecoveredOne(unittest.TestCase):
    def test_the_init_and_the_packer_are_the_two_filed_diffs_applied_in_order(self):
        with tempfile.TemporaryDirectory() as w:
            rec = recover_from_diffs(w)
            self.assertEqual(recovery_verdict(rec), (True, "ok"))
            # the plant: one changed character of the init's code reds the check; so does a changed packer line and a changed compile flag
            with tempfile.TemporaryDirectory() as p:
                shutil.copytree(FIXTURE, os.path.join(p, "f"))
                f = os.path.join(p, "f")
                init = _read(os.path.join(f, "init.c"))
                _w(os.path.join(f, "init.c"), init.replace("uart-port-direct", "uart-port-direcT", 1), "w")
                self.assertFalse(recovery_verdict(rec, fixture=f)[0])
                _w(os.path.join(f, "init.c"), init, "w")
                mk = _read(os.path.join(f, "mkblob.py"))
                _w(os.path.join(f, "mkblob.py"), mk.replace("mtime=0", "mtime=1", 1), "w")
                self.assertFalse(recovery_verdict(rec, fixture=f)[0])
                _w(os.path.join(f, "mkblob.py"), mk, "w")
                sh = _read(os.path.join(f, "build.sh"))
                _w(os.path.join(f, "build.sh"), sh.replace("-fno-builtin", "-fbuiltin", 1), "w")
                self.assertFalse(recovery_verdict(rec, fixture=f)[0])

    def test_the_stage_scripts_are_the_held_ones_without_their_marks(self):
        self.assertEqual(scripts_verdict(), (True, "ok"))
        for name in ("conf-kbd.txt", "conf-stick.txt"):
            t = _read(os.path.join(FIXTURE, name))
            self.assertEqual(len([ln for ln in t.split("\n") if ln.startswith("mark")]), 0, name)
        with tempfile.TemporaryDirectory() as p:                         # the plant: a script with one mark line added reds the comparison
            shutil.copytree(FIXTURE, os.path.join(p, "f"))
            f = os.path.join(p, "f")
            t = _read(os.path.join(f, "conf-kbd.txt"))
            _w(os.path.join(f, "conf-kbd.txt"), t.replace("done\n", "mark 4\ndone\n"), "w")
            self.assertFalse(scripts_verdict(fixture=f)[0])
            _w(os.path.join(f, "conf-kbd.txt"), t, "w")
            u = _read(os.path.join(f, "conf-stick.txt"))
            _w(os.path.join(f, "conf-stick.txt"), u.replace("wait_ms /dev/sda 8000", "wait_ms /dev/sda 9000"), "w")     # a changed step reds it too
            self.assertFalse(scripts_verdict(fixture=f)[0])

    def test_the_load_order_is_the_graded_rows(self):
        # LX6812-MOD-M1/M3 (xhci-pci after renesas), M4 (xhci_hcd built in: no load line), M5 (usb-storage alone), M9/M11/M12 (usbhid and hid-generic after hid)
        kbd = [a[0] for c, a in script_commands(_read(os.path.join(FIXTURE, "conf-kbd.txt"))) if c == "load"]
        stick = [a[0] for c, a in script_commands(_read(os.path.join(FIXTURE, "conf-stick.txt"))) if c == "load"]
        self.assertEqual(kbd, ["/m/hid.ko", "/m/usbhid.ko", "/m/hid-generic.ko", "/m/xhci-pci-renesas.ko", "/m/xhci-pci.ko"])
        self.assertEqual(stick, ["/m/xhci-pci-renesas.ko", "/m/xhci-pci.ko", "/m/usb-storage.ko"])
        self.assertFalse([x for x in kbd + stick if "xhci_hcd" in x or "xhci-hcd" in x])

    def test_the_stick_image_is_the_one_the_held_run_read(self):
        img = stick_image()
        self.assertEqual((len(img), hashlib.sha256(img).hexdigest()), (1 << 20, STICK_IMAGE_SHA256))
        self.assertEqual(hashlib.sha256(img[:512]).hexdigest(), STICK_SECTOR0_SHA256)
        self.assertTrue(img[:32].hex().startswith(b"GOVOS-P3H3".hex()))
        self.assertNotEqual(hashlib.sha256(stick_image()[:511] + b"\x00").hexdigest(), STICK_SECTOR0_SHA256)

    def test_the_packer_is_deterministic_and_its_output_can_differ(self):
        with tempfile.TemporaryDirectory() as w:
            k, i, c = (os.path.join(w, n) for n in ("kernel", "init", "conf"))
            _w(k, b"K" * 5000, "wb")
            _w(i, b"I" * 300, "wb")
            _w(c, b"say x\ndone\n", "wb")

            def pack(out, cf=c):
                r = subprocess.run([sys.executable, os.path.join(FIXTURE, "mkblob.py"), k, "console=ttyS0 rdinit=/init", "128", out, i + "=init:100755", cf + "=h2.conf"],
                                   capture_output=True)
                self.assertEqual(r.returncode, 0, r.stderr)
                return _r(out)
            a, b = pack(os.path.join(w, "a.img")), pack(os.path.join(w, "b.img"))
            self.assertEqual(hashlib.sha256(a).hexdigest(), hashlib.sha256(b).hexdigest())
            _w(c, b"say y\ndone\n", "wb")                       # the plant: one changed script byte changes the image
            self.assertNotEqual(hashlib.sha256(pack(os.path.join(w, "c.img"))).hexdigest(), hashlib.sha256(a).hexdigest())


class TestThePortCensus(unittest.TestCase):
    """A0 (v) and A3 (RE-MINT 1): the fixture's ports against the finished box's declared set."""

    def test_the_init_writes_the_uart_and_the_report_port_and_only_the_first_is_declared(self):
        vmx = _read(VMX_C)
        scripts = {n: _read(os.path.join(FIXTURE, n)) for n in ("conf-kbd.txt", "conf-stick.txt")}
        rows, ok = port_census(_read(os.path.join(FIXTURE, "init.c")), scripts, vmx)
        self.assertEqual(rows, [(0x3F8, "DECLARED", True), (0x500, "UNDECLARED", False)])
        self.assertTrue(ok)
        # the plant: a script with a mark line makes the undeclared port written, and the census says STOP
        rows2, ok2 = port_census(_read(os.path.join(FIXTURE, "init.c")), dict(scripts, bad="mark 1\nsay x\n"), vmx)
        self.assertIn((0x500, "UNDECLARED", True), rows2)
        self.assertFalse(ok2)

    def test_port_0x500_is_in_no_box_ports_row(self):
        vmx = _read(VMX_C)
        ok, why = report_port_undeclared(vmx)
        self.assertTrue(ok, why)
        ports = box_ports(vmx)
        self.assertTrue(port_declared(ports, 0x3F8))                     # the parser sees the declared rows (the UART's)
        self.assertEqual(len(ports), 16)
        # the plant: a scratch copy of vmx.c with a row for 0x500 reds it, beside the green control above
        planted = vmx.replace("static const struct box_port box_ports[] = {\n", "static const struct box_port box_ports[] = {\n    { 0x0500, 0x0500, CL_DELAY, \"plant\" },\n", 1)
        self.assertNotEqual(planted, vmx)
        self.assertFalse(report_port_undeclared(planted)[0])
        # and a row whose range merely COVERS 0x500 reds it too
        planted2 = vmx.replace("{ 0x00ED, 0x00ED, CL_DELAY,", "{ 0x00ED, 0x0510, CL_DELAY,", 1)
        self.assertNotEqual(planted2, vmx)
        self.assertFalse(report_port_undeclared(planted2)[0])

    def test_no_script_holds_a_mark_line_while_0x500_is_absent(self):
        vmx = _read(VMX_C)
        scripts = {n: _read(os.path.join(FIXTURE, n)) for n in ("conf-kbd.txt", "conf-stick.txt")}
        self.assertEqual(marks_verdict(vmx, scripts)[0], True)
        bad = dict(scripts, **{"conf-kbd.txt": scripts["conf-kbd.txt"].replace("done\n", "mark 4\ndone\n")})      # the plant: one mark line
        self.assertFalse(marks_verdict(vmx, bad)[0])
        # the control for the other half: with 0x500 declared the same script is lawful (so the test reds on the pair, not on the word)
        declared = vmx.replace("static const struct box_port box_ports[] = {\n", "static const struct box_port box_ports[] = {\n    { 0x0500, 0x0500, CL_DELAY, \"plant\" },\n", 1)
        self.assertEqual(marks_verdict(declared, bad)[0], True)


class TestTheAnchors(unittest.TestCase):
    """Rule 18: every anchor is run on the HELD serial of its own shape first (the lines the kernel prints), and the report line on the product's own held serial."""

    def test_the_keyboard_anchors_on_the_held_scratch_serial(self):
        conds = dict((c, (ok, why)) for c, ok, why in kbd_conditions(_read(HELD_Q5)))
        self.assertTrue(conds["K-a"][0], conds["K-a"][1])
        self.assertIn(":542, event0 found :544, press :561, release :564", conds["K-a"][1])
        self.assertFalse(conds["K-b"][0])                                # a scratch box: no report line, so the product's condition is not met there

    def test_the_stick_anchors_on_the_held_scratch_serial(self):
        conds = dict((c, (ok, why)) for c, ok, why in stick_conditions(_read(HELD_Q6)))
        self.assertTrue(conds["S-a"][0], conds["S-a"][1])
        self.assertIn("new SuperSpeed :515", conds["S-a"][1])
        self.assertIn("sda found :535", conds["S-a"][1])
        self.assertIn("Attached SCSI disk :545", conds["S-a"][1])           # the harness echo at :53 is not a boot line
        self.assertIn("sector line :547", conds["S-a"][1])
        self.assertFalse(conds["S-b"][0])

    def test_the_report_line_form_on_the_products_own_held_serial(self):
        self.assertEqual(report_counts(_read(HELD_REFEREE)), (446, 0, 0, 0))     # equal and ZERO: the gapped referee, not nonzero
        self.assertFalse(cond_b(_read(HELD_REFEREE), "K-b")[1])
        ok = "BOX-IRQ-DEV: line=11 host-received=4 injected=4 handled=4\n"
        self.assertTrue(cond_b(ok, "K-b")[1])
        for bad in ("BOX-IRQ-DEV: line=11 host-received=0 injected=0 handled=0\n", "BOX-IRQ-DEV: line=11 host-received=4 injected=3 handled=4\n",
                    "BOX-IRQ-DEV: line=11 host-received=4 injected=4 handled=3\n", "BOX-IRQ-DEV-WIRE: ext-int-exits=0\n", "",
                    ok + ok):
            self.assertFalse(cond_b(bad, "K-b")[1], bad)

    def test_the_stop_and_the_undeclared_access_can_fail(self):
        s = _read(HELD_REFEREE)                                          # the product's referee serial: one stop, the guest's HLT, refused=100, no undeclared row
        self.assertTrue(cond_c(s, "K-c")[1], cond_c(s, "K-c")[2])
        self.assertFalse(cond_c(s.replace("BOX: guest stopped (HLT)", "BOX: guest stopped (no guest exit for 20 s)"), "K-c")[1])
        self.assertFalse(cond_c(s.replace("refused=100 ", "refused=106 "), "K-c")[1])
        row = "BOX-ROW: seq=0x00000900 reason=0x0000001e addr=0x0000000000000500 dir=OUT size=4 value=0x0000000000000001 verdict=REFUSED sig=0 chain=0\n"
        self.assertFalse(cond_c(s.replace("BOX-CLASS:", row + "BOX-CLASS:", 1), "K-c")[1])        # a refused row at the report port reds it
        self.assertFalse(cond_c(s.replace("BOX: guest stopped (HLT)", "BOX: guest stopped (HLT)\nBOX: guest stopped (HLT)"), "K-c")[1])


class TestTheMutationsOfTheKeptSerials(unittest.TestCase):
    """F3: each mutation reads RED beside the green control, on the kept serial of the unit's own boot (S-kbd.txt, S-stick.txt)."""

    def test_the_keyboard_mutations(self):
        s = kept("S-kbd.txt")
        green = kbd_conditions(s)
        self.assertTrue(all(ok for _, ok, _ in green), green)
        a_rel = lambda x: dict((c, ok) for c, ok, _ in kbd_conditions(x))
        self.assertFalse(a_rel(drop_line(s, r"event type=0001 code=001e value=0(?![0-9])"))["K-a"])             # a dropped release line
        self.assertFalse(a_rel(drop_line(s, r"event type=0001 code=001e value=1(?![0-9])"))["K-a"])             # a dropped press line
        self.assertFalse(a_rel(drop_line(s, r"input: QEMU QEMU USB Keyboard"))["K-a"])                          # a dropped driver line
        rc = report_counts(s)
        orig = "BOX-IRQ-DEV: line=11 host-received=%d injected=%d handled=%d" % rc[1:]
        self.assertIn(orig, s)
        self.assertFalse(a_rel(s.replace(orig, "BOX-IRQ-DEV: line=11 host-received=%d injected=%d handled=%d" % (rc[1], rc[2] - 1, rc[3])))["K-b"])   # injected below host-received
        self.assertFalse(a_rel(s.replace(orig, "BOX-IRQ-DEV: line=11 host-received=0 injected=0 handled=0"))["K-b"])                                      # all zeros
        self.assertFalse(a_rel(s.replace("BOX: guest stopped (HLT)", "BOX: guest stopped (EPT violation)"))["K-c"])

    def test_the_stick_mutations(self):
        s = kept("S-stick.txt")
        green = stick_conditions(s)
        self.assertTrue(all(ok for _, ok, _ in green), green)
        a_rel = lambda x: dict((c, ok) for c, ok, _ in stick_conditions(x))
        self.assertFalse(a_rel(drop_line(s, r"\[sda\] Attached SCSI disk"))["S-a"])                              # a removed [sda] line
        self.assertFalse(a_rel(drop_line(s, r"usb 2-1: new SuperSpeed"))["S-a"])
        self.assertFalse(a_rel(drop_line(s, r"/dev/sda found after"))["S-a"])
        self.assertFalse(a_rel(re.sub(r"(-SECTOR /dev/sda read=512 first32=)[0-9a-f]{2}", r"\g<1>00", s, count=1))["S-a"])   # a sector that is not the image's
        self.assertFalse(a_rel(s.replace("read=512 first32", "read=511 first32", 1))["S-a"])
        rc = report_counts(s)
        orig = "BOX-IRQ-DEV: line=11 host-received=%d injected=%d handled=%d" % rc[1:]
        self.assertFalse(a_rel(s.replace(orig, "BOX-IRQ-DEV: line=11 host-received=%d injected=%d handled=%d" % (rc[1], rc[2] - 1, rc[3])))["S-b"])
        self.assertFalse(a_rel(s.replace(orig, "BOX-IRQ-DEV: line=11 host-received=0 injected=0 handled=0"))["S-b"])

    def test_the_two_controls_red_the_device_conditions_by_their_missing_lines(self):
        k, t = kept("S-kbd-control.txt"), kept("S-stick-control.txt")
        kc = dict((c, ok) for c, ok, _ in kbd_conditions(k))
        sc = dict((c, ok) for c, ok, _ in stick_conditions(t))
        self.assertFalse(kc["K-a"])
        self.assertFalse(sc["S-a"])
        # the red is the device's absence, not a dead boot: the init reached its own waits and said the node was not found, and the guest ended itself
        self.assertRegex(k, r"/dev/input/event0 NOT found within 8000 ms")
        self.assertRegex(t, r"/dev/sda NOT found within 8000 ms")
        for s in (k, t):
            self.assertEqual(re.findall(r"^BOX: guest stopped \(([^)]*)\)$", s, re.M), ["HLT"])
        self.assertNotIn("input: QEMU QEMU USB Keyboard", k)
        self.assertNotIn("[sda] Attached SCSI disk", t)

    def test_the_derived_ceilings_are_the_watched_runs_twice_next_ten(self):
        self.assertEqual(derive10(313.51), 630)
        self.assertEqual(derive10(276.70), 560)
        for name, const in (("S-kbd.txt", KBD_ELAPSED_S), ("S-stick.txt", STICK_ELAPSED_S)):
            ended, elapsed, ceil = header_of(kept(name))
            self.assertEqual(ended, "marker")
            self.assertLess(elapsed, ceil)                                # K-d / S-d: the watched run ended under its (provisional) ceiling
            self.assertEqual(ceil, PROVISIONAL_S)
            self.assertIsNotNone(const, "the module's derived-ceiling constant is not filled from the watched run")
            self.assertEqual(const, round(elapsed, 1))


# ---- C9-MAINT-58 TESTS BEGIN (the same unit; host only: they read kept serials as text, boot nothing and take no lock)
# THE CHECKS OF THE MEND. The found line of the init (`H3-WAIT /dev/sda found after N ms`, and the keyboard's `event0` twin) is written whole by the guest and arrives cut where
# the kernel's own lines land inside it at the box's console (the kept reds S-stick-01.txt and S-stick-09.txt of C9-MAINT-58). The stage reads that one line over healed_lines. These
# tests show, each beside its control: the two kept reds read met mended and unmet unmended; every kept serial gives the same conditions as before; the cases that must stay unmet
# stay unmet; and four planted breakages each red a case (a check that cannot fail is not written).
import contextlib  # noqa: E402
import inspect  # noqa: E402

M58_EVID = os.path.join(ROOT, "planning", "evidence", "C9-MAINT-58-THE-STICK-STAGE-LINE-SDA-FOUND-IS-DIAGNOSED-FROM-A-KEPT-RED-SERIAL-AND-CURED")
M58_P3M1 = os.path.join(HERE, "test_c9_p3m1_the_box_presents_the_controller_and_the_disk.py")
M58_FOUND = "GCON: H3-WAIT /dev/sda found after 1400 ms"                  # the whole found line of the base serial S-stick-06.txt (its only cut is elsewhere, on a module-load line)
M58_KFOUND = "GCON: H3-WAIT /dev/input/event0 found after 1400 ms"        # the whole event0 found line of the unit's own kept S-kbd.txt
M58_K1 = "[    4.629620]  sda:"                                            # the kernel's two lines of the kept cut (S-stick-01.txt lines 451 and 452)
M58_K2 = "[    4.631620] sd 0:0:0:0: [sda] Attached SCSI disk"


def _m58_replace(text, old, new):
    if text.count(old) != 1:
        raise AssertionError("the kept serial does not hold exactly one %r" % old[:60])
    return text.replace(old, new, 1)


@contextlib.contextmanager
def _m58_swap(name, value):
    """this module's global `name` set to `value` for the block and put back after (the stage's functions read healed_lines at call time)."""
    g = globals()
    held = g[name]
    g[name] = value
    try:
        yield
    finally:
        g[name] = held


def _m58_old(fn, serial):
    """the pre-edit reading: the stage's function with healed_lines swapped for boot_lines for the call (kept here only for the comparison)."""
    with _m58_swap("healed_lines", boot_lines):
        return fn(serial)


def _m58_a(conds, cid="S-a"):
    return [(ok, why) for c, ok, why in conds if c == cid][0]


def _m58_planted(fn, old, new):
    """fn recompiled with the one fragment `old` replaced by `new` (the fragment must be present once, so a plant cannot be vacuous)."""
    src = inspect.getsource(fn)
    if src.count(old) != 1:
        raise AssertionError("plant fragment %r is not in %s exactly once" % (old, fn.__name__))
    ns = dict(globals())
    exec(compile(src.replace(old, new, 1), "<c9-maint-58-plant>", "exec"), ns)
    return ns[fn.__name__]


def _m58_stick_variants():
    """{name: serial}: the found line of the kept S-stick-06.txt whole, cut once, cut twice (the kept shape), cut inside the device word (the second kept shape) and the cases that stay unmet."""
    s = _read(os.path.join(M58_EVID, "S-stick-06.txt"))
    att = [ln for ln in s.split("\n") if ln.endswith("[sda] Attached SCSI disk")]
    if len(att) != 1:
        raise AssertionError("the base serial holds %d Attached lines, not 1" % len(att))
    no_att = _m58_replace(s, att[0] + "\n", "")                        # the Attached line moves INTO the cut of the next variants, as in the kept serials
    return {
        "whole": s,
        "cut once": _m58_replace(s, M58_FOUND, "GCON: H3-WAIT /dev/sda fo" + M58_K1 + "\nGCON: und after 1400 ms"),
        "cut twice": _m58_replace(no_att, M58_FOUND, "GCON: H3-WAIT /dev/sd" + M58_K1 + "\nGCON: a foun" + M58_K2 + "\nGCON: d after 1400 ms"),
        "cut inside the device word": _m58_replace(no_att, M58_FOUND, "GCON: H3-WAIT /de[    2.925670]  sda:\nGCON: " + M58_K2 + "\nGCON: v/sda found after 1400 ms"),
        "absent": _m58_replace(s, M58_FOUND + "\n", ""),
        "head with no continuation": _m58_replace(s, M58_FOUND, "GCON: H3-WAIT /dev/sda found aft" + M58_K1),
        "continuation with no head": _m58_replace(s, M58_FOUND, "GCON: v/sda found after 1400 ms"),
        "no figure": _m58_replace(s, M58_FOUND, "GCON: H3-WAIT /dev/sda found after  ms"),
        "another path": _m58_replace(s, M58_FOUND, "GCON: H3-WAIT /dev/sdb found after 1400 ms"),
    }


def _m58_kbd_variants():
    s = _read(os.path.join(EVID_DIR, "S-kbd.txt"))
    return {
        "whole": s,
        "cut once": _m58_replace(s, M58_KFOUND, "GCON: H3-WAIT /dev/input/ev[   16.500001] usb 1-1: a kernel line\nGCON: ent0 found after 1400 ms"),
        "absent": _m58_replace(s, M58_KFOUND + "\n", ""),
        "no figure": _m58_replace(s, M58_KFOUND, "GCON: H3-WAIT /dev/input/event0 found after  ms"),
    }


def _m58_head_case_ok(serial, mender):
    """the head-with-no-continuation case under a mender: S-a stays unmet AND the whole init line that follows the head is still a line of its own."""
    nxt = serial.split("\n")[[ln.startswith("GCON: H3-WAIT /dev/sda found aft") for ln in serial.split("\n")].index(True) + 1]
    with _m58_swap("healed_lines", mender):
        met = _m58_a(stick_conditions(serial))[0]
        own = nxt in [ln for _, ln in mender(serial)]
    return (not met) and own and nxt.startswith("GCON: H3-")


class TestC9Maint58TheMendedFoundLine(unittest.TestCase):
    def test_the_two_kept_red_serials_read_met_mended_and_unmet_old(self):
        for name in ("S-stick-01.txt", "S-stick-09.txt"):
            s = _read(os.path.join(M58_EVID, name))
            ok_new, why_new = _m58_a(stick_conditions(s))
            ok_old, why_old = _m58_a(_m58_old(stick_conditions, s))
            self.assertTrue(ok_new, "%s: %s" % (name, why_new))
            self.assertFalse(ok_old, "%s: %s" % (name, why_old))
            self.assertIn("sda found :451,", why_new)                                   # the mended line carries the head's line number (the kept cut begins at file line 451)
            self.assertIn("sda found :0,", why_old)
            self.assertTrue(all(ok for _, ok, _ in stick_conditions(s)), name)          # S-b and S-c were never the red

    def test_every_filed_serial_gives_the_same_conditions_as_before_and_the_nine_differ_only_on_the_two_reds(self):
        nine = ["S-stick-%02d.txt" % k for k in range(1, 10)]
        for name in nine:
            s = _read(os.path.join(M58_EVID, name))
            old, new = dict((c, ok) for c, ok, _ in _m58_old(stick_conditions, s)), dict((c, ok) for c, ok, _ in stick_conditions(s))
            self.assertTrue(new["S-a"], name)
            self.assertEqual(old["S-a"], name not in ("S-stick-01.txt", "S-stick-09.txt"), name)      # unmet exactly on the two kept reds
            self.assertEqual((old["S-b"], old["S-c"]), (new["S-b"], new["S-c"]), name)
        filed = sorted(n for n in os.listdir(EVID_DIR) if n.startswith("S-") and n.endswith(".txt"))
        self.assertEqual(filed, ["S-kbd-control.txt", "S-kbd.txt", "S-stick-control.txt", "S-stick.txt"])
        for name in filed:
            fn = kbd_conditions if "kbd" in name else stick_conditions
            s = _read(os.path.join(EVID_DIR, name))
            self.assertEqual(dict((c, ok) for c, ok, _ in _m58_old(fn, s)), dict((c, ok) for c, ok, _ in fn(s)), name)
        for held, fn in ((HELD_Q5, kbd_conditions), (HELD_Q6, stick_conditions)):
            s = _read(held)
            self.assertEqual(dict((c, ok) for c, ok, _ in _m58_old(fn, s)), dict((c, ok) for c, ok, _ in fn(s)), held)

    def test_the_found_line_whole_cut_once_cut_twice_and_cut_inside_the_device_word_reads_met(self):
        v = _m58_stick_variants()
        for name in ("whole", "cut once", "cut twice", "cut inside the device word"):
            ok, why = _m58_a(stick_conditions(v[name]))
            self.assertTrue(ok, "%s: %s" % (name, why))
            head = first_after(boot_lines(v[name]), r"H3-WAIT /de")
            self.assertGreater(head, 0, name)
            self.assertIn("sda found :%d," % head, why, name)                            # the line number is the head's
            self.assertIn(M58_FOUND, [ln for n, ln in healed_lines(v[name]) if n == head], name)   # the mended line IS the guest's whole line, byte for byte
        self.assertFalse(_m58_a(_m58_old(stick_conditions, v["cut once"]))[0])         # the control: the old reading misses the same two cuts
        self.assertFalse(_m58_a(_m58_old(stick_conditions, v["cut twice"]))[0])

    def test_the_found_line_absent_reads_unmet(self):
        self.assertFalse(_m58_a(stick_conditions(_m58_stick_variants()["absent"]))[0])

    def test_a_head_with_no_continuation_reads_unmet_and_the_next_whole_line_stays_its_own(self):
        v = _m58_stick_variants()["head with no continuation"]
        self.assertTrue(_m58_head_case_ok(v, healed_lines))
        self.assertFalse(_m58_a(stick_conditions(v))[0])

    def test_a_continuation_with_no_head_reads_unmet(self):
        ok, why = _m58_a(stick_conditions(_m58_stick_variants()["continuation with no head"]))
        self.assertFalse(ok, why)
        self.assertIn("sda found :0,", why)

    def test_the_found_line_with_no_figure_reads_unmet(self):
        self.assertFalse(_m58_a(stick_conditions(_m58_stick_variants()["no figure"]))[0])

    def test_the_found_line_for_another_path_reads_unmet(self):
        self.assertFalse(_m58_a(stick_conditions(_m58_stick_variants()["another path"]))[0])

    def test_the_kernels_attached_line_survives_the_mend_as_a_line_of_its_own(self):
        v = _m58_stick_variants()
        for name in ("cut twice", "cut inside the device word"):
            own = [(n, ln) for n, ln in healed_lines(v[name]) if ln == "GCON: " + M58_K2]
            self.assertEqual(len(own), 1, name)
            self.assertGreater(first_after(healed_lines(v[name]), r"\[sda\] Attached SCSI disk"), 0, name)
            self.assertTrue(_m58_a(stick_conditions(v[name]))[0], name)                # and l_sda still reads it: S-a is met with the Attached line only inside the cut

    def test_the_keyboards_event0_found_line_cut_reads_met_and_the_unmet_cases_stay_unmet(self):
        v = _m58_kbd_variants()
        self.assertTrue(_m58_a(kbd_conditions(v["whole"]), "K-a")[0])
        ok, why = _m58_a(kbd_conditions(v["cut once"]), "K-a")
        self.assertTrue(ok, why)
        self.assertFalse(_m58_a(_m58_old(kbd_conditions, v["cut once"]), "K-a")[0])    # the control: the old reading misses the cut
        self.assertFalse(_m58_a(kbd_conditions(v["absent"]), "K-a")[0])
        self.assertFalse(_m58_a(kbd_conditions(v["no figure"]), "K-a")[0])


class TestC9Maint58ThePlants(unittest.TestCase):
    """Each plant breaks one thing and one case reds beside the green control (the real code passes the same predicate)."""

    def test_plant_1_the_mend_removed_reds_the_cut_once_and_cut_twice_cases(self):
        v = _m58_stick_variants()
        for name in ("cut once", "cut twice"):
            self.assertTrue(_m58_a(stick_conditions(v[name]))[0], name)                # control
            with _m58_swap("healed_lines", boot_lines):                                    # the plant: the old reading
                self.assertFalse(_m58_a(stick_conditions(v[name]))[0], name)

    def test_plant_2_a_mender_that_joins_any_following_line_reds_the_head_with_no_continuation_case(self):
        v = _m58_stick_variants()["head with no continuation"]
        joins_any = _m58_planted(healed_lines, 'elif pending and not body.startswith(("H3-", "INIT-LINE")):', "elif pending:")
        self.assertTrue(_m58_head_case_ok(v, healed_lines))                            # control
        self.assertFalse(_m58_head_case_ok(v, joins_any))                              # the swallowed init line is the red; S-a alone stays unmet under this plant (no whole init line can complete the figure)

    def test_plant_3_a_mender_that_drops_the_kernel_text_after_the_stamp_reds_the_attached_line_case(self):
        v = _m58_stick_variants()["cut twice"]
        drops = _m58_planted(healed_lines, 'out.append((n, "GCON: " + body[m.start():]))', "pass")
        own = lambda mender: len([1 for _, ln in mender(v) if ln == "GCON: " + M58_K2])
        self.assertEqual(own(healed_lines), 1)                                         # control
        self.assertEqual(own(drops), 0)

    def test_plant_4_the_figure_not_required_in_the_found_regex_reds_the_no_figure_case(self):
        v = _m58_stick_variants()
        figureless = _m58_planted(stick_conditions, 'r"/dev/sda found after \\d+ ms"', 'r"/dev/sda found after"')
        self.assertTrue(_m58_a(figureless(v["whole"]))[0])                             # control: the plant still reads a whole line
        self.assertFalse(_m58_a(stick_conditions(v["no figure"]))[0])
        self.assertTrue(_m58_a(figureless(v["no figure"]))[0])                         # the red: a found line with no figure passes without the figure in the regex


def _m58_mender_text(text):
    a = text.index("STAMP_RE = re.compile(")
    end = "\n    return out\n"
    b = text.index(end, text.index("def healed_lines(", a)) + len(end)
    return text[a:b]


def _m58_own_block(text):
    a = text.index("# ---- C9-MAINT-58 " + "BEGIN")
    return text[a:text.index("# ---- C9-MAINT-58 " + "END", a)]


class TestC9Maint58TheCopyIsTheSource(unittest.TestCase):
    """The second copy of the mender equals the first, as TEXT (the way the p3m1 module pins its fixture): a change to either reds the other until it is re-copied."""

    def test_the_copy_in_this_module_equals_the_p3m1_modules_mender_text(self):
        own = _m58_mender_text(_m58_own_block(_read(os.path.abspath(__file__))))
        src = _m58_mender_text(_read(M58_P3M1))
        self.assertIn("def healed_lines(serial):", src)
        self.assertGreater(len(src), 1500)                                              # not a vacuous empty-equals-empty
        self.assertEqual(own, src)

    def test_the_pin_can_fail_one_changed_character_of_the_source_reds_it(self):
        src = _m58_mender_text(_read(M58_P3M1))
        own = _m58_mender_text(_m58_own_block(_read(os.path.abspath(__file__))))
        altered = src.replace("pending = None", "pending = 0", 1)
        self.assertNotEqual(altered, src)
        self.assertNotEqual(own, altered)
# ---- C9-MAINT-58 TESTS END


# ═══════════════════════════ guest-gated: the boots (one boot per class, so each can be run alone under both locks) ═══════════════════════════
class TestA1TheModulesBuildDeterministically(unittest.TestCase):
    """A1: the two blobs built on the guest by the fixture's build.sh, each twice, byte-identical, each .ko's sha256 printed."""
    @classmethod
    def setUpClass(cls):
        _require_guest()

    def test_each_stage_builds_twice_to_the_same_blob(self):
        for stage in ("kbd", "stick"):
            mod, out = build_module(stage, "a1-" + stage)
            sys.stderr.write("\nP3L-A1 %s\n%s\n" % (stage, out))
            self.assertRegex(out, r"INIT-ELF sha256 9c5b6bc8103287297610080f9da62cd061defde53bdf21e0aad645d5f6d332ac")
            self.assertEqual(len(re.findall(r"^KO ", out, re.M)), 5 if stage == "kbd" else 3)


class _StageBoot(unittest.TestCase):
    TAG = STAGE = DEVICE = None
    boot = None

    @classmethod
    def setUpClass(cls):
        _require_guest()
        cls.boot = boot_stage(cls.TAG, cls.STAGE, cls.DEVICE, ceiling(cls.STAGE))


class TestA2KeyboardStage(_StageBoot):
    TAG, STAGE, DEVICE = "kbd", "kbd", "kbd"

    def test_the_conditions_of_f2(self):
        conds = kbd_conditions(self.boot["serial"])
        _print_conditions("KEYBOARD", conds, self.boot)
        self.assertLess(self.boot["elapsed"], self.boot["wait_s"])      # K-d
        for cid, ok, why in conds:
            self.assertTrue(ok, "%s NOT MET: %s" % (cid, why))


class TestA2StickStage(_StageBoot):
    TAG, STAGE, DEVICE = "stick", "stick", "stick"

    def test_the_conditions_of_f2(self):
        conds = stick_conditions(self.boot["serial"])
        _print_conditions("STICK", conds, self.boot)
        self.assertLess(self.boot["elapsed"], self.boot["wait_s"])      # S-d
        for cid, ok, why in conds:
            self.assertTrue(ok, "%s NOT MET: %s" % (cid, why))


class TestA3KeyboardControl(_StageBoot):
    TAG, STAGE, DEVICE = "kbd-control", "kbd", "kbd-absent"

    def test_the_absent_keyboard_reds_k_a(self):
        conds = kbd_conditions(self.boot["serial"])
        _print_conditions("KEYBOARD-CONTROL", conds, self.boot)
        self.assertFalse(dict((c, ok) for c, ok, _ in conds)["K-a"])
        self.assertRegex(self.boot["serial"], r"/dev/input/event0 NOT found within 8000 ms")


class TestA3StickControl(_StageBoot):
    TAG, STAGE, DEVICE = "stick-control", "stick", "stick-absent"

    def test_the_absent_stick_reds_s_a(self):
        conds = stick_conditions(self.boot["serial"])
        _print_conditions("STICK-CONTROL", conds, self.boot)
        self.assertFalse(dict((c, ok) for c, ok, _ in conds)["S-a"])
        self.assertRegex(self.boot["serial"], r"/dev/sda NOT found within 8000 ms")


if __name__ == "__main__":
    unittest.main()
