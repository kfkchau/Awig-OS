# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: test · OS-architecture vocabulary as in the seL4/Xen/gVisor literature (a body that reads a keyboard controller's command byte and turns its translation on, a poll paced by its own clock, a start line, a
# stick image). NON-GOAL: no offensive capability. Built and booted in the lab guest's nested qemu only (never on real hardware, never a host kernel load); the host half compiles the part's own functions with the host's compiler against a made controller that takes the
# commands and drives them, builds the body's objects, and reads the source. Validated by reading, by building, by the family's cut, and by the lab guest's boots. Full declaration: SCOPE-STATEMENT.md.
"""AWIG-SH1-K15-ROAD-1-KNOWS-THE-KEYBOARDS-FORM-V3 (planning/exec/AWIG-SH1-K15-ROAD-1-KNOWS-THE-KEYBOARDS-FORM-V3.md; archi board :11440 points (d) to (f), :11451).

THE ONE CLAIM: ROAD 1 KNOWS THE KEYBOARD's FORM. On the stick's build only, where the body wrote the controller's 0xAE, it empties the output buffer, reads the controller's command byte, turns translation on where it is off and reads it back, turns the keyboard's scan on and
reads the answer; the one KBD line names each; where translation does not stand road 1 is closed and the line says so; the first byte the controller gives is named once on the screen with its value.

  HOST HALF   the part's lines by their text (nested at the end of the sh1_k12 region, every line under its gate, the writes to the controller the four of the design); the part's own functions compiled with the host's compiler against a made controller that takes the
              commands (the command byte, translation on, off and turned on, off and staying off, no answer, a full input buffer, the scan's answers, bytes waiting) and driven, each check shown able to fail by a scratch copy of the text; the span check's one named line;
              the objects with PLANT_SH1_K15_OFF equal to the start commit's, byte for byte.
  GUEST HALF  (guest-gated; AWIGOS_K15_CLASSES names the windows: xlate, without) the stick with the lab word that turns translation off, booted with no USB keyboard and an Enter-only sender: with the part the line names the turning on and the act typed on road 1 is
              stored; without the part Enter opens nothing.
"""
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, os.pardir))
if HERE not in sys.path:
    sys.path.append(HERE)

import pin_family  # noqa: E402  (the family's one cut)

BODY = os.path.join(ROOT, "src", "awigos", "body")
SERVE_C = os.path.join(BODY, "serve.c")
K12, K15 = "sh1_k12", "sh1_k15"
K15_START = "53380d3e7"          # the commit this part started from (the last autosync commit before its first edit)
K15_OFF = "-DPLANT_SH1_K15_OFF"
XLATE_OFF = "-DPLANT_SH1_K15_XLATE_OFF"
GATE_OPEN = ("#ifndef PLANT_SH1_K15_OFF   /* sh1_k15 */", "#ifdef PLANT_SH1_K15_XLATE_OFF   /* sh1_k15 */")
GATE_CLOSE = "#endif   /* sh1_k15 */"
IDLE_NO_KEY_S = 150                 # A2 (5): the boot's seconds in which Enter must open nothing (the sender's 120 s after the handover, and the boot to it)
FORMS = {"plain": (), "ledger": ("-DPROVER_PRESENT", "-DDYNAMIC_FLOOR", "-DINTERP_FLOOR", "-DGATE_ON_BODY", "-DLEDGER_ON_BODY", '-DSEALED_IMG_SHA256HEX="00"'), "stick": ("-DSHELL_ON_STICK",)}
FORMS["stick"] = FORMS["ledger"] + ("-DSHELL_ON_STICK",)


def _read(path):
    with open(path, encoding="utf-8") as f:
        return f.read()


def _git_show(rel, commit=K15_START):
    t = pin_family._git_show(ROOT, commit, rel)
    if t is None:
        raise unittest.SkipTest("SKIP NO-GIT: the commit is not in this checkout")
    return t


def _flags():
    """the body's own compile flags, read from build.sh (the one line `CFLAGS="..."`)."""
    line = [ln for ln in _read(os.path.join(BODY, "build.sh")).split("\n") if ln.startswith("CFLAGS=")][0]
    return line[len('CFLAGS="'):-1].replace("-I$SRCDIR", "-I" + BODY).split()


def region_of(text, mark):
    """the one region of a mark (BEGIN to END), or None."""
    a, b = text.find("/* %s BEGIN" % mark), text.find("/* %s END */" % mark)
    return text[a:b + len("/* %s END */" % mark)] if a >= 0 and b > a else None


# ═══════════════════ THE TEXT CHECKS (pure: each is shown able to fail below) ═══════════════════
def part_lines(serve):
    """the lines of serve.c that carry the mark outside the part's own nest, each with its place (the line number is no figure kept)."""
    nest = region_of(serve, K15)
    rest = serve.replace(nest, "") if nest else serve
    return [ln for ln in rest.split("\n") if re.search(r"sh1_k15\b", ln)]


