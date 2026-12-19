# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: test · OS-architecture vocabulary as in the seL4/Xen/gVisor literature (a body that starts its one program from a compiled-in start script, a build define, a held
# serial line, one count line, a stick image, a mark). NON-GOAL: no offensive capability. Built and booted in the lab guest's nested qemu only (never on real hardware, never a host kernel load); the host half compiles the part's own
# functions with the host's compiler and drives them, builds the body's objects, and reads the source. Validated by reading, by building, by the family's cut, and by the lab guest's boots. Full declaration: SCOPE-STATEMENT.md.
"""AWIG-SH1-S3B-THE-SHELL-AS-THE-BODYS-ONE-PROGRAM-ON-THE-STICK-V2 (planning/exec/AWIG-SH1-S3B-THE-SHELL-AS-THE-BODYS-ONE-PROGRAM-ON-THE-STICK-V2.md; the stick's one program, second text).

THE ONE CLAIM: THE COMPUTER THAT THE STICK STARTS RUNS THE SHELL AS THE BODY's ONE PROGRAM, THE BOXED LINUX BESIDE IT, AND WHILE THE SHELL RUNS THE SERIAL LINE AND THE SCREEN HOLD THE SHELL's LINES AND NO OTHER.
One compiled-in start script under one build define (SHELL_ON_STICK) calls the shell's own start and holds no logic of the shell. At the one choke point of the serial line (serial_putc) every byte but the program's own is held from the
body's last line before the program until its end, and one line, SITTING-HELD, counts what was held. With the define unset every kept build is byte-equal. No typed size and no typed hash of a made output stands in this file.

  HOST HALF   the mark and the family's cut over the part's lines; the script's text; the chain; the switch; the hold's sites by their text; the hold's own functions (serial.c) compiled with the host's compiler and driven (the COM1
              bytes and the screen bytes, the count line, the second end, the plant); the objects of the four edited units compiled with the body's flags, define unset equal to the same file with the part's lines cut, define set different;
              the span checker of the boot, each check shown able to fail.
  GUEST HALF  (guest-gated; one boot at a time under the shared guard; AWIGOS_S3B_CLASSES names the windows: kept, stick, plants) the kept builds old and new, the stick made by the one command with --shell --box over one commit
              (the image kept OUTSIDE this repository), its one boot with the keys sent by the qemu monitor, and the two plant boots.
"""
import difflib
import hashlib
import importlib.util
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

import pin_family  # noqa: E402  (the family's one cut)

BODY = os.path.join(ROOT, "src", "awigos", "body")
MARK = "sh1_s3b"
START = "fe495de78"      # the commit the part started from
MEM_MIB = 640            # the boot's own -m (P5T's and P5K's value: the box's 128 MiB, the sealed image, the tree, the Python run's peak and the body's frames, with room)
NOLINE = "SCENARIO_P3M4B_NO_LINE"   # the one lab flag of the cell (P5K's route): the controller's interrupt-line byte read as 0xff
CTRL = "-device nec-usb-xhci,msix=off -device usb-kbd"
GSCRATCH = "<HOME>/s3b-scratch"
IMG_DIR = os.environ.get("AWIGOS_S3B_IMG", "/tmp/claude-1000/s3b/img")      # the stick images stay OUTSIDE this repository (archi board :10948)
MAKE_STICK = os.path.join(ROOT, "tools", "probe", "make-stick.sh")
BOOT_BASE_S = 900        # the boot to the shell's first screen, with room (the shell's start took 148 s in S0's boot)
SPAN_MASK = re.compile(r"^(started in|time:)")
# SH1-K15 (archi :11440 (e)): the body names the first byte the keyboard controller gives, ONCE, through the program's pass, so the line stands inside the span; the span check drops that one line before its line-for-line compare and checks it apart (at most one, its form whole)
KBD_FIRST = re.compile(r"^KBD-FIRST: the first byte from the keyboard controller is 0x[0-9a-f]{2} \(status 0x[0-9a-f]{2}\): it opens (the shell's road|nothing)$")
FILES = ("enclosure.c", "serial.c", "serve.c", "idt.c", "body.h")


def _own_cut(src):
    """src without the regions of THIS part's mark (and the blank line after each) and without any line that carries the mark; the marks of later parts are left in (pin_family.beside cuts them too: right for a text compare, wrong for an object compare where a later part's product code stands in both units)."""
    cut = re.sub(r"/\* %s BEGIN.*?/\* %s END \*/\n\n" % (MARK, MARK), "", src, flags=re.S)
    return "\n".join(ln for ln in cut.split("\n") if not re.search(r"%s\b" % MARK, ln))


SINGLES = {"enclosure.c": 4, "serial.c": 7, "serve.c": 5, "idt.c": 1, "body.h": 0}
REGIONS = {"enclosure.c": 1, "serial.c": 1, "serve.c": 0, "idt.c": 0, "body.h": 1}


def _read(path):
    with open(path, encoding="utf-8") as f:
        return f.read()


def _bytes(path):
    with open(path, "rb") as f:
        return f.read()


def _git_show(rel, commit=START):
    t = pin_family._git_show(ROOT, commit, rel)
    if t is None:
        raise unittest.SkipTest("SKIP NO-GIT: the commit is not in this checkout")
    return t


def _flags():
    """the body's own compile flags, read from build.sh (the one line `CFLAGS="..."`), with the include folder named."""
    line = [ln for ln in _read(os.path.join(BODY, "build.sh")).split("\n") if ln.startswith("CFLAGS=")][0]
    return line[len('CFLAGS="'):-1].replace("-I$SRCDIR", "-I" + BODY).split()


FORMS = {
    "plain": ['-DWORKER_IMG_SHA256HEX="00"'],
    "gate": ['-DWORKER_IMG_SHA256HEX="00"', "-DPROVER_PRESENT", "-DDYNAMIC_FLOOR", "-DINTERP_FLOOR", '-DSEALED_IMG_SHA256HEX="00"', "-DGATE_ON_BODY"],
    "ledger": ['-DWORKER_IMG_SHA256HEX="00"', "-DPROVER_PRESENT", "-DDYNAMIC_FLOOR", "-DINTERP_FLOOR", "-DGATE_ON_BODY", "-DLEDGER_ON_BODY", '-DSEALED_IMG_SHA256HEX="00"'],
}


# ═══════════════════ THE TEXT CHECKS (pure: each is shown able to fail below) ═══════════════════
def marked_singles(text):
    return [ln for ln in text.split("\n") if ln.rstrip().endswith("/* %s */" % MARK) and "/* %s BEGIN" % MARK not in ln]


def script_of(enclosure_text):
    """the compiled-in script's text, as the C string constant spells it: the quoted pieces of g_shell_script joined and unescaped."""
    m = re.search(r"static const char g_shell_script\[\] =\n(.*?);\n", enclosure_text, re.S)
    if not m:
        return None
    pieces = re.findall(r'^\s*"((?:[^"\\]|\\.)*)"\s*$', m.group(1), re.M)
    return "".join(pieces).encode("ascii").decode("unicode_escape")


def script_problems(script):
    """the script holds the paths, the argv, the call and the end, and no logic of the shell and no test run."""
    probs = []
    if script is None:
        return ["no g_shell_script"]
    for need in ("sys.dont_write_bytecode = True", '"/rec/experiment/shell"', "import shell", "shell.main([", '"/rec/experiment/shell/shell.py"', '"/rec/experiment/shell/copy"', '"--keys"',
                 "sys.stdout.flush()", "sys.stderr.flush()", "os._exit(rc)"):
        if need not in script:
            probs.append("the script lacks %s" % need)
    for word in ("unittest", "runmod", "tempfile", "mkdir", "sha256", "hashlib", "open(", "def ", "for ", "while ", "if ", "try:"):
        if word in script:
            probs.append("the script holds %r" % word)
    if len(script.strip().split("\n")) > 9:
        probs.append("the script is longer than nine lines")
    return probs


def chain_problems(enclosure_text):
    """the chain gains `#elif defined(SHELL_ON_STICK)` and its args line between the BRIDGE branch and LEDGER_ON_BODY's, both ending the mark."""
    m = re.search(r"#elif defined\(BRIDGE\)\n    args\[4\] = g_bridge_script;[^\n]*\n"
                  r"#elif defined\(SHELL_ON_STICK\)[ ]+/\* sh1_s3b \*/\n    args\[4\] = g_shell_script;[ ]+/\* sh1_s3b \*/\n"
                  r"#elif defined\(LEDGER_ON_BODY\)\n    args\[4\] = g_ledger_script;", enclosure_text)
    return [] if m else ["the chain's two lines are not between the BRIDGE branch and the LEDGER_ON_BODY branch"]


def sites_problems(enclosure, serve, idt, serial):
    """the hold's sites by their text, each under the mark (and under the define by body.h's one region): begin, the pass around each of the program's two write loops, the end at exit_group, the end after the run returns, the end before a ring-0 fault's lines."""
    probs = []
    if not re.search(r'serial_puts\("FLOOR3C-HANDOVER: entry=0x"\); serial_puthex64\(target\);\n    serial_puts\(" ld_base=0x"\); serial_puthex64\(g_dyn_ld_base\); serial_puts\("\\n"\);\n'
                     r'    sh1_s3b_hold_begin\(\);   /\* sh1_s3b \*/\n\n    g_serve_phase = 1;', enclosure):
        probs.append("the begin does not stand after the HANDOVER line and before the program's first entry")
    if not re.search(r"    g_sched_on = 0;\n    sh1_s3b_hold_end\(\);   /\* sh1_s3b \*/\n    if \(g_guest_standing\) \{ sh1_p5t_leave\(\); \}", enclosure):
        probs.append("the end after the run returns does not stand before P5T's leave")
    for loop in (r"            for \(uint64_t i = 0; i < a2; i\+\+\) \{ serial_putc\(ub\[i\]\); \}\n",
                 r"                    for \(uint64_t i = 0; i < blen; i\+\+\) \{ serial_putc\(ub\[i\]\); \}\n"):
        ind = re.match(r" *", loop).group(0).replace("\\", "")
        if not re.search(re.escape(ind) + r"sh1_s3b_pass\(1\);   /\* sh1_s3b \*/\n" + loop + re.escape(ind) + r"sh1_s3b_pass\(0\);   /\* sh1_s3b \*/\n", serve):
            probs.append("the pass is not turned on before and off after the loop %s" % loop.strip()[:40])
    if serve.count("serial_putc(") != 2:
        probs.append("serve.c holds %d calls of serial_putc, not the program's two loops" % serve.count("serial_putc("))
    m = re.search(r"g_serve_exited = 1;\n        sh1_s3b_hold_end\(\);[ ]+/\* sh1_s3b \*/\n        if \(g_dyn_fs_on\) \{.{0,700}?FRAME-POOL-FREE-AT-EXIT", serve, re.S)
    if not m:
        probs.append("the end does not stand at exit_group before the test of g_dyn_fs_on and the FRAME-POOL lines")
    if not re.search(r"body_longjmp\(g_active_ctx, 2\);\n.*?\n        \}\n(?:        /\*.*?\*/\n)?        sh1_s3b_hold_end\(\);   /\* sh1_s3b \*/\n        serial_puts\(\"EXC: vector=0x\"\);", idt, re.S):
        probs.append("the end does not stand in idt.c after the worker-fault return and before the EXC lines")
    body = serial[serial.index("void serial_putc(char c) {"):]
    body = body[:body.index("\n}\n")]
    if "g_sh1_s3b_hold && !g_sh1_s3b_pass" not in body or body.index("g_sh1_s3b_hold && !g_sh1_s3b_pass") > body.index("outb(COM1, (uint8_t)c);"):
        probs.append("the hold does not stand before the COM1 write")
    if body.index("outb(COM1, (uint8_t)c);") > body.index("console_putc(c);"):
        probs.append("the COM1 write does not stand before the screen mirror")
    return probs


