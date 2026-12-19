# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: test · OS-architecture vocabulary as in the seL4/Xen/gVisor literature (a stick image, a module, a held serial line, a typed sitting, a record disk kept in memory,
# a store read back). NON-GOAL: no offensive capability. Built and booted in the lab guest's nested qemu only (never on real hardware, never a host kernel load); the host half reads text, runs the sender against a monitor socket of its own
# making and drives the compare over synthetic serials. Validated by reading, by running its module, and by the lab guest's one boot. Full declaration: SCOPE-STATEMENT.md.
"""AWIG-SW6-T3-THE-STICK-WRITES-A-TYPED-ACT-AND-READS-ITS-WRITE-BACK-FROM-THE-BODY-V2 (planning/exec/AWIG-SW6-T3-THE-STICK-WRITES-A-TYPED-ACT-AND-READS-ITS-WRITE-BACK-FROM-THE-BODY-V2.md; second text).

THE ONE CLAIM: on the stick the full kernel runs under the new constitution for an act the person types: the shell takes the act, the one decider decides it once, the one writer writes its rows, and the body stores the write in its
memory and gives it back. One lab boot shows it.

  HOST HALF   the sender's own text (the keys of the act, one key at a time, each paced by the character standing in the serial or by the pause of the road, an Enter at every 'more:' line, the word 'end'), run against a monitor
              socket and a serial file of the test's own making: it waits for the road, it pages, it stops at a lost key; the compare of the boot (the standing checks of S3B's boot, the stored line, the DISK line of the memory image,
              no refused line of the body, the body's lines before the handover against S3B's main boot), each check shown able to fail by a plant; the stick's carriage by its text (the image module, the store-folder file in the
              tree, the same constant in the command and in S3A's check).
  GUEST HALF  (guest-gated; window AWIGOS_SW6T3_CLASSES=boot): the stick by the one command with --shell --box over HEAD (S3B's own builder, imported), its tree read back, the image's hash taken in the guest and on the host,
              ONE boot with this module's own sender, the compare, and the five plain figures of the close written to the evidence folder (AWIGOS_SW6T3_EVID, with AWIGOS_S3B_KEEP=1).
No typed size and no typed hash of a made output stands in this file.
"""
import base64
import difflib
import hashlib
import os
import re
import shutil
import socket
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

import test_awigos_sh1_s3b_the_shell_as_the_bodys_one_program_on_the_stick as s3b      # noqa: E402  the stick's builder, its boot, its span checker: imported, never copied
import test_awigos_sh1_s3a_the_sticks_tree_of_the_shell_and_its_stamp as s3a            # noqa: E402  the tree's read-back and the tree's own check: imported, never copied

K27_WORDS = " · SPDX-License-Identifier: GPL-3.0-or-later · Copyright (C) Kelvin Chau · see LICENSE and LICENSING.md"      # AWIG-SH1-K27: the words at the end of a provenance line; a base compare takes them out of the NOW side, nothing else
MAKE_STICK = os.path.join(ROOT, "tools", "probe", "make-stick.sh")
MKPROBE = os.path.join(ROOT, "tools", "probe", "mkprobe.sh")
MKRECDISK = os.path.join(ROOT, "tools", "probe", "mkrecdisk.py")
ACT = "CREATE-OP TRY-ME TRY-ME"
END_WORD = "end"
EVID_NAME = "AWIG-SW6-T3-THE-STICK-WRITES-A-TYPED-ACT-AND-READS-ITS-WRITE-BACK-FROM-THE-BODY-V2"
T1_SITTING = os.path.join(ROOT, "planning", "evidence", "AWIG-SW6-T1-THE-ONE-WRITER-IN-THE-PACKAGE-OF-THE-ONE-DECIDER-V2", "A2-host-sitting-store.txt")


def _read(path):
    with open(path, encoding="utf-8") as f:
        return f.read()


# ═══════════════════ THE SENDER (a text of its own, set as S3B's SENDER_PY for this module's one boot) ═══════════════════
# The helpers are run on the host too (exec), so the key list the tests read is the key list the boot sends: one text, never typed twice.
SENDER_HELPERS = r'''import re, socket, sys, time
NAMES = {"-": "minus", " ": "spc"}


def keys_of(line):
    """the monitor's key names for a typed line: a capital is its letter with the shift held, the dash is minus, the space is spc, then Enter."""
    out = []
    for ch in line:
        if ch.isupper():
            out.append("shift-" + ch.lower())
        elif ch in NAMES:
            out.append(NAMES[ch])
        else:
            out.append(ch)
    out.append("ret")
    return out


def last_line(t):
    return t.split("\n")[-1]
'''

SENDER_MAIN = r'''
sock_path, ser, limit = sys.argv[1], sys.argv[2], float(sys.argv[3])
ACT = sys.argv[4] if len(sys.argv) > 4 else "CREATE-OP TRY-ME TRY-ME"
END = sys.argv[5] if len(sys.argv) > 5 else "end"
STALL = float(sys.argv[6]) if len(sys.argv) > 6 else 30.0
PAUSE = 2.2        # twice the worst time of one key the road measured (1.06 s): never shorter
SETTLE = 0.5       # after each key the monitor is read and the road is left this long before anything else is looked at
s = socket.socket(socket.AF_UNIX)
s.connect(sock_path)
time.sleep(0.3)
s.recv(4096)
s.settimeout(0.05)
t0 = time.time()
marks, sent, last_send, echoed = {}, [], [0.0], [False]


def mark(name):
    if name not in marks:
        marks[name] = round(time.time() - t0, 1)


def text():
    try:
        return open(ser, errors="replace").read().replace("\r", "")
    except Exception:
        return ""


def after_handover(t):
    i = t.find("FLOOR3C-HANDOVER:")
    if i < 0:
        return None
    j = t.find("\n", i)
    return t[j + 1:] if j >= 0 else ""


def press(k):
    s.send(("sendkey %s\n" % k).encode())
    last_send[0] = time.time()
    sent.append(k)
    time.sleep(SETTLE)
    try:
        s.recv(4096)
    except Exception:
        pass


def pace():
    gap = PAUSE - (time.time() - last_send[0])
    if gap > 0:
        time.sleep(gap)


def type_line(word):
    """one key at a time: the next key goes when the last one's character stands in the serial; where the serial has shown no typed character at all, after the pause; a character that does not come in STALL seconds is a stall (never a shorter pace)."""
    for i, k in enumerate(keys_of(word)):
        press(k)
        if i >= len(word):
            break
        want = "> " + word[:i + 1]
        while True:
            t = text()
            a = after_handover(t)
            if a is not None and last_line(a) == want:
                echoed[0] = True
                break
            waited = time.time() - last_send[0]
            if not echoed[0] and waited >= PAUSE:
                break
            if waited >= STALL:
                return "stalled at key %d (%s) after %.1f s" % (i, k, waited)
            if time.time() - t0 > limit:
                return "limit"
            time.sleep(0.05)
    return None


stage, err, paged, act_at = "prompt", None, 0, 0
while time.time() - t0 < limit and stage != "done" and err is None:
    a = after_handover(text())
    if a is not None:
        mark("handover")
        if [ln for ln in a.split("\n")[:-1] if ln.strip()]:
            mark("first_line")
        if re.search(r"^started in ", a, re.M):
            mark("started_in")
        more = len(re.findall(r"^  more: ", a, re.M))
        asked = len(re.findall(r"^Press Enter for the next lines", a, re.M))
        if more > paged and asked >= more:
            pace()
            press("ret")
            paged += 1
            continue
        if stage == "prompt" and more == paged and re.search(r"^started in ", a, re.M) and last_line(a) == "> ":
            mark("first_prompt")
            act_at = len(a)
            err = type_line(ACT)
            mark("act_sent")
            stage = "answer"
        elif stage == "answer" and more == paged and asked == more and a[act_at:].endswith("\n> ") and len(a) > act_at + 3:
            mark("answer_done")
            err = type_line(END)
            mark("end_sent")
            stage = "done"
    time.sleep(0.1)
print("KEYS-SENT paged=%d state=%s err=%s" % (paged, stage, err))
print("KEYS-LIST " + " ".join(sent))
print("TIMES " + " ".join("%s=%s" % kv for kv in sorted(marks.items())))
'''
SENDER_PY = SENDER_HELPERS + SENDER_MAIN