def text_problems(serve):
    probs = []
    k12, nest = region_of(serve, K12), region_of(serve, K15)
    if k12 is None or nest is None:
        return ["serve.c: no sh1_k12 region or no sh1_k15 region"]
    if serve.count("/* sh1_k15 BEGIN") != 1 or k12.count(nest) != 1:
        probs.append("serve.c: the part's region does not stand once inside the sh1_k12 region")
    if not k12.rstrip().endswith("/* sh1_k15 END */\n\n#endif\n/* sh1_k12 END */"):
        probs.append("serve.c: the part's region is not the last thing of the sh1_k12 region, one blank line after its end and before K12's #endif")
    # every marked line outside the nest stands in a block: an opening gate line, the marked code lines, the closing line
    block, inside = [], None
    for ln in serve.replace(nest, "").split("\n"):
        if "sh1_k15" not in ln:
            if inside is not None:
                probs.append("serve.c: a gate of the part is not closed by its #endif line: %r" % inside)
                inside = None
            continue
        if ln in GATE_OPEN:
            if inside is not None:
                probs.append("serve.c: a gate of the part opens inside a gate")
            inside = ln
        elif ln == GATE_CLOSE:
            if inside is None:
                probs.append("serve.c: a closing line of the part's gate stands with no opening")
            inside = None
        elif not ln.rstrip().endswith("/* sh1_k15 */") or inside is None:
            probs.append("serve.c: a marked line of the part stands outside its gate: %r" % ln[:90])
    if inside is not None:
        probs.append("serve.c: the file ends inside a gate")
    # the nest's own gates: the part's code stands under the one gate, the lab word's under its own
    if "#ifndef PLANT_SH1_K15_OFF\n/* THE FORM" not in nest or "#ifdef PLANT_SH1_K15_XLATE_OFF\n/* THE LAB WORD" not in nest:
        probs.append("serve.c: the form or the lab word does not stand under its own gate")
    if "SH1_K12_OUTB(" in nest or "sh1_k9_say(" in nest or "sh1_p5k_put(" in nest or "sh1_p5k_hand(" in nest:
        probs.append("serve.c: the part writes the controller through K12's form, or calls K9's stop or the worker's counters")
    if nest.count("SH1_K15_OUTB(") != 2:
        probs.append("serve.c: the part's one write form is not defined once and used once")
    puts = []
    for m in re.finditer(r"(?<!uint32_t )sh1_k15_put\(", nest):      # every call, by balanced parentheses: the port and the byte
        depth, i = 1, m.end()
        while depth:
            depth += {"(": 1, ")": -1}.get(nest[i], 0)
            i += 1
        port, _c, byte = nest[m.end():i - 1].partition(", ")
        puts.append((port, byte))
    want = [("SH1_K12_PORT_CMD", "SH1_K15_READ_CMD"), ("SH1_K12_PORT_CMD", "SH1_K15_WRITE_CMD"), ("SH1_K12_PORT_DATA", "(uint8_t)(c & ~SH1_K15_XLATE)"),
            ("SH1_K12_PORT_CMD", "SH1_K15_READ_CMD"), ("SH1_K12_PORT_CMD", "SH1_K15_WRITE_CMD"), ("SH1_K12_PORT_DATA", "(uint8_t)(c | SH1_K15_XLATE)"), ("SH1_K12_PORT_CMD", "SH1_K15_READ_CMD"),
            ("SH1_K12_PORT_DATA", "SH1_K15_SCAN_ON")]
    if puts != want:
        probs.append("serve.c: the writes to the controller are not the design's (the command byte asked for, written and asked for again, and the scan command): %r" % puts)
    if re.search(r"^static (const |struct |uint\d+_t |char )[^(]*(\[|;)", nest, re.M):
        probs.append("serve.c: the part holds a datum of its own (its state is fields of struct sh1_k12)")
    return probs


# ═══════════════════ THE HOST DRIVER: the part's own text, compiled against a made controller that takes the commands ═══════════════════
HARNESS = r"""
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
@HANDLE@
static int g_guest_standing = 1;
static struct sh1_p5t_handle g_h;
struct sh1_p5t_handle *sh1_p5t_handle(void) { return &g_h; }
static void serial_puts(const char *s) { fputs(s, stdout); }
static void sh1_p5t_put_dec(uint32_t v) { printf("%u", v); }
static int span_in_canon(uint64_t a, uint64_t n) { (void)a; (void)n; return 1; }
static void sh1_s3b_pass(int on) { fputs(on ? "<PASS>" : "</PASS>", stdout); }
uint64_t g_sh1_p5t_hz;
static uint64_t g_now = 0, g_step = 7;
/* the made controller: an output queue (a byte and whether it is a pointing device's), the command byte it holds, whether bit 6 sticks, how many 0x20 commands it answers, the scan's answer, a stuck input buffer; every write is logged */
struct qb { uint8_t b; uint8_t aux; };
static struct qb g_q[256]; static int g_qh = 0, g_qt = 0;
static void qpush(uint8_t b, uint8_t aux) { g_q[g_qt].b = b; g_q[g_qt].aux = aux; g_qt++; }
static uint8_t g_cmdbyte = 0x45; static int g_honour = 1, g_cmd_answers = 99, g_scan = 0xFA, g_ibf = 0, g_expect = 0;
static char g_log[1024]; static int g_nlog = 0;
static uint8_t host_inb(uint16_t p) {
    if (p == 0x64) { uint8_t st = 0x14; if (g_ibf) { st |= 0x02; } if (g_qh < g_qt) { st |= 0x01; if (g_q[g_qh].aux) { st |= 0x20; } } return st; }
    if (p == 0x60) { return g_qh < g_qt ? g_q[g_qh++].b : 0; }
    return 0;
}
static void host_outb(uint16_t p, uint8_t v) {
    g_nlog += snprintf(g_log + g_nlog, sizeof(g_log) - (size_t)g_nlog, "%02x:%02x ", p, v);
    if (p == 0x64) { if (v == 0x20 && g_cmd_answers > 0) { g_cmd_answers--; qpush(g_cmdbyte, 0); } else if (v == 0x60) { g_expect = 1; } }
    else if (p == 0x60) { if (g_expect) { g_expect = 0; g_cmdbyte = g_honour ? v : (uint8_t)(v & ~0x40u); } else if (v == 0xF4 && g_scan >= 0) { qpush((uint8_t)g_scan, 0); } }
}
static uint64_t host_tsc(void) { g_now += g_step; return g_now; }
static void host_pause(void) { g_now += g_step; if (g_now > 5000000) { printf("\nread gave up\n"); exit(0); } }
#define SH1_K12_ON 1
#define SH1_K12_INB(p) host_inb(p)
#define SH1_K12_OUTB(p, v) host_outb(p, v)
#define SH1_K12_TSC() host_tsc()
#define SH1_K12_PAUSE() host_pause()
#define SH1_K15_INB(p) host_inb(p)
#define SH1_K15_OUTB(p, v) host_outb(p, v)
static int g_finished = 0;
static void sh1_p5t_finish(struct sh1_p5t_handle *h) { (void)h; g_finished++; }
uint32_t sh1_p5k_hand(uint32_t ev);
static int sh1_p5t_turn(struct sh1_p5t_handle *h) { (void)h; return 0; }
@P5K@
@REGION@
static void bytes_of(const char *s, int waiting) {       /* "0x1c,a:0x20,0x9c": a byte; a: marks a pointing device's */
    char buf[256]; strncpy(buf, s, 255); buf[255] = 0;
    for (char *t = strtok(buf, ","); t; t = strtok(0, ",")) {
        int aux = 0; if (t[0] == 'a' && t[1] == ':') { aux = 1; t += 2; }
        (void)waiting; qpush((uint8_t)strtoul(t, 0, 0), (uint8_t)aux);
    }
}
int main(int argc, char **argv) {
    const char *keys = 0; uint64_t hz = 1000000;
    g_h.alive = 0;
    for (int i = 1; i < argc; i++) {
        char *eq = strchr(argv[i], '='); if (!eq) { continue; }
        *eq = 0; const char *k = argv[i], *v = eq + 1;
        if (!strcmp(k, "cmd")) { g_cmdbyte = (uint8_t)strtoul(v, 0, 0); }
        else if (!strcmp(k, "honour")) { g_honour = atoi(v); }
        else if (!strcmp(k, "answers")) { g_cmd_answers = atoi(v); }
        else if (!strcmp(k, "scan")) { g_scan = strcmp(v, "none") ? (int)strtoul(v, 0, 0) : -1; }
        else if (!strcmp(k, "ibf")) { g_ibf = atoi(v); }
        else if (!strcmp(k, "wait")) { bytes_of(v, 1); }
        else if (!strcmp(k, "keys")) { keys = v; }
        else if (!strcmp(k, "hz")) { hz = strtoull(v, 0, 0); }
    }
    g_sh1_p5t_hz = hz;
    sh1_k12_bringup();
#ifdef PLANT_SH1_K15_OFF
    printf("stands=%u why=%u\nwrites=%s\n", g_sh1_k12.stands, 0u, g_log);
#else
    printf("stands=%u why=%u\nwrites=%s\n", g_sh1_k12.stands, g_sh1_k12.k15_why, g_log);
#endif
    if (keys) {
        uint8_t buf[64]; uint64_t ans = 0; int r;
        bytes_of(keys, 0);
        r = sh1_k12_read0(0, (uint64_t)(uintptr_t)buf, 64, &ans);
        printf("\nread r=%d ans=%llu\n", r, (unsigned long long)ans);
    }
    return 0;
}
"""