def span_of(serial):
    """the lines between the body's last line before the program (FLOOR3C-HANDOVER) and the count line (SITTING-HELD), or None."""
    lines = serial.replace("\r", "").split("\n")
    h = [i for i, ln in enumerate(lines) if ln.startswith("FLOOR3C-HANDOVER:")]
    s = [i for i, ln in enumerate(lines) if ln.startswith("SITTING-HELD:")]
    if len(h) != 1 or len(s) != 1 or s[0] < h[0]:
        return None
    return lines[h[0] + 1:s[0]]


_HEX64 = re.compile(r"\b[0-9a-f]{64}\b")
_TIME = re.compile(r"\d{4}-\d\d-\d\d[T ]\d\d:\d\d:\d\d\S*")


def _mask(ln):
    return _TIME.sub("T", _HEX64.sub("H", ln))


def host_lines(text):
    """the host sitting's lines (A0-host-sitting.txt): the header line dropped, the lines of time dropped, a time stamp and a 64-hex digest masked."""
    out = [ln for ln in text.replace("\r", "").split("\n") if not ln.startswith("# A0-host-sitting")]
    while out and out[-1] == "":
        out.pop()
    return [_mask(ln) for ln in out if not SPAN_MASK.match(ln)]


def span_problems(serial, host_text):
    """THE SPAN CHECKER (A2 (iv)): between FLOOR3C-HANDOVER and SITTING-HELD every line is a line of the shell and the span equals the host sitting line for line, the lines of time aside; no GCON, no BOX line, no body line."""
    probs = []
    span = span_of(serial)
    if span is None:
        return ["the serial holds no single FLOOR3C-HANDOVER line before a single SITTING-HELD line"]
    for ln in span:
        for bad in ("GCON: ", "BOX", "FLOOR3", "FRAME-POOL", "ATA:", "BODYFS:", "EXC:"):
            if bad in ln:
                probs.append("a line that is not the shell's stands inside the window: %r" % ln[:80])
    first = [ln for ln in span if ln.startswith("KBD-FIRST: ")]
    if len(first) > 1 or (first and not KBD_FIRST.match(first[0])):
        probs.append("the span holds a 'KBD-FIRST: ' line that is not once and whole: %r" % [ln[:120] for ln in first])
    got = [_mask(ln) for ln in span if not SPAN_MASK.match(ln) and not ln.startswith("KBD-FIRST: ")]
    while got and got[-1] == "":
        got.pop()
    want = host_lines(host_text)
    if got != want:
        d = [x for x in difflib.unified_diff(want, got, "host", "boot", lineterm="", n=0)][:12]
        probs.append("the span is not the host sitting line for line: %r" % d)
    return probs


def held_of(serial):
    m = re.findall(r"^SITTING-HELD: lines=0x([0-9a-f]{8}) bytes=0x([0-9a-f]{8})$", serial.replace("\r", ""), re.M)
    return [(int(a, 16), int(b, 16)) for a, b in m]


def boot_problems(serial, host_text, sha):
    """THE ONE ACCEPTANCE's verdict (A2 (iv)): the segment's digest, the worker's declared digest, the box before the program, the span, ONE count line with lines above 0, then the body's lines after the program."""
    probs = []
    s = serial.replace("\r", "")
    if not re.search(r"^SEGMENT-DIGEST: .*\bOK\b", s, re.M):
        probs.append("no SEGMENT-DIGEST ... OK line")
    if "GUEST-DECLARED: standing sha256=%s equal" % sha not in s:
        probs.append("no GUEST-DECLARED line equal to the worker's digest")
    b, h = s.find("BOX-START"), s.find("FLOOR3C-HANDOVER:")
    if b < 0 or h < 0 or b > h:
        probs.append("BOX-START does not stand before FLOOR3C-HANDOVER")
    probs += span_problems(serial, host_text)
    held = held_of(s)
    if len(held) != 1 or held[0][0] <= 0 or held[0][1] <= 0:
        probs.append("SITTING-HELD is %r, not once with lines above 0" % (held,))
    lines = s.split("\n")
    at = [i for i, ln in enumerate(lines) if ln.startswith("SITTING-HELD:")]
    if at and not (at[0] + 1 < len(lines) and lines[at[0] + 1].startswith("FRAME-POOL-FREE-AT-EXIT:")):
        probs.append("FRAME-POOL-FREE-AT-EXIT is not the first line after SITTING-HELD")
    if at and "BOX-TURNS:" not in "\n".join(lines[at[0]:]):
        probs.append("no BOX-TURNS line (P5T's leave) after the program")
    return probs


def plant_hold_problems(serial):
    """PLANT (1): the hold not begun: box lines stand inside the window and no count above 0."""
    s = serial.replace("\r", "")
    h, e = s.find("FLOOR3C-HANDOVER:"), s.find("FRAME-POOL-FREE-AT-EXIT:")
    inside = s[h:e] if 0 <= h < e else ""
    probs = []
    if "GCON: " not in inside:
        probs.append("no GCON line inside the window")
    if any(a > 0 for a, _b in held_of(s)):
        probs.append("a count above 0 stands")
    return probs


def plant_fault_problems(serial):
    """PLANT (EXC term): a ring-0 fault inside the window: SITTING-HELD first, then the EXC lines on the line."""
    s = serial.replace("\r", "")
    a, e = s.find("SITTING-HELD:"), s.find("EXC: vector=0x")
    probs = []
    if a < 0 or e < 0 or a > e:
        probs.append("the SITTING-HELD line does not stand before the EXC line (SITTING-HELD at %d, EXC at %d)" % (a, e))
    if not held_of(s) or held_of(s)[0][0] <= 0:
        probs.append("no count above 0")
    return probs


# ═══════════════════════════ HOST HALF ═══════════════════════════
class TestTheMarkAndTheCut(unittest.TestCase):
    """THE GUARDS in the family pin's own form: every line the part adds stands under its own mark, in pure additions; the cut shows what the part started from."""

    def test_the_mark_follows_p5k_and_is_the_familys_last(self):
        self.assertEqual(pin_family.FAMILY.index(MARK), pin_family.FAMILY.index("sh1_p5k") + 1)

    def test_each_body_file_cut_of_the_mark_equals_the_start_text_cut_of_it(self):
        for rel in FILES:
            r = "src/awigos/body/" + rel
            self.assertEqual(pin_family.beside(_read(os.path.join(ROOT, r)), MARK), pin_family.beside(_git_show(r), MARK), r)

    def test_no_base_line_of_the_five_files_is_removed_or_changed(self):
        for rel in FILES:
            r = "src/awigos/body/" + rel
            old, new = _git_show(r).split("\n"), _read(os.path.join(ROOT, r)).split("\n")
            ops = [op for op in difflib.SequenceMatcher(None, old, new, autojunk=False).get_opcodes() if op[0] != "equal"]
            self.assertTrue(all(op[0] == "insert" for op in ops), "%s: %r" % (rel, [op for op in ops if op[0] != "insert"][:3]))

    def test_each_file_carries_its_marked_lines_and_regions_and_no_other_file_carries_the_mark(self):
        for rel in FILES:
            text = _read(os.path.join(BODY, rel))
            self.assertEqual(len(marked_singles(text)), SINGLES[rel], rel)
            self.assertEqual(text.count("/* %s BEGIN" % MARK), REGIONS[rel], rel)
            self.assertEqual(text.count("/* %s END */\n\n" % MARK), REGIONS[rel], rel + ": a region ends with its mark and one blank line")
        for rel in sorted(os.listdir(BODY)):
            if rel not in FILES and rel != "build.sh" and rel.endswith((".c", ".h", ".S")):
                self.assertNotRegex(_read(os.path.join(BODY, rel)), r"sh1_s3b\b", rel)
        self.assertEqual(len([ln for ln in _read(os.path.join(BODY, "build.sh")).split("\n") if "# sh1_s3b" in ln]), 2)

    def test_plant_a_line_outside_the_mark_or_under_a_foreign_mark_reds_the_cut(self):
        for rel, anchor in (("serve.c", "        sh1_s3b_hold_end();                /* sh1_s3b */\n"), ("idt.c", "        sh1_s3b_hold_end();   /* sh1_s3b */\n")):
            text = _read(os.path.join(BODY, rel))
            self.assertIn(anchor, text)
            for planted in (text.replace(anchor, anchor.replace("/* sh1_s3b */", "")), text.replace(anchor, anchor.replace("sh1_s3b */", "sh1_s3z */"))):
                self.assertNotEqual(pin_family.beside(planted, MARK), pin_family.beside(_git_show("src/awigos/body/" + rel), MARK), rel)


class TestTheScriptAndTheChainAndTheSwitch(unittest.TestCase):
    def setUp(self):
        self.enc = _read(os.path.join(BODY, "enclosure.c"))

    def test_the_script_holds_the_paths_the_argv_the_call_and_the_end_and_nothing_of_a_test_run(self):
        script = script_of(self.enc)
        self.assertEqual(script_problems(script), [])
        self.assertTrue(script.startswith("import sys\n"))

    def test_a_mutant_script_that_holds_unittest_or_a_logic_word_reds_the_check(self):
        script = script_of(self.enc)
        for extra in ("import unittest\n", "import tempfile\n", "os.mkdir('/rec/tmp')\n", "x = hashlib.sha256()\n", "if True:\n"):
            self.assertNotEqual(script_problems(script + extra), [], extra)
        self.assertNotEqual(script_problems(script.replace('"--keys"', '"--no"')), [])

    def test_the_script_sits_in_one_region_under_the_define(self):
        i = self.enc.index("/* sh1_s3b BEGIN")
        j = self.enc.index("/* sh1_s3b END */")
        region = self.enc[i:j]
        self.assertIn("#if defined(SHELL_ON_STICK)\nstatic const char g_shell_script[] =", region)
        self.assertEqual(region.count("g_shell_script[]"), 1)

    def test_the_chain_takes_two_marked_lines_between_the_bridge_branch_and_the_ledger_branch(self):
        self.assertEqual(chain_problems(self.enc), [])
        self.assertNotEqual(chain_problems(self.enc.replace("#elif defined(SHELL_ON_STICK)", "#elif defined(XSHELL_ON_STICK)")), [])

    def test_the_switch_is_two_new_marked_lines_of_build_sh_and_no_base_line_moves(self):
        bs = _read(os.path.join(BODY, "build.sh"))
        marked = [ln for ln in bs.split("\n") if "# sh1_s3b" in ln]
        self.assertEqual(len(marked), 2)
        lines = bs.split("\n")
        i, k = lines.index(marked[0]), lines.index(marked[1])
        self.assertEqual(lines[i - 1], 'if [ -n "$GRANT" ]; then LEDGER=1; NET_WORKER=1; fi')
        self.assertTrue(marked[0].startswith('if [ -n "${SHELL_ON_STICK:-}" ]; then LEDGER=1; fi'))
        self.assertLess(i, lines.index('LEDGER="${LEDGER:-}"'), "the line that sets LEDGER sits before the block is entered (reading (1) of board :10986)")
        self.assertIn("-DLEDGER_ON_BODY", lines[k - 1])
        self.assertTrue(marked[1].strip().startswith('if [ -n "${SHELL_ON_STICK:-}" ]; then PROVER_DEF="$PROVER_DEF -DSHELL_ON_STICK"; fi'))
        self.assertGreater(k, lines.index('LEDGER="${LEDGER:-}"'))
        base = _git_show("src/awigos/body/build.sh").split("\n")
        self.assertEqual([ln for ln in lines if "# sh1_s3b" not in ln and not ln.startswith("# sh1_k27:")], base)      # AWIG-SH1-K27: the four marked lines of the licence block are no base line moved
        self.assertEqual(subprocess.run(["bash", "-n", os.path.join(BODY, "build.sh")], capture_output=True).returncode, 0)

    def test_the_stick_command_builds_with_the_switch_under_shell_only_and_its_old_line_stands(self):
        ms = _read(MAKE_STICK)
        self.assertIn("SHELL_ON_STICK=1 LEDGER=1 bash body/build.sh body", ms)
        for ln in ms.split("\n"):
            if "SHELL_ON_STICK" in ln:
                self.assertTrue(ln.lstrip().startswith("#") or "SHELL_ON_STICK=1 LEDGER=1 bash body/build.sh body" in ln, ln)
        self.assertEqual(ms.count("SHELL_ON_STICK=1 LEDGER=1 bash body/build.sh body"), 1)
        self.assertEqual(ms.count("\"${SSH[@]}\" \"cd '$GD/clean/src/awigos' && LEDGER=1 bash body/build.sh body '$GD/out' > '$GD/out.log' 2>&1\" \\\n"), 1, "the old line stands byte for byte in the else branch")
        i = ms.index("SHELL_ON_STICK=1 LEDGER=1 bash body/build.sh body")
        self.assertIn('if [ -n "$SHELLTREE" ]; then', ms[max(0, i - 400):i])
        self.assertEqual(subprocess.run(["bash", "-n", MAKE_STICK], capture_output=True).returncode, 0)

    def test_no_new_line_of_the_command_ends_in_a_guard_tag(self):
        old = _git_show("tools/probe/make-stick.sh")
        tag = "# " + "GUARD:"
        self.assertEqual(sorted(ln for ln in _read(MAKE_STICK).split("\n") if tag in ln), sorted(ln for ln in old.split("\n") if tag in ln))