_NS = {}
exec(SENDER_HELPERS, _NS)       # the helpers on the host: the key list of the tests is the boot's own
keys_of = _NS["keys_of"]


# ═══════════════════ THE COMPARE (pure: each check is shown able to fail below) ═══════════════════
# THE BODY's LINES BEFORE THE HANDOVER, against S3B's main boot (mtr :11083, :11096, :11112, archi :11105 (2)). THE STORE's OWN NAMED LINES (:11112): the DISK line of the memory image, which T2 ADDS AFTER the unchanged 'DISK: ABSENT' line (the start
# stays on the carried segment; archi :11073 (a)): exactly ONE added line, named; and 'FLOOR3C-BESIDE: OK' where S3B's stick, with no disk, printed 'FLOOR3C-BESIDE: FAIL'; 'ACTS: PASS' is not among them (the start's disk branch stays off). EVERY OTHER LINE EQUAL, masked as S3B's compare masks (time, 64-hex), EXCEPT THE LINES WHOSE VALUE IS A MEASURE OR A PLACE
# BY NATURE, which are compared by their label: the plan's compare cannot hold them line for line, as two kept boots of S3B's own stick differ in exactly these (the clock, the entropy words, the served rows' answers, the box's tick
# measure, its frames' places) and the stick's composition moves the module lines (a module more, the tree's length, the pool's first count). Declared here once; the close names each.
VARIABLE_LABELS = ("PMM", "MODULE", "TREE-MODULE", "SEGMENT-MODULE", "CORE-MODULE", "TICKS", "WALLCLOCK", "ENTROPY-A", "ENTROPY-B", "SERVE-ROW", "BOX-FRAMES", "BOX-TSC")
DISK_IMAGE = re.compile(r"^DISK: MEMORY IMAGE \d+ sectors \(no device is read or written\)$")
DISK_NONE = re.compile(r"^DISK: ABSENT\b")
# THE NAMED ADDITIONS of the later parts (a line each, by its pattern, standing exactly once right after its place line; no typed figure): the store's DISK line after 'DISK: ABSENT' (SW6-T2); from SH1-K5 (archi :11286, :11295) the CPUID line
# for leaf 7 EBX TSC_ADJUST after the INVPCID line, and BOX-K5 after BOX-TSC, whose two rates (the added word and rate-khz) equal each other and BOX-TSC's measured khz (the rate is the body's own measure, so it is compared, never typed).
K5_LINE = re.compile(r"^BOX-K5: words added to the worker's start line \(the body's own clock rate\): added=\"tsc_early_khz=(\d+) tsc=reliable\" rate-khz=(\d+)$")
# SH1-K12 (archi :11372, :11373, :11387, :11394): the body's one start line about the computer's own keyboard, printed at the bring-up right after 'FLOOR3C-BESIDE' and before the box's lines: one of its three forms (the controller answers and its interface was turned on; none answers; the clock was not measured).
KBD_LINE = re.compile(r"^KBD: (the keyboard controller answers \(status 0x[0-9a-f]{2}; .*\): a key on the computer's own keyboard opens the shell's road|no keyboard controller answers \(its status port reads 0xFF\)|the body's clock was not measured: the computer's own keyboard is not read)$")
NAMED_ADDITIONS = (
    ("DISK memory image", DISK_IMAGE, DISK_NONE),
    ("BOX-SET leaf 7 EBX TSC_ADJUST", re.compile(r"^BOX-SET: class=CPUID kind=value space=cpuid range=0x0+7 what=leaf 7 EBX: TSC_ADJUST is not offered \(.*\)$"),
     re.compile(r"^BOX-SET: class=CPUID kind=value space=cpuid range=0x0+7 what=leaf 7 EBX: INVPCID SGX are not offered")),
    ("BOX-K5", K5_LINE, re.compile(r"^BOX-TSC: measured khz=\d+ ")),
    ("KBD start line (SH1-K12)", KBD_LINE, re.compile(r"^FLOOR3C-BESIDE: (OK|FAIL)$")),
)
BESIDE_FAIL, BESIDE_OK = "FLOOR3C-BESIDE: FAIL", "FLOOR3C-BESIDE: OK"
# SH1-K25 (archi :11527 (5)): THE NAMED CHANGES of the store, each a pair (the kept line, the new line) judged as the BESIDE_FAIL to BESIDE_OK pair is: the stick's body prints the two start labels without 'nested guest' (a real start has no hypervisor beneath it).
NAMED_CHANGES = (("Awig OS body: memory bring-up (nested guest, no Linux beneath)", "Awig OS body: memory bring-up (no Linux beneath)"),
                 ("CLOCK: interrupt bring-up (GDT/IDT/PIC/PIT), nested guest", "CLOCK: interrupt bring-up (GDT/IDT/PIC/PIT)"))
STORED = re.compile(r"^  stored:  \S+, 2 rows, read back equal$")
BODY_START = "Awig OS body: memory bring-up"
# THE BOX's PLACE FOLLOWS THE MODULES (archi :11198): the image is a module below the box, and the box takes the lowest aligned free run above it. In a BOX-LOAD line every other field (the ram, the kernel, the init size, the initrd's length, the
# command line) stays EQUAL; the four PLACES (base, gpa-base, the initrd's start, entry) each equal the base boot's plus ONE SAME shift, derived and never typed: a whole count of the box's alignment step (the stride of the box's 2 MiB leaves,
# read from src/awigos/body/vmx.c), no less than the image module's length (the sectors of the DISK line of the boot times the maker's sector size) and less than that length plus one step. A place shifted by another amount reds.
BOX_PLACES = re.compile(r"\b(base|gpa-base|entry)=0x([0-9a-f]+)|\binitrd=0x([0-9a-f]+)\+")
VMX_C = os.path.join(ROOT, "src", "awigos", "body", "vmx.c")


def box_step():
    """the box's alignment step: the stride of the loop that maps the box's run by 2 MiB leaves, read from the body's source."""
    m = re.search(r"o < L->size; o \+= (0x[0-9a-f]+)ull\)", _read(VMX_C))
    return int(m.group(1), 16) if m else None


def _places(ln):
    """-> (the line with its four places masked, the four places in line order)."""
    got = []

    def cut(m):
        got.append(int(m.group(2) or m.group(3), 16))
        return ("initrd=P+" if m.group(3) else m.group(1) + "=P")
    return BOX_PLACES.sub(cut, ln), got


def box_shift_problems(base_line, boot_line, image_len):
    """-> problems of one BOX-LOAD pair: the other fields equal, the four places each moved by one same derived shift."""
    mb, pb = _places(base_line)
    mt, pt = _places(boot_line)
    if mb != mt or len(pb) != 4 or len(pt) != 4:
        return ["BOX-LOAD differs in a field that is no place: base %r, boot %r" % (base_line[:160], boot_line[:160])]
    shifts = [b - a for a, b in zip(pb, pt)]
    step = box_step()
    if step is None or image_len is None:
        return ["the step of the box's alignment or the image's length cannot be read"]
    probs = []
    if len(set(shifts)) != 1:
        probs.append("the box's four places did not move by one same shift: %r" % [hex(x) for x in shifts])
    elif shifts[0] % step or not (image_len <= shifts[0] < image_len + step):
        probs.append("the box's shift %s is not a whole count of the step %s between the image's length %s and that plus one step" % (hex(shifts[0]), hex(step), hex(image_len)))
    return probs


def image_length(lines):
    """the image module's length: the sectors of the boot's DISK line of the memory image times the maker's sector size."""
    for ln in lines:
        m = re.match(r"^DISK: MEMORY IMAGE (\d+) sectors", ln)
        if m:
            return int(m.group(1)) * s3a.mkdisk.SECTOR
    return None


def host_text_lines(text):
    """T1's kept host sitting without its '# ' lines (its header and its list of store files): the text S3B's span checker reads."""
    return "\n".join(ln for ln in text.replace("\r", "").split("\n") if not ln.startswith("# "))