def _pieces():
    srv, h = _read(SERVE_C), _read(os.path.join(BODY, "body.h"))
    return {"handle": re.search(r"struct sh1_p5t_handle \{.*?\n\};", h, re.S).group(0), "p5k": region_of(srv, "sh1_p5k"), "region": region_of(srv, K12)}


class Driver(object):
    """one compiled harness over the part's region (or a scratch edit of it)."""

    def __init__(self, tmp):
        self.tmp, self.pieces = tmp, _pieces()

    def exe(self, name, region=None, defs=()):
        p = dict(self.pieces)
        if region is not None:
            p["region"] = region
        text = HARNESS
        for k, v in (("@HANDLE@", p["handle"]), ("@P5K@", p["p5k"]), ("@REGION@", p["region"])):
            text = text.replace(k, v)
        src = os.path.join(self.tmp, name + ".c")
        with open(src, "w") as f:
            f.write(text)
        out = os.path.join(self.tmp, name)
        r = subprocess.run(["gcc", "-O1", "-Wall", "-Wextra", "-Werror", "-Wno-unused-function", "-Wno-unused-parameter", "-Wno-unused-variable"] + list(defs) + ["-o", out, src], capture_output=True)
        if r.returncode != 0:
            raise AssertionError(r.stderr.decode()[-2500:])
        return out

    @staticmethod
    def run(exe, *args):
        return subprocess.run([exe] + [str(a) for a in args], capture_output=True, timeout=60).stdout.decode()


def parse(out):
    """-> (the lines printed before 'stands=', the stands and why, the writes, the rest)."""
    head, _s, tail = out.partition("stands=")
    stands, why = re.match(r"(\d+) why=(\d+)", tail).groups()
    writes = re.search(r"^writes=(.*)$", tail, re.M).group(1).split()
    return head.rstrip("\n").split("\n") if head else [], int(stands), int(why), writes, tail


KBD_ON = ("KBD: the keyboard controller answers (status 0x14; command byte 0x45; translation on; its keyboard interface turned on; the keyboard's scan turned on, answer 0xfa; emptied 0): "
          "a key on the computer's own keyboard opens the shell's road")
KBD_TURNED = ("KBD: the keyboard controller answers (status 0x14; command byte 0x05; translation off, turned on, read back 0x45; its keyboard interface turned on; the keyboard's scan turned on, answer 0xfa; emptied 0): "
              "a key on the computer's own keyboard opens the shell's road")