class TestTheHoldSites(unittest.TestCase):
    def setUp(self):
        self.t = [_read(os.path.join(BODY, n)) for n in ("enclosure.c", "serve.c", "idt.c", "serial.c")]

    def test_every_site_stands_where_the_design_puts_it(self):
        self.assertEqual(sites_problems(*self.t), [])

    def test_plant_the_pass_taken_off_the_second_write_loop_reds_the_site_check(self):
        enc, serve, idt, serial = self.t
        a = "                    sh1_s3b_pass(1);   /* sh1_s3b */\n"
        b = "                    sh1_s3b_pass(0);   /* sh1_s3b */\n"
        self.assertIn(a, serve)
        self.assertNotEqual(sites_problems(enc, serve.replace(a, "").replace(b, ""), idt, serial), [])
        self.assertNotEqual(sites_problems(enc, serve.replace(b, ""), idt, serial), [])

    def test_plant_each_other_site_taken_away_reds_the_site_check(self):
        enc, serve, idt, serial = self.t
        self.assertNotEqual(sites_problems(enc.replace("    sh1_s3b_hold_begin();   /* sh1_s3b */\n", ""), serve, idt, serial), [])
        self.assertNotEqual(sites_problems(enc.replace("    sh1_s3b_hold_end();   /* sh1_s3b */\n", ""), serve, idt, serial), [])
        self.assertNotEqual(sites_problems(enc, serve.replace("        sh1_s3b_hold_end();                /* sh1_s3b */\n", ""), idt, serial), [])
        self.assertNotEqual(sites_problems(enc, serve, idt.replace("        sh1_s3b_hold_end();   /* sh1_s3b */\n", ""), serial), [])
        self.assertNotEqual(sites_problems(enc, serve, idt, serial.replace("    if (g_sh1_s3b_hold && !g_sh1_s3b_pass) {", "    if (0) {")), [])

    def test_the_end_at_exit_group_stands_before_the_test_of_the_dynamic_filesystem_so_it_runs_on_every_build(self):
        serve = self.t[1]
        i = serve.index("sh1_s3b_hold_end();")
        self.assertLess(i, serve.index("if (g_dyn_fs_on) {", i))
        self.assertLess(i, serve.index("FRAME-POOL-FREE-AT-EXIT", i))

    def test_serial_putc_keeps_the_com1_write_before_the_mirror_and_no_closing_brace_at_a_line_start_inside_it(self):
        serial = self.t[3]
        body = serial[serial.index("void serial_putc(char c) {"):]
        body = body[:body.index("\n}\n")]
        self.assertLess(body.index("outb(COM1, (uint8_t)c);"), body.index("console_putc(c);"))
        self.assertLess(body.index("g_sh1_s3b_hold"), body.index("outb(COM1"))

    def test_every_caller_of_serial_putc_outside_serial_c_is_listed_and_the_program_s_bytes_pass_by_the_two_loops_only(self):
        callers = {}
        for n in sorted(os.listdir(BODY)):
            if n.endswith(".c") and n != "serial.c":
                c = len(re.findall(r"\bserial_putc\(", _read(os.path.join(BODY, n))))
                if c:
                    callers[n] = c
        self.assertEqual(callers["serve.c"], 2)
        self.assertEqual(sorted(callers), ["bodyfs.c", "clkcheck.c", "diskcheck.c", "enclosure.c", "kmain.c", "net.c", "serve.c", "vmx.c"], "a new caller of the choke point is read first: does it carry the program's own bytes?")


# ═══════════════ THE HOLD'S OWN FUNCTIONS (serial.c) COMPILED WITH THE HOST'S COMPILER AND DRIVEN ═══════════════
DRIVER_C = r'''
#include <stdint.h>
#include <stdio.h>
#include <string.h>
#include "body.h"
static char com1[16384]; static int ncom;
static char scr[16384]; static int nscr;
void h_outb(uint16_t port, uint8_t v) { if (port == 0x3F8) { com1[ncom++] = (char)v; } }
void console_putc(char c) { scr[nscr++] = c; }
static void dump(const char *tag, const char *b, int n) {
    printf("%s ", tag);
    for (int i = 0; i < n; i++) { if (b[i] == '\r') printf("\\r"); else if (b[i] == '\n') printf("\\n"); else putchar(b[i]); }
    printf("\n");
}
int main(int argc, char **argv) {
    for (int i = 1; i < argc; i++) {
        const char *a = argv[i];
        if (!strcmp(a, "B")) { sh1_s3b_hold_begin(); }
        else if (!strcmp(a, "E")) { sh1_s3b_hold_end(); }
        else if (!strcmp(a, "P1")) { sh1_s3b_pass(1); }
        else if (!strcmp(a, "P0")) { sh1_s3b_pass(0); }
        else if (a[0] == 's' && a[1] == ':') { serial_puts(a + 2); }
        else if (a[0] == 'c' && a[1] == ':') { serial_putc(a[2]); }
        else if (a[0] == 'x' && a[1] == ':') { serial_puthex32((uint32_t)strtoul(a + 2, 0, 16)); }
    }
    dump("COM1", com1, ncom);
    dump("SCREEN", scr, nscr);
    return 0;
}
'''


def _driver(define, plant=None):
    """serial.c with its two port functions swapped for recorders (the file's text, otherwise whole), compiled with the host's compiler beside a small driver."""
    d = tempfile.mkdtemp(prefix="s3b-hold-")
    text = _read(os.path.join(BODY, "serial.c"))
    a = text.index("static inline void outb(")
    b = text.index("void serial_init(void)")
    text = text[:a] + ("extern void h_outb(uint16_t port, uint8_t val);\nstatic inline void outb(uint16_t port, uint8_t val) { h_outb(port, val); }\n"
                       "static inline uint8_t inb(uint16_t port) { (void)port; return 0x20; }\n\n") + text[b:]
    with open(os.path.join(d, "serial_host.c"), "w") as f:
        f.write(text.replace('#include "body.h"', '#include "%s/body.h"' % BODY))
    with open(os.path.join(d, "driver.c"), "w") as f:
        f.write(DRIVER_C.replace('#include "body.h"', '#include "%s/body.h"' % BODY).replace("#include <string.h>", "#include <string.h>\n#include <stdlib.h>"))
    defs = (["-DSHELL_ON_STICK"] if define else []) + (["-D%s" % plant] if plant else [])
    r = subprocess.run(["gcc", "-O1", "-Wall", "-Wextra", "-Werror", "-Wno-unused-function", "-I" + BODY] + defs + ["-o", os.path.join(d, "drv"), os.path.join(d, "serial_host.c"), os.path.join(d, "driver.c")], capture_output=True)
    assert r.returncode == 0, r.stderr.decode()
    return d


def _drive(d, *steps):
    r = subprocess.run([os.path.join(d, "drv")] + list(steps), capture_output=True, timeout=30)
    assert r.returncode == 0, r.stderr
    out = r.stdout.decode()
    return re.search(r"^COM1 (.*)$", out, re.M).group(1), re.search(r"^SCREEN (.*)$", out, re.M).group(1)


class TestTheHoldDriven(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if not shutil.which("gcc"):
            raise unittest.SkipTest("SKIP NO-GCC")
        cls.on = _driver(True)
        cls.off = _driver(False)
        cls.noh = _driver(True, "PLANT_SH1_S3B_NO_HOLD")

    @classmethod
    def tearDownClass(cls):
        for d in (cls.on, cls.off, cls.noh):
            shutil.rmtree(d, ignore_errors=True)

    def test_a_held_line_goes_to_neither_the_line_nor_the_screen_and_the_programs_line_goes_to_both_in_order(self):
        com, scr = _drive(self.on, "s:BODY before\n", "B", "s:BOX x\n", "P1", "s:hello\n", "P0", "s:GCON y\n", "P1", "s:world\n", "P0", "E", "s:after\n")
        self.assertEqual(com, "BODY before\\r\\nhello\\r\\nworld\\r\\nSITTING-HELD: lines=0x00000002 bytes=0x0000000f\\r\\nafter\\r\\n")
        self.assertEqual(scr, com, "the screen mirrors every byte of the line")

    def test_the_count_line_prints_once_and_the_second_end_and_an_end_with_no_begin_print_nothing(self):
        com, _s = _drive(self.on, "B", "s:a\n", "E", "E", "E")
        self.assertEqual(com.count("SITTING-HELD"), 1)
        com, _s = _drive(self.on, "E", "s:b\n", "E")
        self.assertNotIn("SITTING-HELD", com)

    def test_the_hex_prints_and_single_bytes_are_held_and_counted_too(self):
        com, _s = _drive(self.on, "B", "x:deadbeef", "c:q", "c:\n", "E")
        self.assertEqual(com, "SITTING-HELD: lines=0x00000001 bytes=0x0000000a\\r\\n")

    def test_the_begin_starts_with_the_pass_off_and_the_counts_at_zero(self):
        com, _s = _drive(self.on, "B", "P1", "B", "s:z\n", "E")
        self.assertEqual(com, "SITTING-HELD: lines=0x00000001 bytes=0x00000003\\r\\n")

    def test_with_the_define_unset_every_byte_passes_and_the_calls_are_empty_statements(self):
        com, scr = _drive(self.off, "B", "s:BOX\n", "P1", "s:x\n", "P0", "E")
        self.assertEqual(com, "BOX\\r\\nx\\r\\n")
        self.assertEqual(scr, com)

    def test_plant_the_hold_not_begun_lets_every_byte_pass_and_prints_no_count(self):
        com, _s = _drive(self.noh, "B", "s:GCON: y\n", "E")
        self.assertEqual(com, "GCON: y\\r\\n")


class TestThePlantsFiringPoint(unittest.TestCase):
    """the EXC plant (PLANT_SH1_S3B_FAULT_IN_WINDOW) fires at the first pass off AFTER a byte was held, so the count line it makes is above 0; before that it does not fire."""

    @classmethod
    def setUpClass(cls):
        if not shutil.which("gcc"):
            raise unittest.SkipTest("SKIP NO-GCC")
        cls.d = _driver(True, "PLANT_SH1_S3B_FAULT_IN_WINDOW")

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.d, ignore_errors=True)

    def _rc(self, *steps):
        return subprocess.run([os.path.join(self.d, "drv")] + list(steps), capture_output=True, timeout=30).returncode

    def test_the_first_pass_off_with_nothing_held_does_not_fire_and_the_one_after_a_held_byte_does(self):
        self.assertEqual(self._rc("B", "P1", "s:the first screen\n", "P0"), 0)
        self.assertEqual(self._rc("B", "P1", "s:the first screen\n", "P0", "s:GCON: x\n", "P1", "s:next\n", "P0"), -4, "SIGILL: the ud2 stands at that pass off")
        self.assertEqual(self._rc("B", "s:GCON: x\n", "P1", "s:next\n", "P0"), -4, "held bytes before the first write: the first pass off fires")