def label_of(ln):
    m = re.match(r"[A-Za-z0-9][A-Za-z0-9-]*", ln)
    return m.group(0) if m else ""


def body_lines(serial):
    """the body's lines from its first line to the one before FLOOR3C-HANDOVER, masked (time, 64-hex), or None."""
    lines = serial.replace("\r", "").split("\n")
    a = [i for i, ln in enumerate(lines) if ln.startswith(BODY_START)]
    h = [i for i, ln in enumerate(lines) if ln.startswith("FLOOR3C-HANDOVER:")]
    if len(a) < 1 or len(h) != 1 or a[0] > h[0]:
        return None
    return [s3b._mask(ln) for ln in lines[a[0]:h[0]]]


def b1_all(serial):
    return body_lines(serial) or []


def base_compare(serial, base):
    """-> (problems, named, variable): the body's lines before the handover against S3B's main boot's. named: the store's own lines, as (base line, boot line); variable: the label-compared lines, as (base line, boot line)."""
    probs, named, variable = [], [], []
    b0, b1 = body_lines(base), body_lines(serial)
    if b0 is None or b1 is None:
        return ["no single body block before FLOOR3C-HANDOVER in the %s" % ("base serial" if b0 is None else "boot serial")], named, variable
    ilen = image_length(b1)
    for name, found, after in NAMED_ADDITIONS:
        at = [i for i, ln in enumerate(b1) if found.match(ln)]
        if len(at) == 1 and at[0] > 0 and after.match(b1[at[0] - 1]):
            named.append((None, b1[at[0]]))        # a line a later part adds, named: it stands exactly once, right after its own place line
            del b1[at[0]]
        else:
            probs.append("the added line %s does not stand exactly once, right after its place line: %r" % (name, [ln[:90] for i, ln in enumerate(b1) if found.match(ln)]))
    tsc, k5 = [re.match(r"^BOX-TSC: measured khz=(\d+) ", ln) for ln in b1], [m for m in (K5_LINE.match(ln) for ln in b1_all(serial)) if m]
    if k5 and (len(k5) != 1 or k5[0].group(1) != k5[0].group(2) or [m.group(1) for m in tsc if m] != [k5[0].group(1)]):
        probs.append("the rate of BOX-K5 is not the same in its two places and BOX-TSC's measured khz: %r, BOX-TSC %r" % (k5[0].groups() if k5 else None, [m.group(1) for m in tsc if m]))
    if len(b0) != len(b1):
        d = [x for x in difflib.unified_diff(b0, b1, "base", "boot", lineterm="", n=0)][:12]
        return probs + ["the body's lines before the handover are %d in the base and %d in the boot, the named added lines aside: %r" % (len(b0), len(b1), d)], named, variable
    for x, y in zip(b0, b1):
        if x == y:
            continue
        if x.startswith("BOX-LOAD:") and y.startswith("BOX-LOAD:"):
            probs += box_shift_problems(x, y, ilen)
            continue
        if (x == BESIDE_FAIL and y == BESIDE_OK) or (x, y) in NAMED_CHANGES:
            named.append((x, y))
        elif label_of(x) == label_of(y) and label_of(x) in VARIABLE_LABELS:
            variable.append((x, y))
        else:
            probs.append("a body line differs from S3B's main boot and is no named line of the store: base %r, boot %r" % (x[:120], y[:120]))
    s0, s1 = base.replace("\r", ""), serial.replace("\r", "")
    if s1.count("GRUB-LOADED-MODULE") != s0.count("GRUB-LOADED-MODULE") + 1:
        probs.append("the image is not carried as ONE more module: GRUB-LOADED-MODULE stands %d times in the base and %d in the boot" % (s0.count("GRUB-LOADED-MODULE"), s1.count("GRUB-LOADED-MODULE")))
    c0, c1 = re.search(r"^MODULE: count=0x([0-9a-f]+)", s0, re.M), re.search(r"^MODULE: count=0x([0-9a-f]+)", s1, re.M)
    if not (c0 and c1 and int(c1.group(1), 16) == int(c0.group(1), 16) + 1):
        probs.append("the body's module count is not the base's and one more")
    return probs, named, variable


def stored_problems(serial):
    """the span holds ONE 'stored: <file>, 2 rows, read back equal' line and no 'stored:  refused' line."""
    span = s3b.span_of(serial)
    if span is None:
        return ["no span"]
    probs = []
    ok = [ln for ln in span if STORED.match(ln)]
    if len(ok) != 1:
        probs.append("the span holds %d 'stored: ..., 2 rows, read back equal' lines, not one" % len(ok))
    if [ln for ln in span if ln.startswith("  stored:  refused")]:
        probs.append("the store refused the write: %r" % [ln for ln in span if ln.startswith("  stored:  refused")][0])
    return probs


def body_problems(serial):
    """THIS PART's OWN CHECK over the body's lines outside the span: the 'DISK: ABSENT' line stands as it was and the DISK line of the memory image stands once after it and before the handover, and they are the only DISK lines, 'FLOOR3C-BESIDE: OK' stands, and no 'BODYFS: REFUSED' line stands anywhere."""
    lines = serial.replace("\r", "").split("\n")
    probs = []
    disk = [(i, ln) for i, ln in enumerate(lines) if ln.startswith("DISK:")]
    h = [i for i, ln in enumerate(lines) if ln.startswith("FLOOR3C-HANDOVER:")]
    if len(disk) != 2 or not DISK_NONE.match(disk[0][1]) or not DISK_IMAGE.match(disk[1][1]):
        probs.append("the DISK lines are %r, not the unchanged 'DISK: ABSENT' line and then the one line of the memory image" % [d[1][:80] for d in disk])
    elif h and disk[1][0] > h[0]:
        probs.append("the DISK line stands after the handover")
    if BESIDE_OK not in lines:
        probs.append("no 'FLOOR3C-BESIDE: OK' line")
    if [ln for ln in lines if "BODYFS: REFUSED" in ln]:
        probs.append("a 'BODYFS: REFUSED' line stands in the serial: %r" % [ln for ln in lines if "BODYFS: REFUSED" in ln][0][:100])
    return probs


def boot_problems(serial, host_text, base_serial, sha, ended="marker"):
    """THE ONE ACCEPTANCE's verdict: S3B's standing checks over the span against T1's host sitting with a store (the digest lines, the box before the program, the span line for line, the count line, the leave), the stored line, the
    body's own lines, the body's lines before the handover against S3B's main boot, and the boot's end by its own marker."""
    probs = list(s3b.boot_problems(serial, host_text_lines(host_text), sha))
    probs += stored_problems(serial)
    probs += body_problems(serial)
    probs += base_compare(serial, base_serial)[0]
    if ended != "marker":
        probs.append("the boot ended by its %s, not by its own marker: NO RESULT" % ended)
    return probs


def fail_lines(serial):
    """every line of the serial that says FAIL, each by its text (the close's item 2)."""
    return [ln for ln in serial.replace("\r", "").split("\n") if "FAIL" in ln]


def screen_lines(serial):
    """-> (the lines the screen gives for the act, the lines for the word 'end'): from each typed line's echo to the next prompt's echo, taken out of the span."""
    span = s3b.span_of(serial) or []
    at = [i for i, ln in enumerate(span) if ln == "> " + ACT]
    en = [i for i, ln in enumerate(span) if ln == "> " + END_WORD]
    act = span[at[0]:en[0]] if at and en else []
    end = span[en[0]:] if en else []
    return act, end


def times_of(sent):
    """the sender's host times, in seconds from its own start, as {name: seconds}."""
    m = re.search(r"^TIMES (.*)$", sent or "", re.M)
    out = {}
    if m:
        for kv in m.group(1).split():
            k, _, v = kv.partition("=")
            out[k] = float(v)
    return out


