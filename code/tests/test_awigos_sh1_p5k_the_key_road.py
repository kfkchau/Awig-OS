# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: test · OS-architecture vocabulary as in the seL4/Xen/gVisor literature (a body that runs a boxed guest beside one ordinary program: a key event, the box's port,
# a class held at run time, a bounded buffer, a counter, the slot's standard input, a mark). NON-GOAL: no offensive capability.
# Built and booted in the lab guest's nested qemu only (never on real hardware, never a host kernel load); the host half compiles the part's own functions with the host's compiler and drives them, builds the body's objects, and
# reads the source. Validated by reading, by building, by the family's cut, and by the lab guest's boots. Full declaration: SCOPE-STATEMENT.md.
"""AWIG-SH1-P5K-THE-KEY-ROAD-THE-BOXED-LINUX-HANDS-EACH-KEY-TO-THE-SLOTS-FD-0-V3 (planning/exec/AWIG-SH1-P5K-THE-KEY-ROAD-THE-BOXED-LINUX-HANDS-EACH-KEY-TO-THE-SLOTS-FD-0-V3.md; the keys' road, part C).

THE ONE CLAIM: A KEY PRESSED ON A USB KEYBOARD REACHES THE REAL PYTHON PROGRAM's ORDINARY INPUT OVER THE MESSAGE ROAD, on the lab's cell with no wired line, as one 4-byte event, shown nowhere and written as no row.
Each key event goes by ONE KEY PORT (a class held at run time for a standing guest only) to the program's fd 0 through a bounded buffer of 64 events: not printed, not kept, counted; a handed key ends the box's turn.
No typed size and no typed hash of a made output stands in this file: the worker's digest is read from the build.

  HOST HALF   the mark and the family's cut over the part's lines; the forms and places of the lines; the key port named once and free; the part's own functions (the buffer's put, the hand-over, the read of fd 0) compiled
              with the host's compiler and driven, each plant shown red; the objects built with the body's own flags; the init's reader; the program's class K; the verdict functions of the boots, each shown able to fail.
  GUEST HALF  (guest-gated; one boot at a time under the shared guard; AWIGOS_P5K_CLASSES names the windows to run: road, shown, idle, drops, plants, kept, p7word (K10's one boot); the measures' measure, measure2a, measure2b, measure2c; the keys' mend K3's k3slow, k3silent, k3plantslow, k3plantsilent) the LEDGER body with the probe tree that carries the program, the
              worker of part B standing by its digest, the plain-MSI controller with a usb-kbd, the keys sent by the qemu monitor.
"""
import hashlib
import importlib.util
import inspect
import math
import os
import re
import shutil
import socket
import string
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

import pin_family  # noqa: E402  (the family's one cut)
import rebase_pin  # noqa: E402

BODY = os.path.join(ROOT, "src", "awigos", "body")
VMX_C = os.path.join(BODY, "vmx.c")
SERVE_C = os.path.join(BODY, "serve.c")
BODY_H = os.path.join(BODY, "body.h")
INIT_C = os.path.join(ROOT, "tools", "probe", "box", "init.c")
FIXT = os.path.join(HERE, "fixtures", "sh1_p5t_turns")
MARK = "sh1_p5k"
START = "73b531995"      # the commit the compares start from: the text of every body file at it, cut of this part's mark, is what the part leaves (AWIG-SH1 S3B HOW mend: it was 8d957b4bb, the commit the part started from; P5T's later mend of vmx.c (p5t_cpu_load takes to_box) is a line of P5T's, which the cut of this part's mark does not remove, so the compares moved to the commit that carries it; this part's own lines are cut from both sides)
RUNMOD = "tests.fixtures.sh1_p5t_turns.turns_program.%s"
MEM_MIB = 640            # the test's own -m (the same as part A's boots: the guest's 128 MiB, the sealed image, the tree, the Python run's peak and the body's frames, with room)
# the sending loop's times (a boot's ceiling is written here BEFORE it runs: the kept keyboard boot took 236.7 s of its 600 s, planning/exec/preflight/AWIG-SH1-PREFLIGHT-ADD49.md Q2; the time of each key is read at the first boot)
BOOT_BASE_S = 300        # the boot to the program's first line, with room: the lab's first run took 60 to 66 s to the program's first line and the end of a boot with no key (22 Nov, WINDOW-GATING-four.txt)
PAUSE_S = 0.5            # the pause between two keys sent
PER_KEY_S = 1.2          # a key's own time, DERIVED from the lab's two runs (22 Nov, planning/evidence/AWIG-SH1-P5K-.../serial-*.txt headers): 100 keys took (134.6 s - 56.3 s of the control) / 100 = 0.78 s a key; the 1000-key boot, killed by its ceiling at 1061.3 s with the program at 1900 of 2000 events (19 progress lines, no stall), averaged (1061.3 - 56.3) / 950 = 1.06 s a key: the rate FALLS with the run's length (a straight line through the two averages gives 1.07 s over 1,000 keys); 1.2 is that 1.07 and about 12 percent
KEPT_WAIT_S = 1200       # a guest not declared standing runs to the box's own end at today's place (the exit cap, 560 s in part B's boot), then the floor
FIRST_WAIT_S = 1.0       # the first key one second after the cue, as the kept sender sends it (tests/test_c9_p3l_the_stock_kernel_binds_the_driver.py)
KEY_WAIT_S = 10          # the waiting sender (AWIG-SH1 P5KM): the most it waits for a key to be taken, about ten times the 1.06 s a key of the lab's 1,000-key run
IDLE_WAIT_S = 30         # A2 (v): the sender waits 30 s after the program's first line (the window is 20 s)
NOLINE = "SCENARIO_P3M4B_NO_LINE"      # the one lab flag of the cell: the controller's interrupt-line byte read as 0xff, the HP's own
CTRL = "-device nec-usb-xhci,msix=off -device usb-kbd"   # the plain-MSI controller with a keyboard on it, in place of the stick (tests/test_c9_p3m4d_a_device_is_switched_over_and_put_back.py "msi" shape)


def _read(path):
    with open(path, encoding="utf-8") as f:
        return f.read()


def _git_show(rel, commit=None):
    t = pin_family._git_show(ROOT, commit or rebase_pin.REBASE_COMMIT, rel)
    if t is None:
        raise unittest.SkipTest("SKIP NO-GIT: the commit is not in this checkout")
    return t if commit else rebase_pin.with_post_rebase_delta(rel, t)


def _p3e():
    import test_c9_p3e_a_linux_kernel_runs_in_the_box as m
    return m


def _flags():
    """the body's own compile flags, read from build.sh (the one line `CFLAGS="..."`), with the include folder named."""
    line = [ln for ln in _read(os.path.join(BODY, "build.sh")).split("\n") if ln.startswith("CFLAGS=")][0]
    return line[len('CFLAGS="'):-1].replace("-I$SRCDIR", "-I" + BODY).split()


INTERP_DEFS = ["-DPROVER_PRESENT", "-DDYNAMIC_FLOOR", "-DINTERP_FLOOR", "-DGATE_ON_BODY", "-DLEDGER_ON_BODY", '-DSEALED_IMG_SHA256HEX="00"']
SINGLES = {"vmx.c": 3, "serve.c": 3}                 # the part's single marked lines in each body file
REGIONS = {"vmx.c": 4, "serve.c": 1}      # vmx.c: the two of the key road and the two of the measure (AWIG-SH1 P5KM: each opens "/* sh1_p5k BEGIN P5K_MEASURE", stands in the define, adds no base line)
# the two scratch bodies and the scratch init of the plants, each an edit of the part's own text in a copy (path under the tree, old text found once, new text)
P2_EDIT = ("src/awigos/body/vmx.c", "    else { cl[0]++; box.served++; }\n", "    else { cl[0]++; row_add(R_IO, SH1_P5K_KEY_PORT, 0u, 4u, rax & 0xFFFFFFFFull, V_SERVED); }\n")        # plant 2: the key's value goes to the trail
P6_EDIT = ("src/awigos/body/vmx.c", "    if (g_guest_standing) { box_p5k_set_line(); }   /* sh1_p5k */\n", "    box_p5k_set_line();\n")                                                                          # plant 6: the key port's class declared for every guest
P7_EDIT = ("tools/probe/box/build-worker.sh", ' panic=-1 awigos_msi=on"; RAM=128', ' panic=-1"; RAM=128')      # plant 7: the worker's command line without the product's word: the box does not switch the controller over, which stays on its wired line (the old wire)
P1_EDIT = ("tools/probe/box/init.c", "if (ty == 1) { key_out(cd, (unsigned)v, 0x4B); }", "if (ty == 1) { key_out(cd, (unsigned)v, 0x4B); out(\"KEYSHOWN \"); dec(cd); out(\"\\n\"); lflush(); }")   # plant 1: the init writes the key to the UART


# ═══════════════════ VERDICT FUNCTIONS OF THE BOOTS (pure: each is shown able to fail below) ═══════════════════
def stop_of(serial):
    m = re.findall(r"^BOX: guest stopped \((.*)\)$", serial, re.M)
    return m[-1] if m else None


def keys_of(serial):
    m = re.findall(r"^BOX-KEYS: keys-handed=(\d+) keys-dropped=(\d+) ready=(\d+)$", serial, re.M)
    return tuple(int(x) for x in m[0]) if len(m) == 1 else None


def ends_of(serial):
    """the program's last line: (events, last code, last value, bad, reads, runmod read, jumps) or None."""
    m = re.findall(r"P5K-PROGRAM-K events=(\d+) last=0x([0-9a-f]{4})/(\d+) bad=(\d+) reads=(\d+) runmod=(True|False) jumps=(\d+)$", serial, re.M)      # not anchored at its start: unittest's verbose report puts its own text before the program's line
    if len(m) != 1:
        return None
    e = m[0]
    return int(e[0]), int(e[1], 16), int(e[2]), int(e[3]), int(e[4]), e[5] == "True", int(e[6])


def host_vectors(serial):
    m = re.findall(r"^P3M4E-FINAL: virtual-line=\d+ host-vectors=(\d+) ", serial, re.M)
    return int(m[0]) if len(m) == 1 else None


def key_rows(serial):
    """the rows of the key port: (value) of each BOX-ROW whose address is the key port."""
    return re.findall(r"^BOX-ROW: seq=0x[0-9a-f]{8} reason=0x[0-9a-f]{8} addr=0x0000000000000b00 dir=OUT size=4 value=0x([0-9a-f]{16}) ", serial, re.M)


def sum_rule(serial):
    """full rows + counted repeats = BOX-END exits, over the whole run (the box's own rule, vmx.c)."""
    p3e = _p3e()
    e = p3e.END_RE.findall(serial)
    if len(e) != 1:
        return False, "BOX-END is printed %d times, not once" % len(e)
    rows = len([m for m in p3e.ROW_RE.findall(serial) if m[6] != "REPORT"])      # a presented controller's report rows (verdict REPORT) are no exit: the lab cell has one
    cls = sum(int(m[2]) for m in p3e.CLASS_RE.findall(serial))
    return (rows + cls == int(e[0][0])), "rows %d + counted repeats %d against BOX-END exits %s" % (rows, cls, e[0][0])


def ended_verdict(b):
    """a boot that ended by its ceiling is no verdict on the body: read the serial first (rerun, not a code mend); the boot's own marker is what a finished run shows."""
    return [] if b["ended"] == "marker" else ["the boot ended by %s after %.0f s, not by its own marker: read its serial and the program's last progress line before any mend" % (b["ended"], b["elapsed"])]


def progress_of(serial):
    """the program's last progress line: the events it had read when the boot stopped (class K prints one every 100 events)."""
    m = re.findall(r"P5K-PROGRAM-K progress events=(\d+)", serial)
    return int(m[-1]) if m else 0


def exit_pool(serial):
    m = re.findall(r"^FRAME-POOL-FREE-AT-EXIT: 0x([0-9a-f]+)$", serial, re.M)
    return int(m[0], 16) if len(m) == 1 else None


def pool_verdict(a, b):
    """the box returned every frame it took (and its stack): the same program over the same standing guest leaves the same pool at the program's exit, with a key or none."""
    x, y = exit_pool(a), exit_pool(b)
    if x is None or y is None:
        return ["a boot has no one FRAME-POOL-FREE-AT-EXIT line"]
    return [] if x == y else ["the pool at the program's exit is 0x%x in one boot and 0x%x in the other" % (x, y)]


def once_verdict(serial):
    """BOX-SET and BOX-END once each, BOX-POOL printed once, the sum rule over the whole run."""
    p3e = _p3e()
    probs = []
    if serial.count("BOX-SET: begin") != 1:
        probs.append("BOX-SET begin is printed %d times" % serial.count("BOX-SET: begin"))
    if len(p3e.END_RE.findall(serial)) != 1:
        probs.append("BOX-END is printed %d times" % len(p3e.END_RE.findall(serial)))
    pools = p3e.POOL_RE.findall(serial)
    if len(pools) != 1:
        probs.append("BOX-POOL is printed %d times, not once" % len(pools))      # a standing box's before and after are NOT equal: the program runs between them and takes frames (part A's note); pool_verdict reads the pool at the program's exit
    ok, why = sum_rule(serial)
    if not ok:
        probs.append("the sum rule: " + why)
    return probs


def shown_verdict(serial):
    """A2 (ii) (archi :10628; B25): no key code and no key value on the body's serial or in the box's trail: the key port's rows hold the value zero, no init line names a key, the program's own lines are the only ones that carry a code."""
    probs = []
    for v in key_rows(serial):
        if int(v, 16) != 0:
            probs.append("a row of the key port holds the value 0x%s" % v)
    for ln in serial.split("\n"):
        if re.match(r"^(GCON|H3-|LNX)", ln) and re.search(r"KEYSHOWN|key code|keycode|scancode|EV_KEY|H3-KEY|H3-EV|key=0x", ln, re.I) and "BOX-" not in ln:      # the kernel's own lines name the keyboard device; a line that names a key's code is the fault
            probs.append("a line of the guest names a key: %r" % ln[:80])
    if "KEYSHOWN" in serial:
        probs.append("the init wrote a key to the UART")
    return probs


def wired_verdict(serial):
    """A2 (i): no BOX-IRQ-DEV line names a wired line. The product's word on the worker's command line switches the controller over, so on the message road the line is closed and the report is silent; a controller left on the old wire reports its line."""
    return ["a BOX-IRQ-DEV line names a wired line: the key did not ride messages"] if re.search(r"^BOX-IRQ-DEV: ", serial, re.M) else []


def road_verdict(serial, events=6, last=(0x001C, 0)):
    """A2 (i): the program printed its first line, then its last line with the events and the last code and value; the counts agree; the class KEY has its one full row with the value zero; no wired line is named; the sum rule holds."""
    probs = once_verdict(serial) + shown_verdict(serial)
    if len(re.findall(r"P5K-PROGRAM-K ready$", serial, re.M)) != 1:
        probs.append("the program's first line is printed %d times" % len(re.findall(r"P5K-PROGRAM-K ready$", serial, re.M)))
    e = ends_of(serial)
    if e is None:
        probs.append("the program's last line is not one line of the form")
    else:
        if (e[0], e[1], e[2]) != (events, last[0], last[1]):
            probs.append("the program read %r, not %d events ending at %r" % (e[:3], events, last))
        if e[3] != 0 or not e[5]:
            probs.append("bad=%d runmod-read=%s: a byte of a served file or a malformed event reached fd 0" % (e[3], e[5]))
    k = keys_of(serial)
    if k is None:
        probs.append("BOX-KEYS is not one line")
    elif k != (events, 0, 1):
        probs.append("BOX-KEYS is %r, not (%d handed, 0 dropped, 1 ready)" % (k, events))
    rows = key_rows(serial)
    if len(rows) != 1:
        probs.append("the key class has %d full rows, not one" % len(rows))
    m = re.findall(r"^BOX-CLASS: KEY-OUT kind=device exits=(\d+) first=(\d+)$", serial, re.M)
    if len(m) != 1 or (k is not None and int(m[0][0]) != sum(k[:1]) + k[2] - 1):
        probs.append("the BOX-CLASS KEY-OUT line is %r" % (m,))
    probs += wired_verdict(serial)
    if "class=KEY kind=device space=port" not in serial:
        probs.append("BOX-SET has no KEY line")
    return probs


def rode_messages(serial, control):
    """A2 (i): 'P3M4E-FINAL' shows host vectors above those of the same cell's control boot with no key sent."""
    a, b = host_vectors(serial), host_vectors(control)
    if a is None or b is None:
        return ["P3M4E-FINAL is absent in a boot (the switch-over by the word did not take)"]
    return [] if a > b else ["host-vectors %d are not above the control's %d" % (a, b)]


def rows_equal(serial, control):
    """A2 (iii): the box's trail gains no row per key: its rows equal the control boot's."""
    p3e = _p3e()
    a, b = len(p3e.ROW_RE.findall(serial)), len(p3e.ROW_RE.findall(control))
    return [] if a == b else ["the trail has %d rows against the control's %d" % (a, b)]


def burst_verdict(serial):
    """A2 (iv) (a): a burst of 100 keys in one turn: 64 put in the buffer and read by the program in order, 36 dropped and counted, none overwrites."""
    probs = once_verdict(serial)
    k, e = keys_of(serial), ends_of(serial)
    if k is None or k[1] != 36 or k[0] != 64:
        probs.append("BOX-KEYS is %r, not 64 handed and 36 dropped" % (k,))
    if e is None or e[0] != 64 or e[3] != 0 or e[6] != 0:
        probs.append("the program's last line is %r, not 64 events in order with no bad one" % (e,))
    return probs


def noprog_verdict(serial):
    """A2 (iv) (b): a hand-over that sees no program standing: every key dropped and counted, none handed."""
    probs = once_verdict(serial)
    k, e = keys_of(serial), ends_of(serial)
    if k is None or k[0] != 0 or k[1] < 6:
        probs.append("BOX-KEYS is %r, not none handed and at least six dropped" % (k,))
    if e is None or e[0] != 0:
        probs.append("the program's last line is %r, not 0 events" % (e,))
    return probs


def idle_verdict(serial):
    """A2 (v) (B26): the program waited through the sender's 30 s with no key, then a key reached it; the window of 20 s did not end the guest."""
    probs = road_verdict(serial)
    if "no guest exit for window" in serial:
        probs.append("the window of 20 s ended the standing guest")
    return probs


def kept_verdict(serial):
    """A2 (vii): a guest not declared standing: the 16 rows of the table, no KEY class, no BOX-KEYS, no BOX-TURNS."""
    probs = []
    n = len(re.findall(r"^BOX-SET: class=\S+ kind=\S+ space=port ", serial, re.M))
    if n != 16:
        probs.append("BOX-SET holds %d port rows, not the table's 16" % n)
    for w in ("class=KEY ", "BOX-CLASS: KEY", "BOX-KEYS", "BOX-TURNS", "GUEST-DECLARED"):
        if w in serial:
            probs.append("a line of a standing guest is printed: %s" % w)
    return probs


# ═══════════════════════════ HOST HALF ═══════════════════════════
class TestTheMarkAndTheCut(unittest.TestCase):
    """THE GUARDS in the family pin's own form: every line the part adds stands under its own mark, in pure additions, and the cut shows what the part started from and the base."""

    def test_the_mark_follows_the_first_two_parts_and_each_body_file_equals_the_base_beside_it(self):
        self.assertEqual(pin_family.FAMILY.index(MARK), pin_family.FAMILY.index("sh1_p5t") + 1)
        self.assertEqual(pin_family.FAMILY[pin_family.FAMILY.index("sh1_p5t") + 1], MARK)      # by its own mark's index: a later part appends its mark after this one
        for rel in ("kmain.c", "vmx.c", "serve.c", "enclosure.c", "body.h", "vmx.S", "enclosure.S"):
            r = "src/awigos/body/" + rel
            cur = _read(os.path.join(ROOT, r))
            self.assertEqual(pin_family.beside(cur, "sh1_p5i"), pin_family.beside(_git_show(r), "sh1_p5i"), r)

    def test_the_part_leaves_the_text_it_started_from_whole_beside_its_own_mark(self):
        """parts B and A are kept byte-equal: the file cut of this part's mark only is the file at the start commit (the family's marks of the earlier parts stay in both)."""
        for rel in ("vmx.c", "serve.c", "kmain.c", "enclosure.c", "body.h"):
            r = "src/awigos/body/" + rel
            self.assertEqual(pin_family.beside(_read(os.path.join(ROOT, r)), MARK), pin_family.beside(_git_show(r, START), MARK), r)

    def test_each_file_carries_its_marked_lines_and_regions_and_no_other_file_carries_the_mark(self):
        for rel, n in SINGLES.items():
            text = _read(os.path.join(BODY, rel))
            singles = [ln for ln in text.split("\n") if ln.rstrip().endswith("/* %s */" % MARK) and "/* %s BEGIN" % MARK not in ln]
            self.assertEqual(len(singles), n, rel)
            self.assertEqual(text.count("/* %s BEGIN" % MARK), REGIONS[rel], rel)
            self.assertEqual(text.count("/* %s END */\n\n" % MARK), REGIONS[rel], rel + ": a region ends with its mark and one blank line")
        for rel in sorted(os.listdir(BODY)):
            if rel not in SINGLES and rel.endswith((".c", ".h", ".S")):
                self.assertNotRegex(_read(os.path.join(BODY, rel)), r"sh1_p5k\b", rel)

    def test_no_base_line_of_vmx_c_or_serve_c_is_removed(self):
        for rel in ("vmx.c", "serve.c"):
            r = subprocess.run(["git", "-C", ROOT, "diff", "-U0", START, "--", "src/awigos/body/" + rel], capture_output=True, timeout=60)
            if r.returncode != 0:
                self.skipTest("SKIP NO-GIT")
            removed = [ln for ln in r.stdout.decode().split("\n") if ln.startswith("-") and not ln.startswith("---")]
            self.assertEqual(removed, [], rel + ": the part adds lines only")

    def test_plant_a_line_outside_the_mark_or_under_a_foreign_mark_reds_the_cut(self):
        for rel in ("vmx.c", "serve.c"):
            text = _read(os.path.join(BODY, rel))
            base_cut = pin_family.beside(_git_show("src/awigos/body/" + rel, START), MARK)
            self.assertEqual(pin_family.beside(text, MARK), base_cut)
            self.assertNotEqual(pin_family.beside(text.replace("\n", "\n/* a line with no mark */\n", 1), MARK), base_cut)
            self.assertNotEqual(pin_family.beside(text.replace("\n", "\n/* a line under a foreign mark sh1_p5z */\n", 1), MARK), base_cut)
            stray = text.replace("   /* sh1_p5k */\n", "\n", 1)
            self.assertNotEqual(stray, text)
            self.assertNotEqual(pin_family.beside(stray, MARK), base_cut, "a line of the part without its mark is compared")


class TestTheFormsAndPlaces(unittest.TestCase):
    """THE DESIGN (2) to (4) and (9): where each line stands, read from the source; each check shown able to fail by the same text with the line moved."""

    def setUp(self):
        self.vmx, self.srv = _read(VMX_C), _read(SERVE_C)

    def test_the_branch_takes_a_32_bit_out_of_a_standing_guest_before_the_table_and_the_other_lines_stand_where_the_design_puts_them(self):
        pat = (r"\n    if \(g_guest_standing && port == SH1_P5K_KEY_PORT && !in && size == 4u\) \{ return box_p5k_key\(L, rax\); \}   /\* sh1_p5k \*/\n"
               r"    int cls = -1;\n")
        self.assertRegex(self.vmx, pat)
        self.assertNotRegex(self.vmx.replace("/* sh1_p5k */\n    int cls = -1;\n", "/* sh1_p5k */\n    int xx;\n    int cls = -1;\n", 1), pat, "CONTROL: a line between the branch and the table breaks the form")
        self.assertRegex(self.vmx, r"\n    if \(g_guest_standing\) \{ box_p5k_set_line\(\); \}   /\* sh1_p5k \*/\n    set_line\(\"LAPIC\"")
        self.assertRegex(self.vmx, r"        lnx_class_print\(L\);\n        if \(g_guest_standing\) \{ box_p5k_class_print\(\); \}   /\* sh1_p5k \*/\n        serial_puts\(\"BOX-GAP:")
        self.assertRegex(self.srv, r"\nstatic void sh1_p5k_print\(void\);   /\* sh1_p5k \*/\n/\* sh1_p5t BEGIN")
        self.assertRegex(self.srv, r"serial_puts\(\"BOX-TURNS: turns=\"\); sh1_p5t_put_dec\(h->turns\); serial_puts\(\"\\n\"\);\n    sh1_p5k_print\(\);   /\* sh1_p5k \*/\n")
        self.assertRegex(self.srv, r"    case SYS_read:        cat = CAT_ACT;[^\n]*\n(?:        SH1_K12_DISPATCH\(a0, a1, a2, &ans\)   /\* sh1_k12 \*/\n)?        if \(sh1_p5k_read0\(a0, a1, a2, &ans\)\) \{ break; \}   /\* sh1_p5k \*/\n        if \(sh1_p5t_read0\(a0\)\) \{ ans = 0; break; \}   /\* sh1_p5t \*/\n")

    def test_the_key_branch_calls_no_lnx_note_takes_its_own_row_with_a_zero_value_and_adds_to_served_itself(self):
        defn = "static int box_p5k_key(struct lnx *L, uint64_t rax) {"
        self.assertEqual(self.vmx.count(defn), 1)
        region = self.vmx[self.vmx.index(defn):self.vmx.index("/* sh1_p5k END */", self.vmx.index(defn))]
        self.assertLess(self.vmx.index(defn), self.vmx.index("static int on_io_lnx(") + len(self.vmx), "defined once")
        self.assertGreater(self.vmx.index(defn), self.vmx.index("static int on_io_lnx("), "the definition stands after on_io_lnx: the filed recorder diff of C9-IP5 anchors on the text before it")
        self.assertNotIn("lnx_note", region)
        self.assertIn("row_add(R_IO, SH1_P5K_KEY_PORT, 0u, 4u, 0, V_SERVED)", region)
        self.assertIn("box.served++", region)
        self.assertLess(region.index("sh1_p5k_hand((uint32_t)rax)"), region.index("lnx_skip()"), "the event is taken before the instruction is skipped")
        self.assertNotIn("p5k", re.search(r"struct lnx \{.*?\n\};", self.vmx, re.S).group(0), "struct lnx gains no member")

    def test_the_key_port_is_named_once_in_the_reader_and_the_class_in_no_row_of_the_table_and_written_by_no_kept_script(self):
        port = re.search(r"#define SH1_P5K_KEY_PORT (0x[0-9A-Fa-f]+)u", self.vmx).group(1)
        self.assertEqual(int(port, 16), 0x0B00)
        self.assertRegex(_read(INIT_C), r"#define KEY_PORT 0x0B00\b")
        for lo, hi in re.findall(r"\{ (0x[0-9A-Fa-f]{4}), (0x[0-9A-Fa-f]{4}), CL_", self.vmx):
            self.assertFalse(int(lo, 16) <= 0x0B00 <= int(hi, 16), "the port is in the table row %s-%s" % (lo, hi))
        rows_now = re.findall(r"\{ (0x[0-9A-Fa-f]{4}), (0x[0-9A-Fa-f]{4}), CL_", self.vmx)
        self.assertEqual(rows_now, re.findall(r"\{ (0x[0-9A-Fa-f]{4}), (0x[0-9A-Fa-f]{4}), CL_", _git_show("src/awigos/body/vmx.c")), "the table's rows are the base's, unchanged")
        self.assertNotEqual(int(port, 16), 0x500, "0x500 stays absent")
        hits = []
        for base, _d, files in os.walk(os.path.join(HERE, "fixtures")):
            for fn in files:
                if fn.endswith((".c", ".txt", ".sh", ".conf", ".py")) and re.search(r"0x0*[bB]00\b", _read(os.path.join(base, fn))):
                    hits.append(os.path.join(base, fn))
        self.assertEqual(hits, [], "a kept script writes the key port")

    def test_the_buffer_is_serve_cs_one_static_of_64_events_and_the_part_adds_no_static_to_vmx_c(self):
        self.assertEqual(len(re.findall(r"^static struct sh1_p5k_keys g_sh1_p5k;$", self.srv, re.M)), 1)
        self.assertIn("#define SH1_P5K_CAP         64u", self.srv)
        for region in re.findall(r"/\* sh1_p5k BEGIN.*?/\* sh1_p5k END \*/", self.vmx, re.S):
            self.assertEqual(re.findall(r"^static (?!inline|void|int|uint)[^\n(]*;", region, re.M), [], "no file-scope datum in the regions")
        for name in ("PLANT_P5K_NO_PROGRAM", "PLANT_P5K_BURST"):
            self.assertGreaterEqual(self.srv.count(name), 1, name)
            self.assertNotIn(name, self.vmx)

    def test_a_handed_key_ends_the_turn_by_part_as_request_and_the_two_scratch_edits_are_found_once(self):
        self.assertRegex(self.srv, r"if \(put != 0\) \{ h->end_req = 1; \}")
        for rel, old, _new in (P2_EDIT, P6_EDIT):
            self.assertEqual(_read(os.path.join(ROOT, rel)).count(old), 1, old)
        self.assertEqual(_read(INIT_C).count(P1_EDIT[1]), 1)
        sh = _read(os.path.join(ROOT, P7_EDIT[0]))
        self.assertEqual(sh.count(P7_EDIT[1]), 1, "the worker's command line carries the product's word once")
        self.assertNotEqual(sh.replace(P7_EDIT[1], P7_EDIT[2]), sh)
        cmd = [ln for ln in sh.replace(P7_EDIT[1], P7_EDIT[2]).split("\n") if ln.startswith("CMDLINE=")][0]
        self.assertNotIn("awigos_msi=on", cmd)


# the part's own functions, compiled by the host's compiler and driven: the buffer's put, the hand-over and the read of fd 0 (the real text of src/awigos/body/serve.c, between its two marks)
HARNESS = r"""
#include <stdint.h>
#include <stdio.h>
#include <string.h>
%(handle)s
static int g_guest_standing = 1;
static struct sh1_p5t_handle g_h;
struct sh1_p5t_handle *sh1_p5t_handle(void) { return &g_h; }
static void serial_puts(const char *s) { fputs(s, stdout); }
static void sh1_p5t_put_dec(uint32_t v) { printf("%%u", v); }
static int span_in_canon(uint64_t a, uint64_t n) { (void)a; (void)n; return 1; }
static int g_finished = 0, g_turns = 0;
static uint32_t g_script[64]; static int g_nscript = 0, g_pos = 0;     /* each turn hands the next scripted event (0 = the box ends) */
static void sh1_p5t_finish(struct sh1_p5t_handle *h) { (void)h; g_finished++; }
static void sh1_p5k_print(void);
static void sh1_p5k_hand_ev(uint32_t ev);
static int sh1_p5t_turn(struct sh1_p5t_handle *h) {
    if (!h->alive) { return 0; }
    g_turns++;
    if (g_pos >= g_nscript) { h->alive = 0; return 0; }
    sh1_p5k_hand_ev(g_script[g_pos++]);
    return 1;
}
%(region)s
static void sh1_p5k_hand_ev(uint32_t ev) { (void)sh1_p5k_hand(ev); }
static uint32_t ev(unsigned code, unsigned value, unsigned mark) { return (code & 0xFFFFu) | ((value & 0xFFu) << 16) | (mark << 24); }
int main(int argc, char **argv) {
    const char *sc = argv[1];
    uint8_t buf[512]; uint64_t ans = 77; int r;
    g_h.alive = 1;
    if (!strcmp(sc, "burst")) {                       /* 100 keys in one turn into an empty buffer, the program waiting */
        g_sh1_p5k.reading = 1;
        for (unsigned i = 0; i < 100; i++) { sh1_p5k_hand(ev(0x100 + i, 1, 0x4B)); }
        printf("handed=%%u dropped=%%u count=%%u end_req=%%u\n", g_sh1_p5k.handed, g_sh1_p5k.dropped, g_sh1_p5k.count, g_h.end_req);
        for (unsigned i = 0; g_sh1_p5k.count; i++) { uint32_t e = sh1_p5k_pop(&g_sh1_p5k); printf("%%x ", e & 0xFFFFu); }
        printf("\n");
    } else if (!strcmp(sc, "once")) {                  /* one key into an empty buffer, the program waiting */
        g_sh1_p5k.reading = 1;
        sh1_p5k_hand(ev(0x100, 1, 0x4B));
        printf("handed=%%u dropped=%%u count=%%u end_req=%%u\n", g_sh1_p5k.handed, g_sh1_p5k.dropped, g_sh1_p5k.count, g_h.end_req);
        for (unsigned i = 0; g_sh1_p5k.count; i++) { uint32_t e = sh1_p5k_pop(&g_sh1_p5k); printf("%%x ", e & 0xFFFFu); }
        printf("\n");
    } else if (!strcmp(sc, "ready")) {                /* the ready form then a key, the program waiting */
        g_sh1_p5k.reading = 1;
        sh1_p5k_hand(ev(0, 0, 0x52)); sh1_p5k_hand(ev(30, 1, 0x4B));
        printf("handed=%%u dropped=%%u ready=%%u count=%%u\n", g_sh1_p5k.handed, g_sh1_p5k.dropped, g_sh1_p5k.ready, g_sh1_p5k.count);
    } else if (!strcmp(sc, "noprog")) {               /* no program waiting: every form dropped and counted, no turn ended */
        for (unsigned i = 0; i < 6; i++) { sh1_p5k_hand(ev(30 + i, 1, 0x4B)); }
        printf("handed=%%u dropped=%%u count=%%u end_req=%%u\n", g_sh1_p5k.handed, g_sh1_p5k.dropped, g_sh1_p5k.count, g_h.end_req);
    } else if (!strcmp(sc, "marks")) {                /* the ready form counts apart; a form of another marker is dropped */
        g_sh1_p5k.reading = 1;
        sh1_p5k_hand(ev(0, 0, 0x52)); sh1_p5k_hand(ev(30, 1, 0x4B)); sh1_p5k_hand(ev(31, 1, 0x41)); sh1_p5k_hand(ev(32, 1, 0x00));
        printf("handed=%%u dropped=%%u ready=%%u count=%%u\n", g_sh1_p5k.handed, g_sh1_p5k.dropped, g_sh1_p5k.ready, g_sh1_p5k.count);
    } else if (!strcmp(sc, "read")) {                 /* the read of fd 0: short reads, whole events, rounding down, the bytes of the form */
        g_sh1_p5k.reading = 1;
        sh1_p5k_hand(ev(0x1E, 1, 0x4B)); sh1_p5k_hand(ev(0x1E, 0, 0x4B)); sh1_p5k_hand(ev(0x1F, 1, 0x4B));
        r = sh1_p5k_read0(0, (uint64_t)(uintptr_t)buf, 3, &ans); printf("short r=%%d ans=%%lld count=%%u\n", r, (long long)ans, g_sh1_p5k.count);
        r = sh1_p5k_read0(0, (uint64_t)(uintptr_t)buf, 7, &ans); printf("seven r=%%d ans=%%llu b=%%02x%%02x%%02x%%02x count=%%u\n", r, (unsigned long long)ans, buf[0], buf[1], buf[2], buf[3], g_sh1_p5k.count);
        r = sh1_p5k_read0(0, (uint64_t)(uintptr_t)buf, 4096, &ans); printf("rest r=%%d ans=%%llu b=%%02x%%02x%%02x%%02x%%02x%%02x%%02x%%02x count=%%u\n", r, (unsigned long long)ans, buf[0], buf[1], buf[2], buf[3], buf[4], buf[5], buf[6], buf[7], g_sh1_p5k.count);
        r = sh1_p5k_read0(0, (uint64_t)(uintptr_t)buf, 0, &ans); printf("zero r=%%d ans=%%llu\n", r, (unsigned long long)ans);
    } else if (!strcmp(sc, "turns")) {                /* an empty buffer gives the box its turns until a form is handed; then the box ends: the end of input and the one finish */
        g_script[0] = ev(30, 1, 0x4B); g_nscript = 1;
        r = sh1_p5k_read0(0, (uint64_t)(uintptr_t)buf, 64, &ans); printf("first r=%%d ans=%%llu turns=%%d finished=%%d reading=%%u\n", r, (unsigned long long)ans, g_turns, g_finished, g_sh1_p5k.reading);
        r = sh1_p5k_read0(0, (uint64_t)(uintptr_t)buf, 64, &ans); printf("end r=%%d ans=%%llu turns=%%d finished=%%d\n", r, (unsigned long long)ans, g_turns, g_finished);
        r = sh1_p5k_read0(0, (uint64_t)(uintptr_t)buf, 64, &ans); printf("after r=%%d\n", r);
    } else if (!strcmp(sc, "other")) {                /* not fd 0, or not a standing guest: not this part's read */
        r = sh1_p5k_read0(1, (uint64_t)(uintptr_t)buf, 64, &ans); printf("fd1 r=%%d\n", r);
        g_guest_standing = 0; r = sh1_p5k_read0(0, (uint64_t)(uintptr_t)buf, 64, &ans); printf("notstanding r=%%d\n", r);
        g_guest_standing = 1; g_h.alive = 0; r = sh1_p5k_read0(0, (uint64_t)(uintptr_t)buf, 64, &ans); printf("nobox r=%%d\n", r);
        g_sh1_p5k.ev[0] = ev(30, 1, 0x4B); g_sh1_p5k.count = 1; r = sh1_p5k_read0(0, (uint64_t)(uintptr_t)buf, 64, &ans); printf("left r=%%d ans=%%llu\n", r, (unsigned long long)ans);
    } else if (!strcmp(sc, "print")) {
        g_sh1_p5k.handed = 3; g_sh1_p5k.dropped = 2; g_sh1_p5k.ready = 1; g_sh1_p5k.count = 2; sh1_p5k_print(); printf("count=%%u\n", g_sh1_p5k.count);
    }
    (void)argc;
    return 0;
}
"""


class TestTheHandOver(unittest.TestCase):
    """THE PART's OWN FUNCTIONS, driven: the buffer holds 64 events and drops the rest, counted; the hand-over ends the turn; the read of fd 0 gives whole events and never 0 for a short read; each plant is red."""

    @classmethod
    def setUpClass(cls):
        if not shutil.which("gcc"):
            raise unittest.SkipTest("SKIP NO-TOOLS: a host compiler is needed")
        cls.tmp = tempfile.mkdtemp(prefix="p5k-ho-")
        srv = _read(SERVE_C)
        cls.region = srv[srv.index("/* sh1_p5k BEGIN"):srv.index("/* sh1_p5k END */") + len("/* sh1_p5k END */")]
        h = _read(BODY_H)
        cls.handle = re.search(r"struct sh1_p5t_handle \{.*?\n\};", h, re.S).group(0)

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp, ignore_errors=True)

    def exe(self, name, region=None, defs=()):
        src = os.path.join(self.tmp, name + ".c")
        with open(src, "w") as f:
            f.write(HARNESS % {"handle": self.handle, "region": region if region is not None else self.region})
        out = os.path.join(self.tmp, name)
        r = subprocess.run(["gcc", "-O1", "-Wall", "-Wextra", "-Werror", "-Wno-unused-function", "-Wno-unused-parameter"] + list(defs) + ["-o", out, src], capture_output=True)
        self.assertEqual(r.returncode, 0, r.stderr.decode()[-1500:])
        return out

    def run_sc(self, exe, sc):
        return subprocess.run([exe, sc], capture_output=True, timeout=30).stdout.decode()

    def test_a_burst_of_100_keys_puts_64_in_order_drops_36_and_counts_them_and_ends_the_turn(self):
        out = self.run_sc(self.exe("good"), "burst").split("\n")
        self.assertEqual(out[0], "handed=64 dropped=36 count=64 end_req=1")
        self.assertEqual(out[1].split(), ["%x" % (0x100 + i) for i in range(64)], "the first 64 stand, none overwrites, in order")

    def test_with_no_program_waiting_every_form_is_dropped_and_counted_and_no_turn_is_ended(self):
        self.assertEqual(self.run_sc(self.exe("good"), "noprog").strip(), "handed=0 dropped=6 count=0 end_req=0")

    def test_the_ready_form_counts_apart_and_a_form_of_another_marker_is_dropped(self):
        self.assertEqual(self.run_sc(self.exe("good"), "marks").strip(), "handed=1 dropped=2 ready=1 count=2")

    def test_the_read_answers_einval_to_fewer_than_four_bytes_gives_whole_events_rounded_down_in_the_forms_bytes_and_zero_to_a_read_of_none(self):
        out = self.run_sc(self.exe("good"), "read").split("\n")
        self.assertEqual(out[0], "short r=1 ans=-22 count=3", "-EINVAL, never 0 (the end of input)")
        self.assertEqual(out[1], "seven r=1 ans=4 b=1e00014b count=2", "seven bytes ask one whole event: the code as two bytes little-endian, the value, the marker")
        self.assertEqual(out[2], "rest r=1 ans=8 b=1e00004b1f00014b count=0")
        self.assertEqual(out[3], "zero r=1 ans=0")

    def test_an_empty_buffer_gives_the_box_its_turns_until_a_form_is_handed_then_the_end_of_input_after_the_box_ends(self):
        out = self.run_sc(self.exe("good"), "turns").split("\n")
        self.assertEqual(out[0], "first r=1 ans=4 turns=1 finished=0 reading=0")
        self.assertEqual(out[1], "end r=1 ans=0 turns=2 finished=1")
        self.assertEqual(out[2], "after r=0", "no read of this part's after the box is over: part A's and the base paths follow")

    def test_a_read_of_another_fd_or_of_a_guest_not_standing_is_not_this_parts_and_a_form_left_at_the_box_s_end_is_still_given(self):
        out = self.run_sc(self.exe("good"), "other").split("\n")
        self.assertEqual(out[0], "fd1 r=0")
        self.assertEqual(out[1], "notstanding r=0")
        self.assertEqual(out[3], "left r=1 ans=4")

    def test_the_counts_are_printed_on_one_line_of_their_own_and_the_buffer_is_emptied(self):
        self.assertEqual(self.run_sc(self.exe("good"), "print").split("\n"), ["BOX-KEYS: keys-handed=3 keys-dropped=2 ready=1", "count=0", ""])

    def test_plants_each_edit_of_the_part_s_own_text_is_red_by_the_same_driver(self):
        good = self.region
        cases = (
            ("an overwrite: a full buffer takes the new form over the oldest", "    if (!standing || k->count >= SH1_P5K_CAP) { k->dropped++; return 0; }\n",
             "    if (!standing) { k->dropped++; return 0; }\n    if (k->count >= SH1_P5K_CAP) { k->head = (k->head + 1u) % SH1_P5K_CAP; k->count--; }\n", "burst"),
            ("no drop is counted", "    if (!standing || k->count >= SH1_P5K_CAP) { k->dropped++; return 0; }\n", "    if (!standing || k->count >= SH1_P5K_CAP) { return 0; }\n", "burst"),
            ("a form is put with no program waiting", "    if (!standing || k->count >= SH1_P5K_CAP)", "    if (k->count >= SH1_P5K_CAP)", "noprog"),
            ("a form of another marker is put", "    if (m != SH1_P5K_KEY_MARK && m != SH1_P5K_READY_MARK) { k->dropped++; return 0; }\n", "", "marks"),
            ("a short read answered 0", "    if (a2 < 4u) { *ans = (uint64_t)(-22); return 1; }", "    if (a2 < 4u) { *ans = 0; return 1; }", "read"),
            ("a read that gives all it holds whatever it was asked", "while (k->count != 0 && n + 4u <= a2) {", "while (k->count != 0) {", "read"),
            ("the end of input when the box ends before the first form", "    if (!h->alive && k->count == 0) { return 0; }\n", "", "other"),
            ("the turn not ended by a handed form", "    if (put != 0) { h->end_req = 1; }", "    if (put != 0) { h->end_req = 0; }", "burst"),
        )
        for name, old, new, sc in cases:
            self.assertEqual(good.count(old), 1, name)
            planted = good.replace(old, new)
            exe = self.exe("plant%d" % abs(hash(name)), region=planted)
            self.assertNotEqual(self.run_sc(exe, sc), self.run_sc(self.exe("good"), sc), "not red: " + name)

    def test_the_two_lab_switches_compile_and_change_the_handed_counts(self):
        good = self.run_sc(self.exe("good"), "noprog")
        once = self.run_sc(self.exe("good"), "once")
        self.assertEqual(once.split("\n")[0], "handed=1 dropped=0 count=1 end_req=1")
        burst = self.run_sc(self.exe("pburst", defs=["-DPLANT_P5K_BURST"]), "once").split("\n")
        self.assertEqual(burst[0], "handed=64 dropped=36 count=64 end_req=1", "the burst plant: the first key makes 100 forms in one turn")
        self.assertEqual(burst[1].split(), ["%x" % (0x100 + i) for i in range(64)], "in order, none overwrites")
        self.assertEqual(self.run_sc(self.exe("pnoprog", defs=["-DPLANT_P5K_NO_PROGRAM"]), "noprog").split("\n")[0], "handed=0 dropped=6 count=0 end_req=0")
        self.assertEqual(self.run_sc(self.exe("pnoprog2", defs=["-DPLANT_P5K_NO_PROGRAM"]), "ready").split("\n")[0], "handed=0 dropped=1 ready=1 count=1", "the ready form is handed, the key forms are dropped")
        self.assertEqual(good.strip(), "handed=0 dropped=6 count=0 end_req=0")


class TestTheObjects(unittest.TestCase):
    """THE BODY's OBJECTS BUILT WITH ITS OWN FLAGS: vmx.o gains no static datum, box_run's frame stays small with part A's, every file of the part compiles clean, each lab switch changes the object."""

    @classmethod
    def setUpClass(cls):
        if not (shutil.which("gcc") and shutil.which("nm") and shutil.which("objdump") and shutil.which("size")):
            raise unittest.SkipTest("SKIP NO-TOOLS: a host compiler and binutils are needed")
        cls.tmp = tempfile.mkdtemp(prefix="p5k-obj-")
        cls.cc = ["gcc"] + _flags()

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp, ignore_errors=True)

    def build(self, rel, name, defs=(), src=None):
        out = os.path.join(self.tmp, name + ".o")
        path = os.path.join(BODY, rel)
        if src is not None:
            path = os.path.join(self.tmp, name + ".c")
            with open(path, "w") as f:
                f.write(src)
        r = subprocess.run(self.cc + list(defs) + ["-c", path, "-o", out], capture_output=True, timeout=300)
        return r, out

    def frame(self, obj):
        dis = subprocess.run(["objdump", "-d", "--no-show-raw-insn", obj], capture_output=True, timeout=120).stdout.decode()
        m = re.search(r"<box_run>:\n(?:.*\n)*?\s+[0-9a-f]+:\s+sub\s+\$0x([0-9a-f]+),%rsp", dis)
        return int(m.group(1), 16) if m else None

    def test_vmx_o_adds_no_static_datum_and_box_run_s_frame_with_part_a_s_grows_by_less_than_256_bytes(self):
        r, obj = self.build("vmx.c", "vmx")
        self.assertEqual(r.returncode, 0, r.stderr.decode())
        base = _git_show("src/awigos/body/vmx.c")
        r0, obj0 = self.build("vmx.c", "vmx0", src=base)
        self.assertEqual(r0.returncode, 0, r0.stderr.decode())

        def statics(o):
            nm = subprocess.run(["nm", "-S", o], capture_output=True).stdout.decode()
            return sorted((n, sz) for _a, sz, t, n in re.findall(r"^([0-9a-f]+) ([0-9a-f]+) ([A-Za-z]) (\S+)$", nm, re.M) if t in "bBdD")
        self.assertEqual(statics(obj), statics(obj0), "the same static data, the same sizes")
        a, b = self.frame(obj), self.frame(obj0)
        self.assertIsNotNone(a)
        self.assertLess(a - b, 256, "box_run's frame grew by %d bytes (parts A and C together)" % (a - b))
        nm = subprocess.run(["nm", obj], capture_output=True).stdout.decode()
        for sym in ("sh1_p5k_hand", "sh1_p5k_cls", "g_guest_standing"):
            self.assertRegex(nm, r"(?m) U %s$" % sym, sym + ": the part reaches it by one extern and defines no second copy")
        self.assertNotRegex(nm, r"(?m) [TtDdBb] sh1_p5k", "vmx.o defines none of serve.c's names")

    def test_each_file_of_the_part_compiles_with_the_floors_defines_and_no_warning_names_the_part(self):
        for rel in ("vmx.c", "serve.c"):
            r, _ = self.build(rel, "f-" + rel[:-2], INTERP_DEFS)
            self.assertEqual(r.returncode, 0, rel + ": " + r.stderr.decode()[-1500:])
            self.assertNotRegex(r.stderr.decode(), r"p5k", rel + ": a diagnostic names the part")

    def test_each_lab_switch_compiles_and_changes_the_object_and_stands_only_in_serve_c(self):
        r, obj = self.build("serve.c", "srv-prod", INTERP_DEFS)
        self.assertEqual(r.returncode, 0)
        prod = open(obj, "rb").read()
        for name in ("PLANT_P5K_NO_PROGRAM", "PLANT_P5K_BURST"):
            r, o = self.build("serve.c", "srv-" + name, INTERP_DEFS + ["-D" + name])
            self.assertEqual(r.returncode, 0, name + ": " + r.stderr.decode()[-800:])
            self.assertNotEqual(open(o, "rb").read(), prod, name + ": the switch changes the object")


class TestTheInit(unittest.TestCase):
    """THE READER (THE DESIGN (1)): the init's one duty after the loads; read from the source, compiled with the stick's own flags, each rule shown able to fail."""

    def setUp(self):
        self.src = _read(INIT_C)
        self.code = re.sub(r"/\*.*?\*/", "", self.src, flags=re.S)

    def test_the_reader_waits_for_the_node_with_no_cap_writes_the_ready_form_once_and_keeps_type_1_only(self):
        body = self.code[self.code.index("static void read_keys"):self.code.index("static char cfg[")]
        self.assertIn('"/dev/input/event0"', body)
        self.assertEqual(body.count("key_out(0, 0, 0x52)"), 1)
        self.assertIn("if (ty == 1) { key_out(cd, (unsigned)v, 0x4B); }", body)
        self.assertNotRegex(body, r"waited|ms\s*[<>]=?\s*\d{3}|poll|ioctl", "no time cap, no poll")
        self.assertRegex(body, r"for \(;;\) \{ fd = \(int\)sc\(2, \(long\)\"/dev/input/event0\"")
        self.assertLess(self.code.index("sc(172, 3"), self.code.index("read_keys()"), "iopl(3) first")
        self.assertIn("if (uart_ok) { read_keys(); }", self.code, "the reader runs only where iopl took")

    def test_one_32_bit_write_carries_the_code_as_two_bytes_the_value_as_one_and_the_marker(self):
        fn = re.search(r"static void key_out\(.*?\n}\n", self.code, re.S).group(0)
        self.assertIn("(code & 0xFFFFu) | ((value & 0xFFu) << 16) | (marker << 24)", fn)
        self.assertIn("outl", fn)
        self.assertEqual(self.code.count("outl"), 1)

    def test_nothing_of_a_key_goes_to_the_uart_in_the_reader(self):
        body = self.code[self.code.index("static void read_keys"):self.code.index("static char cfg[")]
        for w in ("out(", "outn(", "lflush(", "dec(", "0x3f8"):
            self.assertNotIn(w, body.replace("key_out(", "KO("), w)

    def test_the_part_builds_with_the_sticks_flags_and_no_loader_line_is_changed(self):
        if not shutil.which("gcc"):
            self.skipTest("SKIP NO-TOOLS")
        tmp = tempfile.mkdtemp(prefix="p5k-init-")
        try:
            r = subprocess.run(["gcc", "-static", "-nostdlib", "-O2", "-fno-pie", "-no-pie", "-fno-stack-protector", "-fno-asynchronous-unwind-tables", "-fno-tree-loop-distribute-patterns", "-fno-builtin",
                                "-Wall", "-Werror", "-s", "-o", os.path.join(tmp, "init.elf"), INIT_C], capture_output=True, timeout=120)
            self.assertEqual(r.returncode, 0, r.stderr.decode())
        finally:
            shutil.rmtree(tmp, ignore_errors=True)
        start = _git_show("tools/probe/box/init.c", START)
        for ln in start.split("\n"):
            if "H3-LOAD" in ln or "H3-STAND" in ln or "finit_module" in ln:
                self.assertIn(ln, self.src, "a loader line of part B stands: " + ln[:60])


class TestTheProgram(unittest.TestCase):
    """THE ONE PROGRAM's CLASS K: named by the form the ledger script imports; over pipes it reads the events the part hands, prints its first line at the ready form and its last line with the counts."""

    def setUp(self):
        if ROOT not in sys.path:
            sys.path.insert(0, ROOT)
        from tests.fixtures.sh1_p5t_turns import turns_program as tp
        self.tp = tp

    def feed(self, data, n=6, runmod=None):
        r, w = os.pipe()
        os.write(w, data)
        os.close(w)
        said = []
        res = self.tp.run_k(n, r, runmod=runmod or os.path.join(FIXT, "turns_program.py"), say=said.append)
        os.close(r)
        return res, said

    @staticmethod
    def evs(*items):
        return b"".join(bytes([c & 255, c >> 8, v, m]) for c, v, m in items)

    def test_the_names_the_run_mode_would_read_load_and_name_one_test_each(self):
        for name in ("ProgramK0", "ProgramK6", "ProgramK64", "ProgramK200", "ProgramK2000"):
            suite = unittest.TestLoader().loadTestsFromName(RUNMOD % name)
            self.assertEqual(suite.countTestCases(), 1, name)

    def test_it_prints_its_first_line_at_the_ready_form_and_counts_the_key_events_after_it(self):
        data = self.evs((0, 0, 0x52), (0x1E, 1, 0x4B), (0x1E, 0, 0x4B), (0x1F, 1, 0x4B), (0x1F, 0, 0x4B), (0x1C, 1, 0x4B), (0x1C, 0, 0x4B))
        (events, code, value, bad, reads, rm, jumps), said = self.feed(data)
        self.assertEqual((events, code, value, bad, rm), (6, 0x1C, 0, 0, True))
        self.assertEqual(said, ["P5K-PROGRAM-K ready"])

    def test_it_ends_at_the_end_of_input_and_counts_a_marker_that_is_no_form_a_first_event_that_is_no_ready_form_and_a_partial_event_as_bad(self):
        (e, _c, _v, bad, _r, _rm, _j), said = self.feed(self.evs((0, 0, 0x52), (0x1E, 1, 0x4B)))
        self.assertEqual((e, bad), (1, 0))
        for data in (self.evs((0, 0, 0x52), (0x1E, 1, 0x41)), self.evs((0x1E, 1, 0x4B), (0, 0, 0x52)), self.evs((0, 0, 0x52)) + b"\x01\x02"):
            res, _s = self.feed(data)
            self.assertGreater(res[3], 0, data)
        res, said = self.feed(b"tests.fixtures.sh1_p5t_turns.turns_program.ProgramK6\n")
        self.assertGreater(res[3], 0, "the bytes of a served file are bad events")
        self.assertEqual(said, [])

    def test_it_counts_a_code_that_is_not_the_one_after_the_last_as_a_jump_so_the_burst_check_reads_the_order(self):
        res, _s = self.feed(self.evs((0, 0, 0x52), (0x100, 1, 0x4B), (0x101, 1, 0x4B), (0x102, 1, 0x4B)), n=3)
        self.assertEqual(res[6], 0)
        res, _s = self.feed(self.evs((0, 0, 0x52), (0x100, 1, 0x4B), (0x101, 1, 0x4B), (0x120, 1, 0x4B)), n=3)
        self.assertEqual(res[6], 1)

    def test_it_reads_the_served_file_once_before_its_first_read_of_fd_0(self):
        res, _s = self.feed(self.evs((0, 0, 0x52)), runmod=os.path.join(FIXT, "no-such-file"))
        self.assertFalse(res[5])


class TestTheVerdicts(unittest.TestCase):
    """THE BOOTS' VERDICTS, over a good serial and over the serial with one thing moved: each verdict can fail."""

    BEGIN = "BOX-SET: begin x\nBOX-SET: class=KEY kind=device space=port range=0x0000000000000b00-0x0000000000000b00 what=x\nBOX-SET: end\nBOX-START: linux guest entry, stop window 20 s\n"
    ROWS = ("BOX-ROW: seq=0x00000000 reason=0x0000001e addr=0x0000000000000b00 dir=OUT size=4 value=0x0000000000000000 verdict=SERVED sig=0 chain=0\n"
            + "".join("BOX-ROW: seq=0x%08x reason=0x00000001 addr=0x0000000000000000 dir=NONE size=0 value=0x0000000000000000 verdict=SERVED sig=0 chain=0\n" % i for i in range(1, 3)))
    GOOD = (BEGIN + "LEDGER-RUN-BEGIN x\nP5K-PROGRAM-K ready\nP5K-PROGRAM-K events=6 last=0x001c/0 bad=0 reads=3 runmod=True jumps=2\nLEDGER-RESULT OK ran=1 failures=0 errors=0 skipped=0\n"
            + ROWS + "BOX-CLASS: CPUID kind=cpu exits=3 first=1\nBOX-CLASS: KEY-OUT kind=device exits=6 first=4\nBOX-END: exits=12 served=3 refused=0\n"
            "BOX-POOL: free frames before=0x00001000 after=0x00001000\nP3M4E-FINAL: virtual-line=11 host-vectors=9 vectors-counted=9\nBOX: guest stopped (the program ended)\nBOX-TURNS: turns=4\nBOX-KEYS: keys-handed=6 keys-dropped=0 ready=1\n")

    def test_the_road_verdict_passes_the_good_serial_and_each_missing_thing_reds_it(self):
        self.assertEqual(road_verdict(self.GOOD), [])
        for old, new in (("events=6 last=0x001c/0", "events=5 last=0x001c/0"), ("last=0x001c/0", "last=0x001c/1"), ("bad=0", "bad=1"), ("runmod=True", "runmod=False"),
                         ("keys-handed=6", "keys-handed=5"), ("keys-dropped=0", "keys-dropped=1"), ("ready=1", "ready=2"), ("P5K-PROGRAM-K ready\n", ""),
                         ("exits=6 first=4", "exits=5 first=4"), ("BOX-END: exits=12", "BOX-END: exits=13"), ("BOX-SET: begin x\n", "BOX-SET: begin x\nBOX-SET: begin x\n"),
                         ("value=0x0000000000000000 verdict=SERVED sig=0 chain=0\nBOX-ROW: seq=0x00000001", "value=0x4b1e000100000000 verdict=SERVED sig=0 chain=0\nBOX-ROW: seq=0x00000001"),
                         ("class=KEY kind=device space=port", "class=OTHER kind=device space=port"), ("BOX-TURNS: turns=4\n", "BOX-TURNS: turns=4\nBOX-IRQ-DEV: line=11 host-received=3\n")):
            self.assertNotEqual(road_verdict(self.GOOD.replace(old, new)), [], old)
        self.assertNotEqual(road_verdict(self.GOOD + "H3-KEY code=30\n"), [])

    def test_the_ended_verdict_reds_a_ceiling_and_the_pool_verdict_reds_a_leaked_frame(self):
        self.assertEqual(ended_verdict({"ended": "marker", "elapsed": 5.0}), [])
        self.assertNotEqual(ended_verdict({"ended": "ceiling", "elapsed": 1661.0}), [])
        a = "FRAME-POOL-FREE-AT-EXIT: 0x00001961\n"
        self.assertEqual(pool_verdict(a, a), [])
        self.assertNotEqual(pool_verdict(a, a.replace("1961", "1960")), [])
        self.assertNotEqual(pool_verdict(a, ""), [])
        self.assertEqual(progress_of("P5K-PROGRAM-K progress events=100\nP5K-PROGRAM-K progress events=200\n"), 200)
        self.assertEqual(progress_of(""), 0)

    def test_the_program_line_is_found_behind_unittests_own_prefix_and_a_standing_box_s_pool_is_not_equal_before_and_after(self):
        s = self.GOOD.replace("P5K-PROGRAM-K events=", "test_x (m.ProgramK6.test_x) ... P5K-PROGRAM-K events=").replace("\nP5K-PROGRAM-K ready\n", "\ntest_x (m.ProgramK6.test_x) ... P5K-PROGRAM-K ready\n")
        self.assertEqual(road_verdict(s), [])
        self.assertEqual(road_verdict(self.GOOD.replace("before=0x00001000", "before=0x0000a42e")), [], "a standing box's before and after differ: the program runs between them")
        self.assertNotEqual(road_verdict(self.GOOD + "BOX-POOL: free frames before=0x00001000 after=0x00001000\n"), [])

    def test_the_wired_verdict_is_silent_on_the_message_road_and_reds_a_wired_line(self):
        self.assertEqual(wired_verdict(self.GOOD), [])
        self.assertNotEqual(wired_verdict(self.GOOD + "BOX-IRQ-DEV: line=11 host-received=3 injected=3 handled=3\n"), [])

    def test_the_message_verdict_reds_host_vectors_not_above_the_controls_and_an_absent_line(self):
        ctl = self.GOOD.replace("host-vectors=9", "host-vectors=4")
        self.assertEqual(rode_messages(self.GOOD, ctl), [])
        self.assertNotEqual(rode_messages(ctl, self.GOOD), [])
        self.assertNotEqual(rode_messages(self.GOOD, self.GOOD), [])
        self.assertNotEqual(rode_messages(self.GOOD, "no line\n"), [])

    def test_the_shown_verdict_reds_a_key_on_the_serial_and_a_key_value_in_the_trail(self):
        self.assertEqual(shown_verdict(self.GOOD), [])
        self.assertNotEqual(shown_verdict(self.GOOD + "KEYSHOWN 30\n"), [])
        self.assertNotEqual(shown_verdict(self.GOOD + "GCON: key code=30\n"), [])
        self.assertNotEqual(shown_verdict(self.GOOD.replace("seq=0x00000000 reason=0x0000001e addr=0x0000000000000b00 dir=OUT size=4 value=0x0000000000000000", "seq=0x00000000 reason=0x0000001e addr=0x0000000000000b00 dir=OUT size=4 value=0x000000004b1e0001")), [])

    def test_the_trail_verdict_reds_a_row_for_each_key(self):
        more = self.GOOD.replace("BOX-CLASS: CPUID", self.ROWS.split("\n")[0] + "\nBOX-CLASS: CPUID")
        self.assertEqual(rows_equal(self.GOOD, self.GOOD), [])
        self.assertNotEqual(rows_equal(more, self.GOOD), [])

    def test_the_drop_verdicts_red_an_overwrite_an_uncounted_drop_and_a_key_handed_to_no_program(self):
        b = self.GOOD.replace("keys-handed=6 keys-dropped=0", "keys-handed=64 keys-dropped=36").replace("events=6 last=0x001c/0 bad=0 reads=3 runmod=True jumps=2", "events=64 last=0x013f/1 bad=0 reads=3 runmod=True jumps=0")
        self.assertEqual(burst_verdict(b), [])
        for old, new in (("keys-dropped=36", "keys-dropped=35"), ("keys-handed=64", "keys-handed=65"), ("events=64", "events=63"), ("jumps=0", "jumps=3"), ("bad=0", "bad=1")):
            self.assertNotEqual(burst_verdict(b.replace(old, new)), [], old)
        n = self.GOOD.replace("keys-handed=6 keys-dropped=0", "keys-handed=0 keys-dropped=6").replace("events=6 last=0x001c/0", "events=0 last=0x0000/0")
        self.assertEqual(noprog_verdict(n), [])
        self.assertNotEqual(noprog_verdict(n.replace("keys-handed=0", "keys-handed=1")), [])
        self.assertNotEqual(noprog_verdict(n.replace("keys-dropped=6", "keys-dropped=2")), [])

    def test_the_idle_verdict_reds_the_window_ending_the_guest_and_the_kept_verdict_reds_a_standing_guest_line(self):
        self.assertEqual(idle_verdict(self.GOOD), [])
        self.assertNotEqual(idle_verdict(self.GOOD + "BOX: guest stopped (no guest exit for window)\n"), [])
        table = "".join("BOX-SET: class=PIC kind=device space=port range=0x%d what=x\n" % i for i in range(16))
        self.assertEqual(kept_verdict(table), [])
        self.assertNotEqual(kept_verdict(table + "BOX-SET: class=KEY kind=device space=port\n"), [])
        self.assertNotEqual(kept_verdict(table.replace("class=PIC", "class=UART", 1) + "BOX-TURNS: turns=1\n"), [])
        self.assertNotEqual(kept_verdict(table.split("\n", 1)[1]), [])


K10_EVD = os.path.join(ROOT, "planning", "evidence", "AWIG-SH1-K10-THE-TWO-KEPT-SERIAL-CASES-OF-THE-KEY-ROAD-READ-KEPT-GREEN-WINDOWS-V1")      # AWIG-SH1 K10: the folder of the one boot of the plant 7 shape WITH the word
K10_TAG = "p7-word"
K3_SLOW_WINDOW = os.path.join(ROOT, "planning", "evidence", "AWIG-SH1-K3-THE-BODY-RAISES-THE-BOXS-LINE-FROM-THE-CONTROLLERS-OWN-OWED-INTERRUPT-V1", "acceptance", "slow-t1", "serial-k3slow.txt")      # AWIG-SH1 K10: K3's kept green window of 100 keys


class TestTheKeptSerials(unittest.TestCase):
    """THE LAB's FIRST RUN, kept in the evidence folder (the gating windows of 22 Nov): the verdict functions read the real serials, so a verdict that reds a good boot is found on the host. Each serial names its own ending on its first line.
    AWIG-SH1 K10: the two cases that read old serials of the fault K3 and K5 mended now read kept green windows, each property kept: the 100-key case reads K3's slow window; the plant 7 case reads the one boot of its own shape
    (the word kept, no lab flag) that the guest case TestThePlant7ShapeWithTheWordInTheGuest keeps in K10_EVD. The old serials shown100 and p7-wired stay in the P5K folder as the kept figures of the old fault and are read by no test."""
    EVD = os.path.join(ROOT, "planning", "evidence", "AWIG-SH1-P5K-THE-KEY-ROAD-THE-BOXED-LINUX-HANDS-EACH-KEY-TO-THE-SLOTS-FD-0-V3")

    def ser_at(self, path):
        if not os.path.exists(path):
            self.skipTest("SKIP: the kept serial %s is not in this checkout" % os.path.basename(path))
        with open(path, encoding="utf-8", errors="replace") as f:
            head, _, body = f.read().partition("\n")
        self.assertIn("ended=marker", head, "the boot ended by its own marker")
        return body

    def ser(self, tag):
        return self.ser_at(os.path.join(self.EVD, "serial-%s.txt" % tag))

    def test_the_road_boot_and_its_control_pass_the_road_the_message_and_the_pool_verdicts(self):
        s, c = self.ser("road"), self.ser("road-control")
        self.assertEqual(road_verdict(s), [])
        self.assertEqual(rode_messages(s, c), [])
        self.assertEqual(pool_verdict(s, c), [])

    def test_the_100_key_boot_and_the_idle_boot_pass(self):
        n = 100
        self.assertEqual(road_verdict(self.ser_at(K3_SLOW_WINDOW), events=2 * n, last=(distinct_code_of_send(n), 0)), [], "K3's slow window: n keys sent and taken, the last key the n-th of the distinct list")
        self.assertEqual(idle_verdict(self.ser("idle")), [])

    def test_the_first_plant_7_boot_was_no_old_wire_it_carried_the_word_and_was_switched_over(self):
        """the one boot of the plant 7 shape WITH the word (no lab flag), kept by the guest case in K10_EVD: its serial names no wired line, carries the word, and the switch-over closed the line the box had wired."""
        s = self.ser_at(os.path.join(K10_EVD, "serial-%s.txt" % K10_TAG))
        self.assertEqual(wired_verdict(s), [])
        self.assertIn("awigos_msi=on", s)
        self.assertIn("legacy-line=closed (every presented function is switched)", s)

    def test_the_two_lab_builds_pass_their_drop_verdicts(self):
        self.assertEqual(burst_verdict(self.ser("burst")), [])
        self.assertEqual(noprog_verdict(self.ser("noprog")), [])


# ═══════════════════════════ GUEST HALF ═══════════════════════════
WD = "/tmp/p5k-box"                      # the guest's scratch folder of this module (removed at tearDownModule unless AWIGOS_P5K_KEEP=1)
_DRV = {}
_FACT = {}
_BOOTS = {}


def _keep():
    return os.environ.get("AWIGOS_P5K_KEEP") == "1"


def _selected(name):
    sel = os.environ.get("AWIGOS_P5K_CLASSES")
    return sel is None or name in [s.strip() for s in sel.split(",")]


def _driver():
    if "m" not in _DRV:
        spec = importlib.util.spec_from_file_location("_p3e_driver_for_p5k", os.path.join(HERE, "test_c9_p3e_a_linux_kernel_runs_in_the_box.py"))
        m = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(m)
        m._WD = WD
        m._QEMU = m._QEMU.replace("-m 256", "-m %d" % MEM_MIB)
        assert "-m %d" % MEM_MIB in m._QEMU, "the P3e line's own -m was not found to set"
        _DRV["m"] = m
    return _DRV["m"]


def g(cmd, timeout=300, data=None):
    r = _driver()._ssh(cmd, timeout=timeout, data=data)
    return r.returncode, r.stdout.decode(errors="replace"), r.stderr.decode(errors="replace")


def _mem_wait():
    """the boot clause: host MemAvailable at or above 1.5 GiB at the moment of each boot (waits, never stacks); a seat's hold of the lab guest read the floor before it started the guest (AWIGOS_P5K_HELD=1)."""
    if os.environ.get("AWIGOS_P5K_HELD") == "1":
        return 0
    t0 = time.time()
    while True:
        with open("/proc/meminfo") as f:
            kb = [int(ln.split()[1]) for ln in f if ln.startswith("MemAvailable")][0]
        if kb >= 1572864:
            return kb
        if time.time() - t0 > 3600:
            raise AssertionError("host MemAvailable %d kB stayed under the floor for an hour" % kb)
        time.sleep(20)


def _seed():
    """the guest's clean tree: p3e's seed (src and two fixtures), then tools/probe and this part's program folder."""
    if "seeded" in _FACT:
        return
    d = _driver()
    if _keep() and "HAVE" in g("test -f %s/clean/tools/probe/mkseg.py && test -f %s/clean/tools/probe/box/build-worker.sh && test -d %s/clean/tests/fixtures/sh1_p5t_turns && echo HAVE" % (WD, WD, WD))[1]:
        d._SEEDED["done"] = True
        _FACT["seeded"] = True
        return
    d._seed()
    data = subprocess.run(["tar", "-czf", "-", "--exclude=__pycache__", "-C", ROOT, "tools/probe", "tests/fixtures/sh1_p5t_turns"], capture_output=True, timeout=60, check=True).stdout
    rc, out, err = g("mkdir -p %s/clean %s/tmp && tar -xzf - -C %s/clean" % (WD, WD, WD), data=data)
    assert rc == 0, err
    _FACT["seeded"] = True


def _scratch_tree(tag, edits):
    """a copy of the clean tree with source edits applied in the guest (the scratch bodies and the scratch init: edits of the copy only, never the repo). edits: [(path under the tree, old, new)], each old found exactly once."""
    _seed()
    dst = "%s/clean-%s" % (WD, tag)
    if "HAVE" in g("test -d %s && echo HAVE" % dst)[1]:
        return dst
    rc, out, err = g("rm -rf %s && cp -a %s/clean %s" % (dst, WD, dst))
    assert rc == 0, err
    for rel, old, new in edits:
        script = ("import sys\np = %r\ns = open(p).read()\nold, new = %r, %r\nassert s.count(old) == 1, 'edit target found %%d times' %% s.count(old)\nopen(p, 'w').write(s.replace(old, new))\n" % ("%s/%s" % (dst, rel), old, new))
        rc, out, err = g("python3 -", data=script.encode())
        assert rc == 0, out + err
    return dst


def ledger_out(tag, fault, tree):
    """the LEDGER body build (the stick's own: sealed image, core, the program's run mode) into WD/out-<tag>; cached."""
    key = "out-" + tag
    if key in _FACT:
        return _FACT[key]
    out = "%s/%s" % (WD, key)
    if not (_keep() and "HAVE" in g("test -f %s/body.img && test -f %s/sealed.img && echo HAVE" % (out, out))[1]):
        rc, o, e = g("cd %s/src/awigos && LEDGER=1 bash body/build.sh body %s '%s' > %s.log 2>&1" % (tree, out, fault, out), timeout=3000)
        if rc != 0:
            raise AssertionError("guest LEDGER build (%s) failed:\n%s" % (tag, g("tail -60 %s.log" % out)[1]))
    _FACT[key] = (out, tree)
    return _FACT[key]


def stick_parts(out_src, runmod, tag):
    """the probe tree that carries the program, with /rec/runmod naming the class, and its segment (the stick's own two commands, tools/probe/make-stick.sh steps 3 and 4)."""
    out, src_root = out_src
    pt, seg = "%s/pt-%s.img" % (WD, tag), "%s/seg-%s.img" % (WD, tag)
    if not (_keep() and "HAVE" in g("test -f %s && test -f %s && echo HAVE" % (pt, seg))[1]):
        rc, o, e = g("cd %s && TMPDIR=%s/tmp AWIGOS_PROBETREE=1 AWIGOS_RUNMOD=%s PYTHONPATH=src python3 src/awigos/body/mkdisk.py %s" % (src_root, WD, runmod, pt), timeout=900)
        assert rc == 0, o + e
        rc, o, e = g("cd %s && TMPDIR=%s/tmp PYTHONPATH=src python3 tools/probe/mkseg.py %s %s/core.img %s/sealed.img %s" % (src_root, WD, seg, out, out, pt), timeout=900)
        assert rc == 0, o + e
    return pt, seg


def worker(tag, tree):
    """part B's worker (build-worker.sh, with the keys' reader) built in the guest from `tree`; returns (its path, its sha256 read in the guest)."""
    key = "worker-" + tag
    if key in _FACT:
        return _FACT[key]
    rc, o, e = g("cd %s && bash tools/probe/box/build-worker.sh %s/%s" % (tree, WD, key), timeout=600)
    assert rc == 0, o + e
    path = "%s/%s/box-worker.img" % (WD, key)
    sha = g("sha256sum %s | cut -d' ' -f1" % path)[1].strip()
    assert re.match(r"^[0-9a-f]{64}$", sha), sha
    _FACT[key] = (path, sha)
    return _FACT[key]


SENDER_PY = """import socket, sys, time
sock, keys, pause, first = sys.argv[1], sys.argv[2].split(","), float(sys.argv[3]), float(sys.argv[4])
s = socket.socket(socket.AF_UNIX)
s.connect(sock)
time.sleep(0.3)
s.recv(4096)
time.sleep(first)
s.settimeout(0.05)
for k in keys:
    s.send(("sendkey %s\\n" % k).encode())
    time.sleep(pause)
    try:
        s.recv(4096)
    except Exception:
        pass
print("KEYS-SENT n=%d" % len(keys))
"""


def keys_of_n(n):
    """n keys, a and s in turn (a key is a sendkey: its down and its up, two events)."""
    return ["a" if i % 2 == 0 else "s" for i in range(n)]


# ═══ THE KEYS' MEASURE, SECOND TEXT (AWIG-SH1 K6; planning/exec/AWIG-SH1-K6-EACH-TAKEN-KEY-IS-NAMED-AS-THE-SENT-KEY-IT-IS-NEVER-PLACED-BY-COUNT-V2.md): each taken key is NAMED as the sent key it is, never placed by count ═══
_DISTINCT = []


def distinct_keys():
    """THE 26 LETTERS, each as (the name the sender sends, its Linux code), in the order of experiment/shell/shell_keys.py's PRINTING table (that file is read here, once; no name and no code is typed in this file). The file sets sys.dont_write_bytecode when it loads: the flag is put back."""
    if not _DISTINCT:
        keep = sys.dont_write_bytecode
        try:
            spec = importlib.util.spec_from_file_location("sh1_k6_shell_keys", os.path.join(ROOT, "experiment", "shell", "shell_keys.py"))
            mod = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(mod)
        finally:
            sys.dont_write_bytecode = keep
        _DISTINCT.extend((plain, code) for _name, code, plain, _shifted in mod.PRINTING if len(plain) == 1 and plain.isalpha())
    return list(_DISTINCT)


def distinct_keys_of_n(n):
    """n keys named after the 26 letters in turn (the sends of the windows that run the keyed class): send j (1-based) is the letter j - 1 places along, wrapping after the 26th, so a letter's code names one send in every 26."""
    dk = distinct_keys()
    return [dk[i % len(dk)][0] for i in range(n)]


def distinct_code_of_send(j):
    """the code of send j (1-based) of distinct_keys_of_n."""
    dk = distinct_keys()
    return dk[(j - 1) % len(dk)][1]


# ═══ THE KEY ROAD's TIME, MEASURED (AWIG-SH1 P5KM; planning/exec/AWIG-SH1-P5KM-THE-KEY-ROADS-TIME-MEASURED-IN-A-LAB-ONLY-BUILD-V2.md): the waiting sender, the measure's verdict and table ═══
SENDER_WAIT_TEXT = """import re, socket, sys, time
sock, keys, pause, first = sys.argv[1], sys.argv[2].split(","), float(sys.argv[3]), float(sys.argv[4])
serial = sock.replace("mon-", "serial-").replace(".sock", ".txt")
WAIT = @WAIT@
K_RE = re.compile(rb"(?:^|[^A-Za-z0-9_])K (\\d+)$")
s = socket.socket(socket.AF_UNIX)
s.connect(sock)
time.sleep(0.3)
s.recv(4096)
time.sleep(first)
s.settimeout(0.05)
state = {"off": 0, "buf": b"", "top": 0}


def poll():
    with open(serial, "rb") as f:
        f.seek(state["off"])
        d = f.read()
    state["off"] += len(d)
    parts = (state["buf"] + d).split(b"\\n")
    state["buf"] = parts[-1]
    for ln in parts[:-1]:
        m = K_RE.search(ln.rstrip(b"\\r"))
        if m:
            state["top"] = max(state["top"], int(m.group(1)))


lost, times = [], []
for i, k in enumerate(keys, 1):
    poll()
    want = state["top"] + 1
    t0 = time.time()
    s.send(("sendkey %s\\n" % k).encode())
    got = None
    while time.time() - t0 < WAIT:
        poll()
        if state["top"] >= want:
            got = time.time() - t0
            break
        time.sleep(0.02)
    try:
        s.recv(4096)
    except Exception:
        pass
    if got is None:
        lost.append(i)
        times.append("lost")
    else:
        times.append("%.2f" % got)
    time.sleep(pause)
print("KEYS-SENT n=%d taken=%d lost=%s times=%s" % (len(keys), len(keys) - len(lost), ",".join(str(x) for x in lost) or "none", ",".join(times)))
"""


def sender_wait_text(wait_s):
    """the waiting sender's text: it sends the next key only when the program's line 'K <n>' for the last one stands in the boot's serial (read from the file beside the monitor's socket), at most wait_s a key; a key with no such line in that time is counted lost, named, and the next is sent."""
    return SENDER_WAIT_TEXT.replace("@WAIT@", repr(float(wait_s)))


SENDER_WAIT_PY = sender_wait_text(KEY_WAIT_S)


def _sender_of(sender):
    """(its file name in the guest, its text): the kept sender by its kept name, any other by a name of its own, so a second text never overwrites the first."""
    if sender is None:
        return "sender.py", SENDER_PY
    return "sender-%s.py" % hashlib.sha256(sender.encode()).hexdigest()[:8], sender


def measure_ceiling(keys, first_wait):
    """the measure window's wait, DERIVED: the base, the first wait, each key at the sender's most, and 60 s."""
    return int(BOOT_BASE_S + first_wait + len(keys) * KEY_WAIT_S + 60)


MEASURE_FIELDS = ("forms", "drops", "turns-timer", "turns-form", "turns-stop", "turns-other", "wall-tsc", "run-tsc", "idle-tsc", "dvx-polls", "dvx-takes", "p3m4b-polls", "p3m4b-takes", "idle-waits", "exits")
MEASURE_RE = re.compile(r"^P5K-MEASURE " + " ".join(r"%s=(\d+)" % f for f in MEASURE_FIELDS) + r"(?: k3-raises=(\d+)(?: k3-busy-irr=(\d+) k3-busy-isr=(\d+)(?: k3-cut=(\d+) k3-cut-line=(\d+) k3-cut-ext=(\d+)(?: k3-wait=(\d+) k3-wait-smask=(\d+) k3-wait-sserv=(\d+) k3-wait-mmask=(\d+) k3-wait-mserv=(\d+) k3-wait-if=(\d+) k3-wait-blk=(\d+) k3-wait-act=(\d+))?)?)?)?\r?$", re.M)      # AWIG-SH1 K3: the print's fields at the END: the count of the mend's raises, then (mtr :11230 M6) the passes that find the bit set with the line busy (a request pending, one in service), then (mtr :11241 M13) the exits that cut an event half delivered (any, at the box's controller line's vector, at an external interrupt's exit), then (mtr :11248 M14) the exits where the controller line stands in the slave's requests and the gate that holds it (the slave's mask, the slave's in-service, the master's mask, the master's in-service, the guest's flag, its interruptibility, its activity state); a serial of the earlier measures has none or the first only


K3_WAIT_FIELDS = ("k3-wait", "k3-wait-smask", "k3-wait-sserv", "k3-wait-mmask", "k3-wait-mserv", "k3-wait-if", "k3-wait-blk", "k3-wait-act")      # mtr :11248 M14, the print's last eight fields, after k3-cut-ext


def measure_rows(serial):
    """the body's P5K-MEASURE lines, each as a dict of its fields."""
    n = len(MEASURE_FIELDS)
    opt = lambda m, j: int(m[n + j]) if m[n + j] != "" else None
    return [dict(zip(MEASURE_FIELDS, (int(x) for x in m[:n])), **{"k3-raises": opt(m, 0), "k3-busy-irr": opt(m, 1), "k3-busy-isr": opt(m, 2), "k3-cut": opt(m, 3), "k3-cut-line": opt(m, 4), "k3-cut-ext": opt(m, 5), **dict((k, opt(m, 6 + i)) for i, k in enumerate(K3_WAIT_FIELDS))}) for m in MEASURE_RE.findall(serial)]


def measure_hz(serial):
    return [int(x) for x in re.findall(r"^P5K-MEASURE tsc-hz=(\d+)\r?$", serial, re.M)]


def key_lines(serial):
    """the numbers of the program's 'K <n>' lines, in the order they stand."""
    return [int(x) for x in re.findall(r"(?:^|[^A-Za-z0-9_])K (\d+)\r?$", serial, re.M)]


KC_RE = r"(?:^|[^A-Za-z0-9_])KC (\d+) (\d+)\r?$"      # the program's line after each 'K <n>' of the keyed class: the release's code in decimal (AWIG-SH1 K6); anchored at the end like the K reader, and 'KC ...' does not match the K reader's


def kc_lines(serial):
    """the program's 'KC <n> <code>' lines as (n, code), in the order they stand ([] where the serial has none: a kept serial from before the program named the code)."""
    return [(int(a), int(b)) for a, b in re.findall(KC_RE, serial or "", re.M)]


KE_RE = r"(?:^|[^A-Za-z0-9_])KE (\d+) (\d+) (\d+)\r?$"      # AWIG-SH1 K3 M16: the program's line for an event beyond two a key (a repeat, a second press, a release with no press): its place (the count of events taken with it), its code and its value


def ke_lines(serial):
    """the program's 'KE <place> <code> <value>' lines as (place, code, value), in the order they stand ([] where the serial has none)."""
    return [(int(a), int(b), int(c)) for a, b, c in re.findall(KE_RE, serial or "", re.M)]


def owed_events(serial, keys):
    """the events the program owes at its end: two a key; and, where the serial holds the program's 'KC' lines (the keyed class that ends at its last release and names each added event), the added events it NAMED as well (a repeat is no red by itself, M16): an event no line names is still a difference."""
    return 2 * keys + (len(ke_lines(serial)) if kc_lines(serial) else 0)


def added_events_words(serial, releases=None):
    """THE EVENTS BEYOND TWO A KEY, NAMED BY PLACE AND VALUE (AWIG-SH1 K3 M16) as one line: None where the serial holds no 'KC' line (a program that named none: the count of its end line is all there is); else each event by its place (the count of events taken with it, and the releases before it) and its value (2 a repeat of a key held down, 1 a press with a key down, 0 a release with no press)."""
    if not kc_lines(serial):
        return None
    ke = ke_lines(serial)
    if not ke:
        return "EVENTS BEYOND TWO A KEY: none named (the program printed no 'KE' line)"
    ups, seq, words = 0, 0, []
    rel = [x for x in re.findall(r"^(K \d+|KE \d+ \d+ \d+)\r?$", serial or "", re.M)]
    for ln in rel:
        if ln.startswith("K "):
            ups = int(ln[2:])
        else:
            place, code, value = (int(x) for x in ln[3:].split())
            words.append("event %d (after %d releases) code 0x%04x value %d%s" % (place, ups, code, value, " (a repeat of a key held down)" if value == 2 else (" (a press with a key already down)" if value == 1 else " (a release with no press)" if value == 0 else "")))
    return "EVENTS BEYOND TWO A KEY, NAMED BY PLACE AND VALUE (%d; a repeat is no red by itself, each key is judged by its own lag): %s" % (len(ke), "; ".join(words))


def measure_verdict(serial, keys):
    """A2 (the part's one acceptance): the program took every event (two for a key) and printed one 'K <n>' line a key in order; four P5K-MEASURE lines at forms 50, 100, 150 and 200, each with every figure and each figure not below the line before; the TSC rate once. A key with no 'K' line is a FIGURE of the sender's (it is counted in its line); here it is a problem of the window."""
    probs = []
    if len(measure_hz(serial)) != 1:
        probs.append("the tsc-hz line is printed %d times, not once" % len(measure_hz(serial)))
    rows = measure_rows(serial)
    if [r["forms"] for r in rows] != [50, 100, 150, 200]:
        probs.append("the P5K-MEASURE lines stand at forms %r, not 50, 100, 150, 200" % [r["forms"] for r in rows])
    for a, b in zip(rows, rows[1:]):
        for f in MEASURE_FIELDS:
            if b[f] < a[f]:
                probs.append("%s falls from %d to %d between the lines at forms %d and %d" % (f, a[f], b[f], a["forms"], b["forms"]))
    ks = key_lines(serial)
    if ks != list(range(1, keys + 1)):
        probs.append("the 'K <n>' lines are %d, not the numbers 1 to %d in order" % (len(ks), keys))
    kcs = kc_lines(serial)
    if kcs and [n for n, _c in kcs] != ks:
        probs.append("the 'KC <n> <code>' lines are numbered %r, not the numbers of the 'K <n>' lines %r (a line of the program naming each taken key's code stands beside each 'K' line)" % ([n for n, _c in kcs][:12], ks[:12]))
    e = ends_of(serial)
    if e is None or e[0] != owed_events(serial, keys):
        probs.append("the program's last line is %r, not %d events" % (e, owed_events(serial, keys)))
    return probs


def measure_table(serial, sent=None):
    """THE TABLE KEPT FOR THE MEND (text, no verdict): one row a P5K-MEASURE line in seconds (a TSC count over the rate printed once), the time outside the box and the idle wait DERIVED as wall less run less idle, the turns by their end, the polls and takes of both wakes, the drops; then each interval's own figures; then, from the sender's line, the time a key took to be taken in blocks of ten keys."""
    hz = (measure_hz(serial) or [0])[0]
    rows = measure_rows(serial)
    s = lambda v: ("%.3f" % (v / hz)) if hz else "n/a"
    out = ["THE KEY ROAD's TIME (AWIG-SH1 P5KM): the figures of one window, kept as text; no verdict is written here.",
           "tsc-hz=%s. Seconds = a TSC count over tsc-hz. wall = from the first form handed to the print; run = the box's entries (a pair of reads round each entry);",
           "idle = the idle wait (the body's own idle_ticks); outside = wall - run - idle, DERIVED: the program and the body's own work between two turns, and the prints. forms counts the ready form (the first).",
           "turns-other = a timer exit that held a form too; timer + form + stop + other = every turn's end.", ""]
    out[1] = out[1] % (hz or "absent")
    out.append("TABLE 1, the figures at each print")
    out.append("%5s %5s %9s %8s %8s %9s | %6s %5s %5s %5s | %9s %9s %10s %10s | %6s %8s" % ("forms", "drops", "wall_s", "run_s", "idle_s", "outside_s", "t-time", "t-frm", "t-stp", "t-oth", "dvx-poll", "dvx-take", "p3m4b-poll", "p3m4b-take", "i-wait", "exits"))
    for r in rows:
        out.append("%5d %5d %9s %8s %8s %9s | %6d %5d %5d %5d | %9d %9d %10d %10d | %6d %8d" % (
            r["forms"], r["drops"], s(r["wall-tsc"]), s(r["run-tsc"]), s(r["idle-tsc"]), s(r["wall-tsc"] - r["run-tsc"] - r["idle-tsc"]),
            r["turns-timer"], r["turns-form"], r["turns-stop"], r["turns-other"], r["dvx-polls"], r["dvx-takes"], r["p3m4b-polls"], r["p3m4b-takes"], r["idle-waits"], r["exits"]))
    out += ["", "TABLE 2, each interval's own figures (the first from the first form)"]
    out.append("%11s %9s %8s %8s %9s %8s %9s %8s %7s" % ("forms", "wall_s", "run_s", "idle_s", "outside_s", "turns", "exits", "i-waits", "drops"))
    prev = dict((f, 0) for f in MEASURE_FIELDS)
    for r in rows:
        d = dict((f, r[f] - prev[f]) for f in MEASURE_FIELDS)
        turns = d["turns-timer"] + d["turns-form"] + d["turns-stop"] + d["turns-other"]
        out.append("%4d to %4d %9s %8s %8s %9s %8d %9d %8d %7d" % (prev["forms"], r["forms"], s(d["wall-tsc"]), s(d["run-tsc"]), s(d["idle-tsc"]), s(d["wall-tsc"] - d["run-tsc"] - d["idle-tsc"]), turns, d["exits"], d["idle-waits"], d["drops"]))
        prev = r
    m = re.search(r"KEYS-SENT n=(\d+) taken=(\d+) lost=(\S+) times=(\S+)", sent or "")
    out += ["", "TABLE 3, the sender: a key's time to be taken (its 'K <n>' line), seconds, in blocks of ten keys"]
    if not m:
        out.append("the sender's line is absent")
    else:
        out.append("keys sent %s, taken %s, lost %s, 'K' lines in the serial %d" % (m.group(1), m.group(2), m.group(3), len(key_lines(serial))))
        times = m.group(4).split(",")
        for i in range(0, len(times), 10):
            blk = [float(x) for x in times[i:i + 10] if x != "lost"]
            out.append("keys %3d to %3d: %s" % (i + 1, min(i + 10, len(times)), ("mean %.2f s, least %.2f s, most %.2f s over %d taken" % (sum(blk) / len(blk), min(blk), max(blk), len(blk))) if blk else "none taken"))
    return "\n".join(out) + "\n"


# ═══ THE KEYS' SECOND MEASURE (AWIG-SH1 P5KM2; planning/exec/AWIG-SH1-P5KM2-THE-KEYS-SECOND-MEASURE-THE-SENDER-NOT-WAITING-AT-TWO-PACES-V1.md): the paced sender, the two windows' ceiling, verdict and table ═══
PACED_READ_S = 0.05      # the sender's own read after each send (SENDER_PY's settimeout), so a key leaves the host every (the pause + about this) seconds; the real figures are read from the sends' own times
PACED_LINGER_S = 20      # the paced sender waits at most this long after its last send for the program's last 'K' line, then prints its line
SENDER_PACED_TEXT = """import re, socket, sys, time
sock, keys, pause, first = sys.argv[1], sys.argv[2].split(","), float(sys.argv[3]), float(sys.argv[4])
serial = sock.replace("mon-", "serial-").replace(".sock", ".txt")
LINGER = @LINGER@
K_RE = re.compile(rb"(?:^|[^A-Za-z0-9_])K (\\d+)$")
P_RE = re.compile(rb"P5K-MEASURE forms=(\\d+) ")
s = socket.socket(socket.AF_UNIX)
s.connect(sock)
time.sleep(0.3)
s.recv(4096)
time.sleep(first)
s.settimeout(0.05)
state = {"off": 0, "buf": b"", "ready": None}
kt, pt = {}, {}


def poll():
    now = time.time()
    with open(serial, "rb") as f:
        f.seek(state["off"])
        d = f.read()
    state["off"] += len(d)
    parts = (state["buf"] + d).split(b"\\n")
    state["buf"] = parts[-1]
    for ln in parts[:-1]:
        ln = ln.rstrip(b"\\r")
        if state["ready"] is None and b"P5K-PROGRAM-K ready" in ln:
            state["ready"] = now
        m = K_RE.search(ln)
        if m:
            kt.setdefault(int(m.group(1)), now)
        m = P_RE.search(ln)
        if m:
            pt.setdefault(int(m.group(1)), now)


poll()
ready_first_poll = state["ready"] is not None
sends, kcount = [], []
stop = "none"
try:
    for k in keys:
        poll()
        kc, ts = len(kt), time.time()
        s.send(("sendkey %s\\n" % k).encode())
        kcount.append(kc)
        sends.append(ts)
        try:
            s.recv(4096)
        except Exception:
            pass
        end = time.time() + pause
        while time.time() < end:
            poll()
            time.sleep(0.01)
    end = time.time() + LINGER
    while time.time() < end and len(kt) < len(keys):
        poll()
        time.sleep(0.02)
except OSError as e:
    stop = "the monitor closed after %d sends (%s): the boot had ended" % (len(sends), e.__class__.__name__)
poll()
t0 = sends[0] if sends else time.time()
n = len(sends)
taken = len([i for i in range(1, n + 1) if i in kt])
lost = [i for i in range(1, n + 1) if i not in kt]
times = ["%.2f" % (kt[i] - sends[i - 1]) if i in kt else "lost" for i in range(1, n + 1)]
print("KEYS-SENT n=%d taken=%d lost=%s times=%s" % (n, taken, ",".join(str(x) for x in lost) or "none", ",".join(times)))
print("SEND-AT %s" % ",".join("%.3f" % (t - t0) for t in sends))
print("SEND-KCOUNT %s" % ",".join("%d:%d" % (i + 1, c) for i, c in enumerate(kcount)))
print("K-AT %s" % (",".join("%d:%.3f" % (i, kt[i] - t0) for i in sorted(kt)) or "none"))
print("PRINT-AT %s" % (",".join("%d:%.3f" % (f, pt[f] - t0) for f in sorted(pt)) or "none"))
print("READY-LINE at-first-poll=%s seen-at=%s" % ("yes" if ready_first_poll else "no", ("%.3f" % (state["ready"] - t0)) if state["ready"] is not None else "never"))
print("SENDER-STOP %s" % stop)
"""


def sender_paced_text(linger_s):
    """the paced sender's text: it sends each key `pause` s (and its own 0.05 s read) after the last WITHOUT waiting for the program, while it reads the boot's serial (the file beside the monitor's socket) only to time the program's 'K <n>' lines and the body's 'P5K-MEASURE forms=' prints; after its last send it waits at most linger_s for the last 'K' line, then prints its lines: KEYS-SENT (the first measure's form), SEND-AT, SEND-KCOUNT (the count of 'K' lines standing just before each send), K-AT, PRINT-AT and READY-LINE, every time in seconds from its FIRST send."""
    return SENDER_PACED_TEXT.replace("@LINGER@", repr(float(linger_s)))


SENDER_PACED_PY = sender_paced_text(PACED_LINGER_S)
PACED_WINDOWS = {"a": ("paced055", 0.5), "b": ("paced010", 0.05)}      # window -> (the boot's tag, the sender's pause): about 0.55 s a key (P5K's old pace) and about 0.1 s a key (the owner's rate, 10 keys a second)


def paced_ceiling(keys, pause, silence_s=0.0):
    """a paced window's wait, DERIVED from its keys and its pace: the base, the first wait, each key at the pace (the pause and the sender's read) plus P5K's own per-key figure, the silences (the third window's), and 60 s."""
    return int(BOOT_BASE_S + FIRST_WAIT_S + len(keys) * (pause + PACED_READ_S + PER_KEY_S) + silence_s + 60)


def paced_sender_lines(sent, serial=None):
    """the paced sender's lines as numbers, or None where the sender's output is absent: n, taken, the places by count that have no 'K' line, the sends' times, the count of 'K' lines before each send, the 'K' times by number, the prints' times by forms, the ready line's (first poll, seen at); and 'named' (AWIG-SH1 K6): where the serial is given and holds 'KC' lines, the map of each taken key to the send it is (name_taken_keys), else None (every reader then reads the count as it did)."""
    m = re.search(r"KEYS-SENT n=(\d+) taken=(\d+) lost=(\S+) times=(\S+)", sent or "")
    sa = re.search(r"^SEND-AT (\S+)$", sent or "", re.M)
    ka = re.search(r"^K-AT (\S+)$", sent or "", re.M)
    pa = re.search(r"^PRINT-AT (\S+)$", sent or "", re.M)
    kc = re.search(r"^SEND-KCOUNT (\S+)$", sent or "", re.M)
    rl = re.search(r"^READY-LINE at-first-poll=(yes|no) seen-at=(\S+)$", sent or "", re.M)
    t0 = re.search(r"^SEND-T0-EPOCH (\d+(?:\.\d+)?)$", sent or "", re.M)      # AWIG-SH1 K3 M1: the guest's time.time of the first send, printed by the claim's sender only; a sender of the earlier windows has none
    if not (m and sa and kc and ka and pa and rl):
        return None
    pairs = lambda t: {} if t == "none" else dict((int(a), float(b)) for a, b in (x.split(":") for x in t.split(",")))
    sd = {"n": int(m.group(1)), "taken": int(m.group(2)), "lost": [] if m.group(3) == "none" else [int(x) for x in m.group(3).split(",")],
          "sends": [float(x) for x in sa.group(1).split(",")], "kcount": [int(x.split(":")[1]) for x in kc.group(1).split(",")], "k_at": pairs(ka.group(1)), "print_at": pairs(pa.group(1)),
          "ready_first": rl.group(1) == "yes", "ready_seen": None if rl.group(2) == "never" else float(rl.group(2)), "t0_epoch": float(t0.group(1)) if t0 else None, "named": None}
    if serial is not None:
        sd["named"] = name_taken_keys(serial, sd)
    return sd


def name_taken_keys(serial, sd, codes=None):
    """THE ONE NAMER (AWIG-SH1 K6): each taken key, by the code the program printed after its 'K <n>' line ('KC <n> <code>'), named as the send it is; None where the serial holds no 'KC' line (every reader then reads the count). `codes` is the code of each send in order (default: the 26 letters in turn, distinct_code_of_send). For each KC line in order: the candidates are the sends of that code after the send named before it and sent BEFORE that key's 'K' line stood (all of them where the sender saw no time for the line); ONE candidate names the key; MORE THAN ONE (a second send of the code stands before the line, a whole turn of the 26 letters beyond the first) makes it AMBIGUOUS with every candidate printed, never guessed, and the next key is then sought after the earliest candidate (a bound no true answer lies before); NONE makes it UNSENT (no send names it). A send that no taken key names and that is no candidate of an ambiguous key is LOST, by its number. A 'K <n>' line with no 'KC' line is UNCODED. Returns a dict: keys (one entry each: n, code, kind, send, cands), n_of_send, lost, ambiguous, unsent, uncoded."""
    kcs = kc_lines(serial)
    if not kcs:
        return None
    n = sd["n"]
    code_of = (lambda j: distinct_code_of_send(j)) if codes is None else (lambda j: codes[j - 1])
    keys, n_of_send, prev, settled = [], {}, 0, set()
    for no, code in kcs:
        t = sd["k_at"].get(no)
        cands = [j for j in range(prev + 1, n + 1) if code_of(j) == code and (t is None or sd["sends"][j - 1] < t)]
        if len(cands) == 1:
            keys.append({"n": no, "code": code, "kind": "named", "send": cands[0], "cands": cands})
            n_of_send[cands[0]] = no
            settled.add(cands[0])
            prev = cands[0]
        elif cands:
            keys.append({"n": no, "code": code, "kind": "ambiguous", "send": None, "cands": cands})
            settled.update(cands)
            prev = cands[0]
        else:
            keys.append({"n": no, "code": code, "kind": "unsent", "send": None, "cands": []})
    coded = set(no for no, _c in kcs)
    return {"keys": keys, "n_of_send": n_of_send, "lost": [j for j in range(1, n + 1) if j not in settled],
            "ambiguous": [k for k in keys if k["kind"] == "ambiguous"], "unsent": [k for k in keys if k["kind"] == "unsent"],
            "uncoded": sorted(set(key_lines(serial)) - coded)}


def lag_rows(sd):
    """each send's reading, in the order sent: (the send's number, the number of the 'K' line that is its key or None, the lag from its send to that line or None). Where sd holds names, a key is the one its code names; else the i-th send is the key of 'K i' (the count, as it was)."""
    nm = sd.get("named")
    rows = []
    for j in range(1, sd["n"] + 1):
        kn = j if nm is None else nm["n_of_send"].get(j)
        rows.append((j, kn, (sd["k_at"][kn] - sd["sends"][j - 1]) if kn in sd["k_at"] else None))
    return rows


def key_words(sd, j):
    """why send j has no lag, in words: where sd holds names, LOST (no taken key names it), NAMED AMBIGUOUS (it is a candidate of a key that two sends of its code could be), or taken but with no time; where it does not, the count's own words."""
    nm = sd.get("named")
    if nm is None:
        return "key %d was never taken: its 'K' line did not stand" % j
    if j in nm["lost"]:
        return "key %d was never taken: no taken key names it (each taken key is named by its code)" % j
    amb = [k for k in nm["ambiguous"] if j in k["cands"]]
    if amb:
        return "key %d is NAMED AMBIGUOUS: %s" % (j, ambiguous_words(amb[0]))
    kn = nm["n_of_send"].get(j)
    return "key %d was taken as 'K %s' but the sender saw that line at no time: its lag is not read" % (j, kn)


def names_lines(sd):
    """THE NAMES AS TEXT (AWIG-SH1 K6): [] where sd holds none; else the line that says how each taken key was named, the keys named ambiguous and the ones no send names, and the sends named lost."""
    nm = sd.get("named")
    if nm is None:
        return []
    out = ["EACH TAKEN KEY IS NAMED AS THE SENT KEY IT IS (AWIG-SH1 K6): %d taken keys read from the program's 'KC' lines, %d named by one send, %d NAMED AMBIGUOUS, %d named by no send, %d sends NAMED LOST" % (len(nm["keys"]), len(nm["n_of_send"]), len(nm["ambiguous"]), len(nm["unsent"]), len(nm["lost"]))]
    out += ["NAMED AMBIGUOUS: %s" % ambiguous_words(k) for k in nm["ambiguous"]]
    out += ["NAMED BY NO SEND: the taken key 'K %d' (code %d): no send of that code stands before its line" % (k["n"], k["code"]) for k in nm["unsent"]]
    out += ["NOT NAMED: the 'K %d' line stands with no 'KC' line" % x for x in nm["uncoded"]]
    out.append("THE SENDS NAMED LOST (no taken key names them): %s" % (", ".join(str(j) for j in nm["lost"]) or "none"))
    return out


def ambiguous_words(k):
    return "the taken key 'K %d' (code %d) is send %s: the sender sent the code more than once before the line stood, and the lag of none is read" % (k["n"], k["code"], " or ".join("%d" % c for c in k["cands"]))


def paced_verdict(serial, sent):
    """each window's own verdict (the plan's point 3): it keeps the figures and reds ONLY a window with no serial or no table (the sender's lines absent); a stall, a loss or a ceiling end is the FIGURE, never a red here (measure_verdict and ended_verdict are not its gate)."""
    probs = []
    if not serial.strip():
        probs.append("the window has no serial")
    if paced_sender_lines(sent) is None:
        probs.append("the sender's lines are absent: no table can be made")
    return probs


def paced_table(serial, sent, label=""):
    """THE TABLE KEPT FOR THE MEND (text, no verdict) of one paced window: the body's tables 1 and 2 as the first measure's maker prints them; then the sender's sends, the road's ready form against the first key sent, the keys and the places that did not arrive in order, and THE LOSS PLACED (upstream of the body, at it, after it)."""
    head = measure_table(serial, None).split("\nTABLE 3,")[0].rstrip("\n")
    head = head.replace("THE KEY ROAD's TIME (AWIG-SH1 P5KM): the figures of one window", "THE KEYS' SECOND MEASURE (AWIG-SH1 P5KM2)%s: the figures of one window, the sender NOT waiting" % (" " + label if label else ""), 1)
    out = [head, ""]
    sd = paced_sender_lines(sent, serial)
    if sd is None:
        out.append("TABLE 3, the sender: the sender's lines are absent")
        return "\n".join(out) + "\n"
    n, sends = sd["n"], sd["sends"]
    gaps = [b - a for a, b in zip(sends, sends[1:])]
    out.append("TABLE 3, the keys sent by the host (the sender's own times, seconds from the first send)")
    if gaps:
        out.append("keys sent %d; sent over %.2f s; the gap between two sends: mean %.3f s, least %.3f s, most %.3f s (a key every %.3f s; %.2f keys a second)" % (n, sends[-1], sum(gaps) / len(gaps), min(gaps), max(gaps), sum(gaps) / len(gaps), len(gaps) / sends[-1] if sends[-1] else 0.0))
    else:
        out.append("keys sent %d" % n)
    # the ready form against the first key: each print's time on the sender's clock less the body's wall time from the first form (the ready form) to that print
    hz = (measure_hz(serial) or [0])[0]
    rows = measure_rows(serial)
    out += ["", "TABLE 4, THE ROAD's READY FORM AGAINST THE FIRST KEY SENT (derived: a print's time on the sender's clock less the body's wall time from the ready form to that print)"]
    est = []
    for r in rows:
        if hz and r["forms"] in sd["print_at"]:
            est.append((r["forms"], sd["print_at"][r["forms"]] - r["wall-tsc"] / hz))
    if est:
        for f, v in est:
            out.append("from the print at forms %3d: the ready form stood %.2f s %s the first key sent" % (f, abs(v), "BEFORE" if v < 0 else "AFTER"))
        out.append("keys sent before the road was open: %s" % ("NONE by this reading (every estimate puts the ready form before the first key)" if all(v < 0 for _f, v in est) else "SOME: an estimate puts the ready form after the first key sent"))
    else:
        out.append("no print stands with its time: the ready form's time is not derived here")
    out.append("the program's own first line stood in the serial at the sender's first read: %s; first seen %s s from the first send (the sender starts at least 0.3 s + the first wait after the cue)" % ("yes" if sd["ready_first"] else "NO", "never" if sd["ready_seen"] is None else "%.3f" % sd["ready_seen"]))
    nm = sd.get("named")
    if nm is None:
        # the order: the sent keys are a known sequence (a, s in turn), the program prints 'K <n>' after the n-th release
        ks = key_lines(serial)
        arrived = len(ks)
        out += ["", "TABLE 5, THE KEYS IN ORDER: the sent keys are the places 1 to %d (a, s in turn); the program prints 'K <n>' after the n-th release; the 'K' line carries no key code, so a place is told by its number and its time" % n]
        out.append("'K' lines in the serial: %d (the numbers %s)" % (arrived, "1 to %d in order, no gap" % arrived if ks == list(range(1, arrived + 1)) else "NOT 1 to %d in order: %r" % (arrived, ks[:12])))
        out.append("keys sent %d, 'K' lines %d, places that did not arrive BY COUNT: %s" % (n, arrived, ("none" if arrived >= n else "%d of them, the places %d to %d (a loss in the middle shifts every later 'K' by one, so the count places only the number lost; the steps below place where)" % (n - arrived, arrived + 1, n))))
        kc = sd["kcount"]
        mean_gap = (sum(gaps) / len(gaps)) if gaps else 0.0
        lag = [(i, sd["k_at"][i] - sends[i - 1]) for i in range(1, n + 1) if i in sd["k_at"]]
        out.append("the lag from the send of a place to the 'K' line of the same number, in blocks of ten (it reads the order only while it stays under one send gap, %.3f s):" % mean_gap)
        for i in range(0, n, 10):
            blk = [v for (j, v) in lag if i < j <= i + 10]
            out.append("places %3d to %3d: %s" % (i + 1, min(i + 10, n), ("mean %.2f s, least %.2f s, most %.2f s over %d with a 'K' line" % (sum(blk) / len(blk), min(blk), max(blk), len(blk))) if blk else "no 'K' line"))
        # THE PLACE BY THE SENDS' OWN COUNTS (mtr :11125): before send j (1-based) every earlier key should stand taken, i.e. j-1 'K' lines; the deficit d_j = (j-1) - kc[j]; the final deficit is the keys lost
        lost_n = max(n - arrived, 0)
        d = [(j - 1) - kc[j - 1] for j in range(1, n + 1)]
        places = []
        for k in range(1, lost_n + 1):
            below = [j for j in range(1, n + 1) if d[j - 1] < k]
            places.append(max(below) if below else 0)
        lagged = [j for j in range(1, n + 1) if d[j - 1] - len([p for p in places if p < j]) > 1]
        out.append("THE ORDER PREMISE (named): a key taken once comes in the order sent and no key is taken twice, so the n-th 'K' line is the n-th key taken; a 'K' line that lags by more than one send hides which send it answers")
        if lagged:
            out.append("the premise CANNOT be read from the figures at sends %s: a 'K' line lags by more than one send there (the count standing before the send falls two or more behind the sends less the losses placed before it)" % ", ".join(str(j) for j in lagged[:12]))
        else:
            out.append("the premise reads from the figures: at every send the count standing is within one of the sends less the losses placed before it")
        if lost_n == 0:
            out.append("THE PLACES NOT ARRIVED, in order: none (%d keys sent, %d 'K' lines)" % (n, arrived))
        else:
            out.append("THE PLACES NOT ARRIVED, in order (each is the first send after which the taken count falls behind the sends and does not catch up; a place is the send AFTER WHICH the count stays short, so the key lost is that send or one before it): %s" % ", ".join("send %d" % p if p else "before send 1" for p in places))
        out.append("the count of 'K' lines standing before each send (send:count), every tenth: %s" % ", ".join("%d:%d" % (j, kc[j - 1]) for j in range(1, n + 1, 10)))
    else:      # AWIG-SH1 K6: the serial holds 'KC' lines: each taken key is named by its code as the send it is; the count's steps are not read
        ks = key_lines(serial)
        arrived = len(ks)
        dk = distinct_keys()
        out += ["", "TABLE 5, THE KEYS IN ORDER, EACH TAKEN KEY NAMED: the sent keys are the places 1 to %d, each sent by the name of a letter (the %d letters of experiment/shell/shell_keys.py's PRINTING table in its order, %s, then again from the first); the program prints 'K <n>' after the n-th release and then 'KC <n> <code>', the release's code, so each taken key is NAMED as the sent key it is by its code and never placed by count" % (n, len(dk), " ".join(nme for nme, _c in dk))]
        out.append("'K' lines in the serial: %d (the numbers %s); 'KC' lines: %d" % (arrived, "1 to %d in order, no gap" % arrived if ks == list(range(1, arrived + 1)) else "NOT 1 to %d in order: %r" % (arrived, ks[:12]), len(kc_lines(serial))))
        out += names_lines(sd)
        mean_gap = (sum(gaps) / len(gaps)) if gaps else 0.0
        lag = [(j, v) for j, _kn, v in lag_rows(sd) if v is not None]
        out.append("the lag from the send of a place to the 'K' line of the key that its code names, in blocks of ten (a lag is read only for a key named by one send; the send gap is %.3f s):" % mean_gap)
        for i in range(0, n, 10):
            blk = [v for (j, v) in lag if i < j <= i + 10]
            out.append("places %3d to %3d: %s" % (i + 1, min(i + 10, n), ("mean %.2f s, least %.2f s, most %.2f s over %d named" % (sum(blk) / len(blk), min(blk), max(blk), len(blk))) if blk else "no key named"))
        kc = sd["kcount"]
        out.append("the count of 'K' lines standing before each send (send:count), every tenth: %s" % ", ".join("%d:%d" % (j, kc[j - 1]) for j in range(1, n + 1, 10)))
    # the loss placed
    bk = keys_of(serial)
    last = rows[-1]["forms"] if rows else 0
    handed = bk[0] if bk else max(last - 1, 0)
    drops = bk[1] if bk else (rows[-1]["drops"] if rows else 0)
    ends = ends_of(serial)
    events = ends[0] if ends else (progress_of(serial) if progress_of(serial) else 2 * arrived)
    out += ["", "TABLE 6, THE LOSS PLACED (the keys are two events each; the ready form is the first form handed)"]
    out.append("keys sent by the host: %d, so %d events are owed" % (n, 2 * n))
    out.append("forms handed at the body (the ready form not counted): %d, read from %s%s" % (handed, "BOX-KEYS at the box's end" if bk else "the last print at forms %d (the 50-form prints stop at the last 50 forms handed and BOX-KEYS prints only when the box ends in order, so forms after that print are NOT counted: a floor)" % last, ""))
    out.append("drops at the body: %d, read from %s" % (drops, "BOX-KEYS" if bk else "the last print (drops after it are not counted)"))
    out.append("events taken by the program: %d, read from %s" % (events, "its last line" if ends else ("its last progress line" if progress_of(serial) else "twice its 'K' lines, a floor")))
    where = []
    if handed < 2 * n:
        where.append("UPSTREAM of the body: forms handed %d fall short of the %d owed by %d%s" % (handed, 2 * n, 2 * n - handed, "" if bk else " (a floor: the count is read at the last print)"))
    if drops > 0:
        where.append("AT the body: %d drops" % drops)
    if events < handed:
        where.append("AFTER the body: the program took %d events of the %d handed%s" % (events, handed, "" if ends else " (a floor: the program's count is read at its last print)"))
    out.append("PLACE: %s" % ("; ".join(where) if where else "no loss is placed by these figures (forms %d, drops %d, events %d, against %d owed)" % (handed, drops, events, 2 * n)))
    ae = added_events_words(serial)
    if ae:
        out.append(ae)
    if ends:
        out.append("the program's last event: code 0x%04x, value %d%s; events taken %d against %d owed by the keys sent, so %d events came that no key sent owes" % (ends[1], ends[2], " (value 2 is a REPEAT of a key held down)" if ends[2] == 2 else "", ends[0], 2 * n, ends[0] - 2 * n))
    st = re.search(r"^SENDER-STOP (.*)$", sent or "", re.M)
    out.append("the sender's own end: %s" % (st.group(1) if st else "not printed"))
    out.append("how the window ended: the box's end line %s the serial" % ("stands in" if (bk or ends) else "does NOT stand in"))
    out.append(mend_reading(serial, sent))      # AWIG-SH1 K3: the count of the mend's raises read against the keys
    if tick_rows(serial):
        out.append(tick_table(serial))      # mtr :11252 M15: the body's own clock beside the keys
    if silence_lines(sent) is not None:
        out.append(silence_table(serial, sent).rstrip("\n"))
    return "\n".join(out) + "\n"


def ceiling(keys, first_wait):
    return int(BOOT_BASE_S + first_wait + len(keys) * PER_KEY_S + 60)


def _send_keys(serial_path, sock, keys, pause, first, state, limit_s, name="sender.py", per_key=None):
    """waits for the program's own first line in the boot's serial (the cue), then sends the keys by the qemu monitor, one sending loop."""
    d = _driver()
    t0 = time.time()
    while time.time() - t0 < limit_s and not state.get("stop"):
        try:
            r = d._ssh("grep -aq 'P5K-PROGRAM-K ready' %s 2>/dev/null && echo HIT; true" % serial_path, timeout=30)
        except Exception:
            time.sleep(2)
            continue
        if b"HIT" in r.stdout:
            try:
                rr = d._ssh("sudo -n python3 %s/%s %s %s %s %s" % (WD, name, sock, ",".join(keys), pause, first), timeout=int(len(keys) * ((pause + 0.5) if per_key is None else per_key) + first + 120))
                state["sent"] = rr.stdout.decode(errors="replace").strip() or ("rc=%d %s" % (rr.returncode, rr.stderr.decode(errors="replace")[-200:]))
            except Exception as e:      # the boot's own result still stands; the missing keys are what the verdict reads
                state["sent"] = "send failed: %r" % (e,)
            return
        time.sleep(1)


END_RE = "BODY-HALT|BOX: FAIL"


def boot(tag, klass, keys, standing=True, fault=NOLINE, edits=(), pause=PAUSE_S, first=FIRST_WAIT_S, wait_s=None, sender=None, machine=None):
    """ONE nested KVM boot of the LEDGER body (the cell's lab flag, and the plant's if any) with the program's tree (class K by /rec/runmod), the worker standing by its digest or not, the plain-MSI controller with a keyboard on
    it, and the keys sent by the monitor after the program's first line (by the kept sender, or by the text given as `sender`, written to a file name of its own). Returns the boot dict."""
    d = _driver()
    _mem_wait()
    _seed()
    tree = _scratch_tree(tag, edits) if edits else "%s/clean" % WD
    out_src = ledger_out(tag if (fault != NOLINE or edits) else "cell", fault, tree)
    runmod = RUNMOD % klass
    pt, seg = stick_parts(out_src, runmod, tag)
    wpath, sha = worker(tag if edits else "clean", tree)
    out = out_src[0]
    mods = ["%s/sealed.img" % out, "%s/core.img" % out, pt, seg, "%s standing sha256=%s" % (wpath, sha) if standing else wpath]
    wait_s = wait_s or ceiling(keys, first)
    extra = "%s -monitor unix:%s/mon-%s.sock,server,nowait" % (CTRL if machine is None else machine, WD, tag)      # AWIG-SH1 K8: `machine` is the window's own machine line (the two controllers of K8); every other window is the road's one controller
    state = {}
    th = None
    if keys:
        sname, stext = _sender_of(sender)
        assert g("cat > %s/%s" % (WD, sname), data=stext.encode())[0] == 0
        th = threading.Thread(target=_send_keys, args=("%s/serial-%s.txt" % (WD, tag), "%s/mon-%s.sock" % (WD, tag), keys, pause, first, state, wait_s + 200, sname, None if sender is None else KEY_WAIT_S + pause + 0.5), daemon=True)
        th.start()
    b = d._boot(out, mods, tag, wait_s=wait_s, end_re=END_RE, extra=extra)
    state["stop"] = True
    if th is not None:
        th.join(timeout=60)
    b = dict(b, sha=sha, sent=state.get("sent"))
    _BOOTS[tag] = b
    if _keep():
        evid = os.environ.get("AWIGOS_P5K_EVID")
        if evid:
            os.makedirs(evid, exist_ok=True)
            with open(os.path.join(evid, "serial-%s.txt" % tag), "w") as f:
                f.write("# boot %s: ended=%s elapsed=%.1f s -m %d class %s keys %d pause %s first %s standing %s fault %s sent %s\n" % (tag, b["ended"], b["elapsed"], MEM_MIB, klass, len(keys), pause, first, standing, fault, b["sent"]))
                f.write(b["serial"])
    sys.stderr.write("P5K-BOOT %s: stop=%r keys=%r ends=%r elapsed=%.1f s sent=%r\n" % (tag, stop_of(b["serial"]), keys_of(b["serial"]), ends_of(b["serial"]), b["elapsed"], b["sent"]))
    return b


# ═══ THE THIRD WINDOW (AWIG-SH1 P5KM2, mtr :11197 on archi :11195): the slow pace, 40 keys, a silence, ONE key, 30 keys, a silence to the end ═══
SILENT_PHASES = ((40, 60.0), (1, 0.0), (30, 60.0))      # (keys sent at the slow pace, then seconds with no key): enough keys before the first silence for one print of the body (50 forms), and after the one key enough for the next (100 forms)
SENDER_SILENT_TEXT = """import re, socket, sys, time
sock, keys, pause, first = sys.argv[1], sys.argv[2].split(","), float(sys.argv[3]), float(sys.argv[4])
serial = sock.replace("mon-", "serial-").replace(".sock", ".txt")
PHASES = @PHASES@
K_RE = re.compile(rb"(?:^|[^A-Za-z0-9_])K (\\d+)$")
P_RE = re.compile(rb"P5K-MEASURE forms=(\\d+) ")
s = socket.socket(socket.AF_UNIX)
s.connect(sock)
time.sleep(0.3)
s.recv(4096)
time.sleep(first)
s.settimeout(0.05)
state = {"off": 0, "buf": b"", "ready": None}
kt, pt = {}, {}


def poll():
    now = time.time()
    with open(serial, "rb") as f:
        f.seek(state["off"])
        d = f.read()
    state["off"] += len(d)
    parts = (state["buf"] + d).split(b"\\n")
    state["buf"] = parts[-1]
    for ln in parts[:-1]:
        ln = ln.rstrip(b"\\r")
        if state["ready"] is None and b"P5K-PROGRAM-K ready" in ln:
            state["ready"] = now
        m = K_RE.search(ln)
        if m:
            kt.setdefault(int(m.group(1)), now)
        m = P_RE.search(ln)
        if m:
            pt.setdefault(int(m.group(1)), now)


poll()
ready_first_poll = state["ready"] is not None
sends, kcount, sil = [], [], []
stop = "none"
it = iter(keys)
try:
    for cnt, silence in PHASES:
        for _ in range(cnt):
            k = next(it)
            poll()
            kc, ts = len(kt), time.time()
            s.send(("sendkey %s\\n" % k).encode())
            kcount.append(kc)
            sends.append(ts)
            try:
                s.recv(4096)
            except Exception:
                pass
            end = time.time() + pause
            while time.time() < end:
                poll()
                time.sleep(0.01)
        s0 = time.time()
        poll()
        k0 = len(kt)
        end = s0 + silence
        while time.time() < end:
            poll()
            time.sleep(0.02)
        poll()
        sil.append((s0, time.time(), k0, len(kt)))
except OSError as e:
    stop = "the monitor closed after %d sends (%s): the boot had ended" % (len(sends), e.__class__.__name__)
poll()
t0 = sends[0] if sends else time.time()
n = len(sends)
taken = len([i for i in range(1, n + 1) if i in kt])
lost = [i for i in range(1, n + 1) if i not in kt]
times = ["%.2f" % (kt[i] - sends[i - 1]) if i in kt else "lost" for i in range(1, n + 1)]
print("KEYS-SENT n=%d taken=%d lost=%s times=%s" % (n, taken, ",".join(str(x) for x in lost) or "none", ",".join(times)))
print("SEND-AT %s" % ",".join("%.3f" % (t - t0) for t in sends))
print("SEND-KCOUNT %s" % ",".join("%d:%d" % (i + 1, c) for i, c in enumerate(kcount)))
print("K-AT %s" % (",".join("%d:%.3f" % (i, kt[i] - t0) for i in sorted(kt)) or "none"))
print("PRINT-AT %s" % (",".join("%d:%.3f" % (f, pt[f] - t0) for f in sorted(pt)) or "none"))
print("READY-LINE at-first-poll=%s seen-at=%s" % ("yes" if ready_first_poll else "no", ("%.3f" % (state["ready"] - t0)) if state["ready"] is not None else "never"))
print("SILENCES %s" % (",".join("%d:%.3f:%.3f:%d:%d" % (i + 1, a - t0, b - t0, ka, kb) for i, (a, b, ka, kb) in enumerate(sil)) or "none"))
print("SENDER-STOP %s" % stop)
"""


def sender_silent_text(phases):
    """the third window's sender: the paced sender's lines, with its keys sent in PHASES (a count of keys at the pause, then seconds with no key, polling the serial all the while), and one more line, SILENCES (each silence's number, its start and end in seconds from the first send, the count of 'K' lines standing at its start and at its end)."""
    return SENDER_SILENT_TEXT.replace("@PHASES@", repr([(int(c), float(s)) for c, s in phases]))


SENDER_SILENT_PY = sender_silent_text(SILENT_PHASES)
SILENT_TAG = "silent"


def silent_keys():
    return distinct_keys_of_n(sum(c for c, _s in SILENT_PHASES))      # AWIG-SH1 K6: the 26 letters in turn, so each taken key is named by its code (the third window and K5's windows run the keyed class)


def silence_lines(sent):
    """the silences of the third sender: [(number, start, end, 'K' count at the start, at the end)], or None where the line is absent."""
    m = re.search(r"^SILENCES (\S+)$", sent or "", re.M)
    if not m:
        return None
    if m.group(1) == "none":
        return []
    return [(int(p[0]), float(p[1]), float(p[2]), int(p[3]), int(p[4])) for p in (x.split(":") for x in m.group(1).split(","))]


def silence_answer(sd, sil, phases=SILENT_PHASES):
    """THE THREE ANSWERS (archi :11191 (4)) in plain words, from the first silence: the keys held when it starts come out AT THE ONE KEY, or ALONE DURING THE SILENCE, or NEVER (to the window's end)."""
    pre = phases[0][0]
    if not sil:
        return "NO ANSWER: the first silence did not end before the sender stopped"
    _no, _a, _b, k0, k1 = sil[0]
    held = pre - k0
    after_one = sd["kcount"][pre + 1] if len(sd["kcount"]) > pre + 1 else sd["taken"]
    if held <= 0:
        return "NO KEY WAS HELD: all %d keys sent before the silence stood taken when it began (the count was %d)" % (pre, k0)
    if k1 > k0:
        return "THE HELD KEYS CAME OUT ALONE, DURING THE SILENCE: %d of the %d keys sent before it were not taken when it began, and the count rose from %d to %d with no key sent" % (held, pre, k0, k1)
    if after_one > k1:
        return "THE HELD KEYS CAME OUT AT THE ONE KEY: %d of the %d keys sent before the silence were not taken when it began; the count stood at %d to its end and rose to %d once the one key was sent" % (held, pre, k1, after_one)
    return "THE HELD KEYS NEVER CAME OUT (to the window's end): %d of the %d keys sent before the silence were not taken when it began; the count stood at %d through the silence and after the one key, and %d at the end of the window" % (held, pre, k1, sd["taken"])


def silence_table(serial, sent, phases=SILENT_PHASES):
    """TABLE 7, the third window's own: each silence, the body's prints on both sides of the first silence with their differences (read by difference: the idle waits, the polls and takes of both lines, the turns by their end, the exits), and the three answers in plain words."""
    sd, sil = paced_sender_lines(sent), silence_lines(sent)
    if sd is None or sil is None:
        return "TABLE 7, THE SILENCE: the sender's silence line is absent\n"
    hz = (measure_hz(serial) or [0])[0]
    rows = dict((r["forms"], r) for r in measure_rows(serial))
    s = lambda v: ("%.3f" % (v / hz)) if hz else "n/a"
    out = ["", "TABLE 7, THE SILENCE (the slow pace, the keys in phases %s, seconds from the first send)" % ", ".join("%d keys then %.0f s of silence" % (c, sl) for c, sl in phases)]
    for no, a, b, k0, k1 in sil:
        out.append("silence %d: from %.2f s to %.2f s (%.2f s long); 'K' lines standing at its start %d, at its end %d" % (no, a, b, b - a, k0, k1))
    if not sil:
        out.append("no silence stood: the sender ended before its first silence ended (read its own end above)")
        return "\n".join(out) + "\n"
    a, b = sil[0][1], sil[0][2]
    before = [f for f in sorted(rows) if f in sd["print_at"] and sd["print_at"][f] <= a]
    after = [f for f in sorted(rows) if f in sd["print_at"] and sd["print_at"][f] >= b]
    out.append("keys sent (with the send's time and the 'K' line's time) are in TABLES 3 and 5; the sends at or after the silence's end are %d" % len([t for t in sd["sends"] if t >= b]))
    if not before or not after:
        out.append("THE BODY's PRINTS ON BOTH SIDES OF THE SILENCE: not both stand (before: %s, after: %s); no difference is read here" % (before or "none", after or "none"))
    else:
        p1, p2 = rows[before[-1]], rows[after[0]]
        keys_between = len([t for t in sd["sends"] if sd["print_at"][before[-1]] < t < sd["print_at"][after[0]]])
        out.append("THE BODY's PRINTS ON BOTH SIDES OF THE SILENCE: the print at forms %d stood at %.2f s, before it; the print at forms %d stood at %.2f s, after it; %d keys were sent between the two prints (the difference holds them and the silence)" % (before[-1], sd["print_at"][before[-1]], after[0], sd["print_at"][after[0]], keys_between))
        out.append("%-22s %12s %12s %12s" % ("figure", "before", "after", "difference"))
        for f in MEASURE_FIELDS:
            if f in ("forms",):
                continue
            if f.endswith("-tsc"):
                out.append("%-22s %12s %12s %12s" % (f[:-4] + "_s", s(p1[f]), s(p2[f]), s(p2[f] - p1[f])))
            else:
                out.append("%-22s %12d %12d %12d" % (f, p1[f], p2[f], p2[f] - p1[f]))
        out.append("%-22s %12s %12s %12s" % ("outside_s (derived)", s(p1["wall-tsc"] - p1["run-tsc"] - p1["idle-tsc"]), s(p2["wall-tsc"] - p2["run-tsc"] - p2["idle-tsc"]), s((p2["wall-tsc"] - p2["run-tsc"] - p2["idle-tsc"]) - (p1["wall-tsc"] - p1["run-tsc"] - p1["idle-tsc"]))))
    out.append("IN PLAIN WORDS: %s." % silence_answer(sd, sil, phases))
    return "\n".join(out) + "\n"


def _paced_window(w):
    """one paced window: its boot (the lab-only build, the paced sender at the window's pause, the ceiling derived), its serial and its table kept under AWIGOS_P5K_EVID, its verdict."""
    tag, pause = PACED_WINDOWS[w]
    keys = distinct_keys_of_n(100)      # AWIG-SH1 K6: the 26 letters in turn
    fault = NOLINE + " -DP5K_MEASURE"
    b = boot(tag, "ProgramK200M", keys, fault=fault, pause=pause, wait_s=paced_ceiling(keys, pause), sender=SENDER_PACED_PY)
    evid = os.environ.get("AWIGOS_P5K_EVID")
    if evid:
        os.makedirs(evid, exist_ok=True)
        with open(os.path.join(evid, "table-%s.txt" % tag), "w") as f:
            f.write(paced_table(b["serial"], b["sent"], "window (%s), pause %s s, ended by %s after %.1f s" % (w, pause, b["ended"], b["elapsed"])))
        with open(os.path.join(evid, "serial-%s.txt" % tag), "w") as f:
            f.write("# boot %s: ended=%s elapsed=%.1f s -m %d class ProgramK200M keys %d pause %s first %s standing True fault %s ceiling %d sent %s\n" % (tag, b["ended"], b["elapsed"], MEM_MIB, len(keys), pause, FIRST_WAIT_S, fault, paced_ceiling(keys, pause), (b["sent"] or "").replace("\n", " | ")))
            f.write(b["serial"])
    unittest.TestCase().assertEqual(paced_verdict(b["serial"], b["sent"]), [])


def _silent_window():
    """the third window: the slow pace in phases (SILENT_PHASES) with the sender not waiting; its ceiling derived from its keys, its pace and its silences; its serial and table kept."""
    pause = PACED_WINDOWS["a"][1]
    keys = silent_keys()
    silence_s = sum(sl for _c, sl in SILENT_PHASES)
    fault = NOLINE + " -DP5K_MEASURE"
    ceil_s = paced_ceiling(keys, pause, silence_s)
    b = boot(SILENT_TAG, "ProgramK200M", keys, fault=fault, pause=pause, wait_s=ceil_s, sender=SENDER_SILENT_PY)
    evid = os.environ.get("AWIGOS_P5K_EVID")
    if evid:
        os.makedirs(evid, exist_ok=True)
        with open(os.path.join(evid, "table-%s.txt" % SILENT_TAG), "w") as f:
            f.write(paced_table(b["serial"], b["sent"], "window (c), pause %s s, ended by %s after %.1f s" % (pause, b["ended"], b["elapsed"])))
        with open(os.path.join(evid, "serial-%s.txt" % SILENT_TAG), "w") as f:
            f.write("# boot %s: ended=%s elapsed=%.1f s -m %d class ProgramK200M keys %d pause %s first %s standing True fault %s ceiling %d sent %s\n" % (SILENT_TAG, b["ended"], b["elapsed"], MEM_MIB, len(keys), pause, FIRST_WAIT_S, fault, ceil_s, (b["sent"] or "").replace("\n", " | ")))
            f.write(b["serial"])
    unittest.TestCase().assertEqual(paced_verdict(b["serial"], b["sent"]) + ([] if silence_lines(b["sent"]) is not None else ["the silence line is absent"]), [])


# ═══ THE KEYS' MEND, THIRD PART (AWIG-SH1 K3; planning/exec/AWIG-SH1-K3-THE-BODY-RAISES-THE-BOXS-LINE-FROM-THE-CONTROLLERS-OWN-OWED-INTERRUPT-V1.md): THE CLAIM'S TEST ON THE PRODUCT BUILD ═══
# THE CLAIM (archi :11195 (2), :11202): at any pace of a person each key is drawn with no later key needed, inside a bound taken from a measure; the last key of a line is taken alone. The two windows run the PRODUCT build (no -DP5K_MEASURE:
# the program's own 'K <n>' lines and the sender's own times are all the verdict reads; no line is added to the product for the test). A window that shows no loss is a FIGURE; a window that loses a key, or draws one late, is a RED of the build.
K3_KEYS = 100                  # the keys of one window: the 200 events of ProgramK200M, two events a key (a press and a release)
K3_SILENCE_S = 60.0            # THE SILENCE of window (b): the plan's own 60 s with no key before the one key
K3_PLANT = "-DPLANT_SH1_K3_NO_RAISE"      # the one lab word that leaves the whole of the part out of the body (the body's object is then the base's)
K5_PLANT = "-DPLANT_SH1_K5_NO_WORD"      # AWIG-SH1 K5: the one lab word that leaves the worker's clock word and the body's line about it out of the body (the product's object is then the start commit's)
K3_SLOW_PHASES = ((K3_KEYS, 0.0),)                                  # window (a): every key at the slow pace, no silence
K3_SILENT_PHASES = ((K3_KEYS - 1, K3_SILENCE_S), (1, 0.0))          # window (b): all but one key at the slow pace, 60 s of silence, then ONE key and no later key
K3_WINDOWS = {"slow": ("k3slow", K3_SLOW_PHASES), "silent": ("k3silent", K3_SILENT_PHASES)}
K3_MIDDLE_NOTE_S = 0.3         # archi :11206: a window's middle lag above this goes to archi as a figure for the owner's page
NO_BACKLOG_KEYS = 10           # "the first ten keys" of SH1-P5KM's waiting window: the keys before any backlog could stand
P5KM_WAIT_SERIAL = os.path.join(ROOT, "planning", "evidence", "AWIG-SH1-P5KM-THE-KEY-ROADS-TIME-MEASURED-IN-A-LAB-ONLY-BUILD-V2", "serial-measure100.txt")

_BOUND_OLD = "        sil.append((s0, time.time(), k0, len(kt)))\nexcept OSError as e:\n"
assert SENDER_SILENT_TEXT.count(_BOUND_OLD) == 1 and SENDER_SILENT_TEXT.count("PHASES = @PHASES@\n") == 1
SENDER_BOUND_TEXT = SENDER_SILENT_TEXT.replace(_BOUND_OLD, "        sil.append((s0, time.time(), k0, len(kt)))\n    end = time.time() + LINGER\n    while time.time() < end and len(kt) < len(keys):\n        poll()\n        time.sleep(0.02)\nexcept OSError as e:\n").replace("PHASES = @PHASES@\n", "PHASES = @PHASES@\nLINGER = @LINGER@\n").replace('print("SENDER-STOP %s" % stop)\n', 'print("SEND-T0-EPOCH %.6f" % t0)\nprint("SENDER-STOP %s" % stop)\n')


def sender_bound_text(phases, linger_s):
    """the claim's sender: the silent sender's text (keys in PHASES, the serial polled all the while, its lines) with ONE more wait after the last send: at most `linger_s` for the program's last 'K' line, so the last key's own lag is read with no later key."""
    return SENDER_BOUND_TEXT.replace("@PHASES@", repr([(int(c), float(s)) for c, s in phases])).replace("@LINGER@", repr(float(linger_s)))


def the_bound(header=None):
    """THE BOUND, DERIVED and never typed (the plan, design (5)): the least whole second above the worst lag of the first ten keys of SH1-P5KM's waiting window (no backlog stood there), read from that window's kept header, the sender's own `times=` list."""
    if header is None:
        with open(P5KM_WAIT_SERIAL, encoding="utf-8", errors="replace") as f:
            header = f.read(20000)
    m = re.search(r"KEYS-SENT n=\d+ taken=\d+ lost=\S+ times=(\S+)", header)
    if not m:
        raise AssertionError("the kept waiting window's sender line is absent: the bound cannot be derived")
    first = [float(x) for x in m.group(1).split(",")[:NO_BACKLOG_KEYS] if x != "lost"]
    if not first:
        raise AssertionError("no lag of the first keys stands: the bound cannot be derived")
    return int(math.floor(max(first))) + 1


def bound_lags(sd):
    """each key's lag from its send to the 'K <n>' line that is its own, in seconds, one a send in the order sent (None where no line is its own): the sender's own times. Where sd holds names (AWIG-SH1 K6) the line is the one its code names; else it is the line of the same number."""
    return [lag for _j, _kn, lag in lag_rows(sd)]


# ═══ THE PLACE OF A LATE KEY BESIDE THE PRESSURE RECORD (AWIG-SH1 K3, mtr :11230 M1 to M5, archi :11226 and :11227) ═══
PRESSURE_RECORD = "pressure-record.txt"        # one file in a window's evidence folder, one line a sample (mgr's recorder, :11230 M2); the test reads this and nothing else
PRESSURE_FIELDS = ("H0", "H1", "G", "gmem-some", "gmem-full", "gio-some", "gio-full", "gcpu-some", "hmem-some", "hmem-full", "hio-some", "hio-full", "hcpu-some")      # H0 and H1: the host's epoch before and after the guest was read; G: the guest's time.time; the totals: the files' 'total=' values in microseconds
PRESSURE_CLOCKS = ("H0", "H1", "G")
PRESSURE_RECORDS = (("host memory", "hmem-full", True), ("host io", "hio-full", True), ("guest memory", "gmem-full", False), ("guest io", "gio-full", False))      # the four records the compare reads: the 'full' totals; True = a host record (its time on the guest's clock is known to the line's gap)
PRESSURE_EPS_S = 1e-6          # the totals' own resolution (a microsecond): a figure within it of the excess reaches it


def pressure_samples(text):
    """the record's lines as samples, in the order of the guest's clock: a line with a field absent or with no number in it is SKIPPED and its number kept (mgr's format, M2); returns (the samples, the numbers of the skipped lines, the count of lines read)."""
    samples, skipped, read = [], [], 0
    for no, ln in enumerate((text or "").split("\n"), 1):
        ln = ln.strip()
        if not ln:
            continue
        read += 1
        kv = dict(re.findall(r"(\S+?)=(\S+)", ln))
        try:
            s = dict((f, float(kv[f]) if f in PRESSURE_CLOCKS else int(kv[f])) for f in PRESSURE_FIELDS)
        except (KeyError, ValueError):
            skipped.append(no)
            continue
        if s["H1"] < s["H0"]:
            skipped.append(no)
            continue
        s["line"] = no
        samples.append(s)
    samples.sort(key=lambda s: (s["G"], s["line"]))
    return samples, skipped, read


def pressure_intervals(samples, field, host):
    """each two samples next to each other in the record, as one interval on the guest's clock: (line a, line b, start, end, S = the rise of the 'full' total in seconds, the clock error of the start, that of the end). A host record's time on the guest's clock is the line's G within the gap of its two clock reads (H1 - H0), so each end carries its line's gap; a guest record is on the guest's clock: the error is 0. An interval whose clock or total went backwards is left out (its time is then no one's)."""
    out = []
    for a, b in zip(samples, samples[1:]):
        d, s = b["G"] - a["G"], (b[field] - a[field]) * 1e-6
        if d <= 0 or s < 0:
            continue
        out.append((a["line"], b["line"], a["G"], b["G"], s, (a["H1"] - a["H0"]) if host else 0.0, (b["H1"] - b["H0"]) if host else 0.0))
    return out


def stall_in_span(intervals, t_from, t_to):
    """what one record says of the span [t_from, t_to] (mtr :11230 M3): for each interval of length D whose total rose by S and which overlaps the span by O, the LEAST stall inside the span is max(0, S - (D - O)) and the MOST is min(S, O); both summed over the intervals, the span's own time that the record does not cover added to the most (the record cannot say what happened there). THE CLOCK ERROR IS TAKEN AGAINST THE CLAIM BEING MADE (my HOW, named at the hand-back): each end of an interval may stand its error earlier or later, so the interval is read at its WIDEST: the least counts the stall that must lie inside the span even if the interval reaches that far outside it (a LAB'S verdict survives the error), the most counts the span's overlap with the widest interval (a STICK'S verdict survives it too: an error as long as the sampling would otherwise read as a stall that was never there). Returns (least, most, the intervals that rose and overlap: (line a, line b, S, O))."""
    least = most = covered = 0.0
    used = []
    for la, lb, ta, tb, s, ea, eb in intervals:
        lo, hi = ta - ea, tb + eb
        o_raw = max(0.0, min(tb, t_to) - max(ta, t_from))
        covered += o_raw
        outside = max(0.0, min(hi, t_from) - lo) + max(0.0, hi - max(lo, t_to))
        least += max(0.0, s - outside)
        most += min(s, max(0.0, min(hi, t_to) - max(lo, t_from)))
        if s > 0 and o_raw > 0:
            used.append((la, lb, s, o_raw))
    span = t_to - t_from
    return min(span, least), min(span, most + max(0.0, span - covered)), used


def place_late_keys(sd, bound, record):
    """each key over the bound, PLACED against the record (mtr :11230 M3, M4): its span on the guest's clock (its send to its 'K' line), its EXCESS (its lag less the bound), and for each of the four records its least and most stall inside the span. THE LARGEST SINGLE RECORD DECIDES, never a sum: LAB'S where a record's least reaches the excess; THE STICK'S where every record's most stays under it; UNPLACED otherwise (and where no record or no clock stands: never read as the lab's). Returns one dict a key."""
    samples, _skipped, _read = pressure_samples(record) if record is not None else ([], [], 0)
    t0 = sd.get("t0_epoch")
    rows = []
    for i, kn, lag in lag_rows(sd):      # AWIG-SH1 K6: i is the send, kn the 'K' line that is its key (the named one where sd holds names, else i)
        if lag is None or lag <= bound:
            continue
        row = {"key": i, "k": kn, "lag": lag, "excess": lag - bound, "per": {}, "by": None, "least": 0.0, "most": 0.0, "used": []}
        if t0 is None:
            row.update(verdict="UNPLACED", why="the sender's SEND-T0-EPOCH line is absent: the key's span is not on the guest's clock")
        elif len(samples) < 2:
            row.update(verdict="UNPLACED", why="no record stands" if record is None else "the record holds %d usable lines: no interval to read" % len(samples))
        else:
            t_from, t_to = t0 + sd["sends"][i - 1], t0 + sd["k_at"][kn]
            for name, field, host in PRESSURE_RECORDS:
                row["per"][name] = stall_in_span(pressure_intervals(samples, field, host), t_from, t_to)
            lab = max(row["per"], key=lambda n: row["per"][n][0])
            stick = max(row["per"], key=lambda n: row["per"][n][1])
            if row["per"][lab][0] + PRESSURE_EPS_S >= row["excess"]:
                row.update(verdict="LAB'S", by=lab, least=row["per"][lab][0], most=row["per"][lab][1], used=row["per"][lab][2])
            elif row["per"][stick][1] + PRESSURE_EPS_S < row["excess"]:
                row.update(verdict="STICK'S", by=stick, least=row["per"][stick][0], most=row["per"][stick][1], used=row["per"][stick][2])
            else:
                row.update(verdict="UNPLACED", by=stick, least=row["per"][lab][0], most=row["per"][stick][1], used=row["per"][stick][2])
            row["why"] = None
        rows.append(row)
    return rows


def placed_words(row):
    """one key's placing as words: the verdict and the figures it stands on."""
    if row["verdict"] == "LAB'S":
        return "THE LAB'S: %s holds a full stall of at least %.2f s inside its span, its excess is %.2f s (record lines %s)" % (row["by"], row["least"], row["excess"], "; ".join("%d-%d: +%.2f s over %.2f s of the span" % u for u in row["used"]) or "none")
    if row["verdict"] == "STICK'S":
        return "THE STICK'S: no record holds more than %.2f s of full stall inside its span (the most is by %s), under its excess of %.2f s; it comes to archi with its serial" % (row["most"], row["by"], row["excess"])
    if row.get("why"):
        return "UNPLACED: %s; never read as the lab's" % row["why"]
    return "UNPLACED: the record's least stall inside its span is %.2f s and its most %.2f s (by %s), its excess is %.2f s: the stall cannot be placed inside the span; never read as the lab's" % (row["least"], row["most"], row["by"], row["excess"])


def late_runs(sd, bound):
    """the runs of keys over the bound (keys next to each other), each as (first key, last key, the seconds from the ready line as the sender saw it to the send of the run's first key or None where the sender never saw it): archi :11227 (4), mtr :11230 M5."""
    runs, cur = [], None
    lags = bound_lags(sd)
    for i in range(1, sd["n"] + 1):
        over = lags[i - 1] is not None and lags[i - 1] > bound
        if over and cur is None:
            cur = [i, i]
        elif over:
            cur[1] = i
        elif cur is not None:
            runs.append(cur)
            cur = None
    if cur is not None:
        runs.append(cur)
    return [(a, b, None if sd["ready_seen"] is None else sd["sends"][a - 1] - sd["ready_seen"]) for a, b in runs]


def placement_table(sd, bound, record):
    """the window's table of the late keys against the record (text): the record read, each key over the bound placed with its record lines, the count of each kind, the stalls' place."""
    samples, skipped, read = pressure_samples(record) if record is not None else ([], [], 0)
    out = ["", "THE KEYS OVER THE BOUND PLACED AGAINST THE PRESSURE RECORD (AWIG-SH1 K3: a key's excess is its lag less the bound; the four records are the full-stall totals of the host's memory and io and of the lab guest's memory and io; the largest single record decides)"]
    if record is None:
        out.append("THE RECORD: absent (no %s in the window's evidence folder)" % PRESSURE_RECORD)
    else:
        out.append("THE RECORD: %d lines read, %d usable%s, from guest clock %s to %s" % (read, len(samples), (", %d SKIPPED for a field absent or no number (lines %s)" % (len(skipped), ",".join(str(x) for x in skipped[:12]) + (",..." if len(skipped) > 12 else ""))) if skipped else "", ("%.3f" % samples[0]["G"]) if samples else "none", ("%.3f" % samples[-1]["G"]) if samples else "none"))
    rows = place_late_keys(sd, bound, record)
    if not rows:
        out.append("no key is over the bound of %d s: nothing to place" % bound)
    for r in rows:
        out.append("key %d: lag %.2f s, excess %.2f s, span %s: %s" % (r["key"], r["lag"], r["excess"], ("from guest clock %.3f to %.3f" % (sd["t0_epoch"] + sd["sends"][r["key"] - 1], sd["t0_epoch"] + sd["k_at"][r["k"]])) if sd.get("t0_epoch") is not None else "not on the guest's clock", placed_words(r)))
    kinds = dict((k, [r["key"] for r in rows if r["verdict"] == k]) for k in ("LAB'S", "STICK'S", "UNPLACED"))
    out.append("OVER THE BOUND: %d keys; THE LAB'S %d (%s); THE STICK'S %d (%s); UNPLACED %d (%s)" % tuple([len(rows)] + sum(([len(kinds[k]), ",".join(str(x) for x in kinds[k]) or "none"] for k in ("LAB'S", "STICK'S", "UNPLACED")), [])))
    for a, b, secs in late_runs(sd, bound):
        out.append("STALLS' PLACE: keys %s: the run's first key was sent %s" % ("%d to %d" % (a, b) if a != b else "%d" % a, ("%.2f s after the ready line as the sender saw it (READY-LINE seen-at %.3f s from the first send)" % (secs, sd["ready_seen"])) if secs is not None else "and the sender never saw the ready line"))
    return "\n".join(out) + "\n"


def late_keys_held(sent, serial, keys):
    """THE PLANT's HOLD (mtr :11233, archi :11231 (2)): a key HELD, never a key only late. Read from the window's sender lines and serial, each reading named. H1 NEVER: the table's 'never taken' is not none at the window's end (where the sender's lines are absent, the serial's own 'K' lines are counted against the keys). H2 A SILENCE PASSED: a silence of the sender at whose end the 'K' lines standing fall short of the keys sent before it. H3 AN ADDED FORM: the program's end reads a last value of 2, or more events than twice the keys sent. [] is no held key (a plant window with none is NO RESULT)."""
    held = []
    sd = paced_sender_lines(sent, serial)
    nm = sd.get("named") if sd is not None else None
    if nm is not None:      # AWIG-SH1 K6: each key is the one its code names, so a key lost early is H1 and never a hold at a later silence
        if nm["lost"]:
            held.append("H1 NEVER: key %s never taken ('never taken' is not none at the window's end; each taken key is named by its code)" % ",".join(str(x) for x in nm["lost"]))
        for k in nm["ambiguous"]:
            held.append("H1 NEVER: %s" % ambiguous_words(k))
        for no, a, _b, _k0, k1 in (silence_lines(sent) or []):
            late = [j for j, t in enumerate(sd["sends"], 1) if t <= a + 1e-9 and nm["n_of_send"].get(j, 0) > k1]
            if late:
                held.append("H2 A SILENCE PASSED: silence %d ended with %d 'K' lines standing; the key(s) %s, sent before it, were taken only after (each named by its code): not taken before a later key was sent" % (no, k1, ",".join(str(j) for j in late)))
    elif sd is not None:
        if sd["lost"]:
            held.append("H1 NEVER: key %s never taken ('never taken' is not none at the window's end)" % ",".join(str(x) for x in sd["lost"]))
        for no, a, _b, _k0, k1 in (silence_lines(sent) or []):
            before = len([s for s in sd["sends"] if s <= a + 1e-9])
            if k1 < before:
                held.append("H2 A SILENCE PASSED: silence %d ended with %d 'K' lines standing for the %d keys sent before it: %d key(s) not taken before a later key was sent" % (no, k1, before, before - k1))
    else:
        standing = len(set(key_lines(serial or "")))
        if standing < keys:
            held.append("H1 NEVER, read from the serial (the sender's lines are absent): %d 'K' lines stand for %d keys" % (standing, keys))
    e = ends_of(serial or "")
    if e is not None and not kc_lines(serial or "") and (e[2] == 2 or e[0] > 2 * keys):      # M16: where the program names its added events a repeat is NAMED in the table, no hold by itself
        held.append("H3 AN ADDED FORM: the program's end reads events=%d (the keys sent give %d) and a last value of %d (2 is a repeat of a key held down)" % (e[0], 2 * keys, e[2]))
    return held


def bound_verdict(sent, serial, keys, bound, silent_after=None, record=None):
    """THE CLAIM's VERDICT of one product window; [] is green. silent_after=None is window (a): EVERY key is taken and drawn inside the bound. silent_after=n is window (b): the n keys before the silence all stand taken when it ends, the
    ONE key after it is taken and drawn inside the bound with no later key sent. Both: the program took every event and its last event is a release (a repeat as the last event is the signature of a held release)."""
    probs = []
    sd = paced_sender_lines(sent, serial)
    if sd is None:
        return ["the sender's lines are absent: no verdict can be made"]
    stop = re.search(r"^SENDER-STOP (.*)$", sent or "", re.M)
    if sd["n"] != keys:
        probs.append("the sender sent %d of %d keys (%s)" % (sd["n"], keys, stop.group(1) if stop else "no stop line"))
    lags = bound_lags(sd)
    placed = dict((r["key"], r) for r in place_late_keys(sd, bound, record))      # mtr :11230 M4: a key over the bound passes only where the record places it as THE LAB'S; THE STICK'S and UNPLACED keys red the window
    judged = range(1, sd["n"] + 1) if silent_after is None else ([sd["n"]] if sd["n"] > silent_after else [])
    for i in judged:
        lag = lags[i - 1]
        if lag is None:
            probs.append(key_words(sd, i))
        elif lag > bound:
            if placed[i]["verdict"] != "LAB'S":
                probs.append("key %d was drawn %.2f s after its send, over the bound of %d s: %s" % (i, lag, bound, placed_words(placed[i])))
    nm = sd.get("named")
    if nm is not None:      # AWIG-SH1 K6: a taken key that no send names, and a key whose line has no code, are red apart
        probs += ["the taken key 'K %d' (code %d) is named by no send: no send of that code stands before its line" % (k["n"], k["code"]) for k in nm["unsent"]]
        probs += ["the 'K %d' line stands with no 'KC' line: that key is not named" % x for x in nm["uncoded"]]
    if silent_after is not None:
        sil = silence_lines(sent)
        if not sil:
            probs.append("the silence line is absent")
        else:
            _no, a, b, _k0, k1 = sil[0]
            if b - a < K3_SILENCE_S:
                probs.append("the silence lasted %.1f s, under %.0f s" % (b - a, K3_SILENCE_S))
            if k1 != silent_after:
                probs.append("%d of the %d keys sent before the silence stood taken when it ended: keys were held through the silence" % (k1, silent_after))
    e = ends_of(serial)
    if e is None:
        probs.append("the program's last line is absent: the boot did not end by the program's own 200 events")
    else:
        if e[0] != owed_events(serial, keys):
            probs.append("the program took %d events, not %d" % (e[0], owed_events(serial, keys)))
        if e[2] != 0:
            probs.append("the program's last event has value %d: not a release (a value 2 is a REPEAT of a key held down)" % e[2])
    return probs


def bound_table(sent, serial, bound, label="", record=None):
    """THE FIGURES KEPT (text): the bound, each block of ten keys' lag, the middle and the worst lag after the first ten keys with archi's note, the last key's lag, the silences, the program's end."""
    sd = paced_sender_lines(sent, serial)
    if sd is None:
        return "THE CLAIM'S TABLE (%s): the sender's lines are absent\n" % label
    lags = bound_lags(sd)
    nm = sd.get("named")
    out = ["THE CLAIM'S TABLE (AWIG-SH1 K3) %s: the product build, the bound %d s (derived from the first %d keys of SH1-P5KM's waiting window)" % (label, bound, NO_BACKLOG_KEYS),
           "keys sent %d, taken %d, never taken %s" % (sd["n"], sd["taken"], ",".join(str(i + 1) for i, x in enumerate(lags) if x is None and (nm is None or (i + 1) in nm["lost"])) or "none")]
    out += names_lines(sd)
    for i in range(0, len(lags), 10):
        blk = [x for x in lags[i:i + 10] if x is not None]
        out.append("keys %3d to %3d: %s" % (i + 1, min(i + 10, len(lags)), ("mean %.2f s, least %.2f s, most %.2f s over %d taken" % (sum(blk) / len(blk), min(blk), max(blk), len(blk))) if blk else "none taken"))
    after = sorted(x for x in lags[NO_BACKLOG_KEYS:] if x is not None)
    if after:
        mid = after[len(after) // 2] if len(after) % 2 else (after[len(after) // 2 - 1] + after[len(after) // 2]) / 2.0
        out.append("AFTER THE FIRST %d KEYS: middle lag %.2f s, worst lag %.2f s over %d keys%s" % (NO_BACKLOG_KEYS, mid, after[-1], len(after), ("; THE MIDDLE LAG IS ABOVE %.1f s: a figure for archi's page of the owner" % K3_MIDDLE_NOTE_S) if mid > K3_MIDDLE_NOTE_S else "; the middle lag is not above %.1f s" % K3_MIDDLE_NOTE_S))
    last = lags[-1] if lags else None
    out.append("THE LAST KEY (sent at %.2f s from the first): lag %s" % (sd["sends"][-1], ("%.2f s" % last) if last is not None else "NEVER TAKEN"))
    for no, a, b, k0, k1 in (silence_lines(sent) or []):
        out.append("silence %d: from %.2f s to %.2f s (%.1f s long); 'K' lines standing at its start %d, at its end %d" % (no, a, b, b - a, k0, k1))
    e = ends_of(serial)
    out.append("THE PROGRAM's END: %s" % ("events=%d last code 0x%04x value %d" % (e[0], e[1], e[2]) if e else "no end line"))
    ae = added_events_words(serial)
    if ae:
        out.append(ae)
    return "\n".join(out) + "\n" + placement_table(sd, bound, record)


def _k3_window(which, plant=False):
    """one product window of the claim (see _k3_window_full): the problems and the table."""
    probs, table, _b, _keys = _k3_window_full(which, plant)
    return probs, table


def _k3_window_full(which, plant=False):
    """one product window of the claim: its boot (the product build; with `plant` the same build with the whole of the part left out), the claim's sender, its ceiling derived from its keys, its pace and its silence; its serial and its table kept under AWIGOS_P5K_EVID. Returns (the problems, the table)."""
    tag, phases = K3_WINDOWS[which]
    pause = PACED_WINDOWS["a"][1]
    keys = distinct_keys_of_n(sum(c for c, _s in phases))      # AWIG-SH1 K6: the 26 letters in turn
    fault = NOLINE + (" " + K3_PLANT if plant else "")
    tag = tag + ("plant" if plant else "")
    ceil_s = paced_ceiling(keys, pause, sum(sl for _c, sl in phases))
    bound = the_bound()
    b = boot(tag, "ProgramK200M", keys, fault=fault, pause=pause, wait_s=ceil_s, sender=sender_bound_text(phases, PACED_LINGER_S))
    evid = os.environ.get("AWIGOS_P5K_EVID")
    record = _read(os.path.join(evid, PRESSURE_RECORD)) if evid and os.path.exists(os.path.join(evid, PRESSURE_RECORD)) else None      # mgr's recorder wrote it beside the window (mtr :11230 M2)
    probs = bound_verdict(b["sent"], b["serial"], len(keys), bound, None if len(phases) == 1 else phases[0][0], record)
    table = bound_table(b["sent"], b["serial"], bound, "window %s, pause %s s, ended by %s after %.1f s%s" % (which, pause, b["ended"], b["elapsed"], ", THE PLANT (the part left out)" if plant else ""), record)
    if evid:
        os.makedirs(evid, exist_ok=True)
        with open(os.path.join(evid, "table-%s.txt" % tag), "w") as f:
            f.write(table + "VERDICT: %s\n" % ("GREEN" if not probs else "RED: " + " | ".join(probs)))
        with open(os.path.join(evid, "serial-%s.txt" % tag), "w") as f:
            f.write("# boot %s: ended=%s elapsed=%.1f s -m %d class ProgramK200M keys %d pause %s first %s standing True fault %s ceiling %d sent %s\n" % (tag, b["ended"], b["elapsed"], MEM_MIB, len(keys), pause, FIRST_WAIT_S, fault, ceil_s, (b["sent"] or "").replace("\n", " | ")))
            f.write(b["serial"])
    return probs, table, b, keys


K3_COUNT_FIELDS = ("k3-raises", "k3-busy-irr", "k3-busy-isr", "k3-cut", "k3-cut-line", "k3-cut-ext") + K3_WAIT_FIELDS      # the measure line's K3 counts in print order
TICK_RE = re.compile(r"^P5K-MEASURE-T wall-tsc=(\d+) forms=(\d+)" + "".join(r" %s=(\d+)" % f for f in K3_COUNT_FIELDS) + r"(?: nraise=(\d+) nirq=(\d+) ch0-mode=(\d+))?" + r" rip=0x([0-9a-f]{16}) rflags=0x([0-9a-f]{16})\r?$", re.M)      # mtr :11252 M15: the body's own clock print; its prefix is not the measure line's, so MEASURE_RE does not take it


def tick_rows(serial):
    """the body's 'P5K-MEASURE-T' lines (one at the first exit after each 5 s of its wall time), each as a dict, with the count of 'K' lines that stand in the serial BEFORE it (the keys taken so far, read from the serial's own order, no clock between the two)."""
    rows, seen = [], set()
    for ln in (serial or "").split("\n"):
        m = TICK_RE.match(ln.rstrip("\r"))
        if m:
            g = m.groups()
            k5 = g[2 + len(K3_COUNT_FIELDS):2 + len(K3_COUNT_FIELDS) + 3]      # K5's optional group: the timer's raises and deliveries and channel 0's mode; None where the line (an earlier serial) holds none
            rows.append(dict(zip(("wall-tsc", "forms") + K3_COUNT_FIELDS, (int(x) for x in g[:2 + len(K3_COUNT_FIELDS)])), rip=int(g[-2], 16), rflags=int(g[-1], 16), keys=len(seen), **dict(zip(("nraise", "nirq", "ch0-mode"), (None if x is None else int(x) for x in k5)))))
            continue
        k = re.search(r"(?:^|[^A-Za-z0-9_])K (\d+)\r?$", ln)
        if k:
            seen.add(int(k.group(1)))
    return rows


def tick_table(serial):
    """TABLE T (mtr :11252 M15), the body's own clock in one table of its own beside the keys: at each line, the seconds from the first form (the wall count over the measure's tsc-hz), the forms handed, the keys taken so far, the guest's instruction pointer and flags, and the growth of each K3 count since the line before: a hold shows which wait grows and where the box is. '' where no such line stands."""
    rows = tick_rows(serial)
    if not rows:
        return ""
    hz = (measure_hz(serial) or [0])[0]
    short = lambda f: f[len("k3-"):]
    out = ["", "TABLE T, THE BODY'S OWN CLOCK (a line at the first exit after each 5 s of the measure's wall time; the counts are K3's, counted from the first form; 'keys' is the count of 'K' lines standing in the serial before the line)",
           "%8s %6s %5s  %-18s %-18s | growth since the line before: %s" % ("secs", "forms", "keys", "rip", "rflags", " ".join(short(f) for f in K3_COUNT_FIELDS))]
    prev = dict((f, 0) for f in K3_COUNT_FIELDS)
    for r in rows:
        out.append("%8s %6d %5d  0x%016x 0x%016x | %s" % (("%.1f" % (r["wall-tsc"] / hz)) if hz else "n/a", r["forms"], r["keys"], r["rip"], r["rflags"], " ".join("%d" % (r[f] - prev[f]) for f in K3_COUNT_FIELDS)))
        prev = r
    return "\n".join(out)


def kept_window(path):
    """a kept window's serial file (the header _k3_window_full wrote, then the serial): (the sender's lines, the serial, the keys the window sent, the header)."""
    head, _nl, serial = _read(path).partition("\n")
    m = re.search(r" keys (\d+) ", head)
    sent = head.split(" sent ", 1)[1].replace(" | ", "\n") if " sent " in head else ""
    return sent, serial, int(m.group(1)) if m else 0, head


def reread_window(folder):
    """a window's folder read again from its kept files (read only): the table, the problems and the held reading, made from its serial file and its pressure-record.txt as they stand now. For a window whose record was not whole when the window made its own table (mgr's recorder closes after the boot), and for the host cases over kept files. Returns (problems, table, held)."""
    names = sorted(n for n in os.listdir(folder) if n.startswith("serial-") and n.endswith(".txt"))
    if len(names) != 1:
        raise AssertionError("the folder %s holds %d serial files, not one" % (folder, len(names)))
    sent, serial, keys, head = kept_window(os.path.join(folder, names[0]))
    rp = os.path.join(folder, PRESSURE_RECORD)
    record = _read(rp) if os.path.exists(rp) else None
    silent = "silent" in names[0]
    bound = the_bound()
    return (bound_verdict(sent, serial, keys, bound, K3_SILENT_PHASES[0][0] if silent else None, record), bound_table(sent, serial, bound, "reread of " + names[0], record), late_keys_held(sent, serial, keys))


def mend_reading(serial, sent):
    """THE MEND's RAISES (see _mend_base) and, where the print carries them, THE BUSY PASSES (mtr :11230 M6): the passes of the mend that found the controller's event-interrupt bit set while the box's line held a request (irr) or one in service (isr); the figure the second mend would be cut from where a key stood held."""
    base = _mend_base(serial, sent)
    rows = [r for r in measure_rows(serial) if r.get("k3-busy-irr") is not None]
    if not rows:
        return base
    r = rows[-1]
    out = base + "; THE PASSES THAT FOUND THE BIT SET WITH THE LINE BUSY, counted from the first form to the print at forms %d: %d with a request pending (irr), %d with one in service (isr)" % (r["forms"], r["k3-busy-irr"], r["k3-busy-isr"])
    if r.get("k3-cut") is not None:
        out += "; THE EXITS THAT CUT AN EVENT HALF DELIVERED (mtr :11241 M13), same count: %d in all, %d at the box's controller line's vector, %d at an external interrupt's exit%s" % (r["k3-cut"], r["k3-cut-line"], r["k3-cut-ext"], ("; A HOLD WITH k3-cut-line ABOVE 0 CONFIRMS archi's lead of :11238 (4)" if r["k3-cut-line"] else ""))
    if r.get("k3-wait") is not None:
        gates = [(k[len("k3-wait-"):], r[k]) for k in K3_WAIT_FIELDS[1:] if r[k]]
        out += "; THE WAITING REQUEST (mtr :11248 M14), same count: %d exits with the controller line standing in the slave's requests; the gate that held it: %s" % (r["k3-wait"], (", ".join("%s %d" % g for g in gates) if gates else "none counted (the line stood free at each such exit)"))
    return out


def _mend_base(serial, sent):
    """THE MEND's RAISES read in a measure window (archi :11214 (2), mtr :11215 (2)), DERIVED from the body's own count printed with the measure's other counts and from the sender's own lines: a count above 0 with every key taken shows that a hold arose and the mend met it;
    a count of 0 shows nothing (the window runs again, to three times, then goes to archi); a count above 0 with keys still lost is a hold the mend did not draw."""
    rows = [r for r in measure_rows(serial) if r.get("k3-raises") is not None]
    if not rows:
        return "THE MEND'S RAISES: no print carries the k3-raises field (a build without the mend's counter, or no print stood)"
    last = rows[-1]
    sd = paced_sender_lines(sent)
    where = "counted from the first form to the last print, at forms %d (raises after it are not counted: a floor); at each print: %s" % (last["forms"], ", ".join("%d:%d" % (r["forms"], r["k3-raises"]) for r in rows))
    if last["k3-raises"] == 0:
        return "THE MEND'S RAISES: 0, %s. NO RESULT for the mechanism: a count of 0 shows nothing (the controller's bit never stood owed with the line free in this window); the window runs again, to three times, and three of 0 go to archi" % where
    if sd is None:
        return "THE MEND'S RAISES: %d, %s; the sender's lines are absent, so no key is read against it" % (last["k3-raises"], where)
    if sd["lost"]:
        return "THE MEND'S RAISES: %d, %s, AND KEYS ARE STILL LOST (places %s): the mend raised and did not draw every key" % (last["k3-raises"], where, ",".join(str(x) for x in sd["lost"]))
    return "THE MEND'S RAISES: %d, %s, WITH NO KEY HELD (%d of %d keys taken): a hold arose and the mend met it" % (last["k3-raises"], where, sd["taken"], sd["n"])


def plant_reading(probs):
    """the plant's window read (archi :11214 (3)): the plant reds only where a hold arises. Returns (a hold arose, the words)."""
    if probs:
        return True, "THE PLANT WINDOW IS RED: a hold arose with the raise left out: %s" % " | ".join(probs)
    return False, "NO RESULT: no key was held in this window with the raise left out, so the plant could not red; the window runs again, to three times, and three with no hold go to archi, never read as a failed plant"


def guest_window(name):
    """the class runs only in its window (AWIGOS_P5K_CLASSES), only when the pinned guest answers, and after the memory floor."""
    def deco(cls):
        inner = cls.__dict__.get("setUpClass")

        @classmethod
        def setUpClass(c):
            if not _selected(name):
                raise unittest.SkipTest("not in this window (AWIGOS_P5K_CLASSES)")
            _driver()._require_guest()
            _mem_wait()
            if inner is not None:
                inner.__func__(c)
        cls.setUpClass = setUpClass
        return cls
    return deco


@guest_window("road")
class TestTheRoadInTheGuest(unittest.TestCase):
    """A2 (i), THE ONE ACCEPTANCE: the plain-MSI controller with a keyboard on the lab's cell with no wired line, the switch-over by the worker's own word; at the program's first line the sender sends a, s, Enter: the program reads 6 events ending
    at 0x001c up, keys handed 6, the host vectors above those of the same cell's control boot with no key sent, no BOX-IRQ-DEV line."""

    def test_i_a_s_enter_reach_the_program_over_the_message_road(self):
        control = boot("road-control", "ProgramK0", [])      # no key sent: the program ends at the ready form, the same cell, the same worker
        b = boot("road", "ProgramK6", ["a", "s", "ret"])
        s = b["serial"]
        self.assertEqual(ended_verdict(b) + ended_verdict(control), [])
        self.assertIn("GUEST-DECLARED: standing sha256=%s equal" % b["sha"], s)
        self.assertEqual(road_verdict(s), [], "the boot's own serial (read by eye: the program's first line and its last, P3M4E-FINAL against the control's, the serial and the trail with no key, the BOX-KEYS counts)")
        self.assertEqual(rode_messages(s, control["serial"]), [])
        self.assertEqual(pool_verdict(s, control["serial"]), [], "the box returned every frame it took: the same pool at the program's exit with a key or none")


@guest_window("shown")
class TestNothingShownInTheGuest(unittest.TestCase):
    """A2 (ii), (iii): after 100 keys the body's serial and the box's trail hold no key code and no key value; 1,000 keys write no row: the trail's rows equal the control boot's."""

    def test_ii_100_keys_show_nothing(self):
        b = boot("shown100", "ProgramK200", keys_of_n(100))
        self.assertEqual(ended_verdict(b), [])
        self.assertEqual(road_verdict(b["serial"], events=200, last=(0x001F, 0)), [])

    def test_iii_1000_keys_write_no_row(self):
        control = boot("rows-control", "ProgramK0", [])
        b = boot("rows1000", "ProgramK2000", keys_of_n(1000))
        self.assertEqual(ended_verdict(b) + ended_verdict(control), [], "the program had read %d events when the boot stopped" % progress_of(b["serial"]))
        self.assertEqual(road_verdict(b["serial"], events=2000, last=(0x001F, 0)), [])
        self.assertEqual(rows_equal(b["serial"], control["serial"]), [])


class TestTheMeasureOnTheHost(unittest.TestCase):
    """THE KEY ROAD's TIME, MEASURED (AWIG-SH1 P5KM), host half: the lab-only define's regions, the product object equal without it, the measure build clean, the program's one new class, the waiting sender over a fake monitor, the verdict and the table, each shown able to fail."""
    MEASURE_REGION = re.compile(r"/\* sh1_p5k BEGIN P5K_MEASURE.*?/\* sh1_p5k END \*/\n\n", re.S)

    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.mkdtemp(prefix="p5km-")

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp, ignore_errors=True)

    def compile(self, name, text, defs=()):
        """text built as a file of the name vmx.c in a folder of its own (the object holds the file's name), with the body's own flags: (return code, stderr, the object's bytes)."""
        if not (shutil.which("gcc")):
            self.skipTest("SKIP NO-TOOLS: a host compiler is needed")
        d = os.path.join(self.tmp, name)
        os.makedirs(d, exist_ok=True)
        with open(os.path.join(d, "vmx.c"), "w", encoding="utf-8") as f:
            f.write(text)
        r = subprocess.run(["gcc"] + _flags() + list(defs) + ["-c", "vmx.c", "-o", "vmx.o"], cwd=d, capture_output=True, timeout=300)
        obj = os.path.join(d, "vmx.o")
        return r.returncode, r.stderr.decode(), (open(obj, "rb").read() if r.returncode == 0 else b"")

    def regions(self, text):
        return self.MEASURE_REGION.findall(text)

    def test_the_measure_stands_in_two_regions_each_wholly_inside_the_define(self):
        text = _read(VMX_C)
        regs = self.regions(text)
        self.assertEqual(len(regs), 2)
        for reg in regs:
            body = reg[reg.index("*/\n") + 3:reg.index("/* sh1_p5k END */")]
            self.assertTrue(body.startswith("#ifdef P5K_MEASURE\n"), "a region's code opens in the define")
            self.assertTrue(body.endswith("#endif\n"), "and closes with it")
            self.assertEqual(body.count("#ifdef P5K_MEASURE"), 1)
            self.assertEqual(len(re.findall(r"^#(?:if|ifdef|ifndef)\b", body, re.M)), len(re.findall(r"^#endif\b", body, re.M)), "one define, one end")
        self.assertEqual(text.count("P5K_MEASURE"), sum(r.count("P5K_MEASURE") for r in regs), "the define is named in the regions only")

    def test_vmx_c_alone_equals_the_base_beside_each_mark_whatever_the_other_body_files_hold(self):
        """the two cut compares of the mark's pin, for vmx.c ALONE (the module's own two pins loop over kmain.c first, so another unit's marked lines there stop them before vmx.c is read): the measure's regions are cut with the mark, the base lines stand."""
        r = "src/awigos/body/vmx.c"
        cur = _read(os.path.join(ROOT, r))
        self.assertEqual(pin_family.beside(cur, "sh1_p5i"), pin_family.beside(_git_show(r), "sh1_p5i"))
        self.assertEqual(pin_family.beside(cur, MARK), pin_family.beside(_git_show(r, START), MARK))
        self.assertNotEqual(pin_family.beside(cur.replace("\n", "\n/* a line with no mark */\n", 1), MARK), pin_family.beside(_git_show(r, START), MARK), "CONTROL: a line outside every region and with no mark reds the compare")
        stray = cur.replace("/* sh1_p5k END */\n\n", "/* sh1_p5k END */\n", 1)
        self.assertNotEqual(pin_family.beside(stray, MARK), pin_family.beside(_git_show(r, START), MARK), "a region with no blank line after it is not cut whole")

    def test_the_product_object_is_byte_for_byte_the_object_of_the_text_without_the_regions(self):
        text = _read(VMX_C)
        without = self.MEASURE_REGION.sub("", text)
        self.assertNotEqual(without, text)
        for tag, defs in (("plain", []), ("floor", INTERP_DEFS + ["-D" + NOLINE])):
            a, ea, oa = self.compile("now-" + tag, text, defs)
            b, eb, ob = self.compile("cut-" + tag, without, defs)
            self.assertEqual((a, b), (0, 0), ea + eb)
            self.assertEqual(oa, ob, tag + ": a product build moved by a byte")

    def test_the_measure_build_compiles_clean_changes_the_object_and_carries_the_prints_the_product_does_not(self):
        text = _read(VMX_C)
        defs = INTERP_DEFS + ["-D" + NOLINE]
        a, ea, prod = self.compile("prod", text, defs)
        b, eb, meas = self.compile("meas", text, defs + ["-DP5K_MEASURE"])
        self.assertEqual((a, b), (0, 0), ea + eb)
        self.assertEqual(eb, "", "no warning under the define")
        self.assertNotEqual(prod, meas)
        for s in (b"P5K-MEASURE forms=", b"P5K-MEASURE tsc-hz="):
            self.assertIn(s, meas)
            self.assertNotIn(s, prod)

    def test_plant_a_region_with_its_define_lifted_reds_the_byte_compare_of_the_product_build(self):
        """the sabotage plant, in a scratch text (never the file): the first region's guard made always true, so its prints and counters stand in the product; the byte compare of the product build against the cut text then reds. The control: the text as it is passes the same compare."""
        text = _read(VMX_C)
        without = self.MEASURE_REGION.sub("", text)
        defs = INTERP_DEFS + ["-D" + NOLINE]
        sab = text.replace("#ifdef P5K_MEASURE\n", "#if 1\n", 1)
        self.assertNotEqual(sab, text)
        a, ea, oa = self.compile("plant", sab, defs)
        b, eb, ob = self.compile("plant-cut", without, defs)
        self.assertEqual((a, b), (0, 0), ea + eb)
        self.assertNotEqual(oa, ob, "the lifted guard must change the product object")
        a2, _e, o2 = self.compile("control", text, defs)
        self.assertEqual(o2, ob)

    def test_the_program_has_one_new_class_that_prints_a_line_a_release_and_every_other_class_prints_as_at_base(self):
        if ROOT not in sys.path:
            sys.path.insert(0, ROOT)
        from tests.fixtures.sh1_p5t_turns import turns_program as tp
        self.assertEqual(unittest.TestLoader().loadTestsFromName(RUNMOD % "ProgramK200M").countTestCases(), 1)
        self.assertTrue(tp.ProgramK200M.KEYED)
        self.assertEqual(tp.ProgramK200M.N, tp.ProgramK200.N)
        self.assertEqual(tp.ProgramK200M.RELEASES, tp.ProgramK200M.N // 2, "the keyed class ends after its 100th release, a release a key and two events a key (AWIG-SH1 K3 M16)")
        for c in (tp.ProgramK0, tp.ProgramK6, tp.ProgramK64, tp.ProgramK200, tp.ProgramK2000):
            self.assertIsNone(c.RELEASES, c.__name__)
        for c in (tp.ProgramK0, tp.ProgramK6, tp.ProgramK64, tp.ProgramK200, tp.ProgramK2000):
            self.assertFalse(c.KEYED, c.__name__)

        def feed(keyed):
            r, w = os.pipe()
            os.write(w, b"".join(bytes([c & 255, c >> 8, v, m]) for c, v, m in ((0, 0, 0x52), (0x1E, 1, 0x4B), (0x1E, 0, 0x4B), (0x1F, 1, 0x4B), (0x1F, 0, 0x4B))))
            os.close(w)
            said, keyed_said = [], []
            res = tp.run_k(4, r, runmod=os.path.join(FIXT, "turns_program.py"), say=said.append, progress=said.append, keyed=keyed_said.append if keyed else None)
            os.close(r)
            return res, said, keyed_said
        base, said0, k0 = feed(False)
        meas, said1, k1 = feed(True)
        self.assertEqual(base, meas, "the counts are the same with the line on")
        self.assertEqual((said0, k0), (said1, []), "a class with no callback prints nothing more")
        self.assertEqual([x for x in k1 if x.startswith("K ")], ["K 1", "K 2"], "one K line after each release, not after a press")
        self.assertEqual(k1, ["K 1", "KC 1 %d" % 0x1E, "K 2", "KC 2 %d" % 0x1F], "the K line and then the KC line, the release's code, after each release (AWIG-SH1 K6)")
        src = _read(os.path.join(FIXT, "turns_program.py"))
        self.assertNotRegex(src, r"time\.(monotonic|time|perf_counter)\(", "the program reads no clock")

    def test_the_keyed_class_ends_at_its_last_release_counts_every_event_and_names_each_one_beyond_two_a_key(self):
        if ROOT not in sys.path:
            sys.path.insert(0, ROOT)
        from tests.fixtures.sh1_p5t_turns import turns_program as tp

        def feed(events, **kw):
            r, w = os.pipe()
            os.write(w, b"".join(bytes([c & 255, c >> 8, v, m]) for c, v, m in [(0, 0, 0x52)] + events))
            os.close(w)
            lines = []
            res = tp.run_k(4, r, runmod=os.path.join(FIXT, "turns_program.py"), keyed=lines.append, **kw)
            os.close(r)
            return res, lines
        key = lambda c, *vs: [(c, v, 0x4B) for v in vs]
        res, lines = feed(key(0x1E, 1, 2, 2, 0) + key(0x1F, 1, 0) + key(0x20, 1), releases=2)
        self.assertEqual((res[0], res[1], res[2], res[3]), (6, 0x1F, 0, 0), "it ends at the 2nd release: the 3rd key's press is not read, every event read is counted, the last event is a release")
        self.assertEqual(lines, ["KE 2 %d 2" % 0x1E, "KE 3 %d 2" % 0x1E, "K 1", "KC 1 %d" % 0x1E, "K 2", "KC 2 %d" % 0x1F], "each added event is named by its place and value; the K and KC lines stand as before")
        res0, lines0 = feed(key(0x1E, 1, 0) + key(0x1F, 1, 0) + key(0x20, 1, 0), releases=2)
        self.assertEqual((res0[0], lines0), (4, ["K 1", "KC 1 %d" % 0x1E, "K 2", "KC 2 %d" % 0x1F]), "with no added event no KE line stands")
        res1, lines1 = feed(key(0x1E, 0, 1, 1, 0), releases=2)
        self.assertEqual(lines1, ["K 1", "KC 1 %d" % 0x1E, "KE 1 %d 0" % 0x1E, "KE 3 %d 1" % 0x1E, "K 2", "KC 2 %d" % 0x1E], "a release with no press and a press with a key down are named too")
        res2, lines2 = feed(key(0x1E, 1, 0) + key(0x1F, 1, 0))
        self.assertEqual((res2[0], lines2), (4, ["K 1", "KC 1 %d" % 0x1E, "K 2", "KC 2 %d" % 0x1F]), "with no releases given it ends after N events, as it did")

    def fake_run(self, name, wait_s, delay, lose=(), keys="a,s,a,s,a"):
        """the waiting sender over a fake monitor and a fake program: the monitor answers each sendkey, and writes the program's 'K <n>' line `delay` s after it (none for the keys of `lose`). Returns (the sender's line, [(key, time sent)], {k line number: time written})."""
        d = os.path.join(self.tmp, name)
        os.makedirs(d)
        sockp, ser = os.path.join(d, "mon-t.sock"), os.path.join(d, "serial-t.txt")
        with open(ser, "w") as f:
            f.write("P5K-PROGRAM-K ready\n")
        srv = socket.socket(socket.AF_UNIX)
        srv.bind(sockp)
        srv.listen(1)
        sends, kt, timers = [], {}, []

        def write_k(n):
            with open(ser, "a") as f:
                f.write("K %d\n" % n)
            kt[n] = time.time()

        def serve():
            c, _a = srv.accept()
            c.send(b"(qemu) ")
            n = taken = 0
            buf = b""
            while True:
                try:
                    data = c.recv(4096)
                except OSError:
                    return
                if not data:
                    return
                buf += data
                while b"\n" in buf:
                    ln, buf = buf.split(b"\n", 1)
                    if ln.startswith(b"sendkey"):
                        n += 1
                        sends.append((n, time.time()))
                        if n not in lose:
                            taken += 1
                            th = threading.Timer(delay, write_k, args=(taken,))
                            th.start()
                            timers.append(th)
                        c.send(b"(qemu) ")
        st = threading.Thread(target=serve, daemon=True)
        st.start()
        sp = os.path.join(d, "sender.py")
        with open(sp, "w") as f:
            f.write(sender_wait_text(wait_s))
        r = subprocess.run([sys.executable, sp, sockp, keys, "0", "0"], capture_output=True, timeout=120)
        for th in timers:
            th.join(10)
        srv.close()
        self.assertEqual(r.returncode, 0, r.stderr.decode())
        return r.stdout.decode().strip(), sends, kt

    @staticmethod
    def before_next(sends, kt, lost=()):
        """THE CHECK: every key's 'K' line stood in the serial before the next key was sent (a lost key has none). Its problems, or [] when it holds."""
        probs = []
        taken = 0
        for (n, _t), (n2, t2) in zip(sends, sends[1:]):
            if n in lost:
                continue
            taken += 1
            if taken not in kt or kt[taken] > t2:
                probs.append("key %d's K line is not in the serial before key %d is sent" % (n, n2))
        return probs

    def test_the_waiting_sender_sends_each_key_only_after_the_last_was_taken(self):
        line, sends, kt = self.fake_run("w1", 2.0, 0.15)
        self.assertEqual(len(sends), 5)
        self.assertEqual(self.before_next(sends, kt), [])
        self.assertRegex(line, r"^KEYS-SENT n=5 taken=5 lost=none times=([0-9.]+,){4}[0-9.]+$")

    def test_plant_the_waiting_sender_given_a_wait_of_0_s_reds_the_check_that_every_k_line_came_before_the_next_key(self):
        line, sends, kt = self.fake_run("w0", 0.0, 0.3)
        self.assertNotEqual(self.before_next(sends, kt), [], "with no wait the keys are sent at once and the K lines come after")
        self.assertIn("taken=0", line)

    def test_a_key_with_no_k_line_in_the_time_is_counted_lost_named_and_the_next_is_sent(self):
        line, sends, kt = self.fake_run("wl", 0.8, 0.1, lose=(3,))
        self.assertEqual(len(sends), 5)
        self.assertIn("taken=4 lost=3 ", line)
        self.assertRegex(line, r"times=[0-9.]+,[0-9.]+,lost,[0-9.]+,[0-9.]+$")
        self.assertGreaterEqual(sends[3][1] - sends[2][1], 0.8, "the next key waits the whole time first")
        self.assertEqual(self.before_next(sends, kt, lost=(3,)), [])

    def test_boot_takes_one_optional_sender_whose_default_is_the_kept_sender_and_a_second_text_gets_its_own_file_name(self):
        sig = inspect.signature(boot)
        self.assertIsNone(sig.parameters["sender"].default)
        self.assertEqual(_sender_of(None), ("sender.py", SENDER_PY))
        name, text = _sender_of(SENDER_WAIT_PY)
        self.assertNotEqual(name, "sender.py")
        self.assertEqual(text, SENDER_WAIT_PY)
        self.assertNotEqual(SENDER_WAIT_PY, SENDER_PY)
        self.assertEqual(measure_ceiling(keys_of_n(100), FIRST_WAIT_S), int(BOOT_BASE_S + FIRST_WAIT_S + 100 * KEY_WAIT_S + 60))

    @staticmethod
    def good_serial(keys=100, skip=None):
        lines = ["P5K-PROGRAM-K ready", "P5K-MEASURE tsc-hz=2000000000"]
        for n, forms in enumerate((50, 100, 150, 200)):
            lines.append("P5K-MEASURE forms=%d drops=0 turns-timer=%d turns-form=%d turns-stop=0 turns-other=1 wall-tsc=%d run-tsc=%d idle-tsc=%d dvx-polls=%d dvx-takes=0 p3m4b-polls=%d p3m4b-takes=%d idle-waits=%d exits=%d" % (
                forms, 10 * (n + 1), forms, 4000000000 * (n + 1), 1000000000 * (n + 1), 2000000000 * (n + 1), 100 * (n + 1), 100 * (n + 1), 5 * (n + 1), 7 * (n + 1), 1000 * (n + 1)))
        lines += ["K %d" % i for i in range(1, keys + 1) if i != skip]
        lines.append("P5K-PROGRAM-K events=%d last=0x001f/0 bad=0 reads=3 runmod=True jumps=0" % (2 * keys))
        return "\n".join(lines) + "\n"

    def test_the_measure_verdict_passes_a_good_serial_and_each_part_of_it_can_fail(self):
        good = self.good_serial()
        self.assertEqual(measure_verdict(good, 100), [])
        self.assertNotEqual(measure_verdict(self.good_serial(skip=40), 100), [], "a key with no K line")
        self.assertNotEqual(measure_verdict(good.replace("P5K-MEASURE tsc-hz=2000000000\n", ""), 100), [], "no rate line")
        self.assertNotEqual(measure_verdict(good.replace("forms=150 ", "forms=151 "), 100), [], "a print at a wrong count")
        self.assertNotEqual(measure_verdict(good.replace("events=200", "events=199"), 100), [], "the program short of its events")
        self.assertNotEqual(measure_verdict(good.replace("wall-tsc=8000000000", "wall-tsc=1"), 100), [], "a figure that falls")
        self.assertNotEqual(measure_verdict(good.replace(" exits=4000", ""), 100), [], "a line with a figure missing")

    def test_the_table_holds_a_row_a_print_the_derived_outside_time_and_the_senders_blocks(self):
        sent = "KEYS-SENT n=20 taken=19 lost=7 times=" + ",".join("lost" if i == 7 else "%d.00" % (1 + i // 10) for i in range(1, 21))
        tab = measure_table(self.good_serial(), sent)
        self.assertIn("tsc-hz=2000000000", tab)
        rows = [ln for ln in tab.split("\n") if re.match(r"^ +(50|100|150|200) .*\|", ln)]
        self.assertEqual(len(rows), 4)
        self.assertRegex(rows[0], r"^   50     0     2.000    0.500    1.000     0.500 \|")     # wall 4e9 / 2e9 hz, run 1e9, idle 2e9, outside 1e9: derived
        self.assertIn("keys sent 20, taken 19, lost 7", tab)
        self.assertIn("keys   1 to  10:", tab)
        self.assertIn("the sender's line is absent", measure_table(self.good_serial(), None))


@guest_window("measure")
class TestTheKeyRoadsTimeInTheGuest(unittest.TestCase):
    """THE PART's ONE WINDOW (AWIG-SH1 P5KM): the lab-only build with -DP5K_MEASURE, ONE boot of 100 keys, each sent only when the last was taken (the waiting sender, at most KEY_WAIT_S a key), the program ProgramK200M printing 'K <n>' after each release; the body prints at each 50 forms where a key's time goes. The table is kept as text; no verdict. A boot that ends by its ceiling is NO RESULT."""

    def test_vi_100_keys_each_sent_when_the_last_was_taken_print_where_a_keys_time_goes(self):
        keys = keys_of_n(100)
        b = boot("measure100", "ProgramK200M", keys, fault=NOLINE + " -DP5K_MEASURE", pause=0.0, wait_s=measure_ceiling(keys, FIRST_WAIT_S), sender=SENDER_WAIT_PY)
        evid = os.environ.get("AWIGOS_P5K_EVID")
        if evid:
            os.makedirs(evid, exist_ok=True)
            with open(os.path.join(evid, "table-measure100.txt"), "w") as f:
                f.write(measure_table(b["serial"], b["sent"]))
            spath = os.path.join(evid, "serial-measure100.txt")
            if not os.path.exists(spath):      # the boot keeps it only under AWIGOS_P5K_KEEP=1; the window's figures are read from it, so it is kept here as well
                with open(spath, "w") as f:
                    f.write("# boot measure100: ended=%s elapsed=%.1f s -m %d class ProgramK200M keys %d standing True fault %s sent %s\n" % (b["ended"], b["elapsed"], MEM_MIB, len(keys), NOLINE + " -DP5K_MEASURE", b["sent"]))
                    f.write(b["serial"])
        self.assertEqual(ended_verdict(b), [])
        self.assertEqual(measure_verdict(b["serial"], 100), [])


class TestTheSecondMeasureOnTheHost(unittest.TestCase):
    """THE KEYS' SECOND MEASURE (AWIG-SH1 P5KM2), host half: the paced sender over a fake monitor (it does not wait), the two windows' ceilings, the verdict that reds only a window with nothing to read, the table with the loss placed, each shown able to fail."""

    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.mkdtemp(prefix="p5km2-")

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp, ignore_errors=True)

    def fake_run(self, name, pause, delay, lose=(), keys="a,s,a,s,a", linger=1.0):
        """the paced sender over a fake monitor and a fake program: the monitor answers each sendkey and writes the program's 'K <n>' line `delay` s after it (none for the keys of `lose`; the numbers go by count, as the program's do). Returns (the sender's output, [time sent of each key], {K number: time written})."""
        d = os.path.join(self.tmp, name)
        os.makedirs(d)
        sockp, ser = os.path.join(d, "mon-t.sock"), os.path.join(d, "serial-t.txt")
        with open(ser, "w") as f:
            f.write("P5K-PROGRAM-K ready\n")
        srv = socket.socket(socket.AF_UNIX)
        srv.bind(sockp)
        srv.listen(1)
        sends, kt, timers = [], {}, []

        def write_k(n):
            with open(ser, "a") as f:
                f.write("K %d\n" % n)
            kt[n] = time.time()

        def serve():
            c, _a = srv.accept()
            c.send(b"(qemu) ")
            n = taken = 0
            buf = b""
            while True:
                try:
                    data = c.recv(4096)
                except OSError:
                    return
                if not data:
                    return
                buf += data
                while b"\n" in buf:
                    ln, buf = buf.split(b"\n", 1)
                    if ln.startswith(b"sendkey"):
                        n += 1
                        sends.append(time.time())
                        if n not in lose:
                            taken += 1
                            th = threading.Timer(delay, write_k, args=(taken,))
                            th.start()
                            timers.append(th)
                        c.send(b"(qemu) ")
        st = threading.Thread(target=serve, daemon=True)
        st.start()
        sp = os.path.join(d, "sender.py")
        with open(sp, "w") as f:
            f.write(sender_paced_text(linger))
        r = subprocess.run([sys.executable, sp, sockp, keys, str(pause), "0"], capture_output=True, timeout=120)
        for th in timers:
            th.join(10)
        srv.close()
        self.assertEqual(r.returncode, 0, r.stderr.decode())
        return r.stdout.decode().strip(), sends, kt

    def test_the_paced_sender_sends_at_its_pace_without_waiting_for_the_program_and_prints_its_lines(self):
        out, sends, kt = self.fake_run("p1", 0.1, 0.6)
        self.assertEqual(len(sends), 5)
        self.assertLess(sends[1], kt[1], "key 2 is sent before the 'K 1' line stands: the sender does not wait")
        self.assertLess(sends[4], kt[1], "all five keys leave before the first 'K' line")
        sd = paced_sender_lines(out)
        self.assertIsNotNone(sd)
        self.assertEqual((sd["n"], sd["taken"], sd["lost"]), (5, 5, []))
        gaps = [b - a for a, b in zip(sd["sends"], sd["sends"][1:])]
        self.assertTrue(all(0.1 <= g < 0.35 for g in gaps), gaps)
        self.assertEqual(sorted(sd["k_at"]), [1, 2, 3, 4, 5])
        self.assertTrue(sd["ready_first"])
        self.assertRegex(out, r"(?m)^KEYS-SENT n=5 taken=5 lost=none times=([0-9.]+,){4}[0-9.]+$", "the first measure's form of line")

    def test_plant_a_sender_that_waits_for_each_k_line_reds_the_check_that_the_next_key_leaves_before_the_last_is_taken(self):
        out, sends, kt = self.fake_run("pw", 0.1, 0.6)
        waiting = [(sends[i + 1] < kt[i + 1]) for i in range(4)]
        self.assertTrue(all(waiting), "the paced sender: each next key leaves before the last 'K' line")
        d = os.path.join(self.tmp, "pwait")
        os.makedirs(d)
        # the plant: the first measure's waiting sender over the same fake would send each key only after the last was taken: the same check reds
        self.assertIn("settimeout", SENDER_PY)
        self.assertIn("poll()", SENDER_WAIT_TEXT)
        self.assertNotIn("state[\"top\"] >= want", SENDER_PACED_TEXT, "the paced text has no wait on the program")

    def test_a_key_the_program_never_takes_is_a_place_not_arrived_and_the_next_keys_are_still_sent(self):
        out, sends, kt = self.fake_run("pl", 0.1, 0.1, lose=(3,))
        self.assertEqual(len(sends), 5)
        sd = paced_sender_lines(out)
        self.assertEqual((sd["taken"], sd["lost"]), (4, [5]))
        self.assertRegex(out, r"times=[0-9.]+,[0-9.]+,[0-9.]+,[0-9.]+,lost$|times=[0-9.]+,[0-9.]+,[0-9.]+,[0-9.]+,lost\n")

    def test_boot_keeps_its_one_optional_sender_the_kept_sender_stays_and_the_paced_text_gets_its_own_file_name(self):
        self.assertIsNone(inspect.signature(boot).parameters["sender"].default)
        self.assertEqual(_sender_of(None), ("sender.py", SENDER_PY))
        name, text = _sender_of(SENDER_PACED_PY)
        self.assertNotIn(name, ("sender.py", _sender_of(SENDER_WAIT_PY)[0]))
        self.assertEqual(text, SENDER_PACED_PY)
        self.assertNotEqual(SENDER_PACED_PY, SENDER_PY)
        self.assertEqual(PACED_WINDOWS["a"][1], PAUSE_S, "window (a) is P5K's old pause")

    def test_each_windows_ceiling_is_derived_from_its_keys_and_its_pace(self):
        keys = keys_of_n(100)
        for w in ("a", "b"):
            tag, pause = PACED_WINDOWS[w]
            self.assertEqual(paced_ceiling(keys, pause), int(BOOT_BASE_S + FIRST_WAIT_S + 100 * (pause + PACED_READ_S + PER_KEY_S) + 60), w)
        self.assertGreater(paced_ceiling(keys, PACED_WINDOWS["a"][1]), paced_ceiling(keys, PACED_WINDOWS["b"][1]))
        self.assertGreater(paced_ceiling(keys, 0.5), paced_ceiling(keys_of_n(50), 0.5))
        self.assertEqual(round(10 * (PACED_WINDOWS["b"][1] + PACED_READ_S), 6), 1.0, "window (b)'s pace is 10 keys a second")

    @staticmethod
    def sent_line(n=100, skip=None, gap=0.55, delay=0.05, ready=-3.0):
        """a paced sender's output over a window of n keys, a key every `gap` s, each 'K' line `delay` s after its send (none for place `skip`, whose later K lines come a gap later)."""
        sends = [i * gap for i in range(n)]
        k_at = {}
        c = 0
        for i in range(1, n + 1):
            if skip == i:
                continue
            c += 1
            k_at[c] = sends[i - 1] + delay
        lost = [i for i in range(1, n + 1) if i not in k_at]
        times = ["%.2f" % (k_at[i] - sends[i - 1]) if i in k_at else "lost" for i in range(1, n + 1)]
        # the body's wall time from the ready form to a print, so that the derived ready form stands `ready` s from the first send
        pr = ",".join("%d:%.3f" % (f, ready + 2.0 * (f // 50)) for f in (50, 100, 150, 200))
        kcount = ",".join("%d:%d" % (i + 1, len([1 for v in k_at.values() if v <= sends[i]])) for i in range(n))
        return "KEYS-SENT n=%d taken=%d lost=%s times=%s\nSEND-AT %s\nSEND-KCOUNT %s\nK-AT %s\nPRINT-AT %s\nREADY-LINE at-first-poll=yes seen-at=0.000" % (
            n, len(k_at), ",".join(map(str, lost)) or "none", ",".join(times), ",".join("%.3f" % t for t in sends), kcount, ",".join("%d:%.3f" % (i, k_at[i]) for i in sorted(k_at)), pr)

    def test_the_table_holds_the_sends_the_ready_form_against_the_first_key_the_order_and_the_place_of_a_loss(self):
        good = TestTheMeasureOnTheHost.good_serial() + "BOX-KEYS: keys-handed=200 keys-dropped=0 ready=1\n"
        tab = paced_table(good, self.sent_line(), "window (a)")
        self.assertIn("window (a)", tab)
        self.assertIn("keys sent 100; sent over 54.45 s", tab)
        self.assertRegex(tab, r"a key every 0\.550 s")
        self.assertIn("the ready form stood", tab)
        self.assertIn("BEFORE the first key sent", tab)
        self.assertIn("keys sent before the road was open: NONE", tab)
        self.assertIn("places that did not arrive BY COUNT: none", tab)
        self.assertIn("PLACE: no loss is placed by these figures", tab)
        self.assertIn("'K' lines in the serial: 100", tab)
        # a key sent before the road is open is told apart: the estimate puts the ready form after the first key
        late = paced_table(good, self.sent_line(ready=+1.0), "w")
        self.assertIn("SOME: an estimate puts the ready form after the first key sent", late)

    def test_the_loss_stands_placed_upstream_at_the_body_or_after_it_and_in_order(self):
        base = TestTheMeasureOnTheHost.good_serial(keys=100, skip=77)      # 99 'K' lines: the serial of a window that lost one key
        up = paced_table(base + "BOX-KEYS: keys-handed=198 keys-dropped=0 ready=1\n", self.sent_line(skip=77))
        self.assertIn("UPSTREAM of the body: forms handed 198 fall short of the 200 owed by 2", up)
        self.assertIn("places that did not arrive BY COUNT: 1 of them, the places 100 to 100", up)
        self.assertIn("send 77", up, "the place: the first send after which the count stays short")
        at = paced_table(base + "BOX-KEYS: keys-handed=200 keys-dropped=2 ready=1\n", self.sent_line(skip=77))
        self.assertIn("AT the body: 2 drops", at)
        self.assertNotIn("UPSTREAM", at)
        after = paced_table(TestTheMeasureOnTheHost.good_serial(keys=99) + "BOX-KEYS: keys-handed=200 keys-dropped=0 ready=1\n", self.sent_line(skip=77))
        self.assertIn("AFTER the body: the program took 198 events of the 200 handed", after)
        stalled = paced_table(base, self.sent_line(skip=77))
        self.assertIn("a floor", stalled, "no BOX-KEYS on a ceiling end: the count is read at the last print and named a floor")

    def test_plant_a_serial_with_one_k_line_taken_out_reds_the_count_of_keys_taken_99_against_100(self):
        n = len(keys_of_n(100))      # the keys the case itself sends
        full = TestTheMeasureOnTheHost.good_serial(keys=n)
        cut = TestTheMeasureOnTheHost.good_serial(keys=n, skip=n // 2)
        self.assertEqual(len(key_lines(full)), n)
        self.assertEqual(len(key_lines(cut)), n - 1)
        self.assertIn("'K' lines in the serial: 100 (the numbers 1 to 100 in order, no gap)", paced_table(full, self.sent_line()))
        t99 = paced_table(cut, self.sent_line())
        self.assertIn("'K' lines in the serial: 99", t99)
        self.assertIn("NOT 1 to 99 in order", t99, "the missing number stands as a gap, not as a short run")
        self.assertNotIn("'K' lines in the serial: 100", t99)

    def test_the_verdict_reds_only_a_window_with_no_serial_or_no_table_and_a_stall_is_a_figure(self):
        sent = self.sent_line()
        self.assertEqual(paced_verdict(TestTheMeasureOnTheHost.good_serial(), sent), [])
        self.assertNotEqual(paced_verdict("", sent), [], "no serial")
        self.assertNotEqual(paced_verdict(TestTheMeasureOnTheHost.good_serial(), None), [], "no sender lines: no table")
        self.assertNotEqual(paced_verdict(TestTheMeasureOnTheHost.good_serial(), "KEYS-SENT n=3 taken=3 lost=none times=1,2,3"), [], "a half-printed sender")
        stalled = TestTheMeasureOnTheHost.good_serial(keys=100, skip=40).replace("P5K-PROGRAM-K events=200", "P5K-PROGRAM-K progress events=100")
        self.assertEqual(paced_verdict(stalled, self.sent_line(skip=40)), [], "a stalled window with its figures is no red")
        self.assertNotEqual(measure_verdict(stalled, 100), [], "the first measure's verdict would red it: it is not this window's gate")
        self.assertNotEqual(ended_verdict({"ended": "ceiling", "elapsed": 536.0}), [])


@guest_window("measure2a")
class TestTheKeysSecondMeasureWindowAInTheGuest(unittest.TestCase):
    """THE PART's WINDOW (a) (AWIG-SH1 P5KM2): the lab-only build with -DP5K_MEASURE, ONE boot of 100 keys, a key every 0.5 s and the sender's own read (about 0.55 s), the SENDER NOT WAITING (the paced sender), the program ProgramK200M. The table is kept as text; no verdict beyond a serial and a table. A boot that ends by its ceiling is a FIGURE."""

    def test_vii_a_100_keys_at_p5ks_old_pace_with_the_sender_not_waiting_count_where_a_loss_stands(self):
        _paced_window("a")


@guest_window("measure2b")
class TestTheKeysSecondMeasureWindowBInTheGuest(unittest.TestCase):
    """THE PART's WINDOW (b) (AWIG-SH1 P5KM2): as window (a) at the owner's rate, a key every 0.05 s and the sender's own read (about 0.1 s, 10 keys a second)."""

    def test_vii_b_100_keys_at_the_owners_rate_with_the_sender_not_waiting_count_where_a_loss_stands(self):
        _paced_window("b")


class TestTheThirdWindowOnTheHost(unittest.TestCase):
    """THE THIRD WINDOW (AWIG-SH1 P5KM2, mtr :11197): the silent sender over a fake monitor, the ceiling with the silences, the table's silence part and its three plain answers, each shown able to fail."""
    SMALL = ((3, 0.8), (1, 0.0), (2, 0.8))      # the phases of the host cases: the same shape in small times

    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.mkdtemp(prefix="p5km2c-")

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp, ignore_errors=True)

    def fake_run(self, name, phases, pause=0.1, delay=0.05, close_after=None):
        """the silent sender over a fake monitor and fake program (each key's 'K' line `delay` s after its send): (the sender's output, [time sent of each key], {K number: time written})."""
        d = os.path.join(self.tmp, name)
        os.makedirs(d)
        sockp, ser = os.path.join(d, "mon-t.sock"), os.path.join(d, "serial-t.txt")
        with open(ser, "w") as f:
            f.write("P5K-PROGRAM-K ready\n")
        srv = socket.socket(socket.AF_UNIX)
        srv.bind(sockp)
        srv.listen(1)
        sends, kt, timers = [], {}, []

        def write_k(n):
            with open(ser, "a") as f:
                f.write("K %d\n" % n)
            kt[n] = time.time()

        def serve():
            c, _a = srv.accept()
            c.send(b"(qemu) ")
            n = 0
            buf = b""
            while True:
                try:
                    data = c.recv(4096)
                except OSError:
                    return
                if not data:
                    return
                buf += data
                while b"\n" in buf:
                    ln, buf = buf.split(b"\n", 1)
                    if ln.startswith(b"sendkey"):
                        n += 1
                        sends.append(time.time())
                        th = threading.Timer(delay, write_k, args=(n,))
                        th.start()
                        timers.append(th)
                        c.send(b"(qemu) ")
                        if close_after is not None and n >= close_after:
                            c.close()      # the boot ended: the monitor's socket goes
                            return
        threading.Thread(target=serve, daemon=True).start()
        sp = os.path.join(d, "sender.py")
        with open(sp, "w") as f:
            f.write(sender_silent_text(phases))
        total = sum(c for c, _s in phases)
        r = subprocess.run([sys.executable, sp, sockp, ",".join(keys_of_n(total)), str(pause), "0"], capture_output=True, timeout=120)
        for th in timers:
            th.join(10)
        srv.close()
        self.assertEqual(r.returncode, 0, r.stderr.decode())
        return r.stdout.decode().strip(), sends, kt

    def test_the_silent_sender_sends_the_keys_in_phases_with_the_silence_between_and_prints_the_silence_line(self):
        out, sends, kt = self.fake_run("s1", self.SMALL)
        total = sum(c for c, _s in self.SMALL)
        self.assertEqual(len(sends), total)
        first_silence = self.SMALL[0][1]
        pre = self.SMALL[0][0]
        self.assertGreaterEqual(sends[pre] - sends[pre - 1], first_silence, "the one key leaves after the silence")
        self.assertLess(sends[pre + 1] - sends[pre], first_silence, "the next key follows the one key at the pace")
        sd, sil = paced_sender_lines(out), silence_lines(out)
        self.assertIsNotNone(sd)
        self.assertEqual(len(sil), len(self.SMALL))
        self.assertGreaterEqual(sil[0][2] - sil[0][1], first_silence)
        self.assertEqual((sil[0][3], sil[0][4]), (pre, pre), "a prompt road: every key before the silence stood taken at its start and at its end")
        self.assertEqual(sd["taken"], total)
        self.assertIn("NO KEY WAS HELD", silence_answer(sd, sil, self.SMALL))

    def test_a_boot_that_ends_early_closes_the_monitor_and_the_sender_still_ends_cleanly_with_its_lines(self):
        pre = self.SMALL[0][0]
        out, sends, kt = self.fake_run("s2", self.SMALL, close_after=pre - 1)      # the monitor goes before the first silence begins
        sd = paced_sender_lines(out)
        self.assertIsNotNone(sd, "its lines stand though the boot ended")
        self.assertLessEqual(sd["n"], sum(c for c, _s in self.SMALL))
        self.assertRegex(out, r"(?m)^SENDER-STOP the monitor closed after \d+ sends")
        self.assertLess(sd["n"], sum(c for c, _s in self.SMALL), "the later keys were not sent")
        tab = paced_table(self.serial_with_prints(sd["n"]), out, "window (c)")
        self.assertIn("the sender's own end: the monitor closed after", tab)
        self.assertIn("no silence stood", tab)

    def test_events_beyond_two_a_key_are_named_and_a_repeat_value_is_read_as_a_repeat(self):
        serial = self.serial_with_prints(SILENT_PHASES[0][0]) + "P5K-PROGRAM-K events=%d last=0x001f/2 bad=0 reads=3 runmod=True jumps=7\n" % (len(keys_of_n(100)) * 2)
        tab = paced_table(serial, self.silent_sent(SILENT_PHASES[0][0], SILENT_PHASES[0][0], SILENT_PHASES[0][0] + 1), "window (c)")
        self.assertIn("value 2 is a REPEAT of a key held down", tab)
        self.assertIn("events came that no key sent owes", tab)

    def test_the_ceiling_adds_the_silences_to_the_keys_at_the_pace(self):
        keys = silent_keys()
        sil = sum(s for _c, s in SILENT_PHASES)
        pause = PACED_WINDOWS["a"][1]
        self.assertEqual(paced_ceiling(keys, pause, sil), int(BOOT_BASE_S + FIRST_WAIT_S + len(keys) * (pause + PACED_READ_S + PER_KEY_S) + sil + 60))
        self.assertGreater(paced_ceiling(keys, pause, sil), paced_ceiling(keys, pause))
        self.assertEqual(len(keys), sum(c for c, _s in SILENT_PHASES))
        self.assertEqual(SILENT_PHASES[1][0], len(keys_of_n(1)), "ONE key between the two silences")

    @staticmethod
    def sd_of(pre, kc_before_one, kc_after_one, taken, n=None):
        """a sender-lines dict with the counts the answer reads (the 'K' count standing before the send after the one key)."""
        n = n or pre + 1 + 30
        kc = [0] * n
        kc[pre + 1] = kc_after_one
        return {"kcount": kc, "taken": taken, "n": n}

    def test_the_three_answers_in_plain_words_each_can_come_out_and_a_plant_changes_the_answer(self):
        pre = SILENT_PHASES[0][0]
        held_at_one = silence_answer(self.sd_of(pre, 0, pre + 1, pre + 31), [(1, 0.0, 60.0, pre - 9, pre - 9)])
        self.assertIn("CAME OUT AT THE ONE KEY", held_at_one)
        alone = silence_answer(self.sd_of(pre, 0, pre + 1, pre + 31), [(1, 0.0, 60.0, pre - 9, pre)])
        self.assertIn("CAME OUT ALONE, DURING THE SILENCE", alone)
        never = silence_answer(self.sd_of(pre, 0, pre - 9, pre - 9), [(1, 0.0, 60.0, pre - 9, pre - 9)])
        self.assertIn("NEVER CAME OUT", never)
        none_held = silence_answer(self.sd_of(pre, 0, pre + 1, pre + 31), [(1, 0.0, 60.0, pre, pre)])
        self.assertIn("NO KEY WAS HELD", none_held)
        self.assertEqual(len(set([held_at_one[:30], alone[:30], never[:30], none_held[:30]])), 4, "four different answers")
        # the plant: the count at the silence's end lifted by the one the held keys would have come out at, the answer moves from AT THE ONE KEY to ALONE
        self.assertNotEqual(held_at_one, silence_answer(self.sd_of(pre, 0, pre + 1, pre + 31), [(1, 0.0, 60.0, pre - 9, pre - 8)]))

    @staticmethod
    def serial_with_prints(keys):
        """a serial with the body's prints at forms 50 and 100 (the figures rise between) and `keys` 'K' lines."""
        lines = ["P5K-PROGRAM-K ready", "P5K-MEASURE tsc-hz=2000000000"]
        for n, forms in enumerate((50, 100)):
            lines.append("P5K-MEASURE forms=%d drops=0 turns-timer=%d turns-form=%d turns-stop=0 turns-other=1 wall-tsc=%d run-tsc=%d idle-tsc=%d dvx-polls=%d dvx-takes=0 p3m4b-polls=%d p3m4b-takes=%d idle-waits=%d exits=%d" % (
                forms, 10 * (n + 1), forms, 4000000000 * (n + 1), 1000000000 * (n + 1), 2000000000 * (n + 1), 100 * (n + 1), 100 * (n + 1), 5 * (n + 1), 7 * (n + 1), 1000 * (n + 1)))
        lines += ["K %d" % i for i in range(1, keys + 1)]
        return "\n".join(lines) + "\n"

    def silent_sent(self, k_start, k_end, after_one):
        pre, one, post = (c for c, _s in SILENT_PHASES)
        n = pre + one + post
        sends = [i * 0.55 for i in range(pre)] + [pre * 0.55 + SILENT_PHASES[0][1] + k * 0.55 for k in range(one + post)]
        kc = [min(i, pre) if i <= pre else after_one for i in range(n)]
        kc[pre + 1] = after_one
        k_at = dict((i, sends[i - 1] + 0.05) for i in range(1, n + 1))
        pr = "50:%.3f,100:%.3f" % (sends[24] + 0.1, sends[pre + one + 20] + 0.1)
        return ("KEYS-SENT n=%d taken=%d lost=none times=%s\nSEND-AT %s\nSEND-KCOUNT %s\nK-AT %s\nPRINT-AT %s\nREADY-LINE at-first-poll=yes seen-at=-1.000\nSILENCES 1:%.3f:%.3f:%d:%d,2:%.3f:%.3f:%d:%d" % (
            n, n, ",".join("0.05" for _ in range(n)), ",".join("%.3f" % x for x in sends), ",".join("%d:%d" % (i + 1, c) for i, c in enumerate(kc)),
            ",".join("%d:%.3f" % (i, k_at[i]) for i in sorted(k_at)), pr, pre * 0.55, pre * 0.55 + SILENT_PHASES[0][1], k_start, k_end, sends[-1] + 0.55, sends[-1] + 0.55 + SILENT_PHASES[2][1], n, n))

    def test_the_table_of_the_third_window_gives_the_silences_the_prints_on_both_sides_their_differences_and_the_answer(self):
        pre = SILENT_PHASES[0][0]
        total = sum(c for c, _s in SILENT_PHASES)
        tab = paced_table(self.serial_with_prints(total), self.silent_sent(pre, pre, pre + 1), "window (c)")
        self.assertIn("TABLE 7, THE SILENCE", tab)
        self.assertIn("silence 1: from", tab)
        self.assertIn("THE BODY's PRINTS ON BOTH SIDES OF THE SILENCE: the print at forms 50 stood at", tab)
        for fig in ("idle-waits", "p3m4b-polls", "turns-timer"):
            m = re.search(r"^%s +(\d+) +(\d+) +(\d+)$" % fig, tab, re.M)
            self.assertIsNotNone(m, fig)
            self.assertEqual(int(m.group(2)) - int(m.group(1)), int(m.group(3)), "the difference is the print after less the print before: " + fig)
        self.assertIn("IN PLAIN WORDS: NO KEY WAS HELD", tab)
        held = paced_table(self.serial_with_prints(total), self.silent_sent(pre - 5, pre - 5, pre + 1), "window (c)")
        self.assertIn("IN PLAIN WORDS: THE HELD KEYS CAME OUT AT THE ONE KEY", held)
        # no print after the silence: no difference is read, and the table says so
        short = paced_table(self.serial_with_prints(total).replace("forms=100 ", "forms=101 "), self.silent_sent(pre, pre, pre + 1), "window (c)")
        self.assertIn("not both stand", short)
        # a window of the paced sender has no silence part
        self.assertNotIn("TABLE 7", paced_table(TestTheMeasureOnTheHost.good_serial(), TestTheSecondMeasureOnTheHost.sent_line()))


K3_MARK = "sh1_k3"
K3_START = "4b990f3c2"       # the commit the part's compares start from: vmx.c at it is the text the part started from (every line of the part is cut by its own mark and the rest is that text)
K3_HARNESS = r"""
#include <stdint.h>
#include <stdio.h>
#include <string.h>
%(cls)s
%(structs)s
struct lnx { struct vpic pic[2]; struct pcx pcx; };
static struct p3m4e_vl *g_p3m4e_st;
static int g_raised;
static void p3m4e_raise(struct lnx *L, struct p3m4e_vl *v) { uint8_t bit = (uint8_t)(1u << (v->line - 8u)); g_raised++; L->pic[1].irr |= bit; }
%(region)s
static volatile uint32_t regs[64];
int main(int argc, char **argv) {
    /* argv: usbsts irr isr nvme class sw0 present vaok stok line   (every number in hexadecimal or decimal as strtoul reads it) */
    static struct lnx L; static struct p3m4e_vl v; uint32_t snap[64];
    if (argc != 11) { return 2; }
    uint32_t a[10];
    for (int i = 0; i < 10; i++) { a[i] = (uint32_t)strtoul(argv[i + 1], 0, 0); }
    for (int i = 0; i < 64; i++) { regs[i] = 0xA5A50000u + (uint32_t)i; }
    regs[9] = a[0];                                           /* the operational base is at byte 0x20 (CAPLENGTH): USBSTS is its second dword, regs[8 + 1] */
    for (int i = 0; i < 64; i++) { snap[i] = regs[i]; }
    v.line = (uint8_t)a[9]; v.sw[0] = (uint8_t)a[5];
    L.pcx.present = (uint8_t)a[6]; L.pcx.nvme = (uint8_t)a[3]; L.pcx.cls_ct = a[4]; L.pcx.caplen = 0x20u; L.pcx.va = a[7] ? (uint64_t)(uintptr_t)regs : 0;
    uint8_t bit = (uint8_t)(1u << (v.line - 8u));
    L.pic[1].irr = a[1] ? bit : 0; L.pic[1].isr = a[2] ? bit : 0;
    g_p3m4e_st = a[8] ? 0 : &v;
    sh1_k3_wake(&L);
    int wrote = 0;
    for (int i = 0; i < 64; i++) { if (regs[i] != snap[i]) { wrote = 1; } }
    printf("raised=%%d irr=%%u wrote=%%d\n", g_raised, (unsigned)L.pic[1].irr, wrote);
    return 0;
}
"""
# (name, argv: usbsts irr isr nvme class sw0 present vaok stnull line): the matrix of the function, each row's expected raise count
K3_XHCI = "0x0C0330"
K3_MATRIX = (
    ("owed, the line free", ("8", "0", "0", "0", K3_XHCI, "1", "1", "1", "0", "11"), 1),
    ("owed with other bits set, the line free", ("0x19", "0", "0", "0", K3_XHCI, "1", "1", "1", "0", "11"), 1),
    ("owed, another line number", ("8", "0", "0", "0", K3_XHCI, "1", "1", "1", "0", "9"), 1),
    ("not owed (the event bit clear)", ("0", "0", "0", "0", K3_XHCI, "1", "1", "1", "0", "11"), 0),
    ("not owed, the other status bits set", ("0x17", "0", "0", "0", K3_XHCI, "1", "1", "1", "0", "11"), 0),
    ("owed, the line holds a request", ("8", "1", "0", "0", K3_XHCI, "1", "1", "1", "0", "11"), 0),
    ("owed, a request in service", ("8", "0", "1", "0", K3_XHCI, "1", "1", "1", "0", "11"), 0),
    ("owed, the function marked NVM Express (the class word alone would pass)", ("8", "0", "0", "1", K3_XHCI, "1", "1", "1", "0", "11"), 0),
    ("owed, a function of another class", ("8", "0", "0", "0", "0x010802", "1", "1", "1", "0", "11"), 0),
    ("owed, the xHCI not switched to messages", ("8", "0", "0", "0", K3_XHCI, "0", "1", "1", "0", "11"), 0),
    ("owed, the function not presented", ("8", "0", "0", "0", K3_XHCI, "1", "0", "1", "0", "11"), 0),
    ("owed, no reach of the registers", ("8", "0", "0", "0", K3_XHCI, "1", "1", "0", "0", "11"), 0),
    ("owed, the service not on", ("8", "0", "0", "0", K3_XHCI, "1", "1", "1", "1", "11"), 0),
)


def _k3_fake_sent(lags, silence=None, stop="none", sends=None, t0=None):
    """a sender's output in its own form for the verdict's host cases: lags[i] is the lag of key i+1 (None = never taken); silence = (start, end, 'K' count at its start, at its end) or None."""
    n = len(lags)
    sends = sends or [0.55 * i for i in range(n)]
    kat = dict((i + 1, sends[i] + lags[i]) for i in range(n) if lags[i] is not None)
    times = ",".join(("%.2f" % lags[i]) if lags[i] is not None else "lost" for i in range(n))
    lost = ",".join(str(i + 1) for i in range(n) if lags[i] is None) or "none"
    return "\n".join([
        "KEYS-SENT n=%d taken=%d lost=%s times=%s" % (n, len(kat), lost, times),
        "SEND-AT %s" % ",".join("%.3f" % t for t in sends),
        "SEND-KCOUNT %s" % ",".join("%d:%d" % (i + 1, len([k for k, t in kat.items() if t < sends[i]])) for i in range(n)),
        "K-AT %s" % (",".join("%d:%.3f" % (i, kat[i]) for i in sorted(kat)) or "none"),
        "PRINT-AT none",
        "READY-LINE at-first-poll=no seen-at=0.100",
        "SILENCES %s" % ("1:%.3f:%.3f:%d:%d" % silence if silence else "none"),
        ] + (["SEND-T0-EPOCH %.6f" % t0] if t0 is not None else []) + [
        "SENDER-STOP %s" % stop, ""])


def _k3_end_line(events, value):
    return "P5K-PROGRAM-K events=%d last=0x001f/%d bad=0 reads=%d runmod=True jumps=7\n" % (events, value, events + 1)


class TestTheKeysMendOnTheHost(unittest.TestCase):
    """AWIG-SH1 K3 on the host: THE PART's MARK AND CUT in vmx.c; the one define and its two sources read from the repository; THE FUNCTION driven over a matrix of states (each plant red); the lab word that gives the base's object byte for byte; THE BOUND derived;
    THE CLAIM's VERDICT and its sender over a fake monitor, each shown able to fail."""

    @classmethod
    def setUpClass(cls):
        cls.vmx = _read(VMX_C)
        cls.tmp = tempfile.mkdtemp(prefix="k3-")
        i = cls.vmx.index("/* sh1_k3 BEGIN")
        cls.region = cls.vmx[i:cls.vmx.index("/* sh1_k3 END */", i) + len("/* sh1_k3 END */")]

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp, ignore_errors=True)

    # ── the mark, the cut, the places ──
    def test_the_mark_is_the_last_of_the_family_so_far_and_vmx_c_beside_it_is_the_text_it_started_from(self):
        fam = pin_family.FAMILY
        self.assertEqual(fam[fam.index("sh1_sw6t0") + 1], K3_MARK, "the mark follows the earlier parts' marks in landing order")
        for rel in sorted(os.listdir(BODY)):
            if not rel.endswith((".c", ".h", ".S")):
                continue
            r = "src/awigos/body/" + rel
            start = pin_family._git_show(ROOT, K3_START, r)
            if start is None:
                self.skipTest("SKIP NO-GIT: the start commit is not in this checkout")
            self.assertEqual(pin_family.beside(_read(os.path.join(ROOT, r)), K3_MARK), pin_family.beside(start, K3_MARK), r)

    def test_the_cut_has_teeth_a_line_with_no_mark_or_a_foreign_mark_or_an_edited_base_line_reds_it(self):
        start = pin_family._git_show(ROOT, K3_START, "src/awigos/body/vmx.c")
        if start is None:
            self.skipTest("SKIP NO-GIT: the start commit is not in this checkout")
        want = pin_family.beside(start, K3_MARK)
        self.assertEqual(pin_family.beside(self.vmx, K3_MARK), want)
        self.assertNotEqual(pin_family.beside(self.vmx.replace("\n", "\n/* a line with no mark */\n", 1), K3_MARK), want)
        self.assertNotEqual(pin_family.beside(self.vmx.replace("\n", "\n/* a line under a foreign mark sh1_k3z */\n", 1), K3_MARK), want)
        stray = self.vmx.replace("        sh1_k3_wake(L);                           /* sh1_k3 */\n", "        sh1_k3_wake(L);\n", 1)
        self.assertNotEqual(stray, self.vmx)
        self.assertNotEqual(pin_family.beside(stray, K3_MARK), want, "a line of the part without its mark is compared")
        edited = self.vmx.replace("L->dv.injected++;", "L->dv.injected += 2;", 1)
        self.assertNotEqual(pin_family.beside(edited, K3_MARK), want, "an edit of a base line is compared")

    def test_the_part_removes_no_base_line_of_vmx_c(self):
        r = subprocess.run(["git", "-C", ROOT, "diff", "-U0", K3_START, "--", "src/awigos/body/vmx.c"], capture_output=True, timeout=60)
        if r.returncode != 0:
            self.skipTest("SKIP NO-GIT")
        removed = [ln for ln in r.stdout.decode().split("\n") if ln.startswith("-") and not ln.startswith("---")]
        self.assertEqual(removed, [])

    def test_one_region_and_two_marked_calls_each_in_its_own_lawful_place_and_no_other_file_carries_the_mark(self):
        v = self.vmx
        self.assertEqual(v.count("/* sh1_k3 BEGIN"), 1)
        self.assertEqual(v.count("/* sh1_k3 END */\n\n"), 1, "a region ends with its mark and one blank line")
        outside = pin_family.region_re(K3_MARK).sub("", v)
        marked = [ln for ln in outside.split("\n") if re.search(r"sh1_k3\b", ln)]
        by_place = {"the two sites of three lines": 2 * 3, "the measure's first region: three counters lines, the macro and fourteen print fields": 3 + 1 + 14, "the measure's second region: the waiting helper, the clock's helper, the exit's read and cut count, the two helpers' calls": 19 + 27 + 2 + 2}
        self.assertEqual(len(marked), sum(by_place.values()), "two sites of three marked lines each (the #ifndef, the call, the #endif) and the seventy-four of the measure's regions (the counters' lines, the count macro, the fourteen print fields; the waiting helper, the clock's helper, the exit's read and count line and the helpers' calls), which stand inside the measure's regions")
        self.assertEqual(len([ln for ln in marked if ln.startswith("#ifndef PLANT_SH1_K3_NO_RAISE")]), 2)
        self.assertEqual(len([ln for ln in marked if ln.startswith("#endif")]), 2)
        mr = TestTheMeasureOnTheHost.MEASURE_REGION.findall(v)
        self.assertEqual(len(mr), 2)
        first = {"counters lines": 3, "count macro": 1, "print fields": 14}
        self.assertEqual(len([ln for ln in mr[0].split("\n") if re.search(r"sh1_k3\b", ln)]), sum(first.values()), "the three counters' lines, the count macro and the fourteen fields of the print (k3-raises, the two busy, the three cut, k3-wait and its seven splits): the eighteen marked lines of the measure, in its first region")
        mark2 = [ln for ln in mr[1].split("\n") if re.search(r"sh1_k3\b", ln)]
        second = {"waiting helper": 19, "clock helper": 27, "read and cut count": 2, "helpers' calls": 2}
        self.assertEqual(len(mark2), sum(second.values()), "the waiting helper (19 lines, mtr :11248 M14), the exit's one read of the event-delivery word and its one count line (mtr :11241 M13), and the helper's call: the only marked lines of the second region")
        self.assertEqual(len([ln for ln in mark2 if "vx_vmread(F_IDT_VECTORING)" in ln]), 1)
        self.assertEqual(len(re.findall(r"vx_vmread\(F_IDT_VECTORING\)", mr[1])), 1, "ONE read")
        idle = v[v.index("static int lnx_idle(struct lnx *L) {"):]
        idle = idle[:idle.index("\n}\n")]
        self.assertIn("        ch0_poll(L, now);\n#ifndef PLANT_SH1_K3_NO_RAISE                    /* sh1_k3 */\n        sh1_k3_wake(L);                           /* sh1_k3 */\n#endif                                           /* sh1_k3 */\n        p3m4b_poll(L);", idle)
        self.assertLess(idle.index("sh1_k3_wake(L);"), idle.index("if (pic_pick(L) >= 0) { break; }"), "the raise is made before the idle wait's one break")
        self.assertLess(idle.index("p3m4e_idle(L);"), idle.index("sh1_k3_wake(L);"), "after the message road's own wake")
        pause = v[v.index("void box_p5t_pause(void) {"):]
        pause = pause[:pause.index("\n}\n")]
        self.assertIn("    p5t_clock_catchup(t_pause);\n#ifndef PLANT_SH1_K3_NO_RAISE                    /* sh1_k3 */\n    if (g_p3m4e_st) { sh1_k3_wake(LNX()); }       /* sh1_k3 */\n#endif                                           /* sh1_k3 */", pause, "at each start of a box turn, after the box has taken the CPU again")
        self.assertGreater(v.index("void box_p5t_pause(void) {"), v.index("/* sh1_p5t BEGIN"))
        self.assertLess(v.index("void box_p5t_pause(void) {"), v.index("/* sh1_p5t END */"), "the turn's start line stands inside the sh1_p5t region")
        self.assertEqual(v.count("sh1_k3_wake("), 3, "its definition and its two calls, nothing else")
        for rel in sorted(os.listdir(BODY)):
            if rel != "vmx.c" and rel.endswith((".c", ".h", ".S")):
                self.assertNotRegex(_read(os.path.join(BODY, rel)), r"sh1_k3\b", rel)
        for ln in marked + [self.region]:
            for other in ("C9-P3m4", "sh1_p5", "sh1_s3b", "sw6_t", "sh1_sw6"):
                self.assertNotIn(other, ln, "the part's text names no other mark: the others count THEIR marked lines")

    def test_the_region_adds_no_static_datum_and_struct_lnx_gains_no_member(self):
        self.assertEqual(re.findall(r"^static (?!inline|void|int|uint)[^\n(]*;", self.region, re.M), [], "no file-scope datum")
        self.assertEqual(re.findall(r"^static [^\n(]*;", self.region, re.M), [])
        start = pin_family._git_show(ROOT, K3_START, "src/awigos/body/vmx.c")
        if start is None:
            self.skipTest("SKIP NO-GIT")
        body = lambda t: t[t.index("struct lnx {"):t.index("\n};\n", t.index("struct lnx {"))]
        self.assertEqual(body(self.vmx), body(start))

    # ── the one define and where its figure comes from ──
    def test_the_one_define_names_the_bit_and_both_of_its_sources_which_the_repository_holds(self):
        defs = re.findall(r"^#define SH1_K3_USBSTS_EINT (\S+)\s+/\*(.*?)\*/$", self.vmx, re.M)
        self.assertEqual(len(defs), 1)
        self.assertEqual(int(defs[0][0].rstrip("u"), 0), 8, "USBSTS bit 3")
        for src in ("tests/fixtures/c9_p5_player/irqplayer.c:113", "planning/contracts/linux-6.8.12-xhci.jsonl:66"):
            self.assertIn(src, defs[0][1], src)
        p, ln = "tests/fixtures/c9_p5_player/irqplayer.c", 113
        self.assertIn("mw(op + 4, 8u);", _read(os.path.join(ROOT, p)).split("\n")[ln - 1], "the player writes 8 to USBSTS (op + 4) to clear the event interrupt")
        self.assertIn("USBSTS: clear the event interrupt", _read(os.path.join(ROOT, p)).split("\n")[ln - 1])
        j = _read(os.path.join(ROOT, "planning/contracts/linux-6.8.12-xhci.jsonl")).split("\n")[65]
        self.assertIn("STS_EINT", j, "the driver tests the event interrupt bit")
        self.assertIn("writel(status", j, "and clears it by writing the status back")
        self.assertEqual(len(re.findall(r"\bSH1_K3_USBSTS_EINT\b", self.vmx)), 3, "its definition, its one use in the part and its one use in the measure's count macro (the busy passes read the bit through the one define)")

    def test_the_read_is_a_load_and_the_function_writes_no_register_and_reads_only_for_the_xhci_switched_to_messages(self):
        r = self.region
        self.assertEqual(len(re.findall(r"\bop\[", r)), 1, "one read of one register")
        self.assertIsNone(re.search(r"\bop\[[^\]]*\]\s*(\|=|&=|\^=|=(?!=))", r), "no write through the map")
        self.assertIsNone(re.search(r"\b(wr32|vmm_map_device|pcx_cr)\b", r), "no write, no new map, no configuration read")
        self.assertIn("volatile const uint32_t *op", r)
        for w in ("!v->sw[0]", "x->nvme", "x->cls_ct != PCX_CLS_XHCI", "x->present", "(L->pic[1].irr | L->pic[1].isr) & bit", "p3m4e_raise(L, v)"):
            self.assertIn(w, r, w)
        self.assertIn("x->caplen", r, "the operational registers start at the capability length")

    # ── the function, driven ──
    def harness(self, name, region=None, defs=()):
        if not shutil.which("gcc"):
            self.skipTest("SKIP NO-TOOLS: a host compiler is needed")
        v = self.vmx
        structs = "\n".join([re.search(r"struct vpic \{[^\n]*\};", v).group(0), re.search(r"struct pcx \{.*?\n\};", v, re.S).group(0), re.search(r"struct p3m4e_vl \{.*?\n\};", v, re.S).group(0)])
        cls = re.search(r"#define PCX_CLS_XHCI[^\n]*", v).group(0)
        src = os.path.join(self.tmp, name + ".c")
        with open(src, "w") as f:
            f.write(K3_HARNESS % {"cls": cls, "structs": structs, "region": region if region is not None else self.region})
        out = os.path.join(self.tmp, name)
        r = subprocess.run(["gcc", "-O1", "-Wall", "-Wextra", "-Werror", "-Wno-unused-function", "-Wno-unused-parameter", "-include", "stdlib.h"] + list(defs) + ["-o", out, src], capture_output=True)
        self.assertEqual(r.returncode, 0, r.stderr.decode()[-1500:])
        return out

    def drive(self, exe, args):
        r = subprocess.run([exe] + list(args), capture_output=True, timeout=30)
        self.assertEqual(r.returncode, 0, r.stderr.decode())
        return r.stdout.decode().strip()

    def test_the_function_raises_the_line_exactly_where_the_bit_is_owed_and_the_line_is_free_and_writes_nothing(self):
        exe = self.harness("good")
        for name, args, want in K3_MATRIX:
            m = re.fullmatch(r"raised=(\d+) irr=(\d+) wrote=(\d+)", self.drive(exe, args))
            self.assertIsNotNone(m, name)
            self.assertEqual(int(m.group(1)), want, name)
            self.assertEqual(m.group(3), "0", name + ": no register of the controller is written")
        m = re.fullmatch(r"raised=1 irr=(\d+) wrote=0", self.drive(exe, K3_MATRIX[2][1]))
        self.assertEqual(int(m.group(1)), 1 << 1, "the line named is the one raised: line 9 is slave bit 1")

    def test_the_measures_count_macro_counts_a_busy_pass_that_finds_the_bit_set_by_what_holds_the_line_and_a_raise_by_itself(self):
        """mtr :11230 M6, driven: the measure's own count macro (cut out of the first measure region by its text) in the function's harness. The bit set with the line busy counts k3-busy-irr where a request is pending and else k3-busy-isr where one is in service; a raise counts k3-raises; a clear bit, a free line with the bit clear, a non-xHCI function and a count that is switched off count nothing; the function writes no register."""
        reg = TestTheMeasureOnTheHost.MEASURE_REGION.findall(self.vmx)[0]
        macro = re.search(r"^#define SH1_K3_COUNT\(W, L, X, BIT\).*$", reg, re.M).group(0)
        prefix = "static uint64_t p5km_on = K3_ON;\nstatic uint64_t p5km_k3_raises, p5km_k3_busy_irr, p5km_k3_busy_isr;\n" + macro + "\n__attribute__((destructor)) static void k3_counts(void) { printf(\"counts=%d,%d,%d\\n\", (int)p5km_k3_raises, (int)p5km_k3_busy_irr, (int)p5km_k3_busy_isr); }\n"
        on = self.harness("cnt-on", region=prefix + self.region, defs=["-DK3_ON=1"])
        off = self.harness("cnt-off", region=prefix + self.region, defs=["-DK3_ON=0"])
        row = lambda usbsts, irr, isr, nvme="0", cls=K3_XHCI: (usbsts, irr, isr, nvme, cls, "1", "1", "1", "0", "11")
        cases = (
            ("bit set, a request pending", row("8", "1", "0"), (0, 1, 0)),
            ("bit set, one in service", row("8", "0", "1"), (0, 0, 1)),
            ("bit set, both: the pending request is counted", row("0x19", "1", "1"), (0, 1, 0)),
            ("bit clear, a request pending: no interrupt was owed", row("0", "1", "0"), (0, 0, 0)),
            ("bit clear, one in service", row("0x17", "0", "1"), (0, 0, 0)),
            ("bit set, the line free: a raise, no busy pass", row("8", "0", "0"), (1, 0, 0)),
            ("bit clear, the line free: nothing", row("0", "0", "0"), (0, 0, 0)),
            ("the NVM Express function: never read", row("8", "1", "0", nvme="1"), (0, 0, 0)),
        )
        for name, args, want in cases:
            out = self.drive(on, args)
            m = re.search(r"^counts=(\d+),(\d+),(\d+)$", out, re.M)
            self.assertEqual(tuple(int(x) for x in m.groups()), want, name)
            self.assertIn("wrote=0", out, name + ": no register is written")
            self.assertEqual(re.search(r"^counts=(.*)$", self.drive(off, args), re.M).group(1), "0,0,0", name + ": a count switched off counts nothing")

    def test_each_plant_of_the_function_s_own_text_is_red_by_the_same_matrix(self):
        any_rc = lambda exe, a: (lambda r: r.stdout.decode().strip() + " rc=%d" % r.returncode)(subprocess.run([exe] + list(a), capture_output=True, timeout=30))      # a plant that reads through no map ends the run by a fault: that is red too
        good = [any_rc(self.harness("good2"), a) for _n, a, _w in K3_MATRIX]
        cases = (
            ("the xHCI's own switch not asked", "!v->sw[0] || ", ""),
            ("the line's request and service not asked", "    if ((L->pic[1].irr | L->pic[1].isr) & bit) { SH1_K3_COUNT(1, L, x, bit); return; }", "    if (((L->pic[1].irr | L->pic[1].isr) & bit) && 0) { SH1_K3_COUNT(1, L, x, bit); return; }"),
            ("only the request asked, not the service", "(L->pic[1].irr | L->pic[1].isr) & bit", "L->pic[1].irr & bit"),
            ("another bit of the status read", "#define SH1_K3_USBSTS_EINT 0x8u", "#define SH1_K3_USBSTS_EINT 0x4u"),
            ("a raise whatever the bit", "if (op[1] & SH1_K3_USBSTS_EINT) {", "if (op[1] | 1u) {"),
            ("the NVM Express function not refused", "x->nvme || ", ""),
            ("the class not asked", "x->cls_ct != PCX_CLS_XHCI || ", ""),
            ("the presented state not asked", "!x->present || ", ""),
            ("the reach not asked", " || x->va == 0", ""),
        )
        for name, old, new in cases:
            self.assertEqual(self.region.count(old), 1, name)
            planted = self.region.replace(old, new)
            exe = self.harness("plant%d" % abs(hash(name)), region=planted)
            self.assertNotEqual([any_rc(exe, a) for _n, a, _w in K3_MATRIX], good, "not red: " + name + " | " + old)

    # ── the lab word and the object ──
    def objects(self, text, name, defs=()):
        d = os.path.join(self.tmp, name)
        os.makedirs(d, exist_ok=True)
        with open(os.path.join(d, "vmx.c"), "w") as f:
            f.write(text)
        out = os.path.join(self.tmp, name + ".o")
        r = subprocess.run(["gcc"] + _flags() + list(defs) + ["-c", os.path.join(d, "vmx.c"), "-o", out], capture_output=True, timeout=300)
        self.assertEqual(r.returncode, 0, r.stderr.decode()[-1500:])
        self.assertEqual(r.stderr.decode(), "", "no diagnostic")
        with open(out, "rb") as f:
            return f.read(), out

    def test_with_the_lab_word_the_body_s_object_is_the_start_commit_s_byte_for_byte_and_without_it_the_object_gains_text_and_no_datum(self):
        if not shutil.which("gcc"):
            self.skipTest("SKIP NO-TOOLS")
        start = pin_family._git_show(ROOT, K3_START, "src/awigos/body/vmx.c")
        if start is None:
            self.skipTest("SKIP NO-GIT")
        base, base_o = self.objects(k5_with_mask(start) if K5_MASK_OLD in start else start, "kbase")      # AWIG-SH1 K5: the later part's one mask entry stands in the object beside the plants
        off, _o = self.objects(self.vmx, "koff", [K3_PLANT.split("=")[0], K5_PLANT.split("=")[0], K7_OFF, K8_OFF, K11_OFF])      # AWIG-SH1 K5: the later part's own word is left out too, so the compare of THIS part's property stands (nothing else of the later part is in the object)
        self.assertEqual(off, base, "THE WORD LEAVES EVERY LINE OF THE PART OUT: the object is the base's, byte for byte")
        on, on_o = self.objects(self.vmx, "kon")
        self.assertNotEqual(on, base)

        def sz(o):
            return subprocess.run(["size", o], capture_output=True).stdout.decode().split("\n")[1].split()[:3]
        statics = lambda o: sorted(re.findall(r"^[0-9a-f]+ ([0-9a-f]+) ([bBdD]) (\S+)$", subprocess.run(["nm", "-S", o], capture_output=True).stdout.decode(), re.M))
        self.assertEqual(statics(on_o), statics(base_o), "no static datum, the same sizes")
        a, b = sz(on_o), sz(base_o)
        self.assertEqual((a[1], a[2]), (b[1], b[2]), "data and bss as at the start")
        self.assertGreater(int(a[0]), int(b[0]), "the mend is text")

    def test_the_part_is_in_the_product_build_by_default_and_the_one_word_is_a_plant_name(self):
        self.assertEqual(K3_PLANT, "-DPLANT_SH1_K3_NO_RAISE")
        self.assertNotIn("SH1_K3", _read(os.path.join(BODY, "build.sh")), "no switch of the build holds the part off: the product has it")
        self.assertEqual(self.vmx.count("PLANT_SH1_K3_NO_RAISE"), 4, "the region's comment and #ifndef and the two sites' #ifndef lines")

    # ── the bound ──
    def test_the_bound_is_derived_from_the_kept_waiting_window_and_moves_with_its_figures(self):
        self.assertEqual(the_bound(), 1, "the least whole second above 0.91 s")
        with open(P5KM_WAIT_SERIAL, encoding="utf-8", errors="replace") as f:
            head = f.read(20000)
        t = re.search(r"times=(\S+)", head).group(1).split(",")
        self.assertEqual(max(float(x) for x in t[:NO_BACKLOG_KEYS]), 0.91)
        mk = lambda first: "KEYS-SENT n=12 taken=12 lost=none times=" + ",".join(first + ["9.99"] * 2)
        self.assertEqual(the_bound(mk(["0.40"] * 9 + ["1.00"])), 2, "a worst lag of exactly a second: the bound is the next whole second")
        self.assertEqual(the_bound(mk(["0.40"] * 9 + ["1.70"])), 2)
        self.assertEqual(the_bound(mk(["0.40"] * 9 + ["2.01"])), 3)
        self.assertEqual(the_bound(mk(["0.40"] * 10)), 1, "a lag after the first ten keys is not in it")
        with self.assertRaises(AssertionError):
            the_bound("no sender line here")

    # ── the verdict, able to fail ──
    N = 6
    GOOD = [0.10, 0.12, 0.30, 0.11, 0.20, 0.15]

    def test_a_window_of_every_key_inside_the_bound_is_green_and_each_fault_is_red(self):
        n = self.N
        end = _k3_end_line(2 * n, 0)
        self.assertEqual(bound_verdict(_k3_fake_sent(self.GOOD), end, n, 1), [])
        late = list(self.GOOD); late[3] = 1.4
        self.assertTrue(any("key 4 was drawn 1.40 s" in p for p in bound_verdict(_k3_fake_sent(late), end, n, 1)))
        lost = list(self.GOOD); lost[5] = None
        self.assertTrue(any("key 6 was never taken" in p for p in bound_verdict(_k3_fake_sent(lost), end, n, 1)))
        self.assertTrue(any("sender sent 5 of 6" in p for p in bound_verdict(_k3_fake_sent(self.GOOD[:5], stop="the monitor closed after 5 sends (BrokenPipeError): the boot had ended"), end, n, 1)))
        self.assertTrue(any("the sender's lines are absent" in p for p in bound_verdict("", end, n, 1)))
        self.assertTrue(any("last event has value 2" in p for p in bound_verdict(_k3_fake_sent(self.GOOD), _k3_end_line(2 * n, 2), n, 1)), "a REPEAT as the last event is the signature of a held release")
        self.assertTrue(any("not 12" in p for p in bound_verdict(_k3_fake_sent(self.GOOD), _k3_end_line(2 * n - 2, 0), n, 1)))
        self.assertTrue(any("did not end by the program's own" in p for p in bound_verdict(_k3_fake_sent(self.GOOD), "no end line\n", n, 1)))
        self.assertTrue(any("key 2 was drawn" in p for p in bound_verdict(_k3_fake_sent([0.1, 2.0, 0.1, 0.1, 0.1, 0.1]), end, n, 1)), "in window (a) EVERY key is judged, not the last alone")

    def test_the_silent_window_judges_the_one_key_after_the_silence_and_the_keys_held_through_it(self):
        n, pre = self.N, self.N - 1
        end = _k3_end_line(2 * n, 0)
        sil = (2.8, 2.8 + K3_SILENCE_S + 0.01, pre - 1, pre)       # the 'K' count when the silence began (the last key still in flight) and when it ended
        sends = [0.55 * i for i in range(pre)] + [2.8 + K3_SILENCE_S + 0.02]
        ok = _k3_fake_sent([0.1, 0.1, 0.1, 0.1, 0.1, 0.4], sil, sends=sends)
        self.assertEqual(bound_verdict(ok, end, n, 1, silent_after=pre), [])
        held = _k3_fake_sent([0.1, 0.1, 0.1, 0.1, 0.1, 0.4], (2.8, 2.8 + K3_SILENCE_S + 0.01, pre - 2, pre - 1), sends=sends)
        self.assertTrue(any("keys were held through the silence" in p for p in bound_verdict(held, end, n, 1, silent_after=pre)))
        late = _k3_fake_sent([0.1, 0.1, 0.1, 0.1, 0.1, 1.6], sil, sends=sends)
        self.assertTrue(any("key 6 was drawn 1.60 s" in p for p in bound_verdict(late, end, n, 1, silent_after=pre)))
        never = _k3_fake_sent([0.1, 0.1, 0.1, 0.1, 0.1, None], sil, sends=sends)
        self.assertTrue(any("key 6 was never taken" in p for p in bound_verdict(never, end, n, 1, silent_after=pre)))
        short = _k3_fake_sent([0.1, 0.1, 0.1, 0.1, 0.1, 0.4], (2.8, 2.8 + K3_SILENCE_S - 5.0, pre - 1, pre), sends=sends)
        self.assertTrue(any("the silence lasted" in p for p in bound_verdict(short, end, n, 1, silent_after=pre)))
        nosil = _k3_fake_sent([0.1, 0.1, 0.1, 0.1, 0.1, 0.4], None, sends=sends)
        self.assertTrue(any("the silence line is absent" in p for p in bound_verdict(nosil, end, n, 1, silent_after=pre)))
        self.assertEqual(bound_verdict(_k3_fake_sent([0.1, 3.0, 0.1, 0.1, 0.1, 0.4], sil, sends=sends), end, n, 1, silent_after=pre), [], "a key before the silence is not judged by the bound in window (b): the count at the silence's end is")

    def test_the_table_gives_the_middle_and_the_worst_lag_after_the_first_ten_keys_and_names_a_middle_above_the_note(self):
        lags = [0.2] * NO_BACKLOG_KEYS + [0.1, 0.2, 0.9, 0.2, 0.3]
        t = bound_table(_k3_fake_sent(lags), _k3_end_line(2 * len(lags), 0), 1, "w")
        self.assertIn("AFTER THE FIRST %d KEYS: middle lag 0.20 s, worst lag 0.90 s over 5 keys; the middle lag is not above 0.3 s" % NO_BACKLOG_KEYS, t)
        t2 = bound_table(_k3_fake_sent([0.2] * NO_BACKLOG_KEYS + [0.5, 0.6, 0.9, 0.4]), _k3_end_line(28, 0), 1, "w")
        self.assertIn("THE MIDDLE LAG IS ABOVE 0.3 s", t2)
        self.assertIn("THE LAST KEY", t)
        self.assertIn("NEVER TAKEN", bound_table(_k3_fake_sent([0.2, None]), _k3_end_line(4, 0), 1, "w"))
        self.assertIn("the sender's lines are absent", bound_table("", "", 1, "w"))

    # ── the sender over a fake monitor ──
    def fake_run(self, name, phases, linger, pause=0.1, delay=0.05, skip=()):
        """the claim's sender over a fake monitor and fake program (each key's 'K' line `delay` s after its send, none for a key in `skip`): the sender's output."""
        d = os.path.join(self.tmp, name)
        os.makedirs(d)
        sockp, ser = os.path.join(d, "mon-t.sock"), os.path.join(d, "serial-t.txt")
        with open(ser, "w") as f:
            f.write("P5K-PROGRAM-K ready\n")
        srv = socket.socket(socket.AF_UNIX)
        srv.bind(sockp)
        srv.listen(1)
        timers = []

        def write_k(n):
            with open(ser, "a") as f:
                f.write("K %d\n" % n)

        def serve():
            c, _a = srv.accept()
            c.send(b"(qemu) ")
            n, buf = 0, b""
            while True:
                try:
                    data = c.recv(4096)
                except OSError:
                    return
                if not data:
                    return
                buf += data
                while b"\n" in buf:
                    ln, buf = buf.split(b"\n", 1)
                    if ln.startswith(b"sendkey"):
                        n += 1
                        if n not in skip:
                            th = threading.Timer(delay, write_k, args=(n,))
                            th.start()
                            timers.append(th)
                        c.send(b"(qemu) ")
        threading.Thread(target=serve, daemon=True).start()
        sp = os.path.join(d, "sender.py")
        with open(sp, "w") as f:
            f.write(sender_bound_text(phases, linger))
        total = sum(c for c, _s in phases)
        r = subprocess.run([sys.executable, sp, sockp, ",".join(keys_of_n(total)), str(pause), "0"], capture_output=True, timeout=120)
        for th in timers:
            th.join(10)
        srv.close()
        self.assertEqual(r.returncode, 0, r.stderr.decode())
        return r.stdout.decode().strip()

    def test_the_claim_s_sender_waits_after_its_last_key_for_the_last_key_s_own_line_and_prints_the_silence(self):
        phases = ((2, 0.5), (1, 0.0))
        out = self.fake_run("c1", phases, linger=5.0, pause=0.05, delay=0.4)
        sd = paced_sender_lines(out)
        self.assertEqual((sd["n"], sd["taken"]), (3, 3), "the last key's line (0.4 s after its send, past the pause) was waited for")
        lags = bound_lags(sd)
        self.assertTrue(all(0.3 < x < 1.0 for x in lags), lags)
        sil = silence_lines(out)
        self.assertGreaterEqual(sil[0][2] - sil[0][1], 0.5)
        self.assertEqual(bound_verdict(out, _k3_end_line(6, 0), 3, 1, silent_after=2), ["the silence lasted %.1f s, under %.0f s" % (sil[0][2] - sil[0][1], K3_SILENCE_S)], "the one thing red is the silence's length: this one is the host case's short one, and every other part of the verdict is green")
        self.assertTrue(re.search(r"^SENDER-STOP none$", out, re.M))

    def test_a_key_whose_line_never_stands_is_waited_for_only_to_the_linger_and_is_red(self):
        t0 = time.time()
        out = self.fake_run("c2", ((3, 0.0),), linger=1.0, pause=0.05, skip=(3,))
        self.assertLess(time.time() - t0, 20)
        sd = paced_sender_lines(out)
        self.assertEqual((sd["n"], sd["taken"], sd["lost"]), (3, 2, [3]))
        self.assertTrue(any("key 3 was never taken" in p for p in bound_verdict(out, _k3_end_line(6, 0), 3, 1)))

    def test_the_claim_s_sender_is_the_silent_senders_text_with_one_added_wait_and_the_windows_run_the_product_build(self):
        self.assertEqual(SENDER_BOUND_TEXT.count("LINGER"), 3)
        self.assertEqual(SENDER_SILENT_TEXT.count("LINGER"), 0, "the silent sender of window (c) is left as it stood")
        compile(sender_bound_text(K3_SILENT_PHASES, PACED_LINGER_S), "sender", "exec")
        self.assertEqual(sum(c for c, _s in K3_SILENT_PHASES), K3_KEYS)
        self.assertEqual(K3_SILENT_PHASES[-1], (1, 0.0), "the one key is the last: no later key is sent")
        self.assertEqual(K3_SILENT_PHASES[0][1], 60.0)
        self.assertEqual(sum(c for c, _s in K3_SLOW_PHASES), K3_KEYS)
        self.assertNotIn("P5K_MEASURE", inspect.getsource(_k3_window), "the windows run the PRODUCT build: no lab-only measure define")
        self.assertNotIn("P5K_MEASURE", K3_PLANT)
        self.assertEqual(paced_ceiling(keys_of_n(K3_KEYS), 0.5, K3_SILENCE_S), int(BOOT_BASE_S + FIRST_WAIT_S + K3_KEYS * (0.5 + PACED_READ_S + PER_KEY_S) + K3_SILENCE_S + 60), "the ceiling is derived from the keys, the pace and the silence")


    def test_the_guest_windows_function_asks_the_product_build_for_the_right_keys_and_reads_a_boot_into_a_verdict_and_kept_files(self):
        """the lab windows themselves cannot run here: their function is driven over a fake boot (the boot's own function replaced), so what it asks of the boot and what it keeps are read on the host."""
        from unittest import mock
        n = K3_KEYS
        end = _k3_end_line(2 * n, 0)
        ok_slow = _k3_fake_sent([0.1] * n)
        pre = n - 1
        sends = [0.55 * i for i in range(pre)] + [0.55 * pre + K3_SILENCE_S]
        ok_silent = _k3_fake_sent([0.1] * n, (0.55 * pre, 0.55 * pre + K3_SILENCE_S + 0.01, pre - 1, pre), sends=sends)
        asked = []

        def fake_boot(tag, klass, keys, standing=True, fault=NOLINE, edits=(), pause=PAUSE_S, first=FIRST_WAIT_S, wait_s=None, sender=None):
            asked.append(dict(tag=tag, klass=klass, n=len(keys), fault=fault, pause=pause, wait_s=wait_s, sender=sender, edits=edits))
            return {"serial": end, "sent": ok_silent if "silent" in tag else ok_slow, "ended": "marker", "elapsed": 100.0}
        evid = os.path.join(self.tmp, "evid")
        with mock.patch.object(sys.modules[__name__], "boot", fake_boot), mock.patch.dict(os.environ, {"AWIGOS_P5K_EVID": evid}):
            for which, plant in (("slow", False), ("silent", False), ("slow", True), ("silent", True)):
                probs, table = _k3_window(which, plant)
                self.assertEqual(probs, [], (which, plant, probs))
                a = asked[-1]
                self.assertEqual((a["klass"], a["n"], a["pause"], a["edits"]), ("ProgramK200M", K3_KEYS, 0.5, ()))
                self.assertEqual(a["fault"], NOLINE + (" " + K3_PLANT if plant else ""), "the product build, or the same with the one lab word: never the lab-only measure")
                self.assertNotIn("P5K_MEASURE", a["fault"])
                self.assertEqual(a["wait_s"], paced_ceiling(keys_of_n(K3_KEYS), 0.5, 0.0 if which == "slow" else K3_SILENCE_S))
                self.assertEqual(a["sender"], sender_bound_text(K3_WINDOWS[which][1], PACED_LINGER_S))
                tag = K3_WINDOWS[which][0] + ("plant" if plant else "")
                self.assertEqual(a["tag"], tag)
                self.assertIn("VERDICT: GREEN", _read(os.path.join(evid, "table-%s.txt" % tag)))
                self.assertTrue(_read(os.path.join(evid, "serial-%s.txt" % tag)).startswith("# boot %s: ended=marker" % tag))
        # a window that loses a key is RED in the same function
        lost = _k3_fake_sent([0.1] * (n - 1) + [None])
        with mock.patch.object(sys.modules[__name__], "boot", lambda *a, **k: {"serial": _k3_end_line(2 * n, 2), "sent": lost, "ended": "ceiling", "elapsed": 500.0}), mock.patch.dict(os.environ, {"AWIGOS_P5K_EVID": evid}):
            probs, _t = _k3_window("slow")
        self.assertTrue(any("key 100 was never taken" in x for x in probs), probs)
        self.assertTrue(any("value 2" in x for x in probs), probs)
        self.assertIn("RED:", _read(os.path.join(evid, "table-k3slow.txt")))


class TestTheMendsCounterOnTheHost(unittest.TestCase):
    """AWIG-SH1 K3, mtr :11215 (2): ONE counter of the raises the mend makes, in marked lines wholly under P5K_MEASURE, printed at the END of the measure's print line; the product object does not move by it; the reading of a measure window is derived from it."""

    @classmethod
    def setUpClass(cls):
        cls.vmx = _read(VMX_C)
        cls.tmp = tempfile.mkdtemp(prefix="k3c-")

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp, ignore_errors=True)

    def compile(self, name, text, defs=()):
        return TestTheMeasureOnTheHost.compile(self, name, text, defs)

    def test_the_counter_its_count_macro_and_its_print_field_stand_in_the_measures_first_region_and_the_field_is_the_last_of_the_line(self):
        reg = TestTheMeasureOnTheHost.MEASURE_REGION.findall(self.vmx)[0]
        self.assertEqual(len(re.findall(r"^static uint64_t p5km_k3_raises, p5km_k3_busy_irr, p5km_k3_busy_isr, p5km_k3_cut, p5km_k3_cut_line, p5km_k3_cut_ext;", reg, re.M)), 1)
        self.assertEqual(len(re.findall(r"^#define SH1_K3_COUNT\(W, L, X, BIT\) do \{ if \(p5km_on != 0\) \{ if \(\(W\) == 0\) \{ p5km_k3_raises\+\+; \} else if ", reg, re.M)), 1, "counted from the first form, as the measure's other counts are; W 0 counts a raise, W 1 a busy pass that finds the bit set")
        pr = reg[reg.index("static void p5km_print"):]
        pr = pr[:pr.index("\n}\n")]
        fields = [("k3-raises", "p5km_k3_raises"), ("k3-busy-irr", "p5km_k3_busy_irr"), ("k3-busy-isr", "p5km_k3_busy_isr"), ("k3-cut", "p5km_k3_cut"), ("k3-cut-line", "p5km_k3_cut_line"), ("k3-cut-ext", "p5km_k3_cut_ext")] + [(k, k.replace("-", "_").replace("k3_", "p5km_k3_", 1)) for k in K3_WAIT_FIELDS]
        self.assertRegex(pr, r'serial_puts\(" exits="\);[^\n]*\n' + "".join(r'\s+serial_puts\(" %s="\); put_dec64\(%s\);[^\n]*sh1_k3 \*/\n' % (a, b) for a, b in fields) + r'\s+serial_puts\("\\n"\);')
        for _a, b in fields[3:]:
            self.assertEqual(len(re.findall(r"\b%s\b" % b, self.vmx)), 4, b + ": its declaration, its one increment, its one print and its one print in the clock's line")
        self.assertEqual(self.vmx.count("p5km_k3_busy_irr"), 4, "the counter's declaration, its one increment, its one print and its one print in the clock's line")
        self.assertEqual(self.vmx.count("p5km_k3_busy_isr"), 4)
        self.assertEqual(self.vmx.count("p5km_k3_raises"), 4, "the counter's declaration, its one increment, its one print and its one print in the clock's line")
        body = self.vmx[self.vmx.index("static void sh1_k3_wake(struct lnx *L) {"):]
        body = body[:body.index("\n}\n")]
        self.assertIn("{ p3m4e_raise(L, v); SH1_K3_COUNT(0, L, x, bit); }", body, "counted where the mend raises, and nowhere else")
        self.assertIn("if ((L->pic[1].irr | L->pic[1].isr) & bit) { SH1_K3_COUNT(1, L, x, bit); return; }", body, "the busy branch counts its pass and returns as before: the bit is read in the measure's macro only")
        self.assertEqual(self.vmx.count("SH1_K3_COUNT("), 4, "the measure's definition, the product's empty one and the two uses")
        self.assertEqual(self.vmx.count("#define SH1_K3_COUNT(W, L, X, BIT) ((void)0)"), 1, "the product's macro is empty")
        self.assertNotIn("P5K_MEASURE", self.vmx[self.vmx.index("/* sh1_k3 BEGIN"):self.vmx.index("/* sh1_k3 END */")], "the part's own region names no lab define: the count is the measure's own lines")

    def test_the_product_object_is_the_same_with_the_count_call_taken_out_and_the_measure_object_carries_the_counter_and_the_field(self):
        text = self.vmx
        gone = text.replace("{ p3m4e_raise(L, v); SH1_K3_COUNT(0, L, x, bit); }", "{ p3m4e_raise(L, v); }").replace("{ SH1_K3_COUNT(1, L, x, bit); return; }", "{ return; }")
        self.assertNotEqual(gone, text)
        self.assertEqual(gone.count("SH1_K3_COUNT(1") + gone.count("SH1_K3_COUNT(0"), 0, "both count calls are taken out")
        defs = INTERP_DEFS + ["-D" + NOLINE]
        a, ea, oa = self.compile("c-now", text, defs)
        b, eb, ob = self.compile("c-gone", gone, defs)
        self.assertEqual((a, b), (0, 0), ea + eb)
        self.assertEqual(oa, ob, "THE PRODUCT BUILD MOVES BY NO BYTE for the count")
        c, ec, om = self.compile("c-meas", text, defs + ["-DP5K_MEASURE"])
        d, ed, og = self.compile("c-meas-gone", gone, defs + ["-DP5K_MEASURE"])
        self.assertEqual((c, d), (0, 0), ec + ed)
        self.assertEqual(ec, "", "no diagnostic under the define")
        self.assertIn(b" k3-raises=", om)
        self.assertIn(b" k3-busy-irr=", om)
        self.assertIn(b" k3-busy-isr=", om)
        for w in (b" k3-cut=", b" k3-cut-line=", b" k3-cut-ext=", b" k3-wait=", b" k3-wait-smask=", b" k3-wait-sserv=", b" k3-wait-mmask=", b" k3-wait-mserv=", b" k3-wait-if=", b" k3-wait-blk=", b" k3-wait-act="):
            self.assertIn(w, om)
            self.assertNotIn(w, oa)
        self.assertNotIn(b" k3-raises=", oa)
        self.assertNotIn(b" k3-busy-irr=", oa)
        self.assertNotIn(b" k3-busy-isr=", oa)
        self.assertNotEqual(om, og, "the count call changes the measure object")
        e, ee, ol = self.compile("c-meas-plant", text, defs + ["-DP5K_MEASURE", "-DPLANT_SH1_K3_NO_RAISE"])
        self.assertEqual(e, 0, ee)
        self.assertEqual(ee, "", "the measure build with the lab word compiles clean too: the counter stays at 0")

    def test_the_print_line_reads_with_and_without_the_field_and_the_field_is_read_from_the_end_of_the_line(self):
        old = "P5K-MEASURE forms=50 drops=0 turns-timer=1 turns-form=2 turns-stop=0 turns-other=0 wall-tsc=9 run-tsc=8 idle-tsc=7 dvx-polls=6 dvx-takes=0 p3m4b-polls=5 p3m4b-takes=4 idle-waits=3 exits=2"
        r0 = measure_rows(old + "\n")
        self.assertEqual(len(r0), 1)
        self.assertIsNone(r0[0]["k3-raises"], "a serial of the earlier measures has no field and reads as before")
        self.assertEqual(r0[0]["exits"], 2)
        r1 = measure_rows(old + " k3-raises=7\n")
        self.assertEqual((r1[0]["exits"], r1[0]["k3-raises"]), (2, 7))
        self.assertEqual((r1[0]["k3-busy-irr"], r1[0]["k3-busy-isr"]), (None, None), "a kept line with the raises and without the two busy fields still parses (mtr :11230 M7)")
        r2 = measure_rows(old + " k3-raises=7 k3-busy-irr=11 k3-busy-isr=13\n")
        self.assertEqual((r2[0]["exits"], r2[0]["k3-raises"], r2[0]["k3-busy-irr"], r2[0]["k3-busy-isr"]), (2, 7, 11, 13), "a measure line with the two new fields parses (mtr :11230 M7)")
        r3 = measure_rows(old + " k3-raises=7 k3-busy-irr=11 k3-busy-isr=13 k3-cut=5 k3-cut-line=3 k3-cut-ext=2\n")
        self.assertEqual((r3[0]["k3-busy-isr"], r3[0]["k3-cut"], r3[0]["k3-cut-line"], r3[0]["k3-cut-ext"]), (13, 5, 3, 2), "a line with the three cut fields parses (mtr :11241 M13)")
        self.assertEqual((r2[0]["k3-cut"], r2[0]["k3-cut-line"], r2[0]["k3-cut-ext"]), (None, None, None), "a line of the busy fields without the cut fields still parses")
        self.assertEqual(measure_rows(old + " k3-raises=7 k3-busy-irr=11 k3-busy-isr=13 k3-cut=5 k3-cut-line=3\n"), [], "the cut fields come all three or none")
        cut = " k3-raises=7 k3-busy-irr=11 k3-busy-isr=13 k3-cut=5 k3-cut-line=3 k3-cut-ext=2"
        wait = " k3-wait=9 k3-wait-smask=1 k3-wait-sserv=2 k3-wait-mmask=3 k3-wait-mserv=4 k3-wait-if=5 k3-wait-blk=6 k3-wait-act=7"
        r4 = measure_rows(old + cut + wait + "\n")
        self.assertEqual([r4[0][k] for k in K3_WAIT_FIELDS], [9, 1, 2, 3, 4, 5, 6, 7], "a line with the waiting request's eight fields parses (mtr :11248 M14)")
        self.assertEqual((r4[0]["exits"], r4[0]["k3-cut-ext"]), (2, 2))
        self.assertEqual([r3[0][k] for k in K3_WAIT_FIELDS], [None] * 8, "a line of the cut fields without the wait fields still parses")
        self.assertEqual(measure_rows(old + cut + wait.replace(" k3-wait-act=7", "") + "\n"), [], "the wait fields come all eight or none")
        self.assertEqual(measure_rows(old + " k3-raises=7" + wait + "\n"), [], "the wait fields stand after the cut fields, never alone")
        self.assertEqual(measure_rows(old + " k3-raises=7 k3-busy-irr=11\n"), [], "one busy field alone is no line")
        self.assertEqual(measure_rows(old + " k3-busy-irr=11 k3-busy-isr=13\n"), [], "the busy fields stand after k3-raises, never alone")
        self.assertEqual(measure_rows(old + " k3-raises=7 k3-busy-irr=x k3-busy-isr=13\n"), [], "a busy field that is no number is no line")
        self.assertEqual(measure_rows(old + " k3-raises=x\n"), [], "a field that is no number is no line")
        self.assertEqual(measure_rows(old.replace(" exits=2", "") + " k3-raises=7\n"), [], "a line with a figure missing is no line")

    CUT_HARNESS = r"""
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#define R_EXT_INTR 1u
#define R_PREEMPT 2u
#define F_IDT_VECTORING 0x4408u
struct lnx { struct { uint8_t base; } pic[2]; };
struct p3m4e_vl { uint8_t line; };
static struct p3m4e_vl *g_p3m4e_st;
static uint64_t idt_word;
static uint64_t vx_vmread(uint32_t f) { return f == F_IDT_VECTORING ? idt_word : 0xDEADu; }
static uint64_t p5km_on = 1;
static uint64_t p5km_k3_cut, p5km_k3_cut_line, p5km_k3_cut_ext;
static void exit_counts(struct lnx *L, uint32_t reason) {
%(lines)s
}
int main(int argc, char **argv) {
    static struct lnx L; static struct p3m4e_vl v;
    if (argc != 6) { return 2; }
    idt_word = strtoull(argv[1], 0, 0); L.pic[1].base = (uint8_t)strtoul(argv[2], 0, 0); v.line = (uint8_t)strtoul(argv[3], 0, 0);
    g_p3m4e_st = strtoul(argv[4], 0, 0) ? &v : 0; p5km_on = strtoul(argv[5], 0, 0);
    exit_counts(&L, R_EXT_INTR);
    uint64_t a = p5km_k3_cut, b = p5km_k3_cut_line, c = p5km_k3_cut_ext;
    exit_counts(&L, R_PREEMPT);
    printf("ext=%%d,%%d,%%d all=%%d,%%d,%%d\n", (int)a, (int)b, (int)c, (int)p5km_k3_cut, (int)p5km_k3_cut_line, (int)p5km_k3_cut_ext);
    return 0;
}
"""

    def test_the_exits_cut_count_is_driven_by_the_event_delivery_word_the_controller_lines_vector_and_the_exit_reason(self):
        """mtr :11241 M13, driven: the two marked lines of p5km_exit (cut out of the measure's second region by their mark) in a harness with a stub VMCS read. A valid bit counts k3-cut; the vector of the box's controller line (the slave's base plus the line less 8, as lnx_inject computes it) counts k3-cut-line; an external interrupt's exit counts k3-cut-ext. No valid bit, a count that is switched off, and no presented state count nothing for the line."""
        if not shutil.which("gcc"):
            self.skipTest("SKIP NO-GIT-TOOLS: a host compiler is needed")
        mr = TestTheMeasureOnTheHost.MEASURE_REGION.findall(self.vmx)[1]
        lines = [ln for ln in mr.split("\n") if re.search(r"sh1_k3\b", ln) and ("vx_vmread(F_IDT_VECTORING)" in ln or "p5km_k3_cut++" in ln)]
        self.assertEqual(len(lines), 2)
        src = os.path.join(self.tmp, "cut.c")
        with open(src, "w") as f:
            f.write(self.CUT_HARNESS % {"lines": "\n".join(lines)})
        exe = os.path.join(self.tmp, "cut")
        r = subprocess.run(["gcc", "-O1", "-Wall", "-Wextra", "-Werror", "-o", exe, src], capture_output=True)
        self.assertEqual(r.returncode, 0, r.stderr.decode()[-1500:])
        drive = lambda *a: subprocess.run([exe] + [str(x) for x in a], capture_output=True, timeout=30).stdout.decode().strip()
        VALID = 0x80000000
        # the slave's base 0x70, the line 11 (slave line 3): the vector 0x73
        self.assertEqual(drive(VALID | 0x73, 0x70, 11, 1, 1), "ext=1,1,1 all=2,2,1", "valid, the controller line's vector: all three on the external interrupt's exit, two on the next")
        self.assertEqual(drive(VALID | 0x30, 0x70, 11, 1, 1), "ext=1,0,1 all=2,0,1", "valid, another vector: cut, not the line")
        self.assertEqual(drive(0x73, 0x70, 11, 1, 1), "ext=0,0,0 all=0,0,0", "no valid bit: an event not half delivered counts nothing")
        self.assertEqual(drive(VALID | 0x73, 0x70, 11, 1, 0), "ext=0,0,0 all=0,0,0", "a count that is switched off counts nothing")
        self.assertEqual(drive(VALID | 0x73, 0x70, 11, 0, 1), "ext=1,0,1 all=2,0,1", "no message state: the line's vector is not asked")
        self.assertEqual(drive(VALID | 0x74, 0x70, 11, 1, 1), "ext=1,0,1 all=2,0,1", "the next line's vector is not the box's")

    WAIT_HARNESS = r"""
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#define F_GUEST_RFLAGS 1u
#define F_GUEST_INTRBLK 2u
#define F_GUEST_ACTIVITY 3u
struct vpic { uint8_t imr, irr, isr, base, step, ic4, single, aeoi, rsel; };
struct lnx { struct vpic pic[2]; };
struct p3m4e_vl { uint8_t line; };
static struct p3m4e_vl *g_p3m4e_st;
static uint64_t vmv[4];
static uint64_t vx_vmread(uint32_t f) { return vmv[f]; }
static uint64_t p5km_on = 1;
static uint64_t p5km_k3_wait, p5km_k3_wait_smask, p5km_k3_wait_sserv, p5km_k3_wait_mmask, p5km_k3_wait_mserv, p5km_k3_wait_if, p5km_k3_wait_blk, p5km_k3_wait_act;
%(pic_req)s
%(helper)s
static void hook(struct lnx *L) {
%(call)s
}
int main(int argc, char **argv) {
    static struct lnx L; static struct p3m4e_vl v;
    if (argc != 13) { return 2; }
    uint32_t a[12];
    for (int i = 0; i < 12; i++) { a[i] = (uint32_t)strtoul(argv[i + 1], 0, 0); }
    L.pic[0].irr = (uint8_t)a[0]; L.pic[0].imr = (uint8_t)a[1]; L.pic[0].isr = (uint8_t)a[2];
    L.pic[1].irr = (uint8_t)a[3]; L.pic[1].imr = (uint8_t)a[4]; L.pic[1].isr = (uint8_t)a[5]; L.pic[1].base = (uint8_t)a[6];
    v.line = (uint8_t)a[7]; vmv[1] = a[8]; vmv[2] = a[9]; vmv[3] = a[10]; p5km_on = a[11];
    g_p3m4e_st = &v;
    uint8_t before[6] = { L.pic[0].irr, L.pic[0].imr, L.pic[0].isr, L.pic[1].irr, L.pic[1].imr, L.pic[1].isr };
    hook(&L);
    uint8_t after[6] = { L.pic[0].irr, L.pic[0].imr, L.pic[0].isr, L.pic[1].irr, L.pic[1].imr, L.pic[1].isr };
    int same = 1;
    for (int i = 0; i < 6; i++) { if (before[i] != after[i]) { same = 0; } }
    printf("wait=%%d,%%d,%%d,%%d,%%d,%%d,%%d,%%d restored=%%d\n", (int)p5km_k3_wait, (int)p5km_k3_wait_smask, (int)p5km_k3_wait_sserv, (int)p5km_k3_wait_mmask, (int)p5km_k3_wait_mserv, (int)p5km_k3_wait_if, (int)p5km_k3_wait_blk, (int)p5km_k3_wait_act, same);
    return 0;
}
"""

    def test_the_waiting_requests_count_names_the_gate_that_holds_it_by_pic_reqs_own_ranking_and_leaves_the_state_as_it_found_it(self):
        """mtr :11248 M14, driven: the waiting helper and its call (cut out of the measure's second region by their text) over pic_req (cut out of the body by its text, CALLED, never copied into a second rule), in a harness with a stub VMCS read. Each gate alone, several at once, the ranking (a higher-priority line in service holds the line, a lower one does not), the pair put back as it was, and the count off or the line not waiting counting nothing."""
        if not shutil.which("gcc"):
            self.skipTest("SKIP NO-TOOLS: a host compiler is needed")
        mr = TestTheMeasureOnTheHost.MEASURE_REGION.findall(self.vmx)[1]
        helper = re.search(r"^static void p5km_k3_waiting\(struct lnx \*L\) \{.*?^\}[^\n]*sh1_k3 \*/$", mr, re.M | re.S).group(0)
        call = [ln for ln in mr.split("\n") if "p5km_k3_waiting(L); }" in ln]
        self.assertEqual(len(call), 1)
        pic_req = re.search(r"^static int pic_req\(const struct lnx \*L, uint32_t \*pic, uint32_t \*line\) \{.*?^\}", self.vmx, re.M | re.S).group(0)
        src = os.path.join(self.tmp, "wait.c")
        with open(src, "w") as f:
            f.write(self.WAIT_HARNESS % {"pic_req": pic_req, "helper": helper, "call": call[0]})
        exe = os.path.join(self.tmp, "wait")
        r = subprocess.run(["gcc", "-O1", "-Wall", "-Wextra", "-Werror", "-o", exe, src], capture_output=True)
        self.assertEqual(r.returncode, 0, r.stderr.decode()[-1500:])
        # the slave's base 0x70, the controller line 11 (slave line 3, bit 8); the guest able to take it: IF set, no block, activity 0
        def drive(m_irr=0, m_imr=0, m_isr=0, s_irr=8, s_imr=0, s_isr=0, base=0x70, line=11, rflags=0x200, blk=0, act=0, on=1):
            out = subprocess.run([exe] + [str(x) for x in (m_irr, m_imr, m_isr, s_irr, s_imr, s_isr, base, line, rflags, blk, act, on)], capture_output=True, timeout=30).stdout.decode().strip()
            m = re.fullmatch(r"wait=(\d),(\d),(\d),(\d),(\d),(\d),(\d),(\d) restored=(\d)", out)
            self.assertIsNotNone(m, out)
            return tuple(int(x) for x in m.groups())      # wait, smask, sserv, mmask, mserv, if, blk, act, restored
        self.assertEqual(drive(), (1, 0, 0, 0, 0, 0, 0, 0, 1), "waiting, every gate open: counted as waiting, no gate")
        self.assertEqual(drive(s_irr=0), (0,) * 8 + (1,), "the line not in the slave's requests: nothing")
        self.assertEqual(drive(on=0), (0,) * 8 + (1,), "a count that is switched off: nothing")
        self.assertEqual(drive(s_imr=8), (1, 1, 0, 0, 0, 0, 0, 0, 1), "the slave's mask holds the line")
        self.assertEqual(drive(m_imr=4), (1, 0, 0, 1, 0, 0, 0, 0, 1), "the master's mask holds its line 2")
        self.assertEqual(drive(s_isr=8), (1, 0, 1, 0, 0, 0, 0, 0, 1), "the slave's in-service holds the line itself")
        self.assertEqual(drive(s_isr=4), (1, 0, 1, 0, 0, 0, 0, 0, 1), "a line ranked before it in service holds it (pic_req's ranking)")
        self.assertEqual(drive(s_isr=16), (1, 0, 0, 0, 0, 0, 0, 0, 1), "a line ranked after it in service does not")
        self.assertEqual(drive(m_isr=4), (1, 0, 0, 0, 1, 0, 0, 0, 1), "the master's in-service holds line 2")
        self.assertEqual(drive(m_isr=2), (1, 0, 0, 0, 1, 0, 0, 0, 1), "a master line ranked before line 2 in service holds it")
        self.assertEqual(drive(m_isr=8), (1, 0, 0, 0, 0, 0, 0, 0, 1), "a master line ranked after line 2 does not")
        self.assertEqual(drive(rflags=0), (1, 0, 0, 0, 0, 1, 0, 0, 1), "the guest's interrupt flag clear")
        self.assertEqual(drive(blk=2), (1, 0, 0, 0, 0, 0, 1, 0, 1), "the guest's interruptibility blocks")
        self.assertEqual(drive(act=1), (1, 0, 0, 0, 0, 0, 0, 1, 1), "the guest's activity state not 0")
        self.assertEqual(drive(s_imr=8, m_isr=4, rflags=0, blk=1, act=3), (1, 1, 0, 0, 1, 1, 1, 1, 1), "an exit counts in several: each on its own; the mask and the in-service of one controller are counted apart")
        self.assertEqual(drive(m_irr=1, m_isr=1, s_isr=2), (1, 0, 1, 0, 1, 0, 0, 0, 1), "the probe leaves only the one request: the master's own request does not change the count, and the pair is put back")

    TICK_HARNESS = r"""
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#define F_GUEST_RIP 1u
#define F_GUEST_RFLAGS 2u
struct vch { uint8_t mode; };
struct lnx { uint64_t tsc_hz, nraise, nirq; struct vch ch[3]; };
static uint64_t now_tsc, vmv[3];
static uint64_t vx_rdtsc(void) { return now_tsc; }
static uint64_t vx_vmread(uint32_t f) { return vmv[f]; }
static void serial_puts(const char *s) { fputs(s, stdout); }
static void put_dec64(uint64_t v) { printf("%%llu", (unsigned long long)v); }
static void put_hex(uint64_t v) { printf("0x%%016llx", (unsigned long long)v); }
static uint64_t p5km_wall0, p5km_forms, p5km_k3_next;
static uint64_t p5km_k3_raises = 1, p5km_k3_busy_irr = 2, p5km_k3_busy_isr = 3, p5km_k3_cut = 4, p5km_k3_cut_line = 5, p5km_k3_cut_ext = 6;
static uint64_t p5km_k3_wait = 7, p5km_k3_wait_smask = 8, p5km_k3_wait_sserv = 9, p5km_k3_wait_mmask = 10, p5km_k3_wait_mserv = 11, p5km_k3_wait_if = 12, p5km_k3_wait_blk = 13, p5km_k3_wait_act = 14;
%(helper)s
int main(void) {
    struct lnx L = { 1000, 11, 22, { { 4 }, { 2 }, { 3 } } };
    p5km_wall0 = 100; p5km_forms = 42; vmv[1] = 0xABCDEFull; vmv[2] = 0x202ull;
    /* exits at wall 0, 4999, 5000, 5001, 9999, 10000, 23000: lines at 5000 (first exit after 5 s), 10000, and the one after a long gap, next due then at 25 s */
    uint64_t at[] = { 100, 5099, 5100, 5101, 10099, 10100, 23100, 24100, 25100 };
    for (unsigned i = 0; i < sizeof at / sizeof at[0]; i++) { now_tsc = at[i]; p5km_k3_tick(&L); }
    printf("next=%%llu\n", (unsigned long long)(p5km_k3_next - p5km_wall0));
    L.tsc_hz = 0; p5km_k3_next = 0; now_tsc = 99999; p5km_k3_tick(&L);
    return 0;
}
"""

    def test_the_clocks_line_comes_at_the_first_exit_after_each_five_seconds_of_wall_time_with_the_counts_and_the_guests_place(self):
        """mtr :11252 M15, driven: the helper (cut out of the measure's second region by its text) in a harness with a stub TSC (1000 Hz), stub serial and a stub VMCS: no line before 5 s, ONE line at the first exit after 5 s, then after 10 s, one line after a long gap and the next due on the five-second grid after it, the line carrying the wall count, the forms, the fourteen counts in order and the guest's RIP and RFLAGS; a rate of 0 prints nothing."""
        if not shutil.which("gcc"):
            self.skipTest("SKIP NO-TOOLS: a host compiler is needed")
        mr = TestTheMeasureOnTheHost.MEASURE_REGION.findall(self.vmx)[1]
        helper = re.search(r"^static void p5km_k3_tick\(struct lnx \*L\) \{.*?^\}[^\n]*sh1_k3 \*/$", mr, re.M | re.S).group(0)
        call = [ln for ln in mr.split("\n") if "p5km_k3_tick(L); }" in ln]
        self.assertEqual(len(call), 1)
        self.assertIn("p5km_on != 0", call[0], "the call is behind the measure's own switch")
        src = os.path.join(self.tmp, "tick.c")
        with open(src, "w") as f:
            f.write(self.TICK_HARNESS % {"helper": helper})
        exe = os.path.join(self.tmp, "tick")
        r = subprocess.run(["gcc", "-O1", "-Wall", "-Wextra", "-Werror", "-o", exe, src], capture_output=True)
        self.assertEqual(r.returncode, 0, r.stderr.decode()[-1500:])
        out = subprocess.run([exe], capture_output=True, timeout=30).stdout.decode()
        lines = [ln for ln in out.split("\n") if ln.startswith("P5K-MEASURE-T")]
        self.assertEqual(len(lines), 4, out)
        self.assertEqual([int(re.match(r"P5K-MEASURE-T wall-tsc=(\d+)", ln).group(1)) for ln in lines], [5000, 10000, 23000, 25000], "the first exit at or after each due time; after the gap of 23 s the next due is 25 s")
        self.assertEqual(len(TICK_RE.findall(out)), 4, "every line parses by the table maker's own pattern")
        m = TICK_RE.match(lines[0])
        self.assertEqual(tuple(int(x) for x in m.groups()[:2 + len(K3_COUNT_FIELDS)]), (5000, 42) + tuple(range(1, 15)))
        self.assertEqual((int(m.group(2 + len(K3_COUNT_FIELDS) + 4), 16), int(m.group(2 + len(K3_COUNT_FIELDS) + 5), 16)), (0xABCDEF, 0x202))
        self.assertEqual(tuple(int(x) for x in m.groups()[2 + len(K3_COUNT_FIELDS):2 + len(K3_COUNT_FIELDS) + 3]), (11, 22, 4), "AWIG-SH1 K5: the timer's raises and deliveries and channel 0's mode, the one optional group, read by position before rip")
        self.assertIn(" nraise=11 nirq=22 ch0-mode=4 rip=", lines[0])
        self.assertIn("next=30000", out, "the next due stands on the five-second grid of the wall count")
        self.assertIsNone(MEASURE_RE.search(out), "the clock's line is not a measure line")

    def test_the_reading_of_a_measure_window_is_derived_from_the_count_and_the_keys_each_case_shown(self):
        def serial(counts):
            return "".join("P5K-MEASURE forms=%d drops=0 turns-timer=1 turns-form=2 turns-stop=0 turns-other=0 wall-tsc=9 run-tsc=8 idle-tsc=7 dvx-polls=6 dvx-takes=0 p3m4b-polls=5 p3m4b-takes=4 idle-waits=3 exits=2 k3-raises=%d\n" % (50 * (i + 1), c) for i, c in enumerate(counts))
        ok = _k3_fake_sent([0.1] * 4)
        lost = _k3_fake_sent([0.1, None, 0.1, 0.1])
        self.assertIn("a hold arose and the mend met it", mend_reading(serial([0, 3]), ok))
        self.assertIn("3, counted from the first form", mend_reading(serial([0, 3]), ok))
        self.assertIn("NO RESULT for the mechanism", mend_reading(serial([0, 0]), ok))
        self.assertIn("KEYS ARE STILL LOST (places 2)", mend_reading(serial([0, 3]), lost))
        self.assertIn("no print carries the k3-raises field", mend_reading("", ok))
        self.assertIn("the sender's lines are absent", mend_reading(serial([1]), ""))
        tab = paced_table(serial([0, 2]), ok, "w")
        self.assertIn("THE MEND'S RAISES: 2", tab, "the window's table carries the reading")

    def test_the_reading_names_the_busy_passes_where_the_print_carries_them_and_reads_as_before_where_it_does_not(self):
        line = "P5K-MEASURE forms=200 drops=0 turns-timer=1 turns-form=2 turns-stop=0 turns-other=0 wall-tsc=9 run-tsc=8 idle-tsc=7 dvx-polls=6 dvx-takes=0 p3m4b-polls=5 p3m4b-takes=4 idle-waits=3 exits=2 k3-raises=%s\n"
        ok = _k3_fake_sent([0.1] * 4)
        w = mend_reading(line % "4 k3-busy-irr=11 k3-busy-isr=13", ok)
        self.assertIn("a hold arose and the mend met it", w)
        self.assertIn("11 with a request pending (irr), 13 with one in service (isr)", w)
        wc = mend_reading(line % "4 k3-busy-irr=11 k3-busy-isr=13 k3-cut=5 k3-cut-line=3 k3-cut-ext=2", ok)
        self.assertIn("5 in all, 3 at the box's controller line's vector, 2 at an external interrupt's exit", wc)
        self.assertIn("CONFIRMS archi's lead", wc, "k3-cut-line above 0")
        self.assertNotIn("CONFIRMS", mend_reading(line % "4 k3-busy-irr=11 k3-busy-isr=13 k3-cut=5 k3-cut-line=0 k3-cut-ext=2", ok))
        self.assertNotIn("EXITS THAT CUT", w, "a print with the busy fields only reads as it did")
        ww = mend_reading(line % "4 k3-busy-irr=11 k3-busy-isr=13 k3-cut=5 k3-cut-line=3 k3-cut-ext=2 k3-wait=9 k3-wait-smask=0 k3-wait-sserv=2 k3-wait-mmask=0 k3-wait-mserv=0 k3-wait-if=5 k3-wait-blk=0 k3-wait-act=0", ok)
        self.assertIn("9 exits with the controller line standing in the slave's requests; the gate that held it: sserv 2, if 5", ww)
        self.assertIn("none counted", mend_reading(line % "4 k3-busy-irr=1 k3-busy-isr=1 k3-cut=0 k3-cut-line=0 k3-cut-ext=0 k3-wait=3 k3-wait-smask=0 k3-wait-sserv=0 k3-wait-mmask=0 k3-wait-mserv=0 k3-wait-if=0 k3-wait-blk=0 k3-wait-act=0", ok))
        self.assertNotIn("WAITING REQUEST", wc, "a print without the wait fields reads as it did")
        self.assertNotIn("k3-busy", mend_reading(line % "4", ok), "a print with the raises only reads as it did")
        self.assertEqual(mend_reading(line % "4", ok), _mend_base(line % "4", ok))

    def test_the_clocks_lines_make_one_table_of_their_own_beside_the_keys_and_every_kept_serial_still_parses(self):
        def tick(wall, forms, vals, rip, flags):
            return "P5K-MEASURE-T wall-tsc=%d forms=%d %s rip=0x%016x rflags=0x%016x\n" % (wall, forms, " ".join("%s=%d" % kv for kv in zip(K3_COUNT_FIELDS, vals)), rip, flags)
        hz = "P5K-MEASURE tsc-hz=1000\n"
        z = [0] * len(K3_COUNT_FIELDS)
        a = list(z); a[K3_COUNT_FIELDS.index("k3-wait")] = 40; a[K3_COUNT_FIELDS.index("k3-wait-if")] = 40
        b = list(a); b[K3_COUNT_FIELDS.index("k3-wait")] = 90; b[K3_COUNT_FIELDS.index("k3-wait-if")] = 90; b[K3_COUNT_FIELDS.index("k3-wait-mserv")] = 50
        serial = hz + "K 1\nK 2\n" + tick(5000, 20, a, 0x401000, 0x246) + "K 3\n" + tick(10000, 20, b, 0x401010, 0x2)
        rows = tick_rows(serial)
        self.assertEqual([(r["wall-tsc"], r["forms"], r["keys"], r["rip"], r["rflags"]) for r in rows], [(5000, 20, 2, 0x401000, 0x246), (10000, 20, 3, 0x401010, 0x2)], "the keys taken so far read from the serial's order")
        tab = tick_table(serial)
        self.assertIn("TABLE T, THE BODY'S OWN CLOCK", tab)
        self.assertRegex(tab, r"\n\s+5\.0\s+20\s+2\s+0x0000000000401000 0x0000000000000246 \| 0 0 0 0 0 0 40 0 0 0 0 40 0 0")
        self.assertRegex(tab, r"\n\s+10\.0\s+20\s+3\s+0x0000000000401010 0x0000000000000002 \| 0 0 0 0 0 0 50 0 0 0 50 50 0 0", "the growth since the line before: wait 50, mserv 50, if 50")
        self.assertEqual(tick_table("no lines"), "")
        self.assertIn("n/a", tick_table(serial.replace(hz, "")), "no rate printed: the wall count stays, the seconds are not derived")
        # the table maker prints it with the window's table, and the measure rows read the same with the lines in the serial
        measure = "P5K-MEASURE forms=50 drops=0 turns-timer=1 turns-form=2 turns-stop=0 turns-other=0 wall-tsc=9 run-tsc=8 idle-tsc=7 dvx-polls=6 dvx-takes=0 p3m4b-polls=5 p3m4b-takes=4 idle-waits=3 exits=2\n"
        self.assertEqual(measure_rows(measure + serial), measure_rows(measure), "a clock's line is no measure line")
        self.assertEqual(measure_hz(serial), [1000])
        self.assertIn("TABLE T, THE BODY'S OWN CLOCK", paced_table(measure + serial, _k3_fake_sent([0.1] * 4), "w"))
        self.assertNotIn("TABLE T", paced_table(measure, _k3_fake_sent([0.1] * 4), "w"))
        self.assertEqual(len(tick_rows(serial.replace("rflags=0x0000000000000246", "rflags=0x246"))), 1, "a line in no form is no line")

    def test_the_plant_window_reads_red_only_where_a_hold_arose_and_no_result_otherwise(self):
        held, words = plant_reading(["key 4 was never taken: its 'K' line did not stand"])
        self.assertTrue(held)
        self.assertIn("RED", words)
        held, words = plant_reading([])
        self.assertFalse(held)
        self.assertIn("NO RESULT", words)
        self.assertIn("never read as a failed plant", words)


K3_EVID_DIR = os.path.join(ROOT, "planning", "evidence", "AWIG-SH1-K3-THE-BODY-RAISES-THE-BOXS-LINE-FROM-THE-CONTROLLERS-OWN-OWED-INTERRUPT-V1")
K3_WINDOWC_SERIAL = os.path.join(ROOT, "planning", "evidence", "AWIG-SH1-P5KM2-THE-KEYS-SECOND-MEASURE-THE-SENDER-NOT-WAITING-AT-TWO-PACES-V1", "window-c-first-run", "serial-silent.txt")


def _k3_rec(t_from, t_to, step=0.1, rises=(), gap=0.004, skip_field=None):
    """a pressure record in mgr's format for the host cases (a scratch text, never the kept evidence): one line each `step` s from t_from to t_to on the guest's clock; each rise is (field, from, to, seconds): that field's total rises by `seconds` evenly between the two times; every other total stays; each line's H0 and H1 stand `gap` s apart. A line with `skip_field` has that field left out."""
    tot = dict((f, 0) for f in PRESSURE_FIELDS if f not in PRESSURE_CLOCKS)
    out, g = [], t_from
    while g <= t_to + 1e-9:
        for f, a, b, s in rises:
            tot[f] = int(round(s * 1e6 * min(1.0, max(0.0, (g - a) / (b - a)))))
        h0 = g - gap / 2
        fields = [("H0", "%.6f" % h0), ("H1", "%.6f" % (h0 + gap)), ("G", "%.6f" % g)] + [(f, str(tot[f])) for f in PRESSURE_FIELDS if f not in PRESSURE_CLOCKS]
        out.append(" ".join("%s=%s" % kv for kv in fields if kv[0] != skip_field))
        g = round(g + step, 6)
    return "\n".join(out) + "\n"


class TestThePlacedKeysOnTheHost(unittest.TestCase):
    """AWIG-SH1 K3, mtr :11230 M1 to M7 and :11233: THE COMPARE of a late key against the pressure record of the host and of the lab guest, and the plant's hold, each driven over scratch text and read only over the kept files. A check is proven by watching it refuse: each plant here is a case that must red."""

    T0 = 1000.0                                  # the guest's epoch of the first send
    N = 8
    LAGS = [0.1, 0.1, 0.1, 1.6, 0.1, 0.1, 0.1, 0.1]       # key 4 is late: lag 1.6 s, EXCESS 0.6 s over the bound of 1 s; its span is guest clock 1001.65 to 1003.25
    SPAN = (1001.65, 1003.25)
    END = _k3_end_line(16, 0)

    def sent(self, lags=None, t0=T0, **kw):
        return _k3_fake_sent(lags or self.LAGS, t0=t0, **kw)

    def verdict(self, record, lags=None, t0=T0):
        sent = self.sent(lags, t0)
        return bound_verdict(sent, self.END, len(lags or self.LAGS), 1, record=record), bound_table(sent, self.END, 1, "w", record)

    # M7 plant 1: no full stall over a late key reds as THE STICK'S
    def test_a_record_with_no_full_stall_over_a_late_key_reds_it_as_the_sticks_and_the_table_names_it_for_archi(self):
        quiet = _k3_rec(995, 1010)
        probs, table = self.verdict(quiet)
        self.assertEqual(len(probs), 1, probs)
        self.assertIn("key 4 was drawn 1.60 s after its send, over the bound of 1 s: THE STICK'S", probs[0])
        self.assertIn("comes to archi with its serial", probs[0])
        self.assertIn("THE STICK'S 1 (4)", table)
        self.assertIn("THE LAB'S 0 (none); THE STICK'S 1 (4); UNPLACED 0 (none)", table)
        # a stall in the span that stays under the excess (0.3 s of 0.6 s) is the stick's too
        probs, table = self.verdict(_k3_rec(995, 1010, rises=[("hmem-full", 1002.0, 1002.5, 0.3)]))
        self.assertEqual(len(probs), 1)
        self.assertIn("THE STICK'S", probs[0])
        # a stall as long as the excess that stands OUTSIDE the span places nothing in it
        probs, _t = self.verdict(_k3_rec(995, 1010, rises=[("hmem-full", 1004.0, 1004.7, 0.7), ("gio-full", 998.0, 998.7, 0.7)]))
        self.assertEqual(len(probs), 1, "stalls before and after the span are the lab's trouble at other times, not this key's")
        self.assertIn("THE STICK'S", probs[0])

    # M7 plant 2: a stall of the key's excess inside its span is THE LAB'S and green, in each of the four records
    def test_a_record_with_a_stall_of_the_keys_excess_inside_its_span_gives_the_labs_and_a_green_window_in_each_of_the_four_records(self):
        for field, name in (("hmem-full", "host memory"), ("hio-full", "host io"), ("gmem-full", "guest memory"), ("gio-full", "guest io")):
            probs, table = self.verdict(_k3_rec(995, 1010, rises=[(field, 1001.9, 1003.1, 0.7)]))
            self.assertEqual(probs, [], (field, probs))
            self.assertIn("THE LAB'S 1 (4); THE STICK'S 0 (none); UNPLACED 0 (none)", table, field)
            self.assertIn("THE LAB'S: %s holds a full stall of at least" % name, table, field)
            self.assertRegex(table, r"record lines \d+-\d+: \+0\.\d\d s over", "the record lines are named")

    def test_the_largest_single_record_decides_and_two_records_are_never_summed(self):
        probs, table = self.verdict(_k3_rec(995, 1010, rises=[("hmem-full", 1002.0, 1002.5, 0.4), ("gio-full", 1002.0, 1002.5, 0.4)]))
        self.assertEqual(len(probs), 1, "0.4 s in the host's memory and 0.4 s in the guest's io are 0.8 s only if summed: each alone is under the excess of 0.6 s")
        self.assertIn("THE STICK'S", probs[0])
        self.assertIn("THE LAB'S 0 (none)", table)

    # M7 plant 3: an interval that holds the stall but cannot place it inside the span is UNPLACED and red
    def test_a_one_second_interval_that_holds_the_stall_but_cannot_place_it_inside_the_span_is_unplaced_and_red(self):
        # one second apart; the interval 1002.55 to 1003.55 overlaps the span (ends 1003.25) by 0.70 s and its rise is 0.65 s: it may all lie inside (most 0.65 >= the excess 0.6) or mostly after (least 0.35)
        lines = [_k3_rec(t, t, rises=[("gio-full", 1002.55, 1003.55, 0.65)]).strip() for t in (1000.55, 1001.55, 1002.55, 1003.55, 1004.55)]
        probs, table = self.verdict("\n".join(lines) + "\n")
        self.assertEqual(len(probs), 1, probs)
        self.assertIn("UNPLACED", probs[0])
        self.assertNotIn("THE LAB'S:", probs[0], "never read as the lab's")
        self.assertIn("THE LAB'S 0 (none); THE STICK'S 0 (none); UNPLACED 1 (4)", table)
        self.assertIn("the stall cannot be placed inside the span", table)

    def test_a_clock_error_as_long_as_the_sampling_makes_the_host_record_unplaced_where_a_tight_clock_gave_the_labs(self):
        rises = [("hmem-full", 1001.9, 1003.1, 0.7)]
        self.assertEqual(self.verdict(_k3_rec(995, 1010, rises=rises, gap=0.004))[0], [])
        probs, table = self.verdict(_k3_rec(995, 1010, rises=rises, gap=1.0))
        self.assertEqual(len(probs), 1, "the host clock is known to a second only: the least stall inside the span falls to 0 and the most is not under the excess")
        self.assertIn("UNPLACED", probs[0])

    # the places where no placing can be made
    def test_no_record_no_clock_and_a_record_in_no_form_this_reads_leave_every_late_key_unplaced_never_the_labs(self):
        probs, table = self.verdict(None)
        self.assertIn("UNPLACED: no record stands", probs[0])
        self.assertIn("THE RECORD: absent", table)
        sent = _k3_fake_sent(self.LAGS)         # no SEND-T0-EPOCH line: the sender of the earlier windows
        self.assertIsNone(paced_sender_lines(sent)["t0_epoch"], "a kept line without the epoch still parses")
        probs = bound_verdict(sent, self.END, self.N, 1, record=_k3_rec(995, 1010, rises=[("hmem-full", 1001.9, 1003.1, 0.7)]))
        self.assertIn("SEND-T0-EPOCH line is absent", probs[0])
        kept = os.path.join(K3_EVID_DIR, "measure-2", "pressure-record.txt.host")
        if os.path.exists(kept):
            old = _read(kept)           # the earlier recorder's form: a time of day and no epoch: read only, never written
            samples, skipped, read = pressure_samples(old)
            self.assertEqual((samples, len(skipped)), ([], read), "every line of the earlier form is skipped and counted")
            probs, table = self.verdict(old)
            self.assertIn("the record holds 0 usable lines", probs[0])
            self.assertIn("SKIPPED for a field absent or no number", table)

    def test_a_line_with_a_field_absent_is_skipped_and_counted_and_the_rest_still_place(self):
        rec = _k3_rec(995, 1010, rises=[("hmem-full", 1001.9, 1003.1, 0.7)]).split("\n")
        rec[5] = rec[5].replace(" hio-full=0", "")
        rec[9] = rec[9].replace("G=", "Gx=")
        rec[12] = "H0=a H1=b G=c"
        samples, skipped, read = pressure_samples("\n".join(rec))
        self.assertEqual((skipped, read, len(samples)), ([6, 10, 13], len(rec) - 1, len(rec) - 1 - 3))
        probs, table = self.verdict("\n".join(rec))
        self.assertEqual(probs, [])
        self.assertIn("3 SKIPPED for a field absent or no number (lines 6,10,13)", table)

    def test_a_span_the_record_does_not_cover_cannot_be_the_sticks(self):
        probs, _t = self.verdict(_k3_rec(995, 1002.0))
        self.assertEqual(len(probs), 1)
        self.assertIn("UNPLACED", probs[0], "the record ends inside the span: what happened after it is unknown")

    # M5 the stalls' place
    def test_the_table_names_for_each_run_of_late_keys_the_seconds_from_the_ready_line_to_its_first_key(self):
        lags = [0.1, 0.1, 0.1, 1.6, 1.3, 0.1, 0.1, 1.2]
        _p, table = self.verdict(_k3_rec(995, 1010), lags=lags)
        self.assertIn("STALLS' PLACE: keys 4 to 5: the run's first key was sent 1.55 s after the ready line as the sender saw it (READY-LINE seen-at 0.100 s from the first send)", table)
        self.assertIn("STALLS' PLACE: keys 8: the run's first key was sent 3.75 s after the ready line", table)
        sd = paced_sender_lines(self.sent(lags))
        self.assertEqual([(a, b) for a, b, _s in late_runs(sd, 1)], [(4, 5), (8, 8)])
        sd["ready_seen"] = None
        self.assertEqual(late_runs(sd, 1)[0][2], None, "a ready line the sender never saw has no seconds")
        self.assertIn("never saw the ready line", placement_table(sd, 1, None))

    def test_a_window_with_no_key_over_the_bound_has_nothing_to_place_and_passes_with_or_without_a_record(self):
        for rec in (None, _k3_rec(995, 1010)):
            probs, table = self.verdict(rec, lags=[0.1] * 8)
            self.assertEqual(probs, [])
            self.assertIn("no key is over the bound of 1 s: nothing to place", table)

    # M1 the sender
    def test_the_claims_sender_prints_the_epoch_of_its_first_send_and_the_silent_senders_text_is_left_as_it_stood(self):
        self.assertEqual(SENDER_BOUND_TEXT.count('print("SEND-T0-EPOCH %.6f" % t0)'), 1)
        self.assertEqual(SENDER_SILENT_TEXT.count("SEND-T0-EPOCH"), 0)
        lines = [ln for ln in SENDER_BOUND_TEXT.split("\n") if ln.startswith("print(")]
        self.assertEqual([re.match(r'print\("([A-Z0-9-]+)', ln).group(1) for ln in lines],
                         ["KEYS-SENT", "SEND-AT", "SEND-KCOUNT", "K-AT", "PRINT-AT", "READY-LINE", "SILENCES", "SEND-T0-EPOCH", "SENDER-STOP"], "every earlier line as it stood, the one more before the stop")

    def test_the_claims_sender_over_a_fake_monitor_gives_an_epoch_that_stands_at_its_first_send(self):
        t_before = time.time()
        out = TestTheKeysMendOnTheHost.fake_run(self._host(), "e1", ((3, 0.0),), linger=3.0, pause=0.05)
        t_after = time.time()
        sd = paced_sender_lines(out)
        self.assertIsNotNone(sd["t0_epoch"])
        self.assertTrue(t_before <= sd["t0_epoch"] <= t_after, (t_before, sd["t0_epoch"], t_after))
        self.assertEqual(sd["sends"][0], 0.0, "the first send is the offsets' zero: the epoch names it")

    def _host(self):
        host = TestTheKeysMendOnTheHost("test_the_claim_s_sender_waits_after_its_last_key_for_the_last_key_s_own_line_and_prints_the_silence")
        host.tmp = tempfile.mkdtemp(prefix="k3p-")
        self.addCleanup(shutil.rmtree, host.tmp, True)
        return host

    # the window's function reads the record in the evidence folder and keeps its placing
    def test_the_guest_windows_function_reads_the_record_beside_the_window_and_the_verdict_follows_the_placing(self):
        from unittest import mock
        tmp = tempfile.mkdtemp(prefix="k3w-")
        self.addCleanup(shutil.rmtree, tmp, True)
        n = K3_KEYS
        lags = [0.1] * n
        lags[12] = 1.8                       # key 13: lag 1.8 s, excess 0.8 s
        sends = [0.55 * i for i in range(n)]
        sent = _k3_fake_sent(lags, t0=self.T0, sends=sends)
        s13 = (self.T0 + sends[12], self.T0 + sends[12] + 1.8)
        end = _k3_end_line(2 * n, 0)
        fake = lambda *a, **k: {"serial": end, "sent": sent, "ended": "marker", "elapsed": 100.0}
        for name, record, green in (("lab", _k3_rec(self.T0 - 5, self.T0 + 70, rises=[("hio-full", s13[0] + 0.1, s13[1] - 0.1, 0.9)]), True), ("stick", _k3_rec(self.T0 - 5, self.T0 + 70), False), ("none", None, False)):
            evid = os.path.join(tmp, name)
            os.makedirs(evid)
            if record is not None:
                with open(os.path.join(evid, PRESSURE_RECORD), "w") as f:
                    f.write(record)
            with mock.patch.object(sys.modules[__name__], "boot", fake), mock.patch.dict(os.environ, {"AWIGOS_P5K_EVID": evid}):
                probs, table = _k3_window("slow")
            self.assertEqual(probs == [], green, (name, probs))
            kept = _read(os.path.join(evid, "table-k3slow.txt"))
            self.assertIn("THE KEYS OVER THE BOUND PLACED AGAINST THE PRESSURE RECORD", kept)
            self.assertIn("VERDICT: GREEN" if green else "VERDICT: RED", kept)
            if name == "lab":
                self.assertIn("THE LAB'S 1 (13)", kept)
        # and the same folder read again from its kept files (read only) gives the same problems
        again, atable, _held = reread_window(os.path.join(tmp, "lab"))
        self.assertEqual(again, [])
        self.assertIn("THE LAB'S 1 (13)", atable)
        self.assertNotEqual(reread_window(os.path.join(tmp, "stick"))[0], [])

    # the kept windows, read only: the earlier windows had no epoch, so each late key reads UNPLACED and none is read as the lab's
    def test_the_kept_windows_read_again_give_no_late_key_to_the_lab_for_want_of_a_clock(self):
        for w, red in (("slow-1", False), ("slow-2", True), ("slow-3", True), ("silent-1", False)):
            d = os.path.join(K3_EVID_DIR, w)
            if not os.path.isdir(d):
                self.skipTest("SKIP NO-EVIDENCE: %s" % w)
            probs, table, held = reread_window(d)
            self.assertEqual(probs != [], red, (w, probs[:2]))
            self.assertNotIn("THE LAB'S:", table)
            self.assertEqual(held, [], "no key was held in %s" % w)

    # :11233 the plant's hold
    def test_a_key_held_is_read_from_the_sender_lines_and_the_serial_by_h1_h2_h3_and_a_key_only_late_is_no_hold(self):
        n = 6
        end = _k3_end_line(2 * n, 0)
        self.assertEqual(late_keys_held(_k3_fake_sent([0.1, 3.0, 0.1, 0.1, 0.1, 4.0]), end, n), [], "a late key is not a held key")
        h1 = late_keys_held(_k3_fake_sent([0.1, 0.1, None, 0.1, 0.1, 0.1]), end, n)
        self.assertEqual([x[:2] for x in h1], ["H1"], h1)
        h3 = late_keys_held(_k3_fake_sent([0.1] * n), _k3_end_line(2 * n, 2), n)
        self.assertEqual([x[:2] for x in h3], ["H3"], h3)
        self.assertEqual([x[:2] for x in late_keys_held(_k3_fake_sent([0.1] * n), _k3_end_line(2 * n + 4, 0), n)], ["H3"], "more events than twice the keys")
        pre = 4
        sends = [0.55 * i for i in range(pre)] + [0.55 * pre + 60.0, 0.55 * pre + 60.6]
        sil_ok = (0.55 * pre, 0.55 * pre + 60.0, pre, pre)
        self.assertEqual(late_keys_held(_k3_fake_sent([0.1] * n, sil_ok, sends=sends), end, n), [])
        sil_held = (0.55 * pre, 0.55 * pre + 60.0, pre - 3, pre - 3)
        h2 = late_keys_held(_k3_fake_sent([0.1] * n, sil_held, sends=sends), end, n)
        self.assertEqual([x[:2] for x in h2], ["H2"], h2)
        self.assertIn("3 key(s) not taken before a later key was sent", h2[0])
        self.assertEqual(late_keys_held("", end, n), ["H1 NEVER, read from the serial (the sender's lines are absent): 0 'K' lines stand for 6 keys"])

    def test_the_kept_files_the_third_line_names_give_held_where_window_c_held_and_none_where_the_k3_windows_did_not(self):
        if not os.path.exists(K3_WINDOWC_SERIAL):
            self.skipTest("SKIP NO-EVIDENCE: window (c)'s first run")
        sent, serial, keys, _head = kept_window(K3_WINDOWC_SERIAL)
        held = late_keys_held(sent, serial, keys)
        self.assertEqual(sorted(x[:2] for x in held), ["H1", "H3"], held)
        self.assertIn("37 'K' lines stand for 71 keys", " ".join(held))
        self.assertEqual(ends_of(serial)[:3], (200, 0x1f, 2), "its last line reads events=200 last=0x001f/2")
        for w, f in (("slow-1", "serial-k3slow.txt"), ("silent-1", "serial-k3silent.txt")):
            path = os.path.join(K3_EVID_DIR, w, f)
            if not os.path.exists(path):
                self.skipTest("SKIP NO-EVIDENCE: " + w)
            sent, serial, keys, _head = kept_window(path)
            self.assertEqual((paced_sender_lines(sent) is not None, late_keys_held(sent, serial, keys)), (True, []), w)

    def test_the_plant_classes_assert_the_held_reading_and_not_the_bounds_verdict_and_a_plant_with_no_hold_is_no_result(self):
        for cls in (TestTheKeysMendPlantSlowWindowInTheGuest, TestTheKeysMendPlantSilentWindowInTheGuest):
            src = inspect.getsource(cls)
            self.assertIn("late_keys_held(", src)
            self.assertIn("plant_reading(late_keys_held(", src)
            self.assertNotIn("plant_reading(probs)", src, "the bound's problems no longer decide the plant")
            self.assertIn("self.skipTest(words)", src, "no held key is NO RESULT")
        held, words = plant_reading(late_keys_held(_k3_fake_sent([0.1, 3.0, 0.1, 0.1, 0.1, 4.0]), _k3_end_line(12, 0), 6))
        self.assertFalse(held)
        self.assertIn("NO RESULT", words)
        held, words = plant_reading(late_keys_held(_k3_fake_sent([0.1, 0.1, None, 0.1, 0.1, 0.1]), _k3_end_line(12, 0), 6))
        self.assertTrue(held)
        self.assertIn("H1 NEVER", words)


@guest_window("measure2c")
class TestTheKeysSecondMeasureWindowCInTheGuest(unittest.TestCase):
    """THE PART's WINDOW (c) (AWIG-SH1 P5KM2, mtr :11197): the slow pace, SILENT_PHASES (keys, a silence, ONE key, keys, a silence to the end), the sender not waiting; the body's prints on both sides of the silence."""

    def test_vii_c_the_slow_pace_around_a_silence_prints_where_the_held_keys_come_out(self):
        _silent_window()


@guest_window("k3slow")
class TestTheKeysMendSlowWindowOnTheProductBuildInTheGuest(unittest.TestCase):
    """AWIG-SH1 K3, THE CLAIM (a): the PRODUCT build, 100 keys at the slow pace, the sender not waiting: every key's 'K' line inside THE BOUND (derived), the program's last event a release. A pass is derived by the verdict; run THREE times (archi :11214 (1))."""

    def test_the_slow_pace_draws_every_key_inside_the_bound_with_no_later_key_needed(self):
        probs, table = _k3_window("slow")
        sys.stderr.write(table)
        self.assertEqual(probs, [], table)


@guest_window("k3silent")
class TestTheKeysMendSilentShapeOnTheProductBuildInTheGuest(unittest.TestCase):
    """AWIG-SH1 K3, THE CLAIM (b): the PRODUCT build, all but one key at the slow pace, 60 s of silence, then ONE key and no later key: no key is held through the silence and the one key's 'K' line stands inside THE BOUND."""

    def test_one_key_after_a_silence_is_drawn_alone_inside_the_bound(self):
        probs, table = _k3_window("silent")
        sys.stderr.write(table)
        self.assertEqual(probs, [], table)


@guest_window("k3plantslow")
class TestTheKeysMendPlantSlowWindowInTheGuest(unittest.TestCase):
    """AWIG-SH1 K3, THE PLANT (archi :11214 (3)) on the slow shape: the same build with the part left out (-DPLANT_SH1_K3_NO_RAISE). It passes only where a hold arose and the verdict reds; a window with no held key is NO RESULT (skipped) and runs again."""

    def test_the_build_without_the_raise_loses_or_delays_a_key_where_a_hold_arises(self):
        _probs, table, b, keys = _k3_window_full("slow", plant=True)
        held, words = plant_reading(late_keys_held(b["sent"], b["serial"], len(keys)))      # mtr :11233: the plant reds only by a key HELD (H1 to H3), never by a key only late
        sys.stderr.write(table + words + "\n")
        if not held:
            self.skipTest(words)


@guest_window("k3plantsilent")
class TestTheKeysMendPlantSilentWindowInTheGuest(unittest.TestCase):
    """AWIG-SH1 K3, THE PLANT on the silent shape (the plan's window (b) with the raise left out): it passes only where the one key, or a key held through the silence, reds the verdict; no held key is NO RESULT (skipped)."""

    def test_the_build_without_the_raise_holds_the_one_key_or_an_earlier_one_where_a_hold_arises(self):
        _probs, table, b, keys = _k3_window_full("silent", plant=True)
        held, words = plant_reading(late_keys_held(b["sent"], b["serial"], len(keys)))      # mtr :11233: the plant reds only by a key HELD (H1 to H3), never by a key only late
        sys.stderr.write(table + words + "\n")
        if not held:
            self.skipTest(words)


@guest_window("idle")
class TestTheIdleInTheGuest(unittest.TestCase):
    """A2 (v) (B26): the worker idles past 20 s of its own time with the program waiting (the sender waits 30 s after the program's first line); then keys are sent and reach the program."""

    def test_v_a_key_after_an_idle_past_the_window_reaches_the_program(self):
        b = boot("idle", "ProgramK6", ["a", "s", "ret"], first=IDLE_WAIT_S)
        self.assertEqual(ended_verdict(b), [])
        self.assertEqual(idle_verdict(b["serial"]), [])


@guest_window("drops")
class TestTheDropsInTheGuest(unittest.TestCase):
    """A2 (iv) (THE DESIGN (3)'s named fact: a product run never fills the buffer): two lab builds. A burst of 100 key forms in one turn: 64 put and read in order, 36 dropped and counted. A hand-over that sees no program: every key dropped and counted."""

    def test_iv_a_burst_of_100_forms_in_one_turn(self):
        b = boot("burst", "ProgramK64", ["a"], fault=NOLINE + " -DPLANT_P5K_BURST")
        self.assertEqual(ended_verdict(b), [])
        self.assertEqual(burst_verdict(b["serial"]), [])

    def test_iv_a_hand_over_that_sees_no_program_drops_every_key_and_counts_it(self):
        b = boot("noprog", "ProgramK6", ["a", "s", "ret"], fault=NOLINE + " -DPLANT_P5K_NO_PROGRAM")
        self.assertEqual(ended_verdict(b), [])
        self.assertEqual(noprog_verdict(b["serial"]), [])


@guest_window("plants")
class TestThePlantsInTheGuest(unittest.TestCase):
    """THE PLANTS (1), (2), (6), (7), each with the real Python: an init that writes a key to the UART; a body that puts the key's value in the trail; the key port's class declared for a guest not standing; the same cell on the wired line."""

    def test_plant_1_an_init_that_writes_a_key_to_the_uart_is_shown_on_the_serial(self):
        b = boot("p1-uart", "ProgramK6", ["a", "s", "ret"], edits=[P1_EDIT])
        self.assertNotEqual(shown_verdict(b["serial"]), [])

    def test_plant_2_a_body_that_puts_the_keys_value_in_the_trail_shows_a_key_in_a_row(self):
        b = boot("p2-trail", "ProgramK6", ["a", "s", "ret"], edits=[P2_EDIT])
        self.assertNotEqual(shown_verdict(b["serial"]), [])

    def test_plant_6_the_key_ports_class_declared_for_a_guest_not_standing_changes_its_set_lines(self):
        b = boot("p6-declared", "ProgramK6", [], standing=False, edits=[P6_EDIT], wait_s=KEPT_WAIT_S)      # a worker not declared standing runs to the box's own end at today's place (the exit cap, 560 s in part B's boot), then the floor
        self.assertNotEqual(kept_verdict(b["serial"]), [])

    def test_plant_7_the_old_wire_a_worker_without_the_word_leaves_the_controller_on_its_wired_line_so_the_wired_check_reds(self):
        """the plant is the cell WITHOUT the product's word (the word, not the lab flag, is what switches the controller over: with the word and no lab flag the lab's byte 11 is switched over all the same and the road is still messages, which the first run showed). The program is the control class K0, which ends at the ready form with no key, so the boot ends by its marker and only the wired line is read."""
        b = boot("p7-wired", "ProgramK0", [], fault="", edits=[P7_EDIT])
        self.assertEqual(ended_verdict(b), [])
        self.assertNotEqual(wired_verdict(b["serial"]), [])
        self.assertIn("legacy-line=", b["serial"] + "legacy-line=", "the cell is the old wire")


@guest_window("p7word")
class TestThePlant7ShapeWithTheWordInTheGuest(unittest.TestCase):
    """AWIG-SH1 K10: the plant 7 shape WITH the word: the control class K0, no lab flag (dvx_wire reads the real byte), the worker's word kept, no key. The serial is kept under AWIGOS_P5K_KEEP=1 and AWIGOS_P5K_EVID (K10_EVD) for TestTheKeptSerials."""

    def test_the_word_switches_the_wired_line_over_and_the_box_reports_it_closed(self):
        b = boot(K10_TAG, "ProgramK0", [], fault="")
        self.assertEqual(ended_verdict(b), [])
        self.assertEqual(wired_verdict(b["serial"]), [])
        self.assertIn("awigos_msi=on", b["serial"])
        self.assertIn("legacy-line=closed (every presented function is switched)", b["serial"])


@guest_window("kept")
class TestTodaysBootsInTheGuest(unittest.TestCase):
    """A2 (vii): a guest not declared standing has the table's 16 rows and its BOX-SET lines as today."""

    def test_vii_without_the_word_the_set_is_the_tables_alone(self):
        b = boot("kept", "ProgramK6", [], standing=False, wait_s=KEPT_WAIT_S)
        self.assertEqual(kept_verdict(b["serial"]), [])
        self.assertEqual(once_verdict(b["serial"]), [])


# ═══ THE WORKER'S CLOCK (AWIG-SH1 K5; planning/exec/AWIG-SH1-K5-THE-WORKER-IS-GIVEN-THE-BODYS-MEASURED-CLOCK-RATE-SO-ITS-TIMER-STOPS-WHILE-IT-WAITS-V2.md): THE WORD AT LOAD, THE MEASURE'S THREE FIELDS AND THE TWO WINDOWS ═══
# THE CLAIM: a worker that waits for a key takes no timer it does not need. The body gives the worker its own measured clock rate in one word at load; window (a) shows the worker taking the TSC clocksource and the 8254 in a one-shot
# mode while it waits, with the deliveries per second in the waiting spans UNDER A BOUND TAKEN FROM A MEASURE: the plant window's own figure (the same lab-only build with the word left out), never a typed figure.
K5_MARK = "sh1_k5"
K5_START = "18a416e2f"       # the commit the part's compares start from: vmx.c at it is the text the part started from (every line of the part is cut by its own mark and the rest is that text)

K5_MASK_OLD = '    { 0x00000007u, 0, 1, (1u << 10) | (1u << 2), "leaf 7 EBX: INVPCID SGX are not offered (the box does not enable them)" },\n'
K5_MASK_NEW = '    { 0x00000007u, 0, 1, (1u << 1), "leaf 7 EBX: TSC_ADJUST is not offered (the box offers no feature whose register it does not name)" },   /* sh1_k5 */\n'      # archi :11286, mtr :11288: the box does not offer TSC_ADJUST, for every guest; ONE added entry after the old one (HOW: no base line is replaced, so every earlier unit's pin of pure additions stands)


def k5_with_mask(start):
    """a start commit's vmx.c with the part's one mask entry added after the old leaf 7 EBX entry: what the plant's object is built from (the plant leaves the word out and keeps the mask)."""
    assert start.count(K5_MASK_OLD) == 1
    return start.replace(K5_MASK_OLD, K5_MASK_OLD + K5_MASK_NEW)
K5_TAGS = {"plant": "k5plant", "a": "k5a"}
K5_TENTH = 0.1               # archi :11268 (5): where window (a)'s rate stands above this fraction of the plant's, the table comes to archi BEFORE the product windows


def k5_facts(serial):
    """what window (a)'s serial says of the word: the worker's own 'Kernel command line' (its last two words), the body's line of the words it added, the body's measured rate, and the worker's two clocksource lines."""
    kl = re.search(r"Kernel command line: ([^\r\n]*)", serial or "")
    box = re.search(r'BOX-K5: words added[^\n]*?added="([^"]*)" rate-khz=(\d+)', serial or "")
    tsc = re.search(r"BOX-TSC: measured khz=(\d+)", serial or "")
    cmd = kl.group(1).split() if kl else []
    return dict(cmd=cmd, last2=cmd[-2:], box_words=box.group(1).split() if box else None, box_khz=int(box.group(2)) if box else None,
                tsc_khz=int(tsc.group(1)) if tsc else None, left_as_packed="BOX-K5: the start line is left as packed" in (serial or ""),
                tsc_clock=re.search(r"Switched to clocksource tsc(?![-\w])", serial or "") is not None,
                refined=re.search(r"Switched to clocksource refined-jiffies", serial or "") is not None)


def k5_spans(serial):
    """the WAITING SPANS: each pair of timed lines with the same count of 'K' lines before them (no key taken in the span: at the slow pace a key comes about every half second, so a 5 s span with none is a wait). Each span: seconds on the measure's wall count
    over its tsc-hz, the deliveries (nirq) and raises (nraise) in it, and channel 0's mode at its two ends. Lines with no K5 group give no span."""
    rows = [r for r in tick_rows(serial) if r["nirq"] is not None]
    hz = (measure_hz(serial) or [0])[0]
    out = []
    for a, b in zip(rows, rows[1:]):
        if hz and a["keys"] == b["keys"]:
            out.append(dict(secs=(b["wall-tsc"] - a["wall-tsc"]) / hz, dnirq=b["nirq"] - a["nirq"], dnraise=b["nraise"] - a["nraise"], modes=(a["ch0-mode"], b["ch0-mode"]), keys=a["keys"]))
    return out


def k5_rate(serial):
    """the deliveries per second over the waiting spans: the sum of the rise of nirq over their seconds. None where there is no span."""
    sp = k5_spans(serial)
    secs = sum(x["secs"] for x in sp)
    return (sum(x["dnirq"] for x in sp) / secs if secs > 0 else None), sp


def k5_plant_problems(serial):
    """the plant window (the word left out) must show the OLD clock: the refined-jiffies line, no word on the worker's line, no line of the body about it; and a rate that can be read (the bound)."""
    f = k5_facts(serial)
    probs = []
    if not f["refined"]:
        probs.append("the plant's worker did not take the refined-jiffies clock: it is not the plant")
    if any(w.startswith("tsc_early_khz=") for w in f["cmd"]) or "tsc=reliable" in f["cmd"]:
        probs.append("the plant's worker line holds the word: the word was not left out")
    if f["box_words"] is not None:
        probs.append("the plant's serial holds the body's BOX-K5 line")
    if k5_rate(serial)[0] is None:
        probs.append("the plant has no waiting span with the K5 fields: no bound can be taken")
    return probs


def k5_problems(serial, bound):
    """window (a)'s verdict, every clause able to fail: the TSC clocksource and no refined-jiffies line; the worker's own line holds both words and its rate equals the body's BOX-TSC; the body's BOX-K5 line equals the last two words; in every waiting span
    channel 0 stands in mode 0 or 4 at both ends; the deliveries per second in the waiting spans stand UNDER THE BOUND (the plant's figure)."""
    f = k5_facts(serial)
    probs = []
    if not f["tsc_clock"]:
        probs.append("no line 'Switched to clocksource tsc'")
    if f["refined"]:
        probs.append("a line 'Switched to clocksource refined-jiffies' stands")
    want = ["tsc_early_khz=%s" % f["tsc_khz"], "tsc=reliable"] if f["tsc_khz"] is not None else None
    if want is None:
        probs.append("no BOX-TSC line: the body's rate cannot be read")
    elif f["last2"] != want:
        probs.append("the worker's 'Kernel command line' ends %r, not the body's own %r" % (f["last2"], want))
    if f["box_words"] is None:
        probs.append("no BOX-K5 line of the body's own")
    elif f["box_words"] != f["last2"] or f["box_khz"] != f["tsc_khz"]:
        probs.append("the body's BOX-K5 words %r (rate %s) are not the worker's last two words %r (BOX-TSC %s)" % (f["box_words"], f["box_khz"], f["last2"], f["tsc_khz"]))
    rate, sp = k5_rate(serial)
    if not sp:
        probs.append("no waiting span: no timed line with the K5 fields and no key between two")
    else:
        bad = [x for x in sp if x["modes"][0] not in (0, 4) or x["modes"][1] not in (0, 4)]
        if bad:
            probs.append("channel 0 is not in mode 0 or 4 at every timed line inside a waiting span (%d of %d spans)" % (len(bad), len(sp)))
        if bound is None:
            probs.append("no bound: the plant window's figure is not read")
        elif rate >= bound:
            probs.append("the deliveries per second in the waiting spans (%.2f) are not under the bound (%.2f)" % (rate, bound))
    return probs


def k5_table(serial, plant_serial=None, which="a"):
    """the table of one window: the facts, the waiting spans, both rates and the verdict. The table maker prints both figures; none is typed."""
    f = k5_facts(serial)
    rate, sp = k5_rate(serial)
    out = ["TABLE K5 (%s), THE WORKER'S CLOCK: boot lines and waiting spans" % ("the plant: the word left out" if which == "plant" else "window (a): the word at load"),
           "worker's clocksource: tsc=%s refined-jiffies=%s" % (f["tsc_clock"], f["refined"]),
           "worker's own 'Kernel command line' last two words: %s" % (" ".join(f["last2"]) or "none"),
           "body's BOX-TSC measured khz: %s; body's BOX-K5 words: %s rate-khz %s" % (f["tsc_khz"], " ".join(f["box_words"]) if f["box_words"] else "none", f["box_khz"]),
           "%5s %8s %8s %8s %6s  %s" % ("span", "secs", "raises", "delivered", "per s", "ch0 mode at the two ends")]
    for i, x in enumerate(sp):
        out.append("%5d %8.2f %8d %8d %6.1f  %s %s" % (i + 1, x["secs"], x["dnraise"], x["dnirq"], x["dnirq"] / x["secs"] if x["secs"] else 0.0, x["modes"][0], x["modes"][1]))
    out.append("THE RATE of this window in its waiting spans: %s deliveries a second over %d spans (%.1f s)" % ("%.2f" % rate if rate is not None else "none", len(sp), sum(x["secs"] for x in sp)))
    if plant_serial is not None:
        pr = k5_rate(plant_serial)[0]
        bound = pr
        out.append("THE BOUND (the plant window's own rate): %s a second" % ("%.2f" % pr if pr is not None else "none"))
        if rate is not None and pr:
            out.append("RATIO of window (a) to the plant: %.4f%s" % (rate / pr, "" if rate / pr <= K5_TENTH else "  ABOVE A TENTH: THE TABLE COMES TO archi BEFORE THE PRODUCT WINDOWS (:11268 (5))"))
        probs = k5_problems(serial, bound)
        out.append("VERDICT: %s" % ("GREEN" if not probs else "RED: " + " | ".join(probs)))
    else:
        probs = k5_plant_problems(serial)
        out.append("PLANT'S READING: %s" % ("the old clock stands and the bound can be read" if not probs else "NOT THE PLANT: " + " | ".join(probs)))
    return "\n".join(out) + "\n"


def _k5_window(which):
    """one lab-only window of the claim at the slow pace with the silences (SILENT_PHASES, the sender not waiting): which is 'plant' (the word left out: THE BOUND is read from it) or 'a' (the word at load). Its serial and table are kept under AWIGOS_P5K_EVID."""
    tag, plant = K5_TAGS[which], which == "plant"
    pause = PACED_WINDOWS["a"][1]
    keys = silent_keys()
    fault = NOLINE + " -DP5K_MEASURE" + (" " + K5_PLANT if plant else "")
    ceil_s = paced_ceiling(keys, pause, sum(sl for _c, sl in SILENT_PHASES))
    plant_serial = None
    evid = os.environ.get("AWIGOS_P5K_EVID")
    if not plant:
        path = os.path.join(evid or "", "serial-%s.txt" % K5_TAGS["plant"])
        if not (evid and os.path.exists(path)):
            raise AssertionError("THE BOUND is the plant window's own figure: run the 'k5plant' window first, with AWIGOS_P5K_EVID set to the folder that holds serial-%s.txt" % K5_TAGS["plant"])
        plant_serial = _read(path)
    b = boot(tag, "ProgramK200M", keys, fault=fault, pause=pause, wait_s=ceil_s, sender=SENDER_SILENT_PY)
    table = k5_table(b["serial"], plant_serial, which)
    probs = [] if plant else k5_problems(b["serial"], k5_rate(plant_serial)[0])
    if evid:
        os.makedirs(evid, exist_ok=True)
        with open(os.path.join(evid, "table-%s.txt" % tag), "w") as f:
            f.write(table)
        with open(os.path.join(evid, "serial-%s.txt" % tag), "w") as f:
            f.write("# boot %s: ended=%s elapsed=%.1f s -m %d class ProgramK200M keys %d pause %s first %s standing True fault %s ceiling %d sent %s\n" % (tag, b["ended"], b["elapsed"], MEM_MIB, len(keys), pause, FIRST_WAIT_S, fault, ceil_s, (b["sent"] or "").replace("\n", " | ")))
            f.write(b["serial"])
    sys.stderr.write(table)
    return probs, table, b


@guest_window("k5plant")
class TestTheWorkersClockPlantWindowInTheGuest(unittest.TestCase):
    """AWIG-SH1 K5, THE PLANT and THE BOUND: the lab-only build with the word left out (-DPLANT_SH1_K5_NO_WORD) at the slow pace with the silences. It must show the old clock (the refined-jiffies line, no word); its deliveries per second in the waiting spans are THE BOUND. Run ONCE, before window (a)."""

    def test_the_build_without_the_word_keeps_the_old_clock_and_gives_the_bound(self):
        _p, table, b = _k5_window("plant")
        self.assertEqual(k5_plant_problems(b["serial"]), [], table)


@guest_window("k5a")
class TestTheWorkersClockWindowAInTheGuest(unittest.TestCase):
    """AWIG-SH1 K5, WINDOW (a): the same lab-only build WITH the word at the slow pace with the silences: the worker takes the TSC clocksource, its own line holds both words equal to the body's rate, channel 0 stands in mode 0 or 4 in every waiting span, and the deliveries per second there stand under the bound read from the plant window's serial (AWIGOS_P5K_EVID)."""

    def test_the_worker_takes_the_bodys_clock_and_its_timer_stops_while_it_waits(self):
        probs, table, _b = _k5_window("a")
        self.assertEqual(probs, [], table)


# ═══ THE KEYS' MEASURE, SECOND TEXT, HOST HALF (AWIG-SH1 K6): each taken key is NAMED as the sent key it is, never placed by count ═══
def _k6_plant(n, lost=(), lag=0.2, gap=0.55, lags=None, kc=True, drop_kc=(), sends=None, repeats=()):
    """THE ONE HELPER THAT PLANTS A RUN OF LOST KEYS WITH 'KC' LINES (AWIG-SH1 K6): n keys sent from the 26 letters in turn, `gap` s apart; the sends in `lost` are never taken, and the program's 'K <m>' lines are numbered as the program numbers them (a count of the releases taken, so a lost run does NOT leave a gap: every later key is renumbered), each followed by 'KC <m> <code>' (the code of the send it is) unless `kc` is False or m is in `drop_kc`. `lags` maps a send's number to its lag (default `lag`); `sends` is the list of the sends' times (default `gap` apart); `repeats` lists the taken keys (by their 'K' number) that make a repeat (value 2) before their release, named by a 'KE <place> <code> 2' line before their 'K' line (AWIG-SH1 K3 M16). Returns (the sender's output, the serial)."""
    lost = set(lost)
    sends = list(sends) if sends is not None else [gap * i for i in range(n)]
    taken = [j for j in range(1, n + 1) if j not in lost]
    kat, ser = {}, ["P5K-PROGRAM-K ready"]
    for m, j in enumerate(taken, 1):
        kat[m] = sends[j - 1] + (lag if lags is None or j not in lags else lags[j])
        if m in repeats:
            ser.append("KE %d %d 2" % (2 * m + list(repeats).index(m), distinct_code_of_send(j)))
        ser.append("K %d" % m)
        if kc and m not in drop_kc:
            ser.append("KC %d %d" % (m, distinct_code_of_send(j)))
    ser.append("P5K-PROGRAM-K events=%d last=0x001f/0 bad=0 reads=3 runmod=True jumps=0" % (2 * n + len(repeats)))
    places_lost = [i for i in range(1, n + 1) if i not in kat]
    sent = "\n".join([
        "KEYS-SENT n=%d taken=%d lost=%s times=%s" % (n, len(kat), ",".join(str(i) for i in places_lost) or "none", ",".join(("%.2f" % (kat[i] - sends[i - 1])) if i in kat else "lost" for i in range(1, n + 1))),
        "SEND-AT %s" % ",".join("%.3f" % t for t in sends),
        "SEND-KCOUNT %s" % ",".join("%d:%d" % (i + 1, len([k for k, t in kat.items() if t < sends[i]])) for i in range(n)),
        "K-AT %s" % (",".join("%d:%.3f" % (i, kat[i]) for i in sorted(kat)) or "none"),
        "PRINT-AT none", "READY-LINE at-first-poll=no seen-at=0.100", "SILENCES none", "SENDER-STOP none", ""])
    return sent, "\n".join(ser) + "\n"


def _k6_count_namer(serial, sd, codes=None):
    """THE SABOTAGE: the namer put back to place by count (the i-th taken key is the i-th send)."""
    m = len(key_lines(serial))
    return {"keys": [{"n": i, "code": 0, "kind": "named", "send": i, "cands": [i]} for i in range(1, m + 1)], "n_of_send": dict((i, i) for i in range(1, m + 1)),
            "lost": list(range(m + 1, sd["n"] + 1)), "ambiguous": [], "unsent": [], "uncoded": []}


def _k6_ten_lost_problems(namer):
    """case (1) as a check: a planted serial with 'KC' lines and 10 lost keys in the middle; [] where every later key is named by its own send and the 10 by their numbers."""
    n, lost = 100, list(range(40, 50))
    sent, serial = _k6_plant(n, lost)
    sd = paced_sender_lines(sent)
    nm = namer(serial, sd)
    probs = []
    if nm["lost"] != lost:
        probs.append("the lost sends are %r, not %r" % (nm["lost"], lost))
    for j in range(1, n + 1):
        if j not in lost and nm["n_of_send"].get(j) != j - len([x for x in lost if x < j]):
            probs.append("send %d is named by the line %r, not by its own" % (j, nm["n_of_send"].get(j)))
    return probs


class TestTheTakenKeysAreNamedOnTheHost(unittest.TestCase):
    """AWIG-SH1 K6, host half: the program prints a 'KC <n> <code>' line after each 'K <n>' of the keyed class; the windows send the 26 letters in turn; the table names each taken key as the sent key it is, never by count; where a serial holds no 'KC' line every reading is the count's, as it was. Each check is shown able to fail."""

    def test_the_26_letters_are_read_from_the_shells_own_table_and_the_old_list_stands(self):
        dk = distinct_keys()
        self.assertEqual(sorted(n for n, _c in dk), sorted(string.ascii_lowercase), "every letter once")
        self.assertEqual(len(set(c for _n, c in dk)), len(dk), "no two letters share a code")
        spec = importlib.util.spec_from_file_location("sh1_k6_probe_keys", os.path.join(ROOT, "experiment", "shell", "shell_keys.py"))
        mod = importlib.util.module_from_spec(spec)
        keep = sys.dont_write_bytecode
        spec.loader.exec_module(mod)
        sys.dont_write_bytecode = keep
        self.assertEqual(dk, [(p, c) for _n, c, p, _s in mod.PRINTING if len(p) == 1 and p.isalpha()], "the table's own order, name and code")
        for name, code in dk:
            self.assertEqual(mod.CODE["KEY_" + name.upper()], code)
        keys = distinct_keys_of_n(60)
        self.assertEqual(keys[:26], [n for n, _c in dk])
        self.assertEqual(keys[26:52], keys[:26], "a turn of the 26 letters, then again")
        self.assertEqual([distinct_code_of_send(j) for j in (1, 27, 53)], [dk[0][1]] * 3)
        self.assertEqual(keys_of_n(5), ["a", "s", "a", "s", "a"], "keys_of_n stands as it was")
        self.assertNotRegex(inspect.getsource(distinct_keys) + inspect.getsource(distinct_keys_of_n), r"KEY_[A-Z]|\b3[01]\b", "no name and no code is typed")

    def test_each_window_that_runs_the_keyed_class_sends_the_26_letters_and_the_others_are_as_they_were(self):
        for fn in (_paced_window, _k3_window_full, silent_keys):
            self.assertIn("distinct_keys_of_n(", inspect.getsource(fn), fn.__name__)
        self.assertEqual(len(silent_keys()), sum(c for c, _s in SILENT_PHASES))
        self.assertEqual(silent_keys()[:3], distinct_keys_of_n(3))
        self.assertNotIn("distinct_keys_of_n(", inspect.getsource(keys_of_n))
        self.assertIn("keys_of_n(100)", inspect.getsource(TestTheKeyRoadsTimeInTheGuest), "the waiting window (the first measure) keeps its list")

    def test_the_k_readers_do_not_take_a_kc_line_and_the_kc_reader_takes_only_it(self):
        for text in (SENDER_WAIT_TEXT, SENDER_PACED_TEXT, SENDER_SILENT_TEXT):
            pat = re.search(r'K_RE = re.compile\(rb"(.*)"\)', text).group(1).replace("\\\\", "\\")
            self.assertTrue(re.search(pat.encode(), b"K 7"), "the sender's reader takes a K line")
            self.assertIsNone(re.search(pat.encode(), b"KC 7 31"), "and not a KC line")
        sent, serial = _k6_plant(5)
        self.assertEqual(key_lines(serial), [1, 2, 3, 4, 5])
        self.assertEqual(kc_lines(serial), [(i, distinct_code_of_send(i)) for i in range(1, 6)])
        self.assertEqual(kc_lines("K 1\r\nKC 1 30\r\nxKC 2 31\nKC 3 x\n"), [(1, 30)], "anchored to the line's end, after no letter")

    def test_case_1_a_run_of_10_lost_keys_names_every_later_key_by_its_own_send_and_the_10_by_their_numbers(self):
        self.assertEqual(_k6_ten_lost_problems(name_taken_keys), [])
        self.assertNotEqual(_k6_ten_lost_problems(_k6_count_namer), [], "THE SABOTAGE: the namer put back to place by count reds this case (a key after the run is named against the wrong send)")
        sent, serial = _k6_plant(100, range(40, 50))
        sd = paced_sender_lines(sent, serial)
        lags = bound_lags(sd)
        self.assertEqual([i + 1 for i, x in enumerate(lags) if x is None], list(range(40, 50)))
        self.assertTrue(all(abs(x - 0.2) < 1e-9 for x in lags if x is not None), "a key is judged by its own lag")
        count = bound_lags(paced_sender_lines(sent))
        self.assertGreater(max(x for x in count if x is not None), 5.0, "by count the same serial reads every key after the run 10 sends late: the shift this part ends")
        probs = [p for p in bound_verdict(sent, serial, 100, 1) if "events" not in p]
        self.assertEqual(sorted(int(re.match(r"key (\d+) was never taken", p).group(1)) for p in probs), list(range(40, 50)), "the 10 lost keys are red by their numbers and no later key is")
        self.assertTrue(all("no taken key names it" in p for p in probs))
        count_probs = [p for p in bound_verdict(sent, serial.replace("KC", "XX"), 100, 1) if "events" not in p]
        self.assertTrue(any("was drawn" in p for p in count_probs), "with no KC line the count reds the later keys as late: the old reading")
        tab = bound_table(sent, serial, 1, "w")
        self.assertIn("THE SENDS NAMED LOST (no taken key names them): " + ", ".join(str(j) for j in range(40, 50)), tab)
        self.assertIn("never taken " + ",".join(str(j) for j in range(40, 50)), tab)
        self.assertEqual(late_keys_held(sent, serial, 100)[0][:2], "H1")
        self.assertFalse([h for h in late_keys_held(sent, serial, 100) if h.startswith("H2")], "a key lost early is no hold at a later silence")

    def test_case_2_a_run_of_30_lost_keys_names_the_keys_after_it_ambiguous_with_both_sends_never_guessed(self):
        n, lost = 100, list(range(40, 70))
        sent, serial = _k6_plant(n, lost)
        sd = paced_sender_lines(sent, serial)
        nm = sd["named"]
        true_send = [j for j in range(1, n + 1) if j not in lost]
        self.assertEqual(len(nm["keys"]), len(true_send))
        for k, j in zip(nm["keys"], true_send):
            self.assertIn(j, k["cands"], "the true send is always among the candidates: no key is named by a wrong send")
            if k["kind"] == "named":
                self.assertEqual(k["send"], j)
        after = [(k, j) for k, j in zip(nm["keys"], true_send) if j >= 70]
        self.assertTrue(after)
        for k, j in after:
            self.assertEqual((k["kind"], k["cands"]), ("ambiguous", [j - 26, j]), "two sends of the code stand before its line: both are printed, none chosen")
        self.assertEqual(nm["lost"], [40, 41, 42, 43], "only the sends no taken key can be are named lost")
        self.assertEqual([k["n"] for k in nm["ambiguous"]], [k["n"] for k, j in zip(nm["keys"], true_send) if j >= 70])
        probs = [p for p in bound_verdict(sent, serial, n, 1) if "events" not in p]
        self.assertTrue(any("key 100 is NAMED AMBIGUOUS" in p and "send 74 or 100" in p for p in probs), probs[-2:])
        self.assertFalse([p for p in probs if "was drawn" in p], "an ambiguous key is red apart, never read as late")
        tab = bound_table(sent, serial, 1, "w")
        self.assertIn("NAMED AMBIGUOUS: the taken key 'K 41' (code %d) is send 45 or 71" % distinct_code_of_send(71), tab)
        self.assertEqual(bound_lags(sd)[99], None, "no lag is read for an ambiguous key")
        held = late_keys_held(sent, serial, n)
        self.assertTrue(held and all(h.startswith("H1") for h in held))

    def test_a_key_late_by_less_than_a_turn_is_named_and_its_lag_is_its_own(self):
        sent, serial = _k6_plant(60, lost=[20], lags={30: 4.0, 31: 4.0})
        sd = paced_sender_lines(sent, serial)
        self.assertEqual(sd["named"]["ambiguous"], [])
        self.assertEqual(sd["named"]["lost"], [20])
        lags = bound_lags(sd)
        self.assertAlmostEqual(lags[29], 4.0)
        self.assertAlmostEqual(lags[30], 4.0)
        self.assertAlmostEqual(lags[28], 0.2)
        late = [p for p in bound_verdict(sent, serial, 60, 1) if "was drawn" in p]
        self.assertEqual(sorted(int(re.match(r"key (\d+) was drawn", p).group(1)) for p in late), [30, 31], "the two late keys, each read against its own send; the key lost before them shifts none")
        self.assertEqual([(a, b) for a, b, _s in late_runs(sd, 1)], [(30, 31)])
        rows = place_late_keys(sd, 1, None)
        self.assertEqual([(r["key"], r["k"]) for r in rows], [(30, 29), (31, 30)], "the row names the send and the K line that is its key")
        self.assertIn("key 30: lag 4.00 s", placement_table(sd, 1, None))

    def test_a_taken_key_no_send_names_and_a_k_line_with_no_kc_line_are_named_apart(self):
        sent, serial = _k6_plant(10)
        bad = serial.replace("KC 4 %d" % distinct_code_of_send(4), "KC 4 5")      # a code no send carries
        sd = paced_sender_lines(sent, bad)
        self.assertEqual([k["n"] for k in sd["named"]["unsent"]], [4])
        self.assertEqual(sd["named"]["lost"], [4], "send 4 is then named by no taken key")
        self.assertTrue(any("'K 4' (code 5) is named by no send" in p for p in bound_verdict(sent, bad, 10, 1)))
        cut = serial.replace("KC 10 %d\n" % distinct_code_of_send(10), "")
        sd2 = paced_sender_lines(sent, cut)
        self.assertEqual(sd2["named"]["uncoded"], [10])
        self.assertTrue(any("'K 10' line stands with no 'KC' line" in p for p in bound_verdict(sent, cut, 10, 1)))
        self.assertIn("NOT NAMED: the 'K 10' line stands with no 'KC' line", bound_table(sent, cut, 1, "w"))

    def test_the_namer_reads_no_time_for_a_line_the_sender_never_saw_and_names_by_the_earliest_send_after_the_last(self):
        sent, serial = _k6_plant(30)
        sent2 = sent.replace(re.search(r"^K-AT (\S+)$", sent, re.M).group(1), ",".join(x for x in re.search(r"^K-AT (\S+)$", sent, re.M).group(1).split(",") if not x.startswith("30:")))
        sd = paced_sender_lines(sent2, serial)
        self.assertEqual(sd["named"]["n_of_send"][30], 30, "named by its code though the sender saw no time for its line")
        self.assertIsNone(bound_lags(sd)[29], "and no lag is read")
        self.assertTrue(any("sender saw that line at no time" in p for p in bound_verdict(sent2, serial, 30, 1)))

    def test_a_kept_serial_with_no_kc_line_gives_every_reading_the_count_gave(self):
        def old_lags(sd):
            return [(sd["k_at"][i] - sd["sends"][i - 1]) if i in sd["k_at"] else None for i in range(1, sd["n"] + 1)]

        def old_late(sd, bound):
            return [i for i in range(1, sd["n"] + 1) if i in sd["k_at"] and sd["k_at"][i] - sd["sends"][i - 1] > bound]
        cases = [_k6_plant(100, range(40, 50), kc=False), _k6_plant(60, kc=False, lags={7: 3.0})]
        cases += [(_k3_fake_sent([0.1, 3.0, 0.1, None, 0.1, 4.0]), "")]
        folder = os.path.join(ROOT, "planning", "evidence")
        kept = sorted(glob_serials(folder))[:12]
        for path in kept:
            sent, serial, _keys, _head = kept_window(path)
            if paced_sender_lines(sent) is not None and not kc_lines(serial):
                cases.append((sent, serial))
        self.assertGreater(len(cases), 3)
        for sent, serial in cases:
            sd = paced_sender_lines(sent, serial)
            self.assertIsNone(sd["named"])
            self.assertEqual(bound_lags(sd), old_lags(sd))
            self.assertEqual([i for i, _kn, lag in lag_rows(sd) if lag is not None and lag > 1], old_late(sd, 1))
            self.assertEqual([r["key"] for r in place_late_keys(sd, 1, None)], old_late(sd, 1))
            self.assertEqual([r["k"] for r in place_late_keys(sd, 1, None)], old_late(sd, 1), "by count a key's line is the line of the same number")
            self.assertEqual(names_lines(sd), [])
            self.assertNotIn("EACH TAKEN KEY IS NAMED", bound_table(sent, serial, 1, "w"))
            self.assertEqual(paced_sender_lines(sent, None)["named"], None)
        sent, serial = _k6_plant(40, kc=False)
        meas = TestTheMeasureOnTheHost.good_serial(keys=0)
        head, _s, tail = meas.rpartition("P5K-PROGRAM-K events=")
        tab = paced_table(head + "".join("K %d\n" % i for i in range(1, 41)) + "P5K-PROGRAM-K events=" + tail, sent, "w")
        self.assertIn("(a, s in turn)", tab, "TABLE 5 keeps its present words where no KC line stands")
        self.assertIn("the 'K' line carries no key code", tab)

    def test_table_5_names_the_list_and_the_codes_where_kc_lines_stand(self):
        sent, serial = _k6_plant(40, lost=range(10, 14))
        meas = TestTheMeasureOnTheHost.good_serial(keys=0)
        head, _s, tail = meas.rpartition("P5K-PROGRAM-K events=")
        tab = paced_table(head + serial.replace("P5K-PROGRAM-K ready\n", "").rpartition("P5K-PROGRAM-K events=")[0] + "P5K-PROGRAM-K events=" + tail, sent, "w")
        self.assertIn("each sent by the name of a letter (the 26 letters of experiment/shell/shell_keys.py's PRINTING table", tab)
        self.assertIn("'KC <n> <code>'", tab)
        self.assertIn("THE SENDS NAMED LOST (no taken key names them): 10, 11, 12, 13", tab)
        self.assertIn("'KC' lines: 36", tab)
        self.assertNotIn("(a, s in turn)", tab)
        self.assertNotIn("THE ORDER PREMISE", tab, "the count's steps are not read where the names are")
        self.assertIn("in blocks of ten", tab)
        self.assertIn("over 10 named", tab)
        self.assertIn("TABLE 6, THE LOSS PLACED", tab)

    def test_the_first_measures_verdict_reads_the_kc_lines_beside_the_k_lines(self):
        good = TestTheMeasureOnTheHost.good_serial()
        with_kc = "".join(("%s\nKC %d 30\n" % (ln, int(ln[2:])) if ln.startswith("K ") else ln + "\n") for ln in good.split("\n")[:-1])
        self.assertEqual(measure_verdict(with_kc, 100), [])
        self.assertNotEqual(measure_verdict(with_kc.replace("KC 40 30\n", ""), 100), [], "a K line with no KC line beside it")
        self.assertNotEqual(measure_verdict(with_kc.replace("KC 40 30", "KC 41 30"), 100), [], "a KC line out of order")
        self.assertEqual(measure_verdict(good, 100), [], "a serial with no KC line is read as it was")

    def test_a_held_key_before_a_silence_is_read_by_the_key_it_is(self):
        n = 60
        a = 0.55 * 25 + 0.3      # the silence starts after send 26 and before send 27
        sends = [0.55 * i for i in range(26)] + [75.0 + 0.55 * i for i in range(n - 26)]      # 26 keys, a silence of 60 s, then the rest
        sent, serial = _k6_plant(n, sends=sends, lags={25: 74.5 - sends[24], 26: 74.6 - sends[25]})      # the keys 25 and 26 are held through the silence and taken at its end
        sent = sent.replace("SILENCES none", "SILENCES 1:%.3f:%.3f:%d:%d" % (a, a + 60.0, 24, 24))
        held = [h for h in late_keys_held(sent, serial, n) if h.startswith("H2")]
        self.assertEqual(len(held), 1)
        self.assertIn("the key(s) 25,26, sent before it", held[0])
        sent2, serial2 = _k6_plant(n, lost=[10])      # one key lost long before: no key is held at the silence
        sent2 = sent2.replace("SILENCES none", "SILENCES 1:%.3f:%.3f:%d:%d" % (a, a + 60.0, 25, 25))
        self.assertFalse([h for h in late_keys_held(sent2, serial2, n) if h.startswith("H2")], late_keys_held(sent2, serial2, n))

    def test_m16_an_event_beyond_two_a_key_is_named_by_its_place_and_value_and_is_no_red_by_itself(self):
        n = 30
        sent, serial = _k6_plant(n, repeats=(5, 12))
        self.assertEqual(ke_lines(serial), [(10, distinct_code_of_send(5), 2), (25, distinct_code_of_send(12), 2)])
        self.assertEqual(owed_events(serial, n), 2 * n + 2)
        self.assertEqual(bound_verdict(sent, serial, n, 1), [], "a repeat is no red by itself: each key is judged by its own lag")
        self.assertEqual(late_keys_held(sent, serial, n), [], "and no hold, where the program names its added events")
        tab = bound_table(sent, serial, 1, "w")
        self.assertIn("EVENTS BEYOND TWO A KEY, NAMED BY PLACE AND VALUE (2;", tab)
        self.assertIn("event 10 (after 4 releases) code 0x%04x value 2 (a repeat of a key held down)" % distinct_code_of_send(5), tab)
        self.assertIn("event 25 (after 11 releases) code 0x%04x value 2" % distinct_code_of_send(12), tab, "the place is the event count and the releases before it")
        meas = TestTheMeasureOnTheHost.good_serial(keys=0)
        head, _s, tail = meas.rpartition("P5K-PROGRAM-K events=")
        body = serial.replace("P5K-PROGRAM-K ready\n", "").rpartition("P5K-PROGRAM-K events=")[0]
        self.assertIn("EVENTS BEYOND TWO A KEY, NAMED BY PLACE AND VALUE (2;", paced_table(head + body + "P5K-PROGRAM-K events=" + tail, sent, "w"))
        late = _k6_plant(n, repeats=(5,), lags={9: 3.0})
        self.assertTrue(any("key 9 was drawn" in p for p in bound_verdict(late[0], late[1], n, 1)), "a key's own lag still judges, with a repeat in the serial")

    def test_m16_an_event_no_line_names_is_still_a_difference_and_a_serial_with_no_kc_line_reads_as_before(self):
        n = 30
        sent, serial = _k6_plant(n, repeats=(5,))
        unnamed = serial.replace("KE 10 %d 2\n" % distinct_code_of_send(5), "")
        self.assertTrue(any("the program took %d events, not %d" % (2 * n + 1, 2 * n) in p for p in bound_verdict(sent, unnamed, n, 1)), "an added event no KE line names is red")
        self.assertIsNone(added_events_words("K 1\nP5K-PROGRAM-K events=2 last=0x001f/0 bad=0 reads=3 runmod=True jumps=0\n"), "a serial from a program that named none")
        sent2, serial2 = _k6_plant(n, kc=False)
        self.assertEqual(owed_events(serial2, n), 2 * n)
        end_two = serial2.replace("events=%d last=0x001f/0" % (2 * n), "events=%d last=0x001f/2" % (2 * n))
        self.assertTrue([h for h in late_keys_held(sent2, end_two, n) if h.startswith("H3")], "H3 stands where no KC line stands (a kept serial)")
        self.assertTrue(any("last event has value 2" in p for p in bound_verdict(sent2, end_two, n, 1)))
        self.assertNotIn("EVENTS BEYOND TWO A KEY", bound_table(sent2, serial2, 1, "w"))


def glob_serials(folder):
    """the kept windows' serial files under the evidence folders (read only): planning/evidence/*/serial-*.txt and one folder deeper."""
    out = []
    for sub in sorted(os.listdir(folder)):
        for root, _d, files in os.walk(os.path.join(folder, sub)):
            if root.count(os.sep) - folder.count(os.sep) > 3:
                continue
            for f in files:
                if f.startswith("serial-") and f.endswith(".txt") and ("paced" in f or "silent" in f or "k3" in f or "k5" in f):
                    out.append(os.path.join(root, f))
    return out


class TestTheWorkersClockOnTheHost(unittest.TestCase):
    """AWIG-SH1 K5 on the host: the part's mark and cut; the word's text driven in a harness with a given rate, its place after the packed line, the cap; its place in box_run's order; the lab word and the object; the idle end rule as it stands; the window's reading over fake serials, each clause shown able to fail."""

    @classmethod
    def setUpClass(cls):
        cls.vmx = _read(VMX_C)
        cls.tmp = tempfile.mkdtemp(prefix="k5-")
        i = cls.vmx.index("/* sh1_k5 BEGIN")
        cls.region = cls.vmx[i:cls.vmx.index("/* sh1_k5 END */", i) + len("/* sh1_k5 END */")]

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp, ignore_errors=True)

    # ── the mark and the cut ──
    def test_the_family_names_the_mark_last_and_the_part_adds_lines_only_outside_its_mark_no_base_line_removed(self):
        self.assertEqual(pin_family.FAMILY[pin_family.FAMILY.index("sh1_k3") + 1], K5_MARK, "the mark follows the earlier parts' marks in landing order")
        start = pin_family._git_show(ROOT, K5_START, "src/awigos/body/vmx.c")
        if start is None:
            self.skipTest("SKIP NO-GIT")
        want = pin_family.beside(start, K5_MARK)
        self.assertEqual(pin_family.beside(self.vmx, K5_MARK), want)
        self.assertNotEqual(pin_family.beside(self.vmx.replace("\n", "\n/* a line with no mark */\n", 1), K5_MARK), want)
        self.assertNotEqual(pin_family.beside(self.vmx.replace("\n", "\n/* a line under a foreign mark sh1_k5z */\n", 1), K5_MARK), want)
        stray = self.vmx.replace("        if (g_guest_standing) { sh1_k5_word(L); }  /* sh1_k5 */\n", "        if (g_guest_standing) { sh1_k5_word(L); }\n", 1)
        self.assertNotEqual(stray, self.vmx)
        self.assertNotEqual(pin_family.beside(stray, K5_MARK), want, "a line of the part without its mark is compared")
        edited = self.vmx.replace("static void none(const char *why) {", "static void none(const char *why) { /* edited */", 1)
        self.assertNotEqual(pin_family.beside(edited, K5_MARK), want, "an edit of a base line is compared")
        r = subprocess.run(["git", "-C", ROOT, "diff", "-U0", K5_START, "--", "src/awigos/body/vmx.c"], capture_output=True, timeout=60)
        removed = [ln for ln in r.stdout.decode().split("\n") if ln.startswith("-") and not ln.startswith("---")]
        self.assertEqual(removed, [])

    def test_one_region_one_marked_call_of_three_lines_and_three_measure_fields_and_no_other_file_carries_the_mark(self):
        v = self.vmx
        self.assertEqual(v.count("/* sh1_k5 BEGIN"), 1)
        self.assertEqual(v.count("/* sh1_k5 END */\n\n"), 1, "a region ends with its mark and one blank line")
        marked = [ln for ln in pin_family.region_re(K5_MARK).sub("", v).split("\n") if re.search(r"sh1_k5\b", ln)]
        self.assertEqual(len(marked), 3 + 3 + 1, "the call's three lines (#ifndef, the call, #endif), the measure's three print fields and the one mask entry")
        self.assertEqual(len([ln for ln in marked if ln.lstrip().startswith("{ 0x00000007u")]), 1)
        self.assertEqual(len([ln for ln in marked if ln.startswith("#ifndef PLANT_SH1_K5_NO_WORD")]), 1)
        self.assertEqual(len([ln for ln in marked if ln.startswith("#endif")]), 1)
        fields = [ln for ln in marked if ln.lstrip().startswith("serial_puts(")]
        self.assertEqual([re.search(r'" (\S+?)="', ln).group(1) for ln in fields], ["nraise", "nirq", "ch0-mode"])
        self.assertEqual(v.count("PLANT_SH1_K5_NO_WORD"), 3, "the region's comment and #ifndef, and the call's #ifndef")
        for rel in sorted(os.listdir(BODY)):
            if rel != "vmx.c" and rel.endswith((".c", ".h", ".sh")):
                self.assertNotRegex(_read(os.path.join(BODY, rel)), r"sh1_k5\b", rel)
        self.assertNotIn("SH1_K5", _read(os.path.join(BODY, "build.sh")), "no switch of the build holds the part off: the product has it")

    def test_the_part_adds_no_static_datum_and_struct_lnx_gains_no_member(self):
        self.assertEqual(re.findall(r"^static (?!inline|void|int|uint)[^\n(]*;", self.region, re.M), [], "no file-scope datum")
        self.assertEqual(re.findall(r"^static [^\n(]*;", self.region, re.M), [])
        start = pin_family._git_show(ROOT, K5_START, "src/awigos/body/vmx.c")
        if start is None:
            self.skipTest("SKIP NO-GIT")
        body = lambda t: t[t.index("struct lnx {"):t.index("\n};\n", t.index("struct lnx {"))]
        self.assertEqual(body(self.vmx), body(start))

    # ── the place: after the rate is held, before the first entry, for the standing worker alone ──
    def test_the_word_is_written_after_the_rate_is_held_and_before_the_first_entry_for_the_standing_worker_alone_and_once(self):
        v = self.vmx
        run = v[v.index("static void box_run("):] if "static void box_run(" in v else v[v.index("box_run("):]
        a = run.index("lnx_load(")
        b = run.index("        L->tsc_hz = hz;\n")
        c = run.index("sh1_k5_word(L)")
        d = run.index("vmx_enter(&box.g")
        self.assertTrue(a < b < c < d, "the load, then the rate held, then the word, then the first entry")
        line = [ln for ln in run.split("\n") if "sh1_k5_word(L)" in ln]
        self.assertEqual(len(line), 1, "one call: written once")
        self.assertIn("g_guest_standing", line[0], "for the standing worker only")
        self.assertEqual(v.count("sh1_k5_word("), 2, "its definition and its one call")
        self.assertIn("bcopy(ram + LNX_CMDLINE_GPA, mod + coff, clen); ram[LNX_CMDLINE_GPA + clen] = 0;", v, "the packed line's copy stands as it was: the word is not in the load")
        self.assertEqual(self.region.split("#ifndef PLANT_SH1_K5_NO_WORD")[1].count("L->tsc_hz"), 2, "the rate is the body's own, read from the member (the word and the line); no figure is typed in the part")
        self.assertNotRegex(re.sub(r"\([^)]*\)", "", self.region.split("#ifndef PLANT_SH1_K5_NO_WORD")[1]).replace("2000u", "").replace("1000u", "").replace("10u", ""), r"\b\d{4,}\b", "no typed rate")

    # ── the word's text, driven ──
    HARNESS = r"""
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
struct lnx { uint64_t base, tsc_hz; };
#define LNX_CMDLINE_GPA 0x20000ull
static uint8_t mem[0x21000];
static void *phys_to_virt(uint64_t p) { (void)p; return mem; }
static void serial_puts(const char *s) { fputs(s, stdout); }
static void put_dec64(uint64_t v) { printf("%llu", (unsigned long long)v); }
@REGION@
int main(int argc, char **argv) {
    struct lnx L = { 0x40000000ull, strtoull(argv[1], 0, 10) };
    (void)argc;
    memset(mem, 'Z', sizeof mem);      /* memory the part must not rely on being zero: the line's end is its own zero */
    strcpy((char *)mem + LNX_CMDLINE_GPA, argv[2]);
    sh1_k5_word(&L);
    printf("LINE=%s\n", (char *)mem + LNX_CMDLINE_GPA);
    return 0;
}
"""

    def harness(self, name, region=None):
        if not shutil.which("gcc"):
            self.skipTest("SKIP NO-TOOLS: a host compiler is needed")
        src = os.path.join(self.tmp, name + ".c")
        with open(src, "w") as f:
            f.write(self.HARNESS.replace("@REGION@", region or self.region))
        exe = os.path.join(self.tmp, name)
        r = subprocess.run(["gcc", "-O1", "-Wall", "-Wextra", "-Werror", "-o", exe, src], capture_output=True)
        self.assertEqual(r.returncode, 0, r.stderr.decode()[-1500:])
        return exe

    def drive(self, exe, hz, packed):
        out = subprocess.run([exe, str(hz), packed], capture_output=True, timeout=30).stdout.decode()
        return re.search(r"^LINE=(.*)$", out, re.M).group(1), out

    PACKED = "console=ttyS0,115200 earlyprintk=serial,ttyS0,115200 rdinit=/init panic=-1 awigos_msi=on"

    def test_the_word_is_the_packed_line_then_the_rate_in_khz_and_tsc_reliable_and_the_body_names_it_with_the_rate(self):
        exe = self.harness("good")
        for hz, khz in ((1991807765, "1991807"), (2400000000, "2400000"), (999, "0"), (3000000000, "3000000")):
            line, out = self.drive(exe, hz, self.PACKED)
            self.assertEqual(line, self.PACKED + " tsc_early_khz=%s tsc=reliable" % khz)
            self.assertTrue(line.startswith(self.PACKED), "the packed line is first, untouched")
            self.assertIn('BOX-K5: words added to the worker\'s start line (the body\'s own clock rate): added="tsc_early_khz=%s tsc=reliable" rate-khz=%s\n' % (khz, khz), out)
            self.assertNotIn("Z", line, "the line ends at its own zero: the memory after it was not zero")
        self.assertEqual(out.count("BOX-K5"), 1, "ONE line of the body's own")

    def test_the_whole_line_stays_inside_the_cap_where_it_would_pass_the_words_are_not_written_and_the_line_says_so(self):
        exe = self.harness("cap")
        word = " tsc_early_khz=1991807 tsc=reliable"
        for room, written in ((0, True), (1, False)):
            packed = "x" * (2000 - len(word) + room)
            line, out = self.drive(exe, 1991807765, packed)
            self.assertEqual(line == packed + word, written, "a line of exactly %d bytes is %s" % (len(packed) + len(word), "written" if written else "left"))
            self.assertEqual("BOX-K5: the start line is left as packed" in out, not written)
            self.assertTrue(len(line) <= 2000, "never past the cap")
            if not written:
                self.assertEqual(line, packed)
                self.assertNotIn("added=", out)

    def test_each_plant_of_the_words_own_text_is_red_by_the_same_cases(self):
        def run_all(exe):
            res = []
            for hz, packed in ((1991807765, self.PACKED), (2400000000, self.PACKED), (1991807765, "x" * 1965), (1991807765, "x" * 1966)):
                r = subprocess.run([exe, str(hz), packed], capture_output=True, timeout=30)
                res.append(r.stdout.decode() + " rc=%d" % r.returncode)
            return res
        good = run_all(self.harness("good3"))
        cases = (
            ("the cap not asked", "if (n + m > SH1_K5_CAP) {", "if (0) {"),
            ("the cap one too wide", "n + m > SH1_K5_CAP", "n + m > SH1_K5_CAP + 1u"),
            ("the rate typed", "uint64_t khz = L->tsc_hz / 1000u;", "uint64_t khz = 1991807u;"),
            ("the rate in hertz", "uint64_t khz = L->tsc_hz / 1000u;", "uint64_t khz = L->tsc_hz;"),
            ("the word written at the front", "line[n + k] = w[k];", "line[k] = w[k];"),
            ("the second word left out", 'm = sh1_k5_add(w, m, " tsc=reliable");', "m = m;"),
            ("the line's zero not moved", "for (k = 0; k <= m; k++)", "for (k = 0; k < m; k++)"),
        )
        for name, old, new in cases:
            self.assertEqual(self.region.count(old), 1, name)
            self.assertNotEqual(run_all(self.harness("p%d" % abs(hash(name)), region=self.region.replace(old, new))), good, "not red: " + name + " | " + old)

    # ── the lab word and the object ──
    def objects(self, text, name, defs=()):
        d = os.path.join(self.tmp, name)
        os.makedirs(d, exist_ok=True)
        with open(os.path.join(d, "vmx.c"), "w") as f:
            f.write(text)
        out = os.path.join(self.tmp, name + ".o")
        r = subprocess.run(["gcc"] + _flags() + list(defs) + ["-c", os.path.join(d, "vmx.c"), "-o", out], capture_output=True, timeout=300)
        self.assertEqual(r.returncode, 0, r.stderr.decode()[-1500:])
        self.assertEqual(r.stderr.decode(), "", "no diagnostic")
        with open(out, "rb") as f:
            return f.read(), out

    def test_with_the_lab_word_the_object_is_the_start_commits_byte_for_byte_and_without_it_the_object_gains_text_and_no_datum(self):
        if not shutil.which("gcc"):
            self.skipTest("SKIP NO-TOOLS")
        start = pin_family._git_show(ROOT, K5_START, "src/awigos/body/vmx.c")
        if start is None:
            self.skipTest("SKIP NO-GIT")
        base, base_o = self.objects(start, "kbase")
        masked, _m = self.objects(k5_with_mask(start), "kmask")
        off, _o = self.objects(self.vmx, "koff", [K5_PLANT.split("=")[0], K7_OFF, K8_OFF, K11_OFF])      # AWIG-SH1 K7: the later part's own word is left out too, so the compare of THIS part's property stands
        self.assertEqual(off, masked, "THE PLANT LEAVES THE WORD AND THE BODY'S LINE OUT AND KEEPS THE MASK (:11288 (3)): the object is the start commit's source with the one mask entry added, byte for byte")
        self.assertNotEqual(masked, base, "the mask entry is in the object (a plant that left it out would equal the start's)")
        on, on_o = self.objects(self.vmx, "kon")
        self.assertNotEqual(on, base)
        sz = lambda o: subprocess.run(["size", o], capture_output=True).stdout.decode().split("\n")[1].split()[:3]
        statics = lambda o: sorted(re.findall(r"^[0-9a-f]+ ([0-9a-f]+) ([bBdD]) (\S+)$", subprocess.run(["nm", "-S", o], capture_output=True).stdout.decode(), re.M))
        self.assertEqual(statics(on_o), statics(base_o), "no static datum, the same sizes")
        a, b = sz(on_o), sz(base_o)
        self.assertEqual((a[1], a[2]), (b[1], b[2]), "data and bss as at the start")
        self.assertGreater(int(a[0]), int(b[0]), "the word is text")
        nm = subprocess.run(["nm", on_o], capture_output=True).stdout.decode()
        self.assertRegex(nm, r"(?m) t sh1_k5_word$", "its own function, not folded into box_run")

    def test_the_measures_three_fields_are_in_the_lab_only_object_and_the_plant_keeps_them_for_the_bound(self):
        if not shutil.which("gcc"):
            self.skipTest("SKIP NO-TOOLS")
        meas, _ = self.objects(self.vmx, "kmeas", ["-DP5K_MEASURE"])
        plant, _ = self.objects(self.vmx, "kmplant", ["-DP5K_MEASURE", K5_PLANT])
        self.assertIn(b"ch0-mode=", meas)
        self.assertIn(b"ch0-mode=", plant, "the plant's measure still prints the fields: they give the bound")
        self.assertIn(b"tsc_early_khz=", meas)
        self.assertNotIn(b"tsc_early_khz=", plant, "the plant leaves the word out")
        prod, _ = self.objects(self.vmx, "kprod")
        self.assertNotIn(b"ch0-mode=", prod, "the product holds no measure field")
        self.assertIn(b"tsc_early_khz=", prod)

    # ── the one feature bit not offered (archi :11286, mtr :11288) ──
    def test_the_box_does_not_offer_tsc_adjust_one_bit_in_one_added_entry_for_every_guest_and_the_old_entry_stands(self):
        """leaf 7 EBX bit 1 is cleared by ONE added, marked entry (HOW: the base entry stays as it was; on_cpuid ANDs every matching entry, so the answer is the old clears plus bit 1); no register is named; the plant keeps the entry; the entry is outside every guest test (no g_guest_standing)."""
        v = self.vmx
        table = v[v.index("static const struct box_cmask box_cmasks[] = {"):v.index("#define BOX_NCMASK")]
        entries = re.findall(r"\{ (0x[0-9A-Fa-f]+)u, (0|SUB_ANY), (\d), ([^\n]*?), \"([^\"]*)\" \},([^\n]*)", table)
        e7 = [e for e in entries if int(e[0], 16) == 7 and e[1] == "0" and e[2] == "1"]
        self.assertEqual(len(e7), 2, "the old leaf 7 EBX entry and the added one")
        clear = 0
        for _l, _s, _r, c, _w, _m in e7:
            clear |= sum(1 << int(b) for b in re.findall(r"1u << (\d+)", c))
        self.assertEqual(clear, (1 << 10) | (1 << 2) | (1 << 1), "bits 10 and 2 as before, and bit 1 (TSC_ADJUST)")
        old, new = e7
        self.assertEqual(old[3], "(1u << 10) | (1u << 2)", "the old entry is as it was")
        self.assertEqual((new[3], "TSC_ADJUST" in new[4], new[5].strip()), ("(1u << 1)", True, "/* sh1_k5 */"), "the added entry clears bit 1, names the feature in its text, carries the mark")
        self.assertIn(K5_MASK_NEW, v)
        self.assertEqual(v.count(K5_MASK_OLD), 1)
        self.assertIn("if (box_cmasks[i].leaf == leaf && (box_cmasks[i].sub == SUB_ANY || box_cmasks[i].sub == sub)) { v[box_cmasks[i].reg] &= ~box_cmasks[i].clear; }", v, "every matching entry is applied")
        msrs = v[v.index("static const struct box_msr"):v.index("};", v.index("static const struct box_msr"))] if "static const struct box_msr" in v else ""
        self.assertNotRegex(msrs, r"0x0*3[Bb]u", "no register 0x3b is named in the box's MSR table")
        self.assertNotRegex(re.sub(r"[^\n]*sh1_k7[^\n]*\n", "", table), r"#if|g_guest_standing", "for every guest, in no plant of this part and no guard (AWIG-SH1 K7: the later part's own marked lines are cut, as the family's cut does)")
        # the mask drives the answer: a driven harness over the table's own entries and a host EBX with every bit set
        if shutil.which("gcc"):
            src = os.path.join(self.tmp, "mask.c")
            with open(src, "w") as f:
                f.write("#include <stdint.h>\n#include <stdio.h>\n#define SUB_ANY 0xFFFFFFFFu\nstruct box_cmask { uint32_t leaf, sub; uint8_t reg; uint32_t clear; const char *what; };\n" + table + "#define BOX_NCMASK (sizeof(box_cmasks) / sizeof(box_cmasks[0]))\nint main(void) { uint32_t v[4] = { 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu }; for (unsigned i = 0; i < BOX_NCMASK; i++) { if (box_cmasks[i].leaf == 7u && (box_cmasks[i].sub == SUB_ANY || box_cmasks[i].sub == 0u)) { v[box_cmasks[i].reg] &= ~box_cmasks[i].clear; } } printf(\"%08x\\n\", v[1]); return 0; }\n")
            exe = os.path.join(self.tmp, "mask")
            r = subprocess.run(["gcc", "-Wall", "-Wextra", "-Werror", "-o", exe, src], capture_output=True)
            self.assertEqual(r.returncode, 0, r.stderr.decode()[-800:])
            self.assertEqual(subprocess.run([exe], capture_output=True).stdout.decode().strip(), "%08x" % (0xFFFFFFFF & ~((1 << 10) | (1 << 2) | (1 << 1))), "EBX of leaf 7 with every host bit set loses bits 10, 2 and 1 and no other")

    # ── the idle end rule, as it stands (design (2b)) ──
    def test_the_idle_end_rule_is_not_changed_and_is_skipped_where_the_message_road_may_wake_the_worker(self):
        v = self.vmx
        idle = v[v.index("static int lnx_idle("):] if "static int lnx_idle(" in v else v[v.index("lnx_idle("):]
        i = idle.index("if (P3M4B_IDLE_MAY_WAKE) { goto p3m4b_may_wake; }")
        j = idle.index("if ((ch0_next(L, now) == 0 || (L->pic[0].imr & 1u)) && !L->dv.wired) {")
        self.assertLess(i, j, "the skip comes before the rule")
        self.assertIn('L->stopmsg = "HLT with interrupts on and nothing that can wake the guest";', idle[j:j + 400])
        self.assertNotRegex(idle[:idle.index("p3m4b_may_wake: ;")], r"sh1_k5", "the part touches no line of the idle wait")

    # ── the measure's line and its table ──
    def test_the_timed_line_with_the_group_and_the_kept_lines_without_it_both_parse(self):
        base = "P5K-MEASURE-T wall-tsc=5000 forms=42" + "".join(" %s=%d" % (f, i + 1) for i, f in enumerate(K3_COUNT_FIELDS))
        new = base + " nraise=7 nirq=5 ch0-mode=4 rip=0x00000000000000ab rflags=0x0000000000000202\n"
        old = base + " rip=0x00000000000000ab rflags=0x0000000000000202\n"
        r1, r0 = tick_rows(new), tick_rows(old)
        self.assertEqual((r1[0]["nraise"], r1[0]["nirq"], r1[0]["ch0-mode"], r1[0]["rip"], r1[0]["rflags"]), (7, 5, 4, 0xAB, 0x202))
        self.assertEqual((r0[0]["nraise"], r0[0]["nirq"], r0[0]["ch0-mode"], r0[0]["rip"]), (None, None, None, 0xAB), "an earlier kept serial still reads, the group None")
        self.assertEqual(r1[0]["wall-tsc"], r0[0]["wall-tsc"])
        self.assertEqual(tick_rows(new.replace("nirq=5", "nirq=x")), [], "a half group does not parse")

    @staticmethod
    def fake(clk="tsc", words=True, khz=1991807, box=True, box_khz=None, modes=(4, 4, 4, 4), nirqs=(0, 3, 6, 9), klines=(5, 5, 5, 5), refined=False, hz=1991807765, cmd_khz=None):
        out = ["GCON: [    0.000000] Kernel command line: console=ttyS0,115200 awigos_msi=on" + ((" tsc_early_khz=%d tsc=reliable" % (cmd_khz if cmd_khz is not None else khz)) if words else ""),
               "BOX-TSC: measured khz=%d over host ticks=200 tsc=1 (the host PIT tick is the reference, no rate is stated)" % khz]
        if box:
            out.append('BOX-K5: words added to the worker\'s start line (the body\'s own clock rate): added="tsc_early_khz=%d tsc=reliable" rate-khz=%d' % (khz, box_khz if box_khz is not None else khz))
        out.append("GCON: [    1.787000] clocksource: Switched to clocksource %s" % ("refined-jiffies" if refined else clk))
        out.append("P5K-MEASURE tsc-hz=%d" % hz)
        n = 0
        for i, (m, q, kl) in enumerate(zip(modes, nirqs, klines)):
            while n < kl:
                n += 1
                out.append("K %d" % n)
            out.append("P5K-MEASURE-T wall-tsc=%d forms=%d" % ((i + 1) * 5 * hz, 10) + "".join(" %s=0" % f for f in K3_COUNT_FIELDS) + " nraise=%d nirq=%d ch0-mode=%d rip=0x%016x rflags=0x%016x" % (q, q, m, 0x1000, 0x202))
        return "\n".join(out) + "\n"

    def test_window_a_reads_green_and_each_clause_reds_where_it_fails(self):
        plant = self.fake(refined=True, words=False, box=False, modes=(2, 2, 2, 2), nirqs=(0, 5000, 10000, 15000), klines=(5, 5, 5, 5))
        self.assertEqual(k5_plant_problems(plant), [])
        bound = k5_rate(plant)[0]
        self.assertAlmostEqual(bound, 1000.0, places=3, msg="15000 deliveries over 15 s of waiting")
        good = self.fake()
        self.assertEqual(k5_problems(good, bound), [])
        self.assertAlmostEqual(k5_rate(good)[0], 3 / 5.0, places=6)
        cases = (
            ("the TSC clocksource not taken", self.fake(clk="hpet"), "no line 'Switched to clocksource tsc'"),
            ("a tsc-early line alone is not the clock", self.fake(clk="tsc-early"), "no line 'Switched to clocksource tsc'"),
            ("the refined-jiffies line stands", self.fake() + "GCON: clocksource: Switched to clocksource refined-jiffies\n", "refined-jiffies"),
            ("the words not on the worker's line", self.fake(words=False), "Kernel command line"),
            ("the worker's rate is not the body's", self.fake(cmd_khz=1991806), "Kernel command line"),
            ("the body's line absent", self.fake(box=False), "no BOX-K5 line"),
            ("the body's line names another rate", self.fake(box_khz=5), "BOX-K5 words"),
            ("channel 0 periodic in a waiting span", self.fake(modes=(4, 2, 4, 4)), "channel 0 is not in mode 0 or 4"),
            ("channel 0 in mode 3", self.fake(modes=(3, 3, 3, 3)), "channel 0 is not in mode 0 or 4"),
            ("the deliveries at the bound", self.fake(nirqs=(0, 5000, 10000, 15000)), "not under the bound"),
            ("no waiting span: a key in every span", self.fake(klines=(1, 2, 3, 4)), "no waiting span"),
            ("no K5 fields", self.fake().replace(" nraise=", " x=").replace(" nirq=", " y="), "no waiting span"),
        )
        for name, serial, word in cases:
            probs = k5_problems(serial, bound)
            self.assertTrue(any(word in p for p in probs), "%s: %r" % (name, probs))
        self.assertTrue(any("no bound" in p for p in k5_problems(good, None)))

    def test_the_plant_reads_red_where_it_is_not_the_plant_and_the_table_names_both_rates_and_the_tenth(self):
        p = lambda **k: k5_plant_problems(self.fake(**dict(dict(refined=True, words=False, box=False), **k)))
        self.assertEqual(p(), [])
        self.assertTrue(p(refined=False), "the plant that takes the TSC clock is not the plant")
        self.assertTrue(p(words=True), "the plant's worker line holds the word")
        self.assertTrue(p(box=True), "the plant's serial holds the body's line")
        self.assertTrue(p(klines=(1, 2, 3, 4)), "no waiting span, no bound")
        plant = self.fake(refined=True, words=False, box=False, nirqs=(0, 500, 1000, 1500))      # 100 a second
        t = k5_table(self.fake(nirqs=(0, 20, 40, 60)), plant, "a")      # 4 a second: under a tenth
        self.assertIn("THE BOUND (the plant window's own rate): 100.00 a second", t)
        self.assertIn("THE RATE of this window in its waiting spans: 4.00", t)
        self.assertIn("VERDICT: GREEN", t)
        self.assertNotIn("ABOVE A TENTH", t)
        t2 = k5_table(self.fake(nirqs=(0, 100, 200, 300)), plant, "a")      # 20 a second: above a tenth, under the bound
        self.assertIn("ABOVE A TENTH", t2)
        self.assertIn("VERDICT: GREEN", t2)
        self.assertIn("VERDICT: RED", k5_table(self.fake(nirqs=(0, 500, 1000, 1500)), plant, "a"))
        self.assertIn("PLANT'S READING: the old clock stands", k5_table(plant, None, "plant"))

    def test_the_two_windows_are_guest_classes_in_their_own_names_and_the_bound_is_read_from_the_plants_serial_never_typed(self):
        self.assertEqual(K5_PLANT, "-DPLANT_SH1_K5_NO_WORD")
        self.assertNotIn("P5K_MEASURE", K5_PLANT)
        src = _read(os.path.abspath(__file__))
        self.assertIn('@guest_window("k5plant")', src)
        self.assertIn('@guest_window("k5a")', src)
        from unittest import mock
        with mock.patch.dict(os.environ, {"AWIGOS_P5K_EVID": os.path.join(self.tmp, "nowhere")}):
            with self.assertRaises(AssertionError) as cm:
                _k5_window("a")
        self.assertIn("run the 'k5plant' window first", str(cm.exception))



# ═══ THE STANDING WORKER GOES ON PAST A REGISTER THE BOX DOES NOT NAME (AWIG-SH1 K7; planning/exec/AWIG-SH1-K7-THE-STANDING-WORKER-GOES-ON-PAST-A-REGISTER-THE-BOX-DOES-NOT-NAME-V3.md): THE FAULT, THE TABLE, THE END LINES AND THE LAB WORDS ═══
# THE CLAIM: for the standing worker a register the box does not name is answered as a processor answers one it does not have (a general-protection fault to the guest, no value, no effect, the RIP not stepped), rowed as REFUSED at its
# first refusal in each direction while the rows leave the box's own their room, counted in one table of serve.c, named at the box's end, and the worker goes on; every guest that is not standing keeps the end rule.
K7_MARK = "sh1_k7"
K7_START = "225322a35"       # the commit the part's compares start from: vmx.c and serve.c at it are the text the part started from (every line of the part is cut by its own mark and the rest is that text)
K7_OFF = "-DPLANT_SH1_K7_OFF"                      # the one lab word that leaves every line of the part out (the object is then the start commit's)
K7_OFFER = "-DPLANT_SH1_K7_OFFER_TSC_ADJUST"       # the lab word that leaves out the one mask entry that hides TSC_ADJUST, so that the worker reads the register the box does not name
K7_TRAPNR = "/usr/src/linux-hwe-7.0-headers-7.0.0-42/arch/x86/include/asm/trapnr.h"
K7_TERM_TABLE = 32                                   # archi's term (2), board :11293, and mtr's marked line :11297: the table names at least this many registers
K7_VMXH = "/usr/src/linux-hwe-7.0-headers-7.0.0-42/arch/x86/include/asm/vmx.h"


def k7_region(text, mark=K7_MARK):
    i = text.index("/* %s BEGIN" % mark)
    return text[i:text.index("/* %s END */" % mark, i) + len("/* %s END */" % mark)]


def k7_define(text, name):
    m = re.search(r"^#define %s\s+(\S+?)u?\b" % name, text, re.M)
    return int(m.group(1), 0) if m else None


def k7_header_info():
    """the entry's field for a general-protection fault, TAKEN FROM THE HOST'S HEADERS (never typed): the vector, the hardware-exception type at bits 10:8, the error-code bit and the valid bit. None where a header is absent."""
    if not (os.path.exists(K7_TRAPNR) and os.path.exists(K7_VMXH)):
        return None
    tn, vh = _read(K7_TRAPNR), _read(K7_VMXH)
    g = lambda t, n: int(re.search(r"^#define %s\s+(0x[0-9a-fA-F]+|\d+)" % n, t, re.M).group(1), 0)
    return dict(vector=g(tn, "X86_TRAP_GP"), type=g(tn, "EVENT_TYPE_HWEXC"), errcode=g(vh, "INTR_INFO_DELIVER_CODE_MASK"), valid=g(vh, "INTR_INFO_VALID_MASK"), type_mask=g(vh, "INTR_INFO_INTR_TYPE_MASK"))


K7_TAG = "k7a"
K7_NORMAL_STOP = "the program ended"      # the reason the box prints at the end of a run whose program ended (read from the kept window a2's serial; every other reason is the box's own stop)
K7_REG = 0x3B       # the register the lab word makes the worker read: the one K5's stopped window showed (IA32_TSC_ADJUST); the part names it nowhere, the window reads it from the serial


def k7_rows(serial, reg=K7_REG):
    """the full BOX-ROW lines of a refused read or write of the register: (reason, direction)."""
    return [(int(m[0], 16), m[1]) for m in re.findall(r"^BOX-ROW: seq=0x[0-9a-f]{8} reason=0x([0-9a-f]{8}) addr=0x%016x dir=(IN|OUT) size=8 value=0x[0-9a-f]{16} verdict=REFUSED " % reg, serial or "", re.M)]


def k7_counts(serial):
    """the end lines of the part: {register: (reads, writes)} and the 'more' pair or None."""
    regs = {int(m[0], 16): (int(m[1]), int(m[2])) for m in re.findall(r"^BOX-MSR-REFUSED: msr=0x([0-9a-f]+) reads=(\d+) writes=(\d+)$", serial or "", re.M)}
    more = re.findall(r"^BOX-MSR-REFUSED: more reads=(\d+) writes=(\d+)$", serial or "", re.M)
    return regs, (tuple(int(x) for x in more[0]) if more else None)


def k7_problems(serial, ended="marker"):
    """window's verdict (archi :11291 (e), :11289 (5)): the worker goes on past the register the box does not name. No 'BOX: guest stopped'; the full row of the register REFUSED; its end line with a count of reads above zero; the program's
    ready form handed (BOX-KEYS ready); the boot ended by its own marker. A register's counts alone are no red (the table is kept and comes to archi)."""
    probs = []
    if stop_of(serial) not in (None, K7_NORMAL_STOP):      # the box prints 'BOX: guest stopped (<reason>)' at EVERY end; the normal reason is the program's end, any other is the box ending the worker (for example 'an MSR the box does not name')
        probs.append("the box stopped the guest: %r" % stop_of(serial))
    if not k7_rows(serial):
        probs.append("no full row of register 0x%x REFUSED" % K7_REG)
    regs, _more = k7_counts(serial)
    if K7_REG not in regs:
        probs.append("no line 'BOX-MSR-REFUSED: msr=0x%x' in the serial" % K7_REG)
    elif regs[K7_REG][0] + regs[K7_REG][1] == 0:
        probs.append("the end line of register 0x%x counts no refusal" % K7_REG)
    if ends_of(serial) is None:
        probs.append("the program's own last line (P5K-PROGRAM-K events=...) is absent: it did not run to its end after the ready form")
    k = keys_of(serial)
    if k is None or k[2] != 1:
        probs.append("the program's ready form was not handed (BOX-KEYS ready=%s)" % (k[2] if k else "absent"))
    if ended != "marker":
        probs.append("the boot ended by %s, not by its own marker" % ended)
    return probs


def k7_table(serial, ended="marker"):
    """the window's table: the refused registers with their counts and the verdict. Nothing is typed: every figure is read from the serial."""
    regs, more = k7_counts(serial)
    out = ["TABLE K7, THE STANDING WORKER GOES ON: the registers the box did not name, as the box counted them", "%12s %8s %8s %10s" % ("register", "reads", "writes", "full row")]
    for r in sorted(regs):
        out.append("%12s %8d %8d %10s" % ("0x%x" % r, regs[r][0], regs[r][1], "yes" if k7_rows(serial, r) else "no"))
    out.append("beyond the table ('more'): %s" % ("reads %d writes %d" % more if more else "none"))
    probs = k7_problems(serial, ended)
    out.append("A REGISTER OTHER THAN 0x%x IN THE TABLE COMES TO archi AT THE CLOSE (:11291 (e))" % K7_REG if any(r != K7_REG for r in regs) else "no register other than 0x%x in the table" % K7_REG)
    out.append("VERDICT: %s" % ("GREEN" if not probs else "RED: " + " | ".join(probs)))
    return "\n".join(out) + "\n"


def _k7_window():
    """the lab window of the part (mtr :11289 (5), archi :11291 (f)): the lab-only build with the one mask entry left out (PLANT_SH1_K7_OFFER_TSC_ADJUST) and NO key sent (the control class ProgramK0: the program reads until the road's ready form and ends, so the box ENDS and prints its end block: the rows, the classes and the BOX-MSR-REFUSED lines print only then). The worker reads the register, takes the fault and goes on. The serial and the table are kept under AWIGOS_P5K_EVID."""
    keys = []
    fault = NOLINE + " -DP5K_MEASURE " + K7_OFFER
    b = boot(K7_TAG, "ProgramK0", keys, fault=fault)
    table = k7_table(b["serial"], b["ended"])
    evid = os.environ.get("AWIGOS_P5K_EVID")
    if evid:
        os.makedirs(evid, exist_ok=True)
        with open(os.path.join(evid, "table-%s.txt" % K7_TAG), "w") as f:
            f.write(table)
        with open(os.path.join(evid, "serial-%s.txt" % K7_TAG), "w") as f:
            f.write("# boot %s: ended=%s elapsed=%.1f s -m %d class ProgramK0 keys %d first %s standing True fault %s\n" % (K7_TAG, b["ended"], b["elapsed"], MEM_MIB, len(keys), FIRST_WAIT_S, fault))
            f.write(b["serial"])
    sys.stderr.write(table)
    return k7_problems(b["serial"], b["ended"]), table, b


@guest_window("k7a")
class TestTheStandingWorkerGoesOnPastARegisterInTheGuest(unittest.TestCase):
    """AWIG-SH1 K7, THE LAB WINDOW: the lab-only build with the lab word PLANT_SH1_K7_OFFER_TSC_ADJUST and no key sent (the control class, so the box ends and prints its end block): the worker reads register 0x3B, takes the fault and its program reaches its ready line; the serial holds the full row of 0x3B REFUSED and the line 'BOX-MSR-REFUSED: msr=0x3b' with its counts, and no 'BOX: guest stopped'; the boot ends by its own marker. The table comes to archi at the close; a register's counts are no red."""

    def test_the_worker_takes_the_fault_for_the_register_the_box_does_not_name_and_goes_on(self):
        probs, table, _b = _k7_window()
        self.assertEqual(probs, [], table)



class TestTheStandingWorkerGoesOnPastAnUnnamedRegisterOnTheHost(unittest.TestCase):
    """AWIG-SH1 K7 on the host: the part's mark and cut in vmx.c and serve.c; its places; the four defines against the host's headers; the fault, the rows, the table and the end lines DRIVEN in a harness over the source's own text, each plant shown red; the objects and the lab words."""

    @classmethod
    def setUpClass(cls):
        cls.vmx = _read(VMX_C)
        cls.serve = _read(SERVE_C)
        cls.tmp = tempfile.mkdtemp(prefix="k7-")
        cls.vregion = k7_region(cls.vmx)
        cls.sregion = k7_region(cls.serve)

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp, ignore_errors=True)

    # ── the mark and the cut ──
    def test_the_family_names_the_mark_last_and_the_part_adds_lines_only_outside_its_mark_no_base_line_removed(self):
        self.assertEqual(pin_family.FAMILY[pin_family.FAMILY.index(K7_MARK)], K7_MARK)      # AWIG-SH1 K8: a later part appends its mark after this one, so the mark is found by its own index, never as the last
        self.assertEqual(pin_family.FAMILY[pin_family.FAMILY.index(K5_MARK) + 1], K7_MARK, "the mark follows the earlier parts' marks in landing order")
        for rel in ("vmx.c", "serve.c"):
            r = "src/awigos/body/" + rel
            cur = _read(os.path.join(ROOT, r))
            start = pin_family._git_show(ROOT, K7_START, r)
            if start is None:
                self.skipTest("SKIP NO-GIT")
            want = pin_family.beside(start, K7_MARK)
            self.assertEqual(pin_family.beside(cur, K7_MARK), want, r)
            self.assertNotEqual(pin_family.beside(cur.replace("\n", "\n/* a line with no mark */\n", 1), K7_MARK), want)
            self.assertNotEqual(pin_family.beside(cur.replace("\n", "\n/* a line under a foreign mark sh1_k7z */\n", 1), K7_MARK), want)
            diff = subprocess.run(["git", "-C", ROOT, "diff", "-U0", K7_START, "--", r], capture_output=True, timeout=60)
            removed = [ln for ln in diff.stdout.decode().split("\n") if ln.startswith("-") and not ln.startswith("---")]
            self.assertEqual(removed, [], r + ": the part adds lines only")
        stray = self.vmx.replace("        if (g_guest_standing) { return sh1_k7_fault(L, m, wr, v); }   /* sh1_k7 */\n", "        if (g_guest_standing) { return sh1_k7_fault(L, m, wr, v); }\n", 1)
        self.assertNotEqual(stray, self.vmx)
        self.assertNotEqual(pin_family.beside(stray, K7_MARK), pin_family.beside(pin_family._git_show(ROOT, K7_START, "src/awigos/body/vmx.c") or "", K7_MARK), "a line of the part without its mark is compared")

    def test_one_region_in_each_of_two_files_the_marked_lines_of_vmx_c_are_the_three_sites_and_no_other_file_carries_the_mark(self):
        for text in (self.vmx, self.serve):
            self.assertEqual(text.count("/* sh1_k7 BEGIN"), 1)
            self.assertEqual(text.count("/* sh1_k7 END */\n\n"), 1, "a region ends with its mark and one blank line")
        marked = [ln for ln in pin_family.region_re(K7_MARK).sub("", self.vmx).split("\n") if re.search(r"sh1_k7\b", ln)]
        self.assertEqual(len(marked), 3 + 3 + 2, "the refusal's three lines (#ifndef, the guarded call, #endif), the end print's three, and the mask entry's two wrapper lines")
        self.assertEqual(len([ln for ln in marked if re.match(r"#ifndef PLANT_SH1_K7_OFF\b", ln)]), 2)
        self.assertEqual(len([ln for ln in marked if ln.startswith("#ifndef PLANT_SH1_K7_OFFER_TSC_ADJUST")]), 1)
        self.assertEqual(len([ln for ln in marked if ln.startswith("#endif")]), 3)
        self.assertEqual(len([ln for ln in marked if "g_guest_standing" in ln and "sh1_k7_fault(" in ln]), 1)
        self.assertEqual(len([ln for ln in marked if ln.lstrip().startswith("sh1_k7_print();")]), 1)
        self.assertEqual([ln for ln in pin_family.region_re(K7_MARK).sub("", self.serve).split("\n") if re.search(r"sh1_k7\b", ln)], [], "serve.c holds the part's lines in its one region alone")
        for rel in sorted(os.listdir(BODY)):
            if rel not in ("vmx.c", "serve.c") and rel.endswith((".c", ".h", ".sh", ".S")):
                self.assertNotRegex(_read(os.path.join(BODY, rel)), r"sh1_k7\b", rel)
        self.assertNotIn("SH1_K7", _read(os.path.join(BODY, "build.sh")), "no switch of the build holds the part off: the product has it")

    def test_the_places_the_refusal_before_the_end_rule_in_on_msr_the_end_lines_before_box_end_and_the_table_is_named_in_every_build(self):
        on = self.on_msr_text(self.vmx)
        i, j = on.index("if (g_guest_standing) { return sh1_k7_fault(L, m, wr, v); }"), on.index('L->stopmsg = "an MSR the box does not name";')
        self.assertLess(on.index("if (how == H_NONE) {"), i)
        self.assertLess(i, on.index("row_add(wr ? R_WRMSR : R_RDMSR, m, wr ? 0u : 1u, 8u, v, V_REFUSED);"), "the standing guard comes before the end rule's row")
        self.assertLess(i, j, "the standing guard comes before the end rule's text")
        self.assertEqual(on.count("lnx_skip();"), 1, "the one step of the RIP is the served path's: the refusal path steps nothing")
        self.assertLess(on.index("lnx_skip();"), on.index("lnx_note(CL_MSR"))
        self.assertGreater(on.index("lnx_skip();"), i)
        v = self.vmx
        end = v.index('serial_puts("BOX-END: exits="); put_dec64(L->nexit);')
        self.assertLess(v.rindex("lnx_class_print(L);", 0, end), v.rindex("sh1_k7_print();", 0, end), "the table is named after the classes")
        self.assertLess(v.rindex("sh1_k7_print();", 0, end), end, "and before BOX-END")
        self.assertEqual(v.count("sh1_k7_print();"), 1)
        self.assertNotRegex(self.vmx[v.rindex("sh1_k7_print();", 0, end) - 140:v.rindex("sh1_k7_print();", 0, end)], r"#if(?!ndef PLANT_SH1_K7_OFF)", "no build switch but the part's own holds the print: the table is named in the product build")

    def test_the_part_adds_no_static_datum_to_vmx_c_no_member_to_struct_lnx_and_holds_its_table_in_serve_c_alone(self):
        self.assertEqual(re.findall(r"^static [^\n(]*;", self.vregion, re.M), [], "no file-scope datum in vmx.c")
        body = lambda t: t[t.index("struct lnx {"):t.index("\n};\n", t.index("struct lnx {"))]
        start = pin_family._git_show(ROOT, K7_START, "src/awigos/body/vmx.c")
        if start is None:
            self.skipTest("SKIP NO-GIT")
        self.assertEqual(body(self.vmx), body(start), "struct lnx gains no member")
        self.assertRegex(self.sregion, r"static struct sh1_k7_reg g_sh1_k7\[SH1_K7_TAB\];")
        self.assertNotIn("box.refused", re.sub(r"/\*.*?\*/", "", self.vregion, flags=re.S), "a repeat or a refusal adds to the table, never to box.refused")
        self.assertEqual(len(re.findall(r"row_add\(", self.vregion)), 1, "one row_add: the first refusal of a register in a direction")

    # ── the four defines and their sources ──
    def test_the_four_defines_equal_the_hosts_headers_and_name_their_sources(self):
        info = k7_header_info()
        if info is None:
            self.skipTest("SKIP NO-HEADERS: the host's kernel headers are not installed")
        r = self.vregion
        self.assertEqual((k7_define(r, "SH1_K7_VECTOR"), k7_define(r, "SH1_K7_TYPE"), k7_define(r, "SH1_K7_ERRCODE"), k7_define(r, "SH1_K7_VALID")),
                         (info["vector"], info["type"], info["errcode"], info["valid"]))
        self.assertEqual(info["type_mask"], 7 << 8, "the type stands at bits 10:8: the source shifts the type by 8")
        self.assertIn("(SH1_K7_TYPE << 8)", r)
        for src in ("trapnr.h:32", "trapnr.h:11", "asm/vmx.h:401", "asm/vmx.h:403"):
            self.assertIn(src, r, "a define names its source line")
        self.assertEqual(len(re.findall(r"^#define SH1_K7_", r, re.M)), 5, "the four figures of the field and the one room")

    def test_the_room_is_one_define_with_its_source_and_the_table_is_at_least_the_terms_length(self):
        self.assertEqual(len(re.findall(r"^#define SH1_K7_ROOM\s", self.vregion, re.M)), 1)
        self.assertIn("serial-boot.txt", self.vregion)
        self.assertIn("< BOX_MAX_ROWS", self.vregion)
        boot = os.path.join(ROOT, "planning", "evidence")
        kept = [os.path.join(boot, d, "serial-boot.txt") for d in sorted(os.listdir(boot)) if d.startswith("AWIG-SW6-T3-") and d.endswith("-V3") and os.path.exists(os.path.join(boot, d, "serial-boot.txt"))]
        if kept:
            rows = len(re.findall(r"^BOX-ROW:", _read(kept[0]), re.M))
            self.assertEqual(k7_define(self.vregion, "SH1_K7_ROOM"), rows, "M is the most rows a kept standing boot holds of the box's own: read from the kept serial")
        self.assertGreaterEqual(k7_define(self.sregion, "SH1_K7_TAB"), K7_TERM_TABLE, "the table names at least the registers of archi's term (board :11293 (2))")

    # ── the fault, the rows, the table and the end lines: DRIVEN ──
    HARNESS = r"""
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#define BOX_MAX_ROWS 64u
#define V_REFUSED 2u
#define V_SERVED 0u
#define R_RDMSR 31u
#define R_WRMSR 32u
#define CL_MSR 1u
#define F_ENTRY_INTR 0x4016u
#define F_ENTRY_ERRCODE 0x4018u
#define F_GUEST_EFER 1u
#define F_GUEST_FS_BASE 2u
#define F_GUEST_GS_BASE 3u
#define F_GUEST_SYSCS 4u
#define F_GUEST_SYSESP 5u
#define F_GUEST_SYSEIP 6u
#define H_NONE 0u
#define H_VMCS 1u
#define H_HOST 2u
#define H_ZERO 3u
#define H_SHADOW 4u
struct lnx { const char *stopmsg; int injected; };
struct vmx_gprs { uint64_t r[16]; };
static struct { uint32_t nrows, served, refused; struct vmx_gprs g; } box;
int g_guest_standing;
struct box_msr { uint32_t msr; uint8_t rd, wr; };
static const struct box_msr box_msrs[] = { { 0x17u, H_ZERO, H_NONE }, { 0x1A0u, H_HOST, H_NONE }, { 0x176u, H_NONE, H_VMCS } };
#define BOX_NMSR (sizeof(box_msrs) / sizeof(box_msrs[0]))
static int g_skips;
static void row_add(uint32_t reason, uint64_t addr, uint32_t dir, uint32_t size, uint64_t value, uint32_t verdict) {
    if (box.nrows >= BOX_MAX_ROWS) { return; }
    printf("ROW reason=%u addr=0x%llx dir=%u size=%u value=0x%llx verdict=%u\n", reason, (unsigned long long)addr, dir, size, (unsigned long long)value, verdict);
    box.nrows++;
    if (verdict == V_REFUSED) { box.refused++; }
}
static int vx_vmwrite(uint32_t f, uint64_t v) { printf("VMWRITE 0x%x 0x%llx\n", f, (unsigned long long)v); return 0; }
static uint64_t vx_vmread(uint32_t f) { (void)f; return 0; }
static uint64_t vx_rdmsr(uint32_t m) { (void)m; return 0x1234; }
static void vx_wrmsr(uint32_t m, uint64_t v) { (void)m; (void)v; }
static void lnx_skip(void) { g_skips++; printf("SKIP\n"); }
static void lnx_note(uint32_t c, uint32_t d, uint32_t r, uint64_t a, uint32_t s, uint64_t v, uint32_t vd) { (void)c; (void)d; (void)r; (void)s; (void)v; (void)vd; printf("NOTE served msr=0x%llx\n", (unsigned long long)a); }
static uint64_t p3m4c_read(uint64_t h) { return h; }
static int p3m4c_write(struct lnx *L, uint64_t v) { (void)L; (void)v; return 0; }
void serial_puts(const char *s) { fputs(s, stdout); }
static void sh1_p5t_put_dec(uint32_t v) { printf("%u", v); }
@SREGION@
@VREGION@
@ONMSR@
int main(int argc, char **argv) {
    struct lnx L = { 0, 0 };
    (void)argc;
    for (char **a = argv + 1; *a; a++) {
        char op = (*a)[0];
        unsigned long long m = strtoull(*a + 2, 0, 0);
        if (op == 'S') { g_guest_standing = (int)m; }
        else if (op == 'N') { box.nrows = (uint32_t)m; }
        else if (op == 'R' || op == 'W') {
            char *c = strchr(*a + 2, ',');
            unsigned long long val = c ? strtoull(c + 1, 0, 0) : 0;
            int before = g_skips;
            L.injected = 0; L.stopmsg = 0;
            box.g.r[1] = m; box.g.r[0] = (uint32_t)val; box.g.r[2] = (uint32_t)(val >> 32);
            int rc = on_msr(&L, op == 'W');
            printf("EXIT %c 0x%llx rc=%d injected=%d stepped=%d stopped=%d nrows=%u refused=%u\n", op, m, rc, L.injected, g_skips - before, L.stopmsg != 0, box.nrows, box.refused);
            if (L.stopmsg) { printf("STOPMSG %s\n", L.stopmsg); }
        }
        else if (op == 'P') { sh1_k7_print(); }
    }
    return 0;
}
"""

    @staticmethod
    def on_msr_text(vmx):
        i = vmx.index("static int on_msr(struct lnx *L, int wr) {")
        return vmx[i:vmx.index("\n}\n", i) + 3]

    def harness(self, name, vregion=None, sregion=None, onmsr=None, defs=()):
        if not shutil.which("gcc"):
            self.skipTest("SKIP NO-TOOLS: a host compiler is needed")
        text = (self.HARNESS.replace("@SREGION@", sregion or self.sregion).replace("@VREGION@", vregion or self.vregion).replace("@ONMSR@", onmsr or self.on_msr_text(self.vmx)))
        src = os.path.join(self.tmp, name + ".c")
        with open(src, "w") as f:
            f.write(text)
        exe = os.path.join(self.tmp, name)
        r = subprocess.run(["gcc", "-O1", "-Wall", "-Wextra", "-Werror"] + list(defs) + ["-o", exe, src], capture_output=True)
        self.assertEqual(r.returncode, 0, r.stderr.decode()[-1800:])
        return exe

    def drive(self, exe, *ops):
        return subprocess.run([exe] + list(ops), capture_output=True, timeout=30).stdout.decode()

    def exits(self, out):
        return [dict(kv.split("=", 1) for kv in ln.split()[3:]) | {"op": ln.split()[1], "msr": ln.split()[2]} for ln in out.split("\n") if ln.startswith("EXIT ")]

    def test_a_standing_guest_reads_an_unnamed_register_and_gets_the_fault_with_no_value_no_step_and_the_flag_set(self):
        out = self.drive(self.harness("good"), "S=1", "R=0x3b")
        info = k7_header_info()
        e = self.exits(out)[0]
        self.assertEqual((e["rc"], e["injected"], e["stepped"], e["stopped"]), ("0", "1", "0", "0"), "the worker goes on: not ended, the flag set as lnx_inject sets it, the RIP not stepped")
        self.assertNotIn("NOTE served", out, "nothing unnamed is served")
        self.assertNotIn("SKIP", out)
        self.assertIn("VMWRITE 0x4018 0x0\n", out, "the error code is 0")
        if info is not None:
            word = info["vector"] | (info["type"] << 8) | info["errcode"] | info["valid"]
            self.assertIn("VMWRITE 0x4016 0x%x\n" % word, out, "the entry's field: the vector, the hardware-exception type, the error-code bit and the valid bit, from the headers")
        self.assertEqual(len(re.findall(r"^VMWRITE", out, re.M)), 2, "the field and the error code: nothing else is written")
        self.assertEqual(len(re.findall(r"^ROW reason=31 addr=0x3b dir=1 size=8 value=0x0 verdict=2$", out, re.M)), 1, "ONE full row REFUSED, as the end rule made it")

    def test_a_write_of_an_unnamed_register_takes_effect_nowhere_and_a_named_register_is_served_as_before(self):
        out = self.drive(self.harness("good2"), "S=1", "W=0x3b,0x55", "R=0x17", "W=0x17,1", "R=0x1a0")
        ex = self.exits(out)
        self.assertEqual([(x["op"], x["msr"], x["rc"], x["injected"], x["stepped"]) for x in ex],
                         [("W", "0x3b", "0", "1", "0"), ("R", "0x17", "0", "0", "1"), ("W", "0x17", "0", "1", "0"), ("R", "0x1a0", "0", "0", "1")],
                         "a refused write is a fault too (row dir 0); a named direction is served and stepped; a direction the table does not name is refused for the standing guest")
        self.assertRegex(out, r"(?m)^ROW reason=32 addr=0x3b dir=0 size=8 value=0x55 verdict=2$")
        self.assertEqual(len(re.findall(r"^NOTE served", out, re.M)), 2, "the two served exits are noted as before")

    def test_a_guest_that_is_not_standing_keeps_the_end_rule_word_for_word(self):
        out = self.drive(self.harness("ns"), "S=0", "R=0x3b")
        e = self.exits(out)[0]
        self.assertEqual((e["rc"], e["injected"], e["stepped"], e["stopped"]), ("1", "0", "0", "1"), "ended, no fault, no step")
        self.assertIn("STOPMSG an MSR the box does not name\n", out)
        self.assertEqual(self.vmx.count('L->stopmsg = "an MSR the box does not name";'), 1, "the end rule's text stands")
        self.assertNotIn("VMWRITE", out)
        self.assertEqual(len(re.findall(r"^ROW reason=31 addr=0x3b ", out, re.M)), 1, "the end rule's row")
        self.assertEqual(self.drive(self.harness("ns2"), "S=0", "R=0x3b", "P").count("BOX-MSR-REFUSED"), 0, "no count of a guest that is not standing")

    def test_the_first_refusal_of_a_register_in_each_direction_makes_one_row_and_a_repeat_makes_none_and_box_refused_counts_the_rows_alone(self):
        out = self.drive(self.harness("rows"), "S=1", "R=0x3b", "R=0x3b", "R=0x3b", "W=0x3b,1", "W=0x3b,1", "R=0x48", "P")
        self.assertEqual(len(re.findall(r"^ROW ", out, re.M)), 3, "0x3b read, 0x3b write, 0x48 read: one row each")
        self.assertEqual(self.exits(out)[-1]["refused"], "3", "box.refused is the rows' count: a repeat adds to the table only")
        self.assertIn("BOX-MSR-REFUSED: msr=0x3b reads=3 writes=2\n", out)
        self.assertIn("BOX-MSR-REFUSED: msr=0x48 reads=1 writes=0\n", out)
        self.assertEqual(len(re.findall(r"^VMWRITE 0x4016 ", out, re.M)), 6, "every refusal is a fault, the repeats too: a loop gives a count and no end")

    def test_the_end_line_names_each_register_in_order_and_one_more_line_names_those_beyond_the_table_and_the_beyond_makes_no_row(self):
        tab = k7_define(self.sregion, "SH1_K7_TAB")
        regs = ["R=0x%x" % (0x1000 + i) for i in range(tab + 5)]
        out = self.drive(self.harness("more"), "S=1", *(regs + ["W=0x%x,0" % (0x1000 + tab + 1), "P"]))
        lines = re.findall(r"^BOX-MSR-REFUSED: (.*)$", out, re.M)
        self.assertEqual(len(lines), tab + 1)
        self.assertEqual(lines[0], "msr=0x1000 reads=1 writes=0")
        self.assertEqual(lines[tab - 1], "msr=0x%x reads=1 writes=0" % (0x1000 + tab - 1))
        self.assertEqual(lines[-1], "more reads=5 writes=1", "the registers beyond the table are counted together, in both directions")
        self.assertEqual(len(re.findall(r"^ROW ", out, re.M)), tab, "a register beyond the table makes NO row")
        self.assertTrue(all(x["rc"] == "0" and x["injected"] == "1" for x in self.exits(out)), "the worker goes on past every one, beyond the table too")
        self.assertEqual(self.drive(self.harness("nomore"), "S=1", "R=0x3b", "P").count("more"), 0, "no 'more' line where nothing is beyond the table")

    def test_no_refusal_brings_the_box_to_its_rows_cap_the_box_s_own_rows_keep_their_room(self):
        room = k7_define(self.vregion, "SH1_K7_ROOM")
        cap = 64   # BOX_MAX_ROWS as the harness defines it; the source's own define is read below
        self.assertEqual(k7_define(self.vmx, "BOX_MAX_ROWS"), cap)
        ops = ["S=1"] + ["%s=0x%x" % (d, 0x2000 + i) for i in range(k7_define(self.sregion, "SH1_K7_TAB")) for d in "RW"]
        out = self.drive(self.harness("room"), *ops)
        ex = self.exits(out)
        self.assertTrue(all(x["rc"] == "0" for x in ex), "every refusal is answered with a fault, rows or none")
        last = int(ex[-1]["nrows"])
        self.assertGreater(last, 0)
        self.assertLessEqual(last + room, cap - 1, "after the last refusal row at least the room of the box's own rows stays under the cap")
        self.assertLess(last, 2 * k7_define(self.sregion, "SH1_K7_TAB"), "the room did bite: rows stopped before the refusals did")
        out2 = self.drive(self.harness("room2"), "S=1", "N=%d" % (cap - room - 2), "R=0x3b", "R=0x3c", "R=0x3d")
        self.assertEqual(len(re.findall(r"^ROW ", out2, re.M)), 1, "at the edge exactly the row that keeps the room is made")

    # ── each plant of the part's own text is red by these same cases ──
    def test_each_plant_of_the_faults_own_text_is_red_by_the_same_cases(self):
        script = ("S=1", "R=0x3b", "W=0x3b,5", "R=0x3b", "S=0", "R=0x3b", "S=1", "N=36", "R=0x99", "P")
        good = self.drive(self.harness("pgood"), *script)
        cases = (
            ("the flag not set", self.vregion, "    L->injected = 1;\n", "    L->injected = 0;\n"),
            ("the RIP stepped", self.vregion, "    L->injected = 1;\n    return 0;\n", "    L->injected = 1;\n    lnx_skip();\n    return 0;\n"),
            ("the error code bit left out", self.vregion, "| SH1_K7_ERRCODE |", "|"),
            ("the type not shifted", self.vregion, "(SH1_K7_TYPE << 8)", "SH1_K7_TYPE"),
            ("the valid bit left out", self.vregion, "| SH1_K7_VALID)", ")"),
            ("the room not asked", self.vregion, "box.nrows + 1u + SH1_K7_ROOM < BOX_MAX_ROWS", "1"),
            ("the row at every refusal", self.vregion, "if (seen == 1u && ", "if ((seen | 1u) && "),
            ("box.refused counted again", self.vregion, "    L->injected = 1;\n", "    L->injected = 1;\n    box.refused++;\n"),
            ("the table not asked", self.vregion, "uint32_t seen = sh1_k7_count(m, wr != 0 ? 1u : 0u);", "uint32_t seen = 1u;"),
        )
        for name, region, old, new in cases:
            self.assertEqual(region.count(old), 1, name)
            self.assertNotEqual(self.drive(self.harness("p%d" % abs(hash(name)), vregion=region.replace(old, new)), *script), good, "not red: " + name)
        on = self.on_msr_text(self.vmx)
        g = "if (g_guest_standing) { return sh1_k7_fault(L, m, wr, v); }"
        self.assertEqual(on.count(g), 1)
        self.assertNotEqual(self.drive(self.harness("pguard", onmsr=on.replace(g, "{ return sh1_k7_fault(L, m, wr, v); }")), *script), good, "the standing guard taken out: the guest that is not standing no longer ends")
        s = self.sregion
        for name, old, new in (("the first not told", "uint32_t seen = g_sh1_k7[i].cnt[d] == 0u ? 1u : 2u;", "uint32_t seen = 2u;"),
                               ("a write counted as a read", "uint32_t i, d = wr != 0 ? 1u : 0u;", "uint32_t i, d = (wr & 0u);"),
                               ("the more line left out", "if (g_sh1_k7_more[0] != 0u || g_sh1_k7_more[1] != 0u) {", "if (0) {")):
            self.assertEqual(s.count(old), 1, name)
            many = ["S=1"] + ["R=0x%x" % (0x1000 + i) for i in range(k7_define(s, "SH1_K7_TAB") + 2)] + ["W=0x3b,1", "R=0x3b", "P"]
            self.assertNotEqual(self.drive(self.harness("q%d" % abs(hash(name)), sregion=s.replace(old, new)), *many), self.drive(self.harness("qgood%d" % abs(hash(name))), *many), "not red: " + name)

    def test_the_serve_c_functions_are_clean_under_the_bounds_checker_over_a_full_table(self):
        if not shutil.which("gcc"):
            self.skipTest("SKIP NO-TOOLS")
        tab = k7_define(self.sregion, "SH1_K7_TAB")
        exe = self.harness("asan", defs=["-fsanitize=undefined", "-fno-sanitize-recover=all", "-g"])
        r = subprocess.run([exe, "S=1"] + ["R=0x%x" % (0x5000 + i) for i in range(tab + 40)] + ["P"], capture_output=True, timeout=60)
        self.assertEqual(r.returncode, 0, r.stderr.decode()[-1500:])

    # ── the objects: the lab words ──
    def objects(self, text, name, defs=(), rel="vmx.c"):
        d = os.path.join(self.tmp, name)
        os.makedirs(d, exist_ok=True)
        with open(os.path.join(d, rel), "w") as f:
            f.write(text)
        out = os.path.join(self.tmp, name + ".o")
        r = subprocess.run(["gcc"] + _flags() + list(defs) + ["-c", os.path.join(d, rel), "-o", out], capture_output=True, timeout=300)
        self.assertEqual(r.returncode, 0, r.stderr.decode()[-1500:])
        self.assertEqual(r.stderr.decode(), "", "no diagnostic")
        with open(out, "rb") as f:
            return f.read(), out

    def test_with_the_lab_word_off_both_objects_are_the_start_commits_byte_for_byte_and_without_it_the_objects_gain_text_and_the_table_only(self):
        if not (shutil.which("gcc") and shutil.which("nm") and shutil.which("size")):
            self.skipTest("SKIP NO-TOOLS")
        sz = lambda o: [int(x) for x in subprocess.run(["size", o], capture_output=True).stdout.decode().split("\n")[1].split()[:3]]
        statics = lambda o: sorted(re.findall(r"^[0-9a-f]+ ([0-9a-f]+) ([bBdD]) (\S+)$", subprocess.run(["nm", "-S", o], capture_output=True).stdout.decode(), re.M))
        done = {}
        for rel in ("vmx.c", "serve.c"):
            start = pin_family._git_show(ROOT, K7_START, "src/awigos/body/" + rel)
            if start is None:
                self.skipTest("SKIP NO-GIT")
            fl = INTERP_DEFS if rel == "serve.c" else []      # serve.c is built with the floors' defines, as the part's other compile cases build it
            base, base_o = self.objects(start, "k7base-" + rel[:-2], fl, rel=rel)
            off, _o = self.objects(_read(os.path.join(BODY, rel)), "k7off-" + rel[:-2], fl + [K7_OFF, K8_OFF, K11_OFF, K14_OFF], rel=rel)
            self.assertEqual(off, base, rel + ": UNDER THE LAB WORD THE OBJECT IS THE START COMMIT'S, BYTE FOR BYTE")
            on, on_o = self.objects(_read(os.path.join(BODY, rel)), "k7on-" + rel[:-2], fl + [K14_OFF], rel=rel)
            self.assertNotEqual(on, base)
            done[rel] = (sz(base_o), sz(on_o), statics(base_o), statics(on_o))
        (b, a, sb, sa) = done["vmx.c"]
        self.assertEqual(sa, sb, "vmx.o: no static datum, the same sizes")
        self.assertEqual((a[1], a[2]), (b[1], b[2]), "vmx.o: data and bss as at the start")
        self.assertGreater(a[0], b[0], "vmx.o: the part is text")
        (b, a, sb, sa) = done["serve.c"]
        self.assertGreater(a[2], b[2], "serve.o: the table is bss")
        self.assertEqual(a[1], b[1], "serve.o: no initialised datum")
        self.assertEqual(sorted(set(x[2] for x in sa) - set(x[2] for x in sb)), ["g_sh1_k7", "g_sh1_k7_more", "g_sh1_k7_n"], "serve.o: the part adds the table's three names and no other datum")
        sys.stderr.write("K7 SIZES vmx.o start %s now %s; serve.o start %s now %s (text data bss)\n" % (done["vmx.c"][0], done["vmx.c"][1], done["serve.c"][0], done["serve.c"][1]))

    def test_the_lab_word_that_offers_tsc_adjust_leaves_out_that_one_entry_and_no_other_and_the_mask_stands_in_the_product(self):
        v = self.vmx
        table = v[v.index("static const struct box_cmask box_cmasks[] = {"):v.index("#define BOX_NCMASK")]
        self.assertIn("#ifndef PLANT_SH1_K7_OFFER_TSC_ADJUST", table)
        i = table.index("#ifndef PLANT_SH1_K7_OFFER_TSC_ADJUST")
        j = table.index("#endif", i)
        entry = table[i:j]
        self.assertEqual(len(re.findall(r"\{ 0x", entry)), 1, "the plant leaves out ONE entry")
        self.assertIn(K5_MASK_NEW.rstrip("\n"), entry, "the entry of the TSC_ADJUST mask, as built, unchanged")
        self.assertEqual(table.count("#ifndef"), 1)
        self.assertEqual(table.count("(1u << 1)"), 1, "no constant of another entry is changed")
        if not (shutil.which("gcc") and shutil.which("nm")):
            self.skipTest("SKIP NO-TOOLS")
        prod, _ = self.objects(v, "k7prod")
        offer, offer_o = self.objects(v, "k7offer", [K7_OFFER])
        self.assertNotEqual(prod, offer)
        self.assertNotIn(b"TSC_ADJUST", offer, "under the word the entry's text is not in the object")
        self.assertIn(b"TSC_ADJUST", prod, "in the product the entry and its text stand")
        # the mask driven: with the entry out, bit 1 of leaf 7 EBX is offered
        if shutil.which("gcc"):
            def ebx(table_text, offer):
                src = os.path.join(self.tmp, "mask7.c")
                with open(src, "w") as f:
                    f.write("#include <stdint.h>\n#include <stdio.h>\n#define SUB_ANY 0xFFFFFFFFu\nstruct box_cmask { uint32_t leaf, sub; uint8_t reg; uint32_t clear; const char *what; };\n" + table_text + "#define BOX_NCMASK (sizeof(box_cmasks) / sizeof(box_cmasks[0]))\nint main(void) { uint32_t v = 0xFFFFFFFFu; for (uint32_t i = 0; i < BOX_NCMASK; i++) { if (box_cmasks[i].leaf == 7 && box_cmasks[i].sub == 0 && box_cmasks[i].reg == 1) { v &= ~box_cmasks[i].clear; } } printf(\"%08x\\n\", v); return 0; }\n")
                exe = os.path.join(self.tmp, "mask7")
                r = subprocess.run(["gcc", "-Wall", "-Wextra", "-Werror"] + ([K7_OFFER] if offer else []) + ["-o", exe, src], capture_output=True)
                self.assertEqual(r.returncode, 0, r.stderr.decode()[-800:])
                return int(subprocess.run([exe], capture_output=True).stdout.decode().strip(), 16)
            plain, offered = ebx(table, False), ebx(table, True)
            self.assertEqual(plain & 2, 0, "in the product bit 1 (TSC_ADJUST) is not offered")
            self.assertEqual(offered & 2, 2, "under the lab word bit 1 is offered")
            self.assertEqual(offered | 2, plain | 2, "and nothing else of the answer changes")

    # ── the window's verdict, each clause able to fail ──
    @staticmethod
    def fake_k7(stop=False, row=True, line="BOX-MSR-REFUSED: msr=0x3b reads=1 writes=0", keys="BOX-KEYS: keys-handed=0 keys-dropped=0 ready=1", more=None, prog=True, end=None):
        out = ["BOX-LOAD: x"]
        if row:
            out.append("BOX-ROW: seq=0x0000000e reason=0x0000001f addr=0x000000000000003b dir=IN size=8 value=0x0000000000000000 verdict=REFUSED sig=0 chain=0")
        if stop:
            out.append("BOX: guest stopped (an MSR the box does not name)")
        out.append(keys)
        if (not stop) if end is None else end:      # the box prints ONE stop line: the normal one unless it stopped the guest itself
            out.append("BOX: guest stopped (the program ended)")
        if prog:
            out.append("P5K-PROGRAM-K events=0 last=0x0000/0 bad=0 reads=1 runmod=True jumps=0")
        if line:
            out.append(line)
        if more:
            out.append(more)
        out.append("BOX-END: exits=100 served=90 refused=1")
        return "\n".join(out) + "\n"

    def test_the_windows_verdict_reads_green_and_each_clause_reds_where_it_fails(self):
        self.assertEqual(k7_problems(self.fake_k7()), [])
        self.assertEqual(k7_problems(self.fake_k7(end=False)), [], "a serial with no stop line reads as before")
        self.assertEqual([p for p in k7_problems(self.fake_k7(stop=True)) if "stopped the guest" in p], ["the box stopped the guest: 'an MSR the box does not name'"], "the K5 red window's line reds")
        self.assertIn("(the program ended)", self.fake_k7())
        self.assertNotIn("(the program ended)", self.fake_k7(stop=True))
        cases = (
            ("the box stopped the guest", dict(stop=True), "the box stopped the guest"),
            ("the K5 red window's stop", dict(stop=True), "an MSR the box does not name"),
            ("no full row", dict(row=False), "no full row"),
            ("no end line", dict(line=None), "no line 'BOX-MSR-REFUSED"),
            ("an end line with no count", dict(line="BOX-MSR-REFUSED: msr=0x3b reads=0 writes=0"), "counts no refusal"),
            ("the end line of another register only", dict(line="BOX-MSR-REFUSED: msr=0x3c reads=1 writes=0"), "no line 'BOX-MSR-REFUSED"),
            ("the ready form not handed", dict(keys="BOX-KEYS: keys-handed=0 keys-dropped=0 ready=0"), "ready form was not handed"),
            ("no BOX-KEYS line", dict(keys="x"), "ready form was not handed"),
            ("the program's last line absent", dict(prog=False), "did not run to its end"),
        )
        for name, kw, word in cases:
            self.assertTrue(any(word in p for p in k7_problems(self.fake_k7(**kw))), name)
        self.assertTrue(any("not by its own marker" in p for p in k7_problems(self.fake_k7(), "ceiling")))
        t = k7_table(self.fake_k7(line="BOX-MSR-REFUSED: msr=0x3b reads=2 writes=1\nBOX-MSR-REFUSED: msr=0x48 reads=1 writes=0", more="BOX-MSR-REFUSED: more reads=3 writes=0"))
        self.assertIn("VERDICT: GREEN", t, "a register's counts alone are no red")
        self.assertIn("COMES TO archi", t)
        self.assertIn("beyond the table ('more'): reads 3 writes 0", t)
        self.assertIn("no register other than", k7_table(self.fake_k7()))

    def test_the_window_is_a_guest_class_in_its_own_name_and_builds_the_lab_only_shape_with_the_one_lab_word(self):
        src = _read(os.path.abspath(__file__))
        self.assertIn('@guest_window("k7a")', src)
        win = src[src.index("def _k7_window():"):src.index("@guest_window(\"k7a\")")]
        self.assertIn('fault = NOLINE + " -DP5K_MEASURE " + K7_OFFER', win, "the lab-only build with the one lab word")
        self.assertIn('boot(K7_TAG, "ProgramK0", keys, fault=fault)', win, "the control class and no key: the program ends at the ready form and the box ends, so its end block prints")
        self.assertIn("keys = []", win)
        self.assertEqual(K7_OFFER, "-DPLANT_SH1_K7_OFFER_TSC_ADJUST")
        self.assertNotIn("K7_OFF ", win)


def tearDownModule():
    d = _DRV.get("m")
    if d is not None and d._SEEDED["done"]:
        import body_boot_guard as _bbg
        d._ssh("for _pf in $(find %s -name 'qemu*.pid' 2>/dev/null); do _p=$(sudo -n cat $_pf 2>/dev/null); "
               "[ -n \"$_p\" ] && grep -qaF -- $_pf /proc/$_p/cmdline 2>/dev/null && sudo -n kill -9 $_p; done; true" % WD, timeout=60)
        d._ssh("for _m in $(grep -F %s /proc/mounts | cut -d' ' -f2); do sudo umount $_m; done; true" % WD, timeout=60)
        if not _keep():
            d._ssh(_bbg.remove_own(WD, privileged=True), timeout=120)


if __name__ == "__main__":
    unittest.main()

# ═══ THE BOX PRESENTS THE FIRST USB CONTROLLER THAT ANSWERS (AWIG-SH1 K8; planning/exec/AWIG-SH1-K8-THE-BOX-PRESENTS-THE-FIRST-USB-CONTROLLER-THAT-ANSWERS-V3.md): THE LAB MACHINE OF TWO CONTROLLERS, THE WINDOWS, THE OBJECTS ═══
# THE CLAIM: the box presents the first USB controller that answers (its command register shows the memory decode on); one whose decode is off is passed over by a read, named at the box's start, and the scan reads on.
# The lab machine gives two controllers at the laptop's own places: a bare qemu-xhci at device 13 (the laptop's 00:0d.0) and the road's nec-usb-xhci at device 20 (00:14.0) with the keyboard on its bus. The lab word
# PLANT_SH1_K8_FIRST_DECODE_OFF writes the laptop's kept command value into the first one before the scan, so that it is passed over; the word PLANT_SH1_K8_OFF leaves every line of the part out (the object is then the start commit's).
K8_MARK = "sh1_k8"
K8_START = "71f5bf70c"       # the commit the part's compares start from: vmx.c at it is the text the part started from (every line of the part is cut by its own mark and the rest is that text)
K8_OFF = "-DPLANT_SH1_K8_OFF"                      # the one lab word that leaves every line of the part out (the object is then the start commit's)
K8_FIRST = "-DPLANT_SH1_K8_FIRST_DECODE_OFF"       # the lab-only word: the first USB controller's memory decode is turned off before the scan
K8_MACHINE = "-device qemu-xhci,id=xh0,addr=0xd -device nec-usb-xhci,msix=off,id=xh1,addr=0x14 -device usb-kbd,bus=xh1.0"      # the two controllers at the laptop's places; the keyboard on the second one's bus
K8_TAGS = {"plant": "k8plant", "paced": "k8paced", "one": "k8one"}
K8_KEPT_ONE = os.path.join(ROOT, "planning", "evidence", "AWIG-SH1-K3-THE-BODY-RAISES-THE-BOXS-LINE-FROM-THE-CONTROLLERS-OWN-OWED-INTERRUPT-V1", "acceptance", "slow-t1", "serial-k3slow.txt")      # the kept one-controller window the one-controller window is read against
K8_PASSED_RE = re.compile(r"^BOX-PCI: passed over: controller=00:(\d+)\.(\d+) class=0x0c0330 command=0x([0-9a-f]{4}) \(its memory decode is off, so it cannot answer; the box reads on and never turns it on\)\r?$", re.M)
K8_PRESENT_RE = re.compile(r"^BOX-PCI: host-bridge=\S+ id=\S+ class=\S+ controller=00:(\d+)\.(\d+) ", re.M)
K8_STOP_RE = re.compile(r"^BOX: guest stopped \((.*)\)\r?$", re.M)
K8_BLOCK_RE = re.compile(r"^P3M4D-BLOCK: fn=(\S+) ", re.M)
K8_DEVICE_FIRST, K8_DEVICE_SECOND = 13, 20      # the machine's two places (the laptop's 00:0d.0 and 00:14.0 in decimal, the present line's form)


def k8_lines(serial):
    """what the serial holds of the part: the controllers passed over (device, function, command), the controllers presented (device, function), the P3M4D blocks' functions, the stop reasons."""
    return {"passed": [(int(d), int(f), int(c, 16)) for d, f, c in K8_PASSED_RE.findall(serial)],
            "present": [(int(d), int(f)) for d, f in K8_PRESENT_RE.findall(serial)],
            "blocks": K8_BLOCK_RE.findall(serial),
            "stops": [r for r in K8_STOP_RE.findall(serial)]}


def k8_problems(serial, ended=None):
    """the two-controller window's verdict, each clause able to fail: the first controller passed over (named by place, command 0x0000), the second presented (the present line names 00:20.0, P3M4D-BLOCK's form 00:14.0
    beside it where the block stands), and no stop of the box's own (the box prints a stop line at every end: only a reason that is not the program's ending is red)."""
    p = []
    L = k8_lines(serial)
    if (K8_DEVICE_FIRST, 0, 0) not in L["passed"]:
        p.append("no 'BOX-PCI: passed over: controller=00:%d.0 ... command=0x0000' line: the first controller was not passed over" % K8_DEVICE_FIRST)
    if len(L["passed"]) != 1:
        p.append("%d controllers passed over, expected one" % len(L["passed"]))
    if L["present"] != [(K8_DEVICE_SECOND, 0)]:
        p.append("the present line names %r, expected the one controller 00:%d.0" % (L["present"], K8_DEVICE_SECOND))
    if any(b != "00:%02x.0" % K8_DEVICE_SECOND for b in L["blocks"]):
        p.append("a P3M4D-BLOCK line names %r, expected 00:%02x.0 only" % (L["blocks"], K8_DEVICE_SECOND))
    if re.search(r"^BOX: (FAIL|none)", serial, re.M):
        p.append("the box ended by FAIL or none")
    for r in L["stops"]:
        if r != K7_NORMAL_STOP:
            p.append("the box stopped the guest: %s" % r)
    if serial.find("BOX-PCI: passed over") > -1 and serial.find("BOX-PCI: passed over") > serial.find("BOX-PCI: host-bridge="):
        p.append("the passed-over line stands after the present line")
    return p


def k8_paced_problems(serial, sent, n_keys):
    """the paced window's verdict: k8_problems, and every key taken, each named by its code (AWIG-SH1 K6): none lost, none ambiguous, none unnamed, the 'K' lines 1 to n in order."""
    p = k8_problems(serial)
    sd = paced_sender_lines(sent, serial)
    if sd is None:
        return p + ["the sender's lines are absent"]
    nm = sd.get("named")
    if nm is None:
        return p + ["the serial holds no 'KC' line: no key is named"]
    if sd["n"] != n_keys:
        p.append("%d keys sent, expected %d" % (sd["n"], n_keys))
    if nm["lost"]:
        p.append("the sends named lost (no taken key names them): %s" % ",".join(str(j) for j in nm["lost"]))
    if nm["ambiguous"] or nm["unsent"] or nm["uncoded"]:
        p.append("keys named ambiguous %d, named by no send %d, with no code %d" % (len(nm["ambiguous"]), len(nm["unsent"]), len(nm["uncoded"])))
    if key_lines(serial) != list(range(1, n_keys + 1)):
        p.append("the 'K' lines are not 1 to %d in order" % n_keys)
    return p


def k8_table(serial, label):
    L = k8_lines(serial)
    out = ["THE BOX PRESENTS THE FIRST USB CONTROLLER THAT ANSWERS (AWIG-SH1 K8), %s" % label,
           "controllers passed over (place 00:<device in decimal>.<function>, command): %s" % (", ".join("00:%d.%d command=0x%04x" % x for x in L["passed"]) or "none"),
           "controllers presented (the present line's decimal place): %s" % (", ".join("00:%d.%d" % x for x in L["present"]) or "none"),
           "P3M4D-BLOCK functions (the same places in hex): %s" % (", ".join(L["blocks"]) or "no block stands"),
           "the box's stop lines: %s" % (" | ".join(L["stops"]) or "none")]
    out += ["the line: %s" % ln for ln in serial.split("\n") if ln.startswith("BOX-PCI: passed over") or ln.startswith("BOX-PCI: host-bridge=") or ln.startswith("BOX-PCI: not presented")]
    return "\n".join(out) + "\n"


def _k8_keep(tag, b, fault, keys, extra_text=""):
    evid = os.environ.get("AWIGOS_P5K_EVID")
    if evid:
        os.makedirs(evid, exist_ok=True)
        with open(os.path.join(evid, "serial-%s.txt" % tag), "w") as f:
            f.write("# boot %s: ended=%s elapsed=%.1f s -m %d machine %s keys %d standing True fault %s sent %s\n" % (tag, b["ended"], b["elapsed"], MEM_MIB, K8_MACHINE, len(keys), fault, (b["sent"] or "").replace("\n", " | ")))
            f.write(b["serial"])
        with open(os.path.join(evid, "table-%s.txt" % tag), "w") as f:
            f.write(extra_text)


def _k8_plant_window():
    """THE PLANT WINDOW: the lab-only build with the lab word, the machine of two controllers, the control class and NO key (the box ends by the program's own end and prints its start lines and its end block)."""
    fault = NOLINE + " " + K8_FIRST
    b = boot(K8_TAGS["plant"], "ProgramK0", [], fault=fault, machine=K8_MACHINE)
    probs = k8_problems(b["serial"])
    table = k8_table(b["serial"], "the plant window (no key), ended by %s after %.1f s" % (b["ended"], b["elapsed"])) + "VERDICT: %s\n" % ("GREEN" if not probs else "RED: " + " | ".join(probs))
    _k8_keep(K8_TAGS["plant"], b, fault, [], table)
    sys.stderr.write(table)
    return probs, table


def _k8_paced_window():
    """THE PACED WINDOW: the same machine and word, 100 keys at the paced rate (the K3 slow window's own sender and ceiling), every key taken and named by its code."""
    pause = PACED_WINDOWS["a"][1]
    keys = distinct_keys_of_n(K3_KEYS)
    fault = NOLINE + " " + K8_FIRST
    b = boot(K8_TAGS["paced"], "ProgramK200M", keys, fault=fault, pause=pause, wait_s=paced_ceiling(keys, pause), sender=sender_bound_text(K3_SLOW_PHASES, PACED_LINGER_S), machine=K8_MACHINE)
    probs = k8_paced_problems(b["serial"], b["sent"], len(keys))
    table = k8_table(b["serial"], "the paced window (%d keys, pause %s s), ended by %s after %.1f s" % (len(keys), pause, b["ended"], b["elapsed"])) + "\n".join(names_lines(paced_sender_lines(b["sent"], b["serial"]) or {})) + "\nVERDICT: %s\n" % ("GREEN" if not probs else "RED: " + " | ".join(probs))
    _k8_keep(K8_TAGS["paced"], b, fault, keys, table)
    sys.stderr.write(table)
    return probs, table


def _p3m4b_module():
    if "p3m4b" not in _FACT:
        spec = importlib.util.spec_from_file_location("_p3m4b_for_k8", os.path.join(HERE, "test_c9_p3m4b_the_box_takes_a_message_with_no_wired_line.py"))
        m = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(m)
        _FACT["p3m4b"] = m
    return _FACT["p3m4b"]


K8_K5_RE = re.compile(r'^BOX-K5: words added to the worker\'s start line \(the body\'s own clock rate\): added="tsc_early_khz=(\d+) tsc=reliable" rate-khz=(\d+)\r?$', re.M)
K8_TSC_RE = re.compile(r"^BOX-TSC: measured khz=(\d+) ", re.M)
K8_TURNS_RE = re.compile(r"^BOX-TURNS: turns=(\d+)\r?$", re.M)
K8_PER_BOOT = ("BOX-K5", "BOX-TURNS")      # the two kinds that carry a per-boot value (the body's measured clock rate; the count of the run's turns): read by their labels, never by their text


def k8_per_boot_problems(serial, kept):
    """the two per-boot kinds read by LABEL (no typed figure): BOX-K5 stands once where the kept window holds one, its two rates equal each other and equal the window's own BOX-TSC measured khz; BOX-TURNS stands once in its form 'turns=<n>' with n above 0."""
    p = []
    for kind, rx in (("BOX-K5", K8_K5_RE), ("BOX-TURNS", K8_TURNS_RE)):
        want = len(re.findall(r"^%s:" % kind, kept, re.M))
        have = len(re.findall(r"^%s:" % kind, serial, re.M))
        if have != want:
            p.append("%d %s line(s) stand, the kept window holds %d" % (have, kind, want))
        elif have and len(rx.findall(serial)) != have:
            p.append("a %s line is not in the kept form" % kind)
    mask = lambda t, kind: [re.sub(r"\d+", "#", ln.rstrip("\r")) for ln in t.split("\n") if ln.startswith(kind + ":")]      # the figures masked: every word of the line is compared
    for kind in K8_PER_BOOT:
        if mask(serial, kind) != mask(kept, kind):
            p.append("%s: a word of the line differs from the kept window's, the figures masked" % kind)
    k5 = K8_K5_RE.findall(serial)
    if len(k5) == 1:
        tsc = K8_TSC_RE.findall(serial)
        if k5[0][0] != k5[0][1]:
            p.append("BOX-K5: the rate in 'added' (%s) and in 'rate-khz' (%s) are not equal" % k5[0])
        elif len(tsc) != 1 or tsc[0] != k5[0][0]:
            p.append("BOX-K5: the rate (%s) is not the window's own BOX-TSC measured khz (%s)" % (k5[0][0], ",".join(tsc) or "absent"))
    tn = K8_TURNS_RE.findall(serial)
    if len(tn) == 1 and int(tn[0]) <= 0:
        p.append("BOX-TURNS: turns=%s is not above 0" % tn[0])
    return p


def k8_one_problems(serial, kept):
    """the one-controller window read against the kept one (kind by kind, p3m4b's own comparer): the kinds that differ are named; those of the volatile list, the two that move with the image's size (BOX-FRAMES, BOX-POOL) and the two
    per-boot kinds (BOX-K5, BOX-TURNS: read by label above) are read apart; any other kind that differs, and any 'passed over' line at all, is red."""
    m = _p3m4b_module()
    differ = m.kinds_that_differ(kept, serial)
    allowed = set(m.VOLATILE_KINDS) | set(m.SIZE_KINDS) | set(K8_PER_BOOT)
    p = ["the kind %s differs from the kept window's" % k for k in differ if k not in allowed]
    p += k8_per_boot_problems(serial, kept)
    if "BOX-PCI: passed over" in serial:
        p.append("a 'passed over' line stands in a one-controller window: a line was added")
    return p, [k for k in differ if k in m.SIZE_KINDS], [k for k in differ if k in m.VOLATILE_KINDS or k in K8_PER_BOOT]


def _k8_one_window():
    """THE ONE-CONTROLLER WINDOW: the PRODUCT build (no lab word of the part), the road's one controller (CTRL), the K3 slow window's own sender; its box lines read against the kept window's, kind by kind."""
    pause = PACED_WINDOWS["a"][1]
    keys = distinct_keys_of_n(K3_KEYS)
    fault = NOLINE
    b = boot(K8_TAGS["one"], "ProgramK200M", keys, fault=fault, pause=pause, wait_s=paced_ceiling(keys, pause), sender=sender_bound_text(K3_SLOW_PHASES, PACED_LINGER_S))
    probs, size_kinds, volatile = k8_one_problems(b["serial"], _read(K8_KEPT_ONE))
    table = "THE ONE-CONTROLLER WINDOW (AWIG-SH1 K8), the product build, ended by %s after %.1f s\nkinds that differ from the kept window's: the size kinds %s; the volatile kinds %s; any other: %s\nVERDICT: %s\n" % (
        b["ended"], b["elapsed"], ", ".join(size_kinds) or "none", ", ".join(volatile) or "none", "none" if not probs else "; ".join(probs), "GREEN" if not probs else "RED: " + " | ".join(probs))
    _k8_keep(K8_TAGS["one"], b, fault, keys, table)
    sys.stderr.write(table)
    return probs, table


@guest_window("k8plant")
class TestTheBoxPassesOverTheFirstControllerAndPresentsTheSecondInTheGuest(unittest.TestCase):
    """AWIG-SH1 K8, THE PLANT WINDOW: the machine of two controllers under the lab word: 'BOX-PCI: passed over: controller=00:13.0' and the present line names controller=00:20.0."""

    def test_the_first_controller_is_passed_over_and_the_second_presented(self):
        probs, table = _k8_plant_window()
        self.assertEqual(probs, [], table)


@guest_window("k8paced")
class TestTheKeysReachTheProgramThroughTheSecondControllerInTheGuest(unittest.TestCase):
    """AWIG-SH1 K8, THE PACED WINDOW: the same machine and word, 100 keys paced: every key taken, each named by its code, no stop of the box's own."""

    def test_every_key_is_taken_on_the_second_controller(self):
        probs, table = _k8_paced_window()
        self.assertEqual(probs, [], table)


@guest_window("k8one")
class TestTheOneControllerBoxLinesAreTheKeptOnesInTheGuest(unittest.TestCase):
    """AWIG-SH1 K8, THE ONE-CONTROLLER WINDOW: the product build on the road's one controller: its box lines equal the kept window's, kind by kind (the size kinds read apart), and no line is added."""

    def test_the_box_lines_equal_the_kept_windows_kind_by_kind(self):
        probs, table = _k8_one_window()
        self.assertEqual(probs, [], table)


class TestTheBoxPresentsTheFirstControllerThatAnswersOnTheHost(unittest.TestCase):
    """AWIG-SH1 K8 on the host: the part's mark and cut in vmx.c; the objects under the lab words; the windows' verdicts each able to fail. (The pick, the scan and the start line are driven in tests/test_c9_p3k_the_box_presents_the_controller.py.)"""

    @classmethod
    def setUpClass(cls):
        cls.vmx = _read(VMX_C)
        cls.tmp = tempfile.mkdtemp(prefix="k8-")

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp, ignore_errors=True)

    # ── the mark and the cut ──
    def test_the_family_names_the_mark_after_the_earlier_parts_and_the_part_adds_lines_only_each_with_its_mark(self):
        self.assertEqual(pin_family.FAMILY[pin_family.FAMILY.index(K7_MARK) + 1], K8_MARK, "the mark follows the earlier parts' marks in landing order")
        start = pin_family._git_show(ROOT, K8_START, "src/awigos/body/vmx.c")
        if start is None:
            self.skipTest("SKIP NO-GIT")
        want = pin_family.beside(start, K8_MARK)
        self.assertEqual(pin_family.beside(self.vmx, K8_MARK), want, "every line outside the part's marked lines is the start commit's")
        self.assertNotEqual(pin_family.beside(self.vmx.replace("\n", "\n/* a line with no mark */\n", 1), K8_MARK), want)
        self.assertNotEqual(pin_family.beside(self.vmx.replace("\n", "\n/* a line under a foreign mark sh1_k8z */\n", 1), K8_MARK), want)
        diff = subprocess.run(["git", "-C", ROOT, "diff", "-U0", K8_START, "--", "src/awigos/body/vmx.c"], capture_output=True, timeout=60)
        removed = [ln for ln in diff.stdout.decode().split("\n") if ln.startswith("-") and not ln.startswith("---")]
        self.assertEqual(removed, [], "the part adds lines only")
        added = [ln for ln in diff.stdout.decode().split("\n") if ln.startswith("+") and not ln.startswith("+++")]
        later = [ln for ln in added if not re.search(r"sh1_k8\b|sh1_k9\b|sh1_k11\b|sh1_k14\b|sh1_k24\b", ln)]
        self.assertEqual(later, [], "every added line carries the part's mark (or a later part's)")

    def test_the_mark_stands_in_vmx_c_alone_and_the_build_holds_no_switch_for_it(self):
        for rel in sorted(os.listdir(BODY)):
            if rel != "vmx.c" and rel.endswith((".c", ".h", ".sh", ".S")):
                self.assertNotRegex(_read(os.path.join(BODY, rel)), r"sh1_k8\b", rel)
        self.assertNotIn("SH1_K8", _read(os.path.join(BODY, "build.sh")), "no switch of the build holds the part off: the product has it")
        self.assertEqual(self.vmx.count("#if defined(PLANT_SH1_K8_FIRST_DECODE_OFF)"), 2, "the helper and its one call site stand under the lab word")

    # ── the lab words and the objects ──
    def objects(self, text, name, defs=()):
        d = os.path.join(self.tmp, name)
        os.makedirs(d, exist_ok=True)
        with open(os.path.join(d, "vmx.c"), "w") as f:
            f.write(text)
        out = os.path.join(self.tmp, name + ".o")
        r = subprocess.run(["gcc"] + _flags() + list(defs) + ["-c", os.path.join(d, "vmx.c"), "-o", out], capture_output=True, timeout=300)
        self.assertEqual(r.returncode, 0, r.stderr.decode()[-1500:])
        self.assertEqual(r.stderr.decode(), "", "no diagnostic")
        with open(out, "rb") as f:
            return f.read(), out

    def test_with_the_lab_word_off_the_object_is_the_start_commits_byte_for_byte_and_without_it_the_object_gains_text_and_no_datum(self):
        if not (shutil.which("gcc") and shutil.which("nm") and shutil.which("size")):
            self.skipTest("SKIP NO-TOOLS")
        start = pin_family._git_show(ROOT, K8_START, "src/awigos/body/vmx.c")
        if start is None:
            self.skipTest("SKIP NO-GIT")
        sz = lambda o: [int(x) for x in subprocess.run(["size", o], capture_output=True).stdout.decode().split("\n")[1].split()[:3]]
        statics = lambda o: sorted(re.findall(r"^[0-9a-f]+ ([0-9a-f]+) ([bBdD]) (\S+)$", subprocess.run(["nm", "-S", o], capture_output=True).stdout.decode(), re.M))
        base, base_o = self.objects(start, "k8base")
        off, _o = self.objects(self.vmx, "k8off", [K8_OFF, K11_OFF])
        self.assertEqual(off, base, "UNDER THE LAB WORD THE OBJECT IS THE START COMMIT'S, BYTE FOR BYTE")
        on, on_o = self.objects(self.vmx, "k8on")
        self.assertNotEqual(on, base)
        self.assertEqual(statics(on_o), statics(base_o), "no static datum, the same sizes")
        a, b = sz(on_o), sz(base_o)
        self.assertEqual((a[1], a[2]), (b[1], b[2]), "data and bss as at the start")
        self.assertGreater(a[0], b[0], "the part is text")
        sys.stderr.write("K8 SIZES vmx.o start %s now %s (text data bss)\n" % (b, a))

    def test_the_product_object_holds_no_write_and_the_lab_helper_is_in_the_lab_object_alone(self):
        if not (shutil.which("gcc") and shutil.which("nm") and shutil.which("objdump")):
            self.skipTest("SKIP NO-TOOLS")
        prod, prod_o = self.objects(self.vmx, "k8prod")
        lab, lab_o = self.objects(self.vmx, "k8lab", [K8_FIRST])
        self.assertNotEqual(prod, lab)
        syms = lambda o: subprocess.run(["nm", o], capture_output=True).stdout.decode()
        self.assertNotIn("pcx_k8_first_decode_off", syms(prod_o))
        self.assertIn("pcx_k8_first_decode_off", self.vmx)
        # no data write to the configuration port in the product object: the only outl whose port is 0xCFC is the P3M4D service's one (under its word); count them by the object's code
        dis = lambda o: subprocess.run(["objdump", "-d", "--no-show-raw-insn", o], capture_output=True).stdout.decode()
        n_out = lambda o: len(re.findall(r"\bout\s+%eax,\(%dx\)|\bout\s+%eax,\$0x[0-9a-f]+", dis(o)))
        self.assertGreater(n_out(lab_o), n_out(prod_o), "the lab object holds the helper's two out instructions the product object does not")

    def test_the_product_text_holds_one_data_write_and_the_lab_word_adds_the_second(self):
        pp = subprocess.run(["gcc", "-E", "-P", "-m64", "-ffreestanding", "-std=gnu11", "-I", BODY, VMX_C], capture_output=True, text=True, timeout=120).stdout
        self.assertEqual(len(re.findall(r"pcx_outl\(0xCFC,", pp)), 1, "the product text holds the P3M4D service's one data write, and no second")
        lab = subprocess.run(["gcc", "-E", "-P", "-m64", "-ffreestanding", "-std=gnu11", "-I", BODY, K8_FIRST, VMX_C], capture_output=True, text=True, timeout=120).stdout
        self.assertEqual(len(re.findall(r"pcx_outl\(0xCFC,", lab)), 2, "under the lab word the helper's write stands")

    # ── the windows' verdicts, each clause able to fail ──
    def fake(self, passed=((13, 0, 0),), present=((20, 0),), blocks=("00:14.0",), stops=("the program ended",), extra=""):
        out = []
        for d, f, c in passed:
            out.append("BOX-PCI: passed over: controller=00:%d.%d class=0x0c0330 command=0x%04x (its memory decode is off, so it cannot answer; the box reads on and never turns it on)" % (d, f, c))
        for d, f in present:
            out.append("BOX-PCI: host-bridge=00:00.0 id=0x0000000012378086 class=0x0000000000060000 controller=00:%d.%d id=0x0000000001941033 class=0x00000000000c0330 capabilities=hidden (pointer 0, status bit 4 clear) writes=shadow-only" % (d, f))
        for b in blocks:
            out.append("P3M4D-BLOCK: fn=%s class=xhci command=0x7" % b)
        for r in stops:
            out.append("BOX: guest stopped (%s)" % r)
        return "\n".join(out) + "\n" + extra

    def test_the_plant_window_reads_green_on_the_laptops_shape_and_each_clause_can_red(self):
        self.assertEqual(k8_problems(self.fake()), [])
        self.assertTrue(k8_problems(self.fake(passed=())), "no controller passed over: red")
        self.assertTrue(k8_problems(self.fake(passed=((13, 0, 0), (14, 0, 0)))), "two passed over: red")
        self.assertTrue(k8_problems(self.fake(present=((13, 0),))), "the first controller presented (the pick put back): red")
        self.assertTrue(k8_problems(self.fake(present=())), "none presented: red")
        self.assertTrue(k8_problems(self.fake(blocks=("00:0d.0",))), "the block names the passed-over place: red")
        self.assertTrue(k8_problems(self.fake(stops=("an MSR the box does not name",))), "a stop of the box's own: red")
        self.assertEqual(k8_problems(self.fake(blocks=())), [], "the block stands only where the service is armed")
        self.assertTrue(k8_problems(self.fake(extra="BOX: FAIL (x)\n")))
        late = self.fake().split("\n")
        late = "\n".join([l for l in late if "host-bridge" in l] + [l for l in late if "passed over" in l] + [l for l in late if "passed over" not in l and "host-bridge" not in l]) + "\n"
        self.assertTrue(k8_problems(late), "the passed-over line after the present line: red")

    def sent_ok(self, n, lose=()):
        sends = [i * 0.55 for i in range(n)]
        kt = {i: sends[i - 1] + 0.3 for i in range(1, n + 1) if i not in lose}
        return ("KEYS-SENT n=%d taken=%d lost=%s times=%s\nSEND-AT %s\nSEND-KCOUNT %s\nK-AT %s\nPRINT-AT none\nREADY-LINE at-first-poll=yes seen-at=0.100\nSENDER-STOP none\n" % (
            n, len(kt), ",".join(str(i) for i in lose) or "none", ",".join("0.30" if i in kt else "lost" for i in range(1, n + 1)), ",".join("%.3f" % t for t in sends),
            ",".join("%d:%d" % (i + 1, len([k for k in kt if k <= i])) for i in range(n)), ",".join("%d:%.3f" % (i, kt[i]) for i in sorted(kt))))

    def serial_keys(self, n, skip=()):
        out = []
        k = 0
        for j in range(1, n + 1):
            if j in skip:
                continue
            k += 1
            out += ["K %d" % k, "KC %d %d" % (k, distinct_code_of_send(j))]
        return "\n".join(out) + "\n"

    def test_the_paced_window_reads_green_where_every_key_is_taken_and_named_and_red_where_one_is_lost(self):
        n = 30
        good = self.fake() + self.serial_keys(n)
        self.assertEqual(k8_paced_problems(good, self.sent_ok(n), n), [])
        lost = self.fake() + self.serial_keys(n, skip=(7,))
        self.assertTrue(k8_paced_problems(lost, self.sent_ok(n, lose=(7,)), n), "a key lost: red")
        self.assertTrue(k8_paced_problems(self.fake(present=((13, 0),)) + self.serial_keys(n), self.sent_ok(n), n), "the controller of the wrong place: red")
        self.assertTrue(k8_paced_problems(self.fake() + self.serial_keys(n), "", n), "the sender's lines absent: red")

    def test_the_one_controller_window_reads_against_the_kept_one_kind_by_kind_and_a_line_added_reds_it(self):
        if not os.path.exists(K8_KEPT_ONE):
            self.skipTest("SKIP NO-KEPT-WINDOW")
        kept = _read(K8_KEPT_ONE)
        probs, size_kinds, _vol = k8_one_problems(kept, kept)
        self.assertEqual((probs, size_kinds), ([], []), "the kept window read against itself")
        added = kept.replace("BOX-START:", "BOX-PCI: passed over: controller=00:13.0 class=0x0c0330 command=0x0000 (x)\nBOX-START:", 1)
        self.assertNotEqual(added, kept)
        self.assertTrue(k8_one_problems(added, kept)[0], "a line added: red")
        shifted = re.sub(r"^(BOX-FRAMES:.*)$", lambda m: m.group(1) + " shifted=1", kept, count=1, flags=re.M)
        self.assertNotEqual(shifted, kept)
        probs2, size2, _ = k8_one_problems(shifted, kept)
        self.assertEqual((probs2, size2), ([], ["BOX-FRAMES"]), "a size kind that moves is read apart and named, never red")
        other = re.sub(r"^(BOX-PCI-IRQ:.*)$", lambda m: m.group(1) + " x", kept, count=1, flags=re.M)
        self.assertNotEqual(other, kept)
        self.assertTrue(k8_one_problems(other, kept)[0], "any other kind that differs: red")

    def test_the_per_boot_kinds_are_read_by_label_and_each_clause_can_fail(self):
        if not os.path.exists(K8_KEPT_ONE):
            self.skipTest("SKIP NO-KEPT-WINDOW")
        kept = _read(K8_KEPT_ONE)
        tsc = K8_TSC_RE.search(kept).group(1)
        # another boot: its own rate in the three places, its own turn count: green
        other_rate = str(int(tsc) + 4013)
        boot2 = re.sub(r"measured khz=\d+", "measured khz=" + other_rate, kept, count=1)
        boot2 = re.sub(r"tsc_early_khz=\d+", "tsc_early_khz=" + other_rate, boot2, count=1)
        boot2 = re.sub(r"rate-khz=\d+", "rate-khz=" + other_rate, boot2, count=1)
        boot2 = re.sub(r"^BOX-TURNS: turns=\d+", "BOX-TURNS: turns=2001", boot2, flags=re.M)
        self.assertNotEqual(boot2, kept)
        probs, size, vol = k8_one_problems(boot2, kept)
        self.assertEqual(probs, [], "a per-boot value that varies is no red")
        self.assertIn("BOX-K5", vol)
        self.assertIn("BOX-TURNS", vol)
        # the plants: each must red
        unequal = re.sub(r"rate-khz=\d+", "rate-khz=" + str(int(tsc) + 1), kept, count=1)
        self.assertTrue(k8_one_problems(unequal, kept)[0], "unequal rates: red")
        notmeasured = re.sub(r"tsc_early_khz=\d+", "tsc_early_khz=" + str(int(tsc) + 1), re.sub(r"rate-khz=\d+", "rate-khz=" + str(int(tsc) + 1), kept, count=1), count=1)
        self.assertTrue(k8_one_problems(notmeasured, kept)[0], "equal rates that are not the window's own BOX-TSC: red")
        self.assertTrue(k8_one_problems(re.sub(r"^BOX-K5:.*\n", "", kept, flags=re.M), kept)[0], "a missing BOX-K5: red")
        self.assertTrue(k8_one_problems(kept + "BOX-TURNS: turns=5\n", kept)[0], "a doubled BOX-TURNS: red")
        self.assertTrue(k8_one_problems(re.sub(r"^BOX-TURNS:.*\n", "", kept, flags=re.M), kept)[0], "a missing BOX-TURNS: red")
        self.assertTrue(k8_one_problems(re.sub(r"^BOX-TURNS: turns=\d+", "BOX-TURNS: turns=0", kept, flags=re.M), kept)[0], "turns=0: red")
        self.assertTrue(k8_one_problems(kept.replace("tsc=reliable", "tsc=unstable", 1), kept)[0], "a word of BOX-K5 that is not a figure differs: red")
        self.assertTrue(k8_one_problems(re.sub(r"^BOX-TURNS: turns=\d+", "BOX-TURNS: count=7", kept, flags=re.M), kept)[0], "a TURNS line out of its form: red")
        self.assertTrue(k8_one_problems(re.sub(r"^(BOX-PCI-IRQ:.*)$", lambda m: m.group(1) + " x", kept, count=1, flags=re.M), kept)[0], "any other kind that differs: red")

    def test_the_kept_one_controller_window_of_the_lab_reads_green(self):
        w = os.path.join(ROOT, "planning", "evidence", "AWIG-SH1-K8-THE-BOX-PRESENTS-THE-FIRST-USB-CONTROLLER-THAT-ANSWERS-V1", "windows", "k8-a", "serial-k8one.txt")
        if not (os.path.exists(w) and os.path.exists(K8_KEPT_ONE)):
            self.skipTest("SKIP NO-KEPT-WINDOW")
        probs, size, vol = k8_one_problems(_read(w), _read(K8_KEPT_ONE))
        self.assertEqual(probs, [], "the lab's one-controller window read against slow-t1")

    def test_the_windows_are_guest_classes_in_their_own_names_the_machine_is_a_parameter_and_every_other_window_keeps_the_roads_one_controller(self):
        src = _read(os.path.abspath(__file__))
        for name in ("k8plant", "k8paced", "k8one"):
            self.assertIn('@guest_window("%s")' % name, src)
        self.assertIn("CTRL if machine is None else machine", src)
        plant = src[src.index("def _k8_plant_window():"):src.index("def _k8_paced_window():")]
        paced = src[src.index("def _k8_paced_window():"):src.index("def _p3m4b_module():")]
        one = src[src.index("def _k8_one_window():"):src.index('@guest_window("k8plant")')]
        for w in (plant, paced):
            self.assertIn("machine=K8_MACHINE", w)
            self.assertIn('fault = NOLINE + " " + K8_FIRST', w)
        self.assertNotIn("machine=", one, "the one-controller window runs the road's own machine")
        self.assertIn("fault = NOLINE\n", one, "and the product build, no lab word of the part")
        self.assertEqual(K8_MACHINE.count("addr=0xd"), 1)
        self.assertEqual(K8_MACHINE.count("addr=0x14"), 1)
        self.assertIn("bus=xh1.0", K8_MACHINE, "the keyboard stands on the second controller's bus")

    def test_the_windows_ask_the_boot_for_the_machine_the_word_and_the_keys_and_read_their_verdicts(self):
        from unittest import mock
        n = K3_KEYS
        kept = _read(K8_KEPT_ONE) if os.path.exists(K8_KEPT_ONE) else None
        asked = []

        def fake_boot(tag, klass, keys, standing=True, fault=NOLINE, edits=(), pause=PAUSE_S, first=FIRST_WAIT_S, wait_s=None, sender=None, machine=None):
            asked.append(dict(tag=tag, klass=klass, n=len(keys), fault=fault, pause=pause, wait_s=wait_s, sender=sender, machine=machine, edits=edits))
            if tag == K8_TAGS["one"]:
                return {"serial": kept, "sent": self.sent_ok(len(keys)), "ended": "marker", "elapsed": 100.0}
            return {"serial": self.fake() + (self.serial_keys(len(keys)) if keys else ""), "sent": self.sent_ok(len(keys)), "ended": "marker", "elapsed": 100.0}
        evid = os.path.join(self.tmp, "evid")
        with mock.patch.object(sys.modules[__name__], "boot", fake_boot), mock.patch.dict(os.environ, {"AWIGOS_P5K_EVID": evid}):
            probs, _t = _k8_plant_window()
            self.assertEqual(probs, [])
            a = asked[-1]
            self.assertEqual((a["tag"], a["klass"], a["n"], a["machine"], a["fault"]), (K8_TAGS["plant"], "ProgramK0", 0, K8_MACHINE, NOLINE + " " + K8_FIRST))
            probs, _t = _k8_paced_window()
            self.assertEqual(probs, [])
            a = asked[-1]
            self.assertEqual((a["tag"], a["klass"], a["n"], a["pause"], a["machine"], a["fault"]), (K8_TAGS["paced"], "ProgramK200M", K3_KEYS, 0.5, K8_MACHINE, NOLINE + " " + K8_FIRST))
            self.assertEqual(a["wait_s"], paced_ceiling(keys_of_n(K3_KEYS), 0.5))
            if kept is not None:
                probs, _t = _k8_one_window()
                self.assertEqual(probs, [])
                a = asked[-1]
                self.assertEqual((a["tag"], a["klass"], a["n"], a["machine"], a["fault"]), (K8_TAGS["one"], "ProgramK200M", K3_KEYS, None, NOLINE))
                self.assertNotIn("PLANT_SH1_K8", a["fault"], "the one-controller window is the product build")
            for tag in (K8_TAGS["plant"], K8_TAGS["paced"]):
                self.assertTrue(os.path.exists(os.path.join(evid, "serial-%s.txt" % tag)), tag)
                self.assertIn("VERDICT: GREEN", _read(os.path.join(evid, "table-%s.txt" % tag)))


# ═══════════════════ AWIG-SH1 K11: THE WINDOW HOLDS THE CONTROLLER'S WHOLE LIST OF FURTHER REGISTERS ═══════════════════
# THE CLAIM: the box reads the xHCI's list of further registers to its end by reads only and maps a window that covers it; where it cannot be read to its end the controller is not presented and the reason is named; every lab boot's lines
# are unchanged (the lab's list lies inside the footprint). The pure step, the fit, the line and the walk are driven in tests/test_c9_p3k_the_box_presents_the_controller.py; here: the part's mark and cut, the objects under the lab word, and
# the two lab windows' readers. The word PLANT_SH1_K11_OFF leaves every sh1_k11 line out (the object is then the start commit's).
K11_MARK = "sh1_k11"
K11_START = "663306264"      # the commit the part's compares start from: vmx.c at it is the text the part started from (SH1-K9 landed)
K11_OFF = "-DPLANT_SH1_K11_OFF"
K24_OFF = "-DPLANT_SH1_K24_OFF"      # SH1-K24 stands in vmx.c under the stick's word: its three lines are no part of this unit, so the stick form's compare against this part's start puts the word on
K14_OFF = "-DPLANT_SH1_K14_OFF"                      # the lab word of SH1-K14: its lines stand under LEDGER_ON_BODY, which the floors' defines carry
K11_TAGS = {"two": "k11two", "one": "k11one"}
K11_WINDOWS = os.path.join(ROOT, "planning", "evidence", "AWIG-SH1-K8-THE-BOX-PRESENTS-THE-FIRST-USB-CONTROLLER-THAT-ANSWERS-V1", "windows", "k8-a")
K11_KEPT_TWO = os.path.join(K11_WINDOWS, "serial-k8paced.txt")      # the kept two-controller paced window (the lab build with K8's word): the box lines the K11 window reads against
K11_KEPT_ONE = os.path.join(K11_WINDOWS, "serial-k8one.txt")        # the kept one-controller window on the product build


def k11_key_problems(serial, sent, n_keys):
    """every key taken, each named by its code (the paced windows' own reading, AWIG-SH1 K6): none lost, none ambiguous, none unnamed, the 'K' lines 1 to n in order."""
    sd = paced_sender_lines(sent, serial)
    if sd is None:
        return ["the sender's lines are absent"]
    nm = sd.get("named")
    if nm is None:
        return ["the serial holds no 'KC' line: no key is named"]
    p = []
    if sd["n"] != n_keys:
        p.append("%d keys sent, expected %d" % (sd["n"], n_keys))
    if nm["lost"]:
        p.append("the sends named lost (no taken key names them): %s" % ",".join(str(j) for j in nm["lost"]))
    if nm["ambiguous"] or nm["unsent"] or nm["uncoded"]:
        p.append("keys named ambiguous %d, named by no send %d, with no code %d" % (len(nm["ambiguous"]), len(nm["unsent"]), len(nm["uncoded"])))
    if key_lines(serial) != list(range(1, n_keys + 1)):
        p.append("the 'K' lines are not 1 to %d in order" % n_keys)
    return p


def k11_two_problems(serial, kept):
    """the two-controller window's box lines read against the kept K8 window's (the lab build, K8's word), kind by kind: the kinds that differ are named; the volatile kinds, the two size kinds and the two per-boot kinds (BOX-K5, BOX-TURNS,
    read by label) are read apart as K8's marked line M1 reads them (board :11369); any other kind that differs is red, and a BOX-PCI-LIST line at all is red (the lab's list lies inside the footprint: no line is added). The 'passed over' line
    both hold is a kind both have (BOX-PCI), its text equal."""
    m = _p3m4b_module()
    differ = m.kinds_that_differ(kept, serial)
    allowed = set(m.VOLATILE_KINDS) | set(m.SIZE_KINDS) | set(K8_PER_BOOT)
    p = ["the kind %s differs from the kept window's" % k for k in differ if k not in allowed]
    p += k8_per_boot_problems(serial, kept)
    if re.search(r"^BOX-PCI-LIST:", serial, re.M):
        p.append("a BOX-PCI-LIST line stands in a window whose list lies inside the footprint: a line was added")
    return p, [k for k in differ if k in m.SIZE_KINDS], [k for k in differ if k in m.VOLATILE_KINDS or k in K8_PER_BOOT]


def k11_one_problems(serial, kept):
    """the one-controller window on the product build against the kept one: K8's own comparer (k8_one_problems), and no BOX-PCI-LIST line."""
    p, size_kinds, volatile = k8_one_problems(serial, kept)
    if re.search(r"^BOX-PCI-LIST:", serial, re.M):
        p.append("a BOX-PCI-LIST line stands in the one-controller window: a line was added")
    return p, size_kinds, volatile


def _k11_keep(tag, b, fault, keys, machine, extra_text=""):
    evid = os.environ.get("AWIGOS_P5K_EVID")
    if evid:
        os.makedirs(evid, exist_ok=True)
        with open(os.path.join(evid, "serial-%s.txt" % tag), "w") as f:
            f.write("# boot %s: ended=%s elapsed=%.1f s -m %d machine %s keys %d standing True fault %s sent %s\n" % (tag, b["ended"], b["elapsed"], MEM_MIB, machine, len(keys), fault, (b["sent"] or "").replace("\n", " | ")))
            f.write(b["serial"])
        with open(os.path.join(evid, "table-%s.txt" % tag), "w") as f:
            f.write(extra_text)


def _k11_two_window():
    """THE TWO-CONTROLLER WINDOW: the lab build with K8's word on K8's machine (the first controller passed over, the second presented), 100 keys at the paced rate; every key taken; its box lines read against the kept K8 window's kind by kind."""
    pause = PACED_WINDOWS["a"][1]
    keys = distinct_keys_of_n(K3_KEYS)
    fault = NOLINE + " " + K8_FIRST
    b = boot(K11_TAGS["two"], "ProgramK200M", keys, fault=fault, pause=pause, wait_s=paced_ceiling(keys, pause), sender=sender_bound_text(K3_SLOW_PHASES, PACED_LINGER_S), machine=K8_MACHINE)
    probs = k8_paced_problems(b["serial"], b["sent"], len(keys))
    p2, size_kinds, volatile = k11_two_problems(b["serial"], _read(K11_KEPT_TWO))
    probs += p2
    table = "THE TWO-CONTROLLER WINDOW (AWIG-SH1 K11), the lab build with K8's word, ended by %s after %.1f s\nkinds that differ from the kept K8 window's: the size kinds %s; the volatile kinds %s; any other: %s\nVERDICT: %s\n" % (
        b["ended"], b["elapsed"], ", ".join(size_kinds) or "none", ", ".join(volatile) or "none", "none" if not p2 else "; ".join(p2), "GREEN" if not probs else "RED: " + " | ".join(probs))
    _k11_keep(K11_TAGS["two"], b, fault, keys, K8_MACHINE, table)
    sys.stderr.write(table)
    return probs, table


def _k11_one_window():
    """THE ONE-CONTROLLER WINDOW: the PRODUCT build on the road's one controller, 100 keys at the paced rate, every key taken; its box lines read against the kept K8 one-controller window's by k8_one_problems, under a tag of its own."""
    pause = PACED_WINDOWS["a"][1]
    keys = distinct_keys_of_n(K3_KEYS)
    fault = NOLINE
    b = boot(K11_TAGS["one"], "ProgramK200M", keys, fault=fault, pause=pause, wait_s=paced_ceiling(keys, pause), sender=sender_bound_text(K3_SLOW_PHASES, PACED_LINGER_S))
    probs, size_kinds, volatile = k11_one_problems(b["serial"], _read(K11_KEPT_ONE))
    probs += k11_key_problems(b["serial"], b["sent"], len(keys))
    table = "THE ONE-CONTROLLER WINDOW (AWIG-SH1 K11), the product build, ended by %s after %.1f s\nkinds that differ from the kept window's: the size kinds %s; the volatile kinds %s; any other: %s\nVERDICT: %s\n" % (
        b["ended"], b["elapsed"], ", ".join(size_kinds) or "none", ", ".join(volatile) or "none", "none" if not probs else "; ".join(probs), "GREEN" if not probs else "RED: " + " | ".join(probs))
    _k11_keep(K11_TAGS["one"], b, fault, keys, CTRL, table)
    sys.stderr.write(table)
    return probs, table


@guest_window("k11two")
class TestTheWholeListWindowOnTheTwoControllerLabMachineInTheGuest(unittest.TestCase):
    """AWIG-SH1 K11, THE TWO-CONTROLLER WINDOW: the lab build with K8's word: the first controller passed over, the second presented with its list inside the footprint; every key taken, the box lines the kept K8 window's kind by kind, no BOX-PCI-LIST line."""

    def test_the_box_lines_equal_the_kept_windows_and_every_key_is_taken(self):
        probs, table = _k11_two_window()
        self.assertEqual(probs, [], table)


@guest_window("k11one")
class TestTheWholeListWindowOnTheOneControllerProductBuildInTheGuest(unittest.TestCase):
    """AWIG-SH1 K11, THE ONE-CONTROLLER WINDOW: the product build on the road's one controller: its box lines equal the kept window's, kind by kind (the size kinds read apart), no line added, every key taken."""

    def test_the_box_lines_equal_the_kept_windows_and_every_key_is_taken(self):
        probs, table = _k11_one_window()
        self.assertEqual(probs, [], table)


class TestTheWindowHoldsTheWholeListOnTheHost(unittest.TestCase):
    """AWIG-SH1 K11 on the host: the part's mark and cut in vmx.c; the objects under the lab word; the windows' readers each able to fail. (The pure step, the fit, the line and the walk are driven in tests/test_c9_p3k_the_box_presents_the_controller.py.)"""

    @classmethod
    def setUpClass(cls):
        cls.vmx = _read(VMX_C)
        cls.tmp = tempfile.mkdtemp(prefix="k11-")

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp, ignore_errors=True)

    # ── the mark and the cut ──
    def test_the_family_names_the_mark_after_the_earlier_parts_and_the_part_adds_lines_only_each_with_its_mark(self):
        self.assertEqual(pin_family.FAMILY[pin_family.FAMILY.index("sh1_k9") + 1], K11_MARK, "the mark follows SH1-K9's in landing order")
        self.assertEqual(pin_family.FAMILY[pin_family.FAMILY.index(K11_MARK) + 1], "sh1_k12", "and SH1-K12's name stands after it, added once with this part's (archi :11373)")
        start = pin_family._git_show(ROOT, K11_START, "src/awigos/body/vmx.c")
        if start is None:
            self.skipTest("SKIP NO-GIT")
        want = pin_family.beside(start, K11_MARK)
        self.assertEqual(pin_family.beside(self.vmx, K11_MARK), want, "every line outside the part's marked lines is the start commit's")
        self.assertNotEqual(pin_family.beside(self.vmx.replace("\n", "\n/* a line with no mark */\n", 1), K11_MARK), want)
        self.assertNotEqual(pin_family.beside(self.vmx.replace("\n", "\n/* a line under a foreign mark sh1_k11z */\n", 1), K11_MARK), want)
        diff = subprocess.run(["git", "-C", ROOT, "diff", "-U0", K11_START, "--", "src/awigos/body/vmx.c"], capture_output=True, timeout=60)
        removed = [ln for ln in diff.stdout.decode().split("\n") if ln.startswith("-") and not ln.startswith("---")]
        self.assertEqual(removed, [], "the part adds lines only")
        added = [ln for ln in diff.stdout.decode().split("\n") if ln.startswith("+") and not ln.startswith("+++")]
        later = [ln for ln in added if not re.search(r"sh1_k11\b|sh1_k14\b|sh1_k24\b", ln)]
        self.assertEqual(later, [], "every added line carries the part's mark")

    def test_the_mark_stands_in_vmx_c_alone_and_the_build_holds_no_switch_for_it(self):
        for rel in sorted(os.listdir(BODY)):
            if rel != "vmx.c" and rel.endswith((".c", ".h", ".sh", ".S")):
                self.assertNotRegex(_read(os.path.join(BODY, rel)), r"sh1_k11\b|SH1_K11", rel + ": the reach in vmm.c and the prototype are out (board :11385): vmm.c is read only")
        self.assertNotIn("SH1_K11", _read(os.path.join(BODY, "build.sh")), "no switch of the build holds the part off: the product has it")

    # ── the lab word and the objects ──
    def objects(self, text, name, defs=()):
        d = os.path.join(self.tmp, name)
        os.makedirs(d, exist_ok=True)
        with open(os.path.join(d, "vmx.c"), "w") as f:
            f.write(text)
        out = os.path.join(self.tmp, name + ".o")
        r = subprocess.run(["gcc"] + _flags() + list(defs) + ["-c", os.path.join(d, "vmx.c"), "-o", out], capture_output=True, timeout=300)
        self.assertEqual(r.returncode, 0, r.stderr.decode()[-1500:])
        self.assertEqual(r.stderr.decode(), "", "no diagnostic")
        with open(out, "rb") as f:
            return f.read(), out

    def test_with_the_lab_word_off_the_object_is_the_start_commits_byte_for_byte_and_without_it_the_object_gains_text_and_no_datum(self):
        if not (shutil.which("gcc") and shutil.which("nm") and shutil.which("size")):
            self.skipTest("SKIP NO-TOOLS")
        start = pin_family._git_show(ROOT, K11_START, "src/awigos/body/vmx.c")
        if start is None:
            self.skipTest("SKIP NO-GIT")
        sz = lambda o: [int(x) for x in subprocess.run(["size", o], capture_output=True).stdout.decode().split("\n")[1].split()[:3]]
        statics = lambda o: sorted(re.findall(r"^[0-9a-f]+ ([0-9a-f]+) ([bBdD]) (\S+)$", subprocess.run(["nm", "-S", o], capture_output=True).stdout.decode(), re.M))
        for form, defs in (("lab", []), ("stick", ["-DSHELL_ON_STICK"])):
            base, base_o = self.objects(start, "k11base-" + form, defs)
            off, _o = self.objects(self.vmx, "k11off-" + form, defs + [K11_OFF, K24_OFF])
            self.assertEqual(off, base, form + ": UNDER THE LAB WORD THE OBJECT IS THE START COMMIT'S, BYTE FOR BYTE")
            on, on_o = self.objects(self.vmx, "k11on-" + form, defs)
            self.assertNotEqual(on, base)
            self.assertEqual(statics(on_o), statics(base_o), form + ": no static datum, the same sizes")
            a, b = sz(on_o), sz(base_o)
            self.assertEqual((a[1], a[2]), (b[1], b[2]), form + ": data and bss as at the start")
            self.assertGreater(a[0], b[0], "the part is text")
            sys.stderr.write("K11 SIZES vmx.o %s start %s now %s (text data bss)\n" % (form, b, a))

    # ── the two windows' readers, each able to fail ──
    def test_the_two_controller_reader_reads_the_kept_window_against_itself_green_and_a_line_added_or_a_kind_changed_red(self):
        if not os.path.exists(K11_KEPT_TWO):
            self.skipTest("SKIP NO-KEPT-WINDOW")
        kept = _read(K11_KEPT_TWO)
        probs, size_kinds, _v = k11_two_problems(kept, kept)
        self.assertEqual((probs, size_kinds), ([], []), "the kept window read against itself")
        self.assertIn("BOX-PCI: passed over", kept, "the kept window holds the 'passed over' line the reader admits")
        added = kept.replace("BOX-PCI-WINDOW:", "BOX-PCI-LIST: first=0x8000 headers=3 end=0x803c (x)\nBOX-PCI-WINDOW:", 1)
        self.assertNotEqual(added, kept)
        self.assertTrue(k11_two_problems(added, kept)[0], "a list line added: red")
        other = re.sub(r"^(BOX-PCI-IRQ:.*)$", lambda m: m.group(1) + " x", kept, count=1, flags=re.M)
        self.assertNotEqual(other, kept)
        self.assertTrue(k11_two_problems(other, kept)[0], "any other kind that differs: red")
        win = re.sub(r"^(BOX-PCI-WINDOW:.*)$", lambda m: m.group(1) + " x", kept, count=1, flags=re.M)
        self.assertTrue(k11_two_problems(win, kept)[0], "the window line changed (a widened size): red")
        shifted = re.sub(r"^(BOX-FRAMES:.*)$", lambda m: m.group(1) + " shifted=1", kept, count=1, flags=re.M)
        self.assertNotEqual(shifted, kept)
        self.assertEqual(k11_two_problems(shifted, kept)[:2], ([], ["BOX-FRAMES"]), "a size kind that moves is read apart and named, never red")

    def test_the_one_controller_reader_is_k8s_own_and_a_list_line_is_red(self):
        if not os.path.exists(K11_KEPT_ONE):
            self.skipTest("SKIP NO-KEPT-WINDOW")
        kept = _read(K11_KEPT_ONE)
        self.assertEqual(k11_one_problems(kept, kept)[:2], ([], []))
        added = kept.replace("BOX-PCI-WINDOW:", "BOX-PCI-LIST: first=0x8000 headers=3 end=0x803c (x)\nBOX-PCI-WINDOW:", 1)
        self.assertNotEqual(added, kept)
        self.assertTrue(k11_one_problems(added, kept)[0])
        self.assertEqual(k11_one_problems(kept, kept)[0], k8_one_problems(kept, kept)[0], "the same comparer, nothing looser")

    def test_the_key_reader_can_fail(self):
        sent = "SENDER-STUB"
        self.assertEqual(k11_key_problems("", sent, 3), ["the sender's lines are absent"], "no sender lines: red")

    def test_the_windows_are_guest_classes_in_their_own_tags_the_two_controller_one_on_the_lab_build_with_k8s_word_the_one_controller_on_the_product_build(self):
        src = _read(os.path.abspath(__file__))
        for name in ("k11two", "k11one"):
            self.assertIn('@guest_window("%s")' % name, src)
        two = src[src.index("def _k11_two_window():"):src.index("def _k11_one_window():")]
        one = src[src.index("def _k11_one_window():"):src.index('@guest_window("k11two")')]
        self.assertIn("machine=K8_MACHINE", two)
        self.assertIn('fault = NOLINE + " " + K8_FIRST', two)
        self.assertNotIn("machine=", one.split("b = boot(")[1].split("\n")[0], "the one-controller window runs the road's own machine")
        self.assertIn("fault = NOLINE\n", one, "and the product build, no lab word of the part")
        self.assertNotIn("PLANT_SH1_K11", two + one, "no lab word of this part in either window: the lines are the product's")

    def test_the_windows_ask_the_boot_for_the_machine_the_word_and_the_keys_and_read_their_verdicts_on_the_kept_serials(self):
        from unittest import mock
        if not (os.path.exists(K11_KEPT_ONE) and os.path.exists(K11_KEPT_TWO)):
            self.skipTest("SKIP NO-KEPT-WINDOW")
        kept = {K11_TAGS["one"]: _read(K11_KEPT_ONE), K11_TAGS["two"]: _read(K11_KEPT_TWO)}
        sent_of = lambda text: re.search(r" sent (KEYS-SENT.*)$", text.split("\n", 1)[0]).group(1).replace(" | ", "\n") + "\n"
        asked = []

        def fake_boot(tag, klass, keys, standing=True, fault=NOLINE, edits=(), pause=PAUSE_S, first=FIRST_WAIT_S, wait_s=None, sender=None, machine=None):
            asked.append(dict(tag=tag, klass=klass, n=len(keys), fault=fault, pause=pause, wait_s=wait_s, machine=machine))
            return {"serial": kept[tag], "sent": sent_of(kept[tag]), "ended": "marker", "elapsed": 100.0}
        evid = os.path.join(self.tmp, "evid")
        with mock.patch.object(sys.modules[__name__], "boot", fake_boot), mock.patch.dict(os.environ, {"AWIGOS_P5K_EVID": evid}):
            probs, _t = _k11_two_window()
            self.assertEqual(probs, [], "the kept K8 paced window read as the K11 two-controller window: green")
            a = asked[-1]
            self.assertEqual((a["tag"], a["klass"], a["n"], a["pause"], a["machine"], a["fault"]), (K11_TAGS["two"], "ProgramK200M", K3_KEYS, 0.5, K8_MACHINE, NOLINE + " " + K8_FIRST))
            self.assertEqual(a["wait_s"], paced_ceiling(distinct_keys_of_n(K3_KEYS), 0.5))
            probs, _t = _k11_one_window()
            self.assertEqual(probs, [], "the kept K8 one-controller window read as the K11 one-controller window: green")
            a = asked[-1]
            self.assertEqual((a["tag"], a["klass"], a["n"], a["machine"], a["fault"]), (K11_TAGS["one"], "ProgramK200M", K3_KEYS, None, NOLINE))
            for tag in K11_TAGS.values():
                self.assertTrue(os.path.exists(os.path.join(evid, "serial-%s.txt" % tag)), tag)
                self.assertIn("VERDICT: GREEN", _read(os.path.join(evid, "table-%s.txt" % tag)))
            # each reader able to fail: a key lost in the sends, a list line added
            kept[K11_TAGS["two"]] = kept[K11_TAGS["two"]].replace("BOX-PCI-WINDOW:", "BOX-PCI-LIST: first=0x8000 headers=3 end=0x803c (x)\nBOX-PCI-WINDOW:", 1)
            self.assertTrue(_k11_two_window()[0], "a list line in the lab's window: red")
            kept[K11_TAGS["one"]] = re.sub(r"^K 7$", "", kept[K11_TAGS["one"]], count=1, flags=re.M)
            self.assertNotEqual(kept[K11_TAGS["one"]], _read(K11_KEPT_ONE))
            self.assertTrue(_k11_one_window()[0], "a key line missing: red")