class TestTheObjects(unittest.TestCase):
    """A2 (i)'s host half: the four edited units with the define unset equal the same file with the part's lines cut; with it set they differ; no warning names the part's own symbols."""

    @classmethod
    def setUpClass(cls):
        if not (shutil.which("gcc") and shutil.which("nm")):
            raise unittest.SkipTest("SKIP NO-GCC")
        cls.d = tempfile.mkdtemp(prefix="s3b-obj-")
        cls.full, cls.cut = os.path.join(cls.d, "full"), os.path.join(cls.d, "cut")
        for dst in (cls.full, cls.cut):
            shutil.copytree(BODY, dst, ignore=shutil.ignore_patterns("__pycache__"))
        for rel in FILES:
            p = os.path.join(cls.cut, rel)
            with open(p, "w", encoding="utf-8") as f:
                f.write(_own_cut(_read(os.path.join(BODY, rel))))      # the part's OWN regions and lines alone: a later part's product code stays in both units (AWIG-SH1 K7, mgr's mechanical delta)

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.d, ignore_errors=True)

    def _cc(self, tree, unit, form, extra=()):
        flags = [("-I" + tree) if f.startswith("-I") else f for f in _flags()]
        out = os.path.join(self.d, "%s-%s-%s-%d.o" % (os.path.basename(tree), unit, form, len(extra)))
        r = subprocess.run(["gcc"] + flags + FORMS[form] + list(extra) + ["-c", os.path.join(tree, unit + ".c"), "-o", out], capture_output=True)
        self.assertEqual(r.returncode, 0, r.stderr.decode()[-600:])
        return out, r.stderr.decode()

    def test_with_the_define_unset_each_edited_unit_is_byte_equal_to_the_unit_with_the_parts_lines_cut(self):
        for form in FORMS:
            for unit in ("serial", "idt", "enclosure", "serve"):
                a, _w = self._cc(self.full, unit, form)
                b, _w2 = self._cc(self.cut, unit, form)
                self.assertEqual(_bytes(a), _bytes(b), "%s %s" % (form, unit))

    def test_with_the_define_set_each_edited_unit_differs_and_no_warning_names_the_parts_symbols_but_the_unused_ledger_script(self):
        for unit in ("serial", "idt", "enclosure", "serve"):
            a, _w = self._cc(self.full, unit, "ledger")
            b, warn = self._cc(self.full, unit, "ledger", ("-DSHELL_ON_STICK",))
            self.assertNotEqual(_bytes(a), _bytes(b), unit)
            for ln in warn.split("\n"):
                if "warning" in ln:
                    self.assertTrue("sh1_s3b" not in ln and "g_shell_script" not in ln and "SITTING" not in ln, ln)

    def test_the_hold_s_state_is_four_words_of_serial_o_and_no_other_object_names_them(self):
        b, _w = self._cc(self.full, "serial", "ledger", ("-DSHELL_ON_STICK",))
        nm = subprocess.run(["nm", b], capture_output=True).stdout.decode()
        for w in ("g_sh1_s3b_hold", "g_sh1_s3b_pass", "g_sh1_s3b_lines", "g_sh1_s3b_bytes"):
            self.assertRegex(nm, r" b %s\n" % w)
        for unit in ("serve", "enclosure", "idt"):
            o, _w = self._cc(self.full, unit, "ledger", ("-DSHELL_ON_STICK",))
            self.assertNotIn("g_sh1_s3b_", subprocess.run(["nm", o], capture_output=True).stdout.decode())

    def test_the_default_build_defines_none_of_the_parts_symbols(self):
        for unit in ("serial", "idt", "enclosure", "serve"):
            o, _w = self._cc(self.full, unit, "ledger")
            self.assertNotIn("sh1_s3b", subprocess.run(["nm", o], capture_output=True).stdout.decode(), unit)


class TestTheSpanChecker(unittest.TestCase):
    """the verdict of the boot, each check shown able to fail on a made serial (the plant (6): a GCON line placed inside the window)."""
    HOST = "# A0-host-sitting.txt: a made text\nFIRST LINE\n  more:     3\nstarted in 1.5 s\n> end\ntime: 0.100 s\n"
    SHA = "ab" * 32

    def serial(self, extra_inside=(), held="SITTING-HELD: lines=0x00000009 bytes=0x000000c8", after=("FRAME-POOL-FREE-AT-EXIT: 0x0000ffff", "FRAME-POOL-FREE-LOWWATER: 0x0000fff0", "BOX-TURNS: turns=4")):
        head = ["SEGMENT-DIGEST: core=00 OK", "GUEST-DECLARED: standing sha256=%s equal" % self.SHA, "BOX-START: x", "FLOOR3C-HANDOVER: entry=0x01 ld_base=0x02"]
        span = ["FIRST LINE", "  more:     3", "started in 148.2 s", "> end", "time: 0.220 s"] + list(extra_inside)
        return "\r\n".join(head + span + [held] + list(after)) + "\r\n"

    def test_a_good_serial_passes(self):
        self.assertEqual(boot_problems(self.serial(), self.HOST, self.SHA), [])

    def test_plant_a_gcon_line_inside_the_window_reds_the_span_checker(self):
        for line in ("GCON: login:", "BOX-STAMP: x", "ATA: EXPIRED op=write", "BODYFS: REFUSED entry=tmp"):
            self.assertNotEqual(boot_problems(self.serial((line,)), self.HOST, self.SHA), [], line)

    def test_a_missing_or_zero_count_a_doubled_one_and_a_wrong_first_line_after_it_red_the_verdict(self):
        self.assertNotEqual(boot_problems(self.serial(held="SITTING-HELD: lines=0x00000000 bytes=0x00000000"), self.HOST, self.SHA), [])
        self.assertNotEqual(boot_problems(self.serial(held="FRAME-POOL-X"), self.HOST, self.SHA), [])
        self.assertNotEqual(boot_problems(self.serial(after=("BOX-TURNS: turns=4", "FRAME-POOL-FREE-AT-EXIT: 0x1")), self.HOST, self.SHA), [])
        self.assertNotEqual(boot_problems(self.serial(after=("FRAME-POOL-FREE-AT-EXIT: 0x1",)), self.HOST, self.SHA), [])

    def test_a_different_shell_line_a_missing_digest_line_and_a_box_after_the_handover_red_the_verdict(self):
        self.assertNotEqual(boot_problems(self.serial().replace("FIRST LINE", "OTHER LINE"), self.HOST, self.SHA), [])
        self.assertNotEqual(boot_problems(self.serial().replace("equal", "NOT"), self.HOST, self.SHA), [])
        self.assertNotEqual(boot_problems(self.serial().replace("BOX-START: x\r\nFLOOR3C-HANDOVER", "FLOOR3C-HANDOVER").replace("> end\r\n", "> end\r\nBOX-START: y\r\n"), self.HOST, self.SHA), [])

    def test_the_lines_of_time_and_a_stamp_or_a_digest_are_masked_in_the_compare_and_nothing_else(self):
        self.assertEqual(span_problems(self.serial(), self.HOST), [])
        self.assertNotEqual(span_problems(self.serial().replace("  more:     3", "  more:     4"), self.HOST), [])

    def test_the_two_plant_verdicts_read_a_hold_not_begun_and_a_fault_in_the_window(self):
        planted = self.serial(("GCON: x",), held="SITTING-HELD: lines=0x00000000 bytes=0x00000000")
        self.assertEqual(plant_hold_problems(planted), [])
        self.assertNotEqual(plant_hold_problems(self.serial()), [])
        ok = self.serial(after=("EXC: vector=0x00000006 err=0x00000000 rip=0x0000000000100000",))
        self.assertEqual(plant_fault_problems(ok), [])
        self.assertNotEqual(plant_fault_problems(ok.replace("SITTING-HELD", "SITTING-HELP")), [])
        bad = "EXC: vector=0x00000006 err=0x0\r\n" + self.serial()
        self.assertNotEqual(plant_fault_problems(bad), [])


class TestSuiteEntryAndTheBootGuard(unittest.TestCase):
    def test_suite_classes_names_this_module_once_tree_bound(self):
        import suite_classes
        name = os.path.splitext(os.path.basename(__file__))[0]
        self.assertEqual(suite_classes.SUITE_CLASSES[name], (suite_classes.TREE_BOUND, "enclosure.c"))
        self.assertEqual(_read(os.path.join(HERE, "suite_classes.py")).count('"%s"' % name), 1)

    def test_the_boot_guard_census_names_this_module_s_one_boot_function(self):
        text = _read(os.path.join(HERE, "test_c7_maint_body_boot_guard.py"))
        self.assertEqual(text.count('"%s"' % os.path.splitext(os.path.basename(__file__))[0]), 1)


# ═══════════════ AWIG-SH1-K9: WHERE NO KEY CAN REACH THE SHELL, THE SCREEN SAYS SO AND WHY, IN ONE LINE ═══════════════
# The part's own mark is sh1_k9 (the family's last). Its text checks stand beside the sh1_s3b ones above; its host driver compiles the part's one region of serve.c with the host's compiler; its guest half boots the stick three times.
K9 = "sh1_k9"
K9_START = "e49617d51"      # SH1-K8's landed commit: the commit this part started from
K9_FILES = ("vmx.c", "serve.c", "body.h")
K12_OFF = "-DPLANT_SH1_K12_OFF"      # SH1-K12's lab word: its lines stand under the stick's word, so this part's stick compares against SH1-K8's commit take it with K9's own off word
K11_OFF = "-DPLANT_SH1_K11_OFF"      # SH1-K11's lab word: its lines are in vmx.c under no stick word, so the compares of this part against SH1-K8's commit leave them out
K24_OFF = "-DPLANT_SH1_K24_OFF"      # SH1-K24 stands in vmx.c under the stick's word: its three lines are no part of this unit, so the stick compare of vmx against SH1-K8's commit takes the word
K14_OFF = "-DPLANT_SH1_K14_OFF"      # SH1-K14's lab word: its lines stand under LEDGER_ON_BODY, which the stick's build and the key road's lab build both carry, so every compare of this part against SH1-K8's commit that builds the ledger form takes it
K9_HEAD = "No key can reach the shell: "
K9_CASE = {1: "the box did not start", 2: "no USB controller answers", 3: "the worker ended"}
K9_REGION = re.compile(r"/\* sh1_k9 BEGIN.*?/\* sh1_k9 END \*/\n\n", re.S)


def k9_region(serve_text):
    """the part's one region of serve.c (BEGIN to END), or None."""
    m = K9_REGION.search(serve_text)
    return m.group(0) if m else None


def k9_marked(text):
    return [ln for ln in text.split("\n") if re.search(r"sh1_k9\b", ln)]