# ═══════════════════ HOST HALF ═══════════════════
class FakeRoad(object):
    """a monitor socket and a serial file of the test's own making: the shell's lines are written into the serial by the fake as the keys come, as the shell writes them (the echo of a typed character, the page after an Enter)."""

    INTRO = "BOX-START: x\nFLOOR3C-HANDOVER: entry=0x1 ld_base=0x2\nThis is the part.\nTry: CREATE-OP TRY-ME TRY-ME\n  more:     3\nPress Enter for the next lines, or q to end this answer.\n"
    NAMES = {"minus": "-", "spc": " "}

    def __init__(self, tmp, act, end, echo=True, drop=None):
        self.ser = os.path.join(tmp, "serial.txt")
        self.sock = os.path.join(tmp, "mon.sock")
        self.act, self.end, self.echo, self.drop = act, end, echo, drop
        self.state, self.typed, self.events, self.count = "first_more", "", [], 0
        self.write(self.INTRO)
        self.srv = socket.socket(socket.AF_UNIX)
        self.srv.bind(self.sock)
        self.srv.listen(1)
        self.th = threading.Thread(target=self.serve, daemon=True)
        self.th.start()

    def write(self, s):
        with open(self.ser, "a") as f:
            f.write(s.replace("\n", "\r\n"))

    def current(self):
        with open(self.ser) as f:
            t = f.read().replace("\r", "")
        return t.split("\n")[-1]

    def last_text_line(self):
        with open(self.ser) as f:
            t = f.read().replace("\r", "")
        return [ln for ln in t.split("\n") if ln][-1]

    def serve(self):
        c, _a = self.srv.accept()
        c.send(b"QEMU monitor\n(qemu) ")
        buf = b""
        while True:
            try:
                d = c.recv(4096)
            except OSError:
                return
            if not d:
                return
            buf += d
            while b"\n" in buf:
                ln, buf = buf.split(b"\n", 1)
                w = ln.decode().split()
                if len(w) == 2 and w[0] == "sendkey":
                    self.key(w[1])
                c.send(b"(qemu) ")

    def key(self, k):
        self.events.append((time.time(), k, self.current(), self.typed, self.last_text_line()))
        self.count += 1
        if self.drop is not None and self.count == self.drop:
            return
        if k == "ret":
            if self.state == "first_more":
                self.write("Type end to end the sitting.\nstarted in 1.0 s\n> ")
                self.state = "prompt"
            elif self.state == "prompt" and self.typed == self.act:
                self.write("\nALLOWED\n  wrote:   2 rows\n  more:     2\nPress Enter for the next lines, or q to end this answer.\n")
                self.state, self.typed = "page_a", ""
            elif self.state == "page_a":
                self.write("  line 1\n  more:     1\nPress Enter for the next lines, or q to end this answer.\n")
                self.state = "page_b"
            elif self.state == "page_b":
                self.write("  stored:  w1-2.rows, 2 rows, read back equal\nNo act of this cut ends an operation.\n> ")
                self.state, self.typed = "after", ""
            elif self.state == "after" and self.typed == self.end:
                self.write("\nThe rows of this sitting end now.\nSITTING-HELD: lines=0x00000001 bytes=0x00000001\n")
                self.state = "ended"
            return
        ch = self.NAMES.get(k, k[len("shift-"):].upper() if k.startswith("shift-") else k)
        self.typed += ch
        if self.echo:
            self.write(ch)


def run_sender(road, act, end, limit=60, stall=None, tmp=None):
    args = [sys.executable, "-c", SENDER_PY, road.sock, road.ser, str(limit), act, end]
    if stall is not None:
        args.append(str(stall))
    r = subprocess.run(args, capture_output=True, timeout=limit + 30)
    return r.stdout.decode(), r.stderr.decode()


class TestTheKeysOfTheSender(unittest.TestCase):
    def test_a_capital_is_its_letter_with_the_shift_held_the_dash_is_minus_the_space_is_spc_and_the_line_ends_with_ret(self):
        self.assertEqual(keys_of("Ab-c d"), ["shift-a", "b", "minus", "c", "spc", "d", "ret"])
        self.assertEqual(keys_of(END_WORD), ["e", "n", "d", "ret"])
        k = keys_of(ACT)
        self.assertEqual(k[:7], ["shift-c", "shift-r", "shift-e", "shift-a", "shift-t", "shift-e", "minus"])
        self.assertEqual(k[-1], "ret")
        self.assertEqual(k.count("spc"), 2)
        self.assertEqual(k.count("minus"), 3)

    def test_the_pace_is_the_roads_never_shorter_than_twice_its_worst_key(self):
        self.assertIn("PAUSE = 2.2", SENDER_PY)
        self.assertNotIn("PAUSE = 1", SENDER_PY)
        self.assertNotIn("PAUSE = 0", SENDER_PY)

    def test_the_sender_is_s3b_s_sender_slot_and_the_module_sets_it_back(self):
        text = _read(os.path.abspath(__file__))
        self.assertIn("s3b.SENDER_PY = SENDER_PY", text)
        self.assertIn("s3b.SENDER_PY = saved", text)


class TestTheSenderAgainstTheRoad(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="sw6t3-road-")

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def test_the_whole_act_one_key_at_a_time_each_after_the_last_one_s_character_stood_and_an_enter_at_every_more_line(self):
        road = FakeRoad(self.tmp, ACT, END_WORD)
        out, err = run_sender(road, ACT, END_WORD)
        self.assertIn("state=done err=None", out, out + err)
        self.assertIn("paged=3", out)
        sent = re.search(r"^KEYS-LIST (.*)$", out, re.M).group(1).split()
        self.assertEqual(sent, ["ret"] + keys_of(ACT) + ["ret", "ret"] + keys_of(END_WORD), "one Enter for the first screen's more line, the act's keys, one Enter at each of the act's two more lines, then the word end")
        # the pace: at the arrival of every typed character after the first of a line, the serial's last line already held the characters before it
        typed = [e for e in road.events if e[1] != "ret"]
        checked = 0
        for _t, k, last, before, _lt in typed:
            if before:
                self.assertEqual(last, "> " + before, "key %s was sent before the last character stood" % k)
                checked += 1
        self.assertTrue(checked)
        # the Enters at a more line stand after its paging text
        rets = [e for e in road.events if e[1] == "ret"]
        self.assertTrue(rets[0][4].startswith("Press Enter for the next lines"), rets[0][4])
        self.assertEqual(road.state, "ended")

    def test_the_times_of_the_run_are_printed_for_the_close(self):
        road = FakeRoad(self.tmp, "Ab-c d", "e")
        out, err = run_sender(road, "Ab-c d", "e")
        t = times_of(out)
        for name in ("handover", "first_line", "started_in", "first_prompt", "act_sent", "answer_done", "end_sent"):
            self.assertIn(name, t, out)
        self.assertLessEqual(t["handover"], t["first_prompt"])
        self.assertLessEqual(t["first_prompt"], t["end_sent"])

    def test_where_the_serial_shows_no_typed_character_the_keys_go_by_the_pause_and_no_closer(self):
        road = FakeRoad(self.tmp, "a", "e", echo=False)
        out, err = run_sender(road, "a", "e", limit=90)
        self.assertIn("state=done err=None", out, out + err)
        gaps = [(a[1], b[1], b[0] - a[0]) for a, b in zip(road.events, road.events[1:]) if b[1] == "ret"]
        self.assertTrue(gaps)
        for first, second, gp in gaps:      # an Enter never follows a key closer than the pause where no character stood in the serial
            self.assertGreaterEqual(gp, 2.1, (first, second, gp))
        self.assertEqual(road.state, "ended")

    def test_a_lost_key_is_a_stall_and_the_pace_is_not_shortened_to_get_past_it(self):
        road = FakeRoad(self.tmp, "Ab-c d", "e", drop=4)        # the 1st event is the first Enter; the 4th is the third character
        out, err = run_sender(road, "Ab-c d", "e", limit=60, stall=3)
        self.assertIn("stalled at key", out, out + err)
        self.assertNotIn("state=done", out)
        self.assertNotEqual(road.state, "ended")