class TestK15TheText(unittest.TestCase):
    """the part's lines by their text: nested, gated, the writes the design names, no datum of its own, the family's place."""

    def test_the_part_stands_where_the_design_puts_it(self):
        self.assertEqual(text_problems(_read(SERVE_C)), [])

    def test_the_mark_is_the_last_of_the_family_and_follows_k14(self):
        self.assertIn(K15, pin_family.FAMILY)
        self.assertEqual(pin_family.FAMILY[pin_family.FAMILY.index(K15) - 1], "sh1_k14")

    def test_the_text_check_can_fail(self):
        serve = _read(SERVE_C)
        nest = region_of(serve, K15)
        for what, bad in (("a marked line outside its gate", serve.replace("#ifndef PLANT_SH1_K15_OFF   /* sh1_k15 */\n    sh1_k15_start(", "    sh1_k15_start(", 1).replace("    sh1_k15_start(st, g_sh1_p5t_hz, written);   /* sh1_k15 */\n    return;   /* sh1_k15 */\n#endif   /* sh1_k15 */\n", "    sh1_k15_start(st, g_sh1_p5t_hz, written);   /* sh1_k15 */\n    return;   /* sh1_k15 */\n", 1)),
                          ("a write to the controller more", serve.replace("(void)sh1_k15_put(SH1_K12_PORT_DATA, (uint8_t)(c & ~SH1_K15_XLATE));", "(void)sh1_k15_put(SH1_K12_PORT_DATA, (uint8_t)(c & ~SH1_K15_XLATE)); (void)sh1_k15_put(SH1_K12_PORT_CMD, 0xA7u);", 1)),
                          ("the controller written through K12's form", serve.replace("SH1_K15_OUTB(port, v);", "SH1_K12_OUTB(port, v);", 1)),
                          ("the part's region outside the sh1_k12 region", serve.replace(nest + "\n\n#endif\n/* sh1_k12 END */", "#endif\n/* sh1_k12 END */\n\n" + nest, 1)),
                          ("a datum of its own", serve.replace("#define SH1_K15_BOUND ", "static uint8_t g_sh1_k15_own[4];\n#define SH1_K15_BOUND ", 1))):
            self.assertNotEqual(serve, bad, what)
            self.assertNotEqual(text_problems(bad), [], what)