def k9_sites_problems(vmx, serve, body):
    """the part's lines by their text: vmx.c's keeps at their six print sites and the lab word, serve.c's one keep at the bring-up and the three calls of the line in the read, body.h's one region under the stick's word."""
    probs = []
    keeps = [ln for ln in vmx.split("\n") if "sh1_k9_keep(" in ln]
    if len(keeps) != 5 or not all(re.search(r"/\* sh1_k9 \*/\s*$", ln) for ln in keeps):
        probs.append("vmx.c holds %d lines that call sh1_k9_keep (five lines here and one in serve.c make the six keeps), each ending its mark" % len(keeps))
    for name, pat in (("none()", r'static void none\(const char \*why\) \{\n    sh1_k9_keep\(1, why\);[ ]+/\* sh1_k9 \*/\n    serial_puts\("BOX: none \("\);'),
                      ("BOX: FAIL", r'    if \(fail\) \{\n        sh1_k9_keep\(1, fail\);[ ]+/\* sh1_k9 \*/\n        serial_puts\("BOX: FAIL \("\);'),
                      ("the controller not presented", r'    if \(!x->present\) \{\n        if \(!x->nvme\) \{ sh1_k9_keep\(2, x->why \? x->why : "unknown"\); \}[ ]+/\* sh1_k9 \*/\n        serial_puts\("BOX-PCI: not presented: "\);'),
                      ("no controller found", r'    if \(!x->seen && x == &L->pcx\) \{ sh1_k9_keep\(2, "no USB controller on bus 0"\); \}[ ]+/\* sh1_k9 \*/\n    if \(!x->seen\) \{ return; \}'),
                      ("the stop print", r'        sh1_k9_keep\(\(lnx && LNX\(\)->stopwin\) \|\| stopped \? 3 : 0, \(lnx && LNX\(\)->stopwin\) \? "no guest exit for the stop window" : stopped\);[ ]+/\* sh1_k9 \*/\n        if \(lnx && LNX\(\)->stopwin\) \{ serial_puts\("BOX: guest stopped \(no guest exit for "')):
        if not re.search(pat, vmx):
            probs.append("vmx.c: the keep of %s does not stand where the design puts it" % name)
    if not re.search(r"#ifdef PLANT_SH1_K9_END_WORKER[ ]+/\* sh1_k9 \*/\n[ ]+\{ stopped = \"a lab word ends the worker\"; break; \}[ ]+/\* sh1_k9 \*/\n#endif[ ]+/\* sh1_k9 \*/\n[ ]+if \(on_exit_lnx\(L, basic_reason\)\)", vmx):
        probs.append("vmx.c: the lab word does not end the worker at the exit before on_exit_lnx's branch")
    if not re.search(r'        serial_puts\("BOX: none \(no frames for the run\'s own stack\)\\n"\);\n        sh1_k9_keep\(1, "no frames for the run\'s own stack"\);[ ]+/\* sh1_k9 \*/\n        h->finished = 1;', serve):
        probs.append("serve.c: the keep of the bring-up's own none line does not stand where the design puts it")
    m = re.search(r"int sh1_p5k_read0\(.*?\n}\n/\* sh1_p5k END \*/", serve, re.S)
    rd = m.group(0) if m else ""
    order = [r"if \(a0 != 0 \|\| !g_guest_standing\) \{ return 0; \}\n    #ifdef SH1_K9_ON[ ]+/\* sh1_k9 \*/\n    sh1_k9_say\(SH1_K9_DECLINE, !h->alive && k->count == 0, k->ready\);[ ]+/\* sh1_k9 \*/\n    #endif[ ]+/\* sh1_k9 \*/\n    if \(!h->alive && k->count == 0\) \{ return 0; \}",
             r"k->reading = 1;\n    #ifdef SH1_K9_ON[ ]+/\* sh1_k9 \*/\n    sh1_k9_say\(SH1_K9_FIRST, 1, k->ready\);[ ]+/\* sh1_k9 \*/\n    #endif[ ]+/\* sh1_k9 \*/\n    while \(k->count == 0 && sh1_p5t_turn\(h\)\) \{ \}",
             r"k->reading = 0;\n    #ifdef SH1_K9_ON[ ]+/\* sh1_k9 \*/\n    sh1_k9_say\(SH1_K9_END, k->count == 0, k->ready\);[ ]+/\* sh1_k9 \*/\n    #endif[ ]+/\* sh1_k9 \*/\n    if \(k->count == 0\) \{ sh1_p5t_finish\(h\); \*ans = 0; return 1; \}"]
    for i, pat in enumerate(order):
        if not re.search(pat, rd):
            probs.append("serve.c: call %d of the line in sh1_p5k_read0 does not stand where the design puts it" % (i + 1))
    reg = k9_region(serve)
    if reg is None:
        probs.append("serve.c: no sh1_k9 region")
    else:
        if not re.search(r"\n#ifdef SH1_K9_ON\n", reg) or not reg.rstrip().endswith("#endif\n/* sh1_k9 END */"):
            probs.append("serve.c: the region does not stand whole under SH1_K9_ON")
        if "serial_putc" in reg:
            probs.append("serve.c: the region names serial_putc")
        a, b = reg.index("sh1_s3b_pass(1);"), reg.index("sh1_s3b_pass(0);")
        if not (a < reg.index("serial_puts(b);") < b) or reg.count("serial_puts(") != 1:
            probs.append("serve.c: the line is not written once through serial_puts between the pass on and the pass off")
        if reg.index("sh1_s3b_pass(0);") > reg.index("SH1_K9_HALT();"):
            probs.append("serve.c: the stop does not stand after the pass is turned off")
    if not re.search(r"#if defined\(SHELL_ON_STICK\) && !defined\(PLANT_SH1_K9_OFF\)\n#define SH1_K9_ON 1\nvoid sh1_k9_keep\(uint32_t cs, const char \*why\);[^\n]*\n#else\n#define sh1_k9_keep\(cs, why\) \(\(void\)0\)\n#endif\n/\* sh1_k9 END \*/", body):
        probs.append("body.h: the one declaration does not stand under the stick's word and not under PLANT_SH1_K9_OFF, with an empty statement elsewhere")
    return probs


class TestK9TheMarkAndTheCut(unittest.TestCase):
    """the part's guards in the family pin's form: every line it adds stands under its own mark, in pure additions to SH1-K8's text."""

    def test_the_mark_follows_k8_in_the_family_and_later_parts_stand_after_it(self):
        self.assertIn(K9, pin_family.FAMILY)      # SH1-K11 and SH1-K12 are the family's last now: this part's place is read by what it follows
        self.assertEqual(pin_family.FAMILY.index(K9), pin_family.FAMILY.index("sh1_k8") + 1)

    def test_each_file_cut_of_the_mark_equals_the_start_text_cut_of_it(self):
        for rel in K9_FILES:
            r = "src/awigos/body/" + rel
            self.assertEqual(pin_family.beside(_read(os.path.join(ROOT, r)), K9), pin_family.beside(_git_show(r, K9_START), K9), r)

    def test_no_base_line_of_the_three_files_is_removed_or_changed(self):
        for rel in K9_FILES:
            r = "src/awigos/body/" + rel
            old, new = _git_show(r, K9_START).split("\n"), _read(os.path.join(ROOT, r)).split("\n")
            ops = [op for op in difflib.SequenceMatcher(None, old, new, autojunk=False).get_opcodes() if op[0] != "equal"]
            self.assertTrue(all(op[0] == "insert" for op in ops), "%s: %r" % (rel, [op for op in ops if op[0] != "insert"][:3]))

    def test_no_other_file_of_the_body_carries_the_mark(self):
        for rel in sorted(os.listdir(BODY)):
            if rel not in K9_FILES and rel.endswith((".c", ".h", ".S")):
                self.assertNotRegex(_read(os.path.join(BODY, rel)), r"sh1_k9\b", rel)
        self.assertNotRegex(_read(os.path.join(BODY, "build.sh")), r"sh1_k9\b")

    def test_every_site_stands_where_the_design_puts_it(self):
        self.assertEqual(k9_sites_problems(*[_read(os.path.join(BODY, n)) for n in K9_FILES]), [])

    def test_plant_a_keep_taken_away_or_a_call_of_the_line_moved_reds_the_site_check(self):
        vmx, serve, body = [_read(os.path.join(BODY, n)) for n in K9_FILES]
        for ln in [ln for ln in vmx.split("\n") if "sh1_k9_keep(" in ln]:
            self.assertNotEqual(k9_sites_problems(vmx.replace(ln + "\n", ""), serve, body), [], ln)
        for ln in [ln for ln in serve.split("\n") if "sh1_k9_say(" in ln and ln.rstrip().endswith("/* sh1_k9 */")]:
            self.assertNotEqual(k9_sites_problems(vmx, serve.replace(ln + "\n", ""), body), [], ln)
        self.assertNotEqual(k9_sites_problems(vmx, serve.replace("sh1_s3b_pass(0);\n    SH1_K9_HALT();", "SH1_K9_HALT();\n    sh1_s3b_pass(0);"), body), [])
        self.assertNotEqual(k9_sites_problems(vmx, serve, body.replace("#else\n#define sh1_k9_keep(cs, why) ((void)0)\n", "#else\n")), [])

    def test_the_lab_word_stands_under_its_own_ifdef_alone_and_each_of_its_lines_carries_the_mark(self):
        vmx = _read(os.path.join(BODY, "vmx.c")).split("\n")
        at = [i for i, ln in enumerate(vmx) if "PLANT_SH1_K9_END_WORKER" in ln]
        self.assertEqual(len(at), 1)
        self.assertTrue(vmx[at[0]].startswith("#ifdef PLANT_SH1_K9_END_WORKER"))
        self.assertTrue(all(re.search(r"/\* sh1_k9 \*/\s*$", ln) for ln in vmx[at[0]:at[0] + 3]))
        self.assertEqual(vmx[at[0] + 2].split()[0], "#endif")


# ═══════════════ THE PART'S REGION COMPILED WITH THE HOST'S COMPILER AND DRIVEN ═══════════════
K9_DRIVER_C = r'''
#include <stdint.h>
#include <stdio.h>
#include <string.h>
#include <stdlib.h>
static char out[8192]; static int nout, passing, unpassed, halted, nputs;
static void serial_puts(const char *s) { nputs++; if (!passing) { unpassed++; } while (*s) { out[nout++] = *s++; } out[nout] = 0; }
static void sh1_s3b_pass(int on) { passing = on; }
#define SH1_K9_HALT() do { halted++; return; } while (0)
@REGION@
int main(int argc, char **argv) {
    for (int i = 1; i < argc; i++) {
        const char *a = argv[i];
        if (a[0] == 'K') { sh1_k9_keep((uint32_t)atoi(a + 2), strchr(a + 2, ':') + 1); }
        else if (a[0] == 'N') { sh1_k9_keep((uint32_t)atoi(a + 2), 0); }
        else if (a[0] == 'S') { unsigned p, f, r; sscanf(a + 2, "%u:%u:%u", &p, &f, &r); sh1_k9_say(p, (int)f, r); }
    }
    printf("CS %u\n", (unsigned)g_sh1_k9.cs); printf("WHY %s\n", g_sh1_k9.why); printf("HALTED %d\n", halted); printf("UNPASSED %d\n", unpassed); printf("PUTS %d\n", nputs);
    printf("OUT-BEGIN\n%sOUT-END\n", out);
    return 0;
}
'''


def k9_build(region, extra=()):
    """the region of serve.c in a small host program (the two output functions recorded, the stop a counted return), built under the stick's word; -> the folder holding drv."""
    d = tempfile.mkdtemp(prefix="k9-drv-")
    with open(os.path.join(d, "drv.c"), "w") as f:
        f.write(K9_DRIVER_C.replace("@REGION@", region))
    r = subprocess.run(["gcc", "-O1", "-Wall", "-Wextra", "-Werror", "-Wno-unused-function", "-DSH1_K9_ON"] + list(extra) + ["-o", os.path.join(d, "drv"), os.path.join(d, "drv.c")], capture_output=True)
    assert r.returncode == 0, r.stderr.decode()
    return d


def k9_drive(d, *steps):
    r = subprocess.run([os.path.join(d, "drv")] + list(steps), capture_output=True, timeout=30)
    assert r.returncode == 0, r.stderr
    o = r.stdout.decode()
    got = dict(re.findall(r"^(CS|WHY|HALTED|UNPASSED|PUTS) (.*)$", o, re.M))
    got["OUT"] = re.search(r"OUT-BEGIN\n(.*)OUT-END", o, re.S).group(1)
    return got