# ═══════════════════ THE COMPARE, OVER SYNTHETIC SERIALS ═══════════════════
BASE_BODY = ["Awig OS body: memory bring-up (no Linux beneath)", "MULTIBOOT: OK", "PMM: init, free frames=0x00022b76", "MODULE: count=0x00000005 phys=0x0000000001780000 len=0x00000000034f6355",
             "TREE-MODULE: len=0x00000000006e2000 sha256=" + "a" * 64, "SEGMENT-MODULE: len=0x00000000000611fc sha256=" + "c" * 64, "CORE-MODULE: phys=0x00000000003c2000 len=0x0000000000034044",
             "SEGMENT-DIGEST: provenance OK", "GUEST-DECLARED: standing sha256=" + "b" * 64 + " equal", "TICKS: 0x00000003", "WALLCLOCK: y=0x000007ea mo=0x0000000b d=0x00000016 h=0x00000012 mi=0x0000000b s=0x0000003b",
             "ENTROPY-A: 6f89a6ed93dee0d5f77ae3473666e739", "DISK: ABSENT (no block device; the record acts are skipped)", "SERVE-ACTS: PASS", "FLOOR3C-BESIDE: FAIL",
             "BOX-LOAD: ram=128MiB base=0x0000000006200000 gpa-base=0x0000000006200000 kernel=0x0000000000e53988 initrd=0x000000000e1da000+0x0000000000025030 entry=0x0000000006300000 cmdline=\"console=ttyS0\"",
             "BOX-SET: class=CPUID kind=value space=cpuid range=0x0000000000000007 what=leaf 7 EBX: INVPCID SGX are not offered (the box does not enable them)",
             "BOX-FRAMES: vmxon=0x000000000155a000/alloc", "BOX-TSC: measured khz=1991650 over host ticks=200", "BOX-START: linux guest entry, stop window 20 s"]
HOST = "\n".join(["# the host sitting of T1: a header line", "This is the part.", "Try: CREATE-OP TRY-ME TRY-ME", "  more:     3", "Press Enter for the next lines, or q to end this answer.", "> " + ACT, "ALLOWED",
                  "  wrote:   2 rows at lines 63083 to 63084", "  stored:  w63083-63084.rows, 2 rows, read back equal", "> end", "The rows of this sitting end now.", "time: 1.202 s", "", "# STORE FOLDER FILES: w63083-63084.rows", ""])
SPAN = ["This is the part.", "Try: CREATE-OP TRY-ME TRY-ME", "  more:     3", "Press Enter for the next lines, or q to end this answer.", "started in 9.9 s", "> " + ACT, "ALLOWED",
        "  wrote:   2 rows at lines 63083 to 63084", "  stored:  w63083-63084.rows, 2 rows, read back equal", "> end", "The rows of this sitting end now.", "time: 7.7 s"]
SHA = "b" * 64


def serial_of(body, span, grub_modules, after=("FRAME-POOL-FREE-AT-EXIT: 0x00016ddf", "BOX-TURNS: turns=4")):
    head = ["GRUB-STARTED", "GRUB-LOADED-KERNEL"] + ["GRUB-LOADED-MODULE"] * grub_modules
    tail = ["FLOOR3C-HANDOVER: entry=0x1 ld_base=0x2"] + span + ["SITTING-HELD: lines=0x0000015a bytes=0x0000614f"] + list(after)
    return "\r\n".join(head + body + tail) + "\r\n"


KBD_EXAMPLE = "KBD: the keyboard controller answers (status 0x1c; its keyboard interface turned on): a key on the computer's own keyboard opens the shell's road"
K5_TSC_ADJUST = "BOX-SET: class=CPUID kind=value space=cpuid range=0x0000000000000007 what=leaf 7 EBX: TSC_ADJUST is not offered (the box offers no feature whose register it does not name)"
K5_WORDS = "BOX-K5: words added to the worker's start line (the body's own clock rate): added=\"tsc_early_khz=%d tsc=reliable\" rate-khz=%d"


def boot_body():
    """the body's lines of S3B's main boot turned into the lines of this stick's boot: the two named store lines, a module more."""
    out = []
    for ln in BASE_BODY:
        if ln.startswith("DISK: ABSENT"):
            out.append(ln)
            ln = "DISK: MEMORY IMAGE 132097 sectors (no device is read or written)"
        elif ln == BESIDE_FAIL:
            out.append(BESIDE_OK)
            ln = KBD_EXAMPLE
        elif ln.startswith("MODULE: count="):
            ln = ln.replace("count=0x00000005", "count=0x00000006")
        elif ln.startswith("TREE-MODULE"):
            ln = "TREE-MODULE: len=0x00000000006e9000 sha256=" + "d" * 64
        elif ln.startswith("TICKS"):
            ln = "TICKS: 0x00000002"
        elif ln.startswith("BOX-SET: class=CPUID") and "INVPCID" in ln:
            out.append(ln)
            ln = K5_TSC_ADJUST
        elif ln.startswith("BOX-TSC"):
            out.append(ln)
            ln = K5_WORDS % (1991650, 1991650)
        elif ln.startswith("BOX-LOAD"):
            ln = ln.replace("0x0000000006200000", "0x000000000a400000").replace("0x000000000e1da000", "0x00000000123da000").replace("0x0000000006300000", "0x000000000a500000")
        out.append(ln)
    return out