class TestK15TheDriver(unittest.TestCase):
    """the part's own text driven against a made controller that takes the commands; each line is the line the owner reads."""

    @classmethod
    def setUpClass(cls):
        if not shutil.which("gcc"):
            raise unittest.SkipTest("SKIP NO-TOOLS: a host compiler is needed")
        cls.tmp = tempfile.mkdtemp(prefix="k15-drv-")
        cls.d = Driver(cls.tmp)
        cls.good = cls.d.exe("good")

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp, ignore_errors=True)

    def case(self, *args, exe=None):
        return parse(Driver.run(exe or self.good, *args))

    # (1) THE FORM
    def test_1_translation_on_is_read_and_left_and_the_scan_is_turned_on(self):
        lines, stands, why, writes, _t = self.case("cmd=0x45")
        self.assertEqual(lines, [KBD_ON])
        self.assertEqual((stands, why), (1, 0))
        self.assertEqual(writes, ["64:ae", "64:20", "60:f4"], "the one command of K12, the command byte asked for, the scan: the command byte is not written where translation stands")

    def test_1_translation_off_is_turned_on_and_read_back_on(self):
        lines, stands, why, writes, _t = self.case("cmd=0x05")
        self.assertEqual(lines, [KBD_TURNED])
        self.assertEqual((stands, why), (1, 0))
        self.assertEqual(writes, ["64:ae", "64:20", "64:60", "60:45", "64:20", "60:f4"], "the byte is the found one with bit 6 on, and only that bit")

    def test_1_translation_off_and_read_back_off_closes_the_road_and_the_line_says_so(self):
        lines, stands, why, writes, _t = self.case("cmd=0x05", "honour=0")
        self.assertEqual(lines, ["KBD: the keyboard controller answers (status 0x14) but its translation does not stand (the read back 0x05 has translation off): the computer's own keyboard is not read"])
        self.assertEqual((stands, why), (0, 4))
        self.assertNotIn("60:f4", writes, "the scan is not turned on where the road is closed")

    def test_1_no_command_byte_inside_the_bound_closes_the_road(self):
        lines, stands, why, writes, _t = self.case("answers=0")
        self.assertEqual(lines, ["KBD: the keyboard controller answers (status 0x14) but its translation does not stand (no command byte came back): the computer's own keyboard is not read"])
        self.assertEqual((stands, why, writes), (0, 2, ["64:ae", "64:20"]))

    def test_1_no_read_back_inside_the_bound_closes_the_road(self):
        lines, stands, why, _w, _t = self.case("cmd=0x05", "answers=1")
        self.assertEqual(lines, ["KBD: the keyboard controller answers (status 0x14) but its translation does not stand (no read back came after the write): the computer's own keyboard is not read"])
        self.assertEqual((stands, why), (0, 3))

    def test_1_a_full_input_buffer_leaves_the_line_and_the_road_as_they_were_before_the_part(self):
        lines, stands, why, writes, _t = self.case("ibf=1")
        self.assertEqual(lines, ["KBD: the keyboard controller answers (status 0x16; its input buffer stayed full, so its keyboard interface was left as found): a key on the computer's own keyboard opens the shell's road"])
        self.assertEqual((stands, why, writes), (1, 0, []), "no command at all: the form runs only where the 0xAE write was made")

    def test_1_a_scan_answer_other_than_ack_is_named_and_the_road_stays_open(self):
        lines, stands, _y, _w, _t = self.case("scan=0xfe")
        self.assertIn("; the keyboard's scan not confirmed, answer 0xfe; emptied 0): ", lines[0])
        self.assertEqual(stands, 1)
        lines, stands, _y, _w, _t = self.case("scan=none")
        self.assertIn("; the keyboard's scan not confirmed, no answer; emptied 0): ", lines[0])
        self.assertEqual(stands, 1)

    def test_1_bytes_waiting_at_the_bring_up_are_emptied_counted_and_never_taken_for_the_command_byte(self):
        lines, stands, _y, writes, _t = self.case("wait=0xaa,0xfa,a:0x08")
        self.assertIn("(status 0x15; command byte 0x45; translation on; its keyboard interface turned on; the keyboard's scan turned on, answer 0xfa; emptied 3)", lines[0])
        self.assertEqual((stands, writes), (1, ["64:ae", "64:20", "60:f4"]))

    def test_1_the_full_line_fits_the_part_s_buffer_in_every_form(self):
        for args in (("cmd=0x05", "wait=" + ",".join(["0xaa"] * 60)), ("cmd=0x05", "scan=none"), ("cmd=0x05", "honour=0")):
            lines, _s, _y, _w, _t = self.case(*args)
            self.assertLess(len(lines[0]), 330, "the line is shorter than the part's 384-byte buffer, with the bound's room")

    # (2) THE LINES' FORMS AGAINST THE TWO MODULES THAT READ THEM
    def test_2_each_open_form_of_the_line_is_a_form_k12_and_sw6_t3_accept(self):
        import test_awigos_sh1_k12_the_body_reads_the_laptops_own_keyboard as k12
        import test_awigos_sw6_t3_the_stick_writes_an_act_and_reads_it_back as t3
        for args in (("cmd=0x45",), ("cmd=0x05",), ("cmd=0x05", "wait=0xaa")):
            line = self.case(*args)[0][0]
            self.assertTrue(k12.KBD_START.match(line), line)
            self.assertTrue(t3.KBD_LINE.match(line), line)
        closed = self.case("cmd=0x05", "honour=0")[0][0]
        self.assertFalse(k12.KBD_START.match(closed), "the closed road's line is no open form")
        self.assertFalse(t3.KBD_LINE.match(closed), "and shows in no lab boot where the controller honours bit 6")

    # (3) THE FIRST BYTE
    def first(self, keys, *args):
        out = Driver.run(self.good, "keys=" + keys, *args)
        return [ln.replace("<PASS>", "").replace("</PASS>", "") for ln in out.split("\n") if "KBD-FIRST" in ln or "<PASS>" in ln], out

    def test_3_the_first_byte_is_named_once_with_its_status_and_whether_it_opens_the_road(self):
        for keys, want in (("0x1c,0x9c,0x1e", "KBD-FIRST: the first byte from the keyboard controller is 0x1c (status 0x15): it opens the shell's road"),
                           ("0x5a,0xf0,0x5a", "KBD-FIRST: the first byte from the keyboard controller is 0x5a (status 0x15): it opens nothing"),
                           ("a:0x08,0x1c", "KBD-FIRST: the first byte from the keyboard controller is 0x08 (status 0x35): it opens nothing"),
                           ("0x9e,0x1e", "KBD-FIRST: the first byte from the keyboard controller is 0x9e (status 0x15): it opens nothing")):
            lines, out = self.first(keys)
            self.assertEqual(lines, [want], keys)
            self.assertIn("<PASS>" + want + "\n</PASS>", out, "through the program's pass, as one line")

    def test_3_a_waiting_byte_is_no_first_byte(self):
        lines, _out = self.first("0x1c", "wait=0xaa")
        self.assertEqual(lines, ["KBD-FIRST: the first byte from the keyboard controller is 0x1c (status 0x15): it opens the shell's road"], "the waiting byte was emptied at the bring-up")

    def test_3_no_byte_no_line(self):
        out = Driver.run(self.good)
        self.assertNotIn("KBD-FIRST", out)

    # (4) THE PLANTS: a scratch copy of the part's text, each shown red, then the real text green again
    def plant(self, old, new, *args):
        reg = self.d.pieces["region"]
        self.assertEqual(reg.count(old), 1, old)
        exe = self.d.exe("plant", region=reg.replace(old, new))
        return parse(Driver.run(exe, *args)), Driver.run(exe, *args)

    def test_the_plant_the_bit_6_test_of_the_read_back_left_out_reds_the_off_and_staying_off_case(self):
        (lines, stands, _y, _w, _t), _o = self.plant("if ((r & SH1_K15_XLATE) == 0) { s->k15_why = 4u; return 0; }", "", "cmd=0x05", "honour=0")
        self.assertEqual(stands, 1, "a road left open where translation is off")
        self.assertEqual(self.case("cmd=0x05", "honour=0")[1], 0)

    def test_the_plant_the_emptying_left_out_reds_the_waiting_byte_case(self):
        (lines, _s, _y, _w, _t), _o = self.plant("    sh1_k15_empty(&s->k15_emptied);\n", "", "wait=0xaa")
        self.assertIn("command byte 0xaa", lines[0], "a waiting byte taken for the command byte")
        self.assertIn("command byte 0x45", self.case("wait=0xaa")[0][0])

    def test_the_plant_the_once_flag_left_out_reds_the_first_byte_case(self):
        reg = self.d.pieces["region"]
        old = "    if (s->k15_first != 0) { return; }\n"
        self.assertEqual(reg.count(old), 1)
        exe = self.d.exe("plant-once", region=reg.replace(old, ""))
        self.assertEqual(Driver.run(exe, "keys=0x1c,0x9c").count("KBD-FIRST"), 2)
        self.assertEqual(Driver.run(self.good, "keys=0x1c,0x9c").count("KBD-FIRST"), 1)

    def test_the_plant_the_write_back_of_bit_6_left_out_reds_the_turned_on_case(self):
        (lines, stands, why, _w, _t), _o = self.plant("(uint8_t)(c | SH1_K15_XLATE)", "(uint8_t)c", "cmd=0x05")
        self.assertEqual((stands, why), (0, 4), "the byte is written as found: translation is read back off")

    def test_the_part_off_leaves_the_region_as_k12_has_it(self):
        exe = self.d.exe("off", defs=(K15_OFF,))
        o = Driver.run(exe)
        self.assertIn("KBD: the keyboard controller answers (status 0x14; its keyboard interface turned on): a key on the computer's own keyboard opens the shell's road", o)
        self.assertIn("writes=64:ae ", o)