class TestK9TheLineDriven(unittest.TestCase):
    """A2 (1) to (3) on the host: the line's form for each case, the reason whole to its 80 bytes and cut with three dots over it, no line where a worker lives, the line also at the end answer after a ready form."""

    @classmethod
    def setUpClass(cls):
        if not shutil.which("gcc"):
            raise unittest.SkipTest("SKIP NO-GCC")
        cls.region = k9_region(_read(os.path.join(BODY, "serve.c")))
        cls.d = k9_build(cls.region)
        cls.WHY = 80      # the keep's own length, read below from the region and never typed twice
        cls.WHY = int(re.search(r"#define SH1_K9_WHY\s+(\d+)u", cls.region).group(1))

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.d, ignore_errors=True)

    def line(self, cs, why, place=3, fire=1, ready=0):
        return k9_drive(self.d, "K:%d:%s" % (cs, why), "S:%d:%d:%d" % (place, fire, ready))

    def test_the_line_for_each_case_reads_the_case_and_the_kept_reason_in_one_line(self):
        for cs, why in ((1, "VMX is not offered by this CPU"), (2, "no USB controller answers: every one found is passed over, its memory decode off"), (3, "a lab word ends the worker")):
            got = self.line(cs, why, place={1: 1, 2: 2, 3: 3}[cs])
            self.assertEqual(got["OUT"], "%s%s (%s).\n" % (K9_HEAD, K9_CASE[cs], why), cs)
            self.assertEqual((got["HALTED"], got["UNPASSED"], got["PUTS"]), ("1", "0", "1"), "one write, through the pass, then the stop")

    def test_a_reason_of_forty_nine_characters_or_more_stands_whole_up_to_the_keep_and_the_line_may_pass_eighty_columns(self):
        for why in ("feature control does not enable VMX outside SMX", "x" * self.WHY):
            self.assertGreaterEqual(len(why), 47)
            got = self.line(1, why, place=1)
            self.assertEqual(got["OUT"], "%s%s (%s).\n" % (K9_HEAD, K9_CASE[1], why))
        self.assertGreater(len(got["OUT"]) - 1, 80, "the line is not cut at 79: it passes 80 characters and wraps on the console")

    def test_a_reason_over_the_keep_is_cut_to_the_keep_and_ends_in_three_dots(self):
        why = "".join(chr(ord("a") + i % 26) for i in range(self.WHY + 30))
        got = self.line(1, why, place=1)
        self.assertEqual(len(got["WHY"]), self.WHY)
        self.assertEqual(got["WHY"], why[:self.WHY - 3] + "...")
        self.assertEqual(got["OUT"], "%s%s (%s).\n" % (K9_HEAD, K9_CASE[1], got["WHY"]))
        self.assertEqual(self.line(1, why[:self.WHY], place=1)["WHY"], why[:self.WHY], "a reason of exactly the keep stands whole")

    def test_the_first_keep_stands_except_that_the_box_that_did_not_start_replaces_a_controller_that_did_not_answer(self):
        self.assertEqual(k9_drive(self.d, "K:2:first", "K:3:second")["CS"], "2")
        self.assertEqual(k9_drive(self.d, "K:2:first", "K:3:second")["WHY"], "first")
        self.assertEqual(k9_drive(self.d, "K:3:first", "K:2:second", "K:1:third")["CS"], "3")
        got = k9_drive(self.d, "K:2:a controller", "K:1:the box")
        self.assertEqual((got["CS"], got["WHY"]), ("1", "the box"))
        got = k9_drive(self.d, "K:1:the box", "K:2:a controller")
        self.assertEqual((got["CS"], got["WHY"]), ("1", "the box"), "a box that did not start is not turned into a controller by a later keep")
        got = k9_drive(self.d, "N:2")
        self.assertEqual((got["CS"], got["WHY"]), ("2", ""), "a null reason is kept as no text")

    def test_where_a_ready_form_was_handed_no_line_is_drawn_for_the_decline_or_the_first_read(self):
        for place, cs in ((1, 1), (2, 2)):
            got = self.line(cs, "why", place=place, ready=1)
            self.assertEqual((got["OUT"], got["HALTED"], got["PUTS"]), ("", "0", "0"), place)
            got = self.line(cs, "why", place=place, ready=0)
            self.assertEqual(got["HALTED"], "1", place)

    def test_no_line_in_a_boot_whose_worker_lives_at_any_place_with_any_kept_case(self):
        for place in (1, 2, 3):
            for ready in (0, 1, 5):
                got = k9_drive(self.d, "K:2:why", "S:%d:0:%d" % (place, ready))
                self.assertEqual((got["OUT"], got["HALTED"]), ("", "0"), (place, ready))
        self.assertEqual(k9_drive(self.d, "S:2:1:0")["HALTED"], "0", "the first read with nothing kept (a healthy boot) draws no line")

    def test_the_worker_that_ended_after_a_ready_form_draws_its_line_and_stops(self):
        got = k9_drive(self.d, "K:3:the program ended", "S:3:1:7")
        self.assertEqual(got["OUT"], "%s%s (the program ended).\n" % (K9_HEAD, K9_CASE[3]))
        self.assertEqual(got["HALTED"], "1")

    def test_the_first_read_draws_the_line_only_where_the_kept_case_is_a_controller_that_did_not_answer(self):
        for cs in (1, 3):
            self.assertEqual(self.line(cs, "why", place=2)["HALTED"], "0", cs)
        self.assertEqual(self.line(2, "why", place=2)["HALTED"], "1")

    def test_an_end_or_a_decline_with_nothing_kept_still_says_so_with_the_fallback_reason(self):
        got = k9_drive(self.d, "S:3:1:0")
        self.assertEqual(got["OUT"], "%s%s (no reason was kept).\n" % (K9_HEAD, K9_CASE[3]))
        got = k9_drive(self.d, "S:1:1:0")
        self.assertEqual(got["OUT"], "%s%s (no reason was kept).\n" % (K9_HEAD, K9_CASE[1]))

    def test_the_line_is_the_kept_case_of_the_first_keep_when_the_box_ends_later(self):
        got = k9_drive(self.d, "K:2:no controller", "K:3:the program ended", "S:3:1:0")
        self.assertEqual(got["OUT"], "%s%s (no controller).\n" % (K9_HEAD, K9_CASE[2]))

    def test_with_the_stick_s_word_unset_or_the_off_word_set_nothing_of_the_part_is_compiled(self):
        """the region and its call lines are under SH1_K9_ON, which body.h defines for the stick's word alone: the object names no symbol of the part in the other forms."""
        for defs, named in ((["-DSHELL_ON_STICK"], True), (["-DSHELL_ON_STICK", "-DPLANT_SH1_K9_OFF"], False), ([], False)):
            d = tempfile.mkdtemp(prefix="k9-off-")
            try:
                with open(os.path.join(d, "o.c"), "w") as f:
                    f.write('#include "body.h"\n%s\n#ifdef SH1_K9_ON\nint use(void) { sh1_k9_say(SH1_K9_END, 1, 0); return 0; }\n#endif\nint other(void) { sh1_k9_keep(1, "x"); return 0; }\n' % self.region)
                r = subprocess.run(["gcc", "-O1", "-Wall", "-Wextra", "-Wno-unused-function", "-I" + BODY] + defs + ["-c", os.path.join(d, "o.c"), "-o", os.path.join(d, "o.o")], capture_output=True)
                self.assertEqual(r.returncode, 0, r.stderr.decode()[-600:])
                nm = subprocess.run(["nm", os.path.join(d, "o.o")], capture_output=True).stdout.decode()
                self.assertEqual("g_sh1_k9" in nm, named, defs)
            finally:
                shutil.rmtree(d, ignore_errors=True)

    def test_plant_the_line_drawn_also_where_a_ready_form_was_handed_reds_the_no_line_case(self):
        bad = self.region.replace("if (place != SH1_K9_END && ready != 0) { return; }", "if (0 && ready != 0) { return; }")
        self.assertNotEqual(bad, self.region)
        d = k9_build(bad)
        try:
            got = k9_drive(d, "K:1:why", "S:1:1:1")
            self.assertEqual(got["HALTED"], "1", "the plant draws a line where a ready form was handed: the host case would see it")
            self.assertEqual(k9_drive(self.d, "K:1:why", "S:1:1:1")["HALTED"], "0", "the real region draws none")
        finally:
            shutil.rmtree(d, ignore_errors=True)

    def test_plant_the_stop_left_out_counts_no_stop_and_the_real_region_counts_one(self):
        bad = self.region.replace("    SH1_K9_HALT();\n", "")
        self.assertNotEqual(bad, self.region)
        d = k9_build(bad)
        try:
            self.assertEqual(k9_drive(d, "K:1:why", "S:1:1:0")["HALTED"], "0", "the plant lets the read go on after the line")
            self.assertEqual(k9_drive(self.d, "K:1:why", "S:1:1:0")["HALTED"], "1")
        finally:
            shutil.rmtree(d, ignore_errors=True)


# ═══════════════ THE OBJECTS: THE OFF WORD GIVES SH1-K8's OBJECTS, BYTE FOR BYTE ═══════════════
class TestK9TheObjects(unittest.TestCase):
    """A2 (4): under PLANT_SH1_K9_OFF the stick's objects equal those of SH1-K8's landed commit; the key road's lab objects (no SHELL_ON_STICK) equal them with SH1-K11's word alone (SH1-K11 is not under the stick's word); the stick's product objects differ and hold the part's one static in serve.o alone."""

    @classmethod
    def setUpClass(cls):
        if not (shutil.which("gcc") and shutil.which("nm") and shutil.which("git")):
            raise unittest.SkipTest("SKIP NO-GCC")
        cls.d = tempfile.mkdtemp(prefix="k9-obj-")
        cls.start, cls.now = os.path.join(cls.d, "start"), os.path.join(cls.d, "now")
        r = subprocess.run(["git", "-C", ROOT, "archive", K9_START, "src/awigos/body"], capture_output=True, timeout=120)
        if r.returncode != 0:
            shutil.rmtree(cls.d, ignore_errors=True)
            raise unittest.SkipTest("SKIP NO-GIT: the commit is not in this checkout")
        os.makedirs(cls.start)
        subprocess.run(["tar", "-x", "-C", cls.start], input=r.stdout, check=True)
        cls.start = os.path.join(cls.start, "src", "awigos", "body")
        shutil.copytree(BODY, cls.now, ignore=shutil.ignore_patterns("__pycache__"))

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.d, ignore_errors=True)

    def _cc(self, tree, unit, form, extra=()):
        """one unit of one tree, built with the body's flags from inside the folder (so the object's file symbol is equal in both trees)."""
        flags = [("-I" + tree) if f.startswith("-I") else f for f in _flags()]
        self.n = getattr(self, "n", 0) + 1
        out = os.path.join(self.d, "%s-%s-%s-%d.o" % ("now" if tree == self.now else "start", unit, form, self.n))
        r = subprocess.run(["gcc"] + flags + FORMS[form] + list(extra) + ["-c", unit + ".c", "-o", out], capture_output=True, cwd=tree)
        self.assertEqual(r.returncode, 0, r.stderr.decode()[-600:])
        return out

    def test_under_the_off_word_the_stick_s_objects_equal_sh1_k8_s_byte_for_byte(self):
        for unit in ("vmx", "serve"):
            a = self._cc(self.start, unit, "ledger", ("-DSHELL_ON_STICK",))
            b = self._cc(self.now, unit, "ledger", ("-DSHELL_ON_STICK", "-DPLANT_SH1_K9_OFF", K11_OFF, K12_OFF, K14_OFF, K24_OFF))
            self.assertEqual(_bytes(a), _bytes(b), unit)

    def test_the_key_road_s_lab_objects_without_the_stick_s_word_equal_sh1_k8_s_byte_for_byte(self):
        for form in FORMS:
            for unit in ("vmx", "serve"):
                self.assertEqual(_bytes(self._cc(self.start, unit, form)), _bytes(self._cc(self.now, unit, form, (K11_OFF, K14_OFF))), "%s %s" % (form, unit))

    def test_the_stick_s_product_objects_differ_and_only_serve_o_gains_a_static_datum(self):
        def data(o):
            return sorted(ln.split(None, 3)[1:] for ln in subprocess.run(["nm", "-S", o], capture_output=True).stdout.decode().split("\n") if re.match(r"^\S+ \S+ [bBdD] ", ln))
        for unit in ("vmx", "serve"):
            a = self._cc(self.start, unit, "ledger", ("-DSHELL_ON_STICK",))
            b = self._cc(self.now, unit, "ledger", ("-DSHELL_ON_STICK",))
            self.assertNotEqual(_bytes(a), _bytes(b), unit)
        va, vb = self._cc(self.start, "vmx", "ledger", ("-DSHELL_ON_STICK",)), self._cc(self.now, "vmx", "ledger", ("-DSHELL_ON_STICK",))
        self.assertEqual(data(va), data(vb), "vmx.o gains no static datum")
        sa, sb = self._cc(self.start, "serve", "ledger", ("-DSHELL_ON_STICK",)), self._cc(self.now, "serve", "ledger", ("-DSHELL_ON_STICK",))
        added = [d for d in data(sb) if d not in data(sa)]
        self.assertEqual(sorted(d[-1] for d in added), ["g_sh1_k12", "g_sh1_k14", "g_sh1_k9"], "serve.o gains the part's one static (g_sh1_k9) and the ones of SH1-K12 and SH1-K14, later parts, and no other")
        self.assertEqual([d for d in data(sa) if d not in data(sb)], [], "and loses none")

    def test_no_object_but_the_stick_s_product_names_a_symbol_of_the_part(self):
        for unit in ("vmx", "serve"):
            for extra in ((), ("-DSHELL_ON_STICK", "-DPLANT_SH1_K9_OFF")):
                nm = subprocess.run(["nm", self._cc(self.now, unit, "ledger", extra)], capture_output=True).stdout.decode()
                self.assertNotIn("sh1_k9", nm, "%s %r" % (unit, extra))
        self.assertIn("sh1_k9_keep", subprocess.run(["nm", self._cc(self.now, "serve", "ledger", ("-DSHELL_ON_STICK",))], capture_output=True).stdout.decode())

    def test_the_lab_word_gives_the_box_that_ends_the_worker_and_the_product_object_holds_none_of_it(self):
        prod = self._cc(self.now, "vmx", "ledger", ("-DSHELL_ON_STICK",))
        lab = self._cc(self.now, "vmx", "ledger", ("-DSHELL_ON_STICK", "-DPLANT_SH1_K9_END_WORKER"))
        self.assertNotEqual(_bytes(prod), _bytes(lab))
        self.assertNotIn(b"a lab word ends the worker", _bytes(prod))
        self.assertIn(b"a lab word ends the worker", _bytes(lab))