class TestTheCompareOfTheBoot(unittest.TestCase):
    BASE = serial_of(BASE_BODY, SPAN, 5)

    def boot(self, body=None, span=None, grub=6):
        return serial_of(body if body is not None else boot_body(), span if span is not None else SPAN, grub)

    def test_the_boot_of_the_stick_with_its_store_lines_and_its_variable_lines_is_green(self):
        self.assertEqual(boot_problems(self.boot(), HOST, self.BASE, SHA), [])
        probs, named, variable = base_compare(self.boot(), self.BASE)
        self.assertEqual(probs, [])
        self.assertEqual(len(named), 5)
        self.assertTrue(any(x is None and DISK_IMAGE.match(y) for x, y in named), "the one added DISK line, named")
        self.assertTrue(any(y == BESIDE_OK for _x, y in named))
        for x, _y in variable:
            self.assertIn(label_of(x), VARIABLE_LABELS)
        self.assertEqual(sum(1 for ln in body_lines(self.boot()) if ln.startswith("DISK:")), 2)

    def test_the_two_labels_of_sh1_k25_are_named_changes_a_base_with_the_old_ones_against_a_boot_with_the_new_ones_is_green_and_a_third_differing_line_reds(self):
        (x1, y1), (x2, y2) = NAMED_CHANGES

        def labelled(body, first, clock):
            out = [first] + list(body[1:])
            i = [k for k, ln in enumerate(out) if ln.startswith("TICKS")][0]
            return out[:i] + [clock] + out[i:]
        base = serial_of(labelled(BASE_BODY, x1, x2), SPAN, 5)
        new_body = labelled(boot_body(), y1, y2)
        probs, named, _v = base_compare(self.boot(body=new_body), base)
        self.assertEqual(probs, [])
        self.assertEqual(len(named), 7, "the five of the store and the two label pairs")
        self.assertIn((x1, y1), named)
        self.assertIn((x2, y2), named)
        self.assertNotEqual(base_compare(self.boot(body=[ln.replace("MULTIBOOT: OK", "MULTIBOOT: FAIL") for ln in new_body]), base)[0], [], "a third differing line is still a problem")
        self.assertNotEqual(base_compare(self.boot(body=[y1.replace("(no Linux", "(a Linux")] + new_body[1:]), base)[0], [], "a label changed to a line the store does not name is a problem")

    def test_PLANT_the_host_sitting_with_its_stored_line_taken_out_reds_the_compare_against_the_boots_serial(self):
        planted = "\n".join(ln for ln in HOST.split("\n") if "stored:" not in ln)
        self.assertNotEqual(planted, HOST)
        self.assertNotEqual(boot_problems(self.boot(), planted, self.BASE, SHA), [])
        self.assertEqual(boot_problems(self.boot(), HOST, self.BASE, SHA), [], "restored: green")

    def test_PLANT_a_serial_with_a_bodyfs_refused_line_reds_the_body_lines_check(self):
        body = boot_body()
        body.insert(-1, "BODYFS: REFUSED (write of a name)")
        planted = self.boot(body=body)
        self.assertNotEqual(body_problems(planted), [])
        self.assertTrue([p for p in boot_problems(planted, HOST, self.BASE, SHA) if "BODYFS: REFUSED" in p])
        self.assertEqual(body_problems(self.boot()), [], "restored: green")

    def test_a_refused_store_line_in_the_span_reds_the_stored_check(self):
        span = [ln if "stored:" not in ln else "  stored:  refused, EACCES" for ln in SPAN]
        self.assertNotEqual(stored_problems(self.boot(span=span)), [])
        self.assertEqual(stored_problems(self.boot()), [])

    def test_a_missing_disk_line_a_device_disk_line_and_a_disk_line_inside_the_span_each_red_the_body_check(self):
        gone = [ln for ln in boot_body() if not ln.startswith("DISK: MEMORY")]
        self.assertNotEqual(body_problems(self.boot(body=gone)), [])
        self.assertNotEqual(base_compare(self.boot(body=gone), self.BASE)[0], [], "no added DISK line: the compare names it and reds")
        dev = [ln if not ln.startswith("DISK: MEMORY") else "DISK: OK (ata 0x1f0, 100 sectors)" for ln in boot_body()]
        self.assertNotEqual(body_problems(self.boot(body=dev)), [])
        two = boot_body() + ["DISK: MEMORY IMAGE 132097 sectors (no device is read or written)"]
        self.assertNotEqual(body_problems(self.boot(body=two)), [])
        self.assertNotEqual(base_compare(self.boot(body=two), self.BASE)[0], [], "a second added DISK line reds the compare")
        moved = [ln for ln in boot_body() if not ln.startswith("DISK: MEMORY")]
        moved.insert(3, "DISK: MEMORY IMAGE 132097 sectors (no device is read or written)")
        self.assertNotEqual(base_compare(self.boot(body=moved), self.BASE)[0], [], "the added line stands right after the ABSENT line, nowhere else")

    def test_the_old_beside_line_is_no_store_line_and_a_beside_fail_reds(self):
        body = [ln if ln != BESIDE_OK else BESIDE_FAIL for ln in boot_body()]
        self.assertNotEqual(body_problems(self.boot(body=body)), [])
        self.assertNotEqual(boot_problems(self.boot(body=body), HOST, self.BASE, SHA), [])

    def test_a_body_line_that_differs_and_is_neither_named_nor_variable_reds_the_base_compare(self):
        body = [ln if not ln.startswith("MULTIBOOT") else "MULTIBOOT: FAIL" for ln in boot_body()]
        probs, _n, _v = base_compare(self.boot(body=body), self.BASE)
        self.assertTrue([p for p in probs if "MULTIBOOT" in p], probs)
        body = [ln if not ln.startswith("SEGMENT-DIGEST") else "SEGMENT-DIGEST: provenance NO" for ln in boot_body()]
        self.assertNotEqual(base_compare(self.boot(body=body), self.BASE)[0], [])

    def test_a_line_more_or_fewer_before_the_handover_and_a_module_count_that_is_not_one_more_red_the_base_compare(self):
        self.assertNotEqual(base_compare(self.boot(body=boot_body() + ["EXTRA: line"]), self.BASE)[0], [], "a second extra line of any kind reds: only the DISK line is named")
        self.assertNotEqual(base_compare(self.boot(grub=5), self.BASE)[0], [], "no module more in GRUB's lines")
        same = [ln.replace("count=0x00000006", "count=0x00000005") for ln in boot_body()]
        self.assertNotEqual(base_compare(self.boot(body=same), self.BASE)[0], [], "no module more in the body's count")

    def test_the_start_line_of_sh1_k12_is_a_named_addition_once_right_after_the_beside_line_in_each_of_its_forms_and_red_otherwise(self):
        body = boot_body()
        for form in (KBD_EXAMPLE, "KBD: no keyboard controller answers (its status port reads 0xFF)", "KBD: the body's clock was not measured: the computer's own keyboard is not read",
                     "KBD: the keyboard controller answers (status 0xff; its input buffer stayed full, so its keyboard interface was left as found): a key on the computer's own keyboard opens the shell's road"):
            self.assertEqual(base_compare(self.boot(body=[form if ln == KBD_EXAMPLE else ln for ln in body]), self.BASE)[0], [], form[:60])
        self.assertNotEqual(base_compare(self.boot(body=[ln for ln in body if ln != KBD_EXAMPLE]), self.BASE)[0], [], "no line reds")
        at = body.index(KBD_EXAMPLE)
        self.assertNotEqual(base_compare(self.boot(body=body[:at + 1] + [KBD_EXAMPLE] + body[at + 1:]), self.BASE)[0], [], "twice reds")
        moved = [ln for ln in body if ln != KBD_EXAMPLE]
        moved.insert(2, KBD_EXAMPLE)
        self.assertNotEqual(base_compare(self.boot(body=moved), self.BASE)[0], [], "away from its place reds")
        self.assertNotEqual(base_compare(self.boot(body=[ln.replace("answers", "answer") if ln == KBD_EXAMPLE else ln for ln in body]), self.BASE)[0], [], "another text reds")

    def test_the_two_lines_of_sh1_k5_are_named_additions_each_once_at_its_place_and_each_red_when_absent_doubled_misplaced_or_unequal(self):
        probs, named, _v = base_compare(self.boot(), self.BASE)
        self.assertEqual(probs, [])
        self.assertEqual(len(named), 5, "the DISK line, the TSC_ADJUST line, the BOX-K5 line, the BESIDE line and the KBD line")
        body = boot_body()
        for gone in (K5_TSC_ADJUST, K5_WORDS % (1991650, 1991650)):
            self.assertNotEqual(base_compare(self.boot(body=[ln for ln in body if ln != gone]), self.BASE)[0], [], "a serial without the line reds")
            at = body.index(gone)
            twice = body[:at + 1] + [gone] + body[at + 1:]
            self.assertNotEqual(base_compare(self.boot(body=twice), self.BASE)[0], [], "the line twice reds")
            moved = [ln for ln in body if ln != gone]
            moved.insert(2, gone)
            self.assertNotEqual(base_compare(self.boot(body=moved), self.BASE)[0], [], "the line away from its place reds")
        k5 = K5_WORDS % (1991650, 1991650)
        for bad in (K5_WORDS % (1991650, 1991651), K5_WORDS % (1991651, 1991651)):
            self.assertNotEqual(base_compare(self.boot(body=[bad if ln == k5 else ln for ln in body]), self.BASE)[0], [], "a rate that is not equal in its two places and BOX-TSC's reds")
        extra = body + ["BOX-K5: another added line"]
        self.assertNotEqual(base_compare(self.boot(body=extra), self.BASE)[0], [], "an unnamed extra line reds")

    def test_the_box_load_line_moves_by_its_places_only_and_any_other_field_reds(self):
        self.assertEqual(base_compare(self.boot(), self.BASE)[0], [])
        self.assertIsNotNone(box_step())
        for ln in boot_body():
            if ln.startswith("BOX-LOAD"):
                body = [x.replace("0x000000000a500000", "0x000000000a600000") if x == ln else x for x in boot_body()]
                self.assertNotEqual(base_compare(self.boot(body=body), self.BASE)[0], [], "one place shifted by another amount reds")
                body = [x.replace("0x000000000a500000", "0x0000000006300000") if x == ln else x for x in boot_body()]
                self.assertNotEqual(base_compare(self.boot(body=body), self.BASE)[0], [], "no shift reds: the box is above the image")
        body = [ln.replace("ram=128MiB", "ram=64MiB") if ln.startswith("BOX-LOAD") else ln for ln in boot_body()]
        self.assertNotEqual(base_compare(self.boot(body=body), self.BASE)[0], [])
        body = [ln.replace("console=ttyS0", "console=ttyS1") if ln.startswith("BOX-LOAD") else ln for ln in boot_body()]
        self.assertNotEqual(base_compare(self.boot(body=body), self.BASE)[0], [])

    def test_a_variable_label_hides_only_its_own_line_and_a_changed_label_reds(self):
        body = [ln if not ln.startswith("TICKS") else "TOCKS: 0x00000002" for ln in boot_body()]
        self.assertNotEqual(base_compare(self.boot(body=body), self.BASE)[0], [])

    def test_the_boot_that_ends_by_its_ceiling_is_no_result(self):
        self.assertTrue([p for p in boot_problems(self.boot(), HOST, self.BASE, SHA, ended="ceiling") if "NO RESULT" in p])

    def test_the_span_that_differs_from_the_host_sitting_by_a_line_that_is_not_a_time_line_reds(self):
        span = [ln if "ALLOWED" not in ln else "REFUSED" for ln in SPAN]
        self.assertNotEqual(boot_problems(self.boot(span=span), HOST, self.BASE, SHA), [])

    def test_the_close_figures_are_read_from_the_serial(self):
        s = self.boot()
        self.assertEqual(fail_lines(s), [])
        self.assertEqual(fail_lines(self.BASE), [BESIDE_FAIL])
        act, end = screen_lines(s)
        self.assertEqual(act[0], "> " + ACT)
        self.assertIn("  stored:  w63083-63084.rows, 2 rows, read back equal", act)
        self.assertEqual(end[0], "> end")
        t = times_of("KEYS-SENT paged=3 state=done err=None\nTIMES first_line=61.2 first_prompt=88.4 handover=61.0")
        self.assertEqual(sorted(t), ["first_line", "first_prompt", "handover"])
        self.assertGreater(t["first_prompt"], t["first_line"])