# ═══════════════════ THE SPAN CHECK'S ONE NAMED LINE ═══════════════════
class TestK15TheSpanCheck(unittest.TestCase):
    """S3B's span check drops ONE line of the 'KBD-FIRST: ' form before its line-for-line compare and checks that line apart; every other body line in the span stays red."""
    HOST = "# A0-host-sitting\nline one\nline two\n"
    FIRST = "KBD-FIRST: the first byte from the keyboard controller is 0x1c (status 0x15): it opens the shell's road"

    @staticmethod
    def serial(span):
        return "\r\n".join(["BODY", "FLOOR3C-HANDOVER: entry=0x1 ld_base=0x2"] + span + ["SITTING-HELD: lines=0x1 bytes=0x1", "FRAME-POOL-FREE-AT-EXIT: 0x1"]) + "\r\n"

    def problems(self, span):
        import test_awigos_sh1_s3b_the_shell_as_the_bodys_one_program_on_the_stick as s3b
        return s3b.span_problems(self.serial(span), self.HOST)

    def test_one_whole_line_stands_anywhere_in_the_span(self):
        self.assertEqual(self.problems(["line one", "line two"]), [], "no line: the span is the host's")
        for at in (0, 1, 2):
            span = ["line one", "line two"]
            span.insert(at, self.FIRST)
            self.assertEqual(self.problems(span), [], at)
        self.assertEqual(self.problems(["line one", self.FIRST.replace("opens the shell's road", "opens nothing"), "line two"]), [], "the second form")

    def test_a_second_line_a_line_not_whole_or_another_body_line_reds(self):
        for what, span in (("twice", ["line one", self.FIRST, self.FIRST, "line two"]),
                           ("not whole", ["line one", self.FIRST.replace("0x1c", "0x1"), "line two"]),
                           ("another form of words", ["line one", "KBD-FIRST: a key", "line two"]),
                           ("another body line", ["line one", "KBD-KEYS: keys=1 ready=1 pointer-bytes=0", "line two"]),
                           ("a line of the shell missing", [self.FIRST, "line one"]),
                           ("after the prompt on one line", ["line one", "> " + self.FIRST, "line two"])):
            self.assertNotEqual(self.problems(span), [], what)


# ═══════════════════ THE OBJECTS ═══════════════════
class TestK15TheObjects(unittest.TestCase):
    """A2 (4): under PLANT_SH1_K15_OFF the objects equal the start commit's, byte for byte, in the plain, the ledger and the stick's forms; the stick's product differs; the part adds no datum but its fields."""

    @classmethod
    def setUpClass(cls):
        if not (shutil.which("gcc") and shutil.which("git") and shutil.which("tar") and shutil.which("nm")):
            raise unittest.SkipTest("SKIP NO-TOOLS")
        cls.tmp = tempfile.mkdtemp(prefix="k15-obj-")
        cls.then, cls.now = os.path.join(cls.tmp, "then"), os.path.join(cls.tmp, "now")
        os.makedirs(cls.then)
        r = subprocess.run("git -C %s archive %s src/awigos/body | tar -x -C %s" % (ROOT, K15_START, cls.then), shell=True, capture_output=True)
        if r.returncode != 0:
            shutil.rmtree(cls.tmp, ignore_errors=True)
            raise unittest.SkipTest("SKIP NO-GIT: the start commit is not in this checkout")
        shutil.copytree(BODY, os.path.join(cls.now, "src", "awigos", "body"), ignore=shutil.ignore_patterns("__pycache__"))
        cls.then = os.path.join(cls.then, "src", "awigos", "body")
        cls.now = os.path.join(cls.now, "src", "awigos", "body")
        cls.log = []

    @classmethod
    def tearDownClass(cls):
        evid = os.environ.get("AWIGOS_K15_EVID")
        if evid and cls.log:
            os.makedirs(evid, exist_ok=True)
            with open(os.path.join(evid, "A2-objects-cmp.txt"), "w") as f:
                f.write("# A2 (4): serve.o built with the body's flags from inside its folder, the start commit's tree (%s) against this tree, compared byte for byte\n" % K15_START)
                f.write("\n".join(cls.log) + "\n")
        shutil.rmtree(cls.tmp, ignore_errors=True)

    def cc(self, d, unit, form, extra=()):
        flags = [w for w in _flags() if not w.startswith("-I")] + ["-I."]
        out = os.path.join(self.tmp, "%s-%s-%s-%s.o" % (os.path.basename(os.path.dirname(os.path.dirname(os.path.dirname(d)))), unit, form, abs(hash(tuple(extra)))))
        r = subprocess.run(["gcc"] + flags + list(FORMS[form]) + list(extra) + ["-c", unit + ".c", "-o", out], cwd=d, capture_output=True, timeout=300)
        self.assertEqual(r.returncode, 0, r.stderr.decode()[-1500:])
        return out

    def same(self, form, extra):
        a, b = self.cc(self.then, "serve", form), self.cc(self.now, "serve", form, extra)
        ba, bb = open(a, "rb").read(), open(b, "rb").read()
        self.__class__.log.append("serve %s %s: %s the start commit's, %d bytes" % (form, " ".join(extra) or "(no word)", "EQUAL to" if ba == bb else "DIFFERS from", len(bb)))
        return ba == bb

    def test_the_part_edits_serve_c_alone_of_the_body(self):
        # a body file counts as changed since the start when its bytes differ AND its text, cut by pin_family.beside from the first family mark after this part's, differs from its start's text cut the same way (a later unit's marked lines are no change of this part's)
        later = pin_family.FAMILY[pin_family.FAMILY.index(K15) + 1]
        changed = []
        for f in sorted(os.listdir(self.now)):
            if f.endswith((".c", ".h", ".S", ".sh")) and open(os.path.join(self.now, f), "rb").read() != open(os.path.join(self.then, f), "rb").read():
                if pin_family.beside(_read(os.path.join(self.now, f)), later) == pin_family.beside(_read(os.path.join(self.then, f)), later):
                    continue
                changed.append(f)
        self.assertEqual(changed, ["serve.c"])

    def test_with_the_off_word_every_form_equals_the_start_commits(self):
        for form in FORMS:
            self.assertTrue(self.same(form, (K15_OFF,)), form)

    def test_without_the_word_the_stick_differs_and_the_forms_without_the_stick_s_word_are_equal(self):
        self.assertFalse(self.same("stick", ()), "the part stands in the stick's build")
        for form in ("plain", "ledger"):
            self.assertTrue(self.same(form, ()), form)

    def test_the_lab_word_stands_under_the_off_word_and_differs_from_it(self):
        self.assertFalse(self.same("stick", (K15_OFF, XLATE_OFF)), "the lab word's lines stand where the part's are out")
        a, b = self.cc(self.now, "serve", "stick", (K15_OFF,)), self.cc(self.now, "serve", "stick", (K15_OFF, XLATE_OFF))
        self.assertNotEqual(open(a, "rb").read(), open(b, "rb").read())

    def test_the_part_adds_no_datum_and_no_symbol_in_the_builds_it_is_not_in(self):
        def data(o):
            return sorted(set(ln.split(None, 3)[3] for ln in subprocess.run(["nm", "-S", o], capture_output=True).stdout.decode().split("\n") if re.match(r"^\S+ \S+ [bBdD] ", ln)))
        then, now = self.cc(self.then, "serve", "stick"), self.cc(self.now, "serve", "stick")
        self.assertEqual(data(then), data(now), "no static datum by name: the part's state is fields of the one static of K12")
        off = subprocess.run(["nm", self.cc(self.now, "serve", "stick", (K15_OFF,))], capture_output=True).stdout.decode()
        self.assertNotIn("sh1_k15", off)