# ═══════════════ THE LAB BOOTS' VERDICT (pure: each check is shown able to fail below) ═══════════════
def k9_boot_problems(serial, host_text, case, reason):
    """A2 (5) to (7): after the shell's first texts ONE line, 'No key can reach the shell: <case> (<reason>).', whole, and nothing after it (the serial's last line)."""
    probs = []
    lines = serial.replace("\r", "").split("\n")
    at = [i for i, ln in enumerate(lines) if ln.startswith(K9_HEAD)]
    if len(at) != 1:
        return ["the line stands %d times, not once" % len(at)]
    i = at[0]
    want = "%s%s (%s)." % (K9_HEAD, case, reason)
    if lines[i] != want:
        probs.append("the line is %r, not %r" % (lines[i], want))
    h = [j for j, ln in enumerate(lines) if ln.startswith("FLOOR3C-HANDOVER:")]
    texts = [ln for ln in host_lines(host_text)]
    texts = texts[:[j for j, ln in enumerate(texts) if ln.startswith("  more:")][0]]     # the shell's first texts: the lines before its count line
    if len(h) != 1 or lines[h[0] + 1:i] != texts:
        probs.append("the line does not stand directly under the shell's first texts")
    if any(ln.strip() for ln in lines[i + 1:]):
        probs.append("a line stands after it: %r" % [ln for ln in lines[i + 1:] if ln.strip()][:2])
    return probs


class TestK9TheLabBootsVerdict(unittest.TestCase):
    """the verdict of the three stick boots, each check shown able to fail on a made serial (the sabotage plants: a line after the line; the line twice; a wrong case; the line not under the first texts)."""
    HOST = "# A0-host-sitting.txt: a made text\nFIRST TEXT\nSECOND TEXT\n  more:     3\nstarted in 1.5 s\n> end\ntime: 0.100 s\n"

    def serial(self, line=None, before=("FIRST TEXT", "SECOND TEXT"), after=(), case=K9_CASE[1], reason="VMX is not offered by this CPU"):
        line = K9_HEAD + case + " (" + reason + ")." if line is None else line
        head = ["BOX: none (%s)" % reason, "BOX-TURNS: turns=0", "FLOOR3C-HANDOVER: entry=0x01 ld_base=0x02"]
        return "\r\n".join(head + list(before) + [line] + list(after)) + "\r\n"

    def verdict(self, s, case=K9_CASE[1], reason="VMX is not offered by this CPU"):
        return k9_boot_problems(s, self.HOST, case, reason)

    def test_a_good_serial_passes_for_each_case(self):
        for case, reason in ((K9_CASE[1], "VMX is not offered by this CPU"), (K9_CASE[2], "no USB controller answers: every one found is passed over, its memory decode off"), (K9_CASE[3], "a lab word ends the worker")):
            self.assertEqual(self.verdict(self.serial(case=case, reason=reason), case, reason), [], case)

    def test_plant_a_line_after_the_line_reds_the_verdict(self):
        """the wait left out: the read answered the end of input, the shell ended and the body's end lines stand after the line."""
        for after in (("SITTING-HELD: lines=0x00000001 bytes=0x00000001",), ("FRAME-POOL-FREE-AT-EXIT: 0x0000ffff",), ("BODY-HALT",)):
            self.assertNotEqual(self.verdict(self.serial(after=after)), [], after)

    def test_a_missing_a_doubled_a_wrong_or_a_misplaced_line_reds_the_verdict(self):
        s = self.serial()
        self.assertNotEqual(self.verdict(s.replace(K9_HEAD, "No key reaches the shell: ")), [])
        self.assertNotEqual(self.verdict(s + K9_HEAD + K9_CASE[1] + " (VMX is not offered by this CPU).\r\n"), [])
        self.assertNotEqual(self.verdict(self.serial(case=K9_CASE[3])), [])
        self.assertNotEqual(self.verdict(self.serial(reason="another reason")), [])
        self.assertNotEqual(self.verdict(self.serial(before=("FIRST TEXT",))), [])
        self.assertNotEqual(self.verdict(self.serial(before=("SECOND TEXT", "FIRST TEXT"))), [])
        self.assertNotEqual(self.verdict(self.serial(line=K9_HEAD + K9_CASE[1] + " (VMX is not offered by this...")), [])


# ═══════════════════════════ GUEST HALF ═══════════════════════════
# The guest half builds and boots only inside the lab guest (EP-00 rule 9), by the one command and the shared guard; AWIGOS_S3B_CLASSES names the window to run (kept, stick, plants); AWIGOS_S3B_HELD=1 says a seat's hold of the
# guest read the memory floor before it started the guest. The module's own text starts the one qemu line below (the form of tests/test_c7_maint_body_boot_guard.py CALLS).
_FACT = {}
_BOOTS = {}
SENDER_PY = """import socket, sys, time, re
sock, ser, limit = sys.argv[1], sys.argv[2], float(sys.argv[3])
codes = {"e": "e", "n": "n", "d": "d", "ret": "ret"}
s = socket.socket(socket.AF_UNIX)
s.connect(sock)
time.sleep(0.3)
s.recv(4096)
s.settimeout(0.05)
def press(k):
    s.send(("sendkey %s\\n" % k).encode())
    time.sleep(0.5)
    try:
        s.recv(4096)
    except Exception:
        pass
def text():
    try:
        return open(ser, errors="replace").read()
    except Exception:
        return ""
t0, sent, state = time.time(), 0, "waits"
while time.time() - t0 < limit:
    t = text()
    if state == "waits":
        if re.search(r"^started in ", t, re.M):
            time.sleep(1.0)
            for k in ("e", "n", "d", "ret"):
                press(k)
            state = "done"
            break
        n = len(re.findall(r"^  more: ", t, re.M))
        if n > sent:
            time.sleep(1.0)
            press("ret")
            sent += 1
            continue
    time.sleep(1)
print("KEYS-SENT waits=%d state=%s" % (sent, state))
"""


def _keep():
    return os.environ.get("AWIGOS_S3B_KEEP") == "1"


def _src_tar(cut):
    """this tree's src as a tar; with `cut` the six files that carry the part's mark are written beside the mark (the part's lines and regions removed)."""
    d = tempfile.mkdtemp(prefix="s3b-src-")
    try:
        shutil.copytree(os.path.join(ROOT, "src"), os.path.join(d, "src"), ignore=shutil.ignore_patterns("__pycache__"))
        if cut:
            for rel in FILES + ("build.sh",):
                p = os.path.join(d, "src", "awigos", "body", rel)
                with open(p, "w", encoding="utf-8") as f:
                    f.write(pin_family.beside(_read(os.path.join(BODY, rel)), MARK))
        return subprocess.run(["tar", "-cf", "-", "-C", d, "src"], capture_output=True, check=True).stdout
    finally:
        shutil.rmtree(d, ignore_errors=True)


def _selected(name):
    sel = os.environ.get("AWIGOS_S3B_CLASSES")
    return sel is None or name in [s.strip() for s in sel.split(",")]


def _p2i():
    import test_c9_p2i_owners_first_boot as m
    return m


def g(cmd, timeout=300, data=None):
    r = _p2i()._ssh(cmd, timeout=timeout, data=data)
    return r.returncode, r.stdout.decode(errors="replace"), r.stderr.decode(errors="replace")


def _mem_wait():
    if os.environ.get("AWIGOS_S3B_HELD") == "1":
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


def _scratch_command(tag, fault):
    """a scratch copy of the command whose build line passes `fault` as build.sh's third argument (ROOT pinned to this repository; never an option of the kept command, ADD59 K10)."""
    text = _read(MAKE_STICK)
    old = "SHELL_ON_STICK=1 LEDGER=1 bash body/build.sh body '$GD/out'"
    assert text.count(old) == 1
    text = text.replace(old, old + " '%s'" % fault)
    lines = text.split("\n")
    at = [i for i, ln in enumerate(lines) if ln.startswith('ROOT="$(cd "$HERE/../.." && pwd)"')]
    assert len(at) == 1
    lines[at[0]] = 'ROOT="%s"' % ROOT
    here = [i for i, ln in enumerate(lines) if ln.startswith('HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"')]
    assert len(here) == 1
    lines[here[0]] = 'HERE="%s/tools/probe"' % ROOT          # (BUILD 1B-2) the scratch copy sits in a temp folder: its companions (tools/probe/stick_copy.py and the others) are the repository's own, beside the kept command
    d = tempfile.mkdtemp(prefix="s3b-cmd-")
    path = os.path.join(d, "make-stick-%s.sh" % tag)
    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))
    return path


def make_stick(tag, fault=NOLINE, commit="HEAD"):
    """the stick by the one command with --shell --box over one commit; the image kept OUTSIDE this repository, the guest's folder kept for the boot (MAKE_STICK_KEEP=1); -> dict with the guest folder, the image's size and sha256."""
    if tag in _FACT:
        return _FACT[tag]
    os.makedirs(IMG_DIR, exist_ok=True)
    out = os.path.join(IMG_DIR, "stick-%s.img" % tag)
    gdir = "%s/%s" % (GSCRATCH, tag)
    tool = MAKE_STICK if fault is None else _scratch_command(tag, fault)
    env = dict(os.environ, MAKE_STICK_GUEST_DIR=gdir, MAKE_STICK_KEEP="1")
    r = subprocess.run(["bash", tool, out, commit, "--shell", "--box"], capture_output=True, timeout=7200, env=env)
    res = {"rc": r.returncode, "out": r.stdout.decode(errors="replace"), "err": r.stderr.decode(errors="replace"), "gdir": gdir, "path": out}
    assert r.returncode == 0, res["err"][-1500:]
    res["size"] = os.path.getsize(out)
    res["sha"] = hashlib.sha256(open(out, "rb").read()).hexdigest()
    _FACT[tag] = res
    return res