# ═══════════════════ THE CARRIAGE, BY TEXT ═══════════════════
def _without_blocks(text, singles, blocks):
    """the text with this part's lines cut out: a line that begins with one of `singles` goes alone; a block starts at a line that begins with one of `blocks` and ends at the first following line that is exactly `fi`."""
    out, skipping = [], False
    for ln in text.split("\n"):
        if skipping:
            if ln == "fi":
                skipping = False
            continue
        if ln.startswith(singles):
            continue
        if ln.startswith(blocks):
            skipping = True
            continue
        out.append(ln)
    return "\n".join(out)


def _base_of(rel):
    """the file as it stood before the first commit that holds the word of this part (git log -S), or as it stands at HEAD where none holds it yet."""
    first = subprocess.run(["git", "-C", ROOT, "log", "-Srecdisk", "--format=%H", "--reverse", "--", rel], capture_output=True).stdout.decode().split()
    ref = (first[0] + "^") if first else "HEAD"
    r = subprocess.run(["git", "-C", ROOT, "show", "%s:%s" % (ref, rel)], capture_output=True)
    return r.stdout.decode() if r.returncode == 0 else None


class TestTheStickCarriesTheImage(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.mk = _read(MKPROBE)
        cls.ms = _read(MAKE_STICK)

    def test_mkprobe_loads_the_image_as_the_module_recdisk_by_presence_and_after_the_other_modules_and_before_boot(self):
        self.assertIn('[ -f "$OUT/recdisk.img" ]', self.mk)
        self.assertIn("module (\\$root)/recdisk.img recdisk", self.mk)
        at = self.mk.index("module (\\$root)/recdisk.img recdisk")
        self.assertGreater(at, self.mk.index("box-worker.img box/box-worker.img standing"))
        self.assertLess(at, self.mk.index('GRUBCFG="$GRUBCFG\nboot"'))
        self.assertEqual(self.mk[at:].split("\n")[1], 'echo GRUB-LOADED-MODULE"', "its marker line, as the other modules have")
        self.assertIn('sudo cp "$OUT/recdisk.img" "$WORK/mnt/recdisk.img"', self.mk)
        self.assertIn('EXTRA_SZ=$(( EXTRA_SZ + $(stat -c%s "$OUT/recdisk.img") ))', self.mk, "its size joins the payload; the payload line is the one it was")

    def test_mkprobe_without_the_image_is_the_old_file_the_blocks_cut_out(self):
        base = _base_of("tools/probe/mkprobe.sh")
        if base is None:
            self.skipTest("SKIP NO-GIT: the start commit is not in this checkout")
        cut = _without_blocks(self.mk.replace(K27_WORDS, ""), ("# AWIG-SW6-T3", 'HAVE_RECDISK=""'), ('if [ -n "$HAVE_RECDISK" ]', 'if [ -f "$OUT/recdisk.img" ]'))
        self.assertEqual(cut, base, "every line this part adds to mkprobe.sh stands inside a block that runs only where recdisk.img is present")
        self.assertEqual(subprocess.run(["bash", "-n", MKPROBE], capture_output=True).returncode, 0)

    def test_make_stick_makes_the_image_under_the_shell_option_only_and_before_mkprobe(self):
        self.assertIn("tools/probe/mkrecdisk.py", self.ms)
        at = self.ms.index("tools/probe/mkrecdisk.py")
        before = self.ms[:at].split("\n")[-8:]
        self.assertTrue([ln for ln in before if 'if [ -n "$SHELLTREE" ]' in ln], "the image is made under the shell option only")
        self.assertLess(at, self.ms.index("mkprobe.sh' '$GD/out'"), "the image stands in the out folder before mkprobe.sh runs")
        self.assertIn("$GD/out/recdisk.img", self.ms)
        self.assertEqual(self.ms.count("mkrecdisk.py"), self.ms.count("tools/probe/mkrecdisk.py"), "one tool, named by its path")

    def test_the_store_folder_file_is_written_into_the_stick_s_tree_only_from_two_constants_of_the_command(self):
        self.assertEqual(self.ms.count("SHELL_STORE_PATH="), 1)
        self.assertEqual(self.ms.count("SHELL_STORE_FOLDER="), 1)
        path = re.search(r'^SHELL_STORE_PATH="([^"]+)"', self.ms, re.M).group(1)
        folder = re.search(r'^SHELL_STORE_FOLDER="([^"]+)"', self.ms, re.M).group(1)
        self.assertEqual(path, "experiment/shell/store-folder.txt", "the file the shell reads at its start (experiment/shell/shell.py)")
        self.assertTrue(folder.startswith("/rec/") and folder.count("/") == 2 and not folder.endswith("/"), folder)
        self.assertIn("'$SHELL_STORE_PATH' '$SHELL_STORE_FOLDER'", self.ms, "both reach the tree code as arguments")
        tracked = subprocess.run(["git", "-C", ROOT, "ls-files", path], capture_output=True).stdout.decode().strip()
        self.assertEqual(tracked, "", "no store-folder file stands in the repository")
        self.assertFalse(os.path.exists(os.path.join(ROOT, path)))

    def test_s3a_reads_the_same_two_constants_from_the_command_and_types_neither(self):
        text = _read(os.path.join(HERE, "test_awigos_sh1_s3a_the_sticks_tree_of_the_shell_and_its_stamp.py"))
        self.assertIn("SHELL_STORE_PATH", text)
        self.assertIn("SHELL_STORE_FOLDER", text)
        self.assertEqual(s3a.store_pair()[0], re.search(r'^SHELL_STORE_PATH="([^"]+)"', self.ms, re.M).group(1))
        self.assertEqual(s3a.store_pair()[1], re.search(r'^SHELL_STORE_FOLDER="([^"]+)"', self.ms, re.M).group(1))

    def test_the_stick_s_tree_list_holds_the_one_writer_and_no_file_of_src(self):
        lst = re.search(r'^SHELL_TREE_LIST="(.*?)"\n', self.ms, re.S | re.M).group(1).replace("\\\n", "").split()
        self.assertIn("tools/constitution/one_writer.py", lst)
        self.assertEqual([n for n in lst if n.startswith(("src/", "tests/"))], [])

    def test_the_stick_without_the_shell_option_is_the_old_commands_lines_the_gated_blocks_aside(self):
        base = _base_of("tools/probe/make-stick.sh")
        if base is None:
            self.skipTest("SKIP NO-GIT: the start commit is not in this checkout")
        gone = [ln for ln in base.split("\n") if ln.strip() and ln not in self.ms.replace(K27_WORDS, "").split("\n")]
        seeds = [ln for ln in gone if ln.startswith("SHELL_SEED_ROOTS=")]          # AWIG-SH1-K29: the one line of the seed roots gains the folders of the ten; the tree list gains lines and loses none
        self.assertLessEqual(len(seeds), 1)
        gone = [ln for ln in gone if ln not in seeds]
        # AWIG-SW6E PART ST-1: the list's first line gains the start and the two modules of the Master Record side. Each OLD name stands in the new line, in its own order, and the names the new line adds are only
        # single files of experiment/shell: read from the two lines, never a typed path or count. The old line then is no change of an old name, and it leaves 'gone' only by that reading.
        def _list_line_names(text):
            m = re.search(r'^SHELL_TREE_LIST="(.*)$', text, re.M)
            return m.group(1).rstrip("\\").split() if m else None
        old_names = _list_line_names("\n".join(gone))
        new_names = _list_line_names(self.ms)
        if old_names is not None and new_names is not None:
            it = iter(new_names)
            self.assertTrue(all(n in it for n in old_names), "each old name of the list's first line stands in the new line, in its order")          # a subsequence test
            added = [n for n in new_names if n not in old_names]
            self.assertTrue(all(n.startswith("experiment/shell/") and n.endswith(".py") and "*" not in n for n in added), "the new line adds only single files of experiment/shell: %r" % added)
            gone = [ln for ln in gone if not ln.startswith("SHELL_TREE_LIST=")]
        self.assertTrue(all("$SHELL_TREE_PY" in ln and "python3 -" in ln for ln in gone), "only the line that carries the tree code's arguments may change, and it runs under the shell option only: %r" % gone)
        self.assertLessEqual(len(gone), 1)
        self.assertEqual(subprocess.run(["bash", "-n", MAKE_STICK], capture_output=True).returncode, 0)


# ═══════════════════ THE CENSUS ═══════════════════
class TestSuiteEntryAndTheModuleIsHonest(unittest.TestCase):
    def test_suite_classes_names_this_module_once_tree_bound(self):
        import suite_classes
        name = os.path.splitext(os.path.basename(__file__))[0]
        self.assertEqual(suite_classes.SUITE_CLASSES[name], (suite_classes.TREE_BOUND, "make-stick.sh"))
        self.assertEqual(_read(os.path.join(HERE, "suite_classes.py")).count('"%s"' % name), 1)

    def test_this_module_starts_no_qemu_of_its_own_and_types_no_hash(self):
        text = _read(os.path.abspath(__file__))
        self.assertNotIn("qemu-system" + "-x86_64", text, "the boot is S3B's own, under S3B's guard")
        self.assertIsNone(re.search(r"[\"'][0-9a-f]{40,64}[\"']", text), "no typed hash")


# ═══════════════════ GUEST HALF ═══════════════════
# One window, one boot: AWIGOS_SW6T3_CLASSES=boot, under the lab's two locks and the memory floor (the boot law); the host half never starts a guest.
def _selected(name):
    sel = os.environ.get("AWIGOS_SW6T3_CLASSES")
    return sel is not None and name in [s.strip() for s in sel.split(",")]


S3B_PROOF_SERIAL = os.path.join(ROOT, "planning", "evidence", "AWIG-SH1-S3B-THE-SHELL-AS-THE-BODYS-ONE-PROGRAM-ON-THE-STICK-V2", "PROOF-serial-main.txt")


def _base_serial():
    """the compare base: the kept serial of S3B's main boot at its proof tree (archi :11105 (2)), or the file AWIGOS_SW6T3_BASE_SERIAL names."""
    return _read(os.environ.get("AWIGOS_SW6T3_BASE_SERIAL") or S3B_PROOF_SERIAL)


def _host_sitting():
    return _read(os.environ.get("AWIGOS_SW6T3_HOSTSIT") or T1_SITTING)


def _evid(name, text):
    d = os.environ.get("AWIGOS_SW6T3_EVID")
    if d:
        os.makedirs(d, exist_ok=True)
        with open(os.path.join(d, name), "w") as f:
            f.write(text)


def _the_tree_read_back(res):
    """the stick's tree module read out of the guest's out folder, and the S3A check over it (the list over the commit, the stamp, the one store-folder file, no file of src)."""
    rc, o, e = s3b.g("base64 -w0 %s/out/probetree.img" % res["gdir"], timeout=600)
    assert rc == 0 and o, e
    blob = base64.b64decode(o)
    entries, _order, _rlen = s3a.parse_module(blob)
    commit = entries[s3a.STAMP].decode().strip()
    s3a.check_shell_tree(blob, commit, s3a.tracked_at(commit))
    return entries, commit


def _image_in_the_guest(res):
    rc, o, e = s3b.g("sha256sum %s/out/recdisk.img | cut -d' ' -f1; stat -c%%s %s/out/recdisk.img" % (res["gdir"], res["gdir"]))
    sha, size = o.split()[:2]
    assert re.match(r"^[0-9a-f]{64}$", sha), o + e
    return sha, int(size)


def _image_on_the_host():
    d = tempfile.mkdtemp(prefix="sw6t3-img-")
    try:
        out = os.path.join(d, "recdisk.img")
        r = subprocess.run([sys.executable, "-B", MKRECDISK, out], capture_output=True, cwd=ROOT)
        assert r.returncode == 0, r.stderr.decode()[-500:]
        with open(out, "rb") as f:
            data = f.read()
        return hashlib.sha256(data).hexdigest(), len(data)
    finally:
        shutil.rmtree(d, ignore_errors=True)


class TestTheStickBootsInTheGuest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if not _selected("boot"):
            raise unittest.SkipTest("not in this window (AWIGOS_SW6T3_CLASSES=boot)")
        s3b._p2i()._require_guest()
        s3b._mem_wait()

    def test_the_stick_writes_a_typed_act_and_reads_its_write_back_from_the_body(self):
        res = s3b.make_stick("t3")
        entries, commit = _the_tree_read_back(res)
        self.assertIn(s3a.store_pair()[0], entries)
        self.assertEqual(entries[s3a.store_pair()[0]], (s3a.store_pair()[1] + "\n").encode("ascii"))
        self.assertIn("tools/constitution/one_writer.py", entries)
        self.assertEqual([p for p in entries if p.startswith("src/")], [])
        gsha, gsize = _image_in_the_guest(res)
        hsha, hsize = _image_on_the_host()
        self.assertEqual((gsha, gsize), (hsha, hsize), "the guest's image is the maker's image over the same tree")
        saved = s3b.SENDER_PY
        s3b.SENDER_PY = SENDER_PY
        try:
            b = s3b._boot_stick("%s/probe.img" % res["gdir"], "t3", s3b.BOOT_BASE_S, sender_sock=True)
        finally:
            s3b.SENDER_PY = saved
        serial = b["serial"]
        base = _base_serial()
        probs = boot_problems(serial, _host_sitting(), base, s3b._worker_sha(res), ended=b["ended"])
        _p, named, variable = base_compare(serial, base)
        act, end = screen_lines(serial)
        t = times_of(b["sent"])
        report = ["(1) the stick image: %s size=%d sha256=%s cut from commit %s; the record disk image: size=%d sha256=%s" % (res["path"], res["size"], res["sha"], commit, gsize, gsha),
                  "(2) the lines of the body that say FAIL: %r" % fail_lines(serial),
                  "(3) seconds from the sender's start (the boot's start, within the launch) to the shell's first line: %s; from that line to the first prompt: %s (sender times %r)"
                  % (t.get("first_line"), (t["first_prompt"] - t["first_line"]) if "first_prompt" in t and "first_line" in t else None, t),
                  "(4) the lines the screen gives for the act:\n" + "\n".join(act) + "\n    and for 'end':\n" + "\n".join(end),
                  "(5) the boot's whole time: %.1f s, ended by its %s; the sender: %s" % (b["elapsed"], b["ended"], b["sent"]),
                  "named store lines: %r" % (named,), "variable lines compared by label: %d, labels %r" % (len(variable), sorted(set(label_of(x) for x, _y in variable))),
                  "problems: %r" % (probs,)]
        _evid("REPORT-boot.txt", "\n".join(report) + "\n")
        _evid("serial-boot.txt", "# boot t3: ended=%s elapsed=%.1f s\n" % (b["ended"], b["elapsed"]) + serial)
        sys.stderr.write("SW6T3-BOOT ended=%s elapsed=%.1f s stick size=%d sha256=%s problems=%d\n" % (b["ended"], b["elapsed"], res["size"], res["sha"], len(probs)))
        self.assertEqual(probs, [])


def tearDownModule():
    if s3b._FACT or s3b._BOOTS:
        s3b.tearDownModule()


if __name__ == "__main__":
    unittest.main()