class TestK15TheSuiteEntry(unittest.TestCase):
    def test_the_module_is_one_line_of_the_census_with_a_read_of_its_own(self):
        import suite_classes
        entry = suite_classes.SUITE_CLASSES["test_awigos_sh1_k15_road_1_knows_the_keyboards_form"]
        self.assertEqual(entry[0], suite_classes.TREE_BOUND)
        self.assertIn(entry[1], _read(os.path.abspath(__file__)), "the binding read is a literal of this file")


# ═══════════════════ THE LAB BOOTS' VERDICT (pure: each check is shown able to fail below) ═══════════════════
KBD_TURNED_ON = re.compile(r"^KBD: the keyboard controller answers \(status 0x[0-9a-f]{2}; command byte 0x[0-9a-f]{2}; translation off, turned on, read back 0x([0-9a-f]{2}); its keyboard interface turned on; "
                           r"the keyboard's scan turned on, answer 0xfa; emptied \d+\): a key on the computer's own keyboard opens the shell's road$")
FIRST_ROAD = re.compile(r"^KBD-FIRST: the first byte from the keyboard controller is 0x[0-9a-f]{2} \(status 0x[0-9a-f]{2}\): it opens the shell's road$")


def lines_of(serial):
    return serial.replace("\r", "").split("\n")


def turned_on_problems(serial):
    """the boot with the lab word and the part: ONE 'KBD: ' line before the handover that names the turning on and a read back with bit 6 on, and ONE 'KBD-FIRST: ' line inside the span that opens the road."""
    ls = lines_of(serial)
    h = [i for i, ln in enumerate(ls) if ln.startswith("FLOOR3C-HANDOVER:")]
    k = [i for i, ln in enumerate(ls) if ln.startswith("KBD: ")]
    f = [i for i, ln in enumerate(ls) if ln.startswith("KBD-FIRST: ")]
    probs = []
    if len(k) != 1 or len(h) != 1 or k[0] > h[0]:
        return ["the 'KBD: ' line does not stand once before the handover: %r" % [ls[i][:100] for i in k]]
    m = KBD_TURNED_ON.match(ls[k[0]])
    if not m:
        probs.append("the start line does not name 'translation off, turned on, read back': %r" % ls[k[0]])
    elif not int(m.group(1), 16) & 0x40:
        probs.append("the read back has bit 6 off: %r" % ls[k[0]])
    if len(f) != 1 or f[0] < h[0] or not FIRST_ROAD.match(ls[f[0]]):
        probs.append("the 'KBD-FIRST: ' line does not stand once inside the span and open the road: %r" % [ls[i][:120] for i in f])
    return probs


def nothing_opened_problems(serial):
    """the boot with the lab word and the part OFF: Enter opened nothing: the shell never said it started, never showed a prompt with a typed character, never ended."""
    s = serial.replace("\r", "")
    h = s.find("FLOOR3C-HANDOVER:")
    tail = s[h:] if h >= 0 else ""
    probs = [] if h >= 0 else ["no FLOOR3C-HANDOVER line: the boot never reached the program"]
    for word in ("started in ", "KBD-KEYS:", "KBD-FIRST:"):
        if word in tail:
            probs.append("%r stands: a key reached the shell" % word)
    if re.search(r"^> \S", tail, re.M):
        probs.append("a typed character is echoed at the prompt")
    return probs