def _boot_stick(probe, tag, wait_s, sender_sock=None, cpu="-cpu host", until=None, settle=0):
    """ONE nested KVM boot of the stick `probe` (a path in the guest): P3e's words (-enable-kvm -cpu host, under sudo), OVMF for the UEFI start, the stick as a usb-storage on the plain-MSI controller beside a usb-kbd (P5K's route), the monitor's
    socket for the keys. Under the shared guard (the lock, the pidfile, the own-pid stop). Returns the serial text. AWIG-SH1-K9: `cpu` is the machine line's cpu (default the host's), `until` a pattern to end the boot on (default the boot's own markers) and `settle` the seconds to read on after it."""
    import body_boot_guard as _bbg
    ser = "%s/serial-%s.txt" % (GSCRATCH, tag)
    pidf = "%s/qemu-%s.pid" % (GSCRATCH, tag)
    sock = "%s/mon-%s.sock" % (GSCRATCH, tag)
    qemu = ("qemu-system-x86_64 -enable-kvm %s -display none -no-reboot -m %d -rtc base=utc -bios /usr/share/ovmf/OVMF.fd "
            "-drive if=none,id=stick,format=raw,file=%s %s -device usb-storage,drive=stick,bootindex=0 -monitor unix:%s,server,nowait "
            "-serial file:%s -pidfile %s" % (cpu, MEM_MIB, probe, CTRL, sock, ser, pidf))
    remote = ("mkdir -p %s; sudo -n rm -f %s %s %s; %ssetsid sudo -n timeout --signal=KILL %d %s </dev/null >/dev/null 2>&1 & sleep 2; echo launched"
              % (GSCRATCH, ser, pidf, sock, _bbg.LOCKED, wait_s + 90, qemu))
    g(remote, timeout=60 + _bbg.LOCK_WAIT_S + wait_s)
    t0, state = time.time(), {}
    th = None
    if sender_sock:
        g("cat > %s/sender.py" % GSCRATCH, data=SENDER_PY.encode())
        th = threading.Thread(target=lambda: state.update(sent=g("sudo -n python3 %s/sender.py %s %s %d" % (GSCRATCH, sock, ser, wait_s), timeout=wait_s + 120)[1].strip()), daemon=True)
        th.start()
    ended = "ceiling"
    while time.time() - t0 < wait_s:
        rr = g("grep -aqE '%s' %s 2>/dev/null && echo HIT; true" % (until or "FLOOR3C: (PASS|FAIL)|FLOOR3L: |BODY-HALT|EXC: vector", ser), timeout=30)
        if "HIT" in rr[1]:
            ended = "marker"
            break
        time.sleep(3)
    time.sleep(settle if ended == "marker" else 0)
    time.sleep(2)
    stop = ("_p=$(sudo -n cat %s 2>/dev/null || true); if [ -n \"$_p\" ] && grep -qaF -- %s /proc/$_p/cmdline 2>/dev/null; "
            "then sudo -n kill -9 $_p 2>/dev/null || true; fi; sudo -n rm -f %s; true" % (pidf, pidf, pidf))      # the qemu runs under sudo (P3e's form): its own-pid stop is `sudo -n kill`, else it outlives the boot and holds the guest lock
    serial = g("cat %s 2>/dev/null; %s" % (ser, stop), timeout=120)[1].replace("\r", "")
    if th is not None:
        th.join(timeout=60)
    b = {"serial": serial, "ended": ended, "elapsed": time.time() - t0, "sent": state.get("sent")}
    _BOOTS[tag] = b
    evid = os.environ.get("AWIGOS_S3B_EVID")
    if _keep() and evid:
        os.makedirs(evid, exist_ok=True)
        with open(os.path.join(evid, "serial-%s.txt" % tag), "w") as f:
            f.write("# boot %s: ended=%s elapsed=%.1f s -m %d sent %s\n" % (tag, b["ended"], b["elapsed"], MEM_MIB, b["sent"]))
            f.write(serial)
    sys.stderr.write("S3B-BOOT %s: ended=%s elapsed=%.1f s sent=%r held=%r\n" % (tag, ended, b["elapsed"], b["sent"], held_of(serial)))
    return b


def _host_sitting():
    p = os.environ.get("AWIGOS_S3B_HOSTSIT") or os.path.join(ROOT, "planning", "evidence", "AWIG-SH1-S3B-THE-SHELL-AS-THE-BODYS-ONE-PROGRAM-ON-THE-STICK-V2", "A0-host-sitting.txt")
    return _read(p)


def _worker_sha(res):
    rc, o, e = g("sha256sum %s/out/box-worker.img | cut -d' ' -f1" % res["gdir"])
    assert re.match(r"^[0-9a-f]{64}$", o.strip()), o + e
    return o.strip()


def guest_window(name):
    """the class runs only in its window (AWIGOS_S3B_CLASSES), only when the pinned guest answers, and after the memory floor."""
    def deco(cls):
        @classmethod
        def setUpClass(c):
            if not _selected(name):
                raise unittest.SkipTest("not in this window (AWIGOS_S3B_CLASSES)")
            _p2i()._require_guest()
            _mem_wait()
        cls.setUpClass = setUpClass
        return cls
    return deco


@guest_window("kept")
class TestTheKeptBuildsInTheGuest(unittest.TestCase):
    """A2 (i): every kept build form, old and new, the define unset: every file build.sh writes is equal; (ii) the shell's build holds the script and the count line, the kept ledger build holds neither."""

    FORMS = ({"LEDGER": "1"}, {"INTERP": "1"}, {"INTERP": "1", "GATE": "1"}, {})

    def _build(self, tree, tag, env):
        out = "%s/out-%s" % (GSCRATCH, tag)
        e = " ".join("%s=%s" % kv for kv in sorted(env.items()))
        rc, o, er = g("rm -rf %s && cd %s/src/awigos && %s bash body/build.sh body %s > %s.log 2>&1; echo rc=$?" % (out, tree, e, out, out), timeout=3000)
        assert "rc=0" in o, g("tail -40 %s.log" % out)[1]
        return out

    def test_i_every_kept_form_is_byte_equal_old_and_new_with_the_define_unset(self):
        _p2i()._require_guest()
        base = "%s/seed-base" % GSCRATCH
        new = "%s/seed-new" % GSCRATCH
        for d, cut in ((base, True), (new, False)):
            rc, o, e = g("rm -rf %s && mkdir -p %s" % (d, d))
            tar = _src_tar(cut)
            rc, o, e = g("tar -xf - -C %s" % d, data=tar)
            assert rc == 0, e
        # both trees are this tree's own src; the old one has the part's marked lines and regions cut, so the compare is of the part's effect alone
        for i, env in enumerate(self.FORMS):
            a = self._build(base, "old%d" % i, env)
            b = self._build(new, "new%d" % i, env)
            diff_cmd = "cd %s && for f in $(ls); do case $f in *.log) ;; *) cmp -s %s/$f %s/$f || echo DIFF $f;; esac; done; echo END"
            rc, o, e = g(diff_cmd % (a, a, b))
            diffs = [ln for ln in o.split("\n") if ln.startswith("DIFF")]
            if diffs:
                # a file that differs between old and new is excused ONLY if the OLD tree built a second time differs from the old build in that same file (the build's own run-to-run noise: derived, never typed);
                # a file that is stable between two builds of one tree and differs between old and new is the part's fault
                ctl = self._build(base, "ctl%d" % i, env)
                rc, o2, e = g(diff_cmd % (a, a, ctl))
                noise = set(ln for ln in o2.split("\n") if ln.startswith("DIFF"))
                diffs = [d for d in diffs if d not in noise]
            self.assertEqual(diffs, [], "form %r: %s" % (env, o))

    def test_ii_the_script_and_the_hold_stand_in_the_shell_s_build_only(self):
        _p2i()._require_guest()
        new = "%s/seed-new" % GSCRATCH
        shell = self._build(new, "shell", {"SHELL_ON_STICK": "1"})
        kept = self._build(new, "ledger", {"LEDGER": "1"})
        r1 = g("grep -c 'SITTING-HELD' %s/body.img; grep -c 'shell.main' %s/body.img" % (shell, shell))[1].split()
        r2 = g("grep -c 'SITTING-HELD' %s/body.img; grep -c 'shell.main' %s/body.img" % (kept, kept))[1].split()
        self.assertEqual([x != "0" for x in r1], [True, True])
        self.assertEqual(r2, ["0", "0"])


@guest_window("stick")
class TestTheStickBootsInTheGuest(unittest.TestCase):
    """A2 (iii) and (iv), THE ONE ACCEPTANCE: the stick made by the one command with --shell --box over one commit, booted once with the keys of A0 (9); between FLOOR3C-HANDOVER and SITTING-HELD only the shell's lines."""

    def test_iii_iv_the_sticks_one_boot_shows_the_shell_s_lines_only_and_one_count_line(self):
        res = make_stick("main")
        self.assertGreater(res["size"], 0)
        sys.stderr.write("S3B-STICK size=%d sha256=%s\n" % (res["size"], res["sha"]))
        b = _boot_stick("%s/probe.img" % res["gdir"], "main", BOOT_BASE_S, sender_sock=True)
        self.assertEqual(boot_problems(b["serial"], _host_sitting(), _worker_sha(res)), [])


@guest_window("plants")
class TestThePlantsInTheGuest(unittest.TestCase):
    """THE PLANTS: (1) the hold not begun (PLANT_SH1_S3B_NO_HOLD, the build's third argument of a scratch copy of the command); (the EXC term) a fault inside the window (PLANT_SH1_S3B_FAULT_IN_WINDOW)."""

    def test_plant_1_the_hold_not_begun_shows_gcon_lines_inside_the_window_and_no_count_above_zero(self):
        res = make_stick("p1", NOLINE + " -DPLANT_SH1_S3B_NO_HOLD")
        b = _boot_stick("%s/probe.img" % res["gdir"], "p1", BOOT_BASE_S, sender_sock=True)
        self.assertEqual(plant_hold_problems(b["serial"]), [])
        self.assertNotEqual(boot_problems(b["serial"], _host_sitting(), _worker_sha(res)), [])

    def test_plant_exc_a_ring_0_fault_inside_the_window_shows_the_count_line_and_then_the_exc_lines(self):
        res = make_stick("pexc", NOLINE + " -DPLANT_SH1_S3B_FAULT_IN_WINDOW")
        b = _boot_stick("%s/probe.img" % res["gdir"], "pexc", BOOT_BASE_S, sender_sock=True)
        self.assertEqual(plant_fault_problems(b["serial"]), [])


@guest_window("k9")
class TestTheStickBootsWhereNoKeyCanReachTheShell(unittest.TestCase):
    """A2 (5) to (7): three stick boots, each with its own check (boot_problems needs SITTING-HELD and is not run on them): the CPU without VMX; the stick's one controller passed over (SH1-K8's word); the worker ended by the lab word. Each reads the line and then waits 60 s for a line after it."""
    SETTLE_S = 60

    def _boot(self, tag, fault, cpu, case, reason):
        res = make_stick(tag, fault)
        b = _boot_stick("%s/probe.img" % res["gdir"], tag, BOOT_BASE_S, cpu=cpu, until=K9_HEAD, settle=self.SETTLE_S)
        self.assertEqual(b["ended"], "marker", "the line did not come")
        self.assertEqual(k9_boot_problems(b["serial"], _host_sitting(), case, reason), [])

    def test_5_the_cpu_without_vmx_says_the_box_did_not_start_and_why(self):
        self._boot("k9a", NOLINE, "-cpu host,-vmx", K9_CASE[1], "VMX is not offered by this CPU")

    def test_6_the_one_controller_passed_over_says_no_usb_controller_answers_and_why(self):
        self._boot("k9b", NOLINE + " -DPLANT_SH1_K8_FIRST_DECODE_OFF", "-cpu host", K9_CASE[2], "no USB controller answers: every one found is passed over, its memory decode off")

    def test_7_the_worker_ended_by_the_lab_word_says_so_and_why(self):
        self._boot("k9c", NOLINE + " -DPLANT_SH1_K9_END_WORKER", "-cpu host", K9_CASE[3], "a lab word ends the worker")


def tearDownModule():
    if _FACT or _BOOTS:
        try:
            import body_boot_guard as _bbg
            g("for _pf in $(find %s -name 'qemu*.pid' 2>/dev/null); do _p=$(sudo -n cat $_pf 2>/dev/null); "
              "[ -n \"$_p\" ] && grep -qaF -- $_pf /proc/$_p/cmdline 2>/dev/null && sudo -n kill -9 $_p; done; true" % GSCRATCH, timeout=60)
            if not _keep():
                g(_bbg.remove_own(GSCRATCH, privileged=True), timeout=120)
        except Exception:
            pass


if __name__ == "__main__":
    unittest.main()