class TestK15TheVerdictsCanFail(unittest.TestCase):
    SER = "BODY\n%s\nBOX-LOAD: x\nFLOOR3C-HANDOVER: entry=0x1 ld_base=0x2\nshell\n%s\nSITTING-HELD: lines=0x1 bytes=0x1\n"
    KBD = ("KBD: the keyboard controller answers (status 0x14; command byte 0x05; translation off, turned on, read back 0x45; its keyboard interface turned on; the keyboard's scan turned on, answer 0xfa; emptied 0): "
           "a key on the computer's own keyboard opens the shell's road")
    FIRST = "KBD-FIRST: the first byte from the keyboard controller is 0x1c (status 0x15): it opens the shell's road"

    def test_the_turned_on_verdict(self):
        self.assertEqual(turned_on_problems(self.SER % (self.KBD, self.FIRST)), [])
        for what, ser in (("no turning on named", self.SER % (self.KBD.replace("translation off, turned on, read back 0x45", "translation on"), self.FIRST)),
                          ("a read back with bit 6 off", self.SER % (self.KBD.replace("read back 0x45", "read back 0x05"), self.FIRST)),
                          ("no first byte", self.SER % (self.KBD, "")), ("the first byte opens nothing", self.SER % (self.KBD, self.FIRST.replace("opens the shell's road", "opens nothing"))),
                          ("two first bytes", self.SER % (self.KBD, self.FIRST + "\n" + self.FIRST)), ("no start line", self.SER % ("x", self.FIRST))):
            self.assertNotEqual(turned_on_problems(ser), [], what)

    def test_the_nothing_opened_verdict(self):
        self.assertEqual(nothing_opened_problems(self.SER % ("KBD: x", "Try: ?")), [])
        for what, span in (("the shell started", "started in 3.6 s"), ("a typed character", "> c"), ("a first byte named", self.FIRST), ("an end line", "KBD-KEYS: keys=1 ready=1 pointer-bytes=0")):
            self.assertNotEqual(nothing_opened_problems(self.SER % ("KBD: x", span)), [], what)


# ═══════════════════ THE LAB BOOTS (guest-gated) ═══════════════════
def _t3():
    import test_awigos_sw6_t3_the_stick_writes_an_act_and_reads_it_back as m
    return m


def _s3b():
    import test_awigos_sh1_s3b_the_shell_as_the_bodys_one_program_on_the_stick as m
    return m


def _k12():
    import test_awigos_sh1_k12_the_body_reads_the_laptops_own_keyboard as m
    return m


def sender_enter():
    """K12's wake sender with its one first key changed: Enter, no shift (a set 2 shift is a code the road takes, so it would open the road where Enter does not); every other line of it is T3's."""
    t = _k12().sender_wake()
    assert t.count('press("shift")') == 1, "K12's wake no longer presses the shift once"
    return t.replace('press("shift")', 'press("ret")')


def _guest_window(name):
    def deco(cls):
        @classmethod
        def setUpClass(c):
            sel = os.environ.get("AWIGOS_K15_CLASSES")
            if sel is not None and name not in [x.strip() for x in sel.split(",")]:
                raise unittest.SkipTest("not in this window (AWIGOS_K15_CLASSES)")
            s3b = _s3b()
            s3b._p2i()._require_guest()
            s3b._mem_wait()
        cls.setUpClass = setUpClass
        return cls
    return deco


def _boot(tag, stick_tag, words, wait_s=None):
    """ONE stick over one commit for each set of lab words: no USB keyboard (the stick's own controller alone) and the Enter-only sender."""
    s3b, k12 = _s3b(), _k12()
    res = s3b.make_stick(stick_tag, s3b.NOLINE + (" " + words if words else ""))
    saved = (s3b.CTRL, s3b.SENDER_PY)
    s3b.CTRL, s3b.SENDER_PY = k12.CTRL_NO_KBD, sender_enter()
    try:
        b = s3b._boot_stick("%s/probe.img" % res["gdir"], tag, wait_s or s3b.BOOT_BASE_S, sender_sock=True, cpu="-cpu host")
    finally:
        s3b.CTRL, s3b.SENDER_PY = saved
    return res, b


def _evid(b, tag):
    evid = os.environ.get("AWIGOS_K15_EVID")
    if evid:
        os.makedirs(evid, exist_ok=True)
        with open(os.path.join(evid, "serial-%s.txt" % tag), "w") as f:
            f.write("# boot %s: ended=%s elapsed=%.1f s sent %s\n" % (tag, b["ended"], b["elapsed"], b["sent"]))
            f.write(b["serial"])


@_guest_window("xlate")
class TestWithTheLabWordAndThePartRoadOneTypesTheAct(unittest.TestCase):
    """A2 (6) and A0 (4): the lab word turns translation off before the part's reads and the part is on: the KBD line names the turning on and a read back with bit 6 on, the KBD-FIRST line names the first byte, and SW6-T3's act typed on road 1 (no USB keyboard) is allowed, stored and read back."""

    def test_6_the_part_turns_translation_on_and_the_act_typed_on_road_one_is_stored(self):
        k12, t3, s3b = _k12(), _t3(), _s3b()
        res, b = _boot("k15xl", "k15xl", XLATE_OFF)
        _evid(b, "k15xl")
        probs = t3.boot_problems(b["serial"], t3._host_sitting(), t3._base_serial(), s3b._worker_sha(res), ended=b["ended"]) + turned_on_problems(b["serial"])
        probs += k12.end_line_problems(b["serial"], len(t3.keys_of(t3.ACT)) + len(t3.keys_of(t3.END_WORD)), 1)
        self.assertEqual(probs, [])


@_guest_window("without")
class TestWithTheLabWordAndWithoutThePartEnterOpensNothing(unittest.TestCase):
    """A2 (5): the lab word and the part OFF (the red that shows a laptop's possible form): Enter typed on road 1 opens nothing in IDLE_NO_KEY_S seconds."""

    def test_5_enter_opens_nothing_without_the_part(self):
        res, b = _boot("k15wo", "k15wo", XLATE_OFF + " " + K15_OFF, wait_s=IDLE_NO_KEY_S)
        _evid(b, "k15wo")
        self.assertEqual(nothing_opened_problems(b["serial"]), [])


def tearDownModule():
    s3b = sys.modules.get("test_awigos_sh1_s3b_the_shell_as_the_bodys_one_program_on_the_stick")
    if s3b is not None and (s3b._FACT or s3b._BOOTS):
        s3b.tearDownModule()


if __name__ == "__main__":
    unittest.main()
